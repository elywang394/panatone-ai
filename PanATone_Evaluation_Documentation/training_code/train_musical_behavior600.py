# PanATone Musical Behavior: 600 train / 60 validation / 100 test
# Fresh FP16 LoRA, assistant-only supervised fine-tuning. Google Colab GPU.
# Install transformers>=4.48,<5, peft>=0.14,<0.19, accelerate>=1.2,<2 before running.
import os, csv, json, random, math, time, re, statistics, hashlib, zipfile
from collections import Counter, defaultdict
from pathlib import Path
import torch
from torch.utils.data import DataLoader
from transformers import AutoTokenizer, AutoModelForCausalLM, get_linear_schedule_with_warmup, set_seed
from peft import LoraConfig, get_peft_model, PeftModel
from tqdm.auto import tqdm
import pandas as pd

MODEL_ID = 'Qwen/Qwen2.5-3B-Instruct'
DATA_NAME = 'PanATone_Musical_Behavior_600_Train_760_Total.csv'
DATA_PATH = os.environ.get('PANATONE_DATA_PATH') or None
DEFAULT_OUT = '/kaggle/working/panatone_musical_behavior600' if Path('/kaggle/working').is_dir() else '/content/drive/MyDrive/PanATone/musical_behavior_600'
OUT = Path(os.environ.get('PANATONE_OUT', DEFAULT_OUT))
# Optional epoch-boundary exact-resume checkpoint from THIS script, not the old 200-row run.
RESUME = os.environ.get('PANATONE_RESUME') or None
SEED = 42
EPOCHS = 5
BATCH_SIZE = 1
ACCUM = 4
LR = 2e-5
GRAD_CHECKPOINT = True
GEN_BATCH = 4
MAX_SEQ = 1024  # hard safety limit, no truncation; actual batch sizes are dynamic
RUN_FINAL_TEST = True  # test is evaluated only after validation-based selection
set_seed(SEED)
assert torch.cuda.is_available(), 'Enable a CUDA GPU in Colab or Kaggle before training.'
print(torch.__version__, torch.cuda.get_device_name(0))
if DATA_PATH is None:
    candidates = [Path('/content')/DATA_NAME, Path('/content/drive/MyDrive/PanATone')/DATA_NAME, Path.cwd()/DATA_NAME]
    if Path('/kaggle/input').is_dir():
        candidates += sorted(Path('/kaggle/input').rglob(DATA_NAME))
    hits = [x for x in candidates if x.is_file()]
    assert hits, f'Dataset not found. Set PANATONE_DATA_PATH or upload {DATA_NAME}.'
    DATA_PATH = hits[0]
DATA_PATH = Path(DATA_PATH)
with DATA_PATH.open(encoding='utf-8-sig', newline='') as f:
    rows = list(csv.DictReader(f))
assert len(rows)==760 and all(r['strategy']=='musical_behavior' for r in rows)
assert all(all(len(re.findall(r'(?m)^'+re.escape(h)+r':',r['extracted_information']))==1 for h in ['Behavioral character', 'Musical behavior and feature mapping', 'Instrumental interaction and development', 'Prioritization and exclusions']) for r in rows)
assert len({r['id'] for r in rows})==len({r['user_statement'].strip().casefold() for r in rows})==760
assert all(r['extracted_information'].strip() and 431<=len(r['caption'].strip())<=512 and '\n' not in r['caption'].strip() for r in rows)
splits={s:[r for r in rows if r['split']==s] for s in ('train','validation','test')}
assert {s:len(v) for s,v in splits.items()}=={'train':600,'validation':60,'test':100}
families=defaultdict(set)
for r in rows: families[r['family']].add(r['split'])
assert all(len(v)==1 for v in families.values()), 'Family leakage'
DATA_SHA=hashlib.sha256(DATA_PATH.read_bytes()).hexdigest()
print('Dataset:', DATA_PATH, 'SHA256:', DATA_SHA)
for s,rs in splits.items():
    lens=[len(r['caption'].strip()) for r in rs]
    print(s,len(rs),'caption min/mean/max:',min(lens),round(statistics.mean(lens),2),max(lens))
# Resume only from a fully committed epoch (all evals and training state saved).
# If the first epoch was interrupted, restart it with the same run config.
if not RESUME and os.environ.get('PANATONE_AUTO_RESUME','1') == '1':
    completed = [p for p in OUT.glob('epoch_*_adapter') if (p/'COMPLETE').is_file() and (p/'training_state.pt').is_file()]
    if completed:
        RESUME = str(max(completed,key=lambda p:int(p.name.split('_')[1])))
        print('Auto-resuming:',RESUME)
if OUT.exists() and any(OUT.iterdir()) and not RESUME:
    assert (OUT/'run_config.json').is_file(), f'Unrecognized existing output: {OUT}. Use a new run directory.'
    print('No committed epoch found; restarting epoch 1 after config check.')
OUT.mkdir(parents=True,exist_ok=True)

CASES = [
 ('D01','Make it feel like realizing the person you envy has been quietly helping you all along.','Envy becomes complicated by unexpected gratitude; do not assume instant friendship.'),
 ('D02','Make it feel like realizing the person you admire has been quietly undermining you all along.','Admiration is destabilized by betrayal; avoid simply escalating into rage.'),
 ('D03','Make it feel like two people arguing over details because they both care about the same outcome.','Local friction coexists with shared purpose; distinguish surface conflict from shared foundation.'),
 ('D04','Make it feel like two people agreeing on every detail while privately wanting completely different outcomes.','Surface agreement masks incompatible goals; retain an underlying divergence.'),
 ('D05','Make it feel like watching a city wake up from above, without feeling any need to join its activity.','External activation grows while internal calm remains; observation is not loneliness.'),
 ('D06','Make it feel like the city waking up outside when you desperately wish you could join it.','Growing external activity heightens frustrated desire; distinguish detachment from exclusion.'),
 ('D07','Make it feel like discovering that the silence after a difficult decision is not relief yet, just the absence of pressure.','Pressure ceases before positive relief arrives; avoid celebratory closure.'),
 ('D08','Make it feel like discovering that an ordinary routine feels precious because you have chosen it freely.','Familiar repetition becomes meaningful through agency, not novelty or boredom.'),
 ('D09','Make it feel like an intricate mechanism whose smallest movement is surprisingly decisive.','Small gesture triggers a large structural consequence; not just loudness contrast.'),
 ('D10','Make it feel like a room in which every conversation is clear individually but together they make it impossible to think.','Local intelligibility with global overload; preserve individual clarity while aggregate density grows.'),
 ('D11','Make it feel like receiving a compliment that is entirely sincere but recognizes the wrong thing about you.','Gratitude coexists with being misunderstood; no malicious intent.'),
 ('D12','Make it feel like a sudden change of plans that makes you feel freer, even before you know what will replace the plan.','Freedom precedes certainty; avoid forced happy ending or anxiety-dominated reading.'),
]
quick=[{'id':i,'user_statement':s,'expected_nuance':e} for i,s,e in CASES]
# Legacy diagnostics are for comparison, not checkpoint selection; semantic overlap may exist.
train_text={r['user_statement'].strip().casefold() for r in splits['train']}
print('Exact legacy diagnostic overlap:',[r['id'] for r in quick if r['user_statement'].strip().casefold() in train_text])

SYSTEM = "You are an expert music director, composer, arranger, performance interpreter and ACE-Step style-prompt designer. Translate the user's complete statement into music whose movement, performance, arrangement and internal behavior embody its distinctive experience. Output exactly two sections, EXTRACTED INFORMATION and FINAL CAPTION. Under EXTRACTED INFORMATION use these four topic headings once each: Behavioral character; Musical behavior and feature mapping; Instrumental interaction and development; Prioritization and exclusions. Identify the central experience, degree of agency, control, freedom, restraint, effort or spontaneity, direction, pace, stability and relationships between internal and external forces where supported. For nonhuman statements infer implied behavior without inventing a person or narrative. Choose coherent genre and production, pulse, groove, accents, bass direction and stability, melodic phrasing and articulation, harmonic motion, instrumental roles and performance character. Explain which musical layers remain stable, change, respond, support or oppose one another, and how their interaction develops or stays constant over time. Prioritize the specific musical behavior that expresses the distinctive relationship, not a checklist of features. Do not invent conflict, dramatic builds, resolution or unsupported emotional changes. Preserve the recognizable original sung tune and supplied lyrics. Make each heading contribute specific nonredundant information. FINAL CAPTION is one cohesive single-line actionable musical description of 431–512 characters including spaces and punctuation. Carry the central musical behavior and interactions from the extraction into the caption. No metaphor restatement, analysis, section headings within the caption, new lyrics or JSON."

tokenizer = AutoTokenizer.from_pretrained(MODEL_ID)
assert tokenizer.eos_token_id is not None
if tokenizer.pad_token_id is None: tokenizer.pad_token = tokenizer.eos_token
EOS = tokenizer.eos_token_id
PAD = tokenizer.pad_token_id

def prompt_ids(statement):
    messages = [{'role':'system','content':SYSTEM}, {'role':'user','content':statement.strip()}]
    rendered = tokenizer.apply_chat_template(messages, tokenize=False, add_generation_prompt=True)
    return tokenizer.encode(rendered, add_special_tokens=False)

def target_text(r):
    return 'EXTRACTED INFORMATION\n'+r['extracted_information'].strip()+'\n\nFINAL CAPTION\n'+r['caption'].strip()

def encode_row(r):
    p = prompt_ids(r['user_statement'])
    t = tokenizer.encode(target_text(r), add_special_tokens=False) + [EOS]
    ids = p+t
    assert len(ids)<=MAX_SEQ, (r['id'],len(ids),'Increase MAX_SEQ; never truncate targets.')
    labels = [-100]*len(p)+t
    assert labels[-1]==EOS and all(v==-100 for v in labels[:len(p)])
    return {'input_ids':ids,'labels':labels,'target_len':len(t),'prompt_len':len(p)}

encoded = {s:[encode_row(r) for r in splits[s]] for s in ('train','validation')}  # do not inspect test targets until selection
for s, records in encoded.items():
    print(s, 'max sequence', max(len(r['input_ids']) for r in records), 'mean completion',round(statistics.mean(r['target_len'] for r in records),1),'max completion',max(r['target_len'] for r in records))
# Derive cap ONLY from training completion lengths.
GEN_CAP = max(384, max(r['target_len'] for r in encoded['train']) + 64)
print('Generation cap:',GEN_CAP)
config={'strategy':'musical_behavior','pipeline_version':'colab-v1','model_id':MODEL_ID,'data_sha256':DATA_SHA,'epochs':EPOCHS,'lr':LR,'batch_size':BATCH_SIZE,'accum':ACCUM,'seed':SEED,'system':SYSTEM,'generation_cap':GEN_CAP,'max_seq':MAX_SEQ,'lora_rank':16,'lora_alpha':32,'lora_dropout':0.05}
if (OUT/'run_config.json').exists():
    previous=json.loads((OUT/'run_config.json').read_text())
    assert previous==config, 'Run configuration mismatch; choose a new output directory.'
if RESUME:
    assert Path(RESUME).parent.resolve()==OUT.resolve(), 'Resume requires the original output directory and its evaluation files.'
(OUT/'run_config.json').write_text(json.dumps(config,indent=2))
# Verify the loss sees exactly assistant output + EOS, never the user prompt or a supplied caption.
r = encoded['train'][0]
assert len(r['input_ids'])==len(r['labels'])
print('MASK AUDIT: masked prompt tokens:',r['prompt_len'],'supervised tokens:',r['target_len'])
print(tokenizer.decode([x for x in r['labels'] if x!=-100], skip_special_tokens=False))

def collate(batch):
    n = math.ceil(max(len(x['input_ids']) for x in batch)/8)*8
    ids, labels, masks = [], [], []
    for x in batch:
        k = n-len(x['input_ids'])
        ids.append(x['input_ids']+[PAD]*k)
        labels.append(x['labels']+[-100]*k)
        masks.append([1]*len(x['input_ids'])+[0]*k)
    return {k:torch.tensor(v, dtype=torch.long) for k,v in [('input_ids',ids),('attention_mask',masks),('labels',labels)]}


# Native FP16 backbone, FP32 trainable LoRA weights. No quantization.
base = AutoModelForCausalLM.from_pretrained(MODEL_ID, torch_dtype=torch.float16, attn_implementation='sdpa').to('cuda')
base.config.use_cache = False
model = PeftModel.from_pretrained(base, RESUME, is_trainable=True) if RESUME else get_peft_model(base, LoraConfig(r=16, lora_alpha=32, lora_dropout=0.05, bias='none', task_type='CAUSAL_LM', target_modules=['q_proj','k_proj','v_proj','o_proj','gate_proj','up_proj','down_proj']))
for p in model.parameters():
    if p.requires_grad: p.data = p.data.float()
if GRAD_CHECKPOINT:
    model.gradient_checkpointing_enable(gradient_checkpointing_kwargs={'use_reentrant': False})
model.print_trainable_parameters()
print('Allocated GiB:', round(torch.cuda.memory_allocated()/2**30,2))
# If training runs out of memory, restart the session and consider 4-bit QLoRA; do not silently truncate training targets.


# Batched free generation; no target plan is given at inference.
@torch.inference_mode()
def generate_records(records):
    was_training = model.training
    model.eval()
    result=[]
    try:
        for start in range(0,len(records),GEN_BATCH):
            group=records[start:start+GEN_BATCH]
            ps=[prompt_ids(r['user_statement']) for r in group]
            n=max(map(len,ps))
            ids=torch.tensor([[PAD]*(n-len(p))+p for p in ps],device='cuda')
            masks=torch.tensor([[0]*(n-len(p))+[1]*len(p) for p in ps],device='cuda')
            output=model.generate(input_ids=ids,attention_mask=masks,max_new_tokens=GEN_CAP,do_sample=False,use_cache=True,repetition_penalty=1.0,eos_token_id=EOS,pad_token_id=PAD)
            for row, seq in zip(group,output[:,n:].tolist()):
                finished=EOS in seq
                if finished: seq=seq[:seq.index(EOS)]
                raw=tokenizer.decode(seq,skip_special_tokens=True).strip()
                match=re.search(r'(?im)^FINAL CAPTION[ \t]*:[ \t]*|^FINAL CAPTION[ \t]*\r?$',raw)
                info=raw[:match.start()].strip() if match else raw
                caption=raw[match.end():].strip() if match else ''
                words=re.findall(r"\b[\w'-]+\b",caption.lower())
                trigrams=list(zip(words,words[1:],words[2:]))
                repeated=1-len(set(trigrams))/len(trigrams) if trigrams else 0.0
                info_words=re.findall(r"\b[\w'-]+\b",info.lower())
                info_trigrams=list(zip(info_words,info_words[1:],info_words[2:]))
                info_rep=1-len(set(info_trigrams))/len(info_trigrams) if info_trigrams else 0.0
                headings=['Behavioral character', 'Musical behavior and feature mapping', 'Instrumental interaction and development', 'Prioritization and exclusions']
                structured=bool(re.match(r'(?i)^EXTRACTED INFORMATION\b',info)) and bool(re.search(r'(?im)^FINAL CAPTION\s*:?\s*$',raw)) and all(len(re.findall(r'(?im)^'+re.escape(h)+r'\s*:',info))==1 for h in headings) and len(re.findall(r'(?im)^FINAL CAPTION\s*:?\s*$',raw))==1
                length_ok=431<=len(caption)<=512
                raw_ok=finished and structured and length_ok and repeated<=0.15 and info_rep<=0.15 and '\n' not in caption
                result.append({'id':row.get('id','custom'),'user_statement':row['user_statement'],'expected_nuance':row.get('expected_nuance',''),'category':row.get('category',''),'reference_caption':row.get('caption',''),'reference_extraction':row.get('extracted_information',''),'raw':raw,'extracted_information':info,'caption':caption,'finished':finished,'structure_ok':structured,'length_ok':length_ok,'repeated_trigram_fraction':repeated,'extraction_repetition':info_rep,'raw_compatible':raw_ok,'chars':len(caption),'generated_tokens':len(seq)})
            if len(records)>10: print(f'Generated {min(start+GEN_BATCH,len(records))}/{len(records)}')
    finally: model.train(was_training)
    return result

def summarize(records):
    return {'n':len(records),'finished':statistics.mean(r['finished'] for r in records),'structure_ok':statistics.mean(r['structure_ok'] for r in records),'length_ok':statistics.mean(r['length_ok'] for r in records),'raw_compatible':statistics.mean(r['raw_compatible'] for r in records),'mean_chars':statistics.mean(r['chars'] for r in records),'mean_repetition':statistics.mean(r['repeated_trigram_fraction'] for r in records),'mean_extraction_repetition':statistics.mean(r['extraction_repetition'] for r in records), 'nonempty_rate':statistics.mean(bool(r['caption']) for r in records), 'too_long_rate':statistics.mean(r['chars']>512 for r in records), 'too_short_nonempty_rate':statistics.mean(0<r['chars']<431 for r in records),'mean_generated_tokens':statistics.mean(r['generated_tokens'] for r in records)}

def write_eval(name, results):
    (OUT/f'{name}.json').write_text(json.dumps(results,ensure_ascii=False,indent=2))
    print(name,json.dumps(summarize(results),indent=2))



@torch.inference_mode()
def loss_on(records):
    was_training=model.training; model.eval()
    total=0.; tokens=0
    try:
        for batch in tqdm(DataLoader(records,batch_size=1,collate_fn=collate),desc='Teacher-forced evaluation',leave=False):
            n=int((batch['labels'][:,1:]!=-100).sum())
            with torch.autocast('cuda',dtype=torch.float16):
                loss=model(**{k:v.to('cuda') for k,v in batch.items()},use_cache=False).loss
            total+=loss.item()*n;tokens+=n
        return total/tokens
    finally: model.train(was_training)

if not RESUME:
    with model.disable_adapter():
        baseline_loss=loss_on(encoded['validation'])
        write_eval('baseline_validation',generate_records(splits['validation']))
        write_eval('baseline_dev',generate_records(quick))
    (OUT/'baseline_loss.json').write_text(json.dumps({'validation_loss':baseline_loss},indent=2))
else:
    assert all((OUT/f).is_file() for f in ('baseline_validation.json','baseline_dev.json','baseline_loss.json'))

# Training: ordinary next-token CE on assistant trajectory only.
# Dynamic padding and token-weighted gradient accumulation.
train_loader=DataLoader(encoded['train'],batch_size=BATCH_SIZE,shuffle=True,collate_fn=collate,generator=torch.Generator().manual_seed(SEED),num_workers=0)
params=[p for p in model.parameters() if p.requires_grad]
optimizer=torch.optim.AdamW(params,lr=LR,weight_decay=0.01)
updates_per_epoch=math.ceil(len(train_loader)/ACCUM)
scheduler=get_linear_schedule_with_warmup(optimizer,num_warmup_steps=max(1,int(updates_per_epoch*EPOCHS*0.05)),num_training_steps=updates_per_epoch*EPOCHS)
scaler=torch.amp.GradScaler('cuda')

def cuda_batch(batch): return {k:v.to('cuda',non_blocking=True) for k,v in batch.items()}

history=[]; step=0; skipped_updates=0; START_EPOCH=0
if RESUME:
    state=torch.load(Path(RESUME)/'training_state.pt',map_location='cpu',weights_only=False)
    optimizer.load_state_dict(state['optimizer']); scheduler.load_state_dict(state['scheduler']); scaler.load_state_dict(state['scaler'])
    START_EPOCH=state['epoch']; step=state['step']; skipped_updates=state['skipped_updates']; history=state['history']
    torch.set_rng_state(state['torch_rng']); torch.cuda.set_rng_state_all(state['cuda_rng']); random.setstate(state['python_rng']); train_loader.generator.set_state(state['loader_rng'])
    assert 0<START_EPOCH<=EPOCHS
    # Checkpoint written only after evaluation and history are committed.
    print('Resuming after epoch',START_EPOCH)
    assert all((OUT/f'epoch_{ep}_{label}.json').is_file() for ep in range(1,START_EPOCH+1) for label in ('dev','validation')), 'Prior evaluation files missing'
    assert all((OUT/f'epoch_{ep}_adapter'/'adapter_config.json').is_file() for ep in range(1,START_EPOCH+1)), 'Prior adapters missing'

print('Updates/epoch:',updates_per_epoch)
for epoch in range(START_EPOCH+1,EPOCHS+1):
    model.train(); optimizer.zero_grad(set_to_none=True); epoch_losses=[]
    iterator=iter(train_loader)
    progress=tqdm(range(updates_per_epoch),desc=f'Epoch {epoch}')
    for update in progress:
        group=[]
        for _ in range(ACCUM):
            try: group.append(next(iterator))
            except StopIteration: break
        counts=[int((b['labels'][:,1:]!=-100).sum()) for b in group]
        denom=sum(counts); aggregate=0.
        for batch,n in zip(group,counts):
            with torch.autocast('cuda',dtype=torch.float16):
                loss=model(**cuda_batch(batch),use_cache=False).loss
            if not torch.isfinite(loss): raise RuntimeError('Nonfinite loss; inspect dtype and input.')
            scaler.scale(loss*(n/denom)).backward()
            aggregate+=loss.detach().item()*n/denom
        scaler.unscale_(optimizer)
        torch.nn.utils.clip_grad_norm_(params,1.0)
        before=scaler.get_scale();scaler.step(optimizer);scaler.update()
        if scaler.get_scale()>=before:
            scheduler.step();step+=1
        else:
            skipped_updates+=1
        epoch_losses.append(aggregate)
        optimizer.zero_grad(set_to_none=True)
        progress.set_postfix(loss=round(aggregate,3),gpu=round(torch.cuda.memory_allocated()/2**30,2))


    checkpoint=OUT/f'epoch_{epoch}_adapter'
    if (checkpoint/'COMPLETE').exists():
        (checkpoint/'COMPLETE').unlink()
    model.save_pretrained(checkpoint); tokenizer.save_pretrained(checkpoint)
    print('Adapter weights saved before evaluation:',checkpoint)
    val_loss=loss_on(encoded['validation'])
    val_results=generate_records(splits['validation']);write_eval(f'epoch_{epoch}_validation',val_results)
    dev_results=generate_records(quick);write_eval(f'epoch_{epoch}_dev',dev_results)
    metrics=summarize(val_results)
    metrics.update(epoch=epoch,step=step,learning_rate=optimizer.param_groups[0]['lr'],train_loss=statistics.mean(epoch_losses),validation_loss=val_loss,skipped_updates=skipped_updates)
    history.append(metrics)
    (OUT/'history.json').write_text(json.dumps(history,indent=2))
    pd.DataFrame(history).to_csv(OUT/'history.csv',index=False)
    state={'optimizer':optimizer.state_dict(),'scheduler':scheduler.state_dict(),'scaler':scaler.state_dict(),'epoch':epoch,'step':step,'skipped_updates':skipped_updates,'history':history,'torch_rng':torch.get_rng_state(),'cuda_rng':torch.cuda.get_rng_state_all(),'python_rng':random.getstate(),'loader_rng':train_loader.generator.get_state()}
    torch.save(state,checkpoint/'training_state.pt.partial')
    os.replace(checkpoint/'training_state.pt.partial',checkpoint/'training_state.pt')
    (checkpoint/'COMPLETE').write_text('Epoch evaluation and training state committed.\n')
    with zipfile.ZipFile(OUT/f'epoch_{epoch}_portable.zip','w',compression=zipfile.ZIP_DEFLATED) as z:
        for f in checkpoint.iterdir():
            if f.is_file() and f.name not in ('training_state.pt','training_state.pt.partial','COMPLETE'): z.write(f,arcname=f'{checkpoint.name}/{f.name}')
        for f in (OUT/'run_config.json',OUT/'history.json',OUT/f'epoch_{epoch}_validation.json',OUT/f'epoch_{epoch}_dev.json'):
            z.write(f,arcname=f.name)
    print('Saved',checkpoint,'validation loss',val_loss,'portable ZIP',OUT/f'epoch_{epoch}_portable.zip')

# Select ONLY using validation. Proxy selection: highest raw compatibility, then lowest validation CE.
# This does not guarantee semantic or musical quality; inspect blind review before deployment.
best=max(history,key=lambda x:(x['raw_compatible'],-x['validation_loss']))
best_epoch=best['epoch']
print('Provisional validation-selected epoch:',best_epoch)
model.load_adapter(str(OUT/f'epoch_{best_epoch}_adapter'),adapter_name='selected',is_trainable=False)
model.set_adapter('selected');model.eval()
import shutil
selected_path=OUT/'best_adapter'
selected_path.mkdir(exist_ok=True)
for f in (OUT/f'epoch_{best_epoch}_adapter').iterdir():
    if f.is_file() and f.name not in ('training_state.pt','training_state.pt.partial','COMPLETE'): shutil.copy2(f,selected_path/f.name)
(OUT/'selection.json').write_text(json.dumps({'epoch':best_epoch,'rule':'max validation raw compatibility, then min validation loss','adapter_path':str(selected_path),'metrics':best},indent=2))

# Save the selected inference adapter before the final test, in case the session disconnects.
with zipfile.ZipFile(OUT/'best_adapter.zip.partial','w',compression=zipfile.ZIP_DEFLATED) as z:
    for f in selected_path.iterdir():
        if f.is_file(): z.write(f,arcname=f'best_adapter/{f.name}')
    for name in ('selection.json','run_config.json'):
        z.write(OUT/name,arcname=name)
os.replace(OUT/'best_adapter.zip.partial',OUT/'best_adapter.zip')
print('Selected portable adapter saved:', OUT/'best_adapter.zip')

# Blind and side-by-side development comparisons.
for label,records in [('dev',quick),('validation',splits['validation'])]:
    runs={'base':json.loads((OUT/f'baseline_{label}.json').read_text())}
    for ep in range(1,EPOCHS+1): runs[f'epoch_{ep}']=json.loads((OUT/f'epoch_{ep}_{label}.json').read_text())
    comparison=[];blind=[];rng=random.Random(SEED)
    for i,case in enumerate(records):
        row={'id':case['id'],'user_statement':case['user_statement'],'expected_nuance':case.get('expected_nuance','')}
        candidates=[]
        for name,rs in runs.items():
            r=rs[i]; assert r['id']==case['id']
            row[name+'_extraction']=r['extracted_information'];row[name+'_caption']=r['caption'];candidates.append((name,r))
        comparison.append(row);rng.shuffle(candidates)
        for j,(name,r) in enumerate(candidates):
            blind.append({'id':case['id'],'candidate':chr(65+j),'user_statement':case['user_statement'],'expected_nuance':case.get('expected_nuance',''),'extracted_information':r['extracted_information'],'caption':r['caption'],'behavioral_fidelity':'','musical_behavior_mapping':'','musical_coherence':'','caption_specificity':'','extraction_caption_consistency':'','notes':'','_model':name})
    pd.DataFrame(comparison).to_csv(OUT/f'{label}_comparison.csv',index=False)
    bdf=pd.DataFrame(blind);bdf[['id','candidate','_model']].to_csv(OUT/f'{label}_blind_key.csv',index=False);bdf.drop(columns='_model').to_csv(OUT/f'{label}_blind_review.csv',index=False)

if RUN_FINAL_TEST:
    # The 100 test records have not been used in training, scheduler or checkpoint selection.
    test_encoded=[encode_row(r) for r in splits['test']]
    with model.disable_adapter():
        base_test_loss=loss_on(test_encoded)
        base_test=generate_records(splits['test'])
    write_eval('base_test',base_test)
    selected_test_loss=loss_on(test_encoded)
    selected_test=generate_records(splits['test']);write_eval('selected_test',selected_test)
    (OUT/'test_summary.json').write_text(json.dumps({'selected_epoch':best_epoch,'base':dict(summarize(base_test),loss=base_test_loss),'selected':dict(summarize(selected_test),loss=selected_test_loss)},indent=2))
    pd.DataFrame([{'id':a['id'],'user_statement':a['user_statement'],'reference_caption':a['reference_caption'],'reference_extraction':a['reference_extraction'],'base_extraction':a['extracted_information'],'base_caption':a['caption'],'selected_extraction':b['extracted_information'],'selected_caption':b['caption']} for a,b in zip(base_test,selected_test)]).to_csv(OUT/'test_comparison.csv',index=False)

archive=OUT.with_suffix('.zip')
if os.environ.get('PANATONE_FULL_ARCHIVE','0') == '1':
    with zipfile.ZipFile(archive,'w',compression=zipfile.ZIP_DEFLATED) as z:
        for f in OUT.rglob('*'):
            if f.is_file() and not f.name.endswith(('_portable.zip','.partial')): z.write(f,arcname=str(f.relative_to(OUT)))
    print('Full training archive:',archive)
else:
    print('Full checkpoints retained in:',OUT)
print('Selected adapter:',selected_path)
try:
    from IPython.display import FileLink,display
    display(pd.DataFrame(history));display(FileLink(str(OUT/'best_adapter.zip')))
    if os.environ.get('PANATONE_FULL_ARCHIVE','0') == '1' and archive.exists(): display(FileLink(str(archive)))
except ImportError: pass

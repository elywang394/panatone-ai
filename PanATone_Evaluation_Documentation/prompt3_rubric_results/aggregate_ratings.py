import json, pathlib, zipfile, io, pandas as pd, numpy as np, hashlib
P=pathlib.Path('/mnt/data/p3work');out=P/'output';out.mkdir(exist_ok=True)
z=zipfile.ZipFile('/mnt/data/PanATone_Prompt3_No_API.zip');p='PanATone_Prompt3_No_API/';old=zipfile.ZipFile('/mnt/data/PanATone_Evaluation_Documentation_and_Materials_v3.zip');pr='PanATone_Evaluation_Documentation/'
def r(f):return pd.read_csv(io.BytesIO(z.read(p+f)))
def ro(f):return pd.read_csv(io.BytesIO(old.read(pr+f)))
a=r('BLIND_CAPTIONS.csv');t=r('BLIND_TARGETS.csv');ak=r('PRIVATE_blind_key.csv');tk=r('PRIVATE_target_key.csv');g=r('combined_generations.csv');ace=ro('prompt1_complete_results/alignment_ratings_all_300.csv').query('method=="ace4b"').copy();cur=a.merge(ak).query('method=="ace4b"');check=cur.merge(ace,on='id',suffixes=('_new','_old'));assert len(check)==100 and (check.caption_new==check.caption_old).all() and (check.user_statement_new==check.user_statement_old).all()
S=[f'S{i}' for i in range(1,6)];M=[f'M{i}' for i in range(1,7)];T=[f'T{i}' for i in range(1,6)];sample=json.loads((P/'sample.json').read_text());mapping={i['n']:i for i in sample};
sc=[]
for l in (P/'alignment.txt').read_text().splitlines():
 k,v,e,rev=l.split('|');n=int(k[:-1]);x=mapping[n];d=next(y for y in x['alignment'] if y['label']==k[-1]);row={'blind_id':d['blind_id'],'musical_fundamental_reversal':int(rev),'notes':'Direct ChatGPT text review; method key present in uploaded archive, opaque labels used in scoring view. Not independently blind.','rating_origin':'new_direct_review'}
 assert (v[1]!='-')==x['s2'],(k,v,x['s2'])
 for name,score,ev in zip(S+M,v,e.split(';')):row[name+'_score']=np.nan if score=='-' else int(score);row[name+'_evidence']=ev
 sc.append(row)
new=pd.DataFrame(sc).merge(a,on='blind_id',validate='one_to_one').merge(ak,on='blind_id',validate='one_to_one');new['semantic_score']=new[[s+'_score' for s in S]].mean(axis=1);new['musical_uncapped_score']=new[[s+'_score' for s in M]].mean(axis=1);new['musical_score']=np.where(new.musical_fundamental_reversal==1,new.musical_uncapped_score.clip(upper=2),new.musical_uncapped_score)
# reuse previous ACE scores verbatim, substitute current opaque id after exact verification
ace=ace.drop(columns=['blind_id']).merge(cur[['id','blind_id']],on='id',validate='one_to_one');ace['rating_origin']='reused_prompt1_identical_caption';new['caption_chars']=new.caption.fillna('').str.len();new['max512']=new.caption_chars.between(1,512);new['caption_present']=new.caption_chars.gt(0);new=new.merge(g[['id','category']],on='id',validate='many_to_one');all_a=pd.concat([new,ace],ignore_index=True);all_a.to_csv(out/'alignment_ratings_all_300.csv',index=False);ids=set(new.id);assert len(new)==2*len(ids);matched=all_a[all_a.id.isin(ids)].copy();matched.to_csv(out/'alignment_all_test_statements.csv',index=False)
tr=[]
for l in (P/'targets.txt').read_text().splitlines():
 k,v,e=l.split('|');n=int(k[:-2]);part={'c':'caption','e':'extraction'}[k[-2]];d=next(y for y in mapping[n]['targets'][part]['candidates'] if y['label']==k[-1]);row={'blind_id':d['blind_id'],'notes':'Direct ChatGPT reference comparison; equivalent musical choices accepted. Not independently blind.'}
 for name,score,ev in zip(T,v,e.split(';')):row[name+'_score']=int(score);row[name+'_evidence']=ev
 tr.append(row)
tr=pd.DataFrame(tr).merge(t,on='blind_id',validate='one_to_one').merge(tk,on=['blind_id','part'],validate='one_to_one').merge(g[['id','category']],on='id',validate='many_to_one');tr['target_score']=tr[[i+'_score' for i in T]].mean(axis=1);tr.to_csv(out/'target_ratings_all_400.csv',index=False)
assert len(tr)==4*len(ids)
# retain pending templates and never fill with proxy scores
for template,ratings,name in [('BLIND_ALIGNMENT_RATING_TEMPLATE.csv',all_a,'alignment_ratings_completed_template.csv'),('BLIND_TARGET_RATING_TEMPLATE.csv',tr,'target_ratings_completed_template.csv')]:
 orig=r(template); cols=[c for c in orig.columns if c!='blind_id'];orig=orig[['blind_id']].merge(ratings[['blind_id']+cols],on='blind_id',how='left',validate='one_to_one');orig.to_csv(out/name,index=False)
metrics=['semantic_score','musical_score']+[i+'_score' for i in S+M];summ=[]
for method,df in matched.groupby('method'):
 for m in metrics: summ.append({'scope':'all_test_statements','method':method,'metric':m,'n':df[m].count(),'mean':df[m].mean(),'sd':df[m].std()})
for m in metrics:summ.append({'scope':'all_reused_ace','method':'ace4b','metric':m,'n':ace[m].count(),'mean':ace[m].mean(),'sd':ace[m].std()})
pd.DataFrame(summ).to_csv(out/'alignment_summary.csv',index=False)
ts=[]
for (part,method),df in tr.groupby(['part','method']):
 for m in ['target_score']+[i+'_score' for i in T]:ts.append({'part':part,'method':method,'metric':m,'n':df[m].count(),'mean':df[m].mean(),'sd':df[m].std()})
pd.DataFrame(ts).to_csv(out/'target_summary.csv',index=False)
# matched comparison, 10k family resamples, pointwise and exploratory for the selected subset
rng=np.random.default_rng(20261202);pairs=[]
for df,parts,metrics_,methods in [(matched,[('caption',matched)],['semantic_score','musical_score'],['base_qwen','ace4b']),(tr,list(tr.groupby('part')),['target_score'],['base_qwen'])]:
 for part,sub in parts:
  for metric in metrics_:
   for baseline in methods:
    w=sub.pivot(index=['family','id'],columns='method',values=metric);w=w[['panatone',baseline]].dropna();d=w.panatone-w[baseline];groups=[v.to_numpy() for _,v in d.groupby(level=0)];n=len(groups);boot=np.array([np.concatenate([groups[i] for i in rng.integers(0,n,n)]).mean() for _ in range(10000)]);pairs.append(dict(part=part,metric=metric,baseline=baseline,n=len(d),families=n,panatone_mean=w.panatone.mean(),baseline_mean=w[baseline].mean(),difference=d.mean(),ci_low=np.quantile(boot,.025),ci_high=np.quantile(boot,.975),higher=(d>1e-10).sum(),equal=(abs(d)<=1e-10).sum(),lower=(d< -1e-10).sum()))
pd.DataFrame(pairs).to_csv(out/'rubric_paired_comparisons.csv',index=False)
# categorical summary only on reviewed subset
matched.groupby(['category','method'])[['semantic_score','musical_score']].agg(['mean','count']).to_csv(out/'alignment_by_category_reviewed.csv');tr.groupby(['category','part','method'])['target_score'].agg(['mean','count']).to_csv(out/'target_by_category_reviewed.csv')
# fully verified automatic comparisons
f1=r('01_reference_metric_paired.csv').query('metric.str.endswith("_f1")',engine='python').copy();f1['relative_gain_pct']=100*f1.difference/f1.baseline_mean;f1.to_csv(out/'automatic_f1_effects.csv',index=False)
compare=[]
for i,df in [(1,ro('prompt1_complete_results/reference_metrics_summary.csv')),(2,ro('prompt2_automatic_results/01_reference_metrics_summary.csv')),(3,r('01_reference_metrics_summary.csv'))]:
 for _,row in df.iterrows():compare.append({'prompt':i,'part':row.part,'method':row.method,**{k:row[k] for k in ['bert_f1_mean','rouge1_f1_mean','rouge2_f1_mean','rougeL_f1_mean']}})
compare=pd.DataFrame(compare);compare.to_csv(out/'all_three_reference_metrics.csv',index=False)
reli=[]
for i,df in [(1,ro('prompt1_complete_results/generation_summary.csv')),(2,ro('prompt2_automatic_results/generation_summary.csv')),(3,r('generation_summary.csv'))]:
 df=df.copy();df.insert(0,'prompt',i);reli.append(df)
pd.concat(reli,ignore_index=True).to_csv(out/'all_three_generation_reliability.csv',index=False)
status={'prompt':3,'automatic_generation_records':300,'automatic_reference_comparisons':400,'ace_alignment_reused':100,'new_alignment_rated':len(new),'new_alignment_expected':200,'target_rated':len(tr),'target_expected':400,'matched_reviewed_statements':len(ids),'expected_statements':100,'all_three_checks_complete':len(new)==200 and len(tr)==400,'sampling':'All 100 held-out statements; review order started with one statement per family then all remaining statements.','limitations':['No API or local model scores substituted for missing judgments.','Single chat judge; model key present; not independently blinded or human validated.','Reused ACE ratings not independent.','Family-cluster bootstrap intervals are pointwise and reflect test-family sampling, not judge reliability.','Text scores do not measure audio or listener outcomes.']};(out/'evaluation_status.json').write_text(json.dumps(status,indent=2));(out/'direct_alignment_judgments.txt').write_text((P/'alignment.txt').read_text());(out/'direct_target_judgments.txt').write_text((P/'targets.txt').read_text());pd.DataFrame([{'id':i,'reviewed':i in ids} for i in g.id]).to_csv(out/'review_coverage.csv',index=False)
print(pd.DataFrame(summ).query('metric in ["semantic_score","musical_score"]').to_string(index=False));print(pd.DataFrame(ts).query('metric=="target_score"').to_string(index=False));print(pd.DataFrame(pairs).to_string(index=False));print(compare.to_string(index=False));print(status)

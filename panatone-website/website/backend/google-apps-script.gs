/**
 * PanATone listening-test backend (Google Apps Script).
 *
 * Stores each vote as a row in this spreadsheet's "votes" sheet and serves
 * aggregate counts to the website. Raw rows are never returned to visitors;
 * only per-set totals are.
 *
 * Setup: see backend/README.md.
 */

const SHEET_NAME = 'votes';
const HEADERS = ['server_ts', 'session_id', 'set_id', 'choice',
                 'a_is_pipeline', 'chosen_position', 'client_ts', 'schema'];

// Only these set ids are accepted. Keep in sync with website/assets/sets.js.
// (Set to [] to accept any id made of letters, digits, "-" and "_".)
const ALLOWED_SETS = ['cutecats', 'disco', 'jinglebells', 'lofi2',
                      'mistletoe', 'poppin', 'rock', 'spooky'];

const MAX_BODY_CHARS = 2000;

/** Receive a vote. One row per (session_id, set_id); a repeat overwrites. */
function doPost(e) {
  const lock = LockService.getScriptLock();
  try {
    lock.waitLock(15000);
    const raw = (e && e.postData && e.postData.contents) || '';
    if (raw.length > MAX_BODY_CHARS) return json_({ ok: false, error: 'too large' });
    const rec = validate_(JSON.parse(raw));
    if (!rec) return json_({ ok: false, error: 'invalid vote' });
    upsertVote_(getSheet_(), rec);
    return json_({ ok: true });
  } catch (err) {
    return json_({ ok: false, error: String(err) });
  } finally {
    try { lock.releaseLock(); } catch (ignored) {}
  }
}

/** Return per-set counts: { ok, aggregate: { setId: {pipeline, ace} }, total, updated }.
 *  Also: ?action=status (which sheet am I writing to?) and ?session=<id> (that visitor's votes). */
function doGet(e) {
  const params = (e && e.parameter) || {};
  const action = params.action || 'aggregate';
  const sheet = getSheet_();
  const values = sheet.getDataRange().getValues();
  if (action === 'aggregate') {
    // Optional ?session=<id> also returns that visitor's own votes ("mine"), so the
    // website can check that a vote it sent was really saved.
    const out = Object.assign({ ok: true }, aggregate_(values));
    if (params.session) out.mine = votesFor_(values, String(params.session));
    return json_(out);
  }
  if (action === 'status') {
    // For troubleshooting: which spreadsheet and tab is this script writing to?
    return json_({ ok: true, spreadsheet: sheet.getParent().getName(), tab: sheet.getName(),
                   voteRows: Math.max(0, values.length - 1) });
  }
  return json_({ ok: false, error: 'unknown action' });
}

/* ---------------- helpers (pure where possible, so they are testable) ---------------- */

function validate_(d) {
  if (!d || typeof d !== 'object') return null;
  const session = String(d.session_id || '');
  const setId = String(d.set_id || '');
  if (!/^[A-Za-z0-9-]{8,64}$/.test(session)) return null;
  if (ALLOWED_SETS.length ? ALLOWED_SETS.indexOf(setId) === -1
                          : !/^[A-Za-z0-9_-]{1,40}$/.test(setId)) return null;
  if (d.choice !== 'pipeline' && d.choice !== 'ace') return null;
  if (d.chosen_position !== 'A' && d.chosen_position !== 'B') return null;
  return {
    session_id: session,
    set_id: setId,
    choice: d.choice,
    a_is_pipeline: d.a_is_pipeline === true,
    chosen_position: d.chosen_position,
    client_ts: String(d.client_ts || '').slice(0, 40),
    schema: Number(d.schema) || 1
  };
}

function rowFor_(rec) {
  return [new Date().toISOString(), rec.session_id, rec.set_id, rec.choice,
          rec.a_is_pipeline, rec.chosen_position, rec.client_ts, rec.schema];
}

function upsertVote_(sheet, rec) {
  const values = sheet.getDataRange().getValues();
  for (let i = 1; i < values.length; i++) {            // row 0 is the header
    if (values[i][1] === rec.session_id && values[i][2] === rec.set_id) {
      sheet.getRange(i + 1, 1, 1, HEADERS.length).setValues([rowFor_(rec)]);
      return 'updated';
    }
  }
  sheet.appendRow(rowFor_(rec));
  return 'added';
}

function aggregate_(values) {
  const aggregate = {};
  let total = 0;
  for (let i = 1; i < values.length; i++) {
    const setId = values[i][2];
    const choice = values[i][3];
    if (choice !== 'pipeline' && choice !== 'ace') continue;
    if (!aggregate[setId]) aggregate[setId] = { pipeline: 0, ace: 0 };
    aggregate[setId][choice] += 1;
    total += 1;
  }
  return { aggregate: aggregate, total: total, updated: new Date().toISOString() };
}

function votesFor_(values, sessionId) {
  const mine = {};
  for (let i = 1; i < values.length; i++) {
    if (values[i][1] === sessionId) mine[values[i][2]] = values[i][3];
  }
  return mine;
}

// If this script was NOT created from the sheet's Extensions > Apps Script menu,
// it isn't attached to a sheet. Paste the sheet's ID here (the long string in its
// URL between /d/ and /edit) and redeploy.
const SPREADSHEET_ID = '';

function getSheet_() {
  const ss = SPREADSHEET_ID ? SpreadsheetApp.openById(SPREADSHEET_ID)
                            : SpreadsheetApp.getActiveSpreadsheet();
  let sh = ss.getSheetByName(SHEET_NAME);
  if (!sh) sh = ss.insertSheet(SHEET_NAME);
  if (sh.getLastRow() === 0) sh.appendRow(HEADERS);
  return sh;
}

function json_(obj) {
  return ContentService.createTextOutput(JSON.stringify(obj))
    .setMimeType(ContentService.MimeType.JSON);
}

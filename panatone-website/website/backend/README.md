# Vote collection backend (Google Apps Script)

Collects listening-test votes into a Google Sheet. Free, no server to run.
Visitors can only read per-set **totals**; raw rows stay private in your sheet.

## Setup (about 10 minutes)

1. Create a new Google Sheet (name it e.g. *PanATone votes*).
2. In the sheet: **Extensions → Apps Script**. Delete the starter code and paste in the
   contents of [`google-apps-script.gs`](google-apps-script.gs). Save.
3. **Deploy → New deployment → ⚙ Select type → Web app**, then set:
   - *Execute as:* **Me**
   - *Who has access:* **Anyone**
4. Click **Deploy**, approve the permissions prompt, and copy the **Web app URL**
   (it ends in `/exec`).
5. Paste that URL into `ENDPOINT` in [`../assets/settings.js`](../assets/settings.js),
   re-render or republish the site.

A `votes` sheet with a header row is created automatically on the first request.

## Test it before sharing the link

1. Open the web-app URL in a browser with `?action=aggregate` added. You should see
   `{"ok":true,"aggregate":{},"total":0,...}`.
2. Open your site, vote on one set, and check that a row appears in the `votes` sheet and
   that the bars show 1 response.

If a vote doesn't appear: confirm access is **Anyone**, and that the URL ends in `/exec`
(not `/dev`).

## Changing the script later

Apps Script web apps are versioned. After editing the code, use
**Deploy → Manage deployments → ✏ Edit → Version: New version → Deploy**. Pasting new code
without redeploying changes nothing for visitors.

## Columns in the `votes` sheet

`server_ts, session_id, set_id, choice, a_is_pipeline, chosen_position, client_ts, schema`

- `choice` is `pipeline` or `ace`, i.e. which system the visitor judged closer.
- `a_is_pipeline` records the random A/B order that visitor saw. Because the order is random per
  visitor and set, you can check for position bias (do people favor "A" regardless?).
- One row per `(session_id, set_id)`; a repeat from the same browser overwrites the earlier row.

## Limits worth knowing

- Anyone who finds the URL can submit votes, so this is fine for a class project but not
  tamper-proof. `session_id` is random and browser-generated, so one person can vote more than once
  from different browsers or after clearing site data.
- Only the owner of the sheet can see individual rows.
- Keep `ALLOWED_SETS` in the script in sync with `assets/sets.js` when you add sets.

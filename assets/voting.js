/*
 * PanATone listening test.
 *
 * Data you can access (browser console or other scripts):
 *   window.PanAToneVotes        this browser's votes, keyed by set id
 *   window.PanATone.records()   the same votes as an array of flat records
 *   window.PanATone.aggregate   community counts per set: {set: {pipeline, ace}}
 *   window.PanATone.exportCSV() / exportJSON()   download this browser's votes
 *
 * Shared data across all visitors lives in the Google Sheet written by
 * backend/google-apps-script.gs (see backend/README.md).
 *
 * Each vote record:
 *   { schema, session_id, set_id, choice: "pipeline"|"ace",
 *     a_is_pipeline: bool, chosen_position: "A"|"B", client_ts: ISO string }
 */
(function () {
  "use strict";

  // A typo in assets/settings.js (missing quote or comma, curly quotes pasted from
  // Docs/Word, ...) stops that file from running, so window.PANATONE_SETTINGS is
  // never defined. Detect that so the banner can say so instead of silently
  // behaving like an empty ENDPOINT.
  var SETTINGS_LOADED = !!window.PANATONE_SETTINGS && typeof window.PANATONE_SETTINGS === "object";
  var SETTINGS = SETTINGS_LOADED ? window.PANATONE_SETTINGS : {};
  var SETS = window.PANATONE_SETS || [];
  var CONTENT = window.PANATONE_CONTENT || "audio/content.mp3";
  var RAW_ENDPOINT = String(SETTINGS.ENDPOINT || "").trim();
  var ENDPOINT_VALID = /^https:\/\//i.test(RAW_ENDPOINT);
  var ENDPOINT = ENDPOINT_VALID ? RAW_ENDPOINT : "";
  var BLIND = SETTINGS.BLIND !== false;
  // "" (all good), "nosettings", "emptyendpoint" or "badendpoint"
  var SETUP_PROBLEM = !SETTINGS_LOADED ? "nosettings"
    : !RAW_ENDPOINT ? "emptyendpoint"
    : !ENDPOINT_VALID ? "badendpoint" : "";
  if (SETUP_PROBLEM && window.console && console.warn) {
    console.warn("[PanATone] listening test is in demo mode: " + SETUP_PROBLEM +
      " (see assets/settings.js). Run PanATone.setup in the console for details.");
  }
  var SCHEMA = 1;

  var KEYS = {
    votes: "panatone.votes.v1",
    order: "panatone.order.v1",
    session: "panatone.session.v1",
    pending: "panatone.pending.v1"
  };

  /* ---------- storage (works even if localStorage is blocked) ---------- */
  function load(key, fallback) {
    try {
      var raw = window.localStorage.getItem(key);
      return raw ? JSON.parse(raw) : fallback;
    } catch (e) { return fallback; }
  }
  function save(key, value) {
    try { window.localStorage.setItem(key, JSON.stringify(value)); return true; }
    catch (e) { return false; }
  }
  function uuid() {
    if (window.crypto && window.crypto.randomUUID) return window.crypto.randomUUID();
    return "xxxxxxxx-xxxx-4xxx-yxxx-xxxxxxxxxxxx".replace(/[xy]/g, function (c) {
      var r = Math.random() * 16 | 0;
      return (c === "x" ? r : (r & 3 | 8)).toString(16);
    });
  }

  /* ---------- state ---------- */
  var votes = load(KEYS.votes, {});       // exposed live as window.PanAToneVotes
  var order = load(KEYS.order, {});       // set id -> true when "Audio A" is the pipeline
  var sessionId = load(KEYS.session, null);
  if (!sessionId) { sessionId = uuid(); save(KEYS.session, sessionId); }
  var aggregate = {};                     // set id -> {pipeline: n, ace: n}
  var mode = ENDPOINT ? "connecting" : "local";   // local | connecting | remote | offline
  var ui = {};                            // set id -> {card, ...}
  var confirmed = {};                     // set id -> true/false once the server has told us what it holds
  var resent = {};                        // set id -> true once we've re-sent an unconfirmed vote this page load

  function setById(id) {
    for (var i = 0; i < SETS.length; i++) if (SETS[i].id === id) return SETS[i];
    return null;
  }
  function aIsPipeline(setId) {
    if (!BLIND) return true;              // not blind: A is always the pipeline
    if (typeof order[setId] !== "boolean") {
      order[setId] = Math.random() < 0.5;
      save(KEYS.order, order);
    }
    return order[setId];
  }

  /* ---------- aggregates ---------- */
  function localAggregate() {
    var agg = {};
    Object.keys(votes).forEach(function (id) {
      agg[id] = agg[id] || { pipeline: 0, ace: 0 };
      agg[id][votes[id].choice] += 1;
    });
    return agg;
  }
  function ensureOwnVotesCounted() {
    // The shared sheet can lag by a moment; never show less than our own vote.
    Object.keys(votes).forEach(function (id) {
      var c = votes[id].choice;
      aggregate[id] = aggregate[id] || { pipeline: 0, ace: 0 };
      if ((aggregate[id][c] || 0) < 1) aggregate[id][c] = 1;
    });
  }
  function loadAggregate() {
    if (!ENDPOINT) {
      aggregate = localAggregate();
      mode = "local";
      return Promise.resolve();
    }
    var url = ENDPOINT + (ENDPOINT.indexOf("?") > -1 ? "&" : "?") +
      "action=aggregate&session=" + encodeURIComponent(sessionId) + "&t=" + Date.now();
    return fetch(url)
      .then(function (r) { return r.json(); })
      .then(function (j) {
        if (!j || !j.ok || typeof j.aggregate !== "object") throw new Error("bad response");
        aggregate = j.aggregate;
        mode = "remote";
        // Newer backends also report which of THIS visitor's votes they hold, so we
        // can tell a vote that was actually saved from one that was silently lost.
        if (j.mine && typeof j.mine === "object") {
          Object.keys(votes).forEach(function (id) {
            confirmed[id] = j.mine[id] === votes[id].choice;
          });
        }
      })
      .catch(function () {
        aggregate = localAggregate();
        mode = "offline";
      })
      .then(ensureOwnVotesCounted);
  }

  /* ---------- sending votes ---------- */
  function post(record) {
    // text/plain avoids a CORS preflight, which Apps Script cannot answer.
    return fetch(ENDPOINT, {
      method: "POST",
      mode: "no-cors",
      headers: { "Content-Type": "text/plain;charset=utf-8" },
      body: JSON.stringify(record)
    }).then(function () { return true; }, function () { return false; });
  }
  function queuePending(record) {
    var p = load(KEYS.pending, []);
    p.push(record);
    save(KEYS.pending, p);
  }
  function flushPending() {
    if (!ENDPOINT) return Promise.resolve();
    var p = load(KEYS.pending, []);
    if (!p.length) return Promise.resolve();
    save(KEYS.pending, []);
    return Promise.all(p.map(function (rec) {
      return post(rec).then(function (ok) { if (!ok) queuePending(rec); });
    }));
  }

  function refreshAllResults() {
    SETS.forEach(function (s) {
      if (votes[s.id] && ui[s.id]) {
        showResult(s, ui[s.id].card, ui[s.id].result, votes[s.id], aIsPipeline(s.id));
      }
    });
    updateSummary();
  }
  // Re-send any vote the server says it doesn't have (once per page load). The
  // backend keeps one row per (session, set), so re-sending can't create duplicates.
  function resendUnconfirmed() {
    var todo = Object.keys(votes).filter(function (id) {
      return confirmed[id] === false && !resent[id] && setById(id);
    });
    if (!todo.length) return Promise.resolve();
    return Promise.all(todo.map(function (id) {
      resent[id] = true;
      return post(votes[id]).then(function (ok) { if (!ok) queuePending(votes[id]); });
    })).then(function () {
      return new Promise(function (r) { window.setTimeout(r, 2000); });
    }).then(loadAggregate).then(refreshAllResults);
  }

  /* ---------- tiny DOM helper ---------- */
  function el(tag, attrs, kids) {
    var n = document.createElement(tag);
    Object.keys(attrs || {}).forEach(function (k) {
      if (k === "class") n.className = attrs[k];
      else if (k === "text") n.textContent = attrs[k];
      else if (attrs[k] === true) n.setAttribute(k, "");
      else if (attrs[k] !== false && attrs[k] != null) n.setAttribute(k, attrs[k]);
    });
    (kids || []).forEach(function (c) {
      if (c == null) return;
      n.appendChild(typeof c === "string" ? document.createTextNode(c) : c);
    });
    return n;
  }
  function pct(n, total) { return total ? Math.round(100 * n / total) : 0; }
  function plural(n, one, many) { return n + " " + (n === 1 ? one : many); }

  function bar(label, count, total, cls) {
    var p = pct(count, total);
    var fill = el("div", { class: "vbar-fill " + cls });
    var track = el("div", {
      class: "vbar-track", role: "progressbar", "aria-valuemin": "0", "aria-valuemax": "100",
      "aria-valuenow": String(p), "aria-label": label + " " + p + " percent"
    }, [fill]);
    var node = el("div", { class: "vbar" }, [
      el("div", { class: "vbar-head" }, [
        el("span", { class: "vbar-label", text: label }),
        el("span", { class: "vbar-value", text: p + "% (" + count + ")" })
      ]),
      track
    ]);
    // animate from zero
    fill.style.width = "0%";
    window.requestAnimationFrame(function () {
      window.requestAnimationFrame(function () { fill.style.width = p + "%"; });
    });
    return node;
  }

  /* ---------- audio ---------- */
  var allAudio = [];
  function audioEl(src, label) {
    var a = el("audio", { controls: true, preload: "metadata", src: src, "aria-label": label });
    a.addEventListener("play", function () {
      allAudio.forEach(function (o) { if (o !== a) o.pause(); });
    });
    allAudio.push(a);
    return a;
  }
  function clipBox(labelText, src, extraClass) {
    var label = el("div", { class: "clip-label", text: labelText });
    var box = el("div", { class: "clip " + (extraClass || "") }, [label, audioEl(src, labelText)]);
    box._label = label;
    return box;
  }

  /* ---------- one set ---------- */
  function renderSet(set, index) {
    var aPipe = aIsPipeline(set.id);
    var aSrc = aPipe ? set.pipeline : set.ace;
    var bSrc = aPipe ? set.ace : set.pipeline;

    var labA = BLIND ? "Audio A" : "Our Pipeline";
    var labB = BLIND ? "Audio B" : "ACE";

    var clipContent = clipBox("Content (the song)", CONTENT);
    var clipStyle = clipBox("Style (the target)", set.style, "clip-style");
    var clipA = clipBox(labA, aSrc);
    var clipB = clipBox(labB, bSrc);

    var btnA = el("button", { type: "button", class: "vote-btn" }, [BLIND ? "A is closer" : "Our Pipeline is closer"]);
    var btnB = el("button", { type: "button", class: "vote-btn" }, [BLIND ? "B is closer" : "ACE is closer"]);
    var result = el("div", { class: "vote-result", "aria-live": "polite" });
    result.hidden = true;

    var card = el("section", { class: "vote-card", id: "set-" + set.id }, [
      el("h3", { class: "vote-card-title" }, [
        el("span", { class: "vote-card-num", text: String(index + 1) }),
        " " + set.label + " style"
      ]),
      el("div", { class: "clips-top" }, [clipContent, clipStyle]),
      el("div", { class: "clips-ab" }, [clipA, clipB]),
      el("p", { class: "vote-question", text: "Which one sounds closer in style to the Style clip?" }),
      el("div", { class: "vote-buttons" }, [btnA, btnB]),
      result
    ]);

    function choose(position) {
      if (votes[set.id]) return;
      var pipelineChosen = (position === "A") === aPipe;
      var record = {
        schema: SCHEMA,
        session_id: sessionId,
        set_id: set.id,
        choice: pipelineChosen ? "pipeline" : "ace",
        a_is_pipeline: aPipe,
        chosen_position: position,
        client_ts: new Date().toISOString()
      };
      votes[set.id] = record;
      save(KEYS.votes, votes);

      // optimistic update, then reconcile with the shared sheet
      aggregate[set.id] = aggregate[set.id] || { pipeline: 0, ace: 0 };
      aggregate[set.id][record.choice] += 1;
      showResult(set, card, result, record, aPipe);
      updateSummary();

      if (ENDPOINT) {
        post(record).then(function (ok) {
          if (!ok) { queuePending(record); return; }
          window.setTimeout(function () {
            loadAggregate().then(function () {
              showResult(set, card, result, record, aPipe);
              updateSummary();
              return resendUnconfirmed();
            });
          }, 1500);
        });
      }
    }
    btnA.addEventListener("click", function () { choose("A"); });
    btnB.addEventListener("click", function () { choose("B"); });

    ui[set.id] = { card: card, btnA: btnA, btnB: btnB, clipA: clipA, clipB: clipB, result: result };
    if (votes[set.id]) showResult(set, card, result, votes[set.id], aPipe);
    return card;
  }

  function verdictName(v) { return v === "pipeline" ? "Pipeline" : v === "ace" ? "ACE" : "tie"; }

  function showResult(set, card, result, record, aPipe) {
    var u = ui[set.id] || {};
    if (u.btnA) { u.btnA.disabled = true; u.btnB.disabled = true; }
    var chosenBtn = record.chosen_position === "A" ? u.btnA : u.btnB;
    if (chosenBtn) chosenBtn.classList.add("is-chosen");

    // reveal which clip was which
    if (u.clipA) {
      u.clipA._label.textContent = "Audio A: " + (aPipe ? "Our Pipeline" : "ACE");
      u.clipB._label.textContent = "Audio B: " + (aPipe ? "ACE" : "Our Pipeline");
    }

    var agg = aggregate[set.id] || { pipeline: 0, ace: 0 };
    var total = agg.pipeline + agg.ace;
    var mine = record.choice === "pipeline" ? "Our Pipeline" : "ACE";

    var verdictText;
    if (total <= 1) {
      verdictText = "You're the first response for this set.";
    } else if (agg.pipeline === agg.ace) {
      verdictText = "Responses are evenly split so far.";
    } else {
      var majority = agg.pipeline > agg.ace ? "pipeline" : "ace";
      verdictText = majority === record.choice
        ? "You sided with the majority."
        : "You chose differently from the majority.";
    }

    var m = set.metrics || {};
    var metricLine = null;
    if (m.clap) {
      metricLine = el("p", { class: "vote-metrics" }, [
        el("strong", { text: "Automatic metrics: " }),
        (m.pipelineWins >= 2 ? "Pipeline" : "ACE") + " closer on " +
          (m.pipelineWins >= 2 ? m.pipelineWins : 3 - m.pipelineWins) + " of 3 (CLAP → " +
          verdictName(m.clap.winner) + ", Harmony → " + verdictName(m.harmony.winner) +
          ", Minor-ness gap → " + verdictName(m.minor.winner) + ")."
      ]);
    }

    while (result.firstChild) result.removeChild(result.firstChild);
    result.appendChild(el("p", { class: "vote-you" }, [
      el("strong", { text: "You chose: " }), mine + ". ", verdictText
    ]));
    result.appendChild(bar("Our Pipeline", agg.pipeline, total, "vbar-pipeline"));
    result.appendChild(bar("ACE", agg.ace, total, "vbar-ace"));
    result.appendChild(el("p", { class: "vote-total", text: plural(total, "response", "responses") +
      (mode === "local" ? " (this browser only)" : "") }));
    if (mode === "remote" && confirmed[set.id] === false) {
      result.appendChild(el("p", { class: "vote-warn", text:
        "We couldn't confirm that your vote reached the shared sheet. It's saved in this browser and is being re-sent." }));
    }
    if (metricLine) result.appendChild(metricLine);
    result.hidden = false;
  }

  /* ---------- summary + banner + developer panel ---------- */
  var summaryBox, bannerBox;

  function updateBanner() {
    if (!bannerBox) return;
    var text = "";
    if (mode === "local") {
      if (SETUP_PROBLEM === "nosettings") {
        text = "Demo mode: the settings file (assets/settings.js) didn't load or has a typo, so no shared backend is connected. Votes are saved only in this browser.";
      } else if (SETUP_PROBLEM === "badendpoint") {
        text = "Demo mode: ENDPOINT in assets/settings.js doesn't look like a web address (it should start with https://), so no shared backend is connected. Votes are saved only in this browser.";
      } else {
        text = "Demo mode: ENDPOINT in assets/settings.js is empty, so no shared backend is connected. Votes are saved only in this browser and the bars show only your own votes.";
      }
    } else if (mode === "offline") {
      text = "Couldn't reach the shared vote counter. Your votes are saved in this browser and will be sent when it's reachable.";
    } else if (mode === "connecting") {
      text = "Connecting to the shared vote counter…";
    }
    bannerBox.textContent = text;
    bannerBox.hidden = !text;
    bannerBox.className = "vote-banner" + (mode === "offline" ? " is-warn" : "");
  }

  function updateSummary() {
    updateBanner();
    if (!summaryBox) return;
    var done = Object.keys(votes).filter(function (id) { return setById(id); });
    while (summaryBox.firstChild) summaryBox.removeChild(summaryBox.firstChild);
    summaryBox.appendChild(el("p", { class: "vote-progress" }, [
      el("strong", { text: done.length + " of " + SETS.length }),
      " sets completed"
    ]));
    if (!done.length) return;

    var mineP = 0, mineA = 0, comP = 0, comA = 0;
    done.forEach(function (id) {
      if (votes[id].choice === "pipeline") mineP++; else mineA++;
      var g = aggregate[id] || { pipeline: 0, ace: 0 };
      comP += g.pipeline; comA += g.ace;
    });
    var comTot = comP + comA;
    summaryBox.appendChild(el("p", { class: "vote-mine",
      text: "Your votes: Our Pipeline " + mineP + ", ACE " + mineA + "." }));
    summaryBox.appendChild(el("p", { class: "vote-community-title",
      text: "All responses on the sets you've voted on" }));
    summaryBox.appendChild(bar("Our Pipeline", comP, comTot, "vbar-pipeline"));
    summaryBox.appendChild(bar("ACE", comA, comTot, "vbar-ace"));
    summaryBox.appendChild(el("p", { class: "vote-total",
      text: plural(comTot, "response", "responses") + " across " + plural(done.length, "set", "sets") +
        (mode === "local" ? " (this browser only)" : "") }));
  }

  /* ---------- exports (for the team) ---------- */
  var FIELDS = ["schema", "session_id", "set_id", "choice", "a_is_pipeline", "chosen_position", "client_ts"];
  function records() {
    return Object.keys(votes).map(function (k) { return votes[k]; });
  }
  function toCSV() {
    var rows = [FIELDS.join(",")];
    records().forEach(function (r) {
      rows.push(FIELDS.map(function (f) {
        var v = r[f] == null ? "" : String(r[f]);
        return /[",\n]/.test(v) ? '"' + v.replace(/"/g, '""') + '"' : v;
      }).join(","));
    });
    return rows.join("\n") + "\n";
  }
  function download(name, mime, text) {
    var blob = new Blob([text], { type: mime });
    var a = el("a", { href: URL.createObjectURL(blob), download: name });
    document.body.appendChild(a);
    a.click();
    document.body.removeChild(a);
  }
  function resetLocal() {
    Object.keys(votes).forEach(function (k) { delete votes[k]; });
    save(KEYS.votes, votes);
    window.location.reload();
  }

  function devPanel() {
    var b1 = el("button", { type: "button", class: "dev-btn" }, ["Download my votes (CSV)"]);
    var b2 = el("button", { type: "button", class: "dev-btn" }, ["Download my votes (JSON)"]);
    var b3 = el("button", { type: "button", class: "dev-btn" }, ["Clear my votes in this browser"]);
    b1.addEventListener("click", function () { download("panatone_my_votes.csv", "text/csv", toCSV()); });
    b2.addEventListener("click", function () {
      download("panatone_my_votes.json", "application/json", JSON.stringify(records(), null, 2));
    });
    b3.addEventListener("click", resetLocal);
    return el("details", { class: "vote-dev" }, [
      el("summary", { text: "Data (for the project team)" }),
      el("p", {}, [
        "Votes are anonymous: a random session id, the set, the choice, and a timestamp. ",
        "This browser's votes are available in the console as ",
        el("code", { text: "window.PanAToneVotes" }),
        ". ",
        ENDPOINT
          ? "All responses are collected in the project's Google Sheet."
          : "No backend is configured yet, so nothing is collected centrally."
      ]),
      el("div", { class: "dev-buttons" }, [b1, b2, b3]),
      el("p", { class: "dev-note", text: "Clearing votes here does not remove anything already sent to the shared sheet." })
    ]);
  }

  /* ---------- boot ---------- */
  function init() {
    var root = document.getElementById("panatone-listening-test");
    if (!root) return;
    aggregate = localAggregate();   // start from our own votes; remote counts replace this
    if (!SETS.length) {
      root.appendChild(el("p", { text: "No audio sets are configured." }));
      return;
    }
    bannerBox = el("div", { class: "vote-banner", role: "status" });
    summaryBox = el("div", { class: "vote-summary" });
    root.appendChild(bannerBox);
    root.appendChild(summaryBox);
    SETS.forEach(function (s, i) { root.appendChild(renderSet(s, i)); });
    root.appendChild(devPanel());
    updateSummary();

    flushPending()
      .then(loadAggregate)
      .then(function () {
        refreshAllResults();
        return resendUnconfirmed();   // e.g. votes cast while the backend was misconfigured
      });
  }

  /* ---------- public API ---------- */
  window.PanAToneVotes = votes;
  window.PanATone = {
    sessionId: sessionId,
    blind: BLIND,
    setup: { settingsLoaded: SETTINGS_LOADED, endpoint: RAW_ENDPOINT, endpointValid: ENDPOINT_VALID, problem: SETUP_PROBLEM || "none" },
    get mode() { return mode; },
    get aggregate() { return aggregate; },
    votes: votes,
    records: records,
    exportCSV: function () { download("panatone_my_votes.csv", "text/csv", toCSV()); },
    exportJSON: function () {
      download("panatone_my_votes.json", "application/json", JSON.stringify(records(), null, 2));
    },
    refresh: function () { return loadAggregate().then(updateSummary); },
    reset: resetLocal
  };

  if (document.readyState === "loading") document.addEventListener("DOMContentLoaded", init);
  else init();
})();

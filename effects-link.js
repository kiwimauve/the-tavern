/* The Tavern — active effects (Bless, Haste, Hex...) shared by the character sheet, the Combat Tracker and the Game Table.
   A creature of the DM keeps  eff: [{i id, n name, l rounds left | e end time in ms, c concentration, b who cast it}]
   Creature linked with a sheet: efl = "<game>/<player>". Its sheet decides: eff is a copy of what the sheet sends, and what the DM does waits in
   fxq = [{k number, add:{n,du,q,c,b}} or {k, del:id}] until the sheet answers with the last number it did (fk).
   {k, ini:1} in that queue asks the player to roll initiative: iq = its number, until a roll made after it comes back (ini.q).
   Other creatures: eff is changed at once, and rounds count down at the start of that creature's turn. */
(function () {
  "use strict";
  // name, unit, how many, Concentration
  var COMMON = [["Aid", "hour", 8], ["Bane", "min", 1, 1], ["Bardic Inspiration", "hour", 1], ["Barkskin", "hour", 1], ["Bless", "min", 1, 1], ["Death Ward", "hour", 8], ["Enlarge", "min", 1, 1], ["Faerie Fire", "min", 1, 1], ["Fly", "min", 10, 1],
    ["Freedom of Movement", "hour", 1], ["Guidance", "min", 1, 1], ["Haste", "min", 1, 1], ["Heroism", "min", 1, 1], ["Hex", "hour", 1, 1], ["Hunter's Mark", "hour", 1, 1], ["Invisibility", "hour", 1, 1], ["Mage Armor", "hour", 8], ["Magic Weapon", "hour", 1],
    ["Protection from Energy", "hour", 1, 1], ["Rage", "min", 10], ["Reduce", "min", 1, 1], ["Sanctuary", "min", 1], ["Shield (spell)", "round", 1], ["Shield of Faith", "min", 10, 1], ["Slow", "min", 1, 1], ["Stoneskin", "hour", 1, 1]];
  var DUR = [["round|1", "1 round"], ["min|1", "1 minute"], ["min|10", "10 minutes"], ["hour|1", "1 hour"], ["hour|8", "8 hours"], ["none|1", "Until removed"]];
  var esc = function (s) { return String(s == null ? "" : s).replace(/[&<>"']/g, function (c) { return { "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[c]; }); };
  var num = function (v) { v = Number(v); return isFinite(v) ? v : 0; };
  var rounds = function (du, q) { q = Math.max(1, num(q) || 1); return du === "round" ? q : du === "min" ? q * 10 : du === "hour" ? q * 600 : 0; };
  function roundsTxt(r) { if (r <= 10) return r + " round" + (r === 1 ? "" : "s"); var m = Math.ceil(r / 10); return m <= 90 ? m + " min" : Math.ceil(m / 60) + " h"; }
  function endTxt(e) { var s = Math.ceil((e - Date.now()) / 1000); if (s <= 0) return "time's up"; if (s < 60) return Math.ceil(s / 5) * 5 + " s"; var m = Math.ceil(s / 60); return m <= 90 ? m + " min" : Math.ceil(m / 60) + " h"; }
  var left = function (x) { return x.e ? endTxt(x.e) : x.l ? roundsTxt(x.l) : ""; };
  var uid = function () { return Math.random().toString(36).slice(2, 9); };
  var same = function (a, b) { return String(a).toLowerCase() === String(b).toLowerCase(); };
  function queue(c, o) { var q = c.fxq = (c.fxq || []).slice(-15), k = Math.max(Date.now(), num(c.fxk) + 1); c.fxk = k; q.push(Object.assign({ k: k }, o)); }
  function add(c, x) {
    x = { n: String(x.n || "").trim().slice(0, 32), du: x.du, q: Math.max(1, num(x.q) || 1), c: x.c ? 1 : 0, b: String(x.b || "").trim().slice(0, 24) }; if (!x.n) return;
    if (c.efl) { queue(c, { add: x }); return; }
    var l = rounds(x.du, x.q), o = { i: uid(), n: x.n }; if (l) o.l = l; if (x.c) o.c = 1; if (x.b) o.b = x.b;
    c.eff = (c.eff || []).filter(function (e) { return !same(e.n, x.n); }).concat(o).slice(-12);
  }
  // id: of an effect, or "k<number>" for one that is still waiting to be sent
  function del(c, id) {
    if (/^k\d+$/.test(id)) { c.fxq = (c.fxq || []).filter(function (q) { return "k" + q.k !== id; }); return; }
    if (c.efl) { if (!(c.fxq || []).some(function (q) { return q.del === id; })) queue(c, { del: id }); }
    else c.eff = (c.eff || []).filter(function (e) { return e.i !== id; });
  }
  /* the DM asks for a saving throw: {k, sv:{ab,dc,c:[conditions],src}}. The sheet answers with svr = [{k, ok, t total}] */
  function askSave(c, o) { if (!c.efl) return 0; queue(c, { sv: o }); return c.fxk; }
  function dropAsk(c, k) { var n = (c.fxq || []).length; c.fxq = (c.fxq || []).filter(function (q) { return q.k !== k; }); return c.fxq.length !== n; }
  // the DM decided without waiting: the question goes away on the sheet
  function noAsk(c, k) { dropAsk(c, k); if (c.efl) queue(c, { svx: k }); /* always: it may be gone already, with the answer still on its way */ }
  // the DM asks for an initiative roll; a roll older than the last request does not count
  function askIni(c) { if (!c.efl) return false; c.fxq = (c.fxq || []).filter(function (q) { return !q.ini; }); queue(c, { ini: 1 }); c.iq = c.fxk; return true; }
  function stopIni(c) { if (!c.iq) return; delete c.iq; c.fxq = (c.fxq || []).filter(function (q) { return !q.ini; }); }
  var iniOk = function (c, ini) { return !c.iq || num(ini.q) >= c.iq; };
  function view(c) {
    var q = c.efl ? c.fxq || [] : [], gone = q.filter(function (x) { return x.del; }).map(function (x) { return x.del; });
    return (c.eff || []).filter(function (e) { return gone.indexOf(e.i) < 0; }).map(function (e) { return { i: e.i, n: e.n, t: left(e), e: e.e || 0, c: !!e.c, b: e.b || "" }; })
      .concat(q.filter(function (x) { return x.add; }).map(function (x) { return { i: "k" + x.k, n: x.add.n, t: "sending…", e: 0, c: !!x.add.c, b: x.add.b, wait: true }; }));
  }
  // start of this creature's turn: one round less. Gives the names of what ended
  function tick(c) { if (c.efl || !c.eff) return []; var out = []; c.eff = c.eff.filter(function (e) { if (!e.l) return true; e.l--; if (e.l > 0) return true; out.push(e.n); return false; }); return out; }
  // what the sheet sent (s) goes in its creature (c). key = "<game>/<player>". True when something changed
  function take(c, s, key) {
    if (!Array.isArray(s.eff)) return false; var ch = false, L = s.eff;
    if (c.efl !== key) { var own = c.efl ? [] : c.eff || []; c.efl = key; c.fxq = []; ch = true; // just linked: what the DM had put on the creature goes to the sheet
      own.forEach(function (e) { if (!L.some(function (x) { return same(x.n, e.n); })) queue(c, { add: { n: e.n, du: !e.l ? "none" : e.l % 600 === 0 ? "hour" : e.l % 10 === 0 ? "min" : "round", q: !e.l ? 1 : e.l % 600 === 0 ? e.l / 600 : e.l % 10 === 0 ? e.l / 10 : e.l, c: e.c ? 1 : 0, b: e.b || "" } }); }); }
    if (s.def && JSON.stringify(c.def) !== JSON.stringify(s.def)) { c.def = s.def; ch = true; } // saves and resistances, for the area spells
    if (JSON.stringify(c.eff || []) !== JSON.stringify(L)) { c.eff = L; ch = true; }
    var q = (c.fxq || []).filter(function (x) { return x.k > num(s.fk); }); if (q.length !== (c.fxq || []).length) { c.fxq = q; ch = true; }
    return ch;
  }
  /* conditions for a number of rounds: cdur = {condition: {n rounds left, s skip the end of the turn it was given in}}. They end at the END of that creature's turn,
     so "1 round" of Stunned still costs it a turn. Exhaustion has levels, not rounds. */
  function cSet(c, k, n, own) { n = Math.max(0, Math.min(999, Math.floor(num(n)))); c.cdur = Object.assign({}, c.cdur); if (n && k !== "Exhaustion" && c.cond && c.cond[k]) { c.cdur[k] = own ? { n: n, s: 1 } : { n: n }; } else delete c.cdur[k]; }
  function cPrune(c) { if (c.cdur) Object.keys(c.cdur).forEach(function (k) { if (!c.cond || !c.cond[k]) delete c.cdur[k]; }); }
  function cTick(c) { cPrune(c); var out = []; Object.keys(c.cdur || {}).forEach(function (k) { var d = c.cdur[k]; if (d.s) { delete d.s; return; } d.n--; if (d.n <= 0) { delete c.cdur[k]; delete c.cond[k]; out.push(k); } }); return out; }
  var cLeft = function (c, k) { var d = c.cdur && c.cdur[k]; return d ? d.n : 0; }, cTxt = function (n) { return n ? n + " round" + (n === 1 ? "" : "s") : ""; };
  // the choice before pressing a condition. attr(value) = attributes of a button, n = rounds chosen (0 = no limit)
  function cPick(n, attr) { return '<div class="cdP" role="group" aria-label="How long the next condition lasts"><span>Lasts</span>' + [[0, "Until removed"], [1, "1"], [2, "2"], [3, "3"], [5, "5"], [10, "10"]].map(function (x) { return "<button " + attr(x[0]) + ' aria-pressed="' + (x[0] === n) + '"' + (x[0] ? ' aria-label="' + cTxt(x[0]) + '"' : "") + ">" + x[1] + "</button>"; }).join("") + '<label><input id="cdN" type="number" inputmode="numeric" min="1" max="999" placeholder="–" value="' + ([0, 1, 2, 3, 5, 10].indexOf(n) < 0 ? n : "") + '" aria-label="Another number of rounds"> rounds</label></div>'; }
  // no longer linked: the effects stay, and the DM changes them directly. True when something changed
  function free(c) { if (!c.efl) return false; delete c.efl; delete c.fxq; delete c.iq; c.eff = (c.eff || []).map(function (e) { var o = Object.assign({}, e); if (o.e) { o.l = Math.max(1, Math.ceil((o.e - Date.now()) / 6000)); delete o.e; } return o; }); return true; }
  var top = function (c) { var q = c.fxq || []; return q.length ? q[q.length - 1].k : 0; };
  var span = function (x) { return x.t ? ' <span class="fxT"' + (x.e ? ' data-fxe="' + x.e + '"' : "") + ">" + esc(x.t) + "</span>" : ""; };
  var tip = function (x) { return [x.b ? "From " + x.b : "", x.c ? "Concentration" : "", x.wait ? "Waiting for the player's sheet" : ""].filter(Boolean).join(" · "); };
  // the window: list, then the form. attr(what, value) gives the attributes of a button in that tool
  function form(c, names, attr) {
    var V = view(c);
    return '<div class="fxL">' + (V.length ? V.map(function (x) { return '<div class="fxR"><span><b>' + esc(x.n) + "</b>" + span(x) + (tip(x) ? '<br><small>' + esc(tip(x)) + "</small>" : "") + "</span><button " + attr("del", x.i) + ' aria-label="Remove ' + esc(x.n) + '">✕</button></div>'; }).join("") : '<div class="fxN">No active effect.</div>') + "</div>"
      + '<div class="fxF"><label>Effect<select id="fxS"><option value="">Choose…</option>' + COMMON.map(function (x, i) { return '<option value="' + i + '">' + esc(x[0]) + "</option>"; }).join("") + '<option value="x">Another one…</option></select></label><label id="fxNL" hidden>Name<input id="fxNm" maxlength="32"></label>'
      + '<label>Lasts<select id="fxD">' + DUR.map(function (d) { return '<option value="' + d[0] + '">' + d[1] + "</option>"; }).join("") + '</select></label><label>Cast by<select id="fxB"><option value="">Not said</option>' + names.map(function (n) { return "<option>" + esc(n) + "</option>"; }).join("") + "</select></label><button " + attr("add", "") + ' class="btn-accent">Add</button></div>'
      + '<div class="fxN">' + (c.efl ? "Linked with the player's sheet: what you add or remove here changes there, with its bonuses." : "A reminder for you: it counts down at the start of this creature's turns. Its bonuses are not added to rolls here, except Bless and Bane on the saves of area spells.") + "</div>";
  }
  function read() { var g = function (k) { return document.getElementById(k); }, i = g("fxS").value, p = COMMON[i], n = p ? p[0] : g("fxNm").value.trim(), d = g("fxD").value.split("|"); if (!n) { (i === "x" ? g("fxNm") : g("fxS")).focus(); return null; } return { n: n, du: d[0], q: num(d[1]), c: p && p[3] ? 1 : 0, b: g("fxB").value }; }
  document.addEventListener("change", function (e) { if (e.target.id !== "fxS") return; var p = COMMON[e.target.value], x = e.target.value === "x"; document.getElementById("fxNL").hidden = !x; if (x) document.getElementById("fxNm").focus(); if (p) document.getElementById("fxD").value = p[1] + "|" + p[2]; });
  setInterval(function () { document.querySelectorAll("[data-fxe]").forEach(function (n) { var t = endTxt(Number(n.dataset.fxe)); if (n.textContent !== t) n.textContent = t; }); }, 5000);
  var st = document.createElement("style"); st.textContent = ".fxL{display:flex;flex-direction:column;gap:6px}.fxR{display:flex;align-items:center;justify-content:space-between;gap:10px;padding:6px 10px;border:1px solid var(--line);border-radius:8px}.fxR small,.fxT,.fxN{color:var(--muted);font-size:.82rem}.fxF{display:grid;grid-template-columns:repeat(auto-fit,minmax(130px,1fr));gap:8px;align-items:end}.fxF label{display:flex;flex-direction:column;gap:3px;font-size:.8rem;color:var(--muted)}.fxF label[hidden]{display:none}.cdP{display:flex;flex-wrap:wrap;gap:5px;align-items:center}.cdP button{min-width:38px;padding:5px 9px}.cdP button[aria-pressed=true]{background:var(--accent);color:var(--accent-ink);border-color:var(--accent)}.cdP label{display:inline-flex;align-items:center;gap:5px}.cdP input{width:62px}.cdA{display:flex;align-items:center;gap:6px;padding:4px 8px;border:1px solid var(--line);border-radius:8px}.cdA b{flex:1}.cdA button{min-width:38px;padding:4px 8px}.fxF select,.fxF input{width:100%;min-width:0;font-size:1rem}"; document.head.appendChild(st);
  window.FXL = { askSave: askSave, noAsk: noAsk, dropAsk: dropAsk, cSet: cSet, cPrune: cPrune, cTick: cTick, cLeft: cLeft, cTxt: cTxt, cPick: cPick, askIni: askIni, stopIni: stopIni, iniOk: iniOk, COMMON: COMMON, add: add, del: del, view: view, tick: tick, take: take, free: free, top: top, form: form, read: read, span: span, tip: tip, rounds: rounds, left: left };
})();

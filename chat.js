/* The Tavern — quick chat between the DM and each player, and handouts (a text, a picture or both) from the DM.
   Used by the Combat Tracker and the Game Table (role "dm") and by the character sheet and the Game Table (role "player"). Needs account.js and game-link.js.
   The chat is a small panel over a corner of the page, which stays usable; a new message can be answered in the small window that announces it. A handout opens in the middle.
   Private: a player reads and writes only their own conversation, players can't write to each other (see firestore.rules).
     games/<g>/chat/<player>  written by the player   {json:{m:[{k,x}], r}}
     games/<g>/post/<player>  written by the DM       {json:{m:[{k,x} | {k,h: handout, t: title, i: has a picture}], r}}   a:1 = sent to everyone
     games/<g>/post/handouts  the DM's list           {json:{h:[{id,t,i,to:[players],at}]}}
     games/<g>/hand/<id>      one handout             {to:[players who may read it], json:{t,b,p}}
   k = time and number of a message, always growing in a conversation. r = the last k of the other side that was read. */
(function () {
  "use strict";
  const T = window.Tavern, GL = window.GameLink; if (!T || !GL) return;
  const KEEP = 80, MAXT = 1000, MAXH = 60, HTXT = 20000;
  const esc = s => String(s == null ? "" : s).replace(/[&<>"']/g, c => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[c]));
  const num = v => { v = Number(v); return isFinite(v) ? v : 0; }, $ = id => document.getElementById(id), G = () => T.games;
  const read = d => { let o = null; try { o = d && JSON.parse(d.json); } catch (e) {} return { m: o && Array.isArray(o.m) ? o.m : [], r: num(o && o.r), at: num(d && d.updated) }; };
  const NONE = () => ({ role: "", g: "", un: [], P: [], chat: {}, post: {}, H: [], hAt: 0, err: "", told: {}, got: {} });
  let M = NONE(), UI = { tab: "msg", who: "", view: null, form: null, send: null, busy: false, say: "" }, subs = [];
  const tell = () => { subs.forEach(f => { try { f(); } catch (e) { console.error(e); } }); draw(); };
  const inb = u => (M.role === "dm" ? M.chat : M.post)[u] || { m: [], r: 0 }, out = u => (M.role === "dm" ? M.post : M.chat)[u] || { m: [], r: 0 };
  const news = u => { const r = out(u).r; return inb(u).m.filter(x => num(x.k) > r).length; };
  const people = () => M.role === "dm" ? M.P : M.role ? [{ u: M.me, n: M.o.who }] : [];
  const unread = () => people().reduce((t, p) => t + news(p.u), 0), nameOf = u => (people().find(p => p.u === u) || {}).n || "A player";
  const path = (k, id) => "games/" + M.g + "/" + k + "/" + id, bad = e => { M.err = GL.net(e).message; draw(); };

  /* ---------- the game: o = {role, g, n: its name, who: the other side for a player, quiet: no pop-up, hush: pop-up without the text} ---------- */
  function start(o) {
    const me = GL.me(); if (!me || !o.g) { stop(); return; }
    if (M.g === o.g && M.role === o.role && M.me === me.uid) { const w = M.o.who !== o.who; M.o = o; if (w) draw(); return; }
    stop(true); M = NONE(); Object.assign(M, { role: o.role, g: o.g, me: me.uid, o }); const X = M, on = f => (...a) => { if (M === X) f(...a); };
    const box = (k, side) => on(L => { L.forEach(({ id, data }) => { if (id === "handouts") { if (num(data.updated) >= M.hAt) { M.hAt = num(data.updated); try { M.H = JSON.parse(data.json).h || []; } catch (e) {} } return; }
      const q = read(data), was = M[k][id]; if (side === "out" && was && was.at > q.at) return; M[k][id] = q; if (side === "in") arrived(id, was); }); M.err = ""; tell(); });
    if (o.role === "dm") {
      M.un.push(G().watchList("games/" + o.g + "/members", on(L => { M.P = L.filter(x => x.data.ok === true).map(x => { let c = {}; try { c = JSON.parse(x.data.c); } catch (e) {} return { u: x.id, n: c.name || x.data.user || "A player" }; }).sort((a, b) => a.n.localeCompare(b.n)); if (UI.who && UI.who !== "*" && !M.P.some(p => p.u === UI.who)) UI.who = ""; tell(); }), on(bad)),
        G().watchList("games/" + o.g + "/post", box("post", "out"), on(bad)), G().watchList("games/" + o.g + "/chat", box("chat", "in"), on(bad)));
    } else ["post", "chat"].forEach((k, i) => { const f = box(k, i ? "out" : "in"); M.un.push(G().watch(path(k, me.uid), on(d => f(d ? [{ id: me.uid, data: d }] : [])), on(bad))); });
    tell();
  }
  function stop(quiet) { if (!M.g) return; M.un.forEach(f => f()); M = NONE(); pop(null); if (!quiet) { UI.who = ""; UI.send = UI.form = null; tell(); } }
  /* something new came from the other side: a small window, and the handouts go to the sheet */
  function arrived(u, was) {
    const q = inb(u), last = q.m.length ? num(q.m[q.m.length - 1].k) : 0;
    if (M.role === "player" && M.o.hand) { const L = q.m.filter(x => x.h); if (L.length) M.o.hand(L, M.g); }
    setTimeout(() => { const n = news(u); if (!n || last <= num(M.told[u])) return; M.told[u] = last; if (seeing(u)) return; if (M.o.quiet && M.o.quiet()) return; const x = q.m[q.m.length - 1], who = nameOf(u);
      pop(x.h ? { t: "Handout from " + who, d: x.t || "", h: x.h, u } : { t: (n > 1 ? n + " messages from " : "Message from ") + who, d: M.o.hush ? "" : x.x, u }); }, was ? 0 : 900);
  }
  const seeing = u => { const d = $("mlDlg"); return !!d && !d.hidden && !UI.view && UI.tab === "msg" && UI.who === u && document.visibilityState === "visible"; };

  /* ---------- sending ---------- */
  function put(u, f) { // f changes a copy of what this side wrote; the text is trimmed to the last messages
    const k = M.role === "dm" ? "post" : "chat", X = M, old = out(u), q = { m: old.m.slice(), r: old.r }; f(q); q.m = q.m.slice(-KEEP); let j = JSON.stringify({ m: q.m, r: q.r }); while (j.length > 90000) { q.m.shift(); j = JSON.stringify({ m: q.m, r: q.r }); }
    q.at = Math.max(Date.now(), num(old.at) + 1); M[k][u] = q; return G().set(path(k, u), { json: j, updated: q.at }).catch(e => { if (M === X && M[k][u] === q) M[k][u] = old; throw e; });
  }
  const nextK = L => Math.max(Date.now(), ...L.map(u => Math.max(0, ...inb(u).m.concat(out(u).m).map(x => num(x.k))) + 1));
  function sendTo(L, msg) { const k = nextK(L); return Promise.all(L.map(u => put(u, q => { q.m.push({ k, ...msg }); q.r = Math.max(q.r, ...inb(u).m.map(x => num(x.k)), 0); }))).then(() => { M.err = ""; tell(); }); }
  function seen(u) { if (!news(u) || !seeing(u)) return; put(u, q => { q.r = Math.max(...inb(u).m.map(x => num(x.k))); }).catch(bad); setTimeout(tell, 0); }

  /* ---------- handouts: the DM's list, and the pictures a player keeps (in this browser and in their own account) ---------- */
  const saveH = () => { M.hAt = Math.max(Date.now(), M.hAt + 1); return G().set(path("post", "handouts"), { json: JSON.stringify({ h: M.H }), updated: M.hAt }); };
  const getH = (id, g) => G().get("games/" + (g || M.g) + "/hand/" + id).then(d => { if (!d) return null; const o = JSON.parse(d.json); return { id, t: o.t || "", b: o.b || "", p: o.p || "", to: d.to || [] }; });
  const putH = h => G().set(path("hand", h.id), { to: h.to, json: JSON.stringify({ t: h.t, b: h.b, p: h.p }), updated: Date.now() });
  let dbP = null; const db = () => dbP || (dbP = new Promise((ok, no) => { const r = indexedDB.open("tavern-handouts", 1); r.onupgradeneeded = () => r.result.createObjectStore("p"); r.onsuccess = () => { r.result.onversionchange = () => { r.result.close(); dbP = null; }; ok(r.result); }; r.onerror = no; }));
  const idb = (mode, f) => db().then(d => new Promise((ok, no) => { const q = f(d.transaction("p", mode).objectStore("p")); q.onsuccess = () => ok(q.result); q.onerror = no; })).catch(() => null);
  const keepPic = (id, p) => Promise.all([idb("readwrite", s => s.put(p, id)), T.mine ? T.mine.set("handouts", id, { p }).catch(() => null) : null]);
  const pic = async (id, g) => { let p = await idb("readonly", s => s.get(id)); if (p) return p; const d = T.mine ? await T.mine.get("handouts", id).catch(() => null) : null; p = d && d.p; if (!p && g) { const h = await getH(id, g).catch(() => null); p = h && h.p; if (p) keepPic(id, p); } if (p) idb("readwrite", s => s.put(p, id)); return p || ""; };
  const dropPic = id => { idb("readwrite", s => s.delete(id)); if (T.mine) T.mine.del("handouts", id).catch(() => null); };
  function shrink(file) {
    return new Promise((ok, no) => { const u = URL.createObjectURL(file), im = new Image(); im.onerror = () => { URL.revokeObjectURL(u); no(new Error("x")); };
      im.onload = () => { let s = Math.min(1, 1800 / Math.max(im.naturalWidth, im.naturalHeight)), q = .86, d = ""; const c = document.createElement("canvas"), x = c.getContext("2d");
        for (let i = 0; i < 14; i++) { c.width = Math.max(1, Math.round(im.naturalWidth * s)); c.height = Math.max(1, Math.round(im.naturalHeight * s)); x.fillStyle = "#fff"; x.fillRect(0, 0, c.width, c.height); x.drawImage(im, 0, 0, c.width, c.height); d = c.toDataURL("image/jpeg", q); if (d.length < 600000) break; if (q > .6) q -= .1; else s *= .8; } URL.revokeObjectURL(u); ok(d); }; im.src = u; });
  }

  /* ---------- the small window that says a message came ---------- */
  let popT = 0;
  function pop(o) {
    let b = $("mlPop"); clearTimeout(popT); if (!o) { if (b) b.hidden = true; return; }
    if (!b) {
      b = document.createElement("div"); b.id = "mlPop"; b.setAttribute("role", "status"); document.body.appendChild(b); const stay = () => { clearTimeout(popT); const i = b.querySelector("input"); popT = setTimeout(() => { if (i && (i.value || i === document.activeElement)) stay(); else b.hidden = true; }, 15000); }; b._stay = stay;
      const send = async (x, i) => { const u = b._o.u, L = b.querySelector(".mlQ"); try { b.querySelector("form").hidden = L.hidden = true; await sendTo([u], { x }); b.querySelector("div b").textContent = "Sent ✓"; clearTimeout(popT); popT = setTimeout(() => { b.hidden = true; }, 900); } catch (e) { b.querySelector("form").hidden = L.hidden = false; if (i) i.value = x; b.querySelector("div b").textContent = "Not sent. " + GL.net(e).message; } };
      b.addEventListener("click", e => { e.stopPropagation(); const x = e.target.closest("[data-ml]"); if (!x) return; if (x.dataset.ml === "quick") { send(x.dataset.v); return; } b.hidden = true; if (x.dataset.ml === "popX") return; if (b._o.h) view(b._o.h); else open("msg", b._o.u); });
      b.addEventListener("submit", e => { e.preventDefault(); e.stopPropagation(); const i = b.querySelector("input"), x = i.value.trim(); if (x) { i.value = ""; send(x, i); } }); ["input", "change", "keyup"].forEach(k => b.addEventListener(k, e => e.stopPropagation())); b.addEventListener("keydown", e => { e.stopPropagation(); if (e.key === "Escape") b.hidden = true; });
    }
    const typing = !b.hidden && b._o && b._o.u === o.u && !o.h && b.querySelector("input"), old = typing ? typing.value : "", f = typing && typing === document.activeElement; if (!b.hidden && b._o && b._o.u !== o.u && b.querySelector("input") && b.querySelector("input").value) return; // an answer to someone else is being typed
    b._o = o; const can = !o.h && o.d; b.innerHTML = `<div data-ml="pop"${can ? ` title="Open the chat"` : ""}><b>${esc(o.t)}</b>${o.d ? `<span>${esc(o.d.length > 220 ? o.d.slice(0, 220) + "…" : o.d)}</span>` : ""}</div>${can ? "" : `<button data-ml="pop" class="go">${o.h ? "Open" : "Read"}</button>`}<button data-ml="popX" aria-label="Close" class="x">✕</button>${can ? `<form><input maxlength="${MAXT}" placeholder="Answer…" aria-label="Your answer" autocomplete="off" enterkeyhint="send"><button class="go" aria-label="Send">➤</button></form><span class="mlQ">${quick()}</span>` : ""}`;
    b.hidden = false; const i = b.querySelector("input"); if (i && old) i.value = old; if (i && f) i.focus(); b._stay(); try { if (navigator.vibrate) navigator.vibrate(60); } catch (e) {}
  }

  /* ---------- the window ---------- */
  const when = k => { const d = new Date(k), t = d.toLocaleTimeString([], { hour: "numeric", minute: "2-digit" }); return d.toDateString() === new Date().toDateString() ? t : d.toLocaleDateString([], { month: "short", day: "numeric" }) + ", " + t; };
  const QUICK = ["👍", "👎", "✋ Wait!", "❓"], quick = () => QUICK.map(q => `<button type="button" data-ml="quick" data-v="${q}" title="Send “${q}” right away">${q}</button>`).join("");
  const btn = (a, v, l, c, x) => `<button data-ml="${a}" data-v="${esc(v)}"${c ? ` class="${c}"` : ""}${x || ""}>${l}</button>`;
  function thread(u) {
    let L; if (u === "*") { const s = {}; people().forEach(p => out(p.u).m.forEach(x => { if (x.a) s[x.k] = { ...x, me: 1 }; })); L = Object.values(s); }
    else L = inb(u).m.map(x => ({ ...x })).concat(out(u).m.map(x => ({ ...x, me: 1 })));
    L.sort((a, b) => a.k - b.k); const mine = L.filter(x => x.me), last = mine.length && u !== "*" ? mine[mine.length - 1].k : 0, r = u === "*" ? 0 : inb(u).r;
    if (!L.length) return `<p class="mlE">${u === "*" ? "What you write here goes to every player of the game." : M.role === "dm" ? "No message yet. Only you and " + esc(nameOf(u)) + " can read this conversation." : "No message yet. Only you and your DM can read this conversation."}</p>`;
    return L.map(x => `<div class="mlM${x.me ? " me" : ""}">${x.h ? `<button class="mlH" data-ml="view" data-v="${esc(x.h)}">${x.i ? "🖼" : "📜"} <span>Handout<b>${esc(x.t || "Untitled")}</b></span></button>` : `<p>${esc(x.x)}</p>`}<small>${when(x.k)}${x.a && u !== "*" ? " · to everyone" : ""}${x.k === last && r >= last ? " · seen" : ""}</small></div>`).join("");
  }
  function msgHtml() {
    const dm = M.role === "dm", P = people(); if (dm && !P.length) return `<p class="mlE">No player is linked to “${esc(M.o.n)}” yet. They join with your game code, from their character sheet.</p>`;
    if (!dm) UI.who = M.me; else if (!UI.who) UI.who = (P.find(p => news(p.u)) || P[0]).u;
    return (dm ? `<div class="mlP" role="group" aria-label="Conversation with">${P.map(p => btn("who", p.u, esc(p.n) + (news(p.u) ? `<i>${news(p.u)}</i>` : ""), "", ` aria-pressed="${UI.who === p.u}"`)).join("")}${P.length > 1 ? btn("who", "*", "Everyone", "", ` aria-pressed="${UI.who === "*"}"`) : ""}</div>` : "")
      + `<div class="mlT" id="mlT" tabindex="0" aria-label="Chat" aria-live="polite">${thread(UI.who)}</div>`;
  }
  function handHtml() {
    if (UI.form) { const f = UI.form; return `<label class="mlF">Title<input id="mlHt" maxlength="120" value="${esc(f.t)}" placeholder="A letter sealed with black wax"></label><label class="mlF">Text<textarea id="mlHb" rows="7" maxlength="${HTXT}" placeholder="What the players can read. Leave it empty for a picture alone.">${esc(f.b)}</textarea></label>
      <div class="mlR"><label class="mlB">${f.p ? "Change the picture" : "Add a picture"}<input type="file" id="mlHp" accept="image/*,.txt,.md"></label>${f.p ? btn("noPic", "", "Remove the picture") : `<span class="mlN">You can also paste or drop one here, or a text file.</span>`}</div>${f.p ? `<img class="mlI" src="${esc(f.p)}" alt="Picture of the handout">` : ""}
      <div class="mlR end">${btn("formX", "", "Cancel")}${btn("formOk", "", "Save for later")}${btn("formSend", "", "Save and send…", "go")}</div>`; }
    if (UI.send) { const h = M.H.find(x => x.id === UI.send.id); if (!h) { UI.send = null; return handHtml(); } const P = people(); return `<p style="margin:0">Send <b>${esc(h.t)}</b> to:</p>${P.length ? `<div class="mlC">${P.map(p => `<label><input type="checkbox" data-mlc="${esc(p.u)}"${UI.send.to.includes(p.u) ? " checked" : ""}> ${esc(p.n)}${h.to.includes(p.u) ? ` <span class="mlN">already has it</span>` : ""}</label>`).join("")}</div>` : `<p class="mlE">No player is linked to this game yet. The handout is saved: send it once they join.</p>`}<div class="mlR end">${btn("sendX", "", "Back")}${P.length ? btn("sendOk", "", "Send", "go", UI.send.to.length && !UI.busy ? "" : " disabled") : ""}</div>`; }
    return `<div class="mlR">${btn("new", "", "+ New handout", "go", M.H.length >= MAXH ? " disabled" : "")}<span class="mlN">${M.H.length ? "Only the players you send one to can see it." : ""}</span></div>` + (M.H.length ? M.H.slice().reverse().map(h => { const L = h.to.map(u => (M.P.find(p => p.u === u) || {}).n).filter(Boolean); return `<div class="mlL"><button class="mlH" data-ml="view" data-v="${esc(h.id)}">${h.i ? "🖼" : "📜"} <span>${L.length ? "Sent to " + esc(L.join(", ")) : "Not sent yet"}<b>${esc(h.t || "Untitled")}</b></span></button><span class="mlR">${btn("send", h.id, L.length ? "Send again" : "Send")}${btn("edit", h.id, "Edit")}${UI.del === h.id ? btn("delOk", h.id, "Delete it?", "bad") : btn("del", h.id, "✕", "x", ` aria-label="Delete ${esc(h.t)}"`)}</span></div>`; }).join("")
      : `<p class="mlE">A letter, a map, a portrait, a clue: write a text, add a picture, or both. Prepare handouts before the session and send them when the time comes. Each player finds theirs in the notes of their character sheet.</p>`);
  }
  const viewHtml = v => `${v.p ? `<img class="mlI big" src="${esc(v.p)}" alt="${esc(v.t)}" data-ml="zoom" title="Press to see it full size">` : ""}${v.b ? `<div class="mlX">${esc(v.b)}</div>` : ""}${v.load ? `<p class="mlE">Opening…</p>` : v.gone ? `<p class="mlE">${esc(v.gone)}</p>` : ""}${M.o && M.o.foot && v.id && !v.gone && !v.load ? M.o.foot(v.id) : ""}`;
  function draw() {
    const d = $("mlDlg"); if (!d || d.hidden) return; const dm = M.role === "dm", v = UI.view, th = $("mlT"), low = !th || th.scrollHeight - th.scrollTop - th.clientHeight < 60, who0 = d._who;
    $("mlH").textContent = v ? v.t || "Handout" : M.g && !dm ? "Chat with " + M.o.who : M.g ? M.o.n : "Chat";
    $("mlTabs").innerHTML = v ? btn("back", "", d._solo ? "" : "← Back", "", d._solo ? " hidden" : "") : dm ? btn("tab", "msg", "Chat" + (unread() ? `<i>${unread()}</i>` : ""), "", ` aria-pressed="${UI.tab === "msg"}"`) + btn("tab", "hand", "Handouts", "", ` aria-pressed="${UI.tab === "hand"}"`) : ""; $("mlTabs").hidden = !$("mlTabs").querySelector("button:not([hidden])");
    const body = v ? viewHtml(v) : !M.g ? `<p class="mlE">${!GL.me() ? "Sign in on The Tavern home page and start a game: your players can then write to you, and you can send them handouts." : "Start a game first, with “Link the character sheets” in the Combat Tracker or “Players” in the Game Table. Your players join it with a code, then they can write to you."}</p>` : dm && UI.tab === "hand" ? handHtml() : msgHtml(), B = $("mlB");
    if (B._h !== body) { const a = document.activeElement, keep = a && B.contains(a) && a.id ? [a.id, a.selectionStart, a.selectionEnd] : null, st = B.scrollTop; if (UI.form && $("mlHt") && B._f === UI.form) { /* being typed: only the picture part changes */ } B._h = body; B.innerHTML = body; B.scrollTop = st; if (keep) { const e = $(keep[0]); if (e) { e.focus({ preventScroll: true }); try { e.setSelectionRange(keep[1], keep[2]); } catch (x) {} } } }
    d.className = v ? "full" : dm && UI.tab === "hand" && UI.form ? "wide" : ""; const c = $("mlS"), wr = !v && !!M.g && (UI.tab === "msg" || !dm) && !!people().length; c.hidden = $("mlQ").hidden = !wr; if (wr) { const n = $("mlTx"); n.placeholder = dm ? UI.who === "*" ? "To every player…" : "To " + nameOf(UI.who) + "…" : "To your DM…"; }
    const e = $("mlErr"), tx = UI.say || M.err; e.hidden = !tx; e.textContent = tx; const t = $("mlT"); if (t && (low || who0 !== UI.who)) t.scrollTop = t.scrollHeight; d._who = UI.who; if (wr && UI.who !== "*") seen(UI.who);
  }
  function make() {
    style(); let d = $("mlDlg"); if (d) return d; d = document.createElement("div"); d.id = "mlDlg"; d.hidden = true;
    d.innerHTML = `<div class="mlW" role="dialog" aria-labelledby="mlH"><header><h2 id="mlH"></h2><button data-ml="close" class="x" aria-label="Close">✕</button></header><div id="mlTabs" class="mlP"></div><div id="mlB"></div><div id="mlErr" role="alert" hidden></div><div id="mlQ" class="mlQ" hidden>${quick()}</div><form id="mlS" hidden><textarea id="mlTx" rows="1" maxlength="${MAXT}" aria-label="Your message" enterkeyhint="send"></textarea><button id="mlGo" class="go">Send</button></form></div>`; document.body.appendChild(d);
    d.addEventListener("click", e => { e.stopPropagation(); if (e.target === d) { if (UI.view) { if (d._solo) close(); else DO.back(); } return; } const b = e.target.closest("[data-ml]"); if (b && DO[b.dataset.ml]) { if (b.dataset.ml !== "del") UI.del = ""; UI.say = ""; DO[b.dataset.ml](b.dataset.v, b); } });
    d.addEventListener("keydown", e => { e.stopPropagation(); if (e.key === "Escape") { if (UI.form) return; if (UI.view && !d._solo) DO.back(); else close(); } if (e.key === "Enter" && e.target.id === "mlTx" && !e.shiftKey && !e.isComposing) { e.preventDefault(); say(); } });
    d.addEventListener("submit", e => { e.preventDefault(); e.stopPropagation(); say(); });
    d.addEventListener("input", e => { e.stopPropagation(); if (UI.form) { if (e.target.id === "mlHt") UI.form.t = e.target.value; if (e.target.id === "mlHb") UI.form.b = e.target.value; } });
    d.addEventListener("change", e => { e.stopPropagation(); const t = e.target; if (t.id === "mlHp") { file(t.files[0]); t.value = ""; } if (t.dataset.mlc && UI.send) { UI.send.to = [...d.querySelectorAll("[data-mlc]:checked")].map(x => x.dataset.mlc); draw(); } if (t.dataset.mlf && M.o && M.o.pick) M.o.pick(t.dataset.mlf, t.value); });
    d.addEventListener("paste", e => { e.stopPropagation(); const f = UI.form && [...(e.clipboardData || {}).files || []][0]; if (f) { e.preventDefault(); file(f); } }); d.addEventListener("dragover", e => { if (UI.form) e.preventDefault(); }); d.addEventListener("drop", e => { const f = UI.form && e.dataTransfer.files[0]; if (f) { e.preventDefault(); e.stopPropagation(); file(f); } });
    ["pointerdown", "pointerup", "keyup", "wheel"].forEach(k => d.addEventListener(k, e => e.stopPropagation())); return d;
  }
  let back = null;
  function show_() { const d = make(); if (d.hidden) { back = document.activeElement; d.hidden = false; } pop(null); draw(); subs.forEach(f => f()); /* at once, not in a timer: a phone opens its keyboard only from the tap itself */ const f = !$("mlS").hidden ? $("mlTx") : d.querySelector("header button"); f.focus({ preventScroll: true }); fit(); }
  /* on a phone the panel stays above the keyboard */
  function fit() { const d = $("mlDlg"), V = window.visualViewport; if (!d || d.hidden || !V) return; d.style.setProperty("--vh", V.height + "px"); d.style.setProperty("--vb", Math.max(0, innerHeight - V.height - V.offsetTop) + "px"); const t = $("mlT"); if (t) t.scrollTop = t.scrollHeight; }
  if (window.visualViewport) { visualViewport.addEventListener("resize", fit); visualViewport.addEventListener("scroll", fit); }
  function toggle() { const d = $("mlDlg"); if (d && !d.hidden && !UI.view) close(); else { if (M.role === "dm") { const p = people().find(x => news(x.u)); if (p) { UI.who = p.u; UI.tab = "msg"; } } open(); } }
  function open(tab, who) { make()._solo = false; UI.view = null; UI.say = ""; if (tab) UI.tab = tab; if (who) UI.who = who; show_(); }
  function close() { const d = $("mlDlg"); if (!d) return; d.hidden = true; UI.view = null; UI.say = ""; if (back && back.isConnected) try { back.focus({ preventScroll: true }); } catch (e) {} tell(); }
  /* a handout: from the game (id), or one the sheet kept (o = {t,b,id,g}) */
  async function view(id, o) {
    const d = make(), was = !d.hidden && !UI.view, x = o || (M.role === "dm" ? M.H.find(h => h.id === id) : (inb(M.me).m.filter(m => m.h === id).pop())) || {}, v = { id, t: x.t || "", b: o ? o.b : "", load: true }; d._solo = !was; UI.view = v; show_();
    try { if (o) { v.p = o.i ? await pic(id, o.g) : ""; if (o.i && !v.p) v.gone = "The picture can't be reached right now."; } else { const h = await getH(id); if (h) Object.assign(v, { t: h.t, b: h.b, p: h.p }); else v.gone = "Your DM took this handout back."; } } catch (e) { v.gone = e && e.code === "not_granted" ? "This handout isn't available any more." : GL.net(e).message; } v.load = false; if (UI.view === v) draw();
  }
  function zoom(src) { const z = document.createElement("div"); z.id = "mlZ"; z.innerHTML = `<img src="${esc(src)}" alt=""><button aria-label="Close" class="x">✕</button>`; const off = e => { if (e) e.stopPropagation(); z.remove(); document.removeEventListener("keydown", key, true); }, key = e => { if (e.key === "Escape") off(e); }; z.addEventListener("click", e => { e.stopPropagation(); if (e.target.tagName === "IMG") z.classList.toggle("in"); else off(); }); document.addEventListener("keydown", key, true); document.body.appendChild(z); z.querySelector("button").focus(); }
  async function file(f) { if (!f || !UI.form) return; const F = UI.form; UI.say = ""; try { if (/^image\//.test(f.type)) { const p = await shrink(f); F.p = p; if (!F.t.trim()) F.t = f.name.replace(/\.\w+$/, "").replace(/[_-]+/g, " ").slice(0, 120); } else if (/^text\/|\.(txt|md)$/i.test(f.type + f.name)) { F.b = (F.b ? F.b + "\n\n" : "") + (await f.text()); F.b = F.b.slice(0, HTXT); } else UI.say = "Choose a picture (JPG, PNG, WebP…) or a text file."; } catch (e) { UI.say = "This picture can't be read. Try a JPG or a PNG."; } draw(); }
  async function say(q) { const i = $("mlTx"), x = (q || i.value).trim().slice(0, MAXT); if (!x || !M.g) return; const L = UI.who === "*" ? people().map(p => p.u) : [UI.who]; if (!q) i.value = ""; UI.say = ""; const p = sendTo(L, UI.who === "*" ? { x, a: 1 } : { x }); const end = () => { const t = $("mlT"); if (t) t.scrollTop = t.scrollHeight; }; draw(); end(); try { await p; } catch (e) { if (!q && !i.value) i.value = x; UI.say = "Not sent. " + GL.net(e).message; draw(); } }
  async function saveForm() { const f = UI.form; f.t = f.t.trim(); f.b = f.b.trim(); if (!f.b && !f.p) { UI.say = "Write a text or add a picture first."; draw(); return null; } if (!f.t) f.t = f.b ? f.b.split("\n")[0].slice(0, 60) : "Handout"; if (UI.busy) return null; UI.busy = true; draw();
    try { const old = M.H.find(h => h.id === f.id), h = old || { id: f.id || T.games.id(20), to: [] }; await putH({ id: h.id, to: h.to, t: f.t, b: f.b, p: f.p }); Object.assign(h, { t: f.t, i: f.p ? 1 : 0, at: Date.now() }); if (!old) M.H.push(h); await saveH(); UI.form = null; UI.busy = false; return h; } catch (e) { UI.busy = false; UI.say = "Not saved. " + GL.net(e).message; draw(); return null; } }
  const DO = {
    close, quick(v) { say(v); }, back() { UI.view = null; draw(); }, tab(v) { UI.tab = v; UI.view = UI.send = null; draw(); }, who(v) { UI.who = v; draw(); $("mlTx").focus({ preventScroll: true }); }, view(v) { view(v); }, zoom(v, b) { zoom(b.src); },
    new() { UI.form = { id: "", t: "", b: "", p: "" }; draw(); setTimeout(() => $("mlHt") && $("mlHt").focus(), 0); }, formX() { UI.form = null; draw(); }, noPic() { UI.form.p = ""; draw(); },
    async formOk() { if (await saveForm()) draw(); }, async formSend() { const h = await saveForm(); if (h) DO.send(h.id); },
    async edit(id) { try { const h = await getH(id); if (!h) throw new Error("x"); UI.form = { id, t: h.t, b: h.b, p: h.p }; } catch (e) { UI.say = GL.net(e).message; } draw(); },
    del(id) { UI.del = id; draw(); }, async delOk(id) { const was = M.H; M.H = M.H.filter(h => h.id !== id); draw(); try { await saveH(); await G().del(path("hand", id)); } catch (e) { M.H = was; UI.say = GL.net(e).message; draw(); } },
    send(id) { const h = M.H.find(x => x.id === id); if (!h) return; const L = people().map(p => p.u), N = L.filter(u => !h.to.includes(u)); UI.send = { id, to: h.to.length ? h.to.filter(u => L.includes(u)).length === L.length ? L : N : L }; draw(); }, sendX() { UI.send = null; draw(); },
    async sendOk() { const s = UI.send, h = s && M.H.find(x => x.id === s.id); if (!h || !s.to.length || UI.busy) return; UI.busy = true; draw(); try { const c = await getH(h.id); if (!c) throw new Error("x"); c.to = [...new Set(h.to.concat(s.to))].slice(0, 30); await putH(c); h.to = c.to; await sendTo(s.to, { h: h.id, t: h.t, ...(h.i ? { i: 1 } : {}) }); await saveH(); UI.send = null; } catch (e) { UI.say = "Not sent. " + GL.net(e).message; } UI.busy = false; draw(); }
  };
  function style() {
    if ($("mlCss")) return; const s = document.createElement("style"); s.id = "mlCss"; s.textContent = `
#mlDlg{position:fixed!important;inset:0;z-index:2147483030!important;display:flex;align-items:flex-end;justify-content:flex-end;padding:12px;pointer-events:none}#mlDlg .mlW{pointer-events:auto;max-width:380px}#mlDlg.wide .mlW{max-width:520px}#mlDlg.full{background:rgba(0,0,0,.5);pointer-events:auto;align-items:center;justify-content:center}#mlDlg.full .mlW{max-width:680px}#mlDlg[hidden],#mlDlg [hidden],#mlPop[hidden]{display:none!important}
.mlW{background:var(--surface);color:var(--ink);border:1px solid var(--line);border-radius:14px;width:100%;max-height:min(100%,820px);display:flex;flex-direction:column;gap:10px;padding:14px;box-sizing:border-box;box-shadow:0 18px 60px rgba(0,0,0,.35)}
.mlW header{display:flex;align-items:center;gap:8px}.mlW h2{flex:1;margin:0;font-size:1.15rem;overflow-wrap:anywhere;text-transform:none;letter-spacing:0;color:var(--ink)}
.mlW button,.mlW .mlB,#mlPop button{font:inherit;color:var(--ink);background:var(--surface);border:1px solid var(--line);border-radius:9px;padding:7px 13px;min-height:42px;cursor:pointer;box-sizing:border-box}.mlW button:disabled{opacity:.5}.mlW button.go{background:var(--accent);border-color:var(--accent);color:var(--accent-ink);font-weight:700}.mlW button.bad{background:var(--bad);border-color:var(--bad);color:#fff;font-weight:700}.mlW button.x,#mlPop button.x{border:0;background:none;width:42px;padding:0}
.mlP{display:flex;flex-wrap:wrap;gap:6px}.mlP button{border-radius:99px;font-weight:700}.mlP button[aria-pressed=true]{background:var(--accent);border-color:var(--accent);color:var(--accent-ink)}.mlP i,.mlU{display:inline-block;font-style:normal;font-size:.75rem;font-weight:800;line-height:1.35;background:var(--bad);color:#fff;border-radius:99px;padding:1px 7px;margin-left:6px}
#mlB{display:flex;flex-direction:column;gap:10px;overflow:auto;min-height:0;flex:0 1 auto}#mlB>*{flex:none}.mlT{display:flex;flex-direction:column;gap:8px;height:min(42vh,340px);overflow:auto;background:var(--sunk);border-radius:10px;padding:10px;box-sizing:border-box}
.mlM{align-self:flex-start;max-width:84%;display:flex;flex-direction:column;gap:2px}.mlM.me{align-self:flex-end;align-items:flex-end}.mlM p{margin:0;padding:8px 12px;border-radius:12px 12px 12px 3px;background:var(--surface);border:1px solid var(--line);white-space:pre-wrap;overflow-wrap:anywhere}.mlM.me p{border-radius:12px 12px 3px 12px;background:var(--accent-soft);border-color:var(--accent)}.mlM small,.mlN{color:var(--muted);font-size:.78rem}
.mlW .mlH{display:flex;align-items:center;gap:10px;text-align:left;font-size:1.25rem;padding:8px 14px;border-color:var(--accent);min-width:0;white-space:normal}.mlH span{display:flex;flex-direction:column;font-size:.8rem;color:var(--muted);min-width:0;overflow-wrap:anywhere}.mlH b{font-size:1rem;color:var(--ink)}
.mlE{margin:0;color:var(--muted);text-align:center;padding:18px 10px}.mlT .mlE{margin:auto}.mlR{display:flex;flex-wrap:wrap;gap:8px;align-items:center}.mlR.end{justify-content:flex-end}.mlF{display:flex;flex-direction:column;gap:4px;font-size:.85rem;color:var(--muted)}.mlW input:not([type=checkbox]):not([type=file]),.mlW textarea,.mlW select{font:inherit;font-size:1rem;color:var(--ink);background:var(--surface);border:1px solid var(--line);border-radius:9px;padding:9px 11px;width:100%;box-sizing:border-box;resize:vertical}
.mlB{display:inline-flex;align-items:center;position:relative;overflow:hidden}.mlB input{position:absolute;inset:0;opacity:0;cursor:pointer}.mlB:focus-within{outline:2px solid var(--accent)}.mlI{max-width:100%;max-height:220px;object-fit:contain;align-self:center;border-radius:8px;border:1px solid var(--line)}.mlI.big{max-height:60vh;cursor:zoom-in}.mlX{white-space:pre-wrap;overflow-wrap:anywhere;font-size:1.08rem;line-height:1.55}
.mlL{display:flex;align-items:center;gap:8px;flex-wrap:wrap;border-bottom:1px solid var(--line);padding-bottom:10px}.mlL .mlH{flex:1 1 200px;border-color:var(--line)}.mlC{display:flex;flex-direction:column;gap:4px}.mlC label{display:flex;align-items:center;gap:10px;min-height:42px;padding:0 10px;border:1px solid var(--line);border-radius:9px;cursor:pointer}.mlC input{width:20px;height:20px;margin:0;flex:none}
.mlQ{display:flex;gap:6px;flex-wrap:wrap}.mlW .mlQ button,#mlPop .mlQ button{min-height:36px;padding:3px 12px;border-radius:99px;font-size:.95rem}#mlS{display:flex;gap:8px;align-items:flex-end;margin:0}#mlS textarea{flex:1;min-width:0;resize:none;field-sizing:content;height:auto;min-height:44px!important;max-height:120px}#mlErr{color:var(--bad);font-weight:700;font-size:.9rem}
#mlPop{position:fixed!important;z-index:2147483020!important;top:10px;left:50%;transform:translateX(-50%);width:max-content;max-width:min(560px,calc(100vw - 20px));box-sizing:border-box;display:flex;flex-wrap:wrap;align-items:center;gap:8px;background:var(--surface);color:var(--ink);border:2px solid var(--accent);border-radius:12px;padding:8px 6px 8px 14px;box-shadow:0 10px 34px rgba(0,0,0,.35)}#mlPop{width:min(420px,calc(100vw - 20px))}#mlPop div{display:flex;flex-direction:column;flex:1;min-width:0;overflow-wrap:anywhere;cursor:pointer}#mlPop div span{font-size:1rem}#mlPop form{display:flex;gap:6px;flex:1 1 100%;margin:0;padding-right:8px}#mlPop input{font:inherit;font-size:1rem;flex:1;min-width:0;box-sizing:border-box;padding:9px 11px;border:1px solid var(--line);border-radius:9px;background:var(--surface);color:var(--ink)}#mlPop button.go{background:var(--accent);border-color:var(--accent);color:var(--accent-ink);font-weight:700}#mlPop [hidden]{display:none!important}#mlPop button{flex:none}
#mlZ{position:fixed!important;inset:0;z-index:2147483040!important;background:rgba(0,0,0,.92);overflow:auto;display:flex}#mlZ img{margin:auto;max-width:100%;max-height:100%;object-fit:contain;cursor:zoom-in}#mlZ.in img{max-width:none;max-height:none;cursor:zoom-out}#mlZ button{position:fixed;top:10px;right:10px;width:48px;height:48px;border-radius:50%;border:1px solid #fff;background:rgba(0,0,0,.6);color:#fff;font-size:1.2rem;cursor:pointer}
/* the round button of the character sheet: it can be dragged somewhere else */
#mlFab{position:fixed!important;z-index:2147483010!important;right:12px;bottom:140px;width:56px;height:56px;border-radius:50%;border:2px solid var(--accent-ink);background:var(--accent);color:var(--accent-ink);font-size:1.5rem;line-height:1;padding:0;cursor:pointer;box-shadow:0 6px 20px rgba(0,0,0,.35);touch-action:none;display:grid;place-items:center}#mlFab[hidden]{display:none}#mlFab .mlU{position:absolute;top:-7px;right:-7px;margin:0;font-size:.85rem;border:2px solid var(--surface)}
@media (max-width:560px){#mlDlg{padding:0 0 var(--vb,0)}#mlDlg .mlW,#mlDlg.wide .mlW{max-width:none;max-height:calc(var(--vh,100vh) - 24px);border-radius:16px 16px 0 0;border-width:1px 0 0;padding:10px 12px 12px;box-shadow:0 -10px 40px rgba(0,0,0,.35)}#mlDlg.full .mlW{max-height:var(--vh,100vh);height:100%;border-radius:0}.mlT{height:min(38vh,calc(var(--vh,100vh) - 250px));min-height:90px}}
@media print{#mlDlg,#mlPop,#mlZ,#mlFab{display:none!important}}`; document.head.appendChild(s);
  }
  style(); document.addEventListener("visibilitychange", () => { if (document.visibilityState === "visible") draw(); });
  /* a button of a page: hidden when hide() says so, with the number of new messages */
  const badge = (b, label) => { const n = unread(), h = label + (n ? `<i class="mlU">${n}</i>` : ""); if (b._h !== h) { b._h = h; b.innerHTML = h; } b.setAttribute("aria-label", "Chat" + (n ? ", " + n + " new" : "")); };
  /* the round button, for a player: one tap opens the chat, another closes it. Its place is kept on the device */
  function fab(on) {
    let b = $("mlFab"); if (!b) { if (!on) return; b = document.createElement("button"); b.id = "mlFab"; b.type = "button"; b.title = "Chat with your DM. Drag it to move it"; document.body.appendChild(b); let g = null; const at = (x, y) => { b.style.left = Math.max(4, Math.min(innerWidth - 60, x)) + "px"; b.style.top = Math.max(4, Math.min(innerHeight - 60, y)) + "px"; b.style.right = b.style.bottom = "auto"; };
      const place = () => { try { const p = JSON.parse(localStorage.getItem("tavern-chat-at") || "null"); if (p) at(p[0] * innerWidth, p[1] * innerHeight); } catch (e) {} }; place(); addEventListener("resize", () => { if (!$("mlDlg") || $("mlDlg").hidden) place(); });
      b.addEventListener("pointerdown", e => { const q = b.getBoundingClientRect(); g = { x: e.clientX, y: e.clientY, l: q.left, t: q.top }; try { b.setPointerCapture(e.pointerId); } catch (x) {} }); b.addEventListener("pointermove", e => { if (!g) return; if (!g.m && Math.hypot(e.clientX - g.x, e.clientY - g.y) < 8) return; g.m = true; at(g.l + e.clientX - g.x, g.t + e.clientY - g.y); });
      b.addEventListener("pointerup", () => { if (g && g.m) { b._drag = Date.now(); const q = b.getBoundingClientRect(); try { localStorage.setItem("tavern-chat-at", JSON.stringify([q.left / innerWidth, q.top / innerHeight])); } catch (e) {} } g = null; }); b.addEventListener("pointercancel", () => { g = null; }); b.addEventListener("click", e => { e.stopPropagation(); if (Date.now() - num(b._drag) < 400) return; toggle(); }); }
    const d = $("mlDlg"); b.hidden = !on || !!d && !d.hidden; badge(b, "💬");
  }
  window.Chat = { fab, start, stop, open, toggle, close, view, unread, badge, zoom, on: f => { subs.push(f); }, get: getH, pic, keepPic, dropPic, state: () => M, refresh: draw, isOpen: () => { const d = $("mlDlg"); return !!d && !d.hidden; } };
})();

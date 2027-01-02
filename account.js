/* The Tavern — accounts.
   Username + password, no email. A recovery code replaces "forgot my password by email".

   How it works:
   - Each account has a long random secret (the "account key"). That key is the real
     Firebase password; nobody ever types it.
   - The account key is stored twice in logins/<username>, encrypted in the browser:
     once with the person's password, once with their recovery code.
     Firebase only ever sees the encrypted copies.
   - Signing in = decrypt the key with the password, then sign in to Firebase with it.
     Recovering = decrypt the key with the recovery code, then encrypt it again with a new password.
   - The tools already know how to sync with an account (they did it on claude.ai).
     This file gives them the same small interface (window.claude.use("db"/"user")), backed by Firebase.

   Load this file as a normal <script> in <head>, after firebase-config.js. */
(function () {
  "use strict";

  var SDK = "12.19.0";                          // Firebase web SDK version (www.gstatic.com/firebasejs/<version>/)
  var DOMAIN = "players.tavern.local";          // usernames become <username>@players.tavern.local inside Firebase; no email is ever sent
  var ITER = 310000;                            // PBKDF2 rounds: makes guessing passwords slow
  var CODE_ABC = "ABCDEFGHJKMNPQRSTVWXYZ23456789"; // no I, L, O, U, 0 or 1, so codes are easy to copy by hand
  var LOCAL_PREFIXES = ["dnd-2024-sheet-v2", "dnd-2024-roster-v1", "dnd-2024-dm-v1", "dnd-2024-table-v1"];
  var OWNER_KEY = "tavern-local-owner";
  // Every tool keeps its records in its own space: tools/<tool folder>/<user id>/<record>.
  // Add a new tool's folder name here so "Delete my account" also erases its data.
  var TOOL_IDS = ["character-sheet", "combat-tracker", "game-table"];
  var m = location.pathname.match(/\/tools\/([a-z0-9-]+)\//);
  var TOOL = m ? m[1] : (/\/admin\/(index\.html)?$/.test(location.pathname) ? "admin" : "home");
  // A test copy ("<tool>-beta") uses the same saved data as the regular tool.
  var DATA_TOOL = TOOL.replace(/-beta$/, "");
  function toolPath(p) { return String(p).replace(/^data\/users\//, "tools/" + DATA_TOOL + "/"); }

  /* ---------- anonymous statistics: one counter document per day, nothing about who ---------- */
  // stats/<YYYY-MM-DD>: browsers (once per browser per day), members (once per signed-in browser per day),
  // signins, signups, feedback, v_<page> (once per browser per day and page). Keys must match firestore.rules.
  function today() { var d = new Date(), z = function (n) { return (n < 10 ? "0" : "") + n; }; return d.getFullYear() + "-" + z(d.getMonth() + 1) + "-" + z(d.getDate()); }
  // A visit is marked as counted ("1") only once the server has it. While it is on its way the mark is "p<time>", so another
  // open tab doesn't count it too; if the page closes before the answer, the mark goes away and the next page counts it.
  var sending = {};
  function noStats() { try { return localStorage.getItem("tavern-nostats") === "1"; } catch (e) { return false; } }
  function bump(field, oncePerDay) {
    if (!B || !B.bump || TOOL === "admin" || (oncePerDay && noStats())) return;
    var day = today(), flag = "tavern-seen:" + day + ":" + field;
    if (oncePerDay) {
      if (sending[flag]) return;
      try { var f = localStorage.getItem(flag); if (f && (f.charAt(0) !== "p" || Date.now() - Number(f.slice(1)) < 60000)) return; localStorage.setItem(flag, "p" + Date.now()); } catch (e) {}
      sending[flag] = true;
    }
    B.bump("stats/" + day, field).then(function () { if (oncePerDay) { delete sending[flag]; try { localStorage.setItem(flag, "1"); } catch (e) {} } },
      function () { if (oncePerDay) { delete sending[flag]; try { localStorage.removeItem(flag); } catch (e) {} } });
  }
  window.addEventListener("pagehide", function () { Object.keys(sending).forEach(function (k) { try { localStorage.removeItem(k); } catch (e) {} }); });
  function pageVisit() { bump("browsers", true); if (DATA_TOOL === TOOL && !/[?&](embed|view)=/.test(location.search)) bump("v_" + TOOL.replace(/-/g, "_"), true); }
  (function tidy() { try { var d = today(), del = []; for (var i = 0; i < localStorage.length; i++) { var k = localStorage.key(i); if (k.indexOf("tavern-seen:") === 0 && k.indexOf("tavern-seen:" + d) !== 0) del.push(k); } del.forEach(function (k) { localStorage.removeItem(k); }); } catch (e) {} })();

  var cfg = window.TAVERN_FIREBASE || null;
  var makeBackend = window.TAVERN_TEST_BACKEND || (cfg && cfg.apiKey ? function () { return firebaseBackend(cfg); } : null);

  /* ---------- Firebase, behind a small interface ---------- */
  function firebaseBackend(conf) {
    var base = "https://www.gstatic.com/firebasejs/" + SDK + "/";
    return Promise.all([import(base + "firebase-app.js"), import(base + "firebase-auth.js"), import(base + "firebase-firestore.js")])
      .then(function (m) {
        var A = m[0], Au = m[1], F = m[2];
        var app = A.initializeApp(conf), auth = Au.getAuth(app), fs = F.getFirestore(app);
        function w(fn) {
          return function () {
            var a = arguments;
            return Promise.resolve().then(function () { return fn.apply(null, a); }).catch(function (e) {
              var er = new Error((e && e.message) || "error"); er.code = String((e && e.code) || "").replace(/^(auth|firestore)\//, ""); throw er;
            });
          };
        }
        return {
          onAuth: function (cb) { Au.onAuthStateChanged(auth, function (u) { cb(u ? { uid: u.uid, email: u.email } : null); }); },
          create: w(function (em, pw) { return Au.createUserWithEmailAndPassword(auth, em, pw).then(function (r) { return { uid: r.user.uid }; }); }),
          signIn: w(function (em, pw) { return Au.signInWithEmailAndPassword(auth, em, pw).then(function (r) { return { uid: r.user.uid }; }); }),
          signOut: w(function () { return Au.signOut(auth); }),
          reauth: w(function (em, pw) { return Au.reauthenticateWithCredential(auth.currentUser, Au.EmailAuthProvider.credential(em, pw)); }),
          deleteUser: w(function () { return Au.deleteUser(auth.currentUser); }),
          get: w(function (p) { return F.getDoc(F.doc(fs, p)).then(function (s) { return s.exists() ? s.data() : null; }); }),
          set: w(function (p, d) { return F.setDoc(F.doc(fs, p), d); }),
          del: w(function (p) { return F.deleteDoc(F.doc(fs, p)); }),
          list: w(function (p) { return F.getDocs(F.collection(fs, p)).then(function (q) { return q.docs.map(function (d) { return { id: d.id, data: d.data() }; }); }); }),
          count: w(function (p) { return F.getCountFromServer(F.collection(fs, p)).then(function (s) { return s.data().count; }); }),
          bump: w(function (p, field) { var o = {}; o[field] = F.increment(1); return F.setDoc(F.doc(fs, p), o, { merge: true }); }),
          update: w(function (p, d) { return F.updateDoc(F.doc(fs, p), d); }),
          watch: function (p, cb, bad) { return F.onSnapshot(F.doc(fs, p), function (s) { cb(s.exists() ? s.data() : null); }, bad); },
          watchList: function (p, cb, bad) { return F.onSnapshot(F.collection(fs, p), function (q) { cb(q.docs.map(function (d) { return { id: d.id, data: d.data() }; })); }, bad); }
        };
      });
  }

  /* ---------- small crypto helpers (Web Crypto, built into browsers) ---------- */
  var te = new TextEncoder(), td = new TextDecoder();
  function b64(buf) { var s = "", u = new Uint8Array(buf); for (var i = 0; i < u.length; i++) s += String.fromCharCode(u[i]); return btoa(s).replace(/\+/g, "-").replace(/\//g, "_").replace(/=+$/, ""); }
  function unb64(s) { s = s.replace(/-/g, "+").replace(/_/g, "/"); while (s.length % 4) s += "="; return Uint8Array.from(atob(s), function (c) { return c.charCodeAt(0); }); }
  function rnd(n) { return crypto.getRandomValues(new Uint8Array(n)); }
  function kdf(secret, salt, iter) {
    return crypto.subtle.importKey("raw", te.encode(secret), "PBKDF2", false, ["deriveKey"]).then(function (k) {
      return crypto.subtle.deriveKey({ name: "PBKDF2", salt: salt, iterations: iter, hash: "SHA-256" }, k, { name: "AES-GCM", length: 256 }, false, ["encrypt", "decrypt"]);
    });
  }
  function seal(plain, secret) {
    var s = rnd(16), i = rnd(12);
    return kdf(secret, s, ITER).then(function (key) { return crypto.subtle.encrypt({ name: "AES-GCM", iv: i }, key, te.encode(plain)); })
      .then(function (c) { return { s: b64(s), i: b64(i), c: b64(c), n: ITER }; });
  }
  function unseal(box, secret) {
    if (!box || !box.s) return Promise.resolve(null);
    return kdf(secret, unb64(box.s), box.n || ITER)
      .then(function (key) { return crypto.subtle.decrypt({ name: "AES-GCM", iv: unb64(box.i) }, key, unb64(box.c)); })
      .then(function (p) { return td.decode(p); }, function () { return null; });
  }
  function newCode() {
    var out = "";
    while (out.length < 16) { var b = rnd(1)[0]; if (b < 240) out += CODE_ABC[b % 30]; }
    return out.match(/.{4}/g).join("-");
  }
  function normCode(c) { return String(c || "").toUpperCase().replace(/[^A-Z0-9]/g, ""); }
  function normUser(u) { return String(u || "").trim().toLowerCase(); }
  function email(u) { return u + "@" + DOMAIN; }
  function fail(msg) { var e = new Error(msg); e.userMessage = msg; throw e; }
  function netMsg(e) {
    var c = (e && e.code) || "";
    if (c === "network-request-failed" || c === "unavailable") return "The tavern can't be reached. Check your internet connection and try again.";
    if (c === "too-many-requests") return "Too many tries in a row. Wait a few minutes, then try again.";
    return "Something went wrong (" + (c || "unknown error") + "). Try again.";
  }
  function friendly(e) { if (e && e.userMessage) throw e; fail(netMsg(e)); }

  /* ---------- local data of the tools in this browser ---------- */
  function clearLocal() {
    try {
      var del = [];
      for (var i = 0; i < localStorage.length; i++) {
        var k = localStorage.key(i);
        if (LOCAL_PREFIXES.some(function (p) { return k === p || k.indexOf(p + ":") === 0; })) del.push(k);
      }
      del.forEach(function (k) { localStorage.removeItem(k); });
      localStorage.removeItem(OWNER_KEY);
      // extra content opened by this account's access: it leaves with the account
      if (localStorage.getItem("tavern.grant")) { Object.keys(localStorage).forEach(function (k) { if (k.indexOf("tavern.pack.") === 0) localStorage.removeItem(k); }); localStorage.removeItem("tavern.grant"); }
    } catch (e) {}
    try { indexedDB.deleteDatabase("tavern-handouts"); } catch (e) {} // pictures the DM sent
    try { indexedDB.deleteDatabase("tavern-table"); } catch (e) {} // the maps and pictures of the Game Table
  }
  // Characters left in this browser by someone else's account must not be uploaded to a new account.
  // Characters made without any account are kept: they move into the first account that signs in here.
  function claimLocal(uid) {
    try {
      var owner = localStorage.getItem(OWNER_KEY);
      if (owner && owner !== uid) clearLocal();
      localStorage.setItem(OWNER_KEY, uid);
    } catch (e) {}
  }

  /* ---------- state ---------- */
  var B = null, cur = null, listeners = [], readyResolve;
  var ready = new Promise(function (r) { readyResolve = r; });
  var available = !!makeBackend;

  function usernameOf(u) { return u && u.email ? u.email.split("@")[0] : ""; }
  function emit() {
    listeners.forEach(function (f) { try { f(api.user()); } catch (e) {} });
    var pill = document.getElementById("tavernHome");
    if (pill) pill.textContent = cur ? "⌂ The Tavern · " + usernameOf(cur) : "⌂ The Tavern";
  }

  var backendP = available ? Promise.resolve().then(makeBackend).then(function (b) {
    B = b;
    var first = true;
    B.onAuth(function (u) {
      cur = u; if (u) { claimLocal(u.uid); bump("members", true); }
      if (first) { first = false; readyResolve(); pageVisit(); }
      if (document.readyState === "loading") document.addEventListener("DOMContentLoaded", emit, { once: true }); else emit();
    });
    return b;
  }).catch(function (e) {
    available = false; readyResolve();
    if (window.console) console.warn("Tavern accounts unavailable:", e);
    return null;
  }) : Promise.resolve(null);
  if (!available) readyResolve();
  function need() { return backendP.then(function (b) { if (!b) fail("Accounts are not available right now. Your tools still save in this browser."); return b; }); }
  function getLogin(u) { return B.get("logins/" + u).catch(friendly); }

  /* ---------- public API used by the home page ---------- */
  var api = {
    get available() { return available; },
    ready: ready,
    user: function () { return cur ? { uid: cur.uid, username: usernameOf(cur) } : null; },
    onChange: function (f) { listeners.push(f); },
    rules: { userMin: 3, userMax: 20, passMin: 6 },

    signUp: function (user, pass) {
      var u = normUser(user), K, R, boxes;
      return need().then(function () {
        if (!/^[a-z0-9_-]{3,20}$/.test(u)) fail("Pick a username of 3 to 20 characters: letters, numbers, - or _.");
        if (String(pass || "").length < 6) fail("Your password needs at least 6 characters.");
        return getLogin(u);
      }).then(function (ex) {
        if (ex) fail("The username “" + u + "” is already taken. Try another one.");
        K = b64(rnd(32)); R = newCode();
        return Promise.all([seal(K, pass), seal(K, normCode(R))]);
      }).then(function (b) {
        boxes = b;
        return B.create(email(u), K).catch(function (e) {
          if (e.code === "email-already-in-use") fail("The username “" + u + "” is already taken. Try another one.");
          friendly(e);
        });
      }).then(function (r) {
        return B.set("logins/" + u, { uid: r.uid, v: 1, p: boxes[0], r: boxes[1], created: Date.now() }).catch(function () {
          return B.deleteUser().catch(function () {}).then(function () { return B.signOut().catch(function () {}); })
            .then(function () { fail("The account couldn't be finished. Try again."); });
        });
      }).then(function () { bump("signups"); return { username: u, code: R }; });
    },

    signIn: function (user, pass) {
      var u = normUser(user), isTemp = false;
      return need().then(function () { if (!u || !pass) fail("Enter your username and your password."); return getLogin(u); })
        .then(function (L) { if (!L) fail("No account uses the username “" + u + "”."); isTemp = !!L.t; return unseal(L.p, pass); })
        .then(function (K) { if (!K) fail("Wrong password. If you forgot it, use your recovery code."); return B.signIn(email(u), K).catch(friendly); })
        .then(function () { bump("signins"); return { username: u, temp: isTemp }; });
    },

    // After a reset by the site owner (reset-password.mjs): the player replaces the temporary password and gets a new recovery code.
    finishReset: function (tempPass, newPass) {
      var u, L, K, R;
      return need().then(function () {
        if (!cur) fail("Sign in first.");
        if (String(newPass || "").length < 6) fail("Your new password needs at least 6 characters.");
        if (newPass === tempPass) fail("Choose a password that is different from the temporary one.");
        u = usernameOf(cur); return getLogin(u);
      }).then(function (l) { L = l; return unseal(L && L.p, tempPass); })
        .then(function (k) { K = k; if (!K) fail("The temporary password is wrong."); R = newCode(); return Promise.all([seal(K, newPass), seal(K, normCode(R))]); })
        .then(function (b) { L.p = b[0]; L.r = b[1]; delete L.t; return B.set("logins/" + u, L).catch(friendly); })
        .then(function () { return { username: u, code: R }; });
    },
    // true while the signed-in person still has a temporary password
    needsPassword: function () { return need().then(function () { return cur ? getLogin(usernameOf(cur)) : null; }).then(function (L) { return !!(L && L.t); }, function () { return false; }); },

    recover: function (user, code, newPass) {
      var u = normUser(user), L, K;
      return need().then(function () {
        if (!u || !normCode(code)) fail("Enter your username and your recovery code.");
        if (String(newPass || "").length < 6) fail("Your new password needs at least 6 characters.");
        return getLogin(u);
      }).then(function (l) { L = l; if (!L) fail("No account uses the username “" + u + "”."); return unseal(L.r, normCode(code)); })
        .then(function (k) { K = k; if (!K) fail("This recovery code doesn't match that username. Check each character."); return B.signIn(email(u), K).catch(friendly); })
        .then(function () { return seal(K, newPass); })
        .then(function (p) { L.p = p; return B.set("logins/" + u, L).catch(friendly); })
        .then(function () { bump("signins"); return { username: u }; });
    },

    changePassword: function (oldPass, newPass) {
      var u, L, K;
      return need().then(function () {
        if (!cur) fail("Sign in first.");
        if (String(newPass || "").length < 6) fail("Your new password needs at least 6 characters.");
        u = usernameOf(cur); return getLogin(u);
      }).then(function (l) { L = l; return unseal(L && L.p, oldPass); })
        .then(function (k) { K = k; if (!K) fail("Your current password is wrong."); return seal(K, newPass); })
        .then(function (p) { L.p = p; return B.set("logins/" + u, L).catch(friendly); });
    },

    newRecoveryCode: function (pass) {
      var u, L, R;
      return need().then(function () { if (!cur) fail("Sign in first."); u = usernameOf(cur); return getLogin(u); })
        .then(function (l) { L = l; return unseal(L && L.p, pass); })
        .then(function (K) { if (!K) fail("Wrong password."); R = newCode(); return seal(K, normCode(R)); })
        .then(function (r) { L.r = r; return B.set("logins/" + u, L).catch(friendly); })
        .then(function () { return { code: R }; });
    },

    signOut: function () {
      return need().then(function () { return B.signOut().catch(friendly); }).then(function () { clearLocal(); });
    },

    // Feedback works without an account. Only the site owner can read it (Firebase console → Firestore → feedback).
    sendFeedback: function (o) {
      o = o || {};
      var msg = String(o.message || "").trim().slice(0, 2000);
      return backendP.then(function (b) {
        if (!b) fail("Feedback can't be sent right now. Check your internet connection and try again later.");
        if (!msg) fail("Write a message first.");
        var d = {
          kind: ["idea", "problem", "other"].indexOf(o.kind) >= 0 ? o.kind : "other",
          message: msg,
          page: String(o.page || "home").slice(0, 40),
          version: String(o.version || "").slice(0, 20),
          created: Date.now()
        };
        if (o.withUser && cur) d.user = usernameOf(cur);
        var shot = typeof o.shot === "string" && o.shot.indexOf("data:image/") === 0 && o.shot.length <= 900000 ? o.shot : null;
        if (shot) d.shot = true;
        var id = Array.prototype.map.call(rnd(15), function (x) { return "abcdefghijklmnopqrstuvwxyz0123456789"[x % 36]; }).join("");
        return B.set("feedback/" + id, d).catch(friendly)
          .then(function () { return shot ? B.set("feedbackShots/" + id, { data: shot, created: d.created }).catch(function () { fail("Your message was sent, but the screenshot couldn't be. Try sending it again with a smaller image."); }) : null; })
          .then(function () { bump("feedback"); });
      });
    },

    deleteAccount: function (pass) {
      var u, uid, K;
      return need().then(function () { if (!cur) fail("Sign in first."); u = usernameOf(cur); uid = cur.uid; return getLogin(u); })
        .then(function (L) { return unseal(L && L.p, pass); })
        .then(function (k) { K = k; if (!K) fail("Wrong password."); return B.reauth(email(u), K).catch(friendly); })
        .then(function () {
          return gamesOf(uid).then(function (o) { toLeave = o; });
        })
        .then(function () {
          return Promise.all(TOOL_IDS.concat("handouts").map(function (t) {
            var col = "tools/" + t + "/" + uid;
            return B.list(col).then(function (docs) { return Promise.all(docs.map(function (d) { return B.del(col + "/" + d.id); })); });
          })).catch(friendly);
        })
        .then(function () { return leaveGames(uid); })
        .then(function () { return B.del("grants/" + uid).catch(function () {}); })
        .then(function () { return B.del("logins/" + u).catch(friendly); })
        .then(function () { return B.deleteUser().catch(friendly); })
        .then(function () { clearLocal(); });
    }
  };
  /* ---------- online games of the Game Table: games/<id>, codes/<CODE> (see firestore.rules) ---------- */
  var toLeave = null;
  function jsonOf(p) { return B.get(p).then(function (d) { try { return d ? JSON.parse(d.json) : null; } catch (e) { return null; } }, function () { return null; }); }
  function gamesOf(uid) { return Promise.all([jsonOf("tools/game-table/" + uid + "/state"), jsonOf("tools/game-table/" + uid + "/games")]).then(function (r) { var k = null; try { k = JSON.parse(localStorage.getItem("dnd-2024-table-v1:game") || "null"); } catch (e) {} var s = r[0] && r[0].st || {}, L = [s.game, k && k.uid === uid && !k.end ? k : null].concat(s.games || []), o = null; try { o = JSON.parse(localStorage.getItem("dnd-2024-table-v1:games") || "null"); } catch (e) {} if (o && o.uid === uid) L = L.concat(o.L || []); var seen = {}; L = L.filter(function (x) { if (!x || !x.g || seen[x.g]) return false; seen[x.g] = 1; return true; }); return { mine: L, joined: (r[1] && r[1].L) || [] }; }); }
  function endGame(g, code) {
    var b = "games/" + g + "/", soft = function () {};
    return (code ? B.del("codes/" + code).catch(soft) : Promise.resolve())
      .then(function () { return Promise.all(["moves", "sync", "pub", "chat", "post", "hand", "members"].map(function (c) { return B.list(b + c).then(function (L) { return Promise.all(L.map(function (d) { return B.del(b + c + "/" + d.id).catch(soft); })); }, soft); })); })
      .then(function () { return B.del("games/" + g).catch(soft); });
  }
  function leaveGames(uid) {
    var o = toLeave || { joined: [] }, soft = function () {}; toLeave = null;
    return Promise.all(o.joined.map(function (r) { return Promise.all(["moves", "chat", "post"].map(function (c) { return B.del("games/" + r.g + "/" + c + "/" + uid).catch(soft); })).then(function () { return B.del("games/" + r.g + "/members/" + uid).catch(soft); }); }))
      .then(function () { return Promise.all((o.mine || []).map(function (m) { return endGame(m.g, m.code); })); });
  }
  var inGames = function (fn) { return function (p) { var a = arguments; if (!/^(games|codes|rules)\//.test(p)) return Promise.reject(new Error("path")); return need().then(function () { return B[fn].apply(null, a); }).catch(function (e) { throw mapErr(e); }); }; };
  api.games = {
    get: inGames("get"), set: inGames("set"), update: inGames("update"), del: inGames("del"), end: endGame,
    watch: function (p, cb, bad) { return B ? B.watch(p, cb, function (e) { if (bad) bad(mapErr(e)); }) : function () {}; },
    watchList: function (p, cb, bad) { return B ? B.watchList(p, cb, function (e) { if (bad) bad(mapErr(e)); }) : function () {}; },
    // the games this person joined as a player: [{g, n, dm, cid, name, at}], one record in their own account
    loadMine: function () { return cur && B ? jsonOf("tools/game-table/" + cur.uid + "/games").then(function (r) { return (r && r.L) || []; }) : Promise.resolve([]); },
    saveMine: function (L) { return cur && B ? B.set("tools/game-table/" + cur.uid + "/games", { json: JSON.stringify({ L: L }), updated: Date.now(), v: 1 }).catch(function () {}) : Promise.resolve(); },
    id: function (n) { var o = "", b; while (o.length < n) { b = rnd(1)[0]; if (b < 240) o += CODE_ABC[b % 30]; } return o; }
  };
  /* small private records of this person, apart from the tools: the pictures of the handouts they received (chat.js) */
  var minePath = function (k, id) { if (!cur) throw new Error("signed out"); return "tools/" + k + "/" + cur.uid + "/" + id; };
  api.mine = {
    get: function (k, id) { return need().then(function () { return jsonOf(minePath(k, id)); }); },
    set: function (k, id, o) { return need().then(function () { return B.set(minePath(k, id), { json: JSON.stringify(o), updated: Date.now(), v: 1 }); }); },
    del: function (k, id) { return need().then(function () { return B.del(minePath(k, id)); }); }
  };
  /* ---------- owner page (only works for usernames listed in the "admins" collection) ---------- */
  api.admin = {
    check: function () { return backendP.then(function (b) { if (!b || !cur) return false; return b.get("admins/" + usernameOf(cur)).then(function (d) { return !!d; }, function () { return false; }); }); },
    feedback: function () { return need().then(function () { return B.list("feedback").catch(friendly); }); },
    shot: function (id) { return need().then(function () { return B.get("feedbackShots/" + id).catch(friendly); }).then(function (d) { return d && d.data; }); },
    setStatus: function (id, s) { return need().then(function () { return B.update("feedback/" + id, { status: s }).catch(friendly); }); },
    remove: function (id, hasShot) {
      return need().then(function () { return hasShot ? B.del("feedbackShots/" + id).catch(function () {}) : null; })
        .then(function () { return B.del("feedback/" + id).catch(friendly); });
    },
    stats: function () { return need().then(function () { return B.list("stats").catch(friendly); }); },
    accounts: function () { return need().then(function () { return B.count("logins").catch(friendly); }); },
    // every account, oldest data first: [{user, uid, created}], and who has the extra content: {uid: {k, kid, user, at}}
    people: function () { return need().then(function () { return B.list("logins").catch(friendly); }).then(function (L) { return L.map(function (d) { return { user: d.id, uid: d.data.uid, created: d.data.created || 0 }; }); }); },
    grants: function () { return need().then(function () { return B.list("grants"); }).then(function (L) { var o = {}; L.forEach(function (d) { o[d.id] = d.data; }); return o; }); },
    grant: function (uid, d) { return need().then(function () { return B.set("grants/" + uid, d).catch(friendly); }); },
    revoke: function (uid) { return need().then(function () { return B.del("grants/" + uid).catch(friendly); }); },
    // players of the games the owner runs: {uid: [game name, ...]}
    myPlayers: function () {
      return need().then(function () { return gamesOf(cur.uid); }).then(function (r) {
        var o = {};
        return Promise.all(r.mine.map(function (g) { return B.list("games/" + g.g + "/members").then(function (L) { L.forEach(function (m) { (o[m.id] = o[m.id] || []).push(g.n || "Game"); }); }, function () {}); })).then(function () { return o; });
      });
    }
  };
  // Extra content for the signed-in account. Resolves to its access, null (no access, or nobody signed in), or undefined (can't tell: offline).
  api.access = function () {
    return backendP.then(function (b) {
      if (!b) return undefined;
      return ready.then(function () { return cur ? b.get("grants/" + cur.uid) : null; }).catch(function (e) { return e && e.code === "permission-denied" ? null : undefined; });
    });
  };
  // Table code: the key that unlocks the extra content, wrapped with the code. Anyone can read the wrapped key; only the owner can change it.
  api.tableCode = {
    read: function () { return backendP.then(function (b) { return b ? b.get("config/tableCode") : null; }); },
    readAdmin: function () { return need().then(function () { return B.get("config/tableCodeAdmin").catch(friendly); }); },
    write: function (pub, priv) { return need().then(function () { return B.set("config/tableCode", pub).then(function () { return B.set("config/tableCodeAdmin", priv); }).catch(friendly); }); },
    kdf: kdf, b64: b64, unb64: unb64, rnd: rnd
  };
  window.Tavern = api;

  /* ---------- the bridge the tools already understand ---------- */
  if (!available) return;
  function mapErr(e) {
    var c = (e && e.code) || "", er = new Error((e && e.message) || "error");
    er.code = c === "permission-denied" || c === "unauthenticated" ? "not_granted" : c === "resource-exhausted" ? "quota_exceeded" : "unavailable";
    return er;
  }
  // Firestore can't hold arrays inside arrays, which the tools use; each record is stored as one JSON text.
  function pack(o) { return { json: JSON.stringify(o), updated: o && typeof o.updated === "number" ? o.updated : Date.now(), v: 1 }; }
  function unpack(d) { if (d && typeof d.json === "string") { try { return JSON.parse(d.json); } catch (e) { return {}; } } return d; }
  function docApi(p) {
    p = toolPath(p);
    return {
      get: function () { return B.get(p).then(function (d) { return { exists: !!d, data: function () { return unpack(d); } }; }, function (e) { throw mapErr(e); }); },
      set: function (o) { return B.set(p, pack(o)).catch(function (e) { throw mapErr(e); }); },
      remove: function () { return B.del(p).catch(function (e) { throw mapErr(e); }); }
    };
  }
  var DB = {
    doc: docApi,
    collection: function (p) {
      return {
        get: function () { return B.list(toolPath(p)).then(function (L) { return { docs: L.map(function (x) { return { id: x.id, data: function () { return unpack(x.data); } }; }) }; }, function (e) { throw mapErr(e); }); },
        doc: function (id) { return docApi(p + "/" + id); }
      };
    }
  };
  window.claude = {
    use: function (name) {
      if (name === "user") return ready.then(function () { return { id: function () { return Promise.resolve(cur ? cur.uid : null); } }; });
      if (name === "db") return ready.then(function () { return cur && B ? DB : null; });
      return Promise.resolve(null);
    }
  };
})();

/* The Tavern — joining an online game of the Game Table as a player.
   Used by the character sheet (Hit Points and conditions) and by the Game Table (the map). It needs account.js.
   A person can be in several games, each with its own character. A record {g,n,dm,cid,name,at} is kept for each game: in this browser, and in the player's own account. */
(function () {
  "use strict";
  var KEY = "dnd-2024-table-v1:join", T = window.Tavern;
  function read() { try { var L = JSON.parse(localStorage.getItem(KEY) || "[]"); return Array.isArray(L) ? L : []; } catch (e) { return []; } }
  function write(L) { try { localStorage.setItem(KEY, JSON.stringify(L)); } catch (e) {} L2.forEach(function (f) { try { f(); } catch (e) {} }); return T && T.games ? T.games.saveMine(L) : Promise.resolve(); }
  var L2 = [];
  window.addEventListener("storage", function (e) { if (e.key === KEY) L2.forEach(function (f) { try { f(); } catch (x) {} }); });
  function say(m) { var e = new Error(m); e.userMessage = m; return e; }
  function net(e) { return e && e.userMessage ? e : say(e && e.code === "not_granted" ? "The site isn't ready for online games yet: its owner has to publish the new rules in Firebase." : "The tavern can't be reached. Check your internet connection and try again."); }
  function normCode(c) { return String(c || "").toUpperCase().replace(/[^A-Z0-9]/g, ""); }
  function me() { return T && T.user ? T.user() : null; }
  /* the games this person runs as a DM, in this browser: shared by the Combat Tracker and the Game Table. x = games that have ended. */
  var DK = "dnd-2024-table-v1:games";
  function dm() { var u = me(), o = null; try { o = JSON.parse(localStorage.getItem(DK) || "null"); } catch (e) {} return u && o && o.uid === u.uid ? { uid: u.uid, L: o.L || [], x: o.x || [] } : { uid: u ? u.uid : "", L: [], x: [] }; }
  function dmSave(o) { if (!o.uid) return; var j = JSON.stringify(o); try { if (localStorage.getItem(DK) !== j) localStorage.setItem(DK, j); } catch (e) {} }
  var DM = {
    key: DK,
    list: function () { return dm().L; },
    ended: function (g) { return dm().x.indexOf(g) >= 0; },
    put: function (L) { var o = dm(); L.forEach(function (r) { if (!r || !r.g || o.x.indexOf(r.g) >= 0) return; var q = o.L.filter(function (x) { return x.g === r.g; })[0]; if (q) { if (r.code) q.code = r.code; } else o.L.push({ g: r.g, n: r.n, code: r.code || "" }); }); dmSave(o); },
    end: function (g) { var o = dm(); o.L = o.L.filter(function (x) { return x.g !== g; }); if (o.x.indexOf(g) < 0) o.x.push(g); o.x = o.x.slice(-40); dmSave(o); }
  };
  var G = window.GameLink = {
    dm: DM,
    ready: T ? T.ready : Promise.resolve(),
    me: me, mine: read, normCode: normCode, net: net, say: say,
    onChange: function (f) { L2.push(f); },
    // the list of the account, for a device where the games were not joined
    load: function () {
      if (!me()) return Promise.resolve(read());
      return T.games.loadMine().then(function (L) { var a = read(), n = 0; L.forEach(function (r) { if (!a.some(function (x) { return x.g === r.g; })) { a.push(r); n++; } }); if (n) { try { localStorage.setItem(KEY, JSON.stringify(a)); } catch (e) {} L2.forEach(function (f) { f(); }); } return a; });
    },
    find: function (code) {
      code = normCode(code);
      if (!me()) return Promise.reject(say("Sign in to your Tavern account first."));
      if (code.length !== 6) return Promise.reject(say("A game code has 6 letters and numbers."));
      return T.games.get("codes/" + code).then(function (d) { if (!d) throw say("No game uses this code. Ask your DM for the current one."); return d; }).catch(function (e) { throw net(e); });
    },
    // d: what find() gave; c: {cid, name, snap (what the DM sees), por (small portrait)}
    ask: function (d, c) {
      var u = me(); if (d.o === u.uid) return Promise.reject(say("This is your own game. Players join it from their own account."));
      return T.games.set("games/" + d.g + "/members/" + u.uid, { ok: false, who: "", user: u.username, c: JSON.stringify(c.snap || { name: c.name }), p: c.por || "", v: Date.now() })
        .catch(function (e) { if (e && e.code === "not_granted") return T.games.del("games/" + d.g + "/members/" + u.uid).then(function () { return T.games.set("games/" + d.g + "/members/" + u.uid, { ok: false, who: "", user: u.username, c: JSON.stringify(c.snap || { name: c.name }), p: c.por || "", v: Date.now() }); }); throw e; })
        .then(function () { // a character plays in one game at a time: it leaves the one before
          var soft = function () {}; read().forEach(function (r) { if (c.cid && r.cid === c.cid && r.g !== d.g) T.games.del("games/" + r.g + "/moves/" + u.uid).catch(soft).then(function () { return T.games.del("games/" + r.g + "/members/" + u.uid).catch(soft); }); });
          var L = read().filter(function (r) { return r.g !== d.g && !(c.cid && r.cid === c.cid); }), r = { g: d.g, n: d.n, dm: d.u, cid: c.cid || "", name: c.name, at: Date.now() }; L.unshift(r); return write(L).then(function () { return r; }); })
        .catch(function (e) { throw net(e); });
    },
    // another character in the same game: the DM's tool sees it in what the sheet sends (cid) and does not have to accept again
    swap: function (g, c) { return write(read().filter(function (r) { return r.g === g || r.cid !== c.cid; }).map(function (r) { return r.g === g ? Object.assign({}, r, { cid: c.cid, name: c.name }) : r; })); },
    drop: function (g) { return write(read().filter(function (r) { return r.g !== g; })); },
    leave: function (g) {
      var u = me(), soft = function () {};
      return (u ? T.games.del("games/" + g + "/moves/" + u.uid).catch(soft).then(function () { return T.games.del("games/" + g + "/members/" + u.uid).catch(soft); }) : Promise.resolve()).then(function () { return G.drop(g); });
    }
  };
})();

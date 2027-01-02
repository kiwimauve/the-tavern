#!/usr/bin/env node
/* The Tavern: gives a temporary password to a player who lost both their password and their recovery code.
   Only the owner of the Firebase project can run it, in Google Cloud Shell (the owner page gives the command):
     node reset-password.mjs <username> --project <firebase project id>
   What it does: a new random account key in Firebase Authentication, the same key encrypted with a temporary password in logins/<username>.
   The characters are not touched: they stay under the same user id. The old password and the old recovery code stop working.
   At the next sign-in, the site asks the player to choose their own password and gives them a new recovery code.
   Nothing secret is in this file: without the owner's Google sign-in, Google refuses the requests. */
import { execFileSync } from "node:child_process";
const { subtle } = globalThis.crypto || {}, ITER = 310000, ABC = "ABCDEFGHJKMNPQRSTVWXYZ23456789"; // same values as account.js
const say = (...a) => console.log(...a), stop = m => { console.error("\n✗ " + m + "\n"); process.exit(1); };
const a = process.argv.slice(2), i = a.indexOf("--project"), project = i >= 0 ? a.splice(i, 2)[1] : "", user = String(a[0] || "").trim().toLowerCase();
if (!subtle || typeof fetch !== "function") stop("This needs Node 18 or newer. Run it in Google Cloud Shell.");
if (!/^[a-z0-9_-]{3,20}$/.test(user)) stop("Give the username of the player: 3 to 20 letters, numbers, - or _.");
if (!/^[a-z0-9-]{4,40}$/.test(project || "")) stop("Give the Firebase project: --project <id>.");

const te = new TextEncoder(), rnd = n => crypto.getRandomValues(new Uint8Array(n)), b64 = b => Buffer.from(b).toString("base64url");
async function seal(plain, secret) {
  const s = rnd(16), iv = rnd(12), k = await subtle.importKey("raw", te.encode(secret), "PBKDF2", false, ["deriveKey"]);
  const key = await subtle.deriveKey({ name: "PBKDF2", salt: s, iterations: ITER, hash: "SHA-256" }, k, { name: "AES-GCM", length: 256 }, false, ["encrypt"]);
  return { s: b64(s), i: b64(iv), c: b64(await subtle.encrypt({ name: "AES-GCM", iv }, key, te.encode(plain))), n: ITER };
}
function tempPassword() { let o = ""; while (o.length < 12) { const b = rnd(1)[0]; if (b < 240) o += ABC[b % 30]; } return o.match(/.{4}/g).join("-"); }

let token = process.env.TAVERN_TOKEN || "";
if (!token) try { token = execFileSync("gcloud", ["auth", "print-access-token"], { encoding: "utf8", stdio: ["inherit", "pipe", "inherit"] }).trim(); }
  catch (e) { stop("Google didn't give access. Run this in Cloud Shell, with the Google account that owns the Firebase project, and accept “Authorize”."); }
const AUTH = process.env.TAVERN_AUTH_URL || "https://identitytoolkit.googleapis.com/v1", FS = process.env.TAVERN_FS_URL || "https://firestore.googleapis.com/v1";
async function call(method, url, body) {
  const r = await fetch(url, { method, headers: { Authorization: "Bearer " + token, "x-goog-user-project": project, "Content-Type": "application/json" }, body: body && JSON.stringify(body) });
  const t = await r.text(); let j = {}; try { j = JSON.parse(t); } catch (e) {}
  if (!r.ok) { const e = new Error((j.error && j.error.message) || "HTTP " + r.status); e.status = r.status; throw e; } return j;
}
const doc = `${FS}/projects/${project}/databases/(default)/documents/logins/${user}`;
const box = b => ({ mapValue: { fields: { s: { stringValue: b.s }, i: { stringValue: b.i }, c: { stringValue: b.c }, n: { integerValue: String(b.n) } } } });

let L; try { L = await call("GET", doc); } catch (e) { stop(e.status === 404 ? `No account uses the username “${user}”. Nothing was changed.` : "The account couldn't be read, nothing was changed: " + e.message); }
const uid = L.fields && L.fields.uid && L.fields.uid.stringValue; if (!uid) stop("This account is incomplete. Nothing was changed.");
const key = b64(rnd(32)), pass = tempPassword(), p = await seal(key, pass);
try { await call("POST", `${AUTH}/projects/${project}/accounts:update`, { localId: uid, password: key }); }
catch (e) { stop("Firebase refused the new key, nothing was changed: " + e.message); }
/* "t" tells the site that this password is temporary; "r" is left out of the document: the old recovery code opens nothing now */
try { await call("PATCH", doc + "?updateMask.fieldPaths=p&updateMask.fieldPaths=r&updateMask.fieldPaths=t&currentDocument.exists=true", { fields: { p: box(p), t: { integerValue: "1" } } }); }
catch (e) { stop(`The reset stopped halfway (${e.message}). “${user}” can't sign in until you run the same command again.`); }
say(`\n✓ Done for “${user}”.\n\n   Temporary password:  ${pass}\n`);
say("Give it to the player privately. They sign in with it on the home page, then choose their own password.\nTheir characters are still there. Their old password and recovery code no longer work, and they are signed out everywhere within an hour.\n");

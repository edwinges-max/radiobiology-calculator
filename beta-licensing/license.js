// Beta licensing module (NOT wired into index.html yet).
// A licence key is  base64url(payload JSON) + "." + base64url(ECDSA P-256 / SHA-256 signature).
// payload = {n: tester name, e: expiry date "YYYY-MM-DD", i: issue date, v: 1}
// The app only holds the PUBLIC key, so nobody can make keys without the private key kept by the author.
const BetaLicense = (() => {
  const b64u = u8 => btoa(String.fromCharCode(...u8)).replace(/\+/g, '-').replace(/\//g, '_').replace(/=+$/, '');
  const ub64u = s => Uint8Array.from(atob(s.replace(/-/g, '+').replace(/_/g, '/') + '==='.slice((s.length + 3) % 4)), c => c.charCodeAt(0));
  const ALG = {name: 'ECDSA', namedCurve: 'P-256'}, SIG = {name: 'ECDSA', hash: 'SHA-256'};
  const todayISO = (d = new Date()) => `${d.getFullYear()}-${String(d.getMonth() + 1).padStart(2, '0')}-${String(d.getDate()).padStart(2, '0')}`;

  async function generateKeyPair(){
    const kp = await crypto.subtle.generateKey(ALG, true, ['sign', 'verify']);
    return {privateJwk: await crypto.subtle.exportKey('jwk', kp.privateKey), publicJwk: await crypto.subtle.exportKey('jwk', kp.publicKey)};
  }
  async function issue(privateJwk, name, expiry){
    if (!name || !/^\d{4}-\d{2}-\d{2}$/.test(expiry)) throw new Error('Name and expiry (YYYY-MM-DD) are required.');
    const key = await crypto.subtle.importKey('jwk', privateJwk, ALG, false, ['sign']);
    const body = b64u(new TextEncoder().encode(JSON.stringify({n: name, e: expiry, i: todayISO(), v: 1})));
    const sig = new Uint8Array(await crypto.subtle.sign(SIG, key, new TextEncoder().encode(body)));
    return body + '.' + b64u(sig);
  }
  // Returns {ok, name, expiry, daysLeft, reason}
  async function verify(publicJwk, licence, now = new Date()){
    try {
      const [body, sig] = String(licence).trim().split('.');
      if (!body || !sig) return {ok: false, reason: 'Invalid key format.'};
      const key = await crypto.subtle.importKey('jwk', publicJwk, ALG, false, ['verify']);
      const good = await crypto.subtle.verify(SIG, key, ub64u(sig), new TextEncoder().encode(body));
      if (!good) return {ok: false, reason: 'Key not valid for this application.'};
      const p = JSON.parse(new TextDecoder().decode(ub64u(body)));
      // Compare calendar dates in the device's local time: valid through the whole expiry day.
      const today = todayISO(now), daysLeft = Math.round((Date.parse(p.e) - Date.parse(today)) / 864e5);
      if (today > p.e) return {ok: false, name: p.n, expiry: p.e, daysLeft, reason: `Beta licence expired on ${p.e}. Ask for the current version.`};
      return {ok: true, name: p.n, expiry: p.e, daysLeft};
    } catch (e) { return {ok: false, reason: 'Invalid key.'}; }
  }
  const watermark = r => `BETA, not for clinical use. Licensed to ${r.name} until ${r.expiry}.`;
  return {generateKeyPair, issue, verify, watermark, todayISO};
})();
if (typeof module !== 'undefined') module.exports = BetaLicense;

// node beta-licensing/test_license.js
const L = require('./license.js');
(async () => {
  const kp = await L.generateKeyPair(), other = await L.generateKeyPair();
  const key = await L.issue(kp.privateJwk, 'Dr. Test', '2027-03-31');
  const check = (name, cond) => { console.log((cond ? 'PASS ' : 'FAIL ') + name); if (!cond) process.exitCode = 1; };
  const ok = await L.verify(kp.publicJwk, key, new Date('2027-01-15T12:00:00'));
  check('valid key accepted, 75 days left', ok.daysLeft === 75 && ok.ok && ok.name === 'Dr. Test' && ok.expiry === '2027-03-31');
  check('expired key rejected', !(await L.verify(kp.publicJwk, key, new Date('2027-04-01T00:00:01'))).ok);
  check('last day still valid', (await L.verify(kp.publicJwk, key, new Date('2027-03-31T23:59:00'))).ok);
  const [body, sig] = key.split('.');
  const forged = Buffer.from(JSON.stringify({n: 'Dr. Test', e: '2030-12-31', i: '2026-12-18', v: 1})).toString('base64url') + '.' + sig;
  check('edited expiry rejected', !(await L.verify(kp.publicJwk, forged)).ok);
  check('key from another pair rejected', !(await L.verify(other.publicJwk, key)).ok);
  check('garbage rejected', !(await L.verify(kp.publicJwk, 'abc')).ok);
  check('watermark text', L.watermark(ok) === 'BETA, not for clinical use. Licensed to Dr. Test until 2027-03-31.');
  console.log('key length', key.length);
})();

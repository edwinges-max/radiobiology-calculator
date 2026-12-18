# Beta licensing: pending, not active

Status: built and tested, **not wired into `index.html`**. Activate only when the author says so, on a stable version.

## What it does

- Each tester gets a personal key with their name and an expiry date, signed with the author's private key (ECDSA P-256).
- The app verifies the key offline with the public key. Nobody can create keys without the private key.
- While valid: normal use, banner "Beta, licensed to NAME until DATE".
- After expiry: calculations and the report are blocked; saved data can still be exported (Excel and backup) so nothing is lost.
- Every Word/PDF report carries the watermark "BETA, not for clinical use. Licensed to NAME until DATE."

Limitation: it is a client side check. Someone who edits the HTML or changes the device clock can bypass it. Its purpose is traceability and making sure unvalidated beta builds stop being used, not copy protection.

## Activation steps

1. Open `keygen.html`, generate the key pair once, store the private key safely (not in the repository).
2. Paste the public key into `index.html` as `const BETA_PUBLIC_KEY = {...}`.
3. Inline `license.js` into `index.html` (single file app).
4. Add the activation screen: on load, read the key from `localStorage` (`radiobio.beta.key.v1`); if missing or invalid, show a key entry box and the reason from `BetaLicense.verify`.
5. Gate `calc()`, `report()`, the Word download and printing on a valid licence; leave the patient database export available.
6. Add `BetaLicense.watermark(result)` to the report page header and to the Word template (paragraph under the title, red, 9 pt).
7. Add a "Report a problem" button (mailto with app version and calculation inputs, no patient data).
8. Extend `tests/` with: valid key, expired key, tampered key, key from another key pair, watermark present in the Word file.

## Files

- `license.js`: sign, verify and watermark helpers (browser and Node).
- `keygen.html`: author tool to create the key pair and issue tester keys.
- `test_license.js`: Node tests for the module.

# Radiobiology calculator

Single-file, offline web app for linear-quadratic radiobiology calculations in radiotherapy.

## Features

- **First fractions correction**: new dose per fraction for the remaining fractions so the total BED matches the prescription.
- **Treatment interruption correction**: extra fractions, n = k·R / [d·(1 + d/(α/β))].
- **Dose per fraction change**: remaining fractions at the prescribed dose per fraction.
- **BED and EQD2**, with an optional time factor (k, Tk).
- **Equivalent schedule**: fractions at a new dose per fraction with the same BED.
- **Sum of courses**: cumulative EQD2 of up to three courses, with an optional limit.
- **Sensitivity**: each result also shown for α/β ±20 %.
- **Tissue library**: Albireo Target values from the department spreadsheet (not independently verified) plus literature pairs (RCR 2019 head and neck; Partridge 2011 / Ramroth 2016 NSCLC). Every value can be edited, including Tk and the built-in entries (an edited built-in replaces the original until restored). Bulk import and export as CSV (comma or semicolon, decimal point or comma); see `tests/tissues_es.csv` for an example. Personal entries are stored in the browser.
- **Dose constraints**: Mobius3D "Dose Volume Histogram Limits" chart (conventional, 1, 3 and 5 fractions) with a verification flag per row.
- **Report**: department layout by default, or a custom style (institution, department, contact line, logo, colour, signature roles, footer) saved on the device and exportable. Word (.docx) or PDF.
- **Patient database** (optional): saves calculations on the device, encrypted with a passphrase (AES-GCM, PBKDF2). Export to Excel (.xlsx), encrypted backup and restore, option to store the ID without the name. Nothing is sent anywhere.
- **Installable app (PWA)**: when served over HTTPS (for example GitHub Pages) it can be installed on Android, iOS and Windows and works offline.

## Usage

Open `index.html` in a browser. No installation or internet connection is required.

To install it as an app: enable GitHub Pages for this repository (Settings → Pages → Deploy from branch `main`), open the Pages address, then use "Install app" (Chrome/Edge) or "Add to Home Screen" (Safari on iPhone).
Word download and printing work when the file is opened directly in a browser.

## Validation

`tests/qa_full.py` runs the full end-to-end check (91 checks: tissue library, all calculators against hand calculations, report and Word files, encrypted database and Excel export, dose constraints, persistence, phone layout). Run it after every change: `python3 tests/qa_full.py`.

`tests/qa_stress.py` tries to break the tool (81 checks): hostile and extreme values in every field, HTML/script injection in all text fields and generated files, malformed CSV and style files, a 1000-row tissue import, oversized logos, 150 database records, corrupted backups, rapid tab switching, reload during an edit and blocked browser storage.


`tests/qa_run.py` (Playwright) compares the app against independent hand calculations, published worked examples (RCR 2019, Appendix B) and the original spreadsheet, and checks the generated Word files.

## Limitations

- Interruption correction: without planned overall time and Tk it uses k·R (spreadsheet method). With both, only days beyond Tk count; the time added by the extra fractions (1.4 days each) is optional.
- Albireo Target α/β and k values have not been checked against the Albireo library.
- 33 dose constraint rows are not yet verified against their primary source (flagged "?").

Results must be independently checked before clinical use.

# Roadmap

## Pending (activate only on request)

- **Beta licensing for colleagues** (`beta-licensing/`): per-tester signed keys with expiry, offline verification, "BETA, not for clinical use" watermark on reports, "Report a problem" button. Built and tested, not wired into `index.html`. See `beta-licensing/INTEGRATION.md`. Activate on a stable version.

## Ideas discussed

- Tissue library: shared library files for the department (one CSV kept in a shared folder or in this repository that every installation can import), version and date per entry, and a change log of edited values.

- Claude skill that generates the report from data given in chat, reusing the same calculation core and Word template.
- Verify the 33 dose constraint rows still flagged "?" against their primary protocols.
- Windows build (Tauri/Electron) with a SQLite database on a shared drive.

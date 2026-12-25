# Automation scripts (reference copy)

These scripts are the Python / Autodesk Inventor COM automation used to build,
check or document the project. They are included for provenance and review.

Notes before running anything:

- They target **Autodesk Inventor Professional 2027** through `win32com` and were
  written for the author's original workspace layout.
- Local machine paths in the copies here have been redacted (`<WORKSPACE>`,
  `<REPO_ROOT>`, `<USERPROFILE>`). Output paths also follow the original project
  layout rather than this repository's normalized `cad/`, `drawings/`, `exports/`
  layout, so the scripts need path adaptation before they can regenerate files.
- Some shared helper modules from the authoring workspace are not bundled with
  every project. Treat these as reference source, not as a one-click installer.
- Several build scripts create or replace files in their output folders. Do not
  run them against the only copy of your CAD.

#!/bin/zsh
# Assemble report.md, build the .docx and export a FRESH PDF through Microsoft Word.
# Usage: report/tools/export_report.sh
set -e
cd "$(dirname "$0")/.."          # report/
PY=${PY:-python3}                # needs python-docx and pypdf (the 3.11 framework python has both)
$PY build_report.py
$PY tools/build_docx_ieee.py report.md SI671_Report_apanthri.docx
TMP="${TMPDIR:-/tmp}/export_report_$(date +%s).docx"   # unique name: Word can't reuse a stale in-memory copy
cp SI671_Report_apanthri.docx "$TMP"
rm -f SI671_Report_apanthri.pdf
osascript -e "tell application \"Microsoft Word\"
  close every document saving no
  open POSIX file \"$TMP\"
  delay 3
  save as active document file name \"$PWD/SI671_Report_apanthri.pdf\" file format format PDF
  close every document saving no
end tell"
$PY - <<'PYEOF' 2>/dev/null       # set the PDF's title/author and report the page count
import pypdf
f = "SI671_Report_apanthri.pdf"
r = pypdf.PdfReader(f); w = pypdf.PdfWriter(clone_from=r)
w.add_metadata({"/Title": "Mining Barcelona's Passing Networks and Player Roles: Guardiola vs. Luis Enrique",
                "/Author": "Aniket Panthri", "/Subject": "SI 671 Data Mining, University of Michigan"})
w.write(f)
print("pages:", len(pypdf.PdfReader(f).pages))
PYEOF

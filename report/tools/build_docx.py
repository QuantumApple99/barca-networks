"""Build the technical-report .docx from report.md (small markdown subset).
Adapted from proposal/tools/build_docx.py. Differences: heading levels #/##/###,
nested bullets, `code`, escaped \\*, '::center' lines, image width via ' =W',
table column widths that adapt to content, page-number footer.
Usage: python3 build_docx.py report.md out.docx [font_pt]
"""
import os, re, sys
from docx import Document
from docx.shared import Pt, Inches, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.oxml.ns import qn
from docx.oxml import OxmlElement

src, out = sys.argv[1], sys.argv[2]
BASE = float(sys.argv[3]) if len(sys.argv) > 3 else 11
FONT = "Calibri"
ACCENT = RGBColor(0x00, 0x27, 0x4C)
TEXT_W = 6.5  # inches

doc = Document()
sec = doc.sections[0]
sec.page_width, sec.page_height = Inches(8.5), Inches(11)
for side in ("left_margin", "right_margin", "top_margin", "bottom_margin"):
    setattr(sec, side, Inches(1))

st = doc.styles["Normal"]
st.font.name = FONT; st.font.size = Pt(BASE)
st.element.rPr.rFonts.set(qn("w:eastAsia"), FONT)
st.paragraph_format.space_before = Pt(0); st.paragraph_format.space_after = Pt(4)
st.paragraph_format.line_spacing = 1.0
for sname in ("List Bullet", "List Bullet 2"):
    doc.styles[sname].font.name = FONT; doc.styles[sname].font.size = Pt(BASE)

TOKEN = re.compile(r"(\*\*[^*]+\*\*|\*[^*]+\*|`[^`]+`)")
ESC = "\u0001"

def add_runs(p, text, size=None, bold_all=False):
    text = text.replace("\\*", ESC)
    for part in TOKEN.split(text):
        if not part:
            continue
        if part.startswith("**"):
            r = p.add_run(part[2:-2].replace(ESC, "*")); r.bold = True
        elif part.startswith("`"):
            r = p.add_run(part[1:-1].replace(ESC, "*")); r.font.name = "Consolas"
            r._element.rPr.rFonts.set(qn("w:hAnsi"), "Consolas")
            r.font.size = Pt((size or BASE) - 1); 
            if bold_all: r.bold = True
            continue
        elif part.startswith("*"):
            r = p.add_run(part[1:-1].replace(ESC, "*")); r.italic = True
            if bold_all: r.bold = True
        else:
            r = p.add_run(part.replace(ESC, "*"))
            if bold_all: r.bold = True
        r.font.name = FONT
        r.font.size = Pt(size or BASE)

def shade(cell, hex_fill):
    tcPr = cell._tc.get_or_add_tcPr()
    shd = OxmlElement("w:shd")
    shd.set(qn("w:val"), "clear"); shd.set(qn("w:color"), "auto"); shd.set(qn("w:fill"), hex_fill)
    tcPr.append(shd)

def bottom_border(p):
    pPr = p._p.get_or_add_pPr()
    bdr = OxmlElement("w:pBdr"); b = OxmlElement("w:bottom")
    for k, v in (("val", "single"), ("sz", "6"), ("space", "1"), ("color", "00274C")):
        b.set(qn(f"w:{k}"), v)
    bdr.append(b); pPr.append(bdr)

def heading(text, size, before, after, border=False, italic=False):
    p = doc.add_paragraph()
    r = p.add_run(text); r.bold = True; r.italic = italic
    r.font.size = Pt(size); r.font.color.rgb = ACCENT; r.font.name = FONT
    p.paragraph_format.space_before = Pt(before); p.paragraph_format.space_after = Pt(after)
    p.paragraph_format.keep_with_next = True
    if border: bottom_border(p)

def col_widths(rows):
    n = len(rows[0])
    w = [max(sum(len(r[ci]) for r in rows) / len(rows), 4) ** 0.6 for ci in range(n)]
    floor = [max(0.55, 0.085 * max(len(wd) for r in rows for wd in r[ci].replace('*', '').split() or ['x']) + 0.15) for ci in range(n)]
    ws = [max(floor[ci], TEXT_W * w[ci] / sum(w)) for ci in range(n)]
    scale = TEXT_W / sum(ws)
    return [Inches(x * scale) for x in ws]

def add_page_number_footer():
    p = sec.footer.paragraphs[0]; p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    run = p.add_run(); run.font.size = Pt(9); run.font.name = FONT
    for t, txt in (("begin", None), (None, "PAGE"), ("end", None)):
        if t:
            e = OxmlElement("w:fldChar"); e.set(qn("w:fldCharType"), t)
        else:
            e = OxmlElement("w:instrText"); e.set(qn("xml:space"), "preserve"); e.text = txt
        run._r.append(e)

lines = open(src, encoding="utf-8").read().splitlines()
i = 0; seen_title = False
while i < len(lines):
    line = lines[i].rstrip()
    if not line:
        i += 1; continue
    if line.startswith("```"):   # fenced code block: monospace, shaded, one paragraph per line
        i += 1
        while i < len(lines) and not lines[i].startswith("```"):
            p = doc.add_paragraph(); pf = p.paragraph_format
            pf.space_after = Pt(0); pf.space_before = Pt(0); pf.left_indent = Inches(0.2)
            r = p.add_run(lines[i].rstrip() or " "); r.font.name = "Courier New"; r.font.size = Pt(BASE - 2)
            shd = OxmlElement("w:shd"); shd.set(qn("w:val"), "clear"); shd.set(qn("w:color"), "auto"); shd.set(qn("w:fill"), "F2F4F8")
            p._p.get_or_add_pPr().append(shd)
            i += 1
        doc.paragraphs[-1].paragraph_format.space_after = Pt(6)
        i += 1; continue
    if line.startswith("# ") and not seen_title:
        seen_title = True
        p = doc.add_paragraph(); p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        r = p.add_run(line[2:]); r.bold = True; r.font.size = Pt(BASE + 5); r.font.color.rgb = ACCENT; r.font.name = FONT
        p.paragraph_format.space_after = Pt(4)
    elif line.startswith("::center "):
        p = doc.add_paragraph(); p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        add_runs(p, line[9:], size=BASE - 0.5); p.paragraph_format.space_after = Pt(2)
    elif line.startswith("# "):
        heading(line[2:], BASE + 2, 10, 3, border=True)
    elif line.startswith("## "):
        heading(line[3:], BASE + 0.5, 6, 2)
    elif line.startswith("### "):
        heading(line[4:], BASE, 4, 1, italic=True)
    elif line.startswith("|"):
        rows = []
        while i < len(lines) and lines[i].startswith("|"):
            cells = [c.strip() for c in lines[i].strip().strip("|").split("|")]
            if not all(re.fullmatch(r":?-+:?", c) for c in cells):
                rows.append(cells)
            i += 1
        ncol = len(rows[0]); widths = col_widths(rows)
        fs = BASE - 1 if ncol <= 5 else BASE - 1.5
        t = doc.add_table(rows=len(rows), cols=ncol)
        t.style = "Table Grid"; t.alignment = WD_TABLE_ALIGNMENT.CENTER; t.autofit = False
        for ci, w in enumerate(widths): t.columns[ci].width = w
        for ri, row in enumerate(rows):
            trPr = t.rows[ri]._tr.get_or_add_trPr()
            cs = OxmlElement("w:cantSplit"); trPr.append(cs)
            if ri == 0:
                th = OxmlElement("w:tblHeader"); trPr.append(th)
            for ci, txt in enumerate(row):
                c = t.cell(ri, ci); c.width = widths[ci]
                c.paragraphs[0].paragraph_format.space_after = Pt(0)
                add_runs(c.paragraphs[0], txt, size=fs, bold_all=(ri == 0))
                if ri == 0: shade(c, "E8EEF5")
                if ri < len(rows) - 1: c.paragraphs[0].paragraph_format.keep_with_next = True
        sp = doc.add_paragraph(); sp.paragraph_format.space_after = Pt(0)
        for r in sp.runs: r.font.size = Pt(4)
        sp.paragraph_format.line_spacing = Pt(5)
        continue
    elif line.startswith("!["):
        m = re.match(r"!\[(.*)\]\((.*?)(?: =([\d.]+))?\)\s*$", line)
        cap, path, w = m.group(1), os.path.join(os.path.dirname(os.path.abspath(src)), m.group(2)), float(m.group(3) or 6.0)
        p = doc.add_paragraph(); p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p.paragraph_format.keep_with_next = True; p.paragraph_format.space_after = Pt(0); p.paragraph_format.space_before = Pt(4)
        p.add_run().add_picture(path, width=Inches(w))
        cp = doc.add_paragraph(); cp.paragraph_format.space_after = Pt(5)
        add_runs(cp, cap, size=BASE - 2)
        for r in cp.runs: r.italic = True
    elif re.match(r"^\s*- ", line):
        nested = line.startswith("  ")
        p = doc.add_paragraph(style="List Bullet 2" if nested else "List Bullet")
        p.paragraph_format.space_after = Pt(1)
        add_runs(p, line.strip()[2:])
    elif re.match(r"^\d+\. ", line):
        p = doc.add_paragraph()
        p.paragraph_format.left_indent = Inches(0.3); p.paragraph_format.first_line_indent = Inches(-0.3)
        p.paragraph_format.space_after = Pt(1)
        add_runs(p, line, size=BASE - 1)
    else:
        p = doc.add_paragraph()
        add_runs(p, line)
    i += 1

add_page_number_footer()
cp = doc.core_properties                      # document properties shown in Word's File > Properties
cp.title = "Mining Barcelona's Passing Networks and Player Roles: Guardiola vs. Luis Enrique"
cp.author = cp.last_modified_by = "Aniket Panthri"
cp.subject = "SI 671 Data Mining, University of Michigan"
cp.comments = cp.keywords = cp.category = ""
import datetime as _dt
cp.created = cp.modified = _dt.datetime.now(_dt.timezone.utc).replace(microsecond=0, tzinfo=None)
cp.revision = 1
doc.save(out)
print("saved", out)

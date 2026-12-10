"""Build the report .docx in an IEEE-conference-style layout from report.md.
US Letter; margins top 0.75", bottom 1", left/right 0.625"; title block in one column, body in two
3.5" columns (0.25" gap); Times New Roman 10 pt, justified; section heads centered small caps;
subsections italic; "Abstract—" paragraph; "Fig. N." captions; [n] references in 8 pt.
Wide items (tables with >= 5 columns or long rows, figures listed in WIDE_FIGS, code blocks) span both
columns via continuous section breaks.
Usage: python3 build_docx_ieee.py report.md out.docx
"""
import os, re, sys
from docx import Document
from docx.shared import Pt, Inches
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.enum.section import WD_SECTION
from docx.oxml.ns import qn
from docx.oxml import OxmlElement

src, out = sys.argv[1], sys.argv[2]
FONT = "Times New Roman"
BASE = 10
COL_W, FULL_W, GAP = 3.5, 7.25, 0.25
WIDE_FIGS = {"fig1_pass_networks", "o1_season_means", "o3_successors", "robust_o1"}

doc = Document()
sec = doc.sections[0]
sec.page_width, sec.page_height = Inches(8.5), Inches(11)
sec.top_margin, sec.bottom_margin = Inches(0.75), Inches(1.0)
sec.left_margin = sec.right_margin = Inches(0.625)

def set_cols(section, n):
    sectPr = section._sectPr
    for old in sectPr.findall(qn("w:cols")):
        sectPr.remove(old)
    cols = OxmlElement("w:cols"); cols.set(qn("w:num"), str(n)); cols.set(qn("w:space"), str(int(GAP * 1440)))
    sectPr.append(cols)

CUR = {"cols": 1}
def switch(n):
    if CUR["cols"] != n:
        s = doc.add_section(WD_SECTION.CONTINUOUS); set_cols(s, n); CUR["cols"] = n
set_cols(sec, 1)

st = doc.styles["Normal"]
st.font.name = FONT; st.font.size = Pt(BASE)
st.element.rPr.rFonts.set(qn("w:eastAsia"), FONT)
pf = st.paragraph_format; pf.space_before = Pt(0); pf.space_after = Pt(0); pf.line_spacing = 1.0
for sname in ("List Bullet", "List Bullet 2"):
    doc.styles[sname].font.name = FONT; doc.styles[sname].font.size = Pt(BASE)

TOKEN = re.compile(r"(\*\*[^*]+\*\*|\*[^*]+\*|`[^`]+`)")
ESC = "\u0001"

def add_runs(p, text, size=None, bold_all=False, italic_all=False):
    text = text.replace("\\*", ESC)
    for part in TOKEN.split(text):
        if not part:
            continue
        if part.startswith("**"):
            r = p.add_run(part[2:-2].replace(ESC, "*")); r.bold = True
        elif part.startswith("`"):
            r = p.add_run(part[1:-1].replace(ESC, "*")); r.font.name = "Courier New"
            r._element.rPr.rFonts.set(qn("w:hAnsi"), "Courier New"); r.font.size = Pt((size or BASE) - 1)
            r.bold = bold_all or None; r.italic = italic_all or None
            continue
        elif part.startswith("*"):
            r = p.add_run(part[1:-1].replace(ESC, "*")); r.italic = True
        else:
            r = p.add_run(part.replace(ESC, "*"))
        if bold_all: r.bold = True
        if italic_all: r.italic = True
        r.font.name = FONT; r.font.size = Pt(size or BASE)

def shade(cell, hex_fill):
    tcPr = cell._tc.get_or_add_tcPr(); shd = OxmlElement("w:shd")
    shd.set(qn("w:val"), "clear"); shd.set(qn("w:color"), "auto"); shd.set(qn("w:fill"), hex_fill); tcPr.append(shd)

def body_para(text, indent=True):
    p = doc.add_paragraph(); p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
    if indent: p.paragraph_format.first_line_indent = Inches(0.14)
    add_runs(p, text); return p

def section_head(text):
    p = doc.add_paragraph(); p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.space_before = Pt(8); p.paragraph_format.space_after = Pt(4); p.paragraph_format.keep_with_next = True
    r = p.add_run(text); r.font.small_caps = True; r.font.size = Pt(BASE); r.font.name = FONT

def sub_head(text, level=2):
    p = doc.add_paragraph()
    p.paragraph_format.space_before = Pt(5 if level == 2 else 3); p.paragraph_format.space_after = Pt(2); p.paragraph_format.keep_with_next = True
    r = p.add_run(text); r.italic = True; r.font.size = Pt(BASE); r.font.name = FONT

def col_widths(rows, total):
    n = len(rows[0])
    w = [max(sum(len(r[ci]) for r in rows) / len(rows), 3) ** 0.6 for ci in range(n)]
    floor = [max(0.4, 0.062 * max(len(wd) for r in rows for wd in r[ci].replace('*', '').split() or ['x']) + 0.1) for ci in range(n)]
    ws = [max(floor[ci], total * w[ci] / sum(w)) for ci in range(n)]
    scale = total / sum(ws)
    return [Inches(x * scale) for x in ws]

def page_number_footer():
    p = doc.sections[0].footer.paragraphs[0]; p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    run = p.add_run(); run.font.size = Pt(8); run.font.name = FONT
    for t, txt in (("begin", None), (None, "PAGE"), ("end", None)):
        if t:
            e = OxmlElement("w:fldChar"); e.set(qn("w:fldCharType"), t)
        else:
            e = OxmlElement("w:instrText"); e.set(qn("xml:space"), "preserve"); e.text = txt
        run._r.append(e)

lines = open(src, encoding="utf-8").read().splitlines()
i = 0; seen_title = False; in_refs = False; abstract_next = False
while i < len(lines):
    line = lines[i].rstrip()
    if not line:
        i += 1; continue

    if line.startswith("```"):                       # code block: full width, 8 pt Courier
        switch(1); i += 1
        while i < len(lines) and not lines[i].startswith("```"):
            p = doc.add_paragraph(); p.paragraph_format.left_indent = Inches(0.15)
            r = p.add_run(lines[i].rstrip() or " "); r.font.name = "Courier New"; r.font.size = Pt(8)
            shd = OxmlElement("w:shd"); shd.set(qn("w:val"), "clear"); shd.set(qn("w:color"), "auto"); shd.set(qn("w:fill"), "F2F2F2")
            p._p.get_or_add_pPr().append(shd); p.paragraph_format.keep_with_next = True; p.paragraph_format.keep_together = True; i += 1
        doc.paragraphs[-1].paragraph_format.space_after = Pt(6)
        switch(2); i += 1; continue

    if line.startswith("# ") and not seen_title:      # paper title
        seen_title = True
        p = doc.add_paragraph(); p.alignment = WD_ALIGN_PARAGRAPH.CENTER; p.paragraph_format.space_after = Pt(10)
        r = p.add_run(line[2:]); r.font.size = Pt(22); r.font.name = FONT
    elif line.startswith("::center "):              # author block
        txt = line[9:]
        p = doc.add_paragraph(); p.alignment = WD_ALIGN_PARAGRAPH.CENTER; p.paragraph_format.space_after = Pt(2)
        if "·" in txt and "University" in txt:      # name · course · university · date -> two lines
            parts = [x.strip() for x in txt.split("·")]
            add_runs(p, parts[0], size=11)
            p2 = doc.add_paragraph(); p2.alignment = WD_ALIGN_PARAGRAPH.CENTER; p2.paragraph_format.space_after = Pt(2)
            add_runs(p2, ", ".join(parts[1:]), size=BASE, italic_all=True)
        else:
            add_runs(p, txt, size=9)
            p.paragraph_format.space_after = Pt(12)
    elif line.startswith("# "):
        title = line[2:].strip()
        if title.lower() == "abstract":
            switch(2); abstract_next = True; i += 1; continue
        switch(2)
        in_refs = title.lower().startswith("references")
        if title.lower().startswith("appendix"):
            in_refs = False
        section_head(title.upper() if not re.match(r"^\d", title) else re.sub(r"^(\d+)\.\s*", r"\1. ", title))
    elif line.startswith("## "):
        sub_head(line[3:])
    elif line.startswith("### "):
        sub_head(line[4:], level=3)
    elif line.startswith("|"):
        rows = []
        while i < len(lines) and lines[i].startswith("|"):
            cells = [c.strip() for c in lines[i].strip().strip("|").split("|")]
            if not all(re.fullmatch(r":?-+:?", c) for c in cells):
                rows.append(cells)
            i += 1
        ncol = len(rows[0]); rowlen = sum(len(c) for r in rows for c in r) / len(rows)
        floors = [0.062 * max(len(wd) for r in rows for wd in r[ci].replace('*', '').split() or ['x']) + 0.1 for ci in range(ncol)]
        wide = ncol >= 5 or rowlen > 120 or sum(floors) > COL_W * 0.9 or (ncol >= 4 and rowlen > 90)
        total = FULL_W if wide else COL_W
        if wide: switch(1)
        widths = col_widths(rows, total); fs = 8
        t = doc.add_table(rows=len(rows), cols=ncol)
        t.style = "Table Grid"; t.alignment = WD_TABLE_ALIGNMENT.CENTER; t.autofit = False
        for ci, w in enumerate(widths): t.columns[ci].width = w
        for ri, row in enumerate(rows):
            trPr = t.rows[ri]._tr.get_or_add_trPr(); trPr.append(OxmlElement("w:cantSplit"))
            if ri == 0: trPr.append(OxmlElement("w:tblHeader"))
            for ci, txt in enumerate(row):
                c = t.cell(ri, ci); c.width = widths[ci]
                c.paragraphs[0].paragraph_format.space_after = Pt(0)
                add_runs(c.paragraphs[0], txt, size=fs, bold_all=(ri == 0))
                if ri == 0: shade(c, "E6E6E6")
                if ri < len(rows) - 1: c.paragraphs[0].paragraph_format.keep_with_next = True
        sp = doc.add_paragraph(); sp.paragraph_format.line_spacing = Pt(6)
        if wide: switch(2)
        continue
    elif line.startswith("!["):
        m = re.match(r"!\[(.*)\]\((.*?)(?: =([\d.]+))?\)\s*$", line)
        cap, rel = m.group(1), m.group(2)
        path = os.path.join(os.path.dirname(os.path.abspath(src)), rel)
        stem = os.path.splitext(os.path.basename(rel))[0]
        wide = stem in WIDE_FIGS
        if wide: switch(1)
        p = doc.add_paragraph(); p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p.paragraph_format.keep_with_next = True; p.paragraph_format.space_before = Pt(4)
        p.add_run().add_picture(path, width=Inches(6.6 if wide else COL_W))
        cap = re.sub(r"^Figure (A?\d+)\.", r"Fig. \1.", cap)
        cp = doc.add_paragraph(); cp.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY; cp.paragraph_format.space_after = Pt(6)
        add_runs(cp, cap, size=8)
        if wide: switch(2)
    elif re.match(r"^\s*- ", line):
        nested = line.startswith("  ")
        p = doc.add_paragraph(style="List Bullet 2" if nested else "List Bullet")
        p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY; p.paragraph_format.space_after = Pt(0)
        add_runs(p, line.strip()[2:])
    elif re.match(r"^\d+\. ", line):
        p = doc.add_paragraph(); p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
        if in_refs:
            n, rest = line.split(". ", 1)
            p.paragraph_format.left_indent = Inches(0.25); p.paragraph_format.first_line_indent = Inches(-0.25)
            add_runs(p, f"[{n}] {rest}", size=8)
        else:
            p.paragraph_format.left_indent = Inches(0.2); p.paragraph_format.first_line_indent = Inches(-0.2)
            add_runs(p, line)
    else:
        if abstract_next:
            p = doc.add_paragraph(); p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY; p.paragraph_format.space_after = Pt(6)
            r = p.add_run("Abstract—"); r.bold = True; r.italic = True; r.font.size = Pt(9); r.font.name = FONT
            add_runs(p, line, size=9, bold_all=True)
            abstract_next = False
        else:
            body_para(line)
    i += 1

page_number_footer()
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

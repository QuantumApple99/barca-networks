"""Assemble report/report.md from report/sections/*.md.

Usage: python3 report/build_report.py
Image paths in the sections are relative to report/sections/ (../figures/x.png);
they are rewritten here to be relative to report/ (figures/x.png).
Optional per-figure widths (inches) are appended as ' =W' to the image path.
"""
import re
from pathlib import Path

HERE = Path(__file__).resolve().parent
SECTIONS = ["00_abstract", "01_introduction", "01b_related_work", "02_data", "03_o1_style",
            "04_o2_roles", "05_o3_succession", "06_robustness", "07_discussion",
            "08_conclusion", "09_deliverables_ai", "99_references", "A_appendix"]
WIDTH = {"fig1_pass_networks": 6.0, "o1_forest": 4.4, "o1_season_means": 6.0,
         "o2_pca_roles": 4.3, "o3_drift": 3.9, "o3_successors": 5.0, "robust_o1": 6.0}

TITLE = """# Mining Barcelona's Passing Networks and Player Roles: Guardiola vs. Luis Enrique

::center Aniket Panthri (apanthri) · SI 671 Data Mining · University of Michigan · December 2026

::center Code and decision log: https://github.com/QuantumApple99/barca-networks
"""

def fix_images(text):
    def sub(m):
        cap, path = m.group(1), m.group(2).replace("../figures/", "figures/")
        w = WIDTH.get(Path(path).stem)
        return f"![{cap}]({path}{' =' + str(w) if w else ''})"
    return re.sub(r"!\[(.*)\]\((.*?)\)", sub, text)

parts = [TITLE]
for name in SECTIONS:
    parts.append(fix_images((HERE / "sections" / f"{name}.md").read_text(encoding="utf-8")).strip() + "\n")
(HERE / "report.md").write_text("\n".join(parts), encoding="utf-8")
print("wrote", HERE / "report.md")

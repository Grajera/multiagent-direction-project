#!/usr/bin/env python3
"""tools/e39_render_report.py — render the 3–5 pp class submission
(deliverables/class_rl_report.md, body §1–§9) to PDF and MEASURE
the page count (entry 39; the entry-38 audit left the trim/appendix
call open with a weasyprint sweep — this tool makes the chosen
packaging MEASURABLE and re-checkable).

NO experiment here: markdown -> HTML -> weasyprint. SYSTEM python
(markdown + weasyprint 70.0 are system packages — the same renderer
entry 38 measured with; no venv needed, no sb3/torch).

The page bound (3–5) is ASSERTED, and the count is MEASURED TWICE:
weasyprint's own len(doc.pages) AND `pdfinfo` (poppler) reading the
written PDF — an INDEPENDENT reader (weasyprint 70 compresses page
objects into object streams, so a raw-byte regex sees none; the
first version of this tool tripped on exactly that). Verdict line:
  E39_RENDER_OK (<n> pages @ <font>pt font / <margin>in margins, Letter)
Exit 1 if the count is out of bounds or the two counts disagree.

Usage:
  python3 tools/e39_render_report.py [--font 10.5] [--margin 1.0]
      [--md deliverables/class_rl_report.md]
      [--out submission/class_rl_report.pdf]
"""
import argparse
import os
import re
import sys


CSS = """
@page {{ size: Letter; margin: {margin}in;
  @bottom-center {{ content: "page " counter(page) " of " counter(pages);
    font-family: serif; font-size: 8pt; color: #555; }} }}
body {{ font-family: Georgia, serif; font-size: {font}pt;
  line-height: 1.32; margin: 0; }}
h1 {{ font-size: 1.45em; margin: 0 0 0.1em 0; }}
h2 {{ font-size: 1.12em; margin: 0.9em 0 0.25em 0; }}
h3 {{ font-size: 1.0em; margin: 0.5em 0 0.2em 0; font-weight: normal;
  font-style: italic; }}
p, li {{ margin: 0.25em 0; text-align: justify; }}
ul {{ margin: 0.25em 0; }}
table {{ font-size: 0.78em; border-collapse: collapse; margin: 0.3em 0; }}
th, td {{ border: 0.5pt solid #999; padding: 1.5pt 3pt; }}
pre {{ font-family: monospace; font-size: 0.72em; white-space: pre-wrap;
  border: 0.5pt solid #bbb; padding: 3pt; background: #f7f7f7; }}
code {{ font-family: monospace; font-size: 0.9em; }}
strong {{ font-weight: bold; }}
"""


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--font", type=float, default=10.5)
    ap.add_argument("--margin", type=float, default=1.0)
    ap.add_argument("--md", default="deliverables/class_rl_report.md")
    ap.add_argument("--out", default="submission/class_rl_report.pdf")
    a = ap.parse_args()

    import markdown
    from weasyprint import HTML

    with open(a.md, encoding="utf-8") as fh:
        text = fh.read()
    body = markdown.markdown(text, extensions=["tables", "fenced_code"])
    page = "<!doctype html><html><head><meta charset='utf-8'><style>" + CSS.format(
        font=a.font, margin=a.margin
    ) + "</style></head><body>" + body + "</body></html>"

    os.makedirs(os.path.dirname(a.out), exist_ok=True)
    doc = HTML(string=page, base_url=os.getcwd()).render()
    n_weasy = len(doc.pages)
    doc.write_pdf(a.out)

    import shutil
    import subprocess

    size = os.path.getsize(a.out)
    if shutil.which("pdfinfo"):  # independent second measurement
        info = subprocess.run(["pdfinfo", a.out], capture_output=True,
                              text=True, check=True).stdout
        n_pdf = int(re.search(r"^Pages:\s+(\d+)", info, re.M).group(1))
        second = "pdfinfo(poppler)"
    else:
        n_pdf, second = n_weasy, "UNAVAILABLE (weasyprint count alone)"

    ok = n_weasy == n_pdf and 3 <= n_weasy <= 5
    if ok:
        print("E39_RENDER_OK (%d pages @ %.1fpt font / %.2fin margins, "
              "Letter; weasyprint count %d == %s count %d)"
              % (n_weasy, a.font, a.margin, n_weasy, second, n_pdf))
        print("wrote %s (%d bytes)" % (a.out, size))
        return 0
    print("E39_RENDER_FAIL: weasyprint=%d pdf=%d (bound 3–5) at %.1fpt/"
          "%.2fin — adjust --font/--margin or trim the body"
          % (n_weasy, n_pdf, a.font, a.margin))
    return 1


if __name__ == "__main__":
    sys.exit(main())

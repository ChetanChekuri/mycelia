"""Turn an exported evidence brief into the site's sample brief page.

Usage:
    mycelia --export RUN --format html --out brief.html
    python scripts/make_sample_brief.py brief.html --label "Live run, 14 Dec 2026, ..."

The exported brief keeps its CSS and search script inline. The site's
Content-Security-Policy allows only same-origin styles and scripts, so this
moves them into web/sample-brief.css and web/sample-brief.js, and adds a
short note at the top saying what the brief is and linking back to the site.
It refuses a mock, demo or sample brief: the site shows live runs only.
"""

import argparse
import html
import re
import sys
from pathlib import Path

WEB = Path(__file__).resolve().parent.parent / "web"


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    p.add_argument("brief", type=Path, help="HTML file from mycelia --export")
    p.add_argument("--label", required=True, help="one line shown above the brief: how it was made and reviewed")
    a = p.parse_args(argv)

    src = a.brief.read_text(encoding="utf-8")
    if re.search(r'class="mode (demo|sample|mock)"', src):
        sys.exit("This brief comes from a demo, sample or mock-model run. The site shows live runs only.")
    style = re.search(r"<style>(.*?)</style>", src, re.S)
    script = re.search(r"<script>(.*?)</script>", src, re.S)
    if not style or not script:
        sys.exit("Expected one inline <style> and one inline <script> in the exported brief.")

    note = (
        '<p class="site-note"><a href="/">← Mycelia</a> · Sample evidence brief. '
        f"{html.escape(a.label)}</p>"
    )
    page = src.replace(style.group(0), '<link rel="stylesheet" href="/sample-brief.css">')
    page = page.replace(script.group(0), '<script src="/sample-brief.js" defer></script>')
    page = page.replace("<main>", "<main>\n" + note, 1)
    page = page.replace("<title>Evidence brief:", "<title>Sample evidence brief:", 1)
    page = page.replace(
        '<meta name="viewport"',
        '<meta name="robots" content="noindex">\n<link rel="icon" href="/shroom.svg">\n<meta name="viewport"',
        1,
    )

    css = style.group(1).strip() + "\n.site-note{font-size:14px;margin:0 0 16px}\n@media print{.site-note{display:none}}\n"
    (WEB / "sample-brief.html").write_text(page, encoding="utf-8")
    (WEB / "sample-brief.css").write_text(css, encoding="utf-8")
    (WEB / "sample-brief.js").write_text(script.group(1).strip() + "\n", encoding="utf-8")
    print("wrote web/sample-brief.html, web/sample-brief.css, web/sample-brief.js")


if __name__ == "__main__":
    main()

"""Optional authoring step. Generate portable inline SVG with MathJax, no runtime CDN."""
import argparse
import json
from pathlib import Path

from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parent
URL = "https://cdn.jsdelivr.net/npm/mathjax@3.2.2/es5/tex-svg.js"


def render(channel):
    with sync_playwright() as pw:
        browser = pw.chromium.launch(channel=channel)
        page = browser.new_page()
        page.add_script_tag(path=str(ROOT/"papers.js"))
        page.evaluate("window.MathJax={svg:{fontCache:'local'},startup:{typeset:false}}")
        page.add_script_tag(url=URL)
        page.evaluate("MathJax.startup.promise")
        equations = page.evaluate("""() => Object.fromEntries(papers.flatMap(p =>
          p.math.map(([,tex]) => [tex, MathJax.tex2svg(tex).querySelector('svg').outerHTML])
        ))""")
        browser.close()

    if not equations or any("merror" in svg for svg in equations.values()):
        raise ValueError("MathJax could not typeset the equation list")
    header = "// Pre-rendered with MathJax 3.2.2 tex-svg. Keys are the original TeX.\n"
    (ROOT/"math.js").write_text(header+"const equations = "+json.dumps(equations)+";\n",
                               encoding="utf-8")
    print(f"Rendered {len(equations)} equations")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--channel", help="Playwright browser channel, e.g. msedge")
    render(parser.parse_args().channel)

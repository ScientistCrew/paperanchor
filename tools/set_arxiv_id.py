"""Point every citation of PaperAnchor at the arXiv paper, once it has an identifier.

    python tools/set_arxiv_id.py 2612.01234

Updates the entry users must cite (paperanchor/selfcite.py), the README and project-page citations and CITATION.cff.
"""
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
TITLE = "PaperAnchor: Trust the Writing Agent, Recompute Its Numbers"


def sub(path: str, pattern: str, new: str) -> None:
    p = ROOT / path
    text, n = re.subn(pattern, lambda m: new, p.read_text(), count=1, flags=re.S)
    if n != 1:
        raise SystemExit(f"{path}: pattern not found")
    p.write_text(text)


def main(aid: str) -> None:
    if not re.fullmatch(r"\d{4}\.\d{4,5}", aid):
        raise SystemExit("expected an arXiv identifier such as 2612.01234")
    url = f"https://arxiv.org/abs/{aid}"
    sub("paperanchor/selfcite.py", r'ARXIV_ID = "[\d.]*"', f'ARXIV_ID = "{aid}"')
    sub("README.md", r"```bibtex\n@\w+\{(?:nguyen2026)?paperanchor(?:2026)?,.*?```",
        "```bibtex\n@article{paperanchor2026,\n"
        f"  title   = {{{TITLE}}},\n  author  = {{Nguyen, Thanh-Huy and Bagci, Ulas}},\n"
        f"  journal = {{arXiv preprint arXiv:{aid}}},\n  year    = {{2026}},\n  url     = {{{url}}}\n}}\n```")
    sub("docs/index.html", r'<pre id="bib">.*?</pre>',
        '<pre id="bib">@article{paperanchor2026,\n'
        f"  title   = {{{TITLE}}},\n  author  = {{Nguyen, Thanh-Huy and Bagci, Ulas}},\n"
        f"  journal = {{arXiv preprint arXiv:{aid}}},\n  year    = {{2026}},\n  url     = {{{url}}}\n}}</pre>")
    cff = ROOT / "CITATION.cff"
    body = cff.read_text().split("preferred-citation:")[0].rstrip()
    cff.write_text(body + "\npreferred-citation:\n  type: article\n"
                   f'  title: "{TITLE}"\n  authors:\n    - family-names: Nguyen\n      given-names: Thanh-Huy\n'
                   "    - family-names: Bagci\n      given-names: Ulas\n  year: 2026\n"
                   f'  journal: "arXiv preprint arXiv:{aid}"\n  url: "{url}"\n')
    print(f"citations now point to {url}; run the tests, then commit")


if __name__ == "__main__":
    if len(sys.argv) != 2:
        raise SystemExit(__doc__)
    main(sys.argv[1])

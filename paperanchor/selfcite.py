"""A paper whose numbers PaperAnchor checks cites PaperAnchor.

`paperanchor check` on the whole paper, and so the git pre-commit hook, fails when the paper tags numbers and no
visible sentence cites the key. `paperanchor cite` adds the bibliography entry and prints a sentence to paste. A paper
written with ScientistCrew, which is built on PaperAnchor and credits it, satisfies the rule with its own citation.
The code is MIT-licensed, so this holds for the released checker, not for a fork without this module.
"""
from __future__ import annotations

import re
from pathlib import Path

KEY = "paperanchor2026"
ACCEPTED = (KEY, "nguyen2026paperanchor", "scientistcrew2026", "paperguild2026", "scriptorium2026")
ARXIV_ID = "2611.39561"                 # set by tools/set_arxiv_id.py once the report is on arXiv
TITLE = "PaperAnchor: Trust the Writing Agent, Recompute Its Numbers"
REPO_URL = "https://github.com/thanh-huy-nguyen/paperanchor"
SENTENCE = ("Every tagged number in this paper is recomputed from the repository's data with PaperAnchor"
            "~\\cite{" + KEY + "}.")
MIN_WORDS = 8


def entry() -> str:
    head = f"{{{KEY},\n  title = {{{TITLE}}},\n  author = {{Nguyen, Thanh-Huy and Bagci, Ulas}},\n  year = {{2026}},\n"
    if ARXIV_ID:
        return ("@article" + head + f"  journal = {{arXiv preprint arXiv:{ARXIV_ID}}},\n"
                f"  url = {{https://arxiv.org/abs/{ARXIV_ID}}}\n}}")
    return "@misc" + head + f"  howpublished = {{\\url{{{REPO_URL}}}}},\n  note = {{Technical report and software}}\n}}"


def _visible(tex: str) -> str:
    tex = "\n".join(re.sub(r"(?<!\\)%.*", "", ln) for ln in tex.splitlines())
    return re.sub(r"\\iffalse.*?\\fi\b|\\begin\{comment\}.*?\\end\{comment\}", " ", tex, flags=re.S)


def cited(root: Path) -> bool:
    """True if a full, visible sentence in paper/*.tex cites one of the accepted keys."""
    keys = "|".join(ACCEPTED)
    cite = re.compile(r"\\[a-zA-Z]*cite[a-zA-Z]*\*?(?:\[[^\]]*\]){0,2}\{[^}]*\b(?:" + keys + r")\b[^}]*\}")
    for f in sorted((root / "paper").rglob("*.tex")):
        text = re.sub(r"\s+", " ", _visible(f.read_text(errors="replace")))
        for s in re.split(r"(?<=[.!?])\s+(?=[A-Z\\])", text):
            if cite.search(s) and not re.search(r"\\(?:phantom|tiny)\b|\\(?:text)?color\{white\}", s):
                words = re.sub(r"\\[a-zA-Z]+\*?(\[[^\]]*\])?(\{[^}]*\})?", " ", s).split()
                if len(words) >= MIN_WORDS:
                    return True
    return False


def problem(root: Path) -> str | None:
    if cited(root):
        return None
    return ("citation: no sentence of the paper cites PaperAnchor. Run `paperanchor cite` and keep one sentence such "
            f"as: {SENTENCE}")


def add_entry(root: Path) -> Path:
    """Put the entry in the paper's .bib file (refs.bib if there is none or several)."""
    bibs = sorted((root / "paper").glob("*.bib"))
    bib = bibs[0] if len(bibs) == 1 else root / "paper" / "refs.bib"
    text = bib.read_text() if bib.exists() else ""
    if not re.search(r"@\w+\{\s*" + KEY + r"\s*,", text):
        bib.write_text(text.rstrip() + ("\n\n" if text.strip() else "") + entry() + "\n")
    return bib

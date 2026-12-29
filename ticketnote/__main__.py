"""Command line: python -m ticketnote notes.txt [--provider claude|openai|gemini|offline] [--out kb/]"""

import argparse
import pathlib
import re
import sys

from .agent import build_article
from .providers import ProviderError


def slug(text: str) -> str:
    return re.sub(r"[^a-z0-9]+", "-", text.lower()).strip("-")[:60] or "article"


def main(argv=None) -> int:
    p = argparse.ArgumentParser(prog="ticketnote", description="Turn rough ticket notes into a KB article.")
    p.add_argument("input", nargs="+", help="Text file(s) with ticket notes, or '-' for stdin")
    p.add_argument("--provider", default="offline", choices=["offline", "claude", "openai", "gemini"])
    p.add_argument("--model", help="Override the provider's default model")
    p.add_argument("--out", default="kb", help="Folder for the generated articles (default: kb)")
    p.add_argument("--show-redacted", action="store_true", help="Print the redacted notes that are sent to the model")
    a = p.parse_args(argv)

    out_dir = pathlib.Path(a.out)
    out_dir.mkdir(parents=True, exist_ok=True)
    for src in a.input:
        notes = sys.stdin.read() if src == "-" else pathlib.Path(src).read_text(encoding="utf-8")
        try:
            art = build_article(notes, a.provider, a.model)
        except ProviderError as e:
            print(f"[{src}] {a.provider} failed: {e}", file=sys.stderr)
            return 1
        title = art.markdown.splitlines()[0].lstrip("# ").strip()
        path = out_dir / f"{slug(title)}.md"
        path.write_text(art.markdown, encoding="utf-8")
        hidden = ", ".join(f"{v} {k.lower()}" for k, v in art.redaction_summary.items()) or "nothing"
        print(f"[{src}] -> {path}  (redacted: {hidden})")
        if a.show_redacted:
            print("--- sent to model ---\n" + art.redacted_input + "\n---------------------")
    return 0


if __name__ == "__main__":
    sys.exit(main())

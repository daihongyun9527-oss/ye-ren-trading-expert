#!/usr/bin/env python3
"""Search the bundled Ye Ren corpus and print matching source lines."""
from __future__ import annotations

import argparse
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
CORPUS_ROOT = ROOT / "corpus" / "source" / "野人蒸馏全部资料-整理版"


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("terms", nargs="+", help="case-insensitive terms; all terms must match a line")
    parser.add_argument("--limit", type=int, default=100, help="maximum matching lines to print")
    parser.add_argument("--include-history", action="store_true", help="also search superseded versions")
    args = parser.parse_args()

    roots = [ROOT / "references", CORPUS_ROOT]
    terms = [term.casefold() for term in args.terms]
    matches = 0
    scanned = 0
    archive_root = ROOT / "corpus" / "source" / "野人蒸馏全部资料-整理版"
    files = set()
    for root in roots:
        if root.exists():
            files.update(p for p in root.rglob("*") if p.is_file() and p.suffix.lower() in {".md", ".txt", ".csv"})
    files = sorted(files, key=lambda p: ("00_导读.md" not in p.name, "正式汇总-2026-12-26.md" not in p.name, "final-audit-20261226.md" not in p.name, "全量版.md" not in p.name, "百万字汇总" in str(p), "逐字稿-1342份" not in str(p), len(str(p)), str(p)))
    for path in files:
        if not args.include_history and "05_历史版本（已被取代）" in path.parts:
            continue
        try:
            text = path.read_text(encoding="utf-8-sig", errors="replace")
        except OSError:
            continue
        scanned += 1
        for line_number, line in enumerate(text.splitlines(), 1):
            folded = line.casefold()
            if all(term in folded for term in terms):
                rel = path.relative_to(ROOT)
                print(f"{rel}:{line_number}: {line.strip()}")
                matches += 1
                if matches >= args.limit:
                    print(f"LIMIT reached ({args.limit}); scanned {scanned} files.")
                    return 0
    print(f"Scanned {scanned} files; matched {matches} lines.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

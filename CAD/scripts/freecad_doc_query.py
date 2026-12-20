#!/usr/bin/env python3
"""
FreeCAD Documentation Query CLI & Module
Allows AI agents and users to instantly search and look up documentation
across all 2,595+ FreeCAD documentation pages.

Usage:
    python scripts/freecad_doc_query.py <query> [--category <cat>] [--limit <n>]
"""

import sys
import json
import argparse
from pathlib import Path

# Ensure UTF-8 output on Windows consoles
if hasattr(sys.stdout, "reconfigure"):
    try:
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    except Exception:
        pass

INDEX_FILE = Path(__file__).resolve().parent.parent / "data" / "freecad_doc_index.json"

_INDEX_CACHE = None

def load_index():
    global _INDEX_CACHE
    if _INDEX_CACHE is not None:
        return _INDEX_CACHE
    if not INDEX_FILE.exists():
        raise FileNotFoundError(f"Documentation index not found at {INDEX_FILE}. Run scripts/build_doc_index.py first.")
    with open(INDEX_FILE, "r", encoding="utf-8") as f:
        _INDEX_CACHE = json.load(f)
    return _INDEX_CACHE

def search_docs(query: str, category: str = None, limit: int = 5):
    index = load_index()
    q = query.lower().strip()
    results = []

    for stem, page in index["pages"].items():
        if category and category.lower() not in page.get("category", "").lower():
            continue

        score = 0
        stem_lower = stem.lower()
        title_lower = page["title"].lower()
        summary_lower = page.get("summary", "").lower()

        # Exact match
        if q == stem_lower or q == title_lower:
            score += 100
        # Prefix match
        elif stem_lower.startswith(q) or title_lower.startswith(q):
            score += 50
        # Substring in title or command name
        elif q in stem_lower or q in title_lower:
            score += 30
        # Keyword in summary
        elif q in summary_lower:
            score += 10

        if score > 0:
            results.append((score, page))

    results.sort(key=lambda x: x[0], reverse=True)
    return [r[1] for r in results[:limit]]

def get_page(stem: str):
    index = load_index()
    return index["pages"].get(stem)

def main():
    parser = argparse.ArgumentParser(description="Query FreeCAD Documentation Database")
    parser.add_argument("query", help="Search query (e.g. 'Pad', 'PartDesign', 'PlaneGCS', 'Save')")
    parser.add_argument("--category", "-c", help="Filter by category (e.g. 'PartDesign', 'Standard Tools')")
    parser.add_argument("--limit", "-n", type=int, default=5, help="Number of results (default: 5)")
    args = parser.parse_args()

    results = search_docs(args.query, category=args.category, limit=args.limit)

    if not results:
        print(f"No documentation found for '{args.query}'.")
        sys.exit(0)

    print(f"\nSearch results for '{args.query}' ({len(results)} found):")
    print("=" * 60)
    for p in results:
        print(f"Command / Page: {p['title']} [{p['stem']}]")
        print(f"Category      : {p.get('category', 'General')}")
        if p.get("shortcut"):
            print(f"Shortcut      : {p['shortcut']}")
        print(f"Summary       : {p.get('summary', 'No summary available.')}")
        if p.get("links"):
            print(f"Related Links : {', '.join(p['links'][:5])}")
        print("-" * 60)

if __name__ == "__main__":
    main()

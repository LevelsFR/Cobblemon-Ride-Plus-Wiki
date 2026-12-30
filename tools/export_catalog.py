#!/usr/bin/env python3
"""Export an allowlisted catalogue from a local Ride+ resource directory."""
import argparse
import json
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "wiki"))
from build import MODES, STATS, pretty

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("resources", type=Path, help="Local directory containing species_additions and form_ridings")
    parser.add_argument("output", type=Path, help="Destination catalogue JSON")
    args = parser.parse_args()
    rows = []
    for folder in ("species_additions", "form_ridings"):
        directory = args.resources / folder
        if not directory.is_dir():
            raise SystemExit(f"Missing directory: {folder}")
        for file in sorted(directory.glob("*.json")):
            data = json.loads(file.read_text(encoding="utf-8"))
            target = data["target"]
            if not re.fullmatch(r"cobblemon:[a-z0-9_]+", target):
                raise ValueError("Invalid target")
            form = data.get("form") if folder == "form_ridings" else None
            slug = file.stem if form else target.split(":")[1]
            if not re.fullmatch(r"[a-z0-9_]+", slug):
                raise ValueError("Invalid slug")
            aspects = data.get("aspects", []) if form else []
            if form and not re.fullmatch(r"[A-Za-z0-9 _-]{1,60}", form):
                raise ValueError("Invalid form")
            if any(not isinstance(a, str) or not re.fullmatch(r"[a-z0-9_-]{1,60}", a) for a in aspects):
                raise ValueError("Invalid aspect")
            behaviours = {}
            for mode in MODES:
                source = data.get("riding", {}).get("behaviours", {}).get(mode)
                if source is None:
                    continue
                stats = {}
                for key in STATS:
                    value = source.get("stats", {}).get(key)
                    if value is not None:
                        if not isinstance(value, str) or not re.fullmatch(r"[0-9]{1,4}(-[0-9]{1,4})?", value):
                            raise ValueError("Invalid stat range")
                        stats[key] = value
                behaviours[mode] = {"stats": stats}
            rows.append({"slug": slug, "name": pretty(target) + (f" ({form})" if form else ""),
                         "target": target, "form": form, "aspects": aspects, "behaviours": behaviours})
    if not rows or len({r["slug"] for r in rows}) != len(rows):
        raise ValueError("Empty or duplicate catalogue")
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(sorted(rows, key=lambda r: r["name"].lower()),
                                      ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"Exported {len(rows)} catalogue entries")

if __name__ == "__main__":
    main()

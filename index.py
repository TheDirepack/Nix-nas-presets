#!/usr/bin/env python3
"""Write index.json, the list from which a NAS chooses. With --check only compare it."""

import hashlib
import json
from pathlib import Path
import sys

import yaml

ROOT = Path(__file__).resolve().parent


def entry(path):
    raw = path.read_bytes()
    preset = yaml.safe_load(raw)
    if preset["id"] != path.stem:
        sys.exit(f"{path.name}: the file must have the name of its id, {preset['id']}.yaml")
    return {key: preset[key] for key in ("id", "name", "description", "category")} | {
        "sha256": hashlib.sha256(raw).hexdigest()
    }


def main():
    presets = [entry(path) for path in sorted((ROOT / "presets").glob("*.yaml"))]
    text = json.dumps({"format": 1, "presets": presets}, indent=2, ensure_ascii=False) + "\n"
    index = ROOT / "index.json"
    if "--check" not in sys.argv:
        index.write_text(text)
    elif index.read_text() != text:
        sys.exit("index.json is out of date; run ./index.py")


if __name__ == "__main__":
    main()

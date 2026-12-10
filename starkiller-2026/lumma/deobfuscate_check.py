import argparse
import json
import os
import re
from pathlib import Path

MARKER_RE = re.compile(r"edx765", re.IGNORECASE)
INDICATOR_KEYWORDS = [
    "os_crypt",
    "Local Extension Settings",
    "Login Data",
    "Web Data",
    "Cookies",
    "Local State",
]


def inspect_file(file_path: Path) -> dict | None:
    try:
        text = file_path.read_text(encoding="utf-8", errors="ignore")
    except OSError:
        return None

    marker_hits = len(MARKER_RE.findall(text))
    keyword_hits = [kw for kw in INDICATOR_KEYWORDS if kw.lower() in text.lower()]

    if marker_hits or keyword_hits:
        return {
            "marker_edx765_count": marker_hits,
            "matched_keywords": keyword_hits,
        }
    return None


def main() -> None:
    parser = argparse.ArgumentParser(description="Read-only static indicator check.")
    parser.add_argument("target", help="File or directory to inspect")
    args = parser.parse_args()

    target = Path(args.target)
    results = {}

    if target.is_file():
        res = inspect_file(target)
        if res:
            results[str(target)] = res
    else:
        for root, _, files in os.walk(target):
            for name in files:
                fpath = Path(root) / name
                res = inspect_file(fpath)
                if res:
                    results[str(fpath)] = res

    print(json.dumps({"target": str(target), "findings": results}, indent=2))


if __name__ == "__main__":
    main()

import argparse
import json
import os
import re
from pathlib import Path

IGNORED_DIRS = {"__pycache__", ".git"}

PATTERNS = [
    (re.compile(r"\bCollectSystemInfo\b"), "CollectSystemInfo"),
    (re.compile(r"\bTrasStrings\b"), "TrasStrings"),
    (re.compile(r"\bResolveTheHash\b"), "ResolveTheHash"),
    (re.compile(r"System\.txt", re.IGNORECASE), "System.txt artifact reference"),
    (re.compile(r"\b(?:user32|kernel32|advapi32)\.dll\b", re.IGNORECASE), "Win32 DLL reference"),
]


def scan_file(path: Path) -> list[str] | None:
    try:
        content = path.read_text(encoding="utf-8", errors="ignore")
    except OSError:
        return None
    hits = [label for pat, label in PATTERNS if pat.search(content)]
    return hits or None


def main() -> None:
    parser = argparse.ArgumentParser(description="Defensive static check for system-info IOCs.")
    parser.add_argument("target", help="File or directory to scan")
    args = parser.parse_args()

    target = Path(args.target)
    findings: dict[str, list[str]] = {}

    if target.is_file():
        res = scan_file(target)
        if res:
            findings[str(target)] = res
    else:
        for root, dirs, files in os.walk(target):
            dirs[:] = [d for d in dirs if d not in IGNORED_DIRS]
            for name in files:
                fpath = Path(root) / name
                res = scan_file(fpath)
                if res:
                    findings[str(fpath)] = res

    print(json.dumps({"target": str(target), "findings": findings}, indent=2))


if __name__ == "__main__":
    main()

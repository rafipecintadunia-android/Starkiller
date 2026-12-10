import argparse
import json
import os
import re
from pathlib import Path

IGNORED_DIRS = {"__pycache__", ".git"}

NETWORK_PATTERNS = [
    (re.compile(r"\b195\.123\.226\.91\b"), "IP indicator (195.123.226.91)"),
    (re.compile(r"multipart/form-data", re.IGNORECASE), "Multipart form header pattern"),
    (re.compile(r"\bwininet\.dll\b", re.IGNORECASE), "WinINet DLL reference"),
    (re.compile(r"%APPDATA%\\Lumma", re.IGNORECASE), "Lumma AppData path indicator"),
    (re.compile(r"%LOCALAPPDATA%\\Temp", re.IGNORECASE), "LocalAppData Temp path indicator"),
]

FUNCTION_PATTERNS = [
    (re.compile(r"\bProcessMultipartRequest\b"), "ProcessMultipartRequest"),
    (re.compile(r"\bProcessAndSendData\b"), "ProcessAndSendData"),
    (re.compile(r"\bExtractUserData\b"), "ExtractUserData"),
    (re.compile(r"\bExtractFirefoxProfileData\b"), "ExtractFirefoxProfileData"),
]

API_RESOLVER_PATTERNS = [
    (re.compile(r"\bResolveTheHash\b"), "ResolveTheHash"),
    (re.compile(r"\bResolveHashes\b"), "ResolveHashes"),
]


def scan_file(path: Path) -> dict | None:
    try:
        content = path.read_text(encoding="utf-8", errors="ignore")
    except OSError:
        return None

    net_hits = [label for pat, label in NETWORK_PATTERNS if pat.search(content)]
    fn_hits = [label for pat, label in FUNCTION_PATTERNS if pat.search(content)]
    api_hits = [label for pat, label in API_RESOLVER_PATTERNS if pat.search(content)]

    if net_hits or fn_hits or api_hits:
        return {
            "network_and_artifact_indicators": net_hits,
            "function_indicators": fn_hits,
            "api_resolver_indicators": api_hits,
        }
    return None


def main() -> None:
    parser = argparse.ArgumentParser(description="Defensive static check for C2, network, and host IOCs.")
    parser.add_argument("target", help="File or directory to scan")
    args = parser.parse_args()

    target = Path(args.target)
    findings: dict[str, dict] = {}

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

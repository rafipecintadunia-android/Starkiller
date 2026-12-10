import argparse
import json
import os
import re
from pathlib import Path

IGNORED_DIRS = {"__pycache__", ".git"}

FEATURE_CONTEXT_PATTERNS = [
    (re.compile(r"\b(?:telegram\s+knock|knock\s+in\s+telegram)\b", re.IGNORECASE), "Telegram knock reference"),
    (re.compile(r"\bcookies?\s+restore\b", re.IGNORECASE), "Browser cookie restore reference"),
    (re.compile(r"\breverse\s+proxy\b", re.IGNORECASE), "Reverse proxy reference"),
    (re.compile(r"\b(?:non-resident\s+loader|loader)\b", re.IGNORECASE), "Loader indicator"),
    (re.compile(r"\b(?:file\s+grabber|grabber)\b", re.IGNORECASE), "File grabber indicator"),
    (re.compile(r"\bmorfer\b", re.IGNORECASE), "MORFER feature reference"),
]

CAMPAIGN_AND_TARGET_PATTERNS = [
    (re.compile(r"\b(?:lummac2|lumma\s*stealer|lumma)\b", re.IGNORECASE), "Lumma family reference"),
    (re.compile(r"\bdiscord\b", re.IGNORECASE), "Discord target reference"),
    (re.compile(r"\bmetamask\b", re.IGNORECASE), "MetaMask target reference"),
    (re.compile(r"\b(?:2fa|authenticator)\b", re.IGNORECASE), "2FA target reference"),
]


def scan_file(path: Path) -> dict | None:
    try:
        content = path.read_text(encoding="utf-8", errors="ignore")
    except OSError:
        return None

    feat_hits = [label for pat, label in FEATURE_CONTEXT_PATTERNS if pat.search(content)]
    camp_hits = [label for pat, label in CAMPAIGN_AND_TARGET_PATTERNS if pat.search(content)]

    if feat_hits or camp_hits:
        return {
            "feature_context_indicators": feat_hits,
            "campaign_and_target_indicators": camp_hits,
        }
    return None


def main() -> None:
    parser = argparse.ArgumentParser(description="Defensive static check for threat report / feature context IOCs.")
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

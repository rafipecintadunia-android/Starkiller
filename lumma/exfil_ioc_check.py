import argparse
import json
import os
import re
from pathlib import Path

IGNORED_DIRS = {"__pycache__", ".git"}

FUNCTION_PATTERNS = [
    (re.compile(r"\ballocateMemory\b"), "allocateMemory"),
    (re.compile(r"\bperformMemoryCheck\b"), "performMemoryCheck"),
    (re.compile(r"\brequestMemoryAllocation\b"), "requestMemoryAllocation"),
    (re.compile(r"\bprocessPath\b"), "processPath"),
    (re.compile(r"\bExtractUserData\b"), "ExtractUserData"),
    (re.compile(r"\bExtractFirefoxProfileData\b"), "ExtractFirefoxProfileData"),
    (re.compile(r"\bProcessAndSendData\b"), "ProcessAndSendData"),
]

API_RESOLVER_PATTERNS = [
    (re.compile(r"\bResolveHashes\b"), "ResolveHashes"),
    (re.compile(r"\bResolveTheHash\b"), "ResolveTheHash"),
    (re.compile(r"\bExtractFileInfoViaNTDLL\b"), "ExtractFileInfoViaNTDLL"),
    (re.compile(r"\bDecryptKeyData\b"), "DecryptKeyData"),
]

ARTIFACT_PATTERNS = [
    (re.compile(r"\bkey4\.db\b", re.IGNORECASE), "key4.db"),
    (re.compile(r"\blogins\.json\b", re.IGNORECASE), "logins.json"),
    (re.compile(r"\bcookies\.sqlite\b", re.IGNORECASE), "cookies.sqlite"),
    (re.compile(r"\bplaces\.sqlite\b", re.IGNORECASE), "places.sqlite"),
    (re.compile(r"\bformhistory\.sqlite\b", re.IGNORECASE), "formhistory.sqlite"),
    (re.compile(r"\bcert9\.db\b", re.IGNORECASE), "cert9.db"),
    (re.compile(r"\bdp\.txt\b", re.IGNORECASE), "dp.txt"),
    (re.compile(r"Local\s+State", re.IGNORECASE), "Local State"),
]

BROWSER_WALLET_PATTERNS = [
    (re.compile(r"\b(?:Chrome|Chromium|Edge|Kometa|Vivaldi|Brave|Opera)\b", re.IGNORECASE), "Browser target name"),
    (re.compile(r"\b(?:Binance|Electrum|Ethereum|keytore|keystore)\b", re.IGNORECASE), "Crypto wallet indicator"),
]


def scan_file(path: Path) -> dict | None:
    try:
        content = path.read_text(encoding="utf-8", errors="ignore")
    except OSError:
        return None

    fn_hits = [label for pat, label in FUNCTION_PATTERNS if pat.search(content)]
    api_hits = [label for pat, label in API_RESOLVER_PATTERNS if pat.search(content)]
    art_hits = [label for pat, label in ARTIFACT_PATTERNS if pat.search(content)]
    bw_hits = [label for pat, label in BROWSER_WALLET_PATTERNS if pat.search(content)]

    if fn_hits or api_hits or art_hits or bw_hits:
        return {
            "function_indicators": fn_hits,
            "api_resolver_indicators": api_hits,
            "artifact_indicators": art_hits,
            "browser_wallet_indicators": bw_hits,
        }
    return None


def main() -> None:
    parser = argparse.ArgumentParser(description="Defensive static check for path/profile/exfil routine IOCs.")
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

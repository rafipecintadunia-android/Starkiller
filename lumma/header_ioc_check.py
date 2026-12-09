import argparse
import json
import os
import re
from pathlib import Path

IGNORED_DIRS = {"__pycache__", ".git"}

HEADER_DECLARATION_PATTERNS = [
    (re.compile(r"\bGetFilePath\b"), "GetFilePath"),
    (re.compile(r"\bProcessMultipartRequest\b"), "ProcessMultipartRequest"),
    (re.compile(r"\bProccessingOrMapsTheWideCharacter\b"), "ProccessingOrMapsTheWideCharacter"),
    (re.compile(r"\bProcessFilePathAndUpdateSession\b"), "ProcessFilePathAndUpdateSession"),
    (re.compile(r"\bcheckFileStatus\b"), "checkFileStatus"),
    (re.compile(r"\bverifyFileStatus\b"), "verifyFileStatus"),
    (re.compile(r"\bWinnetDllFuncRelatedExfiltrationRoutineetc\b"), "WinnetDllFuncRelatedExfiltrationRoutineetc"),
    (re.compile(r"\bCryptoWallrtsAnd2FA\b"), "CryptoWallrtsAnd2FA"),
]

NT_AND_ENCODING_PATTERNS = [
    (re.compile(r"\bWideCharToMultiByte\b"), "WideCharToMultiByte"),
    (re.compile(r"\bNtQueryFileAttributes\b"), "NtQueryFileAttributes"),
    (re.compile(r"\bNtQueryAttributesFile\b"), "NtQueryAttributesFile"),
    (re.compile(r"\bNtCleanup\b"), "NtCleanup"),
    (re.compile(r"\\{1,2}\?\?\\{1,2}"), "NT object namespace prefix (\\??\\)"),
    (re.compile(r"\b0xfde9\b", re.IGNORECASE), "UTF-8 code page constant (0xfde9)"),
]


def scan_file(path: Path) -> dict | None:
    try:
        content = path.read_text(encoding="utf-8", errors="ignore")
    except OSError:
        return None

    decl_hits = [label for pat, label in HEADER_DECLARATION_PATTERNS if pat.search(content)]
    nt_hits = [label for pat, label in NT_AND_ENCODING_PATTERNS if pat.search(content)]

    if decl_hits or nt_hits:
        return {
            "header_declarations": decl_hits,
            "nt_and_encoding_indicators": nt_hits,
        }
    return None


def main() -> None:
    parser = argparse.ArgumentParser(description="Defensive static check for header routine IOCs.")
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

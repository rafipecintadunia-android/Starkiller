import argparse
import json
import os
import re
from pathlib import Path

IGNORED_DIRS = {"__pycache__", ".git"}

EXTENSION_IDS = {
    "nkbihfbeogaeaoehlefnkodbefgpgknn": "MetaMask",
    "ejbalbakoplchlghecdalmeeeajnimhm": "MetaMask",
    "ibnejdfjmmkpcnlpebklmnkoeoihofec": "TronLink",
    "fnjhmkhhmkbedjkkabndcnnogagogbneec": "Ronin Wallet",
    "fhbohimaelbohpjbbldcngcnapnedxz765dodjp": "Binance Chain Wallet",
    "hnfanknocfeedofbddgcijijnmedhnfkdnaad": "Coinbase Wallet",
    "ffnbelfdoeiohenkjibnmadjiehjhajb": "Yoroi",
    "jbdaocneiiinmjbjlgalhcelgbejmnid": "Nifty Wallet",
    "afbcbjpbpfadlkmhmclhkeeodmamcflc": "Math Wallet",
    "hpglfhgfnhbgpjdenjgmdgoeiappafln": "Guarda Wallet",
    "blnieiiiffboillknjnepogjhkngnoapac": "EQUAL Wallet",
    "cjelfplplebdjjenllpjcblmjkfcffne": "Jaxx Liberty",
    "fihkakfobkmkjojpchpfpcmhfjnmnfpi": "BitApp Wallet",
    "kncchdigobghenbbaddojjnnaogfppfjj": "iWlt Wallet",
    "amkmjjmmflddogmhpjloimipbofnfjih": "Wombat Wallet",
    "nlbmnnijcnlegkjjpcfjclmcfggfefdm": "MEW CX",
    "nanjmdknhkinifnkgdcggcfnhdaammmj": "Guild Wallet",
    "nkddgnfcdjgfddamfgcmfnlhccnimig": "Saturn Wallet",
    "cphhlgamgameodnhkjdmkpanlelnlohao": "NeoLine Wallet",
    "nhnkbkgjikgcigadomkphalanndcapjk": "Clover Wallet",
    "kpfopkelmapcoipemffendmdcghnegimn": "Liquality Wallet",
    "aiifbnbfobpmeekipheeijimdpnlpgpp": "Terra Station",
    "dmkamcknogkgcdfhhbddcghachkejeap": "Keplr Wallet",
    "fhmfendgdocmcbmfikdcogofphimnkno": "Sollet",
    "cnmamaachppnkjgnildpdmkaakejnhae": "Auro Wallet",
    "jojhfeoedkpkglbfimdfabpdfjaoolaf": "Polymesh Wallet",
    "flpiciilemghbmfalicajoolhkkenfel": "ICONex Wallet",
    "nknhiehlklippafakaeklbeglecifhad": "Nabox Wallet",
    "hcflpincpppdclinealmandijcmnkbgn": "KHC Wallet",
    "ookjlbkiijinhpmnjffcofjonbfbgaoc": "Temple Wallet",
    "mnfifefkajgfokdcjkimidiaecocnkjeh": "TezBox Wallet",
    "lodccjjbdhfakaekdiahmedfbieldgik": "DAppPlay Wallet",
    "ijmpgkjfkbfhoebgogflfebnmejmfbml": "BitClip Wallet",
    "lkcjlnjfpbikmcmbacljpdbijejflpcm": "Steem Keychain",
    "onofpnbbkehpmmoabgpcpmigafmmnjhl": "Nash Extension",
    "bcopgchhojmggmffilplmbdicgaihlkp": "Hycon Lite Client",
    "klnaejjgbibmhlephnhpmaofohgkpkgkd": "ZilPay",
    "aeachknmefphepccionboohckonoeemg": "Coin98 Wallet",
    "bhghoamapcdpbohphigoooaddinpkbai": "Authenticator",
    "dkdedlpgdmmkkfjabffeganieamfklkm": "Cyano Wallet",
    "nlgbhdfgdhgbiamfdfmbikcdghidoadd": "Byone Wallet",
    "infeboajgfhgbjpjbeppbkgnabfdkdaf": "OneKey Wallet",
    "cihmoadaighcejopammfbmddcmdekcje": "Leaf Wallet",
    "gaedmjdfmmahhbjefcbgaolhhanlaolb": "Authy",
}

ARTIFACT_PATTERNS = [
    (re.compile(r"Local\s+Extension\s+Settings", re.IGNORECASE), "Local Extension Settings"),
    (re.compile(r"\bLogin\s+Data\b", re.IGNORECASE), "Login Data"),
    (re.compile(r"\bWeb\s+Data\b", re.IGNORECASE), "Web Data"),
    (re.compile(r"\b(?:Network\\Cookies|Cookies)\b", re.IGNORECASE), "Cookies"),
    (re.compile(r"\bLocal\s+Storage\b", re.IGNORECASE), "Local Storage"),
    (re.compile(r"edx765", re.IGNORECASE), "edx765"),
]


def scan_file(path: Path) -> dict | None:
    try:
        content = path.read_text(encoding="utf-8", errors="ignore")
    except OSError:
        return None

    ext_hits = {
        ext_id: label
        for ext_id, label in EXTENSION_IDS.items()
        if re.search(rf"\b{re.escape(ext_id)}\b", content, re.IGNORECASE)
    }
    art_hits = [label for pat, label in ARTIFACT_PATTERNS if pat.search(content)]

    if ext_hits or art_hits:
        return {
            "extension_ids": ext_hits,
            "artifact_indicators": art_hits,
        }
    return None


def main() -> None:
    parser = argparse.ArgumentParser(description="Defensive static check for browser extension and artifact IOCs.")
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

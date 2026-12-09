import sys
import tempfile
from pathlib import Path
from fastapi import FastAPI, UploadFile, File
from pydantic import BaseModel

BASE = Path(__file__).resolve().parent
sys.path.insert(0, str(BASE / "lumma"))

import c2_ioc_check
import deobfuscate_check
import exfil_ioc_check
import extension_ioc_check
import header_ioc_check
import sysinfo_ioc_check
import threat_intel_check

app = FastAPI(title="Starkiller Mod", version="2.0.0", description="Starkiller Mod + Empire + Lumma IOC Check (defensive, read-only)")

class ScanText(BaseModel):
    filename: str = "paste.txt"
    content: str = ""

def scan_one_file(fpath: Path):
    entry = {}
    checks = [
        ("extensions_and_artifacts", extension_ioc_check),
        ("network_and_api", c2_ioc_check),
        ("system_info", sysinfo_ioc_check),
        ("collection_and_exfil", exfil_ioc_check),
        ("header_routines", header_ioc_check),
        ("threat_intel_context", threat_intel_check),
        ("deobfuscation", deobfuscate_check),
    ]
    for name, mod in checks:
        if hasattr(mod, "scan_file"):
            res = mod.scan_file(fpath)
            if res:
                entry[name] = res
    return entry

@app.get("/")
def root():
    return {"status": "ok", "app": "Starkiller Mod - Empire + Lumma IOC Check", "modules": ["empire", "lumma-ioc-check", "starkiller_mod"]}

@app.get("/health")
def health():
    return {"status": "healthy"}

@app.get("/ioc/modules")
def ioc_modules():
    return {"modules": ["deobfuscate", "extension", "c2", "sysinfo", "exfil", "header", "threat_intel"], "mode": "read-only static scan"}

@app.post("/scan-ioc")
def scan_ioc(body: ScanText):
    with tempfile.TemporaryDirectory() as td:
        p = Path(td) / body.filename
        p.write_text(body.content, errors="ignore")
        findings = scan_one_file(p)
    return {"filename": body.filename, "findings": findings, "summary": {k: 1 for k in findings}, "hit": bool(findings)}

@app.post("/scan-ioc-file")
async def scan_ioc_file(file: UploadFile = File(...)):
    data = await file.read()
    with tempfile.TemporaryDirectory() as td:
        p = Path(td) / (file.filename or "upload.txt")
        p.write_bytes(data)
        findings = scan_one_file(p)
    return {"filename": file.filename, "findings": findings, "summary": {k: 1 for k in findings}, "hit": bool(findings)}

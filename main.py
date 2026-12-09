import sys
import tempfile
import sqlite3
import json
from datetime import datetime
from pathlib import Path
from fastapi import FastAPI, UploadFile, File
from pydantic import BaseModel
import httpx, ipaddress, socket
from urllib.parse import urlparse
from fastapi import HTTPException

BASE = Path(__file__).resolve().parent
sys.path.insert(0, str(BASE / "lumma"))

import c2_ioc_check
import deobfuscate_check
import exfil_ioc_check
import extension_ioc_check
import header_ioc_check
import sysinfo_ioc_check
import threat_intel_check

DB = BASE / "starkiller.db"

def init_db():
    con = sqlite3.connect(DB)
    con.execute("""
        CREATE TABLE IF NOT EXISTS scans (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            filename TEXT,
            content TEXT,
            findings TEXT,
            hit INTEGER,
            created_at TEXT
        )
    """)
    con.commit()
    con.close()

def save_scan(filename, content, findings, hit):
    con = sqlite3.connect(DB)
    con.execute(
        "INSERT INTO scans (filename, content, findings, hit, created_at) VALUES (?, ?, ?, ?, ?)",
        (filename, content[:5000], json.dumps(findings), 1 if hit else 0, datetime.now().isoformat())
    )
    con.commit()
    con.close()

init_db()

app = FastAPI(title="Starkiller Mod", version="2.0.0", description="Starkiller Mod + Empire + Lumma IOC Check (defensive, read-only)")

class ScanUrl(BaseModel):
    url: str = "https://example.com"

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

@app.get("/history")
def history(limit: int = 20):
    con = sqlite3.connect(DB)
    con.row_factory = sqlite3.Row
    rows = con.execute("SELECT id, filename, hit, created_at, findings FROM scans ORDER BY id DESC LIMIT ?", (limit,)).fetchall()
    con.close()
    out = []
    for r in rows:
        out.append({"id": r["id"], "filename": r["filename"], "hit": bool(r["hit"]), "created_at": r["created_at"], "findings": json.loads(r["findings"] or "{}")})
    return {"total": len(out), "history": out}

@app.post("/scan-ioc")
def scan_ioc(body: ScanText):
    with tempfile.TemporaryDirectory() as td:
        p = Path(td) / body.filename
        p.write_text(body.content, errors="ignore")
        findings = scan_one_file(p)
    hit = bool(findings)
    save_scan(body.filename, body.content, findings, hit)
    return {"filename": body.filename, "findings": findings, "summary": {k: 1 for k in findings}, "hit": hit}

@app.post("/scan-ioc-file")
async def scan_ioc_file(file: UploadFile = File(...)):
    data = await file.read()
    with tempfile.TemporaryDirectory() as td:
        p = Path(td) / (file.filename or "upload.txt")
        p.write_bytes(data)
        findings = scan_one_file(p)
    hit = bool(findings)
    save_scan(file.filename or "upload.txt", data[:5000].decode(errors="ignore"), findings, hit)
    return {"filename": file.filename, "findings": findings, "summary": {k: 1 for k in findings}, "hit": hit}

@app.post("/scan-url")
async def scan_url(body: ScanUrl):
    u = urlparse(body.url)
    if u.scheme not in ("http","https") or not u.hostname or u.hostname in ("localhost",):
        raise HTTPException(400, "URL tidak aman")
    try:
        ip = ipaddress.ip_address(socket.gethostbyname(u.hostname))
        if ip.is_private or ip.is_loopback:
            raise HTTPException(400, "URL private tidak diizinkan")
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(400, f"Gagal resolve: {e}")
    async with httpx.AsyncClient(timeout=10, follow_redirects=True) as c:
        r = await c.get(body.url, headers={"User-Agent":"Starkiller-Mod/2.0"})
    import tempfile
    from pathlib import Path as _P
    with tempfile.TemporaryDirectory() as td:
        fp = _P(td)/"url.txt"
        fp.write_text(r.text, errors="ignore")
        findings = scan_one_file(fp)
    hit = bool(findings)
    save_scan(body.url, r.text[:5000], findings, hit)
    return {"url": body.url, "status_code": r.status_code, "findings": findings, "hit": hit}

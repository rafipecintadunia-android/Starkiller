import sys
import tempfile
import sqlite3
import json
from datetime import datetime
from pathlib import Path
OWNER_GITHUB='rafipecintadunia-android'
import os
OWNER_KEY=os.getenv('STARKILLER_KEY','')
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi import UploadFile, File
from pydantic import BaseModel
import httpx, ipaddress, socket
from urllib.parse import urlparse
from fastapi import HTTPException, Header, Depends
def check_owner(x_owner: str = Header(None), x_key: str = Header(None)):
    if x_owner != OWNER_GITHUB or x_key != OWNER_KEY:
        raise HTTPException(status_code=403, detail='Bukan owner! Akses ditolak')
    return True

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
app.add_middleware(CORSMiddleware, allow_origins=["*"], allow_methods=["*"], allow_headers=["*"])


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
async def scan_url(body: ScanUrl, _ok=Depends(check_owner)):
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

import io
import zipfile
import re
import hashlib
from fastapi import UploadFile, File


import io
import zipfile
import re
import hashlib
from fastapi import UploadFile, File

# Domain bawaan Android yang harus dibuang
IGNORE_DOMAINS = {"schemas.android.com", "cordova.apache.org", "www.w3.org", "aapt"}

@app.post("/scan-apk")
async def scan_apk(_ok=Depends(check_owner), file: UploadFile = File(...)):
    content = await file.read()
    file_hash = hashlib.sha256(content).hexdigest()
    if not zipfile.is_zipfile(io.BytesIO(content)):
        return {"filename": file.filename, "is_apk": False, "error": "Bukan file APK / ZIP"}
    
    urls = set()
    domains = set()
    ips = set()
    permissions = set()
    suspicious_strings = []
    native_libs = []
    dex_files = []
    
    try:
        z = zipfile.ZipFile(io.BytesIO(content))
        files = z.namelist()
        for name in files:
            if name.endswith(".so"):
                native_libs.append(name)
            if name.endswith(".dex"):
                dex_files.append(name)
        
        # Baca DEX + file teks, tapi buang karakter null / biner
        for name in files:
            if name.endswith((".dex", ".txt", ".json")) or name == "AndroidManifest.xml":
                try:
                    raw = z.read(name)
                    # Buang null byte, ambil string yang bisa dibaca minimal 4 karakter
                    strings = re.findall(rb"[\x20-\x7e]{4,}", raw)
                    for s in strings:
                        try:
                            t = s.decode()
                        except:
                            continue
                        # Cari URL asli, bukan schema android
                        for u in re.findall(r'https?://[a-z0-9\-\.]+(?:\.[a-z]{2,})(?:/[^\s"\'<>]*)?', t, flags=re.I):
                            if "schemas.android.com" in u or "cordova.apache.org" in u:
                                continue
                            urls.add(u)
                        for d in re.findall(r'(?:[a-z0-9-]+\.)+(?:com|net|org|xyz|top|shop|ru|io|me|cc|site|online|store)\b', t, flags=re.I):
                            d = d.lower()
                            if d in IGNORE_DOMAINS:
                                continue
                            domains.add(d)
                        for ip in re.findall(r'\b(?:\d{1,3}\.){3}\d{1,3}\b', t):
                            if not ip.startswith(("10.", "192.168.", "127.")):
                                ips.add(ip)
                        # Cari permission
                        for perm in re.findall(r'android\.permission\.[A-Z_]+', t):
                            permissions.add(perm)
                        # Cari string mencurigakan
                        low = t.lower()
                        for kw in ["send_sms", "read_sms", "keylog", "c2", "botnet", "webview", "accessibility", "overlay", "device_admin", "su", "root", "dexclassloader"]:
                            if kw in low:
                                suspicious_strings.append(t[:120])
                                break
                except:
                    pass
    except Exception as e:
        return {"error": str(e)}

    # Scoring
    score = 0
    reasons = []
    dangerous = ["android.permission.SEND_SMS","android.permission.READ_SMS","android.permission.READ_CONTACTS","android.permission.BIND_ACCESSIBILITY_SERVICE","android.permission.SYSTEM_ALERT_WINDOW","android.permission.REQUEST_INSTALL_PACKAGES","android.permission.BIND_DEVICE_ADMIN"]
    for d in dangerous:
        if d in permissions:
            score += 30
            reasons.append(f"Permission berbahaya: {d}")
    if "android.permission.CAMERA" in permissions and "android.permission.RECORD_AUDIO" in permissions:
        score += 10
        reasons.append("Camera + Mic aktif bersamaan")
    if len(domains) > 30:
        score += 10
        reasons.append(f"Banyak domain: {len(domains)}")
    if native_libs:
        score += 5
        reasons.append(f"Ada native lib: {len(native_libs)} file .so")
    if suspicious_strings:
        score += 15
        reasons.append(f"String mencurigakan ketemu: {len(suspicious_strings)}")
    
    risk = "CLEAN"
    if score >= 40:
        risk = "MALICIOUS"
    elif score >= 15:
        risk = "SUSPICIOUS"
    
    return {
        "filename": file.filename,
        "is_apk": True,
        "sha256": file_hash,
        "risk": risk,
        "score": score,
        "reasons": reasons,
        "permissions_found": sorted(list(permissions)),
        "real_urls_found": sorted(list(urls))[:50],
        "real_domains_found": sorted(list(domains))[:50],
        "ips_found": sorted(list(ips))[:20],
        "dex_files": dex_files,
        "native_libs": native_libs[:20],
        "suspicious_strings_sample": suspicious_strings[:10],
        "total_files": len(files)
    }

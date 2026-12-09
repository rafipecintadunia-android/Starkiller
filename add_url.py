import pathlib
p = pathlib.Path("main.py")
t = p.read_text()
if "ScanUrl" not in t:
    t = t.replace("from pydantic import BaseModel", "from pydantic import BaseModel\nimport httpx, ipaddress, socket\nfrom urllib.parse import urlparse\nfrom fastapi import HTTPException")
    t = t.replace('class ScanText(BaseModel):', 'class ScanUrl(BaseModel):\n    url: str = "https://example.com"\n\nclass ScanText(BaseModel):')
    t += '\n@app.post("/scan-url")\nasync def scan_url(body: ScanUrl):\n    u = urlparse(body.url)\n    if u.scheme not in ("http","https") or not u.hostname or u.hostname in ("localhost",):\n        raise HTTPException(400, "URL tidak aman")\n    try:\n        ip = ipaddress.ip_address(socket.gethostbyname(u.hostname))\n        if ip.is_private or ip.is_loopback:\n            raise HTTPException(400, "URL private tidak diizinkan")\n    except HTTPException:\n        raise\n    except Exception as e:\n        raise HTTPException(400, f"Gagal resolve: {e}")\n    async with httpx.AsyncClient(timeout=10, follow_redirects=True) as c:\n        r = await c.get(body.url, headers={"User-Agent":"Starkiller-Mod/2.0"})\n    import tempfile\n    from pathlib import Path as _P\n    with tempfile.TemporaryDirectory() as td:\n        fp = _P(td)/"url.txt"\n        fp.write_text(r.text, errors="ignore")\n        findings = scan_one_file(fp)\n    hit = bool(findings)\n    save_scan(body.url, r.text[:5000], findings, hit)\n    return {"url": body.url, "status_code": r.status_code, "findings": findings, "hit": hit}\n'
    p.write_text(t)
    print("OK ditambah")
else:
    print("udah ada")

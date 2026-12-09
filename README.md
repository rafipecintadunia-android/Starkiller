# Starkiller Mod 2.0.0
Gabungan: Empire + Lumma IOC Check + Starkiller Mod (FastAPI, jalan di Termux).

Cara jalanin:
./start.sh

Buka: http://127.0.0.1:8000/docs

Endpoint:
- GET / - info app
- GET /health - cek sehat
- GET /ioc/modules - daftar modul Lumma
- POST /scan-ioc - scan teks (JSON)
- POST /scan-ioc-file - scan file upload

Mode: defensive, read-only static scan.

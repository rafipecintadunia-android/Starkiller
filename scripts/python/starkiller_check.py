#!/usr/bin/env python3
"""
Starkiller Environment, API & Service Health Check
Versi: 2026.12.06 (Merged)
"""

import argparse
import json
import logging
import os
import platform
import shutil
import sys
import time
import urllib.error
import urllib.request
from pathlib import Path

# Konfigurasi Logging
LOG_DIR = Path("logs")
LOG_DIR.mkdir(exist_ok=True)

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(message)s",
    handlers=[
        logging.FileHandler(LOG_DIR / "starkiller_check.log"),
        logging.StreamHandler(sys.stdout),
    ],
)

DEFAULT_API_URL = "http://localhost:1337/api/version"

REQUIRED_TOOLS = {
    "python3": "Python 3 Runtime",
    "java": "Java Runtime / Compiler",
    "pwsh": "PowerShell Core",
    "node": "Node.js Runtime",
    "npm": "Node Package Manager",
}

EXPECTED_FILES = [
    "package.json",
    "scripts/java/StarkillerMonitor.java",
    "scripts/powershell/Invoke-Starkiller.ps1",
]


def check_os() -> None:
    """Memeriksa sistem operasi yang digunakan."""
    os_name = platform.system()
    release = platform.release()
    logging.info(f"OS Terdeteksi: {os_name} ({release})")

    if os.path.exists("/etc/fedora-release"):
        with open("/etc/fedora-release", "r", encoding="utf-8") as f:
            logging.info(f"Distro: {f.read().strip()}")


def check_dependencies() -> bool:
    """Memeriksa ketersediaan binary dependency utama."""
    all_ok = True
    logging.info("--- Memeriksa Dependencies ---")

    for cmd, desc in REQUIRED_TOOLS.items():
        path = shutil.which(cmd)
        if path:
            logging.info(f"[OK] {desc} ({cmd}) -> {path}")
        else:
            logging.warning(f"[MISSING] {desc} ({cmd}) tidak ditemukan di PATH")
            all_ok = False

    return all_ok


def check_project_files() -> bool:
    """Memeriksa kelengkapan struktur file proyek."""
    all_ok = True
    logging.info("--- Memeriksa Struktur File ---")

    for rel_path in EXPECTED_FILES:
        file_path = Path(rel_path)
        if file_path.exists():
            logging.info(f"[OK] File ditemukan: {rel_path}")
        else:
            logging.warning(f"[MISSING] File tidak ditemukan: {rel_path}")
            all_ok = False

    return all_ok


def check_api_status(url: str = DEFAULT_API_URL) -> bool:
    """Memeriksa koneksi ke API Starkiller/Empire."""
    logging.info(f"--- Memeriksa Koneksi API ({url}) ---")
    try:
        with urllib.request.urlopen(url, timeout=5) as response:
            raw_data = response.read().decode("utf-8")
            try:
                parsed = json.loads(raw_data)
                logging.info(f"[+] API Aktif: {json.dumps(parsed)}")
            except json.JSONDecodeError:
                logging.info(f"[+] API Aktif: {raw_data.strip()}")
            return True
    except urllib.error.URLError as e:
        logging.warning(f"[-] Tidak dapat terhubung ke server API ({url}): {e.reason}")
    except Exception as e:
        logging.warning(f"[-] Error saat memeriksa API ({url}): {e}")
    return False


def run_single_check(api_url: str) -> int:
    """Menjalankan pengecekan satu kali (cocok untuk install.sh)."""
    logging.info("=== Memulai Pengecekan Environment & API Starkiller ===")
    check_os()
    deps_ok = check_dependencies()
    files_ok = check_project_files()
    api_ok = check_api_status(api_url)

    if deps_ok and files_ok and api_ok:
        logging.info("[✓] Semua pengecekan (Environment & API) lolos.")
    else:
        logging.warning("[!] Pengecekan selesai dengan beberapa peringatan (cek log di atas).")

    return 0  # Tetap return 0 agar install.sh (set -e) tidak berhenti paksa


def run_daemon(api_url: str, interval: int = 60) -> None:
    """Menjalankan monitoring berkala untuk systemd service."""
    logging.info(f"=== Menjalankan Starkiller Health Daemon (interval: {interval}s) ===")
    try:
        while True:
            check_dependencies()
            check_project_files()
            check_api_status(api_url)
            time.sleep(interval)
    except KeyboardInterrupt:
        logging.info("Daemon dihentikan oleh user/sistem.")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Starkiller Environment & API Health Checker")
    parser.add_argument(
        "url",
        nargs="?",
        default=DEFAULT_API_URL,
        help=f"URL endpoint API (default: {DEFAULT_API_URL})",
    )
    parser.add_argument(
        "--url",
        dest="opt_url",
        default=None,
        help="Alternatif flag untuk URL endpoint API",
    )
    parser.add_argument(
        "--daemon",
        action="store_true",
        help="Jalankan terus-menerus sebagai background service (untuk systemd)",
    )
    parser.add_argument(
        "--interval",
        type=int,
        default=60,
        help="Interval pengecekan dalam detik saat mode daemon (default: 60)",
    )
    args = parser.parse_args()

    target_url = args.opt_url if args.opt_url else args.url

    if args.daemon:
        run_daemon(api_url=target_url, interval=args.interval)
    else:
        sys.exit(run_single_check(api_url=target_url))

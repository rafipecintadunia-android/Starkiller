#!/usr/bin/env python3
# check_system.py - v2026.12.08 + peringatan disk
# Cek CPU, RAM, Disk, Uptime

import os
import shutil
import platform
import datetime

print("=== SYSTEM CHECK ===")
print(f"Tanggal : {datetime.datetime.now()}")
print(f"OS      : {platform.system()} {platform.release()}")
print("-" * 35)

try:
    load = os.getloadavg()
    print(f"[CPU] Load: {load[0]:.2f} / {load[1]:.2f} / {load[2]:.2f}")
except:
    print("[CPU] Tidak tersedia")

try:
    with open('/proc/meminfo') as f:
        info = dict(line.split(':') for line in f)
        total_ram = int(info['MemTotal'].split()[0]) // 1024
        avail_ram = int(info['MemAvailable'].split()[0]) // 1024
        used_ram = total_ram - avail_ram
        persen_ram = used_ram * 100 // total_ram
        print(f"[RAM] Pakai: {used_ram} MB / {total_ram} MB ({persen_ram}%)")
        if persen_ram > 85:
            print("  [!] WARNING: RAM hampir penuh!")
except:
    print("[RAM] Pakai 'free -h' untuk cek")

# DISK - baca HOME, bukan /
total, used, free = shutil.disk_usage(os.path.expanduser("~"))
used_gb = used // (1024**3)
total_gb = total // (1024**3)
free_gb = free // (1024**3)
persen_disk = used * 100 // total
print(f"[DISK] Pakai: {used_gb} GB / {total_gb} GB ({persen_disk}%) | Sisa: {free_gb} GB")

if free_gb < 2:
    print("  [!!!] BAHAYA: Sisa disk < 2 GB! Segera hapus / backup!")
elif free_gb < 5:
    print("  [!] WARNING: Sisa disk < 5 GB! Waktunya bersih-bersih!")
else:
    print("  [OK] Disk masih aman")

print(f"[PYTHON] Versi: {platform.python_version()}")
print("-" * 35)
print("[✓] Selesai")

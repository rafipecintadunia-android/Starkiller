#!/bin/bash

echo "=== Starkiller Fedora Linux Environment Setup & Diagnostics ==="

if [ -f /etc/fedora-release ]; then
    echo "[+] Sistem Terdeteksi: $(cat /etc/fedora-release)"
else
    echo "[!] Peringatan: Sistem ini bukan Fedora Linux, beberapa perintah dnf mungkin berbeda."
fi

echo "[*] Memeriksa status SELinux..."
if command -v getenforce &> /dev/null; then
    echo "    Status SELinux: $(getenforce)"
fi

echo "[*] Menginstal paket prasyarat melalui DNF (Node.js, Python3, Java, Git)..."
sudo dnf install -y nodejs python3 java-17-openjdk-devel git curl

echo "[*] Mengaktifkan pnpm via Corepack..."
sudo corepack enable

echo "[*] Menginstal dependensi Starkiller..."
pnpm install

echo "[✅] Setup Starkiller untuk Fedora selesai! Jalankan 'pnpm dev' untuk memulai."

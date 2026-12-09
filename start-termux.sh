#!/data/data/com.termux/files/usr/bin/bash
# Starkiller All-in-One Termux Launcher
# Versi: 2026.12.08

cd "$(dirname "$0")" || exit 1
mkdir -p logs .pids

echo "=== Menjalankan Starkiller Stack di Termux ==="

# 1. Jalankan Frontend Vite (Port 5173)
echo "[+] Menjalankan Frontend Vite..."
nohup npm run dev -- --host > logs/vite.log 2>&1 &
echo $! > .pids/vite.pid

# 2. Jalankan Python Health Daemon
echo "[+] Menjalankan Python Monitor Daemon..."
nohup python3 scripts/python/starkiller_check.py --daemon --interval 60 > /dev/null 2>&1 &
echo $! > .pids/python.pid

# 3. Compile (jika belum) & Jalankan Java Monitor Daemon
if [ ! -f "scripts/java/StarkillerMonitor.class" ]; then
    echo "[+] Mengompilasi Java Monitor..."
    javac scripts/java/StarkillerMonitor.java
fi
echo "[+] Menjalankan Java Monitor Daemon..."
nohup java scripts.java.StarkillerMonitor --daemon --interval 60 > /dev/null 2>&1 &
echo $! > .pids/java.pid

# 4. Jalankan PowerShell Monitor Daemon
echo "[+] Menjalankan PowerShell Monitor Daemon..."
nohup pwsh scripts/powershell/Invoke-Starkiller.ps1 -Daemon -Interval 60 > /dev/null 2>&1 &
echo $! > .pids/pwsh.pid

sleep 3
echo ""
echo "[✓] Semua layanan latar belakang aktif!"
echo "    - Frontend UI : http://localhost:5173/"
echo "    - Folder Log  : ~/Starkiller/logs/"
echo "    - Hentikan    : ./stop-termux.sh"

#!/data/data/com.termux/files/usr/bin/bash
# Starkiller Termux Stopper

cd "$(dirname "$0")" || exit 1
echo "=== Menghentikan Semua Layanan Starkiller ==="

if [ -d ".pids" ]; then
    for pidfile in .pids/*.pid; do
        if [ -f "$pidfile" ]; then
            PID=$(cat "$pidfile")
            NAME=$(basename "$pidfile" .pid)
            if kill -0 "$PID" 2>/dev/null; then
                kill "$PID"
                echo "[✓] $NAME (PID $PID) dihentikan."
            fi
            rm -f "$pidfile"
        fi
    done
fi

# Pastikan child process Vite/Node ikut bersih
pkill -f "vite" 2>/dev/null || true
echo "[✓] Selesai."

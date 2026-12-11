#!/bin/bash
cd "$(dirname "$0")"
termux-wake-lock
mkdir -p logs
nohup python3 -m uvicorn main:app --host 0.0.0.0 --port 8000 > logs/server8000.log 2>&1 &
echo "Server 8000 jalan di background PID: $!"
# 8002 kalo belum jalan, jalanin juga
if ! pgrep -f "http.server 8002" > /dev/null; then
  nohup python3 -m http.server 8002 --bind 0.0.0.0 > logs/server8002.log 2>&1 &
  echo "Server 8002 jalan di background PID: $!"
else
  echo "Server 8002 udah jalan, skip"
fi
sleep 2
cat logs/server8000.log

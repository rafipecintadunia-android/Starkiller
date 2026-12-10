#!/bin/bash
echo "Starkiller 2026 Installing..."
pip install fastapi uvicorn python-multipart
cd starkiller-mod
python3 main.py &
python3 -m http.server 8002 &
wait

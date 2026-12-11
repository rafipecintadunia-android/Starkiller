#!/bin/bash
pkill -f "uvicorn main:app"
pkill -f "http.server 8002"
termux-wake-unlock
echo "Semua server dimatiin"

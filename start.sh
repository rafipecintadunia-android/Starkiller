#!/bin/bash
cd ~/Empire
pkill -f "empire.py server" 2>/dev/null
sleep 2
mkdir -p logs
nohup .venv/bin/python empire.py server > logs/empire.log 2>&1 &
sleep 20
termux-open-url http://localhost:1337/
tail -f logs/empire.log

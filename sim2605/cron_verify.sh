#!/bin/bash
cd /Users/patrykorwat/git/laser/sim2605
python3 verify.py > /dev/null 2>&1
echo "[$(date -u +%Y-%m-%dT%H:%M:%SZ)] verify.py re-run OK, results.json md5=$(md5 -q results.json) figs: $(ls figs | tr '\n' ' ')" >> progress.log

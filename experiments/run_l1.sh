#!/bin/bash
# MIRROR L1 runner wrapper - survives terminal disconnection
cd "$(dirname "$0")"
exec python3 -u runner_l1.py >> /tmp/mirror_l1_full.log 2>&1

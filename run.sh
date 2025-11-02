#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"
exec python3 ./touch_sync_player.py

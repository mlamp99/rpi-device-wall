#!/usr/bin/env bash
set -euo pipefail

echo "[SETUP] Updating apt and installing dependencies..."
sudo apt-get update

# Core tools and players
sudo apt-get install -y \
  vlc \
  python3 python3-pip python3-venv \
  fonts-dejavu-core \
  jq

# Optional: ffmpeg/ffplay if you prefer
# sudo apt-get install -y ffmpeg

echo "[SETUP] Ensuring Python deps..."
python3 -m pip install --upgrade pip
python3 -m pip install pygame==2.6.1

echo "[SETUP] Enable systemd-timesyncd (NTP)..."
sudo timedatectl set-ntp true

# Optional: set a specific local NTP server by uncommenting and editing:
# sudo bash -c 'cat >/etc/systemd/timesyncd.conf.d/iotc-ntp.conf <<CONF
# [Time]
# NTP=pool.ntp.org
# FallbackNTP=time.google.com
# CONF'
# sudo systemctl restart systemd-timesyncd

echo "[SETUP] Create user systemd unit for auto-start (optional)..."
mkdir -p ~/.config/systemd/user
cat > ~/.config/systemd/user/iotc-video-sync.service <<'UNIT'
[Unit]
Description=IoTConnect Touch-to-Start Video Sync
After=default.target graphical-session.target

[Service]
Type=simple
ExecStart=%h/pi-video-sync-demo/run.sh
Restart=on-failure
RestartSec=2

[Install]
WantedBy=default.target
UNIT

echo "[SETUP] Done."
echo "Use:  systemctl --user enable --now iotc-video-sync.service   # to auto-start"

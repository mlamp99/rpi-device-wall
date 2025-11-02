# /IoTConnect Multi‑Pi Synchronized *Touch‑to‑Start* Video Demo

This package sets up **14 Raspberry Pi systems (Ubuntu 24.04 Desktop)** to play the same MP4 in near‑sync.
Each Pi:
- keeps accurate time via `systemd-timesyncd` (NTP),
- shows a full‑screen **Touch to start** prompt,
- on first touch, **waits for the next whole minute** (by default) and then launches the video full‑screen,
- plays via **VLC**.

> Works under Wayland or X11. Touch acts like a click; any tap/click starts it.

---

## Files

- `setup.sh` — Installs dependencies, enables NTP, and optionally registers a systemd unit.
- `touch_sync_player.py` — Python app showing the full‑screen prompt and launching video at the synchronized start time.
- `config.json` — Adjustable settings (video path, sync behavior, etc.).
- `iotc-video-sync.service` — (Optional) systemd unit to auto‑launch the app on login/boot.
- `videos/iotconnect_wall.mp4` — Placeholder path; **put your MP4 here** (keep the filename or update `config.json`).

---

## Quick Start

1) Copy this folder to each Pi, e.g.
```bash
scp -r pi-video-sync-demo ubuntu@piX:~/
```

2) On each Pi, run setup:
```bash
cd ~/pi-video-sync-demo
chmod +x setup.sh
./setup.sh
```

3) Put your video at `videos/iotconnect_wall.mp4` (or edit `config.json`).

4) Start the app (will show a **Touch to start** full‑screen prompt):
```bash
./run.sh
```

5) Tap the screen (or click). The app will:
   - compute the **next whole minute** (≥5s from current time), 
   - display a countdown,
   - and start the video in full‑screen with VLC exactly at that timestamp.

> For a truly tight sync, tap each screen within the same minute window. The start is aligned by time, not by when you tapped.

---

## Optional: Auto‑start at boot

To run the app on user login (GUI session), **enable the systemd unit**:
```bash
systemctl --user enable --now iotc-video-sync.service
```
If you prefer a system-wide unit (starts headless), adjust the unit's `User=` and `Environment=DISPLAY=:0` as needed for your setup.

---

## Configuration (`config.json`)

```json
{
  "video_path": "videos/iotconnect_wall.mp4",
  "player": "vlc",
  "player_args": ["--fullscreen", "--no-video-title-show", "--quiet", "--play-and-exit"],
  "sync_mode": "next_minute",
  "min_lead_seconds": 5,
  "absolute_start_utc": "2025-10-27T17:30:00Z",
  "loop": false
}
```

- **video_path**: MP4 path local to the Pi.
- **player**: `vlc` (recommended) or `ffplay`/`mpv` (install and adjust args yourself).
- **player_args**: Default flags for VLC full-screen playback.
- **sync_mode**:
  - `next_minute` — wait for the next whole minute (≥ `min_lead_seconds` in the future).
  - `absolute` — use `absolute_start_utc` (ISO8601 UTC).
  - `none` — start immediately on touch (no sync).
- **min_lead_seconds**: ensures there's enough time to count down and be ready.
- **absolute_start_utc**: used when `sync_mode` is `absolute`.
- **loop**: if true, replays the video indefinitely.

---

## Notes

- **Time sync**: Setup enables `systemd-timesyncd`. You can set a local NTP server by editing `/etc/systemd/timesyncd.conf` (see `setup.sh` comments).
- **Touch**: Any touch/click triggers start; multiple touches are ignored after the first.
- **Wayland/X11**: The full‑screen prompt uses Pygame (SDL) and works on both.
- **Exit**: Press `Esc` to quit the prompt before starting. While video plays, quit via the player's controls or `pkill vlc`.

---

© 2025 Avnet | /IoTConnect demo helper. MIT License.

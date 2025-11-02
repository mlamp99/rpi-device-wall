#!/usr/bin/env python3
import os, sys, json, time, subprocess, math, signal
from datetime import datetime, timezone

# Lightweight full-screen prompt using pygame
import pygame

CFG_PATH = os.path.join(os.path.dirname(__file__), "config.json")

def load_cfg():
    with open(CFG_PATH, "r") as f:
        return json.load(f)

def next_minute_target(now: float, min_lead: int) -> float:
    # Next whole minute >= now + min_lead
    base = math.floor(now / 60.0) * 60.0 + 60.0
    if base - now < min_lead:
        base += 60.0
    return base

def parse_abs_utc(s: str) -> float:
    # Expect ISO8601 '...Z'
    try:
        dt = datetime.fromisoformat(s.replace('Z','+00:00')).astimezone(timezone.utc)
        return dt.timestamp()
    except Exception:
        raise ValueError(f"Invalid absolute_start_utc: {s}")

def launch_player(cfg):
    video = cfg["video_path"]
    if not os.path.exists(video):
        print(f"[ERROR] Video not found: {video}", file=sys.stderr)
        return None

    player = cfg.get("player","vlc")
    args = list(cfg.get("player_args", []))

    if player.lower() == "vlc":
        exe = "cvlc"
        if cfg.get("loop", False):
            args = ["--loop"] + args
        cmd = [exe] + args + [video]
    else:
        # fallback: ffplay/mpv (user must install and adjust as needed)
        exe = player
        cmd = [exe] + args + [video]

    print("[PLAYER] Starting:", " ".join(cmd))
    return subprocess.Popen(cmd)

def draw_centered_text(surface, text, font, color=(255,255,255)):
    w, h = surface.get_size()
    s = font.render(text, True, color)
    rect = s.get_rect(center=(w//2, h//2))
    surface.blit(s, rect)

def main():
    cfg = load_cfg()
    video = cfg["video_path"]
    sync_mode = cfg.get("sync_mode","next_minute")
    min_lead = int(cfg.get("min_lead_seconds", 5))

    pygame.init()
    flags = pygame.FULLSCREEN | pygame.NOFRAME
    screen = pygame.display.set_mode((0,0), flags)
    pygame.mouse.set_visible(False)

    width, height = screen.get_size()
    big = pygame.font.SysFont("DejaVu Sans", max(32, height//12))
    small = pygame.font.SysFont("DejaVu Sans", max(18, height//28))

    bg = (0,0,0)
    tapped = False
    target_ts = None

    clock = pygame.time.Clock()

    while True:
        for event in pygame.event.get():
            if event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE:
                pygame.quit()
                sys.exit(0)
            if not tapped and (event.type in (pygame.MOUSEBUTTONDOWN, pygame.FINGERDOWN)):
                tapped = True
                now = time.time()
                if sync_mode == "next_minute":
                    target_ts = next_minute_target(now, min_lead)
                elif sync_mode == "absolute":
                    target_ts = parse_abs_utc(cfg.get("absolute_start_utc",""))
                    if target_ts - now < min_lead:
                        print("[WARN] Absolute start is too soon; adding 10s buffer.")
                        target_ts = now + 10
                elif sync_mode == "none":
                    target_ts = now + 0.2
                else:
                    target_ts = next_minute_target(now, min_lead)
                print(f"[SYNC] Touch received. Target start (epoch): {target_ts}  ({datetime.fromtimestamp(target_ts, tz=timezone.utc).isoformat()})")

        screen.fill(bg)
        if not tapped:
            draw_centered_text(screen, "Touch to start", big)
            hint = f"Video: {os.path.basename(video)}   |   Sync: {sync_mode}"
            sh = small.render(hint, True, (180,180,180))
            screen.blit(sh, (20, height - sh.get_height() - 20))
        else:
            now = time.time()
            remaining = max(0, target_ts - now)
            msg = f"Starting in {remaining:0.1f}s"
            draw_centered_text(screen, msg, big)
            sub = f"Target: {datetime.fromtimestamp(target_ts, tz=timezone.utc).strftime('%H:%M:%S UTC')}"
            sh = small.render(sub, True, (180,180,180))
            screen.blit(sh, (20, height - sh.get_height() - 20))

            if remaining <= 0.05:
                pygame.display.flip()
                pygame.quit()
                proc = launch_player(cfg)
                if proc is None:
                    sys.exit(1)
                # Wait on player to exit
                try:
                    proc.wait()
                except KeyboardInterrupt:
                    proc.terminate()
                sys.exit(0)

        pygame.display.flip()
        clock.tick(60)

if __name__ == "__main__":
    main()

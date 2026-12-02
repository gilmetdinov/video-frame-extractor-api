"""Extract frames from video files by URL and save the images into ./frames/.

    export APIFY_TOKEN=...            # https://console.apify.com/settings/integrations
    python3 extract_frames.py https://media.w3.org/2010/05/sintel/trailer.mp4
    python3 extract_frames.py --mode interval --every 5 https://example.com/lecture.mp4
    python3 extract_frames.py --mode scenes --max 50 --width 1280 https://example.com/ad.mp4
    python3 extract_frames.py --mode timestamps --at 0:10 --at 1m30s https://example.com/demo.mp4

Needs direct links to video files (MP4, MOV, WEBM, MKV, M3U8). The synchronous call waits
up to 300 seconds, which covers most jobs; for long scene scans start the run asynchronously
(see the README).
"""
import argparse, os, re, sys, urllib.request
from apify_run import run_actor

ACTOR = "picdev~video-frame-extractor-mp4-to-jpg"

p = argparse.ArgumentParser()
p.add_argument("urls", nargs="+")
p.add_argument("--mode", default="count", choices=["count", "interval", "scenes", "keyframes", "timestamps"])
p.add_argument("--count", type=int, default=10, help="count mode: number of evenly spaced frames")
p.add_argument("--every", default="5", help="interval mode: seconds between frames")
p.add_argument("--at", action="append", default=[], help="timestamps mode: 90, 1:30 or 1m30s; repeatable")
p.add_argument("--max", type=int, default=100, help="max frames per video")
p.add_argument("--width", type=int, help="scale frames down to this width")
p.add_argument("--format", default="jpg", choices=["jpg", "png", "webp"])
a = p.parse_args()

run_input = {"videoUrls": a.urls, "mode": a.mode, "frameCount": a.count, "intervalSeconds": a.every,
             "timestamps": a.at, "maxFramesPerVideo": a.max, "imageFormat": a.format}
if a.width:
    run_input["maxWidth"] = a.width

os.makedirs("frames", exist_ok=True)
for item in run_actor(ACTOR, run_input):
    if item["type"] == "video":
        if item["status"] == "error":
            print(f"FAILED {item['videoUrl']}: {item['error']}", file=sys.stderr)
        else:
            print(f"{item['videoUrl']}: {item['framesExtracted']} frames, {item.get('durationSec')} s, "
                  f"contact sheet {item.get('contactSheetUrl')}")
        continue
    stamp = re.sub(r"[:.]", "-", item["timestamp"])
    path = f"frames/v{item['videoIndex']:02d}_{item['frameIndex']:04d}_{stamp}.{item['imageFormat']}"
    urllib.request.urlretrieve(item["imageUrl"], path)
    print(f"  {item['timestamp']}  {item['width']}x{item['height']}  {path}")

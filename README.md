# Video frame extractor API: extract frames from video by URL (MP4 to JPG, scene frames, thumbnails)

Examples in Python, Node and curl for extracting frames from video files by URL. You send direct links to MP4, MOV, WEBM, MKV or M3U8 files and get image links back as JSON: N evenly spaced frames, one frame every N seconds, one frame per scene change, the video's keyframes or the exact timestamps you list. They call the [Video Frame Extractor](https://apify.com/picdev/video-frame-extractor-mp4-to-jpg) Actor on Apify.

There is no ffmpeg to install and no video to download first.

![Ten evenly spaced frames from the Sintel trailer](docs/contact-sheet.jpg)

```bash
export APIFY_TOKEN=...   # https://console.apify.com/settings/integrations

python3 examples/extract_frames.py https://media.w3.org/2010/05/sintel/trailer.mp4
#   00:00:02.625  854x480  frames/v01_0001_00-00-02-625.jpg
#   00:00:07.833  854x480  frames/v01_0002_00-00-07-833.jpg
#   ...
# https://media.w3.org/2010/05/sintel/trailer.mp4: 10 frames, 52.208 s, contact sheet https://...
```

Python 3.9+ or Node 18+, no packages to install.

| File | What it does |
|---|---|
| [examples/extract_frames.py](examples/extract_frames.py) | Extracts frames in any mode and downloads the images into `frames/` |
| [examples/extract_frames.mjs](examples/extract_frames.mjs) | Prints timestamps and image links from Node |
| [examples/curl.sh](examples/curl.sh) | One curl command, scene mode |
| [examples/local_pyav.py](examples/local_pyav.py) | The same idea without Apify: PyAV on your own machine |

How the seeking and the scene detection work, with the code: [Extract frames from a video URL in Python without downloading the file](https://dev.to/picdev/extract-frames-from-a-video-url-in-python-without-downloading-the-file-3cpn).

## Modes

```bash
python3 examples/extract_frames.py --count 20 URL                         # 20 evenly spaced frames
python3 examples/extract_frames.py --mode interval --every 5 URL          # one frame every 5 seconds
python3 examples/extract_frames.py --mode scenes --max 50 URL             # one frame per cut
python3 examples/extract_frames.py --mode keyframes --max 40 URL          # the video's I-frames
python3 examples/extract_frames.py --mode timestamps --at 0:10 --at 1m30s URL
python3 examples/extract_frames.py --width 640 --format webp URL          # smaller images
```

## What you get

One row per frame:

```json
{
  "type": "frame",
  "videoUrl": "https://media.w3.org/2010/05/sintel/trailer.mp4",
  "videoIndex": 1,
  "frameIndex": 3,
  "timestampSec": 13.042,
  "timestamp": "00:00:13.042",
  "imageUrl": "https://api.apify.com/v2/key-value-stores/<storeId>/records/v001-f0003.jpg?signature=<...>",
  "key": "v001-f0003.jpg",
  "width": 854,
  "height": 480,
  "imageFormat": "jpg",
  "sizeBytes": 42538,
  "sceneScore": null
}
```

And one summary row per video:

```json
{
  "type": "video",
  "videoUrl": "https://media.w3.org/2010/05/sintel/trailer.mp4",
  "videoIndex": 1,
  "status": "ok",
  "error": null,
  "durationSec": 52.208,
  "width": 854,
  "height": 480,
  "fps": 24.0,
  "codec": "h264",
  "framesExtracted": 10,
  "contactSheetUrl": "https://api.apify.com/v2/key-value-stores/<storeId>/records/v001-contact-sheet.jpg?signature=<...>",
  "processingSec": 1.9
}
```

Image links are signed, so they open without your API token: paste them into a spreadsheet, an `<img>` tag or a vision model request.

## Input

| Field | Meaning |
|---|---|
| `videoUrls` | direct links to video files |
| `mode` | `count`, `interval`, `scenes`, `keyframes` or `timestamps` |
| `frameCount`, `intervalSeconds`, `timestamps` | the setting for the chosen mode |
| `sceneThreshold`, `minSceneGapSeconds` | scene sensitivity (default 0.3) and minimum distance between scenes |
| `startTime`, `endTime` | limit the range: `90`, `1:30` or `1m30s` |
| `maxFramesPerVideo` | cap on frames, default 100 |
| `imageFormat`, `imageQuality`, `maxWidth` | `jpg`, `png` or `webp`; quality 30 to 100; optional downscale |
| `contactSheet`, `zipFrames` | one grid image and one ZIP archive per video |

## Price

$0.001 per saved frame, which is $1 per 1,000 frames. Summary rows, contact sheets, ZIP archives and videos that fail are free. Apify's free plan includes $5 of monthly credit, which is about 5,000 frames.

## Long videos and batches

The examples use the synchronous endpoint, which waits up to 300 seconds. Count, interval and timestamp modes seek straight to each frame, so they finish in seconds even on long files. Scene mode decodes the whole range: a 10-minute 720p video takes about 45 seconds. For long scene scans or large batches, start the run and collect the result later:

```bash
# start
curl -s -X POST "https://api.apify.com/v2/acts/picdev~video-frame-extractor-mp4-to-jpg/runs" \
  -H "Authorization: Bearer $APIFY_TOKEN" -H "Content-Type: application/json" \
  -d '{"videoUrls": ["https://example.com/a.mp4", "https://example.com/b.mp4"], "mode": "scenes"}'

# the response has data.id and data.defaultDatasetId; when the run has finished:
curl -s "https://api.apify.com/v2/datasets/DATASET_ID/items" -H "Authorization: Bearer $APIFY_TOKEN"
```

## Limits

- Direct file links only. YouTube, TikTok and Instagram page URLs are not supported.
- Scene mode finds cuts and fades through black. A dissolve between two shots is not reported.
- Rotation metadata is ignored: a phone video stored sideways comes out sideways.
- The file server should support HTTP range requests.

## License

Code: MIT. The frames in `docs/contact-sheet.jpg` are from Sintel, © Blender Foundation, [durian.blender.org](https://durian.blender.org), CC BY 3.0.

"""The do-it-yourself version: N evenly spaced frames from a video URL with PyAV, no Apify.

    pip install av pillow
    python3 local_pyav.py https://media.w3.org/2010/05/sintel/trailer.mp4 10

The file is not downloaded. PyAV reads it over HTTP range requests, seeks to the keyframe
before each target time and decodes forward only as far as needed.
"""
import os, sys
import av


def frames_at(url, times):
    with av.open(url) as container:
        stream = container.streams.video[0]
        stream.thread_type = "AUTO"
        start = float(stream.start_time * stream.time_base) if stream.start_time else 0.0
        for t in times:
            # seek lands on the keyframe at or before t, never exactly on t
            container.seek(int((t + start) / stream.time_base), stream=stream, backward=True)
            for frame in container.decode(stream):
                if frame.pts is None:
                    continue
                now = float(frame.pts * stream.time_base) - start
                if now >= t:
                    yield now, frame.to_image()
                    break


def evenly_spaced(url, n):
    with av.open(url) as container:
        stream = container.streams.video[0]
        duration = float(stream.duration * stream.time_base) if stream.duration else container.duration / 1e6
    step = duration / n
    return [step * (i + 0.5) for i in range(n)]  # the middle of each slice: no black intro, no credits


if __name__ == "__main__":
    url, n = sys.argv[1], int(sys.argv[2]) if len(sys.argv) > 2 else 10
    os.makedirs("frames", exist_ok=True)
    for i, (t, image) in enumerate(frames_at(url, evenly_spaced(url, n)), 1):
        path = f"frames/{i:03d}_{t:07.2f}s.jpg"
        image.save(path, quality=85)
        print(f"{t:7.2f} s  {image.width}x{image.height}  {path}")

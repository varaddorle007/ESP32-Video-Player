#!/usr/bin/env python3
"""
ESP32 OLED Video Converter
Author: Varad Dorle (varaddorle007)

Converts any video into a C header (video_frames.h) that the ESP32 sketch
can play on a 128x64 SSD1306 OLED.

Requirements:
  pip install -r requirements.txt

Also needs FFmpeg backend support via OpenCV (usual OpenCV builds include it).

Usage:
  python convert_video.py video.mp4
  python convert_video.py video.mp4 -o ESP32_video_player/video_frames.h --fps 10
"""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

import cv2
import numpy as np


WIDTH = 128
HEIGHT = 64
BYTES_PER_FRAME = WIDTH * HEIGHT // 8  # 1024


def frame_to_bitmap(bw: np.ndarray) -> list[int]:
    """Pack a 128x64 binary image into Adafruit GFX horizontal MSB-first bytes."""
    data: list[int] = []
    for y in range(HEIGHT):
        for x in range(0, WIDTH, 8):
            value = 0
            for bit in range(8):
                if bw[y, x + bit] > 0:
                    value |= 0x80 >> bit
            data.append(value)
    return data


def convert_video(
    video_path: Path,
    output_path: Path,
    target_fps: float,
    threshold: int,
    preview_path: Path | None,
) -> int:
    cap = cv2.VideoCapture(str(video_path))
    if not cap.isOpened():
        raise RuntimeError(f"Cannot open video: {video_path}")

    original_fps = cap.get(cv2.CAP_PROP_FPS) or 30.0
    frame_interval = original_fps / target_fps

    print(f"Input:  {video_path}")
    print(f"Output: {output_path}")
    print(f"Source FPS: {original_fps:.2f}  ->  Target FPS: {target_fps}")

    frames: list[list[int]] = []
    frame_index = 0
    next_frame = 0.0

    while True:
        ok, frame = cap.read()
        if not ok:
            break

        if frame_index >= next_frame:
            h, w = frame.shape[:2]
            scale = min(WIDTH / w, HEIGHT / h)
            new_w = max(1, int(w * scale))
            new_h = max(1, int(h * scale))

            resized = cv2.resize(frame, (new_w, new_h), interpolation=cv2.INTER_AREA)
            canvas = np.zeros((HEIGHT, WIDTH, 3), dtype=np.uint8)
            x = (WIDTH - new_w) // 2
            y = (HEIGHT - new_h) // 2
            canvas[y : y + new_h, x : x + new_w] = resized

            gray = cv2.cvtColor(canvas, cv2.COLOR_BGR2GRAY)
            gray = cv2.equalizeHist(gray)
            _, bw = cv2.threshold(gray, threshold, 255, cv2.THRESH_BINARY)

            frames.append(frame_to_bitmap(bw))

            if preview_path is not None and len(frames) == 1:
                preview_path.parent.mkdir(parents=True, exist_ok=True)
                cv2.imwrite(str(preview_path), bw)
                print(f"Preview: {preview_path}")

            next_frame += frame_interval

        frame_index += 1

    cap.release()

    if not frames:
        raise RuntimeError("No frames extracted from video.")

    delay_ms = max(1, int(round(1000 / target_fps)))

    output_path.parent.mkdir(parents=True, exist_ok=True)
    with output_path.open("w", encoding="utf-8") as f:
        f.write("#pragma once\n")
        f.write("#include <Arduino.h>\n\n")
        f.write(f"#define VIDEO_WIDTH {WIDTH}\n")
        f.write(f"#define VIDEO_HEIGHT {HEIGHT}\n")
        f.write(f"#define VIDEO_FRAME_COUNT {len(frames)}\n")
        f.write(f"#define VIDEO_FRAME_BYTES {BYTES_PER_FRAME}\n")
        f.write(f"#define VIDEO_FRAME_DELAY {delay_ms}\n\n")
        f.write(
            "const uint8_t videoFrames[VIDEO_FRAME_COUNT][VIDEO_FRAME_BYTES] PROGMEM = {\n"
        )

        for frame in frames:
            f.write("{\n")
            for i in range(0, len(frame), 16):
                line = frame[i : i + 16]
                f.write("  ")
                f.write(", ".join(f"0x{b:02X}" for b in line))
                f.write(",\n")
            f.write("},\n")

        f.write("};\n")

    flash_kb = (len(frames) * BYTES_PER_FRAME) / 1024
    print()
    print(f"DONE — {len(frames)} frames")
    print(f"Approx flash use: {flash_kb:.1f} KB")
    print(f"Frame delay: {delay_ms} ms")
    print()
    print("Next: open ESP32_video_player/ESP32_video_player.ino in Arduino IDE and upload.")
    return len(frames)


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Convert a video into video_frames.h for the ESP32 OLED player."
    )
    parser.add_argument("video", type=Path, help="Input video file (mp4, avi, etc.)")
    parser.add_argument(
        "-o",
        "--output",
        type=Path,
        default=Path("ESP32_video_player/video_frames.h"),
        help="Output header path (default: ESP32_video_player/video_frames.h)",
    )
    parser.add_argument(
        "--fps",
        type=float,
        default=10.0,
        help="Target playback FPS (default: 10). Lower = less flash usage.",
    )
    parser.add_argument(
        "--threshold",
        type=int,
        default=100,
        help="B/W threshold 0-255 (default: 100). Raise if image is too white.",
    )
    parser.add_argument(
        "--preview",
        type=Path,
        default=Path("assets/preview.png"),
        help="Where to save a preview of the first frame",
    )
    args = parser.parse_args()

    if not args.video.exists():
        print(f"ERROR: video not found: {args.video}", file=sys.stderr)
        return 1

    if args.fps <= 0:
        print("ERROR: --fps must be > 0", file=sys.stderr)
        return 1

    try:
        convert_video(
            video_path=args.video,
            output_path=args.output,
            target_fps=args.fps,
            threshold=args.threshold,
            preview_path=args.preview,
        )
    except Exception as exc:  # noqa: BLE001 — CLI tool, show clean message
        print(f"ERROR: {exc}", file=sys.stderr)
        return 1

    return 0


if __name__ == "__main__":
    raise SystemExit(main())

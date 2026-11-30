#!/usr/bin/env python3
"""抽帧：给一段视频抽 t=1/5/9 三帧，并输出缩略图清单。

用法：
    python3 extract_frames.py <视频.mp4> <输出目录> [--times 1,5,9] [--per-second]

  --per-second：行军、行走、骑马、车辆镜头用：每秒抽一帧，
    用于逐秒对比位置（验倒退走）。

输出：
  - 输出目录/frame-t001.jpg 等缩略图；
  - 输出目录/frames.json 清单：每帧的时间点与文件路径。
依赖：ffmpeg。
"""
import argparse
import json
import subprocess
from pathlib import Path


def probe_duration(path):
    r = subprocess.run(
        ["ffprobe", "-v", "error", "-show_entries", "format=duration",
         "-of", "csv=p=0", str(path)],
        capture_output=True, text=True, check=True)
    return float(r.stdout.strip())


def grab(video, t, out):
    subprocess.run(
        ["ffmpeg", "-y", "-v", "error", "-ss", str(t), "-i", str(video),
         "-frames:v", "1", "-q:v", "3", str(out)],
        check=True)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("video")
    ap.add_argument("outdir")
    ap.add_argument("--times", default="1,5,9")
    ap.add_argument("--per-second", action="store_true")
    args = ap.parse_args()

    video = Path(args.video)
    outdir = Path(args.outdir)
    outdir.mkdir(parents=True, exist_ok=True)
    duration = probe_duration(video)

    if args.per_second:
        times = [float(t) for t in range(1, int(duration))]
    else:
        times = [float(t) for t in args.times.split(",") if t.strip()]

    frames = []
    for t in times:
        if t >= duration:
            continue
        name = f"frame-t{int(t):03d}.jpg"
        grab(video, t, outdir / name)
        frames.append({"t": t, "file": name})
        print(f"t={t}s -> {name}")
    (outdir / "frames.json").write_text(
        json.dumps({"video": str(video), "duration": duration,
                    "frames": frames},
                   ensure_ascii=False, indent=2),
        encoding="utf-8")
    print(f"共 {len(frames)} 帧，清单：{outdir / 'frames.json'}")


if __name__ == "__main__":
    main()

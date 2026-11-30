#!/usr/bin/env python3
"""通用收尾模板：把 Concat 拼好的画面与对白、BGM 合成成片。

输入：一段 JSON 计划文件，结构示例见下。
输出：成片 mp4（强制 yuv420p，见 douyin-spec.md）。

计划文件示例（plan.json）：
{
  "picture": "concat-export.mp4",        // Concat 导出的画面（默片）
  "dialogue": [                          // 对白：文件 + 在成片里的起始偏移（秒）
    {"file": "narr/s01-a.mp3", "at": 4.75},
    {"file": "narr/s01-b.mp3", "at": 9.30}
  ],
  "bgm": {"file": "bgm/theme.mp3", "volume": 0.08},
  "fade_duration": 0.6,                  // 段间叠化已在 Concat 里做，这里只做 BGM 淡入淡出
  "out": "final-v1.mp4"
}

注意：
  - 本脚本不管画面拼接（那是 Concat 的活），只做声音混音与压片。
  - 对白按 at 偏移放（adelay），不要漏。
  - 画面不加速声音：对白超长时，先在 dubbing 环节把语速 +10% 重录，
    不要在这里加速音频。
  - 输出强制 -pix_fmt yuv420p，否则 xfade 链会顶成 yuv444p，
    抖音上传报“解析失败”。
"""
import argparse
import json
import subprocess
import sys
from pathlib import Path


def run(cmd):
    print("+", " ".join(str(c) for c in cmd))
    subprocess.run(cmd, check=True)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("plan")
    args = ap.parse_args()
    plan = json.loads(Path(args.plan).read_text(encoding="utf-8"))

    pic = plan["picture"]
    dialogue = plan.get("dialogue", [])
    bgm = plan.get("bgm", {})
    out = plan["out"]

    # 探画面时长（BGM 淡出、apad 都按它算）
    probe = subprocess.run(
        ["ffprobe", "-v", "error", "-show_entries", "format=duration",
         "-of", "csv=p=0", pic],
        capture_output=True, text=True, check=True)
    duration = float(probe.stdout.strip())

    inputs = ["-i", pic]
    for d in dialogue:
        inputs += ["-i", d["file"]]
    if bgm.get("file"):
        inputs += ["-i", bgm["file"]]

    # 滤镜：每句对白 adelay 到它的偏移处；BGM 音量 + 淡入淡出；混音
    filters = []
    labels = []
    for i, d in enumerate(dialogue):
        ms = int(float(d["at"]) * 1000)
        filters.append(f"[{i + 1}:a]adelay={ms}:all=1[d{i}]")
        labels.append(f"[d{i}]")
    n_audio = 1 + len(dialogue) + (1 if bgm.get("file") else 0)
    if bgm.get("file"):
        bi = 1 + len(dialogue)
        vol = bgm.get("volume", 0.08)
        filters.append(
            f"[{bi}:a]volume={vol},afade=t=in:st=0:d=1,"
            f"afade=t=out:st={duration - 2:.2f}:d=2[bgm]")
        labels.append("[bgm]")
    filters.append(
        f"{''.join(labels)}amix=inputs={len(labels)}:normalize=0,"
        f"apad=pad_dur=0.6[aout]")
    fc = ";".join(filters)

    cmd = ["ffmpeg", "-y", *inputs,
           "-filter_complex", fc,
           "-map", "0:v", "-map", "[aout]",
           "-c:v", "libx264", "-pix_fmt", "yuv420p", "-profile:v", "high",
           "-crf", "20", "-c:a", "aac", "-b:a", "192k",
           "-movflags", "+faststart",
           "-t", str(duration + 0.6), out]
    run(cmd)

    # 出片检查：pix_fmt 必须是 yuv420p
    check = subprocess.run(
        ["ffprobe", "-v", "error", "-select_streams", "v:0",
         "-show_entries", "stream=pix_fmt", "-of", "csv=p=0", out],
        capture_output=True, text=True, check=True)
    pix_fmt = check.stdout.strip()
    print(f"pix_fmt={pix_fmt}")
    if pix_fmt != "yuv420p":
        print("错误：pix_fmt 不是 yuv420p，抖音会解析失败。", file=sys.stderr)
        sys.exit(1)
    print(f"wrote {out} ({duration:.2f}s)")


if __name__ == "__main__":
    main()

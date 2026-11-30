#!/usr/bin/env python3
"""群声混音：把一句齐声喊做成整齐的一声。

配方（已验证）：
  - 只用一个声音（云健，音节最紧）；
  - 6 层，只变音调（+0、+2、-2、+1、-1、+3Hz），语速不变所以时长一样；
  - 每层裁掉开头静音，起音对到采样点，0ms 混音。

用法：
    python3 group_voice_mix.py <文本> <输出.mp3> [--voice zh-CN-YunjianNeural]

依赖：ffmpeg；同目录的 edge_ws_tts.py（录制用）。
"""
import argparse
import subprocess
import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
EDGE = HERE / "edge_ws_tts.py"
PITCHES = ["+0Hz", "+2Hz", "-2Hz", "+1Hz", "-1Hz", "+3Hz"]


def run(cmd):
    print("+", " ".join(str(c) for c in cmd))
    subprocess.run(cmd, check=True)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("text")
    ap.add_argument("out")
    ap.add_argument("--voice", default="zh-CN-YunjianNeural")
    args = ap.parse_args()

    with tempfile.TemporaryDirectory() as td:
        td = Path(td)
        layers = []
        for i, pitch in enumerate(PITCHES):
            raw = td / f"layer{i}.mp3"
            # 录一层：同一文本、同一语速，只变音调
            run([sys.executable, str(EDGE), args.voice, args.text, str(raw),
                 "+0%", pitch])
            # 裁掉开头静音（起音对到采样点）
            trimmed = td / f"layer{i}-trim.mp3"
            run(["ffmpeg", "-y", "-v", "error", "-i", str(raw), "-af",
                 "silenceremove=start_periods=1:start_threshold=-50dB",
                 str(trimmed)])
            layers.append(trimmed)
        # 0ms 混音：6 层同时起音，不错开
        inputs = []
        for p in layers:
            inputs += ["-i", str(p)]
        run(["ffmpeg", "-y", "-v", "error", *inputs,
             "-filter_complex", "amix=inputs=6:normalize=0",
             "-ac", "1", args.out])
    print(f"wrote {args.out}")


if __name__ == "__main__":
    main()

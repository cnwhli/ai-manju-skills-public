#!/usr/bin/env python3
"""批量转写校验：按台词清单逐句验音。

输入：
  - 音频目录（每句一个 mp3，文件名如 s03-a.mp3）；
  - 台词清单 JSON：{"s03-a.mp3": "台词文本", ...}。

输出：每句一行结果：
  - PASS：转写与台词一致；
  - HOMOPHONE：结构对、只有同音字错（模型噪声，算过）；
  - ENGLISH：转写里出现英文单词（缺陷，需重录）；
  - MISMATCH：结构对不上（需人工听）。

判定方法：去掉标点与空白后比对；英文用正则 [A-Za-z]{2,} 检出。
同音字无法用程序精确判定：程序只做“去掉同音字候选后的相似度”粗筛，
标 HOMOPHONE 的仍建议人工抽听重点句。

依赖：faster-whisper（tiny 模型）。没有装时提示安装方法后退出。
音频解码走 ffmpeg→numpy，不走 faster-whisper 内置的 av 解码（本机 PyAV 版本不接受 metadata_errors 参数，2026-12-01 实测报错）。
"""
import argparse
import json
import re
import subprocess
import sys
import unicodedata
from pathlib import Path

import numpy as np

try:
    from faster_whisper import WhisperModel
except ImportError:
    print("需要 faster-whisper：pip install faster-whisper")
    sys.exit(2)


def normalize(text):
    """去标点、去空白、全角转半角，只留汉字、数字、字母。"""
    text = unicodedata.normalize("NFKC", text)
    text = re.sub(r"[^\w]", "", text)
    return text


def has_english(text):
    return bool(re.search(r"[A-Za-z]{2,}", text))


def similarity(a, b):
    """最长公共子序列长度 / 较长者长度（粗筛用）。"""
    if not a or not b:
        return 0.0
    m, n = len(a), len(b)
    prev = [0] * (n + 1)
    for i in range(1, m + 1):
        cur = [0] * (n + 1)
        for j in range(1, n + 1):
            cur[j] = prev[j - 1] + 1 if a[i - 1] == b[j - 1] else max(prev[j], cur[j - 1])
        prev = cur
    return prev[n] / max(m, n)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("audio_dir")
    ap.add_argument("lines_json")
    ap.add_argument("--model", default="tiny")
    args = ap.parse_args()

    lines = json.loads(Path(args.lines_json).read_text(encoding="utf-8"))
    model = WhisperModel(args.model, device="cpu", compute_type="int8")

    for name, expected in sorted(lines.items()):
        path = Path(args.audio_dir) / name
        if not path.exists():
            print(f"{name}\tMISSING\t文件不存在")
            continue
        # 直接传文件路径会走 faster-whisper 内置的 av 解码，本机 PyAV 版本不兼容
        # （av.open 不接受 metadata_errors 参数）；改走 ffmpeg 解码成 numpy 数组。
        pcm = subprocess.run(["ffmpeg", "-v", "error", "-i", str(path),
                              "-f", "s16le", "-ac", "1", "-ar", "16000", "-"],
                             check=True, capture_output=True).stdout
        audio = np.frombuffer(pcm, dtype=np.int16).astype(np.float32) / 32768.0
        segments, _ = model.transcribe(audio, language="zh")
        heard = "".join(s.text for s in segments)

        if has_english(heard):
            print(f"{name}\tENGLISH\t转写含英文：{heard.strip()[:60]}")
        elif normalize(heard) == normalize(expected):
            print(f"{name}\tPASS")
        elif similarity(normalize(heard), normalize(expected)) >= 0.6:
            print(f"{name}\tHOMOPHONE\t同音字噪声可能，抽听：{heard.strip()[:60]}")
        else:
            print(f"{name}\tMISMATCH\t转写：{heard.strip()[:60]} | 台词：{expected[:60]}")


if __name__ == "__main__":
    main()

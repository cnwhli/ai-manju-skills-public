#!/usr/bin/env python3
"""把段列表转成 Concat 组装计划的模板。

输入：segments.json，结构示例：
{
  "width": 1280, "height": 720, "fps": 24,
  "segments": [
    {"id": "cover", "file": "cover.mp4", "speed": 2.0, "note": "封面 2 倍速"},
    {"id": "hook", "file": "hook.mp4", "speed": 1.0},
    {"id": "s01", "file": "s01.mp4", "speed": 1.0, "slow_to": 12.5},
    {"id": "card-telegram", "file": "card-telegram.mp4", "duration": 3.0},
    {"id": "endcard", "file": "endcard.mp4", "trim": 6.0}
  ],
  "titles": [
    {"at_segment": "hook", "text": "某年秋日拂晓，山区隘口。", "show_sec": 4}
  ]
}

输出：打印一份按顺序的组装计划（段、源文件、倍速、时长、标题），
供 Concat 组装时照着执行；同时输出总时长估算。

注意：
  - clip_speed 的倍速要按片段的实际源时长算：speed = 源时长 / 目标时长，
    不要按假设的 10 秒算。本脚本只列计划，不探时长；跑之前先 ffprobe
    每段的实际时长填进 slow_to。
  - 封面只许 2 倍速，不许截头；片尾卡在成片里只用 6 秒。
"""
import argparse
import json
from pathlib import Path


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("segments_json")
    args = ap.parse_args()
    plan = json.loads(Path(args.segments_json).read_text(encoding="utf-8"))

    print(f"画布：{plan.get('width', 1280)}x{plan.get('height', 720)}"
          f"@{plan.get('fps', 24)}")
    total = 0.0
    for i, seg in enumerate(plan["segments"]):
        dur = seg.get("duration")
        if dur is None and seg.get("slow_to"):
            dur = seg["slow_to"]
        if dur is None:
            dur = 10.0  # 未填时长时按 10 秒估算，执行前必须用 ffprobe 核实
            mark = "（时长待核实）"
        else:
            mark = ""
        total += float(dur)
        speed = seg.get("speed", 1.0)
        note = seg.get("note", "")
        print(f"{i + 1:>2}. {seg['id']:<14} {seg['file']:<28} "
              f"speed={speed} dur={dur}s {mark} {note}")
    for t in plan.get("titles", []):
        print(f"标题：[{t['at_segment']}] {t['text']}（前 {t.get('show_sec', 4)} 秒）")
    print(f"估算总时长：{total:.2f}s（未计 0.6s 叠化重叠，实际略短）")


if __name__ == "__main__":
    main()

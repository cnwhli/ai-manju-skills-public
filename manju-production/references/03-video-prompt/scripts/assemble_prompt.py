#!/usr/bin/env python3
"""把一段的 shot.json 按六段式模板拼成完整提示词文本。

用法：
    python3 assemble_prompt.py shot.json [bias-checklist.md 的路径]

输出：打印提示词到 stdout，可重定向到 prompt.txt。
偏见清单条目从 bias-checklist.md 里按编号提取“解法”行，写进限制清单。
"""
import json
import re
import sys
from pathlib import Path

TEMPLATE = """横屏，16:9画幅，横构图。
STRICT ASPECT RATIO LOCK: The final output video MUST be 16:9 landscape.

1. 时长与画幅
时长 {duration} 秒，横屏 16:9。

2. 人物
{characters}

3. 场景
{setting}

4. 节拍时间轴
{beats}

5. 镜头语言
{cam}

6. 声音与对白
{audio}

7. 限制清单
{restrictions}
Avoid: {avoid}
"""


def load_bias(path):
    """从 bias-checklist.md 提取每条的标题与解法，返回 {编号: 文本}。"""
    text = Path(path).read_text(encoding="utf-8")
    out = {}
    # 条目标题形如 "## ⑦ 帽徽跑到帽子背面"：第一个词是编号，剩下的是标题
    for m in re.finditer(r"^## (\S+) (.+)$", text, re.M):
        num, title = m.group(1), m.group(2)
        start = m.end()
        nxt = text.find("\n## ", start)
        body = text[start:nxt if nxt != -1 else len(text)]
        # 取“解法”行，没有解法行就取第一段正文
        dm = re.search(r"解法：(.+)", body)
        if dm:
            out[num] = title + "：" + dm.group(1).strip()
        else:
            first = body.strip().splitlines()[0] if body.strip() else ""
            out[num] = title + "：" + first
    return out


def main():
    shot = json.loads(Path(sys.argv[1]).read_text(encoding="utf-8"))
    bias = {}
    if len(sys.argv) > 2:
        bias = load_bias(sys.argv[2])
    chars = "\n".join(
        "- " + c.get("description", "") + "（" + c.get("facing", "") + "）"
        for c in shot.get("characters", []))
    beats = "\n".join(
        b.get("t", "") + "：" + b.get("action", "")
        for b in shot.get("beats", []))
    cam = shot.get("camera", {})
    cam_txt = "，".join(str(v) for v in cam.values() if v)
    audio = shot.get("audio", "环境音。默认不加背景音乐。")
    if shot.get("dialogue"):
        audio += "\n对白：" + " / ".join(shot["dialogue"])
    restrictions = []
    avoid = []
    for num in shot.get("bias_flags", []):
        if num in bias:
            restrictions.append("（偏见" + num + "）" + bias[num])
    # 通用硬规则
    restrictions.append("画面里没有任何文字，天空是空白的。")
    restrictions.append("军装背面是素面，没有任何钮扣、没有任何门襟。")
    avoid.extend(["正脸特写", "文字", "卡其色", "土黄色"])
    print(TEMPLATE.format(
        duration=shot.get("duration_sec", 10),
        characters=chars or "（无人物）",
        setting=shot.get("setting", ""),
        beats=beats,
        cam=cam_txt,
        audio=audio,
        restrictions="\n".join(restrictions),
        avoid="、".join(avoid),
    ))


if __name__ == "__main__":
    main()

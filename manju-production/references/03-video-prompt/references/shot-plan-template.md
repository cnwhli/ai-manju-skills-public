# 镜头包：每镜三件套

## 一、文件结构

每集一个目录，每镜三个文件：

```
episode-07/
  s01/
    Start.png      # 首帧图（关键帧）
    prompt.txt     # 本镜完整提示词
    shot.json      # 本镜结构化信息
  s02/
    Start.png
    prompt.txt
    shot.json
```

## 二、shot.json 字段

```json
{
  "shot_id": "s01",
  "duration_sec": 10,
  "aspect": "16:9",
  "camera": {
    "shot_size": "远景",
    "movement": "固定",
    "position": "正后方高处俯拍",
    "note": "一动不动，绝不移动、绝不侧移、绝不推近"
  },
  "characters": [
    {
      "ref_id": "char-001",
      "description": "30 岁左右的青年男子，短发，深灰色宽松中山装",
      "facing": "背影",
      "waist_visible": false,
      "cap_back_visible": false
    }
  ],
  "setting": "某年秋日拂晓，山区隘口",
  "beats": [
    {"t": "0-3s", "action": "队伍在隘口集结"},
    {"t": "3-7s", "action": "队伍沿公路向前走"},
    {"t": "7-10s", "action": "队首走到隘口拐弯处"}
  ],
  "dialogue": [],
  "audio": "雨声，脚步声",
  "reference_images": [],
  "bias_flags": ["⑦", "⑮", "㉑", "㉗"],
  "status": "待生成",
  "versions": []
}
```

关键字段说明：

- `waist_visible`：腰间是否出镜。出镜就改机位（见偏见清单⑮）。
- `cap_back_visible`：帽子背面是否出镜。出镜就要查帽徽跑背面（见偏见清单⑦⑧）。
- `facing`：背影、侧影、正面。正面只用于远景小人或真实照片静态。
- `reference_images`：背影镜头留空（不传正脸参考图，见偏见清单⑲）。
- `bias_flags`：本镜适用的偏见清单编号，生成前逐条核对。
- `status`：待生成 / 生成中 / 待验片 / 通过 / 返工 / 兜底。
- `versions`：每次生成的版本号与结果（通过、缺陷、处置）。

## 三、使用流程

1. 写剧本时，每段拆成一镜或多镜，每镜先填 shot.json。
2. 按 shot.json 生成 prompt.txt（可用 `scripts/assemble_prompt.py`）。
3. 首帧图 Start.png 与 prompt.txt 一起作为生成输入（只用首帧生成，不用全能参考模式）。
4. 生成完，按 `references/06-frame-review/stage-guide.md` 验片，验片结果写回 shot.json 的 versions。
5. 哪镜穿帮只返工哪镜，不动别的镜。

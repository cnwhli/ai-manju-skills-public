# 画布数据模型：五类实体

## 一、实体与字段

### 章节（chapter）

| 字段 | 说明 |
|---|---|
| id | 章节号，全剧唯一 |
| num | 集号 |
| title | 标题 |
| era | 时间范围 |
| cities | 涉及地点 |
| story | 故事梗概 |
| bgm | 配乐 |
| voice | 配音方案 |
| status | 状态（见 status-flow.md） |
| note | 制作备注（开工前置、口径、待定事项） |

### 定妆（costume / asset）

| 字段 | 说明 |
|---|---|
| id | 登记号，全表唯一 |
| name | 名称，含版本号 |
| era | 适用年代、设定 |
| category | 类别：角色 / 服装 / 道具 / 场景 |
| image_key | 定妆图文件 ID |
| standard | 锁定标准（文字描述） |
| status | 待确认 / 已确认 / 已锁定 / 作废 |
| note | 迭代史、作废原因 |

### 规则（rule）

| 字段 | 说明 |
|---|---|
| id | 规则号 |
| category | 类别：史实 / 画风 / 台词 / 配乐 / 流程 |
| rule_text | 规则正文 |

### 版本（version）

| 字段 | 说明 |
|---|---|
| id | 版本号 |
| version | 版本名，如“第 1 集 v2” |
| date_label | 日期 |
| duration_label | 时长 |
| changes | 改动 |
| verdict | 待看片 / 通过 / 返工 |
| files | 文件位置 |

### 剧本（script）

| 字段 | 说明 |
|---|---|
| id | 剧本号 |
| chapter_id | 所属章节 |
| version_label | 剧本版本号 |
| source_file | 来源文件 |
| segments | 段列表（段号、标题、画面、运镜、声音、情绪） |
| lines | 台词行列表（段号、说话人、台词、标注：有来源、虚构） |

## 二、引用关系

- 章节 → 剧本（一对多，一个章节多个剧本版本，当前生效的只有一个）。
- 章节 → 版本（一对多）。
- 章节 → 定妆（多对多，记录“这集用了哪些定妆”）。
- 定妆 → 章节（反查：“这个定妆被哪些集引用”）。
- 规则 → 全剧（全局引用，不挂在某一集）。
- 剧本段 → 台词行（一对多）。

## 三、production.json

轻量版画布可以用一个 `production.json` 管全剧：

```json
{
  "series": "剧名",
  "chapters": [
    {"id": 1, "num": 1, "title": "开场", "status": "已成片"}
  ],
  "costumes": [
    {"id": 1, "name": "女主角定妆 v2", "status": "已锁定"}
  ],
  "rules": [
    {"id": 1, "category": "台词", "rule_text": "有来源的台词一字不动。"}
  ],
  "versions": [
    {"id": 1, "version": "第 1 集 v1", "verdict": "通过"}
  ],
  "scripts": [
    {"id": 1, "chapter_id": 1, "version_label": "试稿 v2"}
  ]
}
```

## 四、哈希 stale 标记

- 每条记录算一个内容哈希（名称 + 描述 + 引用文件 ID + 状态）。
- 每个引用方记录引用时的哈希值。
- 自检时比对当前哈希与引用时记录的哈希：不一致的，标 stale。
- 详见 `references/02-character-assets/references/consistency-check.md`。

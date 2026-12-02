---
name: manju-production
description: 按流水线做连续漫剧、短剧时用：从剧本、定妆、提示词、配音、拼片、验片到画布，七个阶段一次走完；只做单条视频、单张图片、单句配音时不要用这个 skill，改读对应阶段的文档。
license: MIT
---

# 漫剧制作流水线

Muse 单条视频做得好，连续的漫剧做不了——缺的是连续性管理。这个 skill 就是管连续性的：七个阶段，一条线走完。历史题材只是其中一类，通用方法加领域示例，换题材只换 references 里的领域包。

v1.1（2026-12-01）：并入 OpenMicroDrama 11 步成片工作流的可用部分（系列圣经、定景主图、关键帧先行、接缝处理、静音验片）与第 12 集实测新偏见 ㊱–㊼；借鉴评估见 references/borrowed-from-openmicrodrama.md。

v1.2（2026-12-02）：并入《持械入宋》拍法反推（分集剧本卡、钩子公式、下集交接单、单镜头参考绑定写法、五人小队结构）；借鉴评估见 references/borrowed-from-chixierusong.md。

## 流水线总图

按顺序走，不要跳阶段；前一阶段的产出是后一阶段的输入。

| 阶段 | 做什么（一句话） | 输入 | 产出 |
|---|---|---|---|
| 1 剧本 | 把事件演成带人物、对话、冲突的场景，对白为主 | 选题、素材、主题线 | 定稿剧本、分集剧本卡 |
| 2 定妆 | 角色、服装、道具、场景先锁定、登记，再生成 | 定稿剧本、参考来源 | 资产登记表、已锁定定妆 |
| 3 提示词 | 六段式提示词，生成前过一遍偏见清单 | 剧本、分镜、登记表 | 每段提示词、镜头包 |
| 4 配音 | 免费 Edge TTS 分声、逐句录、逐句转写验 | 台词表 | 逐句音频、群声音频 |
| 5 拼片 | Concat 拼画面、ffmpeg 收尾 | 已验片段、对白音频、BGM | 成片（yuv420p） |
| 6 验片 | 每段抽帧全看，行军类镜头逐秒比位置 | 生成好的片段 | 验片报告 |
| 7 画布 | 五类实体管全剧生产状态 | 各阶段产出 | 画布记录、下集交接单 |

执行顺序注意：验片（6）在拼片（5）之前——只有验过的片段才能进组装；配音（4）可以和生成（3）并行。表中 05、06 的编号是文件夹编号，不是执行顺序。

## 路由表：做到哪一步，读哪份文档

| 在做的事 | 先读 | 再按需读 |
|---|---|---|
| 写剧本 | references/01-drama-script/stage-guide.md | references/01-drama-script/references/ 下的台词规则、主题线、历史改编示例、分集剧本卡与钩子公式 |
| 建定妆、登记资产 | references/02-character-assets/stage-guide.md | references/02-character-assets/references/ 下的登记方法、复查与 stale、历史军服示例 |
| 写提示词、生成视频 | references/03-video-prompt/stage-guide.md | references/03-video-prompt/references/ 下的六段式模板、偏见清单 ①–㊼、镜头包模板 |
| 配音 | references/04-dubbing-edge-tts/stage-guide.md | references/04-dubbing-edge-tts/references/ 下的分声表、验证规则；脚本在 scripts/ |
| 拼片 | references/05-assembly-ffmpeg/stage-guide.md | references/05-assembly-ffmpeg/references/ 下的组装方法、抖音规格；脚本在 scripts/ |
| 验片 | references/06-frame-review/stage-guide.md | references/06-frame-review/references/ 下的缺陷分类表；脚本在 scripts/ |
| 管画布 | references/07-production-board/stage-guide.md | references/07-production-board/references/ 下的数据模型、状态流、下集交接单；种子在 assets/ |

## 跨阶段通用规矩

- **连续性第一**：一个资产一个 ID，全剧样子一致；人物描述逐字复用；改一个属性全图复查，相关分镜标 stale。
- **每集交付物**：剧本、验片报告、成片、发布包（第几集、标题、内容、话题），缺一不可。
- **确认的东西当天同步到画布**：定妆确认、规则定下来、章节状态变了、版本出了，当天就记进画布，不能只记在备忘里。
- **发现错误修完就记下来**：错误加改正方法记进备忘，下次生成前先过一遍，同一个错误不犯第二遍。
- **止损线**：同一段反复失败超过 3 次就停，改非生成方案（静帧兜底）；重生成是抽奖，不是修复。
- **成片标准**：成片必须带声音，必须 yuv420p；封面 2 倍速绝不截头；片尾卡 6 秒；新版本用新文件名。

## 使用方法

1. 从第一阶段开始，按路由表读对应阶段的 stage-guide.md。
2. 详细内容按需读：每个阶段的 references、scripts、assets 都在它自己的文件夹里，不要一次全加载。
3. 一集做完，回到画布记版本、记状态，再开下一集。

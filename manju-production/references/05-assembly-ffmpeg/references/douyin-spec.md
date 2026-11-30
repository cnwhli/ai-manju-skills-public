# 抖音出片规格

## 一、编码

- 容器：MP4（H.264 + AAC）。
- 像素格式：**yuv420p**（强制）。yuv444p 上传抖音报“解析失败”。
- Profile：High。
- 帧率：24fps 或 30fps，全集统一。
- 分辨率：1280×720（横屏 16:9）。
- CRF：20（完整版）；轻量版 CRF 24，maxrate 1800k。
- faststart：加 `-movflags +faststart`，方便在线播放。

## 二、出片前检查

出片后、交付前，跑一遍：

```bash
ffprobe -v error -select_streams v:0 \
  -show_entries stream=width,height,r_frame_rate,pix_fmt,codec_name \
  -of default=noprint_wrappers=1 input.mp4
ffprobe -v error -show_entries format=duration -of default=noprint_wrappers=1 input.mp4
```

- pix_fmt 必须是 yuv420p。
- 宽高 1280×720，画幅 16:9。
- 时长与计划一致。

## 三、封面

- 封面视频 2 倍速播放（约 9.5 秒 → 4.75 秒），标题全部显露出来，又短又有冲击力。
- **绝不截头**：封面标题是分阶段淡入的（先出大标题，再出副标题，最后出单集标题），截前 2 秒会把后两级标题切掉。
- 三级标题：大系列标题最大最上、金线隔开、小系列标题居中、单集标题在下。

## 四、片尾卡

- 成片里的片尾卡 6 秒（片尾卡文件本身是 10 秒，成片里只用 6 秒）。
- 格式：上面一张照片（真人照片或战役照片），下面是文字介绍（这个人物或这场战役的大概介绍）。
- 片尾卡不写“本集只讲到某某为止”这类话。

## 五、轻量版

- 在线播放失败、文件太大时，压一个轻量版：CRF 24，maxrate 1800k，+faststart。
- 轻量版也要 yuv420p，压完同样 ffprobe 验。
- 轻量版只解决播放与传输问题，不改变内容；正式发抖音用完整版（或抖音版）。

## 六、版本与文件名

- 修订版用新文件名（如 `成片v2.mp4`、`成片v2-抖音版.mp4`），不要覆盖旧文件。
- 同一文件名会让播放端读到旧缓存，改了等于没改。

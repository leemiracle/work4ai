# 04 · video.py 合成引擎：从素材切片到成片的 MoviePy 工厂

## 角色定位

`app/services/video.py`（1087 行）是项目的"成片车间"：task.py 交来素材路径、旁白音频和字幕文件，它负责切片整形、逐段转码、拼接、字幕渲染、BGM 混音，产出 `final-N.mp4`。`app/services/utils/video_effects.py`（73 行）是附属转场库。

## 内部结构

编码器治理是一条三级回退链：`_get_configured_video_codec()`（video.py:137）只认 6 种白名单编码器（video.py:72-79，libx264 + nvenc/amf/qsv/mf/videotoolbox）；`_ffmpeg_encoder_exists()`（video.py:157）lru_cache 缓存 `ffmpeg -encoders` 探测；`_write_videofile_with_codec_fallback()`（video.py:241）硬编码失败时用 libx264 重写，重写成功才把该编码器进程级禁用（video.py:218）——以此区分"显卡不支持"与"文件被占用"（video.py:229-234）。

核心 `combine_videos()`（video.py:500）：读旁白时长即关句柄（video.py:510-516）；素材按 `max_clip_duration` 切成 `SubClippedVideoClip`（video.py:39，sequential 只取首段 video.py:557-558）；random 模式经 `_prioritize_unique_source_clips()`（video.py:83）重排——每源挑最长片段为 primary、其余为 overflow（video.py:111-116），降低同一素材反复出现；逐段 resize 到目标分辨率（等比直接缩放，否则黑底 letterbox，video.py:591-604）、套转场（六种分支 video.py:607-625）、写 `temp-clip-N.mp4`（video.py:631）；素材不足 `itertools.cycle` 循环补齐到音频时长（video.py:659-667）；最后生成 concat 清单交 ffmpeg 子进程一次编码（video.py:281，路径含反斜杠与单引号转义 video.py:264-278）。

`generate_video()`（video.py:796）负责成片：内嵌 `create_text_clip()`（video.py:835）用 PIL 逐行测宽折行（video.py:699，超宽 token 字符级拆分 video.py:717），保守高度防 MoviePy `method=label` 裁末行（video.py:846-850）；字幕位置四档 bottom/top/custom/center（video.py:918-933），custom 带 y 轴 clamp；BGM 走 `get_bgm_file()`（video.py:464），挂 MultiplyVolume + AudioFadeOut(3) + AudioLoop（video.py:961-966）。`preprocess_video()`（video.py:992）管本地素材：480 像素分辨率闸（video.py:1042）、图片做 3 秒 1→120% 放大动画并转 mp4（video.py:1063-1076）。

## 外部连接

依赖 moviepy 2.x 与 PIL（video.py:14-25），ffmpeg 经 subprocess 直调（薄包装 video.py:126-134）。三处消费 `file_security.resolve_path_within_directory`：BGM 限 resource/songs（video.py:443-461）、本地素材限 local_videos（video.py:1006）。上游消费方是 task.py:169/181/216/233。转场四工厂 fadein/fadeout/slidein/slideout（video_effects.py:5/10/15/44），slide 系不用 MoviePy 内置效果而是显式黑底+位移——注释直言内置 SlideIn"画面几乎看不出变化"（video_effects.py:17-20）。

## 数据流

素材路径 + audio.mp3 → combine_videos 切片/转场/写 temp-clip → ffmpeg concat 得 combined-N.mp4 → generate_video 叠 SubtitlesClip 字幕层（video.py:948-956）、混旁白与 BGM、按输入音频采样率写出（video.py:975-987）→ final-N.mp4。图片素材入流程前已被 preprocess_video 转成带 zoom 动画的 mp4；temp-clip 与 concat 清单在 finally/末尾清理（video.py:333-334、693）。

## 设计决策

1. **逐段写盘再 ffmpeg 一次拼接**：避免 MoviePy 数十 clip 驻留内存反复重编码，注释明言为降低画质劣化与颜色偏移（video.py:310-311），兼防内存溢出。
2. **硬编码白名单+运行时熔断**：不开放任意 ffmpeg 参数（video.py:139-143），失败后进程级禁用避免每段重复失败（video.py:200-205）。
3. **stdout 静默与素材去重**：`_open_video_clip_quietly`（video.py:365-392）压掉 MoviePy 2.1.x 内部 `print` 造成的"生成失败"错觉；素材先每源一个最长片段、不足再兜底（video.py:83-123），把"素材重复"从概率问题变确定性问题。
4. **字体双默认口径**：API 层 schema 默认 `STHeitiMedium.ttc`（schema.py:100；video.py:819-820 再兜底），WebUI 层默认 `MicrosoftYaHeiBold.ttc`（Main.py:1174），实体是 resource/fonts 下 7 个 ttf/ttc。

## 新人提示

改代码先看 `close_clip()`（video.py:395-430）：递归关闭 reader/audio/mask/子 clip 并 `gc.collect()`，所有早退路径靠它防句柄泄漏。`VideoTransitionMode.none` 的值是 `None` 不是字符串（schema.py:24），故 combine_videos 用 `getattr(...value...)` 双口径兼容 API 直调（video.py:521）。临时文件须与输出同目录（video.py:812-815 引 issue #217：Windows 跨盘 WinError 32）。

## 本篇锚点清单

video.py:14-25/39/72-79/83/111-116/126-134/137/157/200-205/218/229-234/241/264-278/281/310-311/333-334/365-392/395-430/443-461/464/500/510-516/521/557-558/591-604/607-625/631/659-667/693/699/717/796/812-815/819-820/835/846-850/918-933/948-956/961-966/975-987/992/1006/1042/1063-1076；video_effects.py:5/10/15/17-20/22/44；schema.py:24/100；task.py:169/181/216/233；Main.py:1174

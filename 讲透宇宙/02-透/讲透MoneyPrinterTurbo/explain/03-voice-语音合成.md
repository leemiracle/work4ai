# 03 · voice.py 语音合成：语音名即路由，五条引擎线与一个兼容层

## 角色定位

`app/services/voice.py`（1508 行）是音频生产线：脚本文本进来，MP3 音频 + 字幕时间轴（SubMaker 对象）出去。最大特点是**用语音名字符串本身做路由**——前缀 `siliconflow:`/`gemini:`/`mimo:`、后缀 `-V2`、哨兵值 `no-voice` 分别把请求分到五条引擎线；后半段是字幕聚合与时长计算。全文件的主线焦虑是 **edge_tts 7.x 升级兼容**：大量函数存在的唯一理由是新旧两代 SubMaker/Communicate API 并存。

## 内部结构

**总入口 `tts()`（L301-363）的真实分派顺序**（亲读源码核实的 if/elif 链）：① L308 `is_no_voice` 命中哨兵（`no-voice` 或别名 `none`，L32/L36）→ 估算时长 + FFmpeg 静音 MP3 占位（L214-298），整段文本填充兼容字幕返回；② L320 `is_azure_v2_voice`（`-V2` 后缀）→ `azure_tts_v2` 付费 SDK 线（L830-922）；③ L322 前缀 `siliconflow:` → `siliconflow_tts`（L689-827）；④ L339 `gemini:` → `gemini_tts`（L925-1042）；⑤ L351 `mimo:` → `mimo_tts`（L1045-1142）；⑥ L363 兜底 → `azure_tts_v1`（L634-686），即 edge-tts 免费通道。注意 `is_azure_v2_voice` 返回剥离 `-V2` 后的语音名，直接当真值用（L181-185）。**各线要点**：v1 线流式消费——`create_edge_tts_communicate`（L477-498）用 `inspect.signature` 探测新版 `boundary` 参数兼容旧依赖；`stream_edge_tts_chunks`（L587-631）统一同步/异步两种流；超时靠 daemon 线程 + Queue，默认 30s（L29，L534-584）。v2 线注册 WordBoundary 回调逐词采时间轴（L861-873）。gemini 线响应是 raw PCM 24000Hz 单声道，pydub 转 MP3（L1008-1022）。mimo 线走 OpenAI 兼容接口，**文本放 `assistant` 消息**、音频 base64 回传（L1093-1117）。**兼容层**：`ensure_legacy_submaker_fields`（L390-402）给 7.x SubMaker 补旧字段 `subs/offset`；`populate_legacy_submaker_with_full_text`（L405-474）为无逐词边界的服务按字符比例造时间轴；`mktimestamp`（L45-56）自制 100ns→SRT 格式化。**字幕线**：`create_subtitle`（L1368-1393）按 cues 优先/legacy 兜底聚合，段数与脚本断句数不等则拒写（L1385-1389）；三层匹配容忍标点差异与阿拉伯语字形变体（L1186-1237）。

## 外部连接

上游 `services/task.py:98-103` 调 `voice.tts()`，且 L100 先过 `parse_voice_name`（剥 `-Female/-Male`，L173-178）——mimo 分支注释 L353-354"两种格式都兼容"就是防这一手。时长经 `get_audio_duration`（L1426-1438）回填任务状态（task.py:113）。WebUI 语音下拉数据来自 `get_all_azure_voices`（L156-170，读静态 `azure_voices.json`，**实测 331 条，"约 500 条"说法不实**）与三个硬编码音色表（L59-139）。

## 数据流

task 层传入脚本+语音名+语速 → `tts()` 分派 → 引擎线各自写 `audio.mp3` 并构造 SubMaker：v1/v2 有真实逐词边界，其余四线走 `populate_legacy_submaker_with_full_text` 按标点断句+字符比例分配（最后一句兜底吃满剩余，L458-468）→ `get_audio_duration` 决定视频时长（task.py:113）→ `create_subtitle` 把逐词 cues 聚合回"按脚本断句"的字幕段（中文避免逐词切屏，L1270-1282 注释），匹配失败残留 warning（L1313-1316）。语速在 v1 线转 `+0%` 式带符号百分比（无符号 `0%` 会被 edge-tts 拒收，L366-374 注释记录此坑）；siliconflow 线换算 gain 并 clamp 到 [-10,10]（L720-722）。

## 设计决策

**语音名即协议**：一个字符串同时编码厂商/模型/音色/性别，下拉框值 = 后端路由键，代价是格式错误只能运行时发现（各分支校验后返 None）。**空串不当无配音**（L203-211）：空语音名更可能是配置损坏，只有显式哨兵走静音线——避免把真实错误伪装成正常生成。**失败返 None 不抛异常**：各线 3 次重试后返 None，task 层置 FAILED 并提示"检查语音与脚本语言是否匹配"（task.py:104-112）。**v1 失败清 0 字节文件**（L678-685）：流式超时留下的空 MP3 会误导排查；已写入数据的保留现场。**付费/免费分层**：v1 免费兜底与 v2 Azure 订阅共存。

## 新人提示

接新 TTS 厂商清单：`is_xxx_voice` 前缀判别（仿 L188-200）+ `tts()` 插 elif + 引擎函数末尾走 `populate_legacy_submaker_with_full_text` + 硬编码音色表。edge-tts 卡死先查超时日志与重试计数，再核对 voice 语言与脚本语言（task.py:104-112 的提示是社区最高频答案）。`-V2` 语音需配 `azure.speech_key/speech_region`（L876-880）。字幕段数告警（L1386-1388）先看脚本是否含 Markdown 分隔符——`_format_text`（L1145-1161）就是为防止这类文本让匹配失败、Whisper 补出全 0 时间轴而生。单文件可 `python voice.py` 自测（L1440-1508，内置中英文长文本样例）。

## 本篇锚点清单

voice.py:29, voice.py:32, voice.py:36, voice.py:45-56, voice.py:59-139, voice.py:156-170, voice.py:173-178, voice.py:181-185, voice.py:188-200, voice.py:203-211, voice.py:214-298, voice.py:301-363, voice.py:308, voice.py:320, voice.py:322, voice.py:339, voice.py:351, voice.py:353-354, voice.py:363, voice.py:366-374, voice.py:390-402, voice.py:405-474, voice.py:458-468, voice.py:477-498, voice.py:534-584, voice.py:587-631, voice.py:634-686, voice.py:678-685, voice.py:689-827, voice.py:720-722, voice.py:830-922, voice.py:861-873, voice.py:876-880, voice.py:925-1042, voice.py:1045-1142, voice.py:1093-1117, voice.py:1145-1161, voice.py:1186-1237, voice.py:1270-1282, voice.py:1313-1316, voice.py:1368-1393, voice.py:1385-1389, voice.py:1426-1438, voice.py:1440-1508, task.py:98-103, task.py:104-112, task.py:113

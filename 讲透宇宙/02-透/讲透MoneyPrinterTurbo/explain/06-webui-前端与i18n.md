# 06 · webui/Main.py：Streamlit 单文件前端与七语言 i18n

## 角色定位

`webui/Main.py`（1451 行）是 Streamlit 单文件前端：LLM 配置、文案生成、视频参数、TTS、字幕样式全装进一个脚本，进程内直调后端服务层（Main.py:27）。它不走 HTTP 调 FastAPI，而是与后端同进程共存——这是理解它的第一条钥匙。`webui/i18n/*.json` 七份语言包（en/zh/ru/de/tr/vi/pt）驱动全部界面文案。

## 内部结构

真实 UI 自上而下五段，**没有侧边栏**——`st.set_page_config` 用 `layout="wide"`（Main.py:30-33），参数面板靠 `st.columns(3)` 三列平铺（Main.py:659-662）：① 顶部栏 `columns([3,1])`，标题带版本号 + 语言下拉（Main.py:84-107），选中写回 `session_state["ui_language"]` 与 `config.ui["language"]`（L105-107）；② "基础设置"折叠框（可被 `hide_config` 整体隐藏 L252），内部三列：日志开关、LLM 设置（19 个 provider 下拉 Main.py:284-304）、Pexels/Pixabay 密钥（L646-656）；③ 主区三列面板：左列视频文案（主题、十种脚本语言含 Auto Detect L109-120、高级脚本设置、两个 LLM 生成按钮 L727/L749、脚本与关键词 textarea）；中列视频设置+音频设置两容器（六种素材来源含 douyin/bilibili/xiaohongshu L772-779，拼接/转场/画幅/时长/数量与六种编码器 L862-869；六种 TTS 服务器 L887-894、声音过滤 L932-943、试听 L998-1032、自定义音频与 BGM）；右列字幕设置（字体下拉枚举 resource/fonts 全部 ttf/ttc，L123-130+L1173-1181）加 API Key 管理（L1281-1343）；④ 全宽"生成视频"按钮（L1345）；⑤ 校验、日志面板与播放区。会话状态在头部一次性初始化（L62-78）；翻译函数 `tr(key)` 极简：`locales.get(lang, {}).get("Translation", {}).get(key, key)`（Main.py:217-219）——查不到就原样返回英文 key。

## 外部连接

直连 `app.services` 的 llm/voice/task（Main.py:26-28）、schema 枚举、utils 与 config 单例；文件系统触碰 resource/fonts、resource/songs、webui/i18n 与 storage/local_videos（L55-58）。关键连接是生成动作：`tm.start(task_id=task_id, params=params)` **同步调用、不传 stop_at**（Main.py:1430）——走默认"video"全流程，且不经过 05 篇的 TaskManager 队列与 Redis 状态，WebUI 单用户独占进程。Groq 特殊：`get_groq_model_ids` 用 `@st.cache_data(ttl=300)` 拉远端模型列表（L221-249）。生成完 `open_task_folder` 打开产物目录，先 UUID 规范化加 startswith 双保险（L147-153）。

## 数据流

Streamlit 每次交互整页重跑：组件值写进 `config.app`/`config.ui` 内存字典（如 L323、L1181）；点生成时四连校验（主题与脚本不能同空 L1349、来源合法 L1354、Pexels/Pixabay 密钥必填 L1359-1367）；自定义音频只取扩展名、以固定名 `custom-audio{ext}` 落任务目录防穿越（L1373-1378）；本地素材按 `{file_id}_{文件名}` 落盘 local_videos 并存 `session_state["local_video_materials"]` 供只改文案时复用（L1386-1411）；`logger.add(log_received)` 把 loguru 流劫持进页面日志容器（L1416-1423）→ `tm.start` 同步执行 → `st.video` 播放（L1441-1443）→ `config.save_config()` 持久化（L1451）。语言流：文件名（en.json）→ `load_locales` walk 收集（utils.py:297）→ 语言下拉 → tr() 查 Translation 字典；默认语言取 `config.ui["language"]` 否则系统 locale（L75；utils.py:285-291 把 zh_CN 归一为 zh）。

## 设计决策

1. **进程内直调而非 HTTP 回环**：WebUI 与 API 是两种部署形态，前者牺牲并发换零配置体验，队列/429/Redis 只服务 API 用户。
2. **tr() 缺失回退 key 原文**：翻译跟不上功能时 UI 不崩，葡语用户看到英文原文——代价是"半翻译"不可见，需人工 diff 才能发现。
3. **pt.json 落后 18 个 key（实测 en 149 vs pt 131）**，五类全是近期新功能：高级脚本设置组 7 个（Advanced Script Settings、Custom Script Requirements 及 Placeholder、Script Paragraph Number、Custom System Prompt、Use Custom System Prompt 及 Help）、视频编码器组 3 个（Advanced Video Settings、Video Encoder、Video Encoder Help）、自定义音频组 2 个（Custom Audio File 与提示语）、MiMo TTS 组 4 个（MiMo API Key、MiMo TTS Settings 等）、圆角字幕背景组 2 个（Rounded Subtitle Background 及 Help）——即自定义系统提示词、硬编码选择、音频直传、小米 TTS、圆角字幕五波迭代没同步葡语。
4. **config 双写**：UI 值既进 params（本次任务）也进 config 字典（跨会话），save_config 收口在 L1347 与 L1451。
5. **上传文件名不信任**：素材用 file_id 前缀防重名互踩（L1386），音频直接丢弃原文件名（L1373）。

## 新人提示

两个实测勘误：其一，`load_locales` 注释声称"缓存解析结果"（utils.py:298-299），但函数体没有任何缓存装饰器，且 Main.py 在 L81 与 L214 各调一次——每次 rerun 实际解析两遍七份 JSON，注释与实现不符；其二，L58 的 `config_file` 指向 `webui/.streamlit/webui.toml`，该文件不存在（目录里是 config.toml）且全文无第二处引用，是死变量。改 UI 记住 rerun 语义：跨交互状态只能放 `st.session_state`；密钥输入框即时写 config，会随 save_config 进配置文件。加新文案务必同步七份 i18n，否则非英语用户直接看到英文 key。TTS"无配音"是显式 sentinel `no-voice`（voice.py:32），不是空字符串（Main.py:917-920）。

## 本篇锚点清单

Main.py:27/30-33/55-58/62-78/75/81/84-107/105-107/109-120/123-130/147-153/214/217-219/221-249/252/284-304/323/646-656/659-662/727/749/772-779/862-869/887-894/917-920/932-943/998-1032/1173-1181/1181/1281-1343/1345/1347/1349/1354/1359-1367/1373-1378/1386/1386-1411/1416-1423/1430/1441-1443/1451；i18n 实测：en/zh/ru/de/tr/vi 各 149 键、pt 131 键、差集 18 键分五组；utils.py:285-291/297/298-299；voice.py:32

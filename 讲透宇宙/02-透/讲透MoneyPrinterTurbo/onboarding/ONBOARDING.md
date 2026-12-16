# MoneyPrinterTurbo 新人导航（ONBOARDING）

> 图谱基线：264 节点 / 562 边 / 14 层 / 14 步 tour @ commit `ed1dc67`（feat: add Groq LLM provider）。
> 本文所有行号锚均经源码核实，与知识图谱同 commit。

## 1. 项目是什么

MoneyPrinterTurbo 是一个 **AI 短视频一键生成系统**：输入一句话主题，LLM 写脚本与搜索术语 → 多引擎 TTS 配音 → Pexels/Pixabay 检索下载素材 → faster-whisper 对配音转录生成字幕 → MoviePy 裁切转场合成为成片，最后可导出剪映（JianYing）草稿继续人工精剪，或经 Upload-Post API 一键发 TikTok/Instagram（`app/services/upload_post.py`）。整个系统由两个门面共享同一套 services：FastAPI REST API（`main.py:10` uvicorn 拉起 `app.asgi:app`，端口来自 config）与 Streamlit WebUI（`webui/Main.py`，1451 行单文件）。42 个 Python 文件的小仓，却覆盖了 LLM/语音/视觉/视频四类 AI 能力的工程化拼装——它真正的价值不在单点算法，而在**把五个异构服务编排成一条可排队、可观测、可断点停止的流水线**。

## 2. 技术栈与代码形态

- **后端**：FastAPI + Pydantic（`app/models/schema.py:58` 的 `VideoParams` 是全系统数据契约，30+ 字段覆盖文案/声音/素材/字幕/画幅），loguru 日志，uvicorn 服务。
- **AI 能力**：LLM 文案（多 provider 统一调度）、edge-tts/Azure/SiliconFlow 等多引擎 TTS、faster-whisper 转录、MoviePy/FFmpeg 剪辑合成。
- **并发**：进程内 `threading.Lock` 限流 + 可选 Redis 跨进程队列（`app/controllers/manager/` 三实现）。
- **前端**：Streamlit 单文件 + 七语言 i18n（`webui/i18n/`）。
- **形态**：`pyproject.toml`（uv 工作流，18 个钉版本依赖）与 `requirements.txt` 逐条同版本镜像，供 Dockerfile 与老式 pip 双路径消费。

## 3. 目录结构总览（对应图谱 14 层）

```
MoneyPrinterTurbo/
├── main.py                    # API 入口：uvicorn → app.asgi:app
├── app/
│   ├── asgi.py / router.py    # FastAPI 装配与路由聚合
│   ├── config/                # load_config 配置中心 + loguru 初始化
│   ├── models/                # VideoParams/schema、常量、业务异常
│   ├── controllers/
│   │   ├── v1/                # REST 端点（video 12 个 + llm 3 个）
│   │   └── manager/           # 任务队列三实现（抽象/memory/redis）
│   ├── services/              # llm/voice/material/subtitle/video/task 六大服务
│   │   └── utils/video_effects.py  # MoviePy 转场工厂
│   └── utils/                 # file_security 防穿越 + 通用工具
├── webui/                     # Streamlit 前端 + i18n 七语言
├── resource/                  # 字体（字幕渲染）+ 公共静态页
├── test/services/             # unittest 九文件
├── Dockerfile / docker-compose*.yml  # CPU/GPU 双镜像双服务编排
└── config.example.toml        # 344 行配置模板（首次运行自动拷贝为 config.toml）
```

## 4. 核心链路：六阶段流水线

一切围绕 `app/services/task.py:250` 的 `start(task_id, params, stop_at)` 展开，阶段函数依次为：

1. **script**（`task.py:16`）→ 调 `llm.generate_script` 产视频脚本；
2. **terms**（`task.py:38`）→ LLM 产素材搜索术语；
3. **audio**（`task.py:75`）→ `voice.tts` 合成配音；
4. **subtitle**（`task.py:128`）→ `subtitle.create` 用 faster-whisper 转录配音生成 SRT（模型懒加载，`subtitle.py:27-37` 优先找本地 `models/whisper-{size}` 目录）；
5. **materials**（`task.py:166`）→ `material.search_videos_pexels/pixabay` 按画幅时长过滤检索并下载（多 API key 用 `threading.Lock` 轮换，`material.py:17`）；
6. **video**（`task.py:199`）→ `video.combine_videos`（`video.py:500`）裁切/转场/循环素材并与字幕音频合成。

`stop_at` 参数允许只跑到中间任何一档——控制器暴露了 video/subtitle/audio 三档（`app/controllers/v1/video.py:115/122/129` 三个 POST 端点），任务内部实际支持五档（`task.py:262-329` 的 script/terms/audio/subtitle/materials 分支）。每阶段产物落 `storage/tasks/{task_id}/`，状态经 `app/services/state.py` 的 MemoryState/RedisState 回写。

任务排队（仅 API 面）：`app/controllers/manager/base_manager.py:12-16` 以 `threading.Lock` + `max_concurrent_tasks` 控并发，并发满则排队、队列达上限直接拒绝；`memory_manager.py` 用标准库 `queue.Queue` 落地单进程版；`redis_manager.py:41/44` 把任务 JSON `rpush`/`lpop` 到 Redis `task_queue` 列表，支持多 worker 横向扩展。**WebUI 不走这套队列**（见第 5 节）。

## 5. 双入口架构

- **API 面**：`app/asgi.py` 的 `get_application` 装配异常处理器与 CORS；`app/router.py:16-17` 只 include v1 的 `video.router` 与 `llm.router`。注意 `app/controllers/ping.py:6-12` 定义了 `GET /ping` 健康检查，但 router 从未 include 它——**这是一个死路由**，健康检查实际不可用。
- **静态面**：`asgi.py:68` 把任务产物目录以 `StaticFiles(html=True, follow_symlink=True)` 挂到 `/tasks`，`asgi.py:72` 把 `resource/public` 挂到 `/`——与 REST API 构成**两套并行访问面**，安全评估时两条面都要看。
- **WebUI 面**：Streamlit 与 API 不走 HTTP，而是**直接 import 同一套 services**——更关键的是 `webui/Main.py:1429` 同步直调 `tm.start(task_id, params)`，**完全绕过任务队列与状态机**（manager 三实现只服务 API 面），界面也无 st.sidebar（layout=wide 顶部栏 + 基础设置折叠框三列 + 主区 `st.columns(3)` 参数面板）。

## 6. 配置体系与部署

`app/config/config.py:127` 的 `load_config`：首次运行若 `config.toml` 不存在，会把 `config.example.toml` 整份拷贝过来（`config.py:135`），之后读取时缺 key 拿 example 默认值——配置自举对小白友好，但也意味着**实际生效配置以拷贝时刻的 example 快照为准**。`config.example.toml` 六节（app/whisper/proxy/ui/azure 等）列出全部可调项：素材平台 key 池、LLM provider 与 key、Redis、监听地址。

部署三种形态（图谱 L02 层）：CPU Dockerfile（slim+ffmpeg/imagemagick）、GPU `Dockerfile.gpu`（CUDA 12.1.1，加速 faster-whisper 转录）、Google Colab 笔记本+pyngrok 隧道（`docs/MoneyPrinterTurbo.ipynb`，免本地 GPU 体验路径）。`docker-compose.yml:11/21` 双服务端口都绑定 `127.0.0.1`（8501/8080），容器层默认不裸奔公网。

## 7. 安全面与工程护栏（新人必读）

- **CORS 全开**：`asgi.py:56-57` 环境变量 `CORS_ALLOWED_ORIGINS` 未设时 origins 默认 `["*"]`，且 `asgi.py:58-64` `allow_credentials=True`、methods/headers 全 `*`。
- **认证默认关闭**：`app/controllers/base.py:16-23` 的 `get_api_key` 校验 `x-api-key` 头与 `config.app.api_key`，但该依赖是可选拼装（`v1/base.py` 路由工厂按配置注入），默认配置下 API 无认证。公网部署必须先配 `api_key` + 收紧 CORS，或依赖 compose 的 127.0.0.1 绑定。
- **路径穿越防护**：下载/流播端点 `v1/video.py:337`（`/stream/{file_path:path}`）与 `:380`（`/download/...`）都经 `app/utils/file_security.py:4` 的 `resolve_path_within_directory`，用 `realpath`（L17/L22）+ `commonpath`（L24）确保解析后仍在 tasks 目录内——`test_video.py` 的 TestSecurityControls 对此有回归。
- **i18n 债务活样本**：`webui/i18n/` 七语言中 en/zh/ru/de/tr/vi 均 149 key，**pt.json 只有 131 key 落后 18 个**（MiMo TTS/自定义音频/高级设置等新功能未跟）；`test_webui_i18n.py` 用 AST 抽取 `Main.py` 全部 `tr()` key 以 en 为基准断言，防止继续漂移。

## 8. 新人上手路线与勘误清单

**上手路线**（沿图谱 tour 顺序）：
1. 读 README 与 `config.example.toml`，跑通 `webui.sh`（或 bat）本地 WebUI，生成第一条视频；
2. 按 `task.py:start` 顺读六阶段服务（第 4 节链路），这是理解全仓的主干道；
3. 读 `v1/video.py` 12 个端点与 manager 三实现，理解排队与状态模型；
4. 最后看 `webui/Main.py` 与 i18n 体系，以及 test/ 的安全回归。

**勘误清单**（外层资料常见错误口径，源码实证）：
- ~~"LLM 七类 provider"~~：`llm.py:119-552` 的 `_generate_response`（434 行）实际有 **18 个 elif 分支**（moonshot L156 是第一个 elif，另有 aihubmix/azure/cloudflare/deepseek/ernie/gemini/grok/groq/litellm/mimo/minimax/modelscope/ollama/oneapi/openai/pollinations/qwen）外加首分支 `g4f`（L123 显式 raise 禁用），provider 入口 19；
- **段落切分死代码（重磅）**：`llm.py:62` 的 `content.replace("\n", "")` 删光所有换行，导致 `generate_script` 的 `response.split("\n\n")`（`llm.py:663`）永远得到单段——段落数选择逻辑形同虚设；
- ~~"azure_voices.json 约 500 条"~~：json.load 实测 **331 条**；
- ~~"WebUI 走任务队列/左侧边栏"~~：`Main.py:1429` 同步直调 `tm.start` 绕过整个 manager 队列与状态机；Main.py 无 `st.sidebar`（`grep -c` = 0）。另注意字体双默认：`schema.py:100` STHeitiMedium.ttc vs `Main.py:1174` MicrosoftYaHeiBold.ttc；pt 缺的 18 key 全为近期新功能（高级脚本 7/视频编码器 3/自定义音频 2/MiMo TTS 4/圆角字幕背景 2）；
- ~~"video 控制器 16 端点"~~：实际 **12 个** `@router` 端点；
- ~~"/ping 健康检查"~~：死路由，未挂载；
- 最新 commit `ed1dc67` 即"add Groq LLM provider"，与 18 个 elif 分支中的 `groq` 吻合——provider 清单仍在快速膨胀，引用时以源码为准。

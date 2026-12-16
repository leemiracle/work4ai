# 讲透 MoneyPrinterTurbo

> harry0703/MoneyPrinterTurbo —— AI 短视频一键生成系统（FastAPI 后端 + Streamlit WebUI）：
> LLM 文案 + 多引擎 TTS 配音 + Pexels/Pixabay 素材 + faster-whisper 字幕 + MoviePy 合成 + 剪映草稿导出。

## 全链状态

| 阶段 | 状态 | 产出 |
|---|---|---|
| 批分析（10 批） | ✅ | 264 节点 / 563 边 |
| merge | ✅ | 264n/562e（3 条前缀错位悬空边手工回补：requirements.txt 实为 document: 前缀、Dockerfile.gpu 实为 service: 前缀） |
| layers / tour | ✅ | 14 层（87 file 节点全集断言通过）/ 14 步导览 |
| finalize | ✅ | knowledge-graph.json 264n/562e，validator 0 issues 0 warnings，fingerprints 84 文件 @ ed1dc678 |
| ONBOARDING | ✅ | onboarding/ONBOARDING.md（5077 字符不计空格，29 锚全源码核实） |
| explain | ✅ | explain/ 6 篇 3201-4504 字符/篇（不计空格），175+ 锚全量界内验证 0 坏 + 5 内容级抽验全命中 |

图谱本体：仓内 `/usr-data/data2/repos/ai-trending/MoneyPrinterTurbo/.understand-anything/knowledge-graph.json`。

## explain 索引（六节结构，每篇锚均源码核实）

| 篇 | 主题 |
|---|---|
| 01 | asgi.py+router.py：FastAPI 装配与两套访问面（含死路由 /ping 勘误） |
| 02 | llm.py：文案引擎 _generate_response 434 行 19+ provider 入口 |
| 03 | voice.py（1508 行）：多引擎 TTS 按语音名路由分发 |
| 04 | video.py（1087 行）+ video_effects.py：MoviePy 合成引擎与转场工厂 |
| 05 | task.py 六阶段流水线 + manager 队列三实现 + file_security 防穿越 |
| 06 | webui/Main.py（1451 行）+ i18n 七语言（pt 落后 18 key 债务） |

## 关键勘误（外层资料 vs 源码实证）

1. **LLM provider 不是"七类"**：`app/services/llm.py:119-552` 的 `_generate_response`（434 行）有 **18 个 elif 分支**（moonshot L156 是第一个 elif，另有 aihubmix/azure/cloudflare/deepseek/ernie/gemini/grok/groq/litellm/mimo/minimax/modelscope/ollama/oneapi/openai/pollinations/qwen）+ 首分支 g4f（L123 显式 raise 禁用）= 19 入口。
1a. **（重磅）段落切分死代码**：`llm.py:62` 的 `content.replace("\n", "")` 把换行全删，导致 `generate_script` 内 `response.split("\n\n")`（llm.py:663）永远得到单段——段落数选择逻辑形同虚设，只能靠提示词约束模型输出。
2. **v1/video.py 是 12 个端点**（非 16）：POST /videos:115、/subtitle:122、/audio:129 + GET /tasks:166 等 + /stream:337 + /download:380。
3. **/ping 是死路由**：`app/controllers/ping.py:6-12` 定义了但 `app/router.py:16-17` 从未 include。
4. **pt.json 131 key 落后 18**：en/zh/ru/de/tr/vi 均 149，i18n 债务活样本。
5. **配置自举**：`app/config/config.py:135` 首次运行把 config.example.toml 拷贝为 config.toml——实际生效配置以拷贝时刻快照为准。
6. **安全面双通道**：`asgi.py:68` 任务产物 StaticFiles(follow_symlink=True) 挂 /tasks + `asgi.py:72` 根静态页，与 REST API 构成两套访问面；CORS 默认 `["*"]`（asgi.py:56-57）且认证默认关闭（base.py:16-23 的 x-api-key 为可选依赖）。
7. **azure_voices.json 实测 331 条**（批产物摘要"约 500 条"不实，json.load 计数验证）；图谱 L07 层与节点摘要已同步修正。
8. **WebUI 不走任务队列**（重磅）：`webui/Main.py:1429` 同步直调 `tm.start(task_id, params)`——API 面的 base_manager/redis 队列与状态机只服务 REST 端点，Streamlit 是另一条裸调路径；且 Main.py **无 st.sidebar**（layout=wide 顶部栏+基础设置折叠框三列+主区 st.columns(3) 参数面板），"左侧边栏"是外层资料的想当然。图谱 L11/T13/节点摘要已同步修正。
9. **字体双默认口径**：`schema.py:100/124` 默认 `STHeitiMedium.ttc`，WebUI `Main.py:1174` 默认 `MicrosoftYaHeiBold.ttc`——API 与 WebUI 起点不同。图谱 L09 已同步修正。
10. 小勘误三则：`load_locales` 注释声称缓存但函数体无缓存装饰器且 L81/L214 双调；`Main.py:58` config_file 指向不存在的 webui.toml（死变量）；redis_url 密码 None 时拼出 `redis://:None@...` 字面量。
11. **pt 缺的 18 key 全列出**：五组全为近期新功能——高级脚本设置 7、视频编码器 3、自定义音频 2、MiMo TTS 4、圆角字幕背景 2；tr() 回退（Main.py:219）使葡语用户看到英文原文。

## 流水线一图

```
主题 ─▶ llm.generate_script ─▶ generate_terms ─▶ voice.tts ─▶ subtitle.create ─▶ material 检索下载 ─▶ video.combine_videos ─▶ 成片/剪映草稿
              │                    │                │               │                    │                      │
           LLM 19+ provider      Pexels/       edge-tts/Azure/  faster-whisper      API key 轮换锁         MoviePy+FFmpeg
                                 Pixabay 术语   SF/Gemini/MiMo   (本地模型优先)       (material.py:17)      +video_effects 转场
任务排队（仅 API 面）：base_manager(threading.Lock 限流) → memory(queue.Queue) / redis(rpush/lpop task_queue)
状态回写（仅 API 面）：state.py MemoryState/RedisState；产物落 storage/tasks/{task_id}/
WebUI 面：Main.py:1429 同步直调 tm.start，不经队列/状态机
```

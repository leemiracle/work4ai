# Open-LLM-VTuber 上手指南（ONBOARDING）

> 基于 understand 知识图谱（445n/851e/16 层/16 步 tour，fingerprints 224 文件 @992309c0）与源码行级核实撰写，锚均经验证。

## 1. 这个项目是什么

Open-LLM-VTuber 是**可本地部署、可自定义的开源虚拟主播/数字人后端**：Live2D 形象 + ASR 语音输入 + LLM Agent 对话 + TTS 语音合成 + 表情驱动，WebSocket 连前端（`frontend/` git 子模块）。核心理念是**提供方完全可插拔**——ASR 七家、TTS 十九家、LLM 四家（OpenAI 兼容/Claude/Ollama/llama.cpp）、记忆方案四型，全部 YAML 配置切换零代码。定位"数字陪伴/虚拟主播的本地私有化底座"（Docker/一键脚本/四语 README 全齐）。

一句话记住架构：**前端 WebSocket 消息按类型路由 → 会话编排器装配 agent → agent 流式吐句 → 切分+TTS+表情提取 → 音频/文本/控制三路推回前端。**

## 2. 十分钟跑起来

```bash
git clone --recursive https://github.com/Open-LLM-VTuber/Open-LLM-VTuber  # recursive 拉前端子模块
cd Open-LLM-VTuber
uv sync            # 或 pip install -r requirements.txt
uv run run_server.py   # 默认 127.0.0.1:12393
```

- 启动链（`run_server.py`）：`UpgradeManager` 配置版本同步（:19/:132）→ `validate_config(read_yaml("conf.yaml"))`（:139）→ `WebSocketServer(config)` + `asyncio.run(server.initialize())`（:146-151）→ uvicorn（:159-164）。
- `conf.yaml` 缺失时由 `config_templates/conf.default.yaml`（或中文版）自动生成——首跑=模板拷贝+升级系统接管。
- 前端子模块缺失自动 `git submodule update --init`（run_server.py:50-107）；调试页 `web_tool/index.html` 免子模块测全链路。

## 3. 总体架构（16 层图谱）

图谱 16 层从外到内：

| 层 | 内容 | 规模 |
|---|---|---|
| L01 | 工程根配置（pyproject/dockerfile/mcp_servers.json/model_dict.json） | 17 |
| L02 | 服务器入口与 Web 层（run_server/server/routes/websocket_handler/proxy） | 14 |
| L03 | Agent 核心契约（AgentInterface/AgentFactory/IO 类型/transformers） | 6 |
| L04 | Agent 实现（basic_memory/letta/hume_ai/mem0 空文件） | 6 |
| L05 | 无状态 LLM 族（openai_compatible/claude/ollama/llama_cpp+模板） | 7 |
| L06 | ASR 七提供方 | 11 |
| L07 | TTS 十九提供方+工厂+接口 | 22 |
| L08 | 音频管线工具/VAD/翻译 | 14 |
| L09 | 配置管理（九域 dataclass） | 13 |
| L10 | 会话编排/Live2D 驱动/直播接入 | 12 |
| L11 | MCP 工具子系统（mcpp 八模块） | 8 |
| L12 | 提示词库（九功能模板） | 12 |
| L13 | 配置模板/角色卡/示例配置 | 13 |
| L14 | 版本升级系统 | 14 |
| L15 | CI/CD（八 workflow） | 14 |
| L16 | 文档+Live2D 模型资产（mao_pro/shizuku） | 49 |

工厂模式是全仓第一设计模式：Agent/LLM/ASR/TTS/VAD/Translate 六工厂全部"字符串配置名→惰性 import→实例化"。注意 `service_context.py:21-25` 只 import 五个——Live2D 不走工厂（:317 直接构造），"五工厂装配六引擎字段"。

## 4. 核心运行链：一条语音消息的生命周期

1. **连接**：`WebSocketHandler`（`websocket_handler.py:61`）为每个 client 建 `ServiceContext`（`service_context.py:41-73`）——每客户端一套引擎容器（六引擎+MCP 五件套）。
2. **消息路由**：19 个消息处理器映射（`websocket_handler.py:76-98`），`MessageType` 枚举六类（:32-45）。
3. **触发对话**：`handle_conversation_trigger()`（`conversation_handler.py:19`）三触发——`text-input`/`mic-audio-end`/`ai-speak-signal` 主动发言（:35-55）。群聊 task 键=group_id、单聊=client_uid（:74-109）。
4. **Agent 流式生成**：`AgentInterface.chat()`（`agent_interface.py:13`）返回 `AsyncIterator[BaseOutput]`；`BasicMemoryAgent`（`basic_memory_agent.py:33`）用 transformers 四件套（:18-23）把 LLM 流切成 `SentenceOutput`（display/speak 分离）。
5. **语音合成**：`tts_manager` 逐句调 TTS，首句即推。打断走 `handle_interrupt`（`agent_interface.py:32`）把已听部分写回记忆。
6. **表情驱动**：`Live2dModel`（`live2d_model.py:10`）从 `model_dict.json` 读 emotionMap，`emo_str` 生成 `[fear], [joy]...` 标记清单（:48-51）注入系统提示词，`actions_extractor` 回收标记为前端指令。

## 5. 提供方矩阵与 MCP 工具

- **LLM**：`openai_compatible_llm.py` 通吃 OpenAI 格式端点（含本地 vLLM/Ollama HTTP）；`claude_llm.py` 原生 Anthropic 协议；`stateless_llm_with_template.py` 组合 persona+表情+风格模板。
- **Agent 四型**（`agent_factory.py:39-129`）：`basic_memory_agent`（进程内记忆+MCP，默认主力）、`mem0_agent`（**勘误 §8**）、`hume_ai_agent`（语音情感 API）、`letta_agent`（长期记忆服务）。
- **MCP**：`mcp_servers.json` 注册 → `ServerRegistry` 发现工具 → `ToolManager` 双格式化（`basic_memory_agent.py:73-79`）→ `StreamJSONDetector`（`mcpp/json_detector.py`）从流式输出**增量提取** JSON 工具调用 → `ToolExecutor` 执行回填。
- **TTS 十九家**（`tts_factory.py`）：本地 pyttsx3/edge_tts 到云端 azure/elevenlabs/cartesia/minimax 到克隆站 gpt_sovits/cosyvoice2 全谱。

## 6. 配置系统与版本升级

- `config_manager/` 九域 dataclass，`validate_config`（pydantic）装订 YAML。
- 双层配置：`system_config`（全局）+ `character_config`（每角色卡一份，`characters/zh_米粒.yaml` 为中文示例）。**切角色卡=换人格换声音换模型**，前端可热切换（`switch-config`）。
- 升级系统（L14）隐藏亮点：`config_sync.py` **保注释深度合并**——新配置键自动补入用户 `conf.yaml`，用户注释与改值原样保留（ruamel.yaml 注释感知）。

## 7. 二开指南

- **加一个 TTS 引擎**：`tts/` 下建 `my_tts.py` 继承 `TTSInterface`（tts_interface.py:8）——契约是同步 `generate_audio(text, file_name_no_ext) -> str` 返回音频文件路径（:27-40），异步版默认 `asyncio.to_thread` 包装（:25），`generate_cache_file_name`（:61）统一落 `cache/`。在 `tts_factory.py` 加 elif 分支+conf 填引擎名即可。
- **加一个 LLM**：有 OpenAI 兼容端点就零代码——`openai_compatible_llm.py` 改 base_url 即全部工作。
- **加一个 Agent 类型**：继承 `AgentInterface` 三方法（`agent_interface.py:13/32/46`），在 `agent_factory.py` 加分支；`set_memory_from_history` 是会话恢复钩子必实现。
- **换 Live2D 模型**：模型放 `live2d-models/<name>/`，根 `model_dict.json` 注册 emotionMap，角色卡 `live2d_model` 填名字。

## 8. 已知坑与勘误（源码实证）

1. **mem0_llm.py 是 0 行空文件**：`agent_factory.py:89` `from .agents.mem0_llm import LLM as Mem0LLM` 分支在但实现未随仓分发——选 `mem0_agent` 必 ImportError，属"路线图代码先行"。
2. **根目录 `dockerfile` 是无扩展名文件**（内容即 Dockerfile，`FROM python:3.10-slim`），CI docker-blacksmith 以它为构建入口；图谱三条 CI 依赖边曾因节点前缀错位被 merge 丢弃，已修回。
3. **打断语义两档**：`interrupt_method` 分 `system`（打断进 system 消息）与 `user`（伪装用户消息，默认）（`agent_factory.py:49-51`）。
4. **主动发言"不入历史"只对一半**：`skip_memory/skip_history` 双标记（`conversation_handler.py:51-55`）只拦用户侧输入入库（single_conversation.py:71-72）；**AI 回复入库无 skip 检查**（:151-160），自言自语仍写本地历史。
5. **sentence_divider 多语种硬编码**：逗号表 17 种、结束标点 8 种全在文件头常量（`sentence_divider.py:10-30`），加小语种改源码。
6. **Live2dModel 编码兜底链**：utf-8→gbk→chardet（`live2d_model.py:55-80`）——中文模型 JSON 常 GBK 的踩坑产物。
7. **tts_factory 228 行 if-elif**（19 分支无注册表），scanner 对惰性 import 全盲，19 条 factory→提供方边为工人手补。

延伸：图谱在仓内 `.understand-anything/knowledge-graph.json`；`../explain/` 六篇精讲覆盖 Agent 工厂/服务上下文/消息生命周期/TTS 工厂/Live2D 表情管线/MCP 工具调用。

# 讲透 Open-LLM-VTuber

> Open-LLM-VTuber/Open-LLM-VTuber —— 开源虚拟主播/数字人后端：ASR+LLM Agent+TTS+Live2D 全链，提供方全插拔（ASR 7 家/TTS 19 家/LLM 4 家/记忆 4 型），YAML 零代码切引擎。本目录为 understand 全链知识库归档。

## 状态

| 产物 | 状态 | 说明 |
|---|---|---|
| understand 图谱 | ✅ | 仓内 `.understand-anything/knowledge-graph.json`：445n/851e/16 层/16 步 tour，validator 0 issues 0 warnings，fingerprints 224 文件 @992309c0 |
| ONBOARDING | ✅ | `onboarding/ONBOARDING.md`（4999 字符 8 节，20+ 行号锚源码核实） |
| explain | ✅ | `explain/` 6 篇（3317-3499 字符不计空格，六节结构全达标） |

## 图谱速览

- 20 批产物（batch-3/5/6 双分片）merge → 445n/851e
- merge 期 3 条悬空边为前缀错位（`file:dockerfile`→实际 `service:dockerfile`、`file:requirements.txt`→实际 `document:requirements.txt`），改写目标 id 后 851e 全量恢复
- 16 层：根配置 17 / 服务器入口 14 / Agent 契约 6 / Agent 实现 6 / 无状态 LLM 7 / ASR 11 / TTS 22 / 音频工具+VAD+翻译 14 / 配置管理 13 / 会话+Live2D+直播 12 / MCP 8 / 提示词 12 / 配置模板+角色卡 13 / 升级系统 14 / CI 14 / 文档+Live2D 资产 49

## explain 索引

1. `explain/01-agent工厂与契约.md` —— AgentFactory 四分支与 AgentInterface 三方法契约；mem0_llm.py 0 行空文件陷阱
2. `explain/02-服务上下文装配.md` —— ServiceContext：每客户端引擎容器，六工厂+MCP 五件套装配
3. `explain/03-消息路由与会话编排.md` —— WebSocket 19 处理器映射、三触发、群聊/单聊分支、打断语义
4. `explain/04-tts工厂十九引擎.md` —— 228 行 if-elif 巨型工厂与 TTSInterface 文件路径契约
5. `explain/05-live2d表情管线.md` —— model_dict.json emotionMap → emo_str 注入提示词 → actions_extractor 回收
6. `explain/06-mcp流式工具调用.md` —— StreamJSONDetector 流式 JSON 检测与工具执行回填

## 工人实证精选（源码级勘误）

1. **mem0_llm.py 是 0 行空文件**：agent_factory.py:89 有 import 分支，选 mem0_agent 必 ImportError，实现未随仓分发
2. **根目录 `dockerfile` 是无扩展名文件**（FROM python:3.10-slim），CI 三条依赖边曾因节点前缀错位被丢，已修回
3. **tts_factory 19 分支惰性 import 全是 scanner 盲区**：19 条 factory→提供方边为工人手补
4. **edge_tts 自环假边**已在批产物期剔除
5. **TTSInterface 契约是文件路径非流式**：generate_audio 返回 str 路径，async_generate_audio 默认 asyncio.to_thread 包装（tts_interface.py:25）
6. 8 个 `.understand-anything/config.json` 为工具痕迹幽灵节点，已甄别标注非功能代码
7. **`prompts/persona/` 目录不存在**：prompt_loader.py:57 `load_persona` 全仓零调用方+目标目录缺失=死代码；persona 提示词实际走角色卡 YAML 的 persona_prompt 字段
8. **prompt_loader 与 live2d_model 各有一份同源编码兜底函数**（utf-8→gbk→chardet 链），复制粘贴非共享 util——中文 GBK 素材的踩坑产物
9. **"六工厂"是笔误**：service_context.py:21-25 实为五工厂（ASR/TTS/VAD/Agent/Translate）装配六引擎字段，Live2d 不走工厂（:317 直接构造）
10. **skip_history 只对输入侧成立**：AI 回复入库处无 skip 检查（single_conversation.py:151-160），主动发言的回复仍入本地历史
11. **打断标记大小写不一致**：系统提示词教 `[interrupted by user]`（basic_memory_agent.py:124 小写）vs 记忆注入 `[Interrupted by user]`（:220 大写）
12. **MessageType 枚举全仓零引用**（websocket_handler.py:32-45 纯文档性，真实路由是 :76-98 扁平 dict，含 heartbeat 等 5 个未列入枚举的隐藏消息）
13. **群状态键暗礁**：group_conversation.py:61 按发起者拼 key vs chat_group.py:21 按群主，非群主发起时 get_state 落空；`init_group_conversation_state`（:156-165）零调用死代码
14. **agent_factory.py:48-56 pop 先于判空**：provider 缺失时 AttributeError 抢在 ValueError 之前
15. **json_detector 遗留残迹**：service_context.py:106 给未声明字段 self.json_detector 赋 None；:179 打印 "StreamJSONDetector initialized" 日志却无对应赋值

## 归档信息

- 归档时间：2026-11-17
- 流水线：merge → phase4 → 手写 layers(16)/tour(16) → finalize(0 issues) → ONBOARDING → explain×6
- 上游：/usr-data/data2/repos/ai-trending/Open-LLM-VTuber（ai-trending A 层仓群）

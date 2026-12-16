# 01 · LM 模型层：lm.py 如何把所有厂商拉平成 dspy 口径

## 角色定位
`knowledge_storm/lm.py`（1200+ 行）是全库的地基适配层：把 OpenAI/Anthropic/Google/DeepSeek/Groq/Azure、自托管 vLLM/TGI/Together/Ollama，全部包装成 dspy 框架可调用的 LM 对象。CONTRIBUTING.md 钉死的扩展契约——"新 LM 只需往 lm.py 加一个类"——就落在这。上层两条管线（storm_wiki 五阶段、collaborative_storm 圆桌）对模型品牌完全无感，换模型=换装配不改管线。

## 内部结构
自研基类 `lm.py:57` `class LM` 统一基本行为（历史/温度/重试），往下分三族包装：
- **聚合网关族**：`lm.py:192` `LitellmModel` 走 LiteLLM 统一出口，`lm.py:116` `cached_litellm_completion` 挂 SQLite 磁盘缓存（同参数复跑零成本，实验复现友好）；
- **dspy 原生子类族**：`lm.py:276` `OpenAIModel(dspy.OpenAI)`、`lm.py:366` `DeepSeekModel(dspy.OpenAI)`（兼容层复用，仅重映射 base_url 与 key）、`lm.py:461` `AzureOpenAIModel(dspy.LM)`、`lm.py:595` `GroqModel`、`lm.py:935` `OllamaClient(dspy.OllamaLocal)`、`lm.py:948` `TGIClient`/`lm.py:1010` `TogetherClient`（HF 系）；
- **手写 API 族**：`lm.py:709` `ClaudeModel` 与 `lm.py:1159` `GoogleModel` 直接继承 dspy 底层 `dspy.dsp.modules.lm.LM`，各自实现消息格式与流式解析（Claude 的 content blocks、Gemini 的 candidates 结构都需手工翻译）；`lm.py:845` `VLLMClient` 对接自托管 vLLM 的 OpenAI 兼容端点。

同文件还有四个模块级辅助函数族：`lm.py:126/:132` 的 text_completion 变体（适配旧式补全接口）、`lm.py:158/:162` `_green/_red` 终端染色、`lm.py:166` `_inspect_history` 调试打印——它们与类定义混居一文件，是这个 1200 行大文件的"工具抽屉"。

## 外部连接
上游消费者是两份 LMConfigs（`storm_wiki/engine.py:21` 与 `collaborative_storm/engine.py:24`），它们把不同档位模型填进不同阶段槽位；`logging_wrapper.py:55` `LoggingWrapper` 从旁包装每次调用记录 EventLog；`__init__.py` 星号重导出全部类名供 examples 一行 import。requirements 锁 `dspy_ai==2.4.9`，因为 dspy.OpenAI/dspy.LM 内部接口跨版本变动剧烈。

## 数据流
调用链：管线模块（dspy.Module.forward）→ dspy.Predict 编排 Signature → LM.__call__(prompt) → 各包装类把 prompt 翻译成厂商 API 格式 → 响应文本回填 OutputField。LiteLLM 路径上先查缓存键（模型+参数+prompt 哈希），命中直接回放。`lm.py:166` `_inspect_history` 供交互排查打印最近调用。

## 设计决策
三个值得抄的决策：①**槽位分工而非单模型**——五阶段 LMConfigs 允许重活给强模型、杂活给便宜模型（示例里 gpt-4o+4o-mini 组合即此）；②**缓存默认开**（cached_litellm_completion），论文实验的复现成本被压到一次；③**Claude/Google 手写而非等 dspy 适配**，避免上游依赖拖节奏，代价是这两个类要自己维护消息格式。风险点：dspy 版本锁死后升级需全量回归 Signature 行为。

## 新人提示
加新模型先看 `DeepSeekModel`（最薄，366 行起仅几十行：base_url+key 映射到 dspy.OpenAI）；调试用 `LoggingWrapper` 看真实 token 计数；注意 Ollama/VLLM 类名带 Client 后缀、其余带 Model 后缀——命名不统一是历史包袱。所有类最终都要能被 `dspy.settings.configure(lm=...)` 接受，这是"拉平"的验收标准。examples 里 10 个接入脚本就是 10 份活文档：API 族对照 `run_storm_wiki_gpt.py`，自托管族对照 `run_storm_wiki_mistral.py`（vLLM）与 `run_storm_wiki_ollama.py`，离线组合对照 `run_storm_wiki_ollama_with_searxng.py`。

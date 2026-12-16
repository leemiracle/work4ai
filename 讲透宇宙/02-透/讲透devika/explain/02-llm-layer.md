# 02 · src/llm/llm.py — 七家厂商一个出口

## 角色定位
全后端唯一的模型调用层。12 个 agent 谁都不直接碰 SDK，统一 `from src.llm import LLM`（llm/__init__.py 桶文件单行重导出）。把"选哪家厂商、怎么计费、怎么超时"从 agent 逻辑里彻底剥离出去——加一家厂商只需一个 client 文件加一行枚举，agent 侧零改动。

## 内部结构
`LLM.__init__(model_id)` 记住模型串；`inference(self, prompt, project_name)`（llm.py:92）是唯一入口：先 `update_global_token_usage`（llm.py:85）用 tiktoken 计数写 AgentState 用量表并广播 tokens，再 `model_enum` 把模型串映射到七家枚举（OLLAMA/CLAUDE/OPENAI/GOOGLE/MISTRAL/GROQ/LM_STUDIO），查字典拿到 client 实例后进 ThreadPoolExecutor。`ollama_client` 特殊：构造时探测本地服务拉模型清单，枚举表是动态填充的。其余六家静态：openai_client 支持自定义 base_url（可指向任意 OpenAI 兼容网关）、lm_studio_client 复用 OpenAI SDK 指向本地端点、claude/gemini/mistral/groq 各包装官方 SDK。

## 外部连接
被 12 个 agent 子包 + browser/interaction.py 消费；向下对接七个 client 模块；横向依赖 tiktoken（计量）、AgentState（用量持久化）、emit_agent（进度广播）、Config（密钥）。所有 client 的 inference 都是"单轮 chat"——没有多轮会话对象，对话上下文由 agent 层自己拼 prompt 维持——这份"无状态推理"纪律让每次调用都可独立重试与审计。

## 数据流
一次调用的时间线：agent 渲染好 prompt → inference 进门先计 token（prompt 全文编码，长代码 markdown 一次就计入数万）→ llm.py:118 的 ThreadPoolExecutor submit 厂商调用 → 主线程 while 轮询（llm.py:122-129）：每圈 emit_agent elapsed_time；`int(elapsed_time) == 5` 时发一条 "Inference is taking longer than expected" warning（llm.py:126）；超过 timeout_inference 抛 TimeoutError；`future.done()` 才 break 收结果 → 返回文本给 agent 解析。前端 inference 计时条与 tokens 计数条的数据全部源于这两路广播。异常路径：厂商抛错被 except 捕获打印后 return None——agent 侧拿到 None 继续跑，错误在下游 JSON 解析处才显形，这是排查"agent 输出为空"时要先查的第一现场。

## 设计决策
(1) 用线程池 + 主线程轮询模拟"流式进度"——2024 年初多数厂商 SDK 无流式或流式封装不一，这是让用户在 30 秒推理里不觉得死了的通用解，代价是每秒级的广播噪声；(2) token 计量放在 LLM 层而非 agent 层，按项目聚合——成本归因到项目的账本结构在此定型；(3) 每次调用新建 ThreadPoolExecutor 而非复用池，简单但高频调用下线程创建开销可观。

## 新人提示
最大契约坑：签名是 `inference(prompt, project_name)` 双参，而 `src/browser/interaction.py:500` 以单参调用——浏览器交互链路一启动就 TypeError，这是全仓最典型的"重构未同步"断线。改 timeout 去 config.toml 的 TIMEOUTS 段；加厂商记住三件事：client 文件、llm.py 枚举字典、sample.config.toml 的 API_KEYS 占位。调试广播看前端 inference/tokens 事件或 logger 的 SOCKET 前缀日志。七家 client 的共性纪律：全部 temperature=0（claude_client.py:23、openai_client.py:22、groq_client.py:21、gemini_client.py:13 同款配置）——agent 流水线要确定性不要创造性；gemini_client.py:16-21 是唯一带 safety_settings 的（关闭四类内容过滤，agent 读网页正文时避免误杀），finish_reason 为 SAFETY 时打印 safety_ratings 便于排查。Claude 侧 max_tokens=4096 是七家里唯一显式截断的——长代码生成任务的隐性地板。

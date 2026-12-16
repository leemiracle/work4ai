# 05 · gemini-api/SKILL.md——能力百科的入口与生态防漂移

## 角色定位

`skills/cloud/gemini-api/SKILL.md`（230 行）是 Gemini API 技能的主文档，也是全仓唯一"纯 API 能力型"技能的调度入口——其他技能教 agent 管 Google Cloud 资源，这个技能教 agent 用 Gemini 的十八般武艺。它下辖九篇 references（全仓第二多的知识面），自身承担三件大事：统一 SDK 纪律、环境与端点选择、把九大能力分派到对应深度文档。frontmatter 之外，L7 一句话完成品牌考古："Agent Platform (full name Gemini Enterprise Agent Platform) was previously named 'Vertex AI'"——旧名 Vertex AI 在网上一片，agent 需要知道这是同一个东西。

## 内部结构

第一块 SDK 纪律（L26 起）：ALWAYS 用统一 Gen AI SDK——Python `google-genai`、JS/TS `@google/genai`、Go `google.golang.org/genai`、Java `com.google.genai:google-genai`、C# `Google.GenAI`，五语言一行一档（L31-49 各给安装坐标），并明令禁用三大 legacy SDK——旧 vertexai/generativeai 时代的代码在网上海量存在，不禁止就会漂移回旧 API。第二块环境（L64-69）：`GOOGLE_CLOUD_PROJECT`+`GOOGLE_CLOUD_LOCATION`（默认 `global` 自动路由），用户显式要区域就改 `GOOGLE_CLOUD_LOCATION`（L69），另有 Express 模式 API key 轻量通道。第三块是九篇 references 的能力分派：text_and_multimodal（三通道输入）、structured_and_tools（Pydantic schema+函数调用+grounding）、embeddings（文本图像视频同空间）、bounding_box（0-1000 归一化检测框）、live_api（WebSocket 实时双向流）、media_generation（Imagen 生图+Veo 视频异步 LRO）、model_tuning（client.tunings.tune）、safety（四类 HarmCategory 阈值）、advanced_features（缓存/批量/thinking_level/内置 MCP 客户端）。还有元指令：优先用 Developer Knowledge MCP 取最新文档。

## 外部连接

九篇 references 是它的血肉（各 36-136 行，全部带可运行示例）。姊妹篇 gemini-agents-api/gemini-interactions-api 是"平台托管版"——本技能管裸 API 单发，那两篇管托管 agent 与托管会话。模型调优线（model_tuning.md）与 agent-platform-tuning 技能是亲缘：前者 Gemini 专属轻量路径，后者开源模型全流程重装备。仓外连接最密：Firebase/AlloyDB 等技能的 mcp-usage 都假设 Gemini 生态在手。

## 数据流

典型链：装 SDK（pip/npm/go get...）→ 设 ADC 环境变量（或 Express key）→ client 初始化 → generate_content（多模态 Parts：from_uri/from_bytes/YouTube 链接）→ response.parsed 直取 Pydantic 对象（structured_and_tools.md 的闭环）→ 需要降本加 caches、批量加 batches、实时切 live_api。工具调用走自动函数调用闭环（SDK 替你执行注册函数）；grounding 用 Google Search 落地并给 grounding_metadata 可溯源。Veo 视频是异步 LRO：提交→轮询 operation→取 GCS 产出 URI。

## 设计决策

三个决策：其一，**SDK 纪律前置**（L26）——把"统一新 SDK、禁旧 SDK"放在所有能力之前，因为这是 AI 训练语料里污染最重的区域（旧 vertexai 代码占存量绝大多数），一条 ALWAYS 对抗整个语料的惯性；其二，**默认 global 端点+显式区域覆盖**，让简单场景零配置、合规场景可指定；其三，**能力而非产品组织 references**——九篇按"用户想做什么"（生成/检测/嵌入/流式）切分而非按 API 家族，与路由表的触发词机制天然契合。Developer Knowledge MCP 优先的元指令与 gke-basics L53 兜底同构：静态文档管稳定知识，动态检索管时效。

## 新人提示

从 L26 的 SDK 表开始对齐五语言坐标，写代码前先确认没用 legacy 包。环境变量默认 global 端点即可起步（L64-65）。找能力直接按九篇文件名索引：检测→bounding_box、实时语音→live_api、生视频→media_generation、语义检索→embeddings。safety 被拦时看 finish_reason 与逐类别 safety_ratings 而非猜。model_tuning.md 只是轻量入口，开源模型全流程调优去 agent-platform-tuning 技能。所有示例可直接跑，Express key 通道适合原型，生产走 ADC。

# 04 · gemini-interactions-api/SKILL.md——平台数据面的会话铁律

## 角色定位

`skills/cloud/gemini-interactions-api/SKILL.md`（459 行，全仓最长单文件）是 Gemini Interactions API 的技能主文档。Interactions API 是 Agent Platform 的**数据面**：服务端托管的有状态对话端点，agent（这里是"调用方应用"）把一轮轮交互发给它，状态存在云端。它与 gemini-agents-api（控制面，管 agent 资源本身的创建与配置）构成平台双面——本 SKILL 的姊妹篇 agents-api 在 agent 资源建好后，把实际对话流量指到这份文档描述的 Interactions 端点上。单文件即全技能：没有 references，459 行全是 curl 级 REST payload 与 Python SDK 双通道的操作全集。

## 内部结构

核心铁律开篇即钉（L18）："Parameters like `tools`, `system_instruction`, and `generation_config` are turn-scoped. They MUST be passed with each interaction request."——参数按轮作用域，每轮都要传，不传就丢，这是从无状态 REST 直觉切换到有状态会话 API 时最容易踩的坑。主体按用法展开：单轮交互；多轮续状态——`previous_interaction_id` 引用上一轮（L121 讲机制，L137/L282 是 SDK 示例，L415 是 REST payload 形态）；流式输出（stream=True 的 SSE）；结构化输出（Pydantic response_format）；函数调用两轮回填（第一轮拿函数调用请求，本地执行后第二轮回填结果）。输出统一从 steps 列表取——每个 interaction 的响应是步骤序列，文本/工具调用/思考各占 step，不猜字段而是遍历 steps。

## 外部连接

控制面姊妹篇 `gemini-agents-api/SKILL.md`（331 行）管 agent 资源 CRUD、技能挂载（GCS 目录或 Skill Registry 修订版到 `/.agent/skills`）与 MCP server 声明式接入，两者在 agents-api 文末显式交接数据面。同族的 `gemini-api/SKILL.md` 是无状态 generate_content 的能力百科——Interactions 是"托管会话版"，gemini-api 是"单发版"，选型看要不要服务端状态。仓内它只被 README 收录（注意 README:22 的链接笔误：Interactions 行错链到 gemini-api 目录）。

## 数据流

标准流：客户端 → POST interactions（带 model+content+本轮 tools/system_instruction）→ 响应 steps（含文本或函数调用请求）→ 若函数调用：本地执行 → 再 POST 带 `previous_interaction_id`+函数结果 → 循环至文本终答。REST 通道给全 payload 与 SSE 流说明；SDK 通道 google-genai 同构。状态不落客户端——会话历史由平台保管，客户端只持 interaction ID 链。

## 设计决策

三个决策：其一，**turn-scoped 参数**（L18）让每轮请求自包含，服务端无须合并"会话级默认+本轮覆盖"两层语义，代价是调用方必须每轮重传——文档用 MUST 大写钉死；其二，**steps 统一输出模型**，文本/工具/思考不分字段而分步骤，前端消费逻辑一套走天下；其三，**双通道文档**（SDK+curl）贯穿全文，REST payload 直接可粘贴，对调试与 SDK 覆盖不全的场景友好。previous_interaction_id 而非 session_id 的选择，把"会话"建模为交互链而非容器，链上任一点都能续——灵活但有截断语义要注意。

## 新人提示

第一件事记住 L18 铁律：tools/system_instruction 漏传就静默丢失，九成"模型突然不用工具了"的故障源在此。读输出先遍历 steps 再取数据，别直接 `.text`。多轮务必回传 previous_interaction_id（L121），否则每轮都是新会话。想管 agent 资源本身（建 agent、挂技能）转 agents-api 篇；无状态单发用 gemini-api 篇更轻。本技能没有 references/ 子目录，全部内容在这 459 行里，别去仓里找不存在的分篇。README 的 Interactions 链接是笔误（指向 gemini-api），按目录名 gemini-interactions-api/ 直达。调试多轮链路时打印每轮 interaction id，链断了从 id 断点重续即可，无须重放全史。

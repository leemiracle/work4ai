# 05 · 动作协议与 browser-use 血统

`packages/schema-utils/lib/json_schema.ts`（534 行）+ `src/background/agent/actions/`（schemas 215 / builder 707 行）+ `agent/messages/`（service 440 / utils 329 / views 87 行）回答：LLM 输出怎么变成受约束的动作，动作结果怎么变回 LLM 记忆。这是 nanobrowser 与 browser-use 血缘最深的一段——头部注释自证出身，运行时却已换轨。

## 一、角色定位

`json_schema.ts:10` `jsonNavigatorOutputSchema` 是 **browser-use v0.1.41 手工导出的 JSON Schema 快照**，`:1-9` 自述裁改：page_id→tab_id、加 intent、删 extract_content/DragDrop/save_pdf/Position/NoParamsAction——**七条而非常说的六条**（2 改 5 删，勘误一）；`:9` 留着 TODO"don't know why zod can not generate the same schema"。关键事实：**该常量全仓消费者只有 schema-utils 包内两个 example**，chrome-extension 运行时零引用——真协议是 `schemas.ts` 的 zod 定义经 `navigator.ts:90` `convertZodToJsonSchema`（`utils.ts:107`，zod-to-json-schema、openApi3）现场转换，`utils.ts:116` 注释明言补 title "especially for Haiku"。快照是族谱，zod 才是活人。messages/ 三件管记忆侧。

## 二、内部结构

json_schema.ts 顶层 `:519-533` AgentOutput={current_state, action[]}；`:209-228` AgentBrain 三件套 evaluation_previous_goal/memory/next_goal 全必填——browser-use 反思式循环的协议核心。`:229` ClickElementAction{intent,index,xpath}；`:272` DoneAction 是唯一不带 intent 的动作；`:381` ScrollAction 连 amount 都 required。**两套清单已漂移**：快照 ActionModel 有 scroll_down/scroll_up 共 17 动作，schemas.ts/builder 侧却是 scroll_to_percent/top/bottom、previous_page、next_page 且无 scroll_down/up——活协议 **20 个动作**（builder.ts 21 个 actions.push 中 `:363` 是注释掉的 extractContent，勘误二），scrollToTop/Bottom 是 scrollToPercent(0/100) 别名（`:417/:440`）。

builder.ts：`Action` 类（`:44`）持 handler+schema+hasIndex，`call`（`:53`）先判空 schema 直通（`:58`）再 safeParse、失败抛 InvalidInputError（`:69`）；`prompt()`（`:82`）把 zod shape 反射成提示串。`buildDynamicActionSchema`（`:130`）把 20 动作叠成一个 zod object，每字段 `.nullable().optional()`——`:129` TODO"can not make every action optional"，`:134` 警告 default:null 炸 Google Generative AI。`ActionBuilder`（`:143`）要 context+extractorLLM 两参，但 **extractorLLM 只出现在 `:347` 注释里**——活代码零消费（勘误三）。

messages/：`service.ts:13-20` Settings（maxInputTokens 128000、estCharsPerToken 3、imageTokens 800）；`initTaskMessages`（`:55`）铺 system→context→task→`<secret>` 占位说明（`:72-78`）→**few-shot 示例**（`:86-118` 伪造 AgentOutput tool_call，`[127]<h3 iPhone/>` 视觉锚）→历史起点（`:121`）。`utils.ts:49` extractJsonFromModelOutput 三通道——Llama `<|tool_call_start_id|>`（`:54`）、`<|python_tag|>`（`:82`）、markdown 围栏（`:119`）；`:259` wrapUntrustedContent 前后各三连大写警告（`:262-270`）。

## 三、外部连接

executor 注册 NavigatorActionRegistry（navigator.ts:38），invoke（`:94`）走 withStructuredOutput+includeRaw，失败看 `response.raw.tool_calls` 救回（`:132-142`），再退父类手工抽取。每个 handler 都 emitEvent(ACT_START/OK/FAIL)（`builder.ts:156`）驱动 side panel 进度；文案走 i18n（`:167`）。消息侧：MessageManager 注入 Executor context，addStateMessage/removeLastStateMessage 配对保证页面状态只留最新一份；`utils.ts:237` filterExternalContent 挂 guardrails 消毒。

## 四、数据流

一轮导航步：navigator 拿 messages → LLM 按 schema 吐 {current_state, action[]} → executor 逐个 action.call：safeParse 过闸 → handler 操作 BrowserContext/Page → ActionResult → `service.ts:219` addModelOutput 把模型输出按 **AIMessage+tool_calls** 落史（`:230-233`），紧跟占位 tool response（`:238`，注释自注 browser-use 用空串）。token 治理：`_countTokens`（`:332`）图算 800/张、文本 len/3（`:361`）；`cutMessages`（`:370`）先剥末条消息的图（`:377`），仍超则按比例截尾状态消息（`:402-414`），>0.99 抛错认输（`:403`）。敏感数据反向流：`_filterSensitiveData`（`:299`）入史时把真值替换为 `<secret>键名</secret>`（`:307`）。

## 五、设计决策

①**双层 schema 并存**是演化化石层：快照留档，zod 动态生成才运行时——两份清单 scroll 家族已分叉，改动作只改 zod 侧。②**intent 字段**是协议最小侵入：不改动作语义，只为 UI 展示与日志。③**输出即 tool_call**：AgentOutput 伪装工具调用写历史，兼容把 tool_calls 当一等公民的模型 API。④**粗暴 token 估算**（len/3、图 800）是无 tokenizer 的务实解。⑤**截尾而非摘要**：超限砍最新状态消息尾部。⑥**消毒-包裹双层防御**：guardrails 先 sanitize、标签再包裹+六连警告。

## 六、新人提示

加新动作三步：schemas.ts 写 ActionSchema、builder.ts 写 handler+push，navigator 自动收录（动态 schema）；`buildDynamicActionSchema` 的 optional 之谜（`:129`）没解，别试图修好——全必填会让部分模型拒输出 null。解析失败排查先看三通道命中哪个。json_schema.ts 是 v0.1.41 考古文物，与现行 20 动作的差异是漂移不是 bug；extractorLLM 与 extractContent 同为遗骸，实现页面内容抽取时才复活。

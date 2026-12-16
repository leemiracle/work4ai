# devika ONBOARDING（AI 软件工程师 agent · 图谱导览）

> 仓库：stitionai/devika @80bb343c · 图谱：238n/441e/14 层/14 步 tour（validator 0 issues，fingerprints 153 基线）
> 定位：**2024 初代"开源 Devin"——一条 Planner→Researcher→Coder→Runner 的 LLM 流水线 + SvelteKit 五面板 IDE 前端；主线可用，扩展面（experts/RAG/沙箱/浏览器交互）全部占位或断线。**

## 一、这个项目是什么：宣称与实证的落差

devika 自我定位为"开源版 Devin（AI 软件工程师）"，README 宣称六大能力：规划推理、关键词抽取、网页研究、多语言模型、浏览器交互、人机协作。图谱实证给出的校准画像：

- **真实可跑的主线**：用户消息 → Planner 结构化计划 → Researcher 出搜索词 → 搜索引擎取首条 → 浏览器读正文 → Coder 生成多文件代码落盘 → Runner 裸 subprocess 执行。
- **宣而未通的部分**：浏览器交互（`src/browser/interaction.py:500` 单参调用 `LLM().inference(prompt)` vs `src/llm/llm.py:92` 双参签名，一跑就 TypeError）；沙箱（`src/sandbox/` 两文件均零字节）；RAG（`src/memory/rag.py` 只有 docstring）；领域专家（`src/experts/` 七存根 + `__UNIMPLEMENTED` 标记，全仓零消费）；基准（`benchmarks/SWE-bench.md` 只有一句 "Not yet"）。

理解"docstring 领先于代码"是第一把钥匙：L10 死代码层（11 文件）不是垃圾，是作者意图的化石。

## 二、总体架构：后端流水线 + 前端投影

- **后端**（`devika.py` 入口，1337 端口）：gevent monkey-patch 后启动 Flask + SocketIO；十余个 `/api/*` 路由内联在 devika.py，项目 CRUD 走 `src/apis/project.py` 蓝图（`/api/get-project-files` 等 6 端点）。
- **Agent 核**（`src/agents/agent.py:37`）：`Agent.__init__` 实例化 12 个专职 agent + ProjectManager + AgentState + tiktoken。
- **LLM 层**（`src/llm/`，9 文件）：七家厂商一个出口，全后端只认 `from src.llm import LLM`。
- **前端**（`ui/`，3000 端口）：`+layout.js` 声明 `ssr = false` 纯 SPA；`+page.svelte` 组装控制面板 + 消息流 + 编辑器/终端/浏览器三面板。

图谱 14 层分组：L01-02 配置部署 → L03-05 agent 三链（编排/规划研究/写码自愈）→ L06-08 服务能力 → L09-10 持久化与死代码 → L11-14 前端三层 + 文档。

## 三、一次任务的完整生命周期（核心数据流）

以首条消息走 `execute`（`src/agents/agent.py:270`）为例：

1. **计划**：Planner 按五段格式（Project Name/Reply/Current Focus/Step-by-step Plan/Summary）生成计划，`parse_response`（`src/agents/planner/planner.py:19`）用行式状态机从自由文本抽字段——不用 JSON mode，全靠格式纪律。
2. **内心独白**：InternalMonologue 对计划生成拟人化思考文本写入状态栈推送前端——对功能零贡献，是"AI 同事在思考"的产品体验设计。
3. **关键词累积**：Current Focus 段喂 `src/bert/sentence.py` 的 KeyBERT（unigram + MMR 0.7，top-5）累积进上下文。
4. **研究**：Researcher 产出 `{queries, ask_user}`；若反问用户，`agent.py:328` 的 `while not got_user_query` + `agent.py:339` `time.sleep(5)` 忙等轮询——人机协作的最朴素实现。
5. **搜索**：`search_queries` 对每个 query 只取 `get_first_link()`（`agent.py:106`）首条结果——**搜索排序即研究深度上限**；knowledge_base 缓存调用被注释停用，每次全新搜索。
6. **生成**：Coder 按 ~~~ 围栏 + `File: path` 协议（`src/agents/coder/prompt.jinja2:30`）输出多文件代码，`save_code_to_project`（`src/agents/coder/coder.py:68`）落盘并 `emit_agent("code")` 推给前端 Monaco。
7. **执行**：后续消息经 Action agent 判意图，`run` 动作进 Runner——`src/agents/runner/runner.py:85` 裸 `subprocess.run`（无白名单/无沙箱/无超时）；失败走 `rerunner.jinja2` 自愈，再败转 Patcher。

后续消息走 `subsequent_execute`（`agent.py:179`）：Action 输出六路分派（answer/run/deploy/feature/bug/report）。另一条 `make_decision`（`agent.py:128`）用 Decision agent 做 function-call 路由，其中 `agent.py:160` 的 `start_interaction(self.base_model, ...)` 引用**从未赋值的属性**——browser_interaction 分支必 AttributeError。

## 四、Agent 家族与提示词协议

12 个 agent 全部同构：`__init__.py` 桶 + 主类 + `prompt.jinja2`，主类只做"渲染 → LLM().inference → validate/parse"。三种输出协议并存：自由文本 + 行式解析（Planner 五段格式）、JSON 解析（Researcher/Runner/Decision/Action）、围栏协议（Coder/Feature/Patcher 的 ~~~ 围栏 `File: path`，Reporter 的 ```md 围栏）。Formatter 的 validate_response 恒真，是家族里最松的一个。重试统一走 `src/services/utils.py` 的 retry_wrapper（5 次、间隔 2 秒、超限 sys.exit——直接杀进程的激进修法）。

## 五、LLM 层与配置

`src/llm/llm.py` 是全后端唯一模型出口：七家厂商枚举表 → `inference(prompt, project_name)`（`llm.py:92`）统一入口。两个值得看的机制：**token 计量**——每次调用前 tiktoken 计数写入全局用量表并 `emit_agent("tokens")` 广播（前端计数条数据源）；**伪流式进度**——ThreadPoolExecutor 包住厂商调用，主线程轮询广播 elapsed_time（5 秒发"比预期慢"警告，超时抛 TimeoutError），2024 年初无流式 API 时代的代表性技巧。客户端亮点：`openai_client.py` 支持自定义 base_url（可指向兼容网关）、`ollama_client.py` 启动时探测服务拉模型清单动态填充枚举。配置由 `src/config.py` 单例管理：首启从 `sample.config.toml` 复制生成 config.toml 后逐键回填——升级不丢键，但删掉模板键即永久失配。

## 六、前端与实时通道：状态即投影

前端数据平面三件（`ui/src/lib/`）：`api.js` 封装 14 个 REST 调用并导出 socket 实例；`sockets.js` 注册六路事件（server-message/agent-state/tokens/inference/info/socket_response）；`store.js` 12 个 writable store 管全部选中态。前端另有一份 tiktoken 复刻（`token.js`，cl100k_base WASM），与后端 `/api/calculate-tokens` 构成双实现。

后端广播唯一出口是 `src/socket_instance.py:9` 的 `emit_agent`：`state.py` 五处广播 agent-state（状态栈全量）、`llm.py` 广播 tokens/inference、coder/feature/patcher 广播 code。前端拿 agent-state 渲染终端（xterm.js）、浏览器面板（base64 截图）、独白面板——**整个前端就是 AgentState 的投影**。

## 七、已知缺陷与勘误（源码实证）

1. **浏览器交互断线**：`interaction.py:500` 单参调用 vs `llm.py:92` 双参签名 → TypeError；叠加 `agent.py:160` `self.base_model` 未赋值 → 双重断线。
2. **前后端契约漂移**：`api.js:118` 调 `/api/browser-snapshot`，后端 `devika.py:123` 是 `/api/get-browser-snapshot` → 快照按钮永远 404；前端监听 `socket_response` 而后端 `socket_connect` 处理器从不回发。
3. **isSending 恒真**：`MessageInput.svelte:54` 条件误写 `isSending`（store 对象恒 truthy），应为 `$isSending`。
4. **渲染侧 XSS 面**：发送侧 MessageInput 用 DOMPurify 消毒，但渲染侧 `MessageContainer.svelte:64` 的 `{@html message.message.replace(...)}` 与 `logs/+page.svelte:48/58` 的 `{@html log}` 未消毒直插——后端消息/日志内容可注入 HTML。
5. **安全裸奔**：Runner 裸 subprocess 无白名单；sandbox 两文件零字节；SocketIO CORS 全开。
6. **同文双拷贝与化石**：根 `ARCHITECTURE.md` 与 `docs/architecture/ARCHITECTURE.md` 是 251 行同文；`search.py` 两个 DuckDuckGoSearch（`search.py:65` 注释旧版 + `search.py:86` 现行版）；组件名 `Seperator.svelte` 与 CSS 变量 `--seperator` 同拼错。

## 八、新人上手路径（按图谱 tour 顺序）

1. **T01→T02**：读 README 校准预期，`docker compose up` 跑三容器（ollama + backend 1337 + frontend 3000）。
2. **T03→T05**：从 `devika.py` 的 user-message 事件进 `Agent.execute`，对照第三节走一遍数据流——全系统 80% 的逻辑。
3. **T06→T09**：按需下钻意图路由、规划研究链、浏览器线；interaction.py 只读架构（natbot 的 DOMSnapshot→编号列表→LLM 命令闭环有学习价值），别指望跑通。
4. **T10→T14**：改模型接 LLM 层（加厂商只需 client + 枚举表两项）；带着第七节勘误清单读前端与 experts/ 墓碑层。

**改造建议排序**：先修 interaction.py:500 签名与 agent.py:160（两行级修复解锁浏览器交互）→ 再补 api.js:118 契约 → 再谈沙箱/白名单——devika 骨架完整而接线粗糙，最小修复集就能显著回血。

---
*图谱：`.understand-anything/knowledge-graph.json`（238n/441e/14L/14T @80bb343c）；explain 见 ../explain/（6 篇）。*

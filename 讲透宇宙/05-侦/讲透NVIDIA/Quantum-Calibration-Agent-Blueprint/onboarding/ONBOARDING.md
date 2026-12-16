# Quantum-Calibration-Agent-Blueprint（QCAB）Onboarding

> 图谱 472n/686e·13 层 14 步；行号全源码核实。仓根 `NVIDIA/Quantum-Calibration-Agent-Blueprint`。

## 1. 定位：量子设备校准 agent 蓝图

QCAB 是 NVIDIA 开源的「量子设备校准 agent 参考实现」：把超导量子比特日常校准实验交给 LLM agent 自主执行，人只在关键点介入。它不是量子计算框架，而是 **agent 蓝图**——示范"领域实验脚本 + agent 编排 + 人机回环 + 数据管理"如何拼成产品。

四层结构：Next.js Chat 前端 → proxy 网关 → FastAPI server + deepagents → core 实验引擎 + mock 实验库。生产形态是单容器双进程：ui/Dockerfile:96-98 用 `npx concurrently` 同跑 Next.js 3099 与 proxy 网关 3000，`/api/*` 转发后端 8000。两入口共享同一套 core：终端 `qca`（cli.py）与浏览器 Chat（server.py:186）。模型默认 `nvidia/nemotron-3-nano-30b-a3b`（server.py:71），VLM 默认 `nvidia/ising-calibration-1-35b-a3b`（config.yaml:34）。

## 2. Python 核心引擎：discovery → runner → storage

一切从 `scripts/` 的"实验即函数"约定开始。discovery.py:27 `discover_experiments` 纯 AST 解析不执行代码：跳过下划线私有文件（discovery.py:46-47），取首个公共函数（discovery.py:90-94），返回注解必须 `-> dict`（discovery.py:100-106），`Annotated[float, (min, max)]` 解析成范围约束（discovery.py:236-288）。默认值经 JSON 往返校验才采信（discovery.py:323）。

runner.py:127 `run_experiment` 是执行核心：`resolve_params`（runner.py:29）只注入"能通过校验"的默认值——discovery 不识别的注解（如 `Dict`）类型名原样保留、注入必失败，干脆留空让子进程 Python 自己应用真实默认（runner.py:32-38）。校验集中 `_check_value`（runner.py:51）：严格类型不转换（runner.py:68）、范围检查两侧取反（runner.py:84-85），使 NaN 对一切比较返回 false 时**仍判失败**而非静默通过（runner.py:81-83 注释直述动机）。执行走 `python -c` 子进程，stdin 送 JSON、stdout 收 JSON（runner.py:175-182）；带日志时 Popen+select 实时流式 stderr（runner.py:240-279）。结果规范化三道：容器归一（runner.py:331）、数组收集（runner.py:360）、可持久化过滤（runner.py:399/422）。

storage.py:64 `save_experiment` 双写：HDF5 按 `experiments/YYYY/MM/DD/HHMMSS_type.h5` 分层（storage.py:75-86），数组进 `arrays` group、Plotly JSON/base64 转 uint8 存 `plots` group（storage.py:107-127）；SQLite `index.db` 存索引行（storage.py:41-55），检索从此免开 HDF5（storage.py:235）。`reindex` 可全量重建（storage.py:300）。

mock 实验库五实验带真实墙钟模拟（resonator_spectroscopy.py:96），进度走 stderr 保 stdout 纯 JSON（rabi_oscillation.py:28）。scripts/qubit_params.py:22 `_get_qubit_params` 用 `default_rng(seed=qubit_num)`（qubit_params.py:36）生成按量子比特 ID 可复现的物理参数。

## 3. HITL server：中断-恢复人机回环

server.py:127 `create_agent` 用 `create_deep_agent` 组装（server.py:150-157）：`LocalShellBackend(virtual_mode=True)` 把文件访问圈在项目内（server.py:129-133），`MemorySaver` 维持会话态。HITL 三件套：

- **interrupt_on**（server.py:141-146）：声明哪些工具执行前要人批（run_experiment/write_file/execute）；**当前空 dict 即 HITL 关闭**，uncomment 即启用。
- **pending_interrupts**（server.py:168）：内存表 thread_id→中断数据。`/chat/stream`（server.py:337）流中捕获 `__interrupt__`（server.py:367-368），存 action_requests、awaiting 步骤 id、step_counter（server.py:412-418），yield 双格式交互消息后 return 停流（server.py:428-430）。
- **ResumeRequest**（server.py:212-216）：`/chat/resume`（server.py:561）校验 thread 在表（server.py:567-568）、pop 取出（server.py:571）、决议转 LangGraph 格式（server.py:576-586），`Command(resume=...)` 续跑（server.py:606-607），step_counter 接续保步骤 id 连续（server.py:598）。

中断载荷发 NAT `system_interaction_message`（binary_choice、timeout 300s，server.py:302-315）与 legacy（server.py:318-322）双保险。注意 pending_interrupts 是**进程内存**：重启即丢、多 worker 各持一份（config.yaml:21 workers:1 是有意）。

## 4. 工具面与 VLM 视觉线

agent 五只手全是 LangChain `@tool`：**lab**（lab_tool.py:34）单工具十动作 if-elif 分发（lab_tool.py:59-75），`run` 先查 schema 给可用实验列表再调 runner（lab_tool.py:209-240）；**run_experiment**（lab_tool.py:94）直通版；**workflow**（workflow_tool.py:683，904 行）DAG 管理，update 点路径合并显式上报 `unapplied` 拒绝静默丢弃（workflow_tool.py:839-846）、先校验再原子落盘（workflow_tool.py:858-866）；**vlm_inspect**（vlm_tool.py:49）取全部绘图交 VLM，同步 @tool 跑 async 用单线程池绕开已运行事件循环（vlm_tool.py:70-79）；**find**（find_tool.py:23）包装系统 find、30s 超时（find_tool.py:54）。

VLM 线：vlm/renderer.py:23 用 kaleido 把 Plotly JSON 转 base64 PNG；vlm/providers.py:26 `VLMProvider` 抽象基类下三实现 NVIDIA/Anthropic/自定义端点（providers.py:49/122/192），工厂 providers.py:268 分发。

## 5. CLI 主入口与六技能知识库

cli.py:641 `main` 是 Python 侧唯一人机入口：无参启动 deepagents TUI；`-n` 非交互、`-r` 恢复、`-y` 自动审批（cli.py:643-675）。启动序列连打四个 monkey-patch（cli.py:698-701）：`_patch_banner` ASCII/Unicode 双横幅（cli.py:120-129）、`_patch_colors` qca-dark 主题 NVIDIA 绿+紫工具色（cli.py:132-229）、`_patch_welcome` 欢迎页脚（cli.py:361-380）、`_patch_project_paths` 把 `.deepagents` 目录改成 `.qca`（cli.py:383-420）。子命令树四组（cli.py:455-463）+ `serve` 起 uvicorn（cli.py:2089-2127）。

知识库 `data/knowledge/` 三类：system-prompt.md 定义专家角色，prompt.py:44 注入运行时占位符（prompt.py:62-75）；documents/ 参考、memory/ 记忆；skills/ 下**六个** SKILL.md——workflow-planning 要求先讨论再落盘，system-prompt.md:86 明令"技能是必须逐步遵循的程序而非参考资料"。

## 6. proxy 网关与 SSRF 安全防线

ui/proxy/server.js 是浏览器唯一入口（3000）：node-http-proxy 双代理实例——nextProxy 转 Next.js 3099（server.js:115-118）；`/api/*` 不直接透传，而是 SSRF 校验后 fetch 后端再用端点处理器转格式（server.js:220-233，失败 403）。WebSocket upgrade 仅放行 `/ws`（server.js:402-421）。

SSRF 校验器 ui/utils/security/url-validation.js：`validateProxyHttpPath`（url-validation.js:43）先用 URL 构造器归一化编码/斜杠/dot-segments（url-validation.js:52-55），要求 `/api` 前缀（L64）、`..` 二次防御（L75-80）、ALLOWED_PATHS 白名单匹配（L83-93）。request-transformers.js 构造六端点载荷（request-transformers.js:64-168）；response-processors.js 转换五种流式——`interrupt:` 行转 `<systeminteraction>` HITL 载荷（response-processors.js:98-119）；langgraph-processors.js:44 解析 deepagents SSE 事件流。

## 7. 前端 Chat 核心与视图群

Chat.tsx（1810 行）以 `webSocketMode` 切双通道：WebSocket 直连 `/ws`（Chat.tsx:550）或 SSE/NDJSON 流。解析器是模块内纯函数族：`normalizeNewlines` 折叠 CRLF（Chat.tsx:89-91）、`extractSsePayloads` 空行分帧+只收 `data:` 行+忽略 DONE 哨兵（Chat.tsx:96-123）、`splitNdjson` 行缓冲（Chat.tsx:125-130）；generate/stream 先试 SSE、退 NDJSON、再退纯文本（Chat.tsx:1276-1315）。WebSocket 入站走 chatTransform.ts 八个纯函数不可变合并（chatTransform.ts:36-187），类型守卫 types/websocket.ts:105。

HITL 模态 ChatInteractionMessage.tsx 按 `input_type` 渲染 text/binary/radio/上传表单（ChatInteractionMessage.tsx:151 起），必填校验（L128-129）与倒计时（L77-79）。渲染链 ChatMessage.tsx:70-72 rehype-raw+remark-gfm+remark-math；Markdown/ 十件：CustomComponents.tsx:48 按 `language-` class 分流代码块、ExperimentEmbed.tsx:46 把 `<experiment id>` 拉 `/api/history` 内嵌实验卡。四视图：Apparatus/Experiments/Workflows（dagre+ReactFlow DAG）/Knowledge 三 tab（Knowledge.tsx:96 剥 YAML frontmatter）。

## 8. 陷阱与勘误

1. **NaN 范围检查取反不是炫技**：直接写 `value < min or value > max` 会让 NaN 全比较 false 而**静默通过**；取反写法（runner.py:84-85）让 NaN 必失败。
2. **`_get_qubit_params` 双重防发现**：函数名下划线（discovery.py:92 跳过）+ 模块级别名赋值非 FunctionDef（qubit_params.py:49-50），两层都保证它不变成"实验"。
3. **HITL 默认关闭**：server.py:146 `interrupt_on = {}`，注释明示 uncomment 重启即启用。
4. **pending_interrupts 无持久化**：server.py:168 进程内存表，重启丢中断、多 worker 各持一份；扩 workers 前先外置。
5. **技能是六不是七**：磁盘恰六个 SKILL.md（合计 1289 行）；把 system-prompt.md 计入凑"七技能"是口径错——它是角色提示词（prompt.py:44 加载）。
6. **docs 落后一代**：docs/latest/user-guide/knowledge-base.mdx:60-77 还画扁平 `skills/analysis-scripts.md` 旧布局，实际是 `skills/<name>/SKILL.md` 目录规范（system-prompt.md:84）。
7. **cli.py 四 patch 是运行时 monkey-branding**：cli.py:698-701 顺序调用，patch deepagents_cli 上游包内部符号（如 cli.py:166 换 `DeepAgentsApp.__init__`）；上游升级 patch 点可能漂移。
8. **双进程端口心智**：浏览器只见 3000（网关），Next 内部 3099、后端 8000；CORS 只放行 `http://localhost:3000`（server.py:190）。
9. **resolve_params 的"不注入"哲学**：识别不了的默认值宁可留给子进程 Python 自己应用（runner.py:32-38），不注入必失败值。
10. **NVIDIA 流式截断 bug**：server.py:85 `disable_streaming=True` 注释明言 NVIDIA 端点流式有截断 bug——token 级流式被有意关掉，前端"流"来自 SSE 分帧。

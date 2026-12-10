# 审计横向对比：四单并排（D1–D14）

> 2026-11-29 主会话合并。技能包 `agent-project-audit` 流程第 5 步写的是：每单结尾的横向对比速查表是多单横向对比的原料，多单齐后由主会话合并。本页就是这一步的产物，由 `drafts/_archive/cross-compare-20261129/build_cross_compare.py` 从四张审计卡机械生成，不手改；卡改了就重新生成。
>
> **本页不新增论断。** §1 每格的判断句是卡上速查表同一格的原样照抄，锚是同一格的锚补成仓根相对全路径；§2 引号里的话是卡上「可行性评估」一节的原话，引号后是卡上行号。四个项目的条件、风险清单、改进方案都没有搬过来，要用哪一条，按行号回卡上读。跨项目的综合结论不写在这里：要进 `AGENT-METHODOLOGY.md` 的，走主文档的版本与审查流程。

## 0 口径

| 项目 | 卡 | 卡上记的 HEAD | 速查表在卡上的行 | 锚前的仓别名 |
|---|---|---|---|---|
| deepseek-harness | `deepseek-harness-AUDIT.md` | 8bd073392e | L346–L359 | deepseek-harness |
| openai/codex | `codex-AUDIT.md` | 7219fd7 | L368–L381 | codex |
| badlogic/pi-mono | `pi-mono-AUDIT.md` | db7971285 | L234–L247 | pi-mono |
| humanfia/qda | `qda-AUDIT.md` | dc39a02 | L367–L380 | qda |

- **HEAD**：四个本地克隆当前的 HEAD 与卡上记的一致（生成脚本每次都断言；不一致就拒绝生成——那说明仓更新了，该重新审计，而不是改这一页）。
- **维度名**：行首的 D1–D14 名称取自 `audits/DISPATCH-AUDIT.md` 的表。deepseek-harness 卡的行首只有编号；openai/codex 卡与表里逐字相同；badlogic/pi-mono 卡只有 D7 的写法与表里不同（写作「多 agent」）；humanfia/qda 卡只有 D7 的写法与表里不同（写作「多 agent」）。
- **标签**：deepseek-harness、humanfia/qda 卡的判断句前面带「优／偏／险／不命中／不适用」。qda 卡速查表后的说明（L382）是「标签含义：优 = 与方法论推荐同向，偏 = 有取舍，险 = 有风险」。deepseek-harness 卡没有写标签的含义。openai/codex、badlogic/pi-mono 卡不带标签。
- **锚的写法**：全部是仓根相对全路径；每格第一个带行号的锚前面带仓别名，说明这一格属于哪个仓。合并时做的展开只有下面四类，文件与行号都没有换：
  1. openai/codex 卡的 `cr/` 展开为 `codex-rs/`（24 处）；
  2. pi-mono 卡速查表里省略前缀的短名，按卡文首的约定补全（16 处）；另有 `compaction.ts` 是例外（1 处）：卡上约定写的是在 `packages/coding-agent/src/core/` 下，仓里实际多一层 `compaction/` 目录，本页按仓里的实际路径写（该卡文末有补注）；
  3. qda 卡的 `qda_agent/` 是 `packages/qda-agent/src/qda_agent/` 的简写，本页写全（20 处）；`configs/` 在仓里是 `packages/qda-agent/configs/`（1 处，该卡文末有补注）；
  4. 同一格里省掉目录、续引前一个文件的短名，按同格前一个锚补全（2 处，出在 qda 卡）。
- **只写文件名的**（9 处，其中带行号的 8 处）：`.npmrc`、`AGENTS.md`、`README.md`、`SECURITY.md`。卡上没写目录，文件就在仓根，本页不补目录，带行号的每个都带仓别名；其中 3 处与卡自己的扫描件落的地不同，见 §3。
- **没有锚的格**（2 格）：badlogic/pi-mono 的 D9 在卡上是「—」；openai/codex 的 D11 在卡上是「否定性结论，无可引锚（仓内无 eval / bench 命名的 crate）」。
- **读数的时点**：格子里的数字（条目数、线程数、行数之类）是各卡审计当天的读数，本页没有重新量。

## 1 D1–D14 并排

| 维度 | deepseek-harness | openai/codex | badlogic/pi-mono | humanfia/qda |
|---|---|---|---|---|
| D1 定位边界 | 偏：开放域、无准入过滤（卡 L346）<br>`deepseek-harness apps/cli/README.md:14` | 本地编码 agent；不做任务筛选，用"项目信任 + OS 沙箱 + 审批"约束副作用（卡 L368）<br>`codex README.md:1`；`codex-rs/core/src/config/mod.rs:3742-3745` | 只做极简可扩展 harness 内核；子 agent、plan mode、权限审批均不内置（卡 L234）<br>`pi-mono README.md:15,19` | 优 + 险：封闭流程里的开放搜索，不可行组合在 `plan` 期、碰 GPU 之前拒绝；但与量化任务强耦合（卡 L367）<br>`qda packages/qda-agent/src/qda_agent/prompt/task.md:53`；`docs/design.md:27-35` |
| D2 模型推理 | 优 + 偏 + 险：42 个 provider 条目，无 harness 级路由，重试无硬上限（卡 L347）<br>`deepseek-harness packages/llm/llm-retry/README.md:12` | provider 可配但 wire 仅 Responses；能力由模型目录与 host 决定；客户端只透传推理档位（卡 L369）<br>`codex codex-rs/model-provider-info/src/lib.rs:104-108`；`codex-rs/models-manager/src/model_info.rs:98-150` | 43 provider 单一 stream API；数据驱动目录 + pi.dev 远程 overlay；OAuth/env/auth.json 三级凭据；virtual models 路由层（卡 L235）<br>`pi-mono packages/agent/src/types.ts:27-32`；`packages/coding-agent/src/core/remote-catalog-provider.ts:14-16`；`packages/coding-agent/src/core/virtual-models.ts:1-11` | 偏：agent 模型当黑盒，只透传 `model` 与 `effort`；重试 3 次、指数抖动（卡 L368）<br>`qda packages/qda-agent/src/qda_agent/agents.py:188-189`；`packages/qda-agent/src/qda_agent/agents.py:336-337` |
| D3 Loop/Harness | 优：策略与修复是监听插件，请求从日志派生；险：无预算（卡 L348）<br>`deepseek-harness packages/core/agent-loop/src/agent.ts:728-744` | 单循环 `run_turn`：预压缩 → hooks → 采样 → 工具 → turn 内 / turn 末双触发压缩；中断、审批、压缩都是协议事件（卡 L370）<br>`codex codex-rs/core/src/session/turn.rs:163, 426, 715-755`；`codex-rs/protocol/src/protocol.rs:590` | 单文件状态机；steering/follow-up 双队列；length 守卫；工具声明增量 diff；内核零重试零压缩零持久化（卡 L236）<br>`pi-mono packages/agent/src/agent-loop.ts:172-330`；`packages/coding-agent/src/core/settings-defaults.ts:18-26` | 优 + 偏：单循环、状态外置、可观测；只有 GPU 截止是正常结束，无质量早停、无上下文管理（卡 L369）<br>`qda packages/qda-agent/src/qda_agent/flow.py:879-1176`；`packages/qda-agent/src/qda_agent/flow.py:1286-1289` |
| D4 工具层 | 优：MCP 与原生工具同管线，工具面克制（卡 L349）<br>`deepseek-harness packages/mcp/mcp-client/src/tools.ts:177` | 统一注册表 + 六态暴露矩阵（延迟发现；code-mode 下模型只见两个工具）；MCP / skills / hooks / plugins 同一管线（卡 L371）<br>`codex codex-rs/tools/src/tool_executor.rs:51-80`；`codex-rs/core/src/tools/spec_plan.rs:123-181`；`codex-rs/code-mode-protocol/src/lib.rs:52-53` | 默认 read/bash/edit/write；bash 直接 spawn 无沙箱、无默认超时、继承环境；`BashOperations` 可替换（卡 L237）<br>`pi-mono packages/coding-agent/src/core/tools/index.ts:164-171`；`packages/coding-agent/src/core/tools/bash.ts:41,130-136,226-245` | 优：无 MCP，工具是白名单动词的薄客户端，说明靠 `--help`，方法知识靠 skill（卡 L370）<br>`qda packages/qda-agent/src/qda_agent/commands.py:1-26`；`packages/qda-agent/src/qda_agent/judge/host.py:626-627`；`packages/qda-agent/src/qda_agent/prompt/__init__.py:361-367` |
| D5 记忆 | 优：会话内记忆即日志；偏：跨会话靠外挂 MCP（卡 L350）<br>`deepseek-harness packages/core/session/src/index.ts:806-837` | rollout 全量落盘，可 resume / fork；记忆两阶段管线，检索为子串匹配（卡 L372）<br>`codex codex-rs/rollout/src/policy.rs:42-65`；`codex-rs/memories/README.md:31-38`；`codex-rs/ext/memories/src/tools/search.rs:61` | JSONL 会话树 v3（id/parentId，fork/branch summary）；阈值压缩 16384/20000；chars/4 估算；无跨会话长期记忆（卡 L238）<br>`pi-mono packages/coding-agent/docs/session-format.md:3,26-30`；`packages/coding-agent/src/core/compaction/compaction.ts:126-130,294-298` | 偏：无 harness 级记忆，agent 的 `notes/` 是唯一跨回合记忆（卡 L371）<br>`qda packages/qda-agent/src/qda_agent/prompt/__init__.py:45-69` |
| D6 规划分解 | 偏：plan 非强制闸，完成判定未外部化（卡 L351）<br>`deepseek-harness packages/plan/plan-mode/README.md:12` | 仅 `update_plan` 记录工具，无计划-执行分离；项目文档上限 32 KiB（卡 L373）<br>`codex codex-rs/core/src/tools/spec_plan.rs:1153-1155`；`codex-rs/core/src/config/mod.rs:255` | 不内置，664 行示例扩展（卡 L239）<br>`pi-mono packages/coding-agent/examples/extensions/README.md:52` | 优：Plan, then run 只约束构建，每条快路径配慢参考路径与等价测试（卡 L372）<br>`qda docs/design.md:27-40`；`packages/qda-agent/tests/test_budget_parity.py:1-12` |
| D7 多agent | 优：spawn 零父上下文；边界：约束只在委派时刻，子代理审批钉成 never（卡 L352）<br>`deepseek-harness packages/subagent/subagent/src/child-agent.ts:249-256` | 模型自组织，但限额由 harness 强制（6 线程、深度 1、V2 并发 4、共享预算）（卡 L374）<br>`codex codex-rs/core/src/config/mod.rs:256-266`；`codex-rs/core/src/agent/control/budget.rs:11-17` | 非一等公民；1,258 行 subagent 示例；嵌套工具调用带 `parentToolCallId`；chord 未接入 CLI（卡 L240）<br>`pi-mono packages/coding-agent/examples/extensions/README.md:45`；`packages/coding-agent/src/core/agent-session.ts:722,737` | 不命中：没有编排层，一条 goal、一个 worker（卡 L373）<br>`qda packages/qda-agent/src/qda_agent/backends.py:102` |
| D8 安全 | 优：强制在 prompt 之外；险：默认档位宽，Trifecta 三腿全开（卡 L353）<br>`deepseek-harness packages/core/tools/src/pipeline.ts:190-233` | 强制在 OS 沙箱层（bwrap + seccomp / Seatbelt / restricted token），审批嵌在执行管线；默认全盘可读 + 环境全继承 + 明文凭据（卡 L375）<br>`codex codex-rs/linux-sandbox/src/bwrap.rs:511-520`；`codex-rs/core/src/tools/orchestrator.rs:426-470`；`codex-rs/protocol/src/config_types.rs:261-272` | 无沙箱无内置审批；强制点在扩展 `tool_call` 事件（prompt 之外），无处理器即放行；trust 只控资源加载，上下文文件不受门控（卡 L241）<br>`pi-mono packages/coding-agent/src/core/agent-session.ts:728-730`；`packages/coding-agent/src/core/resource-loader.ts:215,262-304`；`packages/coding-agent/docs/security.md:3,57` | 优 + 险：sandbox/strict 是 bwrap 加 hmz Landlock 围栏两层墙，宿主不信任 agent 给的路径，凭据目录私有化；默认 `none` 不设防，凭据在每一级都进 agent 回合（卡 L374）<br>`qda packages/qda-agent/src/qda_agent/run_config.py:232`；`packages/qda-agent/src/qda_agent/isolation/api.py:1-21`；`packages/qda-agent/src/qda_agent/isolation/wall.py:115-120`；`docs/search-config.md:129` |
| D9 数据底座 | 不适用：没有 RAG 与数据管线（卡 L354）<br>`deepseek-harness packages/session-query/session-query-sqlite/README.md:12` | 无 RAG；唯一的检索排序是 `tool_search` 的 BM25；外部知识靠 MCP / web-search（卡 L376）<br>`codex-rs/core/src/tools/handlers/tool_search.rs`；`codex codex-rs/core/Cargo.toml:20` | 不涉及（未覆盖）（卡 L242）<br>— | 偏：参考数据是 judge 的私有输入，按路径分类受检；没有数据版本管理（卡 L375）<br>`qda packages/qda-agent/src/qda_agent/run_sources.py:1-30` |
| D10 开发流程 | 优：验证世界而非自报；100% 行覆盖昂贵（卡 L355）<br>`deepseek-harness docs/testing.md:35` | 验证是主文化：agent 逻辑改动必须加集成测试（卡 L377）<br>`codex AGENTS.md:114-116` | AGENTS.md 可执行协作律（erasable TS、不保留向后兼容、reviewer 齐了再汇总、多会话 git、faux provider）；供应链精确版本 + `--ignore-scripts` + 锁文件闸（卡 L243）<br>`pi-mono AGENTS.md:25,28,30,50,62,69-74,78`；`.npmrc` | 优 + 险：测试与源码同量级，文档测试、包分层检查、vendoring 登记；GPU 路径零 CI（卡 L376）<br>`qda packages/qda-agent/tests/test_docs.py:1`；`tools/check_package_layers.py:7-30`；`.github/workflows/ci.yml:14` |
| D11 评测 | 险：只有性能门禁，没有质量基准（卡 L356）<br>`deepseek-harness docs/testing.md:13` | 仓内无评测基准，只测 harness 不测模型效果（卡 L378）<br>否定性结论，无可引锚（仓内无 eval / bench 命名的 crate） | 文档 uplift 配对评测（with_docs vs without_docs）+ faux provider 测试套件；无能力基准（卡 L244）<br>`pi-mono packages/evals/README.md:84-88`；`pi-mono AGENTS.md:62` | 优 + 险：judge 只回汇总读数；gencheck 默认关闭，LiveCodeBench 只作终评（卡 L377）<br>`qda packages/qda-agent/src/qda_agent/judge/ledger.py:178-203`；`packages/qda-agent/configs/search.yaml:69-72`；`packages/qda-agent/src/qda_agent/evaluate.py:64` |
| D12 框架选择 | 优 + 险：全插件与 seam 协议，单实现接缝是预付成本（卡 L357）<br>`deepseek-harness docs/architecture.md:138-140` | 自研单一内核 + 协议化前端；v2-only、仍标 experimental、方法会被移除（卡 L379）<br>`codex AGENTS.md:269`；`codex-rs/cli/src/main.rs:169-170`；`codex-rs/app-server/README.md:345-348` | 零框架，TUI/schema/MCP 全自研；内核零外部依赖（卡 L245）<br>`pi-mono packages/mcp/README.md:3,187`；`packages/agent/package.json:26-27` | 优 + 险：agent 驱动外包给 hmz，三个 CLI 后端按名字注册、一行配置切换；两处私有属性耦合（卡 L378）<br>`qda packages/qda-agent/pyproject.toml:11`；`packages/qda-agent/src/qda_agent/agents.py:132-172`；`packages/qda-agent/src/qda_agent/flow.py:255-261` |
| D13 部署运维 | 优：日志 fsync 耐久；险：无熔断、无成本出口（卡 L358）<br>`deepseek-harness packages/session/session-persistence-jsonl/README.md:77` | 有重试、局部熔断（Guardian）、fail-closed 网络策略；无跨 turn 补偿；指标默认外发（卡 L380）<br>`codex codex-rs/model-provider-info/src/lib.rs:63-72`；`codex-rs/config/src/types.rs:655-657` | Node >= 22.19、npm、单文件二进制；`--offline` 单开关；遥测与目录拉取默认开；env 包 SSH 部署 daemon（卡 L246）<br>`pi-mono packages/coding-agent/src/main.ts:614-616`；`packages/coding-agent/src/core/settings-defaults.ts:31`；`packages/env/README.md:20,31-34` | 优 + 险：预算、截止、清理集中一处，GPU 小时按墙钟折算；单进程队列、无抢占、成本靠牌价快照（卡 L379）<br>`qda packages/qda-agent/src/qda_agent/run_config.py:674-676`；`packages/qda-agent/src/qda_agent/sched/config.py:63-68`；`hmz/coganchor/prices.py:62` |
| D14 落地形态 | 优 + 偏：形态齐、单一启动器；个人与小团队取向（卡 L359）<br>`deepseek-harness AGENTS.md:13` | 个人 + 企业；管理员经 `requirements.toml` 下发约束；单一厂商维护（卡 L381）<br>`codex docs/config.md:9-15`；`codex SECURITY.md:9` | TUI / print / JSON / RPC（33 命令）/ 进程内 SDK 五形态；SDK 不带内置扩展（卡 L247）<br>`pi-mono packages/coding-agent/src/modes/rpc/rpc-mode.ts:409-689`；`packages/coding-agent/docs/sdk.md:116` | 偏：单机 Linux CLI 上的批处理作业，依赖 bubblewrap ≥0.10.0 与 Landlock ABI 4（卡 L380）<br>`qda packages/qda-agent/src/qda_agent/cli.py:485-506`；`packages/qda-agent/src/qda_agent/isolation/bwrap.py:51-58` |

## 2 可行性三判断并排

每一格只并排卡上的判断句和一句条件或风险；引号后是卡上行号。

| 判断 | deepseek-harness | openai/codex | badlogic/pi-mono | humanfia/qda |
|---|---|---|---|---|
| 直接采用 | 「直接采用：有条件可行」（L240）；「前提四条：任务与输入可信」（L242） | 「直接采用（终端编码 agent / CI 执行器）」（L245）；「适用前提：模型来自 OpenAI 或 Responses 兼容网关，负载是仓库内编码」（L247） | 「直接采用（作为个人或小团队的 CLI）——有条件可行」（L176）；「只在可信仓库里跑」（L178） | 「直接采用：有条件可行」（L262）；「作为单机研究台可以直接用，但默认配置没有给的保护要自己打开。」（L264） |
| 作为库或子模块集成 | 「作为库或子模块集成：推荐进程外」（L250）；「SDK（首选）：`dsh --profile sdk` 在 stdio 上跑 JSON-RPC」（L252） | 「作为库或子模块集成」（L266）；「三条路径，稳定度递减，优先级 1 > 2 > 3」（L268） | 「作为库或子模块集成——可行，且是本项目最合理的位置」（L181） | 「作为库或子模块集成：骨架可拆，核心难拆」（L269）；「组装靠注册表——agent 后端、工具集组件、终选规则、judge 命令与处理器都是按名字登记的插件」（L271） |
| 仅作学习参考 | 「仅作学习参考：价值最高的一档」（L262）；「五个可以原样迁走的设计，零依赖」（L264） | 「仅作学习参考」（L274）；「值得学的五处」（L276）；「照搬会把 OpenAI 专属假设一起搬来」（L278） | 「仅作学习参考——成本最低、收益明确」（L186） | 「仅作学习参考：价值最高」（L275）；「值钱的是设计决定，不是代码。」（L277） |

pi-mono 卡在三个判断之后另有一句总结论（L201）：「结论：作为“内核库 + 自选扩展”用，可行；作为“默认安全的企业产品”直接铺开，不可行，除非把 §5 的 P0 三项做完。」

## 3 怎么复核

- 重新生成并比对：`python3 -B drafts/_archive/cross-compare-20261129/build_cross_compare.py --check`。盘上的页与重新生成的结果逐字相同、卡上记的 HEAD 与克隆一致、带行号的锚逐个在仓里存在且不超界，才算过。
- 独立复核（不共用生成脚本的解析代码）：`python3 -B drafts/_archive/cross-compare-20261129/check_cross_compare.py`。
- 锚扫描：`python3 -B tools/verify_L1.py audits/CROSS-COMPARE.md`，结果写在本页旁的 `.anchors.txt`。本页应得 100 个锚，其中 2 个不是 OK；这两个都是工具的已知盲区，不是本页写错，卡上原格在卡自己的扫描件里也是 MISSING：qda 的 D10 有一格 `.github/` 开头的路径，工具不认点开头的路径段（技能包 `references/anchor-scan.md` §6）；qda 的 D13 有一格锚指向外部依赖 hmz（取自 PyPI sdist，本机没有这个仓）。
- 有一处与卡自己的扫描件不同，方向是变好：pi-mono 卡 D4 的两个锚（`tools/index.ts`、`tools/bash.ts`）在卡的扫描件里是 AMBIG——仓里以这两个路径结尾的文件各有 3 个和 2 个——本页按卡文首的约定补成全路径后是 OK。独立复核脚本对这一处的要求是：页上 OK，且落在卡上列出的候选之一。
- 还有 3 个锚，页上落的文件与卡自己的扫描件不同，不是补全造成的：卡上只写了文件名，工具按「短名续引」把它接到了卡上更早引过的同名文件上，扫描件于是记 OK、落的却是别的文件。这几个锚引的是仓根的同名文件（各卡文末补注整行抄了两个文件同一行的原文）：openai/codex 的 D1 `README.md` 第 1 行（卡上扫描件落在 `codex-rs/core/README.md`）；deepseek-harness 的 D14 `AGENTS.md` 第 13 行（卡上扫描件落在 `benchmarks/AGENTS.md`）；badlogic/pi-mono 的 D1 `README.md` 第 15、19 行（卡上扫描件落在 `packages/durable/README.md`）。独立复核脚本对这一处的要求是：页上 OK、行号范围与卡上相同、落在本页写的仓根文件上，且这样的锚只有这 3 个。除此之外，各格要求页上的落地结果与卡上的逐个相同。

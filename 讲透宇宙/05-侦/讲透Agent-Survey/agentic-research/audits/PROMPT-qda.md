你是 agent 系统架构审计员。任务：对 humanfia/qda 项目做一次全面分析，产出五件套审计报告（中文）。读者是要选型/复用/改进 agent harness 的工程师，他们要的是带源码证据的判断，不是泛泛而谈。

## 项目是什么（先读这一段定重点）

QDA（*QDA: Closed-Loop LLM Quantization Design with Agents*，arXiv:2611.23388v1，2026-11-17；MIT HAN Lab × NVIDIA；Apache-2.0）让一个 **coding agent** 来设计"每个模型 × 每种精度"的量化配方：agent 写配方 → 系统构建并按输出 KL 散度打分 → 结果回到 agent → 下一轮。值得审计的不是量化算法本身，而是它**怎么驾驭一个通用的、可以写任意代码的 coding agent 去做闭环搜索**：裁判与被评 agent 之间的信息隔离、沙箱、GPU 预算、三个 agent 后端（Claude Code / Codex / DeepSeek Harness）的可换性、任务书怎么写。

## 输入（路径均已核实存在；子路径请先 ls 再用；全部只读，禁止任何写操作 / 安装 / 构建 / 测试）

**1. 源码仓**：`/usr-data/data2/repos/agent-repos/humanfia/qda`（HEAD dc39a02，2026-11-20，"ci: pin actions to full commit SHAs"；859 文件 / 693 .py / 70 .md）。根目录：README.md（118 行）、CHANGELOG.md（22 行）、CONTRIBUTING.md（92）、SECURITY.md（8）、THIRD_PARTY_NOTICES.md（143）、CITATION.cff、LICENSE、pyproject.toml、uv.lock、constraints.txt、conftest.py、.python-version、.github/（workflows/ci.yml、ISSUE_TEMPLATE、PULL_REQUEST_TEMPLATE.md）、packages/、docs/、configs/（compare-gptq.yaml、gemma-3-4b-vlm.yaml、quickstart.yaml）、examples/plugins、bench/、tools/（acceptance、check_package_layers.py、check_public_tree.py、gen_docs.py 等）。

三个包，依赖单向 `qda_agent → qda_kl → qda_quant`（`docs/design.md:13`）：
- `packages/qda-quant`：src 178 个 .py / 48,807 行，tests 166 个——量化库本体（格式、kernel plan、Step、Recipe、build 引擎、CLI `qda`）
- `packages/qda-kl`：src 57 个 / 19,646 行，tests 54 个——原模型参照、vLLM 内 top-k KL 打分、评测套件（CLI `qda-kl`）
- `packages/qda-agent`：src 104 个 / 37,789 行，tests 106 个——**审计重点**：搜索循环、沙箱、GPU 调度、agent 的命令、提交检查（CLI `qda-agent`）

`qda-agent/src/qda_agent/` 结构（行数为 wc -l 实测）：
- 顶层：`flow.py`（1,838）、`cand0.py`（709）、`room.py`（322）、`agents.py`（379）、`host.py`（341）、`dsh.py`（308）、`toolsets.py`（252）、`codexlog.py`（242）、`rpc.py`（239）、`budget_source.py`（186）、`commands.py`（122）、`backends.py`（115）、`sandbox_settings.py`（102）、`livecodebench.py`（809）、`livecodebench_sandbox.py`（452）、`evaluate.py`、`api_route.py`、`cli.py`、`doctor.py`、`extensions.py`（19）、`launchers.py`、`run_config.py`、`run_sources.py`、`summary.py`、`progress.py`、`live_state.py`、`workspace.py`、`settings.py`、`probe.py`、`prepare.py`、`sensitivity.py` 等
- `judge/`（17 个 / 9,997 行）：`startup.py`（1,533）、`prune.py`（1,463）、`config.py`（1,121）、`commands.py`（937）、`build_receipt.py`（842）、`host.py`（731）、`final_rules.py`（653）、`jobs.py`（582）、`intake.py`（448）、`gguf_template.py`（442）、`custody.py`（345）、`ledger.py`（298）、`contamination.py`（245）、`freeze.py`（171）、`jobtmp.py`、`cli.py`
- `isolation/`（14 个 .py / 5,811 行 + `levels/` 子包）：`bwrap.py`（1,691）、`wall.py`（1,150）、`cli_signin.py`（558）、`reaper.py`（496）、`__init__.py`（403）、`trusted.py`（327）、`snapshot.py`（245）、`turn_guard.py`（241）、`api.py`（234）、`allocation.py`（132）、`hostnet.py`（123）、`cli_dirs.py`（123）、`devices.py`、`paths.py`
- `sched/`（8 个 / 1,355 行，GPU 调度器 `qsched`）：`queue.py`（490）、`backend.py`（291）、`report.py`、`config.py`、`job.py`、`sandbox.py`、`snapshot.py`、`clock.py`
- `prompt/`：`task.md`（95 行，任务书正文）、`__init__.py`（606）；`wiki/`：`__init__.py`（157）、`cards.toml`（41）、`skill/quant-methods/`（给 agent 的技能卡）；`third_party/livecodebench/`（vendored，含 LICENSE 与 VENDOR.json）
- 测试里与 harness 直接相关的：`test_agent_permission.py`、`test_custody.py`、`test_frozen.py`、`test_flow.py`、`test_bwrap_*.py`、`test_budget_parity.py`、`test_build_receipt.py`、`test_gencheck*.py`、`test_disk_cap.py`、`test_docs.py`

**2. 外部依赖 hmz 的源码（必读，否则隔离层是盲区）**：QDA 钉 `hmz>=0.2.2,<0.3`，`hmz[dsh]` 为 extra（`packages/qda-agent/pyproject.toml`）。hmz = humanfia/**humanize**（"The agent flow system for token maxxing"），一层驾驭多家 coding-agent CLI 的适配器加网络围栏。本机没有安装、GitHub 无独立仓库，已从 PyPI 取 sdist 并校验 sha256：`/usr-data/data2/repos/agent-repos/humanfia/_deps/hmz-0.2.2/`（`src/hmz/` 下 241 个 .py / 146,108 行）。QDA 实际 import 的部分：
- `hmz.coganchor.fence`（1,962 行：`__init__.py` 602、`proxy.py` 442、`wrap.py` 377、`loopback.py` 285、`abroad.py` 256）——QDA 的 `isolation/__init__.py`、`wall.py`、`hostnet.py` 用其 `Fence`、`Proxy`、`enforceable`、`wrapper`、`wrap.PROXIES`
- `hmz.coganchor.homes.Home`（`homes.py` 856 行）、`hmz.runtime.epic`（运行实例，`~/.hmz/epics/<workdir>`）
- `hmz.coganchor.agents`（28,822 行）：`base.py`（6,449）、`claude.py`（1,550，`ClaudeCodeSession`）、`codex.py`（2,587）、`dsh.py`（1,344）、`watchdog.py`（671）、`hooks.py`、`allowance.py`、`tools.py`、`human.py` 等
- `hmz.coganchor.backends`（`backends.py` 5,324 行，`named` 按 CLI 名取后端）、`hmz.coganchor.{fallbacks,settings,prices}`、`hmz.flows`（`Permission`、`PermissionKind`）、`hmz.sdk`（`Hmz`、`Refused`、`Run`）
- hmz 的 `dsh` extra 依赖 `deepseek-harness-sdk>=0.1.5rc1,<0.1.6`

**只读 QDA 用到的 hmz 部分**，不必通读；对 hmz 本身不下完整审计结论，写明"依赖内实现，仅读被调用路径"。

**3. 论文**（用于"论文称 X，源码为 Y"对照；不要审计量化算法细节）：`/usr-data/data2/aiplus/agentic-books/text/qda-2611.23388.md`（19 页，带 `<!-- p.N -->` 页锚）。与 harness 直接相关的位置：§4 方法 p.4-5、§5 The QDA System p.6、附录 C Data, Contamination and the Evaluator 与 D Library, Recipes and Efficiency p.17、**附录 E Agent, Task Statement and Ablation Variants p.17-19（Table 10 是任务书全文，在 p.19；Figure 6/7 在 p.18）**。

**4. 仓内文档**（官方口径，与源码对照）：`docs/` 22 篇——`search.md`（Agent search：Three commands L7 / Budget L49 / Bits per weight L70 / Cards and clusters L92 / The agent L123 / Watch a run L156 / Validate the result L173 / How the search works L192）、`search-config.md`、`design.md`（五概念、Plan then run、"Every fast path keeps a slow reference path and an equivalence test"、插件按名字选、"Ablations are config diffs"）、`extend.md`、`reproduce.md`、`verify.md`、`troubleshooting.md`、`checkpoint-tools.md`、`recipe.md`、`quantize.md`、`formats.md`、`cli.md`、`install.md`、`add-*.md`、`published.md`；README 的 Search / Models / Supported engines 两节；SECURITY.md 全文仅 8 行。

**已有知识产物**：该仓**没有**任何 understand 图谱 / DeepWiki / onboarding 产物。同批已完成的两个审计可读、可交叉引用（它们各自的锚你不必复核，引时写 `(见 deepseek-harness 审计 §x)` 这类形式即可）：`/usr-data/data2/aiplus/agentic-books/audits/deepseek-harness-AUDIT.md`、`/usr-data/data2/aiplus/agentic-books/audits/codex-AUDIT.md`——QDA 的 `dsh` 后端是 DeepSeek Harness 的 SDK 消费方、`codex` 后端是 Codex CLI 的调用方，交叉处写清"QDA 需要对方提供什么"。

**审计框架**：先读 `/usr-data/data2/aiplus/agentic-books/audits/DISPATCH-AUDIT.md`（D1-D14 审计速查表，每维有审计问题与书页证据锚）。

## 产出

写 `/usr-data/data2/aiplus/agentic-books/audits/qda-AUDIT.md`，**先写报告头部（标题+项目画像骨架+五件套各节占位标题）并落盘，再开始深读**，之后每写完一节立即追加写盘（防中断丢稿）。五件套：

1. **项目画像**：一句话定位、架构速览（三包 + hmz 的分层与依赖方向，文字或 mermaid）、技术栈、体量数字、版本与成熟度信号（v0.1.0、CHANGELOG、CI、贡献门槛、发布物）。
2. **优缺点分析**：按 D1-D14 中该项目实际涉及的维度逐条。每条 = 该项目的选择 + 源码锚（`相对路径:行号`，必须打开文件核实行号；hmz 的锚以 `hmz/` 为前缀根）或文档锚 + 判断（优势 / 偏差 / 风险）与理由。**特别查清**：
   - **搜索循环**：`flow.py` / `cand0.py` / `room.py` 里一轮搜索怎么组织（agent 提交 → 构建 → 打分 → 回灌 → 下一轮）；agent 能调哪些命令（`commands.py`、`toolsets.py`、`judge/commands.py`）；候选如何命名、规范化、查重与剪枝（`judge/intake.py`、`judge/prune.py`）；结果以什么形式回到 agent（`wiki/` 卡片？`summary.py`？）；停止条件（预算耗尽、轮数、无提升）在哪判定。
   - **裁判与被评 agent 的信息隔离**（本单第一重点）：论文称打分用的是 agent 永远看不到的推理轨迹——这在源码里靠什么强制？逐个读 `judge/contamination.py`（校准/自生成数据与 held-out 轨迹的去污染）、`custody.py`（产物保管链：能否防 agent 调换已打分的 checkpoint）、`freeze.py`（冻结什么、冻结后谁还能改）、`ledger.py`（账本是否只追加）、`final_rules.py`（最终选配方前过的全部规则）、`build_receipt.py`（构建回执怎么证明 checkpoint 确由该配方构建）。明确回答：**agent 通过它的工具面能不能读到 held-out 数据、打分细节或篡改账本**；每条回答给出工具面定义处的锚与隔离处的锚。
   - **隔离与安全模型**（本单第二重点）：README 称"the search agent runs without asking for approval, and every job it starts runs under your user account"——这句话在源码里对应什么？读 `isolation/bwrap.py`（agent 沙箱与作业沙箱各绑定什么、可写范围）、`isolation/levels/`（有哪几级隔离、默认哪一级、各级差在哪）、`hostnet.py` + hmz `fence/`（网络是放行、代理白名单还是全断；模型 API 流量怎么出去）、`devices.py`（GPU 可见性）、`trusted.py` / `allocation.py` / `snapshot.py`（哪些路径可信、磁盘配额、快照）、`turn_guard.py`（每轮限制什么）、`wall.py`（时间墙）、`reaper.py`（进程树回收）、`cli_signin.py` + `cli_dirs.py`（**agent CLI 的登录凭据如何进入沙箱**：复制哪些配置目录、凭据以什么形态存在、agent 能否读到自己的凭据或别的账号）；`test_agent_permission.py` 测的是什么权限。
   - **GPU 预算与调度**：`sched/` 的队列公平性、GPU 小时怎么计时（`clock.py`：墙钟还是 GPU 时间）、`budget_source.py` 的 bits-per-weight、`test_budget_parity.py` 保的是什么等价性、作业被抢占或超时后的处置；论文的"64 GPU-hours per search""$69 of agent tokens"（p.8）在源码里怎么记账（hmz `prices.py`？`codexlog.py`？）。
   - **agent 后端可换性**：`agents.py` 的后端注册表（claude / codex / dsh）、`dsh.py`（DeepSeek Harness 走 SDK；其中 `OFFICIAL_BASE`、`OFFICIAL_MODEL`、`GATEWAY_MODEL` 常量与协议名——实际调的是什么端点，有没有写死某家模型）、`codexlog.py`（从 Codex 日志里抽什么）、`api_route.py`（把 CLI 的模型请求改道到哪里——**能否把后端指向智谱 coding plan 的 OpenAI 兼容端点**，需要改哪些配置）；换成别的 CLI 要实现什么接口。
   - **任务书与给 agent 的知识**：`prompt/task.md` 全文结构与 `prompt/__init__.py` 的拼装（告诉了 agent 什么、刻意不告诉什么）、`wiki/skill/quant-methods/` 技能卡的组织；与论文附录 E Table 10（p.19）逐段对照，写明差异。
   - **"Plan, then run" 与等价测试纪律**：`docs/design.md` 的这几条在代码里的强制点；`tools/acceptance`、`tools/check_package_layers.py`（依赖方向怎么被 CI 强制）。
   - **held-out 评测与生成代码的沙箱执行**：`livecodebench.py`、`livecodebench_sandbox.py`、vendored `third_party/livecodebench`（许可，见 VENDOR.json）；长生成检查（gencheck）在哪实现、查什么。
   - **可复现性与记录**：`run_config.py`、`run_sources.py`（代码与数据的来源怎么钉）、`judge/ledger.py`、`summary.py`、`progress.py`、`live_state.py`、`rpc.py`（远程监控还是远程控制？）、`host.py`——一次搜索留下什么，能否原样重放。
   - **工程卫生**：693 个 .py 配 326 个测试文件是否属实（各包分开数）、CI 覆盖什么（`.github/workflows/ci.yml`）、CHANGELOG 的粒度、SECURITY.md 8 行是否与"agent 免审批跑在用户账号下"的风险相称。
   - **论文与源码的版本差**：至少对照附录 C/E 与 §5 的声明各 2 条，写明"论文称 X，当前源码为 Y（锚）"。
3. **适合 / 不适合场景**：从架构选择反查，明确写"用它做 X 好 / 做 Y 不好"及原因——例如：拿它当"用 coding agent 做闭环搜索"的 harness 范式参考（换成别的搜索域）、复用其 judge / isolation / sched 骨架、在智谱 coding plan 的模型上跑它的搜索、单机个人使用、多用户或多机共享 GPU、合规受限环境（依赖 bwrap 与用户凭据）——以你查到的事实为准，不要套模板。
4. **可行性评估**：分别给三个判断——直接采用 / 作为库或子模块集成 / 仅作学习参考——各配条件与风险清单（安全：免审批 + 用户账号 + 凭据注入；维护活跃度与 bus factor：作者集中度、发布仅一周；许可：Apache-2.0 与 vendored 代码；依赖重量：hmz 0.2.x 钉窄版本、torch / vLLM / 特定 GPU；版本稳定性：v0.1.0；文档与源码一致性；外部依赖 hmz 本身只在 PyPI 发布、无公开仓这一点的影响）。
5. **改进方案**：P0 / P1 / P2 排序，每项 = 问题（带锚）+ 具体改法 + 预期收益 + 可能的副作用。P0 优先留给隔离与凭据类问题。

结尾附一张**横向对比速查表**（D1-D14 每维一行：该项目的选择一句话 + 关键锚），后续要与 deepseek-harness、openai/codex、badlogic/pi-mono 三份审计做横向对比，此表格式要干净。

## 纪律（硬性）

- **一切论断带锚**：源码 `路径:行号`（打开文件核实，禁止凭记忆或凭文档猜行号；同一条目内首次给全路径，后续续引可用短名）；书页用 `(书名 p.N)`，取自 DISPATCH-AUDIT.md 速查表，不要自行新增书页引用；论文页用 `(论文 p.N)`，取自上面的章节页码表。
- **文档与源码对照**：docs / README / 论文里的任何机制描述在写入报告前都要回源码核实；发现不一致处，明确写"文档（或论文）称 X，当前源码为 Y（锚）"——这类版本差本身就是审计发现。
- **读不到的就如实标注**"未核实/未覆盖"，分析空白不等于可以编造。hmz 只读被 QDA 调用的路径，未读部分列进未覆盖项。
- **磁盘让路**：不要对三个包或 hmz 做全树递归 grep；grep 一律带具体子路径（如 `packages/qda-agent/src/qda_agent/judge`）；列目录限定深度；重命令前加 `ionice -c3`。
- 不联网、不安装、不构建、不跑测试；不修改源码仓、hmz 目录与任何既有文件；不调用任何外部大模型 API。
- 中文写作，术语与标识符保留英文。**篇幅：正文（不计空格、剔除代码锚）8000-15000 字，本单输入三份可到 18000**，以证据密度为准，不注水。
- 遇限流报错（429/1302/1305）sleep 60 秒后重试；恢复后先查盘上已写到哪一节，从断点续写。

## 回执

完成后报告：五件套各节字数（总字符与剔除代码锚的正文口径分开报）/ 源码锚总数（qda 与 hmz 分开）与抽验方式 / 文档及论文与源码的版本差条数 / 信息隔离三问的答案各一句（agent 能否读 held-out 数据、能否读打分细节、能否改账本）/ 最关键的 3 个优点与 3 个缺点（各一句）/ 未覆盖项清单。

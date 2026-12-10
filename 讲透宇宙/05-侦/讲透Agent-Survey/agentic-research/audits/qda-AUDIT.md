# humanfia/qda 系统架构审计报告

> **审计对象**：QDA（*QDA: Closed-Loop LLM Quantization Design with Agents*，arXiv:2611.23388v1），本地仓 `/usr-data/data2/repos/agent-repos/humanfia/qda`，HEAD `dc39a02`（2026-11-20，"ci: pin actions to full commit SHAs"）；外部依赖 hmz 取自 PyPI sdist `humanfia/_deps/hmz-0.2.2/`（**依赖内实现，仅读被 QDA 调用的路径，不对 hmz 本身下完整审计结论**）。审计日期 2026-11-26。
> **框架与锚点**：D1–D14 取自 `audits/DISPATCH-AUDIT.md`；`路径:行号` 为源码、配置或文档，本次逐条打开核实（qda 锚以仓根为基准，`packages/qda-agent/src/qda_agent/` 简写为 `qda_agent/`；hmz 锚以 `hmz/` 为前缀根，即 sdist 的 `src/hmz/`）；`(书名 p.N)` 只取自速查表；`(论文 p.N)` 取自 `agentic-books/text/qda-2611.23388.md` 的页锚。
> **方法与限制**：全程只读；不联网、不安装、不构建、不跑测试；读不到的如实标"未核实/未覆盖"（见 §4.6）。量化算法本身不在审计范围。
> **写作状态（断点续写用）**：见 §0 的表。

## 0. 写作进度

| 节 | 状态 |
|---|---|
| 1 项目画像 | 已写 |
| 2 优缺点分析 | 已写（2.1–2.13） |
| 3 适合 / 不适合场景 | 已写 |
| 4 可行性评估 | 已写（4.1–4.6，含未核实与未覆盖） |
| 5 改进方案 | 已写（P0 四项、P1 六项、P2 五项） |
| 附 横向对比速查表 | 已写 |

## 1. 项目画像

### 1.1 一句话定位

QDA 是一套**研究型 agent harness**：让一个通用 coding agent 在固定 GPU 预算内无人值守地闭环搜索 LLM 量化配方。agent 在无 GPU、无网络的沙箱里写配方和脚本，所有 GPU 作业经几个动词交给宿主的单一队列；judge 在沙箱外用隐藏参考数据打分，只回传 KL 概览（论文 p.6 §5、p.7 §5.3；`packages/qda-agent/src/qda_agent/judge/commands.py:937`）。它不是通用 agent 框架，而是把"judge 与 agent 的信息隔离、沙箱、GPU 调度"三件事做成可审计外壳的封闭流程；量化库 `qda_quant` 与评测器 `qda_kl` 是它守护的对象，不在本审计范围内。

### 1.2 分层架构

```mermaid
flowchart LR
  subgraph HOST["宿主侧（沙箱外，judge）"]
    Q["qsched 单队列"]
    JH["JudgeHost：RPC 服务 + 账本"]
    FR["final_rules：handin → 候选0兜底"]
  end
  subgraph TURN["agent 回合（hmz 驱动 CLI；有墙时在 bwrap 内）"]
    AG["claude / codex / dsh"]
    BIN["bin/ 命令客户端 qda-rpc"]
    WS["work/：notes、scripts、配方"]
  end
  subgraph JOB["agent 的 GPU 作业（默认裸进程；sandbox/strict 下在 bwrap）"]
    BLD["qda build / qsched 脚本"]
  end
  subgraph JJOB["judge 的作业（宿主上，持卡）"]
    KL["kl：冻结副本 → KL"]
    GC["gencheck：长生成计数"]
  end
  AG --> WS
  AG --> BIN
  BIN -- "rpc.sock：一行 JSON" --> JH
  JH --> Q
  Q --> BLD
  Q --> KL
  Q --> GC
  KL -- "仅总/分域/人写文本 KL" --> JH
  GC -- "仅计数" --> JH
  JH -- "状态行与读数" --> BIN
  JH --> FR
```

三包单向依赖 `qda_agent → qda_kl → qda_quant`（`docs/design.md:13`），由 CI 里的 AST 检查强制，函数内 import 也查（`tools/check_package_layers.py:7`、`.github/workflows/ci.yml:30`）；包职责见 `docs/design.md:9-11`。外部唯一的 harness 依赖是 hmz（Humanize）0.2.x：`hmz>=0.2.2,<0.3`（`packages/qda-agent/pyproject.toml:11`），由它驱动 CLI 进程、提供围栏（fence）和预算。

### 1.3 技术栈

- Python ≥3.12（`pyproject.toml:4`）；pydantic 配置模型 + 命名注册表插件（入口点 `qda.plugins`，`packages/qda-agent/pyproject.toml:31-32`）；仅 Linux + NVIDIA（`CHANGELOG.md:5`）。
- GPU 栈钉死：torch 2.14.0、transformers 5.20.2、vLLM 0.33.0（`CHANGELOG.md:5`）；vLLM 与 llm-compressor 不能同环境（`pyproject.toml:28-42`）。
- 沙箱：bubblewrap ≥0.10.0（`qda_agent/isolation/bwrap.py:51-58`）加 hmz 的 Landlock/seccomp 围栏（`hmz/coganchor/fence/__init__.py:1-37`）。
- agent 后端：Claude Code、Codex、DeepSeek Harness 三个 CLI，全部经 hmz 驱动；没有 MCP，工具就是装进沙箱 `bin/` 的命令行客户端（`qda_agent/commands.py:1-26`）。

### 1.4 体量

- 仓库追踪 859 个文件（.py 693、.md 70）；主干只有 2 个提交（`3ddb239`、`dc39a02`，同在 2026-11-20），tag `v0.1.0`。
- 三包源码与测试同量级（不含 `third_party`/`_vendor`，测试只数 `test_*.py`）：qda-quant 源码 173 文件 / 48,016 行、测试 154 / 40,085；qda-kl 50 / 14,203、51 / 12,056；qda-agent 96 / 36,915、99 / 39,361。
- harness 内单文件偏大：`qda_agent/prepare.py` 2327 行、`qda_agent/flow.py` 1838 行、`qda_agent/isolation/bwrap.py` 1691 行、`qda_agent/judge/startup.py` 1533 行、`qda_agent/judge/prune.py` 1463 行。

### 1.5 成熟度信号

- 版本 v0.1.0，CHANGELOG 只有一条（`CHANGELOG.md:3`），并列出 0.1.0 的不支持项（`CHANGELOG.md:18-22`）。
- CI 六个 job：docs、lint、typecheck、test、test-py311、test-py313（`.github/workflows/ci.yml:14,24,39,51,79,98`）；沙箱测试在 CI 里装 bubblewrap 并放开非特权用户命名空间（`ci.yml:59-62`）。**没有 GPU job**：GPU 路径靠标记 `gpu`/`slow` 的测试，而默认 pytest 就排除它们（`pyproject.toml:72-74`）。
- 端到端验收走包外脚本 `tools/acceptance/accept.py` 的 A1–A5 五项（`tools/acceptance/README.md:26-30`），自述"not part of the package"（同文第 5 行）。
- `SECURITY.md` 共 8 行，只有漏洞上报流程（`SECURITY.md:3-8`），没有威胁模型。
- 论文与代码同月发布；README 明确警告 agent 免审批、作业以用户账号运行（`README.md:65`）。

## 2. 优缺点分析（按 D1-D14）

命中的维度：D1、D3、D4、D5、D6、D8、D10、D11、D12、D13、D14；弱命中 D2、D9；不命中 D7（§2.12）。每条给出选择、锚点与判断；文档或论文与源码不一致处集中在 §2.13。

### 2.1 D1 定位边界：封闭流程里的开放搜索

- **选择**：任务被硬约束成"在格式菜单和 bpw 预算内做出一个 checkpoint"，菜单与预算由 judge 配置渲染进任务书（`qda_agent/prompt/task.md:53`、`qda_agent/prompt/__init__.py:236-255`）；评测集与参考轨迹不在工作区（`prompt/task.md:93-95`）。数值计算全部下沉到库和 GPU 作业，agent 只做配方组合、写脚本、读读数；不可行的组合在 `plan` 阶段、碰 GPU 之前就被拒（`docs/design.md:29-31`）。
- **优势**：流程封闭（动词、预算、截止、提交规则由 harness 定）而搜索开放（配方空间任意）。"事前筛掉不适合 agent 的任务"这一问书中无专文（速查表勘误：retail p.322 是传统系统与 agentic 系统的对照表，不是专讲过滤的段落）；就 QDA 而言，不适合作业的过滤发生在计划期——`plan` 先拒绝不可行组合——而不是事后。
- **风险**：harness 与量化任务强耦合——bpw 规则、格式检查、KL 评测都是专用代码。换任务（超参搜索、编译优化等）要重写 judge 与工具面，不是配置级复用。

### 2.2 D3 Loop/Harness：搜索循环、停止条件与反馈

- **循环**：整个搜索只有一条 goal 指令，由 flow 反复重发；agent 醒来先读 `notes/` 和 `kl list` 续跑（`prompt/__init__.py:45-69`）。主线是 `prepare`（写 TASK.md、CLOCK.md、manifest，`qda_agent/flow.py:340-435`）→ `gate`（`flow.py:847-876`）→ `_search` 循环（`flow.py:879-1176`）→ `completed`（`flow.py:1286-1289`）→ `_end_report`（`flow.py:1703-1818`）。没有规划器，也没有多 agent 编排。
- **停止条件**：只有 GPU 截止时间是正常结束（`completed()` 仅在 `end_kind == DEADLINE` 时为真，`flow.py:1286-1289`；回合预算 `Budget(duration=left, graceful=False)`，`flow.py:996-997`）。其余都是提前收尾：外部 stop、墙拒绝、FATAL 类（`flow.py:113-133`）、watchdog 连续停顿 3 次（`flow.py:139`）、API 连续失败 600 s 触发 finalize（`flow.py:149`、`flow.py:1065-1086`）。**没有"无改进即停"**，预算花完为止。截止后 agent 的作业被取消，judge 已排队的检查继续跑完（`qda_agent/judge/host.py:393-401`，宽限 `judge_grace_s` 900 s，`qda_agent/sched/config.py:106`）。
- **同步原语**：agent 用 `qsched wait` 阻塞等待，单次上限 590 s（`qda_agent/judge/commands.py:721`）。
- **反馈与记忆（D5）**：judge 只回读数行（§2.5）；agent 的 `notes/` 是唯一的跨回合记忆，harness 不做摘要或压缩。结果回到 agent 只有两条通道：命令输出里的读数行，和它自己写进 `notes/` 的东西；`wiki/` 卡片是静态的方法知识，`summary.py` 是面向人的收尾卡片（`qda_agent/summary.py:1-18`），都不是搜索结果的回灌。论文称 12 次搜索没有一次写满上下文（论文 p.17），所以源码没有上下文管理，写满后的行为交给 CLI。论文称 supervisor "checks and logs every tool call"（论文 p.7），当前源码里 `supervise` 钩子只记录不拦截（`flow.py:915-917`）。
- **判断**：循环极简、状态全部外置到文件（`notes/`、`flow.jsonl`、账本），可观测性好。代价是"预算必花完"、无质量早停，上下文压力整体外推给 CLI——building p.88-89/p.410 讲 harness 优先承担出错修复，这里 harness 承担的是调度与记账，不承担上下文修复（循环结构的对照见 deepseek-harness 审计 D3 节）。

### 2.3 D4 工具层：工具面与任务书

- **工具面**：没有 MCP。工具是装进沙箱 `bin/` 的一个 `qda-rpc` 客户端加同名链接（`qda_agent/commands.py:1-26`），每次调用经 unix socket 向宿主发一行 JSON（`qda_agent/rpc.py:6-7`）。可用动词 = `judge.commands`（默认四个，`qda_agent/judge/config.py:997`）加工具集各组件声明的命令与子命令（`qda_agent/toolsets.py:100-134`），白名单外的动词被拒（`judge/host.py:626-627`）。默认工具集 14 个组件（`toolsets.py:231-238`）：`qda build|plan`、`bpw`、`kl list|show`、`gencheck list|show`、`qsched`（add/list/log/cancel/show/eta/status/usage/wait）、`handin`，以及不带命令的 `wiki`（skill）、`fisher`、`probe`、`data`、`serve`、`baselines`、`views`、`source`。组件增删是配置里的一行（`qda_agent/components/__init__.py:17-21`）。
- **成本**：工具说明以 `--help` 文本存在，不预载进上下文（`prompt/__init__.py:361-367`）；方法知识放在 skill（26 张机制卡、10 个现象页，`qda_agent/wiki/skill/quant-methods/SKILL.md:8`），按需读取。与"skill 比 MCP 预载省上下文"（claude-code p.138/140/301-302）同向。
- **任务书与论文 Table 10（论文 p.19）逐段对照**：段落结构一致（Goal / Clock / KL / 长生成 / Data / Tools / Prior / Format / Submission / Notes / Scope），但措辞从"写给量化专家的执行指令"变成了可配置模板。
  - Goal：论文"nothing measurable in the workspace is that evaluation"保留（`prompt/task.md:1-8`）。
  - Clock：论文给固定资源，源码按配置渲染卡数与截止时间，并多了"Nobody will message you during the search"（`prompt/task.md:11-13`）。
  - KL：论文有 `kl log` 与 `kl sens`，源码组件只有 `kl list` / `kl show ID`（`components/__init__.py:256-258`）。
  - 长生成：论文要求提交前对四个域的 top checkpoint 跑检查，源码改成建议并声明不强制（`prompt/task.md:26-30`、`prompt/task.md:62-64`）。
  - Data：论文写明"No build data may contain an evaluation item or a text of the reference traces"，源码 Data 段没有这句，只在 Scope 段写"不要找评测题"（`prompt/task.md:32-38`、`prompt/task.md:93-95`）。
  - Format：论文禁止按模块选位宽，源码明确允许（`prompt/task.md:53`）。
  - Submission：论文是 `handin submit`，源码是 `handin DIR [DIR...]` 且后一次替换前一次（`prompt/task.md:60`）；"必须由队列里的作业写出"变成可选的收据策略（`prompt/task.md:73-74`）。
- **优势**：工具面小、白名单明确、每个动词都是薄客户端，易审计；任务书模板化让消融成为配置 diff（`docs/design.md:53`）。
- **风险**：论文里的 harness 与发布版 harness 不是同一份指令，复现论文数字时要意识到这点；论文里几条防 Goodhart 的硬要求在源码里变成了建议或默认关闭的开关。

### 2.4 D6 规划分解：Plan, then run 与等价测试纪律

- **选择**：`qda build` 先把 model × recipe × format × target 编译成计划，所有拒绝发生在碰 GPU 之前（`docs/design.md:27-35`）；每条快路径保留慢参考路径和等价测试（`docs/design.md:40`）；bpw 分母的两份实现由跨包测试钉住相等（`packages/qda-agent/tests/test_budget_parity.py:1-12`）；包分层由 CI 的 AST 检查守住（`tools/check_package_layers.py:7-30`）。
- **优势**：验证工程做进了开发流程（sdlc p.22/p.48）。对 agent 的意义是：`plan` 是免费的事前校验，能在排队前过滤无效配方。
- **风险**："Plan, then run"只约束构建，不约束搜索策略；任务书没有"先写计划再执行"的条款（对照 codex-cli p.801 的 summarize-before-implementing）。

### 2.5 D8 安全（第一重点）：judge 与 agent 的信息隔离

**机制盘点。** ① 工具面白名单（§2.3）。② 交接（hand-in）时宿主从不解析 agent 给的目录，而是在 bwrap 里拷出副本再检查（`qda_agent/judge/intake.py:1-5`、`judge/intake.py:153-172`；拷贝实现的原则是"宿主从不跟随 agent 控制的路径"，`qda_agent/isolation/snapshot.py:1-9`），拒绝基线路径、工作区外路径和共享硬链接（`judge/intake.py:73-85`），副本封成只读并按摘要去重（`judge/intake.py:199-207`、`qda_agent/judge/freeze.py:146-156`）。③ 污染检查：对可读文件做 20 词滑窗匹配，无空格文字另用 32 字符窗口，命中 sha256 守卫文件即停（`qda_agent/judge/contamination.py:49-66`）；开搜前扫一遍 manifest 列出的可读输入（`flow.py:776-779`），交接时再扫副本（`judge/intake.py:226-228`）。④ 校准集对 KL 提示词做并集过滤，没有 holdout 参考就不允许开搜（`judge/config.py:446-449`）；暴露给沙箱的索引只有 sha256（`judge/host.py:213-219`）。⑤ judge 用自己那份只读代码（`judge/host.py:375-377`），不从 agent 工作区导入（`judge/build_receipt.py:60-71`）；agent 可改的 `source` 副本 judge 从不导入（`components/__init__.py:701-706`）。⑥ 配置里每个路径与命令按"agent 可读 / judge 读 / judge 执行 / 墙隐藏"分类检查，落在 run 目录内或被 agent 可写目录覆盖的 judge 侧路径被拒（`qda_agent/run_sources.py:1-30`、`run_sources.py:171`）。

**三问三答。**

1. **agent 通过工具面能否读到 held-out 数据？——sandbox/strict 级读不到；默认的 none 级读得到。** 工具面上没有这种动词：六个命令都不返回提示词或参考轨迹，`kl` 与 `gencheck` 只回汇总读数（`judge/ledger.py:178-203`），gencheck 的文本"留在 judge 手里"（`components/__init__.py:267-278`）。文件面则取决于级别。sandbox/strict 下，agent 作业的 bwrap 不挂 run 目录的 `judge/`、参考数据和 `$HOME`（`qda_agent/isolation/bwrap.py:1-25`），agent 回合在空根里只挂围栏允许的路径（`qda_agent/isolation/wall.py:717-719`）；KL 参考、holdout 提示词、长生成提示集被列为 judge 的私有输入（`qda_agent/run_sources.py:674-684`），任何一个落在 agent 作业会读的路径下，配置校验时就拒绝（`qda_agent/run_config.py:590-593`、`run_sources.py:700-708`），judge 启动、绑定路径定下来之后再查一遍（`qda_agent/judge/startup.py:777`）。none 级（产品默认，`qda_agent/run_config.py:232`、`run_config.py:480-482`）下，作业是继承整个环境的裸进程（`qda_agent/isolation/levels/none.py:111-122`；`qda_agent/sched/config.py:35-38` 原话"it can read the judge's files"），agent 回合也不进 bwrap（`wall.py:734-744`），`judge.kl_holdout_ref` 指向的文件对 agent 可读，剩下的防线只有 TASK.md 里的一句话（`prompt/task.md:93-95`）和事后摘要检测。
2. **能否读到打分细节？——读不到，且与级别无关。** 宿主只渲染 `metric_line()` 与 `gen_line()`：KL 总值、分域、人写文本；长生成只有 n/cut/loops/mean_tokens 四个计数（`judge/ledger.py:34`、`judge/ledger.py:178-203`）；原因文本里的宿主路径被替换并截到 300 字符（`judge/ledger.py:48-50`）；队列状态只透露"judge jobs pending: N"（`judge/commands.py:836`）；agent 只能看自己 origin 的作业日志（`judge/commands.py:805-821`）。没有逐提示词读数，没有生成文本。固有信道仍在：agent 可以对任意多个候选调 `kl`，在隐藏提示上做黑盒差分，次数只受 GPU 预算约束；论文用噪声带 σ 说明其分辨力有限（论文 p.5）。
3. **能否篡改账本？——改不了本轮裁决，能改事后审计记录（none 级）。** 没有写账本的动词；账本只由宿主进程追加（`judge/host.py:676-683`），终选读的是内存里的 `host.entries` 而非账本文件（`judge/host.py:685-700`）；已有账本的 run 目录拒绝复用（`judge/host.py:99-100`）。但 `judge/ledger.jsonl` 不在受信摘要清单里（`qda_agent/isolation/trusted.py:177-207`，不摘整个目录的理由见 `trusted.py:256-262`），none 级下它对 agent 可写，改了不会被发现；judge 的代码、参考数据和评分器在 none 级只有摘要检测，大文件只看大小和修改时间（`trusted.py:27-30`）。

**优势。** 隔离是按"judge 永不信任 agent 给的路径"系统化设计的：副本隔离、白名单动词、读数最小化、路径分类检查互相咬合，而不是一句系统提示。这正是"prompt 不是安全边界，强制要放在基础设施层"（security p.27、building p.359-361）的落地，且比 Codex 的审批式沙箱更贴近无人值守场景（见 codex 审计 §2.5）。

**风险与缺口。**

- **默认不设防。** 上面整套强制只在 sandbox/strict 生效，而产品默认是 none，README 与文档都以警告代替默认保护（`README.md:65`、`docs/search.md:145-147`）。Lethal Trifecta 里的"数据外带"（security p.42-43）在 none 级没有任何网络限制。
- **收据链默认关闭。** `require_build_receipt=False`、`custody_dir=None`（`judge/config.py:488`、`judge/config.py:492`），任务书因此渲染成"Build-receipt policy: disabled"（`prompt/__init__.py:298`）。打开后才有可信解释器、空根构建、0o700 custody、`tree_sha256` 收据和交接时的摘要匹配（`judge/build_receipt.py:128-130`、`judge/build_receipt.py:548-604`、`judge/build_receipt.py:720-761`）。也就是说论文里"提交的 checkpoint 必须由队列作业写出"这条硬约束，在发布版默认配置下没有强制。
- **污染检查跳过大文件。** `.safetensors` 和超过 64 MiB 的文件不扫（`judge/contamination.py:50`、`judge/contamination.py:142-149`），与论文"每个可读文件都扫"的说法有出入（§2.13）。
- **`serve` 是宿主执行面。** 候选的 `serve` 段会在宿主上、沙箱之外生效，只放行 `qda build` 自己会写的键值（`judge/intake.py:392-418`；白名单由计划表枚举，`packages/qda-quant/src/qda_quant/output/serve_policy.py:1-12`、`serve_policy.py:41-82`）。

### 2.6 D8 安全（第二重点）：隔离与安全模型与凭据入口

**两级模型。** `none` 是产品默认；`sandbox` 与 `strict` 在当前源码里解析到同一个实现（`qda_agent/isolation/api.py:197-219`），strict 只多一件事——`pid: shared` 时要求节点独占的预检（`qda_agent/isolation/levels/strict.py:34-48`、`qda_agent/isolation/allocation.py:1-13`）。judge 自己的作业在任何级别都跑在宿主上（`qda_agent/sched/queue.py:420-421`），只有 agent 的作业走 `Isolation.job`（`sched/queue.py:422-434`）。

**第一层：agent 作业的 bwrap。** `--die-with-parent`、独立网络/pid/IPC 命名空间、新 session；系统与 Python 环境只读，只有工作目录可写，GPU 设备节点只给作业那张卡（`qda_agent/isolation/bwrap.py:1-25`、`bwrap.py:1201-1252`）；环境是完整的 `--clearenv` 加 `--setenv`，不继承宿主变量（`bwrap.py:1166`、`bwrap.py:1249`、`bwrap.py:1552-1564`）。卡的编号、UUID 与设备节点的映射在 `qda_agent/isolation/devices.py:1-7`，三个级别共用。要求 bubblewrap ≥0.10.0 以用 fd 绑定，规避 CVE-2024-42472（`bwrap.py:51-58`）；作业目录用不跟随链接的固定 fd 传入（`judge/commands.py:493-519`）；隐藏路径若仍露出宿主对象，作业开始前就拒绝（`bwrap.py:693-729`）。

**第二层：agent 回合的墙加 hmz 围栏。** 回合跑在空根 tmpfs 里——理由写得很到位：只读的宿主根目录仍能 `connect()` 到机器上任何一个路径型 unix socket（`wall.py:115-120`）。网络靠 `--unshare-net`，唯一出口是一个只读绑入的 unix socket，接到宿主侧 hmz 的 `Proxy`，只放行该回合 `Fence.hosts`（`wall.py:1-10`、`wall.py:873-879`、`qda_agent/isolation/hostnet.py:50-92`）；墙内的 hmz 围栏只管文件系统（`wall.py:712-715`），权限是 `local=ALL, user=NONE, system=NONE, online=NONE`（`qda_agent/isolation/__init__.py:144-149`）。home 只按安装树白名单绑回（`wall.py:366-390`）；flow 的 hook 端点只读绑入，agent 无法抹掉或伪造自己的工具日志（`wall.py:845-849`）；挂载点只来自 manifest（`wall.py:887`），并在启动前验证隐藏路径确实不可见（`wall.py:950-951`）。

**进程清理。** 每个作业的最外层都是一个 child subreaper，结束时 TERM 再 KILL（`qda_agent/isolation/reaper.py:1-20`）；`pid: shared` 下回合另配 `turn_guard`，防止 agent 留下的进程跨回合存活（`qda_agent/isolation/turn_guard.py:1-20`）。

**围栏的边界。** hmz 自己写明：内核太旧或没开 Landlock 的主机"enforce nothing"，且 Landlock 管不到连接 unix socket（`hmz/coganchor/fence/__init__.py:20-27`）。QDA 用空根回应了后者，围栏可执行性在 sandbox/strict 由 `hold_problem` 预检（`isolation/__init__.py:189-230`）；在 none 级直接返回 None（`isolation/__init__.py:206-207`）。

**凭据入口。**

- 每个 run 一个私有配置目录 `<run_dir>/cli/<name>` 和 live 目录 `<run_dir>/live/<name>`（`qda_agent/isolation/cli_dirs.py:85-108`）。目的写得很清楚：不让 agent 往用户配置目录里植入 `CLAUDE.md`、`commands/`、`AGENTS.md` 这类会被用户后续会话加载的东西，也不让它看到别的会话记录（`qda_agent/isolation/cli_signin.py:450-469`）。用户自己的 CLI 状态有墙时全部隐藏（`wall.py:93-97`）。这是很扎实的一条安全设计。
- 但凭据本身在**每一级**都进入 agent 回合。token 变量留在环境里：claude 的 `ANTHROPIC_API_KEY`/`ANTHROPIC_AUTH_TOKEN`/`CLAUDE_CODE_OAUTH_TOKEN`、codex 的 `OPENAI_API_KEY`/`CODEX_API_KEY`、dsh 的 `DEEPSEEK_API_KEY`（`cli_dirs.py:19-47`、`cli_signin.py:87-94`）；墙只清 `CLAUDE_CODE_*` 前缀的继承变量（`wall.py:279-295`）。文件登录在 none 级是指向用户原文件的符号链接，由 CLI 原地刷新（`cli_signin.py:374-375`、`cli_signin.py:534-535`）；有墙时只把这一个文件只读绑进空 tmpfs（`cli_signin.py:528-533`、`wall.py:779-802`）。文档原话："The run passes the token to the agent at every isolation level"（`docs/search-config.md:129`）。
- 外带通道：none 级无网络限制；有墙时只通模型 API 主机加 `endpoint` 指向的主机（`hmz/coganchor/backends.py:4916-4963`）。所以墙内的 token 原则上只能发回模型 API 自己，除非端点本身是第三方网关。
- Codex 特例：`codex app-server` 只认 `auth.json` 且不读 `OPENAI_BASE_URL`，QDA 于是替它写一个 `qda-openai` provider，用 `env_key` 从环境取 key、`wire_api = "responses"`（`cli_signin.py:120-147`）。

**测试。** `test_agent_permission.py` 钉住"三个级别 × 两种 sandbox 设置下回合权限恒等于 sandbox 设置给的值"（`packages/qda-agent/tests/test_agent_permission.py:1-8`、`test_agent_permission.py:44`）：选级别改的是墙，不是权限声明。

**判断。** 优势：sandbox/strict 是"命名空间 + Landlock"两层、最小挂载、隐藏路径自检、origin 隔离的队列、彻底的进程回收，工程质量高于多数研究型 harness；凭据目录私有化解决了 agent 污染用户会话这一常被忽略的问题（见 deepseek-harness 审计 D8 节的对照）。风险：这一切默认关闭；凭据始终在 agent 进程可达范围内，安全性依赖"网络出口只有模型 API"和"模型 API 值得信任"两个前提；`SECURITY.md` 没有威胁模型来交代这些前提。

### 2.7 D13 部署运维：GPU 预算、调度与成本记账

- **GPU 预算是墙钟折算，不是用量计量。** `budget_gpu_hours × 3600 ÷ 卡数 = wall_s`（`qda_agent/run_config.py:674-676`），回合预算是 `wall_s` 加排空窗口再加 600 s（`qda_agent/backends.py:94`）。这就是时间墙的全部；`isolation/wall.py` 不是时间墙，而是 agent 回合的 bwrap 墙（§2.6）。发货配置默认 4 GPU 小时、单卡（`configs/search.yaml:7-8`）；论文的 64 GPU 小时是 8 张 GH200 × 8 小时（论文 p.7），16 张 GB300 约 6.5 小时（论文 p.8），在源码里只是两个配置值。截止后不再启动任何作业（`qda_agent/sched/queue.py:472-475`），卡闲置也计入预算。没有抢占，只有截止时的取消；作业被杀时给 10 s 宽限（`qda_agent/sched/config.py:49`、`qda_agent/isolation/reaper.py:50`）。磁盘另有空闲下限与 run 目录上限（`judge/prune.py:29-38`），空闲空间只在一处量（`qda_agent/room.py:1-9`）。
- **调度。** 单一进程内的优先级队列 `qsched`，注册表里只有它（`qda_agent/sched/config.py:63-68`）；评分与检查优先于构建（`qda_agent/sched/job.py:13-25`、`sched/config.py:54`）。作业后端只有 `LocalBackend`，另有测试用的 `FakeBackend`（`qda_agent/sched/backend.py:107-160`、`sched/backend.py:212-291`）；没有 Slurm 或多节点队列，Slurm 只在独占节点预检里被识别（`qda_agent/isolation/allocation.py:1-13`），launcher 只有 local（`qda_agent/launchers.py:1-43`）。用量口径是 `qsched usage`：allocated、按 origin 与 kind 分的租用、idle（`qda_agent/sched/report.py:111-137`）。论文 Figure 7 的 failed、生成检查、other 三分（论文 p.18）与这套键不同口径，出图脚本本次未找到，未核实。
- **bpw 预算是另一件事。** 每种格式的默认值写在 `qda_agent/budget_source.py:27`，也可以 candidate0 或 HF 仓的实测值为准（`budget_source.py:1-16`）；`kl` 的回复尾部带 `budget X bpw (inside|over)`（`qda_agent/judge/commands.py:617-621`）。
- **agent token 成本。** `agent.cost_usd` 交给 hmz 的 Budget，默认 None 即不限（`qda_agent/agents.py:339`），发货配置是 400（`configs/search.yaml:24`）。单价取自 hmz 内置的 OpenLLMPrices 快照（`hmz/coganchor/prices.py:62`）；价目表里没有的模型 `cost()` 返回 None，报表只显示 token（`hmz/coganchor/prices.py:222-258`）。END-REPORT 记 API spend、输出 token 与回合时长（`qda_agent/flow.py:1783-1790`）。论文的"$19–75"与"$69 of agent tokens"（论文 p.7、p.8）因此是牌价名义值，不是实付。
- **判断**：预算、截止、宽限、清理集中在一处，agent 手里没有卡，这是它最值得抄的部分。短处是单机单进程，宿主一死全停；成本上限依赖一张可能过期或缺项的牌价表。building p.313-318 讲的重试四要素、熔断三态与 Saga，这里只有 hmz 的回合重试（`agents.py:336-337`）和截止后的排空，没有熔断，也没有跨节点的长事务（见 deepseek-harness 审计 D13 节）。

### 2.8 D12 框架选择：agent 后端可换性与 hmz 依赖

- **选择**：agent 驱动整体外包给 hmz（Humanize）。QDA 只定义 `Backend` 基类——hmz 的 agent spec、CLI 名、可选的进程内 driver（`qda_agent/agents.py:132-172`）；内置 claude、codex、dsh 三个后端（`agents.py:223-238`、`agents.py:241-308`），经 `qda.plugins` 入口注册（`packages/qda-agent/pyproject.toml:31-32`），切换是一行配置（`docs/design.md:53`）。依赖钉在 `hmz>=0.2.2,<0.3`（`packages/qda-agent/pyproject.toml:11`）。
- **换一个 CLI 要实现什么**：① hmz 认识它，否则没有 API 主机，预检无答案（`qda_agent/api_route.py:45-52`）；② 在 `isolation.CLI_CONFIG` 里有登录文件与 token 变量（`qda_agent/isolation/cli_dirs.py:19-47`），否则端点变量不被清理（`flow.py:1310-1311`）、配置目录不私有化，插件后端保持"今天的无约束行为"（`qda_agent/isolation/cli_signin.py:487-489`）；③ 在 `INSTALLS` 里有安装树，墙才肯跑它（`qda_agent/isolation/wall.py:366-390`、`wall.py:393-407`）；④ 注册进 `BACKENDS`；⑤ 工具调用要能被 `pre_tool_use` 钩子看到。Codex 不满足第 ⑤ 条：它的调用绕过钩子，只能事后从它自己的会话日志回收（`qda_agent/codexlog.py:1-10`、`agents.py:73-79`），所以"supervisor 记录每次工具调用"对 Codex 是事后补录（对照 codex 审计 §2.12 的 app-server 协议）。
- **QDA 需要对方提供什么**：dsh 侧要解释器里可 import 的 `deepseek_harness` 与 `deepseek_harness_runtime`，后者是 site-packages 里的一个可执行 runtime（`agents.py:259`、`wall.py:386-389`）；SDK 只开会话、从不恢复会话，一个回合之后不能再下第二条指令（`agents.py:253-255`）；密钥由 hmz 在宿主读取后交给 runtime，没有可挂载的登录文件（`agents.py:244-247`）。codex 侧要 `codex app-server` 认 `auth.json`，并把会话落成 `sessions/**/rollout-*.jsonl` 供事后审计（`cli_signin.py:120-147`、`codexlog.py:1-10`）。两处都是对方一改协议，QDA 的墙或日志就得跟改（会话语义见 deepseek-harness 审计 D3 节；app-server 与凭据见 codex 审计 §2.12、§2.6）。
- **`api_route.py` 不是路由器**，是开跑前的可达性探针：按回合实际走的路径做一次 TCP connect（有墙直连，无墙按 `HTTPS_PROXY` 与 `NO_PROXY`），不发请求、不带凭据（`api_route.py:1-15`、`api_route.py:73-96`）。动机写得很直白：曾有一个没有 API 路由的节点把搜索跑到截止，零工具调用、exit 0（`api_route.py:3`）。
- **能否指向智谱 coding plan**（OpenAI 兼容的 chat completions 端点）：协议兼容性本次未联网，下面只是源码层面的三条通路，待核实项集中在 §4.5。
  - dsh 后端最接近。类文档写明 `DEEPSEEK_BASE_URL` 是"an OpenAI-compatible base URL that the runtime appends `/chat/completions` to"（`agents.py:249-251`、`qda_agent/dsh.py:232-237`）。配置 `agent.backend: {name: dsh, model: glm-5.4}`，环境给 `DEEPSEEK_API_KEY` 与 `DEEPSEEK_BASE_URL`。无账户时走 stock 协议，即 DeepSeek 自己方言的 chat completions，请求体用 `max_tokens`（`dsh.py:43`、`dsh.py:113-114`、`dsh.py:256-258`）；该方言的全部字段智谱是否接受未核实。`deepseek_harness` SDK 必须装进跑 `qda-agent` 的解释器（`agents.py:259`、`packages/qda-agent/pyproject.toml:19`）。
  - claude 后端：以 token 变量登录时端点变量被保留（`flow.py:1335-1337`），hmz 的 claude profile 以 `ANTHROPIC_BASE_URL` 为 endpoint（`hmz/coganchor/backends.py:1294`），探针也取它（`api_route.py:53-58`）。配置 `agent.backend: {name: claude, model: glm-5.4, effort: high}`，环境给 `ANTHROPIC_AUTH_TOKEN` 与 `ANTHROPIC_BASE_URL`。前提是该端点讲 Anthropic Messages 协议，智谱侧有没有未核实。
  - codex 后端：QDA 替它写的 provider 用 `wire_api = "responses"`（`cli_signin.py:120-147`），需要 Responses API，未核实。
  - 三条路共同的坑：价目表里没有 glm，成本数字与 `cost_usd` 上限都失效（`hmz/coganchor/prices.py:222-258`）。做得好的一点是 dsh 的开跑前检查：向端点发一个最小回合验证模型名，4xx 即拒绝启动（`dsh.py:141-159`、`dsh.py:203-229`），且只跟同源重定向，不把 key 带到别的主机（`dsh.py:169-196`）。
- **判断**：后端可换在配置层是真的，在行为层证据很薄——公开的后端不变性证据是两个模型各一轮搜索的六个均值（`docs/search.md:141-143`）。hmz 耦合有两处碰到了私有实现：`flow._recycle` 读写 hmz 的私有属性并带版本守卫（`flow.py:255-277`），重试与 fallback 是对 hmz 私有 `_HELD` 的内存覆盖（`backends.py:34-75`）。任务书称 hmz 在 GitHub 无独立仓库；sdist 元数据却把 `github.com/humanfia/humanize` 列为 Source（`_deps/hmz-0.2.2/PKG-INFO:76`），与 QDA 同一作者组织。两者冲突，本次不联网无法裁定，§4 按"无公开仓"的保守假设评估。对照 langchain p.700 讲的框架替换成本：这里换 agent CLI 容易，换 hmz 难（对照 codex 审计 §2.11 的模型层、deepseek-harness 审计 D12 节）。

### 2.9 D11 评测：judge 设计、长生成检查与 LiveCodeBench

- **评分逻辑与隔离外壳分离。** KL 与各 benchmark suite 在 `qda_kl` 里（`qda_agent/judge/startup.py:20`）；judge 作业只是按配置里的命令模板 `kl_cmd`、`check_cmd`、`gencheck_cmd` 在冻结副本上跑，结束时 `fold` 只读 agent 可见的字段（`qda_agent/judge/jobs.py:1-6`）。评分逻辑换了，隔离外壳不用动。
- **交接与命名。** 条目 id 是前缀加序号，handin、scored、gencheck 分别是 h、k、g（`qda_agent/judge/intake.py:31`、`intake.py:86-89`），agent 起的目录名从不进入 judge 的身份；同一摘要只冻结一次（`intake.py:199-207`）。`judge/prune.py` 的名字容易误会：它修剪的是磁盘上的构建产物——接近空闲下限时按 KL 从差到好删权重文件，保留交接过的、最佳的、终选、候选 0、基线以及冻结规则要读的副本，每次修剪写一条账本（`judge/prune.py:1-27`）。它不修剪候选名单，候选名单只由提交规则决定。
- **gencheck** 只回计数（§2.5），默认上限 8192 token（`judge/config.py:479`），命令硬上限 32768（`judge/commands.py:274`）；发货配置里这一段是注释掉的（`configs/search.yaml:69-72`）。
- **LiveCodeBench** 是 `qda eval` 的终评 suite，不在搜索回路里（`qda_agent/evaluate.py:64`）。生成的程序在各自的 bwrap 命名空间里跑：空根、无网络、无 GPU、解释器树只读、一个可写 scratch，限额 4 GiB、64 进程、单文件 64 MiB，白名单式挂载（`qda_agent/livecodebench.py:1-17`、`qda_agent/livecodebench_sandbox.py:1-14`）；`sandbox: none` 时裸跑并给一行警告（`livecodebench.py:11-12`）。题目窗口是 2024-08-01 到 2025-05-01 的 454 题，测试用例从固定 revision 的数据集下载、不入库（`livecodebench.py:19-23`）。评分器是上游官方 runner 的逐字拷贝，`VENDOR.json` 记录 commit、上游与本地 sha256 相等、`rewrite: []`，许可 MIT（`qda_agent/third_party/livecodebench/VENDOR.json:2-19`、`THIRD_PARTY_NOTICES.md:69-102`）。其余第三方同样登记（`THIRD_PARTY_NOTICES.md:3-143`）。
- **判断**：gencheck 的"只回计数"是很好的信息最小化，但默认关闭意味着搜索期对"KL 好而长生成崩"没有护栏，全靠 agent 自觉与终评。论文的 w/o-infra 消融（代码量 3.1k 对 1.1k 行、失败与取消的 GPU 小时 6.6% 对 3.1%，论文 p.9）是论文内部的证据，不是对这个 harness 的独立评测。building p.335 讲的基准腐烂（SWE-bench 59.4%）提醒的是评测集会过期：QDA 的测试用例钉在固定 revision、题目窗口固定（`livecodebench.py:19-23`），但搜索回路里唯一的在线读数是 KL，judge 自身没有基准审计，也没有 shadow 或离线对照。

### 2.10 D10 开发流程与工程卫生

- **测试**：tests 目录下的 .py 按包数是 166、54、106，合计 326，与任务书给的数字一致；其中 `test_*.py` 304 个、91,502 行（§1.4），其余 22 个是 conftest 与辅助夹具。测试行数与源码同量级。pytest 默认排除 `gpu` 与 `slow`（`pyproject.toml:71-74`），vendored 目录不跑（`pyproject.toml:76`）。
- **CI**：六个 job 全在 CPU 上（§1.5），其中 lint 含包分层 AST 检查、test 装 bubblewrap 并放开非特权 userns（`.github/workflows/ci.yml:30`、`ci.yml:59-62`）。没有 GPU job：隔离、调度、收据、污染这些核心机制只在 CPU 假后端上回归。
- **文档与代码同源**：`test_docs.py` 让 `docs/search-config.md` 的 doctest 跑通、配置可校验、命令与 flag 存在、插件表等于注册表、页面不出现 pip install、用户文档不出现作业沙箱开关（`packages/qda-agent/tests/test_docs.py:1`、`test_docs.py:32`、`74`、`84`、`108`、`203`、`218`）。纪律很硬，但只覆盖这一页，§2.13 的漂移大多在别的文件里。
- **验收在包外**：A1–A5 需要真卡，脚本不属于发布包（`tools/acceptance/README.md:5`、`tools/acceptance/README.md:26-30`）。A1 验证的恰好是 `isolation.level: none` 下能跑到 `FINAL.json`；沙箱路径只有 A2 的启动判定比对。
- **安全页与风险不相称**：`SECURITY.md` 全文 8 行，只有私下报告渠道（`SECURITY.md:3-8`），没有威胁模型，而 README 自己承认默认免审批、以用户身份跑作业（`README.md:65`）。
- **判断**：测试量、分层检查、文档测试都是高水准。短板是 GPU 路径零 CI、发布一天即定型、安全页与实际风险不匹配。对照 sdlc p.22/p.48 的验证左移，QDA 左移到了 lint 与 CPU 测试，没有到沙箱与真卡（开发流程的对照见 deepseek-harness 审计 D10 节）。

### 2.11 可复现性与可观测性

- **设置可重放**：`resolved.yaml` 是全路径展开后的配置，`qda-agent run resolved.yaml --set run_dir=...` 可重复一次搜索的设置（`docs/search.md:169-170`、`qda_agent/cli.py:486`、`run_config.py:905-930`）。
- **结果不可复现**：agent 的采样、模型版本、校准数据下载都不受 pin 约束。论文自己用 σ 标记打平——同一配方换校准子集重建时 KL 的相对标准差为 0.5–1.6%（论文 p.5）；附录给的跨节点一致性是读数层面的，两个节点给同一 checkpoint 打分相差 0.2% 以内（论文 p.17），不是搜索结果层面的。
- **过程记录**：账本每条字段固定（`judge/ledger.py:34`）；`flow.jsonl` 记循环事件，`tools.jsonl` 记工具调用（`docs/search.md:171`），Codex 的工具调用是事后补录（§2.8）；`FINAL.json` 写终选与所用规则，`END-REPORT.md` 给服务与复评命令（`docs/search.md:164-168`、`qda_agent/summary.py:1-18`）。
- **监控与控制**：`qda-agent status` 只读文件、不写任何东西（`qda_agent/progress.py:1-7`，15 s 一帧，`progress.py:26`）。RPC 是 unix socket 上的本地命令通道，一连接一行 JSON（`qda_agent/rpc.py:1-14`），供沙箱内的客户端调用，不是远程控制接口。停止靠信号，以 STOPPED 结束（`flow.py:1094-1095`）。`live_state.py` 名字像实时状态，实际是墙内 CLI 状态目录的准备与中继（`qda_agent/live_state.py:1-17`）。没有远程转向、改预算、中途换规则的接口。
- **判断**：作为实验台，"设置可重放、过程可追溯、结果不可复现"是诚实的定位。作为长期运行的系统，它没有任何远程控制面，只能登到宿主上发信号。

### 2.12 弱命中维度：D2、D7、D9、D14

- **D2 模型推理**：QDA 把 agent 模型当黑盒，只透传 `model` 与 `effort`（`agents.py:188-189`；发货配置是 `claude-opus-5-5`、`high`，`configs/search.yaml:20`）。重试 3 次、指数抖动（`agents.py:336-337`），fallbacks 默认空（`configs/search.yaml:21`）。agent 侧没有推理预算控制，与 building p.415 讲的推理时计算分配无关。
- **D7 多 agent**：harness 里没有编排——一条 goal、一个 worker（`backends.py:102`）。CLI 自己起的子 agent harness 看不见，论文也允许（论文 p.19），工具日志只到主进程。不命中 mesh p.165-166 的协调问题，是因为根本没有协调层。
- **D9 数据底座**：校准与 KL 用的提示词、参考轨迹是 judge 的私有输入，按路径分类受检（`qda_agent/run_sources.py:1-30`）。`data` 组件只是把运营者命名的只读数据集列进 `DATA.md`，并列入污染预扫的可读输入（`components/__init__.py:458-509`）。论文称开搜前按 20-gram 过滤数据集的行（论文 p.17），这一层没有对应代码，是否在 `prepare` 里完成未核实。测试用例不入库、按 revision 下载（`livecodebench.py:19-23`）。没有数据版本管理工具。
- **D14 落地形态**：单机 Linux CLI，子命令 run、gate、cand0、prepare、search、evaluate、status（`cli.py:485-506`），默认本地 launcher；沙箱依赖 bubblewrap 0.10.0 以上与 Landlock ABI 4（`bwrap.py:51-58`、`isolation/__init__.py:212-215`）；支持面钉在 Linux、NVIDIA、Python 3.12（`CHANGELOG.md:5`）。对照 retail p.754-755 的形态选择，这是研究者工作站上的批处理作业，不是服务。

### 2.13 论文及文档与源码的版本差

论文（arXiv v1）描述的是做实验时的 harness，仓库是 2026-11-20 发布的 0.1.0，两者不是同一份指令与配置。下面每条都回源码核实过。

| # | 论文或文档称 | 当前源码 | 锚 |
|---|---|---|---|
| 1 | 提交前对四个域跑长生成检查，最长 81,920 token（论文 p.19） | `gencheck` 不设门，默认上限 8192、硬上限 32768，发货配置里整段注释 | `prompt/task.md:62-64`、`judge/config.py:479`、`judge/commands.py:274`、`configs/search.yaml:69-72` |
| 2 | 提交的 checkpoint 必须由队列里的作业写出（论文 p.19） | 收据链默认关闭，任务书渲染成"disabled" | `judge/config.py:488`、`judge/config.py:492`、`prompt/__init__.py:298` |
| 3 | supervisor 在沙箱外检查并记录每一次工具调用（论文 p.7） | 钩子只记录不拦截；Codex 的调用事后补录 | `flow.py:915-917`、`agents.py:73-79` |
| 4 | `handin submit` | `handin DIR [DIR...]`，后一次替换前一次 | `prompt/task.md:60`、`commands.py:36` |
| 5 | 禁止按模块选位宽与其他位宽（论文 p.19） | 任务书明确允许按模块位宽 | `prompt/task.md:53`、`prompt/__init__.py:549-586` |
| 6 | `kl log`、`kl sens` | 只有 `kl list`、`kl show ID` | `components/__init__.py:256-258` |
| 7 | KL 打平就换路线，每隔几小时重读笔记 | 打平提示只在设了 `judge.kl_noise` 时渲染，默认 None | `prompt/task.md:21-22`、`prompt/__init__.py:223`、`judge/config.py:441-443` |
| 8 | 构建数据不得含评测题或参考轨迹文本（论文 p.19，Data 段） | Data 段没有这句，只有 Scope 段"不要去找评测题" | `prompt/task.md:32-38`、`prompt/task.md:93-95` |
| 9 | agent 拿到的是不含量化方法的格式兼容包，但允许新方法与子 agent（论文 p.19） | `source` 是可读写的库副本，agent 可以改；新操作走插件 | `components/__init__.py:701-706`、`prompt/task.md:80` |
| 10 | agent 容器可读的每个文件都做污染扫描（论文 p.17） | `.safetensors` 与超过 64 MiB 的文件跳过 | `judge/contamination.py:50`、`judge/contamination.py:142-149` |
| 11 | w/o-infra 变体是只有 add、list、log、cancel 的普通队列（论文 p.17） | 对应的 `public` 工具集在源码里拒绝启用，"not available yet" | `toolsets.py:241-252` |
| 12 | Codex 用 `gpt-6.2-sol` 验证（`docs/search.md:134`） | 源码默认 `gpt-5.6-sol` | `agents.py:237` |
| 13 | `prepare` 写出 `contamination: {name: none}`（`docs/search-config.md:166`） | 发货配置是 `ngram` 加 guard | `configs/search.yaml:49-51` |
| 14 | `sandbox` 无网络、无宿主代理，`strict` 才有代理（`isolation/api.py:7-10`、`run_config.py:214-217`）；`configs/search.yaml:25` 的注释称设 strict 才断网 | 两个级别解析到同一实现，都有 `--unshare-net` 加 NetBridge；strict 只多 `pid: shared` 预检 | `isolation/api.py:197-219`、`levels/strict.py:34-48`、`wall.py:134-142` |
| 15 | `$69 of agent tokens`（论文 p.8） | hmz 价目表口径的牌价；价目表外的模型没有成本数字 | `hmz/coganchor/prices.py:62`、`hmz/coganchor/prices.py:222-258`、`flow.py:1783-1790` |

另有两处较轻的出入：`docs/search.md:205-207` 把不带命令的 `wiki`（skill）列进"够到卡的工具"；`isolation/api.py:15-16` 与 `run_config.py:220-223` 称 none 级由摘要检测守护 judge 状态，而账本文件不在摘要清单里（§2.5）。第 1、2、3、10 条都属于论文对 judge 与 agent 隔离的描述，在发布版里变成了建议、默认关闭或有扫描缺口；复现论文数字时必须自己把这些开关打开，而第 11 条意味着 w/o-infra 消融在发布版里无法原样重跑。

## 3. 适合 / 不适合场景

从架构选择反查：QDA 的强项都建立在四个前提上——单机、单用户、bubblewrap 可用、"agent 不受信而模型 API 可信"。前提成立时它小而稳；前提不成立时没有可用的折中配置。

### 3.1 适合

- **当"用 coding agent 做闭环搜索"的范式参考，换成别的搜索域。** 骨架与量化无关：白名单动词、宿主持卡、judge 只回标量、交接时拷副本、按预算截止、规则化终选。读 `qda_agent/flow.py`、`qda_agent/judge/host.py`、`qda_agent/judge/intake.py` 即可拿到骨架；换域要重写的是评分作业的命令模板（`qda_agent/judge/jobs.py:1-6`）与 `plan` 的事前校验（§2.1）。
- **拆出 judge、isolation、sched 三块骨架。** 三块之间是窄接口：`Isolation`、`Backend` 协议、命令与处理器注册点（`qda_agent/isolation/api.py:1-21`、`qda_agent/sched/backend.py:27-57`、`qda_agent/judge/config.py:997-999`）；调度与截止逻辑可以用假后端和假时钟脱离 GPU 测试（`sched/backend.py:107-160`、`qda_agent/sched/clock.py:33-41`）。
- **单机、单用户的 Linux + NVIDIA 工作站，能装 bubblewrap 且内核带 Landlock。** 这是它唯一验收过的形态（`tools/acceptance/README.md:26-30`、`qda_agent/isolation/bwrap.py:51-58`），前提是显式选 `sandbox` 或 `strict`（§2.5）。
- **模型 API 出口可控的内部实验台**：墙内只通模型 API 主机（§2.6）。
- **接智谱 coding plan 跑搜索**：配置层可达，可行性与待核实项见 §4.5。

### 3.2 不适合

- **多用户或多机共享 GPU。** 队列是宿主进程里的一个对象，没有跨节点调度和按用户的配额（§2.7）；`pid: shared` 的节点默认被墙拒绝，要运营者显式接受（`qda_agent/run_config.py:224-226`、`qda_agent/isolation/levels/strict.py:34-48`）。
- **合规受限环境。** 两个有墙的级别都要 bubblewrap 与用户命名空间（CI 自己要放开限制才能跑，`.github/workflows/ci.yml:59-62`）；凭据在每一级都进 agent 回合（`docs/search-config.md:129`）；`none` 级无网络限制。三条中任何一条被合规否决，就没有可用配置。
- **无人值守的长期服务。** 没有远程控制面和质量早停，宿主一死全停（§2.11）；agent 的 API 连续失败 600 s 就带着已有结果提前收尾（`qda_agent/flow.py:147-149`、`flow.py:1065-1086`）。
- **把 agent 的交付物直接当最终产物。** 默认终选规则就是 agent 最近一次提交名单里第一个通过检查的，judge 不加检查、不给已打分的构建排名（`qda_agent/judge/final_rules.py:1-10`、`final_rules.py:299-312`）；交付前必须在 holdout 上复评（`docs/search.md:165-168`）。
- **生产用量化流水线**：0.1.0 的 CHANGELOG 自己列了不支持项（`CHANGELOG.md:18-22`）。

## 4. 可行性评估

### 4.1 直接采用：有条件可行

**判断**：作为单机研究台可以直接用，但默认配置没有给的保护要自己打开。

- **条件**：Linux + NVIDIA + Python 3.12，torch、transformers、vLLM 版本钉死，vLLM 与 llm-compressor 不能同环境（`CHANGELOG.md:5`、`pyproject.toml:28-42`）；bubblewrap ≥0.10.0 且 Landlock 可执行，否则墙直接拒绝启动（`qda_agent/isolation/__init__.py:212-215`、`isolation/__init__.py:223-229`）；显式 `isolation.level: strict`；打开收据链与 custody（`qda_agent/judge/config.py:488`、`judge/config.py:492`）；启用 gencheck（`configs/search.yaml:69-72`）；用专用机器账号和专用 key 跑。
- **风险**：见 4.4。其中安全一条无法靠配置消除——token 总在 agent 回合里（§2.6）。

### 4.2 作为库或子模块集成：骨架可拆，核心难拆

- **可拆**：组装靠注册表——agent 后端、工具集组件、终选规则、judge 命令与处理器都是按名字登记的插件（`packages/qda-agent/pyproject.toml:31-32`、`qda_agent/agents.py:132-172`、`qda_agent/toolsets.py:100-134`、`qda_agent/judge/final_rules.py:132-172`、`qda_agent/judge/config.py:997-999`），`qda_agent/extensions.py:4-19` 是包内自己注册的例子。两种集成方式：进程外，把 `qda-agent run` 当子进程，只读它留在 run 目录里的 `FINAL.json`、账本和 `flow.jsonl`；进程内，写插件换掉任务书、评分作业模板和终选规则，保留 judge、隔离与调度。
- **难拆**：引入 `qda_agent` 就要引入 `qda-quant` 与 `qda-kl` 两个包（`packages/qda-agent/pyproject.toml:11`）；循环、任务书拼装、judge 启动、预检、重试、收尾都写在 `qda_agent/flow.py`（1838 行）与 `qda_agent/prepare.py`（2327 行）里；隔离层建立在 hmz 的 `Fence`、`Proxy` 之上（`qda_agent/isolation/hostnet.py:50-92`、`qda_agent/isolation/wall.py:873-879`），并有两处私有属性耦合（`flow.py:255-277`、`qda_agent/backends.py:34-75`）。
- **风险**：0.1.0 的注册表与配置字段没有兼容承诺可查（`CHANGELOG.md:3` 只有一条）；hmz 小版本升级会悄悄改变行为——`_recycle` 的版本守卫是严格相等判断，hmz 不是 0.2.2 就放弃复用会话、改开新会话（`qda_agent/flow.py:255-261`、`flow.py:276-277`），而依赖钉允许 0.3 以前的任何版本。

### 4.3 仅作学习参考：价值最高

值钱的是设计决定，不是代码。

1. 隔离原则写成一句话并贯彻到每个调用点："宿主从不跟随 agent 控制的路径"（`qda_agent/isolation/snapshot.py:1-9`）；agent 回合用空根 tmpfs，因为只读的宿主根仍能连到任意路径型 unix socket（`qda_agent/isolation/wall.py:115-120`）。
2. 每个 run 私有化 CLI 配置目录，防的是 agent 往用户未来的会话里植入指令（`qda_agent/isolation/cli_signin.py:450-469`）。
3. 回给 agent 的信息最小化：读数行只有汇总标量，长生成只有计数（§2.5）。
4. 把事故变成开跑前的预检：路径分类检查、API 可达性探针、墙的隐藏路径自检（`qda_agent/run_sources.py:1-30`、`qda_agent/api_route.py:1-15`、`qda_agent/isolation/wall.py:950-951`）。
5. 工程纪律：文档测试、包分层 AST 检查、vendoring 登记（`packages/qda-agent/tests/test_docs.py:1`、`tools/check_package_layers.py:7-30`、`qda_agent/third_party/livecodebench/VENDOR.json:2-19`）。
6. 反面教材：论文里的硬约束在发布版默认关闭（§2.13）——照论文复现 harness 时必须逐条核对默认值。

### 4.4 风险清单

| 类别 | 风险 | 锚 |
|---|---|---|
| 安全 | agent 免审批、作业以用户账号运行、token 进入 agent 回合；默认 `none` 级无墙、无网络限制 | `README.md:65`、`qda_agent/run_config.py:232`、`docs/search-config.md:129` |
| 安全 | 安全页只有上报渠道，没有威胁模型 | `SECURITY.md:3-8` |
| 安全 | 账本不在受信摘要清单，`none` 级可被改写而不被发现 | `qda_agent/isolation/trusted.py:177-207` |
| 维护 / bus factor | 主干 2 个提交、单 tag、v0.1.0；核心依赖 hmz 与 QDA 同一作者组织，是否有公开仓未裁定 | `CHANGELOG.md:3`、`_deps/hmz-0.2.2/PKG-INFO:73-77` |
| 许可 | Apache-2.0；登记的第三方里 llm-compressor、GSQ、IFBench 为 Apache-2.0，Lion、LiveCodeBench、llama.cpp 为 MIT，许可文本随附或指向 LICENSE | `LICENSE:1-3`、`THIRD_PARTY_NOTICES.md:3-143` |
| 依赖重量 | `hmz>=0.2.2,<0.3` 窄钉；dsh 路径再依赖预发布版 `deepseek-harness-sdk>=0.1.5rc1,<0.1.6`；torch / transformers / vLLM 钉死；仅 Linux + NVIDIA | `packages/qda-agent/pyproject.toml:11`、`_deps/hmz-0.2.2/PKG-INFO:38`、`CHANGELOG.md:5` |
| 版本稳定性 | 0.1.0，CHANGELOG 自列不支持项 | `CHANGELOG.md:18-22` |
| 文档一致性 | 论文及文档与源码 15 条版本差，另有 2 处较轻出入 | §2.13 |
| 结果可信度 | 结果不可复现；后端不变性只有两个模型各一轮搜索 | `docs/search.md:141-143` |

### 4.5 接智谱 coding plan：可行性与待核实项

- **结论**：源码没有写死某一家的端点或模型，三个后端的 base URL 与模型名都来自环境变量和配置（§2.8）。dsh 后端按设计就是一个 OpenAI 兼容的 chat completions 客户端，运行时只在 base URL 后面拼 `/chat/completions`（`qda_agent/agents.py:249-251`、`qda_agent/dsh.py:232-237`），形制上可以指向 coding plan 的 `/api/coding/paas/v4`。
- **需要改的配置**（dsh 路径）：`agent.backend: {name: dsh, model: <coding plan 的模型名>}`；环境给 `DEEPSEEK_API_KEY` 与 `DEEPSEEK_BASE_URL`；安装 `hmz[dsh]`（`packages/qda-agent/pyproject.toml:19`）。开跑前 `turn_problem` 会向端点发一个最小回合，模型名不对或端点拒绝就拒绝启动（`qda_agent/dsh.py:141-159`、`dsh.py:203-229`）。
- **待核实（本次不联网）**：① stock 协议的请求体除 `max_tokens` 外还带哪些字段，coding plan 是否接受（`dsh.py:43`、`dsh.py:256-258`）；② 工具调用与流式是否兼容；③ claude 路径要 Anthropic Messages 兼容端点、codex 路径要 Responses API，coding plan 是否提供（`qda_agent/flow.py:1335-1337`、`qda_agent/isolation/cli_signin.py:120-147`）；④ hmz 能否给价目表外的模型配单价——glm 不在 OpenLLMPrices 快照里，成本数字与 `cost_usd` 上限都失效（`hmz/coganchor/prices.py:222-258`、`qda_agent/agents.py:339`）。
- **已知的运营差异**：coding plan 的限额一旦让 agent 的 API 连续失败超过 600 s，搜索就提前收尾（`qda_agent/flow.py:147-149`、`flow.py:1065-1086`）；长搜索要把限额窗口排进计划。

### 4.6 未核实与未覆盖

- **hmz 未读**（只读了被 QDA 调用的路径）：agent 适配器主体、watchdog、hooks、fence 的 proxy / loopback / wrap / abroad、Landlock 实现、homes、runtime、fallbacks、settings、sdk。
- **QDA 未深读**：`judge/startup.py`、`judge/jobs.py`、`judge/checks`、`judge/tools`、`judge/custody.py`、`judge/final_rules.py` 的其余规则体、`judge/prune.py` 正文、`judge/build_receipt.py` 的构建段、`prepare.py`、`doctor.py`、`cand0.py` 正文、`room.py` 正文、`evaluate.py`、`workspace.py`、`settings.py`、`probe.py`、`sensitivity.py`、`livecodebench*.py` 正文、顶层 `host.py` 正文。
- **文档未读**：`verify.md`、`reproduce.md`、`troubleshooting.md`、`install.md`、`extend.md`、`cli.md`、`add-*.md` 等；`wiki/cards.toml` 未读。
- **论文未对照**：附录 D、F、G；`qda-quant` 与 `qda-kl` 内部不在范围。
- **未裁定的具体点**：论文 Figure 7 的出图脚本与口径；`hold_problem` 提到的 `sandbox docker` 是否有对应设置类；论文称的数据集 20-gram 预过滤在源码中的位置；`none` 级下 hmz 的权限声明是否仍有强制；hmz 是否有公开仓；hmz 依赖 `sentry-sdk`（`_deps/hmz-0.2.2/PKG-INFO:33`）是否实际外发数据；与智谱端点的协议兼容性。
- **没做的事**：没有运行任何代码，所有行为结论来自读源码与文档；CI 状态与 issue 活跃度未联网查看。

## 5. 改进方案

每项给问题、改法、收益、副作用。P0 留给隔离与凭据。

### P0：隔离与凭据

**P0-1 默认级别不设防。**
- 问题：产品默认 `isolation.level: none`（`qda_agent/run_config.py:232`、`run_config.py:480-482`），作业裸跑、回合不进墙，held-out 可读、无网络限制（`qda_agent/isolation/levels/none.py:101-122`、§2.5）；`hold_problem` 在这一级直接返回"无问题"（`qda_agent/isolation/__init__.py:206-207`）。
- 改法：能起墙的机器默认 `sandbox`；起不了墙时要求运营者在 run 配置里显式接受，照 `shared_node` 的做法——只从配置读、不从环境读（`qda_agent/run_config.py:224-226`）。`hold_problem` 已经算出"能不能强制"，只差把结论接到默认值上（`isolation/__init__.py:212-229`）。
- 收益：论文描述的隔离成为默认行为。
- 副作用：升级后首次运行可能被拒；容器里没有用户命名空间时必须显式确认；文档测试对这一开关的提法有限制，要同步改（§2.10）。

**P0-2 收据链默认关闭。**
- 问题：`require_build_receipt=False`、`custody_dir=None`（`qda_agent/judge/config.py:488`、`judge/config.py:492`），任务书因此渲染成"Build-receipt policy: disabled"（`qda_agent/prompt/__init__.py:298`）。"提交的 checkpoint 由该配方构建"只剩 agent 的自述。
- 改法：有墙的级别下默认打开收据链（可信解释器、空根构建、0o700 的 custody 目录，`qda_agent/judge/build_receipt.py:128-130`）。
- 收益：agent 无法提交非队列作业写出的产物。
- 副作用：构建变慢；没有收据的旧产物在交接时被拒。

**P0-3 凭据可达面。**
- 问题：token 变量在每一级都留在回合环境里（`qda_agent/isolation/cli_signin.py:87-94`）；`none` 级下文件登录是指向用户原文件的符号链接，CLI 原地刷新，等于 agent 回合能改动用户的长期登录态；有墙时才改成只读绑定（`cli_signin.py:528-535`）。
- 改法：`none` 级也拒绝链接到用户登录文件，只允许 token 变量或复制件；README 给出"专用低权限账号 + 专用 key"的最小配置；在宿主侧的出口代理上对非模型 API 的请求做检查（出口只有一条，`qda_agent/isolation/hostnet.py:50-92`）。
- 收益：agent 被提示注入后拿不到用户的长期登录态。
- 副作用：复制件在 CLI 刷新 token 后失效，需要重登录；出口检查增加宿主侧开销。

**P0-4 审计记录不可信。**
- 问题：账本不在受信摘要清单里，`none` 级下 agent 可写（`qda_agent/isolation/trusted.py:177-207`）。
- 改法：账本写到 agent 不可写的位置，照 custody 目录的 0o700 手法（`qda_agent/judge/build_receipt.py:129`）；或在收尾时把磁盘账本与宿主内存里的条目比对一次，结果写进 `FINAL.json`。
- 收益：事后审计记录可信。
- 副作用：`qda-agent status` 等只读工具要跟着改读取路径。

### P1：可靠性与文档

- **P1-1 污染扫描跳过大文件**（`qda_agent/judge/contamination.py:50`、`judge/contamination.py:142-149`）。改法：文本类扩展名不设大小上限、改流式扫描，二进制权重维持跳过并在读数里写明。收益：与论文"每个可读文件都扫"一致（论文 p.17）。副作用：扫描耗时随数据体积增长。
- **P1-2 gencheck 默认关闭**（`configs/search.yaml:69-72`），且终选规则写明 judge 不加检查（`qda_agent/judge/final_rules.py:1-10`）。改法：发货配置默认启用；增加一个可选的终选规则变体，只接受长生成检查通过的交接。收益：防"KL 好而长生成崩"。副作用：多占 GPU 时间；改变了"agent 决定"的契约，应作为可选项而不是替换默认。
- **P1-3 GPU 路径零 CI**（§2.10）。改法：加一个 GPU runner 上的最小冒烟 job，nightly 跑 A2–A5（`tools/acceptance/README.md:26-30`）。收益：隔离、调度、收据在真卡上回归。副作用：要有 GPU runner，CI 成本上升。
- **P1-4 安全页没有威胁模型**（`SECURITY.md:3-8`）。改法：写明信任边界——agent 不受信、模型 API 与宿主账号受信；各级别下 held-out 可读性、凭据可达性、网络出口；`serve` 段是宿主执行面（§2.5）。收益：使用者能自己判断是否接受默认。副作用：无。
- **P1-5 文档漂移**（§2.13）：`isolation/api.py:7-10` 与 `run_config.py:214-217` 对两个有墙级别的描述、`docs/search.md:134` 的模型名、`docs/search.md:205-207` 的工具清单。改法：把 `test_docs.py` 的覆盖面从一页扩到 `search.md`（`packages/qda-agent/tests/test_docs.py:32`），文档里的模型名从配置常量渲染。收益：减少"文档称 X，源码为 Y"。副作用：文案改动更易触发测试失败。
- **P1-6 supervisor 只记录不拦截**（`qda_agent/flow.py:915-917`）。改法：把钩子做成可选的拒绝点，至少在 `none` 级拦住读 `judge/` 路径的命令。收益：`none` 级多一层防线。副作用：对绕过钩子的 Codex 无效（§2.8）。

### P2：可维护性与可运营性

- **P2-1 hmz 私有耦合**（`qda_agent/flow.py:255-261`、`qda_agent/backends.py:34-75`）。改法：把这两处收敛到一个适配模块，向上游要公开接口。收益：hmz 升级不再悄悄改变会话续用行为。副作用：多一层间接。
- **P2-2 成本口径**：价目表外的模型没有成本数字（`hmz/coganchor/prices.py:222-258`），GPU 小时是墙钟折算（`qda_agent/run_config.py:674-676`）。改法：允许在配置里给单价，报表并列"牌价"与"配置价"。收益：接 coding plan 或自建网关时预算上限才有意义。副作用：配置面变大。
- **P2-3 没有控制面**：停止靠信号（`flow.py:1094-1095`），RPC 只是本地命令通道（`qda_agent/rpc.py:1-14`）。改法：给 `qda-agent status` 加只读查询，再加暂停与恢复。收益：长搜索可运营。副作用：多一个攻击面，必须保持只读。
- **P2-4 单机队列**（`qda_agent/sched/config.py:63-68`）。改法：沿 `Backend` 协议加 Slurm 后端（`qda_agent/sched/backend.py:27-57`），独占节点识别已有（`qda_agent/isolation/allocation.py:1-13`）。收益：多机共享 GPU。副作用：冻结副本、custody、污染检查都要跟着分布，工程量大。
- **P2-5 大文件**：`qda_agent/prepare.py` 2327 行、`qda_agent/flow.py` 1838 行（§1.4）。改法：按预检、循环、收尾拆分。收益：新人上手快。副作用：纯重构，测试要跟上。

## 附：横向对比速查表（D1-D14）

| 维度 | QDA 的选择 | 关键锚 |
|---|---|---|
| D1 定位边界 | 优 + 险：封闭流程里的开放搜索，不可行组合在 `plan` 期、碰 GPU 之前拒绝；但与量化任务强耦合 | `qda_agent/prompt/task.md:53`、`docs/design.md:27-35` |
| D2 模型推理 | 偏：agent 模型当黑盒，只透传 `model` 与 `effort`；重试 3 次、指数抖动 | `qda_agent/agents.py:188-189`、`agents.py:336-337` |
| D3 Loop/Harness | 优 + 偏：单循环、状态外置、可观测；只有 GPU 截止是正常结束，无质量早停、无上下文管理 | `qda_agent/flow.py:879-1176`、`flow.py:1286-1289` |
| D4 工具层 | 优：无 MCP，工具是白名单动词的薄客户端，说明靠 `--help`，方法知识靠 skill | `qda_agent/commands.py:1-26`、`qda_agent/judge/host.py:626-627`、`qda_agent/prompt/__init__.py:361-367` |
| D5 记忆 | 偏：无 harness 级记忆，agent 的 `notes/` 是唯一跨回合记忆 | `qda_agent/prompt/__init__.py:45-69` |
| D6 规划分解 | 优：Plan, then run 只约束构建，每条快路径配慢参考路径与等价测试 | `docs/design.md:27-40`、`packages/qda-agent/tests/test_budget_parity.py:1-12` |
| D7 多 agent | 不命中：没有编排层，一条 goal、一个 worker | `qda_agent/backends.py:102` |
| D8 安全 | 优 + 险：sandbox/strict 是 bwrap 加 hmz Landlock 围栏两层墙，宿主不信任 agent 给的路径，凭据目录私有化；默认 `none` 不设防，凭据在每一级都进 agent 回合 | `qda_agent/run_config.py:232`、`qda_agent/isolation/api.py:1-21`、`qda_agent/isolation/wall.py:115-120`、`docs/search-config.md:129` |
| D9 数据底座 | 偏：参考数据是 judge 的私有输入，按路径分类受检；没有数据版本管理 | `qda_agent/run_sources.py:1-30` |
| D10 开发流程 | 优 + 险：测试与源码同量级，文档测试、包分层检查、vendoring 登记；GPU 路径零 CI | `packages/qda-agent/tests/test_docs.py:1`、`tools/check_package_layers.py:7-30`、`.github/workflows/ci.yml:14` |
| D11 评测 | 优 + 险：judge 只回汇总读数；gencheck 默认关闭，LiveCodeBench 只作终评 | `qda_agent/judge/ledger.py:178-203`、`configs/search.yaml:69-72`、`qda_agent/evaluate.py:64` |
| D12 框架选择 | 优 + 险：agent 驱动外包给 hmz，三个 CLI 后端按名字注册、一行配置切换；两处私有属性耦合 | `packages/qda-agent/pyproject.toml:11`、`qda_agent/agents.py:132-172`、`qda_agent/flow.py:255-261` |
| D13 部署运维 | 优 + 险：预算、截止、清理集中一处，GPU 小时按墙钟折算；单进程队列、无抢占、成本靠牌价快照 | `qda_agent/run_config.py:674-676`、`qda_agent/sched/config.py:63-68`、`hmz/coganchor/prices.py:62` |
| D14 落地形态 | 偏：单机 Linux CLI 上的批处理作业，依赖 bubblewrap ≥0.10.0 与 Landlock ABI 4 | `qda_agent/cli.py:485-506`、`qda_agent/isolation/bwrap.py:51-58` |

标签含义：优 = 与方法论推荐同向，偏 = 有取舍，险 = 有风险；"不命中"表示该维度在 QDA 里没有对应的设计决定。deepseek-harness、openai/codex、badlogic/pi-mono 三份审计完成后按行并排即可。

## 主会话验收批注（2026-11-26 18:5x，非工人原文）

- 验收结论：✅。主会话用独立扫描器逐锚核对 321 个去重行号锚（qda 859 文件 + hmz sdist 297 文件全索引），全部可解析且界内；再按源码行人工核对约 140 条，零坏锚；论文页锚约 25 处逐页核过。
- 勘误 1 处（§2.10，措辞过宽，不是坏锚）：`test_docs.py` 并非"只覆盖这一页"。逐页比对的 doctest / 配置 / 命令 / 插件表确实只对 `docs/search-config.md`（`packages/qda-agent/tests/test_docs.py:24` 的 `PAGE`），但 `test_no_page_or_message_installs_a_qda_package_from_pypi`（`test_docs.py:203`）与 `test_user_docs_name_no_job_sandbox_knob`（`test_docs.py:218`）扫的是 README 加 `docs/*.md` 全部页面（`test_docs.py:138` 的 `SITE`）。§2.13 里 `docs/search.md` 的模型名漂移不在这两类检查的射程内，所以 P1-5 的改法依然成立。
- 补注 2 处（2026-11-28 06:5x，主文档补丁后独立复核带回；措辞精度，不是坏锚）：①速查表 D4 行（L370）锚格补 `qda_agent/prompt/__init__.py:361-367`——「each takes `--help`」那句在这里，`judge/host.py:626-627` 是动词白名单（`req.verb not in self.cfg.commands` 即拒绝）；正文 §2.3（L103）的锚本来就是对的。②§2.8（L181）「4xx 即拒绝启动」只对未配 fallback 的运行成立：`flow.py:619-646` 的 `check_agent_turn` 在 `found.transient or cfg.agent.fallbacks` 时只把问题记进报告（L641-645，由重试或 fallback 接管回合），两者都没有才 `raise AgentTurnRefused`（L646）。
- 补注 1 处（2026-11-28 07:38:5x，主文档补丁 3d 确认复核 `drafts/_review-packets/FIXCHECK-3d.md` §2.2 带回；锚区间，不是坏锚）：P0-1（L323）的锚 `none.py:111-122` 改 `none.py:101-122`——「作业裸跑」在 L111-122（`job()` "Run the job as given, plain"，原样起进程），「回合不进墙」的原话在 L101-103 的 docstring（"`none` walls nothing, but the turn's permission is still the sandbox setting's … choosing `none` changes only the wall, never the turn"）。另注读法：「回合不进墙」不等于回合零约束——回合的 permission 仍按 sandbox 设置给（`none.py:101-109`），KillDomain 回收与受信摘要检测两道正确性机制仍在（`none.py:6-9`；`run_config.py:222` "It is detection, not prevention"）；本卡与主文档都没带这个限定，引用时勿外推成「什么都没拦」。

## 主会话补注（2026-11-29，四单横向对比合并时发现；只追加，原文未动）

- **短路径约定少写了一条，不是坏锚。** L4 只写了「qda 锚以仓根为基准，`packages/qda-agent/src/qda_agent/` 简写为 `qda_agent/`」。卡上 11 处锚写作 `configs/search.yaml`（L165、L168、L188、L211、L222、L234、L235、L266、L349、L377 十行），这个文件在仓根下并不存在——仓根 `configs/` 里是 `compare-gptq.yaml`、`gemma-3-4b-vlm.yaml`、`quickstart.yaml`——实际位置是 `packages/qda-agent/configs/search.yaml`。锚扫描 11 处都落到了它（仓根下没有同名文件，后缀唯一），读数不受影响。合并页 `CROSS-COMPARE.md` 按仓里的实际路径写。

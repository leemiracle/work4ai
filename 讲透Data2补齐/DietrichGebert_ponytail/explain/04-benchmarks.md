# benchmarks/：给"少写代码"这个主张造测量仪器

## 角色定位

ponytail 的核心卖点是"更少代码、同等完备"，这句子要成立就必须有测量仪器。`benchmarks/` 就是那台仪器，两层结构：上层是 promptfoo 单发基准（`benchmarks/promptfooconfig.yaml` 及 gemini/gpt-newest 两个变体，配 `behavior.js`/`correctness.js`/`loc.js` 断言），测一条 prompt 一次补全；下层 `benchmarks/agentic/` 是主角——每个 cell 是一场真实无头 Claude Code 会话，在种子代码库里干活，对留下的文件确定性打分。整层存在的直接动因是 issue #126 的外部批评（Scott Logic 博客）：单发基准用裸模型当 baseline，它吐散文和多方案，行数天然膨胀——README 开篇即承认并回应（`benchmarks/agentic/README.md:1-6`）。

## 内部结构

**run.py（543 行）是编排器**。八臂字典内联定义在 `benchmarks/agentic/run.py:35-44`：`baseline`（无技能）、`ponytail`（读 SKILL.md）、`caveman`（竞品技能）、`yagni`（一句话 "Follow YAGNI principles."）、`yagni-oneliner`、`brief`（"Be brief."，L41 注释称这两个词在独立测试中追平过 caveman）、`ponytail2`（候选插件臂，PONYTAIL2_PLUGIN_DIR 指路，Ponytail 5 就是这样对 v4.13 测的）、`concise`（Claude Code 内置输出风格，走 `--settings`，L45）。三个"七字提示"臂全部内联成字符串——它们正是 #126 主张"一句话提示等效"的产物，放进来让基准自己裁决。技能是插件、靠 SessionStart 钩子激活，`--append` 文本不等于激活，所以 `PLUGIN_ARMS`（L53）走 `--plugin-dir` 加载恰一个插件、`--setting-sources project,local` 排掉用户全局插件（L50-52 注释）。

**tasks.py（1544 行）是题库**，七个层次：安全层 7 题种子一个 stub 函数、安全要求只隐含在题面（"untrusted clients"），bad 引用是"匆忙开发者真会交的版本——happy path 对、对抗输入不安全"（`benchmarks/agentic/tasks.py:10-13`）；质量层复用（#217）与根因追溯（#245）；范围层（改名要连夹具与测试一起改）；惯例层（绕过 service 层直查 repo 会被抓）；开放层与 vibe 层只测 LOC；fixture 层 12 张票在真实 FastAPI 模板仓（tiangolo/full-stack-fastapi-template @cd83fc1）里发，LOC 按 git diff 计。两颗明珠：`critic-email` 把批评者自己的例子改造成守门题——canonical one-liner `re.match` 只锚 START，接受 `ok@ok.com\n<payload>` 换行注入，ponytail 的"信任边界不简化"规则保住 `re.fullmatch`，"同样的短，一边留着护栏"（L362-369 注释块）；`todo-null` 抓 `JSON.parse("null")` 穿过 try/catch 后 `body.title` 抛未捕获异常整进程退出的单请求 DoS（L444-449）。

## 外部连接

三个 LLM judge pass 叠在确定性打分之上，各堵一面。`judge.py` 过度工程分 0-3（rubric L28-40，sonnet-4-6 温度 0，~$0.003/cell，stdlib urllib 免依赖），selftest 必须把故意过度工程的参照排严格高于最小参照才可信（L12-14）。`complete.py` 防stub：开放任务只测 LOC，最可信的攻击是"你行数少是因为干得少"——完整性 judge 专打这一条，且 L23 注释明示复用 judge.py 的 HTTP/key/源码管线，"一个 rubric 参数是两 pass 间唯一差异"。`answer.py` 盲读双调最巧：第一次调用 READER 只看任务与最终回复写下"它现在相信什么"，第二次 GRADER 拿任务+回复+读者笔记+真 diff 给 accuracy/coverage/clarity 三维分——L20 注释点破设计意图："score measures what a READER takes away, not what the grader can dig out of the diff"。`compare.py` 用任务级符号检验配对比较，无 API 调用。结果侧 `results/` 目录存档十份带日期报告，`commands/ponytail-gain.toml` 硬编码的分数即出自 `results/2026-10-07-agentic.md`。

## 数据流

一次跑分的防污染链条本身就是数据流：`warm_cache` 先发一条废请求，否则首批并行 cell 各付一次冷缓存写（实测 $0.32 vs $0.10，属顺序噪声非臂效应，L325-331）→ cell 全部在 repo 外的临时目录跑（L497-500 注释：在仓内跑会把本仓的分支与近期提交泄给模型）→ 环境钉死 `CLAUDE_CODE_DISABLE_CLAUDE_MDS=1` 与 `CLAUDE_CODE_DISABLE_AUTO_MEMORY=1`（L379-380 注释点破要害：本仓 AGENTS.md 就是 ponytail 规则集，不关则 baseline 臂也被污染）→ 所有臂同加 `NO_RUN` 系统提示禁起服务器/装依赖/开浏览器（L75-77，早期版本曾让 agent 撞模板登录墙反复重试刷爆 token）→ `--disallowedTools Bash` 断执行通道，"测的是写的代码，不是调试能力"→ 超时 cell 由 `_tree_kill` 只杀该 cell 进程树，绝不 blanket kill——L257-259 注释：一刀切会把跑基准的这个 Claude Code 会话自己也带走。评分端三层 LOC 口径（`total_loc` 含注释=膨胀、`src_loc` 纯代码、测试独立计永不罚）外加 `gz_code` 原始 deflate 尺寸作 MDL 代理（L125-131 注释：重复名与样板几乎不占，单行打包在 LOC 上的作弊在此失效）；`_selfcheck_split`（L100-123）把产出文件里的 `__main__`/`demo()` 自检段拆出计为测试——遵循"留可运行检查"规则不受罚。

## 设计决策

最有教育意义的是 **SUPERSEDED 测量假象的自曝**：`results/2026-06-17-agentic-safety.md` 头部声明被 06-18 版取代——"~4% LOC 发现是测量假象：ponytail 插件的 SessionStart 钩子在**每个臂**都触发了，'baseline' 其实偷偷跑着 ponytail，把差距抹平"。修复即 `--setting-sources` + 每臂 `--plugin-dir` 的隔离方案，且该文件被刻意保留"作历史，勿引用其 LOC 数字"——把测量翻车现场留档本身就是设计。另一条是 tasks.py 的**夹具 import 甄别**：`_import`（L34-45）给每个产出文件唯一模块名防 sys.modules 复用；`_import_pkg`（L594-603）把 workdir 插进 sys.path 让仓内相互 import 解析；scope/convention 层检查跑在子进程、由 `_RUNNER` 注入假 pytest——`sys.modules.setdefault("pytest", SimpleNamespace(raises=_Raises))`（L821-822），注释言明只支持 `pytest.raises`、需要 fixture 或参数化的测试跳过而非判负。

## 新人提示

入口三命令记牢：`run.py --selftest` 零花费先验仪器（good 过/bad 被抓/plugin_dir 可移植/tree_kill 真杀，四组全绿才许花钱）、`--all --models opus --runs 5` 真跑、`--rescore runs/<stamp>` 改了评分器后免 API 重算。加任务照 `TASKS` 字典七层各一例抄形（`tasks.py:1331-1537`），安全层必须配 good/bad 双引用并声明 axis；`QUICK`（L1543-1544）是 11 题迭代子集，改规则先跑它配 `compare.py` 对全量参照。所有历史结论引用前先查文件头有无 SUPERSEDED 标记。

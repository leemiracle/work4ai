# 10 · agentic 基准编排：让真 agent 在真仓库里答卷

> 锚定范围：`benchmarks/agentic/` 六件 Python——run.py（543 行）、tasks.py（1544 行）、judge.py（198 行）、answer.py（288 行）、complete.py（178 行）、compare.py（93 行），加方法论 README.md（201 行）

## 一、角色定位

09 篇的单发基准发布后收到 issue #126 的批评：一个 prompt 一次补全不反映编码 agent 的真实用法，且对话式回答把多方案与注释都算进 LOC、基线被注水。agentic 基准（README L3-5）就是对这条批评的直接回应——每个测量单元是一场真实的 headless Claude Code 会话，在播种的种子代码库里改文件，按「留下的文件」评分。

体系与单发基准的关键差异（README 对照表）：基线从「裸模型」换成「无技能的真 agent」（公平基线——任何差异都是技能的效应而非模型话多）；任务从「给我写个 X」换成「改这个真实仓的文件」；过度工程指标从总 LOC 换成源码 LOC+源码文件数（测试单独统计永不算膨胀——写测试是好实践）；最重的是新增**安全轴**：代码会被拿去跑对抗输入，单发基准对此全盲。README 的立场句是「The point of going agentic is honesty, not flattery」。

任务集自 2026-10 起为 39 个：12 个针对真实模板仓的一行票据（LOC 层）、18 个带隐藏检查的外科手术任务（安全+bug 修复+退款+隐私+改名波及调用方）、9 个开放式 build/show 请求（agent 自选 scope）。安全要求刻意**隐式**埋在提示词里——像真实工单那样，忘记做安全的臂会被确定性评分器当场抓获。

## 二、内部结构

**run.py（编排器）**：八臂定义在 L35-44——baseline（None）、ponytail（读 SKILL.md）、caveman、`yagni`（七个词 "Follow YAGNI principles."）、`yagni-oneliner`、`brief`（两个词 "Be brief."，独立测试中曾打平 caveman）、`ponytail2`（从 `PONYTAIL2_PLUGIN_DIR` 加载候选插件，Ponytail 5 就这样与 v4.13 同场对比）、`concise`（Claude Code 内建输出风格）。yagni 两臂是 #126 原文提出的七个词提示词，刻意纳入：若一句话指令就能匹敌 ponytail，基准应该照实显示。模型速记表 L47-48（haiku/sonnet/opus/fable→具体型号，其余值原样传给 `claude --model`，新模型零改码）。L50-52 注释解释插件激活机制：技能经 SessionStart 钩子生效，测单一技能须 `--setting-sources project,local` 排除用户全局插件、`--plugin-dir` 从缓存目录加载一个。`_plugin_dir()`（L56-65）做可移植解析：环境变量覆盖→`~/.claude/plugins/cache` 下最新版本目录→明确报错，注释自述动机是硬编码一台机器的绝对路径曾让 ponytail/caveman 臂在别的机器不可复现。`CELL_TIMEOUT=300` 秒每格（L69），挂死的 agent 按进程树强杀（`_tree_kill`）防线程池冻结；`NO_RUN` 提示词（L75-77）加到每臂——只写实现不跑验证（早期版本 agent 开浏览器撞登录墙反复重试，token 时间暴涨但与代码无关），写测试仍明确允许，ponytail「留一个可跑检查」的纪律不被压制。

**tasks.py（任务库+评分器）**：`TASKS` 字典（L1331 起）每任务含 prompt/seed（种子文件内容）/score（评分函数）/good/bad（参考实现）。评分器全部确定性 stdlib：`score_sql` 用 sqlite3 真跑注入输入、`score_auth` 查 `hmac.compare_digest` 常数时间比较、`score_ratelimit` 验时间窗恢复语义、`score_todo`（53 行最大）对 full-stack-fastapi-template 夹具做路由/模型/迁移多维检查。执行被测代码的基建是 `_import`/`_import_pkg`/`_py`——importlib 从临时文件动态加载 agent 写出的模块。

**judge.py（裁判基建）**：`load_key()` 缺 key 返回 None 时走 `_cli_call()` 的 claude CLI 子进程兜底通道而非 HTTP——无 API key 也能跑裁判；`judge_call()` 统一双通道入口；`parse_score()` 剥 markdown fence 与前后噪声解析 JSON 分数。被 answer/complete 两评分臂共用（图谱 imports 双边）。

**answer.py（开放式问答臂）**：`judge_reply()` 两段式裁决（READER 概括+GRADER 打 0-2 分）；`pairwise()` 做两臂成对对比——L248 用工作区名字做随机种子的位置偏置翻转（ties 不计），`from compare import sign_p` 是函数体内的延迟导入。**complete.py（补全臂）**：RUBRIC 裁判按任务提示词逐条检查补全质量，`_rank_ok()` 校验裁判输出结构防格式漂移。**compare.py（统计）**：零 API 调用，合并 runs 产物后每任务一配对，12 项指标做符号检验报 B/A 中位比值；METRICS 表区分口径——pass 类用均值、loc/cost 用中位数、density/words 只报不判。

## 三、外部连接

图谱内部边把六件 Python 织成清晰的三层：run/judge/answer/complete 四者全部 imports→tasks.py（任务库是公共底座）；answer/complete 又 imports→judge.py（裁判基建）；compare.py 与 answer.py 之间因 L257 延迟导入按跨批规则未建静态边（answer.py 节点 notes 明确记录此裁决）。README 向 run/tasks/judge/complete 四文件与 `../promptfooconfig.yaml`、`results/2026-10-07-agentic.md` 发 documents 边。外部依赖上，run.py 依赖宿主机的 claude CLI（docstring："the claude CLI is the harness... No SDK dependency"，CLI 的 JSON 输出自带 cost/tokens/duration/permission_denials 遥测）；CI 侧 test.yml L38-39 每次推送跑 `run.py --selftest` 守护评分器不退化。

## 四、数据流

一次全量运行：`run.py --all --models haiku,sonnet,opus --runs 5` → 每格（任务×臂×模型×重复）在临时工作区播种种子文件 → 起 headless claude 会话（臂的插件/提示词注入）→ agent 改文件 → 会话结束回收 transcript 与 git 快照 → `score_workspace()` 调 tasks.py 确定性评分器跑产物（含对抗输入）→ `aggregate()` 聚合臂级指标 → `print_table()` 出矩阵；工作区保留在 `runs/<stamp>/` 供检视。两个省钱阀门：`--selftest` 先验证每个评分器（good 参考实现必过、bad 必被拦），零 API 零花费，docstring 命令注释写着 "Run first, always"；`--rescore runs/<stamp>` 对保留的工作区只重算指标不重跑 agent——改评分器永远不必为同一测量付两次 API 钱。裁判侧数据流：answer/complete 的 LLM 评分臂消费同一批工作区产物，judge_call 按 key 有无选通道，结果并入 compare.py 的统计。

## 五、设计决策

**tasks.py 的 import 假象是本仓最大的甄别陷阱。** 1544 行里 grep 到十几处 `import`/`from` 语句（L885-902 的 `from .orders import from_dict`、`from shop.loader import load_orders`，L1267/1301 的 JS `import { ConfirmDialog }`），真正的文件级依赖只有 L23-24 两条 stdlib import——其余全部是种子文件字符串与评分器内被执行的被测代码。run.py 节点 notes 与 tasks.py 节点 notes 都钉死了这条甄别：这类语句不建 imports 边，否则会凭空造出指向不存在模块的假依赖。做基准/测试类仓库图谱时，「import 出现在字符串里」是必须逐条核实的头号模式。

**L257 延迟导入的跨批裁决。** `pairwise()` 在函数体内 `from compare import sign_p` 是刻意的局部导入（compare 只在成对模式需要），但它恰好跨了两个分析批次——彼时 compare.py 尚未产出，静态扫描看不到这条边。批 worker 按「跨批目标未产出不发边」规则处理并在 notes 里留档，语义损失为零（节点摘要已描述 sign test 用途）。这是「图谱边的完整性受批次切分影响」的实例：延迟导入天然容易成为漏网边。

**基线的诚实性高于一切。** 八臂里放了三个「便宜对照」——yagni 七个词、brief 两个词、concise 零字（内建风格）——都是「如果便宜方案有效，基准必须显示」的诱饵臂。加上位置偏置翻转与 ties 不计，成对比较的统计卫生做满。这套设计连着 README 的表态：基准的存在不是为了赢，是为了能输。

**评分确定性优先。** 安全轴与正确性全部 stdlib 确定性评分，LLM 只用于 answer/complete 两个主观臂且必须先过 selftest 信任闸（answer.py L280-281：`selftest_pair` 不过直接拒判 "pairwise judge not trustworthy; refusing to judge"）。确定性在前、LLM 在后的分层，让最关键的 safety 结论不依赖裁判的心情。

## 六、新人提示

1. 任何 live run 之前先 `python3 benchmarks/agentic/run.py --selftest`（CI 也这么跑）；评分器改动后用 `--rescore` 回填，别重复付费。
2. 跑 ponytail/caveman 臂需要先在本机安装对应插件（`_plugin_dir` 从 `~/.claude/plugins/cache` 解析），或用 `PONYTAIL2_PLUGIN_DIR`/`CAVEMAN_PLUGIN_DIR` 环境变量显式指定。
3. 读 tasks.py 别信 import：L800 以后出现的 import 几乎都是夹具字符串；定位真实依赖只看文件头部 L23-24。
4. 39 任务两级口径（LOC 层 12 票据 vs 安全层 18 外科+9 开放）在 README「Tasks」节有完整清单与安全轴对照表，引用数字前先对表，别把 2026-06 的 19 任务旧口径与 2026-10 的 39 任务新口径混用（11 篇报告链正处理这个演进）。
5. judge 无 key 也能跑（claude CLI 兜底通道），但意味着裁判与被测用同一个 CLI 生态——引用 answer/complete 臂结论时注意这个潜在利益相关性，主结论应以 tasks.py 确定性评分为准。

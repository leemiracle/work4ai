# 11 · config/benchmarks 五配置：三代提交口径的演化档案

> 锚路径根：`/usr-data/data2/repos/agent-repos/agent-projects/SWE-agent/`；250212=250212_sweagent_heavy_sbl.yaml、250225=250225_anthropic_filemap_simple_review.yaml、250522=250522_anthropic_filemap_simple_review.yaml、250526=250526_anthropic_filemap_simple_review_sbl.yaml（均为 config/benchmarks/ 下文件）。行号经 Read/diff 逐一核实（2026-11-22）。

## 一、角色定位：可复现论文提交的"配置即论文"

`config/benchmarks/` 下五个 YAML 是 SWE-agent 团队三次 SWE-bench 提交的完整口径快照：**250212**（2025-02-12，SWE-bench Lite 提交，retry 三臂复合 agent）、**250225**（单臂 Claude 3.7 Sonnet 基线）、**250522/250526**（Sonnet 4 两代，verified→lite 双口径）、**multilingual**（多语言数据集模板）。每个文件头部注释就是复现命令——例如 250526:3 `sweagent run-batch --config ... --num_workers=20`、250526:4 注明 "To fully reproduce, please run from the submissions/250526-sonnet-4-sbl branch"——**配置+分支+命令三元组构成完整实验记录**，这是"配置即论文"的工程化表达。它们是演化关系而非并列关系，diff 读比单读更有信息量。

## 二、内部结构：250212 的三臂复合体

188 行的 250212 是五者中最复杂的：`agent.type: retry`（250212:7）声明这是一个 RetryAgent——框架侧对应 `RetryAgentConfig`（sweagent/agent/agents.py:188-193，`agent_configs` 列表 + `retry_loop` 配置）与 `RetryAgent` 实现（agents.py:257，内部驱动 `ScoreRetryLoop | ChooserRetryLoop`，agents.py:277）。

**三个子 agent 用 YAML 锚点消重**：`agent_configs` 下三个 `type: default` 块共享同一模型（`&model` 锚 250212:11-18，claude-3-7-sonnet-latest + `api_key: $CLAUDE_API_KEY_ROTATION` 250212:13 + cost 1.5/call 75 限额）、同一模板族（`&system_template` 250212:20、`&instance_template` 250212:22-41——著名的五步指令"find→reproduce→edit→rerun→edgecases"）、同一工具束（`&vanilla_bundles` 250212:49-54：registry + edit_anthropic + review_on_submit_m + diff_state 四束）。三臂差异只在注释里那三行：

1. **+filemap 臂**（250212:9 注释）：多一行 `registry_variables.USE_FILEMAP: 'true'`（250212:58）——str_replace_editor 的 Filemap 类按此开关给 view 输出加文件骨架。
2. **vanilla 臂**（250212:79 注释）：纯 `*` 引用（250212:80-94），无增量——三臂对照组。
3. **+state 臂**（250212:95 注释）：`next_step_template` 换成带 Jinja 条件的 diff 版（250212:101-110，`{% if diff %}<diff>...{{diff}}</diff>{% endif %}` + observation），配套 `history_processors` 先用 `remove_regex` 清历史里的旧 `<diff>.*</diff>`（250212:127-131，`keep_last: 2`）再打 cache_control 标记（250212:132-134，`last_n_messages_offset: 2`）——**每步可见累计 diff、但历史里只留最新两处**，上下文工程与缓存友好的折中。

`{{diff}}` 变量的供给者是 diff_state 束的 `_state_diff_state`（本系列 09 篇）。`&submit_review_messages` 锚（250212:59-75）给 review_on_submit_m 注入四步审查话术（重跑复现脚本→删脚本→revert 测试文件→再 submit）。

**retry_loop 是第二层 agent**（250212:135-188）：`type: chooser`、`cost_limit: 6.0`（整个实例全部尝试+评审总预算，250212:137）、`max_attempts: 10`（250212:138）、`min_budget_for_new_attempt: 1.0`（预算不足 1 刀不再开新臂，250212:139）——对应框架 `ChooserRetryLoopConfig`（sweagent/agent/reviewer.py:180-190，`max_attempts` reviewer.py:184、`min_budget_for_new_attempt` reviewer.py:185、`cost_limit` reviewer.py:190）。chooser 自己是一个 LLM（`&chooser_model` 250212:182-188：**o1**、temperature 1.0、`reasoning_effort: "high"`、单实例评审预算 30 刀），prompt 要求读题面+全部 patch 提交后"最后一行只回 patch 序号"（250212:152-155 与 250212:168 双 IMPORTANT 强调），submission_template 还附"最终文件前后 30 行上下文"（250212:176-180）。**外层 chooser 选 patch、内层三臂产 patch**——self-consistency 的评审化变体。子 agent 崩溃时靠 RETRY token 退出（agents.py:219-221 定义三个魔法 token，工具侧打印、RetryAgent 捕获 `_RetryWithOutput` 等内部异常类 agents.py:203-217 控制流转）。

**API key 轮换**是工程细节里最实用的一手：`$` 前缀由框架展开——sweagent/agent/models.py:164-166 看到 `$` 就取环境变量，models.py:170 用 `api_key.split(":::")` 把**三个连续冒号分隔的多 key 池**拆成列表，`choose_api_key_by_thread: True`（models.py:119）按 worker 线程选 key——20 个并发 worker 分摊到 N 个付费账号，这就是 run-batch 大规模评测的账号工程。

## 三、外部连接：五个配置的家族树

```
250212 (retry 三臂 + chooser, claude-3.7)
   └─ 250225 (default 单臂, claude-3-7-sonnet-20250219, cost 2/call 150)   ← 基线化
        └─ 250522 (sonnet-4, subset=verified, cost 3/call 150, +env_variables)
             └─ 250526 (subset=lite, cost 5/call 0, +128k beta header)      ← diff 仅三处
250225 ── multilingual (去 python 措辞 + multilingual_setup 束, 无 model/instances 节)
```

250225（75 行）是三臂实验的"胜出臂固化"：单 `type: default`（250225:7），模型钉版本号 `claude-3-7-sonnet-20250219`（250225:69，而 250212:12 用 `-latest` 浮动标签——基线必须可复现）、cost 2/call 150（250225:71-72）。它**没有 instances 节**，subset/split/evaluate 全走 CLI（250225:3 注释的 run-batch 命令），配置只管 agent 侧。

250522（92 行）起配置内联 instances：`subset: verified`（250522:9）、`shuffle: true`、`evaluate: true`、docker `--memory=10g`（250522:15-16），并新增 `env_variables` 五连（250522:57-62）：`PAGER: cat`/`MANPAGER: cat`/`LESS: -R`/`PIP_PROGRESS_BAR: 'off'`/`TQDM_DISABLE: '1'`——**分页器和进度条全关**，防 agent 上下文被进度条刷屏污染，踩坑后的教训固化。

**522→526 的 diff 恰好三处**（实测 diff 输出）：① `subset: verified`→`lite`（250522:9 vs 250526:10）；② 限额 `cost 3/call 150`→`cost 5/call 0`（250526:88-89，`call_limit: 0` 语义为不限制调用次数——models.py 的限额判断 `0 < limit < cost` 才触发，0 即关闭该维度）；③ 新增 `completion_kwargs: {'extra_headers': {'anthropic-beta': 'output-128k-2025-02-19'}}`（250526:93）——开 Anthropic 128k 输出 beta，给长 thinking 的 Sonnet 4 松绑。两代头部各自指向不同 submissions 分支（250522:4 `250522-sonnet-4-sbv`、250526:4 `250526-sonnet-4-sbl`），同源模板分叉维护。

**multilingual**（66 行）是横向变体：instance_template 措辞从 "a python code repository"（250522:26）改为 "a code repository"（anthropic_filemap_multilingual.yaml:13），第 2 步指令删 `python <filename.py>` 改中性的 "using the bash tool"（multilingual:24）；bundles 首位插 `tools/multilingual_setup`（multilingual:37）——即 09 篇那个洗环境的零命令束。注意它**既无 model 节也无 instances 节**（multilingual:4-66 全是 agent.templates/tools）：刻意的最小模板，模型与数据集由使用者按 Multilingual 数据集自行指定。

## 四、数据流：一条实例在 250212 口径下的生命周期

`run-batch` 读配置→按 `instances`（CLI 或内联）取 SWE-bench 实例→为每实例起 docker（`--memory=10g`）→RetryAgent.setup（agents.py:292-305，记 `_traj_path = {instance_id}.traj`）→逐臂跑子 DefaultAgent：工具束经 `sweagent/tools/tools.py` 装载（upload bundles + PATH 注入 + registry 种子，tools.py:262 与 tools.py:296-300）→模型按 `choose_api_key()` 从 key 池取 key（models.py:172）→agent 循环里 edit/submit 与 review_on_submit_m 的 SUBMIT_STAGE 状态机互动（09 篇）→臂产出 patch 或以 RETRY/FORFEIT token 退出→chooser 汇总全部提交（`max_len_submission: 5000` 截断，250212:181）让 o1 选优→超 `cost_limit: 6.0` 或 `max_attempts: 10` 强制收束→全部成本进 `_total_instance_stats = 子臂累计 + 评审模型开销`（agents.py:281-284 的合计口径）。轨迹落盘后 `--instances.evaluate=True` 走 SWE-bench 评测。

## 五、设计决策：四个可迁移的做法

1. **YAML 锚点做消融实验**：250212 三臂 130 行全靠 `&`/`*` 锚点共享不变量，每臂只暴露自变量（filemap/state/无）——配置 diff 即实验设计，人审一眼看出消融轴。比三份全量文件（250225 起的后代反而退化成全量复制）更抗漂移。
2. **双层预算体系**：内层 per-instance（cost/call）管单臂失控，外层 retry_loop `cost_limit + min_budget_for_new_attempt` 管总投入——"还剩多少钱够不够再试一次"是显式判断（reviewer.py:185），不是事后发现超支。
3. **chooser 用强模型做弱格式任务**：o1 + reasoning high 只为输出一个序号（250212:152-168 双重 IMPORTANT 锁格式）——评审任务的难点在判断不在生成，模型档位花在刀刃上；而 `Disregard all testing code`（250212:149）把评测阶段已处理的因素从评审输入剔除，避免 chooser 被测试代码质量带偏。
4. **环境噪音治理进配置**：250522 的 PAGER/TQDM 五连（250522:57-62）说明 agent 观察流的污染源不止模型侧——工具侧的进度条、分页器同样毁上下文，且这类治理必须在容器 env 层面做（每条命令都会继承）。

## 六、新人提示

- **复现先切分支再跑命令**：每个 YAML 头部注释的 submissions/* 分支与配置配套（250526:4），master 上的工具束可能已演进，直接跑会得到"近似复现"。
- **key 池拼法是三个冒号**：`CLAUDE_API_KEY_ROTATION="sk-1:::sk-2:::sk-3"`（models.py:170），不是逗号/分号；`$` 前缀只用于 api_key 字段，别处环境变量走 env_variables。
- **call_limit: 0 不是"禁止调用"**：是"不限制"（250526:89）；真要禁用得用极小值。同理 `per_instance_cost_limit: 0` 在 models.py:377 的判断 `0 < limit < cost` 下也是关闭。
- **改 prompts 认准锚点链**：五步指令在 250212 里是 `&instance_template`（250212:22），三臂共享；想只改一臂必须先解除锚点复制一份，否则看似改一处实际三臂全变。
- **multilingual 模板是半成品**：没有 model/instances 节，直接 run-batch 会报缺参——先补 `model:`（配 api_key）与 `instances:`（Multilingual 数据集配置）再跑。
- **diff_state 与 +state 臂是两个东西**：diff_state 束只负责把 diff 写进 state.json/供 review 用；"+state"臂的每步 diff 注入靠 next_step_template 的 Jinja `{{diff}}`（250212:101-110）+ history_processors 清洗——前者是数据生产，后者是数据消费。

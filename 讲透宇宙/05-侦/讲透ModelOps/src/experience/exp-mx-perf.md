---
line: mx-perf
line_root: /usr-data/data2/aiplus/mx-perf
status: 进行中
updated: 2026-12-09
sources: [PROGRESS.md, DECISIONS.md, FEATURES.md, README.md]
---
# 经验卡 · 沐曦 C500 算子+量化双引擎性能 agent：契约化晋升门＋零 LLM judge＋自我提升回路（mx-perf，进行中）

> 读法：结论后挂「线内锚」〔文件:L行〕（相对 line_root）；数字照台账原文；节点用别名（节点 13），内网地址不写。glm-5.3 工人提炼，主会话逐锚回源抽验。

## 1. 目标与约束

- 目标＝高性能计算及自我提升的 agent（用户令 12-07）〔PROGRESS.md:L73〕：在沐曦 MetaX C500／MUSA-MACA 栈上做算子＋量化优化，两引擎一 harness——算子引擎（KDA 式 契约→草稿→单候选迭代→证据→晋升）＋量化引擎（QDA 式 配方搜索→KL/gencheck→handin）〔README.md:L7〕。
- 环境＝本机无 GPU，编译运行全在节点 13（4×C500 64GB；内网地址见源件 L14）；算子轨 `luowz-dev` 容器、量化轨 vllm-metax 0.11 镜像，均未起〔README.md:L14〕。
- 方法论约束：晋升唯一依据＝`_judge/ledger.jsonl` 读数经 `mxp promote` 判定，agent 只 `--submit` 交快照、评估参数全在 judge 面（D11）〔DECISIONS.md:L15〕；GPU 长战役先报三档（D8）〔DECISIONS.md:L12〕。

## 2. 模型与引擎（用了什么、为什么）

- 模型分工（D4）＝执行者 glm-5.3 写码／审查 oracle glm-5.4／judge 零 LLM 确定性脚本——确定性才可复现；否决「judge 用 LLM 判读」（不可复现＋成本红线）〔DECISIONS.md:L8, README.md:L7〕。
- 引擎本体＝薄 CLI `mxp`（纯 stdlib）；对 musa-kernel-suite 只依赖稳定面 facts/templates/runner（@6fdd838），不 import 未定型的 `env/` 接口（D1/D10）〔DECISIONS.md:L5, L14〕。
- 评估底座＝KernelBench，候选入口契约＝原生 `ModelNew`（`eval.py:164/197` 实证唯一入口，D15）〔DECISIONS.md:L19, PROGRESS.md:L77〕。
- 镜像/硬件实证（12-07）：本地仅 0.11.0-maca.ai3.3.0.11（33.6GB）与 vllm-omni-metax:0.22.0（47.8GB）、无 0.28.0；`luowz-dev` 容器在但停（Exited 137）〔DECISIONS.md:L35〕；MUSA-FACTS 写 2 卡实为 4 卡〔DECISIONS.md:L27〕。

## 3. 关键决策

1. 不 fork QDA（27k 行三包绑定、NVIDIA kernel 依赖改不动），学设计搬骨架自建（D1）〔DECISIONS.md:L5〕。
2. 候选执行隔离 v1＝远端 `trial.py` 子进程（`python -I`、held-out 经 stdin 用后即删、参考解在不加载候选的独立子进程计时）＋诚实声明无 OS 级防线（D12）〔DECISIONS.md:L16〕；远端目录分治——agent 目录与 judge 目录互不读写（D13）〔DECISIONS.md:L17〕。
3. speedup 口径（D16）＝独立参考解按 shape 组合计时／trial kernel 计时取 median；trial 内 `ref_runtime` 只做漂移哨兵（>50%→`remote_error`）〔DECISIONS.md:L20, PROGRESS.md:L78〕。
4. ledger 行级 HMAC 不做（D17）：同机同用户密钥无处藏＝安慰剂；只做 `source_sha` 核验堵「同名换源记功」〔DECISIONS.md:L21〕。
5. v2 自我提升＝append-only 经验事件账本＋四态状态机（退役要 2 条独立反例）＋引用记账只认 `--submit` 快照（D19/D20）〔DECISIONS.md:L42-43〕；agent 断言 A 表住 `_judge/`、judge 只复测数值不审语义（D21）〔DECISIONS.md:L44〕；meta-track 元评测＋「episode 0 先于第一条 lesson」（D22）〔DECISIONS.md:L45〕。
6. 负向证据白名单（D23）：仅非有限值/超速旗标 reject 与实测噪声带 `delta_rel ≤ −2σ_rel` 算反例；`correctness_fail` 不作技术反例——与 oracle 的偏离、用户可推翻〔DECISIONS.md:L46, PROGRESS.md:L52〕。
7. 真值表经 doctor＋冒烟重验、不手改，无数据标 unknown（D7）〔DECISIONS.md:L11〕。

## 4. 结果与证据

- 代码批 C＋D 收官（12-07）：249 passed、E2E-OK、`_judge` 跑前跑后一致；231→249 passed、15 个 commit〔PROGRESS.md:L67〕；HEAD=9902557、工作树干净〔PROGRESS.md:L4〕。
- oracle 审查链：复核 2＝BLOCK（3 BLOCK/7 major/15 minor）〔PROGRESS.md:L100〕→ 复核 3＝PASS-with-conditions（282 行）〔PROGRESS.md:L56〕→ 规格 v2.1 复核 4a＝PASS-with-conditions（242 行）〔PROGRESS.md:L68〕→ R-1..R-16 全落 v2.2-draft〔PROGRESS.md:L69〕。
- v2 规格首轮三大 BLOCK：元评测两 episode 共用工作区可伪装／三指标算不出可刷／A 表落 agent 可写的 `docs/`〔PROGRESS.md:L45〕。
- FEATURES 现状：24 条 passing／5 条 not_started（F25–F29＝v2 代码批未落地）／1 条 active〔FEATURES.md:L31-37〕。
- 五问探针（11-30 只读仓）：10 对矛盾＋3 地图空白；最典型＝退出码写反（`queued` 实为 exit 0、`Refused` 才是 3）〔PROGRESS.md:L109, DECISIONS.md:L32〕。
- S 表 41 行 oracle 逐行回源：证据层级原始 12／notes 2／报告层 11／部分 9；MISMATCH 2（S-18、S-28 `mcppc`→`libmppc`）、锚不符 2、S-41 不可验〔DECISIONS.md:L36〕。

## 5. 坑与教训

- 第 20 次死机恢复（12-07 09:48 冻屏）：上轮 fixer/oracle 死前零落盘、transcript 随页缓存丢→**不可复活只能重派**；判活看盘上产物与 `git status`〔PROGRESS.md:L31-32〕。
- 1302 两例均 `SendMessage` 复活（保留 transcript）：oracle 10:19 死→复活并追加「先建骨架、逐段落盘」；fixer 10:59 死时 M5 半截→复活后收工 25 PASS〔PROGRESS.md:L37, L40〕。
- 孤儿实验量具坑：capture_output 接被测驱动 stdout，孤儿 trial 继承管道写端→ctrl 臂也读成「已死」——**测量管道把结论写反**；须把 stdio 重定向到文件〔PROGRESS.md:L62〕。
- `PDEATHSIG` 只管 trial 本身，其子进程（ninja/编译器）SIGKILL 路径不随动〔PROGRESS.md:L63〕。
- 空沙箱跑验收第一步就败：`calibrate --dry-run` 先读任务配置——沙箱要先 `heldout init`〔PROGRESS.md:L43〕。
- 量具自坑三条（检查脚本错非代码错）：`--parent` 相对路径；动态子命令被 `cli.main` 重建→monkeypatch 真子命令；`TRIAL_SRC_TEXT` 行尾注释致正则失配→AST 取常量〔PROGRESS.md:L42〕。
- e2e 夹具阈值 10→1000：F4 语义下夹具 speedup≈393 应被正确拒绝——按新语义调夹具而非放松判定〔PROGRESS.md:L60〕。
- 任务书「以规格 v2.1 为准」是笔误应为 v2.2——派发提示须带勘误〔PROGRESS.md:L4〕。

## 6. 可复用资产

- `docs/hw/METAX-STACK-FACTS.md`：S-01..S-41 栈级事实六列表（带 cuda-stack 证据锚＋逐行证据层级）〔DECISIONS.md:L22, FEATURES.md:L31〕。
- `docs/judge-runbook.md`（judge 引导链）＋`docs/review/2026-11-30-five-questions.md`（10 矛盾处置表）〔PROGRESS.md:L82〕。
- `docs/lessons-vocab.md` 受控词表（technique/family/pitfall）〔PROGRESS.md:L70〕；两份规格 v1.3＋v2.2 在 `docs/superpowers/specs/`〔PROGRESS.md:L82, L69〕。
- FEATURES 三元组门禁 37 行全可本地零 GPU 验证〔FEATURES.md:L1, L8-37〕；agent 卡＋skill 已装 `~/.claude/`（F19）〔FEATURES.md:L26〕。

## 7. 未决与边界

- v2 代码批（fixer#2，V1–V7）12-07 18:16 已派、定 22:00 收工〔PROGRESS.md:L4〕；PROGRESS 止于 12-07 18:40 节、无收工回报，F25–F29 仍 not_started〔FEATURES.md:L32-36〕——收工与否台账未说明。
- 待用户裁决：GPU 战役三档（最省 ~1 GPU·h／精简 ~4 GPU·h／全量数天）〔DECISIONS.md:L12, PROGRESS.md:L28〕；`luowz-dev` 点火〔PROGRESS.md:L28, DECISIONS.md:L35〕。
- 硬闸门：开任何 GPU 任务前先 `heldout init --meta --episode 0`（否则 exit 3）〔PROGRESS.md:L28, L52〕。
- 台账自矛盾两处、采信 12-07 勘误行：①D18 原写「S-01..S-40」实为 S-41〔DECISIONS.md:L22, L36〕；②D18 原写「点火配方未在盘」实为「容器在但停、可恢复」〔DECISIONS.md:L35〕。
- 未验证项不得编造：vllm-metax 量化格式支持面、2026-09 真值表现状〔PROGRESS.md:L119〕。

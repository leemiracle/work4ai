# 11 · 基准结果报告链：十份报告与两次诚实化重建

> 锚定范围：`benchmarks/README.md`（111 行，方法论总览一）、`benchmarks/agentic/README.md`（201 行，方法论总览二）、`benchmarks/results/` 十份带日期报告（2026-06-12 ×2 至 2026-10-07）、根 `README.md` 头条数字段

## 一、角色定位

09/10 篇的测量体系产出的数字最终都要落在纸上。`benchmarks/results/` 的十份报告按日期命名，构成这个项目最独特的资产：一条**自带勘误与废黜机制的实验记录链**。它不是营销材料堆——最著名的两份报告分别是「承认基线注水」和「承认自家数字被自己的插件污染」；负结果（小模型无增益）与反转结论（OpenAI 推理模型上反而更贵）原样保留在链上。两份 README 是方法论总览：`benchmarks/README.md` 管单发体系+头条数字索引，`benchmarks/agentic/README.md` 管 agentic 体系（10 篇已拆）。

链的时间轴本身就是项目史：2026-06-12 两份（v1 时代的 caveman 对比与 v4 硬化验证）→ 06-15 小模型负结果 → 06-16 两份回应 issue #65（评分器 bug 修复+弱模型健壮性审计）→ 06-17 两份（成本复现+被废黜的 agentic 安全报告）→ 06-18 诚实化重建 → 06-22 回应 #245/#217 的理解力基准 → 10-07 Ponytail 5 收官头条。

## 二、内部结构

十份报告按功能分四组：

**演进组（06-12 ×2）**：`caveman-vs-ponytail` 是 v1 时代的原始对比（n=1 每格，自注噪声大）；`v4-hardening-vs-caveman`（125 行）验证 v4 硬化规则对 caveman 的胜出，头注释保留了 `C:\dev\ponytail-bench` 的 Windows 路径痕迹与「specs 重构、原版未保存」的诚实声明。

**负结果与修复组（06-15/06-16 ×3）**：`llama3.2-local` 记录本地 3.2B 小模型上 LOC 效应淹没在噪声（n=5 中位 +26%、另一组 n=3 -17% 聚合翻号）、时间反慢 10-15%——结论是 ponytail 为 Claude 级指令跟随能力校准，小模型只付指令成本不获代码节省；其头部「Updated 2026-06-15」勘误注记录 LOC 计数器早期只数围栏块、小模型裸输出被低估的 bug。`correctness-gate-fix`（113 行）回应 #65「ponytail 降正确率」：社区报告的 gpt-4.1-mini 大跌（10/15 vs 15/15）主因是评分器自身两 bug——裸代码被判「无代码块」（74 失败中占 41）与 debounce 任务测了提示词没要的交付物（占 31）；修复后干净复现双双 100/100。`robustness-audit` 用 12 个经典边缘陷阱（off-by-one/n=0/闰世纪/减法罗马数字）×两个弱模型证明 ponytail 保持基线平价。

**诚实化重建组（06-17/06-18）**：链的戏剧核心，见「设计决策」节。

**收官组（06-22/10-07）**：`issue-245-217-comprehension` 处理「懒错了地方」的两条批评（#245 最短 diff 反射贴最近症状不做端到端追踪；#217 阶梯 2-4 档只覆盖项目外复用、缺「本项目已写过」档）——报告驱动了规则修订（AGENTS.md 的 `grep every caller` 与 `in this codebase` 两条不变量即源于此，07 篇 L45-46 已证）。`2026-10-07-agentic`（186 行）是现役头条：Ponytail 5 对 v4.13.0 与无技能三方同场（Opus 5.5、39 任务、每格 5 runs、时间漂移三臂同担），产出到 -53% LOC/-45% 输出 token/-26% 成本/-41% 时间、隐藏检查 97%、98% 危险逻辑带测试（无技能 68%）；并附盲比 110:67 胜 v4 与六个安全任务 30 runs 全过。

## 三、外部连接

图谱把消费关系画成扇形：**五处 documents 边指向 10-07 报告**——根 README、benchmarks/README.md、agentic/README.md、`commands/ponytail-gain.toml` 与 `skills/ponytail-gain/SKILL.md`（gain 命令展示「实测收益榜」，数据源就是这份报告）。`results/2026-06-17-agentic-safety.md -> 2026-06-18-agentic.md` 的 related 边是 SUPERSEDED 关系的图谱投影；`06-17-cost-verification` 向三份 promptfooconfig 发 related 边（其复现命令引用这些配置）。根 README L88 直接链接 10-07 报告作为头条数字的出处（"Method, per-task tables and limits"）。

对外连接方面，链上引用了两个**独立第三方基准**（benchmarks/README.md 表格）：KuldeepB19（2026-06-24，24 任务 480 builds，~44% less code 无正确性回退）与 RicardoCostaGit（2026-06-16，Cursor SDK 多轮 agentic——大完成强制任务上 ponytail 反而更多工具调用与 token）。README 明确声明立场：这些数字是佐证不是官方数字，且只收录插件安装版（往提示词里贴 SKILL.md 是 full 档的粗糙近似会歪曲结果）。

## 四、数据流

报告链的数据流是「测量→报告→勘误→废黜→重建」的循环。单发数字（06-13 中位表）先入 benchmarks/README.md；#126 批评触发 agentic 实验；06-17 首次 agentic 跑出 ~4% 差距几乎发布；自查发现 SessionStart 污染后不在原报告上改数，而是头部加 SUPERSEDED 自注并新写 06-18 报告；benchmarks/README.md 的诚实注记（"Read this number honestly (updated 2026-06-18)"）同步降级单发数字；Ponytail 5 开发期间每条规则改动都必须在配对跑中打败现行版（10-07 报告首段），最终三方同场数字升格为根 README 头条（L37 hero 图、L42 粗体四指标、L88 盲比与安全全过）。复现入口在各报告的 Reproduce 段与两 README——但注意 06-15 的本地复现脚本 `benchmark-local.py` 与 06-16 提到的 `promptfooconfig.gpt.yaml` 已随上游 #1042 清理出 main，需要 `git checkout 08e952d7` 取回（llama3.2 报告节点 notes 明确记载路径）。

## 五、设计决策

**SUPERSEDED 而非静默修改。** 06-17 报告标题就带「: SUPERSEDED」，头部框注写明三点：~4% LOC 结论是测量假象（ponytail 插件的 SessionStart 钩子在**每个臂**都开火，baseline 秘密跑着 ponytail，差距被压扁）；臂隔离修复（`--setting-sources project,local` 排除全局插件+每臂 `--plugin-dir`）后过度构建陷阱特性上降幅 60-94%；安全发现（裸 one-liner 提示词丢防护）经受住检验在新跑中确认。结尾一句 "Kept for history, do not cite the LOC numbers below"——废黜的是数字不是记录。06-18 报告的「A contamination bug we found in our own numbers」一节把「差点发布的错数」过程完整写出。这是实验记录治理的范本：错误结论的可审计消除，胜过从未犯错。

**反转结论照登。** 06-17 成本复现报告的最重一句：gpt-5.5 上 ponytail **贵 39%**、gpt-5.4-mini 贵 26%（仅 gpt-4.1-mini 省 40%）——推理模型上常开规则集的大输入加额外推理 token 超过了短代码的节省。README 头条「47-77% cheaper」也被复现修正为 42-75%（两端各乐观几点）。报告甚至记录了测量学的坑：OpenAI 自动 prompt 缓存把重复提示的遥测清零（cached 计数、cost 归零），三跑只能用 run 1；Anthropic 缓存 opt-in 从不触发所以 Claude 能干净池化；Gemini 臂撞 AI Studio 600/日配额顺延。方法局限本身成为报告内容。

**头条数字有唯一溯源。** 根 README 的每个百分比都能指回 10-07 报告（L88 明示），报告又给出 per-task 表与 limits 节——数字链条从营销页到原始测量全程可追。这与单发时代「README 说 47-77% 而复现 42-75%」的松散形成代际差。

**报告驱动规则演进。** #126→agentic 基准、#65→评分器修复、#245/#217→规则修订+理解力基准：十份报告里四份的直接起因是外部批评。报告不是测量的售后文档，而是规则集迭代的输入端。

## 六、新人提示

1. 引用任何数字先看日期与废黜状态：06-17-agentic-safety 的 LOC 数字被自家头部禁止引用；单发的 80-94% 在 benchmarks/README.md 诚实注记里已降级为「会话基线伪影成分」；现役口径是 10-07 的 -53%（agentic、公平基线）。
2. 「ponytail 省 40-75% 成本」是 Claude 系结论，在 OpenAI 推理模型上反号（gpt-5.5 +39%）——跨厂商引用必须带上 06-17-cost-verification 的方向性警告。
3. 复现历史实验前先 `git log` 查 #1042：本地小模型脚本与旧 gpt 配置已从 main 删除，锁定 commit 08e952d7。
4. 写新报告时遵循链上格式：标题带日期、TL;DR 先行、方法可复现段、负结果/局限明示——这份链的读者包括未来的维护者与挑刺的社区，格式就是可信度。
5. 十报告两 README 的阅读顺序建议：benchmarks/README.md（头条+单发史）→ 06-18 与 10-07（两次重建的现役结论）→ 其余按日期当项目史读。

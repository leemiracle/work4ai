# 09 · continuous-learning 双代：从"零提取钩子"到"instinct 观测体系"的演进

> 锚点基线 commit `1b3ccb85`。v1 三文件（SKILL.md 123 行 + evaluate-session.sh 69 行 + config.json），v2 十一件 4497 行（wc -l 实测，含 1426 行 instinct-cli.py 与 984 行测试）。02 篇已钉版 v1 的"宣称三步只实现一步"（02-技能生命周期.md §五.4，彼处引的是插件侧 scripts/hooks/evaluate-session.js）；本篇补齐技能侧双胞胎实现、v2 全架构与文档宣称差集。

## 一、角色定位

continuous-learning 是 ECC 的"从使用中学习"线：把会话里的纠错、排错、工作流习惯沉淀成可复用资产。**两代并存是刻意设计**——v1 SKILL.md:19-21 "This v1 skill is still supported, but continuous-learning-v2 is the preferred path for new installs"，v2 SKILL.md:341-346 承诺向后兼容。演进核心命题写在 v1 SKILL.md:112-113 引用的 Homunculus 洞察："v1 relied on skills to observe. Skills are probabilistic—they fire ~50-80% of the time. v2 uses hooks for observation (100% reliable) and instincts as the atomic unit of learned behavior."——**观测手段从概率性技能换成确定性 hook，学习单元从整技能换成原子 instinct**。

## 二、内部结构

### 2.1 v1：一个只做门控的 Stop 钩子

skills/continuous-learning/evaluate-session.sh 全 69 行：选 Stop 而非 UserPromptSubmit 的理由在头注（:5-7 "runs once at session end, lightweight"）；jq 读 config.json 的 min_session_length 与 learned_skills_path（:33-41）；stdin JSON 用 grep -o 抠 transcript_path（:48-52）；`grep -c '"type":"user"'` 数消息（:59），不足 10 条跳过（:62-65）。达标后的全部动作是**两行 stderr 提示**（:67-69）——然后自然 exit 0。**零提取**：不读 transcript 内容、不写任何 learned 技能，把"模式检测与技能抽取"留给模型看到提示后自觉执行。

双胞胎在 scripts/hooks/evaluate-session.js（100 行，hooks/hooks.json:332-338 注册为插件 Stop 钩子）：同样 `countInFile(transcriptPath, /"type"\s*:\s*"user"/g)` 计数达标即退（:87 起）。技能自带 .sh、插件走 .js，逻辑同构路径不同——"技能可独立分发也要能进插件包"的双载体代价。

### 2.2 v2.1：五件套观测体系

- **hooks/observe.sh（428 行，单文件最大）**：stdin 先行（:25-47 python 解析），从 hook 输入 cwd 解析 git 根注入 `CLAUDE_PROJECT_DIR`（:52-72，子目录会话归到项目根）；**五层自动会话防护**（:94-130，注释明示防"ECC 观察自己的 Haiku observer"自环）：入口白名单 `cli|sdk-ts`、`ECC_HOOK_PROFILE=minimal`、`ECC_SKIP_OBSERVE=1`、stdin 带 agent_id 即子代理退出、observer 路径排除（:121 默认 `observer-sessions,.claude-mem`）；随后 source detect-project.sh、追加观测、懒启动 observer（:286-376）、SIGUSR1 节流通知（:384-420，防 #521 重入）。
- **scripts/detect-project.sh（228 行）**：检测走 env `CLAUDE_PROJECT_DIR` → `git rev-parse --show-toplevel`（:58-72）；项目 ID 优先 `git remote get-url origin` 的 sha256 前 12 位（跨机器可移植），退化用路径 hash，最后 "global"（:84-115）；remote URL 剥内嵌凭据再哈希（:96-99），legacy hash 兼容回退（:114-116）。
- **agents/observer-loop.sh（282 行）**：头注即修复声明 "Fix for #521: Added re-entrancy guard, cooldown throttle, and tail-based sampling"（:6-8）；冷却 60s、空闲超时 1800s（:15-16）；观测不足 20 条不分析（:92，MIN_OBSERVATIONS 默认 start-observer.sh:77）；分析取尾部采样（:120）；跑分析用 `ECC_SKIP_OBSERVE=1 ECC_HOOK_PROFILE=minimal claude --model haiku --max-turns ... --print`（:206）——**环境变量闭环防自观察**。
- **agents/session-guardian.sh（150 行）**：三道门 "cheapest first"（头注 :15-19）：时间窗 800-2300（跨零点支持，:35-60）、项目冷却 mkdir 锁（:63 起）、空闲检测 fail-open。
- **scripts/instinct-cli.py（1426 行）**：八个子命令 status/import/export/evolve/promote/projects/prune（:1365-1398）；`parse_instinct_file`（:266）解析 frontmatter；`_find_cross_project_instincts`（:881）支撑"2+ 项目且均分置信度 ≥0.8 晋升全局"（SKILL.md:296-303）。测试 test_parse_instinct.py 984 行——v2 测试量是 v1 全部的 4.7 倍。

## 三、外部连接

v1 挂 Stop hook（SKILL.md:66-82 给 settings.json 片段）；v2 挂 PreToolUse+PostToolUse 双钩（SKILL.md:139-186，插件路径 `${CLAUDE_PLUGIN_ROOT}` 与手工路径两种写法）。v2 数据根 `~/.claude/homunculus/`（SKILL.md:246-271 全目录树：projects.json 注册表、instincts/personal|inherited、evolved/{skills,commands,agents}、projects/<hash>/ 项目隔离）。observer agent 定义在 agents/observer.md（198 行，frontmatter `model: haiku`，:1-5），读项目级 observations.jsonl 检测用户纠错/错误修复/重复工作流三类模式（:47-80）。与 ck（08 篇）的 `~/.claude/ck/` 平行无整合；v1 的 learned/ 输出目录兼容。ECC-Tools GitHub App 可从 repo 历史生成 instincts（SKILL.md:357）。

## 四、数据流

```
v1（10 行流程骨架）：
Stop → evaluate-session.sh 计数门控 → stderr 提示 → [模型自觉提取] → ~/.claude/skills/learned/
v2.1（闭环）：
Pre/PostToolUse → observe.sh（五层防护+项目检测）→ projects/<hash>/observations.jsonl
  → SIGUSR1 节流通知 observer-loop（冷却/空闲/三门卫）→ tail 采样
  → claude haiku 分析（SKIP_OBSERVE 防自环）→ instincts/*.yaml（confidence 0.3-0.9）
  → /evolve 聚类 → evolved/{skills,commands,agents}；/promote 项目→全局
```

## 五、设计决策

1. **文档宣称与实现的差集（本篇主甄别）**：①v1 SKILL.md:26-29 宣称三步 "Session Evaluation → Pattern Detection → Skill Extraction"，脚本实测只做第一步的门控计数（evaluate-session.sh:59-69），后两步零实现；②v1 config.json 声明 `patterns_to_detect`（5 类）与 `ignore_patterns`（3 类）共 8 个键，脚本只消费 min_session_length 和 learned_skills_path 两个键（:38-39）——**其余 6 键是纯文档性配置，无任何代码读取**；③v2 SKILL.md:126-133 宣称项目检测优先级含独立一步 "git remote get-url origin"，实现里 remote URL 只用于**派生 ID 哈希**而非检测定位（detect-project.sh:58-72 检测只走 env→show-toplevel 两跳）——文档把"哈希源"误写成"检测步骤"；④v2 最大差集：**observer 默认关闭**（config.json `observer.enabled: false`，SKILL.md:216-227 配置表自证）——后台 Haiku 观察者是 v2 架构图的核心卖点（SKILL.md:93-101），但默认安装只落观测数据、无人分析，需手动改配置才有学习闭环。
2. **自环防御是 v2 最深的工程投入**：五层防护（observe.sh:94-130）+ spawn 时双环境变量（observer-loop.sh:206）+ 路径排除，三层独立机制围堵"ECC 观察 ECC"递归——这是常驻观测类系统的通用难题，此实现可直接移植。
3. **作用域隔离（v2.1 主题）**：跨项目污染的解法是目录级硬隔离 projects/<hash>/ + 显式 promote 晋升通道（SKILL.md:25-35 对比表），而非软性标签过滤。
4. **v1 的"零提取"也可辩护**：Stop 钩子只发信号、让模型在下一轮自由发挥，避免了在会话结束路径上塞重活；但它与 config 八键的宣称组合起来构成误导——配置像是可调参数，实为摆设。
5. **双载体维护债**：evaluate-session 的 .sh/.js 双胞胎（技能侧/插件侧）逻辑同构，改一处极易漏另一处；v2 无此问题（observe.sh 单实现双注册）。

## 六、新人提示

- 想"什么都不装先看效果"：装 v1 的 Stop 钩子即可体验提示流；要真学习闭环必须装 v2 且手动置 `observer.enabled: true`（config.json）。
- v2 卸载/暂停的官方开关是 `~/.claude/homunculus/disabled` 哨兵文件（observe.sh:88-92），比删 settings.json 钩子温和。
- 排查"为什么没学到东西"按序查：observations.jsonl 是否在长（防护层是否误杀）→ observer.pid 是否活着 → 是否够 20 条观测。
- instinct 的 confidence 语义（0.3 试探/0.7 自动应用/0.9 核心，SKILL.md:309-316）决定注入强度，调阈值先看 `/instinct-status` 分布。
- 别同时跑 v1 的 learned/ 提取与 v2 的 evolve——两者都会产技能文件，目录不同（learned/ vs evolved/）但语义会叠。

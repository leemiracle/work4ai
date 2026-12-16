# ponytail 技能候选（自评 9/10 直列）

> 用户令：单仓完成即写技能候选节，自评 9/10 的模式直接列。CAPABILITY.md 是五类 18 条底账，本文件只列可落地为 skill 的完整配方。

## 9/10 直列

### 1. 多副本资产机器锁三件套（源自 a1+a2+d1）
- **完整配方**：
  - **锁强度分级**：全等副本（差异只在宿主专有头）→ 剥头后逐字节比对（check-rule-copies.js:19-37，.mdc/.kiro stripFrontmatter、裸 markdown 只 trim）；结构性不同的双真源 → 降级金丝雀不变量抽查（:44-56 十条逐字短语，两源都必须含）；生成型副本 → 生成器入仓（正文 verbatim 只重写 frontmatter）+新鲜度测试（build-openclaw-skills.js + tests/openclaw-skills.test.js）。
  - **外部锚点**：版本互检之外补 release tag 相等检查（check-versions.js:60-70，GITHUB_REF_TYPE=tag 时共享版本必须等于 tag 剥 v）——互检防不住集体 stale（v4.8.0 四 manifest 集体 4.7.0 全绿 #260/#262）。
  - **守卫位置**：两道脚本闸放 CI 最前（test.yml:29-33，最便宜的检查先跑）；canonical 剥掉对外无意义的私有段再比对（:15-16）；升级路径写进头注释（"金丝雀漏过真实漂移就改为生成副本"）。
- **为什么 9/10**：一句话可执行（"互检之外必须有外部锚"）、有真实发布事故背书（头注释即事故报告）、三档锁各有明确准入判据；任何多 manifest/多副本仓今天就能用。
- **落点**：新 skill `canonical-source-locking`（或并入 harness-engineering 的完成判定节）；锚证 check-rule-copies.js 全文 74 行+check-versions.js 全文 77 行——两个脚本就是教材。

### 2. 宿主钩子进程生存契约（源自 a5）
- **完整配方**：事件钩子是短命子进程，三条硬契约+一条 Node 课：①stdin 永不阻塞=1s ref'd 兜底定时器+stdin error 恢复+exit on 'end'（**定时器必须 ref'd**——unref'd 兜底配被卡死的 ref'd stdin 永不排程=死代码 #790；Windows PowerShell 包装吞管道 JSON #443）；②stdout 必须 fs.writeSync 同步写（异步管道写被 process.exit 杀掉 #1043）；③一切解析失败 fail-open（坏正则当无 matcher、坏 stdin 当新会话、用户正则包 vm.runInNewContext timeout 100 防回溯炸弹 #658）；配套=temp+rename 原子拷贝防并发会话读半写文件（COPYFILE_EXCL+renameSync）。
- **为什么 9/10**：写给 Claude Code/任何宿主跑钩子的插件必踩的全集，本仓用 #443/#790/#1043/#658 四个真实事故注释把每条契约的"为什么"都存了档；用户自己的 harness 工程（dsh-android-shell/harness-engineering 线）直接消费。
- **落点**：并入 harness-engineering 新增"宿主钩子工程"节；锚证 ponytail-mode-tracker.js:198-216 + ponytail-runtime.js:104-108 + ponytail-subagent.js:32-75。

### 3. agent 插件多宿主分发架构（源自 b1+b2+a4）
- **完整配方**：一份资产、N 个门面——①真源分层（动态注入用带 frontmatter+强度表的 SKILL.md，静态加载用紧凑 AGENTS.md，金丝雀锁交集）；②宿主适配四档光谱（钩子生命周期→常驻扩展→纯 skills→规则文件拷贝），长尾一张 INSTALL 兜底节收口，"装得上"永远不是障碍；③宿主判定用 env 指纹互斥链（一个组合只命中一个宿主，无自有指纹的宿主落默认分支）；④输出差异收口单一 writeHookOutput 写 N 种形状，每个怪癖注释带 issue 号；⑤状态按宿主分目录+按项目 sha256 分键。
- **为什么 9/10**：2026 年 skills/plugin 生态的通用命题（一个 skill 发 N 个 agent 宿主），ponytail 是 29 宿主/四档光谱的完整工程化样本；env 指纹互斥链+方言矩阵可直接复用到任何新宿主接入。
- **落点**：新 skill `agent-plugin-multihost`（或并入 agent-development 的插件分发节）；锚证 README.md:146+INSTALL.md:208+ponytail-runtime.js:20-33/:110-168。

### 4. 常驻注入的 prompt cache 经济学（源自 b3）
- **完整配方**：常驻系统提示的注入策略三选一，目标都是"每轮少付缓存重建费"——①diff 注入：倒序扫历史里最后一条状态标记，没变就返回 None 零成本轮（__init__.py:124-132）；②结构化 sections：各插件改自己的段、公共前缀不动（pi-extension/index.js:237-241）；③compaction 双挂：摘要请求也挂同一规则注入，否则压缩后丢规则集+缓存前缀（ponytail.mjs:155-163）；配套=宿主重放事件（compact 重跑 SessionStart）保用户状态不重置（activate.js:176-193）。
- **为什么 9/10**：一切给 LLM 会话做常驻注入的中间件（RAG 前缀/合规声明/人格规则）都撞同一堵墙；三个宿主三种实现互相印证"这不是技巧是经济学"，每个都有 issue 号存档（#953 等）。
- **落点**：并入 prompt-engineering 或 deepseek-agent-design 的上下文管理节；锚证 __init__.py:122-132 + pi-extension/index.js:230-253 + ponytail.mjs:153-163。

## 8/10 观察（未达直列，留档）

- **预算制代码地图**（c2）：2000 字符 names-only 索引+SHARED 优先+grep 兜底两级设计漂亮，但单文件 111 行配方简单易重推导，先做武器库条目等第二场景（如给 RAG 做 cheap codebase overview）再升格。
- **transcript 回灌+空值哲学**（c3）："an empty cost beats a guessed one" 是度量工具的普适价值观，但定价表内嵌属本仓特定；detached 后台三件套已在 #2 的配方里。
- **createRequire 桥+Python 镜像钉**（c1）：技术本身是标准姿势；真正可迁移的是"镜像注释互相钉死"的双写纪律（#571 实证），配方可并进 c1 所在的跨语言适配层讨论，独立成卡增量有限。
- **onboard_prep tour title 容差修复项**（e3）：是 pipeline-bin 的待修 bug 不是 ponytail 的资产——修复动作明确（:54 改 s.get("title") or s.get("name", "")），修完即闭。

## 汇报线

四条 9/10 候选已列完整配方与落点（两条新 skill 建议线：canonical-source-locking、agent-plugin-multihost；两条并入现有 skill 线：harness-engineering 钩子节、prompt-engineering cache 节）。CAPABILITY.md 是五类 18 条底账（a5/b3/c3/d3/e4），锚证全部 2026-11-21 现场重核，自家 ONBOARDING 两处口径漂移（CSV 15→16 列、INSTALL 22→21 节）已勘误入 e1。

# 06 · 增量三件套 —— hooks 触发、staleness 判定与指纹分级

> 源码：`hooks/hooks.json`（25 行）+ `hooks/auto-update-prompt.md`（321 行）+ `core/src/staleness.ts`（90 行）+ `fingerprint.ts`（385 行）+ `change-classifier.ts`（143 行）+ `persistence/index.ts`（182 行，commit fb1356a）

## 一、角色定位

全量分析（篇 4）是重炮，日常演化靠增量。这套体系回答三个问题：**何时触发**（hooks）、**变了多少**（staleness + fingerprint 三级分级）、**该动多大手术**（change-classifier 四档决策）。设计北极星写在 auto-update-prompt.md L5："变更纯外观（格式化/内部逻辑）时花零 LLM token；只有结构性变化（函数/类/导入/导出的增删）才召唤 LLM"。这是一个把 LLM 调用当稀缺资源、用确定性指纹做守门人的成本工程。

三件套的分工：hooks.json 是**触发器**（commit 后 / 会话启动时向模型上下文注入指令）；staleness.ts + fingerprint.ts 是**测量仪**（git 层粗判 + 结构层细分级）；change-classifier.ts + auto-update-prompt.md 是**手术方案**（四档行动 + 三阶段执行协议）。persistence 是它们共同的地基——meta.json 存 gitCommitHash 锚点，fingerprints.json 存结构基线，config.json 存 autoUpdate 总闸。

## 二、内部结构

**hooks.json 双触发器**：
- `PostToolUse`（Bash matcher，L3-13）：一条 shell 与链——TOOL_INPUT 匹配 `git (commit|merge|cherry-pick|rebase)` 且 config.json 有 `"autoUpdate": true` 且图谱存在 → echo 一段"你必须读 auto-update-prompt.md 并执行"的注入文本。commit 动作本身成为更新信号。
- `SessionStart`（L14-23）：四条件与链——config 开 + meta 在 + 图谱在 + `meta.gitCommitHash ≠ git rev-parse HEAD`（node -p 内联读 JSON）→ 提示图谱过期。会话开屏即体检。
两者都 `|| true` 兜底，任何条件不满足静默通过——钩子永不阻塞正常工作流。

**staleness.ts 三函数**：`getChangedFiles`（L13-29）execFileSync 跑 `git diff <hash>..HEAD --name-only`（异常返空数组）；`isStale`（L34-43）= 有变更文件；`mergeGraphUpdate`（L54-90）增量合并五步曲——按 filePath 圈出受影响节点 ID → 删节点 → **连带删 source/target 触及的边**（L76-78，孤儿边零容忍）→ 追加新节点边 → 刷新 gitCommitHash 与 analyzedAt。

**fingerprint.ts 分级引擎**：`FileFingerprint` 记录内容 SHA-256 + 函数/类/导入/导出的签名快照。`compareFingerprints`（L131-246）判决序：hash 相同→NONE 快路径；任一方无结构分析→保守 STRUCTURAL（L144-150）；否则逐维比对——函数五查（增/删/params 序列化比对/returnType/exported 状态/行数涨缩超 50%，L153-188）、类四查、imports 按 `source:排序specifiers` 序列化比、exports 排序比；有任一 detail → STRUCTURAL，全空 → COSMETIC。`buildFingerprintStore`（L253-291）对无 tree-sitter 支持的文件降级为纯 content-hash 指纹（hasStructuralAnalysis: false），比对时自动落保守档。

**change-classifier.ts 四档矩阵**（L21-87）：structuralCount（结构变 + 新增 + 删除）为 0 → **SKIP**；>30 或 >50% → **FULL_UPDATE**；一级目录增删（detectDirectoryChanges L94-114 只看路径第一段）或 >10 → **ARCHITECTURE_UPDATE**（重跑分层与导览）；其余 → **PARTIAL_UPDATE**（只重分析受影响文件）。

**persistence/index.ts**：`sanitiseFilePaths`（L38-67）是隐私工程——节点绝对路径一律转相对，根外路径剥到 basename，开发者目录结构永不落盘；loadGraph 默认走 `validateGraph`（L94-101），坏图谱直接 throw。

## 三、外部连接

hooks 依赖宿主（Claude Code）注入 TOOL_INPUT/CLAUDE_PLUGIN_ROOT 环境与文本通道；auto-update-prompt.md 复用 /understand 的 file-analyzer/architecture-analyzer 子代理（L318 注释明言"无独立 prompt"）。fingerprint.ts 被 build-fingerprints.mjs（基线生产）与 change-classifier（决策消费）夹在中间；PluginRegistry 是指纹提取的引擎（L266/L341 的 registry.analyzeFile）。staleness 的 gitCommitHash 与 persistence 的 meta.json 构成闭环：SessionStart 钩子读的正是 persistence 写的。图谱实证：本群文件入边不高（staleness 5 条量级）但全是指向性消费——每条边都是一条增量回路。

## 四、数据流

commit 后的完整旅程：**git commit** → PostToolUse 钩子注入指令 → 模型读 auto-update-prompt.md → Phase 0 零 token 预检（hash 同则止步；git diff 得变更文件；源码扩展名过滤；.understandignore 再过滤——不过滤会把用户排除路径的变更虚报成结构变化、虚假升级 FULL_UPDATE，issue #153 的制度补丁）→ Phase 1 零 LLM 指纹检查：临时 fingerprint-check.mjs 对每个变更文件算 hash、提签名（正则版）、比对 fingerprints.json 三级分类 → classifyUpdate 出四档 → SKIP 只改 meta.json 收工；PARTIAL/ARCHITECTURE 进 Phase 2 派 file-analyzer 重分析变更文件 → mergeGraphUpdate 语义合并（删旧补新）→ Phase 3 条件重跑分层，否则轻量层修补（新文件按目录归层、删文件摘 ID）→ 存图谱 + 更新 meta → **指纹 LOAD-PATCH-SAVE**（L243-290：全量载入→只补变更项→守卫"原文件非空但载入为 0 则拒绝覆写"→全量写回——防一次失败把全部基线清零，下次全员 STRUCTURAL 永久 FULL_UPDATE，#152 的事故碑）。

## 五、设计决策

1. **三级分级的成本语义**：NONE 免一切、COSMETIC 免 LLM、STRUCTURAL 才花钱——把"改注释/改实现体"与"改接口"在测量层就分开，token 预算的守门在 LLM 之前完成。
2. **保守失败哲学**：无结构分析→STRUCTURAL、指纹缺失→全员 STRUCTURAL、脚本失败→按全结构变处理（L309）——宁可多花钱不可漏更新；与提取层的优雅降级（篇 5）一脉相承。
3. **两套指纹口径的张力（诚实注记）**：基线由 build-fingerprints.mjs 用 tree-sitter 精确生成，而 auto-update 的比对脚本用正则提取——auto-update-prompt.md L319 自辩"临时脚本无需全 AST 精度，签名级检测即可"。正则与 AST 的提取面不完全重合（如篇 5 实证的 interface 声明两侧皆盲），极端情况下会出现基线说有、比较说无的漂移；深层修复方向是比对也走 extract-structure.mjs 同构路径。
4. **钩子的克制**：只 echo 文本指令、不直接执行——把"要不要真更新"的决定留给模型按 prompt 协议走，宿主侧零副作用；`|| true` 保证钩子链永不挂。
5. **行数 ±50% 阈值**（fingerprint.ts L182-186）：函数体量剧变即使签名未变也升 STRUCTURAL——承认"实现规模的质变"（如内联展开/巨幅重写）值得重新摘要。
6. **一级目录即架构**（change-classifier L119-124）：topDirectory 只取首段——粗粒度故意的：新建顶层包/删顶层模块是架构事件，深层目录挪动不是。

## 六、新人提示

- **autoUpdate 默认关**：persistence L133 `DEFAULT_CONFIG = { autoUpdate: false }`——钩子静默的第一大原因。排查"为什么 commit 后没更新"先查 config.json 这个开关，再查四条件链哪一环断了。
- **指纹事故的两块碑**：#152（覆写清零→LOAD-PATCH-SAVE 守卫）与 #153（ignore 缺失→虚假升级）都在 auto-update-prompt.md 留了注释——改增量逻辑前先读 L243-290 与 L40-52，历史教训密集区。
- **mergeGraphUpdate 只认 filePath**：节点没有 filePath（concept/module 等逻辑节点）不会被增量删更新——它们由 PARTIAL_UPDATE 的 LLM 批次顺带重写，或沉淀为陈旧节点直到下次全量。审计增量图谱时留意这类"幸存者"。
- **SessionStart 钩子是用户可感知的**：开新会话被提示"图谱过期"即此链路；理解它就知道该跑 /understand 还是直接接受增量协议。
- 相关深读：篇 4（Phase 7 基线生产与三件套的衔接）、篇 5（指纹签名四元组的提取源头）、篇 1（AnalysisMeta/ProjectConfig 类型定义）。

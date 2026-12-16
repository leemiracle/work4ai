# 04 · skills/understand 工具链 —— Phase 0-7 编排与五个确定性脚本

> 源码：`skills/understand/SKILL.md`（861 行编排宪法）+ 同目录 5 个 .mjs + 2 个 merge .py（commit fb1356a）
> 这是"我们流水线每天在跑的东西"的源头：所有讲透 X 仓的 .understand-anything/ 产物都由这套流程生成。

## 一、角色定位

`/understand` 技能是一条 **LLM 编排 + 确定性脚本**的混成流水线：SKILL.md 是给主会话看的执行剧本（每个 Phase 做什么、何时派子代理、脚本怎么调），五个 mjs 是把"曾经的 LLM 工作"下沉为确定性代码的固化层。三个脚本头部注释都自述演进史——scan-project.mjs 开头写它"取代了 LLM 每轮现写 tmp/ua-project-scan.js 再用查表逻辑分类文件的旧流程"（纯规则查寻却按 LLM 计费）；extract-import-map.mjs 取代"LLM 每次产出不一致的正则脚本"；build-fingerprints.mjs 取代"SKILL.md 里签名写错、从未成功产出基线的示例代码"（issue #152）。这条"LLM 做一次→脚本固化→LLM 只做语义"的迁移线，是理解整个插件架构演进的钥匙。

## 二、内部结构

**SKILL.md 的七阶段**（每阶段开头 `[Phase N/7]` 状态行）：

- **Phase 0 预检**（L42-196）：PROJECT_ROOT 解析（含 worktree 重定向——git-dir 与 git-common-dir 不等即为 worktree，输出重定向到主仓根，防会话结束图谱陪葬，issue #133）；插件根八候选探测（CLAUDE_PLUGIN_ROOT 优先，兼容 codex/opencode/pi 等安装位）；决策矩阵（L170-176：--full 强制全量/无图谱全量/hash 未变询问/--review 复用已组装图谱/有变更走增量）。
- **Phase 0.5**（L198-235）：.understandignore 首跑生成（读 .gitignore 去重默认表，全部注释态待用户勾选）+ 确认门。
- **Phase 1 SCAN**（L239-281）：project-scanner 子代理 + scan-project.mjs，产出 scan-result.json（文件清单/importMap/框架叙事）。>100 文件时提醒用户收敛范围。
- **Phase 1.5 BATCH**（L284-298）：`compute-batches.mjs` 一发入魂。
- **Phase 2 ANALYZE**（L301-392）：file-analyzer 子代理每批一个、最多 5 并发；随后 merge-batch-graphs.py 合并 + ID 规范化 + 悬空边丢弃 + tested_by 两遍清理。L343 钉死输出命名契约：必须是 `batch-<i>.json` 或 `batch-<i>-part-<k>.json`——merge 正则静默丢弃其他命名。
- **Phase 3/4/5**：组装审查 → 架构分层（languages/<id>.md + frameworks/<fw>.md + locales/<lang>.md 三级上下文注入）→ 学习导览。
- **Phase 6 REVIEW**（L578-736）：默认路径是内联确定性校验（一段 60 行的 ua-inline-validate.cjs 源码直接写在 SKILL.md 里）；--review 才走 LLM graph-reviewer。
- **Phase 7 SAVE**（L740-807）：**指纹基线必须先于 meta.json 成功**（L746 注释：否则后续每次提交都全员 STRUCTURAL 升级 FULL_UPDATE，#152）；清理走 .trash-<时间戳>/ 延迟 7 天删除（防触发 hardened host 的破坏性动作门，#301）；保留 scan-result.json 省下轮 ~157k token 的重扫（#293）。

**五个脚本的分工**：

- `scan-project.mjs`（802 行）：git ls-files 优先枚举（fallback 递归走查）、core 的 createIgnoreFilter 过滤、内嵌语言/类别双表、行数统计、复杂度分档；产出确定性排序的文件清单。尾部 isCliEntry() 用 realpathSync 双侧规范化判 CLI 入口——防符号链接安装路径下静默变 import（#162）。
- `extract-import-map.mjs`（1667 行，最长）：tree-sitter 提原始 import 后按语言走专路——tsconfig paths 别名解析（parseTsConfigText/loadTsConfigs）、go.mod 模块根、python 包探测（resolvePythonProbe）、java/kotlin/csharp 的 FQN 后缀索引、ruby、php composer autoload 文本解析。逐文件容错（失败记 Warning 该文件 importMap=[]，不炸全局）。
- `compute-batches.mjs`（588 行）：核心是 graphology + Louvain 社区检测把 import 图切成语义批；extractExports 并行读（IO_PARALLELISM=64 分块）+ 串行 tree-sitter（WASM 单线程）；MAX_COMMUNITY_SIZE=35 超限切分、小批合并（MIN_BATCH_SIZE=3/MAX_MERGE_TARGET=25）、Louvain 失败退 count-based（每 12 文件一批）；neighborMap 限量 50 邻居供跨批边兜底；--changed-files 支持增量模式（邻居仍引用全图批号）。
- `extract-structure.mjs`（334 行）：file-analyzer 的确定性结构输入，TreeSitterPlugin + registerAllParsers 与 build-fingerprints 同构。
- `build-fingerprints.mjs`（90 行）：吃 {projectRoot, sourceFilePaths, gitCommitHash} manifest，产出 fingerprints.json 基线；stdout 契约字符串 `Fingerprints baseline: N files` 供 SKILL.md 判成功。

## 三、外部连接

上游是 SKILL.md 剧本与 hooks（PostToolUse/SessionStart 触发 auto-update 时走同批脚本，篇 6）；所有 mjs 都用同一段"两步解析 core"样板——`require.resolve('@understand-anything/core')` 优先、`packages/core/dist/index.js` 兜底、pathToFileURL 包裹（Windows 上裸 "C:\..." import 会炸 ERR_UNSUPPORTED_ESM_URL_SCHEME）。下游消费者：file-analyzer/architecture-analyzer/tour-builder 三个子代理读脚本产物；merge-batch-graphs.py 收割 Phase 2 全部批文件；dashboard 消费最终图谱。与 agents/*.md 九个子代理定义构成"剧本-演员"关系：SKILL.md 是场记，agents 是角色卡。

## 四、数据流

全量路径的文件之旅：**磁盘文件 → scan-result.json**（Phase 1，含 fileCategory 七类标注）→ **batches.json**（Phase 1.5，Louvain 社区即批，batchImportData/neighborMap 随批注入）→ **batch-N.json**（Phase 2，子代理产出 GraphNode/GraphEdge）→ **assembled-graph.json**（merge：ID 规范化/complexity 归一/tested_by 翻转）→ **layers.json + tour.json**（Phase 4/5）→ **knowledge-graph.json + fingerprints.json + meta.json**（Phase 7 三件套落仓）。增量路径复用 compute-batches --changed-files 与 merge（旧图剪枝后写 batch-existing.json 参与合并）。每个中间产物都在 .understand-anything/intermediate/ 下，Phase 7 统一进 .trash。

## 五、设计决策

1. **确定性下沉**：凡纯规则的工作（枚举、查表、解析、比对）逐步从 LLM 语境搬进 mjs——省 token、省延迟、产出可复现。LLM 只剩三块不可替代：语义摘要、层划分、导览叙事。
2. **Louvain 而非按目录切批**：语义社区比目录边界更贴近"一批文件讲一个故事"，让子代理的上下文自带主题连贯性；退路是 count-based，保底可用性优先最优性。
3. **命名契约 + 静默丢弃的尖锐矛盾**：merge 正则对不合规命名静默丢弃是历史包袱，SKILL.md L343 用大段警示补偿——派发后逐一验证 batchIndex 落盘是流水线纪律（我们实践中的"批号覆盖断言"正是这条警示的执行层）。
4. **Phase 7 的顺序铁律**（指纹先于 meta）：失败模式是"新 hash + 空指纹 = 永久 FULL_UPDATE"，顺序约束是对 #152 事故的制度化防御。
5. **.trash 延迟删除**：为一个边缘场景（hardened host 的 freshness 检查）付出 7 天磁盘滞留——安全兼容性高于洁癖。
6. **SKILL.md 参考表落后一代**（L823 起写 13 节点/26 边，源码 21/35）：domain/knowledge 类型加入后文档未追平，读文档者需以 types.ts 为准（篇 1 详述）。

## 六、新人提示

- **跑流水线先读 SKILL.md 的 Phase 0**：八候选插件根解析在符号链接安装（Claude Code 默认）下最容易翻车；worktree 里跑 /understand 产物会丢，重定向逻辑是救命稻草。
- **改批产物命名必读 L343**：任何"融合小批省 token"的优化都必须保持 per-batchIndex 落盘，否则 merge 静默吞掉全部产出。
- **五个 mjs 是自包含 CLI**：都带 isCliEntry 守卫与 stderr-only 日志约定，可直接单测（tests/skill/understand/ 有三个测试文件）——调试某 Phase 时单跑脚本比对产物比整链重跑快一个量级。
- **issues 编号是活地图**：#133/#152/#162/#226/#293/#301 每个都对应一段事故史，SKILL.md 里 grep issue 号能拼出架构演进史。
- 相关深读：篇 5（脚本的底层引擎 tree-sitter 体系）、篇 6（Phase 7 指纹基线如何被 auto-update 消费）。

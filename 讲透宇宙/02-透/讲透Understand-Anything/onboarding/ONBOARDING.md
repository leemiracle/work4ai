# Understand-Anything ONBOARDING.md

> 图谱：571n/1027e/14 层/16 步 @ fb1356a · 插件 v2.7.6

## 1. 一句话定位

把任意代码仓变成可导航知识图谱的插件引擎：tree-sitter 深结构+13 类领域解析器做静态分析，LLM 补语义（摘要/标签/复杂度），产出「节点+边+14 层架构+16 步导览」的 knowledge-graph.json，React dashboard 交互渲染。三宿主插件形态——`.claude-plugin/plugin.json`（Claude Code）、`.copilot-plugin/plugin.json`（Copilot）、`.cursor-plugin/plugin.json`（Cursor），`.claude-plugin/marketplace.json` 为商店入口；工作流写在 `skills/` 8 个 SKILL.md，由宿主 AI 分阶段执行；install.sh 另可把 skills 投放到 12 个 agent 平台。

## 2. 工程骨架与安装

根 `pnpm-workspace.yaml` 声明 4 成员：`understand-anything-plugin/packages/*`（core 引擎+dashboard 可视化）、插件根包（skills/agents/hooks/src）、homepage（Astro 文档站）。根 package.json 的 `pnpm.onlyBuiltDependencies` 白名单 13 个 tree-sitter 原生包——深结构分析的本机编译底座。四份 JSON 描述同一 v2.7.6，copilot/cursor 两份额外带 `"skills"`/`"agents"` 字段。`install.sh` 的 `platforms_table()`（L29-43）列 12 平台，声明目标目录与投放风格（per-skill 链接 vs folder）；`install.ps1` 的 `$Platforms`（L30-41）只 11 个——缺 vibe（坑 8）。

## 3. 目录导览（14 层）

1. **多插件形态与安装入口**：四清单+双安装器，分发到三 AI 宿主与十余平台。
2. **Monorepo 骨架**：根/包两级配置；`.understandignore` 是引擎自举的裁剪声明。
3. **插件宿主运行时**：插件 `src/` 五 builder——understand-chat、context-builder（检索上下文）、onboard/explain-builder、diff-analyzer。
4. **skills 工具链**：`skills/understand/` 7 脚本+SKILL.md 十阶段编排。
5. **core 基础与持久化**：index.ts 124 行 barrel；schema.ts Zod 校验、search.ts 全文+向量检索、增量三件套。
6. **analyzer**：llm-analyzer.ts（`LLMFileAnalysis` L1-9）、graph-builder、normalize-graph、layer-detector/tour-generator 双通道。
7. **语言注册表**：configs/ 40 配置（14 编程+26 标记/配置语言），三 Map 索引。
8. **框架识别**：framework-registry.ts 双索引，按 manifest 识别 11 框架。
9. **tree-sitter 运行时**：plugins/registry.ts 统一三入口；extractors/ 10 语言提取器。
10. **领域解析器**：plugins/parsers/ 12 个轻量解析器，为配置与文档产节点。
11. **dashboard 骨架与 i18n**：App.tsx token 鉴权+五 JSON 拉取、zustand、7 语言包。
12. **图可视化视图**：GraphView/DomainGraphView/KnowledgeGraphView+FileExplorer/SearchBar/FilterPanel。
13. **节点渲染与布局**：7 种 React Flow 节点；ELK（Worker）+dagre+d3-force。
14. **主题与外围**：theme-engine、移动端三件套、TokenGate/OnboardingOverlay/LearnPanel。

## 4. 一次 understand 运行的旅程（Phase 0-7）

主 SKILL 编排十阶段：

- **Phase 0 Pre-flight（L42）**：分全量/增量/`--review` 三路——review-only 复用既有图谱直跳 Phase 6。
- **Phase 0.5 Ignore（L198）**：确认 `.understandignore` 裁剪（大仓不裁则 token 爆炸）。
- **Phase 1 SCAN（L239）**：scan-project.mjs 枚举文件——头注释（L5-9）自述取代按 token 计费的 LLM 扫描器，改 git ls-files+语言表；extract-structure/extract-import-map 出结构与 import 图。
- **Phase 1.5 BATCH（L284）**：compute-batches.mjs 在 import 图跑 Louvain（L42 引包，L247 调用，L380 默认），失败降级字母序切块（L252）。
- **Phase 2 ANALYZE（L301）**：file-analyzer 子代理逐批产出 batch-N.json。
- **Phase 3 ASSEMBLE（L395）**：merge-batch-graphs.py 合并——ID 正规化、悬空边丢弃、tested_by 方向翻转、恢复漏发 imports 边。
- **Phase 4 ARCHITECTURE（L422）**：layer-detector 双通道（路径启发式+LLM，未命中落 other）。
- **Phase 5 TOUR（L505）**：tour-generator 双通道（LLM+Kahn 拓扑）出 16 步导览。
- **Phase 6 REVIEW（L578）**：validateGraph 四级严重度，0 issues 放行。
- **Phase 7 SAVE（L740）**：写 fingerprints 基线、组装终态、清 intermediate（`.trash-<timestamp>/` 缓冲删除，L132）。

## 5. 引擎内部（packages/core）

**LanguageRegistry**（languages/language-registry.ts）：byId/byExtension/byFilename 三 Map（L10-12），register 先过 Zod（L15）；`getForFile`（L38-48）文件名优先于扩展名；`createDefault()`（L57-63）灌内置。**配置面**：configs/ 40 文件，每个声明 extensions/filenames/filePatterns（四类 glob）与可选 treeSitter 段。**FrameworkRegistry**（framework-registry.ts）：双索引（L10-11），`detectFrameworks(manifests)`（L45）按 manifest 内容识别 11 框架（React/Vue/Express/FastAPI/Django/Spring 等）。**tree-sitter 运行时**（plugins/）：PluginRegistry 默认建 LanguageRegistry（registry.ts L17），`getPluginForFile`（L46-50）委托语言判定再查插件表，统一 analyzeFile/resolveImports/extractCallGraph；tree-sitter-plugin.ts 按各 config 的 treeSitter 段 `require.resolve(wasmPackage/wasmFile)` 加载 WASM（L143-146），语言逻辑委托 `extractor.languageIds`（L100），语法失败优雅跳过（L163），无 config 回退 legacy 直载 TS/TSX/JS（L176-182）；extractors/ 10 语言提取器。**领域解析器**（plugins/parsers/）：12 个绕过 tree-sitter 的解析器（yaml/json/toml/env/dockerfile/makefile/markdown/sql/graphql/protobuf/terraform/shell），`registerAllParsers()` 统一注册——本仓大量 `config:` 前缀节点出自这条线。**llm-analyzer**（analyzer/llm-analyzer.ts）：`buildFileAnalysisPrompt`（L19）嵌文件内容要 LLM 返回 `LLMFileAnalysis`（L1-9：fileSummary/tags/complexity 三档/functionSummaries/classSummaries/languageNotes）；`LLMProjectSummary`（L10-16）出项目级三件。哲学：确定性交脚本，LLM 只做判断与概括。

## 6. 增量与持久化

**persistence/index.ts**：落盘根 `UA_DIR=".understand-anything"`（L7），管理四件套；`sanitiseFilePaths`（L38）写盘前绝对路径转项目相对——开发者家目录/用户名永不入图谱。**增量三件套**：fingerprint（内容 hash 判未变）、staleness（过期评估）、change-classifier（变更分级）。**staleness 接线**：`getChangedFiles`（staleness.ts L18）用 `git diff <lastCommitHash>..HEAD --name-only` 取变更，`isStale`（L34）判过期，`mergeGraphUpdate`（L54）五步合并。宿主触发在 hooks/hooks.json 双钩子：**PostToolUse**（Bash matcher）拦截 `git commit|merge|cherry-pick|rebase`，autoUpdate 开且图谱在则注入增量指令；**SessionStart** 比对 meta.json 的 gitCommitHash 与 `git rev-parse HEAD`，不一致提示过期。两钩子均「不询问直接执行」，条件链保证无图谱时静默。

## 7. 新人上手（16 步 tour 提炼 7 步）

1. **装与看**：install.sh 选平台，对目标仓跑 understand，dashboard 看 GraphView+16 步 tour 建立整体感。
2. **读引擎地图**：从 packages/core/src/index.ts barrel 入手，顺 export 找 schema→search→persistence。
3. **跑流水线**：按第 4 节顺序读 SKILL.md 与 7 脚本，体会 scan-project「确定性优先」与 Louvain 聚批。
4. **加语言**：仿 configs/typescript.ts 写配置→configs/index.ts 三处登记→需深结构加 extractor 并配 WASM 包。
5. **懂语义来源**：读 llm-analyzer.ts 的 prompt 构造与 normalize-graph.ts 清洗。
6. **改可视化**：store 集中图层索引与 tour 播放态；布局走 utils（大图 ELK 在 Worker，小图 dagre/d3-force）。
7. **验证与增量**：根 `pnpm test`+core 自有配置各跑；提交后观察 SessionStart 钩子驱动增量。

## 8. 已知坑（全部批阶段实证）

1. **json-schema 死配置**（configs/json-schema.ts）：`extensions: []` 且 filePatterns 四类全空（L5-14）——双空使注册表无入口；TODO（L3-6）自认 `*.schema.json` 先被 jsonConfigConfig 吃掉。
2. **kubernetes 死配置**（configs/kubernetes.ts）：同样 `extensions: []`（L11）且无 filenames（L8-17）——三 Map 均无键；filePatterns.config 虽写 `k8s/*.yaml`（L16）但语言判定过不去，实际全落 yamlConfig。
3. **registry 三段式重复**（configs/index.ts）：41 配置名写三遍——import（L2-42）、数组（L44-87）、re-export（L89-132），约 90 行机械重复，加语言易漏。
4. **tsconfig 逐字段副本**：understand-anything-plugin/tsconfig.json 不用 `extends`，照抄根 12 个 compilerOptions 再补 outDir/rootDir/include——根一改副本即漂移。
5. **swift 无 treeSitter**：configs/swift.ts 全文无该段（仓内仅 12 个 config 声明），Swift 只有 filePatterns，深结构不可用。
6. **三布局并存**（dashboard src/utils/）：elk-layout.ts L1 引 elkjs、layout.ts L1 引 dagre 且 L11 引 d3-force、layout.worker.ts L1 又引 dagre——ELK 在 Worker、dagre 双处，边界须读代码。
7. **vitest shadow 语义相反**：根 vitest.config.ts 聚合（tests+插件 src+dashboard，exclude core）；understand-anything-plugin/vitest.config.ts include 为空数组——注释（L5-7）自述仅为遮蔽根配置。两处跑测试结果完全不同。
8. **install.sh 12 平台 vs ps1 11**：install.sh 表含 vibe（L36），install.ps1 `$Platforms`（L30-41）缺——跨平台清单未同步。

# Understand-Anything 能力提炼卡（CAPABILITY.md）

> 处理仓库的目的=提升自己的能力（用户令）。五类萃取：a)工程模式 b)领域心智模型 c)工具配方 d)方法论 e)反模式坑。
> 素材源：knowledge-graph.json（**571n/1027e/14 层/16 步@fb1356a**）+ 14 批回执勘误 + NOTES-DIGEST 85 条。写手💎增量待回执。

## a) 工程模式

### a1. `satisfies` 编译期注册表校验
- **本质**：41 个语言配置全用 `satisfies LanguageConfig` 对象字面量——类型校验留在编译期、运行时零开销、IDE 补全全保留；新增语言=加一个文件+registry 登记。
- **锚证**：languages/configs/ 全 25+16 文件（批 10/11）。
- **可迁移**：一切插件式配置注册（lint 规则/构建 target/编辑器语言）。**去向**：武器库。

### a2. 三宿主单源插件分发
- **本质**：一份引擎（packages/core）经 .claude-plugin/.copilot-plugin/.cursor-plugin 三清单投放到三宿主——写一次引擎，宿主适配层各 1 个 json+少量壳代码。
- **锚证**：三插件清单（批 9）+install.sh 双平台安装器。
- **可迁移**：一切工具要进多个宿主生态（VS Code/JetBrains/CLI）。**去向**：武器库。

### a3. hooks 驱动的增量触发
- **本质**：PostToolUse 拦 git commit + SessionStart 比对 meta.json gitCommitHash 判图谱陈旧——增量更新不是定时任务而是事件驱动挂在宿主生命周期上。
- **锚证**：hooks.json→staleness.ts 真实接线（批 9 勘误 4）。
- **可迁移**：一切缓存/索引类工具的失效策略。**去向**：**skill 候选**（harness-engineering 互引）。

### a4. 两阶段布局（容器原子+惰性展开）
- **本质**：Stage 1 只布局容器级原子节点，Stage 2 按视口惰性展开内部；>20% 尺寸偏差触发回流但有防死循环闸——大图（4.8MB）可交互的秘密。
- **锚证**：GraphView.tsx 1581 行（批 2）；layerStats.ts 是 #102 冻结的 O(N×K)→O(K) 修复。
- **可迁移**：一切大图/大列表可视化。**去向**：武器库。

### a5. vitest shadow 配置防继承误跑
- **本质**：子包 vitest.config include 显式置空——防根配置向上聚合时重复跑测试；根配置聚合三棵测试树并排除自带独立配置的 core。
- **锚证**：两份 vitest.config 语义相反（批 14 勘误 6）。
- **可迁移**：monorepo 测试编排。**去向**：纯认知。

### a6. 测试夹具合成器（--messy 三档脏数据）
- **本质**：generate-large-graph.mjs 合成 3000 节点测试图谱，`--messy` 注入 Tier1-3 脏数据——健壮性测试不靠真实大仓靠可控合成。
- **锚证**：dashboard/scripts/（批 9 甄别 5）。
- **可迁移**：一切解析/渲染引擎的 fuzz 前置。**去向**：武器库。

### a7. 自举 fixture（仓带自身图谱快照）
- **本质**：knowledge-graph.json 是本插件对本仓自身的图谱快照（@58cfb20a）入库——引擎正确性的活体样本+回归基线，还发 related 边进图谱。
- **锚证**：批 13 勘误 6。
- **可迁移**：工具型仓库的自证模式（dogfooding 的 CI 化）。**去向**：**skill 候选**。

### a8. benchmark 与 src 镜像 lockstep
- **本质**：Vite bundle 无 per-module dist 不可直接 import——benchmark mjs 手工镜像 src 关键函数并在注释声明 lockstep 关系。
- **锚证**：两 benchmark mjs↔layerStats/elk-layout（批 13 勘误 5）。
- **可迁移**：构建产物不可 import 场景的基准测试组织。**去向**：纯认知。

## b) 领域心智模型

### b1. Phase 0-7 图谱流水线骨架（本流水线的源头）
- **本质**：scan→import-map→batches→file-analyzer 语义→merge→layers→tour→finalize（+fingerprints/dashboard）——「静态扫描打底+LLM 语义增强+算法化分层」三段式。
- **锚证**：skills/understand 全链 mjs（批 14）+analyzer（批 9）。
- **可迁移**：理解/设计一切代码理解系统（含竞品 Cursor context 等）。**去向**：纯认知（我们流水线的元认知）。

### b2. 语言支持面的长尾经济学
- **本质**：41 语言每语言 14-30 行配置+按需 tree-sitter wasm——主流语言深做（extractor 专用）、长尾语言薄做（概念词表）、特殊语言走领域解析器（13 个）。
- **锚证**：languages（批 10/11）vs plugins/parsers（批 13）双层结构。
- **可迁移**：一切多语言工具的支持面投资决策。**去向**：纯认知。

## c) 工具配方

### c1. ESM `.js` 后缀相对导入的 TS 解析
- **本质**：TS 源内 `from "./x.js"`（编译输出映射）——静态分析须换算回 `.ts`；本轮 scanner 对此零解析（6/14 批 batchImportData 全空实证）。
- **锚证**：批 9/10/11/12/13/14 全部重扫补偿。
- **可迁移**：一切 TS 仓静态分析。**去向**：武器库（understand 甄别条款 TS 特例）。

### c2. 残链恢复双平台对照
- **本质**：install.ps1 的 LinkType 安全护栏（拒删真实目录）vs install.sh 的 readlink 特征清链——同一问题两平台的守护对称实现。
- **锚证**：批 6 甄别补充。
- **可迁移**：跨平台安装器设计。**去向**：纯认知。

## d) 方法论

### d1. 结构类型锚（Locale = typeof en）
- **本质**：以默认语言对象为类型源，其余语言包必须在结构上逐节对齐——不用代码生成、不用 schema，类型系统自动当对账员。
- **锚证**：locales（批 4 勘误 2）。
- **可迁移**：多语言包/多环境配置的一致性守护。**去向**：武器库。

### d2. 死配置探测法
- **本质**：extensions 空+filenames 空（或被其他配置抢匹配）=该配置在扩展名/文件名探测体系下永不命中——配置注册表要做「可达性审计」。
- **锚证**：json-schema.ts/kubernetes.ts 双空死配置（批 10 勘误 3）；github-actions 仅靠 filePatterns 活命。
- **可迁移**：一切注册表体系（路由表/规则表/语言表）。**去向**：武器库。

## e) 反模式坑

### e1. 安装器平台矩阵不同步
- **本质**：install.sh 12 平台 vs install.ps1 11 平台（缺 vibe）——双平台脚本手工维护必漂移，没有单一事实源。
- **锚证**：批 6 勘误 1。
- **可迁移**：一切多平台平行实现。**去向**：纯认知。

### e2. tree-sitter TS 盲区族（五形态汇总）
- **本质**：`export default X`/`export default memo(X)` exports 计数 0、`export interface` 零提取、组件内嵌套 const 箭头函数不进 functions、vitest describe/it 回调零提取、worker `self.onmessage` 箭头赋值零函数——TS 静态提取的五类系统性盲区（本仓全实证，工人分别用源码补发/节点承载/tested_by 补偿/languaNotes 钉版四种对策）。
- **锚证**：批 1/2/3/9/12/13 各勘误。
- **可迁移**：understand 流水线 TS 特例条款（与 C/C++ 盲区七类并列的 TS 盲区五形态）。**去向**：**skill 候选**（DISPATCH-TEMPLATE 升级）。

### e3. registry 三段式重复
- **本质**：languages/index.ts 132 行中 80 行是 imports→数组组装→export 三份并列清单——新增语言须同步三处。
- **锚证**：批 10 勘误 5。
- **可迁移**：barrel 设计的反面教材（用代码生成或单源数组）。**去向**：纯认知。

### e4. tsconfig 逐字段副本非 extends
- **本质**：插件 tsconfig 与根 tsconfig 逐字段同构而不是 extends 继承——根配置改动不会传播，维护点翻倍。
- **锚证**：批 6 勘误 2。
- **可迁移**：monorepo 配置层级设计。**去向**：纯认知。

### e5. f-string 边端点字面量事故（工艺）
- **本质**：批工人生成期把 `function:{GEN}:...` 写成字面量+file id 漏前缀——内置悬空端点断言当场拦截（「批 36 id 污染」类事故的预防机制生效实证）。
- **锚证**：批 9 勘误 7+批 13 勘误 7。
- **可迁移**：生成器的输出必须过端点存在性断言。**去向**：武器库（工具链自证）。

## 去向汇总（初版 20 条）

| 去向 | 条目 |
|---|---|
| skill 候选 | a3（hooks 增量触发）、a7（自举 fixture）、e2（TS 盲区五形态） |
| 武器库 | a1、a2、a4、a6、c1、d1、d2、e5 |
| 纯认知 | a5、a8、b1、b2、c2、e1、e3、e4 |

## 💎 写手增量（2026-11-20，explain 双组+onboard 精选 4 条）

### a9. export interface 盲区的级联代价（组 1）
- **本质**：TypeScriptExtractor 的 processTopLevelNode/processExportStatement 均无 interface/type_alias 分支——纯类型文件 tree-sitter 提取近乎空手（LLM 兜底）+**指纹分级错位**（类型改动落 COSMETIC 而非 STRUCTURAL，增量更新会漏判）。
- **锚证**：ts-extractor L206-236/L390-470。**可迁移**：静态提取分级的覆盖审计。**去向**：武器库（e2 补强）。

### e6. 文档代差（SKILL.md 13/21 节点）
- **本质**：SKILL.md Reference 表写 13 节点/26 边，源码 types.ts 实为 21/35——domain/knowledge 类型后加文档未追平；同类：scan-project.mjs 还有第四份平行扩展名表（与 configs/index.ts 三段式各自维护）。
- **锚证**：组 1 篇 1/4。**可迁移**：文档即代码的反面（单一事实源检查）。**去向**：纯认知。

### b3. 图谱消费面极简主义（组 2）
- **本质**：dashboard 对 core 的值导入全仓仅两处（SearchEngine+validateGraph）其余皆 type-only——可视化层与引擎层几乎纯类型耦合，louvain 唯一消费方是 containers.ts（社区视图复用 layers 不重算）。
- **锚证**：store.ts:2/App.tsx:2/containers.ts:105。**可迁移**：monorepo 分层解耦的度量（值导入计数）。**去向**：纯认知。

### e7. dagre 时代残迹三件套（组 2）
- **本质**：layout.worker.ts 47 行孤儿（src 零引用）+applyDagreLayout 零调用+@deprecated 注释自辩保留——三重证据的废弃层考古。
- **锚证**：组 2 篇 9。**可迁移**：死代码判定的证据链法（孤儿文件+零调用+自述）。**去向**：纯认知。

## 去向汇总（终版 24 条）

| 去向 | 条目 |
|---|---|
| skill 候选 | a3（hooks 增量触发）、a7（自举 fixture）、e2（TS 盲区五形态） |
| 武器库 | a1、a2、a4、a6、a9、c1、d1、d2、e5 |
| 纯认知 | a5、a8、b1、b2、b3、c2、e1、e3、e4、e6、e7 |

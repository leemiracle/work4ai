# 01 · types.ts —— 全仓类型宪法与图谱 schema 枢纽

> 源码：`understand-anything-plugin/packages/core/src/types.ts`（203 行，本仓图谱 commit fb1356a）
> PageRank 全仓第 1（约 0.20）。注记：图谱入度第一实为 `languages/types.ts`（57 条入边），本文件 40 条居次；PageRank 按入链节点质量加权，本文件的入边多来自 index.ts/schema.ts/extractors 全家等高连接度 hub，加权后反超——两个口径都对，本文采用 PageRank 口径称"枢纽"。

## 一、角色定位

这个文件是 Understand-Anything 引擎的**词汇表与宪法**。整个插件做的一切——tree-sitter 结构提取、LLM 语义分析、图谱合并、指纹增量、dashboard 渲染——最终都落到这里定义的数据形状上。它回答两个根本问题：

1. **一张知识图谱由什么构成？** `KnowledgeGraph` 根类型（L91-99）：`nodes` + `edges` + `layers` + `tour` + `project`。dashboard 的 store、验证器、持久化 JSON 全是它的实例化。
2. **一个"分析器插件"长什么样？** `AnalyzerPlugin` 接口（L195-202）是引擎唯一插件契约：实现 `analyzeFile` 就能注册进 `PluginRegistry`，被 fingerprint/extract-structure/compute-batches 三个脚本统一调用。

它没有一行运行时逻辑——203 行全是 `export type` / `export interface`，不 import 任何东西（连 zod 都不碰），因此任何模块引用它都零传递依赖——这是它能被 40 个文件安全引用的结构性原因。

## 二、内部结构

文件分四个区块，按"离图谱远近"排布：

**区块一：图谱 schema 核心（L1-99）**
- `NodeType`（L2-7）：21 种节点类型的字面量联合，注释钉版分组——5 code（file/function/class/module/concept）+ 8 non-code（config/document/service/table/endpoint/pipeline/schema/resource）+ 3 domain（domain/flow/step）+ 5 knowledge（article/entity/topic/claim/source）。
- `EdgeType`（L10-19）：35 种边类型分 8 大类注释（Structural/Behavioral/Data flow/Dependencies/Semantic/Infrastructure/Domain/Knowledge）。
- `GraphNode`（L39-51）：`complexity` 三档强枚举，`lineRange` 二元组，`domainMeta`/`knowledgeMeta` 是后加的可选挂载点（配合 L22-36 的 KnowledgeMeta/DomainMeta）。
- `GraphEdge`（L54-61）：`direction` 三值 + `weight` 0-1——对应 SKILL.md 的权重约定表（contains=1.0、inherits=0.9、calls=0.8 递减到 0.5）。
- `Layer`（L64-69）与 `TourStep`（L72-78）：分层与导览，`TourStep.languageLesson` 是语言教学挂点。

**区块二：持久化元数据（L101-120）**
`ThemeConfig`/`AnalysisMeta`/`ProjectConfig` 服务于 `.understand-anything/` 目录下的 meta.json 与 config.json：`AnalysisMeta.gitCommitHash` 是增量更新的锚（篇 6 主角），`ProjectConfig.autoUpdate` 是 hooks 触发的总闸。

**区块三：非代码结构子接口（L122-166）**
`SectionInfo`（markdown 标题）/`DefinitionInfo`（SQL 表、GraphQL 类型，L131 注释枚举 17 种已知 kind）/`ServiceInfo`（docker-compose 服务）/`EndpointInfo`/`StepInfo`（CI 步骤）/`ResourceInfo`（Terraform 资源）/`ReferenceResolution`（文档内引用）。七个接口全挂 `StructuralAnalysis` 可选字段（L174-180，"all optional for backward compat"）。

**区块四：插件契约（L168-202）**
`StructuralAnalysis`（L169-181）是结构提取的统一产出：functions/classes/imports/exports 四个必填数组 + 七个可选非代码数组。`AnalyzerPlugin`（L195-202）四个方法里只有 `analyzeFile` 必选，`resolveImports`/`extractCallGraph`/`extractReferences` 全部带问号——弱能力接口。

## 三、外部连接

图谱实证 40 条入边 + 1 条出边，消费方可分四层：

- **门面层**：`core/src/index.ts` 把全部类型 re-export 成 `@understand-anything/core` 公共 API——5 个 skills 脚本 import 时类型链就通到这里。
- **镜像层**：`schema.ts` 用 zod 重写同一套 schema 做运行时校验（`loadGraph` 默认开启，persistence/index.ts L94-101）——类型定义与校验器是两份手工同步的平行实现。
- **实现层**：`tree-sitter-plugin.ts` L31 `implements AnalyzerPlugin` 是全仓唯一运行时实现；10 个 extractor 类通过 `StructuralAnalysis`/`CallGraphEntry` 间接挂靠。
- **消费层**：`fingerprint.ts` L4 只 import StructuralAnalysis 构造指纹；`persistence/index.ts` L3 import 三类型做存取；dashboard 的 store.ts（图谱入度 23，第三名）消费 KnowledgeGraph 全家。

值得注意的**非连接**：`llm-analyzer.ts` 不 import 本文件——LLM 产出类型（LLMFileAnalysis）是独立形状，两套类型在 file-analyzer 子代理的 prompt 层汇合而非代码层（见篇 2）。

## 四、数据流

types.ts 定义的类型在一条端到端流水线上流动：

1. **结构层**：`TreeSitterPlugin.analyzeFile()` 返回 `StructuralAnalysis`（extract-structure.mjs 落盘给 file-analyzer 子代理当确定性输入）；
2. **语义层**：file-analyzer LLM 读结构数据 + 源码，产出 `GraphNode[]`/`GraphEdge[]`（ID 遵循 SKILL.md 的 `file:<path>`、`function:<path>:<name>` 约定——约定在文档，形状在这里）；
3. **合并层**：merge-batch-graphs.py 把批产物拼成 assembled-graph，形状仍是 `KnowledgeGraph` 的 nodes/edges 部分；
4. **校验层**：Phase 6 的 ua-inline-validate.cjs 检查必填字段、悬空边、层归属——是本文件字段定义的脚本化重述；
5. **持久层**：`saveGraph` 写 knowledge-graph.json；`AnalysisMeta` 落 meta.json，`gitCommitHash` 进入 staleness 判定回路（篇 6）；
6. **消费层**：dashboard 读同一 JSON 渲染。

类型在 3→4→5 的每一步都被 JSON 序列化打断，所以"契约"实际靠验证器与 normalization 兜底，而非编译期保证——这是 LLM-in-the-loop 架构的固有形态。

## 五、设计决策

1. **字符串字面量联合而非 enum**：NodeType/EdgeType/complexity 全是 `"file" | "function" | ...`。枚举值直接等于 JSON 里的字符串，跨 JSON 边界零转换成本；代价是没有穷尽性运行时检查，所以 schema.ts 另做 zod 镜像。
2. **必选 analyzeFile + 三个可选方法**：接口分层承认插件能力差异——tree-sitter-plugin 实现了 analyzeFile/resolveImports/extractCallGraph 但没实现 extractReferences；PluginRegistry（registry.ts L62-72）对每个可选方法都做 null 守卫。能力探测模式而非大接口。
3. **文档代差（重要勘误）**：SKILL.md L823-849 的 Reference 表写 "Node Types (13 total)" 与 "Edge Types (26 total)"，而源码注释 L1/L9 是 21/35——多出的 3 domain + 5 knowledge 节点型和 domain/knowledge 边类是 understand-domain/understand-knowledge 技能线后加的，SKILL.md 参考表没跟上。读文档时以源码为准。
4. **lineRange 二元组而非对象**：`[number, number]` 保持 JSON 紧凑，但 L44 带问号——非代码节点（如 concept）没有行定位。
5. **backward compat 靠可选字段堆叠**：StructuralAnalysis 的七个非代码数组、GraphNode 的 domainMeta/knowledgeMeta 都是后世代功能的挂载点，用可选字段而非新接口版本——单一 schema 平滑演进，代价是字段集越来越宽。

## 六、新人提示

- **改这个文件 = 全仓连锁**：动 NodeType 一个字面量，schema.ts、merge 正则、dashboard 过滤器、验证器四处同步；动 AnalyzerPlugin 签名，5 个 skills 脚本 + tree-sitter-plugin + 测试跟改。先 grep 再动手。
- **ID 约定不在代码里**：`file:<path>` 等规范写在 SKILL.md Reference 表与 merge 脚本的 normalization 里，这里只定义 id: string。跨批产物对不上先查 ID 前缀拼写。
- **看分层注释理解类型世代**：5 code 是初代，8 non-code 是配置代，3+5 domain/knowledge 是知识扩展代——快速判断哪些功能后加。
- **21/35 与 13/26 的差异是活教材**：文档落后代码一代，引用数字以 types.ts L1/L9 注释为锚。
- 相关深读：篇 3（languages/types.ts——另一个同名文件，zod 版语言配置 schema）、篇 5（AnalyzerPlugin 的唯一实现）、篇 6（AnalysisMeta.gitCommitHash 的增量闭环）。

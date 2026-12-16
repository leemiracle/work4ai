# 05 · extractors 体系 —— tree-sitter 运行时与十类十二语言的提取矩阵

> 源码：`packages/core/src/plugins/`（tree-sitter-plugin.ts 299 行 + registry.ts 81 + discovery.ts 68 + extractors/ 目录，commit fb1356a）
> 口径注记：任务称"12 语言"——实证为 **10 个 extractor 类覆盖 12 个 language id**：TypeScriptExtractor 声明 `languageIds = ["typescript", "javascript"]`（typescript-extractor.ts L107）、CppExtractor 声明 `["cpp", "c"]`（cpp-extractor.ts L125），其余八类单 id。

## 一、角色定位

这是引擎的**确定性结构层**：把源码文本变成 `StructuralAnalysis`（functions/classes/imports/exports 四元组 + 非代码扩展）。三层职责分明——`TreeSitterPlugin` 管 WASM 运行时与文法加载，`LanguageExtractor` 十个类管"AST 节点类型→结构条目"的语言学映射，`PluginRegistry` 管路由。整条链路被三个 skills 脚本（extract-structure/extract-import-map/compute-batches）与指纹体系共用——一处实现，四处消费。

接口契约是双 implements 体系：外层 `TreeSitterPlugin implements AnalyzerPlugin`（tree-sitter-plugin.ts L31，篇 1 的插件契约），内层十类 `implements LanguageExtractor`（如 python-extractor.ts L102）。外层是引擎级门面，内层是策略对象——策略接口只有两个方法（extractors/types.ts L15-18）：`extractStructure(rootNode)` 与 `extractCallGraph(rootNode)`，语言能力以 `languageIds: string[]` 声明。

## 二、内部结构

**运行时核心（tree-sitter-plugin.ts）**：
- `createRequire(import.meta.url)`（L14）——web-tree-sitter 是 CJS，须造 require 解析 .wasm 路径；
- `init()`（L124-197）：预载 Parser 与全部文法；typescript 特例再补载 tsx 文法（L150-159，失败则 .tsx 回退 TS 文法）；单文法失败仅 console.debug 跳过（L162-166）——**优雅降级是默认性格**；
- `languageKeyFromPath`（L111-118）：.tsx 特判返回合成键 "tsx"；`getExtractor`（L105-109）把它映射回 typescript 提取器（提取逻辑与 TS 全同）；
- `analyzeFile`（L221-250）：parse → extractStructure → **手动 tree.delete()/parser.delete()**（L246-247）——WASM 内存不受 GC 管，漏删即泄漏；
- 构造器向后兼容（L56-96）：无 configs 退 TS/JS 硬编码表；extractors 缺省注册全部 builtinExtractors。

**提取矩阵（extractors/）**：index.ts L26-37 实例化十类进 `builtinExtractors`。python-extractor（353 行）是范式样本：
- `unwrapDecorated`（L85-93）：decorated_definition 解包到内层 function/class_definition——装饰器不丢目标；
- `extractParams`（L12-67）：六类参数节点分派（identifier/typed_parameter/default_parameter/typed_default_parameter/list_splat_pattern→`*args`/dictionary_splat_pattern→`**kwargs`），剔除隐式 self/cls（L22-25）；
- Python 无 export 语法→**顶层函数与类全算 exports**（L98-101 注释钉版）；
- import 双形态（L265-338）：`import os, sys` 的 dotted_name/aliased_import 逐条展开；`from pathlib import Path` 用 node.id 比对绕开 module_name 自身（L310-313）、wildcard_import 收 `"*"`；
- `extractCallGraph`（L144-189）：functionStack 深度优先走查，call 节点取 identifier/attribute 任一形态的被调者，行号 = startPosition.row + 1（AST 零基转一基，全体系统一）。

**公共工具（base-extractor.ts，52 行）**：traverse/getStringValue（剥引号，先找 string_fragment 再正则兜底）/findChild/findChildren/hasChildOfType——五个标准件。

**注册与发现**：registry.ts 的 PluginRegistry 持 plugins 数组 + languageMap（语言→插件），`getPluginForFile` 经 LanguageRegistry 路由（L43-47），三个统一入口（L56-72）对可选能力做 null 守卫。discovery.ts 的 DEFAULT_PLUGIN_CONFIG 从 `builtinLanguageConfigs.filter(c => c.treeSitter)` 推导语言清单（L19-21）——12 个带 treeSitter 字段的语言即插件注册面。

## 三、外部连接

上游：LanguageConfig（篇 3）提供文法坐标（wasmPackage/wasmFile，c.ts L8-9 复用 tree-sitter-cpp 文法）。下游四路消费：extract-structure.mjs（file-analyzer 确定性输入）、extract-import-map.mjs（importMap 之源）、compute-batches.mjs 的 extractExports（neighborMap 导出符号）、build-fingerprints.mjs（指纹基线，与比较逻辑同构）。图谱实证：base-extractor.ts 入度 11、extractors/types.ts 入度 14、LanguageExtractor 类节点入度 12——十类齐刷刷 import 公共件与接口，形成规整扇形。

## 四、数据流

单个文件的结构提取流：`PluginRegistry.analyzeFile(path, content)` → LanguageRegistry 查 config → languageMap 得 TreeSitterPlugin → languageKeyFromPath 得键 → 查预载文法（无则返回空四元组降级）→ parser.parse → `extractor.extractStructure(tree.rootNode)` → StructuralAnalysis 交给调用方 → tree.delete + parser.delete 释放。call graph 是平行支路：同 parse 流程走 `extractCallGraph` 产出 caller/callee/lineNumber 三元组。非代码语言不走本体系——parsers/ 目录的 12 个解析器（yaml/sql/graphql 等）产出七类子结构挂 StructuralAnalysis 可选字段（篇 1 区块三）。

## 五、设计决策

1. **export interface 盲区（重磅实证）**：TypeScriptExtractor 的 `processTopLevelNode` switch（typescript-extractor.ts L206-236）只有六类节点分派——**没有 interface_declaration 与 type_alias_declaration**；`processExportStatement`（L390-470）同样只认 function/class/lexical/variable/export_clause。后果：`export interface X`、`export type Y` 既不进 classes 也不进 exports——对本仓 types.ts 这种纯类型文件，tree-sitter 结构提取近乎空手而归。盲区由 LLM 语义层兜底：file-analyzer 读源码自行发类型节点，SKILL.md 的 class 定义"Class, interface, or type"由 LLM 侧兑现。**确定性层管实现结构，语义层管声明结构**。
2. **策略模式而非 switch-case 巨类**：十语言十文件，每文件自带语言知识，互不污染；加语言 = 加文件 + index.ts 一行，不动运行时。
3. **双 id 复用**：TS/JS 语法结构同源（JS 是 TS 子集级近似）、C/C++ 文法超集——一个提取器声明多 id 即完成覆盖，比复制文件克制。
4. **WASM 手工内存管理**：tree.delete/parser.delete 是 web-tree-sitter 的 C 货币——每个提前 return 的路径（L226-234 空解析分支）都记得 delete，这是写 WASM 绑定的纪律样板。
5. **优雅降级链**：无文法→跳过该语言；无 extractor→空结构；解析失败→空四元组。调用方永远拿到合法 StructuralAnalysis，永不抛——流水线"partial graph is better than no graph"哲学的底层支柱。
6. **init() 预载 vs 惰性加载**：全量预载换同步 analyzeFile——指纹与批处理是密集调用场景，一次 init 摊薄。

## 六、新人提示

- **加新语言提取器的检查单**：新建 extractor 文件（languageIds 对齐 LanguageConfig.id）→ index.ts 两处（export + builtinExtractors 数组）→ 语言配置加 treeSitter 字段。漏掉配置侧则文法不加载、提取器永远闲置。
- **调试"提取为空"三步**：先确认语言有 treeSitter 配置 → 再确认 extractor 的 languageIds 拼写与 config.id 一致（大小写敏感）→ 最后查节点类型名（tree-sitter 各文法的节点命名有方言，如 Python 的 decorated_definition 是 Python 文法特有）。
- **interface/type 声明别指望提取器**：纯类型文件的指纹四元组天然为空——增量比对时这类文件的改动落 COSMETIC 而非 STRUCTURAL，是已知语义偏差。
- **内存纪律**：新写的 parse 路径必须 delete tree 与 parser，长跑流水线泄漏直接 OOM。
- 相关深读：篇 3（LanguageConfig 源头）、篇 1（StructuralAnalysis 形状）、篇 6（提取结果如何变成指纹）。

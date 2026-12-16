# 02 · llm-analyzer.ts —— 语义引擎的 prompt 大脑与响应解析器

> 源码：`understand-anything-plugin/packages/core/src/analyzer/llm-analyzer.ts`（186 行，commit fb1356a）
> 全文件零 import——不依赖 types.ts、不依赖 zod、不依赖 node 内置模块，是 core 包里唯一的纯 prompt/解析模块。

## 一、角色定位

Understand-Anything 是双引擎架构：**确定性引擎**（tree-sitter 提取结构，见篇 5）负责"这个文件有哪些函数/类/导入"，**语义引擎**（LLM）负责"这个文件是干什么的、复杂度如何、和谁相关"。本文件是语义引擎在 core 库中的大脑：两个 prompt 构造器定义"怎么问 LLM"，两个解析器定义"怎么把 LLM 的自由文本收拢回强类型"。

它设计成纯函数模块：输入字符串、输出字符串（prompt）或强类型对象（解析结果），无 IO、无状态、无副作用。这使它成为整个插件里最容易测试的文件——`llm-analyzer.test.ts` 可以直接断言 prompt 文本形状和解析边界行为，不需要 mock 任何东西。

值得注记的定位事实：包内没有任何模块 import 它，唯一消费者是 `core/src/index.ts` L22-23 的 re-export——它是**面向插件安装方/外部工具的编程式 API**。实际流水线跑的是另一条平行路径：`agents/file-analyzer.md` 子代理定义（SKILL.md Phase 2 派发）。两条路径共享同一套语义字段设计（fileSummary/tags/complexity/...），但 prompt 文本各自维护——本文件是"库形态的 file-analyzer"，子代理是"运行态的 file-analyzer"。

## 二、内部结构

四个导出函数 + 两个接口 + 一个私有辅助，按数据流方向排布：

**类型定义（L1-14）**
- `LLMFileAnalysis`（L1-8）：七字段——fileSummary、tags、complexity（三档枚举与 types.ts 的 GraphNode.complexity 对齐）、functionSummaries/classSummaries（`Record<string, string>` 名字到一句话摘要的映射）、languageNotes 可选。
- `LLMProjectSummary`（L10-14）：description、frameworks、layers 数组（每层 name/description/filePatterns 三字段）——这正是 Phase 4 architecture-analyzer 产出的形状雏形。

**Prompt 构造器（L19-76）**
- `buildFileAnalysisPrompt(filePath, content, projectContext)`（L19-43）：模板四段式——角色设定（"You are a code analysis assistant"）→ 项目上下文注入 → 文件路径 + 三反引号围栏源码 → 七字段 JSON 规格。结尾铁律"Respond ONLY with the JSON object, no additional text"（L42）。
- `buildProjectSummaryPrompt(fileList, sampleFiles)`（L48-76）：文件清单逐行 `- ` 前缀拼接（L52），样本文件可选注入（L55-59 逐个 `--- path ---` + 围栏），要求产出 description/frameworks/layers。注意 filePatterns 的说明"Glob patterns or path prefixes"——为后续把文件归层留了模糊空间。

**解析器（L81-186）**
- 私有 `extractJson(response)`（L81-95）：三级降级——先匹配 markdown 围栏 ```` ```(?:json)? ... ``` ````（L83），再捞裸 `{...}` 对象（L89），都不中就原样返回（L94）。这是对抗 LLM"我给你包了代码块"或"加了前后寒暄"的标准缓冲。
- `parseFileAnalysisResponse(response)`（L102-143）：JSON.parse 后逐字段防御——complexity 用白名单集合 `VALID_COMPLEXITIES`（L97）校验，非法值静默归一为 `"moderate"`（L110-116，宁可中庸不可报错）；tags 过滤非字符串项；functionSummaries/classSummaries 只验"是对象非 null"；任何异常 catch 后返回 null（L140-142）。
- `parseProjectSummaryResponse(response)`（L148-186）：layers 数组逐项过滤——只要求 `name` 是 string 就收（L164-167），description 缺失补空串、filePatterns 缺失补空数组（L170-179）。

## 三、外部连接

图谱里它是 analyzer 目录的语义枢纽之一，但连接方式特殊：

- **上游（唯一）**：`core/src/index.ts` L22-23——类型与函数全部 re-export 进公共 API。外部消费者（理论上：任何想在脚本里编程式调用 LLM 分析的工具，如 understand-chat/understand-explain 技能线）从包入口取用。
- **平行对照**：`agents/file-analyzer.md`（子代理定义）——运行时流水线真正执行的语义分析 prompt，其输出协议（GraphNode/GraphEdge 数组）比本文件的 LLMFileAnalysis 更进一步：本文件止步于"文件摘要"，子代理还要产出节点和边。llm-analyzer 是语义分析的**前半程抽象**。
- **概念下游**：`LLMFileAnalysis.complexity` 的三档值与 types.ts L47 `GraphNode.complexity` 完全同构；`LLMProjectSummary.layers` 的形状是 intermediate/layers.json 的直系祖先。类型语义在两条路径间手工对齐，没有编译期约束。
- **测试**：`llm-analyzer.test.ts` 同目录覆盖 prompt 形状与解析边界（fence 提取、非法 complexity、缺字段的容错路径）。

## 四、数据流

以编程式调用为例的完整回路：

1. 调用方读入源码文件，`buildFileAnalysisPrompt(path, content, projectContext)` 拼出 prompt——projectContext 通常来自 Phase 1 扫描得到的项目名/描述/语言列表；
2. prompt 发给任意 LLM（本文件不关心是哪个——无 SDK 依赖，调用方自带传输层）；
3. 响应字符串进入 `parseFileAnalysisResponse`：extractJson 剥壳 → JSON.parse → 逐字段消毒 → 得到 `LLMFileAnalysis` 或 null；
4. 拿到 `LLMFileAnalysis` 后，调用方将其铺进 `GraphNode`（fileSummary→summary、tags→tags、complexity→complexity、functionSummaries 逐 key 生成 function 节点摘要）——这一步的类型转换发生在调用方，本文件到此为止；
5. 解析失败（null）时调用方自行决定重试或降级。

注意第 4 步是设计上的断点：llm-analyzer 刻意不产出 GraphNode，把"语义描述"与"图谱装配"解耦——装配逻辑在流水线（子代理/merge 脚本）手里，库只负责干净的对话层。

## 五、设计决策

1. **零依赖纯模块**：不 import types.ts 意味着类型对齐靠纪律而非编译器——换来的是该文件可被任何上下文（包括浏览器端 dashboard）零成本引用。
2. **complexity 非法值归 moderate 而非报错**（L110-116）：LLM 输出不可信是前提假设，白名单 + 默认值比抛异常更符合流水线韧性原则（partial graph is better than no graph 的同族哲学）。
3. **extractJson 三级降级顺序**：先围栏后裸对象——围栏内容可能是片段而非完整对象，裸对象匹配 `\{[\s\S]*\}` 是贪婪的整段捞取，最后原样返回交给 JSON.parse 报错进 catch。降级链保证"LLM 没守规矩"不等于"解析必败"。
4. **parse 层不 throw 只返 null**：把重试策略的决定权上交给调用方。对比 persistence 的 loadFingerprints（catch 返回 null）——整个 core 包的错误哲学一致：边界函数不炸，让编排层决策。
5. **prompt 里 projectContext 是唯一的"防跑偏"手段**：没有 few-shot 示例、没有 schema 约束输出（非 function-calling 风格）——2024 年前的经典 JSON-mode 做法，靠"Respond ONLY"的措辞纪律 + 解析端容错兜底。若接入现代模型的 structured output，此文件是最直接的改造点。
6. **functionSummaries 用 Record 而非数组**：键即函数名，天然去重，调用方 lookup O(1)——与 StructuralAnalysis.functions 的数组形状（tree-sitter 侧，可能有重载重名）形成对照。

## 六、新人提示

- **别在这里找运行时入口**：真正跑分析时用的是 agents/file-analyzer.md 子代理；本文件是库 API 形态的同一思想。改字段设计时**两处都要同步**（子代理 prompt 的字段列表、这里的 JSON 规格），否则编程式调用与流水线产出会分叉。
- **解析器的 null 是契约**：调用方必须判空，null 之后没有部分结果可捞——若需要"尽量救回部分字段"，得改成在 parse 内部做字段级容错（现有实现已对字段容错，只有 JSON.parse 整体失败才 null）。
- **测 prompt 变更看测试文件**：llm-analyzer.test.ts 断言了模板文本，改措辞（哪怕只改一句角色设定）可能红测试——这是有意的 prompt 回归保护。
- **complexity 归一陷阱**：模型返回 "Medium"/"中等"/"HIGH" 都会静默变 moderate，不会报错——排查"为什么复杂度总是 moderate"时先看模型原始输出是不是大小写或语言不符白名单。
- 相关深读：篇 1（GraphNode——LLMFileAnalysis 的最终归宿）、篇 4（file-analyzer 子代理的运行时形态与批量派发）。

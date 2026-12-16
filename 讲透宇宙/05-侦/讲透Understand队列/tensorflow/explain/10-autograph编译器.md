# 10 · AutoGraph 编译器：pyct 双层架构、五个数据流 Analyzer 与 namedtuple 等值陷阱

## 角色定位

AutoGraph 把 Python 控制流（if/for/while/断言）编译成 TF 图算子，是 `@tf.function` 背后的源到源编译器。它的工程解耦很罕见：**pyct（Python Code Transformation）是纯语言层库**，不知道 TF 存在（pyct/ 目录 26 个 py 文件，零 tensorflow 依赖除 util）；TF 语义全在 `converters/`（13 个转换器模块，现场 `ls | grep -v _test | wc -l`）与 `impl/api.py`。这层切分让 pyct 可以独立测试（cfg/qual_names/origin_info 各有独立 test），也让"换成别的目标语言"理论可行——transpiler.py 的 `GenericTranspiler.transform`（transpiler.py:336）到 `PyToPy`（:434）只耦合"产物还是 Python"这一件事。

## 内部结构

**骨架三层**：①`pyct/transformer.py:356` 的 `class Base(NodeStateTracker, gast.NodeTransformer)`——所有 AST 重写的公共父类；`Context`（:37）携带 `EntityInfo`（:59，namedtuple）等元信息；`_StateStack`（:83）实现转换器间的层级状态机，转换器里随处可见 `with self.state[_Function] as fn:` 写法（control_flow.py:45-48）。②`core/converter.py:244` 的 `class Base(transformer.Base)`——给转换器加 directive 查询（`get_definition_directive`，core/converter.py:254 起，多注解冲突时 `ast_util.matches` 判等否则 raise）与 `ConversionOptions`（:133）特性开关。③13 个 converter，每个导出 `transform(node, ctx)` 纯函数（control_flow.py:404）。

**编译管线**（impl/api.py:235 `transform_ast` 源序）：`unsupported_features_checker.verify`（:236）→ `initial_analysis`（调用 :237，函数体 :222-232：activity.resolve 活动分析 + reaching_definitions.resolve 到达定值 + `anno.dup` 把 DEFINITIONS 备份成 ORIG_DEFINITIONS）→ 13 连发：functions(:239)/directives(:240)/break_statements(:241)→【ASSERT_STATEMENTS 特性门 :242-243】→continue_statements(:247，:244-246 注释明说必须排在 for 规范化前，否则要多处理一个循环增量 op)/return_statements(:248)→【LISTS 门 :249-251 上 lists+slices】→call_trees(:252)/control_flow(:253)/conditional_expressions(:254)/logical_expressions(:255)/variables(:256)。产物函数名前缀 `tf__` 由 `PyToTF.get_transformed_name` 注入（api.py:317-318）。

**static_analysis 数据流引擎**：先把 AST 降成 CFG（cfg.py:972 `build`，`AstToCfg` :642，`GraphVisitor` :145 支持前/后向定点迭代），Analyzer 族在图上做经典数据流。现场口径：**5 个 `Analyzer` 类**——4 个继承 `cfg.GraphVisitor`：`reaching_definitions.Analyzer`（reaching_definitions.py:108）、`liveness.Analyzer`（liveness.py:36）、`reaching_fndefs.Analyzer`（reaching_fndefs.py:72）、`type_inference.Analyzer`（type_inference.py:512）；第 5 个 `ActivityAnalyzer` 走 AST 转换器路线（activity.py:226，`extends transformer.Base`）产出 READ/WRITES 集合。任务简报"Analyzer×4"对应的是 GraphVisitor 派的四数据流分析。

**qual_names 与 namedtuple 陷阱**：`Symbol(collections.namedtuple('Symbol', ['name']))`（qual_names.py:36）、`Literal(...['value'])`（:40）都是 1 字段 namedtuple 子类，`QN`（:53）把它们拼成 `a.b[i]` 限定名（attr/subscript 二选一，:58-60 raise）。陷阱在等值语义——**现场 Python 实测**：`Symbol('a') == Literal('a')` 返回 `True`，且 `hash` 相同，`Symbol('a') == ('a',)` 也是 `True`。namedtuple 的相等只看元组值不看子类，于是 Symbol 与 Literal 在任何 dict/set 里互为别名键——静态分析若把两类对象混进同一作用域映射，会静默合并本应区分的"符号"与"字面量"。代码里用 `isinstance` 显式分叉（QN.:70 `is_symbol` 查 `qn[0]` 是否 str）来对抗这个坑。

**StackTraceMapper**（impl/api.py:145）：继承 **C++ 侧的 `tf_stack.StackTraceMapper`**，把生成代码的栈帧重映射回用户源码。`get_effective_source_map`（:156-180）做两级合并——自己的 `ag_source_map` 打底，再迭代 parent 链（嵌套转换函数层层向上），命中源位置的用 origin 覆盖，否则透传父映射；`_cached_map` 防止"进入一次+每个子 context manager 一次"的重复计算（:151-153 注释）。运行期异常则由 `_ErrorMetadata`/`ag_error_metadata` 机制捕获重写（api.py:130-142）。

## 外部连接

- **上游**：`tf.function` 在 tracing 时对 Python 函数调 `tf.autograph.to_graph` → `_TRANSPILER.transform`（api.py:269 一带）。
- **产物落盘**：pyct/loader.py:44 `load_source(source, delete_on_exit)`——把生成源码写成临时文件再 import，保证 traceback 有真实文件名可指。
- **缓存**：pyct/cache.py 按 entity 做 key，避免重复转换；`PyToPy.get_caching_key`（transpiler.py:479）留给子类定制。
- **指令通道**：`lang/directives.py` 的 `ag.for_loop`/`ag.set_loop_options` 等，经 anno 静态注解流向 converter 的 `get_definition_directive`。
- 与第 6 篇（eager）接缝：AutoGraph 只在 `tf.function`/Estimator 等图场景生效，eager 直跑原始 Python。

## 数据流

一次 `to_graph(f)`：inspect 取源码与闭包（inspect_utils）→ parser 经 gast 解析 → **分析阶段**（activity → reaching_definitions，注解挂到 `anno.Static.*`）→ **13 个 converter 鱼贯而过**，每个都是完整 AST 遍历重写（break/continue 先被规范化成旗标变量，control_flow 再把 for/while 包成 `ag__.for_stmt` 运行时调用，conditional_expressions 把三元式改 `cond_expr`，logical_expressions 展开短路求值）→ CodeGenerator（transformer.py:474）回吐源码 → loader 写盘 import → `tf__f` 携带 `ag_module`/`ag_source_map` 元数据（api.py:269-274）。执行期出错时：异常带 `ag_error_metadata`（api.py:130）+ 栈帧经 StackTraceMapper 翻译回用户行号，用户看到的 traceback 永远指向自己写的 Python。

## 设计决策

- **pyct/converters 分层**是本仓最干净的一次抽象：语言层（作用域/CFG/命名）与目标层（TF 算子）各自演化。代价是 indirection 多——追一个 if 的转换要跨 4 个文件。
- **多趟窄转换器**优于一个全能重写器：break_statements 只管 break，continue_statements 只管 continue——顺序敏感但每趟可独立测试；:241-242 的注释就是顺序契约的活样本。
- **namedtuple 做值对象**省代码但埋了等值陷阱——Symbol/Literal 案例说明"轻量"选择的隐性成本要靠下游 isinstance 纪律偿还。
- **栈帧重映射下沉到 C++**（tf_stack.StackTraceMapper）：纯 Python 打 patch traceback 不可靠（解释器状态机），TF 在 C 层留了钩子，AutoGraph 只提供映射数据——语言工程里"把困难的部分交给运行时"的范例。

## 新人提示

调试 AutoGraph 先打开生成代码：环境变量 `AUTOGRAPH_VERBOSITY` 或直接读异常栈里 `tf__` 前缀函数的 `ag_module` 属性（就是生成源码）。读源码顺序建议：impl/api.py 的 transform_ast（管线总装）→ converters/control_flow.py（最复杂的转换器）→ pyct/transformer.py 的 state 机制 → static_analysis/reaching_definitions.py（数据流代表）。写自定义转换器时记住：`self.state[X]` 的栈语义按 AST 深度自动进出；往 set/dict 放 QN 前先想一遍 Symbol/Literal 碰撞问题；directive 查询永远走 `get_definition_directive` 别自己翻注解。

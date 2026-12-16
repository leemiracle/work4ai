# 03 · LKQL 前端：lkql_parser + lkql_ast 15 类

## 角色定位

GNATcheck 25.2 起用 LKQL 语言写规则配置文件（`val rules = { Forbidden_Pragmas = {...} }` 风格）。GPR Checker 不需要完整 LKQL——只需要读懂自己流程写出的那类规则文件——于是这条前端是刻意的**子集实现**：`docs/grammar_lkql.md:15` 明文声明只支持"val + 字面量 + 对象"子集，函数、模式匹配、import 全部不做。`pygpr/lkql_lexer.py`（236 行）+ `pygpr/lkql_parser.py`（179 行）+ `pygpr/lkql_ast.py`（150 行）三件套支撑从规则文件到 `rules/ada_rules/spark_rules` 三张表的装配，是 validator 规则检查（check_id 4.3.4）的唯一输入侧。

## 内部结构

**词法**：Token 记 29 种记号（`pygpr/lkql_lexer.py:34`），比 GPR 多出 `@`、`{}[]`、ELLIPSIS、QUESTION_DOT 等大对象系记号；24 个关键字（`pygpr/lkql_lexer.py:61`）含 val/import/true/false。文件头注释声明语言定义取自 AdaCore langkit 仓的 lkql.lkt（`pygpr/lkql_lexer.py:29`）——**词法表是抄全语言的，语法层才是裁剪点**。扫描细节：`#` 注释（`pygpr/lkql_lexer.py:128`）；字符串反斜杠转义（`pygpr/lkql_lexer.py:149`）；INTEGER 纯数字（`pygpr/lkql_lexer.py:140`）；`=`/`==`/`=>` 三态分支（`pygpr/lkql_lexer.py:154`）；值后处理用 match/case（`pygpr/lkql_lexer.py:209`），关键字小写化（`pygpr/lkql_lexer.py:218`）。

**语法**：LKQL_Parser（`pygpr/lkql_parser.py:32`）复用 GPR 侧的 Parser_Base（`pygpr/lkql_parser.py:28`）。parse_compilation_unit 循环收 val 声明（`pygpr/lkql_parser.py:44`），**强制至少一个名为 rules 的声明**否则报 "rule file does not contain 'rules' value"（`pygpr/lkql_parser.py:52`）。parse_value_declaration 只认 `val 名 = 表达式`（`pygpr/lkql_parser.py:57`）。parse_expr 按首记号分派六路：`@`/`{` 对象、`[` 列表、`(` 元组、字符串/整数/布尔（`pygpr/lkql_parser.py:65`），其余报 "expected object, list, tuple or string"（`pygpr/lkql_parser.py:81`）。对象字面量：`@` 前缀时 default_allowed=True（`pygpr/lkql_parser.py:87`），成员允许省值（`pygpr/lkql_parser.py:99`）——`@ { forbidden }` 这种简写合法。

**AST 15 类**（`pygpr/lkql_ast.py`）：Statement/Value_Declaration（:30、:34）；Expression/Literal 两层标记（:50、:55）；Literal 分 Simple_Literal/Composite_Literal（:59、:63）；Object_Key/Object_Member（:67、:71）——Member 构造时键名小写化（:75）；Object_Literal 持 default_allowed 并内嵌大小写无关 Symbol_Table（:85、:90）；Sequence_Literal 及 List/Tuple 两子类（:99、:111、:115）；String/Integer/Boolean 三标量（:119、:130、:141，Boolean 把 "true" 转 bool）。全部复用 ast.py 的 Node/Entity/Symbol_Table/Dumpable 基座（:27）——dump 协议与位置模型免费继承。

## 外部连接

上游无（自己读文件）。下游：validate_check_package 解析规则文件（`pygpr/validator.py:506`），把声明列表交 validate_rule_file 装配三表（`pygpr/validator.py:547`），rules.py 的 enforcement 再逐表查询（`pygpr/rules.py:45`）。夹具线：test-lkql-parser 的 56 对 .lkql/.out 由 Makefile 逐对跑 `pygpr.lkql_parser` 的 sanity_test（`pygpr/lkql_parser.py:166`、`test-lkql-parser/Makefile:35`），sanity_test 在 Error 时返回 1（`pygpr/lkql_parser.py:172`）。

## 数据流

`.lkql` 文本 → LKQL_Lexer 记号 → val 声明列表（Value_Declaration 持名与 Object_Literal）→ validate_rule_file 按 decl.name 分发进 rules/ada_rules/spark_rules 三槽（`pygpr/validator.py:530`）→ Object_Literal.values 这张大小写无关符号表就是 enforcement 的查询对象。非法声明名/重复声明/非对象值三类 sanity 错误标了 pragma no cover（`pygpr/validator.py:535`）——真 gnatcheck 不会接受这种文件。

## 设计决策

①**子集策略的落点在语法不在词法**：词法表照抄全语言（29 记号里大半子集用不上），换来"遇到超集写法时给出正常语法错误而非词法崩溃"；invalid_import_1~4 四个夹具钉死 import 一律报 expected val。②**大小写无关的对象成员表**：Object_Member 小写化 + case_sensitive=False（`pygpr/lkql_ast.py:90`），与 rules.py 查询侧的规则名硬编码（如 "Forbidden_Pragmas"，`pygpr/rules.py:188`）大小写解耦。③**rules 强制存在**：parse 层一票检查（`pygpr/lkql_parser.py:52`），比在校验层分散判断更早失败。④复用 ast.py 符号表而非新建：代价是 LKQL 表"继承"了 GPR 的 contains_raw/lookup 语义，收益是零重复代码。

## 新人提示

测试语料 56 对里 42 个文件名是 32 位 hex——那是 AdaCore langkit 25.2 测试套扁平化导入时按 md5sum 改的名（`test-lkql-parser/README.md`），不是加密；14 个人类可读名才是 NVIDIA 手写。已知暗雷：`!!` 记号在 KINDS 里叫 DOUBLE_EX（`pygpr/lkql_lexer.py:48`），词法分支却写 DOUBLE_EQ（`pygpr/lkql_lexer.py:165`）——一旦真遇到 `!!`，Token_Base 断言炸出 ICE 而非正常错误；该分支标了 pragma no cover 所以覆盖率不报警。lkql_parser 的 self.stab（`pygpr/lkql_parser.py:42`）赋值后全文件零消费，是死字段。改此线必须重跑 test-lkql-parser 快照（`Makefile:42`）。

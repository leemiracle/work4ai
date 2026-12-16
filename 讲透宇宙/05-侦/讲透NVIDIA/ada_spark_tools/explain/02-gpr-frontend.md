# 02 · GPR 前端：parser 递归下降 + ast 34 类 + adc_parser

## 角色定位

这是主语言线：把 `.gpr` 项目文件变成可校验的内存模型。`pygpr/parser.py`（412 行单类 GPR_Parser）覆盖从 with 上下文子句到 case 表达式的全语法；`pygpr/ast.py`（831 行）是全仓数据模型核心——作用域、符号表、34 个 Statement/Entity 类全在此；`pygpr/adc_parser.py` 则是旁支，对 `.adc` 全局 pragma 配置做宽松收集。三者合成 validator 的全部输入侧。

## 内部结构

**GPR_Parser**（`pygpr/parser.py:30`）持全局符号表 stab 与 externals 字典（`pygpr/parser.py:44`），并维护 dependencies/limited_dependencies 两张依赖表（`pygpr/parser.py:46`）。入口 parse_gpr（`pygpr/parser.py:58`）：先循环收 PRAGMA_SKIP_FILE（重复给 warning，`pygpr/parser.py:64`），再 parse_project_declaration（`pygpr/parser.py:100`）——限定词四选一预置 dict（`pygpr/parser.py:106`），abstract 关键字特判（`pygpr/parser.py:113`）；`extends [all]` 经符号表挂父项目（`pygpr/parser.py:135`）；end 后名字必须与声明一致（`pygpr/parser.py:149`）。解析完成后立即执行语义遍历：构造 Scope 并调 project.execute（`pygpr/parser.py:75`），断言恰好一层作用域（`pygpr/parser.py:77`）。

**语句族**：parse_declarative_items 三路分派（`pygpr/parser.py:155`）——简单声明/枚举（`pygpr/parser.py:393`）/包声明（`pygpr/parser.py:349`）。变量声明带可选类型标注，类型不是枚举直接 ice_loc（`pygpr/parser.py:186`）。case 构造（`pygpr/parser.py:215`）把 when 分支收进 Case_Action，others 分支单独存（`pygpr/parser.py:225`）。属性赋值 parse_attribute_declaration 支持 `for Attr ("idx") use` 带索引形态（`pygpr/parser.py:250`）。表达式层：`&` 拼接（`pygpr/parser.py:278`）、external() 三分支——环境值/默认值 info/无值报错（`pygpr/parser.py:314`）、括号聚合（`pygpr/parser.py:332`）。

**ast.py 双体系**：Statement 侧 7 类，统一 execute(mh, scope) 协议（`pygpr/ast.py:182`）——Package_Declaration 执行时 push 子表遍历再 pop（`pygpr/ast.py:198`）；Attribute_Assignment 区分简单属性与 map 属性（`pygpr/ast.py:264`），others 索引写 n_default（`pygpr/ast.py:289`）。Entity 侧：Defining_Region 同时挂符号表与语句列表（`pygpr/ast.py:415`），set_parent 把子表链到父表（`pygpr/ast.py:419`）——项目继承就是符号表链。**Typed_Entity（`pygpr/ast.py:537`，带下划线）**派生 Simple_Attribute（`pygpr/ast.py:549`）、Map_Attribute（`pygpr/ast.py:570`）与 Variable（`pygpr/ast.py:617`），三者都有 set_concrete_value 求值落盘。表达式侧 Unresolved_Reference 解析失败抛 ICE（`pygpr/ast.py:690`），Reference.evaluate 只支持变量否则 ICE（`pygpr/ast.py:726`）。Scope 三层栈（`pygpr/ast.py:31`）查找先内层后全局（`pygpr/ast.py:63`），注册时遮蔽外层定义给 warning（`pygpr/ast.py:71`）。

**ADC_Parser**（`pygpr/adc_parser.py:29`）：不做真正语法分析——parse_pragma 匹配 pragma 关键字后把到分号为止的记号流原样收集（`pygpr/adc_parser.py:46`），每条产出 (位置, pragma 名, 参数串列表) 三元组（`pygpr/adc_parser.py:60`）；EOF 强制终止（`pygpr/adc_parser.py:52`）。

## 外部连接

上游：lexer.py 提供记号（`pygpr/parser.py:25`）。下游：validator.py 的闭包算法只先跑 parse_context_clause（`pygpr/validator.py:775`）取依赖，full parse 推迟到 top_down（`pygpr/validator.py:728`）；validate_project 消费 Project 的 has_attribute/get_attribute 接口（`pygpr/ast.py:449`）；serialise() 供 --write-json 输出（`pygpr/ast.py:437`）。ADC_Parser 由 validate_global_pragmas 驱动（`pygpr/validator.py:59`）。夹具线：test-system 的 syntax-errors-1~11 与 semantic-errors-1~5 直接压这条线。

## 数据流

with 子句 → 依赖表 →（闭包补齐后）完整 parse → Project 实体树 → execute 语义遍历（注册符号、求 concrete_value）→ validator 按包取属性判定。枚举类型在 parse 阶段即刻注册进项目符号表（`pygpr/parser.py:399`），变量/属性在 execute 阶段才注册——两类符号的生命周期不同。

## 设计决策

①**解析与语义分离但同流程**：parse_gpr 尾部立即 execute（`pygpr/parser.py:76`），把"两遍编译"压成一个流程，代价是 externals 必须在 parse 前注入完毕。②**依赖两表分离**：limited with 延后 parse（`pygpr/validator.py:733`），普通 with 严格先行——环检测（`pygpr/validator.py:715`）依赖这个次序。③**ICE 语义**：解析器遇到"不该发生"的状态用 ice_loc/ICE（`pygpr/ast.py:678`）而非普通 error，维持输入错误与工具缺陷二分。④ADC 只收形不释义：Forward_Progress 的匹配交给 validator 用精确记号序列比对（`pygpr/validator.py:62`），解析器保持哑。

## 新人提示

类型化实体检索关键词是 `Typed_Entity` 不是 TypedEntity。case 分支的 others 只能出现一次，重复报 duplicate others choice（`pygpr/ast.py:322`）。项目限定词只有四种，拼错在 parse 期报 unknown project qualifier（`pygpr/parser.py:120`）。改 ast.py 后跑 `make -C gpr_checker test`（`Makefile:36`）确认快照无漂移；real-life 三变体的差异集中在 test.gpr:158 一行，别在无关处找区别。

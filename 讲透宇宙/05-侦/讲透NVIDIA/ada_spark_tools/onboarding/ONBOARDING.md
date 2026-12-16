# ada_spark_tools / GPR Checker（pygpr）Onboarding

> 锚点相对仓内 `gpr_checker/` 目录，行号已核实（`pygpr/version.py:24`）。

## 1. 定位：GNAT 项目文件规则检查器

NVIDIA AdaSpark 家族开源仓（GPL-3.0）。核心 `gpr_checker/` 是**纯 Python 的 GNAT 项目文件校验器**：读 `.gpr`（连带 `.adc` pragma 配置、`.lkql` 规则配置），对照 SPARK 安全手册逐项判定合规（服务 ISO 26262 TCL3/ASIL-D 鉴定）。每条检查带手册编号 check_id（2.2.2/2.2.3/4.3.4 等），报告给出 COMPLIANT/NON COMPLIANT 裁决（`pygpr/validator.py:868-870`）。

与 GNAT 工具链零依赖——自研三门前端。CLI：`gpr_checker/validator.py:28-31` 垫片转发 `pygpr/validator.py:873`。立法源：`docs/safety_manual.md`（:63-140）、`docs/user_manual.md`（:97-207）、`docs/grammar_gpr.md`（:9 "cleaned up and fixed"）、`docs/grammar_lkql.md`（:15 仅 LKQL 子集）。

## 2. 双前端解析基座：一基座、三词法器

`pygpr/parsing.py` 是地基：**Token_Base**（`pygpr/parsing.py:29`）断言 kind ∈ KINDS（`pygpr/parsing.py:34`）；**Lexer_Base**（`pygpr/parsing.py:51`）advance() 维护三字符前瞻（`pygpr/parsing.py:79`），子类只实现 token()（`pygpr/parsing.py:93`）；**Parser_Base**（`pygpr/parsing.py:98`）双令牌前瞻，token_kinds 必含 COMMENT/KEYWORD（`pygpr/parsing.py:103`），advance() 滤注释（`pygpr/parsing.py:116`），match 失配即致命（`pygpr/parsing.py:131`）。

`pygpr/errors.py` 是唯一消息出口：Location（`pygpr/errors.py:28`）、Error（`pygpr/errors.py:50`）、ICE（`pygpr/errors.py:59`）；Message_Handler（`pygpr/errors.py:63`）五级消息（`pygpr/errors.py:104`），issue() 按 check_id 计数（`pygpr/errors.py:141`）；error() 默认 fatal（`pygpr/errors.py:133`）。

三词法器复用同一 Lexer_Base：GPR/ADC 双词法器同在 `pygpr/lexer.py`（sanity_test 按扩展名分派，`pygpr/lexer.py:317`），LKQL 在 `pygpr/lkql_lexer.py:225`。

## 3. GPR 前端：412 行递归下降 + 34 类 AST

**词法**：Token 15 记号 + 20 保留字（`pygpr/lexer.py:49`）；GPR_Lexer（`pygpr/lexer.py:73`）处理 `--` 注释（`pygpr/lexer.py:102`）与 `""` 转义（`pygpr/lexer.py:114`）；`-- gpr_checker:skip file: 理由` 注释被改判 PRAGMA_SKIP_FILE 记号（`pygpr/lexer.py:146`），缺解释报错（`pygpr/lexer.py:149`）。ADC_Lexer（`pygpr/lexer.py:216`）NUMBER 校验双下划线（`pygpr/lexer.py:260`）与多小数点（`pygpr/lexer.py:267`），关键字仅 pragma（`pygpr/lexer.py:187`）。

**语法**：GPR_Parser（`pygpr/parser.py:30`）递归下降：parse_gpr（`pygpr/parser.py:58`）收 skip pragma 后 parse_project_declaration（`pygpr/parser.py:100`）；限定词 dict（`pygpr/parser.py:106`）；extends（`pygpr/parser.py:135`）；end 名校验（`pygpr/parser.py:149`）；with 子句分 dependencies/limited_dependencies 两表（`pygpr/parser.py:84`、`pygpr/parser.py:46`）——依赖闭包数据源；表达式含 `&` 拼接与 external()（`pygpr/parser.py:314`）。

**语义**：`pygpr/ast.py`：Scope 三层栈（`pygpr/ast.py:31`，≤3 层断言 `pygpr/ast.py:39`）；Symbol_Table（`pygpr/ast.py:97`）canonical_name 归一化（`pygpr/ast.py:112`，大小写策略见陷阱 7）。Statement（execute 协议，`pygpr/ast.py:182`）与 Entity（`pygpr/ast.py:400`）两体系合计 34 类；**类型化实体真名 Typed_Entity（带下划线，`pygpr/ast.py:537`）**。Case_Statement 按 concrete_value 选 action（`pygpr/ast.py:325`），others 存 default（`pygpr/ast.py:314`）。

## 4. LKQL 前端：15 类字面量子集

GNATcheck 25.2+ 用 LKQL 写规则配置；本仓只解析 val 声明 + 六种字面量的子集。LKQL 词法 29 记号（`pygpr/lkql_lexer.py:34`）+ 24 关键字（`pygpr/lkql_lexer.py:61`），出处注释直指 AdaCore lkql.lkt（`pygpr/lkql_lexer.py:29`）。parse_compilation_unit（`pygpr/lkql_parser.py:44`）**强制含 rules 声明**（`pygpr/lkql_parser.py:52`）；`@` 前缀对象允许成员省值（`pygpr/lkql_parser.py:85`）。

`pygpr/lkql_ast.py` 仅 15 类：Literal 分 Simple/Composite（`pygpr/lkql_ast.py:55`），Object_Literal 内嵌大小写无关表（`pygpr/lkql_ast.py:90`），Object_Member 键名小写化（`pygpr/lkql_ast.py:75`）；复用 ast.py 基座（`pygpr/lkql_ast.py:27`）。

## 5. 规则引擎与开关策略：判定与数据分离

`pygpr/rules.py`：dispatch（`pygpr/rules.py:41`）按 **无参/单实例/多实例** 三档分派；perform（`pygpr/rules.py:84`）依次查 rules/ada_rules/spark_rules 三表，scope 不匹配跳过（`pygpr/rules.py:92`），全空才 flag_issue。两策略：Contains_Enforcement（`pygpr/rules.py:116`）与 Boolean_Enforcement（`pygpr/rules.py:152`）。REQUIRED_GNATCHECK_RULES 仅 4 条（`pygpr/rules.py:184`）：3 条 Forbidden_Pragmas + Goto_Statements（`pygpr/rules.py:211`，引 ISO 26262-6:2018 Table 6 row 1i）。

`pygpr/switches.py` 是**纯数据表**：运行时白名单（`pygpr/switches.py:28`）、目标白名单（`pygpr/switches.py:34`，25.1 加 riscv）、必需编译开关 17 组带理由（`pygpr/switches.py:44`）、禁用/劝阻字典（`pygpr/switches.py:73`、`pygpr/switches.py:139`）、GNATProve 表（`pygpr/switches.py:263`）、谓词合格项（`pygpr/switches.py:316`）。**判定逻辑在 validator.py、数据全在 switches.py**——手册改版只动一个文件。

## 6. validator 主校验：1012 行装配总成

①闭包 validate_gpr（`pygpr/validator.py:739`）：先只 parse with 收依赖（`pygpr/validator.py:774`），top_down（`pygpr/validator.py:704`）令依赖先 parse，环报 cyclic（`pygpr/validator.py:715`），limited 后补（`pygpr/validator.py:733`）。②逐项目 validate_project（`pygpr/validator.py:559`）：skip pragma 与 Externally_Built 跳过（`pygpr/validator.py:565`）；四包分派表（`pygpr/validator.py:586`）；Naming 禁用（`pygpr/validator.py:628`）；Runtime 正则提名（`pygpr/validator.py:661`）对白名单（`pygpr/validator.py:670`）；Target（`pygpr/validator.py:682`）。③开关校验核 validate_switches（`pygpr/validator.py:80`）：三档消费后剩余减合格集（`pygpr/validator.py:150`），仍剩按 2.2.6 全判不合规（`pygpr/validator.py:153`）——**白名单封闭世界**。④CLI main（`pygpr/validator.py:873`）：-X/--validate/--write-json（`pygpr/validator.py:878`）；退出码 0/1/2（`pygpr/validator.py:985`）。

Check 包（`pygpr/validator.py:411`）串 LKQL 线：Rule_File 属性（`pygpr/validator.py:463`）或 `--rule-file=`（`pygpr/validator.py:487`）定位规则文件，`+R`/`-from=` 报 deprecated（`pygpr/validator.py:474`），validate_rule_file（`pygpr/validator.py:519`）装配三表执行规则（`pygpr/validator.py:551`）。

## 7. 夹具族四群与追溯线

- **族一 test-gpr-lexer**：10 组 .gpr/.adc 直打双词法器（坏数字/broken string/非法字符），Makefile 逐对 coverage run（`test-gpr-lexer/Makefile:35`）。
- **族二 test-lkql-parser**：56 对 .lkql/.out：42 对为 AdaCore langkit 25.2 测试套**扁平化导入按 md5sum 重命名**，14 对为 NVIDIA 手写补覆盖（`test-lkql-parser/README.md` 钉版）。
- **族三 gnatcheck-behaviour-analysis**：不进 CI 的对照实验（README:11 需真 gnatcheck），逐组跑 `--emit-lkql-rule-file`，same_rule_1~10 变换规则写法。
- **族四 test-system**：**实测 72 目录**（syntax-errors-1~11/semantic-errors-1~5/pragma-skip-1~5/adc-parsing-1~4/bad-*/missing-*/real-life 三变体）。`test-system/run.py` 每目录跑四形态快照（`test-system/run.py:57`），并断言 save-log≡stdout（`test-system/run.py:107`）、四退出码一致（`test-system/run.py:119`）。

**追溯线**：`qualification/requirements.trlc` 记需求；测试目录 tracing 文件点名覆盖（`test-system/real-life-4-comlin/tracing` 9 项）；`util/lobster_system_test.py:75` 收割成 LOBSTER 格式；`qualification/Makefile:33` 汇 HTML——代码/测试/需求三方互指的 ISO 26262 证据链。

## 8. 陷阱与勘误（改动前必读）

1. **100% 覆盖率硬门槛**：`Makefile:45` --fail-under=100；大量 `# pragma: no cover`（如 `pygpr/rules.py:50`）是布点，新代码路径须有夹具触达。
2. **real-life 三变体差异只在 test.gpr:158**：old-rules 用 `-rules -from=` 双 txt、comlin 用 `--rule-file=`、project 变体多一行 Rule_File（`test-system/real-life-4-project/test.gpr:159`），其余全同。
3. **qnx.adc 空文件对照**：`test-system/adc-parsing-3/test.gpr:4` 指向 151 字节真 Restrictions；real-life 三组的同名 adc 均 **0 字节空占位**（stat 实证）。
4. **switches.py 隐式拼接 bug（实测）**：`pygpr/switches.py:211-222` -param 系列漏逗号，字面量被拼成 3 条畸形长串；单独 `-param l1-cache-size=2` 不在合格集 → fallthrough 误判。
5. **`!!` 记号名不匹配**：`pygpr/lkql_lexer.py:165` 写 DOUBLE_EQ，KINDS 却是 DOUBLE_EX（`pygpr/lkql_lexer.py:48`）——遇 `!!` 断言 → ICE 而非正常错误。
6. **杂项**：Typed_Entity 带下划线（`pygpr/ast.py:537`）；`pygpr/lkql_parser.py:42` 的 stab 是死字段；`pygpr/validator.py:107` commadline 笔误；`pygpr/switches.py:283` "siable" 笔误。
7. **大小写双轨**：GPR 符号表默认敏感（`pygpr/ast.py:98`），LKQL 对象表不敏感（`pygpr/lkql_ast.py:90`）。
8. **bad-rules 编号跳档**（无 2/3）与**目录数 72**（非任务口径 80）以盘为准。

# 01 · 解析基座：errors + 双词法器 + Token 继承

## 角色定位

`pygpr/parsing.py` 与 `pygpr/errors.py` 构成全仓三条语言线（GPR 项目文件 / ADC pragma 配置 / LKQL 规则文件）的公共地基层。它们不认识任何具体语言：parsing.py 提供"记号-扫描器-解析器"三件抽象基类，errors.py 提供唯一的消息出口与位置模型。`pygpr/lexer.py` 则在同一文件里实现两个具体词法器（GPR 与 ADC）——"一基座双词法器"是本仓解析层最鲜明的结构特征。任何语言前端的改动都先经过这里，理解基座契约是读 parser.py 的前置条件。

## 内部结构

**Token_Base**（`pygpr/parsing.py:29`）：类级 KINDS 空集（`pygpr/parsing.py:30`）由子类覆写；构造函数硬断言 kind ∈ KINDS（`pygpr/parsing.py:34`），携带 location/kind/value 三元组。这是**运行时类型校验式继承**——每个语言一个 Token 子类自带记号集，基类在构造瞬间拦截非法记号名。

**Lexer_Base**（`pygpr/parsing.py:51`）：构造时读文件进 content（`pygpr/parsing.py:62`），lexpos 从 -3 起步（`pygpr/parsing.py:69`）；advance()（`pygpr/parsing.py:79`）一次挪一格并维护"当前 cc/下一 nc/下下 nnc"三字符前瞻与行列号——三前瞻正是 `--`、`:=>=>`、`...` 这类双三字符符号判定的基础设施（`pygpr/parsing.py:88`）。子类契约只有一个：token() 逐记号产出（`pygpr/parsing.py:93`）。

**Parser_Base**（`pygpr/parsing.py:98`）：构造断言 token_kinds 必含 COMMENT 与 KEYWORD（`pygpr/parsing.py:103`）；advance() 内循环过滤注释记号（`pygpr/parsing.py:116`）；peek/peek_kw 探测（`pygpr/parsing.py:123`、`pygpr/parsing.py:127`）；match/match_kw 失配直接 mh.error 终止（`pygpr/parsing.py:131`、`pygpr/parsing.py:141`）；match_eof 收尾（`pygpr/parsing.py:151`）。

**errors.py**：Location 文件:行:列（`pygpr/errors.py:28`，__str__ 输出 relpath，`pygpr/errors.py:40`）；Error 带位置异常（`pygpr/errors.py:50`）；ICE 标记内部错误（`pygpr/errors.py:59`）。Message_Handler（`pygpr/errors.py:63`）同时写 stdout 与可选文件（`pygpr/errors.py:89`）；emit() 只认 info/warning/error/issue/ice 五级（`pygpr/errors.py:104`）；issue() 按 check_id 累计计数（`pygpr/errors.py:141`）——最终报告的 findings 表直接消费这份字典；ice_loc 发 ICE 后抛异常（`pygpr/errors.py:149`）。

**双词法器**（`pygpr/lexer.py`）：Token 15 种记号（`pygpr/lexer.py:31`）+ 20 保留字（`pygpr/lexer.py:49`）；GPR_Lexer（`pygpr/lexer.py:73`）与 ADC_Lexer（`pygpr/lexer.py:216`）同文件两套扫描器，末尾 sanity_test 按扩展名分派（`pygpr/lexer.py:317`）。

## 外部连接

三个具体解析器全部消费基座：GPR_Parser 组装 GPR_Lexer 与 Token.KINDS（`pygpr/parser.py:36`）；ADC_Parser 组装 ADC_Lexer（`pygpr/adc_parser.py:33`）；LKQL_Parser 组装 LKQL_Lexer（`pygpr/lkql_parser.py:36`）。LKQL 侧还有第三个 Token 子类（`pygpr/lkql_lexer.py:33`），三 Token 并列继承 Token_Base。夹具线直接驱动 sanity_test：test-gpr-lexer 的 Makefile 逐文件跑 `pygpr.lexer`（`test-gpr-lexer/Makefile:35`）。

## 数据流

文件文本 → Lexer_Base.content → 子类 token() 切记号（错误经 mh.error 即时上报）→ Parser_Base.advance 滤注释后双令牌前瞻 → 语法层组装 AST。消息侧：五级消息流进 Message_Handler 计数器（warnings/errors/issues 三表），validator 结尾用 issues 字典渲染 VERIFIED/N findings 与总裁决（`pygpr/validator.py:842`）。

## 设计决策

①**断言即契约**：基类用 assert 拦截非法记号与非法参数——断言失败即 AssertionError，被 main 归入 ICE 分支打印报 bug 横幅（`pygpr/validator.py:990`），实现"输入错误（Error，退出码 1）"与"工具自身缺陷（ICE，退出码 2）"的严格二分。②**注释过滤放 parser 层**：词法器照常产出 COMMENT，Parser_Base 统一丢弃（`pygpr/parsing.py:116`）——例外是 GPR 的 skip pragma：注释在词法层被改判成 PRAGMA_SKIP_FILE 记号（`pygpr/lexer.py:146`），绕过过滤直达语法层。③**error 默认 fatal**（`pygpr/errors.py:133`）：语法错误一票终止，校验 issue 非致命攒到最后——两阶段错误模型与 lint 工具的"快失败+慢报告"一致。④三字符前瞻用空间换简单：所有双符号判定只需读 nc/nnc，无需回滚机制。

## 新人提示

改记号集要同步三处：KINDS、PUNCTUATION 映射（`pygpr/lexer.py:74`）与关键字集，漏一处即触发 Token_Base 断言。GPR 字符串用 `""` 双引号转义（`pygpr/lexer.py:118`），LKQL 用反斜杠（`pygpr/lkql_lexer.py:149`）——两语言转义规则不同，别混。ADC 的 NUMBER 有 Ada 风格校验：双下划线（`pygpr/lexer.py:260`）与多小数点（`pygpr/lexer.py:267`）各自报错。新代码路径要么配夹具要么标 `# pragma: no cover`（`Makefile:45` 的 100% 门槛）。已知暗雷：LKQL 的 `!!` 记号 kind 写成 DOUBLE_EX 与 DOUBLE_EQ 两派（`pygpr/lkql_lexer.py:48`、`pygpr/lkql_lexer.py:165`），真触发会走 ICE 而非正常报错。

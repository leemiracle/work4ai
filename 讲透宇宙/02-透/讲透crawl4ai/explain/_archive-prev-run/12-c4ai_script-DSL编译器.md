# 12 · c4ai_script —— C4A-Script DSL 编译器

> 勘误注记：①任务书"1174 行 GENERATE_SCRIPT_PROMPT"核实为**位于 prompts.py 第 1174 行**（L1174-1438，约 265 行长），非"1174 行长"；②c4a_compile.py:347 存在哨兵拼写 bug：user_prompt 的 GOAL 段开标记写成 `<<goael>>`（goael），闭标记却是 `<</goal>>`（L349）——开闭不匹配，靠 LLM 容错才没炸；③五遍流水线顺序核实（c4ai_script.py:336-340）：include 递归 → proc 收集 → 调用内联 → $var 替换 → JS 生成，与任务书一致；④REPEAT 的计数支持反引号 JS 表达式（L573-586），比文档口径强。

## 1. 角色定位

一句话：把"CLICK `button.submit` / SETVAR user = ..."这类自然感极强的 DSL 编译成浏览器端 JS 片段——让 LLM 写爬取前置动作时产出可控、可校验的中间语言，而非裸 JS。

14 层图谱中是**独立工具子系统**：script/ 四文件自成一体，经 `CrawlerRunConfig.c4a_script` 字段接入主流程（async_configs.py:2221 `_compile_c4a_script` 编译后并入 js_code），编译产物最终由 Playwright `page.evaluate` 执行。它不抓页面，只造"抓之前的动作"。

## 2. 内部结构

**c4ai_script.py（690 行，五段式）**：

- **内嵌 Lark EBNF 文法（GRAMMAR，L131-193）**：`start: line*`，line 分 command/proc_def/include/comment；command 覆盖 17 种动作；控制流 if_cmd（L167）与 repeat_cmd（L168）；条件三态 NOT/EXISTS/反引号 JS（L170-173）。终结符 NAME 允许 `$` 前缀（L183）、BACKTICK_STRING（L185）——**反引号是选择器强制包裹**（语法层防逃逸）；`%ignore WS_INLINE/NEWLINE`（L191-192）。LALR 解析（L326）。
- **IR dataclass（L198-206）**：`Cmd(op, args)` 与 `Proc(name, body)`——刻意极简无位置信息（定位靠 Lark 异常回传）。
- **ASTBuilder（`@v_args(inline=True)`，L211-319）**：语法树直转 IR。wait_cmd 三态判别（L225-238）：数字→seconds、双引号→text、反引号→selector；click 单/双参分派 selector vs 坐标（L256-264）；include 转 `Cmd("INCLUDE")` 留给编译期（L295）。
- **Compiler（L324-617）五遍流水线**（compile L331-340）：
  1. **`_parse_with_includes`（L343-353）**：Lark parse + transform 后递归展开 INCLUDE，`seen` 集合防循环（L350）；
  2. **`_collect_procs`（L355-360）**：Proc 抽入 `self.procs`，主流程只留 Cmd；
  3. **`_inline_calls`（L362-370）**：CALL 递归展开为过程体（L368，过程内可调过程）；未定义抛 ValueError("Unknown procedure")（L367）——E005 错误源；
  4. **`_apply_set_vars`（L372-384）**：SETVAR 收入 `self.vars`（L379 剥 `$`）且**不进输出**；TYPE/EVAL/SET 参数做 `\$(\w+)` 替换（L373，未知变量原样保留）。顺序：内联在替换前——PROC 体的 `$user` 在调用点展开后才被当时已 SETVAR 的值填充；
  5. **`_emit_js`（L387-588）**：WAIT 三态（定时/轮询带超时拒绝，L394-420）；点击族共享 `_js_click` 闭包（L423-444）；DRAG 三段鼠标模拟（L459-469）；TYPE 追加 activeElement（L476-486）；PRESS 合成 keydown+keyup（L518-521）；EVAL 包 try/catch（L523-532）；IF 递归 `_emit_condition`（L590-601）；REPEAT 数字走 for、反引号表达式运行时判定（L559-586，非数字真值执行一次）。输出 textwrap.dedent f-string 模板。
- **C4AScriptError（L20-125）**：老式异常路径——from_exception（L49）三分类，带 `^` 定位标记（L63）。DEMO（L665-681）演示 PROC+SETVAR+调用链。

**c4a_result.py（218 行，纯 dataclass+Enum）**：ErrorType/Severity/Suggestion/ErrorDetail（含上下文行）/CompilationResult（+first_error 属性）/ValidationResult。零项目内依赖。

**c4a_compile.py（397 行，门面）**：`C4ACompiler`——compile/validate/compile_file（L42-150）**返回 Result 不抛异常**（模块头 L1-4"No exceptions"）；`_exception_to_error`（L153-172）转译三分类；ERROR_CODES 表 E001-E999（L31-40）；`_handle_unexpected_token`（L175-245）按 Lark 期望集推断类型并**生成修复建议**——缺 THEN 给改写源行（L192），缺反引号给包裹示例（L220-223）。`generate_script`（L322-382）LLM 助手：mode=c4a/js 双模板、html 截 100K（L353）、剥 fence（L377）。

**prompts.py（1693 行，纯常量弹药库）**：全模块级三引号字符串，占位符消费方 str.replace 填充。主角 `GENERATE_SCRIPT_PROMPT`（L1174-1438）：哲学三条——Efficiency 最短路径/Robustness 选 data-* 弃动态 class/Simplicity c4a 优先 EVAL 兜底（L1179-1188）；模式选择：标准动作用 c4a、Shadow DOM 才 javascript（L1190-1206）；尾部硬纪律 CODE ONLY/NO CHAT/NO MARKDOWN（L1430-1436）。`GENERATE_JS_SCRIPT_PROMPT`（L1440 起）为纯 JS 姊妹版。

## 3. 外部连接（图谱边对照）

- script/__init__.py 导出面：C4ACompiler+compile/validate/compile_file+六个 Result 类型（L14-33）；__init__.py:93 转出口。
- c4ai_script imports：lark（L13-14）+标准库——**唯一项目外依赖就是 lark**；c4a_result 零依赖。
- c4a_compile imports：prompts 双 prompt（L13）、async_configs.LLMConfig、utils.perform_completion_with_backoff、lark.exceptions（转译分类用）。
- 消费链：async_configs.py:2221-2250 `_compile_c4a_script` 双路 import（L2226-2228）编译 `c4a_script` 字段，产物并入 js_code → async_crawler_strategy 页面加载后执行。

## 4. 数据流（一次典型编译）

输入 DEMO 式脚本（PROC login... SETVAR user="tom"... GO... login...）：

1. Lark LALR 解析成语法树；
2. ASTBuilder 转 IR：`[Proc(login,[...]), SETVAR×2, GO, WAIT, CALL, WAIT, EVAL]`；
3. _collect_procs 抽走 login；_inline_calls 展开 CALL 为过程体；
4. _apply_set_vars：user 入 vars，SET 参数 `$user` → 实值（SETVAR 消失）；
5. _emit_js 逐条产 JS（location.href 赋值/轮询 Promise/querySelector 赋值）；
6. 返回 `List[str]`——每元素可直接 page.evaluate。

LLM 路径：`generate_script(html, query)` → prompt+GOAL/HTML 段（L344-359）→ LLM 返回 c4a 脚本 → 剥 fence → compile → Result。

## 5. 设计决策

- **DSL 中间层 vs LLM 直写 JS**：①可校验（语法错带行列号，裸 JS 运行时才炸）；②可组合（PROC/SETVAR/USE 是 LLM 难稳定产出的结构，语法强制）；③安全收窄（命令集封闭，EVAL 是唯一逃逸口且被 try/catch 包）。编译器小因语法面刻意窄。
- **include 编译期文本展开**：产物是纯 JS 片段，浏览器运行时无文件系统；seen 防循环是宏展开标准防护。
- **SETVAR 编译期变量**：变量值来自静态文本无用户输入——省运行时变量表；代价是 IF 分支内 SETVAR 不按运行时分支生效（按文档序一次过替换）。
- **门面 Result vs 底层异常**：Compiler 异常带精确位置；C4ACompiler 转 ErrorDetail+Suggestion 结构化。Suggestion 附改写源行（L192）是"错误即教学"的产品化细节。
- **prompt 强调 data-* 是 gold、动态 class 是 poison**（L1182-1184）：LLM 生成选择器最大失败模式是抄可见 class——领域经验烧进 prompt 是第一道闸。
- **vs Playwright codegen**：录制需真浏览器驱动；C4A-Script 卡位"LLM 友好的最小充分语法"。

## 6. 新人提示

- 上手：读 DEMO（L665-681）→ `python -m crawl4ai.script.c4ai_script` 跑看 JS → 再读 GRAMMAR（L131-193）。
- 选择器**必须**反引号（L185）；漏反引号是 E006 最高频错误，错误信息直接给包好建议（c4a_compile.py:216-224）。
- PROC 必须先定义后调用（collect 在 inline 之前）。
- SETVAR 两个坑：IF 分支内不按运行时生效；未知 `$var` 原样穿透进 JS（L373），表现为字符串字面量而非报错。
- generate_script 的 GOAL 哨兵有拼写 bug（勘误②）；html 超 100K 静默截断（L353）。
- 两套错误 API 别混：compile_string 抛 C4AScriptError（旧），C4ACompiler.compile 返回 CompilationResult（新）。
- REPEAT 计数可用反引号 JS 表达式，非数字真值执行一次（L576-585）适合"循环到不满足"。

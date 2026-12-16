# 11 · script —— C4A-Script 领域脚本编译器：Lark 文法到浏览器 JS 的五遍流水线

> 勘误注记（源码核实）：①任务书"prompts.py 1174 行 GENERATE_SCRIPT_PROMPT"核实为**位于 prompts.py 第 1174 行**（L1174-1437 约 264 行长的 r 字符串），非"1174 行长"；②c4a_compile.py:347 哨兵拼写 bug：GOAL 段开标记写成 `<<goael>>`（goael），闭标记却是 `<</goal>>`（L349）——开闭不匹配，靠 LLM 容错才没炸；③`perform_completion_with_backoff` 首参名确为 `prompt_with_variables`（utils.py:1785-1787），c4a_compile.py:366 的关键字传参正确（勿误判为 bug）；④模块级便捷函数 `compile`（c4a_compile.py:386）遮蔽内置名，`from crawl4ai.script import *` 会污染命名空间。

## 1. 角色定位

图谱 L12「C4A 脚本编译器」共 4 节点（c4ai_script.py/c4a_compile.py/c4a_result.py/__init__.py，合计 1339 行）。它是仓内唯一编译器子系统：把自然语言式的浏览器操作 DSL（WAIT/CLICK/SET/PROC…）翻译成一段段可直接 `page.evaluate` 的 JavaScript，经 `CrawlerRunConfig(js_code=[...])` 喂给浏览器层——文件头自述"no core modifications"（c4ai_script.py:5）。三层分工：c4ai_script.py 是真编译器（Lark 文法+Transformer+多遍处理），c4a_compile.py 是 no-exceptions 门面（结果包装+LLM 生成入口），c4a_result.py 是纯数据类型库。它也是 prompts.py 两大 GENERATE 提示词（L1174/L1440）的运行时归宿——LLM 生成 DSL、编译器验证落地，构成"自然语言→DSL→JS"两级翻译。

## 2. 内部结构

**文法（c4ai_script.py:131-193）**：内嵌 EBNF 字符串交给 Lark（lalr 解析器，L326）。命令 18 种（wait/nav×4/click×3/move/drag/scroll/type/clear/set_input/press/key_down/key_up/eval/setvar/proc_call）；控制流 `if_cmd : "IF" "(" condition ")" "THEN" command ("ELSE" command)?`（L167）与 `repeat_cmd`（L168）——**THEN/ELSE 只接单条命令**，无块语义；条件三型 NOT/EXISTS/JS 反引号（L170-173）；终端 `NAME` 允许前导 `$`（L183）；`%ignore NEWLINE`（L192）——换行不进文法，行结构纯装饰。

**AST→IR（L211-319）**：`ASTBuilder(Transformer)` 以 `@v_args(inline=True)` 直接收展开参数。关键翻译：`wait_cmd`（L225-238）三态判别——数字→seconds、双引号→text、反引号→selector；`_handle_click`（L256-264）单参选择器、双参坐标；`setvar`（L284-292）手工剥 Token/Tree 两层取值；条件编成 `("NOT",…)/("EXISTS",sel)/("JS",expr)` 元组（L305-312）；注释编成 `Cmd("NOP")`（L296）。IR 仅 Cmd(op, args) 与 Proc(name, body) 两个 dataclass（L198-206）。

**编译五遍（Compiler.compile，L336-340）**：①`_parse_with_includes`（L343-353）Lark 解析 + Transformer，遇 `INCLUDE` 递归读文件展开，`seen` 集合查环（L350）；②`_collect_procs`（L355-360）抽走 Proc 存注册表；③`_inline_calls`（L362-370）递归展开 CALL，未知过程抛 "Unknown procedure"（L367）；④`_apply_set_vars`（L372-384）SETVAR 落变量表，`$(\w+)` 正则替换只作用于 TYPE/EVAL/SET 三命令的参数（L382）；⑤`_emit_js` 逐条产 JS（L340 过滤 NOP）。

**JS 发射器（L387-588）**：GO 四句直翻 location/history（L389-392）；WAIT 三态——seconds 直 setTimeout、selector/text 产 setInterval(100ms) 轮询+超时 reject 的 Promise（L394-420，默认 10s L396）；CLICK 族产 dispatchEvent(MouseEvent) 片段（L423-451，带 focus）；DRAG 产 mousedown→mousemove→mouseup 三连（L459-469）；TYPE 追加 activeElement.value 并派 input 事件（L476-486）；SET 先清空再赋值并派 input+change 双事件（L501-516，框架兼容关键）；PRESS 族派 KeyboardEvent（L518-521）；EVAL 包 try/catch（L523-532）；IF 递归 `_emit_condition`（L590-601）+ `_handle_cmd_or_proc`（L603-617，**第二处过程内联点**——IF/REPEAT 体里的 CALL 发射期才展开）；REPEAT 计数 `isdigit()` 走数字 for，反引号当 JS 表达式生成运行时判型包装（L559-586）。

**门面与结果类型（c4a_compile.py / c4a_result.py）**：`C4ACompiler.compile` 永不抛异常，失败转 `ErrorDetail` 列表（c4a_compile.py:42-91）；错误码表 E001-E007/E999（L31-40）；`_handle_unexpected_token` 把 Lark 错误翻成人话——缺 THEN（L186-194）、缺 ENDPROC（L195-201）、缺反引号还带自动修复建议（L216-224）；`generate_script`（L322-382）一次性 LLM 调用：GOAL/HTML/MODE 三段拼 user_prompt（**`<<goael>>` 拼写 bug 在 L347**）、html 截断 10 万字符（L353）、按 mode 选两 GENERATE 提示词之一（L362）、正则剥 markdown 围栏（L377）。c4a_result.py 全是 dataclass/枚举：ErrorDetail.formatted_message 产出带 `^` 标记与 `~` 波浪尾的终端错误（c4a_result.py:105-107）。

## 3. 外部连接（图谱边）

- **下游执行**：编译产物 `List[str]` 交给 `CrawlerRunConfig.js_code`；浏览器层 `execute_js_code` 收 str 或 List，列表逐条顺序执行（async_crawler_strategy.py:2077-2080），调用点 L1038-1040。
- **LLM 侧**：GENERATE_SCRIPT_PROMPT（prompts.py:1174，c4a/js 双模式选择+“CODE ONLY”硬约束）与 GENERATE_JS_SCRIPT_PROMPT（L1440，纯 JS 版：async IIFE+waitForElement 模板表）；utils 的 `perform_completion_with_backoff` 做重试。
- **配置侧**：`LLMConfig` 从 async_configs 引入（c4a_compile.py:23）；`script/__init__.py` 导出 C4ACompiler + 便捷函数 + 结果类型（L5-13）。

## 4. 数据流

路径一（手写 DSL）：`.c4a` 文件或字符串 → C4ACompiler.compile → 五遍流水线 → js_code 列表 → CrawlerRunConfig → 浏览器逐条 evaluate。路径二（自然语言）：`generate_script(html, query, mode="c4a")` → 拼 GOAL/HTML/MODE → LLM 产 DSL → 剥围栏 →（可选）compile 验证/转 JS。错误路径：Lark 异常 → `_exception_to_error` 分类 → ErrorDetail（行列号+上下文+建议）→ CompilationResult(success=False)，上层永远拿结果对象不拿异常。

## 5. 设计决策

1. **编译期宏而非运行时解释**：PROC/SETVAR/INCLUDE 全在编译期展开消解，运行到浏览器的已是纯 JS——浏览器侧零依赖、零解释器。
2. **单命令 IF/REPEAT 的克制取舍**：文法上拒绝块控制流（L167-168），复杂逻辑引导走 EVAL 原生 JS——DSL 只覆盖高频简单序列，避免长成一门真语言。
3. **过程内联两处不对称**：顶层 CALL 在第③遍展开（L362-370），IF/REPEAT 体内的 CALL 在发射期展开（L603-617）——同一语义两个入口，是理解的坑也是实现的捷径。
4. **no-exceptions 门面**：c4a_compile 永远返回 CompilationResult，把 Lark 的突兀异常翻译成带建议的结构化错误——为 IDE/CLI 集成设计；c4ai_script 底层保留异常版 API（compile_string L623-640）供愿意 try/except 的用户。
5. **保真怪癖**：`$var` 替换只动 TYPE/EVAL/SET（L382），选择器里的 `$` 不替换——变量不能用于选择器是刻意收缩，避免与 CSS 语义冲突。

## 6. 新人提示

- REPEAT 计数写反引号是运行时表达式（如 `` `document.querySelectorAll('.item').length` ``，L573-586），写普通数字是编译期常量——两者生成的 JS 结构完全不同。
- `<<goael>>` 哨兵（c4a_compile.py:347）说明 prompt 拼装无单测守护；自己扩展 user_prompt 段时先修这个拼写再动结构。
- IF 的 THEN 后只能跟一条命令，`IF (...) THEN CLICK x WAIT 2` 会把 WAIT 解析成下一条独立命令——多步条件逻辑必须 PROC 包裹或改 EVAL。
- 文法 `%ignore NEWLINE`（L192）意味着一行写多条命令也合法；反过来"行"不是语法单位，报错行列号来自 Lark token 而非视觉行。
- `from crawl4ai.script import *` 会把 `compile` 带进命名空间遮蔽内置——显式 `from crawl4ai.script import C4ACompiler` 更安全。
- WAIT selector 轮询间隔硬编码 100ms、默认超时 10s（L396/L404），改超时靠 WAIT 的第二个 NUMBER 参数（文法 L139），改间隔只能改发射器。

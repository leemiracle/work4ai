# 09 · hookify 插件：四个 Python 钩子执行器与一个零依赖 markdown 规则引擎

> 定位：hookify 是 13 件官方插件里唯一用 Python 写执行层的（其余是 bash 或 TS）。它把 Claude Code 的 hook 系统变成一个"规则即 markdown"平台：用户在项目 `.claude/` 下丢一个带 frontmatter 的 `.local.md` 文件，四个常驻执行器就会在每次工具调用、收笔、提交提示词时评估这些规则并警告或阻断。本篇拆它的执行器同构、sys.path 手术、手写 YAML 解析器与规则引擎。

## 一、角色定位：给 hook 系统加一层"用户可写"的 DSL

Claude Code 原生 hook 要求用户编 JSON 写脚本——门槛在"写代码"。hookify 的提案：把常见诉求（"别再 rm -rf"、"改 .env 前提醒我"）压缩成一个 markdown 文件，frontmatter 声明触发条件，正文写给 Claude 看的提示语。`marketplace.json:84-93` 描述其为 "prevent unwanted behaviors... Define rules via simple markdown files"。四个 slash 命令（`/hookify`、`:list`、`:configure`、`:help`）+ 一个 conversation-analyzer agent + 一个 writing-rules skill 构成配套：`/hookify` 走四步流水线（分析行为 → 勾选 → 生成规则 → 确认激活）。

它在谱系里的位置特别：plugin-dev 是"造插件的插件"，hookify 是"造 hook 的插件"——都属元工具，但 hookify 把生成物从"需重启生效的代码"变成"立即生效的数据"（`commands/hookify.md:154` "Rules are active immediately - no restart needed!"，因执行器每次事件重新 glob）。

## 二、内部结构：四执行器同构 + core 两模块

`hooks/hooks.json` 注册四事件各一执行器：PreToolUse → `pretooluse.py`、PostToolUse → `posttooluse.py`、Stop → `stop.py`、UserPromptSubmit → `userpromptsubmit.py`（`hooks.json:4-47`），统一 `python3 ${CLAUDE_PLUGIN_ROOT}/hooks/<name>.py` + `timeout: 10`。四文件行数 74/66/59/58（`wc -l` 实测）——diff 证实是同一模板的裁剪变体：pretooluse.py 最全，pre 版 `:41-49` 按 tool_name 把 Bash 映射为 `bash` 事件、Edit/Write/MultiEdit 映射为 `file`；userpromptsubmit.py 压缩成一行 `load_rules(event='prompt')`（`userpromptsubmit.py:37`）。

核心在 `core/` 两模块。`config_loader.py`（298 行）：`load_rules` 以 `os.path.join('.claude', 'hookify.*.local.md')` 为 glob（`:210`）——**相对当前工作目录**，规则跟项目走不跟插件走；按 event（`:220-222`，`all` 恒匹配）与 enabled（`:225`）过滤，三级异常分类保证单个坏文件不拖垮整批（`:228-239`）。`Rule` dataclass（`:33-42`）八字段 name/enabled/event/pattern(legacy)/conditions/action(warn|block)/tool_matcher/message；新旧写法在 `from_dict` 归一（`:44-84`）：老式单 pattern 按 event 推断字段（`:61-67`）转一条 conditions。

`rule_engine.py`（314 行）纯评估器。`evaluate_rules`（`:35`）三态输出：block 命中时 Stop 返回 `{"decision": "block", "reason": ...}`（`:66-71`）、Pre/PostToolUse 返回 `hookSpecificOutput.permissionDecision: "deny"`（`:72-79`）——同一语义在两种事件协议上的两种表达；warn 只发 `systemMessage`（`:87-91`）；全不匹配返回空 dict（`:94`）。求值链：tool_matcher 先行（`'|'` OR，`:137-142`），conditions 必须全真（`:121-123`）。六算子 `:166-176`：regex_match/contains/equals/not_contains/starts_with/ends_with，正则 `@lru_cache(maxsize=128)` 缓存编译（`:14`）且**恒 IGNORECASE**（`:24`）——大小写不敏感是默认而非选项。

## 三、外部连接：与 Claude Code hook 协议的四个接点

执行器与宿主的契约在 stdin/stdout：读 stdin JSON（`pretooluse.py:39`），写 stdout JSON（`:59`）。字段映射是 `_extract_field`（`rule_engine.py:182-254`）：直接查 `tool_input`（`:196-200`）；Stop 特供 `reason` 与 `transcript`——后者**读整个 transcript 文件**进内存匹配（`:207-228`），这既是 stop 规则能写"完成检查"的原因，也是大 transcript 的性能隐患；UserPromptSubmit 特供 `user_prompt`（`:226-228`）；再按工具类型映射：Bash→command（`:231-233`）、Write/Edit 的 content/new_string/old_string/file_path（`:235-244`）、MultiEdit 把所有 edits 的 new_string 拼成一段（`:246-252`）——跨 edit 边界的模式会意外命中。

生态连接三方向。向上，`commands/hookify.md:9` 第一步 "Load the hookify:writing-rules skill"——命令不内嵌语法文档靠 skill 注入（374 行）。向旁，无参数时起 conversation-analyzer agent（`:25-27`），剧本要求"读用户消息找 frustration 信号"（`agents/conversation-analyzer.md:12`）——从纠错、反问、重复修复行为反推该立什么规则，规则的产生本身被代理化，这是 hookify 最有想象力的环节。向下，`examples/` 附四个成品规则（dangerous-rm 用 `action: block`、console-log-warning、require-tests-stop、sensitive-files-warning），既文档又测试样例。

## 四、数据流：一条规则从对话到拦截

以"/hookify 别再 rm -rf"为例：`$ARGUMENTS` 非空跳过 analyzer（`hookify.md:19-21`）但仍扫最近 10-15 条用户消息补上下文（`:21`）→ AskUserQuestion 勾选行为、定 warn/block、确认 pattern（`:62-80`）→ Write 生成 `.claude/hookify.dangerous-rm.local.md`（`:135`）→ 下次 Bash 调用时 pretooluse.py 被 hooks.json 拉起：sys.path 手术 → load_rules glob 到新规则 → RuleEngine 用缓存正则（IGNORECASE）匹配 command → block 返回 deny，Claude 看到正文警告语。写入位置契约钉在 `hookify.md:126-136`：Step 4 反复强调 "current working directory 的 `.claude/`，NOT the plugin directory"（`:128` 大写 IMPORTANT）——因 glob 相对 cwd（`config_loader.py:210`），写错位置规则静默失效，Troubleshooting 首条即排查此坑（`:220`）。

## 五、设计决策与批判

四个决策。其一，**sys.path 手术式导入**（`pretooluse.py:14-23`）：Python 以脚本目录为 sys.path[0]，执行器却在 `hooks/` 子目录、包根在上两级——把 `CLAUDE_PLUGIN_ROOT` 的父目录插进 sys.path 前列，`from hookify.core import ...` 即可解析；插件装任意路径导入不碎，代价是依赖宿主正确注入环境变量。其二，**永不阻断的失败哲学**：ImportError 输出 systemMessage 后 exit 0（`:28-32`），main 的 finally 无条件 exit 0（`:68-70`，注释 "ALWAYS exit 0 - never block operations due to hook errors"）——安全插件自己绝不能成为故障点。其三，**零依赖手写 YAML 子集解析器**（`config_loader.py:87-195`）：不引 PyYAML，缩进状态机支持顶层键/列表项/内联逗号字典/多行字典四形态（`:164-187`）——换来"有 python3 就能跑"，代价是引号嵌套、锚点、多行字符串全不支持。其四，**规则热加载**：每次事件重新 glob+解析，规则文件即唯一事实源。

批判三点。IGNORECASE 无开关（`rule_engine.py:24`）对大小写敏感模式（环境变量名）会误伤；transcript 全量读入（`:212-213`）长会话下是每轮 O(会话长度) 开销，且字段值 None 时静默不匹配（`:159-160`）——写错字段名的规则不报错只是永不触发，调试体验差；解析器对 frontmatter 含 `---` 的正文会切错（`split('---', 2)`，`:98`）。

## 六、新人提示

写第一条规则：抄 `examples/dangerous-rm.local.md` 改 frontmatter → `/hookify:list` 确认被发现 → 故意触发看警告——不通时按序查：文件在**项目** `.claude/` 吗、`enabled: true` 在吗、event 是 bash/file/stop/prompt/all 五者之一吗（`hookify.md:158-164`）。写 stop 类规则先读 writing-rules 的正则节，记住大小写不敏感默认值。扩展算子或字段映射，改 `rule_engine.py` 的 `_check_condition`（`:144`）与 `_extract_field`（`:182`）两处即可，四执行器不动——它们只是事件协议适配层。

📌 下一篇（10）看 plugin-dev：hookify 造 hook，plugin-dev 造整个插件——七技能+三 agent 的元工具，以及它文件里那些没删干净的生成残留。

✍️ 练习：写一条 `event: file` + conditions 两连（file_path 匹配 `\.env$` 且 new_text contains `API_KEY`）的规则，验证多条件 AND 语义；再故意把字段名写成 `filepath`，观察规则静默失效——体会"None 即不匹配"的调试陷阱。

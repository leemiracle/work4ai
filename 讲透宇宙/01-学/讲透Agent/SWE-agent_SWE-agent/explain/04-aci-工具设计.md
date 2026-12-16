# 04 · ACI 工具设计：命令束、11 种解析器与编辑器族

## 一、角色定位

SWE-agent 的立身之本不是 agent 框架本身，而是一个理念：**ACI（Agent-Computer Interface，代理-计算机接口）**——论文标题直译即"代理-计算机接口使自动化软件工程成为可能"（README.md:105 的引用条目）。类比 HCI（人机接口）之于 GUI，ACI 认为 LLM 需要一套为它的认知特性专门设计的操作界面：输出要简洁可解析、编辑要防呆、危险操作要拦截、反馈要即时。`sweagent/tools/` 三件套就是这一理念的完整落地：`parsing.py`（11 种解析器，图谱全仓第一枢纽）定义"模型怎么说"，`commands.py`/`bundle.py` 定义"命令长什么样"，`tools.py` 的 `ToolHandler` 定义"怎么装进容器、怎么拦、怎么读状态"，`tools/` 顶层目录的编辑器族则是精心打磨的 ACI 展品。理解本篇，就理解了 SWE-agent 区别于"裸 bash + ReAct"的全部增量。

## 二、内部结构

**Command/Argument 数据模型**（`commands.py:52-100`）。每个命令 = `name` + `docstring` + 可选 `signature` + 可选 `end_name`（有它就是多行命令，如 `edit ... end_of_edit`）+ `arguments` 列表。`Argument.argument_format` 默认 `{{value}}`（Jinja 语法，`commands.py:70-71` docstring 明确警告别写成 `{value}`）。`invoke_format`（`commands.py:102-131`）把签名里的 `<arg>`/`[--arg]` 占位符规整成 Python format string；`validate_arguments`（`commands.py:164-202`）五连校验：必选参数不得排在可选后、名字唯一、匹配 `ARGUMENT_NAME_PATTERN`（`commands.py:30`）、签名占位与参数表双向对账（`_extract_keys`，`commands.py:33-49`）。`BASH_COMMAND`（`commands.py:206-220`）是内建的兜底 bash 工具。

**11 种解析器**（`parsing.py:607-619` 的 ParseFunction 联合，全部 pydantic 模型带 `type` 判别字段）。按能力光谱排列：

- **零格式**：`ActionOnlyParser`（`parsing.py:97-106`，整条消息就是动作，人类模式专用）、`Identity`（`parsing.py:354-368`，thought=action 原样返回）。
- **首词校验**：`ActionParser`（`parsing.py:72-94`，首词必须是已知命令名）。
- **围栏族**：`ThoughtActionParser`（`parsing.py:109-165`）——论文同款，取**最后一个**顶层 ``` 围栏为动作；实现用栈匹配（`parsing.py:149-159`）正确处理嵌套围栏，docstring 诚实说明多个无名围栏时只取最后一个（`parsing.py:139-147`）。`EditFormat`（`parsing.py:324-351`）继承它、换错误文案，专供整窗重写编辑器。`BashCodeBlockParser`/`SingleBashCodeBlockParser`（`parsing.py:541-604`）抓 ```bash 围栏，前者全收多块拼接、后者强制恰好一块。
- **结构化文本**：`XMLThoughtActionParser`（`parsing.py:168-218`，`<command>` 标签）、`XMLFunctionCallingParser`（`parsing.py:225-321`，`<function=bash><parameter=command>` 风格，给不支持原生 function calling 的模型伪造一个）；`JsonParser`（`parsing.py:455-538`，`{"thought":..., "command":{...}}`）。
- **原生工具调用**：`FunctionCallingParser`（`parsing.py:371-452`）——默认解析器（`tools.py:112`），消费 litellm 返回的 `tool_calls` 字段，强制**恰好一个**调用（`parsing.py:442-449`，0 个报 `missing`、多个报 `multiple`，错误码直接驱动 requery 模板分支）。

**Bundle 装载单元**（`bundle.py:15-46`）。一个 bundle = 仓外目录（`config.yaml` + `bin/` 脚本 + 可选 `install.sh`）。`validate_tools` 校验路径与 config 存在、`hidden_tools` 必须真实存在（`bundle.py:30-32`）；`commands` property 把 YAML tools dict 实例化成 `Command` 并滤掉隐藏工具（`bundle.py:42-47`）。

**ToolHandler**（`tools.py:227`）。构造即 deepcopy 配置（`tools.py:237`，防多线程批跑共享态）；`_get_command_patterns`（`tools.py:411-430`）为每个命令编译正则，多行命令用 `name ... end_name` 模式（`tools.py:417-420`）。

**编辑器族**（`tools/` 顶层）。三支主力：`edit_anthropic`（str_replace_editor——五命令 `view/create/str_replace/insert/undo_edit` 枚举参数，`tools/edit_anthropic/config.yaml`，docstring 注明源自 OpenHands；`install.sh` 装 tree-sitter 且"失败也继续"，注释指向 issue #1179）、`windowed_edit_linting`（行号区间替换 + lint 反馈，`tools/windowed_edit_linting/config.yaml` 的 `edit <start>:<end>` + `end_of_edit` 多行结构，docstring 用大写强调缩进敏感）、`windowed_edit_replace`/`windowed_edit_rewrite`（同族变体）。

## 三、外部连接

- **agent 主循环**：`parse_actions`（`tools.py:378-380`）被 `forward` 调用（`agents.py:1045`）；`should_block_action`（`tools.py:353-367`）被 `handle_action` 前置调用（`agents.py:946`）；`check_for_submission_cmd`（`tools.py:372-376`）靠 `<<SWE_AGENT_SUBMISSION>>` 哨兵串识别提交——这个串由 submit 工具脚本打印，另一例工具层反向通信。
- **models 层**：`use_function_calling`（`tools.py:154-156`）决定 LiteLLMModel 是否带 `tools` 参数（`models.py:708-709`）；`ToolConfig.tools` property（`tools.py:193-195`）把每个 Command 经 `get_function_calling_tool`（`commands.py:133-162`）转成 OpenAI function calling schema（含 enum/items/required）。
- **环境层**：`install`（`tools.py:252-254`）把 bundle 上传到 `/root/tools/{name}` 并 chmod（`tools.py:296-309`）、source install.sh、并发 `which` 探活每个命令（`tools.py:276-290`，bash 免检）；`reset`（`tools.py:256-264`）设环境变量 + 写 `/root/.swe-agent-env` 注册表 + 重置 `/root/state.json`。
- **config 变体**：所有 `config/*.yaml` 的 `agent.tools.bundles` 列表都指向这里（第 5 篇展开）。
- **HumanModel**：多行命令的 `end_name` 表（`tools.py:201-203` 填充，`models.py:352-354` 消费）让人类终端输入也能用 `edit ... end_of_edit`。

## 四、数据流

一次"模型输出 → 容器执行"的完整变换链：

1. **解析**：`FunctionCallingParser._parse_tool_call`（`parsing.py:397-437`）取 tool_call 名字查命令表，参数三重校验（JSON 合法、必选齐、无多余——多余参数里 `end_name` 被宽容丢弃，`parsing.py:416-418`，因为模型总爱把终止符塞进参数）；每个参数值经 `_should_quote`（`tools/utils.py:39`）判断是否 shell 转义（None 转空串，`parsing.py:426-428`，issue #1159），再套 `argument_format` Jinja 模板（`parsing.py:431-436`），最后 `command.invoke_format.format(...)` 拼出最终 shell 命令行。**关键洞察：SWE-agent 的 function calling 终点是 bash 命令行字符串，不是原生工具执行**——schema 只是让模型输出更规约的壳。
2. **拦截**：`should_block_action` 三层筛——前缀 blocklist（vim/emacs/gdb 等交互命令，`tools.py:37-49`）、全等 blocklist_standalone（裸 `python`/`bash`，`tools.py:51-66`）、`block_unless_regex`（radare2 必须带 `-c` 才放行，`tools.py:68-72`）。命中即抛 `_BlockedActionError` 进 requery。
3. **多行防护**：`guard_multiline_input`（`tools.py:382-388`）找到动作里第一个多行命令匹配（`tools.py:390-409` 按出现位置排序），在其首行后插 `<< '{end_name}'` heredoc 终止符——让 bash 把后续 N 行当 stdin 而不是逐行解释。
4. **状态回流**：`get_state`（`tools.py:337-348`）跑每个 bundle 的 `state_command`（如 edit_anthropic 的 `_state_anthropic`），脚本把状态写进 `/root/state.json`（当前文件、窗口位置等），ToolHandler 读回（`tools.py:317-335`）注入 next_step 模板变量——**环境状态经 JSON 文件这条侧信道进提示词**，不靠解析 stdout。
5. **文档生成**：`generate_command_docs`（`tools/utils.py:75`，由 `model_post_init` 调用，`tools.py:214-218`）自动把命令表渲染成 `{{command_docs}}` 模板变量——非 function calling 模式的系统提示词全靠它自描述工具。

## 五、设计决策

**决策一：解析器家族而非单解析器**。11 种解析器对应真实世界约束：老模型只会围栏、新模型该用原生调用、Claude 系偏好 XML、人类输入要零格式。每个解析器自带 `error_message` 模板（如 `parsing.py:236-252` 按 error_code 分支），解析失败→FormatError→requery 的闭环里，**纠错文案也是接口设计的一部分**。

**决策二：命令即数据**。命令不是 Python 函数而是 pydantic 模型 + 外置 bash 脚本，带来三个杠杆：同一 Command 定义同时渲染出 function calling schema（`commands.py:133`）、命令行文档（`generate_command_docs`）、多行正则（`tools.py:411`）；`hidden_tools` 允许保留内部命令（如 `_state_anthropic` 以下划线开头）不暴露给模型；新工具零代码新增——放个目录写 YAML 即可。

**决策三：blocklist 是 ACI 的护栏层**。交互式命令（vim/gdb/less）对无超时机制的 agent 是死锁陷阱；`python -m venv`/`make` 被拦是防环境状态污染。三层粒度（前缀/全等/条件正则）说明这是从实战事故里长出来的清单。

**决策四：围栏解析取最后一个顶层块**。`ThoughtActionParser` 的栈实现（`parsing.py:150-159`）牺牲"模型想跑多个块"的表达换确定性——多块场景显式报错引导模型重发，比猜错执行强。`BashCodeBlockParser` 则反向选择全收，证明这是可调的策略而非缺陷。

**决策五：编辑器防呆即 ACI 精髓**。`windowed_edit_linting` 的 docstring 用全大写警告缩进（"THIS COMMAND REQUIRES PROPER INDENTATION"）、`edit_anthropic` 的 `old_str` 必须唯一匹配否则拒绝执行、undo_edit 提供——每个约束都对应一类 LLM 高频失误（缩进丢失、歧义匹配、误编辑无退路）。

## 六、新人提示

1. 加自定义工具的最小路径：`tools/my_tool/{config.yaml,bin/,install.sh}` 三件套 + 配置里 `bundles: [{path: tools/my_tool}]`；YAML 里的 `signature` 占位符写法见 `commands.py:110-125` 的四种子格式，写错会被校验器点名。
2. 排查"解析总失败"先确认三件事一致：配置的 `parse_function.type`、模型实际输出格式（围栏 or tool_calls）、`enable_bash_tool=False` 只允许配 function_calling/json 解析器（`tools.py:207-211` 的硬校验）。
3. `_should_quote` 的语义是"值里有空格/特殊字符才引号包裹"——自定义命令若期望裸值（如行号），给 `argument_format` 写死而别依赖默认。
4. 调试 blocklist 误伤：`should_block_action` 是纯前缀/全等匹配，`tail -f` 在清单里意味着 `tail file.log` 放行但 `tail -f` 被拦；自定义清单时保持"前缀语义"心智。
5. 状态侧信道（`/root/state.json` + `registry_variables` 写 `/root/.swe-agent-env`）是工具与提示词之间的官方通道；想让模型看到新变量，写 state_command 而不是解析命令输出。
6. 想复刻 SWE-agent 论文基线：`ThoughtActionParser` + windowed 编辑器 + `{{command_docs}}` 的组合才是 2024 论文口径，别拿默认 function calling 配置跑历史对比。

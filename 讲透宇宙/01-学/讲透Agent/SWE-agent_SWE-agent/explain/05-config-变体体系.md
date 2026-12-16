# 05 · config 变体体系：default 基座与六变体族

## 一、角色定位

`config/` 目录是 SWE-agent 的"预设策略库"。由于整个框架是配置驱动的（第 1 篇的 BasicCLI 机制），一个 YAML 文件就完整定义了一种 agent 形态：系统提示词、工具束组合、解析器、历史压缩策略、模型参数。`default.yaml` 是所有子命令的默认加载项（`sweagent/run/common.py:194` 的 `default_config_file = CONFIG_DIR / "default.yaml"`），其余变体要么沿一个轴改动（解析器、多模态、极简），要么面向特殊任务域（刷题）。研究这些配置的差分，比读任何文档都更直白地展示"ACI 设计空间"的真实权衡——每一行差异都是一次实验结论。本篇另有一项重要勘误任务：`config/README.md:1` 仍写着 "Default config: `anthropic_filemap.yaml`"，但该文件早已不存在——这是 README 滞后于代码演进的实证。

## 二、内部结构

**default.yaml 基座**（69 行）。头两行自报家门："# Formerly called: anthropic_filemap.yaml"（`config/default.yaml:1`）——血统来自 Anthropic computer use demo 的 filemap 风格。四大支柱：①模板极简——system 只有一句"helpful assistant that can interact with a computer"（`config/default.yaml:6-7`），instance 模板给出五步工作法（找代码→复现→改→复跑→想边界）；②工具束三件 `tools/registry` + `tools/edit_anthropic` + `tools/review_on_submit_m`（`config/default.yaml:41-44`）——编辑靠 str_replace_editor，提交前还有一轮"自查评审"（`SUBMIT_REVIEW_MESSAGES`，`config/default.yaml:47-61`，让 agent 复跑复现脚本、revert 测试文件改动后二次提交）；③`registry_variables` 打开 `USE_FILEMAP: 'true'`（`config/default.yaml:45-46`）；④解析器用原生 function calling（`config/default.yaml:64-66`），`enable_bash_tool: true` 保底，历史处理器只挂 `cache_control`（`config/default.yaml:67-69`）——不压缩、只打缓存标，是"长上下文时代"的新默认。

**default_backticks.yaml**：与 default 逐字相同（同源于 anthropic_filemap，`config/default_backticks.yaml:1` 同款头注释），唯一实质差异是解析器改 `thought_action`（`config/default_backticks.yaml:65-66`）——给不支持 function calling 的模型用的镜像配置。**两个文件并存本身就是一份消融对**。

**default_mm_with_images.yaml / default_mm_no_images.yaml**：多模态双胞胎。with_images 版打开 `disable_image_processing: false`（`config/default_mm_with_images.yaml:6`）、加挂 `tools/image_tools` bundle（第 49 行）、历史处理器加 `image_parsing`（第 75 行，把 base64 图转多模态消息）、`max_observation_length` 提到 10_000_000（第 43 行，注释"need longer for images"——base64 编码体积膨胀 4/3 的现实代价）。no_images 版（`config/default_mm_no_images.yaml:7`）用注释而非删除保留开关（第 48/74 行），让两文件可 diff 对照。**这对文件是"同一能力的开/关对照实验"的配置化表达**。

**bash_only.yaml**（222 行，最长）：降维配置——工具束只剩 `tools/submit`（`config/bash_only.yaml:210-211`），解析器 `single_bash_code_block`（第 213 行），系统提示词从"helpful assistant"膨胀成 REPL 规则书：THOUGHT 段 + 恰好一个 ```bash 块，正反例齐全，sed/cat/nl 的用法示例直接写进提示词（替代专用编辑器）。观察超长模板改为头尾各留一半的 `observation_head/elided_chars/observation_tail` 三段式（第 192-200 行）；`max_observation_length` 收紧到 10_000（第 181 行）；`execution_timeout` 放宽到 60s（第 209 行）；模型段显式给了完整限额组（`total_cost_limit: 1500.0`/`temperature: 0.0`/`delay: 0.0`/`retry`，第 217-220 行）。**"任何能跟指令的 LM 都能跑"是它的自我定位**（文件头注释）。

**coding_challenge.yaml**（104 行）：LeetCode 域改造，文件头直言"shows how to repurpose the agent"。工具束回到 windowed 世家（`tools/windowed` + `tools/search` + `tools/windowed_edit_replace` + `tools/submit`，`config/coding_challenge.yaml:96-99`）；`WINDOW: 100` 窗口变量（第 81 行）；解析器 `thought_action`（第 101 行）；历史压缩回到论文经典的 `last_n_observations n=5`（第 102-104 行）；还带了一条人类演示轨迹（第 77-78 行）。

## 三、外部连接

- **run 层**：`BasicCLI` 无 `--config` 时自动加载 default.yaml（`common.py:299-312` 的分支），`--config a.yaml --config b.yaml` 深合并（`common.py:286-298`）；输出目录名取首个配置文件 stem（`run_single.py:76-79`）。
- **agent 层**：`system_template`/`instance_template`/`next_step_template` 三模板被 `TemplateConfig`（`agents.py:60`）消费；`{{command_docs}}`、`{{working_dir}}`、`{{problem_statement}}` 等变量由 `_get_format_dict`（`agents.py:658-673`）与 bundle state_command 供给。
- **tools 层**：`bundles` 列表指向 `tools/` 顶层各目录（第 4 篇）；`registry_variables` 经 `ToolHandler.reset` 写进 `/root/.swe-agent-env`（`tools.py:262`）；`parse_function.type` 实例化 11 解析器之一。
- **models 层**：`model:` 段直接落 `GenericAPIModelConfig` 字段（第 3 篇）。
- **历史管线**：`history_processors` 列表落 `HistoryProcessor` 判别联合（`history_processors.py:390-399`），default 系用 cache_control、challenge 用 last_n_observations——两种上下文策略的分野。

## 四、数据流

一份配置的生命周期：**YAML → 合并树 → pydantic 树 → 运行时对象**。CLI 载入后先与后续 `--config`/命令行参数深合并成 dict 树；`CliApp.run` 按 `AgentConfig` 联合类型的 `type` 字段（default/retry/shell）选配置类实例化；`get_agent_from_config` → `DefaultAgent.from_config`（deepcopy 防共享，`agents.py:505`）→ 内部再分发：`templates` 直接持有、`tools` 包装成 `ToolHandler`（`agents.py:509`）、`model` 经 `get_model`、`history_processors` 保持列表由 `messages` property 逐步串行（`agents.py:547-549`）。运行期配置回写两处：`.traj` 里的 `replay_config`（可精确重放）与输出目录的 `config.yaml`（`run_single.py:196-197`）——**配置本身就是产物的一部分**。

变体差异在同一数据流上的投影：bash_only 在"解析"环节降维（无工具 schema，纯围栏）、在"观察"环节头尾截断；mm 双胞胎在"历史处理"环节插图像升级；default 在"提交"环节多一道自查评审（review_on_submit_m 的 SUBMIT_REVIEW_MESSAGES 会把 `<diff>` 喂回模型要求自查，形成提交前的 mini 循环）；coding_challenge 在"提示词"环节域化（main.py、测试驱动表述）。

## 五、设计决策

**决策一：改名沉淀为注释而非 git 历史**。anthropic_filemap.yaml → default.yaml 的演进写在 `config/default.yaml:1`，同时 `docs/installation/changelog.md:82` 记录了 PR #927 "Make anthropic_filemap the new default config"——但 `config/README.md:1` 没跟上，仍在指向已删除的文件名。**这是 README 滞后勘误的实锤**：读代码者应以 default.yaml:1 的注释与 changelog 为准。同理 `default_backticks.yaml:1` 也声称同源——真实演化是 filemap 一分为二（function calling 版成为 default，围栏版独立成 backticks）。

**决策二：成对配置即消融实验**。default vs default_backticks（解析器轴）、mm_with vs mm_no（多模态轴）——把单一变量隔离做成两个可 diff 的文件，评测时 `--config` 各跑一遍即是受控实验。这比"一个配置+若干开关"的设计更笨，但可审计性最强。

**决策三：极简配置靠提示词补课**。bash_only 砍掉全部专用工具后，222 行里约 160 行是提示词工程——sed 教程、heredoc 示例、正反例对照。证明 ACI 可以整体搬进 system prompt，代价是每步 token 与模型指令跟随能力的高门槛。

**决策四：评审前置（review_on_submit_m）**。default 把"提交前自查"做进工具束而非 agent 逻辑——SUBMIT_REVIEW_MESSAGES 是可配置文案列表，说明这是可关掉的策略实验，而非框架硬编码。

**决策五：任务域改造走整配置而非插件**。coding_challenge 没有发明新扩展点，而是复用既有部件（windowed 工具族+演示轨迹+经典压缩）重新组合——框架的通用性由部件正交性保证。

## 六、新人提示

1. 别信 `config/README.md:1`：默认配置是 `default.yaml`；`anthropic_filemap.yaml` 只存在于历史与 benchmarks 目录的衍生名里（如 `config/benchmarks/anthropic_filemap_multilingual.yaml:2` 的对照注释）。
2. 起手跑 OpenAI/Anthropic 之外的开源或本地模型：优先 `default_backticks.yaml`（围栏解析宽容得多）；死磕 function calling 前 `LiteLLMModel` 构造期能力探测会先警告（`models.py:587-594`）。
3. 多模态评测注意：with_images 的 10M `max_observation_length`（`config/default_mm_with_images.yaml:43`）是给 base64 图留的，别照搬到纯文本场景——观察截断保护就没了。
4. `--config config/default.yaml --config config/default_backticks.yaml` 的合并顺序=后者覆盖前者（`common.py:297-298` 逐文件 merge）；想只改一个字段又留痕，写个两行的 override 文件比复制全文好。
5. `config/sweagent_0_7/07.yaml` 是 0.7 代（论文代）配置的保真存档，做历史对比或复现论文数字用它，别用 default。
6. 自定义配置的校验安全网：`Command.validate_arguments` 会点名签名不匹配（第 4 篇），`TemplateConfig.warnings` 会提示空 system/instance 模板（`agents.py:140-145`）——上线前先 `--print_config` 走一遍。

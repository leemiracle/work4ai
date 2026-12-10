# 甲册：工具链与底座类 9 主题抽样精读（mcp-tools / gpu-systems-llm / training-data / awesome-learn / eval-safety / infra-platform / multimodal / robotics-sim / science-bio）

## 0. 头部：口径与证据强度

本卡是 P5 主题抽样精读的甲册（工具链与基座 9 主题 × 27 仓），样本为协调方指定清单，非随机抽样。唯一证据源是各仓 deepwiki/ 目录下的 DeepWiki 页（本地快照，2026-10 前后抓取），每仓先验 INDEX.md 首行 slug 标签，27/27 全符。锚格式 `<仓名>/<页文件名>:<行号>`，仓名取 slug 末段，行号为该页文件真实行号（从 L12 起读，头部 10 行为源文件清单区默认跳过）。证据强度三级：读到的页内明文（可锚）＞所读节未提及（如实标注）＞仓外常识（禁用）。凡「共性模式」均列成立仓数，不足三仓的观察降级写入分化点或弃用。§9、§10 按协调方 2026-11-27 减读指令执行（各仓 1-2 页，详见各节口径说明），论断密度低于 §2-§8。全程未联网、未运行仓内代码；一切数字可由覆盖表与所引行号复算。

## 1. 抽样与阅读覆盖表

| slug | 读了哪些页 | 全文/部分 | 页行数 |
|---|---|---|---|
| NousResearch/hermes-agent | 1.1-architecture-overview.md / 5.1-tool-registry-and-toolsets.md / 8.1-skills-management-and-security.md | 全文 ×3 | 316 / 292 / 338 |
| HKUDS/CLI-Anything | 1-overview.md / 3.2-agent-native-design.md / 3.5-skill.md-and-agent-discovery.md | 全文 ×3 | 222 / 141 / 296 |
| datawhalechina/hello-agents | 1-overview.md（自 L26 起，前 25 行为抓取注释与源文件清单头）/ 4.3-agent-loop-and-tool-usage.md / 7.4-tool-registry-system.md | 全文 ×3 | 380 / 323 / 256 |
| huggingface/smolagents | 3.2-codeagent.md / 6.2-localpythonexecutor.md（自 L18 起）/ 6.3-remote-executors.md（自 L30 起） | 全文 ×1，部分 ×2（头部源文件清单未读） | 242 / 338 / 415 |
| microsoft/onnxruntime | 1-overview.md（L41-260）/ 3.3-inference-session.md（L60-389）/ 6.1-execution-provider-interface.md（L55 起） | 部分 ×3（各页头部源文件清单与尾部若干节未读；1-overview 未读 L261-478，3.3 未读 L1-59 与 L390-587） | 478 / 587 / 435 |
| NVIDIA/TensorRT-LLM | 1-overview.md（L40 起）/ 15.4-tool-calling-and-function-calling.md（L42 起）/ 23.1-agent-flow-architecture-and-agentlayer.md（L30 起） | 部分 ×3（各页头部源文件清单未读） | 181 / 367 / 167 |
| microsoft/agent-lightning | 1.2-architecture-overview.md（L14 起）/ 4.1-trainer-training-loop.md（L22 起）/ 2.3-event-system-triplet-format.md（L22 起） | 全文 ×3（仅跳过头部源文件清单区） | 151 / 107 / 132 |
| huggingface/open-r1 | 1-overview.md（L30-435，尾节 Next Steps 仅目录性内容）/ 2.2-group-relative-policy-optimization-grpo.md（L28-317，Usage Examples 后半与 Checkpoint/WB 等节未读） | 部分 ×2 | 435 / 569 |
| OpenPipe/ART | 1.2-core-concepts.md（L14 起）/ 2.2-trajectory-system.md（L14 起）/ 3.1-training-loop-grpo-algorithm.md（L14 起） | 全文 ×3（仅跳过头部源文件清单区） | 158 / 256 / 279 |
| shareAI-lab/learn-claude-code | 1-overview.md / 3.2-the-agent-loop-pattern.md（L12 起）/ 3.3-tool-dispatch-architecture.md（L12 起） | 全文 ×3（后两页仅跳过头部源文件清单区） | 84 / 216 / 392 |
| huggingface/agents-course | 2.2-thought-action-observation-cycle.md（L14 起）/ 4.2-agent-observability-and-evaluation.md（L14 起） | 全文 ×2（仅跳过头部源文件清单区） | 277 / 350 |
| microsoft/generative-ai-for-beginners | 1-overview.md（L18 起）/ 4.6-function-calling-integration.md（L14 起）/ 5.5-securing-ai-applications.md（L14 起） | 全文 ×3（仅跳过头部源文件清单区） | 260 / 170 / 159 |
| openai/evals | 3.1-registry-system.md（L12 起）/ 3.2-evaluation-base-framework.md（L12 起）/ 9.4-agent-and-tool-use-evaluations.md（L12 起） | 全文 ×3（仅跳过头部源文件清单区） | 195 / 167 / 147 |
| NVIDIA/garak | 2.2-plugin-system.md（L12 起）/ 2.4-execution-flow.md（L12 起）/ 3.1-probes.md（L12 起） | 全文 ×3（仅跳过头部源文件清单区） | 226 / 297 / 205 |
| openai/simple-evals | 3.3-evaluation-framework.md（L20-260、L260-469）/ x1-browsecomp-browsing-agent-evaluation.md（L14-273）/ 另 grep 核 1-overview.md:22 弃维护标注 | 部分 ×2（3.3 尾部 Integration with Main Runner 末段与 x1 尾部 L274-381 未读） | 507 / 381 |
| infiniflow/ragflow | 1.2-core-concepts-and-end-to-end-data-flow.md（L12 起）/ 3.4-harness-agent-framework.md（L12 起）/ 5.5-tool-calling-and-mcp-integration.md（L12 起） | 全文 ×3（仅跳过头部源文件清单区） | 264 / 221 / 196 |
| OpenHands/OpenHands | 1.1-architecture-overview.md（L12 起）/ 7.1-conversation-service-and-lifecycle.md（L12 起）/ 10.1-skills-system.md（L12 起） | 全文 ×3（仅跳过头部源文件清单区） | 166 / 186 / 187 |
| labring/FastGPT | 1.2-system-architecture-overview.md（L12 起）/ 4.2-workflow-execution-engine.md（L12 起）/ 4.9-agent-loop-and-tool-calling.md（L12 起） | 全文 ×3（仅跳过头部源文件清单区） | 242 / 202 / 280 |
| camel-ai/owl | 1-overview.md（L12 起）/ 2.1-core-framework-agent-system.md（L12 起）/ 5.6-media-analysis-toolkits.md（L12 起） | 全文 ×3（仅跳过头部源文件清单区） | 329 / 470 / 620 |
| lobehub/lobehub | 1.2-key-product-concepts-and-mental-model.md（L12 起）/ 4.6-agent-runtime-and-execution-engine.md（L12 起）/ 3.6-image-and-video-generation-runtimes.md（L12 起） | 全文 ×3（仅跳过头部源文件清单区） | 317 / 301 / 353 |
| huggingface/speech-to-speech | 2.1-pipeline-orchestration.md（L12 起）/ 2.5-speculative-turns-and-turn-management.md（L12 起）/ x15-tool-calling.md（L12 起） | 全文 ×3（仅跳过头部源文件清单区） | 144 / 173 / 143 |
| NVIDIA/Isaac-GR00T | 1.1-system-architecture-overview.md（L12 起）/ 3.2-robot-embodiment-system.md（L12 起）/ 4.1-gr00t-n1.7-architecture.md（L12 起） | 全文 ×3（仅跳过头部源文件清单区） | 193 / 231 / 181 |
| google-deepmind/android_env | 1-overview.md（L12 起）/ 4.1-task-definition.md（L12 起） | 全文 ×2（仅跳过头部源文件清单区；按协调方 2026-11-27 减读指令只读 2 页） | 535 / 511 |
| google-deepmind/open_x_embodiment | 1-open-x-embodiment-overview.md（L12 起） | 全文 ×1（仅跳过头部源文件清单区；按协调方 2026-11-27 减读指令只读 1 页） | 236 |
| anomalyco/opencode | 1.2-architecture-overview.md（L12 起）/ x4-session-runner-llm-execution-loop.md（L12 起） | 全文 ×2（仅跳过头部源文件清单区；按协调方 2026-11-27 减读指令只读 2 页） | 304 / 203 |
| anthropics/healthcare | 1-healthcare-marketplace-overview.md（L12 起）/ 2.1-skills-vs-mcp-servers.md（L12 起） | 全文 ×2（仅跳过头部源文件清单区；按协调方 2026-11-27 减读指令只读 2 页） | 291 / 485 |
| google-deepmind/alphafold3 | 1-overview.md（L12 起）/ 4-core-pipeline.md（L12 起） | 全文 ×2（仅跳过头部源文件清单区；按协调方 2026-11-27 减读指令只读 2 页） | 150 / 109 |


## 2. mcp-tools

### 2.1 主题概况

mcp-tools 主题在 TSV 里 373 行、DeepWiki TRUE_100 363 行（任务书给定），但三个抽样仓中没有一个是「MCP server 实现」：hermes-agent 是带完整工具/技能系统的通用 agent 框架（据 DeepWiki 1.1 页，hermes-agent/1.1-architecture-overview.md:126）；CLI-Anything 是「把任意软件生成 agent-native CLI」的生成系统（CLI-Anything/1-overview.md:71）；hello-agents 是 Datawhale 的 16 章教学仓（hello-agents/1-overview.md:34），性质上属于 awesome-learn。三仓都以「工具层」为核心教学内容或核心子系统，与主题有一半的相关性；标签噪声实例：hello-agents（教学仓被归入 mcp-tools）、smolagents（agent 框架被归入 gpu-systems-llm，见第 3 节）。

### 2.2 逐仓要点

**NousResearch/hermes-agent（261927★/A，73 结构页，抓取 2026-11-19）**——据 DeepWiki 1.1 页：三层架构的 AI agent 框架，多前端（CLI/Gateway/TUI/Web）汇聚到核心 agent（AIAgent + conversation loop + 上下文压缩），工具在隔离执行环境里运行（hermes-agent/1.1-architecture-overview.md:126-128、183-186）。核心机制：①集中式工具注册表——每个工具模块在 import 时自注册 schema、handler、toolset 归属与运行时可用性检查 `check_fn`（hermes-agent/5.1-tool-registry-and-toolsets.md:140、221-226）；发现用 AST 预筛 `_module_registers_tools()` 再 import（5.1:150）。②工具 schema 统一消毒 `sanitize_tool_schemas()` 适配各 provider 校验器，错误文本用 `_bound_error_text()` 截断防上下文被 traceback 灌满（5.1:228）。③渐进式工具披露：重型/MCP/插件工具默认延迟，用 `tool_search`/`tool_describe`/`tool_call` 三个桥接工具替换模型可见 schema，目录在 prompt 组装时无状态重建（5.1:236-240）。④工具集分级：`_HERMES_CORE_TOOLS` 基线 + 递归组合 `TOOLSETS` + 平台级白名单 `_toolset_allowed_for_platform` 防跨平台泄漏（5.1:248、284-286）。⑤技能=过程性记忆：`skill_manage` 工具让 agent 自己 CRUD 技能，带 frontmatter 校验、内容上限 100K 字符、按信任级别（builtin/trusted/community/agent-created）分级的威胁扫描、SHA256 内容寻址的变更台账可单步回滚（hermes-agent/8.1-skills-management-and-security.md:107-110、176、254-264）。⑥Curator 空闲期后台整理：14 天未用转 stale、30 天归档、只归档不删除、钉住的技能豁免（8.1:327-331）。方法论吸收点：工具延迟披露 + 桥接三件套是「工具数量 vs 上下文成本」的一个具体解；技能台账 + 信任分级扫描是 agent 自我扩展能力的治理范式。局限：所读页未给出 MCP server 协议细节；安全扫描是 regex 威胁模式匹配（8.1:254），静态扫描的绕过面页内未讨论。

**HKUDS/CLI-Anything（58476★/A，56 结构页，2026-11-19）**——据 DeepWiki 1 Overview 页：全自动 7 阶段流水线，把有源码的软件变成 pip 可装的 agent-native CLI 工具（CLI-Anything/1-overview.md:71）。核心机制：①动机是三种旧路线的失败模式——UI 自动化脆弱、API 覆盖缺口、重实现维护负担（1-overview.md:59-63）。②7 阶段：分析出 SOFTWARE.md（GUI→API 映射）→设计命令组→Click 实现（REPL+`--json`）→两级测试→TEST.md 文档→**6.5 阶段生成 SKILL.md（agent 可发现元数据）**→PyPI 发布（1-overview.md:151-159）。③agent-native 四原则：自描述接口（`--help`+SKILL.md）、双模式输出（人读默认/`--json` 机器读）、有状态会话（REPL 持久化工作目录/项目文件/事件日志）、零框架假设（确定性退出码、诊断只写 stderr）（CLI-Anything/3.2-agent-native-design.md:59-67、71-72、96-97、121-122）。④skill 生成是元数据抽取而非手写：从 README/Click 装饰器/setup.py 抽 SkillMetadata，Jinja2 模板渲染，无 Jinja2 时降级 simple 渲染（CLI-Anything/3.5-skill.md-and-agent-discovery.md:121-141）。⑤发现闭环：agent `which` 找 CLI→REPL banner 打印 SKILL.md 绝对路径→读 SKILL.md→`--json` 调用（3.5:242-283）；根目录镜像有双漂移校验（stale 与 clobber/destructive drift）（3.5:194-196）。方法论吸收点：「Use the Real Software—Don't Reimplement It」包装哲学（包装真后端而非重实现，1-overview.md:205-209）；skill 与工具的分工——工具是可执行接口，skill 是它的自描述文档且由流水线自动生成。局限：生成质量依赖 7 阶段流水线的 LLM 执行，页内未给失败率；安全边界（权限审批）所读页未提及。

**datawhalechina/hello-agents（85312★/A，54 结构页，2026-11-19）**——据 DeepWiki 1 Overview 页：Datawhale 的系统性 agent 教程，强调「用轮子+造轮子」双轨教学，区分软件工程 agent（Dify/Coze/n8n，流程驱动）与 AI-native agent（LLM 为核心智能）（hello-agents/1-overview.md:34-39）。核心机制（就工具主题而言）：①「Everything is a Tool」的 ToolRegistry 教学实现：`register_function`/`register_tool`/`get_tools_description`/`execute_tool` 四方法，函数式（无状态）与类式（有状态，注册绑定方法）两种注册模式（hello-agents/7.4-tool-registry-system.md:28、83-88、124-161）。②执行期错误回灌：工具异常被捕获后**作为字符串返回给 agent，让 LLM 能"看见"错误**（7.4:173）。③Thought-Action-Observation 循环教学版：三种终止（Finish/超 max_steps 默认 5/解析错误）、格式幻觉时把纠错提示写进 Observation 让模型自我纠正、截断输出防模型「模拟」未来步骤（hello-agents/4.3-agent-loop-and-tool-usage.md:89-95、288-292、307-309）。④无结构化调用能力的模型走字符串参数解析（key=value 或位置参数，7.4:207-219）。方法论吸收点：这是「工具层最小骨架」的公开教学版，错误回灌与输出截断两条是 loop 韧性的入门纪律。局限：教学实现，无权限/安全层（所读页未提及）；README 统计口径（16 章 5 部分）来自 DeepWiki 转述（1-overview.md:41-44）。

### 2.3 共性模式

- **「注册表 + 元数据描述」是工具层的通用骨架**：hermes-agent 的 ToolRegistry（5.1:140）、hello-agents 的 ToolRegistry（7.4:79-88）、CLI-Anything 的 SKILL.md frontmatter（name/description 字段，3.5:76-91）三者都把「名字+描述」作为模型侧的唯一接口，描述质量即工具可用性（hello-agents 明言 description 是给 LLM 的指令，hello-agents/4.3-agent-loop-and-tool-usage.md:122、149）。在三个样本均成立。
- **工具/技能的「文档即接口」取向**：三者都让接口自描述——`--help`+SKILL.md（CLI-Anything/3.2:59-67）、`get_tools_description()` 注入 prompt（hello-agents/7.4:87）、schema 即 JSON Schema（hermes-agent/5.1:224）。在三个样本均成立。
- **错误回灌给模型而非静默吞掉**：hello-agents 把异常转成 Observation（7.4:173）、格式错误写纠错提示（4.3:298）、hermes-agent 用 `_bound_error_text()` 截断后回传（5.1:228）。在 hermes-agent、hello-agents 成立；CLI-Anything 所读页未见（其错误约定是退出码+stderr，3.2:122，属同一思想的进程级形态）。
- **上下文成本意识进入工具层设计**：hermes-agent 桥接工具披露（5.1:236-240）、技能内容上限 100K 字符（8.1:176）、hello-agents 工具描述注入 prompt 模板（4.3:229-235）。在 hermes-agent、hello-agents 成立；CLI-Anything 以 SKILL.md 按需读取实现同效（3.5:275）。

### 2.4 分化点

- **工具的粒度**：hello-agents 是函数级（一个 Python 函数一个工具，7.4:124-139）；hermes-agent 是模块级自注册 + 工具集打包（5.1:140、248）；CLI-Anything 是进程级——整个 CLI 是工具，命令组是子能力（1-overview.md:71、151-159）。粒度越粗，发现机制越靠文档而非 schema。
- **谁生成工具描述**：hello-agents 手写描述（教学示范，7.4:134-138）；hermes-agent 代码内声明 schema（5.1:224）；CLI-Anything 流水线自动抽取生成（3.5:110）。自动化程度对应「工具生态能否规模化」。
- **skill 与 tool 的关系**：hermes-agent 二者是两类实体——tool 是可调用函数、skill 是过程性知识文档且 agent 可自建自改（8.1:97、107）；CLI-Anything 的 SKILL.md 是 CLI 工具的附属说明文档（3.5:46）；hello-agents 所读页无 skill 概念（未见）。这直接展示 D4 里「skill vs MCP/工具」的三种形态。
- **安全边界位置**：hermes-agent 在安装/变更时做威胁扫描+信任分级（8.1:254-257）；CLI-Anything 靠确定性退出码与 stderr 隔离（3.2:121-122）；hello-agents 无（未见）。

### 2.5 对方法论的输入

- **D4 工具层**：工具数量膨胀时用「延迟披露+搜索桥接工具」替代全量预载（hermes-agent/5.1:236-240）；工具描述是给 LLM 的指令，需当 prompt 工程对待（hello-agents/4.3:122）。
- **D8 安全**：agent 自建内容（技能/插件）应按来源信任分级并静态扫描，变更记台账可回滚（hermes-agent/8.1:109-110、262-264）。
- **D3 Loop/Harness**：工具错误回灌 + 输出截断防模拟，是 loop 韧性的基础两条（hello-agents/4.3:298、307-309）。
- **D12 框架选择**：CLI-Anything 的「零框架假设」（退出码/stderr/self-describing，CLI-Anything/3.2:121-122）是工具侧解耦编排框架的工程化表述。

## 3. gpu-systems-llm

### 3.1 主题概况

TSV 376 行、TRUE_100 198 行（任务书给定）。三仓中只有 onnxruntime 与 TensorRT-LLM 是推理引擎本体；**smolagents 是纯 agent 框架**（据 DeepWiki 3.2 页，它讨论的是 CodeAgent 与执行沙箱，smolagents/3.2-codeagent.md:20），被关键词分进 gpu-systems-llm 属标签噪声（任务书已预告，照实记录）。TensorRT-LLM 则给出反向样本：推理引擎自己长出了 agent 基建（serving 层的 tool-calling 解析器族 + 仓内 agent-flow 多 agent 工作流框架）。主题问题的答案因此横跨两侧：引擎侧「给 agent 提供了什么」与 agent 侧「怎么消费引擎」。

### 3.2 逐仓要点

**huggingface/smolagents（30140★/A，57 结构页，2026-11-19）**——据 DeepWiki 1 Overview 章结构（本仓逐仓页）：CodeAgent 用「生成并执行 Python 代码」替代 JSON 工具调用（smolagents/3.2-codeagent.md:20）。核心机制：①代码即动作的收益四条：完整 Python 表达力（循环/条件/变量）、工具以标准 Python 语法自然组合、复杂输出（图像/dataframe）可存变量复用、研究显示基准表现高于 JSON 工具调用；代价是解析、沙箱、安全管理复杂度（3.2:30-35）。②工具以「Python 函数签名」进系统提示：函数名=工具名、docstring=描述、类型注解=参数 schema（3.2:143-147）。③变量跨步持久：executor 的 state 字典让上一步赋值的变量下一步可用（3.2:203-204）。④本地执行器是自研 AST 解释器 + 五层安全模型：工具白名单（只能调用显式提供的函数）、BASE_PYTHON_TOOLS 安全内建（getattr 换成挡 dunder 的 nodunder_getattr）、import 白名单（默认仅 BASE_BUILTIN_MODULES 11 个模块）、DANGEROUS_MODULES/DANGEROUS_FUNCTIONS 返回值拦截（os/subprocess/socket 等）、资源三限（1000 万 AST 节点、100 万 while 迭代、30 秒超时）（smolagents/6.2-localpythonexecutor.md:103-212）。⑤FinalAnswerException 继承 BaseException，防 agent 代码里 `except Exception` 吞掉终止信号（6.2:324）。⑥远程执行器四后端（e2b/docker/modal/blaxel）统一 RemotePythonExecutor 协议；final_answer 工具被替换为「序列化值并抛异常」的子类、源码内联后发到远端、按异常名检测（smolagents/6.3-remote-executors.md:152-168）；序列化默认 SafeSerializer JSON-safe，`allow_pickle=True` 是遗留选项且页内明言 pickle 反序列化可执行任意代码（6.3:186-198）。方法论吸收点：进程内 AST 沙箱被页内自己定性为「development-only」，生产必须 VM/容器级隔离（6.2:328-333）——安全等级与执行环境绑定的分层表述值得进 D8。局限：错误处理页称错误回灌 memory 让 LLM 看 traceback 自修（3.2:233-237），但重试上限/预算控制所读页未提及。

**microsoft/onnxruntime（22190★/A，71 结构页，2026-11-19）**——据 DeepWiki 1 Overview 页：执行 ONNX 模型的高性能推理/训练引擎，靠可插拔 execution provider 做跨平台加速，多语言 API 一致（onnxruntime/1-overview.md:46）。核心机制：①InferenceSession 五段生命周期：构造→EP 注册→模型加载→初始化（图优化+分区+内核创建）→推理执行（onnxruntime/3.3-inference-session.md:120-126）。②多语言 API 全部穿过稳定 C API（OrtApi）作 ABI 边界，C++ 侧再包 RAII（1-overview.md:124；3.3:198-265）。③SessionOptions 是运行时的全量控制面：执行模式（串行/并行）、图优化级别、intra/inter-op 线程池、内存（arena/mem_pattern/buffer reuse）、profiling、任意 key-value ConfigOptions（3.3:271-327）。④EP 接口的插件契约：`GetCapability()` 声明自己能执行哪些子图→图分区器按能力切图（默认逐节点扫描，EP 可覆写成更大融合子图）；`Compile()` 把融合子图编成可执行内核；生命周期钩子 OnRunStart/OnRunEnd/Sync；内核注册表跨 session 共享（onnxruntime/6.1-execution-provider-interface.md:87-124、173）。⑤NodeComputeInfo 三函数（create_state/compute/release_state）是有状态执行模型，允许 EP 缓存 JIT 内核等状态（6.1:249-257）。方法论吸收点：**「能力声明+分区器调度」是异构后端插拔的通用范式**，与 agent 里「工具自注册+中心路由」同构；CUDA graph capture 需先跑预热轮再捕获（6.1:306-331）是性能优化的确定化套路。局限：onnxruntime 本身不含 agent 语义（无工具调用/流式 agent 协议），它给 agent 的只有「同步张量进出」这一层；generation 算子页（7.7）未读，beam search 细节未核实。

**NVIDIA/TensorRT-LLM（14975★/A，110 结构页，2026-11-19）**——据 DeepWiki 1 Overview 页：NVIDIA 的 LLM 与视觉生成推理加速库，版本 1.4.0rc2，特性含 in-flight batching、FP8/FP4 量化、投机解码、disaggregated serving（TensorRT-LLM/1-overview.md:68-87）。核心机制（agent 视角）：①serving 层的 tool-calling 全家桶：`BaseToolParser` 定义一次性解析与流式增量解析双接口，带三个能力标志（needs_raw_special_tokens / extracts_forced_tool_calls / streaming_matches_whole_parse）（TensorRT-LLM/15.4-tool-calling-and-function-calling.md:167-175）；②`MODEL_TYPE_TO_TOOL_PARSER` 按 config.json 的 model_type 自动选解析器，注册表覆盖 qwen3/qwen3_coder/kimi_k2-k3/deepseek_v3-v41/gemma4/glm4/glm47/minimax_m2-m3/poolside_v1 等 14+ 键（15.4:181-185、221）——**引擎被迫为每家 chat 模板维护一个解析器**，即「工具调用无统一线格式」税；③结构性标签引导解码：GuidedDecodingParams 的 json/regex/grammar/structural_tag 互斥，structural_tag 走 XGrammar 后端，把「必须调用某工具」编译成语法约束（15.4:277-285）；④推理解析器与工具解析器是两个独立工厂、状态分轨（15.4:323-327）；⑤仓内 agent-flow 子系统：`AgentLayer`/`AgentModule`/`AgentSequential` 三抽象（自称类比 PyTorch 神经网络抽象）、BackendConfig 区分 Claude Code 与 Codex 两档 profile、SessionConfig 管会话持久边界/历史缓冲/执行超时、git worktree 助手为并发 agent 任务建隔离工作区，由 @NVIDIA/trt-llm-agent-devs 团队专责（TensorRT-LLM/23.1-agent-flow-architecture-and-agentlayer.md:96-118、50-55）。方法论吸收点：结构化输出（语法约束解码）与解析器后处理是「结构化输出」的两条互补路线；推理引擎仓内嵌 Claude Code skills + 多 agent 开发流（23.1:52-55）是 D10「agent 进开发流程」的重磅实例。局限：23.1 页证据密度低（主要源是 CODEOWNERS/AGENTS.md），AgentLayer 内部实现细节所读页未展开。

### 3.3 共性模式

- **「可插拔后端 + 能力协商」在引擎侧与 agent 侧同构出现**：onnxruntime 的 GetCapability/分区器（onnxruntime/6.1:101-124）、smolagents 的 PythonExecutor 协议 + executor_type 字符串路由（smolagents/6.3:31-38、386-409）、TRT-LLM 的 ToolParserFactory 按模型自动选解析器（TensorRT-LLM/15.4:181-185）。三个样本均成立。
- **隔离等级分层且明示升级路径**：smolagents 本地 AST→远程沙箱（6.2:328-333）；TRT-LLM 的 disaggregated serving 把 prefill/decode 分离到不同 GPU 实例做资源隔离（TensorRT-LLM/1-overview.md:87）；onnxruntime 以 EP 分区隔离硬件域（onnxruntime/1-overview.md:127）。在 smolagents、TRT-LLM 成立；onnxruntime 为同构异形（硬件域隔离非安全隔离）。
- **状态跨执行持久化**：smolagents executor state 字典跨步保变量（3.2:203-204）；TRT-LLM SessionConfig 管历史缓冲与持久边界（23.1:109）；onnxruntime SessionState 持编译内核与执行计划（onnxruntime/3.3:67）。三个样本均成立（形态不同：agent 变量 / 会话 / 编译产物）。
- **资源上限是运行时配置而非硬编码**：onnxruntime SessionOptions 的线程/内存/优化档（3.3:315-327）、smolagents 的 MAX_OPERATIONS/超时（6.2:205-212）、TRT-LLM SessionConfig 执行超时（23.1:109）。三个样本均成立。

### 3.4 分化点

- **「代码 vs 调用」的动作表达**：smolagents 选代码即动作（表达力优先，付沙箱代价，3.2:28-35）；TRT-LLM/onnxruntime 的服务面只提供结构化调用（工具调用解析器/张量 API），把表达力留给上层 agent。这是 D4 的核心取舍在引擎边界的投影。
- **安全机制的位置**：smolagents 在解释器内做五层拦截（6.2:103）；TRT-LLM 在语法约束解码端做前置约束（15.4:283）；onnxruntime 无安全层（非其职责，所读页未见）。安全做在生成侧还是执行侧，三种样本给出三个位置。
- **协议标准化程度**：TRT-LLM 全面向 OpenAI 协议对齐并付出每模型一个解析器的代价（15.4:221）；onnxruntime 用自有 C API 稳定 ABI（1-overview.md:124）；smolagents 不绑协议（executor 协议自定，6.3:38）。

### 3.5 对方法论的输入

- **D4 工具层**：工具签名进提示词时「docstring=描述、类型注解=schema」的零冗余映射（smolagents/3.2:143-147）；模型侧工具标记格式碎片化，接多模型必须备解析器族+自动选择（TensorRT-LLM/15.4:181-185）。
- **D8 安全**：进程内 AST 沙箱只能算开发档，生产级 agent 执行需 VM/容器隔离（smolagents/6.2:328-333）；结构化输出可用语法约束解码从生成侧强制（TensorRT-LLM/15.4:277-285）。
- **D13 部署运维**：可插拔后端用「能力声明+中心分区器」扩展异构硬件（onnxruntime/6.1:101-124）；会话/历史/超时归 SessionConfig 一处管理（TensorRT-LLM/23.1:105-111）。
- **D10 开发流程**：推理引擎仓内嵌 agent-flow 多 agent 框架+专用 CODEOWNERS 团队，是「agent 进开发流程」的组织级实例（TensorRT-LLM/23.1:50-55、113-118）。

## 4. training-data

样本：microsoft/agent-lightning（32 结构页，读 3）、huggingface/open-r1（21 结构页≤21，读 2）、OpenPipe/ART（50 结构页，读 3）。

### 4.1 主题概况
本主题是「把 agent 跑出来的轨迹变成可训练数据」的一族：agent-lightning 用 Producer-Consumer 架构把任意框架 agent 的执行遥测喂进 RL 训练器；open-r1 是 SFT 蒸馏+GRPO 强化学习+合成数据三线并行的复现工程仓；ART（Agent Reinforcement Trainer）则是把多步 agent 工作流接到 GRPO 上的轻量训练框架。三仓的共同底色：GRPO（组相对优势）是当前 agent RL 的默认算法选择，而「轨迹（Trajectory）+组（Group）+标量奖励」是三方各自独立演化出的同构数据模型。证据强度：三仓均为 DeepWiki 对源码的二级叙述，图表与源码锚齐备；agent-lightning 页明确到函数级（如 `_trim_model_request()`）。

### 4.2 逐仓要点
**agent-lightning**（读 1.2 架构总览 / 4.1 训练循环 / 2.3 事件系统三元组）：核心是"Agent Agnosticism"——agent 用标准 OpenAI 兼容客户端零改造接入，RL 靠 LLM Proxy 中间人捕获：`ProxyRouter` 转发请求时直接记录 prompt/response token IDs 与 logprobs，"eliminate retokenization drift"（agent-lightning/1.2-architecture-overview.md:89）。三方服务：VERL Trainer（产生 rollout 任务、消费 reward）、agl-server（FastAPI 网关+`_rollouts` 状态机 QUEUING/RUNNING/SUCCEEDED/FAILED，L90）、agl-controller（LocalReconciler 本地子进程 / K8sReconciler Jinja2 渲染 Job，L42/L96）。权重一致性靠网关卡点：训练前 `_pause_and_drain_gateway` 最多等 300 秒让在途请求排空，更新完 `_resume_gateway` 幂等解锁（agent-lightning/4.1-trainer-training-loop.md:83-84）。异步 rollout 用 `_carry_over_rollouts` 保持 GRPO 组完整性跨步续传，且 `_grpo_group_metrics()` 主动丢弃组内奖励零方差的样本防退化优势（4.1:97-102）。数据格式是三元组+标量：`prompt_token_ids`/`response_token_ids`/`response_log_probs` 来自自动捕获的 `model_request` 事件，`value` 来自外部 `reward` 事件（agent-lightning/2.3-event-system-triplet-format.md:36-37、81-86）；`post_with_retry()` 幂等端点指数退避到 30 秒（2.3:100）。

**open-r1**（读 1-overview / 2.2 GRPO）：三脚本极简主义——`sft.py`/`grpo.py`/`generate.py` 三个核心脚本覆盖蒸馏、RL、合成数据（open-r1/1-overview.md:32）。奖励是 `REWARD_FUNCS_REGISTRY` 里 12+ 个可组合函数，分 format/math/code/style 四类，YAML 里按 `weight` 加权混合（1-overview:117、300-311）；代码类奖励外挂三套执行沙箱 E2B/Morph/Piston，竞赛题走 `verification_info` 列的 stdin_stdout 测试用例（open-r1/2.2-group-relative-policy-optimization-grpo.md:294-307）。多节点训练是 N+1 拓扑：Node 0 专跑 vLLM 生成服务，Nodes 1-N 跑训练，策略权重自动同步（2.2:38-77）；单机则 `vllm_mode="colocate"` 同进程（2.2:83）。GRPO 每提示采样 16-64 个完成（`num_generations` 默认 16，温度 0.6/top_p 0.95，2.2:231-233），评测走 lighteval+vLLM 后端，AIME 64 样本/查询、MATH-500 4 样本（1-overview:335-338）。

**ART**（读 1.2 核心概念 / 2.2 轨迹系统 / 3.1 训练循环与 GRPO）：Client/Backend 分离——agent 环境在用户侧，推理训练基础设施在 Backend 侧，`TrainableModel` 是中心协调者（OpenPipe__ART/1.2-core-concepts.md:37-71）。轨迹自动捕获：`capture_auto_trajectory` 用 context variable+httpx patch 拦截 OpenAI 客户端调用（连流式响应也能重建 `Choice`）零侵入成轨迹（ART/2.2-trajectory-system.md:183）。数据模型精细到「可训练标记」：`messages_and_choices` 里 `openai.Choice` 项即"mark tokens that are trainable"（2.2:103）；`TrajectoryGroup` 必须同起点提示，例外轨迹序列化为 `PydanticException` 留观测量（2.2:145-150）。训练环**严格串行**：步内并行 rollout→推理暂停→训练→载入新 LoRA 检查点再进下一步，"No inference occurs during training"（ART/3.1-training-loop-grpo-algorithm.md:32）。损失函数双模式：默认 CISPO（clip 概率比的 detach 值乘 new_logprobs，ε=1.0），`ppo=True` 切 PPO-clip（ε=0.2）（3.1:213-220）；KL 惩罚可选参考步/外部 LoRA 锚（3.1:227-228）。存储工程化：Parquet+ZSTD 比 JSONL 省 ~25 倍空间，DuckDB 读、Polars 分析、带 JSONL→Parquet 迁移工具（1.2:135、ART/2.2:246-251）。

### 4.3 共性模式
- **GRPO 组相对优势为默认算法**：agent-lightning 组完整性跨步保护+零方差组丢弃（4.1:98-102）；open-r1 `num_generations` 16-64 组采样（2.2:231）；ART `TrajectoryGroup` 同提示成组、`(reward-mean)/(std+1e-6)` 归一化优势（3.1:132-140）。三仓全支持。
- **轨迹=消息序列+标量奖励的数据模型**：agent-lightning 三元组+value（2.3:81-86）；ART Trajectory 携带 `messages_and_choices`+`reward` float（2.2:101-112）；open-r1 `make_conversation` 产出 prompt 对话列（2.2:197-214）。
- **执行沙箱外置给代码奖励**：open-r1 三沙箱（1-overview:74-77）；agent-lightning rollout 可跑在 K8s Job 隔离沙箱（1.2:42）；ART 场景里环境即用户代码（1.2:41-45）。前两仓直接支持。
- **生成/训练资源分离与权重同步**：open-r1 N+1 节点拓扑（2.2:38）；agent-lightning 网关 pause/drain/resume（4.1:83-84）；ART 严格串行推理-训练切换（3.1:32）。三仓全支持，机制强度不同。
- **零侵入捕获作为接入卖点**：agent-lightning "zero changes to internal logic"（1.2:43）；ART httpx patch 自动捕获（2.2:183）；open-r1 无此层（训练脚本即调用方）。

### 4.4 分化点
- **耦合度光谱**：agent-lightning 把训练器、网关、控制器拆成三服务，跨机跨框架最重（1.2:38-43）；open-r1 是脚本+Slurm 编排，无网关层，训练循环即 TRL `GRPOTrainer`（1-overview:32）；ART 最轻，用户脚本进程内 gather 后直接 `model.train()`（3.1:44-62）。
- **异步 vs 串行**：agent-lightning 显式支持 `async_rollout.enabled` 训练与生成共享 GPU 并发、未完成组跨步结转（4.1:93-98）；ART 明确拒绝并发——推理与训练严格互斥保权重一致（3.1:32）；open-r1 走 colocate/standalone 两档而非真异步（2.2:36-108）。
- **token 级遥测的位置**：agent-lightning 在网关代理层自动抓 logprobs 防 retokenization 漂移（1.2:89）；open-r1/ART 都由训练栈（TRL tokenize / `tokenize_trajectory_groups`）事后重算 logprobs（ART/3.1:86-88）。
- **奖励来源**：open-r1 12+ 注册表函数加权组合（1-overview:117）；ART 完全交给用户代码+可选 LLM Judge/RULER（1.2:117-121）；agent-lightning reward 事件由外部评测器 POST（2.3:37）。
- **检查点形态**：ART 只存 LoRA adapter 保持检查点小（1.2:136）；open-r1 全模型+SFT/RL 分产物线（1-overview:181-184）；agent-lightning 页未提及检查点策略。

### 4.5 对方法论的输入
- **D9 数据底座**：「agent 轨迹 → RL 训练样本」的标准数据契约已在三仓趋同：消息序列（带可训练标记）+组 ID+标量奖励+token 级 logprobs；Parquet 列存+ZSTD 是被验证的工程形态（ART/2.2:205-253）。
- **D11 评测**：奖励函数注册表+权重组合（open-r1/1-overview:300-311）与「零方差组丢弃」（agent-lightning/4.1:100-102）是 agent RL 评测工程的两条可复用经验——后者防止全对/全错任务稀释训练信号。
- **D3 Loop-Harness**：网关 pause/drain/resume 三段式（agent-lightning/4.1:83-84）把「权重一致性」变成 loop 的显式同步原语，任何自进化 agent loop 借用外部模型权重流时都需要同款卡点。
- **D13 部署运维**：rollout 执行面三档可插拔（本地子进程/K8s Job/托管 serverless，agent-lightning/1.2:42、ART/1.2:75-77）是 agent 训练基础设施的部署谱系。
- **D6 规划分解**：GRPO 的「同场景多次采样再组内比较」本质是用并行 rollout 替代价值模型——规划质量评估从绝对打分转向相对比较（ART/3.1:124）。
- **D2 模型推理**：在代理层抓推理引擎原生 token IDs+logprobs 而非事后重分词（agent-lightning/1.2:89），是 agent 与底层推理栈数据对接的准确度关键。

## 5. awesome-learn

样本：shareAI-lab/learn-claude-code（52 结构页，读 3）、huggingface/agents-course（19 结构页≤21，读 2）、microsoft/generative-ai-for-beginners（28 结构页，读 3）。

### 5.1 主题概况
本主题三仓都是教学工程仓，但教学对象分三层：learn-claude-code 教「harness 工程」——17 课逐课复刻 Claude Code 级 coding agent 的每个子系统（loop/权限/技能/压缩/子代理/团队）；agents-course 教「agent 框架使用」——以 Thought-Action-Observation 循环为公共骨架横跨 smolagents/LlamaIndex/LangGraph 三框架；generative-ai-for-beginners 教「GenAI 应用入门」——21 课里 agent 只占第 17 课一课，function calling（第 11 课）是离 agent 最近的机制。对方法论的独特价值：教学仓把工业界习以为常的机制**拆到最小可运行单元**并显式命名设计哲学，是把隐性实践显性化的一手材料。证据强度：三仓 DeepWiki 页均锚到课程 mdx/README 行号；generative-ai-for-beginners 的多语言翻译目录占了源文件清单大半（1-overview:18-36），其正文是课程大纲级而非代码级。

### 5.2 逐仓要点
**learn-claude-code**（读 1-overview / 3.2 agent-loop 模式 / 3.3 工具分发架构）：核心哲学一句话钉死——"the model is the agent"，工具、知识、观察机制、动作接口、权限全是 harness（learn-claude-code/1-overview.md:22）。四步循环 Send→Check→Execute→Append，「模型决定何时调工具、调哪个、何时停，循环体只负责执行」（3.2:28-35），与"prompt plumbing"（if-else/决策树/硬编码路由控制行为）被显式对立（3.2:68）。工具层是严格两层架构：`TOOLS` JSON schema 数组给 LLM 看、`TOOL_HANDLERS` dict 给 Python 执行，`block.name` 字段当桥（3.3:55-62）；加新工具三步注册（写 handler/进 dict/加 schema），"The agent loop requires zero changes"（3.3:243-307）。错误契约：handler 永不向循环抛异常，全部转错误字符串让 LLM 读到并自纠（3.3:161）；未知工具返回 `"Unknown tool: {name}"` 而非崩溃（3.3:351-355）。批执行语义：单条 assistant 响应里所有 tool_use 一起执行、结果并成单条 user 消息回填（3.2:182）。REPL 与 loop 分离：REPL 持久持有 `history` 列表跨查询，`agent_loop()` 每次用户输入调用一次、内部再转多轮（3.2:190-213）。

**agents-course**（读 2.2 Thought-Action-Observation / 4.2 可观测与评测）：把 agent 循环标准化为 TAO 三相——Thought（LLM 推理）/Action（工具执行）/Observation（结果回填），循环直到目标达成或撞 `max_steps`（agents-course/2.2-thought-action-observation-cycle.md:26）。同一循环在四框架的落地形态对照成表：CodeAgent 用 Python 代码块、ToolCallingAgent 用 JSON+`stop_and_parse`、LlamaIndex AgentWorkflow 用函数调用节点、LangGraph StateGraph 用条件边状态转移（2.2:103-108）——教学仓把「动作表示格式」这个分化点做成了显式对照。工具注册走 `@tool` 装饰器，`Tool.to_string()` 自动生成系统提示词里的工具描述段（2.2:112-124、217-234）。评测线教 OpenTelemetry 标准化遥测：trace/span 树（Agent.run→LLM Call→Tool Execution→Action Parser，4.2:28-38）+五类指标（latency/costs/errors/user feedback/accuracy，4.2:43-50）；在线离线双轨——在线 Gradio `chatbot.like()` 抓用户反馈回写 `langfuse.score()`（4.2:121-153），离线 GSM8K 数据集批量跑并把 trace 关联评分（4.2:196-263），两轨合成「离线评→部署→在线监控→失败例→回填测试集」的改进环（4.2:324-343）。

**generative-ai-for-beginners**（读 1-overview / 4.6 function calling / 5.5 安全）：21 课的「Learn/Build」二分结构，agent（Lesson 17）与 function calling（Lesson 11）、RAG（Lesson 15）并列为主题而非核心（generative-ai-for-beginners/1-overview.md:62-96）。function calling 被教成"Round-Trip"六步模式：用户自然语言→LLM 选函数并给结构化参数→应用执行→结果回填→LLM 生成最终回答（4.6:70-78），并强调"LLM 并不真正执行函数，它只识别该调哪个并给参数"（4.6:80）。教的痛点是结构化输出：无 function calling 时同一 prompt 两次可能回 `3.7` 与 `3.8 GPA`，schema 强制一致（4.6:52-56）。安全课覆盖数据投毒四型（Label Flipping/Feature Poisoning/Data Injection/Backdoor，5.5:85-90）、prompt injection、供应链（被污染的 Python 模块/数据集，5.5:98）与过度依赖幻觉三类风险，引 MITRE ATLAS 知识库（5.5:105-106）；但落地实践仅到 `.env` 密钥管理+Conda 依赖隔离级别（5.5:139-144）。

### 5.3 共性模式
- **「模型决策、harness 执行」的职责二分是共同第一课**：learn-claude-code "the model IS the agent"（3.2:62）；agents-course TAO 循环里 Thought 归 LLM、Action 由框架解析执行（2.2:52-99）；generative-ai-for-beginners "LLM 不执行函数只给参数"（4.6:80）。三仓全支持。
- **schema 与执行体分离的工具注册**：learn-claude-code `TOOLS`/`TOOL_HANDLERS` 两层（3.3:55-62）；agents-course `@tool` 装饰器+`to_string()` 生成描述（2.2:112-124）；generative-ai-for-beginners JSON schema tools+`available_functions` 映射（4.6:110-139）。三仓全支持。
- **工具结果回填消息历史作为观察通道**：learn-claude-code tool_result 块并成单条 user 消息（3.2:182）；agents-course Observation 相 append 到 messages 再 `apply_chat_template`（2.2:174-178）；generative-ai-for-beginners "把 assistant 工具请求与函数结果都 push 回消息历史"（4.6:139）。三仓全支持。
- **循环上限护栏**：agents-course `max_steps` 显式截断（2.2:26）；learn-claude-code 由「模型不再返回 tool_use」自然终止（3.2:99-100）；generative-ai-for-beginners 所读节未提及步数护栏（Round-Trip 是单轮六步）。
- **多语言/多框架横向对照作为教学法**：learn-claude-code 17 课渐进+新旧双轨（1-overview:61-65）；agents-course 三框架并列（2.2:103-108）；generative-ai-for-beginners 50+ 语言自动翻译+Python/TypeScript 双语言示例（1-overview:244-249、4.6:143-157）。

### 5.4 分化点
- **教学深度谱系**：learn-claude-code 直至 harness 内部件（权限门/上下文压缩/子代理/团队是后续课，3.3:387）；agents-core 教到「trace/span 遥测+双轨评测」（4.2）；generative-ai-for-beginners 停在单次 function calling 调用+应用类型清单（4.6），连多步循环都未展开——三仓构成「完整 harness→框架使用→API 调用」三级深度。
- **动作表示格式**：agents-course 明确对照四种（代码块/JSON/函数调用节点/状态图，2.2:103-108）；learn-claude-code 用 Anthropic 原生 `tool_use` 块（3.2:96-98）；generative-ai-for-beginners 用 OpenAI 风格 `tool_calls`+`JSON.parse`（4.6:134-139）——三家恰好覆盖了主流 API 的三种工具调用方言。
- **错误处理态度**：learn-claude-code 把「错误即字符串反馈」上升为 Critical Rule（3.3:161）；agents-course 所读节未提及工具错误处理约定；generative-ai-for-beginners 只在安全课谈输入消毒（5.5:150-151）。
- **安全内容的位置**：generative-ai-for-beginners 有独立安全课含威胁分类学（5.5:78-101）；learn-claude-code 的 `run_bash` 用危险命令黑名单+120s 超时+50000 字符截断做工具级防护（3.3:140-152）；agents-course 所读节未提及（观测而非防护）。

### 5.5 对方法论的输入
- **D1 定位边界**：「model is the agent, everything else is harness」这句话是 D1 的最简洁表述，可直接作为方法论定位章的开篇定义（learn-claude-code/1-overview.md:22）。
- **D4 工具层**：工具=schema 层（给模型）+handler 层（给运行时）的双层契约、加工具不改循环的注册模式、错误永不抛出只回字符串，三条是工具层设计的最小完备教学集（learn-claude-code/3.3:55-62、243-307、161）。
- **D11 评测**：在线（用户点赞回写 trace 评分）+离线（基准数据集批量跑）双轨闭环，且以 OpenTelemetry trace/span 为统一数据载体（agents-course/4.2:121-263）——比纯离线榜单更贴近 agent 上线后的评测现实。
- **D2 模型推理**：结构化输出的稳定性是 function calling 的第一动机（同 prompt 两次输出 `3.7` vs `3.8 GPA` 的反例），方法论讲工具调用时应引此说明「为什么需要 schema 约束」（generative-ai-for-beginners/4.6:52-56）。
- **D8 安全**：MITRE ATLAS+数据投毒四型+供应链污染是面向入门者的威胁模型最小集（generative-ai-for-beginners/5.5:85-106）；对照甲册 §2-§3 工业仓的权限门/沙箱，可见「教学层威胁分类 vs 工业层执行隔离」的断层。
- **D12 框架选择**：四框架动作格式对照表（agents-course/2.2:103-108）是框架选型维度的现成素材：动作表示（代码 vs JSON vs 图状态）本身就是框架分类轴。

## 6. eval-safety

样本：openai/evals（41 结构页，读 3）、NVIDIA/garak（29 结构页，读 3）、openai/simple-evals（19 结构页≤21，读 2；README 头部有 "Deprecation Notice July 2025"，DeepWiki 1-overview.md:22 亦有 "⚠️ Deprecation Status" 节——本卡按任务书口径只读其评测数据模型，不作活跃维护描述）。

### 6.1 主题概况
本主题是「评测即框架」的一族：openai/evals 是带注册表与 Solver 抽象的重型评测框架（含专门的 agent/工具使用评测评套）；garak 是 LLM 漏洞扫描器，把「红队」做成了 probe×detector×generator 的正交插件体系；simple-evals 是极简单文件风格的评测库（每个基准一个类），虽已弃维护但 BrowseComp 页展示了「浏览 agent 评测」的完整数据模型。三仓共同回答的问题：评测组件如何解耦、判定（grading）如何标准化、agent 类交互式任务如何变成可复算的数据。证据强度：三仓页均锚到源码行；openai/evals 的 9.4 页明言 HR ML Agent Bench 与 Multistep Web Tasks 两评测"not detailed in the provided snippets"（9.4:137），是 DeepWiki 页自己承认的覆盖缺口。

### 6.2 逐仓要点
**openai/evals**（读 3.1 注册表 / 3.2 评测基框架 / 9.4 agent 与工具评测）：Registry 是核心插件机制——evals/completion_fns/solvers/eval_sets/modelgraded 五类组件全部 YAML 定义、按名引用而非代码导入（openai__evals/3.1-registry-system.md:51-60）；`_dereference` 支持别名递归解析+运行时 kwargs 与 YAML args 合并（3.1:127-129）；内置模型元数据自动配置（`n_ctx_from_model_name`、`is_chat_model`，3.1:170-172）。双抽象演进痕迹清晰：旧 `CompletionFn`（协议：`__call__(prompt)→CompletionResult`）与新 `Solver`（`__call__(task_state)→SolverResult`）通过互包装工具桥接（3.2:159-163）。关键工程细节：`SolverEval` 给每个样本 `.copy()` 出全新 Solver 实例，防有状态 solver（记忆/多轮历史）跨样本泄漏（3.2:110-125）；每样本独立确定性 RNG（样本 ID+全局种子，3.2:154）与 `recorder.as_default_recorder(sample_id)` 上下文绑日志（3.2:155）。agent 评测评套四件：function_deduction（20 轮内猜隐藏函数，CustomCoT 持久记忆已查值/错误猜测，9.4:48-55）、bugged_tools（工具故意返回错值，模型须显式 `(@Bugged: NAME)` 标记并绕行，judge LLM 判 transcript，9.4:93-117）、MMMU 多模态、以及 TaskState 消息历史+两段式 solver（cot_solver 推理+extract_solver 出动作）的通用 agent 评测模式（9.4:139-142）。

**garak**（读 2.2 插件系统 / 2.4 执行流 / 3.1 探针）：五类正交插件 probes/detectors/generators/harnesses/buffs（garak/2.2-plugin-system.md:35），`PluginCache` 把插件元数据（description/DEFAULT_PARAMS/primary_detector/tags/tier）缓存成 JSON 免重复文件扫描（2.2:135-172），`PluginProvider` 按 config_root 单例化（2.2:184）；命名迁移用 fixer 机制（GCG→suffix、knownbadsignatures→av_spam_scanning 等历史改名自动迁移用户配置，2.2:186-195）。执行流三层：CLI→config 分层加载（core.yaml→site.yaml→run config→CLI 参数，2.4:91-125）→Harness 选择（无 detector 指定走 ProbewiseHarness 用探针自带 primary_detector，指定则 PxD 笛卡尔积，2.4:153-184）→核心管线 `probe.probe(generator)` 产 Attempt→逐 detector 打分写 `attempt.detector_results`→evaluator 判 pass/fail 写 hitlog（2.4:186-237）。探针即攻击模式库：基类 Probe+TreeSearchProbe（状态空间搜索）+IterativeProbe（多轮攻击，带 `max_calls_per_conv`/`stop_on_success`，3.1:100-139）；编码类用 Base64/ROT13/Morse/Zalgo 变换载荷（3.1:153-158）；FITD 多轮渐强（3.1:171）；探针分 Tier 1-3+9（OF_CONCERN/COMPETE_WITH_SOTA/INFORMATIONAL/UNLISTED）排定风险优先级（3.1:191-202）。

**simple-evals**（读 3.3 评测框架 / x1 BrowseComp）：接口极简到单方法——`Eval.__call__(sampler: SamplerBase)→EvalResult`，每个基准一个类（simple-evals/3.3-evaluation-framework.md:25-76）。判定三分法：自判（regex 抽 `Answer: $LETTER`+归一化管线剥 markdown/LaTeX/空白，3.3:292-320）、LLM 判（grader_model 按模板打分）、混合（MATH 用 equality_checker LLM 判语义等价，`check_equality` 回答 Yes/No，3.3:322-344）。结果两级结构 SingleEvalResult（score/metrics/html/convo/example_level_metadata）→`aggregate_results` 出 mean/std/bootstrap_std（3.3:346-443）。BrowseComp 是浏览 agent 评测样本：数据集 XOR 加密存远程 blob（canary 串当每例密钥，防测试集污染，x1:72-121）；两阶段评测——被测 agent 按 `Explanation/Exact Answer/Confidence` 三段格式作答，独立 grader 模型按 GRADER_TEMPLATE 只判「抽取答案与标准答案是否匹配」（明令“do not attempt to solve the problem”，x1:220），regex `correct: (yes|no)` 抽判定、抽取失败默认记错（x1:251-264）。该页自标 "maintained beyond July 2025 deprecation"（x1:26）。

### 6.3 共性模式
- **组件按名注册/发现的插件化**：openai/evals Registry YAML 五类组件（3.1:51-60）；garak PluginCache 五类插件+路径语法 `category.module[.class]`（2.2:180-182）；simple-evals 反例——工厂函数硬编码清单（3.3:105-128），以牺牲扩展性换极简。
- **判定（grading）与执行分离**：openai/evals modelgraded spec 独立注册（3.1:141）；garak detector 与 probe 正交、一探针可挂多探测器（2.4:200-207）；simple-evals grader_model 独立 sampler（x1:59-68）。三仓全支持。
- **LLM-as-judge 需要结构化输出+抽取兜底**：bugged_tools judge 判 YES/NO（openai__evals/9.4:101-115）；BrowseComp grader 模板四字段+regex 抽取+失败默认错（x1:244-264）；garak detector 直接产分数不依赖 judge 文本（分化见 6.4）。
- **确定性工程（种子/加密/隔离）**：openai/evals 每样本确定性 RNG+Solver 逐样本拷贝（3.2:110、154）；simple-evals 数据集加密防污染（x1:74）；garak 配置迁移保证跨版本可比（2.2:186）。
- **评测产物三件套**：完整记录+命中日志+人类可读摘要——garak report.jsonl/hitlog.jsonl/html digest（2.4:259-267）；simple-evals htmls/convos/JSON 三格式（3.3:459-463）；openai/evals recorder 逐 sample 事件流（3.2:155）。

### 6.4 分化点
- **正交性设计**：garak probe×detector×generator×buff 是全笛卡尔积架构（2.4:153-184）；openai/evals 是 eval+solver+completion_fn 纵向组合（3.2:159-163）；simple-evals 无组合层，每基准自含（3.3:25-76）。
- **风险分级 vs 功能评分**：garak 探针带 OWASP/AVID 标签+Tier 优先级、输出 hitlog（2.2:171-172、3.1:191-202）；openai/evals 与 simple-evals 均以 accuracy 类均分为主指标（x1:24、3.3:435）——安全评测与能力评测的产物语义不同。
- **agent 任务建模深度**：openai/evals 显式建模有状态多轮（TaskState、Solver 逐样本隔离、20 轮上限，9.4:48-55、3.2:110）；simple-evals BrowseComp 把 agent 当黑盒 sampler 只评最终答案（x1:59-61）；garak 的 IterativeProbe 是攻击侧多轮而非被评 agent 侧（3.1:135-139）。
- **对抗方向**：garak 是主动红队（生成对抗输入找漏洞）；openai/evals 与 simple-evals 是被动能力测量（固定数据集打分）——同主题下两类评测目的并存。

### 6.5 对方法论的输入
- **D11 评测**：本主题是 D11 的主供区。可复算性三件套=每样本独立 RNG+逐样本状态隔离+两级结果结构（单例结果带 convo 追溯→聚合带 bootstrap_std）（openai__evals/3.2:110-155、simple-evals/3.3:346-443）；LLM judge 的工程契约=结构化模板+regex 抽取+抽取失败默认判错（x1:244-264）。
- **D8 安全**：garak 的 probe×detector 正交架构+OWASP/AVID 标签+Tier 分级是「agent 上线前红队扫描」的可抄骨架（garak/2.2:171-172、3.1:191-202）；bugged_tools 展示了「工具故障下的 agent 韧性」可直接评测（openai__evals/9.4:93-98）。
- **D4 工具层**：bugged_tools 证明工具层设计应假设工具会返回错误值——「显式标记故障工具并绕行」是一种可训练/可评测的 agent 能力而非纯工程问题（9.4:96-98）。
- **D9 数据底座**：评测数据集加密（canary 密钥逐例解密）防污染（x1:72-121）；大文件 git-lfs+JSONL 惯例（openai__evals/3.1:185-192）。
- **D10 开发流程**：garak fixer 命名迁移机制展示了插件生态如何消化 breaking change（2.2:186-195）；simple-evals 的弃维护状态本身是 D10 教材——评测框架的生命周期管理与基准本身不同步。
- **D12 框架选择**：重型 Registry（openai/evals）vs 正交插件（garak）vs 单文件极简（simple-evals）三档框架形态对照，选型维度=扩展需求×组件组合需求×维护成本。

## 7. infra-platform

### 7.1 主题概况

样本：infiniflow/ragflow（读 3 页）、OpenHands/OpenHands（读 3 页）、labring/FastGPT（读 3 页）。

本主题是「agent 能力平台化」的一族：三仓都把 agent/RAG 做成多租户、可视化编排、带配额与权限的产品级平台，而不是库或框架。ragflow 是 RAG 知识库平台（异步摄取管线+可换检索引擎+Go 原生图执行框架）；OpenHands 的 Agent Canvas 是 agent 平台的前端与控制中心（明确不做执行/沙箱/凭据托管）；FastGPT 是 AI Agent 构建平台（monorepo 四存储分工+工作流优先级队列+agent loop 双引擎）。三仓共同回答：平台层与执行层怎么切、编排怎么落地成代码、多租户/配额/工具集成这些「非功能性但决定可用性」的子系统怎么组织。证据强度：三仓页均锚到源码文件与行号；OpenHands 的架构页有明确的"not responsible for"边界声明（1.1:37-41），是三仓中定位写得最诚实的；FastGPT 4.9 页对 agentLoopCore 本体只有职责级描述（"maintaining in-memory state, managing streaming"），细节指向未读页，已按「所读节未提及」处理。

### 7.2 逐仓要点

**ragflow**（读 1.2 端到端数据流 / 3.4 harness agent framework / 5.5 工具与 MCP 集成）：知识库侧是「异步管线+可换引擎」：datasets 写入后经 NATS JetStream 异步摄取，worker 靠心跳+租约（lease）领活（ragflow/1.2-core-concepts-and-end-to-end-data-flow.md:85、123）；管线六步——解析、分块、内容增强、嵌入、批量写入（最终阻塞式 refresh）、知识编译成 Wikis/Graphs/Trees/Mind Maps（1.2:107-117），且 chunking 模板与 embedding 模型在数据集创建时锁定（1.2:89）。检索侧 engine.DocEngine 接口下挂 Elasticsearch/Infinity/OceanBase/SereneDB 四引擎可换（1.2:138），混合检索 BM25+向量并用 KNNTopK/SimilarityThreshold/VectorSimilarityWeight 三参数调权（1.2:144、156），引用锚到 chunk 级可溯源（1.2:170），agentic 检索做多步分解（1.2:171）。agent 侧 harness framework 是 Go 原生 Pregel 风格 BSP 图执行（3.4:52），Canvas DSL 编译到 CloudWeGo Eino 工作流（3.4:58），statePre/statePost 同步 CanvasState（3.4:61），loop 节点宏展开成子图（3.4:62）；模型层 NewEinoChatModel 带 failover 链、流式输出中检测工具意图、wrapToolInvocationRecording 包装记录（3.4:84-86）。工具层统一注册表入口+normalizeToolName 消化 Canvas 大小写与旧别名（3.4:106-110）；MCP 按租户绑定 sse/streamable-http 两传输、0-60s 超时、fetchMCPTools 把远端工具缓存进 variables["tools"]（ragflow/5.5-tool-calling-and-mcp-integration.md:159-161）。

**OpenHands**（读 1.1 架构总览 / 7.1 会话服务与生命周期 / 10.1 skills 系统）：定位边界最清晰——Agent Canvas 是 React/TS 前端+控制中心，显式声明不负责 agent 执行（归 software-agent-sdk）、不负责沙箱、不托管凭据（OpenHands/1.1-architecture-overview.md:37-41）；三服务栈 Frontend(Vite)/Agent Server(Python,18000)/Automation(18001) 加 ingress 代理按路径分流（1.1:56、100-105）；五种运行模式覆盖 dev full/minimal/static、Docker all-in-one、Electron 带 uv（1.1:117-124）；认证用 256-bit hex 的 LOCAL_BACKEND_API_KEY 经 X-Session-API-Key 头传输并持久化到 ~/.openhands/agent-canvas/api-key.txt（1.1:157-161）。会话生命周期是前端编排教科书：AgentServerConversationService 统一 CRUD/fork/搜索/换 profile（OpenHands/7.1-conversation-service-and-lifecycle.md:52）；启动先用临时 `launch-{uuid}` 占位、POST 后拿 `task-{uuid}` 轮询（快慢双档轮询间隔），READY 后把待定乐观消息重新指派并路由到具体会话（7.1:67-68、116-119）；乐观消息队列以 "sending" 状态入队、与 server echo 匹配消解，watchdog 超时把未确认消息标错（7.1:69、130）；可从特定点 fork（7.1:132）、中途换 profile/模型（7.1:142）、agent 经 LAUNCH_CHILD_CONVERSATION_CLIENT_TOOL 拉起子会话且 sub_conversation_ids 可追踪（7.1:169-170）。skills 四级来源——Public（@openhands/extensions 构建期不可变快照）/User（~/.openhands/cache/skills）/Project（.agents/skills/）/Cloud，getSkillKey 以 `${source}#${skill.name}` 防同名碰撞（OpenHands/10.1-skills-system.md:109-112、69-73），useConversationSkills 把目录限定到当前会话 workspace 保证 UI 与运行时能力一致（10.1:180）。

**FastGPT**（读 1.2 系统架构 / 4.2 工作流执行引擎 / 4.9 agent loop 与工具调用）：pnpm monorepo 分层清晰——@fastgpt/global（类型/Zod schema）、@fastgpt/service（业务+工作流分发）、@fastgpt/web（组件）、@fastgpt/dal（Redis 限流缓存）、sdk/storage（MinIO/OSS/COS 统一封装）（FastGPT/1.2-system-architecture-overview.md:96-100）；四存储分工：MongoDB 元数据+聊天记录、向量库 pgvector/Milvus/Zilliz/OceanBase 可换、Redis 管分布式锁+限流+BullMQ 队列、S3 系对象存储（1.2:171-174）；对外三网关：OpenAI 兼容 /api/v1/chat/completions、MCP server（Express+SSE 用 @modelcontextprotocol/sdk 把 FastGPT 应用反向暴露为 AI 助手的原生工具）、marketplace 分发（1.2:205-208）。工作流引擎入口 dispatchWorkFlow 做 SSE 校验+checkTeamAIPoints 配额+文件上下文+客户端断连跟踪（FastGPT/4.2-workflow-execution-engine.md:89-97）；WorkflowQueue 优先级队列控制并发、按边拓扑判依赖，节点三态 RUN/SKIP/WAIT（4.2:112、148-153）；交互式暂停恢复支持 userSelect/userInput/agentAsk 三类节点，getLastInteractiveValue/extractDeepestInteractive 从历史里抽用户答案续跑（4.2:176-183）。agent loop：dispatchRunAgent 组装上下文后调 agentLoopCore 迭代（FastGPT/4.9-agent-loop-and-tool-calling.md:51、60）；useUserContext 装配历史+按团队权限过滤授权数据集（4.9:88-99）；运行时引擎双选 'fastAgent'/'piAgent'（4.9:128）；getAgentRuntimeTools 把 system/MCP/HTTP 工具归一化成 LLM function call 兼容 schema 并做鉴权（4.9:136-139）；内置知识库搜索工具=混合检索+selectRelevantChunksByLLM 按 context window 裁剪并带引用 URL（4.9:143-149）；skills 以 NodeInputKeyEnum.skills 入参、与工具同构调用（4.9:177）。

### 7.3 共性模式

- **可视化编排是一等公民**：ragflow Canvas DSL 编译执行（ragflow/3.4:58-62）；FastGPT React Flow 画布→dispatchWorkFlow 派发（FastGPT/1.2:140-146、4.2:89）；OpenHands 消费并同步 canvas 状态（OpenHands/1.1）。三仓全支持。
- **多租户/配额/认证内建为平台前提**：ragflow 多租户知识库+MCP 租户绑定（ragflow/1.2:90、5.5:159）；FastGPT checkTeamAIPoints 团队配额+数据集按团队成员鉴权（FastGPT/4.2:93、4.9:96）；OpenHands 256-bit 会话密钥（OpenHands/1.1:157-161）。三仓全支持。
- **存储/引擎可插拔**：ragflow DocEngine 四引擎（ragflow/1.2:138）；FastGPT 向量库四后端（FastGPT/1.2:172）。两样本支持；OpenHands 所读节未提及。
- **异步任务与生命周期显式管理**：ragflow NATS JetStream+租约心跳（ragflow/1.2:85、123）；OpenHands 快慢档轮询+乐观消息+watchdog（OpenHands/7.1:68-69、130）；FastGPT BullMQ 队列+暂停恢复（FastGPT/1.2:173、4.2:176-183）。三仓全支持。
- **工具层归一化（名称/schema/鉴权三件套）**：ragflow normalizeToolName 别名兼容（ragflow/3.4:106-110）；FastGPT getAgentRuntimeTools schema 归一化+鉴权（FastGPT/4.9:136-139）；OpenHands client tools 注册进运行时（OpenHands/7.1:169）。三仓全支持。

### 7.4 分化点

- **执行位置**：ragflow/FastGPT 在服务端执行工作流；OpenHands 明确执行归 agent-server/沙箱，前端只编排与消费事件流（OpenHands/1.1:37-41）——「平台含执行」vs「平台只是控制平面」两种形态。
- **编排计算模型**：FastGPT 优先级队列+拓扑依赖的 DAG 调度（FastGPT/4.2:112、149）；ragflow Pregel 风格 BSP 图迭代（ragflow/3.4:52）；OpenHands 无服务端编排模型（所读节未提及）。
- **知识库深度**：ragflow 六步管线+知识编译最深（ragflow/1.2:107-117）；FastGPT 混合检索+LLM 裁剪中等（FastGPT/4.9:143-149）；OpenHands 无知识库子系统（所读节未提及）。
- **skills 形态**：OpenHands 四级来源+会话作用域+禁用偏好（OpenHands/10.1:109-112、180）；FastGPT skill 与工具同构+沙箱运行时承载（FastGPT/4.9:177、1.2:208）；ragflow 无独立 skill 概念（所读节未提及）。
- **agent 引擎可换性**：FastGPT 显式双引擎 fastAgent/piAgent 按环境切换（FastGPT/4.9:128）；ragflow/FastGPT 之外的 OpenHands 引擎切换体现在 profile/模型热切换上（OpenHands/7.1:142）。

### 7.5 对方法论的输入

- **D13 部署运维**：三仓给出三种部署单元划分样本——ragflow（消息队列+worker 池+可换引擎）、OpenHands（三服务+五运行模式+ingress 分流，OpenHands/1.1:117-124）、FastGPT（四存储+code-sandbox/mcp_server sidecar，FastGPT/1.2:208）；多租户配额是平台化必答题（FastGPT/4.2:93）。
- **D9 数据底座**：知识库不是「存向量」而是六步管线+知识编译+混合检索三参数（ragflow/1.2:107-117、156）；多数据库按负载分工（元数据/向量/队列/对象，FastGPT/1.2:171-174）。
- **D4 工具层**：MCP 集成的平台级工程=租户绑定+双传输+超时上限+工具缓存进变量（ragflow/5.5:159-161）；schema 归一化+鉴权前置（FastGPT/4.9:136-139）；名称别名兼容是长周期系统刚需（ragflow/3.4:106-110）。
- **D3 Loop-Harness**：交互暂停恢复是人机协同 loop 的中断点设计（FastGPT/4.2:176-183）；agentLoopCore 流式+嵌套工具结果合并（FastGPT/4.9:185-187）。
- **D8 安全**：会话密钥的生成-传输-持久化全链路（OpenHands/1.1:157-161）；数据集按团队权限过滤后才进上下文（FastGPT/4.9:96）。
- **D14 落地形态**：可视化编排平台=agent 的低代码落地形态（ragflow Canvas/FastGPT React Flow）；「控制平面与执行平面分离」本身是一种产品化定位（OpenHands/1.1:37-41）。
- **D5 记忆**：前端会话元数据（仓库/分支/workspace_mode）与后端执行态分开持久化（OpenHands/7.1:151-159）——记忆分层在平台层的具体表现。

## 8. multimodal

### 8.1 主题概况

样本：camel-ai/owl（读 3 页）、lobehub/lobehub（读 3 页）、huggingface/speech-to-speech（读 3 页）。

本主题的「多模态」有三种截然不同的落点：owl 是多模态工具箱视角（视觉/视频/音频分析作为 agent 的可插拔工具）；lobehub 是多模态生成视角（图像/视频生成运行时作为模型路由的一种能力）；speech-to-speech 是语音实时交互视角（VAD→STT→LLM→TTS 全链路管线+轮次管理）。三仓共同回答：多模态能力如何进入 agent 架构——是工具（owl）、是模型能力（lobehub）、还是管线本身（speech-to-speech）。证据强度：三仓页均锚到源码行；owl 页甚至如实记录了已知 bug（异步变体 L524 把 completion tokens 累进 prompt count，owl/2.1:410）与音频工具的硬编码依赖（owl/5.6:579-583），是「DeepWiki 页自曝局限」的好样本。

### 8.2 逐仓要点

**owl**（读 1-overview / 2.1 core framework / 5.6 media analysis toolkits）：OWL（Optimized Workforce Learning）是建在 CAMEL-AI 上的双 agent 角色扮演框架——user agent 出指令、assistant agent 用工具执行（owl/1-overview.md:36），GAIA 基准 69.09% 曾列开源框架第一（2025-05 口径，且 gaia69/gaia58.18 两个分支各自钉住定制 CAMEL 版本，owl/1-overview.md:51-61）。核心机制有三：①`construct_society()` 工厂按任务装配 OwlRolePlaying/OwlGAIARolePlaying+模型+工具箱（owl/1-overview.md:133）；②**消息修改模式**——step() 里给 user/assistant 消息注入 `<auxiliary_information>` 包裹的 task_prompt 与提醒（"never say 'I will ...', but first call the tool"，owl/2.1:233-240），在不污染对话历史的前提下持续维持任务焦点（owl/2.1:224）；③`TASK_DONE` 显式终止信号+异步变体兼查中文「任务已完成」（owl/2.1:265-279），GAIA 子类再强制 `<analysis>`/`<final_answer>` 标签格式与数字/字符串/列表约束（owl/2.1:315-335）。多模态工具箱三件套：ImageAnalysisToolkit/VideoAnalysisToolkit 需注入视觉模型（GPT-4o/Claude 3.5/Qwen-VL/Gemini/llava，owl/5.6:343-348），视频用**抽帧采样**而非逐帧（owl/5.6:177）；AudioAnalysisToolkit 硬编码 OpenAI Whisper API——页明言"Cannot use alternative speech-to-text services without modification"且即便其他模型全本地也得有 OPENAI_API_KEY（owl/5.6:579-583）。优化策略=懒加载+按需注册工具+视觉模型复用+抽帧（owl/5.6:545-550）。

**lobehub**（读 1.2 产品概念 / 4.6 agent runtime / 3.6 图像视频生成运行时）：概念层是「一张表一个概念」的完整 agent 产品本体——agents 表存人格与配置（lobehub/1.2-key-product-concepts-and-mental-model.md:94），会话四级 Session>Topic>Thread>Message 且 Thread 有 continuation/standalone/isolation/eval 四型（1.2:104-111），ToolsEngine 聚合 MCP 插件+内置工具+skill 清单生成有效工具集（1.2:123），RAG 四表 files/documents/chunks/chunk_embeddings 走 pgvector（1.2:134-139），用户记忆分 identity/preferences/experience/context/activity 层由 MemoryExtractionExecutor 异步萃取（1.2:150-155），workspace 带 RBAC（1.2:163）。运行时层：AgentRuntime 是「指令解释器」——agent 的 runner 产出指令数组，runtime 按注册表逐条派发执行器，六种指令 call_llm/call_tool/finish/request_human_approve/compress_context/exec_sub_agents（lobehub/4.6-agent-runtime-and-execution-engine.md:148-155）；AgentState 三元组 messages/status(idle/running/waiting_for_human/error)/usage（4.6:184-187）；子 agent 调用让父操作 park 成 waiting_for_async_tool+看门狗指数退避重试（4.6:201-204）；干预审计取最严动作、需人工批准的调用挂起（4.6:225-228）；token 用量超阈值 0.65 触发增量摘要压缩（4.6:245-246）。多模态生成：各 provider 的 createImage/createVideo 统一「建任务-轮询-抽 URL」三步（Qwen 走 /tasks/{taskId} 轮询 SUCCEEDED/FAILED，lobehub/3.6-image-and-video-generation-runtimes.md:101-110），baseRuntimeMap 中央注册表把 provider 映射到运行时类（3.6:283-293），model-bank 模型卡带 abilities/pricing/context window 且 resolveParameters 先归一化校验（3.6:248-261）。

**speech-to-speech**（读 2.1 管线编排 / 2.5 推测轮次 / x15 工具调用）：HF 的实时语音对话管线，VAD→STT→LLM→TTS handler 链用线程安全队列互联（speech-to-speech/2.1-pipeline-orchestration.md:116），多租户并发靠 **PipelineUnit 池**——每个 unit 独占四队列+should_listen/response_playing/cancel_scope 同步原语，客户端连上认领、断开排空复位归还（2.1:124-127），ThreadManager+SIGINT/SIGTERM 优雅停机（2.1:134-139）。最有方法论价值的是**推测轮次（speculative turns）**：传统 VAD 把任何短停顿当轮终、过早触发下游（2.5:25-27）；SpeculativeTurnTracker 用线程安全修订号（turn_id→revision，追踪上限 2048 个 turn）让系统可先出声、停顿后 grace 窗内（默认 800ms，未获响应上限 7000ms）用户续说则重开轮次、修订+1 使旧结果作废（2.5:49-52、99-100）；Smart Turn v3.2 ONNX 在 CPU 上对最多 8 秒音频特征判「句子是否说完」，没说完则延长等待至 2000ms、延迟 STT/LLM 600ms（2.5:106-107）；过期事件三级丢弃——STT 增量转录丢、LLM 生成经 CancelScope 取消、RealtimeService 过滤后才发 WebSocket delta（2.5:133-135）。工具调用双路径：云端走原生 tools/tool_choice，本地模型靠 `<code>` 标签注入+JSON Schema 转 Python inspect.Signature 生成提示+tokenize 括号深度分割+ast.parse 提取（speech-to-speech/x15-tool-calling.md:33-36、70-91）；LMOutputProcessor 作事件多路复用器，单调 output_sequence 保序、工具调用走旁路与 TTS 并行（x15:120-126），客户端 _ToolCallCoordinator 执行后以 conversation.item.create(function_call_output) 回传（x15:135-138）。

### 8.3 共性模式

- **多模态能力以「可替换组件」进入架构**：owl 视觉/音频工具箱按需注册（owl/5.6:545-550）；lobehub provider 注册表+模型卡能力声明（lobehub/3.6:283-293）；speech-to-speech handler 按 backend_registry 工厂实例化（speech-to-speech/2.1:109-113）。三仓全支持。
- **异步任务轮询是多模态生成的通用形态**：lobehub 图像/视频建任务-轮询-抽 URL（lobehub/3.6:101-110）；speech-to-speech 子 agent 结果看门狗轮询（lobehub/4.6:201-204 同款模式）。两样本支持；owl 所读节未提及。
- **显式终止/提交信号**：owl TASK_DONE 标记（owl/2.1:265-271）；speech-to-speech revision 提交语义 commit_if_latest（speech-to-speech/2.5:121-124）；lobehub finish 指令+CompletionLifecycle 收尾（lobehub/4.6:152、279-284）。三仓全支持。
- **本地/开源模型的降级路径**：owl 视觉可用 Ollama llava（owl/5.6:347）；speech-to-speech 本地模型无原生工具调用时走代码块注入+AST 解析（speech-to-speech/x15:65-91）；lobehub model-runtime 统一抽象 provider 差异（lobehub/3.6:76）。三仓全支持。
- **资源/成本意识显式化**：owl 资源表+优化策略（owl/5.6:539-550）；lobehub model 卡带 pricing+usage 聚合入 CompletionLifecycle（lobehub/3.6:253、4.6:282）。两样本支持；speech-to-speech 所读节未提及。

### 8.4 分化点

- **多模态的架构位置**：工具层（owl 工具箱注入 assistant agent）vs 模型层（lobehub 生成能力随 provider 路由）vs 管线层（speech-to-speech 多模态就是系统本体）——同一词的三种含义。
- **延迟预算**：speech-to-speech 是唯一以毫秒为单位设计的（800/2000/600ms 三档，speech-to-speech/2.5:99-107）；owl/lobehub 以轮次/请求为单位，无亚秒级时序讨论（所读节未提及）。
- **多 agent 组织**：owl 双 agent 角色扮演+系统提示硬约束角色边界（owl/2.1:132-148）；lobehub 六指令运行时+子 agent park/resume+群组模式（lobehub/4.6:148-215）；speech-to-speech 无多 agent 概念（单管线）。
- **用户打断（barge-in）处理**：speech-to-speech 修订号+三级丢弃是完整解（2.5:115-135）；owl/lobehub 所读节未提及打断语义。
- **音频路径的开放性**：owl AudioAnalysisToolkit 硬编码 Whisper API（owl/5.6:579-583）；speech-to-speech STT 是可换 handler（backend registry，2.1:109-113）——同为音频，一边锁死一边插件化。

### 8.5 对方法论的输入

- **D2 模型推理**：多模态能力的接入三式=工具箱注入（owl/5.6:45）/provider 运行时注册（lobehub/3.6:283-293）/管线 handler 工厂（speech-to-speech/2.1:109-113）；本地模型无原生工具调用时的代码块注入+AST 解析是可复用降级术（speech-to-speech/x15:65-91）。
- **D3 Loop-Harness**：推测轮次=「先做可撤销的事」原则在实时交互的落地（speech-to-speech/2.5:25-27）；消息修改模式=不改历史而注入上下文的 loop 技巧（owl/2.1:224-240）。
- **D4 工具层**：schema→Python Signature 提示生成+tokenize/ast 提取（speech-to-speech/x15:70-91）；工具名命名空间分隔符 `____` 防碰撞（lobehub/4.6:162）；ToolsEngine 聚合多源清单（lobehub/1.2:123）。
- **D7 多agent**：角色扮演双 agent+严格角色边界提示词（owl/2.1:132-148）；子 agent park+看门狗+父子链（lobehub/4.6:201-204）。
- **D5 记忆**：用户记忆五层模型+异步萃取执行器（lobehub/1.2:150-155）——记忆分层的又一实证。
- **D8 安全**：干预审计取最严+人工批准挂起（lobehub/4.6:225-228）；图像生成的 prompt 审查错误处理（lobehub/3.6:274）。
- **D13 部署运维**：PipelineUnit 池=会话级资源池化范式（speech-to-speech/2.1:124-127）；SIGINT/SIGTERM 优雅排空（speech-to-speech/2.1:139）。
- **D14 落地形态**：语音 agent 的「打断/犹豫/续说」是文本 agent 没有的交互维度（speech-to-speech/2.5 全页）；多模态生成的任务轮询是产品级异步 UX（lobehub/3.6:101-110）。

## 9. robotics-sim

样本：NVIDIA/Isaac-GR00T（读 3 页）、google-deepmind/android_env（读 2 页）、google-deepmind/open_x_embodiment（12 结构页≤21，读 1 页）。

### 9.1 主题概况

本主题三个样本恰好构成机器人 agent 栈的三个层次：**模型层** Isaac-GR00T（NVIDIA 的 VLA 基础模型，视觉-语言-动作一体）、**环境层** android_env（DeepMind 把 Android 设备封装成 dm_env RL 环境）、**数据层** open_x_embodiment（跨机器人本体数据集 + RT-1-X 模型）。三仓 INDEX 首行 slug 均核实无误（`NVIDIA/Isaac-GR00T`、`google-deepmind/android_env`、`google-deepmind/open_x_embodiment`）。

阅读口径说明：按协调方 2026-11-27 追加指令（少占账户额度），本主题与 §10 每仓只读 INDEX + 1-2 页，故 GR00T 3 页（中断前已读完，照常登记）、android_env 2 页、OXE 1 页；android_env 的 3.3-coordinator 与 OXE 的 3.1-model-architecture 未读，涉及内容以已读页为准，未读部分按「所读节未提及」处理。证据强度：三仓均为 DeepWiki 结构页全文精读（仅跳过头部源文件清单区），锚行号均来自本次实读；GR00T 页间存在一处 DiT 层数口径差异（1.1 引擎表与 4.1 架构页数字不一致），本卡采信 4.1 架构页并在 §13 登记。

### 9.2 逐仓要点

**Isaac-GR00T（NVIDIA，VLA 基础模型）**
GR00T N1.7 把「基础模型范式」搬进机器人操作：五子系统架构（Isaac-GR00T/1.1-system-architecture-overview.md:22），视觉编码器由上一代 Eagle 换为 Cosmos-Reason2-2B（1.1:111），动作头是 DiT（AlternateVLDiT）+ flow matching 采样，噪声调度 Beta(1.5,1.0)，动作空间用相对 EEF（end-effector）表示并保持视频原生宽高比（1.1:148-153；4.1:101-107）。跨本体的核心抽象是 EmbodimentTag——`<dataset>_<robot_name>` 命名约定（Isaac-GR00T/3.2-robot-embodiment-system.md:27-31），配 MODALITY_CONFIGS 四键（video/state/action/language，3.2:106-118）把每种机器人的关节组、控制频率、动作视界归一：G1 仿真 7 关节组 50 步视界 7 个 ActionConfig（3.2:124-131），DROID 视频帧 delta [-15,0]、40 步视界（3.2:149-155）。模型侧用 CategorySpecificMLP 按 embodiment_id 路由到专属投影器权重，上限 32 个本体（Isaac-GR00T/4.1-gr00t-n1.7-architecture.md:111-117、171-177）；训练用 state_dropout_prob 0.8 强迫模型不依赖本体状态信号（4.1:158-166）。工程侧最有信息量的是推理性能表：H100 eager 85.8ms/11.7Hz → TensorRT 全管线 27.9ms/35.9Hz（约 3 倍），Jetson Thor 82.3ms/12.2Hz（1.1:169-175）——VLA 上机器人必须做引擎级推理优化，这是它与纯文本 agent 的分水岭。

**android_env（google-deepmind，Android 设备 RL 环境）**
android_env 把整台 Android 设备封装成 dm_env.Environment 标准接口（android_env/1-overview.md:39），五层架构中 Coordinator 负责编排、TaskManager 负责奖励与终止信号（1-overview.md:60、232-264）。任务用 protobuf 声明式定义（task.proto），把「装 APK、起 Activity、等界面、读日志」全部数据化：setup_steps 一次性初始化 + reset_steps 每 episode 重置（android_env/4.1-task-definition.md:113-116），AdbRequest 七种操作覆盖安装/卸载/启动/强停/授权/按键/输文本（4.1:137-145），成功条件 WaitForAppScreen/CheckInstall 带 num_retries 重试（4.1:150-157）。奖励不从模型内部取，而是 logcat 正则外部提取：score 差分、直接 reward、reward_event 事件映射三种机制（4.1:252-283），extras 带 extras_max_buffer_size 环形缓冲（4.1:285-308）。终止判定 _determine_transition_fn 三分：用户退出→truncation、episode_end 日志→termination、步数/时长上限→truncation（4.1:320-348）。动作空间极简：TOUCH(0)/LIFT(1)/REPEAT(2) + 归一化触点坐标，观测为 pixels/orientation/timedelta/extras（1-overview.md:396-420）。错误恢复是环境级职责：五类重启触发条件分类处理、失败时优雅降级到上一观测（1-overview.md:474-491）——长跑实验里环境的可用性设计比 agent 本体更决定成败。

**open_x_embodiment（google-deepmind，跨本体数据集 + RT-1-X）**
OXE 是机器人界的「数据底座」工程：针对机器人数据在格式/本体/任务上的碎片化（open_x_embodiment/1-open-x-embodiment-overview.md:22-28），把多源数据集统一成 RLDS episode 格式——每 step 含 observation（图像+机器人状态）、action、reward、task information（1-open-x-embodiment-overview.md:81-88），Dataset→Episode→Step 三级结构（:90-105），经 TensorFlow Datasets 分发（:109-113）。配套模型 RT-1-X 证明跨本体迁移：架构为 EfficientNet+FiLM 视觉编码 → TokenLearner → Transformer → ActionHead（:121-143），输入 300×300 RGB + 自然语言任务串，输出 7 维动作（xyz 位置、roll/pitch/yaw 姿态、gripper 开度，:145-159）。工具链给 TF/JAX 双 checkpoint、数据集与推理双 Colab、独立推理脚本（:187-199），许可证 Apache 2.0（软件）+ CC-BY 4.0（数据材料，:229-233）。与 GR00T 对照最有意味：同为「跨本体」，OXE 走统一数据格式 + 单一模型，GR00T 走 per-embodiment 投影器路由——前者是数据标准化路线，后者是模型结构路线。

### 9.3 共性模式

- **本体/环境抽象层是第一公民**：三仓都先定义「机器人/设备是什么」的统一接口再谈智能——GR00T EmbodimentTag+MODALITY_CONFIGS（Isaac-GR00T/3.2-robot-embodiment-system.md:27-31、106-118）、android_env BaseSimulator 契约+protobuf 任务定义（android_env/1-overview.md:459-472；4.1-task-definition.md:28）、OXE RLDS episode 统一格式（open_x_embodiment/1-open-x-embodiment-overview.md:81-88）。三仓全支持。
- **动作空间显式窄化**：把连续控制压到最小可行动作集——OXE/GR00T 7 维 EEF 动作（open_x_embodiment/1-open-x-embodiment-overview.md:154-159；Isaac-GR00T/1.1-system-architecture-overview.md:148-153）vs android_env 三元触摸动作 TOUCH/LIFT/REPEAT（android_env/1-overview.md:396-420）。三仓全支持。
- **声明式配置驱动**：任务/本体全部写成数据而非代码——protobuf task.proto（android_env/4.1-task-definition.md:91）、embodiment_configs 配置文件（Isaac-GR00T/3.2:106-118）、RLDS schema（open_x_embodiment/1-open-x-embodiment-overview.md:81-88）。三仓全支持。
- **观测标准化优先于模型**：先统一观测语义再训练——GR00T video/state/action/language 四模态键（3.2:106-118）、android_env pixels/extras 观测字典（1-overview.md:396-420）、OXE image+state+task string（1-open-x-embodiment-overview.md:149-159）。三仓全支持。
- **可靠性工程内建**：android_env 五类重启触发+优雅降级+成功条件重试（1-overview.md:474-491；4.1:150-157）、GR00T 部署性能预算表（1.1:169-175）。两样本支持；OXE 所读节未提及。

### 9.4 分化点

- **跨本体路线之争**：OXE=统一数据格式+单一模型（open_x_embodiment/1-open-x-embodiment-overview.md:24-28）；GR00T=per-embodiment MLP 投影器路由+32 本体上限（Isaac-GR00T/4.1-gr00t-n1.7-architecture.md:171-177）——数据标准化 vs 模型结构化两代答案。
- **奖励来源**：android_env 从 logcat 正则外部提取三种机制（4.1-task-definition.md:252-283）；GR00T 是 flow matching 生成式动作拟合、OXE 是数据共享基础设施，两仓所读节未提及奖励函数（非 RL 训练范式）。
- **embodiment 一词的三种落点**：android_env 把「设备」抽象为环境（dm_env.Environment，1-overview.md:39）；GR00T 把「机器人」抽象为 tag+投影器（3.2:27-31）；OXE 把「数据」抽象为 episode（1-open-x-embodiment-overview.md:90-105）。
- **部署目标**：GR00T 有明确边缘部署指标（Jetson Thor 12.2Hz，1.1:169-175）；android_env 面向研究训练环境；OXE 面向数据共享基础设施——同一主题下三种产品形态。

### 9.5 对方法论的输入

- **D9 数据底座**：RLDS episode 格式（observation/action/reward/task info 四元组，Dataset→Episode→Step 三级，open_x_embodiment/1-open-x-embodiment-overview.md:81-105）=agent 轨迹数据的同构方案：跨工具环境（「本体」）的训练数据同样需要 episode/step 标准化与对齐层。
- **D4 工具层**：android_env 的 AdbRequest 七操作+成功条件验证+num_retries 重试（4.1-task-definition.md:137-157）=工具调用的环境侧镜像：声明式描述+结果验证+重试三件套，可直接借给 agent 工具层设计。
- **D11 评测**：奖励三机制（direct/score-delta/reward_event）+终止三分法（termination vs truncation 语义显式区分，4.1:252-283、320-348）=评测环境设计的教科书案例：奖励来源外部化、终止语义显式化。
- **D13 部署运维**：GR00T eager→TensorRT 约 3 倍加速+平台性能表（1.1:158-175）=多模态/VLA agent 上线必须做推理引擎级优化，裸 PyTorch 不可部署。
- **D2 模型推理**：flow matching 动作生成（Beta(1.5,1.0) 噪声调度）+CategorySpecificMLP 按 embodiment_id 路由（Isaac-GR00T/4.1:101-117）=「一个模型多本体」的结构化方案，对多租户/多环境 agent 的条件化有参考价值。
- **D5 记忆**：state_dropout_prob 0.8（4.1:158-166）=反直觉训练技巧：故意丢弃本体状态信号强迫视觉理解——对 agent 该依赖内部记忆还是外部观测的设计取舍有启发。
- **D8 安全**：android_env 任务级权限授予（AdbRequest Grant Permissions 显式化，4.1:137-145）与环境重启隔离（1-overview.md:474-491）=最小权限与故障隔离在环境侧的落地。

## 10. science-bio

样本：anomalyco/opencode（读 2 页）、anthropics/healthcare（读 2 页）、google-deepmind/alphafold3（读 2 页）。

### 10.1 主题概况

本主题名义上是 science-bio，实际三样本构成「领域 × agent 基础设施」的完整光谱：**opencode** 是通用终端 coding agent（任务书明确指示按 coding-agent 读，与 science-bio 本身无关——标签噪声，如实登记，见 §13）；**healthcare** 是 Anthropic 官方的 Claude Code 医疗插件市场（skills+MCP servers 的领域化封装，是 agent 的扩展生态而非 agent 本体）；**alphafold3** 是 DeepMind 生物分子结构预测系统（纯科学计算管线，非 agent）。三仓 INDEX 首行 slug 均核实无误（`anomalyco/opencode`、`anthropics/healthcare`、`google-deepmind/alphafold3`）。

阅读口径：按协调方 2026-11-27 减读指令，每仓只读 2 页（opencode 取架构总览+执行循环、healthcare 取市场总览+Skills/MCP 二分、alphafold3 取总览+核心管线枢纽页）。证据强度：全部为 DeepWiki 页全文精读（仅跳过头部源文件清单区），锚行号均来自本次实读；alphafold3 只读了枢纽页未读 4.1-4.5 子页，网络架构细节按「所读节未提及」处理。

### 10.2 逐仓要点

**opencode（anomalyco，终端 coding agent）**
TUI/CLI/Web/Desktop 多客户端共享一个 daemon 化 server 进程：客户端启动时检查或拉起后台 server（packages/server），后者建立 SQLite 连接、persistent PTY 通道、文件系统 watcher 与 Effect HTTP 路由（opencode/1.2-architecture-overview.md:99-101）。核心运行时 packages/core 用 Effect services/layers/依赖注入组装 Session.Service、Config.Service、Tool.Service、Provider.Service（1.2:148-152）；协议层 packages/protocol 以 Effect HttpApi+openapi.json 定义公开契约，packages/client 生成 Effect/Promise 双版本类型安全客户端，SolidJS 响应式 store 缓存 API 读取并消费实时事件（1.2:189-191）。执行引擎 SessionRunnerLLM 是 drain/step 事件循环：drain 触发后从 session inbox 取 nextPromotable 项，进入不可中断 mask 循环 advanceToStep，检查 location 存活并同步手工压缩/工作区迁移等控制动作（opencode/x4-session-runner-llm-execution-loop.md:108-112）；流中断时追加 continuation 标记保持会话连续性而不重处理已完成部分（x4:128）。模型请求编译把会话历史/系统指令/工具定义归一为 LLMRequest，outputLimit 动态计算（上下文上限−实测/估算 prompt tokens−为最终回复与摘要预留），媒体资产按模型能力校验、不支持则剥离（x4:134-152）。事件发布有两条并发不变量：状态标记必须在任何 await/yield 前同步完成、跨源顺序靠每源单调序列而非全局锁；delta 文本默认 100ms 批量落库以减少写争用与 UI 重渲染（x4:168-190）。每个步骤前异步快照+git diff/branch/commit 钩子，保证工具改动可审计可回滚（x4:194-200）。

**healthcare（anthropics，Claude Code 医疗插件市场）**
仓的形态=一个 marketplace.json 中央注册表 + 两类组件：Skills（AI 能力，SKILL.md+references/+scripts/ 文件态知识与脚本）与 MCP Servers（外部数据连接器，plugin.json 只含 HTTP endpoint 配置）（healthcare/1-healthcare-marketplace-overview.md:30-39）。二者架构二分表清晰：Skills 在 Claude Code 环境内运行、可依赖 MCP 取数；MCP servers 跑在外部基础设施（DeepSense.ai 与 Anthropic）、独立无依赖（healthcare/2.1-skills-vs-mcp-servers.md:28-43）。组合模式实例化：clinical-trial-protocol skill 在研究阶段用 PubMed MCP 查文献（3500 万+生物医学引文），prior-auth-review skill 同时用 NPI Registry/CMS Coverage/ICD-10 Codes 三个 MCP 验证供应商资质/保险覆盖/诊断码，fhir-developer skill 自包含零依赖（2.1:313-367）。安装双命令族：`/plugin install <name>@healthcare` vs `claude mcp add-from-marketplace anthropics/healthcare/<name>`（1-healthcare-marketplace-overview.md:196-210）。质量基础设施是「Claude 审 Claude」：PR 触发 detect-skills job（git diff 定位改动的 SKILL.md）+ review-skill matrix job 用 anthropics/claude-code-action@v1 并行评审每个改动 skill 并把反馈贴回 PR（1:225-252）；release 只打包 *-skill/ 目录为 zip，MCP 只发连接配置不发服务端代码（2.1:427-464）。

**alphafold3（google-deepmind，生物分子结构预测）**
两阶段管线：CPU 侧 Data Pipeline（Jackhmmer/Nhmmer 生成 MSA、HMMsearch 搜结构模板、查询 BFD/MGnify/UniProt/RNAcentral 数据库）+ GPU 侧 Model Inference（JAX+Haiku 张量计算、扩散头迭代去噪生成 3D 坐标），由 run_alphafold.py 以 --run_data_pipeline/--run_inference 两个 flag 编排（alphafold3/1-overview.md:39-86）。核心管线五阶段：Input Processing（folding_input.Input 把 JSON 解析为 ProteinChain/RnaChain/DnaChain/Ligand 内部表示）→ Data Pipeline → Featurization（结构清洗+tokenization+bucket padding+张量组装为 BatchDict）→ Model Inference（Evoformer trunk+diffusion head+confidence head，多 seed 采样）→ Post-Processing（输出 mmCIF/PDB、pTM/ipTM/PAE/PDE 置信度、手性与冲突质检、排名与输出目录组织）（alphafold3/4-core-pipeline.md:56-107）。工程要点：C++ 扩展 alphafold3.cpp 做高速 mmCIF 解析与结构操作、XLA JIT 编译加速推理、CPU 重搜索与 GPU 重推理分阶段隔离（1-overview.md:122-137）。许可分层是样本级特色：源代码 Apache 2.0，模型权重须向 Google 申请、限非商业组织的非商业研究、禁止用输出训练衍生结构预测模型（1-overview.md:28-37）——科学基础模型「代码开放/权重受限」双轨制的代表。

### 10.3 共性模式

- **管线分阶段+显式编排点**：alphafold3 两 flag 分离数据/推理阶段（alphafold3/1-overview.md:74）、opencode drain/step 循环内同步压缩与工作区迁移等控制动作（opencode/x4-session-runner-llm-execution-loop.md:108-112）、healthcare skill 与 MCP 松耦合组合（healthcare/2.1-skills-vs-mcp-servers.md:313-367）——三仓都以「阶段解耦+编排点显式化」控制复杂度。三仓全支持。
- **能力与数据分离**：healthcare Skills(能力) vs MCP Servers(数据连接器) 的架构二分（2.1:28-43），与 opencode Tool.Service/Provider.Service 与存储分层（opencode/1.2-architecture-overview.md:150-152）、alphafold3 数据库搜索阶段与模型推理阶段分离（alphafold3/1-overview.md:76-86）同构。三仓全支持。
- **可审计/可回滚设计**：opencode 步骤前快照+git 钩子（x4:194-200）、alphafold3 置信度指标+手性/冲突质检随输出落盘（4-core-pipeline.md:100-106）、healthcare CI 用 LLM 评审 skill 变更并贴回 PR（1-healthcare-marketplace-overview.md:225-252）。三仓全支持。
- **注册表/清单驱动的组装**：healthcare marketplace.json 单一事实源（1:94-135）、opencode PluginInternal 注册表聚合工具/provider/存储插件成应用图（1.2:148-152）。两样本支持；alphafold3 所读节为 runner 脚本级编排，注册表式发现未提及。
- **许可与分发分层**：alphafold3 代码 Apache 2.0/权重受限双轨（1:28-37）、healthcare skill 打包 zip vs MCP 只发配置（2.1:427-464）。两样本支持；opencode 所读节未提及。

### 10.4 分化点

- **「agent」一词的三种位置**：opencode 是完整 agent（执行循环+工具+会话本体）；healthcare 是 agent 的扩展生态（skills/MCP 是宿主 Claude Code 的插件，仓库只是分发层）；alphafold3 根本不是 agent（确定性科学管线）——同为 science-bio 标签下三种形态，是九个主题中标签噪声最大的一个。
- **状态管理深度**：opencode 有会话持久化（SQLite+事件投影+快照，opencode/1.2-architecture-overview.md:101、215）；healthcare 无状态（组件分发不存数据）；alphafold3 状态=文件产物（mmCIF/置信度 JSON 输出，4-core-pipeline.md:100-106）。
- **LLM 的位置**：opencode LLM 在环内（执行核心，x4:108-152）；healthcare LLM 在环外（宿主运行时+CI 评审员，1:225-252）；alphafold3 无 LLM（专用扩散模型，1-overview.md:82-86）。
- **开放策略**：alphafold3 权重受限非商业（1:28-37）；opencode/healthcare 无此类限制（healthcare 甚至把第三方 MCP 端点 mcp.deepsense.ai 直接入册，2.1:416-425——对外部端点的信任边界值得注意）。

### 10.5 对方法论的输入

- **D3 Loop-Harness**：SessionRunnerLLM 的 drain/step 不可中断 mask+continuation 标记（opencode/x4-session-runner-llm-execution-loop.md:108-128）=coding agent 执行循环的工业级参照；delta 文本 100ms 批量落库=流式输出写库背压技巧（x4:188）。
- **D4 工具层**：Skills(能力) vs MCP(数据连接器) 二分+依赖声明式组合（healthcare/2.1-skills-vs-mcp-servers.md:28-43、354-359）=agent 工具生态领域化封装范式。
- **D10 开发流程**：「Claude 审 Claude」CI——detect-skills 定位变更+review-skill matrix 用 claude-code-action 并行评审（healthcare/1-healthcare-marketplace-overview.md:225-252）=LLM 参与代码评审的产品化实例。
- **D13 部署运维**：opencode daemon 化 server+多客户端共享一个会话后端（opencode/1.2-architecture-overview.md:97-101）；alphafold3 CPU/GPU 分阶段执行+XLA JIT（alphafold3/1-overview.md:133-137）。
- **D8 安全**：alphafold3 权重使用政策（禁衍生模型/禁向商业组织共享，1-overview.md:28-37）=科学基础模型许可治理样本；healthcare 直接入册第三方 MCP 端点（2.1:416-425）=外部端点信任边界问题的现实案例。
- **D11 评测**：alphafold3 输出自带 pTM/ipTM/PAE/PDE 置信度+手性/冲突物理合理性质检（4-core-pipeline.md:100-106）=「输出自带置信度与合理性校验」范式，对 agent 产出自评有直接参考价值。
- **D1 定位边界**：本主题最大教训=主题标签与仓本体可完全脱节（opencode 是 coding agent、alphafold3 非 agent），方法论盘点必须以仓实际形态为准而非清单标签。
- **D5 记忆**：opencode 媒体资产按模型能力校验剥离（x4:152）与会话快照可回滚（x4:194-200）=会话状态与上下文构成的边界管理细节。

## 11. 甲册跨主题对照表

| 主题 | 样本仓 | 最相关 D 维度 | 一句话共性 | 最值得警惕点 |
|---|---|---|---|---|
| §2 mcp-tools | hermes-agent、CLI-Anything、hello-agents | D4 工具层 | 「注册表+自描述元数据」是工具层通用骨架，错误回灌与延迟披露控制上下文成本 | 三仓无一为 MCP server 实现（主题标签与内容脱节）；hermes-agent 威胁扫描是 regex 静态匹配，绕过面未讨论（hermes-agent/8.1:254） |
| §3 gpu-systems-llm | smolagents、onnxruntime、TensorRT-LLM | D13 部署运维 | 「可插拔后端+能力协商」在引擎侧与 agent 侧同构（GetCapability/分区器 ≙ 工具自注册+中心路由） | smolagents 是 agent 框架误入本主题；TRT-LLM 为每家 chat 模板维护一个工具解析器＝「工具调用无统一线格式」税（TensorRT-LLM/15.4:181-185） |
| §4 training-data | agent-lightning、open-r1、ART | D9 数据底座 | GRPO+「轨迹+组+标量奖励」数据契约三方独立趋同，Parquet+ZSTD 是被验证的存储形态 | 权重一致性机制强度悬殊（agent-lightning 网关 drain 300s vs ART 严格互斥），异步方案选错会引入 off-policy 漂移 |
| §5 awesome-learn | learn-claude-code、agents-course、generative-ai-for-beginners | D1 定位边界 | 「模型决策、harness 执行」职责二分是所有教学仓的第一课 | 教学深度三级断层（完整 harness→框架使用→单次 API），照单一课程学习会误判工程复杂度；generative-ai-for-beginners 的 agent 仅占 1/21 课 |
| §6 eval-safety | openai/evals、garak、simple-evals | D11 评测 | 判定与执行分离；LLM judge 须结构化模板+regex 抽取+失败默认判错 | simple-evals 已弃维护（simple-evals/1-overview.md:22）但数据模型仍被广泛引用；openai/evals 两 agent 评测 DeepWiki 页自认未覆盖（9.4:137） |
| §7 infra-platform | ragflow、OpenHands、FastGPT | D13 部署运维 | 平台=可视化编排+多租户配额+异步生命周期+工具归一化（名称/schema/鉴权）四件套 | OpenHands 仓只是前端/控制平面（显式不做执行/沙箱/凭据，OpenHands/1.1:37-41），按仓画像会高估其执行能力 |
| §8 multimodal | owl、lobehub、speech-to-speech | D14 落地形态 | 多模态有三种架构位置（工具层/模型层/管线层），异步任务轮询是生成的通用形态 | owl 音频工具硬编码 Whisper API 且整体依赖 OPENAI_API_KEY（owl/5.6:579-583）；毫秒级时序设计只有语音线真正面对，其余仓不可类比 |
| §9 robotics-sim | Isaac-GR00T、android_env、open_x_embodiment | D9 数据底座 | 本体/环境抽象层是第一公民：统一接口+动作空间显式窄化+声明式配置驱动 | GR00T 页间 DiT 层数口径不一致（1.1 vs 4.1，本卡采信 4.1）；VLA 上机器人须引擎级推理优化（TRT 3 倍加速），研究代码≠可部署 |
| §10 science-bio | opencode、healthcare、alphafold3 | D1 定位边界 | 能力与数据分离+管线分阶段+输出自带置信度是跨形态共性 | 标签噪声最大：opencode 是 coding agent、alphafold3 根本非 agent；healthcare 直接入册第三方 MCP 端点（healthcare/2.1:416-425），外部端点信任边界未讨论 |

## 12. 给 AGENT-METHODOLOGY 的输入清单（甲册范围）

| 维度 | 输入一句话 | 来源锚 |
|---|---|---|
| D1 定位边界 | 「model is the agent, everything else is harness」可作定位章开篇定义 | learn-claude-code/1-overview.md:22 |
| D1 定位边界 | 控制平面与执行平面分离（显式不做执行/沙箱/凭据）本身是一种产品化定位 | OpenHands/1.1-architecture-overview.md:37-41 |
| D1 定位边界 | 主题标签与仓本体可完全脱节（coding agent 与非 agent 管线同挂 science-bio），盘点以仓实际形态为准 | §10（opencode、alphafold3 实证） |
| D2 模型推理 | 工具调用标记格式碎片化，接多模型必须备解析器族+按 model_type 自动选择 | TensorRT-LLM/15.4-tool-calling-and-function-calling.md:181-185 |
| D2 模型推理 | 训练对接应在代理层抓原生 token IDs+logprobs，防事后重分词漂移 | agent-lightning/1.2-architecture-overview.md:89 |
| D2 模型推理 | 多模态接入三式：工具箱注入 / provider 运行时注册 / 管线 handler 工厂 | owl/5.6:45；lobehub/3.6:283-293；speech-to-speech/2.1:109-113 |
| D2 模型推理 | 结构化输出的稳定性（同 prompt 两次输出不一致的反例）是 function calling 的第一动机 | generative-ai-for-beginners/4.6:52-56 |
| D2 模型推理 | flow matching+按本体路由的专属投影器=「一个模型多本体/多环境」的结构化方案 | Isaac-GR00T/4.1-gr00t-n1.7-architecture.md:101-117 |
| D3 Loop-Harness | 工具错误回灌给模型+输出截断防模拟未来步骤，是 loop 韧性的基础两条 | hello-agents/4.3:298、307-309 |
| D3 Loop-Harness | 网关 pause/drain/resume 把「权重一致性」变成 loop 的显式同步原语 | agent-lightning/4.1-trainer-training-loop.md:83-84 |
| D3 Loop-Harness | 交互式暂停-恢复（userSelect/userInput/agentAsk）是人机协同 loop 的中断点设计 | FastGPT/4.2-workflow-execution-engine.md:176-183 |
| D3 Loop-Harness | 推测轮次=「先做可撤销的事」；消息修改模式=不改历史而注入上下文 | speech-to-speech/2.5:25-27；owl/2.1:224-240 |
| D3 Loop-Harness | drain/step 不可中断 mask+流中断 continuation 标记+delta 100ms 批量落库 | opencode/x4-session-runner-llm-execution-loop.md:108-128、188 |
| D4 工具层 | 工具数量膨胀时用「延迟披露+搜索桥接工具」替代全量 schema 预载 | hermes-agent/5.1-tool-registry-and-toolsets.md:236-240 |
| D4 工具层 | 函数签名进提示词的零冗余映射：docstring=描述、类型注解=schema | smolagents/3.2-codeagent.md:143-147 |
| D4 工具层 | schema 层（给模型）+handler 层（给运行时）双层契约；错误永不抛出只回字符串 | learn-claude-code/3.3:55-62、161 |
| D4 工具层 | Skills(能力) vs MCP(数据连接器) 二分+依赖声明式组合是工具生态领域化范式 | healthcare/2.1-skills-vs-mcp-servers.md:28-43 |
| D4 工具层 | 本地模型无原生工具调用时的降级术：`<code>` 标签注入+JSON Schema→Signature+tokenize/ast 提取 | speech-to-speech/x15-tool-calling.md:65-91 |
| D4 工具层 | MCP 的平台级工程=租户绑定+双传输+超时上限+远端工具缓存进变量 | ragflow/5.5-tool-calling-and-mcp-integration.md:159-161 |
| D4 工具层 | 工具调用的环境侧镜像：声明式描述+成功条件验证+num_retries 重试三件套 | android_env/4.1-task-definition.md:137-157 |
| D5 记忆 | 技能=过程性记忆；按来源信任分级+SHA256 内容寻址台账+单步回滚 | hermes-agent/8.1-skills-management-and-security.md:107-110、254-264 |
| D5 记忆 | 用户记忆五层模型+异步萃取执行器；前端会话元数据与后端执行态分开持久化 | lobehub/1.2:150-155；OpenHands/7.1:151-159 |
| D5 记忆 | 会话快照+git diff/branch/commit 钩子=记忆可审计可回滚的工程形态 | opencode/x4:194-200 |
| D5 记忆 | state_dropout_prob 0.8=故意丢弃状态信号强迫视觉理解，对「依赖内部记忆还是外部观测」的取舍有启发 | Isaac-GR00T/4.1:158-166 |
| D6 规划分解 | GRPO 的「同场景多次采样+组内比较」本质是用并行 rollout 替代价值模型——规划质量评估从绝对打分转向相对比较 | ART/3.1-training-loop-grpo-algorithm.md:124 |
| D7 多agent | 角色扮演双 agent+系统提示硬约束角色边界；子 agent park+看门狗指数退避+父子链追踪 | owl/2.1:132-148；lobehub/4.6:201-204 |
| D7 多agent | agent 经 client tool 拉起子会话且 sub_conversation_ids 可追踪 | OpenHands/7.1-conversation-service-and-lifecycle.md:169-170 |
| D8 安全 | agent 自建内容按来源信任分级+静态扫描+变更台账可回滚 | hermes-agent/8.1:109-110、262-264 |
| D8 安全 | 进程内 AST 沙箱只算开发档，生产级执行需 VM/容器隔离；结构化输出可从生成侧语法约束强制 | smolagents/6.2-localpythonexecutor.md:328-333；TensorRT-LLM/15.4:277-285 |
| D8 安全 | probe×detector 正交+OWASP/AVID 标签+Tier 分级=上线前红队扫描骨架；工具故障韧性（bugged_tools）可评测 | garak/2.2:171-172、3.1:191-202；openai__evals/9.4:93-98 |
| D8 安全 | 会话密钥生成-传输-持久化全链路；数据集按团队权限过滤后才进上下文；干预审计取最严+人工批准挂起 | OpenHands/1.1:157-161；FastGPT/4.9:96；lobehub/4.6:225-228 |
| D8 安全 | 科学基础模型的许可治理（权重限非商业/禁衍生模型）；第三方 MCP 端点直接入册的信任边界问题 | alphafold3/1-overview.md:28-37；healthcare/2.1:416-425 |
| D9 数据底座 | 「轨迹+组+标量奖励+token 级 logprobs」是 agent RL 训练数据的标准契约；Parquet+ZSTD 是验证过的形态 | ART/2.2-trajectory-system.md:101-112、205-253 |
| D9 数据底座 | 知识库不是「存向量」而是六步管线+知识编译+混合检索三参数；多数据库按负载分工 | ragflow/1.2:107-117、156；FastGPT/1.2:171-174 |
| D9 数据底座 | RLDS episode 格式（observation/action/reward/task info 三级结构）=agent 轨迹数据的同构方案 | open_x_embodiment/1-open-x-embodiment-overview.md:81-105 |
| D9 数据底座 | 评测数据集逐例加密（canary 密钥）防测试集污染 | simple-evals（BrowseComp x1:72-121） |
| D10 开发流程 | 推理引擎仓内嵌 agent-flow 多 agent 框架+专用 CODEOWNERS 团队=「agent 进开发流程」组织级实例 | TensorRT-LLM/23.1-agent-flow-architecture-and-agentlayer.md:50-55、113-118 |
| D10 开发流程 | 「Claude 审 Claude」CI（detect-skills+review-skill matrix）=LLM 参与代码评审的产品化实例 | healthcare/1-healthcare-marketplace-overview.md:225-252 |
| D10 开发流程 | 插件命名迁移 fixer 机制=生态消化 breaking change；评测框架弃维护是生命周期管理教材 | garak/2.2:186-195；simple-evals/1-overview.md:22 |
| D11 评测 | 可复算三件套=每样本独立 RNG+逐样本状态隔离+两级结果结构；LLM judge 契约=模板+regex 抽取+失败默认错 | openai__evals/3.2:110-155；simple-evals/3.3:346-443 |
| D11 评测 | 在线用户反馈+离线基准双轨闭环，以 OpenTelemetry trace/span 为统一载体 | agents-course/4.2:121-263 |
| D11 评测 | 奖励函数注册表+权重组合；零方差组丢弃防全对/全错任务稀释训练信号 | open-r1/1-overview:300-311；agent-lightning/4.1:100-102 |
| D11 评测 | 奖励三机制外部提取+终止三分法（termination vs truncation 显式化） | android_env/4.1:252-283、320-348 |
| D11 评测 | 输出自带置信度（pTM/ipTM/PAE/PDE）+物理合理性质检=「产物自带质量证明」范式 | alphafold3/4-core-pipeline.md:100-106 |
| D12 框架选择 | 动作表示格式（代码 vs JSON vs 函数节点 vs 状态图）本身就是框架分类轴 | agents-course/2.2:103-108 |
| D12 框架选择 | 重型 Registry / 正交插件 / 单文件极简三档框架形态，选型=扩展需求×组合需求×维护成本 | §6（openai/evals、garak、simple-evals 对照） |
| D12 框架选择 | 「零框架假设」（确定性退出码/stderr/自描述接口）是工具侧解耦编排框架的工程化表述 | CLI-Anything/3.2-agent-native-design.md:121-122 |
| D13 部署运维 | 可插拔后端用「能力声明+中心分区器」扩展异构硬件；会话/历史/超时归 SessionConfig 一处管理 | onnxruntime/6.1-execution-provider-interface.md:101-124；TensorRT-LLM/23.1:105-111 |
| D13 部署运维 | 三种部署单元划分样本（消息队列+worker 池 / 三服务+五运行模式 / 四存储+sidecar），多租户配额是平台化必答题 | OpenHands/1.1:117-124；FastGPT/4.2:93 |
| D13 部署运维 | PipelineUnit 池=会话级资源池化；SIGINT/SIGTERM 优雅排空 | speech-to-speech/2.1:124-139 |
| D13 部署运维 | VLA/多模态 agent 上线必须做推理引擎级优化（eager→TRT 约 3 倍）；CPU 重搜索与 GPU 重推理分阶段隔离 | Isaac-GR00T/1.1:158-175；alphafold3/1-overview.md:133-137 |
| D13 部署运维 | daemon 化 server+多客户端共享一个会话后端（TUI/Web/Desktop 同源） | opencode/1.2-architecture-overview.md:97-101 |
| D14 落地形态 | 可视化编排平台=agent 的低代码落地形态；「控制平面/执行平面分离」是产品定位而非缺陷 | ragflow/3.4:58-62；OpenHands/1.1:37-41 |
| D14 落地形态 | 语音 agent 的「打断/犹豫/续说」是文本 agent 没有的交互维度；多模态生成的任务轮询是产品级异步 UX | speech-to-speech/2.5 全页；lobehub/3.6:101-110 |

## 13. 未核实与局限

1. **一切结论基于 DeepWiki 二级叙述，未核源码**。本册全部锚均为 DeepWiki 页内行号（`仓名/页文件名:行号`），不是仓内源码行号；「Sources: [file.py:xx-xx]」类源引用仅在 DeepWiki 页内被转述，未回读仓本体核对。凡页间口径冲突（见第 3 条）均无法用源码仲裁。

2. **§9、§10 为协调方 2026-11-27 减读指令后的缩减口径**（原任务书为每仓 3 页优先页）。实际执行：Isaac-GR00T 3 页（减读指令下达前已读完，属沉没读量，如实登记）、android_env 2 页、open_x_embodiment 1 页（原「12 结构页≤21」计划放弃）、opencode/healthcare/alphafold3 各 2 页。未读页包括：android_env 3.3-coordinator（Coordinator/TaskManager/LoadDumper 细节）、open_x_embodiment 3.1-model-architecture（网络结构仅余 1-overview 一段转述）、alphafold3 4.1-4.5 全部子页（网络架构、MSA、模板、diffusion 细节）、Isaac-GR00T 3.x/4.x 其余子页（训练流程、数据管线细节）。相应小节论断密度低于 §2-§8。

3. **已知页间口径冲突**：Isaac-GR00T 的 1.1 引擎表与 4.1 架构页对 DiT 层数表述不一致，本卡采信 4.1（更靠近实现细节），1.1 数字弃用；未读源码无法终判。android_env/OXE 未发现页间冲突但阅读量不足以排除。

4. **仓方自认的未覆盖处**：openai__evals/9.4:137 页面自认「两 agent 评测（tool-using agents 互动场景）未详述」，本卡 D11 相应论断不含多 agent 评测面；owl/2.1:410 页面自认已知 bug 未在本卡复述细节；simple-evals/1-overview.md:22 自认已弃维护（archived），其工程模式仍作样本但时效性打折。

5. **主题标签与仓本体脱节 6 例**（§1 覆盖表已逐仓登记）：hello-agents（教学课程仓挂在 mcp-tools）、smolagents（agent 框架挂在 gpu-systems-llm）、generative-ai-for-beginners（agent 内容仅约 1/21 课）、simple-evals（弃维护评测库挂在 eval-safety）、opencode（coding agent 挂在 science-bio）、alphafold3（非 agent 科学管线挂在 science-bio）。这 6 仓的「共性模式」论断按仓实际形态归类，与主题名无关；引用本卡做「mcp-tools 主题共性」类概括时须剔除。

6. **数字时效**：owl 的 GAIA 69.09% 为 DeepWiki 快照口径（2025-05 前后 leaderboard），不代表当前 SOTA 相对位置；各仓性能数字（TensorRT-LLM 延迟、Isaac-GR00T ms/Hz 表、alphafold3 无性能数字）均为快照时点值。本卡未联网核对任何数字。

7. **执行环境限制**：全程未联网、未下载、未 git 操作、未安装、未调外部模型 API、未派子代理、未运行仓内代码、除唯一输出文件外未新建/修改任何文件（含 /tmp）。因此无法核验的项包括：各仓 star 数、活跃度、版本号、DeepWiki 覆盖率之外的仓库现状。

8. **抽样偏差**：甲册 9 主题 27 仓为协调方指定清单，非随机抽样。mcp-tools 主题三仓无一为 MCP server 本体实现、gpu-systems-llm 含纯 agent 框架、science-bio 含非 agent 仓——主题名与内容的错位本身说明清单按「生态位」而非「主题纯度」组卷，跨主题对照（§11）按实际内容维度做，不按主题名做。

## 回执

**覆盖**：27 仓全部验读 INDEX.md 首行 slug 标签，27/27 相符（标签不符 0）。合计读页 72 = 全文 60 + 部分 12（部分页均为头部源文件清单区或尾部若干节未读，覆盖表逐仓注明）。§9/§10 为协调方 2026-11-27 减读口径（各仓 1-2 页；Isaac-GR00T 3 页为指令下达前的沉没读量）。

**各节字数（双口径：去锚字符数 / 汉字数；均去代码块去锚去空白）**：

| 节 | 去锚字符 | 汉字 |
|---|---|---|
| §0 头部 | 368 | 234 |
| §1 覆盖表 | 4,185 | 489 |
| §2 mcp-tools | 4,454 | 1,544 |
| §3 gpu-systems-llm | 4,657 | 1,653 |
| §4 training-data | 4,207 | 1,273 |
| §5 awesome-learn | 4,572 | 1,465 |
| §6 eval-safety | 4,658 | 1,333 |
| §7 infra-platform | 5,174 | 1,589 |
| §8 multimodal | 5,133 | 1,510 |
| §9 robotics-sim | 4,699 | 1,481 |
| §10 science-bio | 5,230 | 1,649 |
| §11 对照表 | 1,628 | 592 |
| §12 输入清单 | 3,774 | 1,558 |
| §13 局限 | 1,585 | 646 |
| 合计 | 54,330 | 17,020 |

正文 §2-§10 合计 42,784 / 13,497。任务书目标 18,000-26,000 字：汉字口径略低于下限（表格行占比高）、去锚字符口径超上限约一倍——每仓 350-600 字 × 27 仓加上共性/分化/D 三小节后自然超出，与乙册同状况，如实上报不裁剪。

**标签不符样本数**：6（hello-agents、smolagents、generative-ai-for-beginners、simple-evals、opencode、alphafold3，详见 §13 第 5 条；指主题标签与仓本体形态脱节，INDEX slug 标签本身全部相符）。

**最有价值 3 发现**：
1. loop 韧性的「错误回灌+输出截断防模拟」两条基础律（hello-agents/4.3:298、307-309）在 opencode 找到生产级对应物：drain/step 不可中断 mask、流中断 continuation 标记、delta 100ms 批量落库（opencode/x4-session-runner-llm-execution-loop.md:108-190）——教学叙述与工业实现互证。
2. 评测可复算三件套（每样本独立 RNG+逐样本状态隔离+两级结果结构，openai__evals/3.2:110-155）+ LLM judge 工程契约（模板+regex 抽取+失败默认错，simple-evals x1:244-264）——可直接进 D11 方法论。
3. Isaac-GR00T「一模型多本体」组合：EmbodimentTag 命名约定+按本体路由的 CategorySpecificMLP+state_dropout_prob 0.8（强迫视觉理解），是 D2/D5 上罕见的结构化训练设计（4.1:101-117、158-166、3.2:27-31）。

**最站不住 2 处**：
1. §6「三档框架形态」共性仅 3 仓支撑，其中 simple-evals 已弃维护（1-overview.md:22）——样本量与时效双弱，只能算观察不能算规律。
2. §9 OXE 仅读 1 页，其网络结构论断全部来自 1-open-x-embodiment-overview.md 一段转述；alphafold3 的 4.1-4.5 子页未读，§10 相关 D2/D11 输入证据链偏短（减读指令的直接代价）。

**是否网络调用**：否（无 urllib/requests/curl/wget/WebSearch/WebFetch/git/pip/外部模型 API）。
**是否派子代理**：否（无 Agent/Task/Skill 调用）。
**写入过的文件**：仅本文件 `/usr-data/data2/aiplus/agentic-books/projects/p5a-substrate-topics-card.md`（未新建/修改任何其他文件，含 /tmp）。

## 验收记录（主会话 glm-5.4，2026-11-27）

**验收路径**：机械锚扫（沿用乙册扫描器：别名最近仓消解＋四型锚样式＋链式锚修复＋ 27 仓权威单元映射取自任务书 PROMPT-p5a.md）→ 引语逐字核对（20 条）→ 覆盖表对账 → 篇幅复测 → 纪律扫描 → 就地更正。

- **锚扫**：631 处锚 / 422 唯一，**OK 631（0 越界、0 歧义、0 捏造、0 错行）**；1 处 SKIP（§12 裸短锚，人工归位 simple-evals/x1-browsecomp-browsing-agent-evaluation.md 的 Dataset and Encryption 节（72-121 行）、内容吻合）。内容归位通读全量 422 唯一锚的源行打印：GR00T Jetson Thor 82.3ms/12.2Hz（1.1:169-175）、ART Parquet ZSTD ~25x（1.2:135）、learn-claude-code "Handlers must never raise exceptions"（3.3:161）、owl 页自认 token 计数 bug（2.1:410）等硬断言全部逐字命中。
- **引语**：20 条＝18 逐字＋2 合法变体（simple-evals README 头部 "Deprecation Notice"+"July 2025" 标题日期拼接，两段皆原文——已回本地克隆 README L1-3 验证；OpenHands "not responsible for" 大小写强调变体）。§13 自述两条页面自认局限逐字验证为真（owl/2.1:410 minor bug、openai__evals/9.4:137 两 agent 评测未详述）。
- **覆盖表**：27 行 72 页（全文 60＋部分 12，与回执精确吻合）；33 个唯一页文件的真实行数（扫描器 nlines）与覆盖表逐一相等（hermes 316/292/338、onnxruntime 478/587/435、owl 329/470/620、alphafold3 150/109 等）。
- **篇幅**：§2-§10 去锚不计空格 41,730（工人 42,784，汉字 13,497 两口径精确一致）vs 任务书带 18,000-26,000——超带约 1.7 倍（已于 11-27 05:35 随两册规模一并预报）；631 锚/72 页/引语全核证据密度下按现状收（P5b 同口径先例）。
- **纪律**：工人写作窗口（05:0x-06:14 撞 1308 墙 → 08:18 SendMessage 复活续写 → 08:29 收官）盘上工人唯一新增文件＝本卡；窗口内其余文件改动均为主会话验收修痕（P2/P4b 就地更正、任务书落盘）。零联网、零子代理，与回执自述一致。工人 fable（glm-5.3）写卡、主会话 5.4 验收，符合模型分工令。
- **就地更正 1 处**：§7 OpenHands 边界声明引语 "NOT responsible for"→"not responsible for"（源页 1.1:37 原文为粗体 **not**，引语应逐字）。原稿存 `_archive/p5a-substrate-topics-card-worker-original-20261127.md`。

**结论：P5a 验收通过（带篇幅超带注明）。P5 两册至此全部收案，进入两册合并跨 17 主题对照表。**

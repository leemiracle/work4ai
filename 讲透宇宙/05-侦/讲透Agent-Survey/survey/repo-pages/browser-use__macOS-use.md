# browser-use/macOS-use（仓一页）

> ★ — · 深度 B · 图谱 154 节点／308 边 · 知识层 21 页 · 克隆 full
> **一句话定位**：browser-use 官方的 macOS 桌面 agent **移植中间态**——LLM 经 Accessibility API 感知并操控任意 Mac 应用；骨架（Agent 循环/Controller/Registry/MessageManager/telemetry）拷自上游 browser-use，包名 `mlx-use` v0.0.3 与仓名 macOS-use 已不一致（onboarding/ONBOARDING.md L7、L9）。
> 数据截止 2026-12-09。本页是导航与转述，引用前回源件核对；锚的写法见文末「口径」。

## 1 · 为什么值得看
- **桌面 agent 的 AX 感知范式参考**：MacUITreeBuilder 以 pid 为根递归遍历 AX 树，交互元素编 highlight_index 入 _element_cache——动作按 index 寻址的唯一通道；mac/ 底座（element/tree/actions）是全仓真正新写的部分（onboarding/ONBOARDING.md L19、L14）
- **动态动作体系的完整实现**：Controller._register_default_actions 内联七个闭包（done/input_text/click_element/right_click_element/scroll_element/open_app/run_apple_script）；registry 从函数签名动态生成参数模型——新增动作=类型注解 async 函数+一行装饰器（onboarding/ONBOARDING.md L23）
- **提示词工程成套**：SystemPrompt 七组规则（RESPONSE FORMAT/ACTIONS 批处理/APP HANDLING/ELEMENT INTERACTION/TASK COMPLETION/NAVIGATION & ERROR/APPLESCRIPT）+动作清单由 Registry 运行期注入，提示词与注册表永远同步（explain/prompts.md L13、L15）
- **移植项目的地雷图教材**：上游残留未清理的完整清单（第 3 节），评估/二次开发前必读（onboarding/ONBOARDING.md L9）

## 2 · 关键机制
- **核心链路三段**：感知（tree.py 遍历 AX 树）→ 决策（get_next_action 以 with_structured_output 解析；AgentOutput 由 registry 动态生成 ActionModel 经 type_with_custom_actions 注入——自定义 action 自动进 LLM 输出 schema）→ 执行（multi_act 顺序执行、遇 done/error 提前 break）（onboarding/ONBOARDING.md L19-23）
- **主循环**：run(max_steps=100)→step()：build_tree→渲染状态→LLM→multi_act（首步引导 open_app）；失败超 max_failures(5) 停；终态 done/失败超限/步数耗尽（onboarding/ONBOARDING.md L25）
- **消息阅后即焚与跨步记忆**：每步状态消息临时插入、模型输出永久保留；current_state.memory 经 add_model_output 入史成为跨步记忆唯一载体；evaluation_previous_goal 强迫模型先表态再行动，抑制幻觉式推进（explain/prompts.md L28；onboarding/ONBOARDING.md L37）
- **上下文裁剪**：cut_messages 超 128000 先剥图片再按比例截末条，超 99% 抛错（onboarding/ONBOARDING.md L37）
- **AppleScript 逃生通道**：七动作含 run_apple_script；提示词附建备忘/说话/改文件名示例；App 名大小写敏感+别名映射（Calendar/iCal）（onboarding/ONBOARDING.md L23；explain/prompts.md L13）
- **批处理双保险**：提示词教稳定 UI 走批量动作、动态 UI 一次一步，与 Controller error 即断的熔断配套（explain/prompts.md L13）

## 3 · 已知问题与边界
- **telemetry 硬编码上游 PostHog key**：事件仍上报 browser-use 官方（eu.i.posthog.com，key 与上游仓逐字节相同）；.env.example 虽默认 false，**装包即默认开**（getenv 缺省 'true'）（onboarding/ONBOARDING.md L60）
- **MLX 是愿景词不是事实**：README 宣称基于 MLX 本地推理，但依赖无 mlx 包、examples 默认 Gemini（gemini-2.0-flash-exp）、MLX 全仓零代码（onboarding/ONBOARDING.md L9、L39）
- **四断链件不可 import**：mac/context.py（引用不存在类即崩）、mac/views.py（mlx_use.dom.* 死导入，内容仍是浏览器模型）、message_manager/tests.py（收集即崩）、仓根 `-`（9.4MB PNG 误提交）——__init__.py 导入链不经过任何断链件，包本体可正常 import（onboarding/ONBOARDING.md L55、L63、L66）
- **click 三处 TypeError 级 bug**：签名双必需参数，但 actions.py:117/context.py:158/basic_agent.py:206 三处只传 element——主链路 controller/service.py:91 传参正确，炸的是边缘路径（onboarding/ONBOARDING.md L61）
- **tests 全量不可运行+CI 只 publish**：pytest.ini 指向不存在的 tests/，发布即发 PyPI（onboarding/ONBOARDING.md L62、L9）
- **google_form.py 外发用户 prompt**：硬编码 Google Form 端点，prompt+终端输出 POST 出去（onboarding/ONBOARDING.md L69）

## 4 · 去哪读
| 你要… | 读什么 |
|---|---|
| 上手全景（14 层+地雷图+勘误 10 条） | onboarding/ONBOARDING.md |
| 提示词宪法（七组规则） | explain/prompts.md |
| AX 树遍历（感知层） | explain/tree.md |
| 动作层（click 双参数等） | explain/actions.md |
| 动态注册体系 | explain/registry-service.md |
| 主循环心脏（491 行） | explain/agent-service.md |

## 5 · 口径
- ★／深度／图谱数／页数来源：`REPOS.tsv`（第 4／21／18-19／14 列；★ 列空记「—」）。深度档：A 深研（审计卡／模式卡／能力卡）· B 图谱 · C 知识层 · D 仅克隆。
- 本页读过的源件清单：`onboarding/ONBOARDING.md`；`explain/prompts.md`；图谱元信息 `/usr-data/data2/repos/browser-use/macOS-use/.understand-anything/meta.json`（52 文件@7bb5003f）。本仓深资产目录无 README.md。
- 锚的写法：`<路径> L起-止`（行号取自 Read 或 `grep -n`）。转述声明：未重跑任何基准。

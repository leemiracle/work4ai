# browser-use/workflow-use（仓一页）

> ★ — · 深度 B · 图谱 491 节点／899 边 · 知识层 41 页 · 克隆 full
> **一句话定位**：browser-use 团队的 **RPA 2.0** 项目——「录制/生成一次，之后零 LLM 本地重放」：录制或自然语言生成一次工作流，之后按确定性步骤本地重放，仅失败步回退 browser-use agent（LLM）自愈；单仓三子项目 `workflows/`（Python 引擎+CLI+backend）、`extension/`（WXT 录制扩展）、`ui/`（React 前端）（onboarding/ONBOARDING.md L7、L9）。
> 数据截止 2026-12-09。本页是导航与转述，引用前回源件核对；锚的写法见文末「口径」。

## 1 · 为什么值得看
- **「确定性优先、LLM 兜底」的完整工程范本**：执行侧确定性失败才退化 agent 步（agent_step_system_prompt.md:116 提示词「只执行当前一步」）；生成侧 healing 默认 LLM 转换、`use_deterministic_conversion=False` 开了才用确定性转换器——确定性零 LLM 快 10-100 倍（onboarding/ONBOARDING.md L37、L55）
- **语义双臂是技术灵魂**：semantic_extractor.py 建立「可见文本→确定性选择器」整页映射（七类元素计数 ID）；semantic_executor.py 3229 行纯 CDP 执行、映射刷新与验证重试、内置日历/下拉预订逻辑（onboarding/ONBOARDING.md L35）
- **openapi.json 契约解耦前后端**：ui 端 `type-gen` 从 openapi.json（8 路径/11 schema）生成 apigen.d.ts 端到端类型化，改端点须重跑（onboarding/ONBOARDING.md L51、L57）
- **两代示例演进可当教材**：`form_filling/v1.json`（56 步硬编码长 Tailwind 选择器）→ `v1.fully-semantic.json`（补 target_text）→ 现役 YAML（pure_semantic 等）——「语义化」改造的活标本（onboarding/ONBOARDING.md L49）

## 2 · 关键机制
- **核心链路五段**：extension `content.ts`（1075 行）双轨采集（rrweb 全量录 DOM+8 类交互事件各生成 XPath/增强 CSS）→ `background.ts` 按 tabId 汇总、步骤串 SHA-256 去重后 POST 到 127.0.0.1:7331 → recorder/service.py 内嵌 FastAPI 202 接收 → semantic_converter+builder（含截图 LLM）转工作流 → Workflow 类顺序执行（onboarding/ONBOARDING.md L21-25）
- **数据模型单源**：schema/views.py 定义 10 种确定性步骤+agent 步骤 Union；model_validator 强制以 extract 步骤收尾（schema/views.py:241-254）——YAML 示例与 builder/healing 产物都是这个形状（onboarding/ONBOARDING.md L31）
- **动作层裁剪**：禁用默认 25 个动作（DISABLED_DEFAULT_ACTIONS），仅注册 navigation/click/input/select_change/key_press/scroll/extract_page_content 7 个（onboarding/ONBOARDING.md L33）
- **语义执行臂四层瀑布**：P1 显式 selectorStrategies→P2 语义映射/direct selector→P3 cssSelector/xpath 遗留回退→fallback_selectors 等待瀑布；错误消息附页上现有元素前 15 个 key 与相似文本 top5；三计数器熔断（全局 5/连续 3/连续验证 3）成功统一清零（explain/semantic-executor.md L26-31、L40）
- **文本优先的保守哲学**：文本点击失败且无选择器时明确拒绝——宁错勿点错；验证端反向宽松（按钮消失视为成功），执行防误点、验证防误报（explain/semantic-executor.md L38）
- **selector 工程**：selector_generator.py 8 级回退（精确→模糊→XPath）+xpath_optimizer 把脆弱绝对 XPath 转鲁棒（onboarding/ONBOARDING.md L39）
- **变量线三阶段**：正则模式/上下文关键词 conf 0.85/启发式，`min_confidence=0.6` 闸门；healing 侧 VAR:name:value 标记+LLM 建议双通道（onboarding/ONBOARDING.md L41）
- **工作流可作 LLM 工具**：`_build_input_model()` 按 input_schema 动态建 Pydantic 输入模型；`run_with_no_ai` 是零 AI 入口（onboarding/ONBOARDING.md L33）

## 3 · 已知问题与边界
- **backend 任务表不跨请求（头号坑）**：`get_service()` 每调用新建实例，8 端点各持独立 service——`/execute` 存进实例 A、`/logs/{task_id}` 用实例 B 查，task_info 恒 None、status 恒 'unknown'、取消也失效；日志走文件仍可用（onboarding/ONBOARDING.md L71）
- **CI 测试 job 全注释**：test-python/test-ui/test-extension 整段注释（lint.yml:104-168），CI 只跑 ruff/eslint/tsc；测试只靠本地（onboarding/ONBOARDING.md L72）
- **注释与代码矛盾**：background.ts:38 `let isRecordingEnabled = true; // Default to disabled (OFF)`——代码默认开录、注释说默认关（onboarding/ONBOARDING.md L75）
- **docs 引用 5 个已删或移位示例**：其中部分实为 scripts/ 下，照跑 FileNotFoundError（onboarding/ONBOARDING.md L76）
- **CDP 纯净性约束**：label:has-text 等 Playwright 语法不支持（多处注释标 "not supported in CDP"）——移植 Playwright 习惯会踩坑（explain/semantic-executor.md L39）
- **文件名拼写陷阱**：loading 视图文件名是 `logina-view`，按 loading 搜索会漏；extension/components.json css 路径漂移（onboarding/ONBOARDING.md L73-74）

## 4 · 去哪读
| 你要… | 读什么 |
|---|---|
| 上手全景（16 层+核心链路+坑） | onboarding/ONBOARDING.md |
| 语义执行臂（3229 行技术灵魂） | explain/semantic-executor.md |
| 语义定位提取 | explain/semantic-extractor.md |
| healing 生成线 | explain/healing-service.md |
| selector 八级回退 | explain/selector_generator.md |
| 变量参数化 | explain/variable_identifier.md |
| CLI（2662 行三出口之一） | explain/cli.md |

## 5 · 口径
- ★／深度／图谱数／页数来源：`REPOS.tsv`（第 4／21／18-19／14 列；★ 列空记「—」）。深度档：A 深研（审计卡／模式卡／能力卡）· B 图谱 · C 知识层 · D 仅克隆。
- 本页读过的源件清单：`onboarding/ONBOARDING.md`；`explain/semantic-executor.md`；图谱元信息 `/usr-data/data2/repos/browser-use/workflow-use/.understand-anything/meta.json`（167 文件@f00e27ed）。本仓深资产目录无 README.md。
- 锚的写法：`<路径> L起-止`（行号取自 Read 或 `grep -n`）。转述声明：未重跑任何基准。

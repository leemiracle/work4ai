# browser-use/browser-use（仓一页）

> ★ 120873 · 深度 B · 图谱 912 节点／1957 边 · 知识层 91 页 · 克隆 symlink
> **一句话定位**：「LLM 自主控制浏览器」的事实标准框架（LLM 循环读 DOM、决定动作直到任务完成，LLM+CDP 直控 Chromium 不经 Playwright 封装），也是 browser-use 组织 browser-harness/jev-ultrafast/web-ui/workflow-use 等子仓共同构建其上的基座。
> 数据截止 2026-12-09。本页是导航与转述，引用前回源件核对；锚的写法见文末「口径」。

## 1 · 为什么值得看
- **组织基座**：本仓（v0.13.14）的 Agent/BrowserSession API 被 browser-harness（CLI 3.0 引擎）、jev-ultrafast、web-ui、workflow-use 等子仓构建其上；产品三路径=Cloud 托管（闭源）/CLI/Python 库（onboarding/ONBOARDING.md L9）
- **事件驱动主线的教科书实现**：BrowserSession 持 bubus EventBus，events.py 定义 45 个事件类，看门狗全挂总线按事件名分发——感知、动作、崩溃恢复统一为事件流（onboarding/ONBOARDING.md L21）
- **「看门狗」名不副实的默认动作执行引擎**：DefaultActionWatchdog（3758 行、全仓最大类）实际是 click/type/scroll/下拉框/键盘/上传的落地层，是类库中离真实浏览器最近的一层（explain/watchdog.md L5）
- **无状态快照换一致性**：每步重解析 DOMSnapshot 不维护易漂移的可变树，`*[` 标记「新元素」增量给 LLM（onboarding/ONBOARDING.md L59）
- **词序相反双模板的成本工程**：对 Anthropic 4.5 用长文模板命中 4096 token 缓存门槛（prompt caching 要求前缀 ≥4096 token，长文反而省钱），其余模型用精简版（onboarding/ONBOARDING.md L41、L57）

## 2 · 关键机制
- **Agent 主循环五步**：取感知（DomService→DOMTreeSerializer 产出索引元素树）→渲染消息（AgentMessagePrompt 渲染状态/文件系统/历史）→调 LLM（结构化输出解析为动作列表）→执行（multi_act 统一分发，事件派到看门狗）→循环；预算 75% 注 BUDGET WARNING，末步强制只剩 done（onboarding/ONBOARDING.md L27-31）
- **三树合一的感知引擎**：并行发起多路 CDP 请求拿三棵树（DOMSnapshot/DOM.getDocument/Accessibility 无障碍树）融合成 EnhancedDOMTreeNode 增强树，再交序列化器产出 selector_map；AX 树失败显式降级——「索引是感知与执行的共同货币」（explain/dom-service.md L5、L38、L42）
- **并发加严控**：CDP 四路并行（10s+2s 两轮超时），但 describeNode 批 20、JS 监听器命中上限 100——对远程 CDP 连接脆弱性的敬畏；iframe 双闸（数量截断+深度断递归）防百级 iframe 爆内存（explain/dom-service.md L43-44）
- **命名约定即注册**：BaseWatchdog 子类里任何 `on_EventTypeName` 方法都会在 attach 时被绑到对应事件，零装饰器零配置表；每个 handler 外统一包装断路器——CDP 断连且非 8 个生命周期事件直接跳过，重连期间挂起而非丢事件（explain/watchdog.md L5、L9、L23）
- **validation_error dict 不 raise**：点击 select/file-input 这类「模型选错了元素」返回 validation_error 让 agent 下一步自我纠正，环境级错误才 raise（explain/watchdog.md L23）
- **多级回退点击漏斗**：scrollIntoViewIfNeeded→拿 rect 取可见面积最大者→遮挡检查（elementFromPoint）→遮挡或无几何退 JS `this.click()`→否则鼠标三段 dispatchMouseEvent；输入文本对 date/time 等 React 受控组件用 nativeInputValueSetter 绕过（explain/watchdog.md L11、L19）
- **tools/registry 把任意函数规范化为 kwargs-only 动作**：按名注入 browser_session/file_system，其余参数从类型注解生成 Pydantic 模型——views.py 动作字段的 description 就是写给 LLM 的说明书（onboarding/ONBOARDING.md L18、L47）
- **MCP 工具一视同仁**：mcp/client.py 把外部 MCP 工具注册为普通动作，主循环不感知来源（onboarding/ONBOARDING.md L60）

## 3 · 已知问题与边界
- **skills/service.py 非本地技能消费端**：是 Browser Use 云 API 市场客户端——SkillService 经 AsyncBrowserUse 拉取/执行云端技能，构造强制 API key；本地给 AI 看的技能文档在仓库根 skills/ 目录，两回事（onboarding/ONBOARDING.md L78）
- **subagent.md 是 CLI 2.x 命令面与 3.0 代差**：教 `browser-use cloud login` 但 3.0 里 cloud 已进 legacy hints，新答案是 `browser-use auth login`；CLAUDE.md 提示词路径也写错（单数 system_prompt* 实为复数目录 system_prompts/）（onboarding/ONBOARDING.md L79、L77）
- **OldConfig 的「配置项」是 @property 非 pydantic 字段**：CONFIG 是 `__getattr__` 动态代理每次访问重读 env——当普通 pydantic 对象做 model_dump() 会失败（onboarding/ONBOARDING.md L80）
- **sandbox 的 import 是「假」的**：ast 只挑函数体引用的顶层 import 以文本形式拼进自包含代码字符串经 SSE 投云端执行——生成代码里的 import 只是文本头，静态分析工具不可见（onboarding/ONBOARDING.md L81）
- **计数勘误**：图谱称 events.py 46 个事件类实测 45；CrashWatchdog 有源码但被注释禁用；每步新建 websocket 连接是已知债务（onboarding/ONBOARDING.md L83；explain/dom-service.md L5；explain/watchdog.md L27）

## 4 · 去哪读
| 你要… | 读什么 |
|---|---|
| 上手全景（16 层+主循环） | onboarding/ONBOARDING.md |
| 感知引擎（三树融合/selector_map） | explain/dom-service.md |
| 看门狗与默认动作执行引擎 | explain/watchdog.md |
| LLM 适配与消息管理 | explain/agent-service.md |
| 系统提示词八版模板 | explain/prompts.md |
| 章节全貌（91 页 wiki） | deepwiki/INDEX.md |
| 架构概览 | deepwiki/1.1-system-architecture.md |

## 5 · 口径
- ★／深度／图谱数／页数来源：`REPOS.tsv`（第 4／21／18-19／14 列）。深度档：A 深研（审计卡／模式卡／能力卡）· B 图谱 · C 知识层 · D 仅克隆。
- 本页读过的源件清单：`onboarding/ONBOARDING.md`；`explain/dom-service.md`；`explain/watchdog.md`；`deepwiki/INDEX.md`；图谱元信息 `/usr-data/data2/repos/browser-use/browser-use/.understand-anything/meta.json`（265 文件@2cc71890）。
- 锚的写法：`<路径> L起-止`（行号取自 Read 或 `grep -n`）。转述声明：未重跑任何基准。

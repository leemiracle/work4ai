# browser-use/jev-ultrafast（仓一页）

> ★ 23899 · 深度 B · 图谱 78 节点／179 边 · 知识层 20 页 · 克隆 full
> **一句话定位**：Browser Use × TypeSafe 的极简类型安全浏览器 agent 脚手架——一句目标下 Jev 模型只在「观察到的动作」里做选择、小 LLM 仅在 TYPE_TEXT 时写字段文本，执行权归代码（docstring 钉版 "Jev chooses an observed action. Code owns execution."），主打 Flights 7.1 秒实录。
> 数据截止 2026-12-09。本页是导航与转述，引用前回源件核对；锚的写法见文末「口径」。

## 1 · 为什么值得看
- **与 browser-use 主框架的主张对照样本**：主框架走通用 LLM 工具调用，本仓用动态索引动作空间把「选操作+选目标」压成一次网络往返；运行时依赖仅 browser-harness==0.1.13 与 httpx[http2]（onboarding/ONBOARDING.md L9）
- **性能声明可回溯到源码版本**：docs 四份测量 JSON 均带被测源码 sha256 指纹——flights-measurement.json 记 7073ms、17 次决策（中位 178ms）、11 动作；`performance.md:18` 如实标注符号检验 p=0.25 统计力不足（onboarding/ONBOARDING.md L47）
- **一次浏览器调用拿整个快照**：snapshot.js 以单 IIFE 注入，「One browser call per snapshot」实测 CDP 调用从 1092 降到 101（explain/browser.md L5）
- **AGENTS.md 十条铁律的宪法式治理**：明令禁止站点特定计划与硬编码字段值、tests 严禁调付费 API、DONE 不是成功证明（onboarding/ONBOARDING.md L51-53）

## 2 · 关键机制
- **三段式协议**：`Agent.command()` 接受 tick/predict/act（`agent.py:52`）；predict 先 fresh 校验陈旧即重观察；act 在任何变更或模型调用前一次性消费决策——注释 "Consume once...A retry cannot double-click"（onboarding/ONBOARDING.md L23）
- **单请求双决策**：`choose()`（`model.py:81-148`）构造 operation 主问题（含 DONE/BLOCKED 语义）加各操作独立 target 头，附元素表与近 10 条史，一次 POST；只校验被选中操作的 target 头（onboarding/ONBOARDING.md L25）
- **动作空间折叠**：`action_space()`（`model.py:48-78`）让同一 DOM 节点只分一个递增索引，click/fill/select 各持独立候选字典（select 目标形如 "3:2"）（onboarding/ONBOARDING.md L27）
- **双档新鲜度守卫**：click/select 走 pageKey+guard 双级校验（guard 取最近 form/dialog/article/li/tr 作用域 6000 字符上下文，作用域外变化不失效），其余走 MARKER 全量语义重跑比对——「查新鲜度」其实是重跑完整快照再比对指纹，不是廉价读取（explain/browser.md L9、L16；onboarding/ONBOARDING.md L37）
- **预算与熔断三闸**：模型调用上限 120、动作上限 60 触顶即 blocked、连续三条无进展熔断（onboarding/ONBOARDING.md L29）
- **执行前 JS 六重校验**（连接/禁用/可见/只读/几何/遮挡），节点 ID 为代码观测的真实节点、非模型生成选择器（onboarding/ONBOARDING.md L35）
- **fingerprint 刻意排除 screenshot**：只跟踪语义值与节点身份，纯视觉变化不算页面变化（explain/browser.md L20；onboarding/ONBOARDING.md L69）
- **验证与模型解耦**：flights 链对最终页面（非模型 DONE 自报）执行 verify() 八项校验，被三脚本复用为统一判据（onboarding/ONBOARDING.md L43、L53）

## 3 · 已知问题与边界
- **select 执行中断是 RuntimeError 不是 StalePage**——重试会双发 change 事件（onboarding/ONBOARDING.md L67）
- **文本缓存只在完整 field_context 一致时复用**：上下文一变就重新调付费 API（onboarding/ONBOARDING.md L68）
- **tree-sitter 对 IIFE 内函数零提取**：snapshot.js 全文件零 function 声明（grep 计 0），图谱只能以文件级节点呈现；fixture.html 内嵌脚本同理（onboarding/ONBOARDING.md L76-77）
- **demo token 每次启动随机生成**并注入静态页，缓存旧页面会 403；field_text 缺 TEXT_MODEL_API_KEY 直接抛错绝不猜值（onboarding/ONBOARDING.md L71、L70）
- **动作表超 250 截断**且截断项不可选（onboarding/ONBOARDING.md L37）

## 4 · 去哪读
| 你要… | 读什么 |
|---|---|
| 上手全景（13 层五带+三段式协议） | onboarding/ONBOARDING.md |
| 浏览器控制与新鲜度守卫 | explain/browser.md |
| 三段提示词与模型访问层 | explain/questions.md＋explain/model.md |
| 测量与录制链（sha256 锚定） | explain/measure-flights.md＋explain/record-flights.md |
| 演示夹具（507 行零外网旅行站） | explain/fixture.md |
| 章节全貌（20 页 wiki） | deepwiki/INDEX.md |

## 5 · 口径
- ★／深度／图谱数／页数来源：`REPOS.tsv`（第 4／21／18-19／14 列）。深度档：A 深研（审计卡／模式卡／能力卡）· B 图谱 · C 知识层 · D 仅克隆。
- 本页读过的源件清单：`onboarding/ONBOARDING.md`；`explain/browser.md`；图谱元信息 `/usr-data/data2/repos/browser-use/jev-ultrafast/.understand-anything/meta.json`（32 文件@1231850a）。本仓深资产目录无 README.md，锚按源件惯例以仓内 basename 记。
- 锚的写法：`<路径> L起-止`（行号取自 Read 或 `grep -n`）。转述声明：未重跑任何基准。

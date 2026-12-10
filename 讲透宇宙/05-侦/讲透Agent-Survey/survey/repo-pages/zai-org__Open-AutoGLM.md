# zai-org/Open-AutoGLM（仓一页）

> ★ 26584 · 深度 B · 图谱 191 节点／449 边 · 知识层 39 页 · 克隆 symlink
> **一句话定位**：智谱开源的手机 GUI Agent 框架（PyPI 名 phone-agent，~8300 行 Python/41 文件）——基于 AutoGLM-Phone-9B 视觉语言模型，跨 Android（ADB）/HarmonyOS（HDC）/iOS（WDA）三平台，核心循环「截图→视觉模型决策→设备执行→回填上下文」；「瘦 Agent」：框架不做规划，智能全压在专用 fine-tune 模型侧（讲透宇宙/01-学/讲透Agent/实战案例-Open-AutoGLM手机Agent/README.md L10、L22、L70；讲透宇宙/01-学/讲透Agent/实战案例-Open-AutoGLM手机Agent/ONBOARDING.md L13、L21）。
> 数据截止 2026-12-09。本页是导航与转述，引用前回源件核对；锚的写法见文末「口径」。

## 1 · 为什么值得看
- **「瘦 Agent」的干净样本**：每步截图→模型直接输出动作，无 ReAct 文本推理、无 planner、无长期记忆——教科书规划/记忆理论的反向对照（讲透宇宙/01-学/讲透Agent/实战案例-Open-AutoGLM手机Agent/README.md L18-L22）。
- **图片 token 经济学**：推理贵在图片，每步只留最新截图、历史即时移除，省 token 80%+（讲透宇宙/01-学/讲透Agent/实战案例-Open-AutoGLM手机Agent/ONBOARDING.md L237-L244）。
- **三平台平行实现全样本**：adb/hdc/xctest 三套目录结构完全相同，重复度 70-80%、无共同基类——抽 Protocol 还是容忍复制的真实案例（讲透宇宙/01-学/讲透Agent/实战案例-Open-AutoGLM手机Agent/ONBOARDING.md L246-L256）。
- **10 项已知代码质量问题清单**：全部带行号——低门槛贡献入口（讲透宇宙/01-学/讲透Agent/实战案例-Open-AutoGLM手机Agent/ONBOARDING.md L338-L349）。

## 2 · 关键机制
- **感知-动作循环**：终止=模型 finish(...) 或步数耗尽（max_steps=100），实现在 PhoneAgent._execute_step（agent.py:136-243）（讲透宇宙/01-学/讲透Agent/实战案例-Open-AutoGLM手机Agent/ONBOARDING.md L207-L215）。
- **AutoGLM 动作协议**：模型输出非 JSON/tool_call，而是 Python 函数调用风格字符串 `do(action="Tap", element=[500,300])`/`finish(message=...)`；坐标 [0-1000] 相对值跨设备复用；带 message 的 Tap 触发敏感确认，另有 confirmation/takeover 双回调供宿主接入 UI（README L92 为疑问句式）（讲透宇宙/01-学/讲透Agent/实战案例-Open-AutoGLM手机Agent/README.md L92）；iOS 多一层 WDA points 缩放（讲透宇宙/01-学/讲透Agent/实战案例-Open-AutoGLM手机Agent/ONBOARDING.md L217-L233、L27）。
- **安全解析**：parse_action（handler.py:332）用 ast.parse+literal_eval 转 dict 而非 eval（README 自问句未下结论）（讲透宇宙/01-学/讲透Agent/实战案例-Open-AutoGLM手机Agent/ONBOARDING.md L233、L76-L77；讲透宇宙/01-学/讲透Agent/实战案例-Open-AutoGLM手机Agent/README.md L90）。
- **流式响应实时分离**：ModelClient（client.py 290 行）流式中 marker 检测器实时分 thinking/action；响应带 3 项性能指标（讲透宇宙/01-学/讲透Agent/实战案例-Open-AutoGLM手机Agent/ONBOARDING.md L87-L92）。

## 3 · 已知问题与边界
- **iOS 不走 DeviceFactory**（架构债）：adb/hdc 经 DeviceFactory lazy-load，iOS 独立路径；改进=Protocol 统一三平台（docs/EXTENDING.md）（讲透宇宙/01-学/讲透Agent/实战案例-Open-AutoGLM手机Agent/ONBOARDING.md L256）。
- **SCALE_FACTOR=3 硬编码**（xctest/device.py:9）：1x/2x 设备坐标会算错（讲透宇宙/01-学/讲透Agent/实战案例-Open-AutoGLM手机Agent/ONBOARDING.md L342）。
- **setup.py 与杂项质量问题**：url 还是 yourusername 占位符；install_requires 漏 requests；black+ruff 冲突；agent_ios.py:222 重复打印 thinking；handler.py:345 debug print 残留；_send_keyevent 死代码；无 tests/ 目录（讲透宇宙/01-学/讲透Agent/实战案例-Open-AutoGLM手机Agent/ONBOARDING.md L339-L349）。
- **协议演进脱节（无害）**：prompt 要求 <think>/<answer> XML，但 parser 优先匹配裸 do(...)——过渡期双轨（讲透宇宙/01-学/讲透Agent/实战案例-Open-AutoGLM手机Agent/README.md L95）。
- **两代图谱口径差**：REPOS.tsv 载 191/449（深资产=讲透agent-projects/Open-AutoGLM），实战案例目录 README 载 83 节点/127 边/12 层/12 tour@86f5538（2026-08-11）——引言块采 REPOS.tsv，用图前先核仓内现状（讲透宇宙/01-学/讲透Agent/实战案例-Open-AutoGLM手机Agent/README.md L32）；DeepWiki 页数 INDEX 38 对仓表 39（讲透宇宙/05-侦/讲透Agent/zai-org_Open-AutoGLM/deepwiki/INDEX.md L4）。

## 4 · 去哪读
| 你要… | 读什么 |
|---|---|
| 上手全景 | 讲透宇宙/01-学/讲透Agent/实战案例-Open-AutoGLM手机Agent/ONBOARDING.md（12 层+12 步 tour） |
| 逐文件深读 | 同目录 ONBOARDING-DETAILS 深读册（73 文件×5 维度，120 锚全准） |
| 另一代深资产 | 讲透agent-projects/Open-AutoGLM/onboarding/ONBOARDING.md+同目录 explain/ 12 篇 |
| 总体架构/二次开发 | 仓内 docs/ARCHITECTURE.md（6 层视图+10 条勘误）、docs/EXTENDING.md |
| 部署换模型 | 仓内 docs/07-deployment.md（三路换模型；24GB+ VRAM） |
| 章节全貌 | 讲透宇宙/05-侦/讲透Agent/zai-org_Open-AutoGLM/deepwiki/INDEX.md（38 页） |
| 独立深研报告 | 讲透宇宙/03-查/讲透Open-AutoGLM/Open-AutoGLM_深度研究报告.md（双视角） |

## 5 · 口径
- ★／深度／图谱数／页数来源：`REPOS.tsv`（第 4／21／18-19／14 列）。深度档：A 深研（审计卡／模式卡／能力卡）· B 图谱 · C 知识层 · D 仅克隆。
- 深资产两代并存：清单第 3 列=讲透agent-projects/Open-AutoGLM/（图谱 191/449 所在）；本页锚均指实战案例-Open-AutoGLM手机Agent/（ONBOARDING 409 行+DETAILS 1044 行，全读）。读过的源件：实战案例 {README.md、ONBOARDING.md}+deepwiki/INDEX.md（头）+agent-projects/README.md。共 4 件。
- 锚的写法：`<路径> L起-止`；源件内嵌的仓内源码锚（如 `agent.py:136-243`）系原写手回源核实（120 锚全准），本页照抄未重验。转述声明：未重跑任何基准。

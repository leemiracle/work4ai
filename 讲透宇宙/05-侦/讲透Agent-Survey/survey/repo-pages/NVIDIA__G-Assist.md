# NVIDIA/G-Assist（仓一页）

> ★ 252 · 深度 B · 图谱 496 节点／639 边 · 知识层 34 页 · 克隆 shallow
> **一句话定位**：NVIDIA 实验性 RTX 本地 AI 助手的**扩展面生态仓**——本体（Inference Engine+Overlay，本地 SLM 跑 RTX GPU）闭源，本仓承载全部扩展：插件协议 V2 与三语言 SDK（Python/C++/Node.js）、15 个示例插件、无 GUI 的插件模拟器测试引擎、助手本体 RISE 接口的 C++/Python 绑定（onboarding/ONBOARDING.md L7-L12）。
> 数据截止 2026-12-09。本页是导航与转述，引用前回源件核对；锚的写法见文末「口径」。

## 1 · 为什么值得看
- **「本体闭源+扩展面开源」的架构样本**：插件侧（plugins/）与本体侧（api/，RISE=Runtime Inference System Engine 接口）分立，图谱 L04-L09 为插件侧、L02-L03 为本体侧、L10 是 Agent Skills 发布线（onboarding/ONBOARDING.md L12、L14）。
- **V2 协议三语言 SDK 复刻同一组不变量**（10MB 上限/1000ms ping/5000ms 心跳/30000ms 执行）——Python protocol.py:46、Node gassist-sdk.js:26、C++ gassist_sdk.hpp:58 是同一契约的三份语言面，**跨语言对照读最快**（onboarding/ONBOARDING.md L39）。
- **插件模拟器=开发闭环关键**：无 G-Assist、无 GUI 也能本地测插件——五种模式（INTERACTIVE/ONE_SHOT/PASSTHROUGH/AUTONOMOUS/BATCH），AUTONOMOUS 即 LLM judge 自治测试；validator 按九大类实测插件、每类 0-100 记分映射字母等级（onboarding/ONBOARDING.md L75）。
- **Sigstore 签名信任链**：skill.oms.sig 文件头即 application/vnd.dev.sigstore.bundle.v0.3+json，DSSE in-toto 载荷对技能文件逐件 sha256 签名，证书链主体 "NVIDIA Agent Skills Signing"（onboarding/ONBOARDING.md L77）。
- **17 条源码级甄别勘误**（LFS 存根、死链、双版本、拼写错误公共 API 等）（README.md L33-L51）。

## 2 · 关键机制
- **插件协议 V2**：JSON-RPC 2.0 over stdin/stdout，帧格式 4 字节大端长度前缀+UTF-8 JSON；V1→V2 质变=消息从「裸 JSON+`<<END>>` 分隔符」改长度前缀分帧、心跳从插件自建线程改引擎驱动 ping/pong（onboarding/ONBOARDING.md L37）。
- **Python SDK 参考实现**：Plugin.run() 主循环（plugin.py:202）分派 ping/initialize/execute/input/shutdown 五种请求；`@plugin.command` 注册命令、`plugin.stream()` 流式输出、`set_keep_session()` 进 passthrough 多轮对话（onboarding/ONBOARDING.md L41）。
- **插件生命周期五步**：发现（目录四件套）→manifest 声明（tags 是 SLM 意图匹配关键词）→拉起握手→libs/ 自动注入 Python path→tether 绑定（仅 7 个真实服务 manifest 带 tethered:true；**模拟器不消费 tether_config——给仓外 C++ 引擎读**）（onboarding/ONBOARDING.md L55-L59）。
- **RISE 藏在 nvapi.h 尾部**：全文件 25533 行，25311 行后是本仓扩展段——NV_RISE_CONTENT_TYPE 枚举 10 种内容类型、NvAPI_RegisterRiseCallback、NvAPI_RequestRise 三接口；Python 绑定是薄封装样本（wrapper.cpp→python_binding.dll→ctypes），仅 Windows（onboarding/ONBOARDING.md L45、L49）。
- **MCP 接入两条路**：mcp.py 实现 HTTP/SSE 与 stdio 双传输+Tools/Resources/Prompts 三能力，MCPPlugin+`@plugin.discoverer` 把现成 MCP server 工具自动发现为 G-Assist 函数；mcp-stdio-example 演示整条链（onboarding/ONBOARDING.md L41、L71）。
- **Agent Skills 双轨 evals**：CI 轨 evals.json 16 条+真机轨 evals-hardware.json 31 条（测硬件副作用），BENCHMARK.md:3 总判 PASS（onboarding/ONBOARDING.md L77）。

## 3 · 已知问题与边界
- **11 个 .exe 全是 Git LFS 指针存根**（真身 7.97MB）：clone 不带 LFS 时不可执行；背景材料称「9 个」，全仓实证 11/11（README.md L39；onboarding/ONBOARDING.md L89）。
- **llm_judge.py 全仓零命中**：engine.py:491/504 引用的 llm_judge 模块不存在——AUTONOMOUS 模式开箱即 ImportError（README.md L38）。
- **plugin-builder 不是可运行插件**：plugin.py 与 requirements.txt 均 0 字节占位，真资产是 .cursor/rules/RULE.md——「文档即脚手架」；README 声称的 .mdc 文件不存在（onboarding/ONBOARDING.md L90；README.md L40）。
- **template_plugin 是 V1 范式勿照抄**：文件头自述 `<<END>>` delimiter+自建心跳线程，manifest 无 protocol_version 字段——新插件一律 V2 SDK 并显式声明 "protocol_version": "2.0"（onboarding/ONBOARDING.md L71、L91）。
- **stdout 是协议通道**：插件里任何 print 都污染帧流，日志走文件或 stderr；config.json 放密钥必须加 .gitignore（onboarding/ONBOARDING.md L93-L94）。
- **口径与杂项坑**：示例数两口径——README 头「17 个示例插件」vs ONBOARDING「15 个示例共用 setup.bat」（onboarding/ONBOARDING.md L69）；官方插件清单死链（Corsair 目录不存在）；setup.py "2.0.0" 与 __init__.py "3.1.0" 双版本并存；spotify OAuth redirect 必须精确 `http://127.0.0.1:8888/callback`（localhost 拒收）（README.md L3、L41-L49）。

## 4 · 去哪读
| 你要… | 读什么 |
|---|---|
| 上手全景 | 讲透宇宙/05-侦/讲透NVIDIA/G-Assist/onboarding/ONBOARDING.md（8 节 54 锚+避坑七条） |
| 协议规范 | 仓内 plugins/PLUGIN_MIGRATION_GUIDE_V2.md（V1→V2 迁移即协议教材） |
| 参考实现 | 仓内 plugins/sdk/python/gassist_sdk/plugin.py（run 主循环+command 注册） |
| 测试引擎 | 同目录 explain/03-plugin-emulator.md |
| 示例解剖 | 同目录 explain/04-plugin-ecosystem.md（共性骨架+spotify OAuth 深案例） |
| 签名评测线 | 同目录 explain/05-skills-signing-eval.md |
| 本体侧 | 同目录 explain/01-rise-cpp-api.md（02 同系） |
| 勘误总账 | 同目录 README.md §甄别清单（17 条） |

## 5 · 口径
- ★／深度／图谱数／页数来源：`REPOS.tsv`（第 4／21／18-19／14 列）。深度档：A 深研（审计卡／模式卡／能力卡）· B 图谱 · C 知识层 · D 仅克隆。
- 本页读过的源件：讲透宇宙/05-侦/讲透NVIDIA/G-Assist/{README.md、onboarding/ONBOARDING.md}（全读；explain 篇名经 README 索引转述）。共 2 件。
- 锚的写法：`<路径> L起-止`；源件内嵌的仓内源码锚（如 `plugin.py:202`）系原写手逐锚核实（README 载所有锚均经源码验证），本页照抄未重验。转述声明：未重跑任何评测。

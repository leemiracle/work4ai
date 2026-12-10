# HKUDS/ViMax（仓一页）

> ★ 12878 · 深度 B · 图谱 509 节点／1058 边 · 知识层 66 页 · 克隆 full
> **一句话定位**：HKUDS（港大数据智能实验室，LightRAG 同门）开源的**智能体驱动端到端视频创作框架**（v1.2.0，arXiv 2606.07649）——自研 agent 循环编排 Idea2Video/Script2Video/Novel2Video 三条管线，把创意/剧本/长篇小说经「叙事规划→角色立绘→分镜→相机树→关键帧→镜头视频→拼接」变成成片；Ink TUI 与 Web 控制台双前端，渲染矩阵可插拔（Nano Banana/Veo/豆包 Seedance 等网关）+35 任务一致性基准（onboarding/ONBOARDING.md L7）。
> 数据截止 2026-12-09。本页是导航与转述，引用前回源件核对；锚的写法见文末「口径」。

## 1 · 为什么值得看
- **生成侧 agent 框架的完整工程样本**：50 轮工具循环+13 内置工具+压缩+会话持久化一应俱全——HKUDS 家族多检索侧（LightRAG/RAG-Anything），ViMax 是罕见生成侧，回答「如何从无到有造」（onboarding/ONBOARDING.md L14、L88）。
- **TS→Python 跨语言桥选 spawn+JSONL 而非 HTTP/RPC**：两个前端复用同一无头 CLI，进程边界即协议边界、零额外服务进程；fake-agent 替身让前端脱离 Python 独立开发（onboarding/ONBOARDING.md L53）。
- **可插拔渲染矩阵**：Protocol 鸭子类型契约+YAML class_path 动态加载——新增供应商只需写一个类+改一行配置，工厂自动按 RPM/RPD 装配限流器（onboarding/ONBOARDING.md L47、L54）。
- **一切落盘的生存设计**：产物/会话/轮次/tool_calls 遥测全部持久化，长渲染任务崩了可续跑——对分钟级外部调用链是生存必需（onboarding/ONBOARDING.md L57）。

## 2 · 关键机制
- **数据流六步**：vimax bash 分发器→TUI 的 cli.tsx 经环境变量链 spawn `main_agent.py --jsonl --stdin-repl`→AgentLoop「采样 assistant→执行工具→回填消息」多轮循环（上限 MAX_TOOL_PASSES=50，loop.py:17，采样前 token 预检压缩历史，事件以 JSONL 逐行打 stdout）→管线调用→渲染落地（产物落 .working_dir/<session>/ 断点续跑）→进度事件回流 TUI/Web 各自归约（onboarding/ONBOARDING.md L34-L39）。
- **渲染枢纽**：script2video_pipeline.py 全仓最重——角色/分镜/镜头分解/相机树规划+15 个异步渲染方法，是 idea 与 novel 两管线的共同终点；novel 管线两阶段（FAISS RAG 场景改写+全局角色合并）（onboarding/ONBOARDING.md L45）。
- **agent_runtime 细节**：run_shell 默认禁用（需 VIMAX_ENABLE_RUN_SHELL=1 且带危险命令黑名单）；session_index 以 fcntl.flock 排他锁+损坏先备份+os.replace 原子写保护会话；LLM 摘要失败降级本地启发式（onboarding/ONBOARDING.md L43）。
- **web 桥零依赖**：node:http 手写 13 个 /api/ 路由分支+SSE；config-store 读写 YAML 且 API key 永不回传（仅 has_api_key 布尔）（onboarding/ONBOARDING.md L49）。
- **PEP 562 惰性导出**（模块级 __getattr__）：避免 import 包即拉起 langchain/faiss 重依赖（onboarding/ONBOARDING.md L55）。

## 3 · 已知问题与边界
- **ScriptEnhancer 是死代码候选**：全仓 grep 唯一引用是它自己——不在 barrel 导出、无 pipeline/test 消费，读架构时跳过；ScriptPlanner 也仅被测试引用（onboarding/ONBOARDING.md L61）。
- **shadowing 死 import 群**：8 个 agent 文件 `from utils.robust_json_parser import TrailingCommaTolerantPydanticOutputParser as PydanticOutputParser`——IDE 跳转会带你到 LangChain 同名类，实际是本地尾随逗号容错版；改解析行为别改错文件（onboarding/ONBOARDING.md L62）。
- **example 配置陷阱（跑不起来头号原因）**：configs/agent.example.yaml 必须复制为 agent.local.yaml 才被读取，环境变量优先于文件值（onboarding/ONBOARDING.md L63）。
- **命名分裂**：pyproject 发行名是 autolongvideogeneration，与仓名 ViMax 不一致；要求 Python>=3.12；README_ZH 动态段 2 条 vs 英文 News 7 条——查演进以英文版为准（onboarding/ONBOARDING.md L64-L65）。
- **novel 管线未复用 LightRAG**：只内嵌 FAISS+CacheBackedEmbeddings 轻量检索——「单仓自治、依赖最小」对「复用家族基建」的明确取舍（onboarding/ONBOARDING.md L88）。
- **DeepWiki 页数两口径**：INDEX 头「结构 65 页」，REPOS.tsv dw_pages=66，引言块采后者。

## 4 · 去哪读
| 你要… | 读什么 |
|---|---|
| 上手全景 | 讲透宇宙/05-侦/讲透HKUDS/ViMax/onboarding/ONBOARDING.md（8 节，14 层堆栈+16 步 tour 前 6 步上手路径） |
| 主循环 | 仓内 agent_runtime/loop.py（从 MAX_TOOL_PASSES=50 往下读，build_runtime 是装配总入口） |
| 渲染枢纽 | 仓内 pipelines/script2video_pipeline.py（全仓最重） |
| 家族定位 | 同 ONBOARDING §8（与 LightRAG/RAG-Anything/CLI-Anything 对照） |
| 章节全貌 | 同目录 deepwiki/INDEX.md（3.4 Camera Tree/4 Pipelines/5 Agents 分群） |
| 一致性基准 | 仓内 vimax_benchmark/（35 任务=12 单主体跨场景+12 固定场所+11 多主体交互） |

## 5 · 口径
- ★／深度／图谱数／页数来源：`REPOS.tsv`（第 4／21／18-19／14 列）。深度档：A 深研（审计卡／模式卡／能力卡）· B 图谱 · C 知识层 · D 仅克隆。
- 本页读过的源件：讲透宇宙/05-侦/讲透HKUDS/ViMax/{onboarding/ONBOARDING.md（全读）、deepwiki/INDEX.md（头 30 行）}（该深资产目录无 README.md，故未读）。共 2 件。
- 锚的写法：`<路径> L起-止`；源件内嵌的仓内源码锚（如 `loop.py:17`）系原写手从源码核实（2026-11），本页照抄未重验。转述声明：未重跑任何基准。

# hermes-agent 技能候选（自评 9/10 直列）

> 用户令：单仓完成即写技能候选节，自评 9/10 的模式直接列。CAPABILITY.md 是五类 23 条底账，本文件只列可落地为 skill 的完整配方。

## 9/10 直列

### 1. LLM 多供应商容错骨架两件套：402 降级缓存 + 401 恢复阶梯（源自 a3+a4）
- **完整配方**：
  - **402 侧**：辅助任务共用一条降级链（主 provider→聚合器→自定义端点→原生 SDK→api-key 家族）；`_is_payment_error()` 按**语义**归类（HTTP 402 直判 + 429/404/None body 里扫 "credits"/"insufficient funds"/"can only afford"/"billing" 关键词——供应商会把 402 包进 429）；观察到付款错误→provider 进不健康缓存 TTL 10 分钟（`_AUX_UNHEALTHY_TTL_SECONDS=600`），长会话不再烧 doomed RTT。
  - **401 侧**：恢复阶梯四步（①盘上 token 变了吗→捡外部刷新②SDK 能原地刷新吗→让调用方重试③④...）+ pending future 按 failed_token 去重（N 并发 401 只触发一次恢复）；四步全败返回 `needs_reauth: True` 终态信号+熔断计数，**让模型停止幻觉手动刷新动作**。
- **为什么 9/10**：任何多 provider LLM 应用（agent 平台/聚合网关/爬虫）都要这两件；hermes 给了带事故注释的完整实现（"dozens of doomed 402s"、"stops hallucinating manual refresh"），关键词全家桶与 thundering-herd 保护是最难得的细节。
- **落点**：新 skill `llm-provider-failover`（或并入 deepseek-agent-design 的容错节）；锚证 auxiliary_client.py:2120-2260 + mcp_oauth_manager.py:506-570 + mcp_tool.py:2049-2059。

### 2. Python AST 全深度 import 重扫配方（源自 c1+e1）
- **完整配方**：单遍脚本——`ast.parse` 后取 `tree.body` 顶层 Import/ImportFrom 计顶层；`ast.walk` 遍历所有 FunctionDef/AsyncFunctionDef，在其子树内收集 import 计函数级（报两个口径：出现次数+唯一目标）；项目内判定用顶层模块名集合+相对导入 level>0；输出每文件"顶层 N/函数级 M 次（唯一 K）"三列。分发中枢识别判据=顶层项目内 0 条+函数级 ≥10 唯一。
- **为什么 9/10**：understand 流水线每个 Python 仓都踩（hermes 现场：mcp_tool 顶层项目内 0/函数级 13 唯一、gateway/run.py 334 次、main.py 321 次）；一行 `python3 -c` 即可跑，是流水线依赖面还原的决定性步。
- **落点**：固化进 pipeline-bin/understand/（对齐 rust_use_rescan.py 先例，命名 py_lazy_import_rescan.py）+ DISPATCH-TEMPLATE Python 特例条款。

### 3. 持久层防 LLM 捏造：硬阻断+软告警双级（源自 d3）
- **完整配方**：agent 声称的产出（created_cards 列表）在**主写入事务前**核验——逐 id 查存在性+创建者归属；幻影项→独立小事务落审计事件（completion_blocked_hallucination，带 phantom/verified/summary_preview）→抛专用异常阻断完成；异常继承 ValueError 挂进既有"可恢复用户错误"处理链；第二级 advisory 扫描（summary/result 散文里不解析的 t_xxx 引用）只记 suspected_hallucinated_references 事件永不阻断。
- **为什么 9/10**：LLM agent 写数据库是 2026 年通用场景，"持久层自防"（不信 agent 自述、以库内事实为准）是独特且完整的范式——双级设计（硬阻断管声称、软告警管引用）+审计可追溯+异常兼容三件齐活；工具侧消费见 kanban_tools.py:479。
- **落点**：新 skill 条目或并入 agent-development（数据库写入防幻觉节）；锚证 kanban_db.py:3058-3145。

### 4. 模块级副作用×事件循环=冻结炸弹（源自 d1）
- **完整配方**：审计规则——任何"import 时做 I/O 等待"的模块级副作用（发现/探测/网络），只要存在"asyncio 循环内惰性 import 该模块"的路径就是炸弹（本例 future.result(timeout=120) 冻 Discord 心跳 120s）；修法=副作用撤出模块级，每个入口点在启动阶段显式调用并按形态选三态：有事件循环→run_in_executor/to_thread、无循环→inline。
- **为什么 9/10**：一句话可执行、违反即生产事故、适用一切 asyncio 服务（MCP server/机器人/webhook）；hermes 用 #16856 注释块完整记录了事故与四入口修法，是现成教材。
- **落点**：harness-engineering 或新 asyncio 工程红线清单；锚证 model_tools.py:182-193 + gateway/run.py:18784-18789。

### 5. 懒发现注册表+last-writer-wins 插件覆盖（源自 a1+b2+b3）
- **完整配方**：注册表三件套——①懒触发（首次 get/list 才扫描，`_discovered` 单次旗标）②三步发现序（内置→用户目录→legacy 单文件，后写覆盖先写）③覆盖语义保护（exclusive/model-provider 类只登记 manifest 不 import，防二次 import 造双实例破坏覆盖）；配套宽容设计=漏写 kind 时 8KB 源码前缀扫描自动纠偏。
- **为什么 9/10**：插件化系统的核心骨架，"用户目录零配置覆盖内置"是所有工具平台（skill/主题/供应商/后端）通用的杀手特性；hermes 的 kind 五分法+管辖权划分注释是完整决策树。
- **落点**：并入 mcp-builder 或 agent-development 的插件系统设计节；锚证 providers/__init__.py:140-166 + plugins.py:230/1143-1150/1317-1347。

### 6. 巨型文件代表节点收口法（源自 c3）
- **完整配方**：知识图谱/代码摘要的预算分配——巨型类收口为 1 个 class 节点，summary 承载全量口径（"193 方法/4072 行：会话循环、工具执行、…"）；文件级节点+顶层类+3-4 个代表函数（挑有独立语义的：入口 main/策略函数），方法级细节沉 summary；判据=节点数/行数比低于 1:500 时靠 summary 补位而非加节点。
- **为什么 9/10**：understand 流水线大仓吞吐的决定性策略（4616 行→7 节点 vs 逐方法建节点 token 爆炸）；一切有预算的代码摘要（onboarding/explain/RAG 索引）通用。
- **落点**：并入 c1 的流水线资产或 DISPATCH-TEMPLATE 分片策略节；锚证=图谱 run_agent.py 7 节点现场枚举。

## 8/10 观察（未达直列，留档）

- **mtime 信任信号**（a7）：prompt-injection 防御的零成本侧信道，设计漂亮但依赖"agent 产出即时发送"的行为假设，泛化前需要威胁模型佐证。
- **弃用留壳+隐藏逃生舱**（d2）：配方完整（迁移提示+--force 不进 help+竞态说明），但主体是产品决策不是技术配方，并入 harness-engineering 弃用节更合适。
- **provider 兼容四侧修复 checklist**（d4）：DeepSeek V4 案例典型（请求构造/响应回放/元数据/降级链），但单案例归纳，需第二个 provider 适配轮验证四侧完备性。
- **退出码语义协议**（a5 exit 126 + a6 exit 125）：s6 与 bash cd 双实证同思想（退出码当协议省掉状态管理），但散在两处且场景特定，先做武器库条目观察复现。

## 汇报线

六条 9/10 候选已列完整配方与落点（两条新 skill 建议线：llm-provider-failover、持久层防捏造；两条 pipeline-bin 固化线：py_lazy_import_rescan.py、代表节点收口策略；两条并入现有 skill 线）。CAPABILITY.md 是五类 23 条底账（a7/b4/c3/d4/e5），锚证全部现场重核。

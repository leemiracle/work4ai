# 讲透 openai_swarm

> OpenAI Swarm（教育向极简多 agent 编排框架）知识库。A 层清库队列产物（2026-11-20，kylin-fusion-search 会话认领，a-tier-queue DOING→DONE）。

## 全链状态

| 阶段 | 状态 |
|---|---|
| understand 图谱 | ✅ 194 节点 / 357 边 / 8 层 / 9 步 tour，双 validator 0 issues 0 warnings，fingerprints 82 文件基线@6af0b4ca（图谱在仓内 `.understand-anything/knowledge-graph.json`） |
| ONBOARDING | ✅ 13308 不计空格字符 8 节 58 唯一锚（主会话独立抽验 14/14；115 处锚引用全界内）`onboarding/ONBOARDING.md` |
| explain | ✅ 6 篇微仓口径合计 **23901 字符 / 239 锚**（终验 0 真坏：初报 3 坏全为抽验器消歧假阳，直查行内容逐字吻合）`explain/` |

## 仓库一句话

OpenAI 官方教育框架：**~420 行核心**（`swarm/core.py` Swarm.run() 对话循环+handoff 机制+context_variables 反射注入）+ **52 个示例 agent**（basic 入门→airline 三层五 Agent 全流程→support_bot Qdrant RAG→customer_service_streaming 双引擎沙盒）+ mock_client 零 API 测试床。README 已挂"被 OpenAI Agents SDK 取代"横幅，但 handoff=函数返回 Agent 实例的设计仍是多 agent 教学的经典范本。

## 勘误与甄别清单（源码级实证，15 条精选）

1. **判分器缺括号恒 False bug**：`examples/customer_service_streaming/src/evals/eval_function.py:61` `n.lower == ground_truth.lower()`（bound method 比较，评测恒失败）；同文件 `:46` 钉死 gpt-4-turbo-preview。
2. **断链示例**：`examples/personal_shopper/main.py:6` `from swarm.agents import ...`——`swarm/agents.py` 仓内不存在，运行必 ImportError（对旧版内部 API 的代差）；`:97/:106` `Agent(description=...)` 字段不存在被 pydantic extra=ignore 静默丢弃（本机 2.13.4 实测）。
3. **双 Swarm 撞名不同物**：框架 `swarm/core.py:26`（agent 对话循环）vs 示例 `src/swarm/swarm.py:11`（任务调度门面）。
4. **端口三重不匹配**：support_bot `docker-compose.yaml:7` 映射 6335:6335，但 QdrantClient 默认 6333、镜像监听 6333——按此 compose 启动必连不上（对照 streaming 版 ：7-8 正确 6333/6334）。
5. **死依赖**：`setup.cfg:14-21` numpy/requests/tqdm 全仓零 import（examples/dev 依赖混入 install_requires）。
6. **airline 实为三层五 Agent 非"三 agent"**：triage→flight_modification→(cancel/change)+lost_baggage 旁支；refund 是 cancel 的工具非独立 agent。
7. **STARTER_PROMPT 三重定义**（routines/prompts.py+两 policies.py），星号导入后显式 import 覆盖，最终生效 routines 版；Fly→Flight 文案漂移。
8. **run_and_stream 流式 sender bug**：`core.py:158` 用初始 agent 而非 active_agent 标注 sender（handoff 后失真）。
9. **function_to_json 死分支**：`util.py:62-67` `except KeyError` 不可达。
10. **mock_client 双坑**：模块级尾段 import 即执行假调用（`mock_client.py:67-96`）+ `:90/:96` role='agent' 注释与实际 assistant 不符。
11. **streaming 沙盒半成品群**：Engine 基类构造器丢 tasks 参数、AssistantsEngine 只 create 不 update、`--engine` 死参数、LOCAL_PLANNER_PROMPT few-shot 自身畸形 JSON、双引擎+validator 经 importlib 动态加载。
12. **eval_utils.py:95 双 return 死代码**；`customer_service/_lite` 幽灵目录（只剩 logs）。
13. **prep_data.py 近拷贝演化**：support_bot 版（gpt-4o+幂等 delete/create）更新于 streaming 版（GPT_MODEL='gpt-4' 死变量）；两示例 76 篇文章 data 完全一致。
14. **types.py re-export openai 三符号**（scanner exports 未列，languageNotes 补记）。
15. pre-commit rev 钉死不可变 SHA（commit 6af0b4c 主题）；README "scripy" 笔误；`airline README eval/` 实为 `evals/`。

## 语言盲区钉版（Python 微仓）

- imports 对账三批 1:1 零差异（scanner Python 侧可靠，与 Gymnasium 轮一致）
- 同名双类型节点（file:与config:并存 3 处）合法；batch-1 超 60 节点自动拆 part
- examples 运行期数据（eval_cases/*.json 会话历史）按 .understandignore 裁剪，引用不发边

## 工程坑钉版（本仓一条）

- **产物路径以 inventory col9 为权威**：`讲透宇宙/01-学/讲透Agent/讲透AgentEco/openai_swarm`（下划线命名）——work4ai 重组后新落盘必须查 col9，勿直觉建目录（本会话曾误建 讲透A层/ 已撤）

# 05 · support_bot——Qdrant RAG 客服示例与它的基建暗雷

## 角色定位

`examples/support_bot/` 是框架的 RAG 门面：OpenAI 帮助中心 76 篇文章灌进 Qdrant 向量库，两个 agent 分工——UI 门面接客、Help Center 专家检索作答。目录三件套齐全：`main.py`（运行体）、`prep_data.py`（入库管线）、`docker-compose.yaml`（起 Qdrant）+ Makefile 串流程。它是"最小可用 RAG 客服"的教学样板，也是全仓基建 bug 密度最高的角落——端口映射、幂等入库、双胞胎文件，每个都能单独讲一课。图谱层摘要称"三 agent"，源码口径**两 agent**（README 亦写 "two main agents"）：`user_interface_agent` 与 `help_center_agent`（`examples/support_bot/main.py:82-92`）。

## 内部结构

`main.py` 顶部即建连接：`QdrantClient(host="localhost")`（`examples/support_bot/main.py:11`，不传 port 走默认 6333）、embedding 模型 `text-embedding-3-large`（`examples/support_bot/main.py:14`）、集合名 `help_center`（`examples/support_bot/main.py:17`）。检索链三跳：`query_qdrant`（`examples/support_bot/main.py:20-37`）把问题打成向量，以命名向量元组 `query_vector=(vector_name, embedded_query)` 搜 Qdrant top-5；`query_docs`（`examples/support_bot/main.py:40-63`）取**第一条**命中拼成 "Title+Content" 返回 dict；`send_email`/`submit_ticket`（`examples/support_bot/main.py:66-74`）是纯字符串 mock。agent 侧 `transfer_to_help_center`（`examples/support_bot/main.py:77-79`）是唯一 handoff 口；UI agent 只挂这一个 transfer 函数（`examples/support_bot/main.py:85`），三个业务工具全在 help_center（`examples/support_bot/main.py:91`）。入口 `run_demo_loop(user_interface_agent)`（`examples/support_bot/main.py:95`）。

## 外部连接

双胞胎变体：`examples/support_bot/customer_service.py` 是同功能早期版——顶部留着 `# TODO: Make this work`（`examples/support_bot/customer_service.py:20`），UI agent **直挂**三个业务工具（`examples/support_bot/customer_service.py:80`）、transfer 函数定义在 agent 之后靠 `functions.append` 补挂（`examples/support_bot/customer_service.py:95`）；main.py 版把业务工具收归专家、UI 只留路由——职责划分更纯粹的演进形态。纵向近拷贝：与 `examples/customer_service_streaming/` 共享同一套形态——两仓 data 目录各 76 篇文章**完全一致**、prep_data 同构、compose 同镜像。上游残迹：`examples/customer_service/` 与 `examples/customer_service_lite/` 只剩 logs/，代码已被上游删掉。运行时依赖框架 handoff 原语与 `run_demo_loop`（`swarm/repl/repl.py:60`）。

## 数据流

入库流（一次性）：`prep_data.py` 读 `data/*.json`（`examples/support_bot/prep_data.py:13`，cwd 敏感）→ 逐篇调 embedding（`examples/support_bot/prep_data.py:34`）→ 查旧集合、存在则删（`examples/support_bot/prep_data.py:52-53`）→ `create_collection` 建命名向量 "article"、COSINE、维度取 `len(articles[0]["embedding"])` 动态对齐（`examples/support_bot/prep_data.py:56-64`）→ DataFrame `iterrows` 逐条 upsert（`examples/support_bot/prep_data.py:68-80`）。查询流（每问）：用户消息 → UI agent 判题 → `transfer_to_help_center` → help_center 调 `query_docs` → OpenAI embeddings → Qdrant search → top-1 文本以 dict 返回 → 走 `str()` 分支回模型（`swarm/core.py:83`）→ 专家组织答复。两条流以向量库为枢纽，框架只管"谁在什么时机拿什么工具"。

## 设计决策

1. **compose 端口三重不匹配**：`examples/support_bot/docker-compose.yaml:7` 映射 `"6335:6335"`，但消费方 `QdrantClient(host="localhost")` 不传 port 走默认 **6333**（`examples/support_bot/main.py:11`，prep 同款 `examples/support_bot/prep_data.py:40`），qdrant 镜像默认也监听 **6333**——宿主侧找 6333、容器侧听 6333、映射却在 6335 两侧皆无人使用/监听。按此 compose 起库，prep/run 都连不上；对照 `examples/customer_service_streaming/docker-compose.yaml:7-8` 正确映射 6333:6333+6334:6334——疑为 6333 手滑成 6335 的复制演化事故。
2. **prep_data 近拷贝演化**：streaming 版是旧形态——`GPT_MODEL='gpt-4'` 声明未用死变量（`examples/customer_service_streaming/prep_data.py:6`）+ `recreate_collection` 一步重建（`examples/customer_service_streaming/prep_data.py:54`）；support_bot 版是更新形态——`GPT_MODEL="gpt-4o"`（`examples/support_bot/prep_data.py:10`）同样死变量（管线只碰 embedding 模型，聊天模型变量是拷贝残留）+ get→delete→create 三步幂等。注意按 qdrant-client 语义 `get_collection` 对不存在的集合是抛异常而非返回假值，`examples/support_bot/prep_data.py:52` 的存在性探测在空库首跑会中断——幂等步自带首跑坑。
3. **notebook 残迹**：`vector_size` 裸表达式行（`examples/support_bot/prep_data.py:46`）与 `article_df.head()`（`examples/support_bot/prep_data.py:49`）在脚本里毫无作用——Jupyter 拷贝出仓没删的指纹。
4. **检索 top-5 只用 top-1**（`examples/support_bot/main.py:43` 取 `top_k=5`，`examples/support_bot/main.py:54` 只消费 `output[0]`）：教学取舍——多检索少喂入，省 prompt 但浪费召回。
5. **门面纯净度即架构演进方向**：customer_service.py 的"UI 直挂工具"使门面与专家职责交叠；main.py 收敛为"UI 只路由"后，handoff 图才是唯一控制流——triage_agent/airline 也收敛到同一形态。

## 新人提示

跑通清单：`make install` → **先把 compose 的 6335 改成 6333** → `docker-compose up -d` → `make prep`（须在 `examples/support_bot` 目录）→ `make run`。排障顺序：连不上库先查端口三重不匹配（设计决策 1），再查 collection 是否已建。想扩多知识域：照 help_center 加 agent + 集合，把新 transfer 函数挂到 UI agent——门面模式保证只改一处。别学 `customer_service.py` 的后置 `functions.append`（`examples/support_bot/customer_service.py:95`），定义期挂全工具可读性更好。

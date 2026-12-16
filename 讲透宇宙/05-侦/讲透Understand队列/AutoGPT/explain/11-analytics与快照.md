# 11 · analytics 与快照：Looker 视图工厂与 snapshot 考古

## 一、角色定位：数据出口与测试基线

本篇合并读图谱 L13"分析报表视图"（28 节点 / 14 个 file 节点，恰为 14 个 SQL）与 L12 的 snapshot 半区。`autogpt_platform/analytics/queries/` 的 14 份 SQL 是**以代码形态管理的 BI 资产**：每份文件头自带 Looker source alias 与图表计数（脚本正则汇总实测 **58 张图**），由 `backend/scripts/generate_views.py`（247 行）程序化灌成 Postgres 视图。`backend/snapshots/`（57 个文件，ls 实测）则是 pytest-snapshot 的响应基线库——一个"分析出口+测试基线"双主题层，恰好是 L12"数据库迁移与快照"（251 节点，06 篇已述迁移侧）的另一半。

## 二、内部结构：14 视图与程序化注册

**generate_views.py 是"文件即视图"的注册器**：`load_views` 按字母序 glob `analytics/queries/*.sql`（`generate_views.py:155-177`），`build_view_sql` 把查询体包成 `CREATE OR REPLACE VIEW analytics.<name> WITH (security_invoker = false) AS ...`（`:148-152`）——重跑安全（`:43` 自述 Safe to re-run）。一次性 `SETUP_SQL`（`:59-86`）建 schema、建 `analytics_readonly NOLOGIN` 角色、授 SELECT；`security_invoker = false` 是**安全设计核心**（`:79-81`/`:150-151` 双处注释）：视图以 owner（postgres）身份执行，只读角色仅需 analytics schema 权限，永不直接触达 platform/auth 原始表。凭据探测三级：`--db-url` → `DATABASE_URL` → .env 的 DB_* 五变量手写解析器（`:89-115`）。CLI 双入口 `analytics-setup`/`analytics-views`（poetry script），views 模式支持 `--only` 按名过滤（`:203`）并在末尾追加一次 GRANT 刷新（`:221-223`）。

**14 视图三族**（文件名即视图名）：执行族 `graph_execution`（alias **ds16，21 图**——单个视图撑了三分之一强的图表，头注 `queries/graph_execution.sql:1-4`）、`node_block_execution`（ds14，11 图）、`user_block_spending`（ds6，5 图）；留存族 7 份（`retention_login_weekly` ds83/`retention_login_daily` ds112/`retention_execution_daily` ds111/`retention_execution_weekly` ds92/`retention_login_onboarded_weekly` ds101/`retention_agent` ds35 等）；漏斗与活动族 `user_onboarding`（ds68，3 图）/`user_onboarding_funnel`（ds74）/`user_onboarding_integration`（ds75）/`auth_activities`（ds49）/`users_activities`（ds56，5 图）。

**两份代表作的 SQL 内功**：`graph_execution.sql` 头注 46 行写清语义——unpack JSONB stats 列为数值列、把"credits 不足导致的失败"重分类为 `NO_CREDITS` 状态、错误信息洗掉 ID/URL 以便安全分组、滚动 90 天窗口（`graph_execution.sql:5-38`）。`retention_login_weekly.sql`（103 行）是同期群留存的完整实现：以 `auth.sessions` 首登周分组，`generate_series` + `CROSS JOIN LATERAL` 造"同期群×生命周期周"网格（`:86-89`），同时输出**有界留存率**（恰在第 k 周活跃）与**无界留存率**（第 k 周及以后曾活跃，`:73-78`），周数封顶到同期群实际年龄避免未来数据点（`:80-85`），`max_weeks=12` 参数化（`:48`）——BI 建模教学级样本。

## 三、外部连接：Looker/PostHog/Supabase MCP 三方共读

`generate_views.py:44-45` 自述消费矩阵：**Looker、PostHog Data Warehouse、Supabase MCP 全部从 analytics.* 视图读数，原始表零暴露**——一个视图层同时服务三个外部工具，这就是"文件即视图+程序化注册"的回报：改分析口径改 SQL 文件进 git，一条 `poetry run analytics-views` 全环境刷新。只读角色默认 NOLOGIN，要外接时 `ALTER ROLE analytics_readonly WITH LOGIN PASSWORD ...`（`:21-26`）。

## 四、数据流与快照考古

**snapshot 家族的"sub 双家族歧义"**：名为 `sub` 的快照（177 字节）内容是 WebSocket 订阅响应——`{"method": "subscribe_graph_execution", ...}`，消费方 `backend/api/ws_api_test.py:118`；而 `sub_success`（1017 字节）与 `sub_pagination`（133 字节）是**商店代理订阅**（store subscription）响应，消费方 `backend/api/features/store/routes_test.py:577/:605`。同前缀两语义：一个是执行事件流订阅、一个是 marketplace 订阅——搜代码时 `grep sub` 会两族齐出，必须带消费文件定位。`unsub`（163 字节）属 WS 族（`ws_api_test.py:165`）。

**孤儿快照现场盘点（任务书口径 4，实测 13）**：把 57 个快照名与全部 `*_test.py`/conftest 源做字符串对账（脚本实测），**13 个零引用**：`log_anlyt_cplx`/`log_anlyt_ok`/`log_metric_ok`/`log_metric_vals` 四个缩写名家族 + `adm_add_cred_ok` + `analytics_metric_{zero,tiny,negative,large,integer,float_precision}_value` 六连 + `analytics_log_metric_{success_improved,various_values}` 二连。git 考古定代：4 个 `log_*` 与 `adm_add_cred_ok` 同生于 a3d082a5f（2025-06-06，#10039"snapshot test responses"——快照体系创始提交，**出生即孤儿**，疑为测试重命名后基线未删）；8 个 analytics 系生于 2f12e8d73（2025-06-26，#10215），而现存 `analytics_test.py:68` 引用的是 `analytics_log_metric_success`——测试改名后旧基线留尸。清理这 13 个文件不影响任何测试。

## 五、设计决策与批判

**"SQL 文件进 git + 程序化注册"** 对比 Looker LookML/DBT 等重型方案是刻意轻量：无新依赖、无编排引擎，代价是无依赖图与测试——视图引用底层表改名会在执行期才爆。**security_invoker=false 的权限模型**优雅但有前提：视图 owner 必须永远 postgres；一旦 `analytics-views` 用其他高权限账号执行，权限语义随之漂移（`:150-152` 注释只提示了一半风险）。**留存双口径**（bounded/unbounded）诚实反映了"留存率"一词的歧义，报表消费者不再各说各话。快照侧批判：pytest-snapshot 的"名字即文件"机制没有死引用检测，孤儿基线只能靠全仓对账；`sub` 这种三字母名在 57 文件池里可读性已到下限——新快照起名应带上下文前缀（如 `ws_sub`/`store_sub`）。

## 六、新人提示

- 加分析口径的标准路径：`analytics/queries/` 新增 SQL（头注写 alias/图表数/窗口）→ `poetry run analytics-views --only <name>` → Looker 侧 dsNN 挂接；别手写 DDL。
- 排查"图表数字不对"先看 SQL 头注的窗口说明（graph_execution 只看 90 天）再查数据。
- 删快照前跑一遍全名对账（本篇脚本口径），13 个已核实孤儿可直接删；新增快照名避开裸 `sub` 式短名。
- `analytics-views --dry-run` 先看 SQL 再落库（`generate_views.py:209-213`）；外接工具前记得给 readonly 角色开 LOGIN。
- retention 双口径引用时注明 bounded/unbounded，二者在长尾相差数倍（`retention_login_weekly.sql:8-11` 的定义注释是权威）。

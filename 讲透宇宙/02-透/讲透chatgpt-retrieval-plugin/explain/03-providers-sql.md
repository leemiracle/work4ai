# 03 · SQL/pgvector 家族：三级继承与两种客户端哲学

## 角色定位

`datastore/providers/` 里的 PostgreSQL 血统四件套——`pgvector_datastore.py`（181 行基座）、`postgres_datastore.py`（132 行）、`supabase_datastore.py`（95 行）、`analyticdb_datastore.py`（312 行）。它们示范了本仓最深的复用：**把「向量检索用 SQL 存储」这件事拆成『协议（pgvector 扩展）』与『连接方式（驱动）』两个正交轴**，前者收敛进基座，后者留给子类换插。

## 内部结构

- **PGClient 抽象**（`pgvector_datastore.py:24` 起）：五个抽象方法 `upsert/rpc/delete_like/delete_in/delete_by_filters`——把「能对一张 pg 表做什么」定义为最小接口。注意 `rpc`：向量检索不走 ORM，而是调用数据库内存储过程。
- **PgVectorDataStore 基座**（L57 起）：`__init__` 只做 `self.client = self.create_db_client()`（L60-61），`create_db_client` 是抽象工厂方法（L64-77）——子类的全部差异被压缩成「返回哪个客户端」。`_upsert` 把 chunk 展平成 json dict（L83-90，id/content/embedding/document_id/source/.../url/author）；`_query` 组装 `in_embedding/in_document_ids/in_start_date/in_end_date/in_filter` 参数调 `rpc("match_page_sections", params)`（L106-135，核心在 L130）——**相似度计算发生在数据库内**，Python 侧零向量运算。
- **PostgresClient**（`postgres_datastore.py`）：psycopg2 直连实现，原生 SQL upsert、`callproc` 调存储过程。
- **SupabaseClient**（`supabase_datastore.py:28` 起）：supabase-py 的 REST 链式 builder——`.table(t).upsert(json).execute()`、`.delete().like(column, pattern)`、六维过滤逐条 `.eq/.gte/.lte` 链上（L58-95）。`created_at` 要手动 isoformat（L38-39）。
- **AnalyticDBDataStore**：阿里云 PG 系但不走基座，自带建表/建索引/九方法的完整实现（312 行）。

## 外部连接

环境变量三态：supabase 要求 `SUPABASE_URL` + anon/service role key 二选一（`supabase_datastore.py:10-19` 的 assert 直接告诉你缺什么）；**service role key 可绕过 Row Level Security**（L13-14 注释明示）——用它就等于把 RLS 当摆设。postgres 走标准 PG 连接串。表结构由 `examples/providers/supabase/migrations/20230414142107_init_pg_vector.sql` 定义：documents 表（vector 列 + document_id/source/source_id/author/created_at）与五个 btree/brin 索引；`match_page_sections` 函数即迁移配套。docs/providers/postgres/setup.md 记录了手工执行迁移的步骤。

## 数据流

写：chunks dict → 逐 chunk 转 json → PGClient.upsert（psycopg2 拼 SQL / supabase REST POST）。读：QueryWithEmbedding → 六维参数 → `match_page_sections(embedding<=>query, ...)` 数据库内余弦近邻 → 行转 DocumentChunkWithScore（embedding 字段刻意不回传，L136-137 的 TODO 注释）。删：delete_like 按 `document_id%` 模式批量清（幂等删旧的落点）、delete_in 按 chunk id、delete_by_filters 按六维。

## 设计决策

1. **存储过程承载检索**：向量运算下推到库内（pgvector 的 `<=>` 算子），Python 进程不拉全量向量——这是 SQL 系对向量原生引擎的正确应答。
2. **抽象工厂方法而非接口注入**：95 行的 supabase 文件证明「换客户端」确实被压成了两个类定义。
3. **两客户端语义对照靠同构测试**：postgres 与 supabase 的 13 个测试用例逐字对应，任何一边语义漂移都会在对方面前现形。
4. **analyticdb 独立实现**：同样 PG 血统却不复用基座——云厂商自定义索引 DDL 差异大到复用不划算，是「过度抽象」的反向注脚。
5. 日期以 isoformat 字符串过 REST、以 datetime 过驱动，两套序列化并存是 supabase 分支多出来的心智负担。

## 新人提示

跑通此族最小路径：docker 起 pgvector → 执行 supabase 迁移里的建表+函数 → `DATASTORE=postgres`。查「为什么查不到」先看 embedding 维度是否与建表一致（默认 256 来自 `.env.example`）。想加第四个 PG 云？继承 PgVectorDataStore 只写 create_db_client 一个方法，参考 zilliz 的 68 行先例；但索引 DDL 特殊时就学 analyticdb 自立门户。

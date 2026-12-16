# 02 · datastore 抽象与工厂：15 路后端的公共骨架

## 角色定位

`datastore/datastore.py`（87 行）+ `datastore/factory.py`（82 行）构成全仓的「接线盘」：前者用模板方法把所有后端共享的编排逻辑（幂等删旧、嵌入注水）收敛到父类，后者把「用哪个库」的决策压缩成一次环境变量查表。16 个 provider 文件的差异全部被压进 `_upsert/_query/delete` 三个抽象方法——新增后端的最小实现清单就是这三个函数。

## 内部结构

**DataStore ABC**（`datastore/datastore.py:17`）三个公共入口：

- `upsert`（L18-42）：模板方法教科书。先 `asyncio.gather` 对每个带 id 的 Document 按 `DocumentMetadataFilter(document_id=...)` 并发调 `self.delete`（L26-38）——「先删后插」让重复 upsert 天然幂等，不依赖各库自己的 upsert 语义；随后 `get_document_chunks`（L40）完成切块+嵌入，委托抽象 `_upsert`（L44-51）。
- `query`（L53-65）：提取查询文本 → `get_embeddings` 批量嵌入（L59）→ 注水成 `QueryWithEmbedding`（L61-64）→ 委托 `_query`（L67-72）。**嵌入是模板层职责**，子类拿到的永远是已带向量的查询。
- `delete`（L74-86）：纯抽象，ids/filter/delete_all 三参语义由各库解释。

**工厂**（`datastore/factory.py`）：`get_datastore()` 读 `DATASTORE` 环境变量（L6-7 缺失即 assert 崩），一个 `match` 15 个 case（L9-76）。关键细节：**每个 case 内部延迟 import**（如 L10-13 chroma）——运行时只加载所选后端，配合 poetry extras 实现「装一个库的依赖就能跑」。redis（L35-38）与 azurecosmosdb（L39-44）返回 `await init()/create()`，因为它们要在构造期做异步的索引建立/连接协商。兜底 `case _`（L77-81）抛 ValueError，但报错文案只列 9 个后端名——**与实际 15 路严重滞后**，别照提示配。

## 外部连接

上游被 `server/main.py` startup 与 `scripts/` 三族 CLI 消费；`upsert` 依赖 `services/chunks.py`（切块）+ `services/openai.py`（嵌入）——这意味着**每个后端都被迫依赖 OpenAI 嵌入**，换嵌入模型必须动模板层。下游 16 个 provider 全部继承 DataStore；postgres/supabase 之间还隔一层 pgvector 基座（不进 factory 的 case 表，是基座不是可选后端）。

## 数据流

写：documents → 并发 delete(document_id) → chunks dict（doc_id → 带 embedding 的 DocumentChunk 列表）→ `_upsert`。读：List[Query] → 嵌入注水 → List[QueryWithEmbedding] → `_query` → List[QueryResult]。删：三参直通子类。pgvector 家族不自己实现向量检索，而是把参数转交库内 `match_page_sections` 存储过程（`datastore/providers/pgvector_datastore.py:130`）。

## 设计决策

1. **幂等放模板层**：删旧逻辑只写一遍，16 后端免费获得幂等；代价是每次写入多一轮删除 RPC。
2. **嵌入放模板层**：杜绝「某后端忘了嵌查询向量」的漂移；代价是嵌入供应商与存储耦合。
3. **延迟 import 路由**：依赖最小化的关键，也让 factory 成为后端清单的活文档（比 README 可信）。
4. **异步工厂特例**：redis/azurecosmosdb 用类方法工厂替代构造器，因为 `__init__` 无法 await——Python 异步生态的经典妥协。
5. **同步嵌入阻塞事件循环**（L59 在 async def 里直调同步函数）：openai 0.27 无 async 接口的历史局限，高并发下是瓶颈。

## 新人提示

加新后端三步：providers/ 下写 DataStore 子类实现三抽象方法 → factory 加一个 case（顺手修报错文案）→ tests/ 抄一份同构用例。本地调试 `DATASTORE=chroma` 最省事（嵌入式零依赖）。读子类代码前先记住模板层已替你做了什么——`_upsert` 里对 `chunk.embedding` 的直接消费是常态，别再嵌一次。

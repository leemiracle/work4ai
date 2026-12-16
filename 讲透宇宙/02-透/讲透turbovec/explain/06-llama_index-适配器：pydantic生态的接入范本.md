# 06 · turbovec-python/python/turbovec/llama_index.py——LlamaIndex 适配器：pydantic 生态的接入范本

## 角色定位

四适配器中最讲究的一个（673 行）：LlamaIndex 的 VectorStore 抽象基于 pydantic v2 模型体系，普通属性注入会被 pydantic 字段校验拦截——本文件示范了 PrivateAttr 注入原生对象的完整范式，是"Rust 索引住进 pydantic 世界"的参考实现。

## 内部结构

`class TurboQuantVectorStore(BasePydanticVectorStore)`（`llama_index.py:79`），五个 PrivateAttr（`:92-96`）：_index（原生 IdMapIndex）、_nodes（node_id→元数据字典）、_node_id_to_u64/_u64_to_node_id（字符串↔u64 双向映射）、_next_u64（ID 发号器）。方法面：add/double delete 语义——`delete(ref_doc_id)`（`:214`，ref_doc_id 级联删除派生节点）与 `delete_nodes`（`:222`，按 node_id 删）；`get_nodes` 辅助（`:302` 附近注释说明要拿完整 BaseNode 子类而非裸 dict）；文件尾 `:524-526` 注释点破 async 委派机制——基类默认 async 实现自动转调 sync 方法，无需双写。pydantic bridge 的 PrivateAttr 从 llama_index.core.bridge 导入（`:18`），而非直接依赖 pydantic——版本兼容层。

## 外部连接

上游消费 IdMapIndex 绑定类（depends_on turbovec-python/src/lib.rs）；test_llama_index.py（1274 行、67 项+分层构造辅助）做语义保真验证；docs/integrations/llama_index.md（218 行，四篇集成文档最长）是对标 SimpleVectorStore 的使用文档。同类兄弟：langchain.py（VectorStore 抽象、无 pydantic 约束）、haystack.py（DocumentStore）、agno.py（VectorDb）。

## 数据流

写入：LlamaIndex BaseNode 列表 → 提取 embedding 向量 + node_id 字符串 → 哈希映射到 u64（存双向表）→ IdMapIndex.add_with_ids → 元数据留在 _nodes 侧表。检索：query embedding → search → 返回 u64 ID → 反查 node_id → 取回 BaseNode + 相似度分数 → 组装 VectorStoreQueryResult。删除：ref_doc_id 路径查 _nodes 找派生节点级联删；delete_nodes 路径直接按 node_id 映射删。惰性构造贯穿始终：__init__ 只建空容器，首个 add 才建 IdMapIndex 并锁维。

## 设计决策

- **PrivateAttr 而非普通字段**：pydantic v2 会校验/序列化模型字段，Rust 索引既不可序列化也不该出现在 schema 里——PrivateAttr 是唯一干净的口子；
- **字符串 ID→u64 哈希映射**：LlamaIndex 用字符串 node_id，turbovec 原生 u64——双向 dict 而非单向哈希，保证检索结果能无损还原字符串 ID；
- **元数据侧表**：_nodes 存 filter 元数据，检索后按 id 反查——量化索引不存原文是设计前提，适配器补齐生态期望；
- **sync 为主 async 免写**：利用基类 async→sync 委派（`:524` 注释），只实现同步面——与 haystack.py 的 async 双轨形成对比，代码量省一半；
- **级联删除语义**：LlamaIndex 的 ref_doc_id 删除意味着"源文档及其分块全删"，适配器维护派生关系而非逐块遍历——与 langchain.py 的单层删除、haystack.py 的 DuplicatePolicy 三策略形成生态内三种删除哲学的对照，docs/integrations/ 四篇映射表逐一列了差异。

## 新人提示

改这个文件先跑 test_llama_index.py 全量（67 项，含双 delete 签名/惰性构造/首加锁维）。三个坑：①不要把 _index 改成普通属性——pydantic 校验会直接拒绝 Bound 索引对象；②async 方法不要自己写（基类委派已覆盖），除非真有异步 IO；③新增查询能力（如 similarity_top_k 之外的参数）要走 VectorStoreQuery 对象的字段，别私自扩方法签名——LlamaIndex 上游按接口约定调用。对标行为先读 docs/integrations/llama_index.md 的映射表再动手。

# 12 · 工作区 RAG 附件服务：rust/crates/claw-rag-service

## 角色定位

`claw-rag-service` 是 claw-code 的**工作区检索增强（RAG）独立微服务**：把工作区文件切块、调 OpenAI 兼容 embedding API、存进 SQLite，再以 HTTP API 提供余弦相似度查询。lib.rs 开篇一句话自述全貌："Workspace RAG: ingest files → `SQLite` + embeddings, query via cosine similarity (**linear scan MVP**)"（claw-rag-service/src/lib.rs:1）——"线性扫描 MVP"四个字定了性：这是明确标注的初级形态，不是向量数据库方案。它的产品位是 claw-analog（10 篇）的**可选附件**：claw-analog 的 `--rag-*` 配置与 retrieve_context 工具指向本服务的 base_url；主 CLI 不依赖它。

crate 结构小而全：lib.rs（111 行，门面+类型）+ 五个模块（chunk/db/embed/ingest/search）+ qdrant_index.rs（feature 门控）+ main.rs（175 行，axum HTTP 服务与 ingest 子命令）。Cargo.toml 依赖面克制：axum 0.8、rusqlite 0.32（bundled，免系统 SQLite）、reqwest rustls、blake3、dotenvy；**qdrant-client 1.17 是 optional，整个 qdrant 线收在 `[features] qdrant-index = ["dep:qdrant-client"]` 后面，default = []**——不开 feature 时零向量库依赖。

## 内部结构

**lib.rs 门面**：模块声明里唯一带条件编译的就是 `#[cfg(feature = "qdrant-index")] mod qdrant_index;`（claw-rag-service/src/lib.rs:8-9），其余四模块常开。公共类型三个：`RagHit{path, snippet, score}`（claw-rag-service/src/lib.rs:21-26，score 可空）、`QueryRequest{query, top_k}`（claw-rag-service/src/lib.rs:29-33，top_k 缺省 8）、`QueryResponse{hits, phase}`（claw-rag-service/src/lib.rs:40-44）——**phase 字段是服务的相位探针**，注释列全四值：`0-stub`（legacy）/`1-sqlite`/`1-sqlite-empty`/`1-sqlite-no-db`（claw-rag-service/src/lib.rs:42-43），qdrant 命中时另有 `2-qdrant`。

**chunk.rs（41 行）**：`chunk_text`（chunk.rs:6-25）字符级滑窗：overlap 钳在 max_chars-1 内（L9）、步长 = max_chars - overlap 且最小 1（L23）、纯空白片直接丢弃（L17-19）。

**db.rs（210 行）**：三表 schema（db.rs:7-29）——chunks（`UNIQUE(path, ordinal)` L13）、embeddings（chunk_id 主键 + dim + **vec 存 BLOB** L15-20，外键 ON DELETE CASCADE）、files（content_hash/size_bytes/mtime_ms 三指纹 L21-27）。`open_db`（L31-49）建目录、开 WAL 与外键 PRAGMA（L39-45）再跑 schema。向量序列化是裸的 f32 小端字节流：`f32_slice_to_blob`（L156-162）/`blob_to_f32_vec`（L164-173）。增量逻辑三件：`file_is_unchanged`（L58-76，hash+size+mtime 三同才跳过 L73）、`upsert_file_meta`（L78-100，ON CONFLICT path DO UPDATE L90-94）、`delete_file_and_chunks`（L102-109）。**`truncate_index`（L51-56）挂着 `#[allow(dead_code)]`——全仓零调用方的死代码**，作者用属性显式承认"写了没用"。

**embed.rs（129 行）**：OpenAI 兼容 embeddings 客户端。`from_env`（embed.rs:14-29）三级配置：key 取 `CLAW_RAG_OPENAI_API_KEY` 或退 `OPENAI_API_KEY`（L15-19）、base_url 缺省 `https://api.openai.com/v1`（L21）、model 缺省 `text-embedding-3-small`（L23）。`embed_batch`（L62-101）遇 `mock://` 前缀短路走假向量（L67-72），真路径 POST /embeddings 并校验返回条数（L93-99）。**这里有全 crate 最著名的一处注释-实现勘误**：`mock_from_env` 的 doc 注释宣称假向量"Deterministic fake vectors ... (**1536 dims** match common OpenAI models...)"（embed.rs:31-32），而实现 `mock_vector_for_text` 里钉的是 `const DIM: usize = 16;`（embed.rs:104）——注释说 1536 维、代码是 16 维。功能上无伤（ingest 与 query 用同一个 mock 生成器，维度自洽；注释后半句也自认"dim mismatches 时截断扫描仍工作"），但引用维度数字时以 L104 为准。真向量路径不受影响：维度由服务端返回决定，`insert_embedding` 如实入库（db.rs:139-154）。

**search.rs（87 行）**：`query_index`（search.rs:11-79）四步：库文件不存在 → 空结果 + phase `1-sqlite-no-db`（L17-22）；query 向量化（L25）；**feature 开启时先试 qdrant**（L31-34，`if let Ok(Some(r))` ——未配置/集合不存在/出错都静默落回 SQLite）；最后线性扫描：`load_all_indexed` 拉全量（L36）、维度不匹配报错（L46-52，提示"ingest 与 query 必须同模型/环境"）、逐行 `cosine_similarity`（embed.rs:118-129）、排序取 `top_k.min(64)`（L61）、snippet 截 480 字符（L69）。

**qdrant_index.rs（177 行）**：`QdrantConfig::from_env`（L45-56）要 `CLAW_RAG_QDRANT_URL` 才激活，集合名缺省 `claw_rag_chunks`（L47-49）。`query_qdrant`（L59-118）刻意**不在查询路径建集合**（L71-72 注释："ingest controls dimension/model"），集合不存在返回 Ok(None) 触发上层回落（L73-79）。`upsert_points`（L128-169）批内维度一致性校验（L147-148）、payload 只带 path/text 两键（L151-154）。`ensure_collection`（L4-35）把 "already exists" 错误吞成成功保证 ingest 幂等（L28）。

**ingest.rs（219 行）**：`run_ingest`（L92-207）的游走纪律：跳目录表 `[".git","target","node_modules","__pycache__",".claw-rag"]`（L23）、28 种文本扩展名白名单（L25-28）、单文件 2MiB 上限（L18/123）。跨仓键设计：`repo_id_for_workspace`（L209-219）= 目录名 + blake3 路径哈希前 8 位，条目主键 `"{repo_id}:{rel}"`（L131）——**多仓 ingest 不撞路径**，lib.rs 测试断言 `h.path.contains(':')`（claw-rag-service/src/lib.rs:108）即此设计。增量与清账：blake3 内容哈希（L162）+ 三指纹未变跳过（L163）、变更文件先删旧块再插（L168）、块参数 900 字符/120 重叠/16 条一批（L19-21、L170、L181）、收尾清掉 DB 有而本次没见到的路径（L196-204）。

**main.rs（175 行）**：双模 CLI——`serve`（默认）与 `ingest`（claw-rag-service/src/main.rs:29-34）。DB 缺省 `.claw-rag/index.sqlite`、env `CLAW_RAG_DB`（L38/L47）；ingest 的 `--workspace` 可重复传实现跨仓 RAG（L44-46）。HTTP 面（L65-72）四路由：`GET /`（内嵌单页 UI，`INDEX_HTML` 经 `include_str!` 编进二进制 L59）、`GET /health`、`GET /v1/stats`、`POST /v1/query`。stats handler 把 SQLite 调用包进 `spawn_blocking`（L143）——rusqlite 是同步库，不能堵 tokio runtime。端口缺省 **8787**（L117-120，env `CLAW_RAG_PORT`），host 缺省 localhost（L121-124）。启动时 `dotenvy::dotenv()` 向上找 .env（L85）。

## 外部连接

- **claw-analog**：唯一仓内消费者。`resolve_rag_base_url` + run 的 `rag_enabled`（claw-analog/src/lib.rs:1232）+ retrieve_context 工具（claw-analog/src/lib.rs:879 挂 ReadOnly）+ 超时/top-k 帽（claw-analog/src/main.rs:344-349）——把 8787 服务当远程附件挂进精简循环。
- **embedding 供应商**：任何 OpenAI 兼容 /embeddings 端点（base_url 可指私有网关）；mock:// 协议（embed.rs:67）供测试与干跑。
- **Qdrant（可选）**：feature + env 双开关；未配 URL 时 qdrant 代码零效果（from_env 返 None，L60-62）。
- **部署面**：Dockerfile 两阶段——builder 用 **rust:1.91-bookworm 钉版**（Dockerfile 注释明言"qdrant-client 需要较新 stable，钉住避免 rust:latest 惊喜"），构建命令带 `--features qdrant-index`（"不用 qdrant 也照建"）；运行层 debian:bookworm-slim，**EXPOSE 8787** 与 main.rs 缺省端口互证。
- **静态 UI**：static/index.html 编译期内联（claw-rag-service/src/main.rs:59），测试 L171-173 断言它确实接线 `/v1/stats` 与 `/v1/query`——UI 与 API 的契约被测试锁死。

## 数据流

一次"索引两个仓 → 查询"的全链：

1. `claw-rag-service ingest --workspace a --workspace b --db idx.sqlite`（claw-rag-service/src/main.rs:89-98）→ env 解析 embedding 配置（mock 优先，L74-79）。
2. `run_ingest`（ingest.rs:92）逐仓 walk（跳目录/白名单/2MiB），每文件算 blake3 指纹，未变跳过、变更重建（L162-168）。
3. `chunk_text(raw, 900, 120)`（L170）→ 每 16 块一批 `flush_path_batch`（L181-185）：`embed_batch` 拿向量 → `insert_chunk`+`insert_embedding` 入 SQLite（L71-72）→ feature 开启时同步 `upsert_points` 进 Qdrant（L86-87）。
4. 查询侧 `POST /v1/query`（claw-rag-service/src/main.rs:156-164）→ `query_index`（search.rs:11）：query 向量化 → qdrant 先试（L31-34）→ 线性扫描全库排序 → top_k≤64 的 `RagHit` 列表 + phase 标注。
5. claw-analog 循环里模型调 retrieve_context → HTTP 打到本服务 → 命中片段作为工具结果回灌对话。

## 设计决策

- **phase 字段贯穿协议**（claw-rag-service/src/lib.rs:42-43）：每次查询都自报存储相位（no-db/empty/sqlite/qdrant）——消费者无需探测即可知道索引状态，测试（claw-rag-service/src/lib.rs:56-75）也直接断言 phase。
- **SQLite BLOB 存向量 + 线性扫描**：MVP 刻意不上向量索引；换 Qdrant 的路径已铺好（feature+env+回落），但默认零外部服务。代价写在明处：全库载入内存排序（search.rs:36/54-59）。
- **幂等 ingest 三保险**：内容哈希跳过、already-exists 吞错（qdrant_index.rs:28）、结尾反向清账（ingest.rs:196-204）——反复跑 ingest 结果收敛。
- **mock 的 16 维现实**（embed.rs:104）：假向量不仿真维度（16≠1536），换真 API 时维度由服务端定、库端如实存（dim 列），查询时维度不匹配给出人话报错（search.rs:48-51）——**切换 embedding 模型必须重建库**是这个设计的直接推论。
- **查询不建集合**（qdrant_index.rs:71-72）：维度/模型主权归 ingest，查询侧只读——避免查询流量意外创建脏集合。
- **已知瑕疵三件，全部源码可证**：① embed.rs:31 注释 1536 维 vs embed.rs:104 实现 DIM=16；② `truncate_snippet` 在 search.rs:81-87 与 qdrant_index.rs:171-177 **逐字重复实现**（两处 480 上限联动改）；③ db.rs:51-56 `truncate_index` 是 `#[allow(dead_code)]` 死代码。三处都无功能危害，但改前两处时记得两文件同步。

## 新人提示

- 跑测试看 `CLAW_RAG_MOCK_PROVIDERS=1`（claw-rag-service/src/lib.rs:79 测试内自设）：roundtrip 测试全程 mock 向量零网络；没设这个变量时 from_env 会要真 API key。
- 换 embedding 模型/维度后旧库不可用（search.rs:46-52 会报维度不匹配），直接删 `.claw-rag/index.sqlite` 重建比排查快。
- 引用 mock 维度写文档/报告时用 `DIM=16`（embed.rs:104），别信 L31 注释的 1536——那条注释是勘误源头。
- 部署容器默认就带 qdrant 支持（Dockerfile 构建 feature），但**不配 `CLAW_RAG_QDRANT_URL` 时它完全不参与**，不需要起 Qdrant 容器。
- 多仓索引的 path 都是 `repo_id:相对路径` 形态（ingest.rs:131），前端展示想拆出仓名时按第一个 `:` 切分；repo_id 是"目录名-blake3 前 8 位"（L218），同名不同路径的仓不会互相覆盖。

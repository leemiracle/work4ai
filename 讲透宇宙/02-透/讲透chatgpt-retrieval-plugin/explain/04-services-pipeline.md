# 04 · services 处理管线：切块、嵌入、抽取与两枚 LLM 辅助件

## 角色定位

`services/` 六个文件是文档进向量库前的**唯一加工车间**：chunks.py 切块、openai.py 嵌入与补全、file.py 文本抽取是主干；extract_metadata.py / pii_detection.py 两个 LLM 辅助件与 date.py 日期工具是配件。它们被 server 端点（upsert-file）、DataStore 模板方法（upsert 内切块）、scripts 三族 CLI 三方共享——改这里的常量等于同时改了三条入库通道的语义。

## 内部结构

- **chunks.py**（206 行）：模块级 `tokenizer = tiktoken.get_encoding("cl100k_base")`（L11-13）；五个常量 L16-22——`CHUNK_SIZE=200`（token）、`MIN_CHUNK_SIZE_CHARS=350`（字符）、`MIN_CHUNK_LENGTH_TO_EMBED=5`、`EMBEDDINGS_BATCH_SIZE`（env 默认 128）、`MAX_NUM_CHUNKS=10000`。`get_text_chunks`（L25-99）先整段 encode，再滑窗：取 200 token 解码回文本，在块内找最后一个 `.?!\n` 标点截断（L67-78），按「实际消耗的 token 数」前进（L88 重编码计数，避免截断后错位）；`create_document_chunks`（L102-149）生成 `chunk_id = f"{doc_id}_{i}"`（L139）并把 document_id 塞进 chunk 元数据；`get_document_chunks`（L152-205）汇总后按批调嵌入再回填。
- **openai.py**（79 行）：`EMBEDDING_MODEL` 默认 text-embedding-3-large、`EMBEDDING_DIMENSION` 默认 256（L8-9）；两个函数都挂 tenacity `@retry(wait_random_exponential(1,20), stop_after_attempt(3))`（L12/L43）。`get_embeddings`（L13-40）按 Azure deployment_id 有无走两个分支（L28-34）；`get_chat_completion`（L43-79）默认 gpt-3.5-turbo。
- **file.py**（117 行）：`extract_text_from_file`（L48-87）按 mimetype 五路分发——pdf 用 PyPDF2（L49-52）、txt/md 直读（L53-55）、docx 用 docx2txt（L56-61）、csv 逐行拼接（L62-68）、pptx 遍历 shape（L69-82），其余抛 ValueError（L85）；`extract_text_from_form_file`（L91-117）把 UploadFile 落 `/tmp/temp_file`（L101）再走 filepath 版；mimetype 猜不出时 `.md` 后缀特判为 text/markdown（L33-34）。
- **pii_detection.py**（31 行）：`screen_text_for_pii(text) -> bool`（L5）——system 提示词限定只答 True/False（L10-19 列举邮箱/住址/招聘议论等敏感项），按 `completion.startswith("True")` 返回（L28-31）。
- **extract_metadata.py**（45 行）：system 提示词枚举 Source 合法值（L13-20），`get_chat_completion(messages, "gpt-4", ...)` 模型硬编码、deployment_id 行被注释（L31-35），`json.loads` 失败返回 None。
- **date.py**（24 行）：`to_unix_timestamp` 用 arrow 解析多格式（L19-20），ParserError 时**兜底返回当前时间**（L21-24）并 log warning。

## 外部连接

chunks+openai 被 `datastore/datastore.py` 的模板方法调用（upsert/query 两条路都要嵌入）；file.py 被 server 与三族 scripts 的文件通道调用；extract_metadata/pii_detection 只被 scripts 消费（`process_zip.py:56-70` 的开关组合）；date.py 的消费方是各 provider 的日期过滤转换。openai.py 是全仓唯一的 OpenAI SDK 出口——换嵌入供应商只动这里。

## 数据流

主链：Document.text → token 流 → 标点截断的 chunk 列表 → 128/批嵌入 → DocumentChunk（带 embedding）→ provider 落库。文件支链：UploadFile → /tmp → mimetype 分发 → 纯文本 → Document。scripts 支链在主链前多了两道可选闸门：PII 检出即整篇跳过（不入库），元数据抽取结果 setattr 进 metadata（`process_zip.py:53-70`）。

## 设计决策

1. **token 级切块+标点回退**：200 token 硬窗保证嵌入输入长度可控，标点截断保住语义边界；「按实际消耗前进」防了截断引起的 token 错位——细节见功力。
2. **维度默认 256 而非 3072**：text-embedding-3 系列支持 dimensions 参数降维，成本与库内索引体积双降（`.env.example` 注释明示可改）。
3. **PII 是闸门不是脱敏**：screen 只返回 bool，检出跳过；仓内没有任何改写文本的代码——「屏蔽」二字仅存在于函数名语境之外。
4. **date 兜底当前时间**：宁可给错时间不抛异常——检索可用性优先于数据洁癖，接数据前必须知道这个默认。
5. Azure 批量嵌入必须 `OPENAI_EMBEDDING_BATCH_SIZE=1`（.env.example 注释），与默认 128 并存是云版本限流差异的直译。

## 新人提示

调块大小用 `chunk_token_size` 参数逐次传（upsert 端点未暴露，scripts 可传）；查「嵌入对不上」先核对两侧维度（建表 256 vs env 256）；改 get_chat_completion 默认模型别忘 extract_metadata 的硬编码 gpt-4；PII 提示词明确写着「just an example, change it to fit your use case」（L6）——上生产前必须重写。

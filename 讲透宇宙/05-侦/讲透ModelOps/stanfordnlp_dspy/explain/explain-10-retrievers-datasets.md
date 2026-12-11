# explain-10 · 检索器与数据集：RM 契约与五种数据入口（图谱层 8＋层 9，5＋9 py＋1 yml）

## 1. 角色定位

这一层回答「程序怎么拿到外部知识」与「实验数据从哪来」。`dspy/retrievers/retrieve.py`（67 行）的 Retrieve 是检索门面——继承 Parameter 标记类（`dspy/retrievers/retrieve.py:18`，explain-09 的四消费者之一），把查询转发给 settings.rm；`dspy/retrievers/embeddings.py`（261 行）是自带向量化能力的独立检索器（FAISS＋精确重排）；databricks_rm.py（452 行）与 weaviate_rm.py（138 行）是两个云向量库对接件。数据侧 `dspy/datasets/dataset.py`（139 行）的 Dataset 基类管「洗牌＋采样＋Example 化」，dataloader.py（198 行）是六源加载器，colors／hotpotqa／math／gsm8k 四个内置数据集、alfworld/（155 行＋yml）是进程池化的具身环境数据源。包门面 `__all__` 三项（`dspy/retrievers/__init__.py:4`）；datasets 导入 6 名但 `__all__` 只列 5（`dspy/datasets/__init__.py:8-14`）——AlfWorld 可点名导入、`import *` 不带。

## 2. 内部结构

**Retrieve（retrieve.py）**：类属性 name="Search"／input_variable="query"／desc（`dspy/retrievers/retrieve.py:19-21`）；`__init__` 两参 k=3（`dspy/retrievers/retrieve.py:23`）。forward 是纯转发：settings.rm 没配就 `raise AssertionError("No RM is loaded.")`（`dspy/retrievers/retrieve.py:53-54`），配了就 `dspy.settings.rm(query, k=k, **kwargs)`（`dspy/retrievers/retrieve.py:56`）；结果不可迭代就包 list（附「应统一 Retriever 类型签名」TODO），随后逐项取 `.long_text`（`dspy/retrievers/retrieve.py:63`），包成 `Prediction(passages=...)`（`dspy/retrievers/retrieve.py:65`）。

**Embeddings（embeddings.py）**：构造期把账算完——语料向量化＋归一（`dspy/retrievers/embeddings.py:38-39`），语料量 ≥ brute_force_threshold（默认 20_000）才建 FAISS 否则 None（`dspy/retrievers/embeddings.py:41`），search_fn 包 Unbatchify 批处理门面（`dspy/retrievers/embeddings.py:42`，类在 `dspy/utils/unbatchify.py:8`）；七参构造里 cache 断言必须 False（`dspy/retrievers/embeddings.py:31`）。检索两段：有索引先取 k×10 近似候选（`dspy/retrievers/embeddings.py:65`），无索引 np.tile 全量兜底（`dspy/retrievers/embeddings.py:66`）；再 `np.einsum("qd,qkd->qk")` 候选内精确算分（`dspy/retrievers/embeddings.py:98`）、argsort 取 top-k（`dspy/retrievers/embeddings.py:100`）。FAISS 参数硬编码：nbytes=32、partitions=2×√n、IndexIVFPQ（`dspy/retrievers/embeddings.py:71-81`）、nprobe=min(16, partitions)（`dspy/retrievers/embeddings.py:89`）；缺包 ImportError 教「装 faiss-cpu 或调大 brute_force_threshold」（`dspy/retrievers/embeddings.py:78`）。持久化：save 写 config 四键＋npy＋faiss_index.bin，faiss 缺包时静默跳过索引仍存向量（`dspy/retrievers/embeddings.py:141-148`）；from_saved 用 `cls.__new__(cls)` 绕过构造器免重算向量（`dspy/retrievers/embeddings.py:235`）。子类 EmbeddingsWithScores 只覆写 forward 加 scores 字段（`dspy/retrievers/embeddings.py:242-261`）。

**两个云对接件**：DatabricksRM 继承 Retrieve（`dspy/retrievers/databricks_rm.py:29`），十二参构造（`dspy/retrievers/databricks_rm.py:84-98`），凭据回退四个环境变量（`dspy/retrievers/databricks_rm.py:132-143`），sdk 未装且凭据不全给手把手 ValueError（`dspy/retrievers/databricks_rm.py:144-151`）；双传输——装 SDK 走 WorkspaceClient（两路认证都 print 明示，`dspy/retrievers/databricks_rm.py:370-384`），否则 requests 直打向量查询 API（`dspy/retrievers/databricks_rm.py:444-448`）；forward 收文本或向量二分（`dspy/retrievers/databricks_rm.py:244-251`），列名对不上索引列 raise 裸 Exception（`dspy/retrievers/databricks_rm.py:283-289`，`:451` 的响应出错分支还有一处）。WeaviateRM 五参构造（text_key 默认 "content"，`dspy/retrievers/weaviate_rm.py:53`），hasattr 嗅探客户端代际：有 collections 属性是 v4、有 query 是 v3、否则 ValueError（`dspy/retrievers/weaviate_rm.py:63-69`）；v4 走 hybrid 查询（`dspy/retrievers/weaviate_rm.py:92-94`），结果逐条 dotdict({"long_text": …})（`dspy/retrievers/weaviate_rm.py:109`）；模块导入期 try import weaviate，缺包 ImportError 教装 `dspy-ai[weaviate]`（`dspy/retrievers/weaviate_rm.py:6-14`）。

**Dataset 基类（dataset.py）**：六参构造（`dspy/datasets/dataset.py:13-21`），eval_seed 一参同时填 dev_seed 与 test_seed（`dspy/datasets/dataset.py:25`、`dspy/datasets/dataset.py:27`）；train/dev/test 三个惰性 property（`dspy/datasets/dataset.py:58-77`）都走 _shuffle_and_sample——洗牌（`dspy/datasets/dataset.py:85`）→切片→每条造 `Example(**example, dspy_uuid=str(uuid4()), dspy_split=split)`（`dspy/datasets/dataset.py:94`）→input_keys 转 with_inputs；reset_seeds 用 `train_seed or self.train_seed`（`dspy/datasets/dataset.py:42`）——or 语义意味着 0 永远设不回去。类方法 prepare_by_seed 产多 seed 训练集：默认五 seed（`dspy/datasets/dataset.py:115`）、train_size=16/dev_size=1000，dev 取一次按 seed 数均分偏移切（`dspy/datasets/dataset.py:119-123`）。

**加载器与内置数据集**：DataLoader 继承 Dataset 但 `__init__` 是 pass——不调 super，基类属性一概不初始化，纯加载器命名空间（`dspy/datasets/dataloader.py:12-14`）；from_huggingface 要求 fields/input_keys 必须 tuple 否则 ValueError（`dspy/datasets/dataloader.py:24-28`），HF datasets 按需懒导入（`dspy/datasets/dataloader.py:30`）；from_rm 是「检索库当语料源」入口——读 settings.rm 调 get_objects（`dspy/datasets/dataloader.py:123-127`），无 rm 或 RM 不支持 get_objects 各给一条 ValueError（`dspy/datasets/dataloader.py:129-136`）。Colors 是 137 个 matplotlib 色名（`dspy/datasets/colors.py:6-144`），绝招是按**逆序字符串**排序再 60/40 切（`dspy/datasets/colors.py:170`、`dspy/datasets/colors.py:154-157`）——同后缀色聚堆、train/dev 不共享后缀族群，专测组合泛化，无 test 切分。HotPotQA 只收 hard 题（断言带理由，`dspy/datasets/hotpotqa.py:16-19`），keep_details 三档控制留键（`dspy/datasets/hotpotqa.py:29-34`），官方 train 按 `len*75//100` 切 75/25（`dspy/datasets/hotpotqa.py:47`），unofficial_dev=False 时 dev 置 None（`dspy/datasets/hotpotqa.py:49-52`）。MATH 不继承 Dataset——HF test split 直接三等分（每份上限 min(350, len//3)，`dspy/datasets/math.py:23-25`），自带 \boxed{} 花括号配平解析器（`dspy/datasets/math.py:36-58`）与 metric（缺 math_equivalence 教装 hendrycks/math 仓库，`dspy/datasets/math.py:31`）。GSM8K 同样不继承 Dataset 且**不在包门面**——全仓零 import 的孤儿模块（grep 实证），答案按 `####` 标记切出推理与数值（`dspy/datasets/gsm8k.py:23`），固定 200/300/官方 test 全量三份（`dspy/datasets/gsm8k.py:47-49`），parse_integer_answer 解析失败静默返 0（`dspy/datasets/gsm8k.py:62-76`）。

**alfworld/**：env_worker 子进程持一个 AlfredTWEnv（stdout/stderr 重定向吞掉，`dspy/datasets/alfworld/alfworld.py:31-32`），配置从包内 base_config.yml 读（`dspy/datasets/alfworld/alfworld.py:26`）；EnvPool 用 multiprocess 库 spawn worker 池（`dspy/datasets/alfworld/alfworld.py:74`），队列传 init/step/close；AlfWorld 类只是数据清单——3500 个 idx Example 洗牌切 3000/500（`dspy/datasets/alfworld/alfworld.py:145-148`），__del__ 收尸进程池（`dspy/datasets/alfworld/alfworld.py:154-155`）。

## 3. 外部连接

- 上游协议：settings.rm 默认 None（`dspy/dsp/utils/settings.py:18`），读点全仓恰 3 处 2 文件——Retrieve 判空与调用（`dspy/retrievers/retrieve.py:53`、`dspy/retrievers/retrieve.py:56`）＋DataLoader.from_rm（`dspy/datasets/dataloader.py:123`）。任何「callable(query, k) 返回可迭代的 long_text 对象」都能当 RM 配进来（dsp.modules 的 ColBERTv2 等旧世界检索器即此契约）。
- 门面：`dspy/__init__.py:3` 星号导入 retrievers 三名；AlfWorld 点名可导但被 `__all__` 排除（`dspy/datasets/__init__.py:1` 与 `dspy/datasets/__init__.py:8-14`）；WeaviateRM/DatabricksRM 不进任何 `__init__`，须从模块路径直取（grep 实证零导出）。
- get_objects 是 RM 反向抽取协议：唯一定义在 WeaviateRM（`dspy/retrievers/weaviate_rm.py:113`）、唯一调用方 DataLoader.from_rm（`dspy/datasets/dataloader.py:127`）——「检索器当语料源」的单点通道。
- Retrieve 与 Embeddings 仓内消费者皆为零（grep 实证；唯一提及 Embeddings 的是 `dspy/utils/lazy_import.py:157` 的报错文案示例）；Dataset 族同样零包内消费（"HotPotQA-style F1" 是 evaluate/metrics.py 的 docstring 措辞非导入）。
- Parameter 标记链闭环：Retrieve 是 Predict 之外第二个继承 Parameter 的类（`dspy/retrievers/retrieve.py:3`），使 Module.named_parameters 能把它当可优化参数收编（explain-09 §3）。

## 4. 数据流

检索双路：**配置路**——`dspy.configure(rm=...)` 后 `dspy.Retrieve(k=3)(query)` → forward 判 rm → rm(query, k) 返回 passage 对象列表 → 取 long_text → Prediction(passages) 进模块输入字段。**自带路**——`dspy.Embeddings(corpus, embedder)` 构造期烧好向量，查询进来 Unbatchify 攒批 → FAISS 拿 10×k 候选（无则全量）→ einsum 精确重排 → top-k → Prediction(passages, indices)。注意 Embeddings 的 forward 只收 query 不收 k（`dspy/retrievers/embeddings.py:47`）——k 是构造期定的，与 Retrieve 的调用期覆盖语义不同。数据侧：DataLoader 把六源翻成 `list[Example]`；内置数据集各自翻成带 dspy_uuid/dspy_split 的 Example，交给优化器当 trainset/devset。

## 5. 设计决策

- **RM 是契约不是基类**：检索后端没有共同父类，契约只有「callable(query, k) → 可迭代 long_text」。代价是返回形态三分：Retrieve 给 Prediction(passages)（`dspy/retrievers/retrieve.py:65`）、DatabricksRM 给 Prediction(docs/doc_ids/doc_uris/extra_columns) 四键（`dspy/retrievers/databricks_rm.py:318-323`）、WeaviateRM 干脆返裸 list（`dspy/retrievers/weaviate_rm.py:111`）——下游得各自适配。
- **近似＋精确两段检索**：Embeddings 不信任 IVFPQ 排序，只当候选生成器（k×10），真排序永远全精度点积重排——ANN 的召回波动被挡在最后一步。
- **懒依赖＋手把手报错**：numpy/faiss/HF datasets/pandas/weaviate/databricks-sdk/multiprocess/alfworld/yaml 九项全部按需导入，每条 ImportError 教安装命令。
- **数据集三种形态并存**：Colors/HotPotQA 走基类（prepare_by_seed 多种子协议只有它们享受），MATH/GSM8K 裸类固定切分，AlfWorld 只发 idx 让环境现场取观测。
- **已知毛边**：DatabricksRM 三处裸 raise Exception（`dspy/retrievers/databricks_rm.py:284`、`dspy/retrievers/databricks_rm.py:289`、`dspy/retrievers/databricks_rm.py:451`）不可精确捕获；reset_seeds 的 or 语义吞 0（`dspy/datasets/dataset.py:42`）；GSM8K 孤儿零导出；Embeddings.save 无 faiss 时静默丢索引（`dspy/retrievers/embeddings.py:145-148`）；dataset.py 尾部 TODO 自认 uuid 去重未做（`dspy/datasets/dataset.py:98-101`）。

## 6. 新人提示

- 「No RM is loaded.」是 AssertionError 不是 ImportError（`dspy/retrievers/retrieve.py:54`）——别按缺包排查，先 `dspy.configure(rm=...)`。
- Embeddings 复用别每次重建：from_saved 用 `cls.__new__` 跳过构造器（`dspy/retrievers/embeddings.py:235`）；但没装 faiss 的机器上 save 会静默丢索引。
- WeaviateRM/DatabricksRM 不在门面——`dspy.WeaviateRM` 是 AttributeError，须模块路径导入。
- Colors 做泛化实验要懂设计：逆序字符串排序保证 train/dev 后缀族群不相交（`dspy/datasets/colors.py:170`）。
- MATH 的 metric 要 hendrycks/math 仓库的 math_equivalence（`dspy/datasets/math.py:31`），常规 pip 源装不到；解析器对区间类答案召回不完美（`dspy/datasets/math.py:61-64`）。
- GSM8K 从 `dspy.datasets.gsm8k` 显式导入；parse_integer_answer 失败返 0（`dspy/datasets/gsm8k.py:73-74`）——模型输出无数字时静默记 0 分，排查准确率异常低先查这里。
- AlfWorld 依赖 alfworld==0.3.5＋下载数据＋multiprocess 三件套（`dspy/datasets/alfworld/alfworld.py:21`、`dspy/datasets/alfworld/alfworld.py:70`）；默认 20 子进程，中途 kill 主进程可能留孤儿（__del__ 才收尸）。

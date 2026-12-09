# explain-04 · 数据与编码器（streaming_utils / collate / model_utils / cluster / dist / tokenization）

## 1 角色定位

这组 utils 是 train/eval 共用的数据底座：`utils/streaming_utils.py` 负责"数据集短名 → HF datasets Dataset"与"token 批 → 嵌入张量"两件事；`utils/collate.py` 负责多编码器动态 tokenization 的 Dataset/Collator；`utils/model_utils.py` 负责编码器短名映射与加载；`utils/tokenization.py`、`utils/dist.py` 是两个微件（tokenizer 最大长度、分布式 gather）；`utils/cluster.py` 是零消费者的死模块（§5）。设计核心是"**文本到最后一步才 tokenization、编码在训练机上做**"——数据集不带预计算嵌入，换编码器不用重建数据。

## 2 内部结构

**load_streaming_embeddings**（`utils/streaming_utils.py:37`）按短名分发 `load_dataset`：nq（`utils/streaming_utils.py:42-43`）、fineweb 全量/medium/tiny 三档（`utils/streaming_utils.py:44-49`）、BeIR 十四族 corpus 与 queries（`utils/streaming_utils.py:50-79`，如 msmarco queries :79）、retrieval 聚合（`utils/streaming_utils.py:80-81`），共 20 个短名，未知名 `raise NotImplementedError`（`utils/streaming_utils.py:83`），出口统一 `with_format("torch")`（`utils/streaming_utils.py:85`）。**注意 `streaming` 形参默认 False**（`utils/streaming_utils.py:40`），且调用方 `train.py:422` 不传该参——文件名与函数名里的"streaming"名不副实，实际整库下载后切分。模块还顺手开了 hf_transfer 加速（`utils/streaming_utils.py:11`）。

**编码前向**：主力是 `forward_embedding_sentence_transformers`（`utils/streaming_utils.py:114`）——autocast 按 bf16/fp16/else 分派 dtype（`utils/streaming_utils.py:116-124`），SentenceTransformer forward 后取 `sentence_embedding`（`utils/streaming_utils.py:126-127`），可选 2-范数归一化（`utils/streaming_utils.py:129-130`），出口统一回 float32（`utils/streaming_utils.py:132`）。另有一个基于 vec2text mean_pool 的 `get_embeddings`（`utils/streaming_utils.py:88-105`，mean_pool 在 :103），服务 inverter 路径。`process_batch`（`utils/streaming_utils.py:135`）把 `{emb}_input_ids` 前缀拆出编码器名、过滤出该编码器的输入键（`utils/streaming_utils.py:137-140`），逐编码器前向后拼 `ins` 字典（`utils/streaming_utils.py:141-145`）——train.py 的 `train.py:146-149` 直接消费。

**MultiencoderTokenizedDataset**（`utils/collate.py:46`）：构造时预生成每批的"编码器抽样表" `batch_token_name_idxs`（`utils/collate.py:64-67`，每批 `random.sample(range(len(tokenizers)), k=n_embs_per_batch)` 在 `utils/collate.py:76-77`）；用 PCG64 种子洗牌全局索引（`utils/collate.py:71-74`）。`__getitem__`（`utils/collate.py:82`）按 `idx // batch_size` 找到本批该用的编码器名（`utils/collate.py:83`），max_length 取各 tokenizer 上限与配置的 min（`utils/collate.py:85-89`），先按 5 字符/token 预算粗截文本（`utils/collate.py:90-93`），逐 tokenizer 编码并加 `{emb}_` 前缀（`utils/collate.py:95-106`），CLIP 特判塞 `image_text_info`（`utils/collate.py:103-104`），最后 flatten（`utils/collate.py:109`）。子类 `MultiEncoderClassificationDataset` 加 label 与可选 text（`utils/collate.py:129-133`）。`TokenizedCollator` 顶部挂着 TODO"Fix to use separate tokenizers"（`utils/collate.py:16`）。BeIR 侧另有 `NanoBeirHFDataLoaderOverride`（`utils/streaming_utils.py:148`，qrels 补 score 列与类型 cast :154-162）与 `load_beir_style_dataset`（`utils/streaming_utils.py:166-179`，nano 走 zeta-alpha-ai 仓）。

**model_utils**：`HF_FLAGS` 18 个短名映射到 sentence-transformers 仓（`utils/model_utils.py:10-29`）——主实验用的三支都在表里：'gtr' → gtr-t5-base（`utils/model_utils.py:11`）、'gte' → thenlper/gte-base（`utils/model_utils.py:12`）、'stella' → infgrad/stella-base-en-v2（`utils/model_utils.py:14`），与 `configs/unsupervised.toml:11-12` 的 unsup_emb/sup_emb 一一对应；`load_encoder`（`utils/model_utils.py:32`）未知名**直接透传当 HF repo id**（`utils/model_utils.py:33`），dtype 由 mixed_precision 决定（`utils/model_utils.py:36-46`），gpt2_mean/gpt2_last 特殊组装某 MiniLM 系小模型 transformer+pooling+normalize（`utils/model_utils.py:50-60`，具体仓名见 :52，max_seq_length=256），其余走 `SentenceTransformer(..., trust_remote_code=True)`（`utils/model_utils.py:62`）。`get_sentence_embedding_dimension` 对 CLIP 无维度上报时下钻 text_model config（`utils/model_utils.py:66-73`）。`MODEL_PATH` 是指向作者旧机器的死常量（`utils/model_utils.py:7`）。

**微件**：`get_tokenizer_max_length` 兼容 tokenizer 套 tokenizer 两种形态（`utils/tokenization.py:3-7`，SentenceTransformer 的 `.tokenizer` 属性 vs 裸 tokenizer）；`get_world_size/get_rank` try-except 单卡兜底（`utils/dist.py:3-13`，未初始化进程组时回 1/0）；`gather` 注释里挂着 pytorch#58005 与 open_clip#616 两个背景 issue（`utils/dist.py:16-19`，讲的是 all_gather 梯度被 world size 缩放的坑），单卡直通（`utils/dist.py:21-22`），0 维张量先 unsqueeze（`utils/dist.py:24-25`），本地 rank 直写自己的分片再 cat（`utils/dist.py:27-30`）。BeIR 评测侧两个辅助也在这组：`NanoBeirHFDataLoaderOverride` 给 qrels 补 score 列并 cast 三列 schema（`utils/streaming_utils.py:148-162`），`load_beir_style_dataset` 对 nano 系用 keep_in_memory=True、对全量 BeIR 用 split="test"（`utils/streaming_utils.py:166-178`）——服务 OT 基线与检索式评测的语料拉取。

## 3 外部连接

- **train.py**：`load_streaming_embeddings`（`train.py:422`）、mimic 分支 `load_from_disk('data/mimic')`（`train.py:439-441`）、双 MultiencoderTokenizedDataset 包装（`train.py:449-465`）、DataLoader 与 TokenizedCollator 组装（`train.py:467-486`）。
- **eval.py**：同一套切分协议重建 evalset（`eval.py:108-129`），flip 选项翻方向；`process_batch` 同样被 `utils/eval_utils.py:373` 消费。
- **eval_attribute_extraction.py**：用 `MultiEncoderClassificationDataset`（`utils/collate.py:112`）做带标签评测。
- **vec2text / beir**：硬依赖 `import vec2text`（`utils/streaming_utils.py:5`）与 beir 的 HFDataLoader（`utils/streaming_utils.py:8`）——两个 pip 包都不在 environment.yml 里（见 explain-06 §5 的环境坑）。
- **cluster.py**：`from cde.dataset import …` 与 `from cde.sampler import …` 全是**函数内**懒加载（`utils/cluster.py:12`、`utils/cluster.py:23`）——cde 包缺失时 import 本模块不炸，但全仓没有任何调用方（§5）。

## 4 数据流

文本线的完整加工链：HF Dataset（如 fineweb，`utils/streaming_utils.py:44-45`）→ train/val 切分（`train.py:425`）→ 种子洗牌+不相交 sup/unsup 切片（`train.py:430-437`）→ MultiencoderTokenizedDataset（`train.py:449-465`）：`__getitem__` 里每条文本按**本批抽中的编码器**现场 tokenization（`utils/collate.py:95-102`），产出 `{emb}_input_ids/{emb}_attention_mask` 键（`utils/collate.py:106`）→ DataLoader + TokenizedCollator（`train.py:467-486`）→ 训练步内 `process_batch` 逐编码器 GPU 前向（`utils/streaming_utils.py:135-145`）→ `ins = {emb: 归一化嵌入}` → translator。嵌入维度信息一路隐式流动：`get_sentence_embedding_dimension` 决定 adapter 宽度（`train.py:380/:397`），而 tokenizer 上限决定批内实际序列长（`utils/collate.py:89`）。

## 5 设计决策

- **最后一步 tokenization（推断）**：相比预计算嵌入，换编码器/换 max_length 零数据成本；代价是训练吞吐绑定 GPU 编码（`process_batch` 在训练循环内，`train.py:146-149`）。
- **每批抽编码器（设计+坑）**：`n_embs_per_batch` 让一个 batch 只用部分编码器（`utils/collate.py:76-77`），sup 侧可配（`train.py:453`）、unsup 侧硬编码 1（`train.py:461`）。但抽样表按 `idx // batch_size` 对齐批次（`utils/collate.py:83`）——DataLoader `shuffle=True`（`train.py:471`）时同一"逻辑批"的样本来自 dataset 的不相邻 idx，可能落到不同的 tok_name 桶，导致批内 tokenization 不一致；随仓配置没炸是因为训练集都是单编码器（len(tokenizers)==1 时 sample 只有一种结果）、双编码器的 valloader shuffle=False（`train.py:488-511`）——**多编码器训练集 + shuffle=True 是未验证路径**。`utils/collate.py:16` 的 TODO 也承认 tokenizer 混用未理顺。
- **死模块 cluster.py（坑）**：`make_cluster_sampler` 想用 cde 的域内聚类采样器给对比学习供负样本（`utils/cluster.py:22-37`，batch_size=2048/cluster_size=cfg.bs），但全仓零调用——对比学习线没做完的直接物证（与死掉的 `contrastive_loss_fn` 呼应，`utils/train_utils.py:66`）。
- **HF_FLAGS 白名单+透传（设计）**：18 个短名保常用模型版本钉死（`utils/model_utils.py:10-29`），透传兜底（`utils/model_utils.py:33`）让任意 HF 仓即插即用——gpt2 特例（`utils/model_utils.py:50-60`）实为"用 MiniLM 权重扮演 gpt2 池化基线"的命名伪装，读代码时别被骗。
- **gather 的本地直写**（`utils/dist.py:29`）：绕开 all_gather 梯度语义（注释 :16-19 的两个 issue），保证本地分片是**未经平均的原始梯度**——对比学习算 local loss 的标准手法，虽然当前主线没用到。
- **MODEL_PATH 死常量**（`utils/model_utils.py:7`）：指向 Meta 内网路径的历史残留，删掉不影响任何行为。

## 6 新人提示

- 加新数据集：在 `utils/streaming_utils.py:42-83` 的 elif 链里加分支，保持返回带 `text` 列的 Dataset，再在 toml 里写短名即可；mimic 是唯一走本地 `load_from_disk` 的例外（`train.py:438-446`）。
- 加新编码器：优先往 `HF_FLAGS` 加短名（`utils/model_utils.py:10`）；用透传名时确认 sentence-transformers 能加载该仓。
- 调 OOM 先降 `max_seq_length`——`utils/collate.py:89` 是 min 语义，配 tokenizer 上限一起决定 padding 长度；`utils/collate.py:90-93` 的 5 字符/token 截断只是防超长文本拖慢 tokenizer。
- 排查"批内 tokenization 不一致"问题时从 `utils/collate.py:64-67` 的抽样表与 `utils/collate.py:83` 的整除对齐入手，别先怀疑 collator。
- 换编码器前先量维度：`get_sentence_embedding_dimension`（`utils/model_utils.py:66`）的返回直接决定 adapter 宽度（`train.py:380/:397`）；CLIP 这类不上报维度的模型走 :72 的下钻分支，报错多半是模型结构变了。
- cluster.py/cde 依赖可直接无视；想清理死代码时连同 `MODEL_PATH`（`utils/model_utils.py:7`）与 `uni_loss_fn`（`utils/train_utils.py:42`）一起清。
- 数据集名与编码器名是两个命名空间：前者走 `load_streaming_embeddings` 的 20 短名表（`utils/streaming_utils.py:42-83`），后者走 `HF_FLAGS` 18 短名表（`utils/model_utils.py:10-29`）——toml 里写错一边的报错位置完全不同（NotImplementedError vs HF 下载失败），先分清是哪张表。

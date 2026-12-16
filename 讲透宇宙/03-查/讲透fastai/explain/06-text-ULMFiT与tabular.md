# 06 · fastai/text/ 与 tabular/collab：文本 ULMFiT 与表格协同

## 角色定位
text 子包（5 文件 + models/3，图谱 L09 层）实现 ULMFiT 路线的 NLP 迁移：语料上预训语言模型→目标任务上微调→分类头微调。tabular（6 文件）与 collab.py（L10 层）证明同一套 Learner/DataBlock/Callback 抽象在结构化数据上同样成立。三者合读可见框架底座的通用性边界。

## 内部结构
- **text/core.py**：分词协议。Sentencepiece/SubwordTokenizer（train_subwords 建词表）与 fastai 自家 Tokenizer；规则化处理（add_prefix_spaces 等 spec 规则链）；
- **text/data.py**（289 行）：`TextBlock`（L224）声明 "tokenize→numericalize" 两级变换；`LMDataLoader`（L76）把整批文档首尾拼接成连续流再切 batch——语言模型数据无"条目边界"的关键设计；`pad_input_chunk`/`sortedDL` 控制长度分组降低 padding 浪费；
- **text/models/**：`AWD_LSTM`（`awdlstm.py:96`，三层 LSTM+DropoutMask 家族：weight/input/hidden 三处正交 dropout，是 ULMFiT 论文原型）；transformer.py 的原生 TransformerLM（deprecated 状态，如今主推 `39_tutorial.transformers.ipynb` 直接用 HF）；
- **text/learner.py**：`TextLearner`（L107，加 Encoder 保存/加载语义）；`language_model_learner`（L235）默认 AWD_LSTM+逐层解冻（`freeze(-2)` 渐进）；`text_classifier_learner`（L257）装配 rnn 回调族（ModelResetter/MaskedLossCallback）+ SentenceEncoder 池化；
- **tabular/**：`TabularPandas`（`core.py:199`）持有 procs 预处理器管道——`Categorify`（L238，类别→连续编码自学习词表）、`FillMissing`（L292，缺失值填中位/众数并加 is_na 列）、Normalize；`TabularModel`（`model.py:38`）= 类别嵌入拼接 → BN → MLP，`emb_drop` 正则嵌入；`tabular_learner`（`learner.py:32`）默认 RMSE/CrossEntropy 按目标类型自选；
- **collab.py**：`EmbeddingDotBias`（L41）用户/物品各自嵌入做点积+bias，y_range 经 sigmoid 压缩保收敛（`CollabLearner` 薄封装）。

## 外部连接
- text 全建在 data/core 的 Datasets 与 callback/rnn（序列状态重置）上；AWD_LSTM 的 dropout 参数被 language_model_learner 的 drop_mult 统一缩放；
- tabular 与 pandas 深度耦合（TabularPandas 即 DataFrame 包装），procs 是 Transform 子类——与图像管线共用协议；
- huggingface 集成走 `nbs/74_huggingface.ipynb`（用 HF tokenizer 替换 TextBlock 前段）而非模型封装；
- medical/text.py 是小众扩展（临床文本），证明 text 栈可插拔。

## 数据流
语言模型线：原始文档列表 → TextBlock tokenize → numericalize 成 id 流 → LMDataLoader 拼流切块（seq_len 72）→ AWD_LSTM 三层 → 下一 token 交叉熵 → TextLearner.save_encoder 供下游。分类线：同一 tokenizer/词表 → text_classifier_learner 加载 encoder → SentenceEncoder（串联输出三池化：last/avg/max）→ 线性头。表格线：DataFrame → TabularPandas(procs+cat_names/cont_names/splitter/y) → .dataloaders → 嵌入+MLP。

## 设计决策
1. **LMDataLoader 拼流而非按条**：语言模型要长程依赖，条目边界是噪声——训练效率与语义双收益；
2. **drop_mult 一个旋钮缩放全部 dropout**：迁移微调时整体调正则强度，不必逐项找 AWD_LSTM 的七个 dropout 参数；
3. **逐层解冻（freeze(-1)→(-2)→(-3)）**：ULMFiT 核心技巧在 learner 工厂里做成默认节奏，配判别式学习率；
4. **tabular 的 procs 是数据变换不是特征工程 API**：Fit 在训练段学统计、Transform 应用全数据——与 sklearn pipeline 语义对齐但复用 Transform 协议；
5. EmbeddingDotBias 不上神经网络（除非换 EmbeddingNN）：协同过滤的强基线先跑赢深度模型是课程立场。

## 新人提示
- 语言模型微调 lr 与分类阶段差一个量级是常态（AWD-LSTM 对 lr 敏感，先 lr_find）；
- 词表必须与预训 encoder 一致（load_vocab），否则 id 错位静默掉点；
- TabularPandas 的 cat_names 里高基数类别嵌入维度用 rule of 50（min(50, n//2)）内建启发；
- collab 的 y_range 给 (0, 5.5) 比给 (0,5) 收敛稳（略超出边界让 sigmoid 不饱和）；
- 正本对照 `nbs/37_text.learner.ipynb`/`45_collab.ipynb`/`42_tabular.model.ipynb`，教程 `38_tutorial.text.ipynb`/`44_tutorial.tabular.ipynb`。

# explain-04 · 模型包装层（图谱层 5，6 文件）

## 1. 角色定位

通用解释器对「被解释模型」有一个硬协议：可调用、吃 numpy 文本/数组、吐 numpy 数组。`shap/models/` 的 6 个文件（1073 行）就是把不满足协议的对象适配成协议的**模型适配层**：基类 `Model`（`shap/models/_model.py:12`）负责最薄的包装与 torch 张量自动转 numpy（`shap/models/_model.py:25-29`），四个子类适配 HF 预训练模型（`TeacherForcing`，`shap/models/_teacher_forcing.py:16`）、文本生成（`TextGeneration`，`shap/models/_text_generation.py:10`）、因果/掩码语言模型打分（`TopKLM`，`shap/models/_topk_lm.py:10`）、分类管道（`TransformersPipeline`，`shap/models/_transformers_pipeline.py:7`）。`shap/models/__init__.py:7-13` 的 `__all__` 现数 5 项——文本/图像生成式解释（`shap/explainers/_explainer.py:161-169` 的自动包装）全部以此为支点。

## 2. 内部结构

**基类 `Model`（53 行）**。传入已是 Model 则解包 `inner_model` 防套娃（`shap/models/_model.py:17-18`），顺带拷贝 `output_names`（`shap/models/_model.py:22-23`）；`__call__` 识别 torch.Tensor 就 `.cpu().detach().numpy()`（`shap/models/_model.py:27-28`）——这一行是所有子类的兜底出口。save/load 块名 `shap.Model`、version=0（`shap/models/_model.py:31-35`、`shap/models/_model.py:45-53`）。

**`TransformersPipeline`（41 行）**：最简单的一个。管道输出的是 `[{"label":…,"score":…}]` 字典列表，`__call__`（`shap/models/_transformers_pipeline.py:28-41`）把它翻进 `label2id` 索引的零矩阵（`shap/models/_transformers_pipeline.py:32-37`），`rescale_to_logits=True` 时把概率经 `scipy.special.logit` 拉回对数几率（`shap/models/_transformers_pipeline.py:38-40`）。构造时 label2id 值统一转 int（`shap/models/_transformers_pipeline.py:21-22`）、output_names 取自 id2label 带 "Unknown" 兜底（`shap/models/_transformers_pipeline.py:26`）；单字符串 assert 拒绝（`shap/models/_transformers_pipeline.py:29-31`）。

**`TeacherForcing`（442 行，层 5 最大）**：文本生成解释的主力。签名 `(model, tokenizer, similarity_model, similarity_tokenizer, batch_size=128, device)`（`shap/models/_teacher_forcing.py:24-25`）——"similarity" 指 model-agnostic 场景：模型是黑盒函数时用替身 LM 算 log-odds。构造要点：pad_token 缺则回退 eos（`shap/models/_teacher_forcing.py:59-60`）；device 从 model.device 或 similarity_model.device 推断（`shap/models/_teacher_forcing.py:64-68`）；预训练与黑盒两分支（`shap/models/_teacher_forcing.py:72-86`）都内嵌一个 `TextGeneration` 存进 `self.text_generate`（`shap/models/_teacher_forcing.py:75` 与 `shap/models/_teacher_forcing.py:80`）——Explainer 随后拿它做 `OutputComposite` 的生成函数（`shap/explainers/_explainer.py:163`）；替身模型与 device 不一致直接断言（`shap/models/_teacher_forcing.py:94-100`）。

调用链四方法：`__call__(X, Y)`（`shap/models/_teacher_forcing.py:105-136`）先用 `Y[:1]` 刷新输出缓存再按 batch_size=128 分批（`shap/models/_teacher_forcing.py:124-135`）；`get_teacher_forced_logits`（`shap/models/_teacher_forcing.py:349-417`）分两路——encoder-decoder 右 padding、补 `decoder_start_token_id`（回退链 config→bos→decoder.bos→ValueError，`shap/models/_teacher_forcing.py:383-403`），推理后掐掉首位 logits（`shap/models/_teacher_forcing.py:409`）；decoder-only 左 padding（`shap/models/_teacher_forcing.py:412`）、按目标长度从尾部切片（`shap/models/_teacher_forcing.py:416`）。`model_inference`（`shap/models/_teacher_forcing.py:266-347`）里 decoder-only 路线手工拼 input_ids/attention_mask/position_ids（cumsum−1 再把 pad 位归零，`shap/models/_teacher_forcing.py:298-308`），并用 `inspect.signature` 过滤 forward 不认识的参数（`shap/models/_teacher_forcing.py:310-311`）。`get_logodds`（`shap/models/_teacher_forcing.py:233-264`）把 logits 过 softmax 再 `scipy.special.logit` 拉回「一对多」对数几率（`shap/models/_teacher_forcing.py:256-259`），按 output_ids 花式索引取目标列（`shap/models/_teacher_forcing.py:262-263`）。三个辅助：`update_output_names` 以 `np.array_equal` 判换行（`shap/models/_teacher_forcing.py:151`）、`get_outputs` 对 np.str_ 输入分词后按 keep_prefix/suffix 切边界（`shap/models/_teacher_forcing.py:188-196`）、`get_inputs` 在 model-agnostic 时先让黑盒吐句子（`shap/models/_teacher_forcing.py:218-220`）。

**`TextGeneration`（247 行）**：为每行解释生成目标句。`__call__`（`shap/models/_text_generation.py:66-96`）以「X 变没变」判缓存（`shap/models/_text_generation.py:80-84`）。生成主路径 `model_generate`（`shap/models/_text_generation.py:123-204`）：先读 config 里 `task_specific_params["text-generation"]` 的生成参数、并按「模型自身属性优先」删掉被覆盖的键（`shap/models/_text_generation.py:147-161`）；pt 分支 no_grad+`generate().detach().cpu().numpy()`（`shap/models/_text_generation.py:170-177`）；decoder 模型把输出里输入段切掉（`shap/models/_text_generation.py:193-195`），再按首尾特殊 token 各切一刀（`shap/models/_text_generation.py:196-203`，判定函数 `shap/models/_text_generation.py:206-228`）。给 `target_sentences` 时干脆把 inner_model 换成按 `explanation_row` 计数取句的 lambda（`shap/models/_text_generation.py:44-45`），`__call__` 每次生成后给计数器 +1（`shap/models/_text_generation.py:95`）。

**`TopKLM`（277 行）**：把因果/掩码 LM 改造成「top-k 候选 token 的 log-odds 输出模型」。`__call__(masked_X, X)` 是**双参数签名**（`shap/models/_topk_lm.py:66-94`）——正因如此它能配 `FixedComposite`（掩码器追加原始输入当第二参数）。换行检测在 `update_cache_X`（`shap/models/_topk_lm.py:109` 的 array_equal），新行才重算 top-k token ids 与 output_names（`shap/models/_topk_lm.py:113-134`，用户可用 `generate_topk_token_ids` 参数接管，`shap/models/_topk_lm.py:128-129`）。top-k 选取极简：`(-logits).argsort()[0, :k]`（`shap/models/_topk_lm.py:200`）；logits 取左 padding 后序列**末位**（`shap/models/_topk_lm.py:234`），position_ids 手工重建（`shap/models/_topk_lm.py:227-228`）。非 causal-LM 模型两次 NotImplementedError 拦截（`shap/models/_topk_lm.py:217-218`、`shap/models/_topk_lm.py:250-251`）。

## 3. 外部连接

- **上游自动包装（`shap/explainers/_explainer.py` 现读）**：四段递归重入 `__init__`——transformers Pipeline 对象先剥壳或包 `TransformersPipeline`（`shap/explainers/_explainer.py:136-158`）；masker 为 None 且模型已是 TransformersPipeline 时取其 tokenizer 当 masker 重来（`shap/explainers/_explainer.py:121-131`）；检测到 transformers LM 就自动包 `TeacherForcing` 并把 masker 换成 `OutputComposite(masker, model.text_generate)`（`shap/explainers/_explainer.py:161-163`）；已是 TeacherForcing 配 Text/Image 掩码器补 OutputComposite（`shap/explainers/_explainer.py:164-167`）；TopKLM 配 Text 掩码器补 FixedComposite（`shap/explainers/_explainer.py:168-169`）。TeacherForcing 包内唯一实例化点即此；TextGeneration 除 TeacherForcing 构造（`shap/models/_teacher_forcing.py:75`、`shap/models/_teacher_forcing.py:80`）外另在 `shap/explainers/_explainer.py:328` 实例化（grep 含 tests 现查）。
- **下游**：`TeacherForcing.__call__(X, Y)` 的双参签名正对 `OutputComposite` 追加的生成结果（层 4，见 explain-03）；所有子类的输出都流进 `MaskedModel` 的 link/加和性体系（层 3，见 explain-02）。
- **tests 消费**：`tests/models/test_teacher_forcing_logits.py`、`tests/models/test_text_generation.py`、`tests/explainers/test_explainer.py`（三类包装断言）、`tests/explainers/test_deep.py`（TransformersPipeline）。六文件均有测试覆盖，无死模块。

## 4. 数据流

以解释一句输入的生成式归因为例：`Explainer(model, tokenizer)` 构造时把模型包成 `TeacherForcing`、掩码器换成 `OutputComposite`（`shap/explainers/_explainer.py:161-163`）。解释第 1 行时，`TextGeneration.__call__`（经 `self.text_generate`）对原始输入生成目标句/ids 并缓存（`shap/models/_text_generation.py:90-95`）；此后每个联盟的掩码文本 X 与生成结果 Y 一起进 `TeacherForcing.__call__(X, Y)`（`shap/models/_teacher_forcing.py:105`）→ `get_inputs` 分词（model-agnostic 则黑盒先行，`shap/models/_teacher_forcing.py:218-220`）→ `get_teacher_forced_logits` 推理取对齐切片（`shap/models/_teacher_forcing.py:408-416`）→ `get_logodds` softmax→logit→按目标 token 取列（`shap/models/_teacher_forcing.py:256-263`）。TopKLM 流更短：`(masked_X, X)` 双参进 `__call__` → `get_lm_logits` 左 padding 取末位 logits（`shap/models/_topk_lm.py:223-234`）→ `get_logodds`（`shap/models/_topk_lm.py:155-162`）出 top-k 列的 log-odds，即该联盟下模型对每个候选 token 的倾向。

## 5. 设计决策

- **log-odds 是这层的统一度量**：三处 softmax→`scipy.special.logit` 的「一对多」换算（`shap/models/_teacher_forcing.py:256-259`、`shap/models/_topk_lm.py:155-158`、`shap/models/_transformers_pipeline.py:38-40`）把概率压回可加空间，与 SHAP 加和性直接对齐——概率空间里求 Shapley 值没有可加语义。
- **双参数模型签名 × 组合器配对**：TeacherForcing/TextGeneration 走 OutputComposite（追加**生成的** Y），TopKLM 走 FixedComposite（追加**原始的** X）——模型吃几个参数、第二参数从哪来，全由 `shap/explainers/_explainer.py:161-169` 的配对表决定，子类不感知组合器。
- **递归 `__init__` 重入代替工厂**：不建工厂函数，而是改参数再调一次自己（`shap/explainers/_explainer.py:122`、`shap/explainers/_explainer.py:138-158`）——校验/包装规则只写一份，代价是调试栈里有多层 `__init__` 帧会骗人。
- **行级缓存锚定首元素**：`Y[:1]`（`shap/models/_teacher_forcing.py:124`）与 `X[:1]`（`shap/models/_topk_lm.py:84`）都以批的第一行代表「当前解释行」，配合 array_equal 判变——逐行解释的隐式协议：批内多行同传时后面的行被忽略。
- **手工 position_ids 三处复刻**：左 padding 下 HF 不会自动给对位置，pt/tf 各写一遍 cumsum−1+pad 归零（`shap/models/_teacher_forcing.py:307-308`、`shap/models/_topk_lm.py:227-228`）——同一模式三文件各抄一份。

## 6. 新人提示

- **`TopKLM` 的序列化块名写错了但能用**：save/load 的块名都是 `"shap.models.TextGeneration"`（`shap/models/_topk_lm.py:258`、`shap/models/_topk_lm.py:271`）——两侧一致所以存取自洽，但按块名审计存档会张冠李戴；改块名即破坏旧档兼容。
- **三个文件共四处 `except RuntimeError as err: print(err)` 是吞错陷阱**：tf 分支设备不匹配时只打印不抛（`shap/models/_teacher_forcing.py:329-330` 与 `shap/models/_teacher_forcing.py:344-345`、`shap/models/_text_generation.py:191-192`、`shap/models/_topk_lm.py:247-248`），且 `outputs` 未赋值，下一行取 `.logits` 以 NameError 崩——报错与根因隔一行。
- **两个「假 pass」是历史决策化石**：`shap/models/_teacher_forcing.py:369-376` 与 `shap/models/_text_generation.py:137-145` 都是「条件成立→本该抛 ValueError→整段被注释只剩 pass」——is_encoder_decoder/is_decoder 全 False 的模型不会被拦下，会跑到更深处才以别的姿势失败。
- **`TopKLM` 构造即搬家**：pt 分支无条件 `inner_model.to(self.device)`（`shap/models/_topk_lm.py:62`），用户的模型对象被移到推断设备——TeacherForcing 只断言不搬（`shap/models/_teacher_forcing.py:94-100`），混用两类时注意设备状态被谁改了。
- **`get_inputs` 会临时改写共享 tokenizer 的 `padding_side` 再复位**（`shap/models/_teacher_forcing.py:225-230`、`shap/models/_topk_lm.py:179-182`）：同一 tokenizer 对象在别处并发使用时这是真实的状态污染风险。
- 自定义模型最省事：继承 `Model`、`__call__` 返回 numpy；输出是概率且要可加解释时参考 `TransformersPipeline` 的 logit 重标定（`shap/models/_transformers_pipeline.py:38-40`）。

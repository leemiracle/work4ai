# explain-03 · 掩码器体系（图谱层 4，9 文件）

## 1. 角色定位

掩码器回答 SHAP 的另一半问题：「把一个特征"去掉"到底意味着什么」。`Explainer` 算的是合作博弈的 Shapley 值，而玩家联盟的取值必须靠掩码器生成：它接收一个二值掩码加原始输入，产出「被遮蔽后」的模型输入。9 个文件（1474 行）给出 10 种导出掩码器（`shap/maskers/__init__.py:10-21` 的 `__all__` 现数 10 项）：表格数据的 `Independent`/`Partition`/`Impute`（同在 `shap/maskers/_tabular.py`）、文本 `Text`、图像 `Image`、恒等的 `Fixed`、以及三个组合器 `Composite`/`FixedComposite`/`OutputComposite`。基类 `Masker`（`shap/maskers/_masker.py:14`）只约定 `shape`/`clustering` 两个属性与 `__call__` 协议（`shap/maskers/_masker.py:23-24` 是空占位，子类必须覆写），另提供 True/False 简写掩码的 `_standardize_mask`（`shap/maskers/_masker.py:27-35`）。

## 2. 内部结构

**表格三兄弟（`shap/maskers/_tabular.py`，294 行）**。公共基类 `Tabular`（`shap/maskers/_tabular.py:19`）：`__init__`（`shap/maskers/_tabular.py:22-110`）先统一数据形态——DataFrame 记下 `feature_names` 并转纯数组（`shap/maskers/_tabular.py:49-52`）、`{"mean":…,"cov":…}` 字典压成单行（`shap/maskers/_tabular.py:54-57`）；背景超过 `max_samples`（默认 100）就调 `utils.sample` 子采样并打 log.warning（`shap/maskers/_tabular.py:59-69`）；`clustering` 与 `partition` 互斥（`shap/maskers/_tabular.py:82-83`），字符串 metric 走 `utils.hclust`（`shap/maskers/_tabular.py:86`）。`__call__`（`shap/maskers/_tabular.py:112-154`）双路径：整数掩码是增量掩码，直接下沉 `_cutils._delta_masking`（`shap/maskers/_tabular.py:130-141`——文件头 `shap/maskers/_tabular.py:8-10` 注释解释了为什么这行要 `type: ignore`：nanobind 的 stub 生成器跳过下划线开头的名字，`_cutils.pyi` 里没有它的声明）；布尔掩码则一行公式 `x*mask + self.data*~mask`（`shap/maskers/_tabular.py:148`）——这正是 Independent 的语义：遮蔽＝换成背景值。`invariants` 用 `np.isclose` 判定哪些特征换了背景也不变（`shap/maskers/_tabular.py:180`），MaskedModel 靠它省模型调用。三个子类：`Independent`（`shap/maskers/_tabular.py:215`，clustering=None）、`Partition`（`shap/maskers/_tabular.py:237`，默认 `clustering="correlation"`，把特征按层级打包成 Owen 环游戏的玩家组）、`Impute`（`shap/maskers/_tabular.py:273-294`）——**只有 `__init__` 没有 `__call__`**，继承的是基类空占位，直接调用返回 None；类注释 `shap/maskers/_tabular.py:273` 自承「应继承 Tabular」，实际唯一包内用户是 LinearExplainer 的自动包装（`shap/explainers/_linear.py:139`、`shap/explainers/_linear.py:144`）。

**模态两件**。`Text`（`shap/maskers/_text.py`，559 行）：`__init__`（`shap/maskers/_text.py:31-115`）不传 tokenizer 就用内置 `SimpleTokenizer`（`shap/maskers/_text.py:52-53`，按 `\W+` 切词，类在 `shap/maskers/_text.py:364-389`）；用空串探测边界 token 定 `keep_prefix/keep_suffix`（`shap/maskers/_text.py:70-73`）；mask_token 回退链：tokenizer 的 `.mask_token` → 字符串 `"..."`（`shap/maskers/_text.py:80-87`）；`immutable_outputs=True`（`shap/maskers/_text.py:115`）声明输出不会被后续调用改写，MaskedModel 因此跳过深拷贝。`__call__`（`shap/maskers/_text.py:117-177`）：prefix/suffix 强制保留（`shap/maskers/_text.py:122-127`）、sep_token 永不掩（`shap/maskers/_text.py:139`）、连续掩码按 `collapse_mask_token` 折叠成一个 mask 串（`shap/maskers/_text.py:143-147`）、sentencepiece 的 `▁` 替换成空格再折叠多余空白（`shap/maskers/_text.py:153-159`）。`token_segments`（`shap/maskers/_text.py:183-227`）优先走 `offset_mapping` 快路径，异常回退 `convert_ids_to_tokens`/逐 id `decode`（`shap/maskers/_text.py:198-203`）。`clustering` 是方法不是属性（`shap/maskers/_text.py:229-261`）：先给词中段重加 `##` 再调本文件的 `partition_tree`（`shap/maskers/_text.py:519-559`，按 merge_score 贪心合并 TokenGroup，负分簇 +10 钉死永不拆开 `shap/maskers/_text.py:555-557`），最后把聚类高度整体重标定为簇大小（`shap/maskers/_text.py:258-259`）。`Image`（`shap/maskers/_image.py`，236 行）：cv2 可选导入（`shap/maskers/_image.py:10-13`）；`shape=(1, np.prod(input_shape))`——单样本平均（`shap/maskers/_image.py:43-46`）；四种 mask_value：常量数组、`blur(kx,ky)`、`inpaint_telea`、`inpaint_ns`（解析在 `shap/maskers/_image.py:52-60`）；blur 模式用 `id(x)` 判缓存失效（`shap/maskers/_image.py:98-104`）；inpaint 在全遮蔽时跳过 cv2 直接均值填充（`shap/maskers/_image.py:119-122`）；构造即生成轴对齐递归切分的像素聚类树（`shap/maskers/_image.py:132-147`），实现函数 `_jit_build_partition_tree`（`shap/maskers/_image.py:171`）名字里的 `_jit_` 是 numba 时代遗迹，如今是纯 heapq 循环（`shap/maskers/_image.py:223-224`）。

**组合三件**。`Fixed`（`shap/maskers/_fixed.py:11-34`）恒等返回 `([x],)`（`shap/maskers/_fixed.py:29-30`），用于标签这类「是输入但不该被归因」的参数。`FixedComposite`（`shap/maskers/_fixed_composite.py:7`）把被包装掩码器的 8 个属性拷贝过来（`shap/maskers/_fixed_composite.py:27-39`），`__call__` 在遮蔽输出后追加原始 args（`shap/maskers/_fixed_composite.py:41-50`）——TopKLM 文本解释自动用它包装（`shap/explainers/_explainer.py:169`）。`OutputComposite`（`shap/maskers/_output_composite.py:5`）追加的是 `model(*args)` 的输出（`shap/maskers/_output_composite.py:45-55`），TeacherForcing/TextGeneration 生成式解释自动用它（`shap/explainers/_explainer.py:163`、`shap/explainers/_explainer.py:167`）。`Composite`（`shap/maskers/_composite.py:10`）合并多个不同输入的掩码器，docstring 自承 "not yet implemented"（`shap/maskers/_composite.py:13`）：构造时反射各子掩码器 `__call__` 的 `co_argcount` 推参数数（`shap/maskers/_composite.py:24-33`）；两个非空聚类合并直接 `NotImplementedError`（`shap/maskers/_composite.py:146-149`）。

## 3. 外部连接

- **上游**：所有掩码器被 `Explainer(model, masker)` 持有；自动分派读 `masker.shape` 与 `clustering`（Independent ≤10 特征→exact、Partition ≤32→exact 等阈值在 `shap/explainers/_explainer.py` 层 6 详见 explain-05）。文本/图像模态经 `shap/explainers/_explainer.py:161-169` 的判断自动换 `OutputComposite`/`FixedComposite` 包装。
- **下游 C++**：`Tabular` 的增量掩码路径调 `shap/_cutils` 的 `_delta_masking`；`MaskedModel.make_masks` 消费 `clustering` 生成稀疏掩码矩阵（层 3，见 explain-02）。`Text.clustering`/`Image.clustering` 产出的树最终都被 PartitionExplainer 的 Owen 循环吃掉。
- **消费关系**（grep -rln 含 tests 现查）：`Impute` 唯一包内消费者＝`shap/explainers/_linear.py:139-144`；`Fixed` 包内仅导出无调用方（仅见于未入图的 tests：test_composite/test_linear）；`FixedComposite` 被 benchmark 两处拆包取底层掩码器（`shap/benchmark/_sequential.py:75`、`shap/benchmark/_explanation_error.py:84`）；`merge_closest_groups`（`shap/maskers/_text.py:505-516`）与 `post_process_sentencepiece_tokenizer_output`（`shap/maskers/_text.py:392-395`）**全仓零调用方**——`partition_tree` 在 `shap/maskers/_text.py:531-533` 内联重算了 scores 而没有复用它。
- 序列化：Tabular/Text/Image/两 Composite 全部实现 `save`/`load`，块名 `shap.maskers.<类>`，均 version=0（如 `shap/maskers/_tabular.py:187`、`shap/maskers/_text.py:343`）。

## 4. 数据流

以一次 `Partition` 调用为例：解释器把联盟编码成掩码（exact/partition 内核产出的是增量整数序列）→ `Tabular.__call__` 发现整数 dtype 走增量路径（`shap/maskers/_tabular.py:120`）→ `_delta_masking` 在 C++ 里逐掩码翻位、同步维护 `varying_rows_out`（哪些背景行真的变了）→ 返回 `(masked_inputs, varying_rows)` 二元组（`shap/maskers/_tabular.py:145`）。布尔路径则改写共享缓冲 `_masked_data`（`shap/maskers/_tabular.py:148-149`）返回单元素元组——所以 Tabular **不是** immutable_outputs，MaskedModel 每次都要深拷贝防覆写。文本流：`Text.__call__` 先 `_update_s_cache` 缓存分词（`shap/maskers/_text.py:119`、缓存体 `shap/maskers/_text.py:300-305`），按掩码拼出被遮蔽字符串，返回 `(np.array([out]),)`（`shap/maskers/_text.py:177`）；生成式场景经 `OutputComposite` 把模型输出并排追加，模型签名因此吃到 (masked_text, generated_ids) 两参数——`shap/explainers/_explainer.py:327` 专门为这种双参数 OutputComposite 做了特判。

## 5. 设计决策

- **「遮蔽」定义外置**：SHAP 论文里的 missing 不在实现里硬编码，而是掩码器多态——Independent 换背景值、Text 换 mask token、Image 换模糊/修复、Fixed 不换。代价是归因语义随掩码器漂移，同一模型换 masker 结果不可比。
- **增量掩码下沉 C++**：Tabular 是唯一 `supports_delta_masking=True` 的掩码器（`shap/maskers/_tabular.py:105`），整数序列协议 + noop 哨兵让 2^M 联盟的掩码生成从 Python 循环变成一次 native 调用。
- **immutable_outputs 双刃**：Text/Image 声明输出不可变（`shap/maskers/_text.py:115`、`shap/maskers/_image.py:70`）省深拷贝；但 Image 的 blur 缓存以 `id(x)` 判失效（`shap/maskers/_image.py:98-104`）——CPython 复用对象地址时可能撞上陈旧缓存，这是 id() 作 key 的经典风险。
- **自动包装收在 Explainer 构造里**：文本模态的三种包装（TeacherForcing→OutputComposite、TopKLM→FixedComposite）集中在 `shap/explainers/_explainer.py:161-169`，用户传纯 Text/Image 掩码器即可，组合器基本是内部协议而非用户 API。
- **聚类高度重标定**：文本/图像聚类树的「距离」是启发式 merge score，`Text.clustering` 干脆把高度替换成归一化簇大小（`shap/maskers/_text.py:258-259`）——承认启发式分数不可跨树比较，只用形状信息。

## 6. 新人提示

- **别直接调 `Impute` 实例**：它没有 `__call__`（`shap/maskers/_tabular.py:273-294`），裸调静默得 None；它只是 LinearExplainer 的协方差数据源，注释里「继承 Tabular」的 TODO 未做。
- `merge_score` 有个恒真 bug：`shap/maskers/_text.py:475` 用 Token 对象对 `closers` 字符串字典做 `not in`，Token 没定义 `__eq__`，判断永真，本想给的 -2 惩罚对所有满足 `group1[0].s in openers` 的组都生效；同文件 `shap/maskers/_text.py:512` 处的正确写法（先取 `.s`）可对照。
- 全遮蔽图像走的是均值捷径（`shap/maskers/_image.py:119-122`）——如果你在调试 inpaint 效果，记得这条路径根本不调 cv2。
- 自定义掩码器最低要求：覆写 `__call__` 返回元组、给 `shape=(背景行数或 None, 掩码列数)`；想让 MaskedModel 省模型调用就实现 `invariants`；输出若不可变记得声明 `immutable_outputs=True`。
- `Composite` 是半成品（`shap/maskers/_composite.py:13` 自承），两个非空聚类的合并会 NotImplementedError（`shap/maskers/_composite.py:146-149`）——多输入场景目前靠 FixedComposite/OutputComposite 两种「追加式」组合撑着。
- `Text` 默认 mask token 是 `"..."`（`shap/maskers/_text.py:87`），tokenizer 有 `.mask_token` 时才用 `<mask>` 类 token；对比实验要固定这个变量。

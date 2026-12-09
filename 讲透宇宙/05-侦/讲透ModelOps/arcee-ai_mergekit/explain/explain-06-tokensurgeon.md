# explain-06 · token 外科：mergekit-tokensurgeon（图谱层「token 外科 tokensurgeon」）

覆盖文件：`mergekit/scripts/tokensurgeon.py`（846 行 CLI 主程序）＋ `mergekit/tokensurgeon/` 八模块——`__init__.py`（26 行）、`common_interpolation.py`（126 行）、`magikarp.py`（108 行）、`omp.py`（312 行）、`pca.py`（66 行）、`rope_helpers.py`（264 行）、`subword.py`（61 行）、`token_basis.py`（131 行）。

## 1 角色定位

tokensurgeon 解决的问题与 tokenizer 对齐（explain-05）不同：**把一个模型的词表整体换成另一个模型的词表**（"vocabulary surgery"）。CLI 三参数 `model donor out_path`（tokensurgeon.py:567-569）——model 是本体（保留隐藏层权重），donor 贡献目标词表；输出模型拥有 donor 的 tokenizer 与词表规模、model 的其余一切。对每个 donor token：能在 model 词表里精确/字节/前缀匹配的直接搬旧行；匹配不上的用九种近似方法之一**从共享词表的对应关系里「翻译」出嵌入**（tokensurgeon.py:71-81 的 ApproximationMethod 枚举）。启动即警告实验性（`:675`）。

数学上的统一视角：共享词表的 token 在两个嵌入空间里各有一个点，构成「空间 A↔空间 B」的标定点对；新 token 在 donor 空间的嵌入已知，问题变成「它在 model 空间该是什么」。九种方法就是九种跨空间映射估计——kNN 插值（common_interpolation）、OMP 稀疏重构（omp）、PCA+Procrustes 旋转（pca）、RoPE 感知匹配追踪（omp.batch_mp_rope＋rope_helpers）、共享稀疏基（token_basis）、子词组合（subword）、以及 mean/zero/randn/john_hewitt 四个基线。

## 2 内部结构

**CLI 主程序（tokensurgeon.py）**：`TokenSurgeonOptions :84-95`（method 默认 COMMON_INTERPOLATION `:88`，但 CLI 默认 OMP `:590`——两处默认不一致）；`get_arch_info :98-105`（JSON 查不到就 auto 推断兜底）；`get_embedding_info :108-134` 从 pre/post_weights 里各找唯一带词表轴的 `.weight`（多模块模型直接拒 `:113-114`）；`get_stuff :144-183` 加载归一化词表＋嵌入/lm_head（`vocabulary_views` 转轴＋必须二维 `:173-182`）；`remap_auxiliary_vocabulary :186-201` 给词表偏置等辅助张量按 token 重排、新 token 置零；`match_byte_token :204-223`（单字符 ↔ `<0xHH>` 字节 token 双向匹配）；`match_prefix :226-232`（用 normalization 的 token_prefixes 找最长在场前缀）；`get_out_arch_info :235-259` 改写输出 config 的 vocab_size＋从 donor 拷 pad/eos/bos 等 6 键 `:249-258`；`john_hewitt_init :262-286`（协方差采样，非正定时降级 randn——注意 `:274` `len(num_new_tokens)` 对 int 取 len 是潜在 bug，见 §6）；`compute_new_embeddings :289-422` 九方法分发（共享词表按 donor id 排序对齐 `:326-338`；STB 分支做最小二乘投影＋debug 重构误差 `:393-420`）；`build_embedding_matrix :425-556` 主装配——安全词表（越界 id 剔除＋并入 junk `:442-464`）、STB 先算基 `:466-474`、四桶分类循环 `:485-506`（exact/byte/prefix/to_approximate 计数进 TokenAssignmentStats `:49-68`）、分批近似＋noise/scale 后处理 `:520-547`、junk 置零 `:548-555`；CLI 选项 `:566-656`（k=64、`--approximation-method` 默认 omp、weight-scheme、prefix/byte-match 三态 AllowMatch `:559-563`、`--magikarp` 过滤欠训练 token）；`main :657-846`——magikarp 预过滤 `:706-739`、嵌入与 lm_head 各跑一次 build `:741-787`、TensorWriter 逐权重写盘（其余权重从 model 直拷＋辅助词表张量重排 `:818-825`）、存 config＋donor tokenizer `:834-841`。

**common_interpolation.py**：`DistanceMetric :13-15`＋`WeightingScheme :18-21`（distance_proportional/barycentric/least_squares）；`approximate_from_landmarks :24-55` 三种权重（1/d 归一 `:41-46`、重心坐标 `:47-48`、lstsq `:49-52`）；`barycentric_weights :58-72` 用增广矩阵解「权重和为 1」约束；`common_interp_approximate :81-126` kNN 检索（cdist 或 1-cosine `:93-98`、topk 最小 `:101-103`、k=None 全集 `:104-108`）＋debug 重构误差 `:118-125`。

**magikarp.py**：`well_trained_tokens :11-108`（docstring 引 arXiv:2405.05417 "Fishing for Magikarp"）——未用索引=词表外＋`unused_token`/`reserved_special_token` 命名嗅探 `:33-40`；三重过滤：embed 的欧氏范数低于 1% 分位 `:54-64`、embed 与「未用均值」余弦高于阈值（钳 0.5 下限）`:66-80`、lm_head 同款 `:85-102`。

**omp.py**：`batch_omp :14-114` 批量正交匹配追踪——增量 QR（首步初始化 `:68-71`、后续投影残差正交化 `:72-84`）、每 256 步重正交化防漂移 `:86-90`、三角回代解最终系数 `:100-104`。`batch_mp_resets :117-199` 带随机重置的匹配追踪（前 k 步标准 MP、后续随机换点 `:157-197`）——**全仓零调用方**（仅定义，__init__ 不导出），实验残留。`batch_mp_rope :202-312` RoPE 感知版：每个选中原子先估位置 id（正负残差各估一次取小 `:251-267`）、对原子施加 donor 侧 RoPE 再算系数 `:269-284`、末尾可选最小二乘精修 `:286-299`、在 model 侧用 model 的头数/RoPE base 重新施加同位置旋转 `:301-310`。注意签名标 `-> torch.Tensor`（`:213`）实际返回四元组 `:312`。

**pca.py**：`landmark_pca_approximate :11-66`——两侧 `torch.pca_lowrank`（q=min(d_a,d_b) `:45-46`）投影到公共维、SVD 解 Procrustes 旋转 `:52-56`、目标点走 PCA→旋转→逆 PCA `:58-61`。

**rope_helpers.py**：`llama_rope_rotationmat :6-29`（显式旋转矩阵，未被主链路用）；`estimate_theta :40-75`（逐头逐维角 atan2）；`estimate_position_id :78-120`（加权平均的位置估计）；`estimate_position_id_projection :123-144`（投到 inv_freq 基上的估计）；`estimate_pos_id_best :186-235`——**`:193-199` 提前 return**，后面 `:200-235` 的「两种估计比误差择优」逻辑是死代码；`apply_rope_theta :147-183` 与 `apply_rope :238-264` 半维旋转实现。

**subword.py**：`SubwordMethod :13-17` 四法；`subword_approximate :20-61`——用 model 自己的 tokenizer 把目标 token 文本切成子词 id，mean/sum/加权（embed 侧末词最重、lm_head 侧首词最重 `:42-51`）/首尾 `:52-58` 组合已有嵌入。

**token_basis.py**：`sparse_linear_basis :12-66`——协方差 SVD 取前 d 主向量 `:40-41`，再用 batch_omp 把每个主向量近似成 k 个真实嵌入的稀疏组合 `:44-49`；`compute_token_basis :69-131` 取共享词表（剔 junk `:91-97`）、选较窄侧做基源 `:103-108`、两侧用同一组 indices+weights 组合出「语义对齐的双基」`:110-130`。

**__init__.py**：`:4-13` 再导出十名，`__all__ :15-26`。

## 3 外部连接

- **CLI 入口**：pyproject 的 `mergekit-tokensurgeon = "mergekit.scripts.tokensurgeon:main"`（pyproject.toml:47 工具表）；`add_merge_options`（`:656`）复用 MergeOptions 的 device/lazy_unpickle/transformers_cache 等。
- **架构层依赖**：`arch_info_for_config`＋`infer_architecture_info`（`:15-20`）拿嵌入/lm_head 的 WeightInfo；写盘走 `ConfiguredModelArchitecture.all_weights()` 遍历。
- **IO 层复用**：`LoaderCache`（`:22-24`）读 model/donor 张量；`TensorWriter`（`:25`、`:798-804`）写输出——与主合并完全同一套 out-of-core 写盘。
- **tokenizer 层依赖**：`normalized_vocabulary/token_prefixes/NormalizedToken`（`:27-31`）——normalization.py 的 ▁/Ġ 归一化是匹配质量的前提（embed 与 donor 词表前缀风格不同也能对上）。
- **vocabulary.py**：`vocabulary_views` 三处消费（`:44`、`:174`、`:178`、`:194`）。
- **magikarp 与主合并无关**：只在 tokensurgeon CLI 的 `--magikarp` 分支用（`:706-739`），过滤结果同时影响标定点集（orig_vocab 收窄）与 junk 置零列表。
- **测试面**：tests/（未入图）有 tokensurgeon 回归；`batch_mp_resets` 无任何调用方（含测试，grep 实证）。

## 4 数据流

主数据流一条直线（main :657-846）：

1. **准备**：双方 `get_stuff`（归一化词表＋词表轴转 0 的嵌入/lm_head）→ magikarp 可选收窄 → `build_embedding_matrix` 两次（embed 与 lm_head 独立，junk 共享）。
2. **四桶分配**（`:485-506`）：遍历 donor 词表——exact（token 归一化后在 model 词表在场）→ 直拷 model 行；byte（`a` ↔ `<0x61>`）→ 直拷；prefix（最长前缀在场）→ 直拷；其余进 new_tokens。
3. **跨空间翻译**（compute_new_embeddings）：构造共享词表点对（donor 空间坐标 = donor_embed[共享行]，model 空间坐标 = orig_embed[共享行]）→ 对每个 new token 的 donor 嵌入用所选方法估 model 侧坐标 → 分批写进结果矩阵（可加噪声/缩放 `:540-543`）。
4. **落盘**：TensorWriter 逐 WeightInfo 写——嵌入/lm_head 用新矩阵（movedim 回原轴 `:806-817`），辅助词表张量按 token 重排 `:818-825`，其余权重从 model 原样搬运；最后写改过 vocab_size 的 config＋donor 的 tokenizer 文件。

RoPE 方法的数据流分支（batch_mp_rope）：donor 空间的匹配阶段对选中原子施加**估计出的位置旋转**（等价于在「旋转群轨道」上做原子库），系数在旋转后空间解；输出侧用 model 的 num_heads/head_dim/rope_base 重放同一旋转——这让它对「两模型 RoPE 几何不同」的场景比普通 OMP 稳。

STB 分支的流不同：先在共享词表上算「稀疏组合双基」（同一组 token 组合系数，两侧各自组合）→ 新 token 在 donor 侧解 lstsq 得组合系数 → 直接用同一系数组合 model 侧基 `:405-420`——本质是「共享语义坐标系」的换算。

## 5 设计决策

- **为什么独立于主合并**：词表手术是「单模型预处理」而非「多模型合并」——不进任务图、不做方法注册，CLI 直调函数。但 IO/架构/归一化三层全部复用，说明它是「同一条数值流水线上的另一把手术刀」。
- **四桶优先级**：精确 > 字节 > 前缀 > 近似。直拷永远优于估计（零误差），近似只兜底——`--prefix-match/--byte-match` 默认 NO（`:621/:629`）而 AllowMatch 有 lm_head/embed 单侧三态（`:559-563`）：嵌入与 lm_head 的匹配策略可以不同（前缀匹配对 lm_head 往往更安全）。
- **九方法保留全部**：mean/zero/randn/john_hewitt 四个基线与五个正经方法并存——这是消融友好的设计，research 工具属性强。CLI 默认 omp 而 Options 默认 common_interpolation（`:590` vs `:88`）暴露了两层默认值各自演化的痕迹。
- **OMP 的增量 QR＋周期重正交**（omp.py:49-90）：k=64 时逐列 Gram-Schmidt 的数值漂移会让「正交」名存实亡，每 256 步 torch.linalg.qr 重算——比每次全量 QR 便宜、比从不重正交稳。
- **magikarp 的三重过滤阈值全部从数据分位数来**（magikarp.py:57/71/90）：不假设绝对尺度，只假设「未用 token 的分布可从已知未用者外推」；余弦阈值钳 0.5 下限（`:75-77`）防「未用 token 太少时分位数无意义」。
- **subword 的 embed/lm_head 加权方向相反**（subword.py:44-47）：输入嵌入里**末**个子词最重要（预测的延续），输出头里**首**个子词最重要（预测的起点）——方向感来自对两种矩阵语义的理解，不是拍脑袋。
- **`trust_remote_code=True` 硬编码**（`:511`/`:516` 的 donor/orig tokenizer 加载，与 `:156`/`:203` 的 False 对比）：手术中途需要 tokenizer 切子词，作者选择默认信任而非失败——安全边界让位于工具可用性，与 MergeOptions 里 trust_remote_code 的显式 Dangerous Options 分组（options.py:135）态度不一致，值得留意。
- **batch_mp_rope 的注释性返回**（omp.py:312 返回 `targets - residuals` 作第四元）：把「目标中尚未解释的部分」也交回调用方，tokensurgeon.py:363 收四元组——签名注解（`:213`）没跟上，是类型债不是行为 bug。

## 6 新人提示

1. **三个潜在 bug（源码实证，主链路可避开）**：① `john_hewitt_init` 非 PD 降级分支 `torch.randn(len(num_new_tokens), ...)`（tokensurgeon.py:274）对 int 取 len 会 TypeError——选 john_hewitt 且协方差非正定时必炸；② `compute_token_basis` 签名末参是 `k: int`（token_basis.py:75）但调用方传的是整个 `options` 对象（tokensurgeon.py:466-474）——STB 方法一跑就在 `assert k <= num_pts` 处 TypeError；③ `estimate_pos_id_best` 提前 return（rope_helpers.py:193-199）使择优逻辑 `:200-235` 成死代码（行为仍正确，只是永远只用投影估计）。
2. **`batch_mp_resets` 是孤儿**（omp.py:117-199）：无调用方无导出，读代码时跳过；想要「带重置的 MP」得自己接。
3. **方法选型**：默认 omp 是质量/速度折中；词表差得远（共享词少）时 landmark_pca 更稳（PCA 维度钳到较窄侧）；两模型只是 RoPE 配置不同（头数/theta 不同）优先 mp_rope；快而糙用 subword mean。
4. **`--magikarp` 的语义**：开启后共享标定集收窄到「双方都训好了的 token」（tokensurgeon.py:723-731），junk 列表扩大（置零行变多）——输出词表不变，但更多行是零初始化；适合 donor 词表里有大量垃圾 token 的场景。
5. **输出模型的 config 记得检查**：`get_out_arch_info` 只拷 6 个特殊 token 键＋vocab_size（`:249-258`）——generation_config 等其他文件不在搬运范围，需要的话手工补。
6. **性能**：kNN/OMP 的 N 是共享词表大小（万级）、D 是隐藏维（千级）、B 是新 token 数——`--batch-size` 默认 512（`:613`）控制显存峰值；`--cuda`（MergeOptions）下 cdist/topk 全走 GPU。
7. **与 explain-05 的关系**：合并场景里 tokensurgeon 是 PermutedVocabulary 的「重型替代」——普通 merge 用 tokenizer 对齐就够；要把模型换到完全不同族的 tokenizer（跨语言/跨 tokenizer 族）才动手术刀。normalization 层两个场景共用。
8. **图谱对应**：本篇＝图谱层「token 外科 tokensurgeon」（8 文件）＋ scripts/tokensurgeon.py（CLI 脚本层的一员，本篇是该脚本的完整深读）。

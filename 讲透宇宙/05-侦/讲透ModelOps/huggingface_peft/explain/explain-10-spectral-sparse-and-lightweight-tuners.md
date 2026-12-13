# explain-10 · 谱域、稀疏支撑与轻量旁路适配器

> 覆盖图谱层 11＋12 共 51 文件：层 11 `c3a` 5、`miss` 4、`fourierft` 4、`shira` 5、`supertuning` 4、`waveft` 7；层 12 `ia3` 5、`beft` 4、`ln_tuning` 4、`trainable_tokens` 4、`shadow` 5。

## 1. 角色定位

前几层都在权重空间改 delta，本篇十一包换战场：前三包把可训练参数搬进变换域——FourierFT 训 2D 傅里叶谱的稀疏系数、WaveFT 训小波系数、C3A 用 FFT 域块循环卷积参数化（`src/peft/tuners/c3a/utils.py:28`）。中间三包在权重空间选稀疏支撑：MiSS 分块共享、SHiRA 用 `r*(in+out)` 个随机坐标（`src/peft/tuners/shira/layer.py:113`）、Super-Tuning 按幅值 topk 选支撑。后五包干脆不动权重矩阵：IA3 只乘逐通道缩放向量、BEFT 只训 bias、ln_tuning 整层复制、trainable_tokens 只换嵌入行、shadow 给解码器/扩散模型挂影子骨干。同一动机：参数量与表达力不必绑在稠密低秩上。

## 2. 内部结构

**FourierFT（谱域）。** 只训 `n_frequency` 个谱位置——由 `random_loc_seed` 播种的 `randperm` 确定性选出。`get_delta_weight`（`src/peft/tuners/fourierft/layer.py:94`）先建 `(out, in)` 全零稠密谱、按索引散射系数再 `torch.fft.ifft2(...).real * scaling`——注释明言 ifft2 不支持 fp16/bf16（`src/peft/tuners/fourierft/layer.py:95`）。`init_weights` 默认 `False` 即 `torch.randn` 非零起步（`src/peft/tuners/fourierft/config.py:177`）——与多数 tuner 相反。两处边角：forward 的 `x = x.to(delta_w.dtype)` 覆写循环变量（`src/peft/tuners/fourierft/layer.py:187`，多适配器复用已转型输入）；`supports_lora_conversion` 对 Conv1D 返回 False、注释解释 delta 供 forward 直用故不转置（`src/peft/tuners/fourierft/layer.py:193`）。模型侧 TypeError 文案只写 `torch.nn.Linear` 漏了 Conv1D（`src/peft/tuners/fourierft/model.py:111`）；配置校验三段 ValueError 在 `__post_init__`（`src/peft/tuners/fourierft/config.py:188`）。

**WaveFT（小波域）。** 结构同 FourierFT、逆变换换成 2D 逆小波。最大的坑是**小波族三表失配**：`constants.py` 的 `WAVELET_REDUCTIONS` 有 74 族（`src/peft/tuners/waveft/constants.py:21`，db1-38/sym2-20/coif1-17），配置校验把它当合法域（`src/peft/tuners/waveft/config.py:262`）；但 `_WAVELET_COEFFS` 只实现 24 族（`src/peft/tuners/waveft/wavelet.py:135`，db1-10/sym2-10/coif1-5）——50 个族过配置校验、运行时抛 Unknown wavelet name（`src/peft/tuners/waveft/wavelet.py:69`）；反向 `"haar"` 被实现接受（`src/peft/tuners/waveft/wavelet.py:63`）却被配置拒。预算分配按面积：`_calculate_proportional_parameters`（`src/peft/tuners/waveft/model.py:35`）把全局 `n_frequency` 按各层 in×out 占比分摊。`n_frequency` 默认两套口径：config 2592（`src/peft/tuners/waveft/config.py:93`）vs 层签名 1000（`src/peft/tuners/waveft/layer.py:209`）；TypeError 文案同样漏 Conv1D（`src/peft/tuners/waveft/model.py:158`）。`waverec2d.py` 衍生自 PyTorch-Wavelet-Toolbox，**EUPL v1.2 许可与仓主体 Apache 2.0 不同**（`src/peft/tuners/waveft/waverec2d.py:4`）。

**C3A（FFT 块循环卷积）。** 可训练核形状 `(out//bs, in//bs, bs)`、强制 fp32——注释解释 FFT 仅 fp32 广泛支持（`src/peft/tuners/c3a/layer.py:83`）。`BlockCircularConvolution` 是自定义 autograd Function，forward/backward 都在 FFT 域 einsum 完成块循环卷积、不物化稠密阵（`src/peft/tuners/c3a/utils.py:28`）；merge 用 `get_circulant_fast` 展开稠密块循环矩阵（`src/peft/tuners/c3a/utils.py:19`）。`init_weights` 语义与多数家族相反：字段默认字符串 `"xavier_uniform"`（`src/peft/tuners/c3a/config.py:115`），`reset_c3a_parameters` 里 `True` 直接 return 保持零核、`False` 与 `"xavier_uniform"` 同支（`src/peft/tuners/c3a/layer.py:96`、`src/peft/tuners/c3a/layer.py:102`）。`block_size_pattern` 按模块名点分后缀正则匹配定制每块大小、失配回落全局默认（`src/peft/tuners/c3a/model.py:66`）。目标模块映射常量被赋值两次（`src/peft/utils/constants.py:112` 与 `src/peft/utils/constants.py:150`，后者覆盖前者）。

**MiSS（分块共享）。** 全称 Matrix Shard Sharing（`docs/source/package_reference/miss.md`，未入图），但 docstring 仍写 "Creates Householder reflection adaptation (MiSS)"——从 HRA 拷贝后只改论文链接没改方法名（`src/peft/tuners/miss/model.py:40`）。同类残留：config 的 `r` 注释仍提醒取偶数（`src/peft/tuners/miss/config.py:73`），但 `reset_miss_parameters` 全零初始化、根本不看奇偶（`src/peft/tuners/miss/layer.py:118`）。`unmerge` 的 `elif "mini"` 与 `else` 两分支逐行相同（`src/peft/tuners/miss/layer.py:227`）——死代码重复。`get_delta_weight_miss` docstring 自述返回完整权重非 delta（`src/peft/tuners/miss/layer.py:277`）；forward 允许同层同时激活 `bat`（改权重）与非 `bat`（加输出 delta）两类适配器（`src/peft/tuners/miss/layer.py:340`）。

**SHiRA（稀疏高秩）。** 参数量 `r*(in+out)`，与 LoRA 同预算、高秩稀疏。为避开 `torch.sparse_coo_tensor` 作参数的框架坑（注释引 pytorch#79542，`src/peft/tuners/shira/layer.py:103`），用稠密向量加普通字典 `shira_indices` 在 `get_delta_weight` 现组稀疏张量。掩码由 `random_mask` 的 `randperm` 生成、播种可复现（`src/peft/tuners/shira/mask_functions.py:61`）；`mask_type` 仅 `Literal["random"]`（`src/peft/tuners/shira/config.py:70`），未识别值只警告并把 `mask_fn` 降级为 None（`src/peft/tuners/shira/config.py:125-129`）。Windows 下整型索引存 safetensors 有坑：存前转 float32（`src/peft/tuners/shira/model.py:162`）、加载恒转回 `torch.int`（`src/peft/tuners/shira/model.py:200`）。merge/unmerge 就是权重加减（`src/peft/tuners/shira/layer.py:183`）。

**Super-Tuning（幅值支撑＋Supra）。** 冻结基座，按数据无关的幅值 topk 选稀疏支撑，`scatter_add` 把 values 散射回权重（`src/peft/tuners/supertuning/layer.py:288`）；设 `r` 时叠加一组 fp32 LoRA A/B。forward 直接组有效权重调 `torch.nn.functional.linear` 绕过基座 forward（`src/peft/tuners/supertuning/layer.py:289`），钩子被绕过的告警由 `@lru_cache(None)` 的 `_warn_once_about_module_hooks` 兜底（`src/peft/tuners/supertuning/layer.py:30`）。文档与实现不符：`init_weights=False` 时 config 称稀疏 `values` 与 LoRA `B` 均走 Kaiming-uniform（`src/peft/tuners/supertuning/config.py:61`），layer 稀疏 `values` 实为 `torch.randn`（`src/peft/tuners/supertuning/layer.py:138`）。多适配器 `save_precomputed_indices` 冲突即抛（`src/peft/tuners/supertuning/model.py:71`）。

**IA3（逐通道缩放）。** 乘性缩放向量 `ia3_l`：feedforward 模块缩放输入侧、注意力缩放输出侧——`feedforward_modules` 是核心字段（`src/peft/tuners/ia3/config.py:72`），且要求 ⊆ target_modules（`src/peft/tuners/ia3/config.py:110`）。`inject_adapter` 专门排除 IA3 走目标模块最小化优化——该字段与层名耦合（`src/peft/tuners/tuners_utils.py:926`）。unmerge 除以 `scaling + 1e-8` 且警告不精确（`src/peft/tuners/ia3/layer.py:157`）；分组卷积缩放广播靠 `(groups,1,in_per_group)` reshape 加 expand（`src/peft/tuners/ia3/layer.py:233`）。dtype 口径两个：Linear 转回 `previous_dtype`（`src/peft/tuners/ia3/layer.py:192`）、`_ConvNd` 转回基权重 dtype（`src/peft/tuners/ia3/layer.py:346`）；bnb 层 forward 不查 `self.merged`（`src/peft/tuners/ia3/bnb.py:46`）——量化层不支持 merge。上游 bug：`_unload_and_optionally_merge`（`src/peft/tuners/ia3/model.py:211`）不检查 `merge` 布尔，量化模型调 `unload()` 也抛 8/4-bit 异常（`src/peft/tuners/ia3/model.py:225`）。

**BEFT（纯偏置）。** 配置仅三字段（`src/peft/tuners/beft/config.py:44`），`__post_init__` 把 list 归一为 set（`src/peft/tuners/beft/config.py:68`）。merge 把 `beft_bias` 加进基座 bias（safe 分支先 clone，`src/peft/tuners/beft/layer.py:109`）、unmerge 减回（`src/peft/tuners/beft/layer.py:141`）。

**ln_tuning（层复制）。** deepcopy 原层存进 `ln_tuning_layers`，merge/unmerge 是基座与副本的**引用交换**——注释明言「no actual merging」（`src/peft/tuners/ln_tuning/layer.py:71`）。forward 限制恰好一个活跃适配器（`src/peft/tuners/ln_tuning/layer.py:114`）。

**trainable_tokens（嵌入行替换）。** 只训 `token_indices` 列出的嵌入行，更新语义是**替换**而非增量加减——用 `index_copy` 把更新值写回（`src/peft/tuners/trainable_tokens/layer.py:128` 注释解释：避免 resize 嵌入矩阵后新旧 token 错位），merge/unmerge/forward 三处同款 `index_copy`（`src/peft/tuners/trainable_tokens/layer.py:199`）。权重绑定场景：`inject_adapter` 搜出与嵌入绑定的模块（LM head 等）、挂上 `tied_adapter` 指回嵌入适配器（`src/peft/tuners/trainable_tokens/model.py:55`），被绑层零改动、只读共享状态（`src/peft/tuners/trainable_tokens/layer.py:67`）；目标缺省时用 `_get_input_embeddings_name` 推断（`src/peft/tuners/trainable_tokens/model.py:33`）。

**shadow（影子骨干）。** 最重的包：给冻结基座挂低维影子骨干加投影加头，适配是**输入依赖的层空间轨迹**而非静态权重增量——`merge`/`unmerge` 双抛 NotImplementedError（`src/peft/tuners/shadow/layers.py:355`）、模型层 `_check_merge_allowed` 也抛并指路 `unload_shadow`（`src/peft/tuners/shadow/model.py:825`）。影子容器七元组挂在 tuner 上而非 `self.model`（`src/peft/tuners/shadow/model.py:46`）。四边界 hook 组成数据通道：模型顶部播种、出口打包双 KV 缓存、首尾 ShadowLayer 包装/解包（`src/peft/tuners/shadow/model.py:512`）。三个设计要点：gradient_checkpointing 下每步重算播种不缓存（`src/peft/tuners/shadow/model.py:634`）；辅助损失故意算在**初态** `s^(0)` 而非末态——与 `unload_shadow` 的 `head(projection(backbone(x)))` 一致，否则 detached 模型等于没训（`src/peft/tuners/shadow/model.py:795`）；多适配器与 SEQ_CLS 组合直接拒（`src/peft/tuners/shadow/model.py:312`）、`set_adapter` 强制单适配器。`ShadowCache` 故意不调 `Cache.__init__`（跨版本签名不稳、`src/peft/tuners/shadow/layers.py:75`）、`is_compileable` 恒 False。`unload_shadow(copy=False)` 交还独立模型，但共享嵌入故意不注册为子模块——checkpoint 缺嵌入表，保存前必须 `copy=True`（`src/peft/tuners/shadow/layers.py:387`）；Diffusers 模型不支持（`src/peft/tuners/shadow/model.py:906`）。Diffusers 后端注册表唯一成员 `Flux2ShadowBackend`（`src/peft/tuners/shadow/diffusion_models.py:482`），投影初始化全零加左上单位阵（`src/peft/tuners/shadow/diffusion_models.py:470`）。

## 3. 外部连接

- **mixed 面**：ia3（`src/peft/tuners/ia3/__init__.py:25`）、beft（`src/peft/tuners/beft/__init__.py:24`）、shira（`src/peft/tuners/shira/__init__.py:25`）声明 `is_mixed_compatible=True`；supertuning（`src/peft/tuners/supertuning/__init__.py:25`）与 trainable_tokens（`src/peft/tuners/trainable_tokens/__init__.py:28`）显式 False。
- **`_warn_once_about_module_hooks` 双包同款**：仅 shira（`src/peft/tuners/shira/layer.py:31`）与 supertuning（`src/peft/tuners/supertuning/layer.py:31`）定义——两包都绕过基座、同病同药。
- **`supports_lora_conversion` 双包同款**：waveft（`src/peft/tuners/waveft/layer.py:291`）与 fourierft（`src/peft/tuners/fourierft/layer.py:193`）注释与实现逐字相同、对 Conv1D 都返回 False；TypeError 文案漏 Conv1D 也是两家同款（`src/peft/tuners/waveft/model.py:158`）。
- **许可异质**：waveft 的 `waverec2d.py` 是 EUPL v1.2——全仓几乎唯一的非 Apache 文件，二次分发需注意。
- **目标模块表复用**：C3A 映射 copy 自 LoRA 40 键主表；ia3 的注入路径在框架层被特殊化（`src/peft/tuners/tuners_utils.py:926`）。
- **DeepWiki 勘误**：MiSS 全称被写成 "Minimal Subspace Search"（`deepwiki/3.4-other-adapter-methods.md:248`）。

## 4. 数据流

变换域三包同构：随机选位置 → 训变换域系数 → 前向逆变换出 delta。稀疏三包差异在支撑怎么来：MiSS 训块结构、SHiRA 随机掩码播种、Super-Tuning 幅值 topk。旁路五包几乎不动权重：IA3 在激活上乘向量、BEFT 加 bias、ln_tuning 换引用、trainable_tokens 换嵌入行；shadow 最特殊——输入先播种进影子状态、随每层演化、末了投影出头，基座 KV 与影子 KV 双轨并行，四 hook 即入口出口（`src/peft/tuners/shadow/model.py:512`）。

## 5. 设计决策

- **变换域的数值约束先于功能**：C3A 强制 fp32 与 FourierFT 的 ifft2 限制都来自 FFT 支持面——功能可以裁，数值正确性不能裁。
- **稀疏支撑的三种选法**：随机（SHiRA，播种可复现）、按结构（MiSS 分块）、按幅值（Super-Tuning 数据无关 topk）——前两家零预计算，后者需一次基权重排序。
- **绕过基座 forward 的代价**：shira 与 supertuning 都要自己组完整权重，于是都带 `_warn_once_about_module_hooks` 兜底——「快」与「钩子语义完整」不可兼得。
- **不可合并的第三种理由**：shadow 的 merge 双抛不是因为算不出 delta，而是适配根本不活在权重空间——与前两层「delta 非线性不可逆」的不可合并是两种哲学。
- **复制 vs 引用 vs 增量**：ln_tuning 选整层复制、trainable_tokens 选行替换、BEFT 选 bias 增量——三个粒度对应三种「最小改动」的解读。
- **默认非恒等两家**：fourierft（`init_weights=False`，`src/peft/tuners/fourierft/config.py:177`）与 c3a（`init_weights="xavier_uniform"`，`src/peft/tuners/c3a/config.py:115`）构造即非 no-op（supertuning 默认 `init_weights=True` 仍为零初始化恒等，`src/peft/tuners/supertuning/config.py:123`）——从 LoRA 默认零起步的习惯迁入会踩预期差。

## 6. 新人提示

选型：要频域归纳偏置选 fourierft；要小波多分辨率选 waveft（**只敢用 24 个族** db1-10/sym2-10/coif1-5）；要结构化循环先验选 c3a；要高秩稀疏选 shira（Windows 注意索引 dtype 往返）；要「只动重要权重」选 supertuning；ia3 最轻（feedforward 模块清单必须配对给出）；beft 极简到只有 bias；ln_tuning 适合归一化层微调（merge 是换引用）；trainable_tokens 适合词表扩展（resize 安全）；shadow 是重装备，先想清楚要不要 detached 模型（要就 `unload_shadow(copy=True)` 再存）。排查：waveft 报 Unknown wavelet name？查族名是否在 24 族实现集而非 74 族配置集；ia3 量化 unload 也报 cannot merge？上游 bug 非调用错；shadow 存出的 checkpoint 加载缺嵌入？你用了 `copy=False`。读码顺序：beft 最小样例 → ia3 → fourierft → 其余按需；shadow 先读 `src/peft/tuners/shadow/model.py:795` 的辅助损失 docstring 再读四 hook。

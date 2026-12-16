# 03 · models/autoencoders/vae.py：VAE 编解码标准件——像素与潜空间的桥墩

> 源码：`src/diffusers/models/autoencoders/vae.py`（930 行）｜图谱：14 节点/入边 88/出边 32，tour t04 首站。

## 一、角色定位

扩散模型的主战场在潜空间：512×512 图先被压成 64×64 的 latent，去噪全程在后者进行，收官一步才解压回像素——这台"压缩机"就是 VAE。但本文件**不是**那个著名的 `AutoencoderKL`（它在隔壁 `autoencoder_kl.py`）；它是 VAE 的**积木层**：`Encoder`/`Decoder` 主干、MaskCondition 变体（inpaint 用）、Tiny 变体（TAESD 蒸馏款）、`VectorQuantizer`、`DiagonalGaussianDistribution`（latent 分布参数化）全在这里当标准件，`AutoencoderKL`/`VQModel`/`AutoencoderKLWan` 等 autoencoders 家族实现类都回头搬这些砖。图谱入边 88 条几乎全是各家族 VAE 文件的引用边（ltx/ltx2/mochi/allegro/cogvideox…），把它钉在 L06 骨干层的供给位。

## 二、内部结构

按依赖顺序四组：

**1. 输出 dataclass（L36/L49）**：`EncoderOutput` 与 `DecoderOutput`，字段分别是 `latent`/`sample`，纯 `BaseOutput` 包装。

**2. 编解码主干**：
- `Encoder`（L62-180）：教科书式下采样卷积网。`conv_in`（L101，3×3）→ `down_blocks`（L113-131，`get_down_block` 工厂按字符串造块，非末块带下采样）→ `UNetMidBlock2D`（L134，带 self-attention）→ GroupNorm+SiLU+`conv_out`（L147-151）。关键细节 `double_z`（L150）：VAE 要同时输出 μ 与 logσ²，`conv_out` 通道翻倍，下游 `chunk` 劈两半。
- `Decoder`（L183-313）：镜像结构但两处不同——`up_blocks` 用 `reversed(block_out_channels)` 反序装配（L246-248），每块层数 `layers_per_block + 1`（L252）；`norm_type` 支持 `"spatial"`（L215/L231，LDM 款式：`SpatialNorm`（L272）且 in_channels 当 temb 传给 mid/up 块，低码率 latent 归一化更稳）。
- `forward`（L155/L282）都带 `gradient_checkpointing` 分支（L160/L287）：训练省显存的标准姿势。
- `UpSample`（L317-342）：一个 `ConvTranspose2d`（L335）加前置 relu，最朴素的上采样件，只被 Tiny 系使用。
- `MaskConditionEncoder/Decoder`（L345/L398）：带 mask 通道拼接的变体（LDM inpainting 的 4+4 通道设计），现役管线多为 latent 拼接方案，属历史兼容件。

**3. 分布与量化**：
- `DiagonalGaussianDistribution`（L690-744）：本文件的数学核心。`torch.chunk` 把 double_z 输出劈成 `mean`/`logvar`（L693），clamp 到 [-30,20]（L694 防爆）；`sample`（L703）是重参数化 `mean + std * ε`；`kl`（L714）给训练 loss；`mode`（L742）返回均值——**推理期管线走的就是 mode**，`pipe.vae.encode(image).latent_dist.mode()` 即此。`IdentityDistribution`（L746-754）是零方差退化版，VQ 系用。
- `VectorQuantizer`（L568-688）：VQ-VAE 式码本量化。`forward`（L638）用 `torch.cdist`+`argmin` 找最近码字（L641，避开展开式矩阵乘），straight-through 估计 `z + (z_q - z).detach()`（L651）让梯度绕过 argmin；`remap_to_used`/`unmap_to_all`（L614/L628）支持从 npy 加载"活码字索引表"做 post-hoc 重映射。**L571-573 自我坦白**：beta 项曾加错项，`legacy=True` 默认保留 bug 版以兼容老 checkpoint——源码注释自认的历史包袱。

**4. Tiny 与协议**：
- `EncoderTiny`/`DecoderTiny`（L757/L823）：TAESD 风格的极简版——`nn.Sequential` 平铺 Conv+`AutoencoderTinyBlock`（L785-801），Encoder forward 里 `x.add(1).div(2)`（L818）把 [-1,1] 换到 [0,1] 对齐 TAESD 约定。给 `AutoencoderTiny` 用，社区拿它做实时预览。
- `AutoencoderMixin`（L898-930）：四个开关方法 `enable_tiling`/`disable_tiling`/`enable_slicing`/`disable_slicing`。注意实现方式是**协议探测**：`if not hasattr(self, "use_tiling"): raise NotImplementedError`（L906）——mixin 不自带状态，要求宿主类（如 `AutoencoderKL`）在自己的 `__init__` 里初始化 `self.use_slicing = False` 等旗标。这是"能力声明型 mixin"的典型写法。

## 三、外部连接（图谱实证）

- **入边 88**：`autoencoder_kl_ltx.py`/`autoencoder_kl_ltx2.py`/`autoencoder_kl_mochi.py`/`autoencoder_kl_allegro.py`/`autoencoder_kl_cogvideox.py` 等家族 VAE 文件 + `vq_model.py` 全部 import 本文件组件；3D VAE（Wan/CogVideoX）在其上叠时间维卷积。
- **出边 32**：全部是文件内类节点的 contains/uses 边；外部依赖指向 `unet_2d_blocks`（get_down_block/get_up_block/UNetMidBlock2D）、`normalization`（SpatialNorm）、`attention_processor`、`utils.torch_utils`（randn_tensor）。
- `autoencoder_kl.py` 的 `AutoencoderKL` 是最大消费者：`__init__` 直接实例化本文件 Encoder（`double_z=True` 硬编码）与 Decoder，外加两个 1×1 `quant_conv`/`post_quant_conv`（autoencoder_kl.py L126-127）；tiling 的 `tile_latent_min_size = sample_size / 2^(len(block_out_channels)-1)`（autoencoder_kl.py L133-137）换算也依赖本文件 Encoder 的下采样次数。

## 四、数据流：图与 latent 的一来一回

**encode 方向**（img2img 第一步）：`VaeImageProcessor.preprocess` 归一化到 [-1,1] → `pipe.vae.encode(x)`（autoencoder_kl.py L171）内部：`quant_conv` → 本文件 `Encoder.forward`（L155）逐级下采样（SD1.5：512×512×3 → 64×64×8，通道翻倍出 16 通道）→ 包成 `DiagonalGaussianDistribution`（L690）→ 管线取 `.mode()` 乘 `scaling_factor`（0.18215）进潜空间。**decode 方向**（采样收官）：`pipe.vae.decode(latents / scaling_factor)`（10 篇 L1085）→ `post_quant_conv` → 本文件 `Decoder.forward`（L282）反序还原 → `DecoderOutput.sample` → postprocess 回 PIL。开 tiling 后 `tiled_decode`（autoencoder_kl.py L364）切片分批走同一路径再 blend 边缘。往返两程本文件承担 95% 算子。

## 五、设计决策

1. **积木与成品分离**：Encoder/Decoder 放 vae.py、AutoencoderKL 放隔壁——家族变体太多（KL/VQ/Tiny/Video/音频），共享的只有主干；成品类只管 quant_conv、tiling、distribution 选择三件事。
2. **`double_z` 通道翻倍而非两个头**（L150）：μ/logσ² 共享中间层只在最后一路 conv 分叉，参数省一半，VAE 社区共识。
3. **`norm_type="spatial"` 双轨**（L215）：GroupNorm 在 4×4 以下 latent 统计量不稳，LDM 用 SpatialNorm（以 latent 自身为条件归一化）救低码率场景——一个参数位保住两代模型。
4. **VectorQuantizer 保留 legacy bug**（L571）：修 bug 会毁掉老 checkpoint 复现性，diffusers 选择"默认错、可选对"并注释写明——比静默修正诚实。
5. **mixin 靠 hasattr 探测**（L906）：宿主没准备旗标就地报错，避免"开关存在但无效"的静默失败。

## 六、新人提示

- 读码顺序：`Encoder.forward`（L155-180，20 行看懂一条压缩通路）→ `DiagonalGaussianDistribution`（L690-744）→ `AutoencoderMixin`（L898）→ 需要时再看 Decoder 的 spatial 分支（L231-277）。
- **勘误（图谱口径）**：图谱摘要把 `MaskConditionEncoder` 与 `Encoder` 描述成同文案（"编码器主干（下采样到 latent）"），实际前者是带 mask 拼接的 inpainting 专用变体（L345），别混读。
- 坑：`logvar` clamp 范围 [-30,20]（L694）是隐式契约，自己训 VAE 时 logvar 飘出这个区间会被悄悄截断。
- 视频家族（Wan/CogVideoX/LTX2）的 3D VAE 是"本文件 Encoder/Decoder + 时间维改造"的叠加态，读懂 2D 版是读 3D 版的前提。
- `pipe.vae.decode` 报显存不够时第一反应应是 `pipe.vae.enable_tiling()`（mixin L899）而不是降分辨率。
- 调试潜空间问题：检查 `scaling_factor` 是否两侧对称使用（encode 乘、decode 除），不对称是最常见的"图糊"根因。

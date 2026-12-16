# 04 · models/transformers/transformer_flux.py：Flux 双流 MMDiT——新一代主干的样子

> 源码：`src/diffusers/models/transformers/transformer_flux.py`（821 行）｜图谱：11 节点/入边 27/出边 39，tour t05 首站（DiT 三线之图像旗舰）。

## 一、角色定位

Flux 把 SD 时代的 UNet 换成了纯 Transformer（DiT），本文件就是这台引擎：`FluxTransformer2DModel`（L529）——"双流 MMDiT 块 ×19 + 单流块 ×38"的两段式骨干，在 7 个基类上叠出可加载/可量化/可缓存/可换注意力的完整能力。它也是 `models/transformers/` 下 70 个 DiT 文件的范式样板：SD3 的 joint_transformer 是同范式先行者（单流 JointTransformerBlock），Chroma 直接复用本文件类，Wan/LTX2 视频线沿用同款块结构再加时间维。图谱出边 39 里 8 条指向文件内组件、1 条指向 `hooks/tensor_parallel.py`、1 条指向 `configuration_utils`——"积木自持+地基共享"。

## 二、内部结构

**1. 投影辅助（L46-74）**：`_get_projections`/`_get_fused_projections`/`_get_qkv_projections` 三个函数按"普通/融合 QKV/分离 QKV"三种权重布局取 q/k/v，让注意力处理器对权重融合（fuse_qkv_projections）无感。

**2. `FluxAttnProcessor`（L76-142）**：默认注意力处理器。`__call__`（L84）流程：取投影（L90）→ `unflatten(-1, (-1, attn.head_dim))`（L92-95，注释言明为张量并行留活口：每 rank 持部分头，固定 head_dim 让 -1 吸收头数）→ RMSNorm（L98-99）→ 若有 added_kv（文本侧），拼接 text+img 成联合序列（L113-115，MMDiT 的"joint"发生在这三行）→ RoPE（L112-114）→ `dispatch_attention_fn`（L117，`attention_dispatch.py` 的 8 后端路由）→ `split_with_sizes` 按文本/图像长度切回（L124-127）各自过输出投影。`FluxIPAdapterAttnProcessor`（L145）是加 IP-Adapter 嵌入的变体，返回三元组。

**3. `FluxAttention`（L278-355）**：注意力壳，混 `AttentionModuleMixin`。`__init__` 造 `to_q/k/v`（L318-320）+ `norm_q/k` RMSNorm（L316-317）；`added_kv_proj_dim` 非空时追加 `add_q/k/v_proj` 与 `to_add_out`（L327-333）；`pre_only=True` 时**不造输出投影**（L322，单流块的省参优化——文本序列过完注意力即弃）。processor 可注入（L335-337），`forward`（L339）用 `inspect.signature` 探测处理器接受哪些 kwargs（L347），多余的打警告丢弃（L350-354）。

**4. 两代块**：
- `FluxTransformerBlock`（L416-497，双流）：图像流与文本流各持一套 `AdaLayerNormZero`（L422-423）与 FFN（L438/L441）。forward（L443）里两流各自调制归一（L451-455，各得 gate_msa/shift_mlp/scale_mlp/gate_mlp 六参数），共享一次联合注意力（L459-464），注意力输出按流分别 gate 后残差（L472-473/L486-487），再各走各的 FFN。fp16 下 clip ±65504 防溢出（L494-495）。
- `FluxSingleTransformerBlock`（L359-412，单流）：文本图像先 `torch.cat` 成一条序列（L392），`AdaLayerNormZeroSingle` 只给图像部分调制（L395）；注意力（`pre_only=True`，L380）与 MLP 分支并行（L396），输出 concat 过共享 `proj_out`（L404-406）再切回两段（L411）。L368-370 注释解释 `proj_out._tp_packed_row_blocks`：两段各独立列分片，给张量并行 PackedRowwiseParallel 用。

**5. `FluxPosEmbed`（L500-527）**：按轴 RoPE。`axes_dim=(16,56,56)`（L625 默认）把 head_dim 128 劈三段，各轴独立算 `get_1d_rotary_pos_embed`（L514，部分设备降 float64 精度，L512）再拼 cos/sin——3D 位置 id（t,h,w）到旋转嵌入的映射。

**6. `FluxTransformer2DModel`（L529-821）**：`__init__`（L613）组装：`x_embedder`/`context_embedder` 两个线性入口（L633-634）、`time_text_embed` 按 `guidance_embeds` 选 `CombinedTimestepGuidanceTextProjEmbeddings`（L629-632，guidance 蒸馏版 Flux 需要）、19 双流块（L636-645）+38 单流块（L647-656）、`AdaLayerNormContinuous`+`proj_out` 收尾（L658-659）。`forward`（L671）：嵌入三件套（L723-734）→ txt/img_ids 拼成统一 ids 过 `pos_embed`（L749-750；3D ids 弃用警告 L736-747）→ 双流循环（L757-787）→ 单流循环（L789-813）→ 两段循环内都有 **ControlNet 残差注入**（L778-787，`interval_control` 按块数比例配对；`controlnet_blocks_repeat` 分支 L782-785 适配 X Labs 式重复注入）→ `norm_out`/`proj_out`（L815-816）输出噪声预测。

## 三、外部连接（图谱实证）

- **入边 27**：`controlnet_flux.py`（控制网残差对接）、`loaders/transformer_flux.py`（原版权重加载）、`loaders/ip_adapter.py`、`transformer_chroma.py`（Chroma 直接 import）、`models/embeddings.py`（AdaLayerNorm 系与位置嵌入）、`attention_processor.py`（dispatch 底座）。
- **出边 39**：文件内组件 contains 边为主；向外指 `configuration_utils.py`（ConfigMixin）与 `hooks/tensor_parallel.py`（TP）。
- 消费方是 `pipelines/flux/pipeline_flux.py`：采样循环每步 `self.transformer(...)` 调 forward（L671）；`modular_pipelines/flux2/` 的新范式也组装同款块。

## 四、数据流：一步去噪经过这里什么

Flux 管线（`pipeline_flux.py`）循环每步执行 `noise_pred = self.transformer(hidden_states=noisy_model_input, timestep=t, guidance=..., pooled_projections=..., encoder_hidden_states=prompt_embeds, txt_ids/img_ids)`：`hidden_states` 是潜空间 patch 化序列（VAE latent 16 通道 ×patch 展平，`in_channels=64` 对应 patch 2），L723 `x_embedder` 升到 inner_dim（3072）→ timestep×1000（L725）与 pooled 嵌入合成 temb（L729）→ T5 嵌入过 `context_embedder`（L734）→ 位置 id 合并算 RoPE（L749）→ 19 双流块联合注意但各自调制、38 单流块彻底合流 → `proj_out`（L816）输出噪声预测 → 交给 `FlowMatchEulerDiscreteScheduler.step()`（05 篇）更新 latent。forward 无分支地流过 57 个块，运行时可变行为只来自 processor 替换与 joint_attention_kwargs 透传。

## 五、设计决策

1. **双流→单流两段式**：前 19 块图像/文本各持参数（表达模态差异），后 38 块合并（深度交叉融合），比纯单流（SD3）强、比全双流省参——Flux 核心结构选择在 `num_layers=19/num_single_layers=38`（L622-623）默认值里。
2. **`pre_only` 省输出投影**（L322/L380）：单流块文本序列算完注意力即弃（L411），to_out 纯属浪费，砍掉省 38 份参数。
3. **处理器协议而非注意力类**：`FluxAttention.forward` 只做签名探测与转发（L347-355），算子在 processor——换 IP-Adapter/换 backend 都不动本文件。
4. **TP-agnostic shape 约定**（L92-95/L368-370）：unflatten 固定 head_dim、`_tp_packed_row_blocks` 显式声明分块边界——同一份前向单卡与张量并行都对。
5. **ControlNet 残差在主干侧注入**（L778）：控制网本体只产残差，注入逻辑住进被控模型——任何 Flux 管线拿到 samples 就能控。

## 六、新人提示

- 读码顺序：`FluxTransformerBlock.forward`（L443-497，双流）→ `FluxAttnProcessor.__call__`（L84-142，L113-115 的 joint 拼接是 MMDiT 精髓）→ 主类 forward（L723-816）→ 单流块对照（L383-412）。
- 坑：fp16 下 L408/L494 的 ±65504 clip 是静默截断，正是防 NaN 用的。
- `dispatch_attention_fn`（L117）背后是 `attention_dispatch.py` 的 8 后端路由，换后端不动本文件。
- SD3（`joint_transformer.py`）是结构前驱：只有单流 JointTransformerBlock、无 guidance_embeds；对照读可分清"MMDiT 通例 vs Flux 特有"。
- 改块结构须同步 `transformer_chroma.py` 等 "# Copied from" 派生——`make repo-consistency` 会抓失同步。
- 调形状问题先打印 `txt_ids/img_ids`（L749 拼接前后）——Flux shape mismatch 十有八九是 ids 没跟 latent 分辨率对齐。

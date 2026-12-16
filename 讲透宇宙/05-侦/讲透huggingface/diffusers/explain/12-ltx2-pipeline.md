# 12 · pipelines/ltx2/pipeline_ltx2.py：LTX2——音视频联合生成的新一代旗舰管线

> 源码：`src/diffusers/pipelines/ltx2/pipeline_ltx2.py`（1656 行）｜图谱：5 节点/入边 8/出边 26，tour t14 家族巡礼站。

## 一、角色定位

LTX2（Lightricks）是 t14 新一代家族巡礼里最"重"的样本：单管线同时生成**视频+同步音频**——双 VAE（视频 3D+音频 MEL）、双 latent、双调度器、双 RoPE、双引导参数组。它展示了经典 DiffusionPipeline 骨架（非 11 篇 modular 式）能承受到什么复杂度：`__call__` 参数表近 40 个（L928-960），引导维度有 CFG/STG（时空引导）/modality isolation（模态隔离）三层。图谱出边 26 条指向 `connectors.py`/`duration_head.py`/双 VAE/transformer——LTX2 专属组件群。同目录 `pipeline_ltx2_ic_lora.py` 2543 行 42 方法是**全仓最大管线类**（ONBOARDING 勘误 5）。

## 二、内部结构

**1. 类头与构造（L206-298）**：三继承——`DiffusionPipeline`+`FromSingleFileMixin`（09 篇）+`LTX2LoraLoaderMixin`。`model_cpu_offload_seq` 七段链（L232-234）：`prompt_enhancer→text_encoder→connectors→duration_head→transformer→vae→audio_vae→vocoder`——offload 顺序即数据流顺序。`__init__`（L238）注入 11 个组件：双 VAE、Gemma3/4 文本编码器（L243-244）、**connectors**（L245，`LTX2TextConnectors`——把文本 hidden states 适配给视频/音频两个分支的关键件）、transformer、vocoder（含 BWE 带宽扩展版）、可选 prompt_enhancer/duration_head（L235 optional）。构造里大量 `getattr(..., None)` 防御式取配置（L268-298）：spatial/temporal 压缩比、MEL 压缩比、patch 尺寸、采样率——组件缺席时给默认值，兼容子集加载。

**2. 文本线三方法**：`_get_gemma_prompt_embeds`（L300）Gemma 编码细节；`encode_prompt`（L364）标准封装；**`enhance_prompt`（L572）是亮点**——用 Gemma 条件生成模型把用户 prompt 扩写成详细镜头描述（L593 docstring：LTX-2.5 需专用 prompt_enhancer，其文本编码器没训过扩写；LTX-2.0/2.3 的 text_encoder 一专多能自己兼），支持图条件扩写（I2V 关键帧式，L590-591），模板对齐 ltx-core 官方实现。

**3. latent 工具箱（L648-846）**：`_pack_latents`/`_unpack_latents`（L648/L671，patch 化打包）、`_normalize_latents` 系（L684-714，视频/音频各一套 mean/std 标准化）、`_pack_audio_latents`（L724）、`prepare_latents`（L763）/`prepare_audio_latents`（L810）双准备线；`convert_velocity_to_x0`（L848）/`convert_x0_to_velocity`（L857）——**流匹配速度场与 x₀ 互换**，引导混合全在 x₀ 域做（L1432 注释"delta formulation 与多引导项配合更好"）。

**4. 引导旗标 property 组（L866-926）**：12 个——视频侧 guidance/rescale/stg/modality 四个+音频侧同四个+`do_classifier_free_guidance`（L899）/`do_spatio_temporal_guidance`（L903）/`do_modality_isolation_guidance`（L907）三开关。

**5. `__call__`（L928-1656）**：七步（编号注释）。④双 latent 准备；⑤**动态 shift**（L1332-1345）：`calculate_shift`（L106，"# Copied from pipeline_flux"）按视频 latent 序列长度插值 μ，喂给 `set_timesteps(mu=mu)`（05 篇动态 shift 的活例）；音频**深拷贝一份独立调度器**（L1343 `copy.deepcopy`）同 μ 各自排步；`set_begin_index(0)`（L1355 注释言明为省 `nonzero().item()` 的 GPU 同步）。⑥**预计算双 RoPE 坐标**（L1358-1369）：`rope.prepare_video_coords`/`audio_rope.prepare_audio_coords` 循环外算一次、CFG 时 batch 维翻倍——每步复用；⑦**去噪循环**（L1371 起）：双 latent 各自 CFG 拼批（L1379-1384）→ `transformer.cache_context("cond_uncond")` 包裹单次前向**同时输出视频与音频预测**（L1398-1404，`hidden_states`+`audio_hidden_states` 双入双出）→ 转 x₀ 后算 **CFG delta**（`(scale-1)*(cond-uncond)`，L1435/L1442）→ 若开 STG/modality 再追加第二次前向（L1475 起，`cache_context("uncond_stg")`、`spatio_temporal_guidance_blocks=[28]` 默认在 L942 只扰动第 28 块）——**至多三次前向的多引导组合**，每种引导的 delta 线性叠加。循环后：双 latent 各自走双 VAE decode（视频）+vocoder（音频 MEL→波形），Output 同时带 `frames` 与 `audios`。

## 三、外部连接（图谱实证）

- **入边 8**：文件内 contains 为主（家族组件经 `pipelines/ltx2/__init__.py` 聚合）。
- **出边 26**：→ `pipeline_utils.py:DiffusionPipeline`（继承）、→ `pipelines/ltx2/connectors.py`（文本连接器）、→ `duration_head.py`（时长预测头）、→ 双 VAE/transformer 的 `models/autoencoders`/`models/transformers` 导入、→ `image_processor.py`/`callbacks.py`/`loaders/__init__.py`。
- 姊妹件：`modular_pipelines/ltx2/`（11 篇家族）与 `pipeline_ltx2_ic_lora.py`（2543 行 42 方法，IC-LoRA 上下文注入版）——三条实现路线并存是 LTX2 的特色（经典式/modular 式/研究分支式）。

## 四、数据流：一次音视频生成的全程

`pipe(prompt="ocean waves", num_frames=121, min_seconds=1, max_seconds=20)`：duration_head（可选）预测时长 → audio_num_frames 由时长×latents_per_second 换算（L1296-1299）→ encode_prompt：Gemma 编码 → connectors 适配成视频/音频两分支嵌入 → 双 prepare_latents 打包 → calculate_shift 出 μ → 双调度器排步 → 双 RoPE 坐标预算 → 循环每步：双 latent CFG 拼批 → 一次 transformer 前向双输出 → x₀ 域算双 CFG delta →（可选）STG 第二前向 → delta 叠加 → 双 scheduler.step 推进 → 出循环：视频 latent 过 3D VAE+VideoProcessor 出帧、音频 latent 过 audio VAE+vocoder 出波形 → Output(frames, audios)。对比 10 篇 SD：骨架相同（encode→prepare→loop→decode），复杂度全部来自"双模态×三引导"的组合膨胀。

## 五、设计决策

1. **双输出单模型**（L1398-1404）：音视频共享一个 transformer（而非两模型），前向双 hidden_states 输入双预测输出——模态对齐在注意力层内部完成，这就是 modality isolation 引导存在的前提（抑制两模态互串）。
2. **x₀ 域 delta 引导**（L1430-1445）：流匹配的 velocity 直接线性外推会放大误差，转 x₀ 后 `(scale-1)*delta` 的多引导叠加数值更稳——LTX2 论文工程化的关键一步；`convert_velocity_to_x0`（L848）为此服务。
3. **调度器 deepcopy 分身**（L1341）：视频音频共用 σ 逻辑但步进状态独立，拷贝实例是最直白的隔离——比给 scheduler 加双状态便宜且不污染 05 篇契约。
4. **RoPE 坐标循环外预算**（L1358-1369）：坐标与步数无关，提到循环外+CFG 翻倍一次成型——视频长序列下每步省可观算力。
5. **cache_context 命名分区**（"cond_uncond"/"uncond_stg"）：与 07 篇 StateManager 按 name 分键机制配合，多次前向的缓存互不污染——07/12 两篇的机制在此交汇。

## 六、新人提示

- 读码顺序：`__init__` 组件表（L238-298）→ `enhance_prompt`（L572-593 docstring 值得全读）→ `__call__` ⑤⑥⑦ 三段（L1332-1500）→ 有余力再看 connectors。
- 坑：`audio_latents` 传 3D 打包形态会报错（L521-525 文案指点用 `_unpack_audio_latents`）；`guidance_rescale=0.7` 默认值（L941）比 SD 的 0.0 激进得多。
- IC-LoRA 变体（2543 行 42 方法）是全仓最大管线类——把"参考图/视频上下文注入"再叠一层，读它前先读通本篇。
- 勘误口径：`pipelines/ltx2/`（本篇经典式）与 `modular_pipelines/ltx2/`（11 篇 Block 式）并存，别混为一谈。
- `duration_head` 可选（L235）：缺席时用 min/max_seconds 线性取值——防御式设计让低配环境可裁件运行。
- STG 默认只扰动第 28 块（L942）——LTX2 论文推荐位，单块扰动是 STG 的最小干预设计。

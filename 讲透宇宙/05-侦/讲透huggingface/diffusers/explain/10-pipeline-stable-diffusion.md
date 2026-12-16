# 10 · pipelines/stable_diffusion/pipeline_stable_diffusion.py：经典文生图管线——全家族的教科书

> 源码：`src/diffusers/pipelines/stable_diffusion/pipeline_stable_diffusion.py`（1107 行）｜图谱：4 节点/入边 8/出边 20，tour t12 首站。

## 一、角色定位

`StableDiffusionPipeline`（L154）是 diffusers 的"Hello World"：CLIP 文本编码器+UNet+VAE+调度器的经典三件套（docstring L176-192 写明各组件期望类型）。全仓几十个变体（img2img/inpaint/ControlNet/AnimateDiff…）都从这个模式派生，"# Copied from" 链的根。ONBOARDING 把它列为第一天必读（`__call__`:780-1100 对照 §5 走通），因为它把 01 篇的基类契约、03 篇的 VAE、05 篇的调度器、06 篇的引导思想串成完整数据流——**这里的 CFG 是内联写死的**（L1053-1055），没走 06 篇 guider 抽象，对照最能看清"经典式"与"新范式式"的实现差。

## 二、内部结构

**1. 类头（L154-198）**：六重继承——`DiffusionPipeline`+`StableDiffusionMixin`+`TextualInversionLoaderMixin`/`StableDiffusionLoraLoaderMixin`/`IPAdapterMixin`/`FromSingleFileMixin`（四个加载器 mixin，09 篇是其一）。类属性定契约：`model_cpu_offload_seq = "text_encoder->image_encoder->unet->vae"`（L195，offload 执行序）、`_optional_components`（L196）、`_exclude_from_cpu_offload`（L197）、`_callback_tensor_inputs`（L198）。

**2. `__init__`（L200-299）**：九参数组件注入（L201-211），随后四段**历史兼容手术**：steps_offset≠1 的旧调度器 config 就地改写（L214-226，直接改 `scheduler._internal_dict`）、clip_sample 同理（L228-239）、safety_checker 缺席警告（L241-249）、unet config 版本 <0.9 且 sample_size<64 的旧 ckpt 尺寸修复（L257-273）。这 80 行是"社区生态包袱"的化石层。

**3. 组件准备方法组**：
- `encode_prompt`（L332）：prompt → tokenizer → text_encoder（L300 `_encode_prompt` 三分支：直传 embeds/textual inversion 回退/正常编码），CFG 时 `torch.cat([negative, positive])` 拼批（L978）、`clip_skip` 跳层支持。
- `prepare_extra_step_kwargs`（L608-623）：**调度器兼容的精妙小函数**——`inspect.signature(self.scheduler.step)` 探测是否接受 `eta`/`generator`（L615/L621），只塞对方吃得下的参数。注释自嘲"理应移出管线"（L610），但这个模式让 DDIM（有 eta）与 Euler（无）在同一循环无缝换用。
- `check_inputs`（L625）：输入正交性校验。
- `prepare_latents`（L694-716）：`randn_tensor` 造噪声（L708），尺寸除 `vae_scale_factor`（L697-701），乘 `scheduler.init_noise_sigma`（L713）。
- `run_safety_checker`（L583）/`decode_latents`（L597，已被内联取代但保留 API）。

**4. 状态 property 组（L747-776）**：`guidance_scale`/`guidance_rescale`/`clip_skip`/`do_classifier_free_guidance`（L763，=`guidance_scale>1`）/`cross_attention_kwargs`/`num_timesteps`/`interrupt`（L775，软中断旗标）。全部从 `__call__` 实例变量读取——**管线状态调用期临时挂 self**，并发共用一个 pipe 会互踩（新人必知）。

**5. `__call__`（L780-1107）**：编号注释七步走。④timesteps（L989-995，`retrieve_timesteps` L95 定义，XLA 下 timestep 留 CPU）；⑤latents（L997-1008）；⑥extra kwargs+IP-Adapter embeds（L1010-1018）+LCM 系 guidance scale embedding（L1020-1026）；⑦**去噪循环**（L1028-1082）：`latent_model_input = torch.cat([latents]*2)`（L1037，CFG 批复制——一次前向同时算 cond/uncond）→ `scale_model_input`（L1038-1039，调度器可选钩子）→ `self.unet(...)` 噪声预测（L1042-1050）→ **CFG 内联**（L1053-1055：chunk(2) 拆开、`uncond + scale*(text-uncond)`）→ guidance_rescale 可选（L1057-1059）→ `scheduler.step`（L1062）→ `callback_on_step_end` 可改 latents（L1064-1072）→ 进度条与老 callback（L1075-1079）。循环后：VAE decode `latents/scaling_factor`（L1085）→ safety checker（L1088）→ postprocess（L1099）→ `maybe_free_model_hooks`（L1102）→ Output（L1107）。

**6. 模块级函数**：`rescale_noise_cfg`（L69，06 篇同名函数的本体）、`retrieve_timesteps`（L95，被 LTX2 等几十个管线 "# Copied from"）。

## 三、外部连接（图谱实证）

- **入边 8**：`stable_diffusion/__init__.py` 导出+README document 边——派生关系多在 "# Copied from" 注释里而非继承边。
- **出边 20**：→ `pipeline_utils.py:StableDiffusionMixin`（继承）+DiffusionPipeline、→ `image_processor.py`/`models/lora.py`/`loaders/__init__.py`/`callbacks.py`/`pipeline_output.py`——横切件全家桶。
- 下游家族：img2img 等变体复制本文件骨架改 prepare 步骤；`deprecated/` 的 attend-and-excite/diffedit 是研究 fork。

## 四、数据流：一次 pipe(prompt) 的完整生命周期

`pipe("a cat", num_inference_steps=50, guidance_scale=7.5)`：check_inputs（L625）→ encode_prompt（L332）：CLIP 编码 77 token 嵌入，负向同样处理 `torch.cat` 成 2×batch（L978）→ timesteps（L993）→ prepare_latents（L694）：64×64×4 高斯噪声×init_noise_sigma → 循环 50 次：uncond+cond 拼批（L1037）→ UNet 前向（L1042，交叉注意力吃 prompt_embeds）→ chunk+CFG 外推（L1054-1055）→ scheduler.step 推进 σ（L1062）→ 出循环：`vae.decode(latents/0.18215)`（L1085，03 篇 Decoder）→ safety checker（L588）→ postprocess 回 PIL（L1099）→ Output dataclass。回调（L1064-1072）允许每步偷看/改 latent——社区可视化、注意力干预都挂这里。

## 五、设计决策

1. **CFG 拼批而非两次前向**（L1037）：batch 维复制 latent+prompt_embeds，一次 UNet 同时出两预测——GPU 利用率翻倍；与 06 篇 guider 的"两次独立前向"是同一权衡的两代答案。
2. **签名探测适配调度器**（L608-623）：`inspect.signature` 让 54 个调度器类的 step 参数差异被一个 dict 吸收，管线零 if-else——反射换兼容性的经典性价比。
3. **状态挂 self 而非传参**（L747-776）：guidance_scale 在 `__call__` 开头 setattr——callback/unet 内部都能读 `pipe.guidance_scale`，代价是非线程安全。
4. **兼容手术内置 __init__**（L214-273）：四段 config 修复宁可啰嗦也不要求用户改 checkpoint——与 02 篇 LegacyConfigMixin"映射不删码"同一哲学。
5. **interrupt 旗标**（L775/L1033）：`pipe.interrupt = True` 软中断（continue 而非 break）——UI 集成的最小打断协议。

## 六、新人提示

- 读码顺序（ONBOARDING 同款）：`__call__`（L780-1107，注释带编号）→ `encode_prompt`（L332）→ `prepare_extra_step_kwargs`（L608）→ `__init__` 兼容段（L214-273）扫过即可。
- 坑：同 pipe 并发调用会互踩 self 状态；`guidance_scale=1` 时 `do_classifier_free_guidance`（L763）为 False 走单批——想保双批显式传 1.01。
- 勘误：`decode_latents`（L597）是遗留方法，`__call__` 已内联 decode（L1085）；新代码别调它。
- 老式 `callback`（L1077）按步数间隔触发，新代码用 `callback_on_step_end`（L1064，可返回修改后的 latents）。
- 对照阅读：L1053-1055 内联 CFG 与 06 篇 `ClassifierFreeGuidance.forward`（L114-128）并排看——同一公式，一个写死在管线、一个抽成可插拔对象，这是架构演进方向标。
- 读通本文件后看 img2img 版的 `prepare_latents`（接受初始 latent 加噪）与 inpaint 版的 mask 处理，三文件覆盖家族 90% 模式。

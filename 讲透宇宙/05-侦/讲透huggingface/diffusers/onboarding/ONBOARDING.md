# diffusers 新人导览（ONBOARDING）

> 知识图谱（5391 节点/17296 边，16 层+15 步 tour，commit `fef717f`）；行号锚均经源码核验。

## 1. 一句话定位与全仓鸟瞰

diffusers 是 Hugging Face 的**扩散模型工具箱**：以最小 API 提供 SOTA 扩散模型推理/微调，三行代码（`from_pretrained`→`pipe(prompt)`）即可出图/视频/音频，也是 60+ 模型家族（SD/Flux/Wan/LTX2/QwenImage…）的统一落地层。六大子系统：`pipelines/`（531 py、84 目录）端到端编排；`modular_pipelines/`（165 文件、19 家族）Block 化新范式；`models/`（unets+autoencoders 37 文件+70 个 DiT+13 控制网）；`schedulers/`（49 模块、54 类）；`hooks/`(18 文件)+`guiders/`(12 策略)推理增强；`quantizers/`(8 后端 9 实现)+`loaders/`显存压缩与权重接入。横切地基：utils/（import_utils 1023 行 `_LazyModule`+19 个 dummy）、ConfigMixin（fanIn 308）、image_processor（fanIn 221）。

## 2. 架构分层总览（16 层）

图谱 16 层按"配置→基座→引擎→编排→归档"展开：**L01-02** 配置与包基座（37 文件：README/PHILOSOPHY（109 行）/setup.py/Makefile 五查；ConfigMixin、VaeImageProcessor、callbacks、diffusers-cli）；**L03** utils（42：import_utils/hub_utils/state_dict 互转）；**L04** 模型基础设施（20：ModelMixin、`attention_processor.py` 58 处理器、`attention_dispatch.py` 8 后端路由）；**L05-06** 骨干（139：UNet 系+autoencoders 37 文件、70 个 DiT+13 控制网）；**L07-10** 可替换引擎（126：调度器 53 文件双继承 `SchedulerMixin+ConfigMixin`、量化 25、钩子引导 33、加载器 15，详见 §3/§4）；**L11-14** 编排（592：管线基座 8、模块化范式 165（最大层）=19 家族 Block 化、经典 SD 系 143=23 家族、新一代 276=59 家族全模态）；**L15-16** 归档运维（153：deprecated 34 目录、docker 8 镜像+30 个 CI 校验）。

## 3. 核心链路走读（15 步 tour）

1. **哲学**：README→PHILOSOPHY 三原则→`src/diffusers/__init__.py:37` `_import_structure` 哲学代码化。
2. **总骨架**：一切管线继承 DiffusionPipeline（`pipeline_utils.py:198`），auto_pipeline 路由。
3. **模型积木**：ModelMixin+可插拔注意力处理器+`embeddings.py`（fanOut 118）。
4. **VAE**：`autoencoders/vae.py` 全家+`autoencoder_kl.py` SD 底座+image_processor 像素进出。
5. **DiT 主干**：transformer_flux（双流）/transformer_2d/cogvideox_transformer_3d 图像-基座-视频三线。
6. **ControlNet**：`controlnets/controlnet.py` 基型，union/sparsectrl 适配新主干。
7. **调度器**：DDPM/DDIM→Euler/DPMSolver→FlowMatch Euler（SD3/Flux 主力）。
8. **引导器**：CFG 默认，PAG/APG 等免重训提质量，`guider` 参数即插即用。
9. **钩子缓存**：`hooks/hooks.py` 统一注册；五大缓存跳冗余前向。
10. **量化**：量化发生在**加载期**——`quantizers/base.py:34` 契约，声明 config 即换后端。
11. **加载器**：single_file 按指纹映射社区 ckpt；peft/ip_adapter 注入权重。
12. **SD 实战**：`pipeline_stable_diffusion.py` 读通全链路。
13. **新范式**：`modular_pipeline.py` 拆 Block 按需拼装。
14. **家族巡礼**：flux/ltx2/wan/qwenimage/cosmos 共享底座。
15. **工程化**：`utils/check_repo.py` 等校验复制粘贴式同步。

## 4. 关键子系统深潜

**DiffusionPipeline**（`pipelines/pipeline_utils.py` 2341 行）：类体 L198-2260 约 2060 行、30+ 方法，fanIn 303。`save_pretrained`:254、`from_pretrained`:640、`components`:1924；尾附 `DeprecatedPipelineMixin`:161。加载脏活在 `pipeline_loading_utils.py`（load_sub_model）。

**quantizers**：`base.py:34` ABC 契约 26 方法；`quantization_config.py:45` 枚举 8 值；9 实现类=bnb 双实现（`bnb_quantizer.py:44` 4bit+`:328` 8bit）+torchao+GGUF(纯 torch 反量化)+quanto/modelopt(FP8)/autoround/nunchaku(W4A4)/sdnq；`auto.py` 按 config 路由。

**schedulers**：`scheduling_utils.py:34` 的 KarrasDiffusionSchedulers 枚举仅 15 个成员，实际导出 54 类（49 模块）。DDPM/DDIM→DPM-Solver multistep→FlowMatch 三代；`step()` 签名统一，管线无感换调度器。

**modular_pipelines**（最大子系统）：`modular_pipeline.py`(2978 行) 定义四型 Block（Conditional/Auto/Sequential/LoopSequential，L327 起）+`ModularPipeline` 入口(L1631，`from_pretrained`:1853/`load_components`:2425 按需装载)；`components_manager.py`(ComponentsManager:302) 管组件生命周期；19 家族统一 inputs/encoders/denoise/decoders 布局，ltx2 并存两代 blocks。

**hooks**：`hooks/hooks.py`(345 行)=ModelHook+HookRegistry 地基。`models/cache_utils.py:40` `enable_cache(config)` 分发七种缓存，其中 FasterCache/FirstBlock/MagCache/SeaCache/TaylorSeer 五大新式缓存是跳步加速主力；`sea_cache.py`(1095 行) 最重、`group_offloading.py`(1061 行) 管 CPU↔GPU 换入换出。

## 5. 数据流与控制流

**加载期**：`from_pretrained`(:640) 读 model_index.json 拿清单→`load_sub_model` 逐组件解析类/下权重/meta 塞参→有量化配置则此刻替换线性层；modular 家族改走 `load_components`(:2425) 按需装载。

**推理期**（SD 管线）：`encode_prompt`:332→embeddings（CFG 拼 cond/uncond 批）→`prepare_extra_step_kwargs`:608 用 `inspect.signature` 探测 `scheduler.step` 签名→latent 噪声初始化→去噪循环 :1031-1076：每步 `self.unet()`:1042 算噪声预测（guiders 控制混合）、`self.scheduler.step()`:1062 推进、callback_on_step_end 中途干预→`self.vae.decode`:1085→postprocess→`StableDiffusionPipelineOutput`。

三个正交控制切面：调度器定时间步、引导器定每步前向与混合、钩子定前向内部跳什么——均不改管线代码即可替换。

## 6. 设计决策与权衡

**桶文件懒加载**：根 `__init__.py:37` 起按 `is_X_available()` 组装 `_import_structure`+dummy 降级，`__getattr__` 惰性导出。代价：加类须同步桶与 dummy 名册（Makefile check_dummies/check_repo/check_inits 兜底）。
**dummy 双巨物**：`dummy_torch_and_transformers_objects.py`（5537 行/369 类）+`dummy_pt_objects.py`（3861 行/253 类）领衔 19 文件，换缺 torch 也能清晰报错。
**deprecated 治理**：DeprecatedPipelineMixin(:161-197) 实例化即警告+测试跳过，`_last_supported_version` 钉死维护终点；"迁目录+mixin"双轨不删代码。
**Docker 矩阵**：8 镜像（pytorch/onnxruntime/xformers/cli/doc-builder×CPU/CUDA），CUDA 基座 12.1.0（minimum/onnxruntime）到 12.9.1（pytorch-cuda）。
**复制粘贴治理**：新家族大量 "# Copied from" 派生，check_repo 保同步——modular_pipelines 即其架构回应。

## 7. 新人上手路径

**第一天**：README→PHILOSOPHY(109 行)→只读 `pipeline_stable_diffusion.py` 的 `__call__`:780-1100 对照第 5 节走通。
**第一周**：按 t02→t12 读基类→积木→vae→换调度器（DDIM↔DPMSolver）跑同 prompt 感受解耦；实验：挂 callback_on_step_end dump 中间 latent。
**第二周起选深水区**：推理优化读 hooks（first_block_cache 最简）+quantizers（bnb 起步）；新模型接入读 modular_pipelines（ltx2/decoders.py 入门）；视频线读 wan/denoise.py+3D VAE。
**贡献准备**：CONTRIBUTING→`make repo-consistency` 过五查；动 `__init__.py` 后必跑 check_inits/check_dummies。

## 8. 已知坑与勘误（源码实证）

1. **AGENTS.md↔CLAUDE.md 逐字节镜像**：`diff -q` 验证 IDENTICAL，改一份必须同步另一份。
2. **`create_diffusers_schedular` 拼写钉版**：`convert_from_ckpt.py:375` 把 scheduler 拼成 schedular，以 "# Copied from" 传播至 scripts/ 下 audioldm:295/musicldm:292/audioldm2:287 三处；而 `convert_versatile_diffusion_to_diffusers.py:359` 拼写正确。
3. **Kolors 内嵌 ChatGLM**：`pipelines/kolors/text_encoder.py`(864 行) 从零实现 `ChatGLMConfig`:31/`ChatGLMModel`:745+`tokenizer.py`(345 行)，`pipeline_kolors.py:29` 本地导入——**不走 transformers**，文本编码器活在 kolors 目录内。
4. **SVD 抗锯齿是自研非 PIL**：`pipeline_stable_video_diffusion.py:641` `_resize_with_antialiasing` 为纯 torch 高斯核下采样（注释自认仿 skimage/Pillow），`:207` 用于 CLIP 前 224×224 resize。
5. **LTX2-IC-LoRA 最大类**：`pipelines/ltx2/pipeline_ltx2_ic_lora.py` 2543 行、42 方法，全仓最大管线类。
6. **ONNX 四件套弃用态**：`pipeline_onnx_stable_diffusion{,_img2img,_inpaint,_upscale}.py` 四管线均继承 DeprecatedPipelineMixin 且 `_last_supported_version="0.43.0"`（`pipeline_onnx_stable_diffusion.py:33-34`）——实例化即警告、CI 跳测试；`:469` 留旧别名。
7. **图谱口径勘误**："26 调度器"实为 49 模块/54 类；"9 后端"=8 目录/9 实现类（bnb 双实现）；"2060 行"指类体 L198-2260；图谱摘要称 modular_pipeline.py 有 `_REPO_TO_PIPELINE`，源码无此符号，家族路由实由 `default_blocks_name` 完成（`modular_pipeline.py:1641/:1734`）。
8. **浏览提示**：`models/` 下 modeling_utils/normalization/resnet 的图谱摘要是占位话术，实际为 ModelMixin 基类/归一化层/ResNet 块，读码勿被误导。
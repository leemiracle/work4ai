# Shap-E 源码 Onboarding（openai/shap-e @5013101）

> understand 图谱：294 节点 / 660 边 / 13 层 / 15 步 tour · fingerprints 77 文件基线
> 论文：Shap-E: Generating Conditional 3D Implicit Functions（arXiv 2305.02463）

## 1. 项目定位：一句话与全局观

Shap-E 是 OpenAI 的**文生 3D / 图生 3D 潜空间扩散系统**，核心贡献不是更大的扩散模型，而是一个两阶段架构：先用 **transmitter** 把任意 3D 资产（多视角渲染+点云）编码成一个 latent，再在 latent 空间上训练条件扩散模型直接生成。相比 Point-E（扩散在点云空间），Shap-E 的生成目标从显式几何换成了**隐式函数参数**——一个 latent 经参数投影展开即为 NeRF/SDF 模型，天然同时支持体积渲染与网格提取两种出口。

仓库只有约 77 个源码文件（Python 单语言），却是三份血统的缝合：扩散体系移植自 OpenAI improved-diffusion（`shap_e/diffusion/gaussian_diffusion.py`），Karras 采样器移植自 k-diffusion，MetaModule 参数注入移植自 pytorch-meta——理解这三条移植线，源码就读完了一半。

## 2. 顶层架构：两阶段管线

```
                    阶段一 transmitter（训练 3D→latent 编码器）
3D 资产(OBJ) ──Blender 离线渲染──> 多视角 RGBA + 点云 + RGBD
              │  data_util.load_or_create_multimodal_batch 组装（data_util.py:19）
              ▼
      ChannelsEncoder（channels_encoder.py:29/101，959 行仓内最大文件）
      点云/多视角多模态 → latent 通道数组（多轮 unroll 训练）
              ▼
      LatentWarp（Tan2LatentWarp 有界化，bottleneck.py:47）
      + ClampDiffusionNoiseBottleneck（扩散噪声钳制，bottleneck.py:81）
              ▼
      latent (1024×1024 通道数组)

                    阶段二 latent 扩散（text300M / image300M）
text/image ──CLIP 塔──> 条件嵌入 ──┐
                                  ▼
      PointDiffusionTransformer / PointDiffusionPerceiver（300M backbone）
      SplitVectorDiffusion 适配壳（latent_diffusion.py:7）
      ← gaussian_diffusion.py（1143 行数学引擎）+ k_diffusion.py（采样器）
                                  ▼
      生成的 latent
              ▼
      ChannelsParamsProj（params_proj.py:138）投影回 MetaModule 参数字典
              ▼
      MLPNeRSTFModel（nerstf/mlp.py:45）＝同一 MLP 同时输出 density/SDF/纹理
              ▼
      NeRSTFRenderer（nerstf/renderer.py:19，双继承）→ NeRF 体积渲染 ∥ STF 网格导出
```

关键类型骨架全部定义在 `shap_e/models/transmitter/base.py`：`Encoder`(:14)→`VectorEncoder`(:32)→`ChannelsEncoder`(:82) 三级契约，`Transmitter`(:131) 组合体，`VectorDecoder`(:145)/`ChannelsDecoder`(:176) 双解码器——`forward` 就是 `encode_to_bottleneck→bottleneck_to_params` 两步（transmitter/base.py:58-59）。

## 3. 目录地图：13 层图谱导览

图谱 13 层按数据流自底向上（L01→L13），对应仓库目录：

| 层 | 内容 | 目录/文件 |
|---|---|---|
| L01 | 项目门面与文档 | README/model-card/samples/setup.py |
| L02 | 通用工具 | `shap_e/util/`（AttrDict/data_util/image_util/io/notebooks） |
| L03 | 渲染数据结构 | `shap_e/rendering/` 根（ViewData/TriMesh/TorchMesh/PointCloud/mc/ply） |
| L04 | 光线投射引擎 | `shap_e/rendering/raycast/` |
| L05 | Blender 离线渲染 | `shap_e/rendering/blender/` |
| L06 | 神经网络基元 | `shap_e/models/nn/`（meta/ops/camera/encoding/pointnet2/checkpoint） |
| L07 | STF 表面场 | `shap_e/models/stf/` |
| L08 | NeRF/NeRSTF | `shap_e/models/nerf/` + `nerstf/` |
| L09 | transmitter 编码器族 | `shap_e/models/transmitter/` |
| L10 | 生成模型骨干 | `shap_e/models/generation/` |
| L11 | 扩散引擎 | `shap_e/diffusion/` |
| L12 | 模型装配与几何契约 | models 根（configs/download/query/renderer/volume） |
| L13 | 示例 notebook | `shap_e/examples/` |

一个容易忽略的事实：`shap_e/models/nn/__init__.py` **不是空文件**（models/nn/__init__.py:1-2 `from .meta import *; from .ops import *`），MetaModule/MetaLinear 可从 `shap_e.models.nn` 直接导入——而其余 12 个 `__init__.py` 全是空标记，对比之下这是唯一的非空 barrel。

## 4. 核心数据流：文生 3D 推理全路径

以 `sample_text_to_3d.ipynb` 为例（L13），五步走完一条推理链：

1. **装配**：`load_model("text300M", device)` 经 `configs.py:38 model_from_config` 按 YAML `name` 分发实例化模型与扩散对象，权重 URL 登记在 `download.py:16 MODEL_PATHS`（transmitter/decoder/text300M/image300M 四组 azure 地址+sha256 校验，缓存在 `~/.cache/shap_e`）。
2. **采样**：`sample_latents`（diffusion/sample.py:31）是推理唯一入口。guidance≠1 时 batch 翻倍拼零条件（sample.py:55），Karras 路径走 `karras_sample`（k_diffusion.py:111），否则 `uncond_guide_model` 包装后 `diffusion.p_sample_loop`（sample.py:78-85）。text300M 默认 guidance 15.0 / Karras 64 步。
3. **解码渲染（NeRF 出口）**：`decode_latent_images`（util/notebooks.py:47）→ `ChannelsDecoder` 把 latent 投影成 NeRSTF 参数 → `NeRSTFRenderer` 体积渲染多视角 → 拼 gif。
4. **解码网格（STF 出口）**：`decode_latent_mesh`（util/notebooks.py:65）→ SDF 体素场采样 → `marching_cubes`（rendering/mc.py:11，纯 torch 实现+按 device 缓存查找表 McLookupTable:206）→ TriMesh → `write_ply` 落盘。
5. **复用**：`encode_model.ipynb` 反向走同一条链：cactus OBJ（25.8 万顶点）经 `load_or_create_multimodal_batch` 渲染编码回 latent，验证双向通道。

## 5. 关键机制深潜：三个必懂的设计

**（1）latent 数值工程：warp→bottleneck→params_proj 三连**。encoder 输出的原始 latent 无界，直接做扩散目标数值不稳：`Tan2LatentWarp`（bottleneck.py:47）用双重 tan 把 latent 压到 [-1,1]（`scale=np.tan(np.tan(1.0)*coeff1)` 归一），`ClampDiffusionNoiseBottleneck`（bottleneck.py:81）在加噪前钳制防溢出；投影侧 `ChannelsParamsProj`（params_proj.py:138）把 1024 token 各自投影出一份 MetaModule 参数——**latent 不是特征向量，而是模型参数本身**。

**（2）MetaModule 函数式参数注入**（nn/meta.py:82）。所有 MLP 骨架（MetaLinear/MetaMLP）把权重注册成 meta 参数，`forward` 时由外部张量注入而非读自身 `nn.Parameter`——这是「一个 decoder 类实例 + 每 latent 一套参数 = 无限个 3D 模型」的实现基础，配套 `checkpoint`（nn/checkpoint.py）支持 meta 态下的梯度重计算省显存。

**（3）NeRSTF 双头输出**。`MLPNeRSTFModel`（nerstf/mlp.py:45）在同一 MLP 头上按 `indices_for_output_mode`（nerstf/mlp.py:117）的通道布局同时产出 sdf=(0,1)/density/stf 纹理/nerf 颜色多组语义——`h_map.sdf=(0,1)` 起步，`direction_dependent_shape=True` 时形状依赖视线方向（注释明示为兼容旧模型）。`NeRSTFRenderer`（nerstf/renderer.py:19）`class NeRSTFRenderer(RayRenderer, STFRendererBase)` 双继承，一个渲染器两条路径：体积渲染出图（NeRF）与 SDF 光线投射/网格提取（STF）。

## 6. 渲染基础设施：四条路径各司其职

| 路径 | 用途 | 关键实现 |
|---|---|---|
| NeRF 体积渲染 | 可微出图/训练 | ray.py:15 `render_rays` 体渲染方程 + RayVolumeIntegral(:208) + Stratified/Importance 双采样器(:410/:459)；TwoStepNeRFRenderer(nerf/renderer.py:15) 粗细两段式 |
| raycast | 无 pytorch3d 的可微备胎 | cast.py:30 `cast_rays` 最近交点 + RayCollisionFunction(:96) 自定义 autograd.Function 保法向梯度；raycast/render.py:16 Lambert 漫反射 |
| pytorch3d 软光栅 | 快速 STF 渲染 | pytorch3d_util.py:33 `render_images`，:207 `blender_uniform_lights` 与 Blender 共享光照常数对齐分布 |
| Blender 离线 | 训练数据生产 | blender/render.py:18 `render_model` 子进程驱动 685 行 bpy 脚本（blender_script.py:42 `import_model`→:91 `normalize_scene`→:469 `render_scene`），Linux headless 自动加 `xvfb-run` |

相机与几何契约：`DifferentiableProjectiveCamera`（nn/camera.py）是逐像素光线生成唯一来源；`Query`（query.py:8）是贯穿所有模型 forward 的载荷；`VolumeRange`/`BoundingBoxVolume`（volume.py:12/:89）决定光线采样区间。

**易踩坑（源码实证）**：Blender 二进制定位读的是 `BLENDER_PATH` 环境变量（blender/render.py:135，`os.getenv("BLENDER_PATH", None)`）——不存在 `BLNDER_BINARY` 之类的名字；找不到时报错文案明确提示 set the environment variable `BLENDER_PATH`（blender/render.py:144）。

## 7. 工程细节与勘误（源码级）

- **扩散数学全在一处**：`gaussian_diffusion.py` 1143 行含 beta 调度族（:45）、GaussianDiffusion(:175)、SpacedDiffusion(:1004)、training_losses(:810)、DDIM(:599)/DDPM(:499) 双采样器；Shap-E 仓库不含训练入口脚本（训练在 OpenAI 内部），本仓定位是推理+transmitter 复现。
- **Karras 采样器是适配层**：`KarrasDenoiser`（k_diffusion.py:31）把离散 GaussianDiffusion 重参数化到连续 σ 域（SNR 缩放），`get_sigmas_karras`（:194，ρ=7.0）出 σ 调度，Heun(:239)/DPM/Euler 祖三采样器可选。
- **生成模型文件名与内容错位**：backbone 叫 `PointDiffusionTransformer`（transformer.py:151），但它处理的是 latent 展开的「伪点云」；image300M 实际走 `PointDiffusionPerceiver`（perceiver.py:161）交叉注意力骨干，`CLIPImageGridPointDiffusionTransformer`（transformer.py:301）与 Upsample 变体(:371) 是另一条线。`SplitVectorDiffusion`（latent_diffusion.py:7）在 latent 通道与点云 token 两种布局间 reshape（`n_ctx` 上下文长度），并断言 wrapped 输出通道翻倍（eps/var 各半）。
- **CLIP 是仓内复刻**：`ImageCLIP`（pretrained_clip.py:13）attention-pooling 视觉塔+文本塔，权重从 OpenAI 官方下载；`FrozenImageCLIP`(:219) eval 冻结；`embed_images_grid`(:177) 是 image 条件的 grid 特征出口。
- **notebook 图覆盖为零是扫描器局限**：ipynb 的 import 不被静态扫描捕获，图谱中 examples 对 util/transmitter 的 13 条 depends_on 边为工人手工补录；读图谱时 notebook 相关边均属此列。
- **样本资产**：`examples/example_data/cactus/` 含 25.8 万顶点 OBJ（77.5 万行）与约 50 材质 MTL——encode_model.ipynb 的输入素材，也是测 transmitter 编码质量的最小样本。

## 8. 新人上手路径（建议 3 天）

**Day 1 跑通直觉**：读 README → 跑 `sample_text_to_3d.ipynb`（L13）→ 对着图谱 T03-T06 步走一遍 sample_latents→KarrasDenoiser→transformer 的调用链；重点读 `diffusion/sample.py`（79 行，全仓最小入口）与 `download.py` 的 MODEL_PATHS。
**Day 2 吃透 transmitter**：从 `transmitter/base.py`（契约）→ `channels_encoder.py`（实现主体）→ `bottleneck.py`+`params_proj.py`（latent 工程）→ `nn/meta.py`（参数注入）；对照 `encode_model.ipynb` 验证理解；图谱 T10-T12 步是这条线。
**Day 3 渲染双头**：`nerf/ray.py` 体渲染数学 → `nerstf/mlp.py` 的 output_mode 通道布局 → `nerstf/renderer.py` 双继承 → `rendering/mc.py` Marching Cubes；有余力再看 `blender/blender_script.py` 的 685 行 bpy 全流程（图谱 T13-T15 步）。

调试入口提示：`load_model`/`load_config` 支持任意四组名字（download.py:111/129 的 KeyError 报错会列出全部合法名）；想要网格而不是 gif 时直接用 `decode_latent_mesh`，它返回 `TriMesh`（rendering/mesh.py，支持 OBJ/PLY 写出）。

---
*锚点统计：本文 40+ 个源码行号锚（文件:行号 格式），全部经仓库 @5013101 实证。图谱文件：仓内 `.understand-anything/knowledge-graph.json`。*

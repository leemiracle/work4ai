# 05 · nn/meta.py + ops.py — MetaModule 参数注入与积木箱

## 角色定位
`shap_e/models/nn/` 是全模型层的公共地基，其中 `meta.py` 的 `MetaModule` 体系回答 Shap-E 最根本的工程问题：**「latent 即模型」如何实现**。普通 nn.Module 的权重挂在自身 `nn.Parameter` 上；MetaModule 把权重注册成 meta 参数，forward 时由外部传入的 params 字典注入——这样一份类定义 + 每 latent 一套参数张量 = 海量个不同 3D 模型。`ops.py` 提供全部可注入的层积木。注意 `models/nn/__init__.py:1-2` 是全仓唯一非空 barrel（`from .meta import *; from .ops import *`），MetaModule 可从 `shap_e.models.nn` 直接导入。

## 内部结构
**meta.py**：`MetaModule`(:82) 基类维护 `_meta_params`/`_meta_state_dict` 两个集合；`register_meta_parameter`(:113) 把参数登记进 meta 域；`named_meta_parameters` 提供迭代器；类 docstring 明示移植自 SIREN 的 torchmeta（MIT），并规定 meta 权重**不带 batch 维**（如 [d_out, d_in]），调用时自动 tile 到 batch——文档解释了这个反直觉选择：要求 batch 维为 1 会造成 silent failures。
**ops.py**：激活函数族 `get_act`（gelu/swish/gegllu/siren）、`MetaLinear`/`MetaMLP`/`LayerNorm` 可注入层、`PointSetEmbedding` 点集嵌入、`mlp_init` 初始化器。
配套：`checkpoint.py` 的 `checkpoint`/`CheckpointFunction` 支持 meta 态梯度重计算（NeRF 训练省显存）；`camera.py` 的 `DifferentiableProjectiveCamera`（相机不在 meta 体系，是普通 Module）；`encoding.py:posenc_nerf`/`spherical_harmonics_basis` 编码；`pointnet2_utils.py` PointNet++ 纯 torch 复刻（`farthest_point_sample` 供点云编码）。

## 外部连接
消费者贯穿模型层：`MLPNeRSTFModel`/`MLPSDFModel`（nerstf、stf 包）骨架是 MetaMLP；`BoundingBoxVolume`（volume.py:89）、`RayRenderer`（models/renderer.py:17）等基类直接继承 MetaModule。参数字典的生产者是 `ChannelsParamsProj`（transmitter/params_proj.py:138）——params_proj 与 meta 是一对「生产者/消费者」，Shap-E 的 decoder 权重从不真正训练，全部来自 latent 投影。

## 数据流
一次 NeRSTF 渲染前向：扩散生成的 latent → params_proj 输出 `{name: [batch, ...]}` → `NeRSTFRenderer.forward(query, params=...)` → 各 MetaLinear 层用 `params[f"{path}.weight"]` 替代自身权重做 matmul → 梯度同时流向模型输出与 params 张量（latent 可训）。graph 全程保留——meta 注入不是 detach 的黑盒，diffusion 采样出的 latent 若接 loss 仍可反传。

## 设计决策
（1）**基于 SIREN torchmeta 改造**：Shap-E 需要的其实不是 meta-learning 而是「函数式参数化」，借用 torchmeta 避免重造注册表；改动包括 batch 维约定的显式化（docstring 里的 silent failure 教训）。
（2）**tile 而非 broadcast**：注入时 weight unsqueeze 后 tile 到 batch——显存换正确性，[1, d_out, d_in] 的 lazy broadcast 在某些内核下静默出错，宁可显式复制。
（3）**checkpoint 适配 meta**：torch 原生 checkpoint 假设参数来自 module 自身，`CheckpointFunction`（checkpoint.py）重写以支持重计算时 params 再注入——没有这一步，NeRF 两段式采样+meta 的组合会显存爆炸。

## 新人提示
入门只需读 meta.py:82-160（MetaModule 类定义与三个 register 方法），ops.py 的 MetaLinear.forward（注入发生的现场）。**验证实验**：手写 `mlp = MetaMLP(...)`，构造随机 params 字典调 forward，对比不传 params 的默认行为——10 行代码看清机制全貌。易错点：meta 参数名带完整模块路径前缀（`layers.0.weight` 风格），手拼字典时漏前缀会 KeyError；调试时先 `list(model.named_meta_parameters())` 拿到权威名单。checkpoint 的使用见 ray.py 采样循环里的传参。

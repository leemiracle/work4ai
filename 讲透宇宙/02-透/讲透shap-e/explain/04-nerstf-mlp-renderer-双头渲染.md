# 04 · nerstf/ — NeRSTF 双头模型与渲染器（论文核心创新）

## 角色定位
`shap_e/models/nerstf/` 两个文件是 Shap-E 论文的点题之笔：`mlp.py` 的 `MLPNeRSTFModel` 在**同一个 MLP** 上同时输出 NeRF 的 density/颜色与 STF 的 SDF/纹理，`renderer.py` 的 `NeRSTFRenderer` 用双继承把两种渲染路径统一在一个渲染器里。这解决了 Point-E 之后的核心矛盾：隐式函数生成若只支持体积渲染，网格提取需后处理且失真；若只支持 SDF，渲染质量受限。Shap-E 的答案是两个头共享全部中间层，latent 一次生成、双路消费。

## 内部结构
**mlp.py**：`MLPDensitySDFModel`(:11) 是 density+SDF 的两任务基类；`MLPNeRSTFModel`(:45) 构造参数里三个开关（`direction_dependent_shape=True` 注释明示「To be able to load old models」，`separate_nerf_channels`/`separate_coarse_channels`）决定输出通道布局，由 `indices_for_output_mode`(nerstf/mlp.py:117) 返回 `h_map/h_directionless_map` 两张 IndexMapping；激活函数分头配置（sdf 用 tanh、density 用 exp、纹理用 sigmoid，:63-65）。`indices_for_output_mode` 的布局：`h_map.sdf=(0,1)` 起步，direction_dependent 时 density_coarse/fine 共占 (1,2)、stf 纹理 (2,5)、nerf 颜色 (3,6)/(6,12) 按开关分叉。
**renderer.py**：`class NeRSTFRenderer(RayRenderer, STFRendererBase)`(:19) 单类双身份——继承 `models/renderer.py:55 RayRenderer`（NeRF 路径）与 `stf/renderer.py` 的 `STFRendererBase`（SDF 路径）。

## 外部连接
上游：`ChannelsParamsProj`（transmitter/params_proj.py:138）投影出的参数字典注入本模型（MetaModule 机制，模型自身权重即 latent 展开值）；查询载荷是 `Query`（models/query.py:8，position/direction/t_min/t_max）。下游：NeRF 路径调 `render_views_from_rays`（models/renderer.py:172）+ nerf/ray.py:15 `render_rays`；STF 路径走 `stf/renderer.py` 的网格提取（marching cubes）与双后端渲染。渲染区间由 `BoundingBoxVolume`（models/volume.py:89）决定。

## 数据流
**NeRF 出图**：Query 光线束 → `forward` 按 `h_map` 切出 density/颜色通道 → 体渲染方程（透射率加权积分）→ RGBA 图像。**STF 出网格**：体素格点 Query → 切出 sdf 通道 → `rendering/mc.py:11 marching_cubes` 提取零等值面 → TorchMesh → 顶点色纹理查询。两条路径共享同一份 MLP 权重与中间特征——差异只在最后按 `h_map` 索引取哪几路输出。

## 设计决策
（1）**多头共享躯干 vs 两个独立模型**：共享让 latent 容量被两任务共同正则化（SDF 的几何先验帮 NeRF 的密度场更贴表面），也把参数量减半；代价是通道布局耦合在 `indices_for_output_mode` 的硬编码里。
（2）**direction_dependent_shape 的历史包袱**：默认 True 只为加载旧 checkpoint——视线方向参与 SDF 预测在物理上不自然（形状不该依赖观察者），注释已明示未来模型应设 False，这是罕见的「论文模型带着实验痕迹发布」的实证。
（3）**双继承而非组合**：Python 双继承在此合法且最短——两个基类方法集不相交，`NeRSTFRenderer` 自身几乎零代码（:19 一行类定义），代价是读者必须同时了解两条父类链。

## 新人提示
先读 `indices_for_output_mode`（nerstf/mlp.py:117-160，纯数据布局无数学），对照注释画一张通道分配表，再读 forward。**关键验证实验**：加载 transmitter 后打印 `model.h_map`，肉眼确认 sdf/density/stf/nerf 各自的通道区间。渲染两个出口的对照实现在 `util/notebooks.py`：`decode_latent_images`(:47) 走 NeRF、`decode_latent_mesh`(:65) 走 STF，同一 latent 各跑一次即可看到双头输出的差异。易错点：STF 提取网格时 SDF 的符号约定（负内正外还是反之）与 marching cubes 的零等值面配对，改动前先跑 cactus 样例对齐。

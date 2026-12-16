# 02 · fastai/torch_core.py：torch 互操作基座

## 角色定位
torch_core.py（893 行，`nbs/00_torch_core.ipynb` 为正本）是 fastai 全库的**约定层**：所有后续模块的类都建在它打下的地基上。它做三件事：给 torch 张量补类型系统（TensorBase 谱系）、提供设备/内存卫生工具（to_detach 家族）、以及一整套显示协议（show_image 家族）。读懂它，fastai 其他文件里"凭空多出来的方法"就都有了出处。

## 内部结构
- **张量工厂与转换**：`tensor()`（L147）统一把 array/list 转 torch 并保持 fastai 子类；`set_seed` 家族管理可复现性；
- **显示协议**：`show_image`（L68）/`show_images`（L94）/`subplots`——所有 show_* 方法（DataLoaders.show_batch、interpret.plot_top_losses 的底层）都落在这里，matplotlib 上下文统一走 ctx 参数；
- **内存与设备卫生**：`to_detach`（L240，全库被引最多的工具之一：detach+cpu+.item 化，gather 参数配合分布式归集）、`to_cpu`（L291）、`to_device/to_np/to_concat`；
- **类型系统**：`TensorBase`（L355）继承 torch.Tensor，为张量注册 `_workspace` 元数据与 show 能力；派生树 `TensorImageBase`（L430）→ `TensorImage`（L436）→ `TensorImageBW`（L439），还有 TensorMask/TensorCategory 等数十个语义子类——这是 fastai"变换按类型分派"的根基；
- **模块工具**：`params/trainable_params`（冻结层区分 trainable/bn 参数）、`one_hot`、`init_default/cond_init`（权重初始化策略）、`requires_grad`。

## 外部连接
- **重依赖 fastcore**（`from fastcore.all import *` 一行贯穿全库）：L 列表、TypeDispatch/typed、@patch、Transform、GetAttr 这些"fastai 风格"的原语其实来自外部库 fastcore——torch_core 里看不到它们的定义是正常的，不是代码缺失；
- 上游被所有模块 import：`learner.py`、`layers.py`（Lambda 层、PoolFlatten）、`losses.py`（BaseLoss 直接建在 Module 上）、vision/text/tabular 全线；
- `ArrayImage/ArrayMask`（numpy 侧镜像类型）与 TensorImage 双轨，供 notebook 交互展示。

## 数据流
一条数据从磁盘到训练：PILImage（vision/core.py）→ item_tfms → `TensorImage`（本文件类型，to_device 搬运）→ batch 级增强（augment.py 直接操作 TensorImage，`TensorImage.affine_coord` 等坐标变换方法注册在类型上）→ 计算得到 loss 后 `to_detach` 送回 CPU 存指标。类型标签随数据流转全程携带，show/decode/变换分派全凭它。

## 设计决策
1. **语义子类代替裸张量**：图像、掩码、类别各是 Tensor 子类，Transform 的 encodes 按类型多态——代价是与第三方库交互时要显式转换，收益是管线自动正确；
2. **to_detach 默认 cpu+gather**：指标与可视化永不隐性持有 GPU 引用，分布式下自动归集 0 号进程——一个工具函数吃掉三类常见 bug；
3. **显示协议走 ctx**：show 函数接收 ax/ctx 并返回它，使得批量绘图能共享坐标轴上下文，interpret 的 top_losses 网格因此零额外胶水；
4. **_pytorch_doc.py 单列**：torch 符号到文档站的映射独立成文件（L1-3 的 `__all__` 与之配合），避免污染核心。

## 新人提示
- 遇到"这个张量方法哪来的"先查 TensorBase 子类与 fastcore 的 @patch，再查类型分派表；
- 自定义数据类型建议继承 TensorBase 并在类上挂 `_show_args`，能免费获得 show/decode 能力；
- to_detach 的 gather=True 只在分布式训练有意义，单卡写推理循环时手动置 False 可省一次 all-gather；
- tree-sitter 静态分析会把大量 `@patch` 到 torch 类的方法识别为"模块级自由函数"（图谱中表现为 function 节点+related 边），这是 fastai 风格的固有现象，不是解析错误。

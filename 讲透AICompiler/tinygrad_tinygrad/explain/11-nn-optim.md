# 11 · nn 层库与 optim 训练算子：薄层之道与优化器特例树

> 锚点基于 commit `8e4d972b` 逐行核实；路径省略 `tinygrad/` 前缀。`tinygrad/nn/` 六文件共 2132 行，承担 PyTorch 用户的 torch.nn+torch.optim 双角色——但哲学相反：**层是薄参数容器，数学全部下沉 Tensor 算子；优化器是特例树，实现类只有两个**。

## 一、角色定位

`nn/__init__.py`（411 行）是 PyTorch 兼容层库：BatchNorm/Conv/Linear/四种 Norm/RMSNorm/Embedding/LSTMCell，每类只做三件事——按 PyTorch 公式初始化参数、`__call__` 一行转发 Tensor 方法、docstring 嵌可执行示例。没有 autograd（01 篇）、没有 kernel（04-05 篇）。`optim.py`（179 行）：Optimizer 基类 + LARS/LAMB 两个实现类 + SGD/AdamW/Adam/Muon 四个"配置函数"。`onnx.py` 零依赖 ONNX 运行时，训练算子反向复用 optim。`state.py` 权重 IO，`datasets.py` 14 行下载 MNIST/CIFAR，`torch.py` 4 行把 `torch` 前端指到 extra/torch_backend（:4，release 不含 extra）。这层的存在感全在"少"：读完 2000 行即对齐 API 面，同时看清复杂性被搬去了哪里。

## 二、内部结构

### 层库：函数与类混装的 PyTorch 面

`Conv1d` 是**函数不是类**（:62），直接 `return Conv2d(..., (kernel_size,), ...)`——一维是二维特例，继承都嫌重；`ConvTranspose2d(Conv2d)`（:130）真继承但只改行为。`Conv2d.__init__` 的 `padding='same'` 手工换算两侧 pad（:89-92），stride≠1 拒绝；初始化守 PyTorch 语义（Conv :96-98、Linear :160-162）。`RMSNorm.__call__` 三段式值得背下：`x.float().rmsnorm(eps).cast(x.dtype)`（:290-291）——**先升 float 再算再降回**，全仓数值卫生惯用法。`Embedding` 双实现（:386-388）：默认 `_embedding_fwd`（:360-362）用 `arange == idx` one-hot 展开加 sum——纯张量、可微、可融合；`USE_ATOMICS` 打开时换自定义前向（:364）。

### _embedding_bwd：层库里唯一的手写 kernel（:305-363）

Embedding 反向是 scatter-add，纯张量展开会按词表大小爆炸，故下沉手写：`_embedding_bwd_kernel`（:323-361）在 UOp 层搭三层 range（:328-331）；词表分片时每设备只认领自己的区间（:316-321/:340-343）；原子加按设备选方言——CPU/NULL 用 C 内联 `__atomic_fetch_add`（:355-356），AMD 用 `__hip_atomic_fetch_add`（:357-358）。kernel 经 `custom_kernel` 挂进图（:362），作为 `grad_fxn` 传给 `Tensor.call`（:387）——autograd 与手写 kernel 的接口就这两个参数。

### optim.py：两实现类吃下六个名字

文件头注释定调 "sorted in order of increasing complexity"（:1）。`Optimizer` 基类（:7-60）三要点：lr 存**单元素 Tensor**（:20）使学习率调度进图；fused 模式预计算 `pos_params` 前缀和（:22），`schedule_step`（:41-57）把所有参数 cat 成一整条跑 `_step` 再切回（:51-53）——**优化器步也享受单 kernel 融合**；`TRAINING` 硬门禁（:45-47，报错文案教你 `Context(TRAINING=1)`）。

特例树两支：**LARS 支**（:95-129）——`SGD` 是 `tcoef=0.0` 的 LARS（:74-80 注释："trust coeff 0 就是标准 SGD"），`Muon` 是带 Newton-Schulz 迭代的 LARS（:83-93，`newton_schulz` :123，禁 fused :91）；`_step` 内 classic 与 popular momentum 分居 lr 乘法两侧（:119/:125），pre/post weight decay 亦然（:117/:127）。**LAMB 支**（:147-179）——`AdamW` 是带 wd 的 adam 模式 LAMB（:132-138），`Adam` 是 wd=0（:139-145）；`b1_t/b2_t` 偏差计数器是 Tensor 且在 `_step` 里**图内自乘**（:157/:163-164）——bias correction 不离开 GPU。`OptimizerGroup`（:62-71）拼多个优化器一批：不调 `super().__init__`（:66 pylint 注释），`schedule_step` 展平各子输出（:71），不同超参的参数组共享一次 realize。

### onnx.py：零依赖 ONNX 运行时

`PBBufferedReader`（:73）+`OnnxPBParser`（:121）是**手写 protobuf wire format 解析器**（三个 enum :13/:20/:29），不依赖 onnx 官方包。`OnnxRunner`（:287）按 opset 分发；`get_onnx_ops`（:395-1229）三层 dict 合并：40+ 纯逐元素算子一行映射 Tensor 方法（:1223），其余 locals() 收集（:1225-1228）。最妙是训练算子 `Adam`（:1188-1208）：函数体内 `from tinygrad.nn.optim import Adam as TinyAdam`（:1190）延迟导入，把 ONNX 传入的 V/H 状态 **reshape 后直接注入优化器实例**（`opt.m/opt.v/opt.lr = ...` :1196），偏差计数器按步数 T 手工重建（:1197-1202，注释点破 off-by-one："T-1 since it's applied again at the start of _step"；:1195 坑：FUSE_OPTIM 会改 m/v 形状）——ONNX 训练图复用 tinygrad 优化器内核。延迟导入同时解两层：onnx 推理用户不付 optim/TRAINING 的 import 代价；nn 包内部不形成顶层依赖。

### state.py 与 datasets.py

`TensorIO`（:8）把 Tensor 适配成 `io.RawIOBase`——**张量当文件用**，safetensors 的 safe_load/safe_save（:51/:64）与 torch_load（:207）同基。`load_state_dict` 的 `consume=True`（:128）允许加载器吃掉 state_dict 换内存——10 篇 from_gguf 用的就是它；zip/tar_extract（:168/:188）图内解压。`datasets.py` 14 行：`Tensor.from_url(..., gunzip=True)` 拉字节流手工跳 idx 头（:8）——数据集加载也是张量算子。

## 三、外部连接

- **向下**：层 `__call__` 一行转发（Conv2d:105 → `x.conv2d`、Linear:164 → `x.linear`），实现在 Tensor mixin（01 篇）与 decomp；`_embedding_bwd` 的 custom_kernel 落在 UOp 图上。
- **向上**：`llm/model.py` 大量消费 Linear/RMSNorm/Embedding（10 篇）；state.py 是 from_gguf/from_hf 装载通道（model.py:939）。
- **横向**：optim 依赖 helpers 的 FUSE_OPTIM/TRAINING（:3）与 engine 调度（`Tensor.realize` :39）；onnx 依赖 `mixin/op` 的 ReductionStr（:6）。
- **测试**：`test/external/models` 用 onnx.py 跑真实模型动物园；datasets 喂 test_mnist。

## 四、数据流

一次训练步（TinyJit 捕获下）：前向层容器逐个 `__call__` 产 loss——全惰性 → `loss.backward()`：01 篇 function.py 沿图追踪；Embedding 反向命中 `grad_fxn=_embedding_bwd`（:387），原子 kernel 进图 → `opt.step()`：`schedule_step`（:41）过 TRAINING 门禁；fused 路径把 N 个参数与梯度各 cat 成一整条（:51-52），LAMB `_step` 在整条上做 m/v 更新与 bias correction（:167-170，全在图内），切回原形状（:53）后 assign（:56）→ `Tensor.realize(*...)`（:39）触发 02 篇调度：优化器步与前向、反向的存活 buffer 一起被规划进批次——**训练三阶段共享一次调度**，这是 fused 优化器的真正收益。`zero_grad`（:29-33）只置 None，下轮追踪从零开始。

## 五、设计决策

- **参数容器薄到极致**：nn 层不含数学，PyTorch 兼容面=初始化公式+一行转发。层永不过时——算子优化自动惠及所有层；代价是读层学不到算法，得去 mixin/decomp 找。
- **优化器特例树**：SGD/Adam 被还原为 LARS/LAMB 的配置点，六个名字两个类。洞见是：**这些算法本来就是同一更新式的参数化**。Muon 的 Newton-Schulz 是唯一真增量（:123）。
- **一切进图**：lr、β 衰减计数器、动量 buffer 全是 Tensor——学习率热更新、bias correction 全 JIT 化，训练步里 CPU↔GPU 同步归零。
- **Embedding 双实现按需切换**：默认纯张量版保兼容，USE_ATOMICS 版手写 kernel 保性能——同一算子两级实现的显式版本管理。
- **ONNX 复用 optim 而非重写**（:1190-1202）：m/v/t 不过是几个张量，谁的图都装得下——"优化器即数据流"的终极证明。

## 六、新人提示

1. 找 PyTorch 等价 API 先翻类名，但实现细节（如 conv padding 语义）要看转发的 Tensor 方法，别在层类里找。
2. `TRAINING must be enabled`（:45-47）是护栏不是 bug：训练脚本开头 `with Context(TRAINING=1)` 一劳永逸。
3. Muon 与 fused 互斥（:91）；OptimizerGroup 的 fused cat 范围在各子优化器内部，组级不融合。
4. onnx 的 Adam 状态注入依赖 `FUSE_OPTIM=0` 时形状稳定——ONNX 训练图 m/v 形状诡异先查 fused（:1195）。
---
*understand 流水线 explain 工人 · 外围与工具链组 5/6 · 2026-11-18*

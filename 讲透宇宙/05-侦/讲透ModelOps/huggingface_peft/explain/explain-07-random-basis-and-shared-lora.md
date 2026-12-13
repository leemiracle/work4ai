# explain-07 · 随机基与共享 LoRA：冻大矩阵、训小向量

> 覆盖图谱层 8（30 文件：`vera` 四件、`frod` 四件、`pvera` 五件、`randlora` 五件、`tinylora` 四件、`unilora` 四件、`vblora` 四件）。

## 1. 角色定位

七个包共享同一动机：LoRA 每层都要训 A、B 两个矩阵，那就把大矩阵冻结成「共享基」，每层只留极少量可训练参数。VeRA（`src/peft/tuners/vera/config.py:29`）是原型：全模型共享一对随机大矩阵，每层只训两个缩放向量。六个变奏：FRoD（`src/peft/tuners/frod/config.py:28`）从基座权重「学」出投影基；PVeRA 把它贝叶斯化；RandLoRA（`src/peft/tuners/randlora/config.py:28`）用多个随机稀疏基保满秩；TinyLora 冻结 SVD 因子加固定高斯投影，全模型只剩一个可训练向量；UniLoRA 把低秩因子换成共享向量库的下标组合；VBLoRA（`src/peft/tuners/vblora/config.py:29`）把下标升级为可微 top-k 路由。这层卖「参数预算」，与层 6 量化后端、层 7 容量调度都正交。

## 2. 内部结构

**VeRA（四件，原型）。** 层类不继承 `nn.Linear` 而是 `class Linear(nn.Module, VeraLayer)`（`src/peft/tuners/vera/layer.py:142`），基权重一律经 `get_base_weight`／`set_base_weight` 协议，前向结果过 `quantization_backend.maybe_clone_base_result`（`src/peft/tuners/vera/layer.py:266`）——新架构方法包的标准姿势。模型侧对 `nn.Linear`、`Conv1D` 与量化线性层返回同一个 Linear（包内无 bnb.py）；共享矩阵尺寸由 `_find_dim`（`src/peft/tuners/vera/model.py:113`）取全部目标层最大输入输出维，初始化用手写版 `_kaiming_init`（`src/peft/tuners/vera/model.py:49-75`）。

**FRoD（四件，权重感知基）。** 前向 `frod_weight = U @ (S + L) @ V.T`（`src/peft/tuners/frod/layer.py:241`，S 为 COO 稀疏谱修正、L 为对角谱缩放），`get_delta_weight` 返回 `frod_weight - base_weight`（`src/peft/tuners/frod/layer.py:243-245`）保住 merge 语义；U 的求解在 `_calculate_frod_u_and_lambda`（`src/peft/tuners/frod/layer.py:135-146`，float64 CPU solve/pinv 回退），稀疏乘法有 fp16/bf16 致密化回退（`src/peft/tuners/frod/layer.py:262-269`）。层类真继承 `nn.Linear` 但 `super(nn.Linear, self).__init__()` 跳过其权重构建（`src/peft/tuners/frod/layer.py:172-173`）。共享投影的组织最有辨识度：`_set_shared_projection_buffers`（`src/peft/tuners/frod/layer.py:122-133`）用 `object.__setattr__` 把三个 BufferDict 挂成普通引用绕过 nn.Module 注册，注释明言「按 module category 多组，对比 VeRA 的单一全局 projection dict」；冻结的 U 注册为非持久 buffer，理由是跟随 `model.to(device)` 一次到位、避免每步从 CPU 反复拷贝（`src/peft/tuners/frod/layer.py:116-118`）。基的构造在 `_init_frod_projections`（`src/peft/tuners/frod/model.py:107`）：按（层号, 类别）收集权重，三个 ModuleDict 惰性创建（`src/peft/tuners/frod/model.py:137-140`，注释解释 `BaseTuner.__init__` 先进 pre-injection 流程），CPU Generator 按 `projection_prng_key` 播种（`src/peft/tuners/frod/model.py:142`）后逐类别联合分解（`src/peft/tuners/frod/model.py:150-165`）；单类别投影 `_projection_from_weights`（`src/peft/tuners/frod/model.py:75-98`）行少于列走 full SVD，否则 QR 加逐片求逆取均值特征向量。

**PVeRA（五件，贝叶斯 VeRA）。** 每适配器一个独立 Generator（`src/peft/tuners/pvera/layer.py:40-43`，常驻 CPU 不随 `.to()` 移动）；可训练参数 `lambda_b = ones(out)` 与 `lambda_d = randn(2r)`（`src/peft/tuners/pvera/layer.py:107-108`）。共享投影 A 为 (2r, in)、B 为 (out, r)（`src/peft/tuners/pvera/model.py:115-117`），存 BufferDict 且 `persistent` 绑定 `save_projection`（`src/peft/tuners/pvera/model.py:111-112`）。训练态走 `_reparametrize` 的 mu+eps·std，非训练且未开 `sample_at_inference` 直接返回 mu（`src/peft/tuners/pvera/layer.py:159-170`）；非首个适配器过四道尺寸校验（`src/peft/tuners/pvera/layer.py:113-145`）。包内有 bnb.py。

**RandLoRA（五件，随机稀疏基）。** 核心 `UniqueBaseGrad`（`src/peft/tuners/randlora/layer.py:30-48`）：前向算 `lambda[:,:,None] * A * gamma`，反向只回传 lambda 与 gamma、对 A 返回 None——冻结基「不进梯度图」靠它落地，使用点 `UniqueBaseGrad.apply(...)`（`src/peft/tuners/randlora/layer.py:303`）。基数量 `ceil(min(in,out)/r)` 保满秩（`src/peft/tuners/randlora/layer.py:119-120`），每层训 `lambda = randn(r, num_bases)`（`src/peft/tuners/randlora/layer.py:121`）。稀疏初始化按 very_sparse／sparse／稠密三路分发（`src/peft/tuners/randlora/model.py:206-215`，实现在 `src/peft/tuners/randlora/model.py:138-177`），但注释自认概念验证「does take into consideration the sparsity」疑漏 not（`src/peft/tuners/randlora/model.py:162-163`）；`randlora_alpha` 默认偏大也被警告数值不稳（`src/peft/tuners/randlora/config.py:58-60`）。包入口是七包唯一的 bnb 惰性 `__getattr__`（`src/peft/tuners/randlora/__init__.py:29-40`）。

**TinyLora（四件，13 个参数）。** 冻结 SVD 因子 tinylora_A/B 加固定高斯投影 tinylora_P，低秩修正由唯一可训练向量 v 合成；层内注释写「A 对应 V、B 对应 U·diag(S)」与实现不符——实际 `sqrt(S)` 均摊两侧（`src/peft/tuners/tinylora/layer.py:226-227` 对照 `src/peft/tuners/tinylora/layer.py:66-67`）。`save_projection` 控制 tinylora_P 持久化在 `src/peft/tuners/tinylora/layer.py:157` 落实，但 Embedding 分支的 `update_layer`（`src/peft/tuners/tinylora/layer.py:448-489`）漏了这行——线性层存投影、嵌入层不存，恢复行为不一致。

**UniLoRA（四件，向量库下标）。** A/B 永不物化：`_get_lora_matrices` 按下标从共享 `theta_d` 库 gather 乘 scales（`src/peft/tuners/unilora/layer.py:204-219`）；下标与 scales 存 BufferDict，`persistent` 绑定 `save_indices`（`src/peft/tuners/unilora/layer.py:83-86`）。注入覆写成三段：先建 theta_d→`super().inject_adapter`→最后统一分配下标（`src/peft/tuners/unilora/model.py:59-76`），分配必须等全部层建好；下标生成用 `np.repeat` 铺底加无放回 `choice` 加 shuffle（`src/peft/tuners/unilora/model.py:129-151`），频次归一 `inv_sqrt_counts` 用 bincount 加 rsqrt（`src/peft/tuners/unilora/model.py:118-121`）。安全合并先检 theta_d 有限性（`src/peft/tuners/unilora/layer.py:178-189`），CPU 上 fp16/bf16 的 `get_delta_weight` 先升 fp32（`src/peft/tuners/unilora/layer.py:221-230`）；默认状态字典只导 theta_d 与可训练 bias（`src/peft/tuners/unilora/model.py:242-257`）。

**VBLoRA（四件，top-k 路由）。** 层侧三项参数：logits_A/B 加共享 vector_bank（`src/peft/tuners/vblora/layer.py:29-114`）；`_get_lora_matrices` 训练态先检测 logits 是否含 inf（`src/peft/tuners/vblora/layer.py:192-195`）——top-k softmax 掉出候选的分量是 -inf，不拦会把 NaN 写进续训。模型侧 `_init_vblora_vector_bank`（`src/peft/tuners/vblora/model.py:73-76`）无幂等守卫，却在 `_create_and_replace` 里每个目标层都调一次（`src/peft/tuners/vblora/model.py:98`）——bank 被 N 次重新随机初始化、末次赋值生效；紧邻注释直言量化未实现（`src/peft/tuners/vblora/model.py:99`）。`save_only_topk_weights` 只存前 k-1 个权重，恢复时 `1 - sum` 补第 k 个、取 log 再 scatter 回 -inf 底矩阵（`src/peft/tuners/vblora/model.py:257-265`）；下标 dtype 按 num_vectors 阈值选 uint8/int16/int32/int64（`src/peft/tuners/vblora/model.py:208-215`）。r/topk/整除校验在层侧 `update_layer` 而非 config（`src/peft/tuners/vblora/layer.py:80-90`）。

## 3. 外部连接

- **共享状态的框架级语义**：六包声明 `uses_shared_state: bool = True`（`src/peft/tuners/vera/model.py:108`、`src/peft/tuners/frod/model.py:102`、`src/peft/tuners/pvera/model.py:65`、`src/peft/tuners/tinylora/model.py:66`、`src/peft/tuners/unilora/model.py:34`、`src/peft/tuners/vblora/model.py:68`），基类默认 False（`src/peft/tuners/tuners_utils.py:301`）；消费方是 `inject_adapter_in_model`（`src/peft/mapping.py:92`）——共享态方法直接 ValueError。**RandLoRA 的 randlora_A/B 同为模型级共享，却未声明该标志**（`src/peft/tuners/randlora/model.py:97-99` 只有 prefix 与映射两行）。
- **BufferDict 依赖**：vera/frod/pvera/randlora 的 model 加 layer、tinylora 与 unilora 的 layer 共 10 文件导入 `BufferDict`（`src/peft/tuners/_buffer_dict.py` 的 BoTorch 移植件）；vblora 用 `nn.ParameterDict` 不走 BufferDict。
- 量化面：pvera 与 randlora 各带 bnb.py；vera 走 `QuantizationBackend`（`src/peft/tuners/vera/layer.py:266`）；vblora 明言未实现（`src/peft/tuners/vblora/model.py:99`）。
- 基座类型覆盖不一：unilora／vblora 只接 `nn.Linear` 与 `Conv1D`，其余类型 `raise TypeError`（`src/peft/tuners/unilora/model.py:228`、`src/peft/tuners/vblora/model.py:143`）；tinylora 另支持 `nn.Embedding`（`src/peft/tuners/tinylora/model.py:249`）；pvera／randlora 各带 bnb 8bit／4bit 类（`src/peft/tuners/pvera/model.py:211`、`src/peft/tuners/randlora/model.py:362`）；vera 经 `resolve_quantization_backend` 接量化线性层（`src/peft/tuners/vera/model.py:43`）。

## 4. 数据流

注入期（frod 为例）：`BaseTuner.__init__` 触发 pre-injection 流程 → `_init_frod_projections`（`src/peft/tuners/frod/model.py:107`）按类别收集权重、构造共享投影与稀疏索引 → 逐层建 Linear 时把三个 BufferDict 传入构造器，层内 `object.__setattr__` 持引用不重复注册。unilora 顺序相反：先建共享库再注入、下标分配压到最后（`src/peft/tuners/unilora/model.py:59-76`）。前向期都是「基座前向＋冻结基前向＋小参数缩放」三段，randlora 的冻结基经 `UniqueBaseGrad.apply` 切断梯度（`src/peft/tuners/randlora/layer.py:303`），vblora 每层对 logits 做 top-k 再从 bank 加权合成。保存期：`save_projection`／`save_indices`／`save_only_topk_weights` 分别控制投影、下标、topk 权重是否入盘——frod 两件套带一致性校验（`src/peft/tuners/frod/model.py:321-371`），vblora 恢复要重建完整 logits 矩阵（`src/peft/tuners/vblora/model.py:257-265`）。

## 5. 设计决策

- **「共享」的两种持法**：VeRA 单一全局 dict；FRoD 按模块类别分组、`object.__setattr__` 保证 FrodModel 是唯一注册者（`src/peft/tuners/frod/layer.py:128-133`）——分组让投影贴合目标形状，绕过注册避免每层重复入状态字典。
- **梯度切断下沉到 autograd**：RandLoRA 不靠 `requires_grad=False`，而是自定义 Function 反向显式返回 None（`src/peft/tuners/randlora/layer.py:30-48`）——省显存语义写进梯度流本身。
- **bias 三种写法**：frod pop 出 bias 传给构造器，但 Linear 签名没有该参数（`src/peft/tuners/frod/layer.py:161-170`），落进 `self.kwargs = kwargs`（`src/peft/tuners/frod/layer.py:63`，全文件唯一一处、无读取）——死代码；randlora 同样 pop 后传（`src/peft/tuners/randlora/model.py:353`），构造器的 `**kwargs` 直接吞掉；pvera 则 `_ = kwargs.pop("bias", False)`（`src/peft/tuners/pvera/model.py:202`）显式丢弃——三包三样，只有 pvera 一眼可读。
- **标志与事实不符**：RandLoRA 有共享基却没声明 `uses_shared_state`（消费链 `src/peft/mapping.py:92`）；VBLoRA 的 bank 初始化不幂等（`src/peft/tuners/vblora/model.py:73-76`）。
- **就地改写 config 的副作用风格**：unilora 同时写 kwargs 与 config 对象（`src/peft/tuners/unilora/model.py:219`、`src/peft/tuners/unilora/model.py:226`），tinylora 只改 config（`src/peft/tuners/tinylora/model.py:225`、`src/peft/tuners/tinylora/model.py:240`）——改写发生在共享配置对象上，靠每层重建 kwargs 自纠（重建点 `src/peft/tuners/unilora/model.py:182-186`）。
- **续训防护前置**：共享参数一处坏、全模型坏——vblora 用 isinf 拦 -inf 扩散（`src/peft/tuners/vblora/layer.py:192-195`），unilora 合并前先检库有限性。

## 6. 新人提示

选型速记：VeRA 原味（共享矩阵取最大维，宽窄层混布时浪费显存）；frod 基座感知（初始化期逐类别 SVD/QR 成本）；pvera 要不确定性估计（推理默认走 mu，`src/peft/tuners/pvera/layer.py:159-170`）；tinylora 极限省参数（注意嵌入层投影不入盘，`src/peft/tuners/tinylora/layer.py:448-489`）；unilora 与 vblora 都走「向量库＋下标」，前者静态下标、后者可微路由——vblora 续训报 RuntimeError 先想 isinf 防护（`src/peft/tuners/vblora/layer.py:192-195`）别急改代码。RandLoRA 数值不稳先降 `randlora_alpha`（`src/peft/tuners/randlora/config.py:58-60`）。排障顺序：先确认走 `get_peft_model`（共享态被 `src/peft/mapping.py:92` 拒收），再查三个 save 开关，最后看形状校验（pvera `src/peft/tuners/pvera/layer.py:113-145`、vblora `src/peft/tuners/vblora/layer.py:80-90`）。读这七包建议先 vera（最短原型）再 frod（共享组织最复杂），其余四包半天横扫——都在重复 vera 骨架，差异集中在「基怎么来」与「小参数长什么样」两个槽位。

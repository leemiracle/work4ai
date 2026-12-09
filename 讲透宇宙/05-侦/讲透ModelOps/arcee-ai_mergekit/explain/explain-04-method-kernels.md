# explain-04 · 方法内核全家福（图谱层「合并方法内核」）

覆盖文件：`mergekit/merge_methods/` 下 12 个内核 `linear.py`（38 行）、`slerp.py`（101 行）、`nuslerp.py`（89 行）、`multislerp.py`（108 行）、`karcher.py`（86 行）、`generalized_task_arithmetic.py`（172 行）、`sce.py`（76 行）、`model_stock.py`（65 行）、`nearswap.py`（32 行）、`arcee_fusion.py`（72 行）、`passthrough.py`（27 行）、`ram.py`（110 行），外加内核共同消费的 `mergekit/sparsify.py`（199 行）。

## 1 角色定位

这一层是 20 个注册方法值的实现本体：12 个文件里 11 个用 `@merge_method` 装饰函数、1 个是 `GeneralizedTaskArithmeticMerge` 数据类（在 registry.py:46-133 被实例化 8 次成 8 个方法）。README.md:344-358 的方法表列了 15 行 18 个方法值，**漏了 ram 与 ramplus_tl**——registry.py:19 明确导入了这两个函数，方法名见 ram.py:15（`ram`）与 ram.py:47（`ramplus_tl`）。

按数学族分组：**加权平均族**（linear、passthrough——算术空间的直接组合）；**球面族**（slerp、nuslerp、multislerp、karcher——把权重张量当单位球上的点做球面插值/均值）；**任务向量族**（GTA 8 实例＋sce——「减基座得 delta、组 delta、加回基座」范式，差异全在 delta 的稀疏化与符号共识策略，sparsify.py 是共享后端）；**独立族**（model_stock 用 delta 间余弦闭式算插值系数；nearswap 按 |a-b| 距离逐元素定权；arcee_fusion 用 KL 散度×差的动态阈值掩码；ram/ramplus_tl 按 epsilon 非零计数区分独占/重叠贡献）。

## 2 内部结构

**加权平均族**。`linear.py` 是最短路径范本：`@merge_method(name="linear", reference_url=..2203.05482) :15-19`（引 Task Arithmetic 论文）→ `linear_merge(batch, weight: BatchParameter(float, INPUT), normalize=True) :20-38`。内核逻辑 `:25-38`：dtype 提升到 float64 仅当输入是 float64（`:28`）、系数 reshape 成广播形 `:30`、`addcmul_` 逐输入累加 `:34-35`、normalize 时除以系数和 `:31-32,36-37`。`passthrough.py:16-27`：`uses_accelerator=False :19`（不占 GPU）、`max_inputs=1 :20`、`scale: PerInput[Optional[float]] :23`——内核就两行 `:25-27`，scale 缺省时原样返回张量，给了就乘。

**球面族**。`slerp.py` 的自由函数 `slerp(t, v0, v1, dot_threshold=0.9995) :20-78` 是分块流式实现：`_CHUNK_ELEMENTS = 1024*1024 :17` 限中间内存；先分块算范数再「范数的范数」聚合（`:41-53`，注释 `:50-51` 解释 sqrt-of-sum 会丢零向量导数）；dot 在归一化后计算防溢出 `:56-63`；`dot.abs() > dot_threshold` 判共线走线性分支 `:64`；`acos(torch.where(linear, 0, dot)) :67` 保证未选中分支也有限（梯度安全）；系数 `:69-70`、分块写结果 `:72-77`。方法包装 `:81-101`：`t: BatchParameter(float) :94`、`base_index` 必须存在且恰两输入 `:98-100`、`PASSTHROUGH_SINGLETON :85`。`nuslerp.py` 是「base 可选的双输入 slerp」：自由函数 `:16-50` 用 `torch.where(colinear, ...)` 双分支防 NaN `:42-46`（注释 `:40-41`）；方法 `:53-89` 契约 `OPTIONAL base + min/max_non_base=2 :57-61`，`t = weights[1]/total`（total≈0 时 0.5）`:73`，有基座时在「减基座」空间做 slerp 再加回 `:75-82`。`multislerp.py:15-108` 是 N 输入重球面重心插值：docstring 三步法 `:27-45`（投影到加权欧氏均值的切空间→切空间插值→指数映射回球）；单输入早退 `:49-51`；单位化 `:66-67`、加权均值 `:69`；均值范数≈0 时双输入退化为线性 `:71-79`、多输入抛 ValueError（反极向量平衡）`:80-85`；切空间投影 `:89-90`、指数映射 `:96-99`、按加权平均范数恢复尺度 `:101-102`。`karcher.py` 是球面 Kärcher 均值的迭代实现：`karcher_merge_tensors :10-69` 逐张量单位化（零向量单独处理 `:23-26`）、全零分支返回 `sum(tensor*0) :28-31`（保导数结构）、初始均值 `:38-46`、迭代 `:48-66` 累加切向量 `alpha*(theta/sin theta)*(unit-dot*mean) :55`、指数映射步进 `:60-63`、末尾按 `sum(alpha*norm) :68-69` 恢复尺度；方法包装 `:72-86` 权重固定均匀 `1/n :85`，`max_iter=10, tol=1e-5` 可调。

**任务向量族**。`generalized_task_arithmetic.py:29-37` 的 frozen dataclass 持五个配置字段；`cached_property spec :39-89` 动态生成参数表——基础六参数（int8_mask/normalize/rescale/lambda 均为 SHARED，weight/density 为 NON_BASE）`:41-64`，`magnitude_outliers` 追加 gamma `:65-73`、`della_magprune` 追加 epsilon `:74-82`。`merge_group :91-145` 主流程：预分配 deltas `:99`（注释 `:97-98`：稀疏化逐张量独立做，避免改写早前行破坏 backward 保存的张量）；逐 entry 减基座＋`sparsify() :102-113`（rescale 时用 l1 范数 `:107`）；权重张量广播乘 `:117-124`；有共识方法时 `get_mask` 生成符号掩码、`divisor==0` 置 1 `:126-135`，无共识直接求和 `:136-139`；normalize 除 `:141-142`、lambda 缩放 `:143-144`、加回基座 `:145`。`get_mask :148-172` 是 TIES 的符号共识：`sum` 法按 delta 加权和的符号取多数 `:163-166`（docstring `:153-157` 点明 TIES 用 sum），`count` 法按符号计数 `:167-168`。`sce.py:15-47` 是 SCE 论文（arXiv:2408.07990）实现：直接复用 GTA 的 get_mask 做「符号擦除共识」（`from ...generalized_task_arithmetic import get_mask as sign_consensus_mask :10-12`）；`sce_weight :50-55` 给每个 task vector 按 MSE 排权重（和≈0 时退均匀 `:53-54`）；`select_topk<1` 时按方差 top-k 选元素 `sce_mask :58-76`（注释 `:61` 强调掩码覆盖权重元素不覆盖输入轴）；合并 `:43-47`。**sparsify.py 是 GTA 的稀疏化后端**：`SparsificationMethod :10-14` 四值（magnitude/random/magnitude_outliers/della_magprune）；`rescaled_masked_tensor :23-53` 掩码后按 l1/l2/linf 恢复范数；`magnitude :56-78` 取 |tensor| top-k（cpu 上转 float32 排序 `:72-73`）；`magnitude_outliers :81-115` 先裁最大 gamma 比例再裁最小到目标密度 `:100-112`；`bernoulli :118-134` 随机掩码（fp16 CPU 上转 float32，`torch.bernoulli` 不支持 `:124-128`）；`della_magprune :137-174` 按行秩归一化生成 [density-epsilon, density+epsilon] 的伯努利概率 `:164-171`；`sparsify() :177-198` 按枚举分发。

**独立族**。`model_stock.py:15-65`：`BASE_OR_SKIP :18`＋`min_inputs=3 :22`；把非基座权重展平（`filter_wise=True :32-35` 时按卷积核分组，1 维权重 unsqueeze）；算所有 delta 对的两两余弦 `:41-49` 取均值 `:51`；闭式 `t = n*cos/(1+(n-1)*cos) :53-63`，分母奇异处保基座（注释 `:54-56` 说明 where 之外还要掩分母防 backward NaN）；输出 `t*average+(1-t)*w_0 :65`。`nearswap.py:15-32`：内核就两行 `:30-32`——`weight = (t/|a-b|).clamp(0,1)`，元素级「离基座远的多用 b」；reference_url 指向 HF 模型卡而非论文 `:18`。`arcee_fusion.py`：`DynamicThresholdFusion :18-44` 用分位数近似（超过 1M 元素采样 `:21-29`）算 `median+1.5*IQR :36-40` 动态阈值；`_compute_importance :47-54` = `|params-base| × KL(softmax(params)||softmax(base))`；方法 `:57-72` 契约 REQUIRED base＋恰两输入，输出 `base+(b-a)*mask :72`。`ram.py`：`ram :14-43`（arXiv:2601.13572）——`_prepare_ram_vectors :85-110` 算展平 task vectors、`|tv|>epsilon` 非零掩码 `:101`、每参数贡献计数 `:105`、overlap（>1）/unique（==1）`：107-108`；ram 内核 = unique 贡献全收＋overlap 贡献按计数均摊 `:37-41`。`ramplus_tl_merge :46-82` 加张量局部增强：`rho = shared/unique 计数比 :71-73`、`lambda_ = 1+r*clamp(rho,0,alpha) :74`（默认 r=0.1、alpha=0.2 `:54-55`），独占贡献按 lambda_ 放大 `:76-80`。

## 3 外部连接

- **注册面**：全部内核经 registry.py:6-22 导入（ram 的两个方法在 `:19`），`:46-133` 循环注册成 20 个方法值；GTA 以 8 组四元组（consensus/sparsification/normalize/rescale）实例化（`:65-128`）。
- **上游框架**：所有 `@merge_method` 依赖 easy_define.merge_method（easy_define.py:139-153）；批内核（linear/slerp）的 TensorBatch 打包由 batching.py:56-94 的 `pack` 完成；组内核（其余）由 base.py:621-655 的 `GroupMergeMethod._execute` 逐组调 `merge_group`。
- **sparsify 消费方**：只有 GTA `:102-113` 调 sparsify()；`SparsificationMethod` 枚举被 registry.py:22 导入用于构造 8 实例的 sparsification 字段。
- **get_mask 复用**：sce.py:10-12 从 GTA 导入——符号共识逻辑不复制。
- **OptionalTensorPolicy 用户**：slerp/nuslerp/arcee_fusion 用 PASSTHROUGH_SINGLETON、nearswap 用 PASSTHROUGH_BASE_SINGLETON、model_stock 用 BASE_OR_SKIP（task_adapter.py:104-124 消费这些策略）。
- **README.md:344-358** 是用户侧入口（每方法一行：说明＋关键参数＋文献链接），但该表漏 ram/ramplus_tl——README 维护滞后于 registry 是本仓文档债。
- **测试面**：merge_methods 内核的数值回归在 tests/（未入图）；karcher 的 reference_url（arXiv:2603.04972）与 ram 的（arXiv:2601.13572）是 2026 年新文献。

## 4 数据流

单内核调用（TaskGroup 进、张量出）没有文件 IO——数据流是**张量变换管线**：

**批内核路径**（linear/slerp）：`prepare_batches`（batching.py:97-193）分桶切块 → `pack`（batching.py:56-94）成 `[output, *shape]` 批张量＋系数张量 → 内核在 float32/64 scratch 上计算（linear.py:28、slerp.py:34 的 dtype 门）→ `unbind(0)` 回填。linear 的系数是 `BatchParameter(float, INPUT)`（per-model 权重），slerp 的 `t` 是 `BatchParameter(float)`（共享标量）——batching.py:80-93 会把它们聚成张量。

**组内核路径**（其余 10 个）：`GroupMergeMethod._execute`（base.py:621-655）→ `align_dtype` → `merge_group(group, **parameters)`。parameters 的形态由 ParameterScope 决定：GTA 的 weight/density 是 NON_BASE（per-model dict，`parameters["weight"][entry.id]` 取值，GTA:105/118）；ram 的 r/alpha 是 SHARED 标量。

**任务向量族的共享骨架**（GTA:99-145 与 sce.py:31-47 与 ram.py:97-110 同构）：`delta_i = t_i - base` → 各自的掩码/稀疏化/加权 → 聚合（sum/共识/均摊）→ `base + merged_delta`。差异全在中间步：GTA 走 sparsify＋符号共识；SCE 走符号擦除＋MSE 权重；RAM 走非零计数二分。**球面族则先脱离原点**：nuslerp/multislerp 显式减 base（nuslerp.py:75-82、multislerp.py:54-55），karcher 单位化后加权、末尾乘回加权范数（karcher.py:68-69）——「方向用球面数学、幅度用算术恢复」。

数值护栏流：共线/反极退化（slerp.py:64、nuslerp.py:39、multislerp.py:71-85、model_stock.py:57-63）全部走「显式 where 掩护＋退化到线性/保基座」，且注释多处强调这是为 backward() 不产生 NaN（slerp.py:65-67、nuslerp.py:40-41、model_stock.py:54-56）。

## 5 设计决策

- **一个 dataclass 生成 8 个方法**（GTA:29-37＋registry:46-133）：task-arithmetic 系八篇论文的差异恰好是「共识方法×稀疏方法×默认归一化×默认重标度」四元组——把差异编码为构造参数而非八份代码，`cached_property spec`（GTA:39-89）再按稀疏方法动态加 gamma/epsilon 参数。新增一个变体＝registry 加一行。
- **稀疏化独立成 sparsify.py**：掩码生成（top-k/outlier/伯努利/行秩概率）与「范数恢复」（rescaled_masked_tensor:23-53）正交，任何方法都能组合——虽然当前只有 GTA 消费，sce 的 topk（sce.py:58-76）就自写了方差版而没有塞进 sparsify（元素方差选择是 SCE 论文特有语义，不是通用稀疏化）。
- **批内核与组内核的分界**：linear/slerp 接 TensorBatch（可多组同构输入打包、`[output, *shape]` 广播一步算），其余接 TensorGroup（逐组调、形状语义复杂或迭代算法）。slerp 虽是双输入却选批形态——因为它对「多个同形张量对」可完全向量化（slerp.py:35-36 的 reshape 保留首轴）。
- **float64 scratch 策略统一**：linear.py:28、slerp.py:34、karcher.py:15 三处同一句式「float64 仅当输入 float64 否则 float32」——与 batching.py:23-32 的系数 dtype 规则呼应：不强制升级，但保住已有精度。
- **分块不是为 IO 是为 scratch**：slerp.py:16-17 注释明说 `_CHUNK_ELEMENTS` 限「全精度中间量」而非源/输出存储——out-of-core 流水线里源张量本来就在内存之外，内核只需管自己的临时峰值。
- **梯度安全的三处同款注释**：slerp.py:65-67、nuslerp.py:40-41、model_stock.py:54-56——`torch.where` 的两个分支都会算，奇异分支必须在**计算前**就用 where 替换成安全值（事后覆写救不了 backward）。api.py 的内存通道保 autograd 连接（explain-03 §2），这些护栏是它成立的前提。
- **passthrough 存在的意义**：`--pya` 之外最常用的「基座直通层」（嵌入层/归一化层常配 passthrough），`uses_accelerator=False :19` 让它留在 CPU 线程池不抢 GPU；`scale :23` 顺手提供了「乘常数」能力（缩放嵌入是常见微调动作）。
- **nearswap 的 reference_url 是 HF 模型卡**（nearswap.py:18）：方法出自社区实践而非同行评审论文——registry 不区分文献等级，spec.reference_url 只是记录。

## 6 新人提示

1. **选型速查**：两模型 merge→linear/slerp（权重空间 vs 球面）；多模型同源微调→task-arithmetic 系（要抗冲突选 ties/dare_ties，要保幅度选 linear 系变体）；基座＋多专家→sce/model_stock/ram（各有偏重：SCE 符号擦除、Model Stock 闭式余弦、RAM 独占贡献放大）；嵌入层→passthrough 或 nearswap。
2. **YAML 参数按 scope 写**：GTA 的 weight/density 是 NON_BASE——per-model 写（列表按模型序、映射按模型名）；lambda/normalize 是 SHARED——单值。参数表是动态的：breadcrumbs 系没有 gamma，della 系才有 epsilon（GTA:65-82）。
3. **调 slerp/nuslerp 的阈值**：dot_threshold（slerp.py:24）默认 0.9995，输入张量高度共线时提前走线性分支；multislerp 的 antipodal ValueError（multislerp.py:80-85）报错文案自己给了出路（换权重）。
4. **int8_mask 省内存**：GTA/sce 的 `int8_mask: true` 让符号掩码用 int8 而非浮点 dtype（GTA:127、sce.py:30）——大模型多路 merge 时掩码本身能占数 GB。
5. **RAM 是 2026 年新方法**（arXiv:2601.13572，ram.py:17）：README 方法表没收录它；想试要在 YAML 里直接写 `merge_method: ram` 或 `ramplus_tl`，参数 r=0.1/alpha=0.2（ramplus_tl:54-55）控制独占贡献的放大强度。
6. **读内核先读契约**：每个 `@merge_method` 的 contract/policy 两行决定它在图里的行为（缺输入怎么办、几进几出）；内核数学只是后一半。契约词汇表在 explain-03 §2。
7. **别在内核里分配大 scratch**：karcher 的迭代 `:48-66` 每轮只建 `torch.zeros_like(mean)` 一个全尺寸临时——如果未来写新组内核，参照 GTA:97-98 的注释：预分配共享 buffer 时注意别覆写 backward 还需要的行。
8. **图谱对应**：本篇＝图谱层「合并方法内核」（12 文件）＋ sparsify.py（共享基础工具层，explain-01 已覆盖其文件定位，本篇补齐数值细节）；方法框架与契约在 explain-03。

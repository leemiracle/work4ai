# explain-09 · 通用解释器 C++ 工具层 `_cutils`（图谱层 10，9 文件）

## 1. 角色定位

这 9 个文件（1248 行）是**所有非树解释器**的下沉计算层：`shap/cutils/cutils.cpp` 用 nanobind 注册 `_cutils` 模块共 30 个重载绑定（11 个 Python 函数名）（`shap/cutils/cutils.cpp:13-47`），其余 7 个头文件各服务一个算法家族——灰码枚举（Exact）、批输出平均（MaskedModel）、掩码矩阵生成（make_masks）、增量掩码（Tabular）、信用下沉（Partition）、洗牌与排序（clustering）、期望值累计（Kernel）。整个目录是一次 **numba→原生 C++ 迁移**的产物，几乎每个头都留着 "the numba implementation this replaced" 的对齐注释。与层 9 的 `_cext` 是**两个独立扩展模块**：树路径走 `_cext`，通用掩码路径走 `_cutils`，构建互不相干（`CMakeLists.txt:40-47`）。`shap/cutils/__init__.py` 为空——它不是 Python 包，只是 C++ 源的宿主目录。

## 2. 内部结构

**绑定表（`shap/cutils/cutils.cpp:15-47`）**。按族重载：`lower_credit` 1d/2d（`shap/cutils/cutils.cpp:15-16`）、灰码双函数×1d/2d×普通/Shapley-Taylor 共 4 个（`shap/cutils/cutils.cpp:17-20`）、`compute_exp_val`（`shap/cutils/cutils.cpp:21`）、`_build_fixed_single/multi_output` 各 4 重载（2 dtype×加权与否，`shap/cutils/cutils.cpp:22-29`）、`_init_masks`/`_rec_fill_masks`（`shap/cutils/cutils.cpp:30-31`）、`_delta_masking` 11 个 dtype 重载（double 到 bool 全谱，`shap/cutils/cutils.cpp:32-42`）、`_pt_shuffle_rec`（`shap/cutils/cutils.cpp:46`）、`delta_minimization_order` 带默认参 max_swap_size=100、num_passes=2（`shap/cutils/cutils.cpp:47`）。凡被 C++ 写入的缓冲都 `.noconvert()`——`shap/cutils/cutils.cpp:43-45` 注释解释原因：不加时 int32/uint64/float64 数组会被收进临时 cast 副本、写完即静默丢弃。

**灰码族（270 行，Exact 专用）**。`gc_require` 是真检查的替代品——原 assert 在 NDEBUG release 构建是 no-op，声称的边界全没生效（`shap/cutils/grey_code_utils.h:14-22`）；共享校验 `gc_validate_stream`（`shap/cutils/grey_code_utils.h:28-46`）：M<63 防 2^M 溢出（`shap/cutils/grey_code_utils.h:31`）、流长≥2^M、**mask 入口必须全 false**——set_size 从 0 起跟踪置位数，预置位会让 set_size-1/set_size-2 变负（`shap/cutils/grey_code_utils.h:25-27`）。普通版主循环（1d 在 `shap/cutils/grey_code_utils.h:112-169`，2d 是其逐列推广 `shap/cutils/grey_code_utils.h:49-110`）：按翻转流 toggle 掩码位（`shap/cutils/grey_code_utils.h:139-148`）、按 set_size 选 Shapley 系数（set_size==0 取表尾，`shap/cutils/grey_code_utils.h:149-154`）、逐特征累加 `rv(inds(ii)) += ±coeff*outputs(i)`（`shap/cutils/grey_code_utils.h:159-167`）。Shapley-Taylor 版（`shap/cutils/grey_code_utils.h:171-217`、三维版 `shap/cutils/grey_code_utils.h:219-268`）算交互对：三态系数——双 off 取 `coeff(set_size)`、混合取 `-coeff(set_size-1)`、双 on 取 `coeff(set_size-2)`（`shap/cutils/grey_code_utils.h:205-211`），对称双填 `rv(j,k)` 与 `rv(k,j)`（`shap/cutils/grey_code_utils.h:212-213`）；其 set_size 特意用 int64 有符号，失同步时落负索引能被查到而不是回绕到 1.8e19 读野内存（`shap/cutils/grey_code_utils.h:180-182`）。

**批平均族（230 行，MaskedModel 专用）**。`update_single_output` 把模型输出散射回 last_outs：全变行走快路径直接顺序拷（`shap/cutils/masked_model_utils.h:32-36`），否则沿 varying_rows 跳过不变行（`shap/cutils/masked_model_utils.h:38-47`）。`build_fixed_single_output` 逐输出批平均（`shap/cutils/masked_model_utils.h:50-78`）：空批沿用前值——**numba 基线的 `averaged_outs[i-1]` 在 i==0 负索引回绕取末元素，原生移植逐字复刻了这一行为**（`shap/cutils/masked_model_utils.h:73-75`）。加权变体把 linearize_link 的重权乘进平均（`shap/cutils/masked_model_utils.h:80-110`）；多输出三胞胎同构，列循环外套同一回绕语义（`shap/cutils/masked_model_utils.h:154-188`、加权版 `shap/cutils/masked_model_utils.h:190-226`）。

**掩码矩阵与聚类族**。`init_masks` 对 2M-1 个节点做前缀和：叶 pos++、簇加自身 group_size（`shap/cutils/make_masks_utils.h:21-29`）；`rec_fill_masks` 递归把每节点所属特征集拷进 CSR 的 indices——左块从 lpos 拷回、右块接在 pos+lind_size 后（`shap/cutils/make_masks_utils.h:62-70`），注释明言这是 numba 版的"literal mapping"且**不做检查，校验责任在调用方 make_masks**（`shap/cutils/make_masks_utils.h:32-33`）。`pt_shuffle_rec` 分双层：detail 版裸递归（叶 i<0 映射 feature_index=i+num_features，`shap/cutils/clustering_utils.h:44-56`；pos 只在唯一写点查界 `shap/cutils/clustering_utils.h:47-51`），公共版先全量验树（`shap/cutils/clustering_utils.h:81-97`；空树 i==-1 合法——单特征情形根即唯一叶，`shap/cutils/clustering_utils.h:92-94`）再扫全部子 id：**"id < num_features + r" 这一个界同时保证索引在界内、排除环、递归深度≤n_internal**（`shap/cutils/clustering_utils.h:99-115`）。`delta_minimization_order` 是纯 C++ 的窗口反序贪心：num_passes×窗口长×起点三重循环，gain>0 就 reverse_window（`shap/cutils/clustering_utils.h:184-192`），返回数组用 `new int64_t[]`+nb::capsule 托管生命周期（`shap/cutils/clustering_utils.h:172-182`）；**三个辅助函数故意不绑定**——reverse_window_score_gain 会读 `order[start-1]`，暴露给 Python 等于发放未检查越界访问（`shap/cutils/clustering_utils.h:120-124`）。

**增量掩码族（230 行，Tabular 专用）**。`validate_delta_masking` 在写任何东西之前预走一遍掩码流：形状对齐 data（`shap/cutils/tabular_utils.h:61-78`）、按主循环同款解码规则（负值=-v-1 继续、非负终止，`shap/cutils/tabular_utils.h:80-106`）证明每个将读的索引在界内。docstring 给出动机：**原 numpy 实现靠 fancy indexing 的 IndexError 与切片赋值的 ValueError 免费获得这些检查，手写标量循环把它们丢了**；校验 O(len(masks)) 对主循环 O(len×rows×features) 实际免费，且放 C++ 还能覆盖直连 `_cutils` 的调用方（`shap/cutils/tabular_utils.h:33-47`）。`single_delta_mask` 按位翻转：last_mask 为真写回背景列、为假写 x 列（`shap/cutils/tabular_utils.h:140-150`），dind 不再查界——validate 已证明（`shap/cutils/tabular_utils.h:118-121`）。主循环 `delta_masking` 解码 delta run 后整块拷贝 tmp→out（`shap/cutils/tabular_utils.h:197-202`），varying 行三分支：首掩码全真、单 delta 取 variants 列、多 delta 取 OR（`shap/cutils/tabular_utils.h:205-221`）。

**其余两族**。`lower_credit` 把 Partition 的 Owen 交互项按子树尺寸比例下沉到叶：递归体在父节点先乘后除 `v(i)*lsize/group_size`——注释强调**重结合会变舍入、破坏与既有 SHAP 值的位级一致**（`shap/cutils/partition_explainer_utils.h:13-16`，递归在 `shap/cutils/partition_explainer_utils.h:73-74`）；每步 `check_node` 防非树聚类（depth_left 耗尽即 "not a tree"，`shap/cutils/partition_explainer_utils.h:28-31`），子树尺寸和必须等于父 group_size（`shap/cutils/partition_explainer_utils.h:52-55`）。`compute_exp_val` 是 Kernel 的小状态机：跳过已跑样本、对新增样本按背景权加权求和写 ey 行、返回递增的计数（`shap/cutils/kernel_explainer_utils.h:25-41`）。

## 3. 外部连接

- **七个生产消费模块**：`shap/utils/_masked_model.py:8-13`（四符号，分派封装在 `shap/utils/_masked_model.py:377-392`，调用点 `shap/utils/_masked_model.py:161` 与 `shap/utils/_masked_model.py:224`）；`shap/maskers/_tabular.py:10`（调用 `shap/maskers/_tabular.py:130-141`）；`shap/explainers/_exact.py:10`（值版 `shap/explainers/_exact.py:183-185`、ST 版 `shap/explainers/_exact.py:193-195`）；`shap/explainers/_kernel.py:21`（调用 `shap/explainers/_kernel.py:709-711`）；`shap/explainers/_partition.py:11`（调用 `shap/explainers/_partition.py:267`）；`shap/utils/_clustering.py:16`（调用 `shap/utils/_clustering.py:48-49`）；`shap/utils/__init__.py:1` 再导出 `delta_minimization_order`。
- **tests（未入图）**：`tests/utils/test_masked_model.py:3` 直 import `_init_masks`（int32 拒绝测试）、`tests/utils/test_masked_model.py:52` 专测 numba 回绕复刻；`tests/explainers/test_exact.py:7` 直 import ST 版。benchmark/ 零引用（grep 现查）。
- **构建与 stub**：`CMakeLists.txt:57` 单源编译；nanobind stub 生成器把 `_cutils.pyi` 拷回源码树（`CMakeLists.txt:63-78`），但**它跳过下划线前缀的函数名**——`_pt_shuffle_rec` 等在 pyi 里没有声明，Python 侧只好 `type: ignore[attr-defined]`（`shap/utils/_clustering.py:14-16`）；pyi 本身被 `.gitignore:51` 排除入库。
- **上游数学**：Shapley 系数表来自 `shap/utils/_general.py:38-42`（1/(n·C(n-1,i))）；灰码翻转流由 `shap/explainers/_exact.py:363-381` 生成，noop 用 `MaskedModel.delta_mask_noop_value=2147483647` 编码。

## 4. 数据流

Exact 解释器一路：`gray_code_indexes` 产出"每步翻转哪个下标"的流（首项即 noop），`shap/explainers/_exact.py:167-171` 把局部下标映射回全特征下标得 extended_delta_indexes；MaskedModel 按流调 Tabular 增量掩码——`_delta_masking` 只翻转变化的列、`varying_rows` 标出哪些背景行真的变了，模型只对这些行求值；输出流进 `compute_grey_code_row_values`，C++ 侧同步维护同一个 mask 状态，把每步模型输出按当前 set_size 对应的 Shapley 系数摊到各特征的 row_values 上。Partition 一路：Owen 循环先在聚类树内部节点上累计 dvalues，`lower_credit` 最后从根递归下沉，叶上落的就是主效应。MaskedModel 普通路径：模型输出按 batch_positions 切批，`_build_fixed_output` 对每批在**变行子集**上更新 last_outs 再平均——跳过不变行就是增量掩码省模型调用的兑现处。

## 5. 设计决策

- **位级复刻优先于"修好"**：numba 的负索引回绕、先乘后除的舍入顺序都被逐字保留（见第 2 节两处注释）——迁移的验收标准是老结果可复现，不是代码更漂亮；回绕行为还有专门回归测试把关。
- **校验跟着实现走**：numpy/numba 免费拿到的边界检查，换成标量循环后必须显式重建（tabular 头的 validate docstring 有完整论证）；且**预走一遍证明在界内**优于在每个热点写点重复检查（灰码头与聚类头的同类预走同思路）。
- **危险的不绑**：内部辅助函数若语义依赖调用方保证（读 order[start-1]），宁可不暴露；unchecked 递归的校验放在 Python 包装层 `_validate_clustering`（`shap/utils/_masked_model.py:406-421`，深度上限 30000 按退化链探测 `shap/utils/_masked_model.py:400-402`）。
- **CPU-only tag 不是装饰**：不加 `nb::device::cpu` 时 CUDA tensor 会被接受、设备指针被 host 解引用（`shap/cutils/clustering_utils.h:12-16`、`shap/cutils/tabular_utils.h:15-19`）——numba 原实现是 host-only，所以要求 CPU 内存零损失。
- **`.noconvert()` 的教训写进绑定注释**：被写缓冲若允许隐式转换，写入落在临时副本上无声丢失。

## 6. 新人提示

- **`shap/cutils/kernel_explainer_utils.h:35` 还有一条裸 assert**：`assert(ey.shape(1) <= D)` 在 release 构建是 no-op——grey_code 头里同类问题已用 gc_require 修掉（`shap/cutils/grey_code_utils.h:14-17`），这里没修；ey 列数超 D 时会静默截断写入。
- **灰码入口 mask 必须全 false**：预置位的 mask 会让 set_size 与真实置位数失同步，set_size-1/set_size-2 变负——ST 版靠有符号索引能抛错，普通版直接未定义。
- **M<63 是硬上限**：Exact 特征数≥63 时 2^M 溢出被拒，错误消息带实际 M 值。
- **空批首项的 averaged_outs[0] 是"回绕来的"**：取的是末元素——这是复刻 numba 的历史行为，不是随机垃圾但也不是有意义的结果；非恒等 link 下有一个有意分歧（其回归测试的 docstring 记录了这一点）。
- **stub 文件是生成物且不完整**：`shap/_cutils.pyi` 构建时才出现、git 不收，且缺全部下划线前缀函数（`shap/utils/_clustering.py:14-15`）——查签名要看 `shap/cutils/cutils.cpp` 的 m.def，别信 IDE 补全。
- **delta 掩码流的自编码约定**：负值编码"后面还有 delta"（真值=-v-1），非负值终止一个 run，最后一个条目必须非负（`shap/cutils/tabular_utils.h:89-99`）；noop 用 2147483647（int32 最大值）而非 -1，因为 -1 已被 run 编码占用（`shap/utils/_masked_model.py:25`、`shap/explainers/_exact.py:369`）。
- **聚类深度超 30000 会被 Python 层拒绝**（`shap/utils/_masked_model.py:401-402`）——`_rec_fill_masks` 的原生递归会栈溢出，这是预检而非崩溃后兜底。

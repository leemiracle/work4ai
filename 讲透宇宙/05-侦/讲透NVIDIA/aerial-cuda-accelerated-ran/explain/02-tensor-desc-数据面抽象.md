# tensor_desc：cuPHY 全库统一数据载体

## 一、角色定位

5G 物理层的数据形态极其多样：IQ 样本（复数）、信道估计矩阵、LLR 软比特、码块比特流、FP8 权重……cuPHY 没有为每种数据发明一套 bespoke 缓冲，而是统一在 `tensor_desc.hpp`（1282 行）的「描述符 + 布局 + 类型萃取」三层抽象上。它扮演的角色等于 cuDNN 的 tensor descriptor 在 DL 栈中的角色——kernel 只认 layout 与 elemType，不关心业务语义。上一篇（见 01）提到 C API 用 `cuphyTensorPrm_t {desc, pAddr}` 二元组传数据，本篇拆开这个 desc：从公共 C 句柄到 GPU kernel 内联索引计算的完整链路。

## 二、内部结构

抽象分三层。**最底层是布局**：`tensor_layout_N<TRank>`（tensor_desc.hpp:375-379）持有 `vec<int,TRank> dimensions` 与 `strides` 两个成员，索引公式写在注释里——`offset(n) = sum n(i)*s(i)`（tensor_desc.hpp:369），`offset()` 实现为 `#pragma unroll` 的点积（tensor_desc.hpp:404-418）。变秩版本 `tensor_layout_any` 公有继承 `tensor_layout_N<CUPHY_DIM_MAX>`（tensor_desc.hpp:469），用 rank_ 记有效维数，未用维度填 1/stride 填 0（tensor_desc.hpp:484-504）——这样任意秩张量都能安全地当 5 维用。第三种特化 `tensor_layout_contiguous_N` 约束首维 stride=1（tensor_desc.hpp:545-549），服务「只接受连续布局」的快速 kernel。**中间层是类型**：21 个 `cuphyDataType_t` 值经 `data_type_traits` 模板映射到宿主/设备双端 C++ 类型（CUPHY_C_32F→cuComplex，tensor_desc.hpp:166；FP8 E4M3/E5M2 也已纳入，tensor_desc.hpp:169-170），反向映射 `type_to_cuphy_type`（tensor_desc.hpp:177-199）+ 复数/标量互转 traits（tensor_desc.hpp:205-230）构成完整的编译期类型代数。**顶层是 `tensor_desc` 类**：公有继承空基类 `cuphyTensorDescriptor`（tensor_desc.hpp:42-43 定义空 struct，tensor_desc.hpp:1071 派生）——与 context 完全同款的不透明句柄手法。构造时 type_=CUPHY_VOID 即无效态（tensor_desc.hpp:1074-1076），必须 `set(type, numDim, dim, strides)` 成功才可用（tensor_desc.hpp:1080-1083）。

## 三、外部连接

向上，C API 面在 `cuphySetTensorDescriptor`（cuphy_common.cpp:229）落进 `tensor_desc::set`；消费族直接以函数名暴露：`cuphyFillTensor`（cuphy.h:5297 声明，cuphy.cpp:2110 实现）、`cuphyTileTensor`（cuphy.cpp:2127）、elementwise/reduction/convert 系列（tensor_elementwise.cu / tensor_reduction.cu / convert_tensor.cu）。向下，kernel 侧的统一入口是 `tensor_ref<TType, NDim, TIsConst, TLayout>`（tensor_desc.hpp:846）——裸指针 + 布局的轻量值对象，`operator()(idx)` 直接寻址（tensor_desc.hpp:874-877）；`tensor_desc::get_ref_rank/get_ref` 在类型与秩匹配时返回 optional 的 tensor_ref，否则 nullopt（tensor_desc.hpp:1089-1102、1140-1146），把「运行期类型检查」压成一次分支。横向依赖只有 `cuphy_internal.h`（tensor_desc.hpp:30 include）里的 `CUDA_BOTH_INLINE` 与 `vec`（tensor_desc.hpp:296——std::array 的 host/device 双端版，operator== 用 device_equal 循环实现，tensor_desc.hpp:32-38）。

## 四、数据流

以 fill 为例走一遍。用户 `cuphySetTensorDescriptor(desc, CUPHY_R_16F, 3, dim, str, flags)`：flags 三态——DEFAULT（有 strides 用之否则 TIGHT）/TIGHT（紧密打包）/COALESCE（首维对齐合并访存，cuphy.h:1119-1123）；TIGHT 时把 nullptr 传给内层（cuphy_common.cpp:248）。`set()` 先跑 `tensor_layout_any::validate`（tensor_desc.cpp:164）：维数 ∈ (0,5]、dim≥1、strides 不得重叠（排序后查 stride[i] ≥ stride[i-1]*dim[i-1]，tensor_desc.cpp:193-198，注释直接引 cuDNN 文档）。**子字节类型（CUPHY_BIT）有专门规约**：stride[0] 必须=1，且 stride[1] 对齐 32 位存储字（tensor_desc.cpp:204-216）；用户没给 strides 时 set() 代为构造——首维向上取整到整字（tensor_desc.cpp:237-254）。随后 size_bytes_ 算出缓存（tensor_desc.cpp:257）。运行时 `cuphyFillTensor` 校验后 `static_cast<tensor_desc&>(*tDst)` 下转（cuphy.cpp:2119），launch 模板按类型实例化 `tensor_fill_kernel`（tensor_fill.cu:26）——kernel 参数就是**按值传入的 tensor_layout_any**（tensor_fill.cu:28），五层循环 + grid_stride_index 迭代器展开，static_assert 钉死 CUPHY_DIM_MAX==5（tensor_fill.cu:31）。convert 链同理：convert_kernel（convert_tensor.cu:26）、convert_from_bits_kernel/convert_to_bits_kernel（convert_tensor.cu:175、273）做比特↔数值互转，比特张量先经 `word_layout_from_bit_layout` 把 layout 换算成 32 位字视角（tensor_desc.cpp:138-148）。

## 五、设计决策

五个取舍值得咀嚼。其一，**布局按值传 kernel**：tensor_layout_any 是 POD-ish 聚合，进 kernel 走常量内存/参数空间，device 侧 offset 计算全内联（CUDA_BOTH_INLINE），免一次全局内存读描述符——这是「描述符即数据」的 GPU 友好设计。其二，**未用维度填 1/0 而非裁剪**：统一 5 维循环（tensor_fill.cu / tensor_reduction.cu:169 的 static_assert）让 kernel 模板只写一份，代价是多余维度的零开销迭代（dim=1）。其三，**非重叠校验抄 cuDNN**（tensor_desc.cpp:160 引文档链接）：重叠张量会让别名优化非法，宁可在 set 时拒绝。其四，**CUPHY_BIT 一等公民**：LDPC 译码输出的是比特流，1 bit 元素挤在 uint32_t 里（tensor_desc.hpp:150 traits 用 uint32_t），word_layout_from_bit_layout 让「按 bit 的逻辑布局」与「按 word 的物理布局」并存——同一块缓冲两种语义。其五，**tensor_ref 的 optional 匹配**：类型/秩不匹配返回 nullopt 而非抛异常，热路径无异常开销，调用方显式处理失败。

## 六、新人提示

第一，改布局相关代码前先读 tensor_desc.hpp:358-374 的索引数学注释，s(i)≥d(i) 的假设是全部 kernel 正确性的地基。第二，5 是硬顶：CUPHY_DIM_MAX（cuphy.h:1114），ML 用 6 维张量走 cuphy.h:1339 的 cuphyTensorInfo6_t 旁路，别试图扩 DIM_MAX——一堆 static_assert（如 tensor_fill.cu:31）会告诉你牵连多广。第三，调试对齐问题时记住 COALESCE 只影响 numDim>1 的场景（cuphy_common.cpp:251 的 numDim>1 判断），一维张量设了也没用。第四，sub-byte 张量的 stride[1] 校验用 `% (storage_size * CHAR_BIT)`（tensor_desc.cpp:212），出错时典型症状是 set 返回 false 而非报具体原因——validate 是黑盒布尔，要自己复算。第五，tree-sitter 对这套模板元编程提取尚可但 .cu 全盲，fill/elementwise/reduction 的 kernel 只能手读；tensor_reduction.cu:162 的 `__launch_bounds__(NUM_REDUCTION_THREADS)` 与 elementwise 的 NUM_ELEMWISE_X*Y（tensor_elementwise.cu:122）是 occupancy 手调痕迹，改线程数先看这俩。第六，测试参考 cuPHY/test/tensor_desc_tests/vec_tests.cpp，是 vec 与 layout 行为的最小回归集。


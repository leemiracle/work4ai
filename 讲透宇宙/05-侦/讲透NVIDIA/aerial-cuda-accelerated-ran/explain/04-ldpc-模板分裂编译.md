# ldpc2_ 前缀族：模板组合分裂与两代编译策略

## 一、角色定位

`ldpc2_` 前缀族是 cuPHY LDPC 的「算法零件库」：44 个 .cuh 头文件（error_correction 目录 grep 计数）按职能切成五个正交族——符号管理（ldpc2_sign*）、min-sum 更新（ldpc2_min_sum_update_*）、APP 寻址（ldpc2_app_address* 十二个变体）、C2V 消息组装（ldpc2_c2v* + 六种 cache 策略）、kernel 组织（ldpc2_kernel.cuh 等）。这些零件通过 C++ 模板参数互相拼装，拼装的「组合维度」就是本篇主题：精度（half/float/FP8）× 基图（BG1/BG2）× lifting 尺寸 Z（2..384 共 51 档）× parity 行数 × 寻址策略 × cache 策略。仓里并存两代答案：attic 的「每个 BG×Z 一个宿主文件」（422 个 .cu）与现役的「运行期基图描述符」（*_desc_dyn 家族），CUPHY_LDPC_INCLUDE_ALL_LIFTING 宏正是两代之间的门闩。

## 二、内部结构

**零件层**先看四个代表。`ldpc2_sign_split.cuh` 定义符号位打包策略：`split_sign_update_bit_ops::update` 用 `s |= (smask.u32 >> (15 - pair_index))` 把 fp16 符号位压进一个 32 位字的 16 个槽位（ldpc2_sign_split.cuh:46-58），孪生的 `split_sign_update_fp`（ldpc2_sign_split.cuh:71）改用浮点指令——同一逻辑两种指令集实现，编译期二选一。`ldpc2_min_sum_update_half_0.cuh` 是 min-sum 核心运算：`half2_min_sum_update_low` 整段内嵌 PTX（`setp.ltu.f16x2`+`prmt.b32` 字节重排，ldpc2_min_sum_update_half_0.cuh:39-57，经 `LDPC2_ASM` 宏即 `asm volatile`，定义在 ldpc2.cuh:29），一条路径同时维护 [min1|min0] 与 min0 索引；外层 functor `min_sum_update_half_0::update_pair` 依次调 low/high 两半（ldpc2_min_sum_update_half_0.cuh:131-144）。half_1 变体（ldpc2_min_sum_update_half_1.cuh:179）对应不同的 SIMD 布局。**寻址层**是分裂最细的族：基础版 `app_address<T, Z, COL_INDEX, SHIFT>` 把基偏移算成 constexpr、越界线程回绕一个 Z（ASCII 图注释画得很清楚，ldpc2_app_address.cuh:28-66），`app_address_unroll` 递归模板按 row_degree 展开整行地址（ldpc2_app_address.cuh:83-100）；管理器 `app_loc_address` 的注释点明取舍——存「地址」而非「索引」进寄存器，省重算但吃寄存器压力（ldpc2_app_address.cuh:126-147）。fp 后缀=浮点寻址（ldpc2_app_address_fp.cuh:77-78、ldpc2_app_address_fp.cuh:168-170 的 fp 版 unroll），desc 后缀=运行期描述符驱动，nzs 后缀=「剔除全零 shift 列」的压缩描述符（`app_loc_address_fp_nzs_desc` 持有 `BG_nzs_desc<BG>`，ldpc2_app_address_fp_nzs_desc.cuh:125-129）。

## 三、外部连接

零件的粘合剂是 `ldpc2_c2v.cuh` 的组装模板：`cC2V_row_context<T, TSignMgr, TMinSumUpdate, TC2VStorage>`（ldpc2_c2v.cuh:169-171）把三个策略类型缝进一个行处理上下文，`cC2V_index` 是旧组装口（注释标注「将被 row_proc 接口取代」，ldpc2_c2v.cuh:823-830）；双码字 x2 路径在 ldpc2_c2v_x2.cuh（`signs_pair_high_degree_split`，ldpc2_c2v_x2.cuh:182，全族最大 2196 行）。cache 策略六选一：register/global/shared/shared_strided/split/split_band（如 ldpc2_c2v_cache_register.cuh:36、ldpc2_c2v_cache_global.cuh:40）。**老一代组装**在 attic：`ldpc2_reg_index_BG1_Z36.cu` 是标本——宿主函数 `decode_ldpc2_reg_index_half_BG1_Z36` 里 `typedef cC2V_index<__half, BG, sign_mgr_t, min_sum_update_half_0> cC2V_t`（cuPHY/src/cuphy/error_correction/attic/ldpc2_reg_index_BG1_Z36.cu:44），再对 `cfg.mb` switch 逐行数实例化 `launch_register_kernel<T, BG, Kb, Z, MB, cC2V_t, app_loc_address, 1>`（attic/ldpc2_reg_index_BG1_Z36.cu:50-52）——每个文件硬编码 constexpr BG/Z/Kb（attic/ldpc2_reg_index_BG1_Z36.cu:39-41），388 个此类文件列在 attic/CMakeLists.txt 的 SRCS 里。**新一代组装**是数据表：`ldpc2_bg_desc.hpp` 定义 `LDPC_node_desc {shift_mod, col_Z_sz}`（ldpc2_bg_desc.hpp:297-300）与 `BG_desc<1>/<2>` 聚合（ldpc2_bg_desc.hpp:303-312），`get_BG_desc_bitwidth<8,1>(Z)` 用 switch 返回对应描述符指针（ldpc2_bg_desc.hpp:439-446）；数据实体在 ldpc2_bg_desc_8.cpp（10957 行，如 BG1_desc_Z384_8 于 ldpc2_bg_desc_8.cpp:6295，字段全部由 `vnode_shift_mod_pair`/`vnode_base_offset_pair` 模板在编译期烘出）。

## 四、数据流

老一代的编译流：宿主 .cu include 零件头 → launch_register_kernel 按模板参数实例化 kernel → nvcc 为每个 BG×Z×MB×类型组合生成独立符号 → ldpc2_global.cpp 的 switch(Z) 在运行期查表分发（cuPHY/src/cuphy/error_correction/attic/ldpc2_global.cpp:38）。**关键事实**：这些宿主文件的全部实体代码都包在 `#if CUPHY_LDPC_INCLUDE_LEVEL >= 1 && CUPHY_LDPC_INCLUDE_ALL_LIFTING` 里（attic/ldpc2_reg_index_BG1_Z36.cu:38），而这两个宏在当前构建系统中**无任何定义点**（全仓 grep cmake/CMakeLists/CMakePresets 零命中）——`#if` 中未定义标识符按 0 求值，条件恒假，函数体只剩开头那句 `CUPHY_STATUS_NOT_SUPPORTED`（attic/ldpc2_reg_index_BG1_Z36.cu:37 赋值）。也就是说 422 个 attic 文件现在编译成空壳；attic 目录本身也不在任何 add_subdirectory 链上（其 CMakeLists.txt 只是一份 SRCS 清单，无 add_library）。新一代的数据流：运行期拿到 Z 与精度 → `get_BG_desc_bitwidth` 选描述符表 → *_desc_dyn kernel 从表里读每行的 (shift, 列宽) 生成地址，模板参数只剩精度×调度×cache——组合爆炸从「编译期符号数」转移到「运行期查表」。

## 五、设计决策

其一，**策略全部模板化、零虚函数进 kernel**：符号/min-sum/寻址/cache 四族策略都是 struct + static 方法，编译期内联成直线代码，GPU 侧没有一次动态分派——这是把「配置」变成「代码」的极端路线。其二，**两代的本质是爆炸维度的迁移**：老一代把 Z 也塞进模板（每个 Z 一份寄存器分配与地址立即数），换来极限性能但 51 档 Z×2 BG 的宿主文件失控；新一代保留精度/调度维度的编译期特化，把 BG×Z 降维成数据表查询（LDPC_node_desc 每行 8 字节，驻留常量缓存）。其三，**NZS 压缩是免费午餐**：基图里大量列的 shift 对所有 Z 恒为零（注释举证 BG1 首行末列，ldpc2_bg_desc.hpp:160-174），剔除后描述符更小、SIMD 对齐更整齐——领域知识直接兑换成带宽。其四，**ldpc2_kernel.cuh 整文件被注释**（76 行全是注释块，泛型 kernel 蓝图 ldpc2_kernel.cuh:27-35）——说明「完全泛型调度器」路线被试过又放弃，零件保留、总装退回每算法手写。其五，**PTX 内嵌按 CUDA 版本双路**（ldpc2_min_sum_update_half_0.cuh:39 的 `#if __CUDACC_VER_MAJOR__` 分支）：abs.f16x2 指令 PTX 6.5 才有，老工具链走模拟路径——零件库要跨 toolkit 生存。

## 六、新人提示

第一，读零件族先读四个文件：sign_split（策略长什么样）、min_sum_update_half_0（运算核心）、app_address（寻址数学）、c2v（组装口），其余都是这四者的维度变体。第二，**别在 attic 里做新功能**——宏门控+目录出构建双重死亡，改了也不编译；它是历史参照系，读它只为理解「为什么不这么做了」。第三，想知道某个 desc_dyn kernel 支持哪些组合，看 `can_decode_config` 的实现而非文件名。第四，数文件辨世代：宿主带 `_BGx_Zy` 后缀=老一代，带 `_desc_dyn`/`_fp`/`_nzs` =新一代零件。第五，改 app_address 系列务必同步检查 unroll 递归的 static_assert（ldpc2_app_address.cuh:96）——行度上限是编译期断言，漏改会在很远的实例化点炸出模板错误。第六，tree-sitter 对 .cuh 部分可见、.cu 全盲，本篇所有 kernel 侧锚点均经手读核实；ldpc2.cuh:29 的 LDPC2_ASM 定义是搜索 PTX 段的入口锚。


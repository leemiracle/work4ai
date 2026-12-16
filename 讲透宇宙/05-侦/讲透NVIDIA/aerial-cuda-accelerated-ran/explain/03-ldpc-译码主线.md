# LDPC 译码主线：从 C API 到 kernel 宿主

## 一、角色定位

LDPC 是 5G 数据信道（PUSCH/PDSCH）的信道编码，译码器是 cuPHY 里计算量最大的单体组件。现役主线住在 `cuPHY/src/cuphy/error_correction/`（非 attic 部分），由四个层次咬合：公共入口 `cuphy_ldpc.cpp`、算法基类与调度器 `ldpc.hpp/ldpc.cpp`、kernel 宿主参数层 `ldpc2.hpp/ldpc2.cpp`、以及两个「知识库」——基图描述符 `ldpc2_bg_desc.hpp` 与编译期常量表 `nrLDPC_templates.cuh`（6004 行；注意 cuPHY/util/ldpc/ 下另有一份同名旧拷贝，本文一律指 error_correction 版）。仓库另有一个 422 文件的 `attic/` 目录，是上一代「每 BG×Z 一个特化宿主文件、switch 分发」方案的遗存（cuPHY/src/cuphy/error_correction/attic/ldpc2_global.cpp 的 switch 链即其分发中枢），现已退役但保留作参照——理解新旧两代的分野正是理解现役设计的前提。

## 二、内部结构

**入口层**：`cuphyErrorCorrectionLDPCDecode` 做纯校验——BG∈{1,2}、Z∈[2,384]、parity 节点数 ≤46/42、BG2 的 Kb 必须 ∈ {6,8,9,10}（cuPHY/src/cuphy/cuphy_ldpc.cpp:33 的 `std::array<int,4> BG2_Kb`），随后 `static_cast<ldpc::decoder&>(*decoder)` 下转（cuphy_ldpc.cpp:59）。**调度层**：`ldpc::decode_algo` 是纯虚基类，六个接口钉死算法契约——decode/decode_tb/init/get_workspace_size/can_decode_config/get_launch_config（error_correction/ldpc.hpp:55-122），`supported_config_desc()` 与 `requirements()` 的注释写明设计意图：别让调用方自养一张算法需求表，「第二份事实会静默腐烂」（ldpc.hpp:111-113）。`ldpc::decoder` final 继承空基类 `cuphyLDPCDecoder`（ldpc.hpp:127，同 context 手法），持有 `std::vector<decode_algo_ptr_t> algos_`（ldpc.hpp:248-249）。构造时按 compute capability 注册算法：`case CC_7_0` Volta 到 `CC_12_1`（ldpc.cpp:588、700-702），`algo_factory<TAlgo>::create` 模板把枚举映射到类并 new 进向量（ldpc.cpp:271-277）。**运行时分派**：`choose_algo` 按 cc_ switch 到 choose_algo_sm70/sm80/.../sm120（ldpc.cpp:746-760），sm90 块里还留着「注册但不分派」的注释（ldpc.cpp:690）——专用算法只可显式指定用于做 A/B 测量。**参数层**：`LDPC_kernel_params` 一次性把 cfg + 张量布局烘进 POD——LLR stride 取自 layout.strides[1]（ldpc2.hpp:103）、num_var_nodes = parity + (BG1?22:10)（ldpc2.hpp:116）、Z 的 2/4/8/16 倍预乘（ldpc2.hpp:109-112），norm 在 F32 输入时先转 F16（ldpc2.hpp:131-133）。

## 三、外部连接

向上，`cuphyCreateLDPCDecoder` 从 cuPHY context 构造 decoder（cuphy_ldpc.cpp:162-174），context 的四项缓存属性被拷贝进 decoder 而非引用——注释明言避免「context 先死 decoder 还活着」的悬垂（ldpc.hpp:241-243）。PUSCH/PDSCH 接收链是最大消费方：PuschRx 的 `useCbLdpcDecoder` 开关决定走 TB 级还是 CB 级接口（decode_tb vs decode，ldpc.hpp:55/65）。向下，kernel 宿主 include `nrLDPC_templates.cuh`（ldpc2.hpp:23），该头把 3GPP 38.212 的全部静态知识编译期化：`max_row_degree`（BG1=19/BG2=10，error_correction/nrLDPC_templates.cuh:31-32）、`max_info_nodes`（22/10，:40-41）、`max_parity_nodes`（46/42，:48-49）、`max_variable_nodes`（68/52，:56-57）、`set_index` 按 38.212 Table 5.3.2-1 把每个 Z 归到 8 个 lifting set（:77 起）、185 个 `row_degree` 特化（:143 起）与 `vnode_shift` 循环移位表（:967 起）。`num_kernel_nodes` 的注释还引了 IEEE Access 2018 的 QC-LDPC 构造论文（error_correction/nrLDPC_templates.cuh:64-70）。`ldpc2_bg_desc.hpp` 在此之上叠一层「行对」索引：`row_pair_index` 递归模板算出每行在 pair 数组中的偏移（ldpc2_bg_desc.hpp:38-41），BG1/BG2 各一个 enum 展开成编译期常量（:52-100、:108-152）——奇数度行补一个元素凑成 pair，供 kernel 一次处理两个边。

## 四、数据流

一次译码的旅程：LLR 张量（16F/32F）+ 配置进 `decode()` → decoder 查 `can_decode_config` 与 workspace 尺寸 → 选中的 algo 实现构造 `LDPC_kernel_params`（从 tensor layout 抽 stride/维度，免运行期重算）→ kernel 启动。共享内存的账算得极细：`shmem_llr_buffer_size = vnodes*Z*elem_size`（ldpc2.hpp:186-189）；early-termination 上下文按需追加并对齐（`shmem_size_with_et_context`，ldpc2.hpp:197-203）；`LDPC_LAUNCH_TB_KERNEL` 宏根据 flags 在带附件版与 `_no_accessories` 孪生版间切换 kernel 符号并同步缩减 shmem（ldpc2.hpp:247-261）——附件（ET/软输出/迭代计数，flags 定义 ldpc2.hpp:205-209）是可选功能，不启用就不付共享内存税。设备属性查询走 `get_device_max_shmem_per_block_optin`，一个 32 槽的静态缓存数组兜底（ldpc2.cpp:29-34），动机写在注释里：`cudaGetDeviceProperties` 对微秒级时延太贵（ldpc2.cpp:25-26）。译码输出按 `(Kb*Z+31)/32` 个字打包（ldpc2.hpp:106）。

## 五、设计决策

其一，**编译期常量爆炸换运行期零查表**：nrLDPC_templates.cuh 用 6000 行模板特化把基图查表变成 `static const int`，kernel 内偏移全是立即数——这是 GPU 上「数据驱动→代码驱动」的极致。其二，**attic 的教训**：上一代把 BG×Z×精度组合各自生成一个 .cu 宿主文件（422 个），由 ldpc2_global.cpp:38 的 `switch(config.Z)` 两层嵌套分发（BG1 一层 BG2 一层，每层 12+ 个 case）——二进制体积与编译时间的代价换来每组合的极限特化；现役改为 `*_desc_dyn`（动态基图描述符）家族 + 少数点特化（algo103=BG1_Z384_P4_X2、algo201-204=BG1 Z256+ 变体，见各自 hpp 的 class 声明 ldpc2_algo103.hpp:31 等），描述符驱动让一个 kernel 吃下全部 Z。其三，**孪生 kernel 宏**（LDPC_LAUNCH_TB_KERNEL）而非运行期 if——附件路径是独立符号，寄存器压力与指令缓存互不污染。其四，**F32 进 F16 算**：LLR 装载时即降精度（ldpc2.hpp:131），译码消息本就只需 6-8 bit 有效位，省一半共享内存带宽。

## 六、新人提示

第一，读代码顺序建议：ldpc.hpp（契约）→ ldpc2.hpp（参数与 shmem 账）→ 任一 `*_desc_dyn` 实现 → nrLDPC_templates.cuh 当字典查。第二，attic/ 不要当现役代码读——422 个文件里 `#if CUPHY_LDPC_INCLUDE_LEVEL >= 1 && CUPHY_LDPC_INCLUDE_ALL_LIFTING` 之类的门控（如 error_correction/attic/ldpc2_reg_index_BG2_Z208.cu:38）说明它们默认不编译；想看历史方案如何分发，attic/ldpc2_global.cpp:27 起的 switch 链是活化石。第三，调试「为什么选了这个算法」：decoder 拷贝了 context 的 cc_（ldpc.hpp:244-247），choose_algo 的 switch（ldpc.cpp:751-760）是唯一裁决点，注册表在构造函数（ldpc.cpp:588 起）。第四，加新算法要动四处：LDPC_ALGO 枚举（ldpc.cpp:149）、algo_index_map 特化、构造函数注册、choose_algo_smXX 返回值。第五，3GPP 参数（Kb、Z 集合、行度）别手抄——nrLDPC_templates.cuh 的注释都带 38.212 章节号，以它为准。第六，tree-sitter 对 .cu 全盲（本仓已知），kernel 本体只能 Read 手读；ldpc2.hpp 的宏（LDPC_LAUNCH_TB_KERNEL）在符号索引里也常缺席，grep 是可靠手段。


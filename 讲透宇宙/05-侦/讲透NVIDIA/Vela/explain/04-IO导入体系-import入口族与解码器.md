# 04 · I/O 导入体系：import_XXX 入口族、多后端解码与涡量计算

## 角色定位

`src/vsr/io/` 是"万物入樽"的漏斗——把 30 余种外部格式（网格、点云、体数据、HDR 环境、USD 舞台、PyTorch checkpoint……）灌进统一的 `vsr::scene::Scene`。它解决两个矛盾：一是**格式长尾 vs 构建依赖**——VTK/USD/Assimp/OpenImageIO/HDF5/Silo/Torch 每个都是重依赖，二是**统一入口 vs 各家奇异参数**。Vela 的答案是一个 `import_XXX` 入口族加**八个条件编译开关**，让每个部署形态（最小渲染库 vs 全家桶工作站）只编译自己需要的解码器。入口声明集中在 src/vsr/io/importers.hpp：场景级 `import_AGX/ASSIMP/AXYZ/.../XYZDP` 逐个排开（importers.hpp:33-93），场级入口返回 `SpatialFieldRef`（import_RAW/FLASH/NVDB/MHD/VTI/VTU/SILO，importers.hpp:102-111），体数据走 `import_volume` 三层重载（importers.hpp:119-131）。

## 内部结构

分发中枢是 `import_file()`（src/vsr/io/importers/import_file.cpp:45-142）：`ImporterType` 枚举（importers.hpp:141）到具体入口的 if-else 长链，27 个分支（import_file.cpp:67-141）。它同时处理两件外围事务：文件串里用**分号携带元数据**——`"file;layerName"` 或 `"file;layerName;propertyName"`（VTU 的场变量名，import_file.cpp:53-55、126-129），没有指定 layer 就按文件名建层（:62）；以及默认 transfer function 的兜底——空 TF 自动填 viridis 色表+线性不透明度（`ensureDefaultTransferFunction`，import_file.cpp:17-31），体数据一进来就有合理观感。MPI 场景下 `import_files()` 还做文件级轮分：按 `i % numRanks == rank` 分片，只有 XF（transfer function）全 rank 导入（import_file.cpp:160-167）。

八个开关在 io/CMakeLists.txt 一列：`VSR_USE_ASSIMP`(:123)/`HDF5`(:142)/`OIIO`(:159)/`MINISCENE`(:169)/`TORCH`(:176)/`USD`(:195)/`VTK`(:285)/`SILO`(:305)，每个都是"开→find_package+链库+定义=1，关→定义=0"的对称结构。源码侧的守卫模式有两种：**自愈式**——`#ifndef VSR_USE_SILO / #define VSR_USE_SILO 1`（import_SILO.cpp:4-5，import_ASSIMP.cpp、import_VTI.cpp、serialization/Object.cpp 同款），头文件直用时不会因宏未定义而误入关闭分支；**报错式**——`import_MINI` 在关闭时编译一个只打 logError 的空壳（import_MINI.cpp 尾部："miniScene not enabled in VSR build (VSR_USE_MINISCENE=OFF)"），importers.hpp:76 的注释也预告了这一点。TORCH 开关最有个性：它只为一个进口服务——`import_PT` 用 `torch::jit::load` 直接加载 PyTorch 序列化模块（import_PT.cpp:33-46），CMake 里还配了 `-mf16c`/`/arch:AVX` 编译选项。USD 是体量最大的进口：importers/detail/usd/ 下 11 个 UsdXXX 文件（Geometry/Materials/Lights/Volume/Instancing/Subdivision/Animation/Dialect/ImportContext）分面解析，入口 `import_USD` 返回 `UsdImportReport` 供上层展宽动画时钟（import_file.cpp:115-122，MaterialX 模式经 `UsdImportOptions` 切换）。

## 外部连接

图像解码是 io 层里的"套娃开关"：`decodeImageFile()`（src/vsr/io/images/detail/decoders.cpp:336 起）按扩展名选后端——`.dds` 走仓内自写的 DDS 解码（importers/detail/dds.h），`.exr` 走 vendored tinyexr（非 Windows，decoders.cpp:19-21），`.tif/.tiff` 在 `VSR_USE_OIIO` 时走 OpenImageIO，**未开启时明确报错而非静默跌回 stb**（decoders.cpp:368-373，注释写明理由："跌回 stb 只会报一个与真因无关的解码错误"），其余一切格式归 stb_image。多后端最难的不是解码而是**契约对齐**：OIIO 路主动设 `oiio:UnassociatedAlpha` 保持非预乘 alpha 与 stb 一致（decoders.cpp:271-274）；`applyGamma22InPlace` 把 OIIO 的整型数据补上与 `stbi_ldr_to_hdr_gamma` 相同的 pow(x,2.2)——注释（decoders.cpp:243-257）甚至引了 stb 源码里"奇数通道全彩色、偶数通道尾 alpha"的细节，保证灰+alpha 图的 alpha 不被误 gamma；浮点/半精度 TIFF 本身就是线性，跳过曲线（:305-307）。解码结果统一为 float texel+按通道数定型（`texelTypeForChannelCount`，decoders.cpp:46-56），EXR/DDS 天然线性由 `colorSpaceForFile` 钉死（:322-327）。

## 数据流

涡量计算 `computeVorticity`（src/vsr/io/procedural/computeVorticity.hpp:30-34）展示了 io 层"读取→计算→回填 Scene"的完整环流。输入是三个速度分量场 U/V/W，输出四个候选体：vorticity/lambda2/qCriterion/helicity（VorticityOptions 默认前三开，computeVorticity.hpp:12-18；结果为四个 `VolumeRef`，:20-27）。主入口先判 subtype：**非结构化场**（unstructured）转入专门路径（computeVorticity.cpp:923-926，`#if VSR_USE_CUDA || VSR_USE_VTK` 包裹，:495）——CUDA 分支在 CPU 上建 vertex-to-cell CSR 邻接（:589-609），再调 `vort_cuda_unstructured()` 做 Green-Gauss 梯度、全分辨率直出（:643-657），输出直接 `mapAs<float>()` 写进新建的 ANARI Array（`makeOutBuf`，:620-626）；VTK 分支是 CPU 兜底，用 vtkGradientFilter+vtkProbeFilter **重采样到 64³**（:685 起注释）——两条路径的保真度差异（全分辨率 vs 重采样）是显式的工程取舍。**结构化路径**（:929 起）先 `extractFieldData` 抽数据指针（structuredRegular 的指针直接指进 ANARI Array 存储、零拷贝，computeVorticity.cpp:39-48 注释），校验三维一致后同样 map-直写输出数组（"no intermediate buffers"，:967 注释），再按 `#if VSR_USE_CUDA` 选 `vort_cuda(...)` 或 `vort(...)`（:977-990）。数学本体在 core 层：`vort.h` 的 `l2()` 用 Cardano 三角公式求 M=S²+O² 的中间特征值（src/vsr/core/algorithms/vort.h:9-27），CUDA 版 `l2_d` 注释直说"mirrors vort.h"（core/algorithms/detail/vort_cuda.cu:13-17）——又一处双后端镜像纪律。

## 设计决策

- **开关成对、关闭也有定义**：每个 VSR_USE_X 在 OFF 时也定义为 0（CMakeLists），配合源码 `#ifndef` 自愈式缺省，杜绝"宏未定义→预处理语义漂移"这类最阴的构建 bug。
- **失败要指名道姓**：TIFF 无 OIIO 就明说"built without OpenImageIO (set VSR_USE_OIIO=ON)"（decoders.cpp:369-372）——宁可一条可操作的报错，不要一个误导性的下游解码失败。
- **契约对齐优先于格式覆盖**：多解码后端的关键工作量在"让 OIIO 输出与 stb 输出落在同一颜色/alpha 契约上"，而非简单堆后端。
- **map 直写消中间缓冲**：涡量输出直接 map 进最终 ANARI Array，避免"计算缓冲→拷贝入 Array"的第二跳；这一模式与场景篇的池+下标引用一脉相承。
- **分号复用文件名字段**：不引入结构化配置，`"file;layer;property"` 一个字符串解决三层元数据——土但极其友好于命令行/配置文件场景。

## 新人提示

新增导入格式的路线图：在 importers.hpp 声明 `import_XXX`（签名抄邻居，统一带 `AnimationManager&` 与 `LayerNodeRef location`）→ 写 importers/import_XXX.cpp（重依赖记得加 VSR_USE 守卫+CMake 开关对）→ 在 `ImporterType` 枚举与 import_file.cpp 分发链各加一行。三条坑：①**勘误一枚**——io/CMakeLists.txt:180/185 给 import_PT 设 `-mf16c`/`/arch:AVX` 的路径写的是 `authoring/importers/import_PT.cpp`，而全仓不存在 `authoring/` 目录（实际注册路径是 :62 的 `importers/import_PT.cpp`），这两个编译选项目前作用于空气，若 PT 导入遇到 F16 性能问题先修这里；②import_USD 的动画时钟要经 `widenAnimationClock` 展宽（import_file.cpp:116-117），漏了会出现 USD 动画尾帧被截；③测试多后端图像时务必用"灰+alpha"两通道 TIFF 这类边角样本——gamma 契约正是为它对齐的，回归测试也应包含它。想理解为什么 `.vsr` 归档不走 importers 而走 archives/ 序列化，读 DataTree 篇的 ADR 0039 线索。

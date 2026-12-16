# 09 构建体系——CMake 双轨依赖（superbuild+vendored）、CUDA 版本矩阵与 CONFIG 模式查找

## 角色定位

Vela 的构建体系在 128 行的根 CMakeLists.txt 上分两条依赖轨道：**superbuild 轨**（cmake/build_deps/，独立 CMake 工程，用 ExternalProject 从源码 URL 建 ANARI-SDK）与 **vendored 轨**（external/ 下 20 个 `vela_*` 目录直接 add_subdirectory 进主工程）。规则清晰：唯一强外部依赖 anari 走 superbuild（CI 建好装进 prefix 供 find_package 消费），其余第三方小库全部随仓 vendored、零网络构建。CI 用 `.github/workflows/build-vela.yml` 两个 job 覆盖 linux/windows × Release/Debug × 无CUDA/双 CUDA 版本（12.4.1 与 13.0.2）。

## 内部结构

**根工程**：`cmake_minimum_required(3.21)`（CMakeLists.txt:4），顶层即源码目录时置 `VSR_STANDALONE_BUILD=1` 并锚定 `ANARI_REQUIRED_VERSION 0.15.0`（:6-11）。C++17 全局标准（:19）、禁源内构建（:17）、CUDA 架构 `all-major`（:27）、模块路径挂 cmake/（:33）。约 25 个 `VSR_USE_*` 开关（:39-84）里两处联动值得注意：`VSR_USE_TURBOJPEG` 是 `cmake_dependent_option`，仅当 NETWORKING 开时才可开（:67-73）；APPLE 平台强制 `VSR_USE_CUDA=OFF`（:79-84）。链接器自动优选：Linux 上按 mold→lld→gold 顺序探测并 `-fuse-ld=`（:91-100）。依赖接线只有两行——`find_package(anari 0.15.0 REQUIRED)`（:104）与 CUDA 时的 CUDAToolkit+条件 CCCL（CUDA≥13.0 需 `find_package(CCCL CONFIG REQUIRED)`，:107-113），然后 `add_subdirectory(external)`+`add_subdirectory(src)`（:123-124）。注意 `project_add_library`/`anari_generate_queries` 这类宏在仓内无定义（grep 全仓只有调用）——它们随 `find_package(anari)` 由 ANARI-SDK 的 CMake 工具集提供，这也是为什么 anari 是 REQUIRED 而无法 vendored。

**superbuild 轨**：`cmake/build_deps/CMakeLists.txt` 是名为 `vsr_dependencies` 的独立工程，唯一子项目 anari-sdk——`build_subproject()` 宏（superbuild_macros.cmake:41-80）用 ExternalProject_Add 拉 `ANARI-SDK/next_release.zip`，关掉 EXAMPLES/HDANARI/HELIDE_DEVICE/REMOTE_DEVICE/TESTING 后装进统一 INSTALL_PREFIX，再把安装路径追加进 CMAKE_PREFIX_PATH 供后续消费（build_deps/CMakeLists.txt:17-27）。主工程从不自动触发它：入口是 CI 的 `build-anari-sdk` 复合 action（.github/actions/build-anari-sdk/action.yml，参数 `build-deps-path` 默认就指 cmake/build_deps），缓存键含 build_deps 两文件的 hashFiles——superbuild 脚本一改缓存即失效（action.yml:30）。

**vendored 轨**：external/CMakeLists.txt 14 个无条件子目录+zlib 带 `EXCLUDE_FROM_ALL`（:17），三个条件组：UI 库（imgui_sdl/imguizmo，:16-19）、Lua（vela_lua+vela_sol2，sol2 亦 EXCLUDE_FROM_ALL，:21-24）、miniscene（:26-28）。每个 vela_* 子目录都是一个薄 CMakeLists，把上游源以 INTERFACE/OBJECT 库形式包装（10 篇详述）。

**CUDA 版本管理器**：`.github/scripts/cuda-version-manager.py` 是纯标准库 CLI（自述"no external dependencies"，:6），维护 `.github/actions/setup-cuda/components.json`——NVIDIA redistributable 各版本各组件的 URL/校验和清单。子命令 add-version/add-component/remove-component/check-updates 让组件清单可治理（:9-22）。setup-cuda 复合 action 按版本装 redistributable 归档、校验和验证、装进缓存目录免 sudo（action.yml:3-40，缓存键 `cuda-Linux-<ver>-redist-v4`）。

## 外部连接

**CI 矩阵**：build job（build-vela.yml:9-60）矩阵 os{linux:ubuntu-22.04, windows:windows-2022}×config{Release,Debug}，流程=build-anari-sdk→configure（关掉 14 个可选依赖的瘦身配置，:37-53）→build→ctest。build-cuda job（:62-115）多一维 `cudaversion: ['12.4.1','13.0.2']`，先 setup-cuda 再建 SDK，VSR_USE_CUDA=ON。本地开发者路径：自己跑 cmake/build_deps 或装 SDK 后 `-DCMAKE_PREFIX_PATH=<deps>`。**Find 模块层**：cmake/ 下三个 Findvela_* 中的 Findvela_glm.cmake 是 CONFIG 模式两段式——先 `find_package(glm CONFIG QUIET)` 找系统/前缀安装（:9-11），找不到则把 `glm_DIR` 指到仓内 `external/vela_glm/lib/cmake/glm` 再 REQUIRED（:13-16），最后包成 `vela::glm` INTERFACE IMPORTED 目标，附 `GLM_ENABLE_EXPERIMENTAL` 与 WIN32 的 `_USE_MATH_DEFINES NOMINMAX`（:20-26）。消费方如 animatedParticles demo 只 `find_package(vela_glm MODULE REQUIRED)`（src/apps/interactive/demos/animatedParticles/CMakeLists.txt:8），对 glm 来自何处无感。Findvela_silo.cmake 同套路。

## 数据流

一次 CI 构建的数据流：checkout → setup-cuda（build-cuda job）从缓存或 NVIDIA redist 端点装工具链 → build-anari-sdk 跑 superbuild：ExternalProject 下载 SDK zip→按 BUILD_ARGS 配置→装进 workspace/deps →（缓存命中则全跳）→ 主工程 configure：CMAKE_PREFIX_PATH 指 deps，find_package(anari) 找到 superbuild 装出的 anariConfig.cmake 并顺带注入 project_add_library 等宏 → add_subdirectory(external) 把 20 个 vendored 库全部并入同一构建图（与主工程同编译器同标准）→ build → ctest。本地复现等价：`cmake -S cmake/build_deps -B deps-build && cmake --build deps-build`，然后主工程 `-DCMAKE_PREFIX_PATH=$PWD/deps-build/install`。

## 设计决策

1. **anari 与其余第三方分轨**：ANARI-SDK 是带代码生成器/CMake 宏的语言级基座（版本敏感，0.15.0 锚定），必须可独立换版本，故走 superbuild+find_package；小库 vendored 换来"clone 即可构建、无网络依赖"。两类依赖的边界就是这条轨线。
2. **CI 瘦身配置而非全量**：两个 job 都关闭交互应用/UI 库与全部重型可选依赖（HDF5/USD/TORCH/VTK...），只保核心+（CUDA job 的）CUDA——CI 时间换覆盖面的取舍，交互路径靠本地与场景测试兜底。
3. **CUDA 双版本矩阵钉兼容**：12.4.1 与 13.0.2 分跨 CCCL 分界线（根 CMake 的 ≥13.0 条件路径，:109-110），两个版本同时在矩阵里意味着 thrust/libcudacxx 的兼容回归每次 PR 都被测到，而非装机版本碰运气。
4. **CONFIG 优先、vendored 兜底**：Findvela_glm 不自造探测逻辑，两段都委托给 glm 官方 config 包，外部装了就用外部的，否则仓内副本——升级 glm 时只动 external/vela_glm 一处。
5. **组件清单工具化**：CUDA redist 的 URL/校验和不由人手维护 JSON，cuda-version-manager 的 add/check 子命令把"升级 CUDA 版本"从手工编辑变成受校验的操作。

## 新人提示

- 首次配置报 `anari not found` 是最常见卡点：先建 build_deps（或装 SDK）再给 CMAKE_PREFIX_PATH；直接 configure 主工程不会自动触发 superbuild。
- 加新的 `VSR_USE_*` 开关时想清楚默认值——仓库默认是"能开尽开"（TBB/SDL3/LUA 默认 ON，重型 IO 默认 OFF），与 CI 的瘦身矩阵相反，两条口径别混。
- vendored 库的 CMakeLists 都是薄包装（INTERFACE 或 OBJECT 库），别在里面加逻辑；上游升级=整目录替换+跑测试，尤其注意 10 篇的 nanovdb 双布局陷阱。
- 改 build_deps 里任何一行都会使 CI 的 anari-sdk 缓存失效（hashFiles 键），重装一次 SDK 约数分钟——无关改动别顺手提交进去。
- 新增 CUDA 版本支持的正确姿势是 cuda-version-manager.py add-version 更新 components.json，而不是手改 action；先跑 validate 子命令确认组件齐。

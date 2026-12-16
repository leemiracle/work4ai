# 12 · umbrella + debug + 构建链——rdmapp.h、日志设施与 CMake/CI/Doxygen/clang-format 的咬合

> 文件：`include/rdmapp/rdmapp.h`（10 行）+ `include/rdmapp/detail/debug.h`（55 行）+ 构建链四件：`CMakeLists.txt`（139 行）、`.github/workflows/build.yml`（26 行）、`Doxyfile`（2658 行）、`.clang-format`（192 行），外带 pages.yml 与 .pre-commit-config.yaml 两个配角。

## ① 角色定位

本篇收拢三类"定义库边界"的文件：**伞头**决定用户看见什么 API、**debug.h** 决定库在运行时说什么话、**构建链**决定库在哪些编译器上能活——C++20 协程在当年编译器上是移动靶，rdmapp 用 CMake 分支+CI 矩阵钉死。三者有一条隐藏咬合线：CMakeLists 注入的 `SOURCE_PATH_LENGTH` 被 debug.h 用来裁剪日志文件名（CMakeLists.txt:13-14 → debug.h:10）。

## ② 内部结构

**伞头 rdmapp.h**：十行文件，正文即八个 include（3-10 行，字母序）：cq/cq_poller/device/error/pd/qp/srq/task。**两个"缺席者"**——executor.h 与 mr.h 不在伞头但经传递闭包到达（cq_poller.h:11 含 executor.h、pd.h:8 含 mr.h），故单 include 伞头即 `rdmapp::local_mr`/`rdmapp::executor` 全可用（helloworld.cc:13）。detail/ 三件刻意不在伞头——实现细节却因传递包含事实可见，header-only C++ 的常态妥协。

**debug.h**：55 行三段——①`LogLevel` 五级枚举 TRACE~ERROR（14-20）+ 编译期常量 `rdmapp_log_level = DEBUG`（24-25，constexpr——级别检查可被优化器裁成死代码，非运行时开关，改级别须重编）；②四宏（TRACE/DEBUG/INFO/ERROR，27-55）——**枚举有 WARN 级却无 RDMAPP_LOG_WARN 宏**，五级配四宏是文件内小断层；③ERROR 宏**无条件打印**（51-55 无级别判断）——错误永不被裁剪。宏体 `__VA_OPT__(,)`（32/40/48，C++20）处理零参格式串；`__RDMAPP_FILENAME__`（10）从 `__FILE__` 剥 `SOURCE_PATH_LENGTH` 前缀得相对路径，兜底 0（6-8）——手编时打全路径。

**CMakeLists.txt**：139 行构建宪法——C++20（3）；SOURCE_PATH_LENGTH 注入（13-14）；RDMAPP_BUILD_EXAMPLES 主仓 ON/子目录 OFF（16-20）；DOCS/ASAN 开关（21-22）；八源文件静态库+ibverbs+Threads（45-58）；选项分层 `-flto` PUBLIC、`-fno-rtti` PRIVATE（60-76——LTO 泄给消费者、no-rtti 不传染）；**编译器分支**（82-101）：Clang<17 加 `-fcoroutines-ts`+`-stdlib=libc++`+链 c++，**GNU<11 加 `-fcoroutines`**（95-99）——gcc10 的协程藏在 flag 后（gcc11 起默认）；iwyu（108-112）；examples 库与三可执行（114-135）；GNUInstallDirs 安装（137-139）。

**CI build.yml**：26 行——矩阵 ubuntu-22.04/20.04（12-15）；装 libibverbs-dev+ninja（19）；**20.04 上 update-alternatives 把 gcc-10 设为默认**（20-22，含 g++/gcov slave 链）；cmake -GNinja 配置+构建（23-26）。与 CMake 分支互为印证：CI 把编译器按到支持矩阵下限（README.md:9 "gcc 10 or later"），让 `-fcoroutines` 分支永远有人编译——**兼容矩阵是被持续执行的事实而非声明**。

**Doxyfile**：2658 行、生效约 335 行——grep 实证 `#` 注释+空行 2323 行占 87.4%（ONBOARDING 勘误"96%→实测 87%"的钉版依据）。关键 TAG：PROJECT_NAME="RDMA++"（35）；INPUT=include src README.md（867）；RECURSIVE=YES（946）；USE_MDFILE_AS_MAINPAGE=README.md（1064）；EXAMPLE_PATH=examples（988）；EXTRACT_ALL=NO（488）+EXTRACT_PRIVATE/STATIC=NO（494/512）——**只提取有注释的实体**，这是各头成片 `@brief` 的动因（srq.h:11-14 等）；GENERATE_HTML=YES（1216）+GENERATE_LATEX=YES（1793）。pages.yml 用 mattnotmitt/doxygen-action 跑它并部署 GitHub Pages（pages.yml:33-40）。

**.clang-format**：192 行 LLVM 基础定制——ColumnLimit 80（60）；UseTab Never（184）；PointerAlignment Right（133）；Attach 大括号（52）；**IncludeBlocks Regroup + 四优先级**（84-97）："rdmapp/detail=4、rdmapp=3、infiniband=2、其余=1"，数字大者排前——解释了全库 include 固定排布（系统头→infiniband→rdmapp→rdmapp/detail）。执行靠 .pre-commit-config.yaml 的 mirrors-clang-format v15.0.4 钩子。

## ③ 外部连接

- **伞头→全库**：八个头是 install 面的精确清单（CMakeLists.txt:139 装 include/rdmapp 整目录，但 detail/ 三件随目录一起被装出去——install 不区分伞头视野）。
- **debug.h→全库**：33 处 RDMAPP_LOG_* 散布 11 个 .cc（srq.cc:26/38、executor.cc:23、cq_poller.cc:34/39 等）；TRACE 级在 DEBUG 阈值下**编译进二进制但运行时跳过**（`if (rdmapp_log_level > TRACE) break`，debug.h:28-29——constexpr 比较被优化掉；printf 代码仍在，关 DEBUG 需改 25 行重编）。
- **CMake↔CI↔README 三角**：README 承诺 gcc10+（9 行）、CMake 给 gcc10 开 flag（95-99）、CI 拿 ubuntu-20.04 验 gcc10（build.yml:20-22）——缺一角兼容承诺即空话。cmake/Findibverbs.cmake（CMAKE_MODULE_PATH 追加，CMakeLists.txt:5）让 find_package(ibverbs) 在无系统包的机器上自举。
- **clang-format↔pre-commit↔git**：README.md:97-101 开发指引把格式化挂进 git hook——本系列引用的源码 80 列排版即此产物。
- **ODP 零命中**：全库 grep `IBV_ACCESS_ON_DEMAND` 零命中（pd.h:49-52 默认 flags 亦无）——ONBOARDING 决策 4"不用 ODP、全显式注册"的回声。

## ④ 数据流：一次日志从宏到终端（构建宏咬合实例）

```
CMakeLists.txt:13  string(LENGTH "${CMAKE_SOURCE_DIR}/" SOURCE_PATH_LENGTH)
CMakeLists.txt:14  add_definitions("-DSOURCE_PATH_LENGTH=N")     # 例：/path/to/rdmapp/ = 17
                          │
                          ▼
srq.cc:26   RDMAPP_LOG_DEBUG("created srq %p", p)
  展开为: if (rdmapp_log_level > DEBUG) break;                    # constexpr 常量比较
          printf("[DEBUG] [%s:%d] ...", &__FILE__[17], __LINE__)  # debug.h:10/39-40
                          │                                        # 全路径剥 17 字符=相对路径 "src/srq.cc"
                          ▼
stdout: [DEBUG] [src/srq.cc:26] created srq 0x55d3...
```

ERROR 通道旁路：`RDMAPP_LOG_ERROR` 无 if 守卫（debug.h:51-55）——任何级别设置下失败都上终端，这是"错误不静默"的最低承诺（本系列 07/10 篇引过的析构失败日志全走此路）。

## ⑤ 设计决策

1. **伞头最小面而非最大面**：只收"用户直接构造/调用"的八类，executor/mr 靠传递包含到达——伞头保持概念清晰（"你要 new 的东西"），API 面更诚实。
2. **编译期日志级别**：constexpr 级别+宏 break（24-25/28-29）——运行时零开销（死分支消除），改级别全量重编；代价是现场排障不能动态开 TRACE。
3. **兼容矩阵三条腿**：CMake flag 分支（82-101）+CI 强制旧编译器（build.yml:20-22）+README 明示下限（9 行）。Clang 分支还带 `-stdlib=libc++`+链 c++（83/86-87）——libstdc++ 与 clang 协程 TS 组合在旧版有坑，直接钉死整套运行库。
4. **-fno-rtti PRIVATE 而 -flto PUBLIC**（62-76）：库内禁 RTTI 省开销且不传染；LTO 给 PUBLIC 让消费者链接期跨库内联（header-only 的 awaitable 与静态库内的 verbs 调用能互溶）。两个属性一私一公是"对消费者影响面"的精细划分。
5. **Doxygen 的 EXTRACT_ALL=NO 策略**：文档完整性由"每个公开成员写 @brief"的纪律保证（全库公开类无一裸奔），而非机器全提取——产出的文档密度高但依赖人肉纪律；WARN_IF_UNDOCUMENTED=YES（813 行）让漏网者在构建日志里刷存在感。
6. **风格配置即架构文档**：IncludeCategories 的四优先级（.clang-format:85-97）把"分层"（系统→verbs→库公开→库内部）写进了每个文件的头部——新人读懂 include 排布即读懂依赖层次，这是 clang-format 配置的意外教学价值。

## ⑥ 新人提示

- **想关掉满屏 DEBUG 日志**：改 debug.h:25 为 ERROR 再重编——无运行时开关；TRACE/DEBUG 的 printf 在每 WR 热路径（qp.cc:187/202）即使被跳过也有分支开销。
- **在别的构建系统里编**：手动传 `-std=c++20`、gcc10 加 `-fcoroutines`，日志文件名会变全路径（SOURCE_PATH_LENGTH 兜底 0，debug.h:6-8）——这不是 bug。
- **加新源文件三步**：src/ 放 .cc、CMakeLists.txt:45-54 登记、（若公开）伞头或既有头 include——忘第二步链接期 undefined reference。
- **Doxyfile 别手改 2658 行**：生效 TAG 约 335 行（87% 注释/空行），改前 `grep -v '^#\|^$' Doxyfile` 看真身；OUTPUT_DIRECTORY=空（61）产物落当前目录 html/，pages.yml 上传正是此路径（pages.yml:44）。
- **CI 红在 ubuntu-20.04 单侧时**：八成是 gcc-10 协程边角差异（22.04 用 gcc-11+ 无 flag）——本地 `g++-10 -fcoroutines -std=c++20` 复现最快；build.yml 的 update-alternatives 三件套（22 行）保证 matrix 确定性，别在 fork 里删。
- **文档发布链**：改 README 或头文件注释后，pages.yml 只在 push master 触发（pages.yml:5-7）——PR 期间文档不更新，合并后等 concurrency 组让位即部署到 PROJECT 面定的 GitHub Pages。

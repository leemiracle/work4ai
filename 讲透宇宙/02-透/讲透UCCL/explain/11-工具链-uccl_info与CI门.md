# 11 · 工具链：uccl_info 一屏诊断与可执行化 CI 门

> 本篇基于 commit 30cd98a 重写校准（旧版基于 2749cb7）。覆盖 `tools/uccl_info.cpp`（46 行）+ `tools/CMakeLists.txt` + `tools/vendor_probe.md` 与 `scripts/` 三闸（ci-local.sh/lint-gates.sh/threshold_scan.sh）。图谱 L13"诊断工具 uccl_info"2 节点 + L14 层的三个脚本节点。

## 1. 角色定位

一句话：**这组文件是 UCCL 的"元工程"**——uccl_info 把"这台机器此刻四栈什么状态"压进一屏（`tools/uccl_info.cpp:1` 自注"排障第一步"），三个脚本把 AGENTS.md 的红线变成 exit code。共同哲学：**约定不写在文档里等人读，落在脚本里等 CI 执行**——`scripts/lint-gates.sh:2` 头注释原话："架构约束可执行化（spec §10 / AGENTS.md 红线 3）：违反即 exit 1。幂等"。

在 15 层中：L13 的 uccl_info 是终端消费者（它调 ucclQueryProviders/ucclPcieScan，图谱 L13→L12/L5 边），自身无人调用；三个脚本属 L14 实验编排与 CI 层，是开发者工作流的入口件。

**本篇核实任务书遗留问题**：AGENTS.md L39 的知识资产指针行写 `docs/SOURCES.md（spec 附录 A 为准）`——经实证 docs/SOURCES.md **不存在**（ls 报"没有那个文件或目录"），而 spec 附录 A 真身是 `docs/specs/2026-11-05-uccl-design.md:253`（"## 附录 A：知识资产指针"）。**悬空引用至今仍在**：表行主指针指向一个不存在的文件，括号里的"spec 附录 A 为准"反而是可用的。这是文档债不是功能 bug，但按"知识资产指针"的用途（新人找资料入口），应删掉 docs/SOURCES.md 字样或补建该文件。

## 2. 内部结构

### uccl_info.cpp（46 行，四段输出）

- **身份行**（L8-14）：`UCCL <ver> (proto v<N>) on <arch>`——版本/协议/架构三项，跨架构 rsync 分发场景里对上"我跑的是不是我以为的那个二进制"。
- **provider 表**（L15-25）：`ucclQueryProviders(info, 4, &n)` 上限四行，五列 `prov/available/originVer/caps/lib`（L21-24）。available 来自 Acquire 真探测；caps 是 16 进制能力位图；lib 是原厂库命中路径——"探测失败"与"路径意外"都能看出。
- **PCIe 行**（L26-37）：`ucclPcieScan` 成功则统计 Gen4/Gen5 链路数并打 digest（L33）；失败打 "scan unavailable"（L36）。
- **env 快照**（L38-44）：五键白名单 UCCL_PROVIDER/UCCL_ORIGIN_COMM_LIB/UCCL_GPU_RUNTIME_LIB/UCCL_COMM_ID/UCCL_LOG_LEVEL，只打已设的——"哪个变量在劫持行为"一屏可见。

### tools/CMakeLists.txt（2 行）

`add_executable(uccl_info uccl_info.cpp)` + 链接 uccl 私有（`target_link_libraries … PRIVATE uccl`）——零测试零安装逻辑，是全仓最小的构建单元。受 `-DUCCL_BUILD_TOOLS=ON` 总开关控制（deploy.sh L17 的配置参数）。

### tools/vendor_probe.md

四栈能力探测报告生成器的使用说明，自述"REVERSE-202611 手工逆向的自动化版本——持续可重复执行，部署到新节点即可用"——与 uccl_info 是文档/工具对。

### scripts/ci-local.sh（18 行，本地全绿门）

`set -euo pipefail` + cd 仓根（L4-5）；两 preset 循环 host-debug/host-san（L7）；每 preset 构建完跑 `/tmp/uccl-build/$p/tests/t_l1_*` 与 `t_l2_*` 全部二进制，`UCCL_FAKE_DIR` 指向构建树、`timeout 180` 防挂死（L11-14）；末段串联 lint-gates.sh（L17）。L2 钉死裁决语义："exit code 即裁决（FEATURES 授权依据）"。L3 是环境坑钉版："脚本一律 `bash scripts/...` 调用（/usr-data/data2 noexec，D9）"——挂载点 noexec，直接 `./scripts/x.sh` 权限拒绝。

### scripts/lint-gates.sh（13 行，架构红线闸)

两条 grep 断言：src/api/ 的 cpp/h 禁 dlopen（L6-8，报错文案自带正解"厂商访问必须走 src/providers/"）；include/ 头文件禁 dlopen（L9-11）。`fail` 累计后 `exit "$fail"`（L13）。幂等来自 grep 天然幂等。仅两条规则是刻意克制：规则少才每条被认真对待。

### scripts/threshold_scan.sh（46 行，容器内调参扫描)

六段扫描（L11-44）：[1] 默认基线（compare_origin 对拍）；[2] NCCL_MAX_NCHANNELS 8→256（L14-18）；[3] NCCL_MAX_CTAS 16→128（L20-24）；[4] MCCL_ALGO×PROTO 矩阵——仅 mx 跑（L26-34）；[5] NCCL_BUFFSIZE 4MiB→256MiB（L36-40）；[6] MPS 兼容探测复用 uccl_info（L42-43）。每档 `timeout 30` + grep 性能行。它是"原厂参数在国产栈上的真实行为"采集器，产出喂 BASELINES。

## 3. 外部连接

- **uccl_info 的依赖**：`uccl/uccl.h` + `device/pcie_topo.h`——图谱 L13→L12 与 L13→L5 两条边。链的是 libuccl 整体，provider 探测链上的 dlopen 真实发生。
- **谁调用 uccl_info**：deploy.sh 第 4 步空闲卡预检后真探测（`scripts/remote/deploy.sh:68`）；threshold_scan.sh 第 6 段（`scripts/threshold_scan.sh:43`）。图谱上无出边消费者——终点工具。
- **ci-local.sh 的上下游**：上接提交前自检与 FEATURES.md 授权语义；下接两 preset 构建树与 lint-gates.sh。远端对应物 regress-m0.sh。
- **lint-gates.sh 的约束对象**：src/api/ 与 include/——被 ci-local.sh 串联，间接进入每个"全绿"声明。
- **threshold_scan.sh 的协作**：输入远端节点与原厂库路径，产出 ssh grep 过滤的行流；与 algosweep 互补——它扫原厂参数旋钮，后者扫 ALGO×PROTO 交叉。

## 4. 数据流

以"新节点首次部署后排障"为例：deploy.sh 第 4 步选中空闲卡后执行 `UCCL_PROVIDER=mx … /tmp/uccl-r/tools/uccl_info`（deploy.sh:68）→ 身份行确认架构/协议代 → `ucclQueryProviders` 对每个 provider 走 `ucclProviderAcquire` 真探测 → 表格四行：mx 行 available=no 问题在库路径或 runtime；available=YES 但 caps 缺 P2P 位问题在 peerAccess；PCIe digest 与邻机不一致提示拓扑漂移；env 段暴露残留 UCCL_COMM_ID 劫持。一屏分流"环境/能力/配置"三类问题。

本地侧：提交前 `bash scripts/ci-local.sh` → 两 preset 构建跑全部 L1/L2 测试 → lint 闸 → 全绿 exit 0 才允许 FEATURES.md 勾选；任何一环红则授权链断。

## 5. 设计决策

- **uccl_info 链整个 libuccl 而非独立探测代码**：保证"诊断看到的=运行时真实走的"——另写探测逻辑会出现双源真相。代价是依赖完整构建树，不能独立分发。
- **五键 env 白名单而非全量 dump**：全量 env 有泄漏与噪声问题；五键是行为相关最小集。新增行为 env 记得同步清单（UCCL_KERNEL_LIB 等新键未进——排障要另查，是本清单的滞后成本）。
- **lint 用 grep 而非 AST 工具**：零依赖、规则人人能读、两条规则的窄面上误报可控；语义复杂化才值得上 clang-tidy。
- **ci-local 的 preset 双跑（debug+san）**：debug 抓断言、sanitizer 抓内存错——一个二进制做不到两者都最优。
- **threshold_scan 的 env 透传式扫描**：不改库代码纯旋钮——采集"原厂栈在此节点的真实响应"，与 uccl 优化解耦，结论直接进基线文档。
- **noexec 钉版（D9）**：脚本统一 `bash scripts/x.sh` 解释器调用——写在 ci-local.sh 头注释与 AGENTS.md 的环境事实硬约束。

## 6. 新人提示

- **上手顺序**：先跑一遍 uccl_info 对照五列含义 → 读 ci-local.sh 18 行 → lint-gates.sh 13 行；threshold_scan 需要远端节点权限，读完脚本再上真机。
- **坑 1：`UCCL_FAKE_DIR` 是测试的 fixture 根**——ci-local 里指向构建树 tests/ 目录，手工单跑某测试二进制时漏设它会走到 fake provider 缺失的错误路径。
- **坑 2：直接 `./scripts/ci-local.sh` 会权限拒绝**——/usr-data/data2 noexec，必须 `bash scripts/...`（头注释 L3 钉版）。
- **坑 3：uccl_info 的 provider 探测有副作用**——会真 dlopen 原厂库并 probe 设备；在 GPU 被占满的节点上 available 仍可能 YES（probe 只查计数不查占用），"能用"与"现在该用"是两回事，占用判定要另跑 deploy.sh 的 smi 预检段。
- **勘误（任务书点名的核实项）**：AGENTS.md L39 悬空引用**仍在**——`docs/SOURCES.md` 不存在，真身在 `docs/specs/2026-11-05-uccl-design.md:253` 附录 A。引用该表行时应直接指向 spec 附录 A。
- **lint 规则的边界**：只查 src/api/ 与 include/——src/core/、src/xplane/ 出现 dlopen 不违规（kernel 加载在 coll_mixed.cpp 是合法设计）；别把"grep dlopen 全仓零命中"当验收标准。

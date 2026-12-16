# UCCL 新人导览（ONBOARDING）

> 图谱 266n/626e/15 层/16 步 @ `30cd98a`；锚均从源码核实（2026-11-19），冲突以源码为准。

## 1. 一句话定位与适用读者

UCCL 是麒麟主导的**四厂商 GPU 统一集合通信库**：单一 `libuccl.so` 提供 `nccl*`/`mccl*`/`uccl*` 三前缀 C ABI，域内透传原厂 NCCL/MCCL/RCCL，跨厂商混合域由自研 xplane 层（TCP 邮箱 / ibv READ-pull / GPU-direct）打通，让 NVIDIA/沐曦 MACA/天数 CoreX/海光 DTK 同作业协同（README.md:7-28 架构图；README.md:46-49 真机 GD 跨域 16MiB AR 较 TCP 提升 148×、带宽 9.07GB/s）。哲学：**正确性第一，缺能力显式报错，静默 no-op 是最高级 bug**（AGENTS.md:15 红线 1）。适合通信中间件工程师、集合算法/RDMA 研究员与本仓接手者。

## 2. 技术栈与构建（CMake / CI 门 / 依赖）

- C99 头 + C++17（D2），`-Wall -Wextra -Werror`（CMakeLists.txt:10）；单一 `libuccl.so` 编入 20 源文件（CMakeLists.txt:20-40），链 `dl pthread ibverbs`（:40），零第三方依赖、自写 minitest（红线 9）。`src/placeholder.cpp` 为 M0 遗迹已不编译。
- 本机无 GPU SDK：厂商库一律 dlopen（D7），本机构建即四栈通用产物；真机验证须用户点头（红线 11-12）。
- 三 preset（debug/release/san）binaryDir 钉 `/tmp/uccl-build/*`——仓所在挂载 noexec（D9）。
- 门禁 `bash scripts/ci-local.sh`（scripts/ci-local.sh:6-17）：双 preset 构建→全测试→lint，exit code 是 FEATURES 状态唯一授权（红线 10）。
- `scripts/lint-gates.sh:8-13` 扫 `src/api/`+`include/` 出现 dlopen 即 fail——厂商访问收敛 `src/providers/`（红线 3）。

## 3. 目录结构导览（图谱 15 层）

- **L01 构建**：CMake 三件套+placeholder 遗迹，全 dlopen 策略定调处。
- **L02 类型与日志**：`uccl_types.h` 枚举+能力位图（与 NCCL 对齐禁重排）；`src/obs/` 日志。
- **L03 协议 v3**：`proto_v3.h/.cpp` 308B 身份帧+KV 帧编解码，线格式心脏。
- **L04 设备抽象**：`device_api.h/.cpp` 13 槽 vtable+注册表；`device_cuda_family.cpp` 前缀拼名四家；`device_null.cpp` 显式失败。
- **L05 PCIe 拓扑**：`pcie_topo.h/.cpp` 纯 sysfs+(bdf,gen,width,NUMA)+FNV-1a 摘要。
- **L06 原厂提供者**：`provider.h/.cpp` desc 表+dlopen 链+单例；`nccl_family.cpp` dlsym 填 op 表。
- **L07 KV 控制面**：`kvstore.h/.cpp` 帧化 TCP KV store；`bootstrap.h/.cpp` rank0 会合+域划分。
- **L08 RDMA 传输**：`ibv_transport.h/.cpp`（HCA 单例/LRU MR/QP/READ-pull）；`xchan.h/.cpp` 三信道。
- **L09 归并 kernel**：`merge_add.cu` 三栈同源单文件（clang/nvcc/hipcc/mxcc）。
- **L10 混合域集合**：`coll_mixed.cpp`（1035 行，核心创新）+`router.cpp` 三选一。
- **L11 comm 与 score-map**：`comm.h/.cpp` 全状态通信器+leader 链路；`score_map.h/.cpp`。
- **L12 三前缀门面**：`uccl.h`（12 op）+`nccl_compat`+`mccl_compat`，实现在 `src/api/`。
- **L13 诊断**：`uccl_info.cpp` 探测表；`vendor_probe.md` 六维矩阵+六条 ABI 陷阱。
- **L14 实验编排**：本地两门禁+`scripts/remote/` 真机编排（mixed/mixed4/tp_cross/vllm 等）。
- **L15 治理文档**：README / AGENTS / DECISIONS（D1-D27）/ FEATURES / PROGRESS。

`docs/`、`tests/` 为外围。

## 4. 核心链路：门面→comm 编排→provider 装载→xplane

混合域 `ucclAllReduce` 旅程（.14 天数 × .15 沐曦）：

**① 门面**：`ucclAllReduce`（uccl.h:52）；nccl/mccl 消费者走薄翻译到同一路径（mccl_compat.cpp 40 符号全委托）。nccl 门面另有两段：天数私有 `ixccl*`（nccl_compat.cpp:150-157，corex torch c10d 直调）与 NV torch 2.13 标准名补全（未实现显式拒绝）。

**② comm 编排**：uniqueId 端点（comm.h:67，128B 体嵌 magic/protoVer/host/port）；rank0 起 KV server（bootstrap.cpp:26），全员 `ucclBootstrapAllGather` 交换身份帧后按 providerId 划域。连接重试帽 6000×20ms=120s（bootstrap.cpp:29-35，曾帽 1000 被三栈 rank0 冷启动>10s 证伪上调）；rdy 双 barrier 防 rank0 先拆 server（D14，bootstrap.cpp:85-101）。leader 间建 `ucclXLink`（tcp 29700 族/mailbox/ibv+GD 多 QP）。

**③ provider 装载**：desc 表对应 nv/mx/ts/hg（provider.cpp:13-18，REVERSE-202611——天数 NCCL 零改名 fork、沐曦全改 mccl、海光 RCCL 保 nccl 前缀）。路径链 `UCCL_<NAME>_COMM_LIB > UCCL_ORIGIN_COMM_LIB > desc 列表`（provider.cpp:49-70）；`RTLD_DEEPBIND` 防原厂 PLT 串扰（provider.cpp:38-47，ASan 下条件去除）；runtime 先 `RTLD_GLOBAL` 满足 DT_NEEDED（provider.cpp:91-112）。`nccl_family.cpp` dlsym 填 26 op 槽：9 必需符号缺失点名失败、7 能力位按存在性定级。单例+refcnt（provider.cpp:114-137），释放常驻不卸载。

**④ 裁决+⑤ xplane**：`ucclCollRun`（comm.cpp:590-634）唯一分发点——单域经 `ucclPlanResolve` 判 PASSTHROUGH 后 switch 直透原厂指针（**单域零开销落点**）；混合域转交 `ucclMixedCollRun`，router 三选一：**host 主路径**（域内 Reduce→leader 全交换→mergeElems→域内 AllReduce-Sum 分发，规避天数 Broadcast 缺陷 D17）；**GD 快路**（writeGpu 显存直读+merge kernel 直写 recvbuff，D18/D22）；**2D RS-AG**（leader 中继，D24）。字节流走 xchan（xchan.cpp:21 XTcp/:139 XMbox/:244 XIbv），RDMA 用 READ-pull：发方 staged 奇偶半区+WRITE_WITH_IMM 通知、收方分块 RDMA_READ ≤4MiB/WR（D16——纯 WRITE-push 因国产 HCA "CQE 已到数据未全可见"被否决）。

## 5. 数据流与关键数据结构

**身份帧 308B**：proto_v3.h:10-42 定义、:43 `UCCL_IDENT_WIRE_SIZE=308`——M0 基础 230B+M1/M2 四次尾追（跨域素材/kernelOk/gdQps）仍同构，"只许尾追"铁律的活样本。解码 bounds-checked（proto_v3.h:50-58）。

**comm**：首字段 magic `0x5543434c31434f4d`（comm.h:28）防句柄混淆——nccl 门面原厂句柄回打靠它判别（nccl_compat.cpp:14-15）。成员含 `originComm`/`numDomains/myDomain/isLeader`/`xlinks`/`scratch/devStage`；释放收 GPU 暂存、provider refcnt 减不卸载。

**KV 帧**：8B 头，op∈S/G/V/E（proto_v3.h:60-68）；帧长不一致=`ucclProtoMismatch`（根治 kccl SSO 污染）。server poll 泵 `pollfd[1+64]` 50ms 上界（kvstore.cpp:112-119）；畸形帧=断连非崩溃。

**域划分与 score-map**：按 providerId 分组同厂商归一域、每域选 leader。score-map 现为极简两值（score_map.cpp），M1+ 拟扩展 `[coll][memtype]→msg_range` 接口不变（score_map.h）。**能力位图**：`UCCL_CAP_*` 十位（uccl_types.h:56-67，含海光 duNccl* 位）；五组枚举对齐 NCCL 可直 cast（红线 4）；扩展错误码 ≥100（uccl_types.h:21-26）；CollOp 尾追三 op 仅沐曦可透传（uccl_types.h:47-55）。

**GD 素材**：writeGpu 显存直接 MR 注册为 READ 源+12B {rkey,addr} 通知（xchan.cpp:282-316，D18）；`ucclGdChunkPlan` ≤4MiB/WR 切块轮转多 QP（D21/D25）。

## 6. 设计决策与取舍（DECISIONS D1-D27）

- **dlopen vs 编译链接（D7）**：无 SDK 本机出四栈通用产物；代价是 27 槽指针+判空纪律。ABI 陷阱沉淀 vendor_probe.md:43-52 六条（by-value uniqueId/PLT 串扰修 DEEPBIND/`int*` 出参/MACA flags 双变体/DT_NEEDED/DEEPBIND×ASan）。
- **leader 全交换 vs GPU-direct（D16-D26）**：host 路全 leader 互发再归并；GD 免拷贝但 all-or-nothing kernel 门禁+双槽通知（防 62 层连发覆写）；未过 L3 真机的路径显式 env 开关（D19，红线 8）。
- **演进红线**：AllReduce-Sum 分发规避四栈 Broadcast 缺陷（D17）；RS 口径 a.count=recvcount（D23）；2D 仅 K≥2（K=1 恒劣，router.cpp:34）。
- **枚举对齐（红线 4）**：DT/OP 静态 cast 直译承载 drop-in，重排即错解。
- **版本诚实（D10/D12）**：`ncclGetVersion` 透传原厂值；版本号十进制打包（位打包首版被测试抓出）。
- **治理（红线 10）**：FEATURES 三元组状态只由验证命令 exit code 授权。

## 7. 新人上手路径（tour 提炼 7 步）

1. 读 README→DECISIONS D1-D27→AGENTS 13 红线建坐标。
2. 跑 `bash scripts/ci-local.sh` 全绿（L2 用 fake 原厂库闭环，无 GPU 可跑）。
3. 底座：`uccl_types.h`→`proto_v3.h`（帧逐字段）→`kvstore.cpp:112-119`+`bootstrap.cpp`；对照 `tests/l1/t_proto_v3.cpp`。
4. 门面→core：`uccl_api.cpp`→`comm.cpp:590-634`→`score_map.cpp`，答出"单域为何零开销"。
5. provider/device：`provider.cpp:13-70`+`nccl_family.cpp`→`device_cuda_family.cpp:37-63`；跑 `uccl_info` 读 `vendor_probe.md`。
6. 核心创新：`xchan.cpp`→`ibv_transport.cpp`（MR LRU :84/QP/READ-pull）→`coll_mixed.cpp`→`router.cpp`；配 `mixed_run.cpp`+`mixed.sh`。
7. 真机纪律：红线 11-12（点头/占用预检/空闲卡/端口）+退出清洁五条件更新 PROGRESS（红线 13）。

## 8. 常见坑与勘误（源码核实钉版）

1. **身份帧 308B 非 230B**：proto_v3.h:9 注释"230 字节"是 M0 基础段陈旧值，权威为 proto_v3.h:43 `UCCL_IDENT_WIRE_SIZE=308`。认常量不认注释。
2. **coll_mixed.cpp:874 判据写反已修（30cd98a，图谱基线即含）**：host 版 Reduce leader 侧 `io.syncUser(a.stream)` 曾误写 `!= ucclSystemError`——成功反报错、失败反放行；同构 L694/L823 均 `!= ucclSuccess`；explain 精读发现+t_mixed 红绿验证（修前 rk0 RD r=2，修后 7 test 0 fail）。
3. **D1-D27 在 DECISIONS.md 非 README**：真机依据与否决方案查 DECISIONS.md:7-33。
4. **README 三处「沤曦」错字**：README.md:3/:41/:95 "沤曦"应为"沐曦"（字节级 e6b2a4≠他处 e6b290）。
5. **nccl 版本码口径冲突**：nccl_compat.h:20 `NCCL_VERSION_CODE=(2,28,0)`=22800，与头注 :2/D10"冻结 2.28.9"及 D12 口径 22809 矛盾——以 :20-23 宏为准；运行时透传原厂值不受影响。
6. **placeholder.cpp 死文件**：不在 add_library 20 文件列表。
7. **router 定标两口径**：router.cpp:18-21 代码 `kGd={0.080,8.32}`，头注"7.86"是 path3 早期值——以代码为准。
8. **bootstrap 重试口径**：bootstrap.cpp:35 注释"6000×10ms"为历史，现行 :29-33 是 20ms/次×帽 6000=120s。
9. **远端两坑**：.14 防火墙只放钉死端口（29521 被 DROP→connect 永挂，mixed4.sh）；corex torch by-name dlopen 使 LD_PRELOAD **假接管**，真接管须文件替换+patchelf+preload 三件套（tp_cross.sh）。
10. **开跑卫生**：新一轮前 pkill 残留 mixed_run+轮询 29520 释放——慢退 KV server 打死新 bind（mixed.sh）。

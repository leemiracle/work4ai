---
line: kccl
line_root: /usr-data/data2/kylin/kccl
status: 进行中
updated: 2026-12-09
sources: [README.md, FEATURES.md, PROGRESS.md]
---
# 经验卡 · gloo 封装多厂商混合域集合通信库：三门面＋真机测试矩阵长跑（kccl，进行中）

> 读法：结论后挂「线内锚」〔文件:L行〕（相对 line_root）；数字照台账原文；节点用别名（.13/.14/.15/.11/.18/.12），内网地址不写。glm-5.3 工人提炼，主会话逐锚回源抽验。

## 1. 目标与约束

- 目标＝麒麟 Kylin 上统一多厂商集合通信：在 gloo（IB/TCP）之上封装接口，同库导出 `nccl*`（NVIDIA/天数）与 `mccl*`（沐曦）两套 API〔README.md:L3-10〕；跨厂商按厂商分组，组内原厂、组间 gloo 转发〔README.md:L12-13〕；WP-21 加第三门面 `ixccl*`（36 符号）接管天数 torch 栈〔README.md:L15-26〕。
- 覆盖天数 CoreX／沐曦 MetaX／NVIDIA／海光四栈混合域〔FEATURES.md:L38, L42〕。
- 约束：Kylin V10 gcc 7.3 须可编（C++17 显式化）〔FEATURES.md:L39〕；CMake 3.18（gloo 要求）可降 3.16 已验证〔README.md:L74-75〕；共享集群跑批纪律（.11 NV 单卡锁 GPU7）〔PROGRESS.md:L26〕。
- 方法论约束：FEATURES 三元组门禁——状态只能由验证命令 exit code 授权转移〔FEATURES.md:L3-4〕。

## 2. 模型与引擎（用了什么、为什么）

- 库本体＝gloo 封装＋dlopen 动态加载原厂库（nvwrap/mxwrap），原厂库不动〔README.md:L9-10〕；单卡 reduce 用自带 `nvthrust.cu` kernel，rendezvous 用 NetStore（TCP KV）〔README.md:L52-55〕。
- 原厂栈：天数 ixccl 2.28.9（corex-5.0.0，clang -x ivcore）／沐曦 MCCL 2.30.4（MACA 3.9.1，mxcc）〔PROGRESS.md:L341-343〕；NV NCCL 2.23.4（.11 nvcc 12.4）〔PROGRESS.md:L26〕；新算子需 2.28+，NV 缺席即 SKIPPED 绝不假成功〔README.md:L230-231〕。
- 上层：PyTorch DDP/TP（LD_PRELOAD 抢占）与 vLLM（GLM-4-9B TP4 文件级接管，libkccl 进 /proc maps）〔FEATURES.md:L19-20〕；torch 2.9/2.10 语义对齐〔FEATURES.md:L45-46, L49〕；跨厂商推理 Qwen3-8B PP/TP〔FEATURES.md:L48〕。
- 流程＝4 fixer 子代理＋主会话六波编码〔PROGRESS.md:L9〕＋understand 图谱全链（2026-10-28 ✅）〔PROGRESS.md:L213〕。

## 3. 关键决策

1. 门面＋dlopen 而非改上游源码：原厂库不动，kccl 只做转发与混合域编排（被否方案台账未说明）〔README.md:L5-10〕。
2. 按 `KCCL_GPU_TYPE` 分组：group_num=1 透传原厂、=2 组内原厂＋组间 gloo、=3 走 G3 路径〔README.md:L64-68〕。
3. 测试基座仿 uccl/nccl-tests：minitest 单头框架＋FEATURES 三元组门禁〔FEATURES.md:L3-4, PROGRESS.md:L13〕。
4. 原厂缺陷不计败：XFAIL/XPASS 三级账（waiver 登记/激活门/显面）收编 fp64 原厂族〔FEATURES.md:L35〕。
5. torch 接管双路：LD_PRELOAD 符号抢占＋文件级 ixccl 门面（36 trampoline 复用守卫与分组逻辑）〔FEATURES.md:L19, README.md:L23-26〕。
6. 会合键 opt-in 改 init 序号（`KCCL_COMM_GEN_BY_SEQ`）：vLLM 双 PG 两端 commId 不同、FNV 哈希命名空间永不会合〔FEATURES.md:L47〕。
7. 多 comm 拆旧建新前先集结 barrier：torch 2.10 惰性 per-op comm 创建令第二次 init 中途触发，无同步拆除唯一 gloo ctx 会双端 300s 互等双亡〔FEATURES.md:L49〕。

## 4. 结果与证据

- 2026-11-10 矩阵：.13 沐曦 suite 980/980 全绿、AR busbw 51.4 GB/s；.14 天数 931-946 PASS（余 FAIL 100% fp64 族）、AR busbw 17.7 GB/s〔README.md:L241-242〕。
- 2026-11-12 全量：.13 沐曦 1183/1183 全绿、.14 天数 1053 全绿（余 49=fp64 原厂族）、mixed 4+4 绿、hypercube 双栈 12/12、symem 15/3/1 与 16/2/1〔PROGRESS.md:L22-24〕。
- 逐位对拍：compare_origin 双臂 240 cases 全部逐位一致＝门面 vs 直连原厂 MCCL 2.30.4 数值零差异铁证〔FEATURES.md:L21〕；模型动物园 DDP 对拍 8/8 四家族 loss 全降、param_sha16 双臂逐位一致〔FEATURES.md:L24〕。
- vLLM 三 arm（3 轮口径）：native 4.83/38.2 tok/s、kccl-preload 4.9/37.2、kcclfile 6.0/46.7（+24%/+22%，方向 3/3 轮一致但幅度波动，单轮 +60% 为暖态极值勿引用）〔FEATURES.md:L27〕。
- 验收基线 @718d13b（tag `accept-20261201`）：RFP 5.4.1 PASS 4/4、三端复验七项 PASS〔FEATURES.md:L44〕。
- torch 级跨厂商推理（12-03）：PP 三对正确性通过，η′＝海光×沐曦 95%／天数×沐曦 87%／海光×天数 37%，TP 对照 62%/70%〔FEATURES.md:L48〕。
- WP-24/25（12-02 @ddb1f5b）：TS×MX 与 HG×MX 四臂 gather 全 OK err=0（718d13b 同算子 NCCL Error 5 死）〔FEATURES.md:L45-46〕。

## 5. 坑与教训

- 天数原厂 ixccl 2.28.9 fp64 全族缺陷：AR 位污染（15.0→低 32 位垃圾）、Reduce recvbuff 未写、RS 同族——fp32 与沐曦 fp64 全对，需报障〔README.md:L247-249〕。
- CoreX peermem RDMA 写→SM 读一致性缺陷：fp16/bf16 确定性错值仅天数侧 2 字节 dtype；cudaMemcpy（DMA 视图）对、thrust 内核（SM 视图）错；防护＝<4B dtype 自动降级 host staging〔PROGRESS.md:L363-371〕。
- hypercube 0/12 侦破链：假说逐一排除→mini_p2p 二分→真凶＝own block 拷槽 0 而发送槽=rank；symem 87.5% 假错＝want 漏乘 nranks（精确 7/8）〔PROGRESS.md:L30-31〕。
- f2h 生产 bug：nvthrust.cu 溢出阈值孤字错位 0x47FFF000→0x477FF000，[65536.5,131040) 有限 float 曾成 NaN 位型——t_unit 位级对拍首跑抓出〔PROGRESS.md:L33, FEATURES.md:L11〕。
- compare_origin 终判翻案：RTLD_DEEPBIND 嫌疑错判，真凶＝parseEnv strtok 写穿 .rodata（gdb 实锤）〔FEATURES.md:L21〕。
- ivcore `__CUDACC__` 定义为空致上游 `#if` 语法炸——全树 21 文件补 `defined()`〔PROGRESS.md:L37〕；单文件 rsync 漏改动（.13 曾缺 symem 符号）——部署必须全量 rsync〔PROGRESS.md:L41〕。
- 远端三坑：节点 13 无 python3；ssh 须 `-f` 否则被远端后台进程拖挂；远端脚本落文件再执行勿内联〔PROGRESS.md:L379-391〕。
- gloo 大消息竞态：out-of-place AR→AllGather 抛 `ibverbs Read timeout`（fd_cache 换代销毁旧 buffer 时对端 read 在途）；IoException 穿出直接 terminate 全进程〔PROGRESS.md:L396-402〕。
- 单机 4 卡＝CROSS_UID_FILE＋KCCL_COMM_ID 双设缺一不可〔README.md:L234-235〕。

## 6. 可复用资产

- `test/` 五件套：kccl_suite／kccl_api／kccl_hypercube／kccl_perf＋run_matrix.sh 跑批驱动〔README.md:L213-219〕。
- `FEATURES.md` 三元组门禁账（特性/验证命令/状态）——仿 uccl 可移植〔FEATURES.md:L3-4〕。
- `test/check_symbols.sh` 声明⟺导出对账（nccl 44／mccl 50／ixccl 36）〔FEATURES.md:L34, L38-39〕。
- `test/ci-local.sh` host CI（fake 四变体＋nm 契约＋ctypes 冒烟）〔FEATURES.md:L23〕。
- `test/hetero_infer/` 跨厂商 PP/TP 推理驱动＋η′ 汇总〔FEATURES.md:L48〕。
- `docs/` 20 件＋证据仓 `kccl-accept-20261130/`（tag accept-20261201）〔FEATURES.md:L44〕；定责复现三件 fp64_repro/ts_symem_repro/mini_p2p〔PROGRESS.md:L18〕。

## 7. 未决与边界

- 状态＝进行中：最新 WP-28 12-03 真机 passing〔FEATURES.md:L49〕，未见收官行（PROGRESS 止 11-26、FEATURES/README 12-03）。
- device API blocked：DevCommCreate 运行时死锁、GIN/CFT/multimem 物理阻断、NV 2.23.4 符号缺席〔FEATURES.md:L32〕。
- pending：mccl Ext 运行首验（.15 vLLM 占 56GB 显存分不出队列块）〔FEATURES.md:L36〕；tp_cross 需 torch_maca 先探测〔FEATURES.md:L26〕；threshold_scan 待真机授权〔FEATURES.md:L22〕。
- kcclfile 领先归因未裁决（页缓存/时序/通信差异三解释在案）〔FEATURES.md:L27〕。
- 台账自矛盾两处：①simmix 11-25「五配置三零」实为 simmix31 五种环境变体、写成三配置齐过属超报——采信 11-30 勘误〔FEATURES.md:L38〕；②.13 probe ABSENT 与 symem 15 pass 矛盾待查〔PROGRESS.md:L25〕。
- 跨线勘误（2026-12-09 主会话补）：§4 的 vLLM 接管「+24%/+22%」经国产异构推理研究线 Q-H4 终判为测量伪影主导、**不可作结构性增益引用**（剔除暖态轮后残余 +5~9% 且含 0）——出处见经验卡 `exp-hetero-inference` §5 与该线 REPORT 的勘误行。

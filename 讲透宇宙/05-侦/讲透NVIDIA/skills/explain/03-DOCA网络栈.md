# 03 DOCA 网络栈：BlueField/DPU 的 60 技能编程面

## 角色定位

DOCA 族 60 技能（图谱 L06）是 BlueField DPU 与 ConnectX NIC 的全编程面，README 的 DOCA 行一口气列完全部 60 个链接并定义使命："Teach AI agents to use the NVIDIA DOCA SDK on BlueField DPUs and ConnectX NICs — setup, libraries, services, tools, deployment, and debugging"（`README.md:141`）。这是仓库里最"系统编程"的族：教 agent 写 C、调硬件队列、编程 DPA 主核。

## 内部结构

三层组成（README 行序即证）：**部署/环境 13 个**——doca-setup 起步（`skills/doca-setup/SKILL.md:4`）、bare-metal/bf3/bf4/container 四种部署、upgrade/version/debug/hardware-safety/programming-guide/structured-tools-contract/public-knowledge-map（`skills/doca-public-knowledge-map/SKILL.md:4`）；**数据面库 30 个**——doca-flow 主数据面（match/action pipe）、doca-dpa（DPA 主核）、doca-gpunetio（GPU 直连 NIC，`skills/doca-gpunetio/SKILL.md:4`）、doca-rdma/verbs（`skills/doca-rdma/SKILL.md:4`）/comch/dma/eth/sha/compress/erasure-coding/aes-gcm/argp/devemu/gpi/rmax/sta/urom 等；**服务/工具 17 个**——PCC 拥塞控制（`skills/doca-pcc/SKILL.md:4`）、telemetry 三件（`skills/doca-telemetry/SKILL.md:4`）、firefly 时间同步、flow-perf/flow-tune/flow-grpc-server、bench 两件等。

`doca-flow` 的技能契约最硬：第一节就是"Non-negotiable: the deliverable uses DOCA Flow, not kernel tc/iptables"（`skills/doca-flow/SKILL.md:25`），第二条地规"verify every API name against the installed header"（:67），还有明确的拒绝条款"When to refuse (push back before writing code)"（:102）——技能会主动顶回不当需求。`doca-dpa` 覆盖 DPACC 镜像编译、doca_dpa Core context、DPA 线程创建、kernel_launch_update_*、completion 排空、cap 探测、comm vs verbs 组件选型（`skills/doca-dpa/SKILL.md:4-16`）。

## 外部连接

`doca-public-knowledge-map` 是族内的"外部文档定位器"：在拿不到源码树时帮 agent 找到 docs.nvidia.com 的权威页——DPU 文档不随仓走，这个技能就是官方外部知识索引。`doca-gpunetio` 把 CUDA kernel 直接接到 NIC 队列，是 DOCA 与 CUDA 世界的正交交点；doca-dpdk-bridge 打通 DPDK 生态。doca-flow 的路由排除条款把 plain DPDK rte_flow、kernel TC、OVS、BFB bring-up 都踢去别处（`skills/doca-flow/SKILL.md:15-19` 附近）——边界即接口。

## 数据流

典型开发流：doca-setup 建环境 → public-knowledge-map 定位权威文档 → 按需加载库技能（flow/dpa/rdma/…）→ 写代码时对安装头文件核 API 名 → doca-telemetry 三件做可观测出口。技能间有明确 Loading order 节（如 `skills/doca-dpa/SKILL.md:306`、`skills/doca-gpunetio/SKILL.md:234`）声明加载次序与依赖，Related skills 节（:329）声明同族关联——图谱 347 条同族 related 边里 DOCA 贡献了最大份额之一。

## 设计决策

①**可拒绝性**：DOCA 技能普遍带"when to refuse"节，承认 agent 会被要求做不该做的事（如用户想要 tc 方案却装作 DOCA）——比盲目顺从更安全的技能伦理；②**What it deliberately does not ship**（`skills/doca-dpa/SKILL.md:270`）：显式声明不提供的内容，防止 agent 幻觉补齐；③**Example questions this skill answers well**（:51）放在最前，用问答面定义触发边界——描述驱动发现的工程化；④**版本-发布配对**：doca-flow 要求"match the Flow version to the installed DOCA release"（`skills/doca-flow/SKILL.md:13-14` 附近），DPU 世界版本错配即崩溃，技能把版本核验写进契约。

## 新人提示

60 技能不要线性读：先 setup + public-knowledge-map 建坐标系，再按你的数据面选主库技能（flow 或 dpa 或 gpunetio），其余当字典。doca-* 技能的结构（Audience/When to load/What provides/Not ship/Loading order）是全仓最严谨的 SKILL 模板，写自己技能时值得抄。图谱 L06 的 120 文件=60×2（SKILL+BENCHMARK），references/ 全在白名单外，深度 API 细节须回仓。

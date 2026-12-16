# 05 Jetson 边缘 + Holoscan 实时：从烧写到微秒级管线

## 角色定位

两条硬件贴身线：L09 Jetson 38 技能管**边缘设备全生命周期**（BSP 定制/镜像/烧写/服务化），L10 实时视觉 17 技能管**低延迟感知平台**（Holoscan SDK 9 + HoloHub 3 + Isaac 1 + HSB Sensor Bridge 7）。它们与数据中心线的本质差别：操作对象是拿在手里的 DUT 与 FPGA 开发套件，技能要处理 RCM 模式、载板派生、SystemVerilog 这类物理世界细节。

## 内部结构

Jetson 线是全仓流程最长的链：`jetson-quick-start` 用"one core click-to-select setup questionnaire"收敛需求再派发（`skills/jetson-quick-start/SKILL.md:3-4`）→ `jetson-set-target` 切目标平台 YAML 指针（`skills/jetson-set-target/SKILL.md:3`）→ download-bsp/init-image/promote/validate 镜像四步链 → `jetson-flash-image` 经 flash.sh/l4t_initrd_flash.sh 烧进 RCM 模式 DUT（`skills/jetson-flash-image/SKILL.md:3`）。硬件定制面：jetson-customize-* 九件（camera/clocks/fan/mgbe/nvpmodel/pcie/pinmux/uphy/usb，例 `skills/jetson-customize-nvpmodel/SKILL.md:3-4`）+ jetson-derive-carrier 载板派生。服务面：`jetson-llm-serve` 在 Thor/Orin JP7.2+ 拉上游 vLLM/SGLang、老 Orin 用 NVIDIA-AI-IOT 分支（`skills/jetson-llm-serve/SKILL.md:3`）、`jetson-speculative-decoding` EAGLE-3 治 TPOT 瓶颈（`skills/jetson-speculative-decoding/SKILL.md:3`）、`jetson-memory-audit` 量 DRAM/NvMap（`skills/jetson-memory-audit/SKILL.md:3`）、视频编解码五件套（video-setup/capability/pipeline/recipe/benchmark）。

Holoscan 侧：`holoscan-setup` 评估主机兼容性并委派安装方式（`skills/holoscan-setup/SKILL.md:3`），五种 install 技能（conda/container/debian/source/wheel，ls 实测）构成"安装六式"；`holohub-app-lifecycle` 用 ./holohub 走完 scaffold-build-run-test（`skills/holohub-app-lifecycle/SKILL.md:3`）；`isaac-mission-control-showcase` 以 Isaac Sim GUI 驱动端到端任务（`skills/isaac-mission-control-showcase/SKILL.md:3`）。HSB 线最特别：`hsb-setup` 建环境（`skills/hsb-setup/SKILL.md:3`）、hsb-flash 烧 FPGA、hsb-app/hsb-test 跑例与测试，再加 SystemVerilog IP 三件——`hsb-ip-def` 生成/校验 HOLOLINK_def.svh 宏（`skills/hsb-ip-def/SKILL.md:3`）、`hsb-ip-packetizer` 选 Sensor RX packetizer 字段（`skills/hsb-ip-packetizer/SKILL.md:3`）、`hsb-ip-create-top` 生成顶层（langs: systemverilog，NOTES-DIGEST 批 18）。

## 外部连接

Jetson 技能大量对接外部基础设施：flash 工具链（flash.sh 来自 Linux_for_Tegra 源树，`skills/jetson-flash-image/SKILL.md:3`）、vLLM/SGLang 上游、Video Codec SDK。hsb-ip-def 自带捆绑 Python 脚本（scripts/ 下 generate_def.py/validate_def.py/compare_defs.py 等，仓内 ls 实测）——捆绑脚本与 references/（advanced-macros/archetypes/macro-reference/validation-rules 等八篇）构成技能的完整工具箱，但都在图谱白名单外。Isaac showcase 手工 staged 于 manual-components.yml（源仓私有）。

## 数据流

设备流：问卷 → 目标锁定 → BSP 下载 → 镜像 init/promote/validate → RCM 烧写 → customize 定制 → 服务部署（LLM/视频）→ diagnostic 打包诊断。实时流：holoscan-setup 评估 → install 五式之一 → holohub 生命周期开发 → （HSB 用户）setup→flash→app→test→IP 定制三件。两条流在"平台验证"处汇合：jetson video 五件套的验收逻辑与 Holoscan 的 flow benchmarking 同属"证明延迟达标"。

## 设计决策

①**问卷而非命令**：jetson-quick-start 用点选问卷防 agent 在 38 技能里乱撞，收敛后再派发——路由纪律与 nvidia-skill-finder 同构；②**目标指针状态机**：set-target 把"当前刷哪台设备"变成显式 YAML 指针，customize/build/flash 全部消费它，防错机；③**IP 知识三件拆分**：HSB 把 def/packetizer/top 三个关注点拆成三技能并互相声明排除条款（"Do not use for FPGA_top.sv wrappers or packetizer-only derivation"，`skills/hsb-ip-def/SKILL.md:3`）——硬件线也能做窄技能；④** langs 声明非主流语言**：hsb-ip 两技能 frontmatter 声明 systemverilog，评测与扫描器据此适配。

## 新人提示

Jetson 线按链走别跳步（quick-start→set-target→…→flash），烧写是不可逆副作用，launch 门思维在这里同样适用。hsb-flash 是 12 个非 PASS 技能之一（FAIL：Tier 2 抓出 references/phase-details.md 六段重复内容的 HIGH DUPLICATE，`skills/hsb-flash/BENCHMARK.md:82-95`），但它的 codex 侧 Effectiveness +69pp（:55-61）——引用前人工复核指的是修文档重复，不是能力不行。Holoscan 六式按 host 情况选，别默认 container。

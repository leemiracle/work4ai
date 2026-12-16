# 05 · 验证器双形态：operator-validator 链式 init 与 dra-validation 结构性验证

## 角色定位

validator 是 GPU Operator 的"健康证明"执行器——operator 对自己部署成果的自检，仓库里两代形态、两种验证哲学并存。老线（ClusterPolicy）：`nvidia-operator-validator` DaemonSet（assets/state-operator-validation/0500_daemonset.yaml:4），driver → nvidia-fs → gdrcopy → toolkit → cuda → plugin 六个 init 容器按序各跑一次 nvidia-validator 二进制，主容器只 echo 后睡死（:126-130）——init 全过主容器才起，DaemonSet Ready 即全链通过。新线（GPUCluster/DRA）：`nvidia-dra-validator`（manifests/state-dra-validation/0500_daemonset.yaml:18），验证语义彻底重构——**镜像入口被 sh -c 覆盖，一行 nvidia-validator 代码都不跑**（README 勘误 6）：init 容器只跑 `nvidia-smi -L`（:98-102），主容器同样 echo 睡循环（:112-115）。验证从"命令式检查"变成"结构性证明"：pod 能被调度 + CDI 注入成功 + 枚举出 GPU，即整条 DRA 链健康。

贯穿两代的事实：validator 与 operator 是**同一个镜像**。docker/Dockerfile:126 打入 nvidia-validator 二进制、:127 vectorAdd 样例、:133 validator/manifests 工作负载模板，而 ENTRYPOINT 是 /usr/bin/gpu-operator（:145）——每个 validator 容器都必须 sh -c 覆盖式启动（老线 assets 0500:31-32 `args: ["nvidia-validator"]`，新线 manifests 0500:98-100）；values.yaml:66-68 的 validator.image 默认就是 gpu-operator。

## 内部结构

二进制侧按 COMPONENT env 分发：validateComponent 的 switch（cmd/nvidia-validator/main.go:542-656）覆盖 13 个合法组件（isValidComponent :448-479：driver/toolkit/cuda/metrics/plugin/mofed/vfio-pci/vgpu-*/cc-manager/nvidia-fs/gdrcopy/peermem 系）。组件体系由 main.go:56-60 的 Component 接口收口（validate/createStatusFile/deleteStatusFile 三方法），12 个类型各自实现 validate()（Driver :875 到 VGPUDevices :1886，中间含 NvidiaFs/GDRCopy/NvidiaPeermem/Toolkit/Plugin/MOFED/CUDA/VfioPCI/VGPUManager/CCManager）；第 13 个 metrics 不走 pass/fail 的 validate()，而是起常驻 exporter 的 run()（:608-616）——图谱 implements 边把它一并计入 13 条属结构近似。start()（:521-540）先清空重建输出目录（默认 /run/nvidia/validations，:149）；组件通过即由 createStatusFile（:989）写 `<component>-ready`。

Driver.validate（:875-908）三段：validateHostDriver 探测宿主预装驱动（:806-809 命中即免容器检查）；否则 assertDriverContainerReady（:688-697）stat .driver-ctr-ready；驱动归 operator 管时再 validateAdditionalDriverComponents（:837-873）：把 ready 文件当 YAML 解析出 GDRCOPY_ENABLED 等三开关、递归补验子组件——子组件验证朴素到极致，三段 lsmod grep（nvidia_fs :1032、gdrdrv :1064、nvidia_peermem :1096）。最后 createDevCharSymlinks 建 /dev/char 符号链接，失败报 issue #430 诊断文案（:888-905）；createStatusFile（:910-921）往 ready 文件写 IS_HOST_DRIVER/NVIDIA_DRIVER_ROOT 等五键，mig-manager 等 entrypoint 直接 source 它（04 篇）。Toolkit.validate（:1104-1131）最巧：裸跑无参 `nvidia-smi`——镜像里本没有这个二进制，能执行成功即证明 toolkit 注入（NVIDIA_VISIBLE_DEVICES=all，assets 0500:64-65）正确。Plugin.validate（:1132-1173）验设备插件广告：validateGPUResource（:1407-1427）轮询 node.Status.Capacity 找 nvidia.com/mig-/nvidia.com/gpu 前缀资源（:1388-1405），WITH_WORKLOAD=true 才起真实负载。CUDA.validate（:1481-1518）同门控，runWorkload（:1524-1597）从 /opt/validator/manifests 装模板（常量 :207-210），镜像等参数从 env 读、owner reference 抄 validator DaemonSet（:1560）、NodeName 钉本节点（:1564）。

## 外部连接

老线接线在 TransformValidator（controllers/object_controls.go:2316）：按组件表（:2332-2339）逐个换镜像注 env，device-plugin 未启用时摘掉 plugin-validation init 容器（:2467-2470）；cuda/plugin 组件额外拿 ValidatorImage 等四 env，runWorkload 镜像来源即此。落点由 gpu.deploy.operator-validator 标签门控（assets 0500:20-21），而 state-operator-validation 无条件部署（state_manager.go:1042-1043）。

新线接线在 internal/state/dra_validation.go:28-51：isEnabled 恒真（:43-45 注释：validator claim 的设备由恒部署的 gpus 能力分配）；镜像无 per-CR override，只认 VALIDATOR_IMAGE env（internal/state/dra_driver.go:37-39 注释明言这是"携带验证器的 gpu-operator 镜像"）。前置条件是 GPUCluster 控制器打的 admin-access 命名空间标签（controllers/gpucluster_controller.go:192-206，02 篇）。另一条易漏连接：dra-validator pod 模板带 `app: nvidia-operator-validator` 标签（manifests 0500:46）——注释（:1-5）说明它是升级状态机（k8s-operator-libs ClusterUpgradeStateManager，controllers/upgrade_controller.go:37-39 引入）验证门的选择器：驱动重装后 pod 回 Ready 即节点恢复。

## 数据流

老线验证流：init 链顺序执行 → 组件写 ready 文件 → 主容器 echo → DaemonSet Ready。/run/nvidia/validations 是 hostPath Bidirectional 挂载（assets 0500:141-145），其他 operand 的 entrypoint 在同路径等 ready 文件（04 篇）——状态文件是跨 operand 的就绪协议；preStop 删全部 *-ready（:133-136）保证销毁即作废。真实 GPU 负载走独立 Pod：CUDA 模板带 CDI 注解 nvidia.cdi.k8s.io/container.cuda-validation（validator/manifests/cuda-workload-validation.yaml:5）跑 vectorAdd（:22）；plugin 模板把 GPU limit 留占位符由二进制填（plugin-workload-validation.yaml:25）。

新线验证流三步（manifests 0500:7-14 头注释自述）：①隐式调度门——pod 携带 ResourceClaim（:89-91）请求 gpu.nvidia.com 设备，adminAccess 非独占分配（0400_resourceclaimtemplate.yaml:20-25 的 exactly 块：ExactCount 1 + adminAccess true；:1-9 注释：不预留不减 allocatable——可调度 ⟺ DRA driver 存活且在发布设备）；②init 容器跑 `nvidia-smi -L`（:98-102）——nvidia-smi 不是镜像自带而是 gpu.nvidia.com CDI 注入（:101 注释），能枚举出 claimed GPU 即"分配+注入+驱动"三点全通；③主容器 echo 持 Ready（:112-115），此即 device-plugin 验证的 DRA 等价物。驱动重载时 k8s-driver-manager 改 gpu.deploy.dra-validator 标签暂停/重验（:61-64 注释）；vfio-passthrough 节点 claim 不可满足、pod 恒 Pending 属设计内（:71-82）。

## 设计决策

三个取舍。**结构性验证替代命令式验证**：老线每层都"伸手摸"（lsmod/裸 nvidia-smi/vectorAdd/资源计数），新线把探测折叠进 K8s 原语——Pending 即失败、Running 即通过、"nvidia-smi 由 CDI 注入"本身就是被验证对象；代价是诊断粒度变粗，只能从 Pending 事件反推。**adminAccess 的爆炸半径控制**：claim 用 ExactCount:1 而非 All、非独占（0400:4-6 注释），验证器永不占死生产 GPU；命名空间标签门随 DRAAdminAccess feature gate 走（0400:8-9），权限面收在 operator 命名空间。**e2e 验证强度反而最弱**（勘误 9）：tests/e2e/helpers/workload.go:108-121 的 VerifyGPUAccess 只查 pod 日志含 "NVIDIA" 或 "GPU" 字样即判过，TODO（:109）自认应 exec nvidia-smi——产品链验证已是调度语义，测试链还停在字符串匹配。

## 新人提示

- 看 validator 日志必须逐 init 容器（老线 `-c driver-validation`/新线 `-c gpu-validation`）；主容器日志只有一句 echo，无诊断信息。
- cuda/plugin 验证 Pod 用 generateName 落在 operator 命名空间，卡 Created 先查 CDI 注解与 toolkit ready 文件。
- dra-validator Pending 排查顺序：ResourceClaim 事件 → DeviceClass gpu.nvidia.com → 命名空间 admin-access 标签 → DRA driver DaemonSet，四层全通才调度。
- WITH_WORKLOAD 默认 false（assets 0500:108-109）：生产只验资源计数，不起真负载。
- validator 镜像=operator 镜像：升级 operator 会连带滚动全部验证器，排镜像问题别只盯着 operator deployment。

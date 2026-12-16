# 04 · MIG 管理、GPU 特性发现与设备插件：三 operand 供给线

## 角色定位

ClusterPolicy 老线里，device-plugin、gpu-feature-discovery、mig-manager 三个 operand 构成"GPU 供给线"：device-plugin 把 GPU 以扩展资源广告给 kubelet，GFD 给节点打 GPU 特性标签，mig-manager 负责硬件级 MIG 切分。三者的共同骨架：都由 controllers/object_controls.go:741-749 的变换注册表按 DaemonSet 名分发（"nvidia-device-plugin-daemonset"→TransformDevicePlugin、"gpu-feature-discovery"→TransformGPUDiscoveryPlugin、"nvidia-mig-manager"→TransformMIGManager），都带 toolkit-validation init 容器等待容器栈就绪（assets/state-device-plugin/0500_daemonset.yaml:29-31：`until [ -f /run/nvidia/validations/toolkit-ready ] && { grep -q '^nvidia ' /proc/modules || [ -e /dev/dxg ]; }`——Windows dxg 路径也在内），都落在 gpu.deploy.* 标签选中的节点上（state_manager.go:82、:103）。

## 内部结构

**设备插件**（assets/state-device-plugin/）的独有机制是 config-manager 双容器：init 容器 ONESHOT=true 按节点标签 `nvidia.com/device-plugin.config` 从 /available-configs 选文件写到 /config/config.yaml（0500:39-63），sidecar ONESHOT=false 持续 watch 标签变化并 SIGHUP（SIGNAL=1）主进程热重载（0500:107-137 一带，PROCESS_TO_SIGNAL=nvidia-device-plugin）。主容器默认值钉在清单里：PASS_DEVICE_SPECS=true、DEVICE_LIST_STRATEGY=envvar、DEVICE_ID_STRATEGY=uuid（:73-80）。entrypoint 脚本（0400_configmap.yaml）先等 driver-ready 文件并 source 其 env（:6-10），再按 lsmod 探测 gdrdrv/nvidia_fs 动态补 GDRCOPY_ENABLED/GDS_ENABLED/MOFED_ENABLED 特性开关（:12-27）——硬件能力自发现下沉到 shell。

**GFD**（assets/gpu-feature-discovery/0500_daemonset.yaml）:每 60s 扫描（GFD_SLEEP_INTERVAL，:64-65），输出不直接打标签而是写 hostPath /etc/kubernetes/node-feature-discovery/features.d（:87-88、:123-126）——借 NFD 的 feature file 通道发布标签；OpenShift 上则显式关掉 NodeFeature API（object_controls.go:953-955 注释：等 OCP 的 NFD 支持）。TransformGPUDiscoveryPlugin（:912）与 TransformDevicePlugin（:1539）尾部都会调 applyMIGConfiguration（:971、:2795-2806）：strategy 空时只设 NVIDIA_MIG_MONITOR_DEVICES=all，非空时注入 MIG_STRATEGY env——none/single/mixed 三值（api/nvidia/v1/clusterpolicy_types.go:1996-2001）。

**mig-manager**（assets/state-mig-manager/）是最重的一个：hostPID（0600:25）+ 三个 ConfigMap。default-mig-parted-config（0400_configmap.yaml）内置按卡型命名的 nvidia-mig-parted 配置（all-1g.5gb 七份、all-2g.10gb 三份……）；default-gpu-clients（0410_configmap.yaml）列出 MIG 重配前要停的宿主 systemd 服务（nvsm*/dcgm/nv_peer_mem）；entrypoint（0420_configmap.yaml:6-14）等 driver-ready、source env、由 IS_HOST_DRIVER 推导 WITH_SHUTDOWN_HOST_GPU_CLIENTS。TransformMIGManager（object_controls.go:2029）有个隐蔽默认值处理：用户没给自定义 ConfigMap 时把 config.yaml 重映射成 config-default.yaml（:2064-2076），让 mig-manager 能区分"默认配置"并在动态 MIG 发现失败时回退；对应 DEFAULT_CONFIG_FILE/CONFIG_FILE 两套 env（:2083-2087）。

## 外部连接

控制面真源是**节点标签**而非 CR：用户打 `nvidia.com/mig.config` 选 MIG 剖面（MIGPartedConfigSpec.Default 注释明言该标签是运行时开关，api/nvidia/v1/clusterpolicy_types.go:1597，默认值枚举只有 all-disabled/""）。operator 侧所有节点标签写操作收口在 NodeLabelingReconciler——"All node label write operations are centralized here"（controllers/nodelabeling_controller.go:50-53），八类变更理由含 migCapableLabelChanged（:73-86）。MIG 能力判定 hasMIGCapableGPU（controllers/state_manager.go:341-361）：先排除 vGPU 节点，再认 nvidia.com/mig.capable 标签，标签缺失时按产品名子串兜底（h100/a100/a30，:353-355）。命中后在 addGPUStateLabels（:476-492）补 gpu.deploy.mig-manager=true——注意 mig-manager 不在有效标签集里，由 container 配置分支按 MIG 能力单独管理（removeGPUStateLabels :496-521，:509-511 注释专门解释这个例外）。设备插件/GFD 与 CDI 的连接：NRI 插件启用时给容器打 nri.cni.cncf.io 注解注入 management.nvidia.com/gpu=all（setNRIPluginAnnotation，object_controls.go:979-994）；自定义插件配置经 handleDevicePluginConfig（:2826）把 ConfigMap+emptyDir 拼进 pod 并 ShareProcessNamespace（:2864-2868），没配置则把 config-manager 双容器整个摘掉（:2827-2843）。

## 数据流

一条纵贯线：驱动 ready（.driver-ctr-ready）→ toolkit ready（.toolkit-ready）→ 设备插件/GFD entrypoint source 驱动 env → 插件广告设备/GFD 写 features.d → NFD 发布标签 → 调度器可用。MIG 支线：mig.capable/product 标签 → mig-manager deploy 标签 → DaemonSet 落地 → 用户改 nvidia.com/mig.config → mig-manager 停 gpu-clients、用 nvidia-mig-parted 重切硬件 → CDI 注入（cdi-root 卷，0600:85、:113）更新设备 → 设备插件按 MIG_STRATEGY 重新广告（single=整卡一 MIG 设备，mixed=逐 MIG 实例）。标签语义上还有个精妙的暂停机制：k8s-driver-manager 重载驱动前会把 operand 标签值改写，addGPUStateLabels 对"已存在且非空"的标签值不覆盖（:469-478 注释）——值改空视为缺席恢复，避免从未部署的 operand 被永久卡死。

## 设计决策

三个取舍。**配置面下沉到节点标签**：per-node 差异（device-plugin.config、mig.config）不进 CRD——CR 是集群级期望，标签是节点级覆盖，两平面解耦后 MIG 剖面热切换不用动 ClusterPolicy。**config-manager 一鱼三吃**：同一个二进制以 ONESHOT init/常驻 sidecar 两种形态出现在 device-plugin、GFD、mps-control-daemon 三处（handleDevicePluginConfig 对三个容器名统一处理，:2845-2852），标签→文件→SIGHUP 的模式只实现一次。**能力探测双通道**：MIG 能力优先信 NFD/GFD 打的 mig.capable 标签，兜底产品名子串硬编码——代价是新品类（如 B100）上市即期可能漏判，需 GFD 升级。

## 新人提示

- 改 MIG 先确认三处一致：节点 mig.capable 标签、ClusterPolicy 的 MIG.Strategy（GFD+插件共用）、节点 mig.config 标签值必须在 mig-parted ConfigMap 里存在，否则 mig-manager 反复重试。
- 设备插件不广告设备时按链路排查：validations 目录两个 ready 文件 → kubelet device-plugins socket 挂载（0500:94-95）→ `kubectl describe node` 的 nvidia.com/gpu 数量；envvar 策略下还可查 DEVICE_LIST_STRATEGY 是否被自定义配置改掉。
- GFD 标签"打了又不更新"多半是 features.d 通道问题：确认 nfd-worker 挂了同一路径、OpenShift 上 USE_NODE_FEATURE_API 已被 operator 强制 false。
- default-mig-parted-config 是 operator 自带的（createConfigMap 逻辑，object_controls.go:600-612 自定义时跳过创建）；用户自定义 ConfigMap 后名一致会覆盖，升级 operator 不会自动同步新卡型剖面。

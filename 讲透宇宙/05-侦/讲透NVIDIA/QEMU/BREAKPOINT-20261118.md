# BREAKPOINT 2026-11-18 21:2x — 组2（explain 07-12 + README）收工断点

## 状态：0 篇完成（未开始写作，处于素材收集阶段；组1 的 01-06/onboarding 未受影响）

## 已完成：无（explain/ 目录仍为空）

## 剩余清单（承接会话接管）
1. explain/07-migration.md（migration 子系统 + vfio migration）
2. explain/08-net-vhost.md（net 后端与 vhost）
3. explain/09-chardev-monitor-qapi-qmp.md（chardev/monitor/QAPI-QMP 管理面）
4. explain/10-linux-user.md（用户态仿真 syscall 翻译）
5. explain/11-build-qapi-codegen.md（meson 构建与 QAPI 代码生成链）
6. explain/12-python-ci.md（python/ 工具与 CI 全景）
7. README.md（全链状态表 + 勘误≥5 + scope 记录）

## 已核实素材锚点（承接会话免重查，均已在源码 grep 实证 @354a746a）
### 07 migration
- README.rst:1 DISCLAIMER「evaluation purposes not production」（勘误候选：fork 非发布分支）
- migration/migration.c:2069 qmp_migrate（uri/channels 二选一校验 migration.c:2080）；:3246 migration_iteration_run（estimate→exact 两段 pending 估算 :3254-3260）；:3132 migration_completion_end（BQL 下更新 mbps）
- migration/migration.h:77 MigrationIncomingState（userfault_fd :104 附近，postcopy）
- migration/ram.c:1044 migration_bitmap_sync；:2164 ram_save_host_page；:2239 ram_find_and_save_block
- qapi/migration.json MigrationStatus 枚举（none…postcopy-recover-setup since 9.1）
- hw/vfio/migration.c:1-10 版权 NVIDIA 2020；:47-51 VFIO_MIG_FLAG_* 魔数（0xef10=virtual function IO）；:60 VFIO_MIG_DEFAULT_DATA_BUFFER_SIZE=1MiB（mlx5 经验值）；:659 vfio_save_state；:846 vfio_migration_state_notifier；:871 vfio_migration_query_flags（VFIO_DEVICE_FEATURE GET）；:452 vfio_save_setup（PRE_COPY 支持则切 PRE_COPY :469-477；不支持 postcopy/background-snapshot :440-449 报 EOPNOTSUPP）
- VFIO device state 机：RUNNING/STOP/STOP_COPY/RESUMING/PRE_COPY/P2P（migration.c:62-79 mig_state_to_str）
### 08 net/vhost
- net/net.c:292 qemu_new_net_client；:850 qemu_sendv_packet_async；:796 qemu_deliver_packet_iov；hub 模型 net/hub.c
- include/net/net.h:101 nc->peer 双端模型；:336 net_peer_needs_padding
- hw/net/vhost_net.c:355 vhost_net_start（data_queue_pairs+cvq 每 queue 一个 vhost_net 实例 :372-388；vhost-user 禁 guest notifier mask :397）
- hw/net/virtio-net.c:310 vhost_net_start 调用点；:384 virtio_net_set_status；:150 max_virtqueue_pairs
- hw/virtio/vhost.c:1509 vhost_dev_init；:2069 vhost_dev_start
- net/vhost-vdpa.c（1888 行）；hw/virtio/vhost-user.c（3042 行）
### 09 chardev/monitor/QMP
- monitor/hmp.c:1125 handle_hmp_command（:1098 handle_hmp_command_exec：cmd_info_hrt 人读输出路径）；hmp 命令表在 hmp-commands.hx
- monitor/qmp.c:58 qmp_dispatcher_co_busy；:163 monitor_qmp_dispatch（qmp_dispatch + OOB）；:232 dispatcher_pop_any
- monitor/qmp-cmds.c:181 human-monitor-command 走 handle_hmp_command（HMP over QMP）
- chardev/char.c:1026 chardev_new 入口（ChardevBackendKind→ChardevClass）；char-fe.c:192 qemu_chr_fe_init；chardev 类型=char-socket/pty/mux 等 26 文件
- qapi/ 59 文件（json schema+visitor 实现）；qmp-dispatch.c/qmp-registry.c in qapi/
### 10 linux-user
- linux-user/syscall.c:9085 do_syscall1（巨型 switch）；:13758 do_syscall 包装（strace 前后钩子 :13787-13793）；:13751 default→-TARGET_ENOSYS；:12457 TARGET_NR_cacheflush 直接 return 0
- 勘误候选：cpu_loop.c 不在 linux-user/ 根——按架构分目录（linux-user/x86_64/cpu_loop.c 仅一行 #include "../i386/cpu_loop.c" :24；cpu_loop 定义在 linux-user/i386/cpu_loop.c:206）
- linux-user/main.c:674 int main；elfload.c:3764 load_elf_binary；:2322 setup_arg_pages；:4459 do_init_thread
- reserved_va/guest_base 布局 elfload.c:230,2739-2826；syscall_nr.h 由 syscallhdr.sh 从 syscall_64.tbl 生成（linux-user/x86_64/）
### 11 meson/QAPI codegen
- meson.build:1 project('qemu',['c'],meson_version>=1.1.0)；:53 target_dirs=TARGET_DIRS；VERSION=9.0.90
- qapi/meson.build:119-122 custom_target('shared QAPI source files') 命令 qapi-gen -o qapi -b qapi-schema.json；模块产物 qapi-types/-visit/-events/-commands-<mod>.{c,h}（:96-111）
- meson.build:3257 qapi_gen=find_program('scripts/qapi-gen.py')；:3258-3273 qapi_gen_depends 全列 scripts/qapi/*.py
- scripts/qapi-gen.py 是 shim（from qapi import main）；scripts/qapi/{schema,parser,gen,types,visit,events,commands,introspect}.py
- subprojects：dtc（meson.build:1923）/libvfio-user（:3233）——fork 主线 vfio-user 相关
### 12 python/CI
- python/qemu/{qmp,machine,utils}；qmp/ 有 qmp_client.py/protocol.py/qmp_shell.py/qmp_tui.py（异步 asyncio 协议栈）
- CI=.gitlab-ci.yml（include local /.gitlab-ci.d/qemu-project.yml :23-24）+ .gitlab-ci.d/ 20 文件（buildtest/container/crossbuild/windows/static_checks）
- 勘误候选：.github/workflows/lockdown.yml 不是 CI——是 repo-lockdown bot 自动关 PR 配置（pull_request_target + dessant/repo-lockdown@v2）
- meson_options.txt 373 行全部构建开关

## 勘误候选已集（README 用，≥5 已备）
1. README.rst:1 fork 免责声明非生产/非发布分支（git log 354a746 同证）
2. x86_64/cpu_loop.c 仅 #include i386/cpu_loop.c（常识以为每架构独立实现）
3. lockdown.yml 是 PR 锁定 bot 非 CI 流水线
4. VFIO_MIG 数据缓冲 1MiB 拍脑袋值有 mlx5 实测依据注释（migration.c:56-59）
5. MigrationStatus 有 postcopy-recover-setup（9.1 新增）老文档常缺

---

# 组1 断点（ONBOARDING + explain 01-06）· 2026-11-18 21:2x 追加

## 状态：0 篇完成（未开始写作，研究素材已大量收集；onboarding/ 与 explain/ 目录均空）

## 剩余清单（组1 承接工作项）
1. onboarding/ONBOARDING.md：~6000 字（不计空格 5000-8000），8 节（项目定位/整体架构/目录地图/核心子系统/数据流/构建与运行/新人上手路径/常见坑），锚 40+
2. explain/01-06.md（核心链路六篇）：每篇 2500-4800 不计空格字符，六节结构（角色定位/内部结构/外部连接/数据流/设计决策/新人提示），锚 15+/篇，**每写完一篇立即写盘**
   - 01 vl.c 主循环与 machine 初始化（素材已齐 ↓）
   - 02 QOM 对象模型与设备生命周期（素材已齐 ↓）
   - 03 TCG 翻译引擎（target/ 未入图须标注"图谱外补读"；素材已齐 ↓）
   - 04 hw/vfio 与 GPU 直通主线（素材 ~40%，fork 增量定位见下）
   - 05 hw/display 显示设备模型（仅定位未读）
   - 06 block/qcow2 存储栈（仅定位未读）

## 仓情钉版（组1 核实）
- branch **iommufd_vcmdq**，浅克隆仅 1 提交 354a746；图谱 25028n/48435e/16 层/16 步，fingerprints 4844 文件
- **fork 主线再定位（组1 勘误组2 视角）**：不只是 vfio migration——`hw/arm/tegra241-cmdqv.c`（614 行，Tegra241/Grace SMMUv3 CMDQV 虚拟命令队列）+ `linux-headers/linux/iommufd.h:1007-1014` VCMDQ uapi + `hw/vfio/iommufd.c`（922 行）构成 IOMMUFD/SMMU 虚拟化栈，与 branch 名互证。explain 04 与 README 应采纳此定位
- scope：target/ 磁盘存在（23 架构目录）但未入图；/tests/ /docs/ /pc-bios/ /roms/ /scripts/ /tools/ /contrib/ /configs/ /bsd-user/ 等按 .understandignore 裁剪
- 坑：hw/arm/smmu 文件名是 smmuv3.c/smmu-common.c（非 smmu-v3.c）；**block.c 在仓根**不在 block/ 子目录

## 组1 已核实锚点银行（全部亲读源码 @354a746a，承接免重查）

### explain 01（vl.c 主循环与 machine 初始化）
- system/main.c:45 main→qemu_init；main.c:33 qemu_default_main→qemu_main_loop
- system/vl.c:2749 qemu_init 入口；:2805 首遍解析（nouserconfig）；:2828 第二遍主解析循环
- vl.c:3654 qemu_validate_options→:3661 qemu_process_early_options→:3664 qemu_maybe_daemonize→:3679 qemu_init_main_loop→:3680 cpu_timers_init
- vl.c:3690 qemu_create_machine→:3702 phase_advance(PHASE_MACHINE_CREATED)→:3708 configure_accelerators→:3709 PHASE_ACCEL_CREATED→:3738 qemu_create_late_backends→:3745 migration_object_init→:3764 qmp_x_exit_preconfig
- vl.c:2113 qemu_create_machine：:2115 select_machine、:2118 object_new_with_class(current_machine)、:2119 挂 root "machine" 子属性、:2121-2123 /unattached 下挂 sysbus、:2134 cpu_exec_init_all
- vl.c:2621 qemu_init_board：:2624 插件先于 CPU、:2627 machine_run_board_init（进入 MACHINE_PHASE_INITIALIZED）
- vl.c:2634 qemu_create_cli_devices：:2651 device_init_func、:2663 qdev_device_add_from_qdict；vl.c:2670 qemu_machine_creation_done（net_check_clients/qdev_machine_creation_done/gdbserver）
- vl.c:2712 qmp_x_exit_preconfig：loadvm :2727、incoming :2737、autostart qmp_cont :2745
- 相位机 include/hw/qdev-core.h:1077-1105（PHASE_NO_MACHINE→MACHINE_CREATED→ACCEL_CREATED→LATE_BACKENDS_CREATED→MACHINE_INITIALIZED→MACHINE_READY）
- hw/core/machine.c:1509 machine_run_board_init
- 主循环 system/runstate.c:796 qemu_main_loop（while(!main_loop_should_exit) main_loop_wait(false)）；util/main-loop.c:560 main_loop_wait、:589 os_host_main_loop_wait

### explain 02（QOM/qdev）
- qom/object.c:163 type_register_internal；:328 type_initialize（类只建一次 :332；:339-344 instance_size==0 隐式抽象；:353 class=g_malloc0；:363 memcpy 父类+:361-362 尺寸单调断言；:366-371 父接口继承；:373-393 本类型接口；:401-406 class_base_init 父到子；:408-410 class_init）
- object.c:413 object_init_with_type（父先）；:424 object_post_init_with_type（子先反向）
- object.c:548 object_initialize_with_type（:552-554 三断言；:557 obj->class；:560 per-instance properties；:562-563）；:566 object_initialize（CONFIG_MODULES 自动加载 :570-580）；:589/:606 child props 系（UserCreatable complete :625-631、引用计数契约注释 :636-644）；:648 child_internal
- object.c:712 object_unparent；:719 object_deinit（finalize 子到父）；:731 object_finalize；:758 object_new_with_type（对齐分支 :770-777）；:788 object_new_with_class；:999 object_class_dynamic_cast_assert；:1096 object_class_get_parent；:1339 object_property_find
- hw/core/qdev.c:469 device_set_realized 全景：:480-484 hotpluggable、:491-499 无父挂 /unattached、:501-507 pre_plug、:509-514 dc->realize、:516 DEVICE_LISTENER_CALL(realize)、:523 canonical_path、:532-541 vmstate_register、:547 resettable_state_clear、:549-553 qbus_realize、:554-563 热插冷复位三连、:566-571 hotplug_handler_plug、:573 qatomic_store_release(realized)
- qdev.c:303 qdev_unrealize；:838 realized bool 属性注册（getter/setter :449/:469）

### explain 03（TCG）
- accel/tcg/cpu-exec.c:1042 cpu_exec（:1050 cpu_handle_halt、:1054 RCU 读锁、:1063 init_delay_params、:1065 cpu_exec_setjmp）
- cpu-exec.c:787 cpu_handle_interrupt（:795 CF_NOIRQ、:804 清 icount_decr、:806-809 bql_lock 读 interrupt_request、:857 tcg_ops->cpu_exec_interrupt、:892 exit_request→EXCP_INTERRUPT）；:903 cpu_loop_exec_tb（:908 cpu_tb_exec、TB 链 :909-910）；:639 tb_add_jump；:225 tb_htable_lookup；:623 tb_set_jmp_target；:1071 tcg_exec_realizefn（必填钩子断言 :1078-1079、initialize :1081、tb_jmp_cache :1085、tlb_init :1086）；:1096 unrealizefn
- accel/tcg/translator.c:116 translator_loop（:140 init_disas_context、:144 gen_tb_start、:151-196 指令循环、:170 ops->translate_insn、:186 is_jmp 早退、:192 缓冲满/超条数→DISAS_TOO_MANY、:199 tb_stop、:218-219 tb->size/icount）
- accel/tcg/translate-all.c:287 tb_gen_code（:299 assert_memory_lock、:302 get_page_addr_code_hostp、:304-307 MMIO 页一字一条 TB、:317-325 tcg_tb_alloc 失败→tb_flush+cpu_loop_exit、:358 setjmp_gen_code、:359-405 溢出重试 max_insns/=2 :389）
- accel/tcg/cputlb.c:329 tlb_init、:426 tlb_flush、:417 tlb_flush_by_mmuidx；tb-maint.c:759 do_tb_flush、:601 page_collection_lock
- tcg/tcg.c:1406 tcg_prologue_init、:1487 tcg_func_start、:6091 tcg_gen_code、:252-253 寄存器集
- 后端（ls tcg/）：i386 aarch64 arm loongarch64 mips ppc riscv s390x sparc64 tci + tci.c；accel/tcg/ 有 tcg-accel-ops-{icount,mttcg,rr}.c/translator.c/plugin-gen.c

### explain 04（VFIO，~40%）
- hw/vfio/common.c:567 vfio_listener_region_add（:600-638 IOMMU section→VFIOGuestIOMMU+iommu_notifier_init :622+register :628+replay :635；:647-650 RamDiscardManager；:673 vfio_container_dma_map；:660-671 ram_device 页对齐容错；:690-712 init 期错误延迟失败）
- common.c:288 vfio_iommu_map_notify；:67 vfio_mig_active；:1066 vfio_listener_log_global_start；:1134 vfio_devices_query_dirty_bitmap；:897 vfio_dirty_tracking_listener
- hw/vfio/pci.c 函数地图：INTx :85-339、MSI/MSI-X :340-862、ROM :880-1077、BAR :1717-1846、config 直读写 :1215/:1247、sub-page BAR :1169
- 未读必读：hw/vfio/migration.c（1083 行，组2 已有 5 条锚可复用）、hw/vfio/iommufd.c（922 行）、hw/arm/tegra241-cmdqv.c（614 行）、hw/vfio/display.c（579 行）、include/hw/vfio/vfio-common.h
- hw/vfio/ 文件全清单：amd-xgbe ap calxeda-xgmac ccw common container container-base cpr display helpers igd iommufd migration pci pci-quirks platform spapr

### explain 05（display，仅定位）
- hw/display/vga.c 2352 行、virtio-gpu.c 1716、edid-generate.c 564、ui/console.c 1635、vga_int.h、framebuffer.h/.c、ramfb.c、qxl.c；目录全清单已 ls（acpi-vga/ati_2d/bochs-display/cirrus_vga/bcm2835_fb/…）

### explain 06（qcow2，仅定位）
- block/qcow2.c 6214 行、qcow2-cluster.c 2562、block-backend.c 2899、qcow2-refcount.c/qcow2-snapshot.c 按需；block.c 在仓根；migration/migration.c 3915、ram.c 4553（ONBOARDING 数据流节可用）

### ONBOARDING 素材
- onboard-input.json 已全量核读：16 层名+描述、16 步 tour 描述、30 hub（全是 include/ 契约头：osdep/error/object/module/qdev-properties/sysbus/irq/vmstate/log/timer/sysemu/main-loop/boards/runstate/memory/net/option/pci.h/loader/bitops/reset/address-spaces/qdev-core/block-backend/console/kvm/qdict）

<!-- source: DeepWiki mcp.deepwiki.com · repo zephyrproject-rtos/zephyr · page 1 Zephyr RTOS Overview · fetched 2026-11-19 -->

# Zephyr RTOS Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CMakeLists.txt](CMakeLists.txt)
- [Kconfig.zephyr](Kconfig.zephyr)
- [arch/arc/core/mpu/Kconfig](arch/arc/core/mpu/Kconfig)
- [arch/arm/core/cortex_a_r/CMakeLists.txt](arch/arm/core/cortex_a_r/CMakeLists.txt)
- [arch/arm/core/cortex_a_r/cpu_idle.c](arch/arm/core/cortex_a_r/cpu_idle.c)
- [arch/common/CMakeLists.txt](arch/common/CMakeLists.txt)
- [arch/common/pm.c](arch/common/pm.c)
- [boards/shields/nxp_m2_wifi_bt/Kconfig.defconfig](boards/shields/nxp_m2_wifi_bt/Kconfig.defconfig)
- [cmake/bintools/gnu/target_bintools.cmake](cmake/bintools/gnu/target_bintools.cmake)
- [cmake/compiler/arcmwdt/compiler_flags.cmake](cmake/compiler/arcmwdt/compiler_flags.cmake)
- [cmake/compiler/clang/target_arm.cmake](cmake/compiler/clang/target_arm.cmake)
- [cmake/emu/qemu.cmake](cmake/emu/qemu.cmake)
- [cmake/gcc-m-fpu.cmake](cmake/gcc-m-fpu.cmake)
- [cmake/linker/iar/config_file_script.cmake](cmake/linker/iar/config_file_script.cmake)
- [cmake/linker_script/arm/linker.cmake](cmake/linker_script/arm/linker.cmake)
- [cmake/llext-edk.cmake](cmake/llext-edk.cmake)
- [cmake/modules/FindCcache.cmake](cmake/modules/FindCcache.cmake)
- [cmake/modules/FindTargetTools.cmake](cmake/modules/FindTargetTools.cmake)
- [cmake/modules/extensions.cmake](cmake/modules/extensions.cmake)
- [cmake/modules/git.cmake](cmake/modules/git.cmake)
- [cmake/modules/kernel.cmake](cmake/modules/kernel.cmake)
- [cmake/modules/zephyr_default.cmake](cmake/modules/zephyr_default.cmake)
- [cmake/sca/eclair/ECL/analysis.ecl](cmake/sca/eclair/ECL/analysis.ecl)
- [cmake/sca/eclair/ECL/deviations.ecl](cmake/sca/eclair/ECL/deviations.ecl)
- [cmake/sca/eclair/ECL/zephyr_common_config.ecl](cmake/sca/eclair/ECL/zephyr_common_config.ecl)
- [cmake/toolchain/iar/Kconfig.defconfig](cmake/toolchain/iar/Kconfig.defconfig)
- [doc/services/connectivity/networking/api/net_shell.rst](doc/services/connectivity/networking/api/net_shell.rst)
- [doc/services/connectivity/networking/networking_with_multiple_instances.rst](doc/services/connectivity/networking/networking_with_multiple_instances.rst)
- [drivers/memc/memc_silabs_siwx91x_qspi.c](drivers/memc/memc_silabs_siwx91x_qspi.c)
- [dts/bindings/arm/nxp,nbu.yaml](dts/bindings/arm/nxp,nbu.yaml)
- [include/zephyr/app_memory/mem_domain.h](include/zephyr/app_memory/mem_domain.h)
- [include/zephyr/arch/arch_interface.h](include/zephyr/arch/arch_interface.h)
- [include/zephyr/arch/arm/cortex_a_r/scripts/linker.ld](include/zephyr/arch/arm/cortex_a_r/scripts/linker.ld)
- [include/zephyr/arch/arm/cortex_m/scripts/linker.ld](include/zephyr/arch/arm/cortex_m/scripts/linker.ld)
- [include/zephyr/arch/arm/mpu/arm_mpu_mem_cfg.h](include/zephyr/arch/arm/mpu/arm_mpu_mem_cfg.h)
- [include/zephyr/arch/arm64/scripts/linker.ld](include/zephyr/arch/arm64/scripts/linker.ld)
- [include/zephyr/arch/mips/linker.ld](include/zephyr/arch/mips/linker.ld)
- [include/zephyr/arch/openrisc/linker.ld](include/zephyr/arch/openrisc/linker.ld)
- [include/zephyr/arch/riscv/common/linker.ld](include/zephyr/arch/riscv/common/linker.ld)
- [include/zephyr/arch/rx/linker.ld](include/zephyr/arch/rx/linker.ld)
- [include/zephyr/arch/x86/memory.ld](include/zephyr/arch/x86/memory.ld)
- [include/zephyr/kernel/internal/mm.h](include/zephyr/kernel/internal/mm.h)
- [include/zephyr/kernel/thread.h](include/zephyr/kernel/thread.h)
- [include/zephyr/kernel_structs.h](include/zephyr/kernel_structs.h)
- [include/zephyr/linker/linker-tool-gcc.h](include/zephyr/linker/linker-tool-gcc.h)
- [include/zephyr/net/dhcpv4_server.h](include/zephyr/net/dhcpv4_server.h)
- [include/zephyr/net/icmp.h](include/zephyr/net/icmp.h)
- [include/zephyr/net/igmp.h](include/zephyr/net/igmp.h)
- [include/zephyr/net/ipv4_nat.h](include/zephyr/net/ipv4_nat.h)
- [include/zephyr/net/mld.h](include/zephyr/net/mld.h)
- [include/zephyr/net/net_if.h](include/zephyr/net/net_if.h)
- [include/zephyr/net/net_pkt.h](include/zephyr/net/net_pkt.h)
- [include/zephyr/spinlock.h](include/zephyr/spinlock.h)
- [include/zephyr/sys/byteorder.h](include/zephyr/sys/byteorder.h)
- [include/zephyr/sys/time_units.h](include/zephyr/sys/time_units.h)
- [include/zephyr/toolchain/gcc.h](include/zephyr/toolchain/gcc.h)
- [kernel/CMakeLists.txt](kernel/CMakeLists.txt)
- [kernel/condvar.c](kernel/condvar.c)
- [kernel/deadline.c](kernel/deadline.c)
- [kernel/events.c](kernel/events.c)
- [kernel/idle.c](kernel/idle.c)
- [kernel/include/kernel_internal.h](kernel/include/kernel_internal.h)
- [kernel/include/ksched.h](kernel/include/ksched.h)
- [kernel/include/kswap.h](kernel/include/kswap.h)
- [kernel/include/scheduler.h](kernel/include/scheduler.h)
- [kernel/include/timeout_q.h](kernel/include/timeout_q.h)
- [kernel/include/timeslicing.h](kernel/include/timeslicing.h)
- [kernel/include/usage.h](kernel/include/usage.h)
- [kernel/kheap.c](kernel/kheap.c)
- [kernel/mailbox.c](kernel/mailbox.c)
- [kernel/mem_slab.c](kernel/mem_slab.c)
- [kernel/mempool.c](kernel/mempool.c)
- [kernel/mmu.c](kernel/mmu.c)
- [kernel/msg_q.c](kernel/msg_q.c)
- [kernel/pipe.c](kernel/pipe.c)
- [kernel/queue.c](kernel/queue.c)
- [kernel/sched.c](kernel/sched.c)
- [kernel/scheduler.c](kernel/scheduler.c)
- [kernel/sem.c](kernel/sem.c)
- [kernel/sleep.c](kernel/sleep.c)
- [kernel/spinlock_validate.c](kernel/spinlock_validate.c)
- [kernel/stack.c](kernel/stack.c)
- [kernel/sys_clock_hw_cycles.c](kernel/sys_clock_hw_cycles.c)
- [kernel/thread.c](kernel/thread.c)
- [kernel/timeout.c](kernel/timeout.c)
- [kernel/timeslicing.c](kernel/timeslicing.c)
- [kernel/userspace/futex.c](kernel/userspace/futex.c)
- [kernel/userspace/mem_domain.c](kernel/userspace/mem_domain.c)
- [kernel/userspace/userspace_handler.c](kernel/userspace/userspace_handler.c)
- [kernel/work.c](kernel/work.c)
- [lib/os/p4wq.c](lib/os/p4wq.c)
- [lib/uuid/CMakeLists.txt](lib/uuid/CMakeLists.txt)
- [misc/llext_edk/CMakeLists.txt](misc/llext_edk/CMakeLists.txt)
- [modules/hal_infineon/CMakeLists.txt](modules/hal_infineon/CMakeLists.txt)
- [modules/hal_infineon/btstack-integration/CMakeLists.txt](modules/hal_infineon/btstack-integration/CMakeLists.txt)
- [modules/hal_infineon/infineon_kconfig.h](modules/hal_infineon/infineon_kconfig.h)
- [modules/hal_infineon/mtb-dsl-pse8xxgp/CMakeLists.txt](modules/hal_infineon/mtb-dsl-pse8xxgp/CMakeLists.txt)
- [modules/hal_infineon/mtb-hal-cat1/CMakeLists.txt](modules/hal_infineon/mtb-hal-cat1/CMakeLists.txt)
- [modules/hal_infineon/mtb-pdl-cat1/CMakeLists.txt](modules/hal_infineon/mtb-pdl-cat1/CMakeLists.txt)
- [modules/hal_infineon/mtb-pdl-cat2/CMakeLists.txt](modules/hal_infineon/mtb-pdl-cat2/CMakeLists.txt)
- [modules/hal_infineon/mtb-pdl-cat2/include/cy_device_headers.h](modules/hal_infineon/mtb-pdl-cat2/include/cy_device_headers.h)
- [modules/hal_infineon/mtb-srf/CMakeLists.txt](modules/hal_infineon/mtb-srf/CMakeLists.txt)
- [modules/hal_infineon/mtb-template-cat1/CMakeLists.txt](modules/hal_infineon/mtb-template-cat1/CMakeLists.txt)
- [modules/hal_infineon/mtb-template-cat2/CMakeLists.txt](modules/hal_infineon/mtb-template-cat2/CMakeLists.txt)
- [modules/hal_infineon/mtb-template-pse8xxgp/CMakeLists.txt](modules/hal_infineon/mtb-template-pse8xxgp/CMakeLists.txt)
- [modules/hal_infineon/serial-memory/CMakeLists.txt](modules/hal_infineon/serial-memory/CMakeLists.txt)
- [modules/hal_infineon/zephyr-ifx-cycfg/CMakeLists.txt](modules/hal_infineon/zephyr-ifx-cycfg/CMakeLists.txt)
- [modules/hal_nxp/mcux/mcux-sdk-ng/components/components.cmake](modules/hal_nxp/mcux/mcux-sdk-ng/components/components.cmake)
- [modules/hal_nxp/mcux/mcux-sdk-ng/middleware/bluetooth_controller.cmake](modules/hal_nxp/mcux/mcux-sdk-ng/middleware/bluetooth_controller.cmake)
- [modules/hal_nxp/mcux/mcux-sdk-ng/middleware/connectivity_framework.cmake](modules/hal_nxp/mcux/mcux-sdk-ng/middleware/connectivity_framework.cmake)
- [modules/hal_silabs/wiseconnect/nwp_fw_version.c](modules/hal_silabs/wiseconnect/nwp_fw_version.c)
- [modules/openthread/Kconfig](modules/openthread/Kconfig)
- [modules/openthread/platform/CMakeLists.txt](modules/openthread/platform/CMakeLists.txt)
- [modules/openthread/platform/alarm_counter.c](modules/openthread/platform/alarm_counter.c)
- [modules/openthread/platform/alarm_micro.c](modules/openthread/platform/alarm_micro.c)
- [modules/openthread/platform/alarm_milli.c](modules/openthread/platform/alarm_milli.c)
- [modules/openthread/platform/infra_if.c](modules/openthread/platform/infra_if.c)
- [modules/openthread/platform/platform-zephyr.h](modules/openthread/platform/platform-zephyr.h)
- [modules/openthread/platform/platform.c](modules/openthread/platform/platform.c)
- [modules/openthread/platform/uart.c](modules/openthread/platform/uart.c)
- [modules/uoscore-uedhoc/CMakeLists.txt](modules/uoscore-uedhoc/CMakeLists.txt)
- [scripts/build/gen_offset_header.py](scripts/build/gen_offset_header.py)
- [scripts/schemas/build-schema.yml](scripts/schemas/build-schema.yml)
- [soc/nxp/common/CMakeLists.txt](soc/nxp/common/CMakeLists.txt)
- [soc/nxp/common/nxp_nbu.c](soc/nxp/common/nxp_nbu.c)
- [soc/nxp/mcx/mcxw/CMakeLists.txt](soc/nxp/mcx/mcxw/CMakeLists.txt)
- [soc/nxp/rw/Kconfig.defconfig](soc/nxp/rw/Kconfig.defconfig)
- [subsys/bluetooth/crypto/CMakeLists.txt](subsys/bluetooth/crypto/CMakeLists.txt)
- [subsys/bluetooth/mesh/CMakeLists.txt](subsys/bluetooth/mesh/CMakeLists.txt)
- [subsys/debug/Kconfig](subsys/debug/Kconfig)
- [subsys/net/ip/6lo.c](subsys/net/ip/6lo.c)
- [subsys/net/ip/CMakeLists.txt](subsys/net/ip/CMakeLists.txt)
- [subsys/net/ip/Kconfig](subsys/net/ip/Kconfig)
- [subsys/net/ip/Kconfig.ipv4](subsys/net/ip/Kconfig.ipv4)
- [subsys/net/ip/Kconfig.ipv6](subsys/net/ip/Kconfig.ipv6)
- [subsys/net/ip/icmp.c](subsys/net/ip/icmp.c)
- [subsys/net/ip/icmpv4.c](subsys/net/ip/icmpv4.c)
- [subsys/net/ip/icmpv6.c](subsys/net/ip/icmpv6.c)
- [subsys/net/ip/igmp.c](subsys/net/ip/igmp.c)
- [subsys/net/ip/ipv4.c](subsys/net/ip/ipv4.c)
- [subsys/net/ip/ipv4_fragment.c](subsys/net/ip/ipv4_fragment.c)
- [subsys/net/ip/ipv4_nat.c](subsys/net/ip/ipv4_nat.c)
- [subsys/net/ip/ipv4_nat_internal.h](subsys/net/ip/ipv4_nat_internal.h)
- [subsys/net/ip/ipv6.c](subsys/net/ip/ipv6.c)
- [subsys/net/ip/ipv6.h](subsys/net/ip/ipv6.h)
- [subsys/net/ip/ipv6_fragment.c](subsys/net/ip/ipv6_fragment.c)
- [subsys/net/ip/ipv6_mld.c](subsys/net/ip/ipv6_mld.c)
- [subsys/net/ip/ipv6_nbr.c](subsys/net/ip/ipv6_nbr.c)
- [subsys/net/ip/net_context.c](subsys/net/ip/net_context.c)
- [subsys/net/ip/net_core.c](subsys/net/ip/net_core.c)
- [subsys/net/ip/net_if.c](subsys/net/ip/net_if.c)
- [subsys/net/ip/net_private.h](subsys/net/ip/net_private.h)
- [subsys/net/ip/route.c](subsys/net/ip/route.c)
- [subsys/net/ip/route_ipv4.c](subsys/net/ip/route_ipv4.c)
- [subsys/net/ip/route_ipv4.h](subsys/net/ip/route_ipv4.h)
- [subsys/net/ip/route_ipv6.c](subsys/net/ip/route_ipv6.c)
- [subsys/net/ip/route_ipv6.h](subsys/net/ip/route_ipv6.h)
- [subsys/net/ip/tcp.c](subsys/net/ip/tcp.c)
- [subsys/net/ip/udp.c](subsys/net/ip/udp.c)
- [subsys/net/l2/ieee802154/ieee802154_6lo_fragment.c](subsys/net/l2/ieee802154/ieee802154_6lo_fragment.c)
- [subsys/net/l2/virtual/ipip/ipip.c](subsys/net/l2/virtual/ipip/ipip.c)
- [subsys/net/lib/dhcpv4/Kconfig](subsys/net/lib/dhcpv4/Kconfig)
- [subsys/net/lib/dhcpv4/dhcpv4_internal.h](subsys/net/lib/dhcpv4/dhcpv4_internal.h)
- [subsys/net/lib/dhcpv4/dhcpv4_server.c](subsys/net/lib/dhcpv4/dhcpv4_server.c)
- [subsys/net/lib/dns/mdns_responder.c](subsys/net/lib/dns/mdns_responder.c)
- [subsys/net/lib/zperf/zperf_shell.c](subsys/net/lib/zperf/zperf_shell.c)
- [tests/boards/espressif/wifi/src/main.c](tests/boards/espressif/wifi/src/main.c)
- [tests/kernel/common/testcase.yaml](tests/kernel/common/testcase.yaml)
- [tests/net/checksum_offload/src/main.c](tests/net/checksum_offload/src/main.c)
- [tests/net/iface/src/main.c](tests/net/iface/src/main.c)
- [tests/net/igmp/src/main.c](tests/net/igmp/src/main.c)
- [tests/net/ipv6/prj.conf](tests/net/ipv6/prj.conf)
- [tests/net/ipv6/src/main.c](tests/net/ipv6/src/main.c)
- [tests/net/ipv6_fragment/src/main.c](tests/net/ipv6_fragment/src/main.c)
- [tests/net/mld/src/main.c](tests/net/mld/src/main.c)
- [tests/net/route/ipv4/CMakeLists.txt](tests/net/route/ipv4/CMakeLists.txt)
- [tests/net/route/ipv4/prj.conf](tests/net/route/ipv4/prj.conf)
- [tests/net/route/ipv4/src/main.c](tests/net/route/ipv4/src/main.c)
- [tests/net/route/ipv4/testcase.yaml](tests/net/route/ipv4/testcase.yaml)
- [tests/net/route/ipv6/CMakeLists.txt](tests/net/route/ipv6/CMakeLists.txt)
- [tests/net/route/ipv6/src/main.c](tests/net/route/ipv6/src/main.c)
- [tests/net/route/ipv6/testcase.yaml](tests/net/route/ipv6/testcase.yaml)
- [tests/net/route_mcast/prj.conf](tests/net/route_mcast/prj.conf)
- [west.yml](west.yml)

</details>



## Purpose and Scope

This document provides a high-level introduction to the Zephyr RTOS architecture, covering the module management system, device driver framework, and major subsystems. It describes how external vendor Hardware Abstraction Layers (HALs) integrate with Zephyr, how the build system orchestrates compilation, and how applications interact with the core OS services.

For detailed information about specific subsystems:
- West manifest and module management: see [West Manifest and Module Dependencies](#1.1)
- Build system configuration: see [Build System and Configuration](#2)
- Project governance and maintainership: see [Project Governance and Maintainership](#1.2)

## Architecture Overview

Zephyr is a modular real-time operating system designed for resource-constrained embedded devices. The architecture consists of:

| Component | Description | Key Technology |
|-----------|-------------|----------------|
| **Kernel** | Scheduling, memory management, synchronization | Preemptive multitasking |
| **Driver Framework** | Hardware abstraction layer | Devicetree-based instantiation |
| **Module System** | External HAL and library integration | West meta-tool |
| **Build System** | Configuration and compilation | CMake, Kconfig, Devicetree |
| **Subsystems** | Higher-level services (networking, storage, etc.) | Protocol stacks, file systems |

Sources: [west.yml:1-388](), [Kconfig.zephyr:40-53](), [CMakeLists.txt:44-73]()

## Module Management with West

The `west.yml` manifest file defines all external modules and their specific revisions. Each module is checked out from its upstream repository and integrated into the Zephyr build system.

**Key Module Categories:**

- **HAL Modules** (`hal_*`): Vendor-provided hardware abstraction layers
  - `hal_nordic`: Nordic Semiconductor nRFx drivers [west.yml:205-209]()
  - `hal_stm32`: STMicroelectronics STM32Cube HAL [west.yml:256-260]()
  - `hal_bouffalolab`: Bouffalolab RISC-V SoC support [west.yml:169-173]()
  - `hal_nxp`: NXP MCUX SDK components [west.yml:215-219]()

- **Cryptography** (`mbedtls`): Mbed TLS library for TLS/DTLS and PSA Crypto API [west.yml:333-337]()

- **Networking** (`openthread`): OpenThread stack for IEEE 802.15.4 mesh networking [west.yml:365-367]()

- **Bootloader** (`mcuboot`): MCUboot secure bootloader [west.yml:338-342]()

Sources: [west.yml:17-388]()

## Core Architecture

### Kernel and Scheduling

The kernel provides preemptive multitasking with priority-based scheduling. The scheduler handles thread state transitions and selects the "best" thread to run based on priority and readiness.

**Thread Selection Logic:**
The scheduler uses `next_up()` to determine the next thread to run [kernel/sched.c:56-137](). In SMP configurations, it accounts for thread affinity and CPU-specific idle threads [kernel/sched.c:82-112]().

```mermaid
graph TB
    subgraph "Thread States"
        READY["_THREAD_READY"]
        SUSPENDED["_THREAD_SUSPENDED"]
        DEAD["_THREAD_DEAD"]
        ABORTING["_THREAD_ABORTING"]
    end

    subgraph "Kernel Entities"
        SCHED_SPIN["_sched_spinlock"]
        DUMMY_THREAD["_thread_dummy"]
        READY_Q["_kernel.ready_q.cache"]
    end

    subgraph "Core Functions"
        NEXT_UP["next_up()"]
        READY_TH["ready_thread()"]
        UNREADY_TH["unready_thread()"]
    end

    READY_TH -->|"Adds to"| READY
    UNREADY_TH -->|"Removes from"| READY
    NEXT_UP -->|"Selects"| READY_Q
    SCHED_SPIN -->|"Protects"| NEXT_UP
```
Sources: [kernel/sched.c:35-54](), [kernel/sched.c:56-137](), [kernel/include/ksched.h:51-53]()

### Networking Stack Integration

The networking stack is integrated into the OS through the `net_if` abstraction layer, which manages IP addresses, multicast groups, and interface states.

**Network Interface Management:**
Interfaces are stored in a dedicated linker section [subsys/net/ip/net_if.c:59-60](). The system supports both IPv4 and IPv6 concurrently on the same interface if configured [include/zephyr/net/net_if.h:279-284]().

```mermaid
graph LR
    subgraph "Data Structures"
        NET_IF["struct net_if"]
        IF_ADDR["struct net_if_addr"]
        IF_MCAST["struct net_if_mcast_addr"]
        IF_ROUTER["struct net_if_router"]
    end

    subgraph "Code Entities"
        GET_BY_IDX["net_if_get_by_index()"]
        TX_FUNC["net_if_tx()"]
        IPV6_LOOKUP["net_route_ipv6_lookup()"]
    end

    NET_IF --> IF_ADDR
    NET_IF --> IF_MCAST
    NET_IF --> IF_ROUTER
    GET_BY_IDX -->|"Returns"| NET_IF
    TX_FUNC -->|"Sends via"| NET_IF
    IPV6_LOOKUP -->|"Finds via"| NET_IF
```
Sources: [subsys/net/ip/net_if.c:178-190](), [include/zephyr/net/net_if.h:56-154](), [subsys/net/ip/route_ipv6.c:83-89]()

## Build and Configuration System

The Zephyr build system orchestrates the compilation process using CMake and Kconfig.

### Build Stages
Zephyr uses a dynamic number of linking stages (up to three) depending on configuration requirements like userspace or device dependencies [CMakeLists.txt:44-70]().
1. **zephyr_pre0**: First linking stage [CMakeLists.txt:48]().
2. **zephyr_pre1**: Second stage, used if `CONFIG_USERSPACE` or `CONFIG_DEVICE_DEPS` is enabled [CMakeLists.txt:87-91]().
3. **zephyr_final**: The final executable [CMakeLists.txt:92]().

### Configuration Hierarchy
Kconfig files are sourced in a specific order to allow overrides:
1. Shield defconfigs [Kconfig.zephyr:26-28]().
2. Board defconfigs [Kconfig.zephyr:30]().
3. SoC defconfigs [Kconfig.zephyr:33]().
4. Toolchain and module defconfigs [Kconfig.zephyr:36-42]().

Sources: [CMakeLists.txt:44-93](), [Kconfig.zephyr:1-53]()

## Time and Timeout Management

The kernel uses a timeout queue to manage timed events like thread sleeps and timer expirations.

**Timeout Handling:**
- `z_add_timeout()`: Adds a timeout to the global `timeout_list` [kernel/timeout.c:138-213]().
- `sys_clock_announce()`: Triggered by the system timer ISR to process elapsed ticks [kernel/timeout.c:29-39]().
- Relative timeouts are anchored to the current tick and rounded up to ensure "at least N ticks" semantics [kernel/timeout.c:162-179]().

Sources: [kernel/timeout.c:19-57](), [kernel/timeout.c:138-213]()

## Summary

Zephyr's architecture provides:
1. **Modular Design**: West-managed external modules integrate seamlessly with core OS [west.yml]().
2. **Flexible Scheduling**: A sophisticated scheduler supporting both Uniprocessor and SMP modes [kernel/sched.c]().
3. **Advanced Networking**: A feature-rich IP stack with standardized interface abstractions [subsys/net/ip/net_if.c]().
4. **Robust Build System**: A CMake/Kconfig infrastructure that handles complex hardware/software mapping [CMakeLists.txt]().

For details on module integration, see [West Manifest and Module Dependencies](#1.1). For details on code ownership and governance, see [Project Governance and Maintainership](#1.2).

---


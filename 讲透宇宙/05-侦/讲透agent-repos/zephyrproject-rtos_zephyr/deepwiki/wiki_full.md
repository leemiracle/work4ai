# Page: Zephyr RTOS Overview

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

# Page: West Manifest and Module Dependencies

# West Manifest and Module Dependencies

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/devicetree_checks.yml](.github/workflows/devicetree_checks.yml)
- [.github/workflows/hello_world_multiplatform.yaml](.github/workflows/hello_world_multiplatform.yaml)
- [.github/workflows/pylib_tests.yml](.github/workflows/pylib_tests.yml)
- [.github/workflows/scripts_tests.yml](.github/workflows/scripts_tests.yml)
- [.github/workflows/twister_tests.yml](.github/workflows/twister_tests.yml)
- [.github/workflows/west_cmds.yml](.github/workflows/west_cmds.yml)
- [.ruff.toml](.ruff.toml)
- [boards/shields/nxp_m2_wifi_bt/Kconfig.defconfig](boards/shields/nxp_m2_wifi_bt/Kconfig.defconfig)
- [cmake/modules/python.cmake](cmake/modules/python.cmake)
- [cmake/modules/west.cmake](cmake/modules/west.cmake)
- [doc/develop/application/index.rst](doc/develop/application/index.rst)
- [doc/develop/getting_started/index.rst](doc/develop/getting_started/index.rst)
- [doc/develop/west/manifest.rst](doc/develop/west/manifest.rst)
- [drivers/memc/memc_silabs_siwx91x_qspi.c](drivers/memc/memc_silabs_siwx91x_qspi.c)
- [dts/bindings/arm/nxp,nbu.yaml](dts/bindings/arm/nxp,nbu.yaml)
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
- [scripts/west_commands/build.py](scripts/west_commands/build.py)
- [scripts/west_commands/build_helpers.py](scripts/west_commands/build_helpers.py)
- [scripts/west_commands/export.py](scripts/west_commands/export.py)
- [scripts/west_commands/flash.py](scripts/west_commands/flash.py)
- [scripts/west_commands/run_common.py](scripts/west_commands/run_common.py)
- [scripts/west_commands/sdk.py](scripts/west_commands/sdk.py)
- [scripts/west_commands/sign.py](scripts/west_commands/sign.py)
- [scripts/west_commands/tests/conftest.py](scripts/west_commands/tests/conftest.py)
- [scripts/west_commands/tests/test_build.py](scripts/west_commands/tests/test_build.py)
- [scripts/west_commands/tests/west_build/test_dir_fmt.py](scripts/west_commands/tests/west_build/test_dir_fmt.py)
- [scripts/west_commands/zcmake.py](scripts/west_commands/zcmake.py)
- [soc/nxp/common/CMakeLists.txt](soc/nxp/common/CMakeLists.txt)
- [soc/nxp/common/nxp_nbu.c](soc/nxp/common/nxp_nbu.c)
- [soc/nxp/mcx/mcxw/CMakeLists.txt](soc/nxp/mcx/mcxw/CMakeLists.txt)
- [soc/nxp/rw/Kconfig.defconfig](soc/nxp/rw/Kconfig.defconfig)
- [soc/raspberrypi/rpi_pico/rp2350/Kconfig](soc/raspberrypi/rpi_pico/rp2350/Kconfig)
- [west.yml](west.yml)

</details>



This document explains the West meta-tool, the `west.yml` manifest structure, and how Zephyr integrates 70+ external modules including vendor HALs, middleware libraries, and development tools. West provides multi-repository management with revision pinning and group-based filtering.

For build system integration of these modules, see page [CMake Build System](#2.1) CMake Build System.

## West Manifest System

West is Zephyr's meta-tool for multi-repository management. The `west.yml` manifest at the repository root defines all external projects with their git revisions, paths, and group assignments.

### Manifest Structure

**west.yml Manifest Organization**
```mermaid
graph TD
    manifest["manifest"]
    
    defaults["defaults<br/>remote: upstream"]
    
    remotes["remotes"]
    upstream["upstream<br/>url-base: github.com/zephyrproject-rtos"]
    babblesim["babblesim<br/>url-base: github.com/BabbleSim"]
    
    projects["projects (70+ entries)"]
    
    group_filter["group-filter<br/>[-babblesim, -optional, -testing]"]
    
    self["self<br/>path: zephyr<br/>west-commands: scripts/west-commands.yml"]
    
    manifest --> defaults
    manifest --> remotes
    manifest --> projects
    manifest --> group_filter
    manifest --> self
    
    remotes --> upstream
    remotes --> babblesim
```

Sources: [west.yml:17-27](), [west.yml:21-25](), [west.yml:27](), [west.yml:401-404]()

The manifest defines:
- **defaults**: Default remote for projects (line 18-19)
- **remotes**: Git remote URLs (lines 21-25)
- **projects**: 70+ external modules with revisions (lines 32-399)
- **group-filter**: Excludes optional/testing groups by default (line 27)
- **self**: Configures the zephyr repository itself (lines 401-404)

### Module Categories and Groups

Modules are organized by functional groups. Each project in `west.yml` can specify `groups: [hal]`, `groups: [fs]`, etc.

**Module Group Organization**
```mermaid
graph TB
    subgraph "HAL Modules (group: hal)"
        hal_infineon["hal_infineon<br/>path: modules/hal/infineon<br/>revision: a5c0f895"]
        hal_nxp["hal_nxp<br/>path: modules/hal/nxp<br/>revision: f2a28824"]
        hal_nordic["hal_nordic<br/>path: modules/hal/nordic<br/>revision: 18da0cc9"]
        hal_bouffalolab["hal_bouffalolab<br/>path: modules/hal/bouffalolab<br/>revision: f011e433"]
    end
    
    subgraph "Graphics"
        lvgl["lvgl<br/>path: modules/lib/gui/lvgl<br/>revision: 94ae6c05"]
    end
    
    subgraph "Filesystems (group: fs)"
        fatfs["fatfs<br/>path: modules/fs/fatfs<br/>revision: f4ead3bf"]
    end
    
    subgraph "Testing (group: babblesim)"
        bsim["bsim<br/>path: tools/bsim<br/>revision: 7e10d556"]
    end
```

Sources: [west.yml:190-194](), [west.yml:215-219](), [west.yml:205-209](), [west.yml:169-173](), [west.yml:320-322](), [west.yml:144-148](), [west.yml:113-118]()

The `group-filter` on line 27 excludes `[-babblesim, -optional, -testing]` by default, meaning testing tools are not fetched unless explicitly enabled.

## West Commands and Extensions

Zephyr extends West with custom commands for building, flashing, and signing. These are defined in `scripts/west-commands.yml` and implemented in `scripts/west_commands/`.

### Command Execution Flow

**West Build Command Logic**
```mermaid
graph TD
    CLI["west build -b board"]
    
    subgraph "scripts/west_commands/build.py"
        BuildClass["class Build(Forceable)"]
        do_run["do_run(args)"]
        resolve_dirs["find_build_dir()"]
        run_cmake["run_cmake()"]
        run_build["run_build()"]
    end
    
    subgraph "scripts/west_commands/zcmake.py"
        cmake_call["subprocess.run(['cmake', ...])"]
    end
    
    CLI --> BuildClass
    BuildClass --> do_run
    do_run --> resolve_dirs
    do_run --> run_cmake
    run_cmake --> cmake_call
    do_run --> run_build
```

Sources: [scripts/west_commands/build.py:92-99](), [scripts/west_commands/build.py:465-470](), [scripts/west_commands/build.py:532-540](), [scripts/west_commands/build.py:19-27]()

Key components include:
- `Build`: The main class for handling application builds [scripts/west_commands/build.py:92-99]().
- `find_build_dir`: Heuristic for locating the build folder [scripts/west_commands/build_helpers.py:190-200]().
- `run_cmake`: Orchestrates the CMake configuration phase [scripts/west_commands/zcmake.py:200-210]().

### Image Signing

The `west sign` command automates the creation of signed binaries for bootloaders like MCUboot.

**Signing Workflow**
```mermaid
graph LR
    subgraph "west sign"
        SignClass["class Sign(Forceable)"]
        tool_select["Tool Selection<br/>(rimage, silabs_commander)"]
        build_conf["BuildConfiguration<br/>(Read .config)"]
    end
    
    subgraph "External Tools"
        rimage["rimage"]
        commander["Simplicity Commander"]
    end
    
    SignClass --> tool_select
    tool_select --> build_conf
    build_conf --> rimage
    build_conf --> commander
```

Sources: [scripts/west_commands/sign.py:81-87](), [scripts/west_commands/sign.py:104-107](), [scripts/west_commands/sign.py:154-155]()

## HAL Module Integration: Infineon Example

The `hal_infineon` module illustrates how vendor HALs are integrated via CMake and Kconfig.

### Build System Integration

Infineon modules use `CMakeLists.txt` to conditionally include source files based on Kconfig symbols.

**Infineon HAL CMake Logic**
```mermaid
graph TD
    subgraph "modules/hal_infineon/mtb-dsl-pse8xxgp/CMakeLists.txt"
        pdl_drv["set(pdl_drv_dir .../drivers)"]
        inc_dirs["zephyr_include_directories(...)"]
        
        uart_src["zephyr_library_sources_ifdef(CONFIG_USE_INFINEON_UART ...cy_scb_uart.c)"]
        spi_src["zephyr_library_sources_ifdef(CONFIG_USE_INFINEON_SPI ...cy_scb_spi.c)"]
        dma_src["zephyr_library_sources_ifdef(CONFIG_USE_INFINEON_DMA ...cy_dma.c)"]
    end
    
    subgraph "Code Relocation"
        reloc["zephyr_code_relocate(...)"]
        target_sram["LOCATION ITCM/M33CODE"]
    end
    
    pdl_drv --> inc_dirs
    inc_dirs --> uart_src
    inc_dirs --> spi_src
    inc_dirs --> dma_src
    uart_src --> reloc
    reloc --> target_sram
```

Sources: [modules/hal_infineon/mtb-dsl-pse8xxgp/CMakeLists.txt:6-10](), [modules/hal_infineon/mtb-dsl-pse8xxgp/CMakeLists.txt:40-51](), [modules/hal_infineon/mtb-dsl-pse8xxgp/CMakeLists.txt:73-80]()

### Kconfig Mapping

Vendor-specific macros are often mapped from Zephyr Kconfig symbols to ensure compatibility with legacy HAL headers.

**Kconfig to HAL Macro Mapping**
| Zephyr Kconfig | HAL Macro | Source File |
|----------------|-----------|-------------|
| `CONFIG_ASSERT` | `CY_ASSERT_LEVEL` | [modules/hal_infineon/infineon_kconfig.h:18-22]() |
| `CONFIG_CPU_CORTEX_M33` | `COMPONENT_CM33` | [modules/hal_infineon/infineon_kconfig.h:49-51]() |
| `CONFIG_TRUSTED_EXECUTION_SECURE` | `COMPONENT_SECURE_DEVICE` | [modules/hal_infineon/infineon_kconfig.h:37-41]() |

Sources: [modules/hal_infineon/infineon_kconfig.h:11-51]()

## Module Dependencies and Groups

Modules often have inter-dependencies. For example, `hal_infineon` might require `TF-M` (Trusted Firmware-M) for secure builds.

**Module Inter-dependency**
```mermaid
graph LR
    subgraph "west.yml"
        hal_ifx["hal_infineon"]
        tfm["trusted-firmware-m"]
    end
    
    subgraph "CMake Integration"
        ifx_cmake["modules/hal_infineon/.../CMakeLists.txt"]
        tfm_dir["ZEPHYR_TRUSTED_FIRMWARE_M_MODULE_DIR"]
    end
    
    hal_ifx --> ifx_cmake
    ifx_cmake --> tfm_dir
    tfm --> tfm_dir
```

Sources: [modules/hal_infineon/zephyr-ifx-cycfg/CMakeLists.txt:20-21](), [modules/hal_infineon/mtb-dsl-pse8xxgp/CMakeLists.txt:115-117]()

The build system uses environment variables like `ZEPHYR_HAL_INFINEON_MODULE_DIR` to locate these modules and include their respective `CMakeLists.txt` or header files [modules/hal_infineon/zephyr-ifx-cycfg/CMakeLists.txt:9-11]().

---

# Page: Project Governance and Maintainership

# Project Governance and Maintainership

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/SECURITY.md](.github/SECURITY.md)
- [.gitignore](.gitignore)
- [MAINTAINERS.yml](MAINTAINERS.yml)
- [doc/CMakeLists.txt](doc/CMakeLists.txt)
- [doc/Makefile](doc/Makefile)
- [doc/_static/css/custom.css](doc/_static/css/custom.css)
- [doc/_static/images/chatbot.webp](doc/_static/images/chatbot.webp)
- [doc/_static/js/.gitignore](doc/_static/js/.gitignore)
- [doc/_static/js/custom.js](doc/_static/js/custom.js)
- [doc/_templates/layout.html](doc/_templates/layout.html)
- [doc/conf.py](doc/conf.py)
- [doc/contribute/documentation/guidelines.rst](doc/contribute/documentation/guidelines.rst)
- [doc/develop/test/benchmark.rst](doc/develop/test/benchmark.rst)
- [doc/develop/test/ci_test_plan.rst](doc/develop/test/ci_test_plan.rst)
- [doc/develop/test/index.rst](doc/develop/test/index.rst)
- [doc/develop/toolchains/zephyr_sdk.rst](doc/develop/toolchains/zephyr_sdk.rst)
- [doc/hardware/arch/arm64.rst](doc/hardware/arch/arm64.rst)
- [doc/hardware/arch/index.rst](doc/hardware/arch/index.rst)
- [doc/hardware/firmware/arm-scmi.rst](doc/hardware/firmware/arm-scmi.rst)
- [doc/hardware/firmware/index.rst](doc/hardware/firmware/index.rst)
- [doc/hardware/index.rst](doc/hardware/index.rst)
- [doc/package-lock.json](doc/package-lock.json)
- [doc/package.json](doc/package.json)
- [doc/releases/eol_releases.rst](doc/releases/eol_releases.rst)
- [doc/releases/index.rst](doc/releases/index.rst)
- [doc/requirements.in](doc/requirements.in)
- [doc/requirements.txt](doc/requirements.txt)
- [doc/templates/board.tmpl](doc/templates/board.tmpl)
- [include/zephyr/arch/arm64/arm_mmu.h](include/zephyr/arch/arm64/arm_mmu.h)
- [include/zephyr/dt-bindings/memory-attr/memory-attr-arm.h](include/zephyr/dt-bindings/memory-attr/memory-attr-arm.h)
- [include/zephyr/dt-bindings/memory-attr/memory-attr-arm64.h](include/zephyr/dt-bindings/memory-attr/memory-attr-arm64.h)
- [include/zephyr/dt-bindings/memory-attr/memory-attr-riscv.h](include/zephyr/dt-bindings/memory-attr/memory-attr-riscv.h)
- [include/zephyr/dt-bindings/memory-attr/memory-attr-sw.h](include/zephyr/dt-bindings/memory-attr/memory-attr-sw.h)
- [include/zephyr/dt-bindings/memory-attr/memory-attr-xtensa.h](include/zephyr/dt-bindings/memory-attr/memory-attr-xtensa.h)
- [include/zephyr/dt-bindings/memory-attr/memory-attr.h](include/zephyr/dt-bindings/memory-attr/memory-attr.h)
- [samples/drivers/timeaware_gpio/sample.yaml](samples/drivers/timeaware_gpio/sample.yaml)
- [scripts/ci/check_compliance.py](scripts/ci/check_compliance.py)
- [scripts/ci/set_assignees.py](scripts/ci/set_assignees.py)
- [scripts/ci/test_plan_v2.py](scripts/ci/test_plan_v2.py)
- [scripts/ci/twister_ignore.txt](scripts/ci/twister_ignore.txt)
- [scripts/requirements-actions.txt](scripts/requirements-actions.txt)
- [scripts/tests/ci/__init__.py](scripts/tests/ci/__init__.py)
- [scripts/tests/ci/test_set_assignees.py](scripts/tests/ci/test_set_assignees.py)
- [scripts/tests/ci/test_test_plan_v2.py](scripts/tests/ci/test_test_plan_v2.py)
- [tests/benchmarks/psa_crypto/CMakeLists.txt](tests/benchmarks/psa_crypto/CMakeLists.txt)
- [tests/benchmarks/psa_crypto/prj.conf](tests/benchmarks/psa_crypto/prj.conf)
- [tests/benchmarks/psa_crypto/src/cipher.c](tests/benchmarks/psa_crypto/src/cipher.c)
- [tests/benchmarks/psa_crypto/src/hash.c](tests/benchmarks/psa_crypto/src/hash.c)
- [tests/benchmarks/psa_crypto/testcase.yaml](tests/benchmarks/psa_crypto/testcase.yaml)
- [tests/misc/test_build/testcase.yaml](tests/misc/test_build/testcase.yaml)

</details>



The Zephyr RTOS project follows an area-based maintainership model to effectively manage its large and diverse codebase. Project governance is defined through the `MAINTAINERS.yml` file, which is parsed by the `get_maintainer.py` script to automate pull request assignments and reviews. This document describes how the project is maintained through defined code areas, the roles and responsibilities of maintainers and collaborators, and the automated processes that support code review and maintenance.

Sources: [MAINTAINERS.yml:1-2]()

## Maintainership Structure Overview

The Zephyr project's maintainership model is based on well-defined code areas with designated maintainers and collaborators who oversee specific parts of the codebase. The entire structure is defined in `MAINTAINERS.yml` at the repository root, which is parsed by `scripts/get_maintainer.py` to enable automated pull request workflows.

### Governance Architecture Diagram

```mermaid
flowchart TB
    subgraph "Technical Steering Committee"
        TSC["TSC"]
        TSC --> |"Approves 'maintainers' changes"| MAINTAINERS_YML
    end
    
    subgraph "MAINTAINERS.yml Structure"
        MAINTAINERS_YML["MAINTAINERS.yml"]
        MAINTAINERS_YML --> |"Defines"| Areas["Code Areas"]
        Areas --> |"Has"| Status["status: maintained | odd fixes | obsolete"]
        Areas --> |"Lists"| Maintainers["maintainers: [GitHub handles]"]
        Areas --> |"Lists"| Collaborators["collaborators: [GitHub handles]"]
        Areas --> |"Specifies"| Files["files: [paths/globs]"]
        Areas --> |"Specifies"| FilesRegex["files-regex: [patterns]"]
        Areas --> |"Tags with"| Labels["labels: [GitHub labels]"]
    end
    
    subgraph "Automation System"
        GetMaintainerPy["scripts/get_maintainer.py"]
        GitHubActions[".github/ workflows"]
        GetMaintainerPy --> |"Parses"| MAINTAINERS_YML
        GitHubActions --> |"Executes"| GetMaintainerPy
    end
    
    subgraph "Pull Request Workflow"
        PR["Pull Request"]
        PR --> GitHubActions
        GitHubActions --> |"Assigns"| Maintainers
        GitHubActions --> |"Requests review from"| Collaborators
        GitHubActions --> |"Adds"| Labels
        GitHubActions --> |"Posts comment listing affected areas"| PR
    end
```

Sources: [MAINTAINERS.yml:1-111]()

## MAINTAINERS.yml Structure

Each part of the Zephyr codebase belongs to a defined "area" which has a specific status indicating its maintenance level. Areas are defined in `MAINTAINERS.yml` using YAML syntax.

### Area Status Values

| Status | Description |
|--------|-------------|
| `maintained` | The area has at least one active Maintainer responsible for its upkeep and development. |
| `odd fixes` | The area receives occasional fixes and may have contributors or collaborators providing minimal maintenance. |
| `obsolete` | The area contains deprecated or legacy code that has been superseded. Use is discouraged. |

Sources: [MAINTAINERS.yml:9-24]()

### YAML Area Definition Schema

```mermaid
classDiagram
    class AreaDefinition {
        +String title
        +String status
        +List~String~ maintainers
        +List~String~ collaborators
        +List~String~ labels
        +List~String~ files
        +List~String~ files-regex
        +List~String~ files-exclude
        +List~String~ files-regex-exclude
        +List~FileGroup~ file-groups
        +List~String~ tests
        +String description
    }
    
    class FileGroup {
        +String name
        +List~String~ collaborators
        +List~String~ files
        +List~String~ files-regex
        +List~String~ files-exclude
        +List~String~ files-regex-exclude
    }
    
    AreaDefinition "1" --> "0..*" FileGroup : contains
```

Sources: [MAINTAINERS.yml:25-103]()

### File Groups for Fine-Grained Ownership

File groups allow areas to subdivide files among different collaborators. A file will only match a file group if it first matches the parent area's patterns, and then also matches the file group's own patterns.

**MAINTAINERS.yml File Group Structure:**
```yaml
file-groups:
  - name: <group name>
    collaborators:
      - <GitHub handle>
    files:
      - <file path>
    files-regex:
      - <regex pattern>
```

Sources: [MAINTAINERS.yml:65-92]()

## File Mapping System

Areas are defined by the files they encompass, which can be specified using four key YAML properties: `files`, `files-regex`, `files-exclude`, and `files-regex-exclude`.

### File Matching Rules

1. **`files`**: Direct paths or glob patterns. If a path ends in `/`, it matches all files within the directory. Otherwise, an exact match is required.
2. **`files-regex`**: Regular expressions applied to paths. Can be anchored with `^` and `$`.
3. **`files-exclude`**: Like `files`, but matching files are excluded from the area.
4. **`files-regex-exclude`**: Like `files-regex`, but matching files are excluded.

Sources: [MAINTAINERS.yml:37-63]()

### Example File Patterns

| Area | Pattern Type | Pattern Example |
|------|-------------|-----------------|
| ACPI | `files` | `arch/common/acpi/` |
| ADI Platforms | `files-regex` | `^drivers/(adc\|dac\|gpio\|mfd\|regulator)/.*adp?\d+` |

Sources: [MAINTAINERS.yml:162-210]()

## Roles and Responsibilities

### Maintainers
A user mentioned in `maintainers` is added as an **Assignee** to the pull request and also as a reviewer. Maintainers are responsible for the area's upkeep and development.

### Collaborators
Users mentioned in `collaborators` (not to be confused with the GitHub collaborator role) are added as **reviewers** to the pull request. They are very involved contributors who know the area well.

Sources: [MAINTAINERS.yml:25-33](), [MAINTAINERS.yml:120-125]()

## Automated Pull Request Workflow

When a GitHub pull request is sent, automation handles the housekeeping tasks:

1. **Assignees**: Maintainers are added as assignees.
2. **Reviewers**: Maintainers and collaborators are added as reviewers.
3. **Labels**: Labels listed in the `labels` key are automatically added.
4. **Bot Comment**: A bot posts a summary comment listing affected areas, their status, maintainers, and collaborators.

Sources: [MAINTAINERS.yml:118-140]()

### Automated PR Assignment (set_assignees.py)

The script `scripts/ci/set_assignees.py` automates PR housekeeping. It uses the `Maintainers` class from `get_maintainer.py` to map file paths to areas.

**Labeling Strategy:**
For every file changed, the union of all area labels is collected and applied, subject to a cap of `MAX_LABELS` (10). It also manages "size" labels based on the number of lines changed and commits.

**Reviewer Selection Logic:**
1. Areas are weighted by the number of changed files.
2. Maintainers and collaborators are added in descending weight order.
3. The list is capped at `MAX_REVIEWERS` (15).

**Assignee Selection Priority:**
1. Meta-areas (Documentation, Samples, Tests, Release) have priority if they are the *sole* area touched.
2. Non-platform areas take priority over Platform areas (drivers, boards).
3. The PR author is excluded from being assigned to their own PR.

Sources: [scripts/ci/set_assignees.py:10-50](), [scripts/ci/set_assignees.py:72-104](), [scripts/ci/set_assignees.py:106-130]()

### PR Processing Data Flow

```mermaid
flowchart TD
    PR["New Pull Request"] --> Script["set_assignees.py"]
    Script --> Files["Identify Changed Files"]
    Files --> Match["Match files to areas in MAINTAINERS.yml"]
    Match --> Weights["Calculate Area Weights"]
    
    subgraph "Selection Logic"
        Weights --> Rev["Select Reviewers (Max 15)"]
        Weights --> Ass["Select Primary Assignee"]
        Weights --> Lab["Apply Area Labels (Max 10)"]
    end
    
    Rev --> GitHub["GitHub API Update"]
    Ass --> GitHub
    Lab --> GitHub
```

Sources: [scripts/ci/set_assignees.py:52-130]()

## CI Test Selection (test_plan_v2.py)

The `scripts/ci/test_plan_v2.py` script analyzes changed files to select a targeted test plan, maximizing coverage while avoiding unrelated tests.

### Selection Strategies

The script employs a pipeline of strategies to determine which tests to run:

| Strategy | Description |
|----------|-------------|
| `MaintainerAreaStrategy` | Catch-all: matches files against `MAINTAINERS.yml` and uses the `tests:` list from matching areas. |
| `DirectTestStrategy` | For files inside `tests/` or `samples/`, runs the specific `testcase.yaml` found. |
| `ManifestStrategy` | For `west.yml` changes, identifies updated projects and runs tests tagged with that module. |
| `KconfigImpactStrategy` | For Kconfig changes, greps for tests that enable those symbols. |
| `DriverCompatStrategy` | For driver changes, searches for tests/samples using the driver's `DT_DRV_COMPAT`. |

Sources: [scripts/ci/test_plan_v2.py:11-80]()

### Test Plan Generation Flow

```mermaid
flowchart LR
    Files["Changed Files"] --> Orchestrator["Orchestrator"]
    Orchestrator --> Strat1["SnippetStrategy"]
    Orchestrator --> Strat2["BoardStrategy"]
    Orchestrator --> Strat3["MaintainerAreaStrategy"]
    
    Strat1 --> Calls["TwisterCall Descriptors"]
    Strat2 --> Calls
    Strat3 --> Calls
    
    Calls --> Consolidate["Merge & Deduplicate"]
    Consolidate --> JSON["testplan.json"]
```

Sources: [scripts/ci/test_plan_v2.py:13-17](), [scripts/ci/test_plan_v2.py:40-80]()

## Governance and Approvals

Changes to `MAINTAINERS.yml` require specific approvals:

*   **Adding a new area**: Approval from the Technical Steering Committee (TSC) or its representatives.
*   **Changing maintainers**: Approval from the TSC and the existing maintainers of that area.
*   **Changing collaborators**: Approval from the maintainers of that area.

Sources: [MAINTAINERS.yml:141-151]()

### Compliance Checking

The `scripts/ci/check_compliance.py` script ensures that contributions follow project standards, including `MAINTAINERS.yml` formatting. It uses the `Maintainers` class from `get_maintainer.py` to validate area ownership.

Sources: [scripts/ci/check_compliance.py:59-62](), [scripts/ci/check_compliance.py:189-213]()

---

# Page: Build System and Configuration

# Build System and Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/SECURITY.md](.github/SECURITY.md)
- [.gitignore](.gitignore)
- [CMakeLists.txt](CMakeLists.txt)
- [Kconfig.zephyr](Kconfig.zephyr)
- [arch/Kconfig](arch/Kconfig)
- [arch/arc/core/fault.c](arch/arc/core/fault.c)
- [arch/arc/core/mpu/arc_core_mpu.c](arch/arc/core/mpu/arc_core_mpu.c)
- [arch/arc/core/smp.c](arch/arc/core/smp.c)
- [arch/arc/core/timestamp.c](arch/arc/core/timestamp.c)
- [arch/arc/core/tls.c](arch/arc/core/tls.c)
- [arch/arc/include/swap_macros.h](arch/arc/include/swap_macros.h)
- [arch/arm/Kconfig](arch/arm/Kconfig)
- [arch/arm/core/CMakeLists.txt](arch/arm/core/CMakeLists.txt)
- [arch/arm/core/Kconfig](arch/arm/core/Kconfig)
- [arch/arm/core/arm9/Kconfig](arch/arm/core/arm9/Kconfig)
- [arch/arm/core/cortex_a_r/thread.c](arch/arm/core/cortex_a_r/thread.c)
- [arch/arm/core/cortex_m/CMakeLists.txt](arch/arm/core/cortex_m/CMakeLists.txt)
- [arch/arm/core/cortex_m/Kconfig](arch/arm/core/cortex_m/Kconfig)
- [arch/arm/core/cortex_m/arm-m-switch.c](arch/arm/core/cortex_m/arm-m-switch.c)
- [arch/arm/core/cortex_m/coredump.c](arch/arm/core/cortex_m/coredump.c)
- [arch/arm/core/cortex_m/fault.c](arch/arm/core/cortex_m/fault.c)
- [arch/arm/core/cortex_m/fault_s.S](arch/arm/core/cortex_m/fault_s.S)
- [arch/arm/core/cortex_m/svc.S](arch/arm/core/cortex_m/svc.S)
- [arch/arm/core/cortex_m/swap_helper.S](arch/arm/core/cortex_m/swap_helper.S)
- [arch/arm/core/cortex_m/thread.c](arch/arm/core/cortex_m/thread.c)
- [arch/arm/core/cortex_m/vector_table.S](arch/arm/core/cortex_m/vector_table.S)
- [arch/arm/core/elf.c](arch/arm/core/elf.c)
- [arch/arm/core/fatal.c](arch/arm/core/fatal.c)
- [arch/arm/core/mmu/Kconfig](arch/arm/core/mmu/Kconfig)
- [arch/arm/core/mpu/arm_core_mpu.c](arch/arm/core/mpu/arm_core_mpu.c)
- [arch/arm/core/offsets/offsets_aarch32.c](arch/arm/core/offsets/offsets_aarch32.c)
- [arch/arm/core/stacktrace.c](arch/arm/core/stacktrace.c)
- [arch/arm/core/tls.c](arch/arm/core/tls.c)
- [arch/arm/core/userspace.S](arch/arm/core/userspace.S)
- [arch/arm/include/cortex_m/kernel_arch_func.h](arch/arm/include/cortex_m/kernel_arch_func.h)
- [arch/arm64/core/fpu.c](arch/arm64/core/fpu.c)
- [boards/beagle/pocketbeagle_2/pocketbeagle_2_m4-pinctrl.dtsi](boards/beagle/pocketbeagle_2/pocketbeagle_2_m4-pinctrl.dtsi)
- [boards/google/twinkie_v2/google_twinkie_v2.dts](boards/google/twinkie_v2/google_twinkie_v2.dts)
- [boards/nuvoton/npck3m8k_evb/npck3m8k_evb.dts](boards/nuvoton/npck3m8k_evb/npck3m8k_evb.dts)
- [boards/nuvoton/npcx7m6fb_evb/npcx7m6fb_evb.dts](boards/nuvoton/npcx7m6fb_evb/npcx7m6fb_evb.dts)
- [boards/nuvoton/npcx9m6f_evb/npcx9m6f_evb.dts](boards/nuvoton/npcx9m6f_evb/npcx9m6f_evb.dts)
- [boards/phytec/reel_board/reel_board_nrf52840_2.overlay](boards/phytec/reel_board/reel_board_nrf52840_2.overlay)
- [boards/shields/st_b_dsi_mb1314/st_b_dsi_mb1314.overlay](boards/shields/st_b_dsi_mb1314/st_b_dsi_mb1314.overlay)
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
- [doc/CMakeLists.txt](doc/CMakeLists.txt)
- [doc/Makefile](doc/Makefile)
- [doc/_static/css/custom.css](doc/_static/css/custom.css)
- [doc/_static/images/chatbot.webp](doc/_static/images/chatbot.webp)
- [doc/_static/js/.gitignore](doc/_static/js/.gitignore)
- [doc/_static/js/custom.js](doc/_static/js/custom.js)
- [doc/_templates/layout.html](doc/_templates/layout.html)
- [doc/build/dts/macros.bnf](doc/build/dts/macros.bnf)
- [doc/conf.py](doc/conf.py)
- [doc/contribute/documentation/guidelines.rst](doc/contribute/documentation/guidelines.rst)
- [doc/develop/toolchains/zephyr_sdk.rst](doc/develop/toolchains/zephyr_sdk.rst)
- [doc/package-lock.json](doc/package-lock.json)
- [doc/package.json](doc/package.json)
- [doc/releases/eol_releases.rst](doc/releases/eol_releases.rst)
- [doc/releases/index.rst](doc/releases/index.rst)
- [doc/requirements.in](doc/requirements.in)
- [doc/requirements.txt](doc/requirements.txt)
- [doc/services/connectivity/networking/networking_with_multiple_instances.rst](doc/services/connectivity/networking/networking_with_multiple_instances.rst)
- [doc/templates/board.tmpl](doc/templates/board.tmpl)
- [dts/arm/elan/em32fxxx.dtsi](dts/arm/elan/em32fxxx.dtsi)
- [dts/arm64/qemu/qemu-virt-a53.dtsi](dts/arm64/qemu/qemu-virt-a53.dtsi)
- [dts/arm64/qemu/qemu-virt-arm64.dtsi](dts/arm64/qemu/qemu-virt-arm64.dtsi)
- [dts/bindings/test/vnd,controller-device-setting.yaml](dts/bindings/test/vnd,controller-device-setting.yaml)
- [dts/bindings/test/vnd,controller.yaml](dts/bindings/test/vnd,controller.yaml)
- [dts/bindings/test/vnd,device-extender.yaml](dts/bindings/test/vnd,device-extender.yaml)
- [dts/bindings/test/vnd,device.yaml](dts/bindings/test/vnd,device.yaml)
- [dts/bindings/test/vnd,phandle-holder.yaml](dts/bindings/test/vnd,phandle-holder.yaml)
- [dts/bindings/test/vnd,test-foreach-reg-unique.yaml](dts/bindings/test/vnd,test-foreach-reg-unique.yaml)
- [dts/bindings/test/vnd,test-foreach-reg.yaml](dts/bindings/test/vnd,test-foreach-reg.yaml)
- [include/zephyr/arch/arm/arm-m-switch.h](include/zephyr/arch/arm/arm-m-switch.h)
- [include/zephyr/arch/arm/cortex_a_r/scripts/linker.ld](include/zephyr/arch/arm/cortex_a_r/scripts/linker.ld)
- [include/zephyr/arch/arm/cortex_m/scripts/linker.ld](include/zephyr/arch/arm/cortex_m/scripts/linker.ld)
- [include/zephyr/arch/arm/mpu/arm_mpu_mem_cfg.h](include/zephyr/arch/arm/mpu/arm_mpu_mem_cfg.h)
- [include/zephyr/arch/arm/thread.h](include/zephyr/arch/arm/thread.h)
- [include/zephyr/arch/arm64/scripts/linker.ld](include/zephyr/arch/arm64/scripts/linker.ld)
- [include/zephyr/arch/mips/linker.ld](include/zephyr/arch/mips/linker.ld)
- [include/zephyr/arch/openrisc/linker.ld](include/zephyr/arch/openrisc/linker.ld)
- [include/zephyr/arch/riscv/common/linker.ld](include/zephyr/arch/riscv/common/linker.ld)
- [include/zephyr/arch/rx/linker.ld](include/zephyr/arch/rx/linker.ld)
- [include/zephyr/arch/x86/memory.ld](include/zephyr/arch/x86/memory.ld)
- [include/zephyr/devicetree.h](include/zephyr/devicetree.h)
- [include/zephyr/devicetree/sram.h](include/zephyr/devicetree/sram.h)
- [include/zephyr/kernel/internal/mm.h](include/zephyr/kernel/internal/mm.h)
- [include/zephyr/linker/linker-tool-gcc.h](include/zephyr/linker/linker-tool-gcc.h)
- [include/zephyr/llext/llext.h](include/zephyr/llext/llext.h)
- [include/zephyr/llext/llext_internal.h](include/zephyr/llext/llext_internal.h)
- [include/zephyr/llext/loader.h](include/zephyr/llext/loader.h)
- [include/zephyr/sys/byteorder.h](include/zephyr/sys/byteorder.h)
- [include/zephyr/toolchain/gcc.h](include/zephyr/toolchain/gcc.h)
- [misc/llext_edk/CMakeLists.txt](misc/llext_edk/CMakeLists.txt)
- [samples/subsys/llext/modules/prj.conf](samples/subsys/llext/modules/prj.conf)
- [scripts/build/gen_offset_header.py](scripts/build/gen_offset_header.py)
- [scripts/ci/check_compliance.py](scripts/ci/check_compliance.py)
- [scripts/coredump/gdbstubs/arch/arm_cortex_m.py](scripts/coredump/gdbstubs/arch/arm_cortex_m.py)
- [scripts/dts/gen_defines.py](scripts/dts/gen_defines.py)
- [scripts/dts/python-devicetree/src/devicetree/dtlib.py](scripts/dts/python-devicetree/src/devicetree/dtlib.py)
- [scripts/dts/python-devicetree/src/devicetree/edtlib.py](scripts/dts/python-devicetree/src/devicetree/edtlib.py)
- [scripts/dts/python-devicetree/tests/test-bindings/min-max-len.yaml](scripts/dts/python-devicetree/tests/test-bindings/min-max-len.yaml)
- [scripts/dts/python-devicetree/tests/test-bindings/min-max.yaml](scripts/dts/python-devicetree/tests/test-bindings/min-max.yaml)
- [scripts/dts/python-devicetree/tests/test-bindings/phandle-array-controller-2.yaml](scripts/dts/python-devicetree/tests/test-bindings/phandle-array-controller-2.yaml)
- [scripts/dts/python-devicetree/tests/test-bindings/props.yaml](scripts/dts/python-devicetree/tests/test-bindings/props.yaml)
- [scripts/dts/python-devicetree/tests/test-wrong-bindings/wrong-address-cells-default.yaml](scripts/dts/python-devicetree/tests/test-wrong-bindings/wrong-address-cells-default.yaml)
- [scripts/dts/python-devicetree/tests/test-wrong-bindings/wrong-size-cells-default.yaml](scripts/dts/python-devicetree/tests/test-wrong-bindings/wrong-size-cells-default.yaml)
- [scripts/dts/python-devicetree/tests/test-wrong-bindings/wrong-status-default.yaml](scripts/dts/python-devicetree/tests/test-wrong-bindings/wrong-status-default.yaml)
- [scripts/dts/python-devicetree/tests/test.dts](scripts/dts/python-devicetree/tests/test.dts)
- [scripts/dts/python-devicetree/tests/test_dtlib.py](scripts/dts/python-devicetree/tests/test_dtlib.py)
- [scripts/dts/python-devicetree/tests/test_edtlib.py](scripts/dts/python-devicetree/tests/test_edtlib.py)
- [scripts/requirements-actions.txt](scripts/requirements-actions.txt)
- [scripts/schemas/build-schema.yml](scripts/schemas/build-schema.yml)
- [subsys/debug/thread_info.c](subsys/debug/thread_info.c)
- [subsys/llext/buf_loader.c](subsys/llext/buf_loader.c)
- [subsys/llext/llext.c](subsys/llext/llext.c)
- [subsys/llext/llext_link.c](subsys/llext/llext_link.c)
- [subsys/llext/llext_load.c](subsys/llext/llext_load.c)
- [subsys/llext/llext_mem.c](subsys/llext/llext_mem.c)
- [tests/benchmarks/sched_queues/testcase.yaml](tests/benchmarks/sched_queues/testcase.yaml)
- [tests/kernel/common/testcase.yaml](tests/kernel/common/testcase.yaml)
- [tests/lib/devicetree/api/app.overlay](tests/lib/devicetree/api/app.overlay)
- [tests/lib/devicetree/api/src/main.c](tests/lib/devicetree/api/src/main.c)
- [tests/subsys/llext/CMakeLists.txt](tests/subsys/llext/CMakeLists.txt)

</details>



## Purpose and Scope

This page provides an overview of Zephyr's build infrastructure, configuration system, and validation pipeline. It covers the interaction between CMake (build orchestration), Kconfig (feature configuration), Devicetree (hardware description), and West (module management), as well as the compliance checking system that enforces project standards.

For detailed information on specific subsystems:
- CMake build orchestration and toolchains: see [CMake Build System](#2.1)
- Kconfig symbol resolution and configuration: see [Kconfig Configuration System](#2.2)
- Devicetree structure and bindings: see [Device Tree System](#2.3)
- CI/CD pipeline and compliance checks: see [CI/CD Pipeline and Compliance Checks](#2.4)
- LLEXT dynamic loading system: see [LLEXT Dynamic Loading System](#2.5)

## Build System Architecture

The Zephyr build system orchestrates multiple configuration and code generation phases before compiling application code. The system is designed to support diverse hardware platforms through abstraction layers while maintaining compile-time optimization. Zephyr uses a dynamic number of linking stages (up to three: `zephyr_pre0`, `zephyr_pre1`, and `zephyr_final`) based on configuration needs like Userspace or Device Dependencies [CMakeLists.txt:44-92]().

```mermaid
graph TB
    subgraph "Input Configuration"
        WEST[west.yml<br/>Module Manifest]
        APP_CONFIG[prj.conf<br/>Application Config]
        BOARD_DTS[board.dts<br/>Hardware Description]
        KCONFIG_FILES[Kconfig Files<br/>Feature Definitions]
    end
    
    subgraph "Build Orchestration"
        CMAKE[CMakeLists.txt<br/>cmake/]
        WEST_TOOL[west build<br/>Meta-tool]
    end
    
    subgraph "Configuration Processing"
        KCONFIG_PROC[Kconfig Processing<br/>kconfiglib]
        DTS_PROC[DTS Processing<br/>scripts/dts/]
        MODULE_PROC[Module Integration<br/>zephyr_module.py]
    end
    
    subgraph "Code Generation"
        AUTOCONF[autoconf.h<br/>Kconfig Symbols]
        DTS_HEADER[devicetree_generated.h<br/>DT Macros]
        SYSCALL_GEN[syscall_list.h<br/>System Calls]
        OFFSET_GEN[offsets.h<br/>Struct Offsets]
    end
    
    subgraph "Build Outputs"
        ZEPHYR_ELF[zephyr.elf]
        ZEPHYR_BIN[zephyr.bin]
        ZEPHYR_HEX[zephyr.hex]
    end
    
    WEST --> WEST_TOOL
    WEST_TOOL --> CMAKE
    APP_CONFIG --> KCONFIG_PROC
    KCONFIG_FILES --> KCONFIG_PROC
    BOARD_DTS --> DTS_PROC
    WEST --> MODULE_PROC
    
    CMAKE --> KCONFIG_PROC
    CMAKE --> DTS_PROC
    CMAKE --> MODULE_PROC
    
    KCONFIG_PROC --> AUTOCONF
    DTS_PROC --> DTS_HEADER
    CMAKE --> SYSCALL_GEN
    CMAKE --> OFFSET_GEN
    
    AUTOCONF --> ZEPHYR_ELF
    DTS_HEADER --> ZEPHYR_ELF
    SYSCALL_GEN --> ZEPHYR_ELF
    OFFSET_GEN --> ZEPHYR_ELF
    
    ZEPHYR_ELF --> ZEPHYR_BIN
    ZEPHYR_ELF --> ZEPHYR_HEX
```

**Sources:** [CMakeLists.txt:44-92](), [Kconfig.zephyr:8-54](), [scripts/ci/check_compliance.py:613-638](), [scripts/dts/python-devicetree/src/devicetree/edtlib.py:9-27]()

## Configuration System Layers

Zephyr employs a multi-layered configuration approach where different aspects of system configuration are managed by specialized tools:

### Kconfig: Feature Configuration

Kconfig provides compile-time feature selection using a hierarchical menu system [Kconfig.zephyr:40-54](). Configuration symbols prefixed with `CONFIG_` control code paths, architecture selection (e.g., `CONFIG_ARM`, `CONFIG_RISCV`), and endianness [arch/Kconfig:21-203]().

| Configuration File | Purpose | Scope |
|-------------------|---------|-------|
| `Kconfig.zephyr` | Root configuration file | Global feature definitions [Kconfig.zephyr:1-54]() |
| `prj.conf` | Application configuration | Per-application settings |
| `arch/Kconfig` | Architecture symbols | Arch-specific options [arch/Kconfig:1-163]() |
| `.config` | Generated merged config | Build output |

**Sources:** [Kconfig.zephyr:1-54](), [arch/Kconfig:1-203]()

### Devicetree: Hardware Description

Devicetree (DTS) describes hardware topology. The `edtlib.py` library provides a high-level interface to parse DTS files and match them against YAML bindings [scripts/dts/python-devicetree/src/devicetree/edtlib.py:9-27]().

**Key Devicetree Macros:**
- `DT_PATH(...)` - Get node identifier for a path [include/zephyr/devicetree.h:141]()
- `DT_NODELABEL(label)` - Get node identifier for a label [include/zephyr/devicetree.h:197]()
- `DT_PROP(node, prop)` - Access property values

**Sources:** [include/zephyr/devicetree.h:84-197](), [scripts/dts/python-devicetree/src/devicetree/edtlib.py:109-197]()

### Integration Pattern

Configuration from both systems is consumed during compilation. For example, architecture-specific features like the ARM Cortex-M context switch are gated by `CONFIG_CPU_HAS_FPU` and `CONFIG_MULTITHREADING` [arch/arm/core/cortex_m/arm-m-switch.c:158-189]().

```mermaid
graph LR
    subgraph "Kconfig Domain"
        KCONFIG_SYM["CONFIG_CPU_HAS_FPU"]
    end
    
    subgraph "Devicetree Domain"
        DT_NODE["serial@40001000"]
        DT_PROP["current-speed = <115200>"]
    end
    
    subgraph "Code Space"
        SWITCH_C["arch/arm/core/cortex_m/arm-m-switch.c"]
        DT_H["include/zephyr/devicetree.h"]
    end
    
    KCONFIG_SYM -->|"IS_ENABLED()"| SWITCH_C
    DT_NODE -->|"DT_NODELABEL()"| DT_H
    DT_PROP -->|"DT_PROP()"| DT_H
```

**Sources:** [arch/arm/core/cortex_m/arm-m-switch.c:188-190](), [include/zephyr/devicetree.h:150-170]()

## Build Process and Toolchain

The build system uses CMake extensions to manage compiler and linker flags [cmake/modules/extensions.cmake:44-165](). It abstracts toolchain-specific commands like `zephyr_compile_options()` and `zephyr_link_libraries()` [cmake/modules/extensions.cmake:111-146]().

### Build Phases and Code Generation

1.  **Configuration**: Kconfig and Devicetree are processed.
2.  **Code Generation**: Headers like `syscall_list.h` and `offsets.h` are generated [CMakeLists.txt:95-102]().
3.  **Compilation**: Sources are compiled into libraries. The `zephyr_interface` library encapsulates global compiler options [CMakeLists.txt:112-118]().
4.  **Linking**: Multiple passes may occur. `zephyr_pre0` and `zephyr_pre1` generate intermediate ELF files to resolve symbol addresses [CMakeLists.txt:47-73]().

**Sources:** [CMakeLists.txt:44-123](), [cmake/modules/extensions.cmake:86-165]()

## Compliance and Validation System

Zephyr maintains high code quality through a comprehensive compliance suite implemented in `scripts/ci/check_compliance.py`.

### Compliance Check Categories

| Check Class | Purpose | Code Reference |
|-------------|---------|----------------|
| `CheckPatch` | Coding style validation | [scripts/ci/check_compliance.py:268]() |
| `KconfigCheck` | Undefined symbol detection | [scripts/ci/check_compliance.py:613]() |
| `DevicetreeBindingsCheck` | Binding property naming | [scripts/ci/check_compliance.py:414]() |
| `LicenseAndCopyrightCheck` | REUSE compliance | [scripts/ci/check_compliance.py:1017]() |

**Sources:** [scripts/ci/check_compliance.py:268-1017]()

### CI/CD Pipeline Integration

The compliance script is integrated into GitHub Actions and produces JUnit XML reports [scripts/ci/check_compliance.py:47-51](). It validates everything from commit messages to vendor prefixes in `board.yml` [scripts/ci/check_compliance.py:327-371]().

```mermaid
graph TB
    subgraph "CI Pipeline Entities"
        COMP_PY["scripts/ci/check_compliance.py"]
        EDTLIB["devicetree.edtlib"]
        MAINTAINERS["get_maintainer.Maintainers"]
    end
    
    subgraph "Validation Targets"
        KCONFIG["arch/Kconfig"]
        DTS["dts/Kconfig"]
        BINDINGS["bindings_properties_allowlist.yaml"]
    end
    
    COMP_PY --> EDTLIB
    COMP_PY --> MAINTAINERS
    EDTLIB --> DTS
    COMP_PY --> KCONFIG
    COMP_PY --> BINDINGS
```

**Sources:** [scripts/ci/check_compliance.py:58-86](), [scripts/ci/check_compliance.py:414-612]()

## Build System Dependencies

The build and documentation systems rely on specific Python and Node.js environments:
- **Core Build**: `pyyaml`, `west`, `pyelftools`.
- **Compliance**: `pylint`, `ruff`, `gitlint`, `yamllint` [scripts/ci/check_compliance.py:45-51]().
- **Documentation**: `sphinx`, `sphinx_rtd_theme`, `mermaid` [doc/conf.py:72-99]().

**Sources:** [doc/conf.py:72-99](), [doc/requirements.txt:1-100](), [scripts/requirements-actions.txt:1-100]()

---

# Page: CMake Build System

# CMake Build System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/devicetree_checks.yml](.github/workflows/devicetree_checks.yml)
- [.github/workflows/hello_world_multiplatform.yaml](.github/workflows/hello_world_multiplatform.yaml)
- [.github/workflows/pylib_tests.yml](.github/workflows/pylib_tests.yml)
- [.github/workflows/scripts_tests.yml](.github/workflows/scripts_tests.yml)
- [.github/workflows/twister_tests.yml](.github/workflows/twister_tests.yml)
- [.github/workflows/west_cmds.yml](.github/workflows/west_cmds.yml)
- [.ruff.toml](.ruff.toml)
- [CMakeLists.txt](CMakeLists.txt)
- [Kconfig.zephyr](Kconfig.zephyr)
- [boards/espressif/common/building-flashing.rst](boards/espressif/common/building-flashing.rst)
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
- [cmake/modules/python.cmake](cmake/modules/python.cmake)
- [cmake/modules/west.cmake](cmake/modules/west.cmake)
- [cmake/modules/zephyr_default.cmake](cmake/modules/zephyr_default.cmake)
- [cmake/sca/eclair/ECL/analysis.ecl](cmake/sca/eclair/ECL/analysis.ecl)
- [cmake/sca/eclair/ECL/deviations.ecl](cmake/sca/eclair/ECL/deviations.ecl)
- [cmake/sca/eclair/ECL/zephyr_common_config.ecl](cmake/sca/eclair/ECL/zephyr_common_config.ecl)
- [cmake/toolchain/iar/Kconfig.defconfig](cmake/toolchain/iar/Kconfig.defconfig)
- [doc/develop/application/index.rst](doc/develop/application/index.rst)
- [doc/develop/getting_started/index.rst](doc/develop/getting_started/index.rst)
- [doc/develop/west/manifest.rst](doc/develop/west/manifest.rst)
- [doc/services/connectivity/networking/networking_with_multiple_instances.rst](doc/services/connectivity/networking/networking_with_multiple_instances.rst)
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
- [include/zephyr/linker/linker-tool-gcc.h](include/zephyr/linker/linker-tool-gcc.h)
- [include/zephyr/sys/byteorder.h](include/zephyr/sys/byteorder.h)
- [include/zephyr/toolchain/gcc.h](include/zephyr/toolchain/gcc.h)
- [misc/llext_edk/CMakeLists.txt](misc/llext_edk/CMakeLists.txt)
- [scripts/build/gen_offset_header.py](scripts/build/gen_offset_header.py)
- [scripts/schemas/build-schema.yml](scripts/schemas/build-schema.yml)
- [scripts/west_commands/build.py](scripts/west_commands/build.py)
- [scripts/west_commands/build_helpers.py](scripts/west_commands/build_helpers.py)
- [scripts/west_commands/export.py](scripts/west_commands/export.py)
- [scripts/west_commands/flash.py](scripts/west_commands/flash.py)
- [scripts/west_commands/run_common.py](scripts/west_commands/run_common.py)
- [scripts/west_commands/runners/core.py](scripts/west_commands/runners/core.py)
- [scripts/west_commands/runners/esp32.py](scripts/west_commands/runners/esp32.py)
- [scripts/west_commands/runners/jlink.py](scripts/west_commands/runners/jlink.py)
- [scripts/west_commands/runners/lldbac.py](scripts/west_commands/runners/lldbac.py)
- [scripts/west_commands/runners/openocd.py](scripts/west_commands/runners/openocd.py)
- [scripts/west_commands/runners/spi_burn.py](scripts/west_commands/runners/spi_burn.py)
- [scripts/west_commands/sdk.py](scripts/west_commands/sdk.py)
- [scripts/west_commands/sign.py](scripts/west_commands/sign.py)
- [scripts/west_commands/tests/conftest.py](scripts/west_commands/tests/conftest.py)
- [scripts/west_commands/tests/test_build.py](scripts/west_commands/tests/test_build.py)
- [scripts/west_commands/tests/test_esp32.py](scripts/west_commands/tests/test_esp32.py)
- [scripts/west_commands/tests/test_openocd.py](scripts/west_commands/tests/test_openocd.py)
- [scripts/west_commands/tests/west_build/test_dir_fmt.py](scripts/west_commands/tests/west_build/test_dir_fmt.py)
- [scripts/west_commands/zcmake.py](scripts/west_commands/zcmake.py)
- [soc/raspberrypi/rpi_pico/rp2350/Kconfig](soc/raspberrypi/rpi_pico/rp2350/Kconfig)
- [tests/kernel/common/testcase.yaml](tests/kernel/common/testcase.yaml)

</details>



## Purpose and Scope

This document details the CMake-based build system that orchestrates compilation, linking, and binary generation for Zephyr RTOS applications. The system provides toolchain abstraction (GCC, Clang, IAR), multi-stage linking, automated code generation, and integration of external modules.

For Kconfig configuration system details, see [Kconfig Configuration System](#2.2). For Device Tree processing, see [Device Tree System](#2.3). For CI/CD and compliance checking, see [2.4 CI/CD Pipeline and Compliance Checks]().

## Build System Architecture

The Zephyr build system uses CMake as the orchestration layer, coordinating three primary configuration systems (Kconfig, Device Tree, CMake) to produce final binaries. The build proceeds through distinct phases: configuration, code generation, compilation, linking, and post-processing.

```mermaid
graph TB
    subgraph "Entry Point"
        APP_CMAKE["Application<br/>CMakeLists.txt"]
        ZEPHYR_CMAKE["CMakeLists.txt<br/>(Zephyr Base)"]
    end
    
    subgraph "Configuration Phase"
        KCONFIG_PROC["Kconfig Processing<br/>Kconfig.zephyr"]
        DTS_PROC["DTS Processing<br/>dts/Kconfig"]
        TOOLCHAIN_SEL["Toolchain Selection<br/>cmake/compiler/*"]
        MODULE_INT["Module Integration<br/>west.yml"]
    end
    
    subgraph "Code Generation"
        AUTOCONF["autoconf.h<br/>CONFIG_* macros"]
        DTS_H["devicetree.h<br/>DT_* macros"]
        SYSCALL_H["syscall_list.h"]
        OFFSETS_H["offsets.h"]
        VERSION_H["version.h"]
    end
    
    subgraph "Compilation Targets"
        ZEPHYR_INTERFACE["zephyr_interface<br/>INTERFACE library"]
        ZEPHYR_LIB["zephyr<br/>library"]
        SYSCALLS_INTERFACE["syscalls_interface<br/>INTERFACE library"]
    end
    
    subgraph "Linking Stages"
        ZEPHYR_PRE0["zephyr_pre0.elf"]
        ZEPHYR_PRE1["zephyr_pre1.elf"]
        ZEPHYR_FINAL["zephyr_final.elf"]
    end
    
    APP_CMAKE --> ZEPHYR_CMAKE
    ZEPHYR_CMAKE --> KCONFIG_PROC
    ZEPHYR_CMAKE --> DTS_PROC
    ZEPHYR_CMAKE --> TOOLCHAIN_SEL
    ZEPHYR_CMAKE --> MODULE_INT
    
    KCONFIG_PROC --> AUTOCONF
    DTS_PROC --> DTS_H
    TOOLCHAIN_SEL --> SYSCALL_H
    TOOLCHAIN_SEL --> OFFSETS_H
    TOOLCHAIN_SEL --> VERSION_H
    
    AUTOCONF --> ZEPHYR_INTERFACE
    DTS_H --> ZEPHYR_INTERFACE
    SYSCALL_H --> SYSCALLS_INTERFACE
    OFFSETS_H --> ZEPHYR_LIB
    
    ZEPHYR_INTERFACE --> ZEPHYR_LIB
    SYSCALLS_INTERFACE --> ZEPHYR_LIB
    
    ZEPHYR_LIB --> ZEPHYR_PRE0
    ZEPHYR_PRE0 --> ZEPHYR_PRE1
    ZEPHYR_PRE1 --> ZEPHYR_FINAL
```

**Sources:** [CMakeLists.txt:1-150](), [Kconfig.zephyr:1-53]()

## CMake Build Orchestration

The top-level `CMakeLists.txt` serves as the build orchestrator but is **not** the entry point. Applications must invoke CMake from their own `CMakeLists.txt` that includes Zephyr as a dependency. The system enforces this by checking `ZEPHYR_BINARY_DIR` at [CMakeLists.txt:14-22]().

### Core Library Targets

Three fundamental CMake library targets structure the build:

| Target | Type | Purpose |
|--------|------|---------|
| `zephyr_interface` | INTERFACE | Encapsulates global compiler options, include paths, and defines [CMakeLists.txt:117-118]() |
| `zephyr` | STATIC | Main catch-all library for Zephyr source files [CMakeLists.txt:122]() |
| `syscalls_interface` | INTERFACE | Tracks files containing syscall prototypes [CMakeLists.txt:108]() |

The `zephyr_interface` library provides compilation flags to all targets. The `zephyr` library is created using `zephyr_library_named(zephyr)` and links against `zephyr_interface`.

### Include Path Configuration

The build system establishes include paths at [CMakeLists.txt:128-133]():

```cmake
zephyr_include_directories(
  include
  ${PROJECT_BINARY_DIR}/include/generated
  ${USERINCLUDE}
  ${STDINCLUDE}
)
```

The generated include directory contains all code-generated headers (`autoconf.h`, `devicetree.h`, etc.).

**Sources:** [CMakeLists.txt:14-133]()

## Multi-Stage Linking Architecture

Zephyr implements dynamic linking stages based on build configuration requirements. The system uses up to three linking passes to handle code generation dependencies like ISR tables and kernel objects.

```mermaid
graph LR
    subgraph "Stage Variables"
        CLP["ZEPHYR_CURRENT_LINKER_PASS<br/>=0,1,2"]
        CLCMD["ZEPHYR_CURRENT_LINKER_CMD<br/>linker_zephyr_preN.cmd"]
        CLSE["ZEPHYR_LINK_STAGE_EXECUTABLE<br/>zephyr_preN"]
    end
    
    subgraph "Linking Decisions"
        CONFIG_DEVICE_DEPS["CONFIG_DEVICE_DEPS"]
        CONFIG_GEN_ISR["CONFIG_GEN_ISR_TABLES"]
        CONFIG_USERSPACE["CONFIG_USERSPACE"]
    end
    
    subgraph "Linking Stages"
        PRE0["zephyr_pre0<br/>Initial link<br/>sections may resize"]
        PRE1["zephyr_pre1<br/>Fixed sections<br/>generate ISR/KOBJECT"]
        FINAL["zephyr_final<br/>Final image"]
    end
    
    subgraph "Prebuilt Target"
        PREBUILT["ZEPHYR_PREBUILT_EXECUTABLE<br/>= pre1 or pre0"]
    end
    
    CONFIG_DEVICE_DEPS --> PRE1
    CONFIG_GEN_ISR --> PRE1
    CONFIG_USERSPACE --> PRE1
    
    PRE0 --> PRE1
    PRE1 --> FINAL
    
    CONFIG_USERSPACE -.sets.-> PREBUILT
    CONFIG_DEVICE_DEPS -.sets.-> PREBUILT
```

### Linking Stage Logic

The number of linking stages is determined at [CMakeLists.txt:87-92]():

- **Single stage**: When neither `CONFIG_USERSPACE` nor `CONFIG_DEVICE_DEPS` is enabled, `zephyr_pre0` maps directly to `zephyr_final`.
- **Three stages**: `zephyr_pre0` → `zephyr_pre1` → `zephyr_final`.

The `ZEPHYR_PREBUILT_EXECUTABLE` variable points to the penultimate stage ([CMakeLists.txt:87-92]()):
- Set to `zephyr_pre1` when `CONFIG_USERSPACE` or `CONFIG_DEVICE_DEPS` is enabled.
- Set to `zephyr_pre0` otherwise.

### Stage-Specific Characteristics

| Stage | Section Sizes | Address Stability | Purpose |
|-------|--------------|-------------------|---------|
| `zephyr_pre0` | May resize | Addresses may relocate | First linking stage [CMakeLists.txt:48-66]() |
| `zephyr_pre1` | Fixed | All section sizes fixed | Used for ISR tables/Kobjects [CMakeLists.txt:49-67]() |
| `zephyr_final` | Fixed | Final | Final image [CMakeLists.txt:50-68]() |

**Sources:** [CMakeLists.txt:44-92]()

## Toolchain Abstraction Layer

The build system abstracts compiler and linker capabilities through CMake target properties. This enables support for multiple toolchains (GCC, Clang, IAR) without conditional logic in application code.

```mermaid
graph TB
    subgraph "Toolchain Selection"
        ZEPHYR_TOOLCHAIN_VARIANT["ZEPHYR_TOOLCHAIN_VARIANT<br/>env variable"]
        TOOLCHAIN_KCONFIG["TOOLCHAIN_KCONFIG_DIR<br/>Kconfig.zephyr:36"]
    end
    
    subgraph "Compiler Targets"
        COMPILER["compiler<br/>target"]
        COMPILER_CPP["compiler-cpp<br/>target"]
        ASM_TARGET["asm<br/>target"]
        LINKER_TARGET["linker<br/>target"]
    end
    
    subgraph "Property Logic"
        STRICT_AL["no_strict_aliasing<br/>CMakeLists.txt:161"]
        WARN_ERR["warnings_as_errors<br/>CMakeLists.txt:166"]
    end
    
    ZEPHYR_TOOLCHAIN_VARIANT --> COMPILER
    TOOLCHAIN_KCONFIG --> COMPILER
    COMPILER --> STRICT_AL
    COMPILER --> WARN_ERR
    LINKER_TARGET --> WARN_ERR
```

### Compiler Property System

Compiler flags are retrieved from target properties using generator expressions. For example, strict aliasing is disabled at [CMakeLists.txt:161-162]():

```cmake
zephyr_compile_options($<$<COMPILE_LANGUAGE:C>:$<TARGET_PROPERTY:compiler,no_strict_aliasing>>)
zephyr_compile_options($<$<COMPILE_LANGUAGE:CXX>:$<TARGET_PROPERTY:compiler-cpp,no_strict_aliasing>>)
```

If `CONFIG_COMPILER_WARNINGS_AS_ERRORS` is set, the system applies the `warnings_as_errors` property to C, CXX, ASM, and the linker [CMakeLists.txt:165-170]().

### Toolchain Integration

Toolchain-specific behavior is defined in `cmake/compiler/` and `cmake/linker/`. For example, GCC-specific definitions are found in [include/zephyr/toolchain/gcc.h](). The build system also supports custom toolchains via `TOOLCHAIN_USE_CUSTOM` which defines `__TOOLCHAIN_CUSTOM__` [CMakeLists.txt:156-158]().

**Sources:** [CMakeLists.txt:150-170](), [Kconfig.zephyr:35-37](), [cmake/modules/extensions.cmake:110-128]()

## Compiler and Linker Flag Management

Zephyr provides a set of CMake extensions in [cmake/modules/extensions.cmake]() to manage flags globally or per-library.

### Core Extensions

| Function | Purpose | Implementation |
|----------|---------|----------------|
| `zephyr_compile_options` | Adds options to `zephyr_interface` | [cmake/modules/extensions.cmake:110-127]() |
| `zephyr_compile_definitions` | Adds definitions to `zephyr_interface` | [cmake/modules/extensions.cmake:106-109]() |
| `zephyr_include_directories` | Adds include paths to `zephyr_interface` | [cmake/modules/extensions.cmake:96-99]() |
| `zephyr_link_libraries` | Adds link libraries/options | [cmake/modules/extensions.cmake:130-146]() |

### Linker Script and Memory Layout

Linker scripts are generated or selected based on the architecture. The build system makes Kconfig variables available to the linker script generator at [CMakeLists.txt:75]():

```cmake
zephyr_linker_include_generated(KCONFIG ${CMAKE_CURRENT_BINARY_DIR}/.config)
```

For ARM Cortex-M, the linker script [include/zephyr/arch/arm/cortex_m/scripts/linker.ld]() handles memory regions defined in Kconfig:
- `ROM_ADDR`: Calculated from `CONFIG_FLASH_BASE_ADDRESS` + `CONFIG_FLASH_LOAD_OFFSET` [include/zephyr/arch/arm/cortex_m/scripts/linker.ld:54]().
- `ROM_SIZE`: Derived from `CONFIG_FLASH_LOAD_SIZE` [include/zephyr/arch/arm/cortex_m/scripts/linker.ld:57-61]().
- `RAM_ADDR` / `RAM_SIZE`: Pulled from Devicetree chosen nodes `zephyr,sram` [include/zephyr/arch/arm/cortex_m/scripts/linker.ld:64-65]().

**Sources:** [cmake/modules/extensions.cmake:86-165](), [include/zephyr/arch/arm/cortex_m/scripts/linker.ld:21-65](), [Kconfig.zephyr:131-155]()

## West Build Orchestration

The `west build` command acts as a convenience wrapper around CMake and the underlying build tool (Ninja or Make).

### Build Process Flow

```mermaid
graph TB
    subgraph "West Command"
        WEST_BUILD["scripts/west_commands/build.py"]
        ZCMAKE["scripts/west_commands/zcmake.py"]
    end
    
    subgraph "Execution"
        RUN_CMAKE["run_cmake()"]
        RUN_BUILD["run_build()"]
    end
    
    subgraph "Configuration Discovery"
        FIND_BUILD_DIR["find_build_dir()"]
        LOAD_DOMAINS["load_domains()"]
    end

    WEST_BUILD --> FIND_BUILD_DIR
    WEST_BUILD --> LOAD_DOMAINS
    WEST_BUILD --> ZCMAKE
    ZCMAKE --> RUN_CMAKE
    ZCMAKE --> RUN_BUILD
```

### Key Components

1.  **`Build` Class**: Defined in [scripts/west_commands/build.py:92](), it handles argument parsing for `--board`, `--build-dir`, and `--cmake-opt`.
2.  **Pristine Handling**: The `-p` option controls whether the build directory is cleaned before building [scripts/west_commands/build.py:59-64]().
3.  **Domain Support**: For sysbuild (multi-image) builds, `west build` manages multiple "domains" [scripts/west_commands/build.py:154-156]().
4.  **Build Configuration**: The `BuildConfiguration` class in [scripts/west_commands/runners/core.py:160]() provides access to `.config` and the pickled Devicetree (`edt.pickle`).

**Sources:** [scripts/west_commands/build.py:37-175](), [scripts/west_commands/runners/core.py:160-215](), [scripts/west_commands/run_common.py:148-175]()

## Binary Runners and Post-Processing

After the ELF file is produced, Zephyr uses "runners" to flash or debug the target.

### Runner Architecture

Runners are implemented as Python classes inheriting from `ZephyrBinaryRunner` [scripts/west_commands/runners/core.py:10]().

- **OpenOCD**: Supports `flash`, `debug`, and `rtt` [scripts/west_commands/runners/openocd.py:143-145]().
- **QEMU**: Integrated via CMake targets like `run_qemu` [cmake/emu/qemu.cmake:47-50](). It handles console redirection to pipes or TTYs [cmake/emu/qemu.cmake:66-82]().

### Image Signing

The `west sign` command automates creating signed binaries for bootloaders like MCUboot [scripts/west_commands/sign.py:27-41](). It uses tool-specific logic (e.g., `rimage`, `picotool`) to process the `zephyr.bin` or `zephyr.hex` files [scripts/west_commands/sign.py:104-106]().

**Sources:** [scripts/west_commands/runners/core.py:10-50](), [scripts/west_commands/runners/openocd.py:52-145](), [cmake/emu/qemu.cmake:1-120](), [scripts/west_commands/sign.py:81-140]()

---

# Page: Kconfig Configuration System

# Kconfig Configuration System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [arch/Kconfig](arch/Kconfig)
- [arch/arc/core/fault.c](arch/arc/core/fault.c)
- [arch/arc/core/mpu/arc_core_mpu.c](arch/arc/core/mpu/arc_core_mpu.c)
- [arch/arc/core/smp.c](arch/arc/core/smp.c)
- [arch/arc/core/timestamp.c](arch/arc/core/timestamp.c)
- [arch/arc/core/tls.c](arch/arc/core/tls.c)
- [arch/arc/include/swap_macros.h](arch/arc/include/swap_macros.h)
- [arch/arm/Kconfig](arch/arm/Kconfig)
- [arch/arm/core/CMakeLists.txt](arch/arm/core/CMakeLists.txt)
- [arch/arm/core/Kconfig](arch/arm/core/Kconfig)
- [arch/arm/core/arm9/Kconfig](arch/arm/core/arm9/Kconfig)
- [arch/arm/core/cortex_a_r/thread.c](arch/arm/core/cortex_a_r/thread.c)
- [arch/arm/core/cortex_m/CMakeLists.txt](arch/arm/core/cortex_m/CMakeLists.txt)
- [arch/arm/core/cortex_m/Kconfig](arch/arm/core/cortex_m/Kconfig)
- [arch/arm/core/cortex_m/arm-m-switch.c](arch/arm/core/cortex_m/arm-m-switch.c)
- [arch/arm/core/cortex_m/coredump.c](arch/arm/core/cortex_m/coredump.c)
- [arch/arm/core/cortex_m/fault.c](arch/arm/core/cortex_m/fault.c)
- [arch/arm/core/cortex_m/fault_s.S](arch/arm/core/cortex_m/fault_s.S)
- [arch/arm/core/cortex_m/svc.S](arch/arm/core/cortex_m/svc.S)
- [arch/arm/core/cortex_m/swap_helper.S](arch/arm/core/cortex_m/swap_helper.S)
- [arch/arm/core/cortex_m/thread.c](arch/arm/core/cortex_m/thread.c)
- [arch/arm/core/cortex_m/vector_table.S](arch/arm/core/cortex_m/vector_table.S)
- [arch/arm/core/elf.c](arch/arm/core/elf.c)
- [arch/arm/core/fatal.c](arch/arm/core/fatal.c)
- [arch/arm/core/mmu/Kconfig](arch/arm/core/mmu/Kconfig)
- [arch/arm/core/mpu/arm_core_mpu.c](arch/arm/core/mpu/arm_core_mpu.c)
- [arch/arm/core/offsets/offsets_aarch32.c](arch/arm/core/offsets/offsets_aarch32.c)
- [arch/arm/core/stacktrace.c](arch/arm/core/stacktrace.c)
- [arch/arm/core/tls.c](arch/arm/core/tls.c)
- [arch/arm/core/userspace.S](arch/arm/core/userspace.S)
- [arch/arm/include/cortex_m/kernel_arch_func.h](arch/arm/include/cortex_m/kernel_arch_func.h)
- [arch/arm64/core/fpu.c](arch/arm64/core/fpu.c)
- [arch/riscv/Kconfig](arch/riscv/Kconfig)
- [arch/riscv/core/fatal.c](arch/riscv/core/fatal.c)
- [arch/riscv/core/fpu.c](arch/riscv/core/fpu.c)
- [arch/riscv/core/isr.S](arch/riscv/core/isr.S)
- [arch/riscv/core/pmp.S](arch/riscv/core/pmp.S)
- [arch/riscv/core/pmp.c](arch/riscv/core/pmp.c)
- [arch/riscv/core/reset.S](arch/riscv/core/reset.S)
- [arch/riscv/core/smp.c](arch/riscv/core/smp.c)
- [arch/riscv/core/switch.S](arch/riscv/core/switch.S)
- [arch/riscv/core/thread.c](arch/riscv/core/thread.c)
- [arch/riscv/core/tls.c](arch/riscv/core/tls.c)
- [arch/riscv/include/kernel_arch_func.h](arch/riscv/include/kernel_arch_func.h)
- [boards/nxp/lpcxpresso55s69/Kconfig.defconfig](boards/nxp/lpcxpresso55s69/Kconfig.defconfig)
- [cmake/compiler/compiler_flags_template.cmake](cmake/compiler/compiler_flags_template.cmake)
- [cmake/compiler/gcc/compiler_flags.cmake](cmake/compiler/gcc/compiler_flags.cmake)
- [cmake/linker_script/common/thread-local-storage.cmake](cmake/linker_script/common/thread-local-storage.cmake)
- [doc/zephyr.doxyfile.in](doc/zephyr.doxyfile.in)
- [drivers/gpio/gpio_handlers.c](drivers/gpio/gpio_handlers.c)
- [drivers/i2c/CMakeLists.txt](drivers/i2c/CMakeLists.txt)
- [drivers/i2c/Kconfig](drivers/i2c/Kconfig)
- [drivers/i2c/Kconfig.ameba](drivers/i2c/Kconfig.ameba)
- [drivers/i2c/Kconfig.bcm2711](drivers/i2c/Kconfig.bcm2711)
- [drivers/i2c/i2c_ameba.c](drivers/i2c/i2c_ameba.c)
- [drivers/i2c/i2c_bcm2711.c](drivers/i2c/i2c_bcm2711.c)
- [drivers/i2c/i2c_common.c](drivers/i2c/i2c_common.c)
- [drivers/serial/Kconfig.virtio_console](drivers/serial/Kconfig.virtio_console)
- [dts/bindings/i2c/brcm,bcm2711-i2c.yaml](dts/bindings/i2c/brcm,bcm2711-i2c.yaml)
- [include/zephyr/arch/arm/arm-m-switch.h](include/zephyr/arch/arm/arm-m-switch.h)
- [include/zephyr/arch/arm/thread.h](include/zephyr/arch/arm/thread.h)
- [include/zephyr/arch/riscv/arch.h](include/zephyr/arch/riscv/arch.h)
- [include/zephyr/arch/riscv/csr.h](include/zephyr/arch/riscv/csr.h)
- [include/zephyr/arch/riscv/icsr.h](include/zephyr/arch/riscv/icsr.h)
- [include/zephyr/bluetooth/buf.h](include/zephyr/bluetooth/buf.h)
- [include/zephyr/drivers/dma.h](include/zephyr/drivers/dma.h)
- [include/zephyr/drivers/dma/sf32lb.h](include/zephyr/drivers/dma/sf32lb.h)
- [include/zephyr/drivers/entropy.h](include/zephyr/drivers/entropy.h)
- [include/zephyr/drivers/gpio.h](include/zephyr/drivers/gpio.h)
- [include/zephyr/drivers/i2c.h](include/zephyr/drivers/i2c.h)
- [include/zephyr/drivers/sensor.h](include/zephyr/drivers/sensor.h)
- [include/zephyr/linker/linker-defs.h](include/zephyr/linker/linker-defs.h)
- [include/zephyr/linker/thread-local-storage.ld](include/zephyr/linker/thread-local-storage.ld)
- [include/zephyr/llext/llext.h](include/zephyr/llext/llext.h)
- [include/zephyr/llext/llext_internal.h](include/zephyr/llext/llext_internal.h)
- [include/zephyr/llext/loader.h](include/zephyr/llext/loader.h)
- [include/zephyr/pm/device.h](include/zephyr/pm/device.h)
- [include/zephyr/pm/device_runtime.h](include/zephyr/pm/device_runtime.h)
- [include/zephyr/pm/policy.h](include/zephyr/pm/policy.h)
- [include/zephyr/toolchain.h](include/zephyr/toolchain.h)
- [include/zephyr/toolchain/llvm.h](include/zephyr/toolchain/llvm.h)
- [kernel/Kconfig](kernel/Kconfig)
- [kernel/compiler_stack_protect.c](kernel/compiler_stack_protect.c)
- [kernel/include/kernel_tls.h](kernel/include/kernel_tls.h)
- [kernel/init.c](kernel/init.c)
- [kernel/userspace/Kconfig](kernel/userspace/Kconfig)
- [kernel/userspace/Kconfig.mem_domain](kernel/userspace/Kconfig.mem_domain)
- [lib/os/Kconfig](lib/os/Kconfig)
- [lib/os/Kconfig.atomics](lib/os/Kconfig.atomics)
- [lib/os/atomic_c.c](lib/os/atomic_c.c)
- [lib/os/boot_args.c](lib/os/boot_args.c)
- [lib/os/boot_banner.c](lib/os/boot_banner.c)
- [modules/hal_nordic/nrf_802154/radio/platform/nrf_802154_random_zephyr.c](modules/hal_nordic/nrf_802154/radio/platform/nrf_802154_random_zephyr.c)
- [modules/mbedtls/CMakeLists.txt](modules/mbedtls/CMakeLists.txt)
- [modules/mbedtls/Kconfig](modules/mbedtls/Kconfig)
- [modules/mbedtls/Kconfig.ciphersuites](modules/mbedtls/Kconfig.ciphersuites)
- [modules/mbedtls/Kconfig.deprecated](modules/mbedtls/Kconfig.deprecated)
- [modules/mbedtls/Kconfig.mbedtls](modules/mbedtls/Kconfig.mbedtls)
- [modules/mbedtls/Kconfig.tf-psa-crypto](modules/mbedtls/Kconfig.tf-psa-crypto)
- [modules/mbedtls/configs/config-mbedtls.h](modules/mbedtls/configs/config-mbedtls.h)
- [modules/mbedtls/configs/config-tf-psa-crypto.h](modules/mbedtls/configs/config-tf-psa-crypto.h)
- [modules/mbedtls/legacy_support.cmake](modules/mbedtls/legacy_support.cmake)
- [modules/mbedtls/zephyr_entropy.c](modules/mbedtls/zephyr_entropy.c)
- [modules/mbedtls/zephyr_init.c](modules/mbedtls/zephyr_init.c)
- [samples/boards/st/power_mgmt/suspend_to_ram/src/main.c](samples/boards/st/power_mgmt/suspend_to_ram/src/main.c)
- [samples/net/cloud/aws_iot_mqtt/prj.conf](samples/net/cloud/aws_iot_mqtt/prj.conf)
- [samples/net/cloud/mqtt_azure/prj.conf](samples/net/cloud/mqtt_azure/prj.conf)
- [samples/net/lwm2m_client/overlay-dtls-cert.conf](samples/net/lwm2m_client/overlay-dtls-cert.conf)
- [samples/net/mqtt_publisher/src/main.c](samples/net/mqtt_publisher/src/main.c)
- [samples/net/mqtt_publisher/src/test_certs.h](samples/net/mqtt_publisher/src/test_certs.h)
- [samples/net/secure_mqtt_sensor_actuator/prj.conf](samples/net/secure_mqtt_sensor_actuator/prj.conf)
- [samples/net/sockets/big_http_download/overlay-tls.conf](samples/net/sockets/big_http_download/overlay-tls.conf)
- [samples/subsys/llext/modules/prj.conf](samples/subsys/llext/modules/prj.conf)
- [samples/subsys/mgmt/hawkbit/overlay-tls.conf](samples/subsys/mgmt/hawkbit/overlay-tls.conf)
- [samples/subsys/mgmt/mcumgr/smp_svr/udp-dtls.conf](samples/subsys/mgmt/mcumgr/smp_svr/udp-dtls.conf)
- [samples/tfm_integration/psa_crypto/prj.conf](samples/tfm_integration/psa_crypto/prj.conf)
- [scripts/build/gen_relocate_app.py](scripts/build/gen_relocate_app.py)
- [scripts/coredump/gdbstubs/arch/arm_cortex_m.py](scripts/coredump/gdbstubs/arch/arm_cortex_m.py)
- [soc/st/stm32/stm32wbax/hci_if/linklayer_plat_adapt.c](soc/st/stm32/stm32wbax/hci_if/linklayer_plat_adapt.c)
- [soc/st/stm32/stm32wbax/hci_if/sys_wireless_plat.c](soc/st/stm32/stm32wbax/hci_if/sys_wireless_plat.c)
- [subsys/bluetooth/controller/ll_sw/openisa/lll/lll.c](subsys/bluetooth/controller/ll_sw/openisa/lll/lll.c)
- [subsys/debug/thread_info.c](subsys/debug/thread_info.c)
- [subsys/llext/buf_loader.c](subsys/llext/buf_loader.c)
- [subsys/llext/llext.c](subsys/llext/llext.c)
- [subsys/llext/llext_link.c](subsys/llext/llext_link.c)
- [subsys/llext/llext_load.c](subsys/llext/llext_load.c)
- [subsys/llext/llext_mem.c](subsys/llext/llext_mem.c)
- [subsys/pm/device_runtime.c](subsys/pm/device_runtime.c)
- [subsys/pm/policy/policy_events.c](subsys/pm/policy/policy_events.c)
- [subsys/portability/posix/c_lib_ext/getentropy.c](subsys/portability/posix/c_lib_ext/getentropy.c)
- [subsys/random/random_entropy_device.c](subsys/random/random_entropy_device.c)
- [subsys/secure_storage/CMakeLists.txt](subsys/secure_storage/CMakeLists.txt)
- [subsys/secure_storage/include/internal/zephyr/secure_storage/its/common.h](subsys/secure_storage/include/internal/zephyr/secure_storage/its/common.h)
- [subsys/secure_storage/include/psa/internal_trusted_storage.h](subsys/secure_storage/include/psa/internal_trusted_storage.h)
- [subsys/secure_storage/src/its/transform/aead.c](subsys/secure_storage/src/its/transform/aead.c)
- [tests/benchmarks/sched_queues/testcase.yaml](tests/benchmarks/sched_queues/testcase.yaml)
- [tests/bluetooth/host/crypto/CMakeLists.txt](tests/bluetooth/host/crypto/CMakeLists.txt)
- [tests/bluetooth/mesh/brg/CMakeLists.txt](tests/bluetooth/mesh/brg/CMakeLists.txt)
- [tests/bluetooth/mesh/delayable_msg/CMakeLists.txt](tests/bluetooth/mesh/delayable_msg/CMakeLists.txt)
- [tests/bluetooth/mesh/net/CMakeLists.txt](tests/bluetooth/mesh/net/CMakeLists.txt)
- [tests/bluetooth/mesh/rpl/CMakeLists.txt](tests/bluetooth/mesh/rpl/CMakeLists.txt)
- [tests/crypto/crypto_hash/prj_mtls_shim.conf](tests/crypto/crypto_hash/prj_mtls_shim.conf)
- [tests/misc/check_init_priorities/validate_check_init_priorities_output.py](tests/misc/check_init_priorities/validate_check_init_priorities_output.py)
- [tests/net/lib/lwm2m/lwm2m_engine/CMakeLists.txt](tests/net/lib/lwm2m/lwm2m_engine/CMakeLists.txt)
- [tests/net/lib/wifi_credentials_backend_psa/CMakeLists.txt](tests/net/lib/wifi_credentials_backend_psa/CMakeLists.txt)
- [tests/net/socket/tls/prj.conf](tests/net/socket/tls/prj.conf)
- [tests/net/socket/tls_configurations/prj.conf](tests/net/socket/tls_configurations/prj.conf)
- [tests/subsys/llext/CMakeLists.txt](tests/subsys/llext/CMakeLists.txt)
- [tests/subsys/openthread/prj.conf](tests/subsys/openthread/prj.conf)

</details>



## Purpose and Scope

The Kconfig Configuration System is Zephyr's compile-time configuration mechanism that controls feature selection, driver inclusion, and build options through hierarchical text-based configuration files. It processes Kconfig symbol definitions and user configuration choices to generate C preprocessor defines (`CONFIG_*` macros) that control conditional compilation throughout the codebase.

This page covers Kconfig's role in the build system, symbol resolution, dependency checking, and validation.

## System Architecture

The Kconfig system follows a multi-stage pipeline: (1) Kconfig files from various sources are parsed by `kconfiglib`, (2) symbols are collected into a symbol table, (3) dependencies and `select` statements are resolved, (4) default values are applied based on priority, (5) the final `.config` is generated, and (6) `autoconf.h` is created with `CONFIG_*` defines for C code consumption.

```mermaid
graph TB
    subgraph "Configuration Input Sources"
        KCONFIG_ZEPHYR["Kconfig.zephyr<br/>Top-level file"]
        BOARD_KCONFIG["Board Kconfig.defconfig<br/>Board defaults"]
        SOC_KCONFIG["SoC Kconfig<br/>SoC definitions"]
        DRIVER_KCONFIG["Driver Kconfig files<br/>Feature symbols"]
        MODULE_KCONFIG["Module Kconfig<br/>External modules"]
        USER_PRJCONF["prj.conf<br/>User configuration"]
    end
    
    subgraph "Kconfig Processing - scripts/kconfig"
        KCONFIGLIB["kconfiglib.Kconfig<br/>Python parser"]
        SYMBOL_TABLE["Symbol Table<br/>All CONFIG_* symbols"]
        DEP_RESOLVER["Dependency Resolver<br/>Select/depends processing"]
        DEFAULT_HANDLER["Default Value Handler<br/>Priority resolution"]
    end
    
    subgraph "Generated Outputs"
        DOTCONFIG[".config<br/>Final configuration"]
        AUTOCONF_H["autoconf.h<br/>C preprocessor defines"]
        KCONFIG_ENV["Kconfig environment<br/>Build variables"]
    end
    
    subgraph "Compliance Validation - check_compliance.py"
        KCONFIG_CHECK["KconfigCheck class"]
        UNDEF_CHECK["Undefined symbol check"]
        REDEFINED_CHECK["Redefinition check"]
        BOOL_PROMPT_CHECK["Boolean prompt check"]
    end
    
    KCONFIG_ZEPHYR --> KCONFIGLIB
    BOARD_KCONFIG --> KCONFIGLIB
    SOC_KCONFIG --> KCONFIGLIB
    DRIVER_KCONFIG --> KCONFIGLIB
    MODULE_KCONFIG --> KCONFIGLIB
    USER_PRJCONF --> KCONFIGLIB
    
    KCONFIGLIB --> SYMBOL_TABLE
    SYMBOL_TABLE --> DEP_RESOLVER
    DEP_RESOLVER --> DEFAULT_HANDLER
    
    DEFAULT_HANDLER --> DOTCONFIG
    DOTCONFIG --> AUTOCONF_H
    DOTCONFIG --> KCONFIG_ENV
    
    DOTCONFIG --> KCONFIG_CHECK
    KCONFIG_CHECK --> UNDEF_CHECK
    KCONFIG_CHECK --> REDEFINED_CHECK
    KCONFIG_CHECK --> BOOL_PROMPT_CHECK
```

**Kconfig Configuration System Architecture**

Sources: [scripts/ci/check_compliance.py:670-932](), [arch/Kconfig:1-20]()

## Kconfig Symbol Types and Semantics

Zephyr uses standard Kconfig symbol types (bool, int, string, hex) with specific resolution rules. Boolean symbols compile to `#define CONFIG_SYMBOL 1` when enabled.

### Common Symbol Properties
*   **`select`**: Forces a symbol to `y`. Used for mandatory dependencies (e.g., `MBEDTLS_PEM_PARSE_C` selects `MBEDTLS_BASE64_C` [modules/mbedtls/Kconfig.tf-psa-crypto:195-197]()).
*   **`imply`**: A "weak" select; enables a symbol by default but allows the user to override it (e.g., `MBEDTLS_DEBUG` implies `MBEDTLS_DEBUG_C` [modules/mbedtls/Kconfig:82-84]()).
*   **`depends on`**: Restricts a symbol's visibility and availability based on another symbol's state (e.g., `RISCV_GP` depends on `RISCV_SOC_HAS_GP_RELATIVE_ADDRESSING` [arch/riscv/Kconfig:37-39]()).
*   **`default`**: Provides a fallback value. Defaults can be conditional (e.g., `MBEDTLS_HEAP_SIZE` defaults vary based on OpenThread configuration [modules/mbedtls/Kconfig.tf-psa-crypto:130-134]()).

### Data Flow from Kconfig to C
The translation from Kconfig definitions to C headers is handled by the build system. For example, the `MBEDTLS_CONFIG_FILE` string symbol [modules/mbedtls/Kconfig.mbedtls:10-20]() is converted into a C macro used to include specific headers in [modules/mbedtls/configs/config-mbedtls.h:14-16]().

```mermaid
graph LR
    KCONFIG_DEF["Kconfig: config MBEDTLS_SSL_PROTO_TLS1_2<br/>bool 'Support for TLS 1.2'"]
    DOT_CONFIG["prj.conf: CONFIG_MBEDTLS_SSL_PROTO_TLS1_2=y"]
    AUTOCONF["autoconf.h: #define CONFIG_MBEDTLS_SSL_PROTO_TLS1_2 1"]
    C_CODE["C Code: #if defined(CONFIG_MBEDTLS_SSL_PROTO_TLS1_2)"]

    KCONFIG_DEF --> DOT_CONFIG
    DOT_CONFIG --> AUTOCONF
    AUTOCONF --> C_CODE
```
**Natural Language to Code Entity Mapping**

Sources: [modules/mbedtls/Kconfig.mbedtls:34-38](), [modules/mbedtls/configs/config-mbedtls.h:28-30]()

## Build System Integration

The Kconfig system integrates with CMake through several mechanisms. During the configuration phase, CMake invokes scripts to generate the Kconfig tree and environment.

| Integration Point | File/Function | Purpose |
|------------------|---------------|---------|
| Kconfig Parsing | `scripts/kconfig/kconfiglib.py` | Core Python library for parsing Kconfig files |
| Library Linking | `modules/mbedtls/CMakeLists.txt` | Uses `target_compile_definitions` to pass Kconfig strings to the compiler [modules/mbedtls/CMakeLists.txt:27-30]() |
| Architecture Load | `arch/Kconfig` | Sources architecture-specific Kconfig files using `osource` [arch/Kconfig:11-14]() |

### Kconfig Environment Variables
The build system passes variables to Kconfig to resolve paths. For instance, `$(KCONFIG_BINARY_DIR)` is used in [arch/Kconfig:11]() to locate generated architecture files.

Sources: [arch/Kconfig:8-15](), [modules/mbedtls/CMakeLists.txt:7-30]()

## Configuration Validation and Compliance

Zephyr employs a compliance checker (`check_compliance.py`) to ensure Kconfig health.

### Key Validation Passes
1.  **Undefined Symbol Check**: Detects `CONFIG_*` macros used in C code that have no corresponding definition in any Kconfig file [scripts/ci/check_compliance.py:1135-1260]().
2.  **Redefinition Check**: Ensures `Kconfig.defconfig` files do not override symbols in a way that creates ambiguous defaults [scripts/ci/check_compliance.py:1079-1133]().
3.  **Prompt Validation**: Validates that boolean prompts do not contain "Enable" or "Disable" as these are redundant for boolean types [scripts/ci/check_compliance.py:863-932]().

```mermaid
sequenceDiagram
    participant Developer
    participant KconfigFiles as Kconfig Files
    participant KconfigLib as kconfiglib.Kconfig
    participant Compliance as check_compliance.py
    
    Developer->>KconfigFiles: Define config ARCH_RISCV
    KconfigFiles->>KconfigLib: Parse Symbol Tree
    KconfigLib->>Compliance: Export Symbol Table
    Compliance->>Compliance: check_no_undef_outside_kconfig()
    Note over Compliance: Verifies if CONFIG_ARCH_RISCV<br/>exists in C source
    Compliance->>Developer: Report Success/Failure
```
**Kconfig Validation Workflow**

Sources: [scripts/ci/check_compliance.py:670-696]()

## Implementation Detail: RISC-V PMP Configuration

A concrete example of Kconfig driving low-level implementation is the Physical Memory Protection (PMP) system in RISC-V. Kconfig symbols define the number of available slots and whether certain addressing modes are supported.

*   **Slot Count**: `CONFIG_PMP_SLOTS` determines the size of arrays and loop bounds in [arch/riscv/core/pmp.c:69-74]().
*   **Feature Gating**: Symbols like `CONFIG_PMP_NO_TOR` or `CONFIG_PMP_NO_NAPOT` are used to enable/disable specific logic via `IS_ENABLED()` macros [arch/riscv/core/pmp.c:51-53]().
*   **Address Space**: `CONFIG_64BIT` changes the log formatting and data types for PMP addresses [arch/riscv/core/pmp.c:45-49]().

Sources: [arch/riscv/core/pmp.c:39-75](), [arch/riscv/Kconfig:8-20]()

## Implementation Detail: Mbed TLS Integration

The Mbed TLS module demonstrates how Kconfig manages complex third-party library configurations. It uses a "User Configuration" pattern where Kconfig defines a string for a header file that is then included by the library's main configuration header.

*   **User Config**: `CONFIG_MBEDTLS_USER_CONFIG_FILE` allows users to provide a custom header [modules/mbedtls/Kconfig.mbedtls:22-31]().
*   **C Header Mapping**: The file `modules/mbedtls/configs/config-mbedtls.h` maps `CONFIG_MBEDTLS_*` symbols to library-specific macros like `MBEDTLS_SSL_PROTO_TLS1_2` [modules/mbedtls/configs/config-mbedtls.h:28-30]().

Sources: [modules/mbedtls/Kconfig.mbedtls:10-31](), [modules/mbedtls/configs/config-mbedtls.h:1-35]()

---

# Page: Device Tree System

# Device Tree System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [boards/beagle/pocketbeagle_2/pocketbeagle_2_m4-pinctrl.dtsi](boards/beagle/pocketbeagle_2/pocketbeagle_2_m4-pinctrl.dtsi)
- [boards/google/twinkie_v2/google_twinkie_v2.dts](boards/google/twinkie_v2/google_twinkie_v2.dts)
- [boards/nuvoton/npck3m8k_evb/npck3m8k_evb.dts](boards/nuvoton/npck3m8k_evb/npck3m8k_evb.dts)
- [boards/nuvoton/npcx7m6fb_evb/npcx7m6fb_evb.dts](boards/nuvoton/npcx7m6fb_evb/npcx7m6fb_evb.dts)
- [boards/nuvoton/npcx9m6f_evb/npcx9m6f_evb.dts](boards/nuvoton/npcx9m6f_evb/npcx9m6f_evb.dts)
- [boards/nxp/frdm_mcxc444/frdm_mcxc444.dts](boards/nxp/frdm_mcxc444/frdm_mcxc444.dts)
- [boards/nxp/mimxrt700_evk/mimxrt700_evk_mimxrt798s_cm33_cpu1.dts](boards/nxp/mimxrt700_evk/mimxrt700_evk_mimxrt798s_cm33_cpu1.dts)
- [boards/phytec/reel_board/reel_board_nrf52840_2.overlay](boards/phytec/reel_board/reel_board_nrf52840_2.overlay)
- [boards/shields/st_b_dsi_mb1314/st_b_dsi_mb1314.overlay](boards/shields/st_b_dsi_mb1314/st_b_dsi_mb1314.overlay)
- [boards/st/nucleo_h533re/nucleo_h533re.dts](boards/st/nucleo_h533re/nucleo_h533re.dts)
- [boards/st/nucleo_h563zi/nucleo_h563zi-common.dtsi](boards/st/nucleo_h563zi/nucleo_h563zi-common.dtsi)
- [boards/st/nucleo_h563zi/nucleo_h563zi.yaml](boards/st/nucleo_h563zi/nucleo_h563zi.yaml)
- [boards/st/stm32h573i_dk/stm32h573i_dk-common.dtsi](boards/st/stm32h573i_dk/stm32h573i_dk-common.dtsi)
- [boards/weact/blackpill_h523ce/blackpill_h523ce.dts](boards/weact/blackpill_h523ce/blackpill_h523ce.dts)
- [doc/build/dts/macros.bnf](doc/build/dts/macros.bnf)
- [drivers/biometrics/Kconfig](drivers/biometrics/Kconfig)
- [drivers/dp/Kconfig](drivers/dp/Kconfig)
- [drivers/hwspinlock/CMakeLists.txt](drivers/hwspinlock/CMakeLists.txt)
- [drivers/hwspinlock/Kconfig](drivers/hwspinlock/Kconfig)
- [drivers/hwspinlock/Kconfig.nxp_sema42](drivers/hwspinlock/Kconfig.nxp_sema42)
- [drivers/hwspinlock/hwspinlock_nxp_sema42.c](drivers/hwspinlock/hwspinlock_nxp_sema42.c)
- [drivers/mipi_dbi/mipi_dbi_nxp_dcnano_lcdif.c](drivers/mipi_dbi/mipi_dbi_nxp_dcnano_lcdif.c)
- [drivers/mm/Kconfig](drivers/mm/Kconfig)
- [drivers/sent/Kconfig](drivers/sent/Kconfig)
- [dts/arm/elan/em32fxxx.dtsi](dts/arm/elan/em32fxxx.dtsi)
- [dts/arm/nxp/imxrt/nxp_rt7xx_cm33_cpu0.dtsi](dts/arm/nxp/imxrt/nxp_rt7xx_cm33_cpu0.dtsi)
- [dts/arm/nxp/imxrt/nxp_rt7xx_cm33_cpu1.dtsi](dts/arm/nxp/imxrt/nxp_rt7xx_cm33_cpu1.dtsi)
- [dts/arm/nxp/imxrt/nxp_rt7xx_common.dtsi](dts/arm/nxp/imxrt/nxp_rt7xx_common.dtsi)
- [dts/arm/nxp/mcx/nxp_mcxc444.dtsi](dts/arm/nxp/mcx/nxp_mcxc444.dtsi)
- [dts/arm/silabs/efm32hg309f64.dtsi](dts/arm/silabs/efm32hg309f64.dtsi)
- [dts/arm/silabs/xg13/efr32mg13p732f512gm48.dtsi](dts/arm/silabs/xg13/efr32mg13p732f512gm48.dtsi)
- [dts/arm/st/f4/stm32f413.dtsi](dts/arm/st/f4/stm32f413.dtsi)
- [dts/arm/st/f4/stm32f427.dtsi](dts/arm/st/f4/stm32f427.dtsi)
- [dts/arm/st/f4/stm32f446.dtsi](dts/arm/st/f4/stm32f446.dtsi)
- [dts/arm/st/f7/stm32f7.dtsi](dts/arm/st/f7/stm32f7.dtsi)
- [dts/arm/st/g4/stm32g4.dtsi](dts/arm/st/g4/stm32g4.dtsi)
- [dts/arm/st/h5/stm32h5.dtsi](dts/arm/st/h5/stm32h5.dtsi)
- [dts/arm/st/h5/stm32h523.dtsi](dts/arm/st/h5/stm32h523.dtsi)
- [dts/arm/st/h5/stm32h562.dtsi](dts/arm/st/h5/stm32h562.dtsi)
- [dts/arm/st/h5/stm32h563.dtsi](dts/arm/st/h5/stm32h563.dtsi)
- [dts/arm/st/h5/stm32h5e4.dtsi](dts/arm/st/h5/stm32h5e4.dtsi)
- [dts/arm/st/h7/stm32h7.dtsi](dts/arm/st/h7/stm32h7.dtsi)
- [dts/arm/st/h7rs/stm32h7rs.dtsi](dts/arm/st/h7rs/stm32h7rs.dtsi)
- [dts/arm/st/l5/stm32l5.dtsi](dts/arm/st/l5/stm32l5.dtsi)
- [dts/arm/st/n6/stm32n6.dtsi](dts/arm/st/n6/stm32n6.dtsi)
- [dts/arm/st/u3/stm32u3.dtsi](dts/arm/st/u3/stm32u3.dtsi)
- [dts/arm/st/u5/stm32u5.dtsi](dts/arm/st/u5/stm32u5.dtsi)
- [dts/arm64/qemu/qemu-virt-a53.dtsi](dts/arm64/qemu/qemu-virt-a53.dtsi)
- [dts/arm64/qemu/qemu-virt-arm64.dtsi](dts/arm64/qemu/qemu-virt-arm64.dtsi)
- [dts/bindings/comparator/nxp,kinetis-acmp.yaml](dts/bindings/comparator/nxp,kinetis-acmp.yaml)
- [dts/bindings/display/nxp,dcnano-lcdif.yaml](dts/bindings/display/nxp,dcnano-lcdif.yaml)
- [dts/bindings/dma/nxp,mcux-edma.yaml](dts/bindings/dma/nxp,mcux-edma.yaml)
- [dts/bindings/gpio/nxp,kinetis-gpio.yaml](dts/bindings/gpio/nxp,kinetis-gpio.yaml)
- [dts/bindings/hwspinlock/nxp,sema42.yaml](dts/bindings/hwspinlock/nxp,sema42.yaml)
- [dts/bindings/i2c/nxp,lpi2c.yaml](dts/bindings/i2c/nxp,lpi2c.yaml)
- [dts/bindings/mfd/nxp,lp-flexcomm.yaml](dts/bindings/mfd/nxp,lp-flexcomm.yaml)
- [dts/bindings/mipi-dbi/nxp,mipi-dbi-dcnano-lcdif.yaml](dts/bindings/mipi-dbi/nxp,mipi-dbi-dcnano-lcdif.yaml)
- [dts/bindings/pinctrl/nxp,lpc-iocon.yaml](dts/bindings/pinctrl/nxp,lpc-iocon.yaml)
- [dts/bindings/spi/nxp,lpspi.yaml](dts/bindings/spi/nxp,lpspi.yaml)
- [dts/bindings/test/vnd,controller-device-setting.yaml](dts/bindings/test/vnd,controller-device-setting.yaml)
- [dts/bindings/test/vnd,controller.yaml](dts/bindings/test/vnd,controller.yaml)
- [dts/bindings/test/vnd,device-extender.yaml](dts/bindings/test/vnd,device-extender.yaml)
- [dts/bindings/test/vnd,device.yaml](dts/bindings/test/vnd,device.yaml)
- [dts/bindings/test/vnd,phandle-holder.yaml](dts/bindings/test/vnd,phandle-holder.yaml)
- [dts/bindings/test/vnd,test-foreach-reg-unique.yaml](dts/bindings/test/vnd,test-foreach-reg-unique.yaml)
- [dts/bindings/test/vnd,test-foreach-reg.yaml](dts/bindings/test/vnd,test-foreach-reg.yaml)
- [dts/bindings/usb/nxp,uhc-ehci.yaml](dts/bindings/usb/nxp,uhc-ehci.yaml)
- [dts/bindings/vendor-prefixes.txt](dts/bindings/vendor-prefixes.txt)
- [include/zephyr/devicetree.h](include/zephyr/devicetree.h)
- [include/zephyr/devicetree/sram.h](include/zephyr/devicetree/sram.h)
- [modules/hal_silabs/gecko/CMakeLists.txt](modules/hal_silabs/gecko/CMakeLists.txt)
- [samples/basic/blinky_pwm/boards/frdm_mcxc242.overlay](samples/basic/blinky_pwm/boards/frdm_mcxc242.overlay)
- [samples/drivers/led/pwm/boards/frdm_mcxc242.overlay](samples/drivers/led/pwm/boards/frdm_mcxc242.overlay)
- [samples/subsys/usb_c/sink/boards/nucleo_h563zi.conf](samples/subsys/usb_c/sink/boards/nucleo_h563zi.conf)
- [samples/subsys/usb_c/sink/boards/nucleo_h563zi.overlay](samples/subsys/usb_c/sink/boards/nucleo_h563zi.overlay)
- [scripts/dts/gen_defines.py](scripts/dts/gen_defines.py)
- [scripts/dts/python-devicetree/src/devicetree/dtlib.py](scripts/dts/python-devicetree/src/devicetree/dtlib.py)
- [scripts/dts/python-devicetree/src/devicetree/edtlib.py](scripts/dts/python-devicetree/src/devicetree/edtlib.py)
- [scripts/dts/python-devicetree/tests/test-bindings/min-max-len.yaml](scripts/dts/python-devicetree/tests/test-bindings/min-max-len.yaml)
- [scripts/dts/python-devicetree/tests/test-bindings/min-max.yaml](scripts/dts/python-devicetree/tests/test-bindings/min-max.yaml)
- [scripts/dts/python-devicetree/tests/test-bindings/phandle-array-controller-2.yaml](scripts/dts/python-devicetree/tests/test-bindings/phandle-array-controller-2.yaml)
- [scripts/dts/python-devicetree/tests/test-bindings/props.yaml](scripts/dts/python-devicetree/tests/test-bindings/props.yaml)
- [scripts/dts/python-devicetree/tests/test-wrong-bindings/wrong-address-cells-default.yaml](scripts/dts/python-devicetree/tests/test-wrong-bindings/wrong-address-cells-default.yaml)
- [scripts/dts/python-devicetree/tests/test-wrong-bindings/wrong-size-cells-default.yaml](scripts/dts/python-devicetree/tests/test-wrong-bindings/wrong-size-cells-default.yaml)
- [scripts/dts/python-devicetree/tests/test-wrong-bindings/wrong-status-default.yaml](scripts/dts/python-devicetree/tests/test-wrong-bindings/wrong-status-default.yaml)
- [scripts/dts/python-devicetree/tests/test.dts](scripts/dts/python-devicetree/tests/test.dts)
- [scripts/dts/python-devicetree/tests/test_dtlib.py](scripts/dts/python-devicetree/tests/test_dtlib.py)
- [scripts/dts/python-devicetree/tests/test_edtlib.py](scripts/dts/python-devicetree/tests/test_edtlib.py)
- [soc/silabs/silabs_s0/efm32hg/Kconfig.soc](soc/silabs/silabs_s0/efm32hg/Kconfig.soc)
- [soc/silabs/silabs_s1/Kconfig.defconfig](soc/silabs/silabs_s1/Kconfig.defconfig)
- [soc/silabs/silabs_s1/efr32mg13p/Kconfig](soc/silabs/silabs_s1/efr32mg13p/Kconfig)
- [soc/silabs/silabs_s1/efr32mg13p/Kconfig.defconfig](soc/silabs/silabs_s1/efr32mg13p/Kconfig.defconfig)
- [soc/silabs/silabs_s1/efr32mg13p/Kconfig.soc](soc/silabs/silabs_s1/efr32mg13p/Kconfig.soc)
- [soc/silabs/silabs_s1/efr32mg13p/soc.h](soc/silabs/silabs_s1/efr32mg13p/soc.h)
- [soc/silabs/silabs_s1/efr32mg13p/soc_pinmap.h](soc/silabs/silabs_s1/efr32mg13p/soc_pinmap.h)
- [soc/silabs/soc.yml](soc/silabs/soc.yml)
- [tests/lib/devicetree/api/app.overlay](tests/lib/devicetree/api/app.overlay)
- [tests/lib/devicetree/api/src/main.c](tests/lib/devicetree/api/src/main.c)

</details>



## Purpose and Scope

The Device Tree System in Zephyr provides a hardware-independent method to describe board and SoC hardware topology, including memory-mapped peripherals, interrupts, clocks, and pin configurations. Device tree files are compiled during the build process to generate C macros and headers that drivers and application code use to access hardware resources at compile time.

The system relies on a Python-based infrastructure (`edtlib.py`, `dtlib.py`) to parse source files, apply YAML bindings, and generate header files.

## Device Tree File Structure

Device tree source files follow a hierarchical organization with three primary file types:

### File Types and Organization

```mermaid
graph TB
    subgraph "Device Tree Source Hierarchy"
        DTS["Board DTS File<br/>(boards/*/board.dts)"]
        SOC_DTSI["SoC DTSI File<br/>(dts/arm/st/h5/stm32h5.dtsi)"]
        ARCH_DTSI["Architecture DTSI<br/>(dts/arm/armv8-m.dtsi)"]
        COMMON_DTSI["Common DTSI Files<br/>(dts/common/)"]
        OVERLAY["Application Overlay<br/>(app.overlay)"]
        BINDINGS["Binding Files<br/>(dts/bindings/**/*.yaml)"]
    end
    
    subgraph "Compilation Artifacts"
        PREPROCESSED["Preprocessed DTS<br/>(zephyr.dts.pre)"]
        COMPILED_DTS["Compiled Device Tree<br/>(zephyr.dts)"]
        DT_HEADER["devicetree.h<br/>devicetree_generated.h"]
    end
    
    DTS --> PREPROCESSED
    SOC_DTSI --> PREPROCESSED
    ARCH_DTSI --> PREPROCESSED
    COMMON_DTSI --> PREPROCESSED
    OVERLAY --> PREPROCESSED
    
    PREPROCESSED --> COMPILED_DTS
    BINDINGS --> COMPILED_DTS
    COMPILED_DTS --> DT_HEADER
    
    DTS -.includes.-> SOC_DTSI
    SOC_DTSI -.includes.-> ARCH_DTSI
    DTS -.overlays.-> OVERLAY
```

**Sources:** [dts/arm/st/h5/stm32h5.dtsi:7-17](), [dts/arm/st/h5/stm32h5e4.dtsi:7-13](), [dts/arm/nxp/imxrt/nxp_rt7xx_cm33_cpu0.dtsi:7-10]()

### Device Tree Include Files (.dtsi)

DTSI files contain reusable hardware descriptions. SoC-level files describe internal peripherals, while architecture files describe core components like the MPU.

| Section | Description | Example Node |
|---------|-------------|--------------|
| Root properties | Address/size cells | `#address-cells = <1>; #size-cells = <1>;` |
| CPUs | Processor cores and MPU | `cpu0: cpu@0 { compatible = "arm,cortex-m33"; }` |
| Clocks | Internal oscillators and PLLs | `clk_hse`, `pll1`, `clk_msi` |
| Peripheral nodes | DMA, GPIO, UART, I2C | `edma0: dma-controller@140000` |
| Memory regions | Flash and SRAM blocks | `sram1: memory@20000000` |

**Sources:** [dts/arm/st/h5/stm32h5.dtsi:26-44](), [dts/arm/nxp/imxrt/nxp_rt7xx_cm33_cpu0.dtsi:16-31](), [dts/arm/st/n6/stm32n6.dtsi:29-45]()

## Device Tree Bindings

Bindings are YAML files that define valid properties, required attributes, and property types for device tree nodes. They are parsed by `edtlib.Binding` [scripts/dts/python-devicetree/src/devicetree/edtlib.py:109-197]().

### Binding and Node Association

```mermaid
graph LR
    subgraph "Code Entity Space (edtlib.py)"
        BINDING_CLASS["class Binding"]
        PROPSPEC["class PropertySpec"]
        EDT_CLASS["class EDT"]
    end
    
    subgraph "Natural Language Space (DTS/YAML)"
        COMPAT["compatible = 'st,stm32-gpio'"]
        YAML_FILE["st,stm32-gpio.yaml"]
        NODE_VAL["reg = <0x42020000 0x400>"]
    end
    
    COMPAT -- "matches" --> YAML_FILE
    YAML_FILE -- "parsed into" --> BINDING_CLASS
    BINDING_CLASS -- "contains" --> PROPSPEC
    EDT_CLASS -- "manages" --> BINDING_CLASS
    NODE_VAL -- "validated by" --> PROPSPEC
```

**Sources:** [scripts/dts/python-devicetree/src/devicetree/edtlib.py:109-200](), [scripts/dts/python-devicetree/src/devicetree/edtlib.py:2366-2400]()

### Property Naming Requirements

The compliance system enforces strict naming conventions to maintain consistency:
- Properties must use hyphens, not underscores (e.g., `clock-frequency` not `clock_frequency`).
- Vendor prefixes must be registered in `dts/bindings/vendor-prefixes.txt` [dts/bindings/vendor-prefixes.txt:1-15]().
- Compliance validation is performed by `DevicetreeBindingsCheck` in the CI pipeline.

**Sources:** [scripts/ci/check_compliance.py:449-529](), [dts/bindings/vendor-prefixes.txt:16-100]()

## Build System Integration

The device tree compilation process is managed by Python scripts invoked during the CMake configuration phase.

### Data Flow Diagram

```mermaid
graph TB
    subgraph "scripts/dts/"
        GEN_DEFINES["gen_defines.py"]
        EDTLIB["edtlib.py"]
        DTLIB["dtlib.py"]
    end

    subgraph "Hardware Description"
        DTS_SRC["*.dts / *.dtsi"]
        YAML_BIND["*.yaml (Bindings)"]
    end

    DTS_SRC --> DTLIB
    DTLIB -- "Low-level AST" --> EDTLIB
    YAML_BIND --> EDTLIB
    EDTLIB -- "Enhanced Device Tree (EDT)" --> GEN_DEFINES
    GEN_DEFINES -- "Generates" --> DT_GEN_H["devicetree_generated.h"]
```

**Sources:** [scripts/dts/python-devicetree/src/devicetree/edtlib.py:9-27](), [scripts/dts/python-devicetree/src/devicetree/dtlib.py:1-50]()

### CMake Device Tree Functions

CMake provides high-level functions to query the device tree during the build:

| Function | Purpose | Example |
|----------|---------|---------|
| `dt_nodelabel` | Resolve a label to a path | `dt_nodelabel(path NODELABEL "gpioa")` |
| `dt_reg_addr` | Get the base address of a node | `dt_reg_addr(addr PATH ${path})` |
| `dt_chosen` | Get a node defined in `chosen` | `dt_chosen(node PROPERTY "zephyr,console")` |

**Sources:** [soc/nordic/common/uicr/gen_uicr/CMakeLists.txt:42-72]()

## Device Tree Macros and Generated Code

The header `include/zephyr/devicetree.h` provides the primary C API for interacting with the generated macros [include/zephyr/devicetree.h:10-36]().

### Common Macro Patterns

Drivers use these macros to retrieve hardware parameters without runtime overhead:

- `DT_NODELABEL(label)`: Get a node identifier from a DTS label [include/zephyr/devicetree.h:197]().
- `DT_PROP(node_id, prop)`: Get a property value (e.g., `current-speed`) [include/zephyr/devicetree.h:581]().
- `DT_REG_ADDR(node_id)`: Get the first register block address [include/zephyr/devicetree.h:1005]().
- `DT_IRQN(node_id)`: Get the interrupt number for a node [include/zephyr/devicetree.h:2000]().

**Sources:** [include/zephyr/devicetree.h:89-141](), [include/zephyr/devicetree.h:581-600]()

### Driver Implementation Example

Drivers typically define `DT_DRV_COMPAT` to use instance-based macros:

```c
#define DT_DRV_COMPAT st_stm32_gpio

static int gpio_stm32_init(const struct device *dev) {
    // Accessing register address for instance 'inst'
    uintptr_t regs = DT_INST_REG_ADDR(inst); 
    // ...
}
```

**Sources:** [include/zephyr/devicetree.h:2340-2360]()

## Practical Hardware Description Patterns

### Memory Regions and Attributes

Zephyr uses `zephyr,memory-region` and `zephyr,memory-attr` to describe specific memory properties for the linker and MPU:

```dts
sram1: memory@30000000 {
    reg = <0x30000000 DT_SIZE_K(16)>;
    compatible = "zephyr,memory-region", "mmio-sram";
    zephyr,memory-region = "SRAM1";
    zephyr,memory-attr = <DT_MEM_ARM(ATTR_MPU_RAM)>;
};
```

**Sources:** [dts/arm/st/h7rs/stm32h7rs.dtsi:62-68](), [dts/arm/st/n6/stm32n6.dtsi:54-57]()

### Interrupt Parent-Child Relationship

Peripherals specify their interrupt parent (typically the NVIC on ARM or CLIC on RISC-V):

```dts
rtc0: rtc@68000 {
    compatible = "nxp,irtc";
    reg = <0x68000 0x1000>;
    interrupts = <26 0>, <27 0>; // IRQ 26 and 27
};
```

**Sources:** [dts/arm/nxp/imxrt/nxp_rt7xx_cm33_cpu0.dtsi:89-97](), [dts/arm/st/h5/stm32h5.dtsi:204-224]()

### Clock Control Hierarchy

Nodes reference clock controllers to define the clock tree:

```dts
gpioa: gpio@42020000 {
    compatible = "st,stm32-gpio";
    clocks = <&rcc STM32_CLOCK(AHB2, 0)>;
};
```

**Sources:** [dts/arm/st/h5/stm32h5.dtsi:232-238](), [dts/arm/st/n6/stm32n6.dtsi:289-299]()

---

# Page: CI/CD Pipeline and Compliance Checks

# CI/CD Pipeline and Compliance Checks

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/SECURITY.md](.github/SECURITY.md)
- [.github/workflows/bsim-tests-publish.yaml](.github/workflows/bsim-tests-publish.yaml)
- [.github/workflows/bsim-tests.yaml](.github/workflows/bsim-tests.yaml)
- [.github/workflows/clang.yaml](.github/workflows/clang.yaml)
- [.github/workflows/codecov.yaml](.github/workflows/codecov.yaml)
- [.github/workflows/codeql.yml](.github/workflows/codeql.yml)
- [.github/workflows/compliance.yml](.github/workflows/compliance.yml)
- [.github/workflows/daily_test_version.yml](.github/workflows/daily_test_version.yml)
- [.github/workflows/doc-build.yml](.github/workflows/doc-build.yml)
- [.github/workflows/doc-publish-pr.yml](.github/workflows/doc-publish-pr.yml)
- [.github/workflows/doc-publish.yml](.github/workflows/doc-publish.yml)
- [.github/workflows/doxygen-coverage-delta.yml](.github/workflows/doxygen-coverage-delta.yml)
- [.github/workflows/errno.yml](.github/workflows/errno.yml)
- [.github/workflows/footprint-tracking.yml](.github/workflows/footprint-tracking.yml)
- [.github/workflows/scorecards.yml](.github/workflows/scorecards.yml)
- [.github/workflows/stale_issue.yml](.github/workflows/stale_issue.yml)
- [.github/workflows/twister-publish.yaml](.github/workflows/twister-publish.yaml)
- [.github/workflows/twister.yaml](.github/workflows/twister.yaml)
- [.gitignore](.gitignore)
- [doc/CMakeLists.txt](doc/CMakeLists.txt)
- [doc/Makefile](doc/Makefile)
- [doc/_static/css/custom.css](doc/_static/css/custom.css)
- [doc/_static/images/chatbot.webp](doc/_static/images/chatbot.webp)
- [doc/_static/js/.gitignore](doc/_static/js/.gitignore)
- [doc/_static/js/custom.js](doc/_static/js/custom.js)
- [doc/_templates/layout.html](doc/_templates/layout.html)
- [doc/conf.py](doc/conf.py)
- [doc/contribute/documentation/guidelines.rst](doc/contribute/documentation/guidelines.rst)
- [doc/develop/test/benchmark.rst](doc/develop/test/benchmark.rst)
- [doc/develop/test/ci_test_plan.rst](doc/develop/test/ci_test_plan.rst)
- [doc/develop/test/index.rst](doc/develop/test/index.rst)
- [doc/develop/toolchains/zephyr_sdk.rst](doc/develop/toolchains/zephyr_sdk.rst)
- [doc/package-lock.json](doc/package-lock.json)
- [doc/package.json](doc/package.json)
- [doc/releases/eol_releases.rst](doc/releases/eol_releases.rst)
- [doc/releases/index.rst](doc/releases/index.rst)
- [doc/requirements.in](doc/requirements.in)
- [doc/requirements.txt](doc/requirements.txt)
- [doc/templates/board.tmpl](doc/templates/board.tmpl)
- [scripts/ci/check_compliance.py](scripts/ci/check_compliance.py)
- [scripts/ci/pylintrc](scripts/ci/pylintrc)
- [scripts/ci/set_assignees.py](scripts/ci/set_assignees.py)
- [scripts/ci/test_plan_v2.py](scripts/ci/test_plan_v2.py)
- [scripts/ci/twister_ignore.txt](scripts/ci/twister_ignore.txt)
- [scripts/pylib/pytest-twister-harness/src/twister_harness/__init__.py](scripts/pylib/pytest-twister-harness/src/twister_harness/__init__.py)
- [scripts/pylib/pytest-twister-harness/src/twister_harness/device/hardware_adapter.py](scripts/pylib/pytest-twister-harness/src/twister_harness/device/hardware_adapter.py)
- [scripts/pylib/pytest-twister-harness/src/twister_harness/fixtures.py](scripts/pylib/pytest-twister-harness/src/twister_harness/fixtures.py)
- [scripts/pylib/pytest-twister-harness/src/twister_harness/helpers/domains_helper.py](scripts/pylib/pytest-twister-harness/src/twister_harness/helpers/domains_helper.py)
- [scripts/pylib/pytest-twister-harness/src/twister_harness/plugin.py](scripts/pylib/pytest-twister-harness/src/twister_harness/plugin.py)
- [scripts/pylib/pytest-twister-harness/src/twister_harness/twister_harness_config.py](scripts/pylib/pytest-twister-harness/src/twister_harness/twister_harness_config.py)
- [scripts/pylib/pytest-twister-harness/tests/twister_harness_config_test.py](scripts/pylib/pytest-twister-harness/tests/twister_harness_config_test.py)
- [scripts/pylib/twister/twisterlib/constants.py](scripts/pylib/twister/twisterlib/constants.py)
- [scripts/pylib/twister/twisterlib/environment.py](scripts/pylib/twister/twisterlib/environment.py)
- [scripts/pylib/twister/twisterlib/error.py](scripts/pylib/twister/twisterlib/error.py)
- [scripts/pylib/twister/twisterlib/handlers.py](scripts/pylib/twister/twisterlib/handlers.py)
- [scripts/pylib/twister/twisterlib/hardwaredata.py](scripts/pylib/twister/twisterlib/hardwaredata.py)
- [scripts/pylib/twister/twisterlib/hardwaremap.py](scripts/pylib/twister/twisterlib/hardwaremap.py)
- [scripts/pylib/twister/twisterlib/harness.py](scripts/pylib/twister/twisterlib/harness.py)
- [scripts/pylib/twister/twisterlib/harnessconfig.py](scripts/pylib/twister/twisterlib/harnessconfig.py)
- [scripts/pylib/twister/twisterlib/platform.py](scripts/pylib/twister/twisterlib/platform.py)
- [scripts/pylib/twister/twisterlib/runner.py](scripts/pylib/twister/twisterlib/runner.py)
- [scripts/pylib/twister/twisterlib/testinstance.py](scripts/pylib/twister/twisterlib/testinstance.py)
- [scripts/pylib/twister/twisterlib/testplan.py](scripts/pylib/twister/twisterlib/testplan.py)
- [scripts/pylib/twister/twisterlib/testsuite.py](scripts/pylib/twister/twisterlib/testsuite.py)
- [scripts/pylib/twister/twisterlib/testsuitedata.py](scripts/pylib/twister/twisterlib/testsuitedata.py)
- [scripts/requirements-actions.txt](scripts/requirements-actions.txt)
- [scripts/schemas/twister/platform-schema.yaml](scripts/schemas/twister/platform-schema.yaml)
- [scripts/schemas/twister/testsuite-schema.yaml](scripts/schemas/twister/testsuite-schema.yaml)
- [scripts/tests/ci/__init__.py](scripts/tests/ci/__init__.py)
- [scripts/tests/ci/test_set_assignees.py](scripts/tests/ci/test_set_assignees.py)
- [scripts/tests/ci/test_test_plan_v2.py](scripts/tests/ci/test_test_plan_v2.py)
- [scripts/tests/twister/pytest_integration/test_harness_pytest.py](scripts/tests/twister/pytest_integration/test_harness_pytest.py)
- [scripts/tests/twister/test_data/testsuites_integration/tests/test_integration/test_data.yaml](scripts/tests/twister/test_data/testsuites_integration/tests/test_integration/test_data.yaml)
- [scripts/tests/twister/test_environment.py](scripts/tests/twister/test_environment.py)
- [scripts/tests/twister/test_handlers.py](scripts/tests/twister/test_handlers.py)
- [scripts/tests/twister/test_hardwaremap.py](scripts/tests/twister/test_hardwaremap.py)
- [scripts/tests/twister/test_harness.py](scripts/tests/twister/test_harness.py)
- [scripts/tests/twister/test_runner.py](scripts/tests/twister/test_runner.py)
- [scripts/tests/twister/test_testplan.py](scripts/tests/twister/test_testplan.py)
- [scripts/tests/twister/test_testsuite.py](scripts/tests/twister/test_testsuite.py)
- [scripts/tests/twister/test_twister.py](scripts/tests/twister/test_twister.py)
- [scripts/tests/twister_blackbox/test_shuffle.py](scripts/tests/twister_blackbox/test_shuffle.py)
- [tests/robot/NativeSimLibrary.py](tests/robot/NativeSimLibrary.py)
- [tests/robot/QemuSimLibrary.py](tests/robot/QemuSimLibrary.py)
- [tests/robot/SimLibraryBase.py](tests/robot/SimLibraryBase.py)
- [tests/robot/common_native.robot](tests/robot/common_native.robot)
- [tests/robot/common_qemu.robot](tests/robot/common_qemu.robot)

</details>



This document describes Zephyr's continuous integration infrastructure, focusing on GitHub Actions workflows, the automated compliance checking system, and the Twister-based test orchestration. These systems ensure code quality, project standards, and hardware compatibility are maintained throughout the development lifecycle.

For information about the build system, see page 2.1. For testing infrastructure details, see section 10.4.

## Overview of CI/CD Architecture

Zephyr's CI/CD pipeline is triggered by push, pull request, and scheduled events. It utilizes a modular "Test Plan" strategy to optimize resource usage by only running tests relevant to the changes in a PR.

**GitHub Actions Workflow Triggers and Test Selection**
```mermaid
flowchart TD
    DEV["Developer"] --> PR["Create Pull Request"]
    
    PR --> TW_PREP["twister-build-prep (.github/workflows/twister.yaml)"]
    TW_PREP --> TP_V2["scripts/ci/test_plan_v2.py"]
    
    TP_V2 --> STRAT["Selection Strategies"]
    STRAT --> IGNORE["IgnoreStrategy (twister_ignore.txt)"]
    STRAT --> DIRECT["DirectTestStrategy (tests/ samples/)"]
    STRAT --> DRIVER["DriverCompatStrategy (DT_DRV_COMPAT)"]
    STRAT --> KCONFIG["KconfigImpactStrategy (.conf files)"]
    
    TP_V2 --> TPLAN["testplan.json"]
    TPLAN --> TW_BUILD["twister-build (Matrix Job)"]
    
    TW_BUILD --> TWISTER["scripts/twister"]
    TWISTER --> RUNNER["twisterlib/runner.py"]
    RUNNER --> HANDLER["twisterlib/handlers.py"]
```

Sources: [.github/workflows/twister.yaml:1-42](), [scripts/ci/test_plan_v2.py:5-87](), [scripts/pylib/twister/twisterlib/testplan.py:147-194]()

## Automated PR Assignment and Metadata

The MAINTAINERS system defines code ownership and drives automated housekeeping tasks on GitHub.

**PR Housekeeping Flow**
```mermaid
flowchart TD
    PR_EVENT["PR Opened/Synchronized"] --> SET_ASGN["scripts/ci/set_assignees.py"]
    SET_ASGN --> MYML["MAINTAINERS.yml"]
    
    MYML --> AREA["Area Definition"]
    AREA --> MAINT["maintainers: [User]"]
    AREA --> COLLAB["collaborators: [User]"]
    AREA --> LABELS["labels: [Area Label]"]
    
    SET_ASGN --> WEIGHT["Area Weighting Logic"]
    WEIGHT --> SIZE["Size Labeling (XS to XL)"]
    WEIGHT --> ASG["Primary Assignee Selection"]
    WEIGHT --> REV["Reviewer Request (Max 15)"]
```

### Area Weighting and Assignment
The `set_assignees.py` script calculates area weights based on changed files. Platform areas (drivers/boards) receive a weight of 1 for the first file, while subsequent files in the same area score 0 to avoid double-counting [scripts/ci/set_assignees.py:63-68](). Reviewers are requested in descending weight order, excluding the author and non-collaborators [scripts/ci/set_assignees.py:72-92]().

Sources: [scripts/ci/set_assignees.py:6-153](), [MAINTAINERS.yml:1-100]()

## Compliance Checking System

The compliance system enforces coding standards, Kconfig validity, and Devicetree integrity. It is orchestrated by `check_compliance.py`, which aggregates multiple specialized tests.

### Compliance Test Implementation
All compliance checks inherit from the `ComplianceTest` base class and report results via structured `FmtdFailure` objects [scripts/ci/check_compliance.py:189-213]().

| Check Name | Source Entity | Description |
| :--- | :--- | :--- |
| **Checkpatch** | `scripts/checkpatch.pl` | Linux-style coding convention validation [scripts/ci/check_compliance.py:284-348](). |
| **KconfigCheck** | `KconfigCheck` class | Validates symbol definitions, prevents undefined references, and checks menu lengths [scripts/ci/check_compliance.py:670-860](). |
| **DevicetreeLinting** | `dts-linter` (npx) | Validates DTS syntax and style using external Node.js linter [scripts/ci/check_compliance.py:531-668](). |
| **BindingsCheck** | `edtlib` | Validates YAML bindings, property naming (hyphens vs underscores), and redundant fields [scripts/ci/check_compliance.py:449-529](). |
| **BoardYml** | `BoardYmlCheck` | Ensures `board.yml` files use authorized vendor prefixes [scripts/ci/check_compliance.py:350-395](). |

Sources: [scripts/ci/check_compliance.py:1-273](), [scripts/ci/check_compliance.py:670-860]()

## Automated Testing with Twister

Twister is the primary test runner for Zephyr, responsible for building and executing thousands of test instances across various platforms.

**Twister Execution Pipeline**
```mermaid
flowchart TD
    TP["TestPlan (testplan.py)"] --> DISC["discover()"]
    DISC --> SCAN["scan_testsuite_path()"]
    
    TP --> INST["TestInstance (testinstance.py)"]
    INST --> BUILD["ProjectBuilder (runner.py)"]
    
    BUILD --> CMAKE["CMake (runner.py)"]
    CMAKE --> BIN["_get_binaries()"]
    
    BIN --> HAND["Handler (handlers.py)"]
    HAND --> SIM["QEMU/NativeSim/Bsim"]
    HAND --> HW["Hardware (DeviceHandler)"]
    
    SIM --> HARN["Harness (harness.py)"]
    HW --> HARN
    HARN --> RES["TwisterStatus (statuses.py)"]
```

### Test Plan and Discovery
The `TestPlan` class handles the discovery of test suites by scanning for `testcase.yaml`, `tests.yaml`, or `sample.yaml` files [scripts/pylib/twister/twisterlib/testplan.py:159-163](). It applies filters based on platform capabilities, toolchain compatibility, and Kconfig dependencies [scripts/pylib/twister/twisterlib/testplan.py:50-69]().

### Build and Execution
`ProjectBuilder` manages the CMake invocation and binary generation [scripts/pylib/twister/twisterlib/runner.py:65-70](). Once built, a `Handler` (e.g., `SimulationHandler` or `DeviceHandler`) executes the binary [scripts/pylib/twister/twisterlib/handlers.py:78-112](). 

The `Harness` class parses the output (e.g., Ztest results, Robot Framework logs, or Pytest output) to determine the final `TwisterStatus` [scripts/pylib/twister/twisterlib/harness.py:45-77]().

Sources: [scripts/pylib/twister/twisterlib/testplan.py:147-211](), [scripts/pylib/twister/twisterlib/runner.py:79-163](), [scripts/pylib/twister/twisterlib/handlers.py:78-192](), [scripts/pylib/twister/twisterlib/harness.py:1-201]()

## Requirements and Dependency Management

The CI infrastructure relies on strictly versioned Python dependencies to ensure reproducibility across local developer environments and cloud runners.

| File | Purpose | Key Tools |
| :--- | :--- | :--- |
| `scripts/requirements-actions.txt` | GitHub Actions Environment | `awscli`, `pytest`, `canopen`, `gitlint` [scripts/requirements-actions.txt:1-112](). |
| `doc/requirements.txt` | Documentation Build | `sphinx`, `sphinx-tabs`, `anytree` [doc/requirements.txt:1-20](). |
| `scripts/ci/check_compliance.py` | Compliance logic | `magic`, `unidiff`, `junitparser`, `yamllint` [scripts/ci/check_compliance.py:25-51](). |

Sources: [scripts/requirements-actions.txt:1-112](), [doc/requirements.txt:1-100](), [scripts/ci/check_compliance.py:25-51]()

## Metadata and Merge Protection

Merge safety is enforced by `.github/workflows/pr_metadata_check.yml` (not shown in full but referenced by compliance scripts). It ensures that PRs do not carry "Do Not Merge" (DNM) labels and that all required status checks from the Twister matrix have passed before allowing a merge.

Sources: [.github/workflows/twister.yaml:1-24](), [scripts/ci/check_compliance.py:189-213]()

---

# Page: LLEXT Dynamic Loading System

# LLEXT Dynamic Loading System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CMakeLists.txt](CMakeLists.txt)
- [Kconfig.zephyr](Kconfig.zephyr)
- [arch/Kconfig](arch/Kconfig)
- [arch/arc/core/fault.c](arch/arc/core/fault.c)
- [arch/arc/core/mpu/arc_core_mpu.c](arch/arc/core/mpu/arc_core_mpu.c)
- [arch/arc/core/smp.c](arch/arc/core/smp.c)
- [arch/arc/core/timestamp.c](arch/arc/core/timestamp.c)
- [arch/arc/core/tls.c](arch/arc/core/tls.c)
- [arch/arc/include/swap_macros.h](arch/arc/include/swap_macros.h)
- [arch/arm/Kconfig](arch/arm/Kconfig)
- [arch/arm/core/CMakeLists.txt](arch/arm/core/CMakeLists.txt)
- [arch/arm/core/Kconfig](arch/arm/core/Kconfig)
- [arch/arm/core/arm9/Kconfig](arch/arm/core/arm9/Kconfig)
- [arch/arm/core/cortex_a_r/thread.c](arch/arm/core/cortex_a_r/thread.c)
- [arch/arm/core/cortex_m/CMakeLists.txt](arch/arm/core/cortex_m/CMakeLists.txt)
- [arch/arm/core/cortex_m/Kconfig](arch/arm/core/cortex_m/Kconfig)
- [arch/arm/core/cortex_m/arm-m-switch.c](arch/arm/core/cortex_m/arm-m-switch.c)
- [arch/arm/core/cortex_m/coredump.c](arch/arm/core/cortex_m/coredump.c)
- [arch/arm/core/cortex_m/fault.c](arch/arm/core/cortex_m/fault.c)
- [arch/arm/core/cortex_m/fault_s.S](arch/arm/core/cortex_m/fault_s.S)
- [arch/arm/core/cortex_m/svc.S](arch/arm/core/cortex_m/svc.S)
- [arch/arm/core/cortex_m/swap_helper.S](arch/arm/core/cortex_m/swap_helper.S)
- [arch/arm/core/cortex_m/thread.c](arch/arm/core/cortex_m/thread.c)
- [arch/arm/core/cortex_m/vector_table.S](arch/arm/core/cortex_m/vector_table.S)
- [arch/arm/core/elf.c](arch/arm/core/elf.c)
- [arch/arm/core/fatal.c](arch/arm/core/fatal.c)
- [arch/arm/core/mmu/Kconfig](arch/arm/core/mmu/Kconfig)
- [arch/arm/core/mpu/arm_core_mpu.c](arch/arm/core/mpu/arm_core_mpu.c)
- [arch/arm/core/offsets/offsets_aarch32.c](arch/arm/core/offsets/offsets_aarch32.c)
- [arch/arm/core/stacktrace.c](arch/arm/core/stacktrace.c)
- [arch/arm/core/tls.c](arch/arm/core/tls.c)
- [arch/arm/core/userspace.S](arch/arm/core/userspace.S)
- [arch/arm/include/cortex_m/kernel_arch_func.h](arch/arm/include/cortex_m/kernel_arch_func.h)
- [arch/arm64/core/fpu.c](arch/arm64/core/fpu.c)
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
- [doc/services/connectivity/networking/networking_with_multiple_instances.rst](doc/services/connectivity/networking/networking_with_multiple_instances.rst)
- [include/zephyr/arch/arm/arm-m-switch.h](include/zephyr/arch/arm/arm-m-switch.h)
- [include/zephyr/arch/arm/cortex_a_r/scripts/linker.ld](include/zephyr/arch/arm/cortex_a_r/scripts/linker.ld)
- [include/zephyr/arch/arm/cortex_m/scripts/linker.ld](include/zephyr/arch/arm/cortex_m/scripts/linker.ld)
- [include/zephyr/arch/arm/mpu/arm_mpu_mem_cfg.h](include/zephyr/arch/arm/mpu/arm_mpu_mem_cfg.h)
- [include/zephyr/arch/arm/thread.h](include/zephyr/arch/arm/thread.h)
- [include/zephyr/arch/arm64/scripts/linker.ld](include/zephyr/arch/arm64/scripts/linker.ld)
- [include/zephyr/arch/mips/linker.ld](include/zephyr/arch/mips/linker.ld)
- [include/zephyr/arch/openrisc/linker.ld](include/zephyr/arch/openrisc/linker.ld)
- [include/zephyr/arch/riscv/common/linker.ld](include/zephyr/arch/riscv/common/linker.ld)
- [include/zephyr/arch/rx/linker.ld](include/zephyr/arch/rx/linker.ld)
- [include/zephyr/arch/x86/memory.ld](include/zephyr/arch/x86/memory.ld)
- [include/zephyr/kernel/internal/mm.h](include/zephyr/kernel/internal/mm.h)
- [include/zephyr/linker/linker-tool-gcc.h](include/zephyr/linker/linker-tool-gcc.h)
- [include/zephyr/llext/llext.h](include/zephyr/llext/llext.h)
- [include/zephyr/llext/llext_internal.h](include/zephyr/llext/llext_internal.h)
- [include/zephyr/llext/loader.h](include/zephyr/llext/loader.h)
- [include/zephyr/sys/byteorder.h](include/zephyr/sys/byteorder.h)
- [include/zephyr/toolchain/gcc.h](include/zephyr/toolchain/gcc.h)
- [misc/llext_edk/CMakeLists.txt](misc/llext_edk/CMakeLists.txt)
- [samples/subsys/llext/modules/prj.conf](samples/subsys/llext/modules/prj.conf)
- [scripts/build/gen_offset_header.py](scripts/build/gen_offset_header.py)
- [scripts/coredump/gdbstubs/arch/arm_cortex_m.py](scripts/coredump/gdbstubs/arch/arm_cortex_m.py)
- [scripts/schemas/build-schema.yml](scripts/schemas/build-schema.yml)
- [subsys/debug/thread_info.c](subsys/debug/thread_info.c)
- [subsys/llext/buf_loader.c](subsys/llext/buf_loader.c)
- [subsys/llext/llext.c](subsys/llext/llext.c)
- [subsys/llext/llext_link.c](subsys/llext/llext_link.c)
- [subsys/llext/llext_load.c](subsys/llext/llext_load.c)
- [subsys/llext/llext_mem.c](subsys/llext/llext_mem.c)
- [tests/benchmarks/sched_queues/testcase.yaml](tests/benchmarks/sched_queues/testcase.yaml)
- [tests/kernel/common/testcase.yaml](tests/kernel/common/testcase.yaml)
- [tests/subsys/llext/CMakeLists.txt](tests/subsys/llext/CMakeLists.txt)

</details>



## Purpose and Scope

The LLEXT (Linkable Loadable Extensions) subsystem provides dynamic loading capabilities in Zephyr, enabling runtime loading and linking of binary modules called extensions. This document covers the symbol export/import infrastructure, build-time preparation of export tables, and the Symbol Link Identifier (SLID) system that enables efficient symbol resolution.

For information about the overall build system architecture, see [Build System and Configuration](#2). For linker script details, see [CMake Build System](#2.1).

## System Overview

LLEXT allows the base Zephyr image and dynamically loaded extension modules to share symbols (functions and global objects) through a managed export/import mechanism. The system operates in two modes:

1. **Name-based linking**: Symbols are exported with their string names for runtime lookup.
2. **SLID-based linking**: Symbols are exported with numeric identifiers (SLIDs) for compact, faster lookup when `CONFIG_LLEXT_EXPORT_BUILTINS_BY_SLID` is enabled.

The build system manages these symbols through several stages, including marking symbols in source code, generating intermediate sections, and final binary preparation.

```mermaid
graph TB
    subgraph "Base Image Build"
        EXPORT["EXPORT_SYMBOL(func)<br/>Symbol Marking"]
        COMPILE["Compilation"]
        EXPTAB["Export Table Section<br/>llext_const_symbol_area"]
        PREP["llext_prepare_exptab.py<br/>Table Preparation"]
        FINAL["Final ELF/Binary"]
    end
    
    subgraph "Extension Build"
        EXT_CODE["Extension Code"]
        EXT_EXPORT["LL_EXTENSION_SYMBOL(ext_func)<br/>Extension Exports"]
        EXT_COMPILE["Compilation"]
        EXT_TABLE[".exported_sym Section"]
        EXT_FINAL["Extension Binary"]
    end
    
    subgraph "Runtime"
        LOADER["llext_load() / do_llext_load()"]
        SYMBOL_LOOKUP["llext_find_sym()"]
        RELOC["arch_elf_relocate_pct32 / arch_elf_relocate_abs32"]
        LOADED["Loaded Extension"]
    end
    
    EXPORT --> COMPILE
    COMPILE --> EXPTAB
    EXPTAB --> PREP
    PREP --> FINAL
    
    EXT_CODE --> EXT_COMPILE
    EXT_EXPORT --> EXT_COMPILE
    EXT_COMPILE --> EXT_TABLE
    EXT_TABLE --> EXT_FINAL
    
    FINAL --> LOADER
    EXT_FINAL --> LOADER
    LOADER --> SYMBOL_LOOKUP
    SYMBOL_LOOKUP --> RELOC
    RELOC --> LOADED
```

**Sources**: [subsys/llext/llext_load.c:62-153](), [subsys/llext/llext.c:1-50](), [scripts/build/llext_prepare_exptab.py:1-20]()

## Core Symbol Structures

### Symbol Representation

The system uses two primary structures to represent exported symbols, defined in the core LLEXT headers:

**llext_const_symbol** - Used in base image export tables (immutable, suitable for ROM):

```c
struct llext_const_symbol {
    union {
        const char *const name;  // Symbol name (when name-based)
        const uintptr_t slid;    // Symbol Link ID (when SLID-based)
    };
    const void *const addr;      // Symbol address
};
```

**llext_symbol** - Used for mutable symbol tables (typically in extensions):

```c
struct llext_symbol {
    const char *name;  // Symbol name
    void *addr;        // Symbol address
};
```

Both structures are exactly 2 pointer-sized words to maintain binary compatibility across architectures.

**Sources**: [subsys/llext/llext_load.c:215-220](), [subsys/llext/llext_priv.h:1-30]()

### Symbol Table Structure

The `llext_loader` structure maintains state during the loading process, including the `sect_map` which tracks section offsets and memory indices.

```mermaid
graph LR
    subgraph "Export Table Memory Layout"
        SECTION["llext_const_symbol_area<br/>Section"]
        
        SYM1["llext_const_symbol 1<br/>name/slid | addr"]
        SYM2["llext_const_symbol 2<br/>name/slid | addr"]
        SYM3["llext_const_symbol 3<br/>name/slid | addr"]
        SYMN["llext_const_symbol N<br/>name/slid | addr"]
        
        SECTION --> SYM1
        SYM1 --> SYM2
        SYM2 --> SYM3
        SYM3 --> SYMN
    end
    
    subgraph "String Table (if name-based)"
        STRTAB["llext_exports_strtab"]
        STR1["func_name_1\0"]
        STR2["func_name_2\0"]
        
        STRTAB --> STR1
        STR1 --> STR2
    end
    
    SYM1 -.name ptr.-> STR1
    SYM2 -.name ptr.-> STR2
```

**Sources**: [subsys/llext/llext_load.c:47-56](), [subsys/llext/llext_load.c:113-125]()

## Symbol Export Mechanism

### Export Macros

The system provides macros for exporting symbols from both the base image and extensions. These macros utilize toolchain-specific attributes to ensure symbols are placed in the correct ELF sections.

**Base Image Exports**:
- `EXPORT_SYMBOL(symbol)` - Export with symbol group UNASSIGNED.
- `EXPORT_SYMBOL_NAMED(symbol, name)` - Export with custom name.
- `EXPORT_SYMBOL_IN_GROUP(group, symbol)` - Export in specific group.

**Extension Exports**:
- `LL_EXTENSION_SYMBOL(symbol)` - Export from extension to base image.

```mermaid
graph TB
    subgraph "Symbol Export Decision Flow"
        MACRO["EXPORT_SYMBOL(func)"]
        BUILD_TYPE{"Build Type?"}
        LLEXT_ENABLED{"CONFIG_LLEXT?"}
        GROUP_ENABLED{"Symbol Group<br/>Enabled?"}
        SLID_MODE{"SLID Mode?"}
        
        ACTION_EXT["Add to .exported_sym<br/>(Extension Build)"]
        ACTION_SLID["Add to llext_const_symbol_area<br/>Name in llext_exports_strtab"]
        ACTION_NAME["Add to llext_const_symbol_area<br/>Name inline"]
        ACTION_DISCARD["Mark in discard table<br/>llext_discarded_exports_table"]
        ACTION_NOOP["No-op"]
        
        MACRO --> BUILD_TYPE
        BUILD_TYPE -->|Extension Build| ACTION_EXT
        BUILD_TYPE -->|Base Build| LLEXT_ENABLED
        
        LLEXT_ENABLED -->|Yes| GROUP_ENABLED
        LLEXT_ENABLED -->|No| ACTION_NOOP
        
        GROUP_ENABLED -->|Yes| SLID_MODE
        GROUP_ENABLED -->|No| ACTION_DISCARD
        
        SLID_MODE -->|Yes| ACTION_SLID
        SLID_MODE -->|No| ACTION_NAME
    end
```

**Sources**: [arch/arm/core/elf.c:1-50](), [subsys/llext/llext_load.c:1-38]()

## SLID-Based Linking System

### SLID Generation

When `CONFIG_LLEXT_EXPORT_BUILTINS_BY_SLID` is enabled, Symbol Link Identifiers (SLIDs) replace string names in the export table. A SLID is a deterministic hash of the symbol name generated during the build process.

**Benefits**:
- Reduced memory footprint (no string storage in export table).
- Faster symbol lookup (numeric comparison vs string comparison).
- String names stored separately, excluded from final binary.

**Sources**: [scripts/build/llext_prepare_exptab.py:97-110]()

### Build-Time SLID Injection

The `llext_prepare_exptab.py` script performs the transformation from name-based pointers to SLID values.

```mermaid
graph TB
    subgraph "SLID Preparation Process"
        INPUT["Input ELF<br/>Export table with name pointers"]
        CHECK{"Already<br/>Prepared?"}
        LOAD["Load Export Table<br/>Load String Table"]
        
        subgraph "Processing"
            READ["Read Symbol Names<br/>from llext_exports_strtab"]
            HASH["Generate SLID<br/>for each symbol"]
            DETECT["Collision Detection"]
            SORT["Sort by SLID<br/>(ascending order)"]
            WRITE["Write SLIDs to<br/>export table"]
        end
        
        MARK["Mark Section<br/>SHF_LLEXT_PREPARATION_DONE"]
        OUTPUT["Output ELF<br/>Export table with SLIDs"]
        
        INPUT --> CHECK
        CHECK -->|No| LOAD
        CHECK -->|Yes| OUTPUT
        
        LOAD --> READ
        READ --> HASH
        HASH --> DETECT
        DETECT -->|Collision| ERROR["Error: SLID Collision"]
        DETECT -->|No Collision| SORT
        SORT --> WRITE
        WRITE --> MARK
        MARK --> OUTPUT
    end
```

**Sources**: [scripts/build/llext_prepare_exptab.py:112-209]()

## Linker Script Integration

### Special Sections

The linker script defines several special sections for LLEXT to organize exported symbols and metadata. These are typically handled in the architecture-specific linker scripts.

| Section Name | Purpose | Binary Inclusion |
|--------------|---------|------------------|
| `llext_const_symbol_area` | Main export table | Yes (ROM) |
| `llext_exports_strtab` | Symbol name strings (SLID mode) | No (INFO section) |
| `llext_discarded_exports_table` | Disabled group symbols | No (INFO section) |

In ARM Cortex-M, these are included via `llext-sections.ld` within the main `linker.ld` file.

**Sources**: [include/zephyr/arch/arm/cortex_m/scripts/linker.ld:113-114](), [include/zephyr/arch/arm/cortex_a_r/scripts/linker.ld:113-114]()

```mermaid
graph TB
    subgraph "Linker Section Layout"
        subgraph "Runtime Sections (in binary)"
            ROM["ROMABLE_REGION (FLASH)"]
            EXPTAB["llext_const_symbol_area<br/>(sorted export table)"]
            ROM --> EXPTAB
        end
        
        subgraph "Build-Time Only Sections (INFO)"
            STRTAB["llext_exports_strtab<br/>Symbol names"]
            DISCARD_TAB["llext_discarded_exports_table<br/>Disabled exports"]
        end
        
        EXPTAB -.build-time reference.-> STRTAB
    end
```

**Sources**: [include/zephyr/arch/arm/cortex_m/scripts/linker.ld:22-26](), [include/zephyr/arch/arm/cortex_m/scripts/linker.ld:97-98]()

## Dynamic Module Loading

### Loading Process

The `llext_load()` function (and its internal counterpart `do_llext_load()`) handles the complexity of parsing an ELF file from a `llext_loader` source.

1.  **ELF Header Validation**: `llext_load_elf_data` reads the ELF header and verifies magic numbers.
2.  **Section Identification**: `llext_find_tables` identifies symbol and string tables.
3.  **Memory Allocation**: The loader allocates memory for code and data sections based on the ELF program/section headers.
4.  **Relocation**: `arch_elf_relocate_abs32` or similar architecture-specific functions apply relocations to fix up symbol addresses.

**Sources**: [subsys/llext/llext_load.c:62-98](), [subsys/llext/llext_load.c:158-222](), [subsys/llext/llext_load.c:42-45]()

### ARM Cortex-M Relocation

On ARM Cortex-M, relocations are handled in `arch/arm/core/elf.c`. Common relocation types include `R_ARM_ABS32` and `R_ARM_THM_CALL`.

**Sources**: [arch/arm/core/elf.c:1-100]()

## Build System Integration

### CMake Extensions

The build system provides CMake functions to manage LLEXT builds:
- `llext_config()`: Configures LLEXT-specific options.
- `add_llext_target()`: Adds a build target for an extension module.

**Sources**: [cmake/modules/extensions.cmake:38-41]()

### Linking Stages

Zephyr uses a dynamic number of linking stages. LLEXT exports are finalized in the `zephyr_final` stage after post-processing by the preparation scripts.

**Sources**: [CMakeLists.txt:44-69](), [CMakeLists.txt:92]()

## Summary of Key Functions

| Function | File | Description |
|----------|------|-------------|
| `llext_load` | `subsys/llext/llext_load.c` | Entry point for loading an extension. |
| `llext_find_sym` | `subsys/llext/llext.c` | Resolves a symbol by name or SLID. |
| `arch_elf_relocate_abs32` | `arch/arm/core/elf.c` | Applies absolute 32-bit relocations. |
| `llext_seek` / `llext_read` | `subsys/llext/llext_load.c` | Abstraction for reading ELF data from various sources. |

**Sources**: [subsys/llext/llext_load.c:68-78](), [subsys/llext/llext_load.c:47-56]()

---

# Page: Architecture-Specific Features

# Architecture-Specific Features

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [arch/Kconfig](arch/Kconfig)
- [arch/arc/core/fault.c](arch/arc/core/fault.c)
- [arch/arc/core/mpu/arc_core_mpu.c](arch/arc/core/mpu/arc_core_mpu.c)
- [arch/arc/core/smp.c](arch/arc/core/smp.c)
- [arch/arc/core/timestamp.c](arch/arc/core/timestamp.c)
- [arch/arc/core/tls.c](arch/arc/core/tls.c)
- [arch/arc/include/swap_macros.h](arch/arc/include/swap_macros.h)
- [arch/arm/Kconfig](arch/arm/Kconfig)
- [arch/arm/core/CMakeLists.txt](arch/arm/core/CMakeLists.txt)
- [arch/arm/core/Kconfig](arch/arm/core/Kconfig)
- [arch/arm/core/arm9/Kconfig](arch/arm/core/arm9/Kconfig)
- [arch/arm/core/cortex_a_r/thread.c](arch/arm/core/cortex_a_r/thread.c)
- [arch/arm/core/cortex_m/CMakeLists.txt](arch/arm/core/cortex_m/CMakeLists.txt)
- [arch/arm/core/cortex_m/Kconfig](arch/arm/core/cortex_m/Kconfig)
- [arch/arm/core/cortex_m/arm-m-switch.c](arch/arm/core/cortex_m/arm-m-switch.c)
- [arch/arm/core/cortex_m/coredump.c](arch/arm/core/cortex_m/coredump.c)
- [arch/arm/core/cortex_m/fault.c](arch/arm/core/cortex_m/fault.c)
- [arch/arm/core/cortex_m/fault_s.S](arch/arm/core/cortex_m/fault_s.S)
- [arch/arm/core/cortex_m/svc.S](arch/arm/core/cortex_m/svc.S)
- [arch/arm/core/cortex_m/swap_helper.S](arch/arm/core/cortex_m/swap_helper.S)
- [arch/arm/core/cortex_m/thread.c](arch/arm/core/cortex_m/thread.c)
- [arch/arm/core/cortex_m/vector_table.S](arch/arm/core/cortex_m/vector_table.S)
- [arch/arm/core/elf.c](arch/arm/core/elf.c)
- [arch/arm/core/fatal.c](arch/arm/core/fatal.c)
- [arch/arm/core/mmu/Kconfig](arch/arm/core/mmu/Kconfig)
- [arch/arm/core/mpu/arm_core_mpu.c](arch/arm/core/mpu/arm_core_mpu.c)
- [arch/arm/core/offsets/offsets_aarch32.c](arch/arm/core/offsets/offsets_aarch32.c)
- [arch/arm/core/stacktrace.c](arch/arm/core/stacktrace.c)
- [arch/arm/core/tls.c](arch/arm/core/tls.c)
- [arch/arm/core/userspace.S](arch/arm/core/userspace.S)
- [arch/arm/include/cortex_m/kernel_arch_func.h](arch/arm/include/cortex_m/kernel_arch_func.h)
- [arch/arm64/core/fpu.c](arch/arm64/core/fpu.c)
- [arch/riscv/Kconfig](arch/riscv/Kconfig)
- [arch/riscv/core/fatal.c](arch/riscv/core/fatal.c)
- [arch/riscv/core/fpu.c](arch/riscv/core/fpu.c)
- [arch/riscv/core/isr.S](arch/riscv/core/isr.S)
- [arch/riscv/core/pmp.S](arch/riscv/core/pmp.S)
- [arch/riscv/core/pmp.c](arch/riscv/core/pmp.c)
- [arch/riscv/core/reset.S](arch/riscv/core/reset.S)
- [arch/riscv/core/smp.c](arch/riscv/core/smp.c)
- [arch/riscv/core/switch.S](arch/riscv/core/switch.S)
- [arch/riscv/core/thread.c](arch/riscv/core/thread.c)
- [arch/riscv/core/tls.c](arch/riscv/core/tls.c)
- [arch/riscv/include/kernel_arch_func.h](arch/riscv/include/kernel_arch_func.h)
- [arch/xtensa/Kconfig](arch/xtensa/Kconfig)
- [arch/xtensa/core/CMakeLists.txt](arch/xtensa/core/CMakeLists.txt)
- [arch/xtensa/core/fatal.c](arch/xtensa/core/fatal.c)
- [arch/xtensa/core/gen_zsr.py](arch/xtensa/core/gen_zsr.py)
- [arch/xtensa/core/mpu/mpu_core.c](arch/xtensa/core/mpu/mpu_core.c)
- [arch/xtensa/core/mpu/mpu_regions.c](arch/xtensa/core/mpu/mpu_regions.c)
- [arch/xtensa/core/vector_handlers.c](arch/xtensa/core/vector_handlers.c)
- [arch/xtensa/core/xtensa_asm2_util.S](arch/xtensa/core/xtensa_asm2_util.S)
- [arch/xtensa/core/xtensa_backtrace.c](arch/xtensa/core/xtensa_backtrace.c)
- [arch/xtensa/include/xtensa_exc.h](arch/xtensa/include/xtensa_exc.h)
- [cmake/compiler/compiler_flags_template.cmake](cmake/compiler/compiler_flags_template.cmake)
- [cmake/compiler/gcc/compiler_flags.cmake](cmake/compiler/gcc/compiler_flags.cmake)
- [cmake/linker_script/common/thread-local-storage.cmake](cmake/linker_script/common/thread-local-storage.cmake)
- [doc/kernel/services/smp/smp.rst](doc/kernel/services/smp/smp.rst)
- [doc/releases/migration-guide-4.5.rst](doc/releases/migration-guide-4.5.rst)
- [doc/releases/release-notes-4.5.rst](doc/releases/release-notes-4.5.rst)
- [doc/services/connectivity/networking/net_config_guide.rst](doc/services/connectivity/networking/net_config_guide.rst)
- [drivers/audio/Kconfig.dmic_infineon](drivers/audio/Kconfig.dmic_infineon)
- [drivers/audio/dmic_ambiq_pdm.c](drivers/audio/dmic_ambiq_pdm.c)
- [drivers/audio/dmic_infineon.c](drivers/audio/dmic_infineon.c)
- [drivers/audio/dmic_mcux.c](drivers/audio/dmic_mcux.c)
- [drivers/audio/dmic_nrfx_pdm.c](drivers/audio/dmic_nrfx_pdm.c)
- [drivers/audio/dmic_nxp_micfil.c](drivers/audio/dmic_nxp_micfil.c)
- [drivers/serial/Kconfig.virtio_console](drivers/serial/Kconfig.virtio_console)
- [drivers/video/ov767x.c](drivers/video/ov767x.c)
- [dts/bindings/video/ovti,ov7670.yaml](dts/bindings/video/ovti,ov7670.yaml)
- [dts/bindings/video/ovti,ov7675.yaml](dts/bindings/video/ovti,ov7675.yaml)
- [include/zephyr/arch/arm/arm-m-switch.h](include/zephyr/arch/arm/arm-m-switch.h)
- [include/zephyr/arch/arm/thread.h](include/zephyr/arch/arm/thread.h)
- [include/zephyr/arch/riscv/arch.h](include/zephyr/arch/riscv/arch.h)
- [include/zephyr/arch/riscv/csr.h](include/zephyr/arch/riscv/csr.h)
- [include/zephyr/arch/riscv/icsr.h](include/zephyr/arch/riscv/icsr.h)
- [include/zephyr/arch/xtensa/atomic_xtensa.h](include/zephyr/arch/xtensa/atomic_xtensa.h)
- [include/zephyr/arch/xtensa/mpu.h](include/zephyr/arch/xtensa/mpu.h)
- [include/zephyr/audio/dmic.h](include/zephyr/audio/dmic.h)
- [include/zephyr/linker/linker-defs.h](include/zephyr/linker/linker-defs.h)
- [include/zephyr/linker/thread-local-storage.ld](include/zephyr/linker/thread-local-storage.ld)
- [include/zephyr/llext/llext.h](include/zephyr/llext/llext.h)
- [include/zephyr/llext/llext_internal.h](include/zephyr/llext/llext_internal.h)
- [include/zephyr/llext/loader.h](include/zephyr/llext/loader.h)
- [kernel/Kconfig](kernel/Kconfig)
- [kernel/compiler_stack_protect.c](kernel/compiler_stack_protect.c)
- [kernel/include/kernel_tls.h](kernel/include/kernel_tls.h)
- [kernel/init.c](kernel/init.c)
- [kernel/usage.c](kernel/usage.c)
- [kernel/userspace/Kconfig](kernel/userspace/Kconfig)
- [kernel/userspace/Kconfig.mem_domain](kernel/userspace/Kconfig.mem_domain)
- [lib/os/Kconfig](lib/os/Kconfig)
- [lib/os/Kconfig.atomics](lib/os/Kconfig.atomics)
- [lib/os/atomic_c.c](lib/os/atomic_c.c)
- [lib/os/boot_args.c](lib/os/boot_args.c)
- [lib/os/boot_banner.c](lib/os/boot_banner.c)
- [samples/subsys/llext/modules/prj.conf](samples/subsys/llext/modules/prj.conf)
- [scripts/build/gen_relocate_app.py](scripts/build/gen_relocate_app.py)
- [scripts/coredump/gdbstubs/arch/arm_cortex_m.py](scripts/coredump/gdbstubs/arch/arm_cortex_m.py)
- [soc/cdns/sample_controller32/include/xtensa-sample-controller32.ld](soc/cdns/sample_controller32/include/xtensa-sample-controller32.ld)
- [soc/cdns/sample_controller32/mpu.c](soc/cdns/sample_controller32/mpu.c)
- [subsys/debug/thread_info.c](subsys/debug/thread_info.c)
- [subsys/llext/buf_loader.c](subsys/llext/buf_loader.c)
- [subsys/llext/llext.c](subsys/llext/llext.c)
- [subsys/llext/llext_link.c](subsys/llext/llext_link.c)
- [subsys/llext/llext_load.c](subsys/llext/llext_load.c)
- [subsys/llext/llext_mem.c](subsys/llext/llext_mem.c)
- [tests/benchmarks/sched_queues/testcase.yaml](tests/benchmarks/sched_queues/testcase.yaml)
- [tests/misc/check_init_priorities/validate_check_init_priorities_output.py](tests/misc/check_init_priorities/validate_check_init_priorities_output.py)
- [tests/subsys/llext/CMakeLists.txt](tests/subsys/llext/CMakeLists.txt)
- [tests/subsys/openthread/prj.conf](tests/subsys/openthread/prj.conf)

</details>



## Purpose and Scope

This page documents the architecture-specific features and implementations in Zephyr RTOS. It covers how Zephyr abstracts and implements low-level CPU architecture functionality across different processor architectures, including memory management, interrupt handling, context switching, and hardware initialization.

This page provides a high-level overview of architecture-specific features. For detailed information about specific architectures:
- For Xtensa MMU and context switching details, see [Xtensa MMU and Context Switching](#3.1)
- For RISC-V Bouffalolab SoC support, see [RISC-V SoC Support (Bouffalolab)](#3.2)
- For ARM Cortex-M integration, see [ARM Cortex-M Integration](#3.3)

For build system integration of architecture-specific code, see [CMake Build System](#2.1).

---

## Architecture Abstraction Model

Zephyr implements a layered architecture abstraction model that separates portable kernel code from architecture-specific implementations. The architecture layer provides standardized interfaces to the kernel while allowing each architecture to implement features according to its hardware capabilities.

### Architecture Layer Organization

```mermaid
graph TB
    subgraph "Portable Kernel Layer"
        KERNEL["Kernel Core<br/>kernel/"]
        THREADS["Thread Scheduler"]
        SYNC["Synchronization<br/>Primitives"]
        MM_CORE["Memory Management<br/>Core"]
    end
    
    subgraph "Architecture Interface Layer"
        ARCH_API["Architecture API<br/>include/zephyr/arch/*/arch.h"]
        ARCH_TYPES["Architecture Types<br/>arch.h, structs.h"]
        SWAP["Context Switch API<br/>arch_switch()"]
        EXCEPT["Exception Handling<br/>arch_exception_*()"]
    end
    
    subgraph "Xtensa Implementation"
        XTENSA_CORE["arch/xtensa/core/"]
        XTENSA_MPU["mpu_core.c<br/>Xtensa MPU Driver"]
        XTENSA_SWITCH["xtensa_asm2_util.S<br/>xtensa_switch"]
        XTENSA_VECTOR["vector_handlers.c<br/>Exception Handlers"]
    end
    
    subgraph "RISC-V Implementation"
        RISCV_CORE["arch/riscv/core/"]
        RISCV_PMP["pmp.c<br/>Physical Memory Protection"]
        RISCV_ISR["isr.S<br/>_isr_wrapper"]
        RISCV_SOC["soc/bflb/bl*x/<br/>SoC Init"]
    end
    
    subgraph "ARM Implementation"
        ARM_CORE["arch/arm/core/"]
        ARM_SWITCH["arm-m-switch.c<br/>Context Switch Logic"]
        ARM_MPU["MPU Configuration"]
        ARM_NVIC["NVIC/CLIC<br/>Interrupt Controller"]
    end
    
    KERNEL --> ARCH_API
    THREADS --> SWAP
    SYNC --> EXCEPT
    MM_CORE --> ARCH_API
    
    ARCH_API --> XTENSA_CORE
    SWAP --> XTENSA_SWITCH
    EXCEPT --> XTENSA_VECTOR
    ARCH_API --> XTENSA_MPU
    
    ARCH_API --> RISCV_CORE
    RISCV_CORE --> RISCV_PMP
    RISCV_CORE --> RISCV_ISR
    RISCV_CORE --> RISCV_SOC
    
    ARCH_API --> ARM_CORE
    ARM_CORE --> ARM_SWITCH
    ARM_CORE --> ARM_MPU
    ARM_CORE --> ARM_NVIC
```

**Sources:** [arch/Kconfig:147-163](), [arch/riscv/core/pmp.c:1-41](), [arch/xtensa/core/mpu/mpu_core.c:1-35](), [arch/arm/core/cortex_m/arm-m-switch.c:1-135]()

---

## Architecture Feature Comparison

The following table summarizes key architectural features across the main architectures supported by Zephyr:

| Feature | Xtensa | RISC-V | ARM Cortex-M |
|---------|--------|--------|--------------|
| **Memory Protection** | MMU or MPU | PMP (Physical Memory Protection) | MPU (Memory Protection Unit) |
| **Context Switch** | Register windows spill/fill | Standard register save | NVIC with hardware/software stack frames |
| **Userspace Support** | Supported via MMU/MPU | Supported via PMP | Supported via MPU |
| **Stack Guard** | Supported | Supported (PMP/Custom) | Supported (MPU/SPLIM) |
| **FPU Support** | Optional HiFi DSP | Optional (F/D extensions) | Optional (FPv4/FPv5) |
| **Address Space** | 32-bit | 32/64-bit | 32-bit |

**Sources:** [arch/Kconfig:31-62](), [arch/Kconfig:121-146](), [arch/Kconfig:147-163](), [arch/arm/core/Kconfig:15-39]()

---

## Memory Management Architecture

### RISC-V PMP (Physical Memory Protection)
RISC-V architectures use PMP to manage memory access. PMP slots are configured in memory to avoid frequent CSR read-modify-write cycles, using a shadow copy in RAM for efficiency [arch/riscv/core/pmp.c:14-21]().

```mermaid
graph TD
    subgraph "PMP Configuration"
        PMP_CFG["pmpcfgX CSRs"]
        PMP_ADDR["pmpaddrX CSRs"]
    end
    
    subgraph "Address Matching Modes"
        TOR["TOR (Top of Range)"]
        NA4["NA4 (Naturally Aligned 4-byte)"]
        NAPOT["NAPOT (Naturally Aligned Power-of-Two)"]
    end
    
    subgraph "Protection"
        R["Read (PMP_R)"]
        W["Write (PMP_W)"]
        X["Execute (PMP_X)"]
        L["Lock (PMP_L)"]
    end
    
    PMP_CFG --> TOR
    PMP_CFG --> NA4
    PMP_CFG --> NAPOT
    
    PMP_CFG --> R
    PMP_CFG --> W
    PMP_CFG --> X
    PMP_CFG --> L
```

**Sources:** [arch/riscv/core/pmp.c:8-108](), [arch/riscv/Kconfig:135-140]()

### Xtensa MPU Architecture
The Xtensa MPU implementation manages foreground and background maps. Each MPU region is described by two entries representing start and end boundaries [arch/xtensa/core/mpu/mpu_core.c:43-53]().

**Key Components:**
- **`xtensa_mpu_map_fg_kernel`**: Foreground map for kernel mode [arch/xtensa/core/mpu/mpu_core.c:32]().
- **`xtensa_mpu_lock`**: Spinlock ensuring atomic MPU region updates [arch/xtensa/core/mpu/mpu_core.c:35]().

**Sources:** [arch/xtensa/core/mpu/mpu_core.c:31-74](), [arch/Kconfig:159-160]()

---

## Interrupt and Exception Handling

### RISC-V Exception Wrapper
The `_isr_wrapper` serves as the generic entry point for all exceptions, interrupts, and faults [arch/riscv/core/isr.S:171]().

```mermaid
graph TB
    TRAP["Trap Entry (_isr_wrapper)"]
    
    subgraph "Context Save"
        USER_CHECK{"From User?"}
        SW_STACK["Switch to Privileged Stack"]
        SAVE_ESF["Save Caller-Saved (ESF)"]
    end
    
    subgraph "Dispatch"
        SOC_HAND["__soc_handle_irq"]
        ISR_TABLE["_sw_isr_table lookup"]
        EXEC["Execute ISR"]
    end
    
    TRAP --> USER_CHECK
    USER_CHECK -- Yes --> SW_STACK
    SW_STACK --> SAVE_ESF
    USER_CHECK -- No --> SAVE_ESF
    
    SAVE_ESF --> SOC_HAND
    SOC_HAND --> ISR_TABLE
    ISR_TABLE --> EXEC
```

**Sources:** [arch/riscv/core/isr.S:171-216](), [arch/riscv/Kconfig:141-160]()

### ARM Cortex-M Exception Exit
ARM Cortex-M uses a "tail-fixup" logic to defer context switching until the very last moment of interrupt exit, optimizing latency [include/zephyr/arch/arm/arm-m-switch.h:159-165]().

**Sources:** [include/zephyr/arch/arm/arm-m-switch.h:156-175](), [arch/arm/core/cortex_m/arm-m-switch.c:179-190]()

---

## Context Switching Mechanisms

### ARM Cortex-M `CONFIG_USE_SWITCH`
When `CONFIG_USE_SWITCH` is enabled, Zephyr uses a unified frame approach to manage transitions between thread contexts and hardware exception frames [arch/arm/core/cortex_m/arm-m-switch.c:57-80]().

| Frame Type | Description |
|------------|-------------|
| `hw_frame_base` | Standard hardware-pushed frame (r0-r3, r12, lr, pc, xpsr) [arch/arm/core/cortex_m/arm-m-switch.c:8-14]() |
| `synth_frame` | Minimal hardware frame + r4-r11 for switch Hand-off [arch/arm/core/cortex_m/arm-m-switch.c:39-43]() |
| `switch_frame` | Zephyr's custom frame for suspended threads [arch/arm/core/cortex_m/arm-m-switch.c:46-54]() |

**Sources:** [arch/arm/core/cortex_m/arm-m-switch.c:7-97](), [include/zephyr/arch/arm/arm-m-switch.h:49-70]()

---

## Architecture-Specific Configuration

Architecture selection is performed at the Kconfig level, which then triggers the selection of architecture-specific capabilities.

- **Xtensa**: Selects `USE_SWITCH`, `ARCH_HAS_DIRECTED_IPIS`, and `ARCH_HAS_USERSPACE` if MMU/MPU is present [arch/Kconfig:147-160]().
- **RISC-V**: Selects `ARCH_HAS_CODE_DATA_RELOCATION` and `ARCH_SUPPORTS_COREDUMP` [arch/Kconfig:121-132]().
- **ARM**: Selects `ARCH_SUPPORTS_COREDUMP` and `GEN_PRIV_STACKS` for Cortex-M [arch/Kconfig:31-40]().

**Sources:** [arch/Kconfig:21-188](), [kernel/Kconfig:12-30]()

For detailed information about specific architectures, see the child pages:
- [Xtensa MMU and Context Switching](#3.1)
- [RISC-V SoC Support (Bouffalolab)](#3.2)
- [ARM Cortex-M Integration](#3.3)

---

# Page: Xtensa MMU and Context Switching

# Xtensa MMU and Context Switching

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [arch/arc/core/mpu/Kconfig](arch/arc/core/mpu/Kconfig)
- [arch/arm/core/cortex_a_r/CMakeLists.txt](arch/arm/core/cortex_a_r/CMakeLists.txt)
- [arch/arm/core/cortex_a_r/cpu_idle.c](arch/arm/core/cortex_a_r/cpu_idle.c)
- [arch/common/CMakeLists.txt](arch/common/CMakeLists.txt)
- [arch/common/pm.c](arch/common/pm.c)
- [arch/xtensa/Kconfig](arch/xtensa/Kconfig)
- [arch/xtensa/core/CMakeLists.txt](arch/xtensa/core/CMakeLists.txt)
- [arch/xtensa/core/fatal.c](arch/xtensa/core/fatal.c)
- [arch/xtensa/core/gen_zsr.py](arch/xtensa/core/gen_zsr.py)
- [arch/xtensa/core/mpu/mpu_core.c](arch/xtensa/core/mpu/mpu_core.c)
- [arch/xtensa/core/mpu/mpu_regions.c](arch/xtensa/core/mpu/mpu_regions.c)
- [arch/xtensa/core/vector_handlers.c](arch/xtensa/core/vector_handlers.c)
- [arch/xtensa/core/xtensa_asm2_util.S](arch/xtensa/core/xtensa_asm2_util.S)
- [arch/xtensa/core/xtensa_backtrace.c](arch/xtensa/core/xtensa_backtrace.c)
- [arch/xtensa/include/xtensa_exc.h](arch/xtensa/include/xtensa_exc.h)
- [doc/kernel/services/smp/smp.rst](doc/kernel/services/smp/smp.rst)
- [doc/releases/migration-guide-4.5.rst](doc/releases/migration-guide-4.5.rst)
- [doc/releases/release-notes-4.5.rst](doc/releases/release-notes-4.5.rst)
- [doc/services/connectivity/networking/net_config_guide.rst](doc/services/connectivity/networking/net_config_guide.rst)
- [drivers/audio/Kconfig.dmic_infineon](drivers/audio/Kconfig.dmic_infineon)
- [drivers/audio/dmic_ambiq_pdm.c](drivers/audio/dmic_ambiq_pdm.c)
- [drivers/audio/dmic_infineon.c](drivers/audio/dmic_infineon.c)
- [drivers/audio/dmic_mcux.c](drivers/audio/dmic_mcux.c)
- [drivers/audio/dmic_nrfx_pdm.c](drivers/audio/dmic_nrfx_pdm.c)
- [drivers/audio/dmic_nxp_micfil.c](drivers/audio/dmic_nxp_micfil.c)
- [drivers/video/ov767x.c](drivers/video/ov767x.c)
- [dts/bindings/video/ovti,ov7670.yaml](dts/bindings/video/ovti,ov7670.yaml)
- [dts/bindings/video/ovti,ov7675.yaml](dts/bindings/video/ovti,ov7675.yaml)
- [include/zephyr/app_memory/mem_domain.h](include/zephyr/app_memory/mem_domain.h)
- [include/zephyr/arch/arch_interface.h](include/zephyr/arch/arch_interface.h)
- [include/zephyr/arch/xtensa/atomic_xtensa.h](include/zephyr/arch/xtensa/atomic_xtensa.h)
- [include/zephyr/arch/xtensa/mpu.h](include/zephyr/arch/xtensa/mpu.h)
- [include/zephyr/audio/dmic.h](include/zephyr/audio/dmic.h)
- [include/zephyr/kernel/thread.h](include/zephyr/kernel/thread.h)
- [include/zephyr/kernel_structs.h](include/zephyr/kernel_structs.h)
- [include/zephyr/spinlock.h](include/zephyr/spinlock.h)
- [include/zephyr/sys/time_units.h](include/zephyr/sys/time_units.h)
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
- [kernel/usage.c](kernel/usage.c)
- [kernel/userspace/futex.c](kernel/userspace/futex.c)
- [kernel/userspace/mem_domain.c](kernel/userspace/mem_domain.c)
- [kernel/userspace/userspace_handler.c](kernel/userspace/userspace_handler.c)
- [kernel/work.c](kernel/work.c)
- [lib/os/p4wq.c](lib/os/p4wq.c)
- [soc/cdns/sample_controller32/include/xtensa-sample-controller32.ld](soc/cdns/sample_controller32/include/xtensa-sample-controller32.ld)
- [soc/cdns/sample_controller32/mpu.c](soc/cdns/sample_controller32/mpu.c)
- [subsys/debug/Kconfig](subsys/debug/Kconfig)

</details>



This page describes the Xtensa Memory Management Unit (MMU) implementation in Zephyr, focusing on its 2-level page table architecture, TLB management, ASID-based memory domain isolation, and the context switching mechanism that swaps page tables between threads.

For general memory management concepts across all architectures, see [Architecture-Specific Features](#3). For RISC-V and ARM memory management, see [RISC-V SoC Support (Bouffalolab)](#3.2) and [ARM Cortex-M Integration](#3.3) respectively.

## Overview

The Xtensa MMU implementation provides virtual memory support with hardware-assisted address translation. The architecture uses a 2-level page table structure with 4KB pages, automatic TLB refill for fast address translation, and ASID-based isolation for userspace support. Context switching involves swapping page tables and updating critical TLB entries.

**Sources:** [arch/xtensa/Kconfig:190-198](), [arch/xtensa/core/mpu/mpu_core.c:31-74]()

## Page Table Architecture

### Two-Level Page Table Structure

```mermaid
graph TB
    subgraph "Virtual Address (32-bit)"
        VA["Virtual Address"]
        L1_IDX["Bits 31-22<br/>L1 Index (10 bits)"]
        L2_IDX["Bits 21-12<br/>L2 Index (10 bits)"]
        OFFSET["Bits 11-0<br/>Page Offset (12 bits)"]
    end
    
    subgraph "Page Table Hierarchy"
        L1_TABLE["L1 Page Table<br/>(1024 entries x 4 bytes)<br/>l1_page_tables"]
        L1_ENTRY["L1 PTE<br/>Points to L2 Table"]
        L2_TABLE["L2 Page Table<br/>(1024 entries x 4 bytes)<br/>l2_page_tables"]
        L2_ENTRY["L2 PTE<br/>PPN + Attributes"]
    end
    
    subgraph "Physical Memory"
        PHYS_PAGE["Physical Page<br/>(4KB)"]
    end
    
    VA --> L1_IDX
    VA --> L2_IDX
    VA --> OFFSET
    
    L1_IDX --> L1_TABLE
    L1_TABLE --> L1_ENTRY
    L1_ENTRY --> L2_TABLE
    
    L2_IDX --> L2_TABLE
    L2_TABLE --> L2_ENTRY
    L2_ENTRY --> PHYS_PAGE
    
    OFFSET --> PHYS_PAGE
```

The MMU uses a two-level page table structure where each level contains 1024 entries:

- **L1 Page Tables**: Top-level tables indexed by bits 31-22 of the virtual address. Each entry either points to an L2 table or is marked illegal.
- **L2 Page Tables**: Second-level tables indexed by bits 21-12 of the virtual address. Each entry contains the physical page number and access attributes.

**Sources:** [arch/xtensa/Kconfig:240-249](), [arch/xtensa/core/mpu/mpu_core.c:132-149]()

### Page Table Entry Format

```mermaid
graph LR
    subgraph "PTE (32 bits)"
        PPN["PPN [31:12]<br/>Physical Page Number"]
        SW["SW [11:6]<br/>Backup Ring + Attrs"]
        RING["Ring [5:4]"]
        ATTR["Attr [3:0]"]
    end
    
    subgraph "Attribute Bits"
        CACHED["Cache Mode [3:2]"]
        WX["Write/Execute [1:0]"]
    end
    
    subgraph "Ring Values"
        R0["RING_KERNEL (0)"]
        R2["RING_USER (2)"]
        R3["RING_SHARED (3)"]
    end
    
    ATTR --> CACHED
    ATTR --> WX
    RING --> R0
    RING --> R2
    RING --> R3
```

Each PTE contains:

- **PPN (bits 31-12)**: Physical Page Number - the upper 20 bits of the physical address.
- **SW (bits 11-6)**: Software-defined backup storage for attributes and ring during permission changes.
- **Ring (bits 5-4)**: Ring level (0=kernel, 2=user, 3=shared).
- **Attributes (bits 3-0)**: Cache mode and access permissions.

**Sources:** [arch/xtensa/core/mpu/mpu_core.c:68-74](), [arch/xtensa/core/mpu/mpu_core.c:204-211]()

### Key Data Structures and Functions

| Symbol | Type | Purpose |
|--------|------|---------|
| `l1_page_tables` | Array | L1 page tables (controlled by `CONFIG_XTENSA_MMU_NUM_L1_TABLES`) |
| `l2_page_tables` | Array | L2 page tables (controlled by `CONFIG_XTENSA_MMU_NUM_L2_TABLES`) |
| `xtensa_mpu_lock` | `struct k_spinlock` | Protects atomic updates to memory protection regions |
| `find_memory_type` | Function | Maps memory regions to Xtensa-specific memory types |
| `check_addr_in_mpu_entries` | Function | Matches addresses to MPU/MMU map entries |

**Sources:** [arch/xtensa/core/mpu/mpu_core.c:32-35](), [arch/xtensa/core/mpu/mpu_core.c:82-95](), [arch/xtensa/core/mpu/mpu_core.c:114-167]()

## TLB Organization and Management

### TLB Structure

```mermaid
graph TB
    subgraph "Instruction TLB (ITLB)"
        ITLB_WAYS["7 Ways"]
        ITLB_AUTO["Ways 0-3: Auto-refill"]
        ITLB_MANUAL["Ways 4-6: Manual"]
    end
    
    subgraph "Data TLB (DTLB)"
        DTLB_WAYS["10 Ways"]
        DTLB_AUTO["Ways 0-3: Auto-refill"]
        DTLB_PTE["Way 7: Page Table Pinned"]
        DTLB_VEC["Way 8: Vecbase Pinned"]
        DTLB_MANUAL["Way 9: Manual"]
    end
    
    subgraph "Auto-refill Mechanism"
        MISS["TLB Miss"]
        HW_REFILL["Hardware Refill<br/>from Page Tables"]
        PTEVADDR["PTEVADDR Register<br/>Points to L1 Table"]
    end
    
    ITLB_WAYS --> ITLB_AUTO
    ITLB_WAYS --> ITLB_MANUAL
    
    DTLB_WAYS --> DTLB_AUTO
    DTLB_WAYS --> DTLB_PTE
    DTLB_WAYS --> DTLB_VEC
    DTLB_WAYS --> DTLB_MANUAL
    
    MISS --> HW_REFILL
    HW_REFILL --> PTEVADDR
    PTEVADDR --> DTLB_AUTO
```

The Xtensa TLB consists of multiple ways for instruction and data. Critical mappings (page table itself, exception vectors) are pinned to prevent eviction during auto-refill operations.

**Sources:** [arch/xtensa/Kconfig:227-231](), [arch/xtensa/core/mpu/mpu_core.c:42-61]()

## Context Switching and Page Table Swapping

### Context Switch Logic

```mermaid
graph LR
    subgraph "Scheduler Entities"
        SCHED_SPIN["_sched_spinlock"]
        CURR["_current"]
        NEXT["next_up()"]
    end
    
    subgraph "Context Switch Actions"
        SAVE["arch_switch (save)"]
        SWAP_PT["SWAP_PAGE_TABLE"]
        RESTORE["arch_switch (restore)"]
    end
    
    subgraph "MMU Hardware"
        PTEV["PTEVADDR"]
        RAS["RASID"]
    end
    
    CURR --> SAVE
    SAVE --> NEXT
    NEXT --> SWAP_PT
    SWAP_PT --> PTEV
    SWAP_PT --> RAS
    RAS --> RESTORE
```

Context switching in Xtensa requires an atomic swap of the address space if the incoming thread belongs to a different memory domain.

1.  **Scheduler Lock**: The scheduler acquires `_sched_spinlock` [kernel/sched.c:35]().
2.  **Thread Selection**: `next_up()` determines the next thread to run [kernel/sched.c:56-137]().
3.  **Page Table Swap**: If the thread uses a custom memory domain, the `SWAP_PAGE_TABLE` macro updates the `PTEVADDR` and `RASID` registers [arch/xtensa/include/xtensa_asm2.inc.S:241-262]().

**Sources:** [kernel/sched.c:35-137](), [arch/xtensa/include/xtensa_asm2.inc.S:228-263]()

### Scheduler and Context Switching

| Code Entity | File | Role |
|-------------|------|------|
| `_sched_spinlock` | `kernel/sched.c` | Global lock protecting scheduler state [kernel/sched.c:35]() |
| `next_up()` | `kernel/sched.c` | Selects the next thread from the ready queue [kernel/sched.c:56]() |
| `z_swap_next_thread()` | `kernel/include/ksched.h` | High-level wrapper for context switching [kernel/include/ksched.h:98]() |
| `SWAP_PAGE_TABLE` | `arch/xtensa/include/xtensa_asm2.inc.S` | Assembly macro for MMU register updates [arch/xtensa/include/xtensa_asm2.inc.S:241]() |

**Sources:** [kernel/sched.c:35-137](), [kernel/include/ksched.h:86-98](), [arch/xtensa/include/xtensa_asm2.inc.S:241-262]()

## Initialization and Configuration

### Key Configuration Options

| Kconfig Option | Default | Purpose |
|----------------|---------|---------|
| `CONFIG_XTENSA_MMU` | n | Enable MMU support [arch/xtensa/Kconfig:190]() |
| `CONFIG_XTENSA_MMU_PTEVADDR` | 0x20000000 | Virtual address for page tables [arch/xtensa/Kconfig:227]() |
| `CONFIG_XTENSA_MMU_NUM_L1_TABLES` | 4 | Number of L1 page tables for domains [arch/xtensa/Kconfig:240]() |
| `CONFIG_USERSPACE` | n | Enables memory domain isolation and ASIDs [arch/xtensa/Kconfig:193]() |

**Sources:** [arch/xtensa/Kconfig:190-249]()

### MPU/MMU Region Comparison

The Xtensa architecture often uses MPU entries to describe MMU regions. MPU regions are described by two entries: `[entry_a_address, entry_b_address)`. Disjoint memory regions consume additional entries.

**Sources:** [arch/xtensa/core/mpu/mpu_core.c:42-61](), [arch/xtensa/core/mpu/mpu_core.c:132-149]()

---

# Page: RISC-V SoC Support (Bouffalolab)

# RISC-V SoC Support (Bouffalolab)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [arch/riscv/Kconfig](arch/riscv/Kconfig)
- [arch/riscv/core/fatal.c](arch/riscv/core/fatal.c)
- [arch/riscv/core/fpu.c](arch/riscv/core/fpu.c)
- [arch/riscv/core/isr.S](arch/riscv/core/isr.S)
- [arch/riscv/core/pmp.S](arch/riscv/core/pmp.S)
- [arch/riscv/core/pmp.c](arch/riscv/core/pmp.c)
- [arch/riscv/core/reset.S](arch/riscv/core/reset.S)
- [arch/riscv/core/smp.c](arch/riscv/core/smp.c)
- [arch/riscv/core/switch.S](arch/riscv/core/switch.S)
- [arch/riscv/core/thread.c](arch/riscv/core/thread.c)
- [arch/riscv/core/tls.c](arch/riscv/core/tls.c)
- [arch/riscv/include/kernel_arch_func.h](arch/riscv/include/kernel_arch_func.h)
- [boards/aithinker/ai_m61_32s_kit/ai_m61_32s.dtsi](boards/aithinker/ai_m61_32s_kit/ai_m61_32s.dtsi)
- [boards/aithinker/ai_m61_32s_kit/ai_m61_32s_kit_bl618m05q2i_safe_overclock.dts](boards/aithinker/ai_m61_32s_kit/ai_m61_32s_kit_bl618m05q2i_safe_overclock.dts)
- [boards/aithinker/ai_m61_32s_kit/ai_m61_32s_kit_bl618m05q2i_unsafe_overclock.dts](boards/aithinker/ai_m61_32s_kit/ai_m61_32s_kit_bl618m05q2i_unsafe_overclock.dts)
- [boards/aithinker/ai_m62_12f_kit/ai_m62_12f.dtsi](boards/aithinker/ai_m62_12f_kit/ai_m62_12f.dtsi)
- [boards/aithinker/ai_m62_12f_kit/ai_m62_12f_kit.yaml](boards/aithinker/ai_m62_12f_kit/ai_m62_12f_kit.yaml)
- [boards/aithinker/ai_wb2_12f_kit/ai_wb2_12f.dtsi](boards/aithinker/ai_wb2_12f_kit/ai_wb2_12f.dtsi)
- [boards/aithinker/ai_wb2_12f_kit/ai_wb2_12f_kit.yaml](boards/aithinker/ai_wb2_12f_kit/ai_wb2_12f_kit.yaml)
- [boards/bflb/bl60x/bl604e_iot_dvk/bl604e_iot_dvk.dts](boards/bflb/bl60x/bl604e_iot_dvk/bl604e_iot_dvk.dts)
- [boards/doiting/dt_bl10_devkit/dt_bl10_devkit.dts](boards/doiting/dt_bl10_devkit/dt_bl10_devkit.dts)
- [boards/doiting/dt_xt_zb1_devkit/dt_xt_zb1-pinctrl.dtsi](boards/doiting/dt_xt_zb1_devkit/dt_xt_zb1-pinctrl.dtsi)
- [boards/doiting/dt_xt_zb1_devkit/dt_xt_zb1.dtsi](boards/doiting/dt_xt_zb1_devkit/dt_xt_zb1.dtsi)
- [boards/doiting/dt_xt_zb1_devkit/dt_xt_zb1_devkit.yaml](boards/doiting/dt_xt_zb1_devkit/dt_xt_zb1_devkit.yaml)
- [boards/sipeed/maix_m0s_dock/maix_m0s.dtsi](boards/sipeed/maix_m0s_dock/maix_m0s.dtsi)
- [cmake/compiler/compiler_flags_template.cmake](cmake/compiler/compiler_flags_template.cmake)
- [cmake/compiler/gcc/compiler_flags.cmake](cmake/compiler/gcc/compiler_flags.cmake)
- [cmake/linker_script/common/thread-local-storage.cmake](cmake/linker_script/common/thread-local-storage.cmake)
- [drivers/clock_control/clock_control_bl60x.c](drivers/clock_control/clock_control_bl60x.c)
- [drivers/clock_control/clock_control_bl61x.c](drivers/clock_control/clock_control_bl61x.c)
- [drivers/serial/Kconfig.virtio_console](drivers/serial/Kconfig.virtio_console)
- [dts/bindings/bluetooth/bflb,bt-hci.yaml](dts/bindings/bluetooth/bflb,bt-hci.yaml)
- [dts/bindings/clock/bflb,bclk.yaml](dts/bindings/clock/bflb,bclk.yaml)
- [dts/bindings/clock/bflb,f32k.yaml](dts/bindings/clock/bflb,f32k.yaml)
- [dts/riscv/bflb/bl60x.dtsi](dts/riscv/bflb/bl60x.dtsi)
- [dts/riscv/bflb/bl60x_em_8kb.dtsi](dts/riscv/bflb/bl60x_em_8kb.dtsi)
- [dts/riscv/bflb/bl61x.dtsi](dts/riscv/bflb/bl61x.dtsi)
- [dts/riscv/bflb/bl61x_em_32kb.dtsi](dts/riscv/bflb/bl61x_em_32kb.dtsi)
- [dts/riscv/bflb/bl61x_em_64kb.dtsi](dts/riscv/bflb/bl61x_em_64kb.dtsi)
- [dts/riscv/bflb/bl70x.dtsi](dts/riscv/bflb/bl70x.dtsi)
- [dts/riscv/bflb/bl70xl.dtsi](dts/riscv/bflb/bl70xl.dtsi)
- [include/zephyr/arch/riscv/arch.h](include/zephyr/arch/riscv/arch.h)
- [include/zephyr/arch/riscv/csr.h](include/zephyr/arch/riscv/csr.h)
- [include/zephyr/arch/riscv/icsr.h](include/zephyr/arch/riscv/icsr.h)
- [include/zephyr/dt-bindings/clock/bflb_bl60x_clock.h](include/zephyr/dt-bindings/clock/bflb_bl60x_clock.h)
- [include/zephyr/dt-bindings/clock/bflb_bl61x_clock.h](include/zephyr/dt-bindings/clock/bflb_bl61x_clock.h)
- [include/zephyr/dt-bindings/clock/bflb_bl70x_clock.h](include/zephyr/dt-bindings/clock/bflb_bl70x_clock.h)
- [include/zephyr/dt-bindings/clock/bflb_clock_common.h](include/zephyr/dt-bindings/clock/bflb_clock_common.h)
- [include/zephyr/linker/linker-defs.h](include/zephyr/linker/linker-defs.h)
- [include/zephyr/linker/thread-local-storage.ld](include/zephyr/linker/thread-local-storage.ld)
- [kernel/Kconfig](kernel/Kconfig)
- [kernel/compiler_stack_protect.c](kernel/compiler_stack_protect.c)
- [kernel/include/kernel_tls.h](kernel/include/kernel_tls.h)
- [kernel/init.c](kernel/init.c)
- [kernel/userspace/Kconfig](kernel/userspace/Kconfig)
- [kernel/userspace/Kconfig.mem_domain](kernel/userspace/Kconfig.mem_domain)
- [lib/os/Kconfig](lib/os/Kconfig)
- [lib/os/Kconfig.atomics](lib/os/Kconfig.atomics)
- [lib/os/atomic_c.c](lib/os/atomic_c.c)
- [lib/os/boot_args.c](lib/os/boot_args.c)
- [lib/os/boot_banner.c](lib/os/boot_banner.c)
- [scripts/build/gen_relocate_app.py](scripts/build/gen_relocate_app.py)
- [tests/crypto/crypto_aes/src/main.c](tests/crypto/crypto_aes/src/main.c)
- [tests/crypto/crypto_aes/testcase.yaml](tests/crypto/crypto_aes/testcase.yaml)
- [tests/crypto/crypto_hash/socs/sama7d65.overlay](tests/crypto/crypto_hash/socs/sama7d65.overlay)
- [tests/crypto/crypto_hash/src/main.c](tests/crypto/crypto_hash/src/main.c)
- [tests/crypto/crypto_hash/testcase.yaml](tests/crypto/crypto_hash/testcase.yaml)
- [tests/misc/check_init_priorities/validate_check_init_priorities_output.py](tests/misc/check_init_priorities/validate_check_init_priorities_output.py)
- [tests/subsys/openthread/prj.conf](tests/subsys/openthread/prj.conf)

</details>



## Purpose and Scope

This document describes Zephyr's support for Bouffalolab's RISC-V SoC families: BL60x, BL70x, and BL61x. It covers the hardware architecture, clock generation systems (PLL/DLL), voltage regulation, memory organization (TCM, SRAM, PSRAM), and peripheral integration specific to these SoCs.

For general RISC-V architecture features (interrupt handling, context switching), see [Xtensa MMU and Context Switching](#3.1). For peripheral driver patterns, see [Device Driver Framework](#5). For clock control subsystem APIs, see [Clock Control Subsystem](#5.2).

---

## SoC Family Overview

Bouffalolab provides three RISC-V SoC series with distinct characteristics:

| Series | CPU Core | ISA Extensions | Interrupt Controller | Clock Source | Key Feature |
|--------|----------|----------------|---------------------|--------------|-------------|
| BL60x | SiFive E24 | RV32IMAFDC | CLIC (SiFive) | PLL | Basic IoT |
| BL70x | SiFive E24 | RV32IMAFDC | CLIC (SiFive) | DLL | Low-power IoT |
| BL61x | Xuantie E907 | RV32IMAFDC | ECLIC (Nuclei) | WiFi PLL | Wireless IoT with PSRAM |

All series support:
- Hardware floating-point (single precision `f` extension) [arch/riscv/Kconfig:12-21]()
- Hardware multiply/divide (`m` extension) [dts/riscv/bflb/bl70x.dtsi:116]()
- Instruction and data caches [dts/riscv/bflb/bl70x.dtsi:246-250]()
- Tightly-coupled memory (TCM) [dts/riscv/bflb/bl70x.dtsi:158-162]()
- Execute-in-place (XIP) from flash [arch/riscv/Kconfig:135-137]()

Sources: [dts/riscv/bflb/bl70x.dtsi:111-128](), [dts/riscv/bflb/bl61x.dtsi:120-143](), [arch/riscv/Kconfig:12-21]()

---

## Hardware Architecture

### BL60x/BL70x Architecture

```mermaid
graph TB
    subgraph "CPU Core: SiFive E24"
        CPU["cpu@0<br/>RV32IMAFDC<br/>Hardware FPU"]
        ICTRL["riscv,cpu-intc<br/>RISC-V Interrupt Controller"]
        CPU --> ICTRL
    end
    
    subgraph "Interrupt System"
        CLIC["sifive,clic-draft<br/>@0x2000000<br/>MSIP/MTIP/MEIP/CSIP"]
        MTIMER["riscv,machine-timer<br/>mtime/mtimecmp<br/>1MHz timebase"]
        ICTRL --> CLIC
        ICTRL --> MTIMER
    end
    
    subgraph "Memory Map"
        ITCM["ITCM<br/>sifive,dtim0<br/>12KB (BL70x)"]
        SRAM["SRAM<br/>zephyr,sram<br/>96KB (BL70x)"]
        CACHE["L1 Cache<br/>bflb,l1c<br/>I/D-Cache"]
    end
    
    subgraph "Clock Tree"
        RC32M["clk-rc32m<br/>32MHz Oscillator"]
        XTAL["clk-crystal<br/>32MHz"]
        PLL_DLL["PLL (BL60x)<br/>or DLL (BL70x)<br/>48-192MHz"]
        ROOT["clk-root<br/>System Clock"]
        BCLK["clk-bclk<br/>Peripheral Bus Clock"]
        
        RC32M --> PLL_DLL
        XTAL --> PLL_DLL
        RC32M --> ROOT
        XTAL --> ROOT
        PLL_DLL --> ROOT
        ROOT --> BCLK
    end
    
    subgraph "Peripherals @0x40000000"
        PINCTRL["bflb,pinctrl<br/>Pin Controller"]
        GPIO["bflb,bl60x_70x-gpio<br/>GPIO Controller"]
        CLKCTRL["bflb,clock-controller<br/>Clock Controller"]
        UART0["bflb,uart<br/>UART0 @0x4000a000"]
        SPI0["bflb,spi<br/>SPI0 @0x4000a200"]
        I2C0["bflb,i2c<br/>I2C0 @0x4000a300"]
        PWM0["bflb,pwm-1<br/>PWM0 @0x4000a400"]
        FLASH["bflb,flash-controller<br/>@0x4000b000"]
        
        PINCTRL --> GPIO
    end
    
    CLKCTRL --> UART0
    CLKCTRL --> SPI0
    CLKCTRL --> I2C0
    CLKCTRL --> PWM0
    BCLK --> CLKCTRL
```

Sources: [dts/riscv/bflb/bl70x.dtsi:19-305](), [dts/riscv/bflb/bl60x.dtsi:20-300]()

### BL61x Architecture

```mermaid
graph TB
    subgraph "CPU Core: Xuantie E907"
        CPU["cpu@0<br/>RV32IMAFDC<br/>Hardware FPU<br/>32-byte cache lines"]
        CLIC["nuclei,eclic<br/>@0xe0800000<br/>Enhanced CLIC"]
        CPU --> CLIC
    end
    
    subgraph "Memory System"
        ITCM["ITCM<br/>@0x63010000<br/>ZEPHYR_MEMORY_REGION"]
        PSRAM["PSRAM<br/>@0xa8000000<br/>Up to 128MB"]
    end
    
    subgraph "WiFi PLL Clock Tree"
        RC32M["clk-rc32m<br/>32MHz RC Osc"]
        XTAL["clk-crystal<br/>40MHz"]
        WIFIPLL["clk-wifipll<br/>bflb,pll<br/>240/320/360/480/640MHz"]
        AUPLL["clk-aupll<br/>bflb,pll<br/>Audio PLL"]
        ROOT["clk-root<br/>bflb,root-clk<br/>System Clock"]
        BCLK["clk-bclk<br/>bflb,bclk<br/>divider=4"]
        
        RC32M --> WIFIPLL
        XTAL --> WIFIPLL
        WIFIPLL --> ROOT
        ROOT --> BCLK
    end
    
    subgraph "Advanced Peripherals @0x20000000"
        CLKCTRL["bflb,bl61x-clock-controller<br/>@0x20000000"]
        GPIO["bflb,bl61x_808-gpio<br/>GPIO with interrupts"]
        UART0["bflb,uart<br/>UART0 @0x2000a000"]
        SPI0["bflb,spi<br/>SPI0 @0x2000a200"]
        DMA0["bflb,dma<br/>4 channels<br/>@0x2000c000"]
    end
    
    WIFIPLL --> CLKCTRL
    BCLK --> CLKCTRL
    CLKCTRL --> UART0
```

Sources: [dts/riscv/bflb/bl61x.dtsi:19-350]()

---

## Clock Control System

### Clock Source Hierarchy

All Bouffalolab SoCs implement a hierarchical clock system with multiple sources and dividers:

```mermaid
graph LR
    subgraph "Primary Sources"
        RC32M["RC32M<br/>32MHz Internal"]
        XTAL["External Crystal<br/>24/32/38.4/40/26MHz"]
    end
    
    subgraph "PLL/DLL Stage"
        PLL_60X["BL60x PLL<br/>48/120/160/192MHz"]
        DLL_70X["BL70x L-DLL<br/>57/96/120/144MHz"]
        WIFI_61X["BL61x WiFi PLL<br/>240/320MHz base"]
    end
    
    subgraph "System Clocks"
        FCLK["Root Clock<br/>Core & AXI Bus"]
        BCLK["BCLK<br/>Peripheral Bus"]
        MTIMER["Machine Timer<br/>1MHz fixed"]
    end
    
    RC32M --> PLL_60X
    XTAL --> PLL_60X
    RC32M --> DLL_70X
    XTAL --> DLL_70X
    RC32M --> WIFI_61X
    XTAL --> WIFI_61X
    
    PLL_60X --> FCLK
    DLL_70X --> FCLK
    WIFI_61X --> FCLK
    
    FCLK --> BCLK
    BCLK --> MTIMER
```

Sources: [dts/riscv/bflb/bl70x.dtsi:34-100](), [dts/riscv/bflb/bl61x.dtsi:34-109]()

### BL61x WiFi PLL with Overclocking

The BL61x features a sophisticated clock system with overclocking capability through the `wifipll` and `aupll` nodes [dts/riscv/bflb/bl61x.dtsi:71-85]().

**WiFi PLL Configuration Tables:**
The driver `clock_control_bl61x.c` defines static configurations for different crystal frequencies:
- `wifipll_32M`: SDMIN 0x1E00000 [drivers/clock_control/clock_control_bl61x.c:146-162]()
- `wifipll_40M`: SDMIN 0x1800000 [drivers/clock_control/clock_control_bl61x.c:183-200]()
- `wifipll_32M_500M`: Overclocked VCO speed 7 [drivers/clock_control/clock_control_bl61x.c:241-257]()

**Clock Tree Integration:**
- The `clk_root` node selects between PLL outputs using the `clocks` property [dts/riscv/bflb/bl61x.dtsi:87-93]().
- The `clk_bclk` provides the peripheral bus clock via a configurable divider [dts/riscv/bflb/bl61x.dtsi:95-100]().

Sources: [drivers/clock_control/clock_control_bl61x.c:146-276](), [dts/riscv/bflb/bl61x.dtsi:71-100]()

---

## Physical Memory Protection (PMP)

The RISC-V PMP acts as a Hardware Memory Protection Unit (MPU).

### Configuration and Decoding
The PMP configuration is stored in shadow copies in RAM to avoid expensive read-modify-write cycles on CSRs [arch/riscv/core/pmp.c:14-17]().

**Key Functions:**
- `pmp_decode_region()`: Decodes `pmpcfg` and `pmpaddr` registers into start/end addresses [arch/riscv/core/pmp.c:88-114]().
- `z_riscv_pmp_read_config()`: Abstracts reading of `pmpcfgX` registers for 32-bit and 64-bit architectures [arch/riscv/core/pmp.c:157-219]().

### Context Switching
During thread context switching, PMP entries are updated. User mode threads have a specific `u-mode` copy of PMP entries to ensure isolation [arch/riscv/core/pmp.c:18-21]().

Sources: [arch/riscv/core/pmp.c:1-27](), [arch/riscv/core/pmp.c:88-114]()

---

## Memory Organization

### TCM (Tightly-Coupled Memory)
TCM provides low-latency access for critical code.

| SoC | ITCM Size | ITCM Base | Compatible |
|-----|-----------|-----------|------------|
| BL70x | 12KB | 0x22014000 | `zephyr,memory-region`, `sifive,dtim0` |
| BL61x | 32/64KB | Varies | `zephyr,memory-region`, `sifive,dtim0` |

Sources: [dts/riscv/bflb/bl70x.dtsi:158-162](), [dts/riscv/bflb/bl61x_em_32kb.dtsi:11-15]()

### Relocation Support
Zephyr supports relocating sections (text, data, bss) to specific memory regions like TCM using the `gen_relocate_app.py` script [scripts/build/gen_relocate_app.py:9-13]().

- `data_copy_xip_relocation()`: Handles copying data from Flash to RAM [scripts/build/gen_relocate_app.py:200-205]().
- `bss_zeroing_relocation()`: Handles zero-initialization of relocated BSS [scripts/build/gen_relocate_app.py:207-212]().

Sources: [scripts/build/gen_relocate_app.py:9-42](), [scripts/build/gen_relocate_app.py:200-212]()

---

## Interrupt Handling

Bouffalolab SoCs utilize advanced interrupt controllers (CLIC or ECLIC).

### ISR Wrapper
The `_isr_wrapper` handles the entry and exit for all exceptions and interrupts [arch/riscv/core/isr.S:171]().

**Data Flow:**
1. Save caller-saved registers using `DO_CALLER_SAVED` [arch/riscv/core/isr.S:60-76]().
2. If `CONFIG_USERSPACE` is enabled, switch from user stack to privileged stack [arch/riscv/core/isr.S:190-192]().
3. Call `__soc_handle_irq` to clear pending bits [arch/riscv/core/isr.S:112]().
4. Fetch the ISR from `_sw_isr_table` and execute [arch/riscv/core/isr.S:111]().

### Custom IRQ Handling
SoCs can override the default interrupt handling by enabling `CONFIG_RISCV_SOC_HAS_CUSTOM_IRQ_HANDLING` and implementing `__soc_handle_all_irqs` [arch/riscv/Kconfig:177-183]().

Sources: [arch/riscv/core/isr.S:144-215](), [arch/riscv/Kconfig:177-183]()

---

## Thread Context Switching

Context switching is implemented in `z_riscv_switch` [arch/riscv/core/switch.S:43]().

```mermaid
sequenceDiagram
    participant OldThread as switch_from (a1)
    participant Kernel as z_riscv_switch
    participant NewThread as switch_to (a0)

    Kernel->>OldThread: Save callee-saved registers (ra, s0-s11)
    Kernel->>OldThread: Save SP to thread offset
    Kernel->>NewThread: Load SP from thread offset
    Note over Kernel: Handle Stack Guard (z_riscv_custom_stack_guard_enable)
    Note over Kernel: Handle TLS (thread_offset_to_tls)
    Note over Kernel: Handle PMP (z_riscv_pmp_usermode_enable)
    Kernel->>NewThread: Restore callee-saved registers
    Kernel->>NewThread: ret (return to ra)
```

Sources: [arch/riscv/core/switch.S:42-126](), [arch/riscv/core/switch.S:22-35]()

---

# Page: ARM Cortex-M Integration

# ARM Cortex-M Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [arch/Kconfig](arch/Kconfig)
- [arch/arc/core/fault.c](arch/arc/core/fault.c)
- [arch/arc/core/mpu/arc_core_mpu.c](arch/arc/core/mpu/arc_core_mpu.c)
- [arch/arc/core/smp.c](arch/arc/core/smp.c)
- [arch/arc/core/timestamp.c](arch/arc/core/timestamp.c)
- [arch/arc/core/tls.c](arch/arc/core/tls.c)
- [arch/arc/include/swap_macros.h](arch/arc/include/swap_macros.h)
- [arch/arm/Kconfig](arch/arm/Kconfig)
- [arch/arm/core/CMakeLists.txt](arch/arm/core/CMakeLists.txt)
- [arch/arm/core/Kconfig](arch/arm/core/Kconfig)
- [arch/arm/core/arm9/Kconfig](arch/arm/core/arm9/Kconfig)
- [arch/arm/core/cortex_a_r/thread.c](arch/arm/core/cortex_a_r/thread.c)
- [arch/arm/core/cortex_m/CMakeLists.txt](arch/arm/core/cortex_m/CMakeLists.txt)
- [arch/arm/core/cortex_m/Kconfig](arch/arm/core/cortex_m/Kconfig)
- [arch/arm/core/cortex_m/arm-m-switch.c](arch/arm/core/cortex_m/arm-m-switch.c)
- [arch/arm/core/cortex_m/coredump.c](arch/arm/core/cortex_m/coredump.c)
- [arch/arm/core/cortex_m/cpu_idle.c](arch/arm/core/cortex_m/cpu_idle.c)
- [arch/arm/core/cortex_m/fault.c](arch/arm/core/cortex_m/fault.c)
- [arch/arm/core/cortex_m/fault_s.S](arch/arm/core/cortex_m/fault_s.S)
- [arch/arm/core/cortex_m/svc.S](arch/arm/core/cortex_m/svc.S)
- [arch/arm/core/cortex_m/swap_helper.S](arch/arm/core/cortex_m/swap_helper.S)
- [arch/arm/core/cortex_m/thread.c](arch/arm/core/cortex_m/thread.c)
- [arch/arm/core/cortex_m/vector_table.S](arch/arm/core/cortex_m/vector_table.S)
- [arch/arm/core/cortex_m/vector_table.h](arch/arm/core/cortex_m/vector_table.h)
- [arch/arm/core/elf.c](arch/arm/core/elf.c)
- [arch/arm/core/fatal.c](arch/arm/core/fatal.c)
- [arch/arm/core/mmu/Kconfig](arch/arm/core/mmu/Kconfig)
- [arch/arm/core/mpu/arm_core_mpu.c](arch/arm/core/mpu/arm_core_mpu.c)
- [arch/arm/core/offsets/offsets_aarch32.c](arch/arm/core/offsets/offsets_aarch32.c)
- [arch/arm/core/stacktrace.c](arch/arm/core/stacktrace.c)
- [arch/arm/core/tls.c](arch/arm/core/tls.c)
- [arch/arm/core/userspace.S](arch/arm/core/userspace.S)
- [arch/arm/include/cortex_m/kernel_arch_func.h](arch/arm/include/cortex_m/kernel_arch_func.h)
- [arch/arm64/core/fpu.c](arch/arm64/core/fpu.c)
- [doc/kernel/services/interrupts.rst](doc/kernel/services/interrupts.rst)
- [doc/services/pm/system.rst](doc/services/pm/system.rst)
- [include/zephyr/arch/arm/arm-m-switch.h](include/zephyr/arch/arm/arm-m-switch.h)
- [include/zephyr/arch/arm/cortex_m/exception.h](include/zephyr/arch/arm/cortex_m/exception.h)
- [include/zephyr/arch/arm/irq.h](include/zephyr/arch/arm/irq.h)
- [include/zephyr/arch/arm/thread.h](include/zephyr/arch/arm/thread.h)
- [include/zephyr/llext/llext.h](include/zephyr/llext/llext.h)
- [include/zephyr/llext/llext_internal.h](include/zephyr/llext/llext_internal.h)
- [include/zephyr/llext/loader.h](include/zephyr/llext/loader.h)
- [include/zephyr/pm/pm.h](include/zephyr/pm/pm.h)
- [samples/subsys/llext/modules/prj.conf](samples/subsys/llext/modules/prj.conf)
- [scripts/coredump/gdbstubs/arch/arm_cortex_m.py](scripts/coredump/gdbstubs/arch/arm_cortex_m.py)
- [soc/nxp/kinetis/ke1xz/Kconfig](soc/nxp/kinetis/ke1xz/Kconfig)
- [soc/nxp/mcx/mcxa/Kconfig](soc/nxp/mcx/mcxa/Kconfig)
- [soc/nxp/mcx/mcxc/Kconfig](soc/nxp/mcx/mcxc/Kconfig)
- [soc/nxp/mcx/mcxn/Kconfig](soc/nxp/mcx/mcxn/Kconfig)
- [subsys/debug/thread_info.c](subsys/debug/thread_info.c)
- [subsys/llext/buf_loader.c](subsys/llext/buf_loader.c)
- [subsys/llext/llext.c](subsys/llext/llext.c)
- [subsys/llext/llext_link.c](subsys/llext/llext_link.c)
- [subsys/llext/llext_load.c](subsys/llext/llext_load.c)
- [subsys/llext/llext_mem.c](subsys/llext/llext_mem.c)
- [subsys/pm/Kconfig](subsys/pm/Kconfig)
- [subsys/pm/pm.c](subsys/pm/pm.c)
- [tests/benchmarks/sched_queues/testcase.yaml](tests/benchmarks/sched_queues/testcase.yaml)
- [tests/subsys/llext/CMakeLists.txt](tests/subsys/llext/CMakeLists.txt)
- [tests/subsys/pm/power_mgmt/Kconfig](tests/subsys/pm/power_mgmt/Kconfig)
- [tests/subsys/pm/power_mgmt/src/main.c](tests/subsys/pm/power_mgmt/src/main.c)

</details>



## Purpose and Scope

This document describes how Zephyr integrates with ARM Cortex-M processors, covering the Memory Protection Unit (MPU), cache management, Floating Point Unit (FPU), TrustZone security extensions, and interrupt handling through the Nested Vectored Interrupt Controller (NVIC). It details the low-level context switching mechanisms, stack frame synthesized during exceptions, and the integration of these features into the Zephyr kernel.

## ARM Cortex-M Architecture Support

Zephyr supports the full range of Cortex-M cores, from the baseline ARMv6-M to the high-performance ARMv8.1-M.

### Supported Core Variants

```mermaid
graph TB
    subgraph "ARM Cortex-M Cores in Zephyr"
        M0["Cortex-M0/M0+<br/>ARMv6-M<br/>Baseline"]
        M3["Cortex-M3<br/>ARMv7-M<br/>Mainline"]
        M4["Cortex-M4/M4F<br/>ARMv7E-M<br/>DSP/FPU"]
        M7["Cortex-M7<br/>ARMv7E-M<br/>L1 Cache"]
        M33["Cortex-M33<br/>ARMv8-M<br/>TrustZone"]
        M85["Cortex-M85<br/>ARMv8.1-M<br/>Helium/PAC"]
    end
    
    subgraph "Code Entities"
        KCONFIG_M["CPU_CORTEX_M"]
        BASE_V6["ARMV6_M_ARMV8_M_BASELINE"]
        MAIN_V7["ARMV7_M_ARMV8_M_MAINLINE"]
    end
    
    M0 --> BASE_V6
    M3 --> MAIN_V7
    M4 --> MAIN_V7
    M33 --> KCONFIG_M
    KCONFIG_M --> [arch/arm/core/cortex_m/Kconfig:15-107]
```

**Sources:**
- [arch/arm/core/cortex_m/Kconfig:13-107]()
- [arch/arm/core/Kconfig:15-39]()

## Context Switching and Stack Frames

Zephyr utilizes a specialized context-switching mechanism for Cortex-M that manages hardware-pushed and software-synthesized stack frames. When `CONFIG_USE_SWITCH` is enabled, the kernel uses `arm_m_switch()` to transition between threads.

### Stack Frame Structure

During an exception or context switch, the stack contains a combination of hardware and software frames.

| Frame Type | Registers | Managed By |
|------------|-----------|------------|
| `hw_frame_base` | r0-r3, r12, lr, pc, xPSR | Hardware (CPU) |
| `hw_frame_fpu` | base + s0-s15, fpscr | Hardware (if FPU active) |
| `switch_frame` | r4-r11, r0-r12, lr, pc, apsr | Software (`arm_m_switch`) |
| `synth_frame` | r4-r11 + base | Software (ISR tail) |

```mermaid
classDiagram
    class hw_frame_base {
        +uint32_t r0-r3
        +uint32_t r12
        +uint32_t lr
        +uint32_t pc
        +uint32_t apsr
    }
    class switch_frame {
        +uint32_t psplim
        +uint32_t apsr
        +uint32_t r0-r12
        +uint32_t lr
        +uint32_t pc
    }
    class z_frame_fpu {
        +uint32_t have_fpu
        +uint32_t s_regs[32]
        +uint32_t fpscr
        +union u_frame u
    }
    z_frame_fpu --|> switch_frame : contains
    hw_frame_base --|> switch_frame : synthesized from
```

**Sources:**
- [arch/arm/core/cortex_m/arm-m-switch.c:8-79]()
- [include/zephyr/arch/arm/arm-m-switch.h:12-16]()

### The ISR Tail and `arm_m_exc_exit`

To optimize context switching, Zephyr defers callee-saved register handling until the very last moment of an interrupt exit. `arm_m_exc_tail()` patches the stacked Link Register (LR) to point to `arm_m_exc_exit()`. This assembly routine then completes the restoration of callee-saved registers (r4-r11) before returning to the thread context.

**Sources:**
- [include/zephyr/arch/arm/arm-m-switch.h:156-180]()
- [arch/arm/core/cortex_m/arm-m-switch.c:139-158]()

## Memory Protection Unit (MPU)

The ARM MPU provides hardware-enforced memory isolation. Zephyr uses this for stack protection, userspace isolation, and non-cacheable memory regions.

### MPU Configuration and Stack Guards

When `CONFIG_MPU_STACK_GUARD` is enabled, a small region at the bottom of the stack is configured as read-only. If the thread overflows its stack, a `MemManage` fault is triggered.

```mermaid
graph LR
    subgraph "Stack Layout"
        GUARD["MPU Guard<br/>Read-Only"]
        STACK_BUF["Stack Buffer<br/>Read/Write"]
    end
    
    subgraph "Code Logic"
        NEW_THREAD["arch_new_thread"]
        ADJUST["z_arm_thread_stack_info_adjust"]
    end
    
    NEW_THREAD -->|Carves out| GUARD
    ADJUST -->|Updates for FPU| GUARD
```

**Sources:**
- [arch/arm/core/cortex_m/thread.c:105-126]()
- [arch/arm/core/cortex_m/thread.c:194-210]()
- [arch/arm/core/Kconfig:24-25]()

## Floating Point Unit (FPU) Support

Zephyr supports single and double-precision FPUs with lazy context saving.

### FPU Context Management

The kernel tracks FPU usage per thread. If a thread uses the FPU, the `K_FP_REGS` flag is set in `thread->base.user_options`. During context switching, the `have_fpu` field in the `z_frame_fpu` structure indicates if the FPU state (s0-s31, fpscr) must be saved or restored.

**Key Functions:**
- `arch_new_thread()`: Initializes FPU flags based on compiler ABI (`CONFIG_FP_HARDABI` / `SOFTABI`). [arch/arm/core/cortex_m/thread.c:94-102]()
- `z_arm_thread_stack_info_adjust()`: Dynamically increases MPU guard size if FPU lazy stacking is enabled, as FP context pushes require more space. [arch/arm/core/cortex_m/thread.c:194-210]()

**Sources:**
- [arch/arm/core/cortex_m/arm-m-switch.c:16-22]()
- [arch/arm/core/cortex_m/thread.c:31-34]()

## Interrupt Handling (NVIC)

The Nested Vectored Interrupt Controller (NVIC) is managed through architecture-specific wrappers that integrate with Zephyr's software ISR table.

### Interrupt Levels and Latency

Zephyr supports multi-level interrupts and **Zero Latency Interrupts (ZLI)**. ZLIs run at a priority level that is not masked by `irq_lock()`, which is essential for high-speed motor control or radio timing.

| Interrupt Type | Priority | Maskable by `irq_lock()` |
|----------------|----------|--------------------------|
| Zero Latency   | High (e.g., 0) | No |
| Regular ISR    | Medium/Low | Yes |

**Sources:**
- [include/zephyr/arch/arm/irq.h:104-117]()
- [doc/kernel/services/interrupts.rst:149-169]()

### NVIC Implementation Detail

The architecture provides `arch_irq_connect()` and `arch_irq_enable()` which map to NVIC register operations (ISER, IPR).

```c
// Example of NVIC Priority Check
#define _CHECK_PRIO(priority_p, flags_p) \
	BUILD_ASSERT(((flags_p & IRQ_ZERO_LATENCY) && ...))
```

**Sources:**
- [include/zephyr/arch/arm/irq.h:127-154]()
- [arch/arm/core/cortex_m/Kconfig:131-143]()

## TrustZone and Security Extensions

For ARMv8-M cores (e.g., Cortex-M33), Zephyr supports TrustZone-M through the `ARM_TRUSTZONE_M` Kconfig.

- **Secure Attribution Unit (SAU)**: Configures memory as Secure, Non-Secure, or Non-Secure Callable.
- **Stack Limit Checking**: Uses `MSPLIM` and `PSPLIM` registers to provide hardware-based stack overflow detection even without an MPU. [arch/arm/core/cortex_m/Kconfig:156-171]()
- **CMSE**: Utilizes C-language extensions for secure calls. [arch/arm/core/cortex_m/Kconfig:187-191]()

**Sources:**
- [arch/arm/core/Kconfig:23-24]()
- [arch/arm/core/cortex_m/Kconfig:156-171]()

## LLEXT and Relocation

Zephyr's Linkable Loadable Extensions (LLEXT) system supports ARM Cortex-M by providing architecture-specific relocation handlers for ELF files.

- **Relocation Types**: Supports `R_ARM_ABS32`, `R_ARM_THM_CALL`, etc.
- **Veneers**: `arch_elf_veneer_init()` handles the creation of jump veneers for functions that are out of range for standard Thumb-2 branch instructions. [subsys/llext/llext_load.c:42-45]()

**Sources:**
- [subsys/llext/llext_link.c:29-47]()
- [subsys/llext/llext_load.c:42-45]()

---

# Page: Vendor HAL Integration

# Vendor HAL Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [boards/ezurio/bl54l15_dvk/doc/bl54l15_dvk.rst](boards/ezurio/bl54l15_dvk/doc/bl54l15_dvk.rst)
- [boards/nordic/nrf21540dk/doc/index.rst](boards/nordic/nrf21540dk/doc/index.rst)
- [boards/nordic/nrf51dk/doc/index.rst](boards/nordic/nrf51dk/doc/index.rst)
- [boards/nordic/nrf51dongle/doc/index.rst](boards/nordic/nrf51dongle/doc/index.rst)
- [boards/nordic/nrf52833dk/doc/index.rst](boards/nordic/nrf52833dk/doc/index.rst)
- [boards/nordic/nrf52840dk/doc/index.rst](boards/nordic/nrf52840dk/doc/index.rst)
- [boards/nordic/nrf52840dongle/doc/index.rst](boards/nordic/nrf52840dongle/doc/index.rst)
- [boards/nordic/nrf52dk/doc/index.rst](boards/nordic/nrf52dk/doc/index.rst)
- [boards/nordic/nrf5340dk/doc/index.rst](boards/nordic/nrf5340dk/doc/index.rst)
- [boards/nordic/nrf54h20dk/doc/index.rst](boards/nordic/nrf54h20dk/doc/index.rst)
- [boards/nordic/nrf54l15dk/Kconfig](boards/nordic/nrf54l15dk/Kconfig)
- [boards/nordic/nrf54l15dk/doc/index.rst](boards/nordic/nrf54l15dk/doc/index.rst)
- [boards/nordic/nrf54lm20dk/Kconfig](boards/nordic/nrf54lm20dk/Kconfig)
- [boards/nordic/nrf54lm20dk/doc/index.rst](boards/nordic/nrf54lm20dk/doc/index.rst)
- [boards/nordic/nrf7120dk/doc/index.rst](boards/nordic/nrf7120dk/doc/index.rst)
- [boards/shields/nxp_m2_wifi_bt/Kconfig.defconfig](boards/shields/nxp_m2_wifi_bt/Kconfig.defconfig)
- [boards/u-blox/ubx_evknorab2/Kconfig](boards/u-blox/ubx_evknorab2/Kconfig)
- [boards/u-blox/ubx_evknorab2/Kconfig.defconfig](boards/u-blox/ubx_evknorab2/Kconfig.defconfig)
- [boards/u-blox/ubx_evknorab2/Kconfig.ubx_evknorab2](boards/u-blox/ubx_evknorab2/Kconfig.ubx_evknorab2)
- [boards/u-blox/ubx_evknorab2/board.yml](boards/u-blox/ubx_evknorab2/board.yml)
- [boards/u-blox/ubx_evknorab2/doc/index.rst](boards/u-blox/ubx_evknorab2/doc/index.rst)
- [boards/u-blox/ubx_evknorab2/nrf54l_05_10_15_cpuapp_common.dtsi](boards/u-blox/ubx_evknorab2/nrf54l_05_10_15_cpuapp_common.dtsi)
- [boards/u-blox/ubx_evknorab2/support/nrf54l_05_10_15_cpuflpr.JLinkScript](boards/u-blox/ubx_evknorab2/support/nrf54l_05_10_15_cpuflpr.JLinkScript)
- [boards/u-blox/ubx_evknorab2/ubx_evknorab2_common.dtsi](boards/u-blox/ubx_evknorab2/ubx_evknorab2_common.dtsi)
- [boards/u-blox/ubx_evknorab2/ubx_evknorab2_nrf54l05_cpuapp.dts](boards/u-blox/ubx_evknorab2/ubx_evknorab2_nrf54l05_cpuapp.dts)
- [boards/u-blox/ubx_evknorab2/ubx_evknorab2_nrf54l05_cpuapp.yaml](boards/u-blox/ubx_evknorab2/ubx_evknorab2_nrf54l05_cpuapp.yaml)
- [drivers/counter/CMakeLists.txt](drivers/counter/CMakeLists.txt)
- [drivers/counter/Kconfig](drivers/counter/Kconfig)
- [drivers/counter/Kconfig.k3_rtc_counter](drivers/counter/Kconfig.k3_rtc_counter)
- [drivers/counter/Kconfig.mchp](drivers/counter/Kconfig.mchp)
- [drivers/counter/Kconfig.mcux_wake_timer](drivers/counter/Kconfig.mcux_wake_timer)
- [drivers/counter/Kconfig.renesas_rz](drivers/counter/Kconfig.renesas_rz)
- [drivers/counter/Kconfig.silabs](drivers/counter/Kconfig.silabs)
- [drivers/counter/counter_handlers.c](drivers/counter/counter_handlers.c)
- [drivers/counter/counter_k3_rtc.c](drivers/counter/counter_k3_rtc.c)
- [drivers/counter/counter_mchp_rtc_g1.c](drivers/counter/counter_mchp_rtc_g1.c)
- [drivers/counter/counter_mchp_tc_g1.c](drivers/counter/counter_mchp_tc_g1.c)
- [drivers/counter/counter_mchp_tc_g2.c](drivers/counter/counter_mchp_tc_g2.c)
- [drivers/counter/counter_mcux_wake_timer.c](drivers/counter/counter_mcux_wake_timer.c)
- [drivers/counter/counter_renesas_rza2m_ostm.c](drivers/counter/counter_renesas_rza2m_ostm.c)
- [drivers/counter/counter_silabs_protimer.c](drivers/counter/counter_silabs_protimer.c)
- [drivers/counter/counter_silabs_timer.c](drivers/counter/counter_silabs_timer.c)
- [drivers/ethernet/Kconfig.sam_gmac](drivers/ethernet/Kconfig.sam_gmac)
- [drivers/ethernet/Kconfig.w5500](drivers/ethernet/Kconfig.w5500)
- [drivers/ethernet/dsa/CMakeLists.txt](drivers/ethernet/dsa/CMakeLists.txt)
- [drivers/ethernet/dsa/Kconfig](drivers/ethernet/dsa/Kconfig)
- [drivers/ethernet/eth_e1000.c](drivers/ethernet/eth_e1000.c)
- [drivers/ethernet/eth_nxp_s32_netc_psi.c](drivers/ethernet/eth_nxp_s32_netc_psi.c)
- [drivers/ethernet/eth_renesas_ra.c](drivers/ethernet/eth_renesas_ra.c)
- [drivers/ethernet/eth_sam_gmac.c](drivers/ethernet/eth_sam_gmac.c)
- [drivers/ethernet/eth_sam_gmac_priv.h](drivers/ethernet/eth_sam_gmac_priv.h)
- [drivers/ethernet/eth_sensry_sy1xx_mac.c](drivers/ethernet/eth_sensry_sy1xx_mac.c)
- [drivers/ethernet/eth_w5500.c](drivers/ethernet/eth_w5500.c)
- [drivers/ethernet/eth_w5500_priv.h](drivers/ethernet/eth_w5500_priv.h)
- [drivers/ethernet/eth_w6100.c](drivers/ethernet/eth_w6100.c)
- [drivers/ethernet/eth_xmc4xxx.c](drivers/ethernet/eth_xmc4xxx.c)
- [drivers/memc/memc_silabs_siwx91x_qspi.c](drivers/memc/memc_silabs_siwx91x_qspi.c)
- [dts/bindings/arm/nxp,nbu.yaml](dts/bindings/arm/nxp,nbu.yaml)
- [dts/bindings/counter/renesas,rza2m-ostm-counter.yaml](dts/bindings/counter/renesas,rza2m-ostm-counter.yaml)
- [dts/bindings/counter/silabs,protimer.yaml](dts/bindings/counter/silabs,protimer.yaml)
- [dts/bindings/ethernet/wiznet,w5500.yaml](dts/bindings/ethernet/wiznet,w5500.yaml)
- [include/zephyr/drivers/counter.h](include/zephyr/drivers/counter.h)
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
- [modules/hal_nordic/nrfx/CMakeLists.txt](modules/hal_nordic/nrfx/CMakeLists.txt)
- [modules/hal_nxp/mcux/mcux-sdk-ng/components/components.cmake](modules/hal_nxp/mcux/mcux-sdk-ng/components/components.cmake)
- [modules/hal_nxp/mcux/mcux-sdk-ng/drivers/drivers.cmake](modules/hal_nxp/mcux/mcux-sdk-ng/drivers/drivers.cmake)
- [modules/hal_nxp/mcux/mcux-sdk-ng/middleware/bluetooth_controller.cmake](modules/hal_nxp/mcux/mcux-sdk-ng/middleware/bluetooth_controller.cmake)
- [modules/hal_nxp/mcux/mcux-sdk-ng/middleware/connectivity_framework.cmake](modules/hal_nxp/mcux/mcux-sdk-ng/middleware/connectivity_framework.cmake)
- [modules/hal_silabs/wiseconnect/nwp_fw_version.c](modules/hal_silabs/wiseconnect/nwp_fw_version.c)
- [soc/microchip/sam/sama7/sama7g5/soc.c](soc/microchip/sam/sama7/sama7g5/soc.c)
- [soc/nordic/common/gppi_init.c](soc/nordic/common/gppi_init.c)
- [soc/nordic/common/nrfx_gppi_sd2ppi_global.c](soc/nordic/common/nrfx_gppi_sd2ppi_global.c)
- [soc/nordic/common/nrfx_gppi_sd2ppi_global.h](soc/nordic/common/nrfx_gppi_sd2ppi_global.h)
- [soc/nordic/nrf54l/Kconfig](soc/nordic/nrf54l/Kconfig)
- [soc/nordic/nrf54l/Kconfig.defconfig.nrf54lm20_a_b_cpuapp](soc/nordic/nrf54l/Kconfig.defconfig.nrf54lm20_a_b_cpuapp)
- [soc/nordic/nrf54l/Kconfig.defconfig.nrf54lm20_a_b_cpuflpr](soc/nordic/nrf54l/Kconfig.defconfig.nrf54lm20_a_b_cpuflpr)
- [soc/nordic/nrf54l/Kconfig.soc](soc/nordic/nrf54l/Kconfig.soc)
- [soc/nordic/nrf54l/Kconfig.sysbuild](soc/nordic/nrf54l/Kconfig.sysbuild)
- [soc/nordic/soc.yml](soc/nordic/soc.yml)
- [soc/nxp/common/CMakeLists.txt](soc/nxp/common/CMakeLists.txt)
- [soc/nxp/common/nxp_nbu.c](soc/nxp/common/nxp_nbu.c)
- [soc/nxp/mcx/mcxw/CMakeLists.txt](soc/nxp/mcx/mcxw/CMakeLists.txt)
- [soc/nxp/rw/Kconfig.defconfig](soc/nxp/rw/Kconfig.defconfig)
- [west.yml](west.yml)

</details>



## Purpose and Scope

This document describes how vendor-specific Hardware Abstraction Layers (HALs) are integrated into Zephyr RTOS and how they interact with Zephyr's native driver infrastructure. Vendor HALs provide low-level hardware access routines for specific SoC families (STM32, NXP, Silicon Labs, Nordic, etc.) and are managed as external modules through the West meta-tool.

For information about the West manifest system that pulls in HAL modules, see [West Manifest and Module Dependencies](#1.1). For details on specific vendor implementations, see child pages: [NXP MCUX SDK Integration](#4.1), [STM32 HAL and LL Drivers](#4.2), [Silicon Labs WiseConnect Integration](#4.3), and [Nordic UICR Generation](#4.4).

This page focuses on the architectural patterns and integration mechanisms common across vendor HALs, using STM32, NXP, and Nordic as primary examples.

## HAL Module Architecture

Vendor HALs are integrated into Zephyr as external Git repositories defined in the West manifest. Each HAL provides vendor-specific peripheral drivers, startup code, CMSIS headers, and middleware components.

### HAL Module Structure in West Manifest

```mermaid
graph TB
    subgraph "west.yml Manifest"
        WEST["west.yml<br/>Manifest Definition"]
    end
    
    subgraph "HAL Modules"
        HAL_NXP["hal_nxp<br/>modules/hal/nxp<br/>revision: f2a28824"]
        HAL_STM32["hal_stm32<br/>modules/hal/stm32<br/>revision: e05bb470"]
        HAL_SILABS["hal_silabs<br/>modules/hal/silabs<br/>revision: 6bde23d6"]
        HAL_NORDIC["hal_nordic<br/>modules/hal/nordic<br/>revision: 18da0cc9"]
        HAL_INFINEON["hal_infineon<br/>modules/hal/infineon<br/>revision: a5c0f895"]
    end
    
    subgraph "Zephyr Drivers"
        DRV_VIDEO["drivers/video/<br/>video_stm32_dcmipp.c"]
        DRV_COUNTER["drivers/counter/<br/>counter_mcux_ctimer.c<br/>counter_nrfx_rtc.c"]
        DRV_ETH["drivers/ethernet/<br/>eth_sam_gmac.c"]
    end
    
    subgraph "SoC Integration"
        SOC_NORDIC["soc/nordic/common/<br/>gppi_init.c"]
        SOC_INFINEON["modules/hal_infineon/<br/>ifx_cycfg_init.c"]
    end
    
    WEST --> HAL_NXP
    WEST --> HAL_STM32
    WEST --> HAL_SILABS
    WEST --> HAL_NORDIC
    WEST --> HAL_INFINEON
    
    HAL_NXP --> DRV_COUNTER
    HAL_NORDIC --> DRV_COUNTER
    HAL_NORDIC --> SOC_NORDIC
    HAL_INFINEON --> SOC_INFINEON
```

Sources: [west.yml:205-217](), [west.yml:149-153](), [west.yml:190-194]()

### HAL Module Properties

| Property | Description | Example |
|----------|-------------|---------|
| `name` | Module identifier | `hal_nordic`, `hal_nxp` |
| `revision` | Git commit hash for reproducibility | `18da0cc9726f8759c627dba3180b3ba9294e433c` |
| `path` | Local installation path | `modules/hal/nordic`, `modules/hal/nxp` |
| `groups` | Optional grouping for filtering | `hal` |

Sources: [west.yml:205-209](), [west.yml:215-217]()

## Integration Patterns Overview

### HAL to Zephyr Driver Mapping

Vendor HALs are typically mapped to Zephyr drivers via CMake and Kconfig. Zephyr drivers act as shims that translate generic Zephyr APIs into vendor-specific HAL calls.

```mermaid
graph LR
    subgraph "Zephyr API Space"
        API_COUNTER["counter.h<br/>counter_start()<br/>counter_set_top_value()"]
    end

    subgraph "Zephyr Driver Shim"
        SHIM_NXP["counter_mcux_ctimer.c<br/>Translates to NXP SDK"]
        SHIM_NRF["counter_nrfx_rtc.c<br/>Translates to nrfx"]
    end

    subgraph "Vendor HAL Space"
        HAL_NXP_SDK["fsl_ctimer.c<br/>CTIMER_Start()"]
        HAL_NRFX["nrfx_rtc.c<br/>nrfx_rtc_counter_get()"]
    end

    API_COUNTER --> SHIM_NXP
    API_COUNTER --> SHIM_NRF
    SHIM_NXP --> HAL_NXP_SDK
    SHIM_NRF --> HAL_NRFX
```

Sources: [include/zephyr/drivers/counter.h:1-250](), [drivers/counter/CMakeLists.txt:40-60](), [modules/hal_nxp/mcux/mcux-sdk-ng/drivers/drivers.cmake:17-50]()

## NXP MCUX SDK Integration Patterns

### MCUX Component Selection

NXP uses a component-based system where specific SDK drivers are enabled based on Zephyr Kconfig selections. This is managed in `drivers.cmake`.

| Zephyr Kconfig | MCUX SDK Component | MCUX Driver File |
|----------------|-------------------|------------------|
| `CONFIG_ADC_MCUX_LPADC` | `driver.lpadc` | `fsl_lpadc.c` |
| `CONFIG_I2C_MCUX_LPI2C` | `driver.lpflexcomm_lpi2c` | `fsl_lpflexcomm.c` |
| `CONFIG_UART_MCUX_LPUART` | `driver.lpflexcomm_lpuart` | `fsl_lpuart.c` |
| `CONFIG_CAN_MCUX_FLEXCAN` | `driver.flexcan` | `fsl_flexcan.c` |

Sources: [modules/hal_nxp/mcux/mcux-sdk-ng/drivers/drivers.cmake:16-55]()

## Nordic nrfx Integration Patterns

### nrfx System Initialization

Nordic SoCs utilize the `nrfx` HAL for peripheral management. A key integration point is the initialization of the General Purpose Programmable Peripheral Interconnect (GPPI), which allows hardware events to trigger tasks across different peripheral domains.

```mermaid
graph TD
    subgraph "SoC Initialization"
        SYS_INIT["SYS_INIT(gppi_init, ...)<br/>soc/nordic/common/gppi_init.c"]
    end

    subgraph "nrfx GPPI Layer"
        NRFX_INIT["nrfx_gppi_init()"]
        NRFX_CH["nrfx_gppi_channel_init()"]
        NRFX_GRP["nrfx_gppi_groups_init()"]
    end

    subgraph "Hardware Domains"
        DPPIC0["DPPIC00 (App Domain)"]
        DPPIC1["DPPIC10 (Radio Domain)"]
    end

    SYS_INIT --> NRFX_INIT
    NRFX_INIT --> NRFX_CH
    NRFX_INIT --> NRFX_GRP
    NRFX_CH --> DPPIC0
    NRFX_CH --> DPPIC1
```

Sources: [soc/nordic/common/gppi_init.c:16-155](), [modules/hal_nordic/nrfx/CMakeLists.txt:31-100]()

## Infineon PDL Integration

Infineon integration uses the Peripheral Driver Library (PDL) and Configuration Configurator (CyCfg) headers. Drivers are selected using `zephyr_library_sources_ifdef` based on `CONFIG_USE_INFINEON_*` symbols.

| Feature | PDL Source File | Kconfig Symbol |
|---------|-----------------|----------------|
| I2C | `cy_scb_i2c.c` | `CONFIG_USE_INFINEON_I2C` |
| SPI | `cy_scb_spi.c` | `CONFIG_USE_INFINEON_SPI` |
| RTC | `cy_rtc.c` | `CONFIG_USE_INFINEON_RTC` |
| DMA | `cy_dma.c` | `CONFIG_USE_INFINEON_DMA` |

Sources: [modules/hal_infineon/mtb-dsl-pse8xxgp/CMakeLists.txt:40-70](), [modules/hal_infineon/zephyr-ifx-cycfg/CMakeLists.txt:1-40]()

## Common Integration Techniques

### DMA and Memory Management

Many vendor HALs require specific memory alignment or non-cacheable regions for DMA descriptors. Zephyr drivers often use the `__nocache` or `__aligned` attributes to satisfy these requirements.

**Example: Atmel SAM GMAC RX Descriptors**
```c
static struct gmac_desc rx_desc_que[PRIORITY_QUEUE_RX_DESC_COUNT]
    __nocache __aligned(GMAC_DESC_ALIGNMENT);
```

Sources: [drivers/ethernet/eth_sam_gmac.c:153-162]()

### Summary of Integration Points

1.  **West Manifest**: Pins HAL modules to specific revisions for stability.
2.  **CMake Modules**: Conditionally include vendor source files based on Zephyr Kconfig.
3.  **SoC Init**: System-level initialization (clocks, GPPI, MDK) performed during `PRE_KERNEL_1` or `EARLY` phases.
4.  **Driver Shims**: Native Zephyr drivers implement standard APIs (UART, SPI, Counter) by calling HAL-specific functions.
5.  **Device Tree**: Hardware addresses and IRQ numbers are extracted from DTS and passed to HAL configuration structures.

For details on specific vendor implementations, see:
*   [NXP MCUX SDK Integration](#4.1)
*   [STM32 HAL and LL Drivers](#4.2)
*   [Silicon Labs WiseConnect Integration](#4.3)
*   [Nordic UICR Generation](#4.4)

---

# Page: NXP MCUX SDK Integration

# NXP MCUX SDK Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [boards/nxp/frdm_mcxe247/frdm_mcxe247.dts](boards/nxp/frdm_mcxe247/frdm_mcxe247.dts)
- [boards/nxp/frdm_mcxw23/frdm_mcxw23_common.dtsi](boards/nxp/frdm_mcxw23/frdm_mcxw23_common.dtsi)
- [boards/nxp/frdm_mcxw70/frdm_mcxw70.dts](boards/nxp/frdm_mcxw70/frdm_mcxw70.dts)
- [boards/nxp/frdm_mcxw71/frdm_mcxw71.dts](boards/nxp/frdm_mcxw71/frdm_mcxw71.dts)
- [boards/nxp/frdm_mcxw72/frdm_mcxw72.dts](boards/nxp/frdm_mcxw72/frdm_mcxw72.dts)
- [boards/nxp/imx93_evk/imx93_evk_mimx9352_m33_ddr.dts](boards/nxp/imx93_evk/imx93_evk_mimx9352_m33_ddr.dts)
- [boards/nxp/lpcxpresso55s16/lpcxpresso55s16_common.dtsi](boards/nxp/lpcxpresso55s16/lpcxpresso55s16_common.dtsi)
- [boards/nxp/lpcxpresso55s28/lpcxpresso55s28_common.dtsi](boards/nxp/lpcxpresso55s28/lpcxpresso55s28_common.dtsi)
- [boards/nxp/lpcxpresso55s69/lpcxpresso55s69.dtsi](boards/nxp/lpcxpresso55s69/lpcxpresso55s69.dtsi)
- [boards/nxp/mcxw23_evk/mcxw23_evk_common.dtsi](boards/nxp/mcxw23_evk/mcxw23_evk_common.dtsi)
- [boards/nxp/mcxw72_evk/mcxw72_evk.dts](boards/nxp/mcxw72_evk/mcxw72_evk.dts)
- [boards/nxp/mimxrt1010_evk/init.c](boards/nxp/mimxrt1010_evk/init.c)
- [boards/nxp/mimxrt1040_evk/mimxrt1040_evk.dts](boards/nxp/mimxrt1040_evk/mimxrt1040_evk.dts)
- [boards/nxp/mimxrt1050_evk/mimxrt1050_evk.dtsi](boards/nxp/mimxrt1050_evk/mimxrt1050_evk.dtsi)
- [boards/nxp/mimxrt1050_evk/mimxrt1050_evk_mimxrt1052_hyperflash.dts](boards/nxp/mimxrt1050_evk/mimxrt1050_evk_mimxrt1052_hyperflash.dts)
- [boards/nxp/mimxrt1060_evk/mimxrt1060_evk_mimxrt1062_hyperflash.dts](boards/nxp/mimxrt1060_evk/mimxrt1060_evk_mimxrt1062_hyperflash.dts)
- [boards/nxp/mimxrt1062_fmurt6/mimxrt1062_fmurt6.dts](boards/nxp/mimxrt1062_fmurt6/mimxrt1062_fmurt6.dts)
- [boards/nxp/mimxrt1160_evk/mimxrt1160_evk.dtsi](boards/nxp/mimxrt1160_evk/mimxrt1160_evk.dtsi)
- [boards/nxp/mimxrt1170_evk/mimxrt1170_evk-pinctrl.dtsi](boards/nxp/mimxrt1170_evk/mimxrt1170_evk-pinctrl.dtsi)
- [boards/nxp/mimxrt1170_evk/mimxrt1170_evk.dtsi](boards/nxp/mimxrt1170_evk/mimxrt1170_evk.dtsi)
- [boards/nxp/mimxrt1170_evk/mimxrt1170_evk_mimxrt1176_cm7.dts](boards/nxp/mimxrt1170_evk/mimxrt1170_evk_mimxrt1176_cm7.dts)
- [boards/nxp/mimxrt1170_evk/mimxrt1170_evk_mimxrt1176_cm7_B.overlay](boards/nxp/mimxrt1170_evk/mimxrt1170_evk_mimxrt1176_cm7_B.overlay)
- [boards/nxp/mimxrt595_evk/mimxrt595_evk_mimxrt595s_cm33.dts](boards/nxp/mimxrt595_evk/mimxrt595_evk_mimxrt595s_cm33.dts)
- [boards/nxp/mimxrt685_evk/mimxrt685_evk_mimxrt685s_cm33.dts](boards/nxp/mimxrt685_evk/mimxrt685_evk_mimxrt685s_cm33.dts)
- [boards/nxp/rd_rw612_bga/rd_rw612_bga.dtsi](boards/nxp/rd_rw612_bga/rd_rw612_bga.dtsi)
- [boards/nxp/vmu_rt1170/vmu_rt1170-pinctrl.dtsi](boards/nxp/vmu_rt1170/vmu_rt1170-pinctrl.dtsi)
- [boards/nxp/vmu_rt1170/vmu_rt1170.dtsi](boards/nxp/vmu_rt1170/vmu_rt1170.dtsi)
- [boards/nxp/vmu_rt1170/vmu_rt1170_mimxrt1176_cm4.dts](boards/nxp/vmu_rt1170/vmu_rt1170_mimxrt1176_cm4.dts)
- [boards/nxp/vmu_rt1170/vmu_rt1170_mimxrt1176_cm7.dts](boards/nxp/vmu_rt1170/vmu_rt1170_mimxrt1176_cm7.dts)
- [boards/nxp/vmu_rt1170/vmu_rt1170_mimxrt1176_cm7_defconfig](boards/nxp/vmu_rt1170/vmu_rt1170_mimxrt1176_cm7_defconfig)
- [boards/shields/nxp_m2_wifi_bt/Kconfig.defconfig](boards/shields/nxp_m2_wifi_bt/Kconfig.defconfig)
- [boards/shields/nxp_mx8_dsi_oled1a/Kconfig.defconfig](boards/shields/nxp_mx8_dsi_oled1a/Kconfig.defconfig)
- [boards/shields/nxp_mx8_dsi_oled1a/Kconfig.shield](boards/shields/nxp_mx8_dsi_oled1a/Kconfig.shield)
- [boards/shields/nxp_mx8_dsi_oled1a/doc/index.rst](boards/shields/nxp_mx8_dsi_oled1a/doc/index.rst)
- [boards/shields/nxp_mx8_dsi_oled1a/nxp_mx8_dsi_oled1a.overlay](boards/shields/nxp_mx8_dsi_oled1a/nxp_mx8_dsi_oled1a.overlay)
- [boards/shields/nxp_mx8_dsi_oled1a/shield.yml](boards/shields/nxp_mx8_dsi_oled1a/shield.yml)
- [boards/shields/waveshare_dsi_lcd/boards/frdm_imx93_mimx9352_a55.overlay](boards/shields/waveshare_dsi_lcd/boards/frdm_imx93_mimx9352_a55.overlay)
- [drivers/clock_control/clock_control_mcux_ccm_rev2.c](drivers/clock_control/clock_control_mcux_ccm_rev2.c)
- [drivers/clock_control/clock_control_mcux_syscon.c](drivers/clock_control/clock_control_mcux_syscon.c)
- [drivers/counter/CMakeLists.txt](drivers/counter/CMakeLists.txt)
- [drivers/counter/Kconfig](drivers/counter/Kconfig)
- [drivers/counter/Kconfig.k3_rtc_counter](drivers/counter/Kconfig.k3_rtc_counter)
- [drivers/counter/Kconfig.mchp](drivers/counter/Kconfig.mchp)
- [drivers/counter/Kconfig.mcux_wake_timer](drivers/counter/Kconfig.mcux_wake_timer)
- [drivers/counter/Kconfig.renesas_rz](drivers/counter/Kconfig.renesas_rz)
- [drivers/counter/Kconfig.silabs](drivers/counter/Kconfig.silabs)
- [drivers/counter/counter_handlers.c](drivers/counter/counter_handlers.c)
- [drivers/counter/counter_k3_rtc.c](drivers/counter/counter_k3_rtc.c)
- [drivers/counter/counter_mchp_rtc_g1.c](drivers/counter/counter_mchp_rtc_g1.c)
- [drivers/counter/counter_mchp_tc_g1.c](drivers/counter/counter_mchp_tc_g1.c)
- [drivers/counter/counter_mchp_tc_g2.c](drivers/counter/counter_mchp_tc_g2.c)
- [drivers/counter/counter_mcux_wake_timer.c](drivers/counter/counter_mcux_wake_timer.c)
- [drivers/counter/counter_renesas_rza2m_ostm.c](drivers/counter/counter_renesas_rza2m_ostm.c)
- [drivers/counter/counter_silabs_protimer.c](drivers/counter/counter_silabs_protimer.c)
- [drivers/counter/counter_silabs_timer.c](drivers/counter/counter_silabs_timer.c)
- [drivers/crc/Kconfig.nxp](drivers/crc/Kconfig.nxp)
- [drivers/crc/crc_nxp.c](drivers/crc/crc_nxp.c)
- [drivers/crc/crc_nxp_lpc.c](drivers/crc/crc_nxp_lpc.c)
- [drivers/display/Kconfig.mcux_lcdifv3](drivers/display/Kconfig.mcux_lcdifv3)
- [drivers/display/display_mcux_lcdifv3.c](drivers/display/display_mcux_lcdifv3.c)
- [drivers/ethernet/Kconfig.nxp_enet](drivers/ethernet/Kconfig.nxp_enet)
- [drivers/ethernet/Kconfig.sam_gmac](drivers/ethernet/Kconfig.sam_gmac)
- [drivers/ethernet/Kconfig.w5500](drivers/ethernet/Kconfig.w5500)
- [drivers/ethernet/dsa/CMakeLists.txt](drivers/ethernet/dsa/CMakeLists.txt)
- [drivers/ethernet/dsa/Kconfig](drivers/ethernet/dsa/Kconfig)
- [drivers/ethernet/eth_e1000.c](drivers/ethernet/eth_e1000.c)
- [drivers/ethernet/eth_nxp_s32_netc_psi.c](drivers/ethernet/eth_nxp_s32_netc_psi.c)
- [drivers/ethernet/eth_renesas_ra.c](drivers/ethernet/eth_renesas_ra.c)
- [drivers/ethernet/eth_sam_gmac.c](drivers/ethernet/eth_sam_gmac.c)
- [drivers/ethernet/eth_sam_gmac_priv.h](drivers/ethernet/eth_sam_gmac_priv.h)
- [drivers/ethernet/eth_sensry_sy1xx_mac.c](drivers/ethernet/eth_sensry_sy1xx_mac.c)
- [drivers/ethernet/eth_w5500.c](drivers/ethernet/eth_w5500.c)
- [drivers/ethernet/eth_w5500_priv.h](drivers/ethernet/eth_w5500_priv.h)
- [drivers/ethernet/eth_w6100.c](drivers/ethernet/eth_w6100.c)
- [drivers/ethernet/eth_xmc4xxx.c](drivers/ethernet/eth_xmc4xxx.c)
- [drivers/flash/flash_mcux_flexspi_hyperflash.c](drivers/flash/flash_mcux_flexspi_hyperflash.c)
- [drivers/flash/flash_mcux_flexspi_nor.c](drivers/flash/flash_mcux_flexspi_nor.c)
- [drivers/hwinfo/Kconfig.mcux_mcx_cmc](drivers/hwinfo/Kconfig.mcux_mcx_cmc)
- [drivers/ieee802154/Kconfig.mcxw](drivers/ieee802154/Kconfig.mcxw)
- [drivers/ieee802154/ieee802154_mcxw.c](drivers/ieee802154/ieee802154_mcxw.c)
- [drivers/ieee802154/ieee802154_mcxw_utils.c](drivers/ieee802154/ieee802154_mcxw_utils.c)
- [drivers/memc/memc_silabs_siwx91x_qspi.c](drivers/memc/memc_silabs_siwx91x_qspi.c)
- [dts/arm/nxp/imx/nxp_imx93_m33.dtsi](dts/arm/nxp/imx/nxp_imx93_m33.dtsi)
- [dts/arm/nxp/imxrt/nxp_rt11xx.dtsi](dts/arm/nxp/imxrt/nxp_rt11xx.dtsi)
- [dts/arm/nxp/mcx/nxp_mcxa153.dtsi](dts/arm/nxp/mcx/nxp_mcxa153.dtsi)
- [dts/arm/nxp/mcx/nxp_mcxa156.dtsi](dts/arm/nxp/mcx/nxp_mcxa156.dtsi)
- [dts/arm/nxp/mcx/nxp_mcxa266.dtsi](dts/arm/nxp/mcx/nxp_mcxa266.dtsi)
- [dts/arm/nxp/mcx/nxp_mcxa344.dtsi](dts/arm/nxp/mcx/nxp_mcxa344.dtsi)
- [dts/arm/nxp/mcx/nxp_mcxa5x_common.dtsi](dts/arm/nxp/mcx/nxp_mcxa5x_common.dtsi)
- [dts/arm/nxp/mcx/nxp_mcxaxx6_common.dtsi](dts/arm/nxp/mcx/nxp_mcxaxx6_common.dtsi)
- [dts/arm64/nxp/nxp_mimx8mm_a53.dtsi](dts/arm64/nxp/nxp_mimx8mm_a53.dtsi)
- [dts/arm64/nxp/nxp_mimx8mn_a53.dtsi](dts/arm64/nxp/nxp_mimx8mn_a53.dtsi)
- [dts/arm64/nxp/nxp_mimx8mp_a53.dtsi](dts/arm64/nxp/nxp_mimx8mp_a53.dtsi)
- [dts/arm64/nxp/nxp_mimx9131.dtsi](dts/arm64/nxp/nxp_mimx9131.dtsi)
- [dts/arm64/nxp/nxp_mimx93_a55.dtsi](dts/arm64/nxp/nxp_mimx93_a55.dtsi)
- [dts/arm64/nxp/nxp_mimx943_a55.dtsi](dts/arm64/nxp/nxp_mimx943_a55.dtsi)
- [dts/arm64/nxp/nxp_mimx95_a55.dtsi](dts/arm64/nxp/nxp_mimx95_a55.dtsi)
- [dts/bindings/arm/nxp,nbu.yaml](dts/bindings/arm/nxp,nbu.yaml)
- [dts/bindings/clock/nxp,imxrt118x-arm-pll.yaml](dts/bindings/clock/nxp,imxrt118x-arm-pll.yaml)
- [dts/bindings/counter/renesas,rza2m-ostm-counter.yaml](dts/bindings/counter/renesas,rza2m-ostm-counter.yaml)
- [dts/bindings/counter/silabs,protimer.yaml](dts/bindings/counter/silabs,protimer.yaml)
- [dts/bindings/crc/nxp,crc.yaml](dts/bindings/crc/nxp,crc.yaml)
- [dts/bindings/display/nxp,imx-lcdifv3.yaml](dts/bindings/display/nxp,imx-lcdifv3.yaml)
- [dts/bindings/ethernet/nxp,enet.yaml](dts/bindings/ethernet/nxp,enet.yaml)
- [dts/bindings/ethernet/wiznet,w5500.yaml](dts/bindings/ethernet/wiznet,w5500.yaml)
- [dts/bindings/misc/nxp,imx93-video-pll.yaml](dts/bindings/misc/nxp,imx93-video-pll.yaml)
- [dts/bindings/misc/nxp,mcxw-hw-params.yaml](dts/bindings/misc/nxp,mcxw-hw-params.yaml)
- [dts/bindings/mtd/nxp,imx-flexspi-hyperflash.yaml](dts/bindings/mtd/nxp,imx-flexspi-hyperflash.yaml)
- [dts/bindings/mtd/nxp,imx-flexspi-nor.yaml](dts/bindings/mtd/nxp,imx-flexspi-nor.yaml)
- [dts/bindings/mtd/nxp,mcxw-ifr.yaml](dts/bindings/mtd/nxp,mcxw-ifr.yaml)
- [include/zephyr/drivers/counter.h](include/zephyr/drivers/counter.h)
- [include/zephyr/dt-bindings/clock/imx_ccm_rev2.h](include/zephyr/dt-bindings/clock/imx_ccm_rev2.h)
- [include/zephyr/dt-bindings/clock/mcux_lpc_syscon_clock.h](include/zephyr/dt-bindings/clock/mcux_lpc_syscon_clock.h)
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
- [modules/hal_nxp/mcux/mcux-sdk-ng/drivers/drivers.cmake](modules/hal_nxp/mcux/mcux-sdk-ng/drivers/drivers.cmake)
- [modules/hal_nxp/mcux/mcux-sdk-ng/middleware/bluetooth_controller.cmake](modules/hal_nxp/mcux/mcux-sdk-ng/middleware/bluetooth_controller.cmake)
- [modules/hal_nxp/mcux/mcux-sdk-ng/middleware/connectivity_framework.cmake](modules/hal_nxp/mcux/mcux-sdk-ng/middleware/connectivity_framework.cmake)
- [modules/hal_silabs/wiseconnect/nwp_fw_version.c](modules/hal_silabs/wiseconnect/nwp_fw_version.c)
- [samples/net/openthread/shell/README.rst](samples/net/openthread/shell/README.rst)
- [samples/net/openthread/shell/boards/frdm_mcxw70.conf](samples/net/openthread/shell/boards/frdm_mcxw70.conf)
- [samples/net/openthread/shell/boards/frdm_mcxw70.overlay](samples/net/openthread/shell/boards/frdm_mcxw70.overlay)
- [samples/net/openthread/shell/boards/frdm_mcxw71.conf](samples/net/openthread/shell/boards/frdm_mcxw71.conf)
- [samples/net/openthread/shell/boards/frdm_mcxw71.overlay](samples/net/openthread/shell/boards/frdm_mcxw71.overlay)
- [samples/net/openthread/shell/boards/frdm_mcxw72.conf](samples/net/openthread/shell/boards/frdm_mcxw72.conf)
- [samples/net/openthread/shell/boards/mcxw72_evk.conf](samples/net/openthread/shell/boards/mcxw72_evk.conf)
- [samples/net/openthread/shell/sample.yaml](samples/net/openthread/shell/sample.yaml)
- [soc/microchip/sam/sama7/sama7g5/soc.c](soc/microchip/sam/sama7/sama7g5/soc.c)
- [soc/nxp/common/CMakeLists.txt](soc/nxp/common/CMakeLists.txt)
- [soc/nxp/common/nxp_nbu.c](soc/nxp/common/nxp_nbu.c)
- [soc/nxp/imx/imx9/imx93/CMakeLists.txt](soc/nxp/imx/imx9/imx93/CMakeLists.txt)
- [soc/nxp/imx/imx9/imx93/Kconfig](soc/nxp/imx/imx9/imx93/Kconfig)
- [soc/nxp/imx/imx9/imx93/a55/flexspi.c](soc/nxp/imx/imx9/imx93/a55/flexspi.c)
- [soc/nxp/imx/imx9/imx93/a55/soc.c](soc/nxp/imx/imx9/imx93/a55/soc.c)
- [soc/nxp/imx/imx9/imx93/a55/soc.h](soc/nxp/imx/imx9/imx93/a55/soc.h)
- [soc/nxp/imx/imx9/imx93/m33/soc.c](soc/nxp/imx/imx9/imx93/m33/soc.c)
- [soc/nxp/imx/imx9/pm_acore.c](soc/nxp/imx/imx9/pm_acore.c)
- [soc/nxp/imxrt/imxrt10xx/lpm_rt1064.c](soc/nxp/imxrt/imxrt10xx/lpm_rt1064.c)
- [soc/nxp/imxrt/imxrt118x/CMakeLists.txt](soc/nxp/imxrt/imxrt118x/CMakeLists.txt)
- [soc/nxp/imxrt/imxrt118x/soc.c](soc/nxp/imxrt/imxrt118x/soc.c)
- [soc/nxp/imxrt/imxrt118x/trdc_setup.c](soc/nxp/imxrt/imxrt118x/trdc_setup.c)
- [soc/nxp/imxrt/imxrt11xx/soc.c](soc/nxp/imxrt/imxrt11xx/soc.c)
- [soc/nxp/mcx/mcxa/Kconfig.defconfig](soc/nxp/mcx/mcxa/Kconfig.defconfig)
- [soc/nxp/mcx/mcxw/CMakeLists.txt](soc/nxp/mcx/mcxw/CMakeLists.txt)
- [soc/nxp/rw/Kconfig.defconfig](soc/nxp/rw/Kconfig.defconfig)
- [tests/subsys/fs/littlefs/boards/mimxrt1050_evk_mimxrt1052_hyperflash.overlay](tests/subsys/fs/littlefs/boards/mimxrt1050_evk_mimxrt1052_hyperflash.overlay)
- [west.yml](west.yml)

</details>



## Purpose and Scope

This document describes the integration of NXP's MCUX SDK into the Zephyr RTOS build system. The MCUX SDK provides Hardware Abstraction Layer (HAL) drivers, middleware components, and vendor-specific software for NXP SoC families including i.MX RT, Kinetis, LPC, S32, and MCX series devices.

This page covers the HAL module integration, middleware components (USB, Bluetooth, multicore), SoC-specific configuration, and build system orchestration. For STM32 HAL integration, see [STM32 HAL and LL Drivers](#4.2). For Silicon Labs integration, see [Silicon Labs WiseConnect Integration](#4.3).

Sources: [west.yml:215-217](), [modules/hal_nxp/mcux/mcux-sdk-ng/drivers/drivers.cmake:1-105]()

## West Module Integration

The NXP MCUX SDK is integrated as an external module through the West manifest system. The `hal_nxp` module is fetched from the zephyrproject-rtos organization and pinned to a specific revision to ensure reproducible builds.

```mermaid
graph TB
    subgraph "West Manifest"
        WEST_YML["west.yml<br/>Module Definition"]
    end
    
    subgraph "External Repository"
        HAL_NXP_REPO["github.com/zephyrproject-rtos<br/>/hal_nxp"]
        MCUX_SDK["MCUX SDK<br/>Device Files, Drivers"]
        MIDDLEWARE["Middleware<br/>USB, BT, Multicore"]
        COMPONENTS["Components<br/>Serial Manager, OSA"]
    end
    
    subgraph "Zephyr Build Tree"
        MODULES_DIR["modules/hal/nxp"]
        ZEPHYR_DIR["zephyr/"]
        BUILD_INTEGRATION["modules/hal_nxp/mcux/<br/>mcux-sdk-ng/drivers/drivers.cmake"]
    end
    
    WEST_YML -->|"revision: f2a28824f26c55ee68e36f04fb748db9f6a00ed3<br/>path: modules/hal/nxp"| HAL_NXP_REPO
    HAL_NXP_REPO --> MCUX_SDK
    HAL_NXP_REPO --> MIDDLEWARE
    HAL_NXP_REPO --> COMPONENTS
    
    HAL_NXP_REPO -->|"west update"| MODULES_DIR
    MODULES_DIR --> BUILD_INTEGRATION
    BUILD_INTEGRATION --> ZEPHYR_DIR
```

Sources: [west.yml:215-217](), [modules/hal_nxp/mcux/mcux-sdk-ng/drivers/drivers.cmake:1-10]()

## SoC Family Support

The MCUX SDK integration supports multiple NXP SoC families. Drivers are conditionally compiled based on the architecture and specific peripheral Kconfig symbols.

### Supported SoC Series and Peripherals

| SoC Family | Example Series | Key Drivers (MCUX SDK Components) |
|------------|---------------|-----------------------------------|
| i.MX RT | i.MX RT7xx, RT118x | `lpuart`, `lpi2c`, `edma`, `flexspi`, `enet` |
| MCX | MCX A, MCX N, MCX W | `lpflexcomm`, `lpadc`, `ctimer`, `kinetis-gpio` |
| Kinetis | K64, K66 | `ftm`, `rtc`, `flexcan`, `trng` |
| LPC | LPC55S69 | `flexcomm`, `lpc_dma`, `pint`, `wwdt` |

### Peripheral Mapping and Driver Selection

The build system maps Zephyr driver configurations to MCUX SDK components in `drivers.cmake`.

```mermaid
graph LR
    subgraph "Zephyr Configuration Space"
        CONFIG_UART_MCUX_LPUART["CONFIG_UART_MCUX_LPUART"]
        CONFIG_I2C_MCUX_LPI2C["CONFIG_I2C_MCUX_LPI2C"]
        CONFIG_DMA_MCUX_EDMA["CONFIG_DMA_MCUX_EDMA"]
        CONFIG_NXP_LP_FLEXCOMM["CONFIG_NXP_LP_FLEXCOMM"]
    end
    
    subgraph "MCUX SDK Component Space"
        MCUX_LPUART["CONFIG_MCUX_COMPONENT_driver.lpuart"]
        MCUX_LPI2C["CONFIG_MCUX_COMPONENT_driver.lpi2c"]
        MCUX_EDMA["CONFIG_MCUX_COMPONENT_driver.edma"]
        MCUX_LPFLEXCOMM["CONFIG_MCUX_COMPONENT_driver.lpflexcomm"]
    end
    
    CONFIG_UART_MCUX_LPUART --> MCUX_LPUART
    CONFIG_I2C_MCUX_LPI2C --> MCUX_LPI2C
    CONFIG_DMA_MCUX_EDMA --> MCUX_EDMA
    
    CONFIG_NXP_LP_FLEXCOMM -->|"If enabled"| MCUX_LPFLEXCOMM
    MCUX_LPFLEXCOMM -->|"Forces"| MCUX_LPUART
    MCUX_LPFLEXCOMM -->|"Forces"| MCUX_LPI2C
```

Sources: [modules/hal_nxp/mcux/mcux-sdk-ng/drivers/drivers.cmake:21-34](), [modules/hal_nxp/mcux/mcux-sdk-ng/drivers/drivers.cmake:67-72]()

## Hardware Feature Configuration

### Clock Control Integration

NXP SoCs use the `nxp,lpc-syscon` or `nxp,imx-ccm` compatible nodes for clock management. The Zephyr clock control driver calls into MCUX SDK functions like `CLOCK_EnableClock()` and `CLOCK_SetupOsc32KClocking()`.

```mermaid
graph TB
    subgraph "Zephyr Clock Driver"
        CC_MCUX["clock_control_mcux_syscon.c"]
        CC_ON["mcux_lpc_syscon_clock_control_on()"]
    end
    
    subgraph "DT Bindings"
        CLK_BINDINGS["mcux_lpc_syscon_clock.h"]
        MCUX_LPUART0_CLK["MCUX_LPUART0_CLK"]
    end
    
    subgraph "MCUX SDK HAL"
        FSL_CLOCK["fsl_clock.h / .c"]
        CLK_ENABLE["CLOCK_EnableClock()"]
    end
    
    CC_MCUX -->|"includes"| CLK_BINDINGS
    CC_ON -->|"switch(sub_system)"| MCUX_LPUART0_CLK
    MCUX_LPUART0_CLK -->|"calls"| CLK_ENABLE
```

Sources: [drivers/clock_control/clock_control_mcux_syscon.c:18-88](), [include/zephyr/dt-bindings/clock/mcux_lpc_syscon_clock.h:112-118]()

### FlexSPI NOR Flash Driver

The `flash_mcux_flexspi_nor.c` driver provides XIP (Execute-In-Place) and standard flash access. It utilizes the MCUX SDK `flexspi_transfer_t` structure for hardware interaction.

| Feature | implementation Detail |
|---------|-----------------------|
| Controller Reference | `struct flash_flexspi_nor_data` stores the controller device [drivers/flash/flash_mcux_flexspi_nor.c:91-95]() |
| LUT Management | `flash_flexspi_nor_base_lut` defines standard SPI commands [drivers/flash/flash_mcux_flexspi_nor.c:137-153]() |
| XIP Safety | Relocates critical functions to SRAM/ITCM if `CONFIG_FLASH_MCUX_FLEXSPI_XIP` is set [drivers/flash/flash_mcux_flexspi_nor.c:38-44]() |

Sources: [drivers/flash/flash_mcux_flexspi_nor.c:1-191]()

## Middleware Architecture

The MCUX SDK includes middleware components for USB, Bluetooth, multicore communication, and connectivity frameworks.

### Connectivity Framework (MCXW)

The `ieee802154_mcxw.c` driver integrates the NXP MCXW 802.15.4 radio. It interfaces with the MCUX SDK `Phy.h` and `fwk_platform_ot.h` headers.

**Data Flow for Radio Operations:**
1. Zephyr Net Stack calls `rf_change_channel()`.
2. Driver prepares `macToPlmeMessage_t`.
3. Calls `MAC_PLME_SapHandler()` provided by MCUX SDK middleware.

Sources: [drivers/ieee802154/ieee802154_mcxw.c:1-177]()

## SoC Specific Features

### i.MX RT118x ELE (EdgeLock Enclave)

The RT118x requires a periodic "ping" to the ELE every 24 hours to prevent a SoC reset. This is implemented using a Zephyr software timer initialized at `POST_KERNEL`.

```mermaid
graph TB
    subgraph "Zephyr Initialization"
        SYS_INIT_ELE["SYS_INIT(ele_ping_timer_init)"]
    end
    
    subgraph "Timer Logic"
        ELE_TIMER["ele_ping_timer (k_timer)"]
        ELE_HANDLER["ele_ping_timer_handler()"]
    end
    
    subgraph "MCUX SDK ELE API"
        ELE_API["fsl_ele_base_api.h"]
        ELE_PING["ELE_BaseAPI_Ping(MU_RT_S3MUA)"]
    end
    
    SYS_INIT_ELE -->|"starts"| ELE_TIMER
    ELE_TIMER -->|"expires"| ELE_HANDLER
    ELE_HANDLER -->|"calls"| ELE_PING
```

Sources: [soc/nxp/imxrt/imxrt118x/soc.c:31-80]()

### Hardware CRC Acceleration

The `crc_nxp.c` driver abstracts the NXP CRC engine. It maps Zephyr's `crc_ctx` (e.g., CRC16_CCITT, CRC32_IEEE) to MCUX SDK `crc_config_t` parameters.

- **Initialization**: `CRC_Init()` configures the polynomial and seed [drivers/crc/crc_nxp.c:156]().
- **Data Processing**: `CRC_WriteData()` feeds the hardware buffer [drivers/crc/crc_nxp.c:180]().
- **Result Retrieval**: `CRC_Get32bitResult()` or `CRC_Get16bitResult()` [drivers/crc/crc_nxp.c:184-188]().

Sources: [drivers/crc/crc_nxp.c:45-214]()

## Build System Integration Flow

The integration uses CMake to source the correct SDK files based on the architecture and enabled peripherals.

1. **Common SDK Drivers**: `fsl_common.c` is always included. For ARM, `fsl_common_arm.c` is added; for Xtensa (DSP), `fsl_common_dsp.c` is added [modules/hal_nxp/mcux/mcux-sdk-ng/drivers/drivers.cmake:5-13]().
2. **Peripheral Selection**: CMake logic checks Zephyr `CONFIG_` symbols to set corresponding `CONFIG_MCUX_COMPONENT_` flags [modules/hal_nxp/mcux/mcux-sdk-ng/drivers/drivers.cmake:15-103]().
3. **Counter/Timer Integration**: Multiple NXP timer types (CTIMER, FTM, GPT, MRT, PIT) are integrated into the Zephyr Counter API [drivers/counter/CMakeLists.txt:40-53]().

Sources: [modules/hal_nxp/mcux/mcux-sdk-ng/drivers/drivers.cmake:1-105](), [drivers/counter/CMakeLists.txt:1-63]()

---

# Page: STM32 HAL and LL Drivers

# STM32 HAL and LL Drivers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [drivers/clock_control/clock_control_mcux_sim.c](drivers/clock_control/clock_control_mcux_sim.c)
- [drivers/clock_control/clock_stm32_ll_c5.c](drivers/clock_control/clock_stm32_ll_c5.c)
- [drivers/clock_control/clock_stm32_ll_common.c](drivers/clock_control/clock_stm32_ll_common.c)
- [drivers/clock_control/clock_stm32_ll_h5.c](drivers/clock_control/clock_stm32_ll_h5.c)
- [drivers/clock_control/clock_stm32_ll_h7.c](drivers/clock_control/clock_stm32_ll_h7.c)
- [drivers/clock_control/clock_stm32_ll_mp13.c](drivers/clock_control/clock_stm32_ll_mp13.c)
- [drivers/clock_control/clock_stm32_ll_n6.c](drivers/clock_control/clock_stm32_ll_n6.c)
- [drivers/clock_control/clock_stm32_ll_u3.c](drivers/clock_control/clock_stm32_ll_u3.c)
- [drivers/clock_control/clock_stm32_ll_u5.c](drivers/clock_control/clock_stm32_ll_u5.c)
- [drivers/clock_control/clock_stm32_ll_wb0.c](drivers/clock_control/clock_stm32_ll_wb0.c)
- [drivers/clock_control/clock_stm32_ll_wba.c](drivers/clock_control/clock_stm32_ll_wba.c)
- [drivers/clock_control/clock_stm32l0_l1.c](drivers/clock_control/clock_stm32l0_l1.c)
- [drivers/clock_control/clock_stm32l4_l5_wb_wl.c](drivers/clock_control/clock_stm32l4_l5_wb_wl.c)
- [drivers/display/Kconfig.stm32_ltdc](drivers/display/Kconfig.stm32_ltdc)
- [drivers/gpio/gpio_stm32.c](drivers/gpio/gpio_stm32.c)
- [drivers/gpio/gpio_stm32.h](drivers/gpio/gpio_stm32.h)
- [drivers/i2c/Kconfig.mcux](drivers/i2c/Kconfig.mcux)
- [drivers/i2c/Kconfig.stm32](drivers/i2c/Kconfig.stm32)
- [drivers/i2c/i2c_mcux_flexcomm.c](drivers/i2c/i2c_mcux_flexcomm.c)
- [drivers/i2c/i2c_mcux_lpi2c.c](drivers/i2c/i2c_mcux_lpi2c.c)
- [drivers/i2c/i2c_mcux_lpi2c_rtio.c](drivers/i2c/i2c_mcux_lpi2c_rtio.c)
- [drivers/i2c/i2c_rv32m1_lpi2c.c](drivers/i2c/i2c_rv32m1_lpi2c.c)
- [drivers/i2c/i2c_stm32.c](drivers/i2c/i2c_stm32.c)
- [drivers/i2c/i2c_stm32.h](drivers/i2c/i2c_stm32.h)
- [drivers/i2c/i2c_stm32_common.c](drivers/i2c/i2c_stm32_common.c)
- [drivers/i2c/i2c_stm32_rtio.c](drivers/i2c/i2c_stm32_rtio.c)
- [drivers/i2c/i2c_stm32_v1.c](drivers/i2c/i2c_stm32_v1.c)
- [drivers/i2c/i2c_stm32_v1_rtio.c](drivers/i2c/i2c_stm32_v1_rtio.c)
- [drivers/i2c/i2c_stm32_v2.c](drivers/i2c/i2c_stm32_v2.c)
- [drivers/i2c/i2c_stm32_v2_rtio.c](drivers/i2c/i2c_stm32_v2_rtio.c)
- [drivers/i2s/Kconfig.siwx91x](drivers/i2s/Kconfig.siwx91x)
- [drivers/i2s/Kconfig.stm32](drivers/i2s/Kconfig.stm32)
- [drivers/i2s/i2s_stm32.c](drivers/i2s/i2s_stm32.c)
- [drivers/i2s/i2s_stm32.h](drivers/i2s/i2s_stm32.h)
- [drivers/mbox/mbox_nxp_imx_mu.c](drivers/mbox/mbox_nxp_imx_mu.c)
- [drivers/pinctrl/pinctrl_nxp_port.c](drivers/pinctrl/pinctrl_nxp_port.c)
- [drivers/pinctrl/pinctrl_stm32.c](drivers/pinctrl/pinctrl_stm32.c)
- [drivers/serial/uart_mcux_flexcomm.c](drivers/serial/uart_mcux_flexcomm.c)
- [drivers/serial/uart_mcux_iuart.c](drivers/serial/uart_mcux_iuart.c)
- [drivers/serial/uart_mcux_lpuart.c](drivers/serial/uart_mcux_lpuart.c)
- [drivers/spi/Kconfig.max32](drivers/spi/Kconfig.max32)
- [drivers/spi/Kconfig.stm32](drivers/spi/Kconfig.stm32)
- [drivers/spi/spi_max32.c](drivers/spi/spi_max32.c)
- [drivers/spi/spi_mcux_flexcomm.c](drivers/spi/spi_mcux_flexcomm.c)
- [drivers/spi/spi_nxp_lpspi/spi_nxp_lpspi_common.c](drivers/spi/spi_nxp_lpspi/spi_nxp_lpspi_common.c)
- [drivers/spi/spi_nxp_lpspi/spi_nxp_lpspi_priv.h](drivers/spi/spi_nxp_lpspi/spi_nxp_lpspi_priv.h)
- [drivers/spi/spi_stm32.c](drivers/spi/spi_stm32.c)
- [drivers/spi/spi_stm32.h](drivers/spi/spi_stm32.h)
- [dts/arm/st/c5/stm32c5.dtsi](dts/arm/st/c5/stm32c5.dtsi)
- [dts/arm/st/c5/stm32c531.dtsi](dts/arm/st/c5/stm32c531.dtsi)
- [dts/arm/st/c5/stm32c532.dtsi](dts/arm/st/c5/stm32c532.dtsi)
- [dts/arm/st/c5/stm32c542.dtsi](dts/arm/st/c5/stm32c542.dtsi)
- [dts/arm/st/c5/stm32c542Xc.dtsi](dts/arm/st/c5/stm32c542Xc.dtsi)
- [dts/arm/st/c5/stm32c551.dtsi](dts/arm/st/c5/stm32c551.dtsi)
- [dts/arm/st/c5/stm32c552.dtsi](dts/arm/st/c5/stm32c552.dtsi)
- [dts/arm/st/c5/stm32c562.dtsi](dts/arm/st/c5/stm32c562.dtsi)
- [dts/arm/st/c5/stm32c562Xe.dtsi](dts/arm/st/c5/stm32c562Xe.dtsi)
- [dts/arm/st/c5/stm32c591.dtsi](dts/arm/st/c5/stm32c591.dtsi)
- [dts/arm/st/c5/stm32c593.dtsi](dts/arm/st/c5/stm32c593.dtsi)
- [dts/arm/st/f1/stm32f1.dtsi](dts/arm/st/f1/stm32f1.dtsi)
- [dts/arm/st/u5/stm32u595.dtsi](dts/arm/st/u5/stm32u595.dtsi)
- [dts/bindings/clock/st,stm32n6-msi-clock.yaml](dts/bindings/clock/st,stm32n6-msi-clock.yaml)
- [include/zephyr/drivers/clock_control/stm32_clock_control.h](include/zephyr/drivers/clock_control/stm32_clock_control.h)
- [include/zephyr/dt-bindings/clock/stm32c5_clock.h](include/zephyr/dt-bindings/clock/stm32c5_clock.h)
- [include/zephyr/dt-bindings/clock/stm32l4_clock.h](include/zephyr/dt-bindings/clock/stm32l4_clock.h)
- [include/zephyr/dt-bindings/clock/stm32l5_clock.h](include/zephyr/dt-bindings/clock/stm32l5_clock.h)
- [include/zephyr/dt-bindings/pinctrl/stm32-pinctrl.h](include/zephyr/dt-bindings/pinctrl/stm32-pinctrl.h)
- [include/zephyr/dt-bindings/pinctrl/stm32f1-pinctrl.h](include/zephyr/dt-bindings/pinctrl/stm32f1-pinctrl.h)
- [samples/boards/st/power_mgmt/stop3/src/main.c](samples/boards/st/power_mgmt/stop3/src/main.c)
- [soc/nxp/imx/imx8m/a53/mmu_regions.c](soc/nxp/imx/imx8m/a53/mmu_regions.c)
- [soc/nxp/imx/imx9/imx91/mmu_regions.c](soc/nxp/imx/imx9/imx91/mmu_regions.c)
- [soc/nxp/imx/imx9/imx93/a55/mmu_regions.c](soc/nxp/imx/imx9/imx93/a55/mmu_regions.c)
- [soc/st/stm32/Kconfig](soc/st/stm32/Kconfig)
- [soc/st/stm32/common/gpioport_mgr.c](soc/st/stm32/common/gpioport_mgr.c)
- [soc/st/stm32/common/pinctrl_soc.h](soc/st/stm32/common/pinctrl_soc.h)
- [soc/st/stm32/common/soc_config.c](soc/st/stm32/common/soc_config.c)
- [soc/st/stm32/common/stm32_backup_domain.c](soc/st/stm32/common/stm32_backup_domain.c)
- [soc/st/stm32/common/stm32_gpio_shared.h](soc/st/stm32/common/stm32_gpio_shared.h)
- [soc/st/stm32/stm32c5x/CMakeLists.txt](soc/st/stm32/stm32c5x/CMakeLists.txt)
- [soc/st/stm32/stm32c5x/Kconfig](soc/st/stm32/stm32c5x/Kconfig)
- [soc/st/stm32/stm32c5x/Kconfig.defconfig](soc/st/stm32/stm32c5x/Kconfig.defconfig)
- [soc/st/stm32/stm32f1x/soc.c](soc/st/stm32/stm32f1x/soc.c)
- [soc/st/stm32/stm32h5x/Kconfig](soc/st/stm32/stm32h5x/Kconfig)
- [soc/st/stm32/stm32h5x/Kconfig.defconfig](soc/st/stm32/stm32h5x/Kconfig.defconfig)
- [soc/st/stm32/stm32l5x/Kconfig](soc/st/stm32/stm32l5x/Kconfig)
- [soc/st/stm32/stm32l5x/Kconfig.defconfig](soc/st/stm32/stm32l5x/Kconfig.defconfig)
- [soc/st/stm32/stm32u5x/Kconfig](soc/st/stm32/stm32u5x/Kconfig)
- [soc/st/stm32/stm32u5x/Kconfig.defconfig](soc/st/stm32/stm32u5x/Kconfig.defconfig)
- [soc/st/stm32/stm32wbax/Kconfig.defconfig.stm32wba65xx](soc/st/stm32/stm32wbax/Kconfig.defconfig.stm32wba65xx)
- [tests/drivers/clock_control/stm32_clock_configuration/stm32_common_core/src/test_stm32_clock_configuration.c](tests/drivers/clock_control/stm32_clock_configuration/stm32_common_core/src/test_stm32_clock_configuration.c)
- [tests/drivers/clock_control/stm32_clock_configuration/stm32h7_core/src/test_stm32_clock_configuration.c](tests/drivers/clock_control/stm32_clock_configuration/stm32h7_core/src/test_stm32_clock_configuration.c)
- [tests/drivers/spi/spi_controller_peripheral/Kconfig](tests/drivers/spi/spi_controller_peripheral/Kconfig)
- [tests/drivers/spi/spi_controller_peripheral/boards/apard32690_max32690_m4.conf](tests/drivers/spi/spi_controller_peripheral/boards/apard32690_max32690_m4.conf)
- [tests/drivers/spi/spi_controller_peripheral/boards/apard32690_max32690_m4.overlay](tests/drivers/spi/spi_controller_peripheral/boards/apard32690_max32690_m4.overlay)
- [tests/drivers/spi/spi_controller_peripheral/boards/esp32_devkitc_procpu.conf](tests/drivers/spi/spi_controller_peripheral/boards/esp32_devkitc_procpu.conf)
- [tests/drivers/spi/spi_controller_peripheral/boards/esp32_devkitc_procpu.overlay](tests/drivers/spi/spi_controller_peripheral/boards/esp32_devkitc_procpu.overlay)
- [tests/drivers/spi/spi_controller_peripheral/boards/esp32p4_function_ev_board_hpcore.conf](tests/drivers/spi/spi_controller_peripheral/boards/esp32p4_function_ev_board_hpcore.conf)
- [tests/drivers/spi/spi_controller_peripheral/boards/esp32p4_function_ev_board_hpcore.overlay](tests/drivers/spi/spi_controller_peripheral/boards/esp32p4_function_ev_board_hpcore.overlay)
- [tests/drivers/spi/spi_controller_peripheral/boards/esp32s2_saola.conf](tests/drivers/spi/spi_controller_peripheral/boards/esp32s2_saola.conf)
- [tests/drivers/spi/spi_controller_peripheral/boards/esp32s2_saola.overlay](tests/drivers/spi/spi_controller_peripheral/boards/esp32s2_saola.overlay)
- [tests/drivers/spi/spi_controller_peripheral/boards/esp32s3_devkitc_procpu.conf](tests/drivers/spi/spi_controller_peripheral/boards/esp32s3_devkitc_procpu.conf)
- [tests/drivers/spi/spi_controller_peripheral/boards/esp32s3_devkitc_procpu.overlay](tests/drivers/spi/spi_controller_peripheral/boards/esp32s3_devkitc_procpu.overlay)
- [tests/drivers/spi/spi_controller_peripheral/half-duplex.overlay](tests/drivers/spi/spi_controller_peripheral/half-duplex.overlay)
- [tests/drivers/spi/spi_controller_peripheral/src/main.c](tests/drivers/spi/spi_controller_peripheral/src/main.c)
- [tests/drivers/spi/spi_controller_peripheral/testcase.yaml](tests/drivers/spi/spi_controller_peripheral/testcase.yaml)
- [tests/drivers/spi/spi_loopback/boards/apard32690_max32690_m4.conf](tests/drivers/spi/spi_loopback/boards/apard32690_max32690_m4.conf)
- [tests/drivers/spi/spi_loopback/boards/apard32690_max32690_m4.overlay](tests/drivers/spi/spi_loopback/boards/apard32690_max32690_m4.overlay)
- [tests/drivers/spi/spi_loopback/overlay-max32-spi-dma.conf](tests/drivers/spi/spi_loopback/overlay-max32-spi-dma.conf)
- [tests/drivers/spi/spi_loopback/overlay-max32-spi-rtio-dma.conf](tests/drivers/spi/spi_loopback/overlay-max32-spi-rtio-dma.conf)
- [tests/drivers/spi/spi_loopback/src/spi_rtio.c](tests/drivers/spi/spi_loopback/src/spi_rtio.c)

</details>



This page documents the STM32 Hardware Abstraction Layer (HAL) and Low-Level (LL) driver integration in Zephyr, covering the dual-API architecture, clock control subsystem, peripheral driver patterns, and DMA usage across STM32 families.

## Overview

Zephyr's STM32 driver integration uses STMicroelectronics' STM32Cube firmware packages, which provide two complementary API layers:
- **Low-Level (LL) APIs**: Direct register access with minimal abstraction, used in performance-critical drivers such as I2C, UART, and GPIO [drivers/i2c/i2c_stm32_v2.c:19](), [soc/st/stm32/common/gpioport_mgr.c:9]().
- **Hardware Abstraction Layer (HAL)**: State machine-based APIs with handle structures (`*_HandleTypeDef`), used in complex peripherals such as QSPI, DCMI, and DMA.

These APIs are imported via the West module system (`hal_stm32`) and wrapped by Zephyr drivers that implement standard Zephyr subsystem APIs. Key integration patterns include the STM32 clock control subsystem, versioned peripheral support (I2C V1/V2), and the HAL DMA override mechanism for dual-driver operation.

## HAL vs LL API Selection

### HAL/LL API Architecture

The diagram below illustrates how Zephyr drivers interface with STM32 hardware through the LL and HAL layers.

**Zephyr STM32 Driver Architecture**
```mermaid
graph TB
    subgraph "Zephyr Driver Layer"
        I2C_DRIVER["i2c_stm32_v2.c<br/>Zephyr I2C Driver"]
        SPI_DRIVER["spi_stm32.c<br/>Zephyr SPI Driver"]
        GPIO_DRIVER["gpio_stm32.c<br/>Zephyr GPIO Driver"]
    end
    
    subgraph "STM32Cube LL API (Direct Register Access)"
        LL_I2C["LL_I2C_Enable()<br/>LL_I2C_TransmitData8()<br/>stm32_ll_i2c.h"]
        LL_SPI["LL_SPI_Enable()<br/>LL_SPI_TransmitData8()<br/>stm32_ll_spi.h"]
        LL_GPIO["LL_GPIO_SetPinMode()<br/>LL_GPIO_SetPinPull()<br/>stm32_ll_gpio.h"]
    end
    
    subgraph "STM32Cube HAL API (Handle-Based)"
        HAL_DMA["HAL_DMA_Init()<br/>HAL_DMA_IRQHandler()<br/>DMA_HandleTypeDef"]
    end
    
    subgraph "Hardware Registers"
        I2C_REGS["I2C->CR1, CR2<br/>I2C->ISR, TIMINGR"]
        SPI_REGS["SPI->CR1, CR2<br/>SPI->SR, DR"]
        GPIO_REGS["GPIOx->MODER<br/>GPIOx->PUPDR"]
    end
    
    I2C_DRIVER --> LL_I2C
    SPI_DRIVER --> LL_SPI
    GPIO_DRIVER --> LL_GPIO
    
    I2C_DRIVER -.-> HAL_DMA
    SPI_DRIVER -.-> HAL_DMA
    
    LL_I2C --> I2C_REGS
    LL_SPI --> SPI_REGS
    LL_GPIO --> GPIO_REGS
```

**LL API Selection Criteria**:
- **Direct Register Access**: Used for low-latency peripherals. For example, I2C V2 uses `LL_I2C_IsActiveFlag_BUSY` for polling [drivers/i2c/i2c_stm32_v2.c:146]().
- **Minimal Overhead**: LL functions are often inline macros or simple wrappers around `SET_BIT` and `READ_BIT`.
- **Driver-Managed State**: The Zephyr driver maintains the high-level state machine while LL handles register I/O.

**HAL API Selection Criteria**:
- **Complex Initialization**: Used for peripherals with intricate setup sequences or cross-peripheral dependencies (e.g., DMA linking).
- **Handle-Based**: Uses structures like `DMA_HandleTypeDef` to track internal HAL state.

Sources: [drivers/i2c/i2c_stm32_v2.c:19](), [drivers/spi/spi_stm32.c:35](), [soc/st/stm32/common/gpioport_mgr.c:9-10]()

### Peripheral Version Variants

Drivers are versioned to handle register layout differences across STM32 families. A prominent example is the I2C subsystem:

| Peripheral | V1 Implementation | V2 Implementation | Key Difference |
|------------|-------------|-------------|----------------|
| **I2C** | `i2c_stm32_v1.c` [drivers/i2c/i2c_stm32_v1.c:7]() | `i2c_stm32_v2.c` [drivers/i2c/i2c_stm32_v2.c:7]() | Register set (CCR/TRISE vs TIMINGR) and features like RELOAD mode. |

I2C V2 supports an algorithm to calculate timing parameters at runtime if `CONFIG_I2C_STM32_V2_TIMING` is enabled [drivers/i2c/i2c_stm32_v2.c:46-85](). It also includes support for RTIO (Real-Time I/O) for asynchronous operations [drivers/i2c/i2c_stm32_v2_rtio.c:17]().

Sources: [drivers/i2c/i2c_stm32_v1.c:7-9](), [drivers/i2c/i2c_stm32_v2.c:7-10](), [drivers/i2c/i2c_stm32_v2_rtio.c:16-17]()

## STM32 Clock Control Subsystem

The clock control subsystem provides a unified API to enable peripheral clocks and query their frequencies across various STM32 families (C5, H7, N6, U5, etc.).

### Clock Configuration and Data Flow

**STM32 Clock Control Logic**
```mermaid
graph LR
    subgraph "Devicetree (DTS)"
        RCC_NODE["rcc: clock-controller@..."]
        PERIPH_NODE["i2c1: i2c@...<br/>clocks = <&rcc STM32_CLOCK(APB1, 21)>"]
    end

    subgraph "Clock Control Driver"
        STM32_CLK_DRV["clock_stm32_ll_common.c"]
        FAMILY_SPEC["clock_stm32_ll_c5.c<br/>clock_stm32_ll_n6.c"]
    end

    subgraph "Peripheral Driver"
        I2C_DRV["i2c_stm32.c"]
        GET_RATE["clock_control_get_rate()"]
        CLK_ON["clock_control_on()"]
    end

    PERIPH_NODE --> I2C_DRV
    I2C_DRV --> CLK_ON
    I2C_DRV --> GET_RATE
    CLK_ON --> STM32_CLK_DRV
    GET_RATE --> STM32_CLK_DRV
    STM32_CLK_DRV --> FAMILY_SPEC
    FAMILY_SPEC --> RCC_NODE
```

The STM32 clock control subsystem uses the `STM32_CLOCK_CONTROL_NODE` (usually the `rcc` node) to manage the clock tree [include/zephyr/drivers/clock_control/stm32_clock_control.h:99](). 

Key macros for retrieving prescalers from DTS include:
- `STM32_AHB_PRESCALER` [include/zephyr/drivers/clock_control/stm32_clock_control.h:103]()
- `STM32_APB1_PRESCALER` [include/zephyr/drivers/clock_control/stm32_clock_control.h:104]()
- `STM32_CORE_PRESCALER` [include/zephyr/drivers/clock_control/stm32_clock_control.h:117-120]()

Peripheral drivers use `clock_control_get_rate()` to calculate timings (e.g., I2C bitrates) [drivers/i2c/i2c_stm32.c:85-96](). If a peripheral supports a domain clock (independent of the bus clock), the driver checks for multiple entries in the `pclken` array [drivers/i2c/i2c_stm32.c:84-90]().

Sources: [include/zephyr/drivers/clock_control/stm32_clock_control.h:98-120](), [drivers/i2c/i2c_stm32.c:75-96](), [dts/arm/st/c5/stm32c5.dtsi:126-128]()

## Peripheral Driver Implementation Patterns

### LL API Usage in I2C V2
The I2C V2 driver utilizes LL APIs for efficient register interaction. It defines a timing calculation structure `i2c_stm32_charac_t` to store bus specifications like `lscl_min` (minimum low period of SCL) and `trise` (rise time) [drivers/i2c/i2c_stm32_v2.c:65-77]().

During runtime configuration, the driver:
1. Disables the peripheral via `LL_I2C_Disable()` [drivers/i2c/i2c_stm32_rtio.c:71]().
2. Configures timings based on the peripheral clock frequency [drivers/i2c/i2c_stm32_rtio.c:72]().
3. Enables the peripheral when a transfer starts.

### GPIO Management
The `stm32_gpioport_mgr.c` provides a centralized way to configure pins. It handles family-specific differences, such as the `STM32WB0X` series where pull-up/pull-down resistors are controlled via the PWR controller instead of the GPIO controller [soc/st/stm32/common/gpioport_mgr.c:99-114]().

For most other families, it uses `LL_GPIO_SetAFPin_0_7` and `LL_GPIO_SetAFPin_8_15` to configure Alternate Function (AF) multiplexing [soc/st/stm32/common/gpioport_mgr.c:197-201]().

Sources: [drivers/i2c/i2c_stm32_v2.c:65-77](), [soc/st/stm32/common/gpioport_mgr.c:99-114,193-201]()

## DMA Integration

STM32 drivers support DMA for high-throughput data transfers. In the I2C V2 driver, DMA is configured via `configure_dma()` [drivers/i2c/i2c_stm32_v2.c:159-185]().

### DMA Transfer Flow
1. **Source/Destination Setup**: The driver gets the register address for data transfer using `LL_I2C_DMA_GetRegAddr()` [drivers/i2c/i2c_stm32_v2.c:196]().
2. **Configuration**: The `dma_block_config` is populated with the buffer address and transfer size [drivers/i2c/i2c_stm32_v2.c:199-201]().
3. **Trigger**: The peripheral is told to request DMA via `LL_I2C_EnableDMAReq_RX()` or `LL_I2C_EnableDMAReq_TX()` [drivers/i2c/i2c_stm32_v2.c:207,222]().

In the SPI driver, the code distinguishes between standard STM32 SPI and the newer `st_stm32_spi_fifo` variants, which have different data width constants (e.g., `LL_SPI_DATAWIDTH_4BIT`) [drivers/spi/spi_stm32.c:129-141]().

Sources: [drivers/i2c/i2c_stm32_v2.c:159-225](), [drivers/spi/spi_stm32.c:119-141]()

## Summary of Key Files

| File | Role |
|------|------|
| `include/zephyr/drivers/clock_control/stm32_clock_control.h` | Common clock control definitions and DTS property mapping [include/zephyr/drivers/clock_control/stm32_clock_control.h:1]() |
| `drivers/i2c/i2c_stm32_v2.c` | I2C V2 driver implementation using LL APIs [drivers/i2c/i2c_stm32_v2.c:1]() |
| `soc/st/stm32/common/gpioport_mgr.c` | Shared GPIO and pin configuration logic [soc/st/stm32/common/gpioport_mgr.c:1]() |
| `drivers/spi/spi_stm32.c` | SPI driver with DMA and FIFO support [drivers/spi/spi_stm32.c:1]() |
| `dts/arm/st/c5/stm32c5.dtsi` | Hardware description for the STM32C5 family, including clock and reset bindings [dts/arm/st/c5/stm32c5.dtsi:1]() |

Sources: [include/zephyr/drivers/clock_control/stm32_clock_control.h:1-21](), [drivers/i2c/i2c_stm32_v2.c:1-10](), [soc/st/stm32/common/gpioport_mgr.c:1-10](), [drivers/spi/spi_stm32.c:1-10](), [dts/arm/st/c5/stm32c5.dtsi:1-15]()

---

# Page: Silicon Labs WiseConnect Integration

# Silicon Labs WiseConnect Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [boards/shields/nxp_m2_wifi_bt/Kconfig.defconfig](boards/shields/nxp_m2_wifi_bt/Kconfig.defconfig)
- [boards/silabs/radio_boards/siwx917/Kconfig.siwx917_rb4338a](boards/silabs/radio_boards/siwx917/Kconfig.siwx917_rb4338a)
- [boards/silabs/radio_boards/siwx917/Kconfig.siwx917_rb4342a](boards/silabs/radio_boards/siwx917/Kconfig.siwx917_rb4342a)
- [boards/silabs/radio_boards/siwx917/board.cmake](boards/silabs/radio_boards/siwx917/board.cmake)
- [boards/silabs/radio_boards/siwx917/board.yml](boards/silabs/radio_boards/siwx917/board.yml)
- [boards/silabs/radio_boards/siwx917/doc/siwx917_rb4338a.rst](boards/silabs/radio_boards/siwx917/doc/siwx917_rb4338a.rst)
- [boards/silabs/radio_boards/siwx917/doc/siwx917_rb4338a.webp](boards/silabs/radio_boards/siwx917/doc/siwx917_rb4338a.webp)
- [boards/silabs/radio_boards/siwx917/doc/siwx917_rb4342a.rst](boards/silabs/radio_boards/siwx917/doc/siwx917_rb4342a.rst)
- [boards/silabs/radio_boards/siwx917/doc/siwx917_rb4342a.webp](boards/silabs/radio_boards/siwx917/doc/siwx917_rb4342a.webp)
- [boards/silabs/radio_boards/siwx917/doc/wifi.rst](boards/silabs/radio_boards/siwx917/doc/wifi.rst)
- [boards/silabs/radio_boards/siwx917/siwx917_rb4338a.dts](boards/silabs/radio_boards/siwx917/siwx917_rb4338a.dts)
- [drivers/adc/adc_ad4114.c](drivers/adc/adc_ad4114.c)
- [drivers/adc/adc_gd32.c](drivers/adc/adc_gd32.c)
- [drivers/adc/adc_infineon_hppass_sar.c](drivers/adc/adc_infineon_hppass_sar.c)
- [drivers/adc/adc_renesas_rx.c](drivers/adc/adc_renesas_rx.c)
- [drivers/adc/adc_silabs_iadc.c](drivers/adc/adc_silabs_iadc.c)
- [drivers/adc/adc_silabs_siwx91x.c](drivers/adc/adc_silabs_siwx91x.c)
- [drivers/bluetooth/hci/h4.c](drivers/bluetooth/hci/h4.c)
- [drivers/bluetooth/hci/h5.c](drivers/bluetooth/hci/h5.c)
- [drivers/bluetooth/hci/hci_sf32lb.c](drivers/bluetooth/hci/hci_sf32lb.c)
- [drivers/bluetooth/hci/hci_silabs_siwx91x.c](drivers/bluetooth/hci/hci_silabs_siwx91x.c)
- [drivers/bluetooth/hci/ipc.c](drivers/bluetooth/hci/ipc.c)
- [drivers/bluetooth/hci/userchan.c](drivers/bluetooth/hci/userchan.c)
- [drivers/clock_control/Kconfig.siwx91x](drivers/clock_control/Kconfig.siwx91x)
- [drivers/dma/Kconfig.siwx91x](drivers/dma/Kconfig.siwx91x)
- [drivers/dma/dma_silabs_siwx91x_gpdma.c](drivers/dma/dma_silabs_siwx91x_gpdma.c)
- [drivers/dma/dma_silabs_siwx91x_udma.c](drivers/dma/dma_silabs_siwx91x_udma.c)
- [drivers/entropy/Kconfig.siwx91x](drivers/entropy/Kconfig.siwx91x)
- [drivers/flash/Kconfig.siwx91x](drivers/flash/Kconfig.siwx91x)
- [drivers/memc/memc_silabs_siwx91x_qspi.c](drivers/memc/memc_silabs_siwx91x_qspi.c)
- [drivers/pinctrl/Kconfig.siwx91x](drivers/pinctrl/Kconfig.siwx91x)
- [drivers/wifi/siwx91x/Kconfig.siwx91x](drivers/wifi/siwx91x/Kconfig.siwx91x)
- [drivers/wifi/siwx91x/siwx91x_wifi.c](drivers/wifi/siwx91x/siwx91x_wifi.c)
- [drivers/wifi/siwx91x/siwx91x_wifi_ap.c](drivers/wifi/siwx91x/siwx91x_wifi_ap.c)
- [drivers/wifi/siwx91x/siwx91x_wifi_ps.c](drivers/wifi/siwx91x/siwx91x_wifi_ps.c)
- [drivers/wifi/siwx91x/siwx91x_wifi_ps.h](drivers/wifi/siwx91x/siwx91x_wifi_ps.h)
- [drivers/wifi/siwx91x/siwx91x_wifi_scan.c](drivers/wifi/siwx91x/siwx91x_wifi_scan.c)
- [drivers/wifi/siwx91x/siwx91x_wifi_socket.c](drivers/wifi/siwx91x/siwx91x_wifi_socket.c)
- [drivers/wifi/siwx91x/siwx91x_wifi_sta.c](drivers/wifi/siwx91x/siwx91x_wifi_sta.c)
- [dts/arm/silabs/siwg917.dtsi](dts/arm/silabs/siwg917.dtsi)
- [dts/arm/silabs/siwg917m111mgtba.dtsi](dts/arm/silabs/siwg917m111mgtba.dtsi)
- [dts/bindings/arm/nxp,nbu.yaml](dts/bindings/arm/nxp,nbu.yaml)
- [dts/bindings/dma/silabs,udma.yaml](dts/bindings/dma/silabs,udma.yaml)
- [dts/bindings/net/wireless/silabs,siwx91x-nwp.yaml](dts/bindings/net/wireless/silabs,siwx91x-nwp.yaml)
- [include/zephyr/dt-bindings/pinctrl/silabs/siwx91x-pinctrl.h](include/zephyr/dt-bindings/pinctrl/silabs/siwx91x-pinctrl.h)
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
- [modules/hal_silabs/wiseconnect/CMakeLists.txt](modules/hal_silabs/wiseconnect/CMakeLists.txt)
- [modules/hal_silabs/wiseconnect/nwp_fw_version.c](modules/hal_silabs/wiseconnect/nwp_fw_version.c)
- [soc/nxp/common/CMakeLists.txt](soc/nxp/common/CMakeLists.txt)
- [soc/nxp/common/nxp_nbu.c](soc/nxp/common/nxp_nbu.c)
- [soc/nxp/mcx/mcxw/CMakeLists.txt](soc/nxp/mcx/mcxw/CMakeLists.txt)
- [soc/nxp/rw/Kconfig.defconfig](soc/nxp/rw/Kconfig.defconfig)
- [soc/silabs/CMakeLists.txt](soc/silabs/CMakeLists.txt)
- [soc/silabs/Kconfig](soc/silabs/Kconfig)
- [soc/silabs/silabs_shell.c](soc/silabs/silabs_shell.c)
- [soc/silabs/silabs_siwx91x/Kconfig](soc/silabs/silabs_siwx91x/Kconfig)
- [soc/silabs/silabs_siwx91x/siwg917/CMakeLists.txt](soc/silabs/silabs_siwx91x/siwg917/CMakeLists.txt)
- [soc/silabs/silabs_siwx91x/siwg917/power.c](soc/silabs/silabs_siwx91x/siwg917/power.c)
- [soc/silabs/silabs_siwx91x/siwg917/power.h](soc/silabs/silabs_siwx91x/siwg917/power.h)
- [soc/silabs/silabs_siwx91x/siwg917/siwx91x_fota_shell.c](soc/silabs/silabs_siwx91x/siwg917/siwx91x_fota_shell.c)
- [soc/silabs/silabs_siwx91x/siwg917/siwx91x_nwp.c](soc/silabs/silabs_siwx91x/siwg917/siwx91x_nwp.c)
- [soc/silabs/silabs_siwx91x/siwg917/siwx91x_nwp.h](soc/silabs/silabs_siwx91x/siwg917/siwx91x_nwp.h)
- [soc/silabs/silabs_siwx91x/siwg917/siwx91x_version_shell.c](soc/silabs/silabs_siwx91x/siwg917/siwx91x_version_shell.c)
- [soc/silabs/silabs_siwx91x/siwg917/soc.c](soc/silabs/silabs_siwx91x/siwg917/soc.c)
- [tests/boards/silabs/siwx91x_shell/CMakeLists.txt](tests/boards/silabs/siwx91x_shell/CMakeLists.txt)
- [tests/boards/silabs/siwx91x_shell/prj.conf](tests/boards/silabs/siwx91x_shell/prj.conf)
- [tests/boards/silabs/siwx91x_shell/src/main.c](tests/boards/silabs/siwx91x_shell/src/main.c)
- [tests/boards/silabs/siwx91x_shell/testcase.yaml](tests/boards/silabs/siwx91x_shell/testcase.yaml)
- [west.yml](west.yml)

</details>



## Purpose and Scope

This document describes Zephyr's integration with Silicon Labs SiWx91x wireless SoC series through the WiseConnect SDK. The SiWx91x devices feature a dual-processor architecture with an ARM Cortex-M4 application processor and a Network Wireless Processor (NWP) that handles Wi-Fi and Bluetooth connectivity. This document covers the HAL module structure, NWP initialization and management, RAM partitioning, clock control, and driver integration with the WiseConnect SDK.

For general HAL module integration patterns, see page 4. For NXP MCUX SDK integration, see page 4.1. For STM32 HAL integration, see page 4.2.

## WiseConnect Module Structure

Silicon Labs SiWx91x support in Zephyr is provided through the `hal_silabs` external module, which includes both the Simplicity SDK (for peripheral drivers) and the WiseConnect SDK (for wireless functionality). The WiseConnect components are organized separately from the traditional Gecko/Simplicity SDK structure used by other Silicon Labs SoCs.

```mermaid
graph TB
    subgraph "West Manifest Integration"
        WEST["west.yml"]
        HAL_SILABS["hal_silabs Module<br/>modules/hal/silabs"]
    end
    
    subgraph "WiseConnect Structure"
        SISDK["Simplicity SDK<br/>simplicity_sdk/"]
        WISECONNECT["WiseConnect SDK<br/>wiseconnect/"]
    end
    
    subgraph "Simplicity SDK Components"
        EMLIB["EMLIB<br/>platform/emlib"]
        DEVICE["Device Drivers<br/>platform/Device"]
        SERVICES["Platform Services<br/>platform/service"]
    end
    
    subgraph "WiseConnect Components"
        WIRELESS["Wireless Stack<br/>wireless/"]
        BLE["BLE Stack<br/>ble/"]
        WIFI["WiFi Protocol<br/>protocol/wifi"]
        NET_MGR["Network Manager<br/>network_manager/"]
        AHB_IF["AHB Interface<br/>ahb_interface/"]
    end
    
    subgraph "Zephyr Integration"
        CMAKE["wiseconnect/CMakeLists.txt<br/>Build Integration"]
        NWP_INIT["siwx91x_nwp.c<br/>NWP Initialization"]
    end
    
    WEST -->|"name: hal_silabs"| HAL_SILABS
    HAL_SILABS --> SISDK
    HAL_SILABS --> WISECONNECT
    
    SISDK --> EMLIB
    SISDK --> DEVICE
    SISDK --> SERVICES
    
    WISECONNECT --> WIRELESS
    WISECONNECT --> BLE
    WISECONNECT --> WIFI
    WISECONNECT --> NET_MGR
    WISECONNECT --> AHB_IF
    
    CMAKE --> WISECONNECT
    NWP_INIT --> AHB_IF
```

**West Manifest Configuration**

The `hal_silabs` module is declared in `west.yml` with a pinned revision:

```yaml
- name: hal_silabs
  revision: 18da0cc9726f8759c627dba3180b3ba9294e433c
  path: modules/hal/silabs
  groups:
    - hal
```

Sources: [west.yml:205-209](), [modules/hal_silabs/wiseconnect/CMakeLists.txt:1-100]()

## SiWx91x SoC Architecture

The SiWx91x family represents a distinct architecture from other Silicon Labs SoCs, featuring a dual-processor design optimized for wireless connectivity. The `silabs_siwx91x` family is organized separately in the SoC hierarchy.

**SoC Kconfig Configuration**

The SiWx91x family is configured with:
- `SOC_FAMILY_SILABS_SIWX91X` - Family selection [soc/silabs/silabs_siwx91x/Kconfig:5]()
- `ARM` - ARM architecture [soc/silabs/silabs_siwx91x/Kconfig:6]()
- `CPU_CORTEX_M4` - Cortex-M4 core [soc/silabs/silabs_siwx91x/Kconfig:7]()
- `HAS_SILABS_WISECONNECT` - WiseConnect SDK support [soc/silabs/silabs_siwx91x/Kconfig:10]()
- `SILABS_SIWX91X_NWP` - Support for Network Coprocessor [soc/silabs/silabs_siwx91x/Kconfig:34]()

**RAM Configuration Options**

The shared SRAM is partitioned between the Cortex-M4 (Zephyr) and the NWP. Three configurations are supported:

| Zephyr SRAM Size | NWP SRAM Size | NWP Feature Bit |
|------------------|---------------|-----------------|
| 195 KB           | 476 KB        | `SL_SI91X_EXT_FEAT_480K_M4SS_192K` |
| 255 KB           | 416 KB        | `SL_SI91X_EXT_FEAT_416K_M4SS_256K` |
| 319 KB           | 352 KB        | `SL_SI91X_EXT_FEAT_352K_M4SS_320K` |

Sources: [soc/silabs/silabs_siwx91x/Kconfig:5-46](), [dts/arm/silabs/siwg917.dtsi:55-68](), [soc/silabs/silabs_siwx91x/siwg917/siwx91x_nwp.c:142-156]()

## Network Wireless Processor (NWP)

The NWP manages Wi-Fi and Bluetooth connectivity, offloading wireless networking tasks from the main processor.

### NWP Initialization and Configuration

The NWP is initialized via the `silabs,siwx91x-nwp` driver. The initialization sequence configures SRAM partitioning, antenna selection, and clock frequency.

```mermaid
graph TD
    INIT["siwx91x_nwp_init()"] --> BOOT_CFG["siwx91x_apply_boot_config()"]
    BOOT_CFG --> SRAM_CFG["siwx91x_apply_sram_config()"]
    SRAM_CFG --> MODE_CFG["siwx91x_configure_sta_mode()"]
    MODE_CFG --> WIFI_INIT["sl_wifi_init()"]
    
    subgraph "Boot Features"
        1P8V["SL_SI91X_EXT_FEAT_1P8V_SUPPORT"]
        XTAL["SL_SI91X_EXT_FEAT_DISABLE_XTAL_CORRECTION"]
        QSPI["SL_SI91X_EXT_FEAT_NWP_QSPI_80MHZ_CLK_ENABLE"]
    end
```

**Boot Configuration Mapping**

The boot configuration is derived from Devicetree properties defined in the NWP binding:
- `antenna-selection`: Maps to `SL_SI91X_EXT_FEAT_FRONT_END_MSK` [soc/silabs/silabs_siwx91x/siwg917/siwx91x_nwp.c:181-184]()
- `support-1p8v`: Enables `SL_SI91X_EXT_FEAT_1P8V_SUPPORT` [soc/silabs/silabs_siwx91x/siwg917/siwx91x_nwp.c:167-168]()
- `enable-xtal-correction`: Controls `SL_SI91X_EXT_FEAT_DISABLE_XTAL_CORRECTION` [soc/silabs/silabs_siwx91x/siwg917/siwx91x_nwp.c:169-170]()
- `qspi-80mhz-clk`: Enables `SL_SI91X_EXT_FEAT_NWP_QSPI_80MHZ_CLK_ENABLE` [soc/silabs/silabs_siwx91x/siwg917/siwx91x_nwp.c:171-172]()

Sources: [soc/silabs/silabs_siwx91x/siwg917/siwx91x_nwp.c:158-185](), [dts/bindings/net/wireless/silabs,siwx91x-nwp.yaml:1-80]()

## Wi-Fi and Bluetooth Features

### Wi-Fi Management
The Wi-Fi driver (`silabs,siwx91x-wifi`) supports Station (STA) and Access Point (AP) modes. It implements standard Zephyr Wi-Fi management APIs including scan, connect, and power save.

**Power Save Configuration**
The driver maps Zephyr power save parameters to WiseConnect performance profiles:
- `WIFI_PS_EXIT_EVERY_TIM` -> `ASSOCIATED_POWER_SAVE_LOW_LATENCY` [drivers/wifi/siwx91x/siwx91x_wifi_ps.c:66-67]()
- `WIFI_PS_EXIT_CUSTOM_ALGO` -> `ASSOCIATED_POWER_SAVE` [drivers/wifi/siwx91x/siwx91x_wifi_ps.c:68-69]()
- `WIFI_PS_DISABLED` -> `HIGH_PERFORMANCE` [drivers/wifi/siwx91x/siwx91x_wifi_ps.c:62-63]()

### Bluetooth HCI
Bluetooth support is provided via `silabs,siwx91x-bt-hci`. This driver acts as an HCI transport layer between the Zephyr Bluetooth host stack and the NWP controller.

Sources: [drivers/wifi/siwx91x/siwx91x_wifi.c:1-170](), [drivers/wifi/siwx91x/siwx91x_wifi_ps.c:42-98](), [soc/silabs/silabs_siwx91x/siwg917/siwx91x_nwp.c:88-94]()

## uDMA Driver Implementation

The SiWx91x uDMA driver supports both standard single-block transfers and Scatter-Gather (SG) transfers.

**Scatter-Gather Logic**
The driver uses a pool of descriptors to manage multi-block transfers. If the number of blocks exceeds 1, the driver switches to SG mode:

[drivers/dma/dma_silabs_siwx91x_udma.c:229-245]()
```c
static uint32_t siwx91x_udma_count_hw_desc(const struct dma_config *dma_cfg)
{
    // Calculates total hardware descriptors needed based on max transfer count (1024)
}
```

The transfer type is set to `UDMA_MODE_PER_ALT_SCATTER_GATHER` for intermediate blocks and `UDMA_MODE_BASIC` or `UDMA_MODE_AUTO` for the final block.

Sources: [drivers/dma/dma_silabs_siwx91x_udma.c:1-245]()

## Firmware Upgrades (FOTA)

The SiWx91x supports firmware upgrades through the NWP. A shell command `silabs fota <URL>` is available to download and flash images over HTTP/HTTPS.

**FOTA Process**
1. **URL Parsing**: Parses the provided URL into host, path, and port [soc/silabs/silabs_siwx91x/siwg917/siwx91x_fota_shell.c:58-117]().
2. **HTTP Connection**: Establishes a socket connection, optionally using TLS [soc/silabs/silabs_siwx91x/siwg917/siwx91x_fota_shell.c:119-165]().
3. **Chunked Download**: Downloads the image in chunks using HTTP Range headers [soc/silabs/silabs_siwx91x/siwg917/siwx91x_fota_shell.c:198-234]().
4. **NWP Loading**: Sends chunks to the NWP via `sl_si91x_fwup_load()` [soc/silabs/silabs_siwx91x/siwg917/siwx91x_fota_shell.c:236-284]().

Sources: [soc/silabs/silabs_siwx91x/siwg917/siwx91x_fota_shell.c:1-284](), [soc/silabs/silabs_siwx91x/Kconfig:80-119]()

---

# Page: Nordic UICR Generation

# Nordic UICR Generation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [arch/xtensa/Kconfig](arch/xtensa/Kconfig)
- [arch/xtensa/core/CMakeLists.txt](arch/xtensa/core/CMakeLists.txt)
- [arch/xtensa/core/fatal.c](arch/xtensa/core/fatal.c)
- [arch/xtensa/core/gen_zsr.py](arch/xtensa/core/gen_zsr.py)
- [arch/xtensa/core/mpu/mpu_core.c](arch/xtensa/core/mpu/mpu_core.c)
- [arch/xtensa/core/mpu/mpu_regions.c](arch/xtensa/core/mpu/mpu_regions.c)
- [arch/xtensa/core/vector_handlers.c](arch/xtensa/core/vector_handlers.c)
- [arch/xtensa/core/xtensa_asm2_util.S](arch/xtensa/core/xtensa_asm2_util.S)
- [arch/xtensa/core/xtensa_backtrace.c](arch/xtensa/core/xtensa_backtrace.c)
- [arch/xtensa/include/xtensa_exc.h](arch/xtensa/include/xtensa_exc.h)
- [boards/ezurio/bl54l15_dvk/doc/bl54l15_dvk.rst](boards/ezurio/bl54l15_dvk/doc/bl54l15_dvk.rst)
- [boards/native/nrf_bsim/nrf54lm20bsim_nrf54lm20a_cpuapp.dts](boards/native/nrf_bsim/nrf54lm20bsim_nrf54lm20a_cpuapp.dts)
- [boards/nordic/nrf21540dk/doc/index.rst](boards/nordic/nrf21540dk/doc/index.rst)
- [boards/nordic/nrf51dk/doc/index.rst](boards/nordic/nrf51dk/doc/index.rst)
- [boards/nordic/nrf51dongle/doc/index.rst](boards/nordic/nrf51dongle/doc/index.rst)
- [boards/nordic/nrf52833dk/doc/index.rst](boards/nordic/nrf52833dk/doc/index.rst)
- [boards/nordic/nrf52840dk/doc/index.rst](boards/nordic/nrf52840dk/doc/index.rst)
- [boards/nordic/nrf52840dongle/doc/index.rst](boards/nordic/nrf52840dongle/doc/index.rst)
- [boards/nordic/nrf52dk/doc/index.rst](boards/nordic/nrf52dk/doc/index.rst)
- [boards/nordic/nrf5340dk/doc/index.rst](boards/nordic/nrf5340dk/doc/index.rst)
- [boards/nordic/nrf54h20dk/doc/index.rst](boards/nordic/nrf54h20dk/doc/index.rst)
- [boards/nordic/nrf54l15dk/Kconfig](boards/nordic/nrf54l15dk/Kconfig)
- [boards/nordic/nrf54l15dk/doc/index.rst](boards/nordic/nrf54l15dk/doc/index.rst)
- [boards/nordic/nrf54lm20dk/Kconfig](boards/nordic/nrf54lm20dk/Kconfig)
- [boards/nordic/nrf54lm20dk/doc/index.rst](boards/nordic/nrf54lm20dk/doc/index.rst)
- [boards/nordic/nrf54lm20dk/nrf54lm20_a_b_cpuapp_common.dtsi](boards/nordic/nrf54lm20dk/nrf54lm20_a_b_cpuapp_common.dtsi)
- [boards/nordic/nrf54lm20dk/nrf54lm20_a_b_cpuflpr_common.dtsi](boards/nordic/nrf54lm20dk/nrf54lm20_a_b_cpuflpr_common.dtsi)
- [boards/nordic/nrf54lm20dk/nrf54lm20dk_common.dtsi](boards/nordic/nrf54lm20dk/nrf54lm20dk_common.dtsi)
- [boards/nordic/nrf54lm20dk/nrf54lm20dk_nrf54lm20_a_b-pinctrl.dtsi](boards/nordic/nrf54lm20dk/nrf54lm20dk_nrf54lm20_a_b-pinctrl.dtsi)
- [boards/nordic/nrf54lm20dk/nrf54lm20dk_nrf54lm20a_cpuapp.dts](boards/nordic/nrf54lm20dk/nrf54lm20dk_nrf54lm20a_cpuapp.dts)
- [boards/nordic/nrf54lm20dk/nrf54lm20dk_nrf54lm20a_cpuapp.yaml](boards/nordic/nrf54lm20dk/nrf54lm20dk_nrf54lm20a_cpuapp.yaml)
- [boards/nordic/nrf54lm20dk/nrf54lm20dk_nrf54lm20a_cpuapp_ns.dts](boards/nordic/nrf54lm20dk/nrf54lm20dk_nrf54lm20a_cpuapp_ns.dts)
- [boards/nordic/nrf54lm20dk/nrf54lm20dk_nrf54lm20a_cpuapp_ns.yaml](boards/nordic/nrf54lm20dk/nrf54lm20dk_nrf54lm20a_cpuapp_ns.yaml)
- [boards/nordic/nrf54lm20dk/nrf54lm20dk_nrf54lm20a_cpuflpr.dts](boards/nordic/nrf54lm20dk/nrf54lm20dk_nrf54lm20a_cpuflpr.dts)
- [boards/nordic/nrf54lm20dk/nrf54lm20dk_nrf54lm20b_cpuapp.dts](boards/nordic/nrf54lm20dk/nrf54lm20dk_nrf54lm20b_cpuapp.dts)
- [boards/nordic/nrf54lm20dk/nrf54lm20dk_nrf54lm20b_cpuflpr.dts](boards/nordic/nrf54lm20dk/nrf54lm20dk_nrf54lm20b_cpuflpr.dts)
- [boards/nordic/nrf7120dk/doc/index.rst](boards/nordic/nrf7120dk/doc/index.rst)
- [boards/nordic/nrf7120dk/nrf7120dk_nrf7120_cpuapp_ns.dts](boards/nordic/nrf7120dk/nrf7120dk_nrf7120_cpuapp_ns.dts)
- [boards/nordic/nrf7120dk/nrf7120dk_nrf7120_cpuflpr.dts](boards/nordic/nrf7120dk/nrf7120dk_nrf7120_cpuflpr.dts)
- [boards/u-blox/ubx_evknorab2/Kconfig](boards/u-blox/ubx_evknorab2/Kconfig)
- [boards/u-blox/ubx_evknorab2/Kconfig.defconfig](boards/u-blox/ubx_evknorab2/Kconfig.defconfig)
- [boards/u-blox/ubx_evknorab2/Kconfig.ubx_evknorab2](boards/u-blox/ubx_evknorab2/Kconfig.ubx_evknorab2)
- [boards/u-blox/ubx_evknorab2/board.yml](boards/u-blox/ubx_evknorab2/board.yml)
- [boards/u-blox/ubx_evknorab2/doc/index.rst](boards/u-blox/ubx_evknorab2/doc/index.rst)
- [boards/u-blox/ubx_evknorab2/nrf54l_05_10_15_cpuapp_common.dtsi](boards/u-blox/ubx_evknorab2/nrf54l_05_10_15_cpuapp_common.dtsi)
- [boards/u-blox/ubx_evknorab2/support/nrf54l_05_10_15_cpuflpr.JLinkScript](boards/u-blox/ubx_evknorab2/support/nrf54l_05_10_15_cpuflpr.JLinkScript)
- [boards/u-blox/ubx_evknorab2/ubx_evknorab2_common.dtsi](boards/u-blox/ubx_evknorab2/ubx_evknorab2_common.dtsi)
- [boards/u-blox/ubx_evknorab2/ubx_evknorab2_nrf54l05_cpuapp.dts](boards/u-blox/ubx_evknorab2/ubx_evknorab2_nrf54l05_cpuapp.dts)
- [boards/u-blox/ubx_evknorab2/ubx_evknorab2_nrf54l05_cpuapp.yaml](boards/u-blox/ubx_evknorab2/ubx_evknorab2_nrf54l05_cpuapp.yaml)
- [doc/kernel/services/smp/smp.rst](doc/kernel/services/smp/smp.rst)
- [doc/releases/migration-guide-4.5.rst](doc/releases/migration-guide-4.5.rst)
- [doc/releases/release-notes-4.5.rst](doc/releases/release-notes-4.5.rst)
- [doc/services/connectivity/networking/net_config_guide.rst](doc/services/connectivity/networking/net_config_guide.rst)
- [drivers/audio/Kconfig.dmic_infineon](drivers/audio/Kconfig.dmic_infineon)
- [drivers/audio/dmic_ambiq_pdm.c](drivers/audio/dmic_ambiq_pdm.c)
- [drivers/audio/dmic_infineon.c](drivers/audio/dmic_infineon.c)
- [drivers/audio/dmic_mcux.c](drivers/audio/dmic_mcux.c)
- [drivers/audio/dmic_nrfx_pdm.c](drivers/audio/dmic_nrfx_pdm.c)
- [drivers/audio/dmic_nxp_micfil.c](drivers/audio/dmic_nxp_micfil.c)
- [drivers/misc/nordic_vpr_launcher/nordic_vpr_launcher.c](drivers/misc/nordic_vpr_launcher/nordic_vpr_launcher.c)
- [drivers/mspi/mspi_dw.c](drivers/mspi/mspi_dw.c)
- [drivers/mspi/mspi_dw.h](drivers/mspi/mspi_dw.h)
- [drivers/video/ov767x.c](drivers/video/ov767x.c)
- [dts/arm/nordic/nrf54lm20_a_b_cpuapp.dtsi](dts/arm/nordic/nrf54lm20_a_b_cpuapp.dtsi)
- [dts/arm/nordic/nrf54lm20a_cpuapp.dtsi](dts/arm/nordic/nrf54lm20a_cpuapp.dtsi)
- [dts/arm/nordic/nrf7120_enga_cpuapp.dtsi](dts/arm/nordic/nrf7120_enga_cpuapp.dtsi)
- [dts/bindings/i2c/nordic,nrf-twi-common.yaml](dts/bindings/i2c/nordic,nrf-twi-common.yaml)
- [dts/bindings/mspi/snps,designware-ssi.yaml](dts/bindings/mspi/snps,designware-ssi.yaml)
- [dts/bindings/riscv/nordic,nrf-vpr-coprocessor.yaml](dts/bindings/riscv/nordic,nrf-vpr-coprocessor.yaml)
- [dts/bindings/usb/nordic,nrf-usbhs-wrapper.yaml](dts/bindings/usb/nordic,nrf-usbhs-wrapper.yaml)
- [dts/bindings/video/ovti,ov7670.yaml](dts/bindings/video/ovti,ov7670.yaml)
- [dts/bindings/video/ovti,ov7675.yaml](dts/bindings/video/ovti,ov7675.yaml)
- [dts/riscv/nordic/nrf54lm20_a_b_cpuflpr.dtsi](dts/riscv/nordic/nrf54lm20_a_b_cpuflpr.dtsi)
- [dts/riscv/nordic/nrf7120_enga_cpuflpr.dtsi](dts/riscv/nordic/nrf7120_enga_cpuflpr.dtsi)
- [dts/vendor/nordic/nrf54l10_cpuapp_ns_partition.dtsi](dts/vendor/nordic/nrf54l10_cpuapp_ns_partition.dtsi)
- [dts/vendor/nordic/nrf54l15_cpuapp_ns_partition.dtsi](dts/vendor/nordic/nrf54l15_cpuapp_ns_partition.dtsi)
- [dts/vendor/nordic/nrf54l_05_10_15.dtsi](dts/vendor/nordic/nrf54l_05_10_15.dtsi)
- [dts/vendor/nordic/nrf54lm20_a_b.dtsi](dts/vendor/nordic/nrf54lm20_a_b.dtsi)
- [dts/vendor/nordic/nrf54lm20_a_b_cpuapp_ns_partition.dtsi](dts/vendor/nordic/nrf54lm20_a_b_cpuapp_ns_partition.dtsi)
- [dts/vendor/nordic/nrf54lm20_a_b_cpuflpr.dtsi](dts/vendor/nordic/nrf54lm20_a_b_cpuflpr.dtsi)
- [dts/vendor/nordic/nrf54lm20a.dtsi](dts/vendor/nordic/nrf54lm20a.dtsi)
- [dts/vendor/nordic/nrf54lm20a_cpuapp_ns_partition.dtsi](dts/vendor/nordic/nrf54lm20a_cpuapp_ns_partition.dtsi)
- [dts/vendor/nordic/nrf54lm20a_cpuapp_partition.dtsi](dts/vendor/nordic/nrf54lm20a_cpuapp_partition.dtsi)
- [dts/vendor/nordic/nrf7120_cpuapp_ns_partition.dtsi](dts/vendor/nordic/nrf7120_cpuapp_ns_partition.dtsi)
- [dts/vendor/nordic/nrf7120_cpuapp_partition.dtsi](dts/vendor/nordic/nrf7120_cpuapp_partition.dtsi)
- [dts/vendor/nordic/nrf7120_enga.dtsi](dts/vendor/nordic/nrf7120_enga.dtsi)
- [include/zephyr/arch/xtensa/atomic_xtensa.h](include/zephyr/arch/xtensa/atomic_xtensa.h)
- [include/zephyr/arch/xtensa/mpu.h](include/zephyr/arch/xtensa/mpu.h)
- [include/zephyr/audio/dmic.h](include/zephyr/audio/dmic.h)
- [kernel/usage.c](kernel/usage.c)
- [modules/hal_nordic/nrfx/CMakeLists.txt](modules/hal_nordic/nrfx/CMakeLists.txt)
- [soc/cdns/sample_controller32/include/xtensa-sample-controller32.ld](soc/cdns/sample_controller32/include/xtensa-sample-controller32.ld)
- [soc/cdns/sample_controller32/mpu.c](soc/cdns/sample_controller32/mpu.c)
- [soc/nordic/common/gppi_init.c](soc/nordic/common/gppi_init.c)
- [soc/nordic/common/nrfx_gppi_sd2ppi_global.c](soc/nordic/common/nrfx_gppi_sd2ppi_global.c)
- [soc/nordic/common/nrfx_gppi_sd2ppi_global.h](soc/nordic/common/nrfx_gppi_sd2ppi_global.h)
- [soc/nordic/nrf54l/Kconfig](soc/nordic/nrf54l/Kconfig)
- [soc/nordic/nrf54l/Kconfig.defconfig.nrf54lm20_a_b_cpuapp](soc/nordic/nrf54l/Kconfig.defconfig.nrf54lm20_a_b_cpuapp)
- [soc/nordic/nrf54l/Kconfig.defconfig.nrf54lm20_a_b_cpuflpr](soc/nordic/nrf54l/Kconfig.defconfig.nrf54lm20_a_b_cpuflpr)
- [soc/nordic/nrf54l/Kconfig.soc](soc/nordic/nrf54l/Kconfig.soc)
- [soc/nordic/nrf54l/Kconfig.sysbuild](soc/nordic/nrf54l/Kconfig.sysbuild)
- [soc/nordic/soc.yml](soc/nordic/soc.yml)

</details>



## Purpose and Scope

This document describes the UICR (User Information Configuration Registers) generation system for Nordic Semiconductor SoCs. The system produces binary configuration artifacts that program non-volatile configuration registers controlling security features, memory protection, peripheral settings, and boot behavior. While originally focused on Haltium-based SoCs (nRF54H and nRF92), the system has been unified to support broader Nordic series including nRF54L and nRF71.

For information about the build system infrastructure that orchestrates UICR generation, see [CMake Build System](#2.1).

## Overview

UICR (User Information Configuration Registers) are non-volatile configuration registers in Nordic SoCs that control fundamental device behavior including:

- **Access Port Protection (APPROTECT)**: Debug interface access control for application core, radio core, and CoreSight subsystem.
- **Memory Protection**: Protected memory regions and erase protection.
- **Boot Configuration**: Watchdog timer startup, secondary firmware location, and processor selection.
- **Secure Storage**: PSA crypto storage partition configuration.
- **Peripheral Configuration (PERIPHCONF)**: Static peripheral ownership and IPC channel mappings.

The UICR generation system reads configuration from Kconfig and devicetree, then generates Intel HEX files containing UICR and PERIPHCONF data that are merged with application firmware during flashing.

## Build Architecture

### Sysbuild Integration

The Nordic sysbuild Kconfig option `SB_CONFIG_NRF_HALTIUM_GENERATE_UICR` has been renamed to `SB_CONFIG_NRF_GENERATE_UICR` to reflect broader SoC support [doc/releases/migration-guide-4.5.rst:75-77]().

```mermaid
graph TB
    subgraph "Sysbuild Orchestration"
        SYSBUILD["sysbuild"]
        CPUAPP["cpuapp image"]
        CPURAD["cpurad image"]
        UICR["gen_uicr image"]
    end
    
    subgraph "Configuration Sources"
        KCONFIG_UICR["gen_uicr/.config<br/>UICR options"]
        DTS_UICR["gen_uicr/zephyr.dts<br/>Partition layout"]
        KCONFIG_CPUAPP["cpuapp/.config<br/>CONFIG_KERNEL_BIN_NAME"]
        KCONFIG_CPURAD["cpurad/.config<br/>CONFIG_IS_IRONSIDE_SE_SECONDARY_IMAGE"]
    end
    
    subgraph "Input Artifacts"
        CPUAPP_ELF["cpuapp/zephyr.elf<br/>Primary firmware"]
        CPURAD_ELF["cpurad/zephyr.elf<br/>Secondary firmware"]
    end
    
    subgraph "gen_uicr CMake Processing"
        PARSE_KCONFIG["parse_kconfig_value()<br/>Read .config files"]
        COMPUTE_ADDR["compute_partition_address_and_size()<br/>Extract DT partitions"]
        BUILD_ARGS["Construct gen-uicr arguments<br/>--lock, --approtect, etc."]
    end
    
    subgraph "UICR Generation Tool"
        IRONSIDE["ironside/__main__.py gen-uicr<br/>Nordic HAL tool"]
    end
    
    subgraph "Output Artifacts"
        MERGED["zephyr.hex<br/>UICR + app merged"]
        UICR_HEX["uicr.hex<br/>UICR registers only"]
        PERIPHCONF_HEX["periphconf.hex<br/>Primary PERIPHCONF"]
        SECONDARY_PERIPHCONF["secondary_periphconf.hex<br/>Secondary PERIPHCONF"]
    end
    
    SYSBUILD --> CPUAPP
    SYSBUILD --> CPURAD
    SYSBUILD --> UICR
    
    UICR --> KCONFIG_UICR
    UICR --> DTS_UICR
    
    CPUAPP --> KCONFIG_CPUAPP
    CPUAPP --> CPUAPP_ELF
    
    CPURAD --> KCONFIG_CPURAD
    CPURAD --> CPURAD_ELF
    
    KCONFIG_UICR --> PARSE_KCONFIG
    DTS_UICR --> COMPUTE_ADDR
    KCONFIG_CPUAPP --> PARSE_KCONFIG
    KCONFIG_CPURAD --> PARSE_KCONFIG
    
    PARSE_KCONFIG --> BUILD_ARGS
    COMPUTE_ADDR --> BUILD_ARGS
    
    BUILD_ARGS --> IRONSIDE
    CPUAPP_ELF --> IRONSIDE
    CPURAD_ELF --> IRONSIDE
    
    IRONSIDE --> MERGED
    IRONSIDE --> UICR_HEX
    IRONSIDE --> PERIPHCONF_HEX
    IRONSIDE --> SECONDARY_PERIPHCONF
```

**Diagram: UICR Generation Build Flow**

Sources: [doc/releases/migration-guide-4.5.rst:75-77](), [doc/releases/release-notes-4.5.rst:111-112]()

### Image Type and Dependencies

The gen_uicr image uses `CONFIG_IS_GEN_UICR_IMAGE` to enable its configuration menu and scans sibling build directories to locate firmware ELF files for PERIPHCONF extraction.

```mermaid
graph LR
    subgraph "Image Identification"
        IS_GEN_UICR["CONFIG_IS_GEN_UICR_IMAGE=y<br/>Marks UICR generator"]
        IS_SECONDARY["CONFIG_IS_IRONSIDE_SE_SECONDARY_IMAGE<br/>Marks secondary firmware"]
    end
    
    subgraph "Sibling Discovery"
        SCAN_DIRS["Scan SYSBUILD_DIR/*<br/>Find sibling images"]
        CHECK_DTS["Check zephyr.dts existence<br/>Exclude gen_uicr itself"]
        READ_CONFIG["Read CONFIG_KERNEL_BIN_NAME<br/>from .config"]
        CHECK_SECONDARY["Read IS_SECONDARY<br/>Classify ELF"]
    end
    
    subgraph "ELF Classification"
        PRIMARY_ELFS["periphconf_elfs<br/>Primary firmware list"]
        SECONDARY_ELFS["secondary_periphconf_elfs<br/>Secondary firmware list"]
    end
    
    IS_GEN_UICR --> SCAN_DIRS
    SCAN_DIRS --> CHECK_DTS
    CHECK_DTS --> READ_CONFIG
    READ_CONFIG --> CHECK_SECONDARY
    
    CHECK_SECONDARY -->|"IS_SECONDARY=y"| SECONDARY_ELFS
    CHECK_SECONDARY -->|"IS_SECONDARY!=y"| PRIMARY_ELFS
    
    IS_SECONDARY -.->|"Set by sysbuild"| CHECK_SECONDARY
```

**Diagram: Image Classification and ELF Discovery**

## Configuration System

### Kconfig Options

The UICR generation system provides extensive Kconfig options organized by functional area. Note that internal Nordic SoC platform Kconfig symbols `NRF_PLATFORM_HALTIUM` and `NRF_PLATFORM_LUMOS` are deprecated in favor of explicit `SOC_SERIES_NRF54H`, `SOC_SERIES_NRF92`, `SOC_SERIES_NRF54L`, and `SOC_SERIES_NRF71` checks [doc/releases/migration-guide-4.5.rst:56-61]().

| Configuration Area | Kconfig Symbol | Description |
|-------------------|---------------|-------------|
| **Security Locking** | `CONFIG_GEN_UICR_LOCK` | Locks entire NVR0 page (UICR+BICR), requires ERASEALL to modify |
| | `CONFIG_GEN_UICR_ERASEPROTECT` | Blocks ERASEALL operations |
| **Access Protection** | `CONFIG_GEN_UICR_APPROTECT_APPLICATION_PROTECTED` | Disables debug access to application domain processor |
| | `CONFIG_GEN_UICR_APPROTECT_RADIOCORE_PROTECTED` | Disables debug access to radio core processor |
| | `CONFIG_GEN_UICR_APPROTECT_CORESIGHT_PROTECTED` | Disables CoreSight subsystem trace features |
| **Memory Protection** | `CONFIG_GEN_UICR_PROTECTEDMEM` | Configures protected memory region |
| **Secure Storage** | `CONFIG_GEN_UICR_SECURESTORAGE` | Configures PSA secure storage partitions |
| **Watchdog** | `CONFIG_GEN_UICR_WDTSTART` | Auto-starts watchdog before application boot |
| **PERIPHCONF** | `CONFIG_GEN_UICR_GENERATE_PERIPHCONF` | Generates peripheral configuration from ELF files |

Sources: [doc/releases/migration-guide-4.5.rst:56-77](), [doc/releases/release-notes-4.5.rst:108-112]()

### Devicetree Partitions

The UICR generator extracts partition addresses and sizes from devicetree. Modern Nordic SoCs like the nRF7120 and nRF54L series explicitly define `uicr` and `ficr` nodes in their device tree files [dts/vendor/nordic/nrf7120_enga.dtsi:134-150](), [dts/vendor/nordic/nrf54lm20_a_b.dtsi:94-110]().

```mermaid
graph TB
    subgraph "Required Partitions"
        UICR_NODE["uicr nodelabel<br/>UICR base address"]
    end
    
    subgraph "Secure Storage Partitions"
        SECURE_STORAGE["secure_storage_partition<br/>4KB aligned address/size"]
        CPUAPP_CRYPTO["cpuapp_crypto_partition<br/>Optional, 1KB aligned"]
        CPURAD_CRYPTO["cpurad_crypto_partition<br/>Optional, 1KB aligned"]
    end
    
    subgraph "PERIPHCONF Partitions"
        PERIPHCONF["periphconf_partition<br/>Primary firmware config"]
        SECONDARY_PERIPHCONF["secondary_periphconf_partition<br/>Secondary firmware config"]
    end
    
    subgraph "Secondary Firmware Partition"
        SECONDARY["secondary_partition<br/>Secondary firmware location"]
    end
    
    subgraph "CMake Functions"
        DT_NODELABEL["dt_nodelabel()"]
        DT_REG_ADDR["dt_reg_addr()"]
        DT_REG_SIZE["dt_reg_size()"]
        COMPUTE_ADDR["compute_partition_address_and_size()"]
        COMPUTE_OPTIONAL["compute_optional_partition_address_and_size()"]
    end
    
    UICR_NODE --> DT_NODELABEL
    SECURE_STORAGE --> COMPUTE_ADDR
    PERIPHCONF --> COMPUTE_ADDR
    SECONDARY --> COMPUTE_ADDR
    
    CPUAPP_CRYPTO --> COMPUTE_OPTIONAL
    CPURAD_CRYPTO --> COMPUTE_OPTIONAL
    SECONDARY_PERIPHCONF --> COMPUTE_OPTIONAL
    
    DT_NODELABEL --> DT_REG_ADDR
    COMPUTE_ADDR --> DT_REG_ADDR
    COMPUTE_ADDR --> DT_REG_SIZE
    COMPUTE_OPTIONAL --> DT_REG_ADDR
    COMPUTE_OPTIONAL --> DT_REG_SIZE
```

**Diagram: Devicetree Partition Structure**

Sources: [dts/vendor/nordic/nrf7120_enga.dtsi:143-149](), [dts/vendor/nordic/nrf54lm20_a_b.dtsi:103-109]()

## Implementation Details

### Secondary Firmware Support

Secondary firmware support includes specialized configuration for boot triggers. The trigger configuration can encode a bitmask of reset sources, such as Watchdog (WDT) or CPU Lockup, that trigger secondary firmware boot.

The Nordic SoC headers `<haltium_power.h>` and `<haltium_pm_s2ram.h>` have been renamed to `<soc_power.h>` and `<soc_pm_s2ram.h>` respectively, affecting how power-related triggers are handled in code [doc/releases/migration-guide-4.5.rst:79-81]().

### ELF File Discovery

The UICR generator scans the sysbuild directory for sibling images, reading their `.config` files to determine kernel binary names and secondary firmware status. This process classifies ELFs into primary or secondary firmware lists to guide the `ironside` tool in PERIPHCONF extraction.

### Multi-Core Considerations

On multi-core SoCs (e.g., nRF54L or nRF7120), the `cpuapp` (ARM Cortex-M33) and `cpuflpr` (Nordic VPR RISC-V) cores may have different memory and peripheral requirements. UICR generation ensures that static ownership of peripherals is correctly assigned to the appropriate domain at boot [dts/vendor/nordic/nrf7120_enga.dtsi:21-44](), [dts/vendor/nordic/nrf54lm20_a_b.dtsi:26-49]().

## Generated Artifacts

### Output File Structure

The generation process produces several key artifacts:

| File | Description | Usage |
|------|-------------|-------|
| `zephyr.hex` | Merged application + UICR + PERIPHCONF | Primary flashing artifact. |
| `uicr.hex` | UICR registers only | Standalone UICR programming. |
| `periphconf.hex` | Primary PERIPHCONF partition | Peripheral configuration for primary firmware. |
| `secondary_periphconf.hex` | Secondary PERIPHCONF partition | Peripheral configuration for secondary firmware. |

### Build Target

The build system defines a target that depends on all output artifacts, ensuring UICR generation completes before the build finishes. This ensures that when a user runs `west flash`, the merged hex file containing the latest UICR settings is used.

Sources: [doc/releases/migration-guide-4.5.rst:75-77](), [modules/hal_nordic/nrfx/CMakeLists.txt:44-78]()

---

# Page: Device Driver Framework

# Device Driver Framework

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [arch/arm/core/cortex_m/cpu_idle.c](arch/arm/core/cortex_m/cpu_idle.c)
- [arch/arm/core/cortex_m/vector_table.h](arch/arm/core/cortex_m/vector_table.h)
- [arch/common/include/gen_offset.h](arch/common/include/gen_offset.h)
- [cmake/modules/unittest.cmake](cmake/modules/unittest.cmake)
- [doc/kernel/services/interrupts.rst](doc/kernel/services/interrupts.rst)
- [doc/services/pm/system.rst](doc/services/pm/system.rst)
- [doc/zephyr.doxyfile.in](doc/zephyr.doxyfile.in)
- [drivers/gpio/gpio_handlers.c](drivers/gpio/gpio_handlers.c)
- [drivers/i2c/CMakeLists.txt](drivers/i2c/CMakeLists.txt)
- [drivers/i2c/Kconfig](drivers/i2c/Kconfig)
- [drivers/i2c/Kconfig.ameba](drivers/i2c/Kconfig.ameba)
- [drivers/i2c/Kconfig.bcm2711](drivers/i2c/Kconfig.bcm2711)
- [drivers/i2c/i2c_ameba.c](drivers/i2c/i2c_ameba.c)
- [drivers/i2c/i2c_bcm2711.c](drivers/i2c/i2c_bcm2711.c)
- [drivers/i2c/i2c_common.c](drivers/i2c/i2c_common.c)
- [dts/bindings/i2c/brcm,bcm2711-i2c.yaml](dts/bindings/i2c/brcm,bcm2711-i2c.yaml)
- [include/zephyr/arch/arm/cortex_m/exception.h](include/zephyr/arch/arm/cortex_m/exception.h)
- [include/zephyr/arch/arm/irq.h](include/zephyr/arch/arm/irq.h)
- [include/zephyr/bluetooth/buf.h](include/zephyr/bluetooth/buf.h)
- [include/zephyr/drivers/dma.h](include/zephyr/drivers/dma.h)
- [include/zephyr/drivers/dma/sf32lb.h](include/zephyr/drivers/dma/sf32lb.h)
- [include/zephyr/drivers/gpio.h](include/zephyr/drivers/gpio.h)
- [include/zephyr/drivers/i2c.h](include/zephyr/drivers/i2c.h)
- [include/zephyr/drivers/sensor.h](include/zephyr/drivers/sensor.h)
- [include/zephyr/kernel.h](include/zephyr/kernel.h)
- [include/zephyr/pm/device.h](include/zephyr/pm/device.h)
- [include/zephyr/pm/device_runtime.h](include/zephyr/pm/device_runtime.h)
- [include/zephyr/pm/pm.h](include/zephyr/pm/pm.h)
- [include/zephyr/pm/policy.h](include/zephyr/pm/policy.h)
- [include/zephyr/toolchain.h](include/zephyr/toolchain.h)
- [include/zephyr/toolchain/llvm.h](include/zephyr/toolchain/llvm.h)
- [lib/heap/CMakeLists.txt](lib/heap/CMakeLists.txt)
- [lib/heap/Kconfig](lib/heap/Kconfig)
- [lib/heap/heap.c](lib/heap/heap.c)
- [lib/heap/heap.h](lib/heap/heap.h)
- [lib/heap/heap_constants.c](lib/heap/heap_constants.c)
- [lib/heap/heap_info.c](lib/heap/heap_info.c)
- [lib/heap/heap_validate.c](lib/heap/heap_validate.c)
- [lib/libc/common/source/stdlib/malloc.c](lib/libc/common/source/stdlib/malloc.c)
- [lib/libc/newlib/libc-hooks.c](lib/libc/newlib/libc-hooks.c)
- [samples/basic/sys_heap/sample.yaml](samples/basic/sys_heap/sample.yaml)
- [soc/nxp/kinetis/ke1xz/Kconfig](soc/nxp/kinetis/ke1xz/Kconfig)
- [soc/nxp/mcx/mcxa/Kconfig](soc/nxp/mcx/mcxa/Kconfig)
- [soc/nxp/mcx/mcxc/Kconfig](soc/nxp/mcx/mcxc/Kconfig)
- [soc/nxp/mcx/mcxn/Kconfig](soc/nxp/mcx/mcxn/Kconfig)
- [subsys/pm/Kconfig](subsys/pm/Kconfig)
- [subsys/pm/device_runtime.c](subsys/pm/device_runtime.c)
- [subsys/pm/pm.c](subsys/pm/pm.c)
- [subsys/pm/policy/policy_events.c](subsys/pm/policy/policy_events.c)
- [tests/cmake/constants_library/CMakeLists.txt](tests/cmake/constants_library/CMakeLists.txt)
- [tests/cmake/constants_library/prj.conf](tests/cmake/constants_library/prj.conf)
- [tests/cmake/constants_library/src/constants_a.c](tests/cmake/constants_library/src/constants_a.c)
- [tests/cmake/constants_library/src/constants_b.c](tests/cmake/constants_library/src/constants_b.c)
- [tests/cmake/constants_library/src/constants_c.c](tests/cmake/constants_library/src/constants_c.c)
- [tests/cmake/constants_library/src/constants_d.c](tests/cmake/constants_library/src/constants_d.c)
- [tests/cmake/constants_library/src/main.c](tests/cmake/constants_library/src/main.c)
- [tests/cmake/constants_library/testcase.yaml](tests/cmake/constants_library/testcase.yaml)
- [tests/lib/heap/testcase.yaml](tests/lib/heap/testcase.yaml)
- [tests/lib/heap_align/src/main.c](tests/lib/heap_align/src/main.c)
- [tests/lib/heap_align/testcase.yaml](tests/lib/heap_align/testcase.yaml)
- [tests/lib/heap_min/testcase.yaml](tests/lib/heap_min/testcase.yaml)
- [tests/subsys/pm/power_mgmt/Kconfig](tests/subsys/pm/power_mgmt/Kconfig)
- [tests/subsys/pm/power_mgmt/src/main.c](tests/subsys/pm/power_mgmt/src/main.c)

</details>



## Purpose and Scope

This page documents the core driver infrastructure in Zephyr RTOS, including the device registration system, driver API patterns, and integration with subsystems like clock control, power management, and DMA. The framework provides a standardized mechanism for hardware abstraction across diverse SoCs and peripherals.

For information about specific peripheral driver implementations (UART, I2C, SPI, ADC, etc.), see [Peripheral Drivers](#6). For clock tree management and PLL configuration, see [Clock Control Subsystem](#5.2). For device runtime power management, see [Power Management Integration](#5.3). For DMA channel allocation and scatter-gather transfers, see [DMA and Interrupt Handling](#5.4).

---

## Core Driver Architecture

The Zephyr driver framework is built on a hierarchical device model where each driver instance is represented by a `struct device` containing configuration data (`dev->config`), runtime data (`dev->data`), and an API structure (`dev->api`). Drivers are registered at compile-time using the `DEVICE_DEFINE` macro, which specifies initialization priority, dependencies, and lifecycle callbacks.

### Device Registration and Initialization

Drivers are instantiated through device tree (DTS) nodes with compatible strings (e.g., `st,stm32-i2c`, `bflb,bl602-i2c`). The build system generates device instances with the following lifecycle:

1.  **Configuration Phase**: Device tree bindings validate properties and generate compile-time constants.
2.  **Initialization**: `DEVICE_DEFINE` macro registers the device with specified priority level.
3.  **Runtime**: Driver callbacks handle open/close/control operations.

The initialization priority for drivers like I2C is typically set via Kconfig symbols such as `CONFIG_I2C_INIT_PRIORITY`, which defaults to `KERNEL_INIT_PRIORITY_DEVICE` [drivers/i2c/Kconfig:206-210]().

Sources: [drivers/i2c/Kconfig:206-210](), [include/zephyr/kernel.h:1-45]()

### Device API Pattern

Drivers expose functionality through API structures containing function pointers. For example, the I2C driver implements `struct i2c_driver_api` with callbacks like `configure`, `transfer`, and optionally `recover_bus`. The application calls generic driver functions (e.g., `i2c_transfer()`) which dispatch to the driver-specific implementation via the API structure.

This pattern enables:
*   **Polymorphism**: Multiple driver implementations for the same interface (e.g., STM32 vs. NXP I2C).
*   **Compile-time selection**: Only linked drivers are included in the binary.
*   **Asynchronous Support**: Some APIs like I2C support RTIO-based asynchronous operations [drivers/i2c/Kconfig:102-109]().

Sources: [drivers/i2c/Kconfig:102-109](), [include/zephyr/drivers/i2c.h:1-50]()

---

## Driver Lifecycle and State Management

### Initialization Priority System

Zephyr uses a multi-level initialization system to ensure dependencies are satisfied:

| Priority Level | Purpose | Examples |
| :--- | :--- | :--- |
| `PRE_KERNEL_1` | Core kernel infrastructure | MMU, interrupt controller, clock control |
| `PRE_KERNEL_2` | Essential peripherals | UART for logging, timer for scheduling |
| `POST_KERNEL` | General-purpose drivers | GPIO, I2C, SPI |
| `APPLICATION` | User-level code | Application tasks, services |

Drivers within the same level are ordered by a numeric priority. For instance, I2C drivers use `CONFIG_I2C_INIT_PRIORITY` [drivers/i2c/Kconfig:206-210]().

### Device State Transitions

The framework tracks the readiness of a device. The `device_is_ready()` function checks if a device has completed initialization before use. This is critical for preventing race conditions where a thread (e.g., a `K_COOP_THREAD` or `K_PREEMPT_THREAD` [include/zephyr/kernel.h:91-95]()) attempts to use a peripheral before its driver is fully up.

Sources: [drivers/i2c/Kconfig:206-210](), [include/zephyr/kernel.h:91-95]()

---

## Clock Control Integration

The clock control subsystem manages peripheral clock enables, clock tree configuration, and runtime clock switching. Drivers request clock control through standardized APIs to ensure low-power operation and correct frequency scaling.

For details, see [Clock Control Subsystem](#5.2).

---

## Power Management Integration

Device runtime power management (PM) allows drivers to suspend/resume peripherals based on system policy. The PM subsystem tracks device usage and applies power states to reduce energy consumption.

### Device PM Callbacks

Drivers implement PM callbacks in the `struct pm_device_ops`. The system provides notifiers via `struct pm_notifier` [include/zephyr/pm/pm.h:56-85]() to alert the application or other subsystems when entering or exiting power states like `PM_STATE_ACTIVE` [include/zephyr/pm/pm.h:44-48]().

### Power Domains and Policy

The PM policy can force specific power states using `pm_state_force()` [include/zephyr/pm/pm.h:100-100](). For devices requiring complex state management, `pm_system_resume()` [include/zephyr/pm/pm.h:153-153]() handles the notification of exit from kernel idling.

For details, see [Power Management Integration](#5.3).

Sources: [include/zephyr/pm/pm.h:56-85](), [include/zephyr/pm/pm.h:100-100](), [include/zephyr/pm/pm.h:153-153]()

---

## DMA and Interrupt Handling

### DMA Integration

Drivers using DMA (Direct Memory Access) configure channels through the DMA subsystem. This is common for high-throughput peripherals like I2S audio or high-speed SPI. Some drivers, like I2C, include optional RTIO support which can leverage DMA for background transfers [drivers/i2c/Kconfig:102-109]().

### Interrupt Handling

Drivers register interrupt handlers to respond to hardware events. The kernel provides APIs to manage execution contexts, distinguishing between `K_ISR`, `K_COOP_THREAD`, and `K_PREEMPT_THREAD` [include/zephyr/kernel.h:91-95]().

For details, see [DMA and Interrupt Handling](#5.4).

Sources: [drivers/i2c/Kconfig:102-109](), [include/zephyr/kernel.h:91-95]()

---

## Driver Architecture Diagram

This diagram illustrates how application calls are dispatched through the generic API to specific driver implementations and their associated data structures.

Title: Driver Dispatch and Entity Association
```mermaid
graph TB
    subgraph "Application Space"
        APP["Application Code"]
    end
    
    subgraph "Code Entity Space: Generic API"
        I2C_API_FUNC["i2c_transfer()"]
        SENSE_API_FUNC["sensor_sample_fetch()"]
    end
    
    subgraph "Code Entity Space: Device Instances"
        I2C_DEV["struct device (I2C_0)"]
        SENSE_DEV["struct device (SENSOR_X)"]
    end
    
    subgraph "Driver Implementation Space"
        I2C_IMPL["i2c_stm32.c / i2c_ameba.c"]
        SENSE_IMPL["sensor_driver_api"]
    end

    APP --> I2C_API_FUNC
    APP --> SENSE_API_FUNC
    I2C_API_FUNC --> I2C_DEV
    SENSE_API_FUNC --> SENSE_DEV
    I2C_DEV --> I2C_IMPL
    SENSE_DEV --> SENSE_IMPL
```
Sources: [include/zephyr/drivers/i2c.h:1-50](), [include/zephyr/drivers/sensor.h:55-60]()

---

## Device Tree to Driver Mapping

This diagram bridges the hardware description in Devicetree to the runtime `struct device` entities in the C code.

Title: Devicetree to C-Entity Mapping
```mermaid
graph LR
    subgraph "Natural Language Space (DTS)"
        DTS_NODE["i2c@40003000 {<br/>compatible = 'st,stm32-i2c';<br/>status = 'okay';<br/>};"]
    end
    
    subgraph "Build System Space"
        GEN_MACRO["DT_DRV_COMPAT"]
    end
    
    subgraph "Code Entity Space (C)"
        DEV_DEF["DEVICE_DT_INST_DEFINE()"]
        STR_DEV["struct device"]
        STR_DATA["struct i2c_stm32_data"]
    end
    
    DTS_NODE --> GEN_MACRO
    GEN_MACRO --> DEV_DEF
    DEV_DEF --> STR_DEV
    STR_DEV --> STR_DATA
```
Sources: [drivers/i2c/i2c_ameba.c:1-50](), [drivers/i2c/i2c_common.c:1-30]()

---

## Memory Management in Drivers

Drivers often require memory for buffers or internal state. While many drivers use static allocation within `dev->data`, some use the system heap (`sys_heap`) for dynamic requirements. The kernel provides a robust heap implementation with various hardening levels [lib/heap/Kconfig:80-143]() to detect corruption.

### Heap Hardening Levels
*   **Basic**: Double-free and overflow detection [lib/heap/Kconfig:97-103]().
*   **Moderate**: Free list consistency checks [lib/heap/Kconfig:105-114]().
*   **Full**: Per-chunk trailer canaries [lib/heap/Kconfig:116-125]().
*   **Extreme**: Complete structure validation on every op [lib/heap/Kconfig:127-142]().

Drivers can monitor heap usage through `sys_heap_runtime_stats_get()` [lib/heap/heap_validate.c:188-193]().

Sources: [lib/heap/Kconfig:80-143](), [lib/heap/heap_validate.c:188-193]()

---

# Page: Driver API Patterns and Registration

# Driver API Patterns and Registration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [arch/common/include/gen_offset.h](arch/common/include/gen_offset.h)
- [cmake/modules/unittest.cmake](cmake/modules/unittest.cmake)
- [doc/zephyr.doxyfile.in](doc/zephyr.doxyfile.in)
- [drivers/gpio/gpio_handlers.c](drivers/gpio/gpio_handlers.c)
- [drivers/i2c/CMakeLists.txt](drivers/i2c/CMakeLists.txt)
- [drivers/i2c/Kconfig](drivers/i2c/Kconfig)
- [drivers/i2c/Kconfig.ameba](drivers/i2c/Kconfig.ameba)
- [drivers/i2c/Kconfig.bcm2711](drivers/i2c/Kconfig.bcm2711)
- [drivers/i2c/i2c_ameba.c](drivers/i2c/i2c_ameba.c)
- [drivers/i2c/i2c_bcm2711.c](drivers/i2c/i2c_bcm2711.c)
- [drivers/i2c/i2c_common.c](drivers/i2c/i2c_common.c)
- [dts/bindings/i2c/brcm,bcm2711-i2c.yaml](dts/bindings/i2c/brcm,bcm2711-i2c.yaml)
- [include/zephyr/bluetooth/buf.h](include/zephyr/bluetooth/buf.h)
- [include/zephyr/drivers/dma.h](include/zephyr/drivers/dma.h)
- [include/zephyr/drivers/dma/sf32lb.h](include/zephyr/drivers/dma/sf32lb.h)
- [include/zephyr/drivers/gpio.h](include/zephyr/drivers/gpio.h)
- [include/zephyr/drivers/i2c.h](include/zephyr/drivers/i2c.h)
- [include/zephyr/drivers/sensor.h](include/zephyr/drivers/sensor.h)
- [include/zephyr/kernel.h](include/zephyr/kernel.h)
- [include/zephyr/pm/device.h](include/zephyr/pm/device.h)
- [include/zephyr/pm/device_runtime.h](include/zephyr/pm/device_runtime.h)
- [include/zephyr/pm/policy.h](include/zephyr/pm/policy.h)
- [include/zephyr/toolchain.h](include/zephyr/toolchain.h)
- [include/zephyr/toolchain/llvm.h](include/zephyr/toolchain/llvm.h)
- [lib/heap/CMakeLists.txt](lib/heap/CMakeLists.txt)
- [lib/heap/Kconfig](lib/heap/Kconfig)
- [lib/heap/heap.c](lib/heap/heap.c)
- [lib/heap/heap.h](lib/heap/heap.h)
- [lib/heap/heap_constants.c](lib/heap/heap_constants.c)
- [lib/heap/heap_info.c](lib/heap/heap_info.c)
- [lib/heap/heap_validate.c](lib/heap/heap_validate.c)
- [lib/libc/common/source/stdlib/malloc.c](lib/libc/common/source/stdlib/malloc.c)
- [lib/libc/newlib/libc-hooks.c](lib/libc/newlib/libc-hooks.c)
- [samples/basic/sys_heap/sample.yaml](samples/basic/sys_heap/sample.yaml)
- [subsys/pm/device_runtime.c](subsys/pm/device_runtime.c)
- [subsys/pm/policy/policy_events.c](subsys/pm/policy/policy_events.c)
- [tests/cmake/constants_library/CMakeLists.txt](tests/cmake/constants_library/CMakeLists.txt)
- [tests/cmake/constants_library/prj.conf](tests/cmake/constants_library/prj.conf)
- [tests/cmake/constants_library/src/constants_a.c](tests/cmake/constants_library/src/constants_a.c)
- [tests/cmake/constants_library/src/constants_b.c](tests/cmake/constants_library/src/constants_b.c)
- [tests/cmake/constants_library/src/constants_c.c](tests/cmake/constants_library/src/constants_c.c)
- [tests/cmake/constants_library/src/constants_d.c](tests/cmake/constants_library/src/constants_d.c)
- [tests/cmake/constants_library/src/main.c](tests/cmake/constants_library/src/main.c)
- [tests/cmake/constants_library/testcase.yaml](tests/cmake/constants_library/testcase.yaml)
- [tests/lib/heap/testcase.yaml](tests/lib/heap/testcase.yaml)
- [tests/lib/heap_align/src/main.c](tests/lib/heap_align/src/main.c)
- [tests/lib/heap_align/testcase.yaml](tests/lib/heap_align/testcase.yaml)
- [tests/lib/heap_min/testcase.yaml](tests/lib/heap_min/testcase.yaml)

</details>



## Purpose and Scope

This document describes the fundamental patterns and structures used for device driver implementation in the Zephyr RTOS. It details the relationship between devicetree, the `struct device` abstraction, and the macros used for driver registration. This page covers:

- Core driver data structures (`struct device`, `device_api`).
- The driver lifecycle and initialization priorities.
- Registration mechanisms using `DEVICE_DEFINE` and its derivatives.
- Memory management patterns for driver configuration and runtime state.

---

## Driver Structure Overview

Zephyr drivers follow a consistent architecture that separates compile-time configuration (stored in ROM) from runtime state (stored in RAM) while providing a standard interface for device operations.

### Core Device Components

The following diagram illustrates the relationship between code entities and system abstractions:

```mermaid
graph TB
    DT["Devicetree Source<br/>(.dts/.dtsi)"]
    
    subgraph "ROM Space (Constant Data)"
        CONFIG["Config Structure<br/>struct *_config<br/>[Defined by driver]<br/>• Base address<br/>• Clock config<br/>• IRQ config func"]
        API["API Structure<br/>struct *_api<br/>[Subsystem defined]<br/>• Function pointers"]
    end
    
    subgraph "RAM Space (Mutable Data)"
        DATA["Data Structure<br/>struct *_data<br/>[Defined by driver]<br/>• Mutexes/Semaphores<br/>• State variables<br/>• HAL handles"]
    end
    
    subgraph "Kernel Entity Space"
        DEVICE["struct device<br/>[include/zephyr/device.h]<br/>• const char *name<br/>• const void *config<br/>• void *data<br/>• const void *api"]
    end
    
    DT -->|"Build System (gen_defines.py)"| CONFIG
    CONFIG --> DEVICE
    DATA --> DEVICE
    API --> DEVICE
    
    APP["Application Code"] -->|"device_get_binding()"| DEVICE
    APP -->|"Subsystem API Call"| API
```

**Diagram: Driver Structure Components**

Sources: [include/zephyr/device.h:1-200](), [include/zephyr/kernel.h:72-90]()

---

## Device Registration Pattern

### The DEVICE_DEFINE Macro

The `DEVICE_DEFINE` macro is the primary mechanism for registering a driver. It places the device metadata into a specific linker section, allowing the kernel to iterate over devices during boot.

| Macro | Purpose | Usage Context |
|-------|---------|---------------|
| `DEVICE_DEFINE` | Base registration macro | Generic driver registration |
| `DEVICE_DT_DEFINE` | Devicetree-aware registration | Single instance using a specific DT node |
| `DEVICE_DT_INST_DEFINE` | Instance-based registration | Multi-instance drivers using `DT_DRV_COMPAT` |

#### Registration Flow

```mermaid
graph LR
    subgraph "Registration Macro"
        DEF["DEVICE_DT_INST_DEFINE(inst, ... )"]
    end

    subgraph "Linker Sections"
        SEC[".z_device_area"]
    end

    subgraph "Boot Sequence"
        INIT["z_sys_init_run_level()"]
        CALL["init_fn(dev)"]
    end

    DEF -->|"places struct device in"| SEC
    INIT -->|"iterates over"| SEC
    INIT -->|"executes"| CALL
```

**Diagram: Driver Registration and Boot Flow**

Sources: [include/zephyr/device.h:100-300](), [include/zephyr/kernel.h:1-100]()

---

## Initialization Levels and Priorities

Zephyr uses a tiered initialization system to ensure that dependencies (like clock controllers or interrupt controllers) are ready before the devices that use them.

### Initialization Levels

Drivers specify an initialization level in their registration macro:

| Level | Description |
|-------|-------------|
| `EARLY` | Very early boot, before most hardware is ready. |
| `PRE_KERNEL_1` | Executed before the kernel is initialized. No kernel services (mutexes, etc.) available. |
| `PRE_KERNEL_2` | Executed just before kernel start. Limited services available. |
| `POST_KERNEL` | Executed after kernel starts. Full kernel API available. |
| `APPLICATION` | Final stage of boot before `main()`. |

### Priority Values

Within each level, a priority integer (0-99) determines the order. For example, `I2C_INIT_PRIORITY` is often set to `KERNEL_INIT_PRIORITY_DEVICE` [drivers/i2c/Kconfig:206-210]().

Sources: [include/zephyr/device.h:150-180](), [drivers/i2c/Kconfig:206-210]()

---

## Driver Memory Management

Zephyr drivers minimize RAM usage by placing as much data as possible into ROM.

### Configuration vs. Data

1.  **Config Structure (`struct *_config`)**: Contains hardware constants (e.g., register base addresses, I/O pin assignments). It is marked `const` and resides in ROM.
2.  **Data Structure (`struct *_data`)**: Contains runtime state (e.g., `struct k_sem` for synchronization, buffers). It resides in RAM.

### Example: I2C Driver Pattern

Drivers like I2C utilize specific configuration symbols to manage timeouts and buffer sizes:

- `CONFIG_I2C_TRANSFER_TIMEOUT_MS`: Defines the default timeout for bus operations [drivers/i2c/Kconfig:39-44]().
- `struct i2c_msg`: A standard structure used across all I2C driver implementations to describe a single transfer [include/zephyr/drivers/i2c.h:202-211]().

Sources: [drivers/i2c/Kconfig:39-44](), [include/zephyr/drivers/i2c.h:202-211]()

---

## Driver Lifecycle and APIs

### The API Table

Every driver subsystem (GPIO, I2C, SPI, Sensor) defines a `struct *_driver_api`. This structure is a table of function pointers.

Example from the Sensor subsystem:
The `sensor_value` structure is used to pass data between the driver and the application [include/zephyr/drivers/sensor.h:55-60](). The driver implements functions for `attr_set`, `sample_fetch`, and `channel_get`.

### System Heap Integration

Some drivers may require dynamic memory allocation. Zephyr provides a `sys_heap` implementation for these cases:
- `sys_heap_init()`: Initializes a memory pool [lib/heap/heap.c:7-15]().
- `sys_heap_alloc()`: Allocates memory from a managed heap.
- `CONFIG_SYS_HEAP_RUNTIME_STATS`: Enables tracking of heap usage [lib/heap/Kconfig:49-53]().

The heap implementation uses "chunks" to manage memory, with `chunkid_t` identifying offsets in 8-byte units [lib/heap/heap.h:34-45]().

Sources: [include/zephyr/drivers/sensor.h:55-60](), [lib/heap/heap.c:7-15](), [lib/heap/Kconfig:49-53](), [lib/heap/heap.h:34-45]()

---

## Summary of Driver Definition

To register a driver, the following code pattern is typically used:

```c
// 1. Define the API implementation
static const struct subsystem_driver_api my_driver_api = {
    .operation_a = my_impl_a,
    .operation_b = my_impl_b,
};

// 2. Define registration macro (for instance n)
#define MY_DRIVER_INIT(n)                                       \
    static struct my_data my_data_##n;                          \
    static const struct my_config my_config_##n = {             \
        .base_addr = DT_INST_REG_ADDR(n),                       \
    };                                                          \
    DEVICE_DT_INST_DEFINE(n,                                    \
                          my_init_fn,                           \
                          NULL,                                 \
                          &my_data_##n,                         \
                          &my_config_##n,                       \
                          POST_KERNEL,                          \
                          CONFIG_MY_INIT_PRIORITY,              \
                          &my_driver_api);

// 3. Apply to all enabled devicetree nodes
DT_INST_FOREACH_STATUS_OKAY(MY_DRIVER_INIT)
```

Sources: [include/zephyr/device.h:100-250](), [include/zephyr/drivers/i2c.h:230-240]()

---

# Page: Clock Control Subsystem

# Clock Control Subsystem

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [arch/riscv/custom/thead/Kconfig](arch/riscv/custom/thead/Kconfig)
- [arch/riscv/custom/thead/Kconfig.core](arch/riscv/custom/thead/Kconfig.core)
- [cmake/compiler/gcc/target_riscv.cmake](cmake/compiler/gcc/target_riscv.cmake)
- [drivers/clock_control/CMakeLists.txt](drivers/clock_control/CMakeLists.txt)
- [drivers/clock_control/Kconfig](drivers/clock_control/Kconfig)
- [drivers/clock_control/Kconfig.alif](drivers/clock_control/Kconfig.alif)
- [drivers/clock_control/Kconfig.ameba](drivers/clock_control/Kconfig.ameba)
- [drivers/clock_control/Kconfig.bee](drivers/clock_control/Kconfig.bee)
- [drivers/clock_control/Kconfig.bflb](drivers/clock_control/Kconfig.bflb)
- [drivers/clock_control/Kconfig.syna_sr100](drivers/clock_control/Kconfig.syna_sr100)
- [drivers/clock_control/clock_control_alif.c](drivers/clock_control/clock_control_alif.c)
- [drivers/clock_control/clock_control_ameba.c](drivers/clock_control/clock_control_ameba.c)
- [drivers/clock_control/clock_control_bee.c](drivers/clock_control/clock_control_bee.c)
- [drivers/clock_control/clock_control_bl70x_l.c](drivers/clock_control/clock_control_bl70x_l.c)
- [drivers/clock_control/clock_control_bl808.c](drivers/clock_control/clock_control_bl808.c)
- [drivers/clock_control/clock_control_mcux_syscon.c](drivers/clock_control/clock_control_mcux_syscon.c)
- [drivers/clock_control/clock_control_r8a779g0_cpg_mssr.c](drivers/clock_control/clock_control_r8a779g0_cpg_mssr.c)
- [drivers/clock_control/clock_control_syna_sr100.c](drivers/clock_control/clock_control_syna_sr100.c)
- [drivers/clock_control/clock_stm32_ll_c5.c](drivers/clock_control/clock_stm32_ll_c5.c)
- [drivers/clock_control/clock_stm32_ll_common.c](drivers/clock_control/clock_stm32_ll_common.c)
- [drivers/clock_control/clock_stm32_ll_h5.c](drivers/clock_control/clock_stm32_ll_h5.c)
- [drivers/clock_control/clock_stm32_ll_h7.c](drivers/clock_control/clock_stm32_ll_h7.c)
- [drivers/clock_control/clock_stm32_ll_mp13.c](drivers/clock_control/clock_stm32_ll_mp13.c)
- [drivers/clock_control/clock_stm32_ll_n6.c](drivers/clock_control/clock_stm32_ll_n6.c)
- [drivers/clock_control/clock_stm32_ll_u3.c](drivers/clock_control/clock_stm32_ll_u3.c)
- [drivers/clock_control/clock_stm32_ll_u5.c](drivers/clock_control/clock_stm32_ll_u5.c)
- [drivers/clock_control/clock_stm32_ll_wb0.c](drivers/clock_control/clock_stm32_ll_wb0.c)
- [drivers/clock_control/clock_stm32_ll_wba.c](drivers/clock_control/clock_stm32_ll_wba.c)
- [drivers/clock_control/clock_stm32l0_l1.c](drivers/clock_control/clock_stm32l0_l1.c)
- [drivers/clock_control/clock_stm32l4_l5_wb_wl.c](drivers/clock_control/clock_stm32l4_l5_wb_wl.c)
- [drivers/crc/Kconfig.nxp](drivers/crc/Kconfig.nxp)
- [drivers/crc/crc_nxp.c](drivers/crc/crc_nxp.c)
- [drivers/crc/crc_nxp_lpc.c](drivers/crc/crc_nxp_lpc.c)
- [drivers/hwinfo/Kconfig.mcux_mcx_cmc](drivers/hwinfo/Kconfig.mcux_mcx_cmc)
- [dts/arm/nxp/mcx/nxp_mcxa153.dtsi](dts/arm/nxp/mcx/nxp_mcxa153.dtsi)
- [dts/arm/nxp/mcx/nxp_mcxa156.dtsi](dts/arm/nxp/mcx/nxp_mcxa156.dtsi)
- [dts/arm/nxp/mcx/nxp_mcxa266.dtsi](dts/arm/nxp/mcx/nxp_mcxa266.dtsi)
- [dts/arm/nxp/mcx/nxp_mcxa344.dtsi](dts/arm/nxp/mcx/nxp_mcxa344.dtsi)
- [dts/arm/nxp/mcx/nxp_mcxa5x_common.dtsi](dts/arm/nxp/mcx/nxp_mcxa5x_common.dtsi)
- [dts/arm/nxp/mcx/nxp_mcxaxx6_common.dtsi](dts/arm/nxp/mcx/nxp_mcxaxx6_common.dtsi)
- [dts/bindings/clock/alif,clockctrl.yaml](dts/bindings/clock/alif,clockctrl.yaml)
- [dts/bindings/clock/bflb,bl70x_l-clock-controller.yaml](dts/bindings/clock/bflb,bl70x_l-clock-controller.yaml)
- [dts/bindings/clock/bflb,bl808-clock-controller.yaml](dts/bindings/clock/bflb,bl808-clock-controller.yaml)
- [dts/bindings/clock/bflb,mm-clk.yaml](dts/bindings/clock/bflb,mm-clk.yaml)
- [dts/bindings/clock/realtek,bee-cctl.yaml](dts/bindings/clock/realtek,bee-cctl.yaml)
- [dts/bindings/clock/renesas,r8a779g0-cpg-mssr.yaml](dts/bindings/clock/renesas,r8a779g0-cpg-mssr.yaml)
- [dts/bindings/clock/st,stm32n6-msi-clock.yaml](dts/bindings/clock/st,stm32n6-msi-clock.yaml)
- [dts/bindings/clock/syna,sr100-clock.yaml](dts/bindings/clock/syna,sr100-clock.yaml)
- [dts/bindings/crc/nxp,crc.yaml](dts/bindings/crc/nxp,crc.yaml)
- [dts/riscv/bflb/bl808.dtsi](dts/riscv/bflb/bl808.dtsi)
- [include/zephyr/drivers/clock_control/ameba_clock_control.h](include/zephyr/drivers/clock_control/ameba_clock_control.h)
- [include/zephyr/drivers/clock_control/bee_clock_control.h](include/zephyr/drivers/clock_control/bee_clock_control.h)
- [include/zephyr/drivers/clock_control/clock_control_rts5912.h](include/zephyr/drivers/clock_control/clock_control_rts5912.h)
- [include/zephyr/drivers/clock_control/stm32_clock_control.h](include/zephyr/drivers/clock_control/stm32_clock_control.h)
- [include/zephyr/dt-bindings/clock/bflb_bl70xl_clock.h](include/zephyr/dt-bindings/clock/bflb_bl70xl_clock.h)
- [include/zephyr/dt-bindings/clock/bflb_bl808_clock.h](include/zephyr/dt-bindings/clock/bflb_bl808_clock.h)
- [include/zephyr/dt-bindings/clock/mcux_lpc_syscon_clock.h](include/zephyr/dt-bindings/clock/mcux_lpc_syscon_clock.h)
- [include/zephyr/dt-bindings/clock/r8a779g0_cpg_mssr.h](include/zephyr/dt-bindings/clock/r8a779g0_cpg_mssr.h)
- [include/zephyr/dt-bindings/clock/rtl8752h-clocks.h](include/zephyr/dt-bindings/clock/rtl8752h-clocks.h)
- [include/zephyr/dt-bindings/clock/rtl87x2g-clocks.h](include/zephyr/dt-bindings/clock/rtl87x2g-clocks.h)
- [include/zephyr/dt-bindings/clock/stm32c5_clock.h](include/zephyr/dt-bindings/clock/stm32c5_clock.h)
- [include/zephyr/dt-bindings/clock/stm32l4_clock.h](include/zephyr/dt-bindings/clock/stm32l4_clock.h)
- [include/zephyr/dt-bindings/clock/stm32l5_clock.h](include/zephyr/dt-bindings/clock/stm32l5_clock.h)
- [include/zephyr/dt-bindings/clock/syna_sr100_clock.h](include/zephyr/dt-bindings/clock/syna_sr100_clock.h)
- [soc/nxp/mcx/mcxa/Kconfig.defconfig](soc/nxp/mcx/mcxa/Kconfig.defconfig)
- [tests/drivers/clock_control/stm32_clock_configuration/stm32_common_core/src/test_stm32_clock_configuration.c](tests/drivers/clock_control/stm32_clock_configuration/stm32_common_core/src/test_stm32_clock_configuration.c)
- [tests/drivers/clock_control/stm32_clock_configuration/stm32h7_core/src/test_stm32_clock_configuration.c](tests/drivers/clock_control/stm32_clock_configuration/stm32h7_core/src/test_stm32_clock_configuration.c)

</details>



## Purpose and Scope

The Clock Control Subsystem manages clock sources and distribution to peripheral devices throughout Zephyr. It provides a hardware-abstraction API for enabling, disabling, and configuring clock rates for system clocks and peripheral clocks. This subsystem acts as the intermediary between device tree-defined clock topology and runtime clock management by drivers.

For information about power management integration with clocks, see [Power Management Integration](#5.3). For device driver registration patterns, see [Driver API Patterns and Registration](#5.1).

---

## Clock Control API

The clock control subsystem provides a standardized API defined by `struct clock_control_driver_api` for managing clocks. All platform-specific implementations must provide these operations.

### Core Operations

| Function | Purpose | Return Value |
|----------|---------|--------------|
| `clock_control_on()` | Enable a clock subsystem | 0 on success, negative errno on failure |
| `clock_control_off()` | Disable a clock subsystem | 0 on success, negative errno on failure |
| `clock_control_get_rate()` | Query current clock rate | 0 on success with rate in Hz, negative errno on failure |
| `clock_control_set_rate()` | Configure clock rate | 0 on success, negative errno on failure |
| `clock_control_get_status()` | Query clock status | `CLOCK_CONTROL_STATUS_ON` or `CLOCK_CONTROL_STATUS_OFF` |

The `clock_control_subsys_t` parameter identifies which specific clock within a clock controller is being operated on. This is typically a numeric ID or pointer to a descriptor corresponding to device tree bindings [drivers/clock_control/clock_control_mcux_syscon.c:18-19]().

**Sources:** [drivers/clock_control/clock_control_mcux_syscon.c:18-19](), [include/zephyr/drivers/clock_control.h]()

---

## Clock Controller Architecture

```mermaid
graph TB
    subgraph "Application Layer"
        DRV_UART["LPUART Driver"]
        DRV_I2C["LPI2C Driver"]
        DRV_CRC["NXP CRC Driver"]
    end
    
    subgraph "Clock Control API"
        API_ON["clock_control_on()"]
        API_RATE["clock_control_get_rate()"]
    end
    
    subgraph "Clock Controller Device"
        CLK_DEV["struct device *syscon"]
        CLK_API["clock_control_driver_api"]
    end
    
    subgraph "Platform Implementation"
        MCUX_SYSCON["MCUX Syscon Implementation<br/>mcux_lpc_syscon_clock_control_on()"]
        STM32_RCC["STM32 RCC Implementation<br/>stm32_clock_control_on()"]
        BFLB_CLK["Bouffalolab Implementation<br/>clock_control_bl808_on()"]
    end
    
    subgraph "Hardware Abstraction Layer"
        FSL_CLOCK["NXP SDK<br/>CLOCK_EnableClock()"]
        STM32_LL["STM32 LL<br/>LL_RCC_EnableIT()"]
    end
    
    DRV_UART --> API_ON
    DRV_I2C --> API_ON
    DRV_CRC --> API_ON
    
    API_ON --> CLK_DEV
    CLK_DEV --> CLK_API
    
    CLK_API --> MCUX_SYSCON
    CLK_API --> STM32_RCC
    CLK_API --> BFLB_CLK
    
    MCUX_SYSCON --> FSL_CLOCK
    STM32_RCC --> STM32_LL
```

**Diagram: Clock Control API Architecture**

The clock control subsystem uses Zephyr's device model. Clock controllers are instantiated as devices with the `DEVICE_DT_INST_DEFINE` macro. Peripheral drivers obtain references to their clock controller through device tree `clocks` properties [drivers/crc/crc_nxp.c:258-261]().

**Sources:** [drivers/clock_control/clock_control_mcux_syscon.c:7-16](), [drivers/crc/crc_nxp.c:226-236](), [drivers/clock_control/clock_control_bl808.c:1-50]()

---

## Device Tree Integration

Clock controllers and consumers are connected through device tree bindings. Each clock controller defines `#clock-cells` to specify how many cells are needed to identify a clock within that controller.

### Clock Controller Node (NXP MCX)

```dts
syscon: syscon@91000 {
    compatible = "nxp,lpc-syscon";
    reg = <0x91000 0x4000>;
    #clock-cells = <1>;
};
```
[dts/arm/nxp/mcx/nxp_mcxa5x_common.dtsi:87-91]()

### Clock Consumer Binding

Peripheral devices reference clock controllers using the `clocks` property. For example, the LPUART references the `syscon` and uses a specific clock ID defined in the bindings:

```dts
lpuart0: lpuart@9f000 {
    compatible = "nxp,lpuart";
    clocks = <&syscon MCUX_LPUART0_CLK>;
};
```
[dts/arm/nxp/mcx/nxp_mcxa5x_common.dtsi:194-199]()

The `MCUX_LPUART0_CLK` macro is defined in the clock binding header [include/zephyr/dt-bindings/clock/mcux_lpc_syscon_clock.h:112]().

**Sources:** [dts/arm/nxp/mcx/nxp_mcxa5x_common.dtsi:87-199](), [include/zephyr/dt-bindings/clock/mcux_lpc_syscon_clock.h:112]()

---

## NXP MCUX Syscon Implementation

The `clock_control_mcux_syscon.c` driver handles clock gating for NXP LPC and MCX series SoCs. It translates Zephyr clock IDs into vendor SDK calls.

### Clock Enable Logic

The `mcux_lpc_syscon_clock_control_on` function implements a large switch-case to map `clock_control_subsys_t` IDs to `CLOCK_EnableClock()` calls from the NXP SDK [drivers/clock_control/clock_control_mcux_syscon.c:18-88]().

| Subsystem ID | SDK Call |
|--------------|----------|
| `MCUX_USB0_CLK` | `CLOCK_EnableClock(kCLOCK_Usb0)` |
| `MCUX_GPIO0_CLK` | `CLOCK_EnableClock(kCLOCK_Gpio0)` |
| `MCUX_LPUART0_CLK` | `CLOCK_EnableClock(kCLOCK_Lpuart0)` |

**Sources:** [drivers/clock_control/clock_control_mcux_syscon.c:23-24](), [drivers/clock_control/clock_control_mcux_syscon.c:44-45]()

---

## STM32 Clock Subsystem

STM32 devices use a complex clock tree managed by the Reset and Clock Control (RCC) peripheral. The driver often uses Low Layer (LL) macros to configure the tree [drivers/clock_control/clock_stm32_ll_h7.c:14]().

### Clock Tree Management (STM32H7)

The STM32H7 driver handles multiple PLLs (PLL1, PLL2, PLL3) and multiple clock domains (D1, D2, D3). It validates clock feasibility at compile time based on Device Tree properties [drivers/clock_control/clock_stm32_ll_h7.c:52-110]().

```mermaid
graph TD
    subgraph "Clock Sources"
        HSI["HSI (Internal)"]
        HSE["HSE (External)"]
        CSI["CSI (Internal Low Power)"]
    end
    
    subgraph "PLL1 (System)"
        PLL1M["DIVM1"]
        PLL1VCO["VCO1"]
        PLL1P["DIVP1"]
    end
    
    subgraph "Bus Matrix"
        SYSCLK["SYSCLK"]
        HCLK["HCLK (AHB)"]
        PCLK1["PCLK1 (APB1)"]
    end
    
    HSI --> PLL1M
    HSE --> PLL1M
    PLL1M --> PLL1VCO
    PLL1VCO --> PLL1P
    PLL1P --> SYSCLK
    SYSCLK --> HCLK
    HCLK --> PCLK1
```

**Diagram: STM32H7 Clock Tree (Simplified)**

The frequency calculations are derived from macros like `PLLX_VCO_FREQ` and `PLLX_OUT_FREQ` [drivers/clock_control/clock_stm32_ll_h7.c:43-47]().

**Sources:** [drivers/clock_control/clock_stm32_ll_h7.c:43-110](), [include/zephyr/drivers/clock_control/stm32_clock_control.h:34-100]()

---

## Bouffalolab BL808 Clock Implementation

The BL808 (RISC-V) implementation manages several PLLs (WiFi PLL, Audio PLL, CPU PLL) and a root clock mux [dts/riscv/bflb/bl808.dtsi:62-92]().

### Clock Controller Node (BL808)

The `bl808-clock-controller` node defines the clock sources and names used by the driver to resolve clock rates [dts/riscv/bflb/bl808.dtsi:194-213]().

| Clock Name | Source |
|------------|--------|
| `wifipll_top` | `&clk_wifipll` |
| `cpupll_top` | `&clk_cpupll` |
| `root` | `&clk_root` |

**Sources:** [dts/riscv/bflb/bl808.dtsi:194-213](), [include/zephyr/dt-bindings/clock/bflb_bl808_clock.h]()

---

## Runtime Clock Switching

Some drivers require changing clock rates at runtime (e.g., I2S for different sample rates or UART for baud rate adjustments). This is handled via `clock_control_set_rate()`.

### Implementation Example: STM32 MCO

The STM32 Microcontroller Clock Output (MCO) driver allows selecting the source and prescaler for the MCO pin at runtime [drivers/clock_control/CMakeLists.txt:12]().

### implementation Example: NXP CRC

The NXP CRC driver enables its clock during the initialization phase using `clock_control_on()` [drivers/crc/crc_nxp.c:231]().

```c
static int crc_nxp_init(const struct device *dev)
{
    const struct crc_nxp_config *config = dev->config;
    if (config->clock_dev != NULL) {
        int ret = clock_control_on(config->clock_dev, config->clock_subsys);
        if (ret != 0) { return ret; }
    }
    /* ... */
}
```
[drivers/crc/crc_nxp.c:221-236]()

---

## Data Flow: Peripheral Clock Enabling

```mermaid
sequenceDiagram
    participant DRV as Peripheral Driver (e.g. LPUART)
    participant API as Clock Control API
    participant CTL as Clock Controller (e.g. Syscon)
    participant HAL as Vendor HAL (e.g. fsl_clock)

    DRV->>API: clock_control_on(syscon_dev, MCUX_LPUART0_CLK)
    API->>CTL: mcux_lpc_syscon_clock_control_on(syscon_dev, MCUX_LPUART0_CLK)
    Note over CTL: Match MCUX_LPUART0_CLK in switch
    CTL->>HAL: CLOCK_EnableClock(kCLOCK_Lpuart0)
    HAL-->>CTL: Success
    CTL-->>API: 0
    API-->>DRV: 0
```

**Diagram: Peripheral Clock Enable Sequence**

**Sources:** [drivers/clock_control/clock_control_mcux_syscon.c:18-88](), [drivers/crc/crc_nxp.c:231]()

---

# Page: Power Management Integration

# Power Management Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [arch/arm/core/cortex_m/cpu_idle.c](arch/arm/core/cortex_m/cpu_idle.c)
- [arch/arm/core/cortex_m/vector_table.h](arch/arm/core/cortex_m/vector_table.h)
- [doc/kernel/services/interrupts.rst](doc/kernel/services/interrupts.rst)
- [doc/services/pm/system.rst](doc/services/pm/system.rst)
- [drivers/pwm/pwm_led_esp32.c](drivers/pwm/pwm_led_esp32.c)
- [include/zephyr/arch/arm/cortex_m/exception.h](include/zephyr/arch/arm/cortex_m/exception.h)
- [include/zephyr/arch/arm/irq.h](include/zephyr/arch/arm/irq.h)
- [include/zephyr/pm/pm.h](include/zephyr/pm/pm.h)
- [soc/espressif/common/Kconfig.flash](soc/espressif/common/Kconfig.flash)
- [soc/espressif/common/Kconfig.pm](soc/espressif/common/Kconfig.pm)
- [soc/espressif/common/include/power.h](soc/espressif/common/include/power.h)
- [soc/espressif/common/power.c](soc/espressif/common/power.c)
- [soc/espressif/common/poweroff.c](soc/espressif/common/poweroff.c)
- [soc/espressif/esp32/CMakeLists.txt](soc/espressif/esp32/CMakeLists.txt)
- [soc/espressif/esp32/default.ld](soc/espressif/esp32/default.ld)
- [soc/espressif/esp32/default_appcpu.ld](soc/espressif/esp32/default_appcpu.ld)
- [soc/espressif/esp32c2/CMakeLists.txt](soc/espressif/esp32c2/CMakeLists.txt)
- [soc/espressif/esp32c2/default.ld](soc/espressif/esp32c2/default.ld)
- [soc/espressif/esp32c3/CMakeLists.txt](soc/espressif/esp32c3/CMakeLists.txt)
- [soc/espressif/esp32c3/default.ld](soc/espressif/esp32c3/default.ld)
- [soc/espressif/esp32c5/CMakeLists.txt](soc/espressif/esp32c5/CMakeLists.txt)
- [soc/espressif/esp32c5/default.ld](soc/espressif/esp32c5/default.ld)
- [soc/espressif/esp32c6/default.ld](soc/espressif/esp32c6/default.ld)
- [soc/espressif/esp32h2/default.ld](soc/espressif/esp32h2/default.ld)
- [soc/espressif/esp32s2/default.ld](soc/espressif/esp32s2/default.ld)
- [soc/espressif/esp32s3/default.ld](soc/espressif/esp32s3/default.ld)
- [soc/espressif/esp32s3/default_appcpu.ld](soc/espressif/esp32s3/default_appcpu.ld)
- [soc/nxp/kinetis/ke1xz/Kconfig](soc/nxp/kinetis/ke1xz/Kconfig)
- [soc/nxp/mcx/mcxa/Kconfig](soc/nxp/mcx/mcxa/Kconfig)
- [soc/nxp/mcx/mcxc/Kconfig](soc/nxp/mcx/mcxc/Kconfig)
- [soc/nxp/mcx/mcxn/Kconfig](soc/nxp/mcx/mcxn/Kconfig)
- [subsys/pm/Kconfig](subsys/pm/Kconfig)
- [subsys/pm/pm.c](subsys/pm/pm.c)
- [tests/subsys/pm/power_mgmt/Kconfig](tests/subsys/pm/power_mgmt/Kconfig)
- [tests/subsys/pm/power_mgmt/src/main.c](tests/subsys/pm/power_mgmt/src/main.c)

</details>



## Purpose and Scope

This document describes how device drivers and SoCs integrate with Zephyr's power management subsystem. It covers device runtime PM, power domains, policy-based state management, and low-power modes. The implementation leverages a layered approach combining high-level kernel policies with low-level Hardware Abstraction Layer (HAL) operations.

The power management integration involves:
- **Device PM Actions**: Handling transitions like `PM_DEVICE_ACTION_RESUME` and `PM_DEVICE_ACTION_SUSPEND`.
- **Runtime PM**: Reference counting for automatic power state management.
- **Power Domains**: Grouping peripherals that share power rails.
- **Policy Control**: Locking specific power states during critical operations.
- **SoC Integration**: Low-level sleep entry/exit logic (e.g., Espressif, Silicon Labs).

---

## Power Management Architecture

Power management in Zephyr operates through coordination between the application, the PM core, and the driver layer.

```mermaid
graph TB
    subgraph "Application Layer"
        APP["Application Code"]
        DRIVER_API["Driver API Calls<br/>(read, write, ioctl)"]
    end
    
    subgraph "Power Management Core"
        PM_CORE["pm.h API"]
        PM_DEVICE["pm_device.h API"]
        PM_POLICY["pm_policy.h API"]
        PM_RUNTIME["Runtime PM<br/>Reference Counting"]
    end
    
    subgraph "Driver & SoC Layer"
        PM_ACTIONS["PM Action Callbacks<br/>pm_action_cb()"]
        SOC_PM_HOOKS["SoC PM Hooks<br/>pm_state_set()"]
        CLOCK_OPS["Clock Control<br/>clock_control_on/off"]
    end
    
    subgraph "Hardware Layer"
        PWR_CTRL["Power/Clock Controllers<br/>(RTC, PMU, RCC)"]
        PERIPH["Peripheral Hardware"]
    end
    
    APP --> DRIVER_API
    DRIVER_API --> PM_RUNTIME
    PM_RUNTIME --> PM_DEVICE
    PM_DEVICE --> PM_ACTIONS
    PM_ACTIONS --> CLOCK_OPS
    PM_CORE --> SOC_PM_HOOKS
    SOC_PM_HOOKS --> PWR_CTRL
    CLOCK_OPS --> PWR_CTRL
    PWR_CTRL --> PERIPH
```

**Sources:** [include/zephyr/pm/pm.h:21-36](), [soc/espressif/common/power.c:193-228](), [include/zephyr/pm/pm.h:187-210]()

---

## System Power Management Hooks

The kernel provides hooks that SoCs must implement to transition the processor into low-power states. These are typically called by the idle thread when no work is pending.

### Power State Entry/Exit

The `pm_state_set()` function implements the SoC-specific details to enter a power state.

| State | Purpose | Espressif Implementation Example |
|-------|---------|----------------------------------|
| `PM_STATE_STANDBY` | Light Sleep | Calls `esp_light_sleep_start()` after configuring RTC timers and GPIO holds. |
| `PM_STATE_SOFT_OFF` | Deep Sleep | Calls `esp_deep_sleep_start()`. Processor context is lost except for RTC memory. |

**Espressif PM State Flow:**
```mermaid
graph LR
    IDLE["Idle Thread"] --> PM_SET["pm_state_set(state)"]
    PM_SET --> CHECK_RTC{"RTC Ready?"}
    CHECK_RTC -->|"Yes"| GPIO_PREP["esp32_sleep_gpio_prepare()"]
    GPIO_PREP --> SLEEP_START["esp_light_sleep_start()"]
    SLEEP_START --> WAKEUP["Wakeup Event"]
    WAKEUP --> PM_EXIT["pm_state_exit_post_ops()"]
    PM_EXIT --> GPIO_RESTORE["esp32_sleep_gpio_restore()"]
    PM_EXIT --> INT_UNLOCK["irq_unlock() / rsil"]
```

**Sources:** [soc/espressif/common/power.c:193-228](), [soc/espressif/common/power.c:230-257](), [include/zephyr/pm/pm.h:166-187]()

---

## Device Runtime Power Management

Runtime PM provides automatic power state management through reference counting. Drivers call `pm_device_runtime_get()` when they need the device active and `pm_device_runtime_put()` when they are finished.

### Reference Counting and State Transitions

When the reference count transitions from 0 to 1, the PM core invokes the driver's `PM_DEVICE_ACTION_RESUME` action. When it returns to 0, it invokes `PM_DEVICE_ACTION_SUSPEND`.

**Key Driver Entities:**
- `pm_device_runtime_get(dev)`: Increments ref count. [subsys/pm/pm.c]()
- `pm_device_runtime_put(dev)`: Decrements ref count. [subsys/pm/pm.c]()
- `pm_action_cb`: The driver-implemented callback for power actions. [include/zephyr/pm/pm.h:210-220]()

---

## Power Domains and Memory Persistence

In complex SoCs like the ESP32 series, certain memory regions persist across deep sleep states. This is integrated into the linker and power management logic.

### Memory Segments for Power Management (Espressif)

Espressif SoCs utilize "RTC RAM" for data that must survive deep sleep (`PM_STATE_SOFT_OFF`).

| Memory Region | Description | Linker Section |
|---------------|-------------|----------------|
| `rtc_iram_seg` | Executable RTC memory (Fast RAM). | `.rtc.text` |
| `rtc_slow_seg` | Data RTC memory (Slow RAM). | `.rtc.data`, `.rtc.bss` |
| `lp_ram_seg` | Unified Low Power RAM (C5/C6/H2). | `.rtc.text`, `.rtc.data` |

**Sources:** [soc/espressif/esp32s3/default.ld:103-120](), [soc/espressif/esp32c6/default.ld:86-92](), [soc/espressif/esp32h2/default.ld:70-83]()

### GPIO Sleep Hold Configuration

To maintain pin states (e.g., keeping an LED on) during low-power modes where the digital peripheral domain is powered down, the SoC provides "hold" functionality.

- `esp32_sleep_gpio_hold_config()`: Configures which pins to hold. [soc/espressif/common/power.c:115-136]()
- `esp32_sleep_gpio_prepare()`: Applies the hold to digital or RTC IOs before sleep. [soc/espressif/common/power.c:138-160]()
- `esp32_sleep_gpio_restore()`: Releases the hold after wakeup. [soc/espressif/common/power.c:162-189]()

---

## Power Policy and Interrupt Handling

The Power Management Policy determines which state the system should enter based on residency requirements and locks.

### State Locking

Drivers can prevent the system from entering deep sleep states during time-sensitive operations (e.g., UART reception or PWM generation) using policy locks.

- `pm_policy_state_lock_get(state)`: Increments a lock on a specific power state.
- `pm_policy_state_lock_put(state)`: Decrements the lock.

### Zero Latency Interrupts (ZLI)

Zero Latency Interrupts (`IRQ_ZERO_LATENCY`) are critical for PM because they run at a priority level that cannot be blocked by the kernel's interrupt locking. 

**PM Implications for ZLI:**
- ZLI must be "PM-wake-safe". [include/zephyr/arch/arm/irq.h:105-116]()
- If system PM keeps interrupts locked across resume, ZLI is outside this ordering and may execute before the PM resume hooks (`pm_state_exit_post_ops`) complete. [include/zephyr/arch/arm/irq.h:111-116]()

**Sources:** [include/zephyr/arch/arm/irq.h:104-117](), [doc/kernel/services/interrupts.rst:149-168]()

---

## Silicon Labs SiWx91x Power Integration

The SiWx91x integration uses a dedicated power manager backend and hierarchical power domains.

### Power Domain Architecture

The `siwx91x_soc_pd` node acts as a parent for peripherals.

```mermaid
graph TB
    subgraph "Power Domain Provider"
        PD["siwx91x_soc_pd<br/>(silabs,siwx91x-power-domain)"]
        PD_ATTR["zephyr,disabling-power-states:<br/>pstate_ps4_sleep"]
    end
    
    subgraph "Consumers"
        UART0["uart0<br/>power-domains: &siwx91x_soc_pd"]
        UART1["uart1<br/>power-domains: &siwx91x_soc_pd"]
        EGPIO["egpio0<br/>power-domains: &siwx91x_soc_pd"]
    end
    
    PD --> UART0
    PD --> UART1
    PD --> EGPIO
```

**Sources:** [dts/arm/silabs/siwg917.dtsi:138-144](), [dts/arm/silabs/siwg917.dtsi:146-180]()

### Code Relocation for PM

SiWx91x relocates critical power management functions to RAM to ensure they are available during frequency scaling or low-power transitions where flash access might be restricted.

- `sl_si91x_power_manager.c` and `sl_si91x_m4_ps.c` are relocated to RAM. [modules/hal_silabs/wiseconnect/CMakeLists.txt:287-312]()

---

## Implementation Reference

### Common PM Notifiers

Applications can register notifiers to be alerted when the system transitions between active and low-power states.

```c
struct pm_notifier {
    void (*state_entry)(enum pm_state state);
    void (*state_exit)(enum pm_state state);
    // ... or substate variants
};
```
**Sources:** [include/zephyr/pm/pm.h:56-85]()

### PWM LED PM Example (Espressif)

The ESP32 PWM LED driver demonstrates the integration of `pm_device` support:
- It defines a `pm_action_cb` to handle peripheral-specific power logic.
- It uses `PM_DEVICE_DT_INST_DEFINE` to register the device with the PM subsystem.

**Sources:** [drivers/pwm/pwm_led_esp32.c]() (referenced via driver patterns)

---

## Summary of PM Actions

| Action | Logic |
|--------|-------|
| `PM_DEVICE_ACTION_SUSPEND` | Save peripheral registers, disable clocks, and put hardware in low-power mode. |
| `PM_DEVICE_ACTION_RESUME` | Re-enable clocks, restore registers, and resume operations. |
| `PM_DEVICE_ACTION_TURN_OFF` | Complete power down of the device; state is lost. |
| `PM_DEVICE_ACTION_TURN_ON` | Cold boot initialization of the device. |

**Sources:** [include/zephyr/pm/pm.h:210-220](), [soc/espressif/common/power.c:193-228]()

---

# Page: DMA and Interrupt Handling

# DMA and Interrupt Handling

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [arch/arc/core/mpu/Kconfig](arch/arc/core/mpu/Kconfig)
- [arch/arm/core/cortex_a_r/CMakeLists.txt](arch/arm/core/cortex_a_r/CMakeLists.txt)
- [arch/arm/core/cortex_a_r/cpu_idle.c](arch/arm/core/cortex_a_r/cpu_idle.c)
- [arch/common/CMakeLists.txt](arch/common/CMakeLists.txt)
- [arch/common/pm.c](arch/common/pm.c)
- [boards/silabs/radio_boards/siwx917/Kconfig.siwx917_rb4338a](boards/silabs/radio_boards/siwx917/Kconfig.siwx917_rb4338a)
- [boards/silabs/radio_boards/siwx917/Kconfig.siwx917_rb4342a](boards/silabs/radio_boards/siwx917/Kconfig.siwx917_rb4342a)
- [boards/silabs/radio_boards/siwx917/board.cmake](boards/silabs/radio_boards/siwx917/board.cmake)
- [boards/silabs/radio_boards/siwx917/board.yml](boards/silabs/radio_boards/siwx917/board.yml)
- [boards/silabs/radio_boards/siwx917/doc/siwx917_rb4338a.rst](boards/silabs/radio_boards/siwx917/doc/siwx917_rb4338a.rst)
- [boards/silabs/radio_boards/siwx917/doc/siwx917_rb4338a.webp](boards/silabs/radio_boards/siwx917/doc/siwx917_rb4338a.webp)
- [boards/silabs/radio_boards/siwx917/doc/siwx917_rb4342a.rst](boards/silabs/radio_boards/siwx917/doc/siwx917_rb4342a.rst)
- [boards/silabs/radio_boards/siwx917/doc/siwx917_rb4342a.webp](boards/silabs/radio_boards/siwx917/doc/siwx917_rb4342a.webp)
- [boards/silabs/radio_boards/siwx917/doc/wifi.rst](boards/silabs/radio_boards/siwx917/doc/wifi.rst)
- [boards/silabs/radio_boards/siwx917/siwx917_rb4338a.dts](boards/silabs/radio_boards/siwx917/siwx917_rb4338a.dts)
- [drivers/adc/adc_ad4114.c](drivers/adc/adc_ad4114.c)
- [drivers/adc/adc_gd32.c](drivers/adc/adc_gd32.c)
- [drivers/adc/adc_infineon_hppass_sar.c](drivers/adc/adc_infineon_hppass_sar.c)
- [drivers/adc/adc_renesas_rx.c](drivers/adc/adc_renesas_rx.c)
- [drivers/adc/adc_silabs_iadc.c](drivers/adc/adc_silabs_iadc.c)
- [drivers/adc/adc_silabs_siwx91x.c](drivers/adc/adc_silabs_siwx91x.c)
- [drivers/bluetooth/hci/h4.c](drivers/bluetooth/hci/h4.c)
- [drivers/bluetooth/hci/h5.c](drivers/bluetooth/hci/h5.c)
- [drivers/bluetooth/hci/hci_sf32lb.c](drivers/bluetooth/hci/hci_sf32lb.c)
- [drivers/bluetooth/hci/hci_silabs_siwx91x.c](drivers/bluetooth/hci/hci_silabs_siwx91x.c)
- [drivers/bluetooth/hci/ipc.c](drivers/bluetooth/hci/ipc.c)
- [drivers/bluetooth/hci/userchan.c](drivers/bluetooth/hci/userchan.c)
- [drivers/clock_control/Kconfig.siwx91x](drivers/clock_control/Kconfig.siwx91x)
- [drivers/display/Kconfig.stm32_ltdc](drivers/display/Kconfig.stm32_ltdc)
- [drivers/dma/Kconfig.siwx91x](drivers/dma/Kconfig.siwx91x)
- [drivers/dma/dma_silabs_siwx91x_gpdma.c](drivers/dma/dma_silabs_siwx91x_gpdma.c)
- [drivers/dma/dma_silabs_siwx91x_udma.c](drivers/dma/dma_silabs_siwx91x_udma.c)
- [drivers/entropy/Kconfig.siwx91x](drivers/entropy/Kconfig.siwx91x)
- [drivers/flash/Kconfig.siwx91x](drivers/flash/Kconfig.siwx91x)
- [drivers/i2c/Kconfig.stm32](drivers/i2c/Kconfig.stm32)
- [drivers/i2c/i2c_stm32.c](drivers/i2c/i2c_stm32.c)
- [drivers/i2c/i2c_stm32.h](drivers/i2c/i2c_stm32.h)
- [drivers/i2c/i2c_stm32_common.c](drivers/i2c/i2c_stm32_common.c)
- [drivers/i2c/i2c_stm32_rtio.c](drivers/i2c/i2c_stm32_rtio.c)
- [drivers/i2c/i2c_stm32_v1.c](drivers/i2c/i2c_stm32_v1.c)
- [drivers/i2c/i2c_stm32_v1_rtio.c](drivers/i2c/i2c_stm32_v1_rtio.c)
- [drivers/i2c/i2c_stm32_v2.c](drivers/i2c/i2c_stm32_v2.c)
- [drivers/i2c/i2c_stm32_v2_rtio.c](drivers/i2c/i2c_stm32_v2_rtio.c)
- [drivers/i2s/Kconfig.siwx91x](drivers/i2s/Kconfig.siwx91x)
- [drivers/i2s/Kconfig.stm32](drivers/i2s/Kconfig.stm32)
- [drivers/pinctrl/Kconfig.siwx91x](drivers/pinctrl/Kconfig.siwx91x)
- [drivers/spi/Kconfig.max32](drivers/spi/Kconfig.max32)
- [drivers/spi/Kconfig.stm32](drivers/spi/Kconfig.stm32)
- [drivers/spi/spi_max32.c](drivers/spi/spi_max32.c)
- [drivers/wifi/siwx91x/Kconfig.siwx91x](drivers/wifi/siwx91x/Kconfig.siwx91x)
- [drivers/wifi/siwx91x/siwx91x_wifi.c](drivers/wifi/siwx91x/siwx91x_wifi.c)
- [drivers/wifi/siwx91x/siwx91x_wifi_ap.c](drivers/wifi/siwx91x/siwx91x_wifi_ap.c)
- [drivers/wifi/siwx91x/siwx91x_wifi_ps.c](drivers/wifi/siwx91x/siwx91x_wifi_ps.c)
- [drivers/wifi/siwx91x/siwx91x_wifi_ps.h](drivers/wifi/siwx91x/siwx91x_wifi_ps.h)
- [drivers/wifi/siwx91x/siwx91x_wifi_scan.c](drivers/wifi/siwx91x/siwx91x_wifi_scan.c)
- [drivers/wifi/siwx91x/siwx91x_wifi_socket.c](drivers/wifi/siwx91x/siwx91x_wifi_socket.c)
- [drivers/wifi/siwx91x/siwx91x_wifi_sta.c](drivers/wifi/siwx91x/siwx91x_wifi_sta.c)
- [dts/arm/silabs/siwg917.dtsi](dts/arm/silabs/siwg917.dtsi)
- [dts/arm/silabs/siwg917m111mgtba.dtsi](dts/arm/silabs/siwg917m111mgtba.dtsi)
- [dts/bindings/dma/silabs,udma.yaml](dts/bindings/dma/silabs,udma.yaml)
- [dts/bindings/net/wireless/silabs,siwx91x-nwp.yaml](dts/bindings/net/wireless/silabs,siwx91x-nwp.yaml)
- [include/zephyr/app_memory/mem_domain.h](include/zephyr/app_memory/mem_domain.h)
- [include/zephyr/arch/arch_interface.h](include/zephyr/arch/arch_interface.h)
- [include/zephyr/dt-bindings/pinctrl/silabs/siwx91x-pinctrl.h](include/zephyr/dt-bindings/pinctrl/silabs/siwx91x-pinctrl.h)
- [include/zephyr/kernel/thread.h](include/zephyr/kernel/thread.h)
- [include/zephyr/kernel_structs.h](include/zephyr/kernel_structs.h)
- [include/zephyr/spinlock.h](include/zephyr/spinlock.h)
- [include/zephyr/sys/time_units.h](include/zephyr/sys/time_units.h)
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
- [modules/hal_silabs/wiseconnect/CMakeLists.txt](modules/hal_silabs/wiseconnect/CMakeLists.txt)
- [soc/silabs/silabs_siwx91x/siwg917/siwx91x_nwp.c](soc/silabs/silabs_siwx91x/siwg917/siwx91x_nwp.c)
- [soc/silabs/silabs_siwx91x/siwg917/siwx91x_nwp.h](soc/silabs/silabs_siwx91x/siwg917/siwx91x_nwp.h)
- [subsys/debug/Kconfig](subsys/debug/Kconfig)
- [tests/drivers/spi/spi_controller_peripheral/Kconfig](tests/drivers/spi/spi_controller_peripheral/Kconfig)
- [tests/drivers/spi/spi_controller_peripheral/boards/apard32690_max32690_m4.conf](tests/drivers/spi/spi_controller_peripheral/boards/apard32690_max32690_m4.conf)
- [tests/drivers/spi/spi_controller_peripheral/boards/apard32690_max32690_m4.overlay](tests/drivers/spi/spi_controller_peripheral/boards/apard32690_max32690_m4.overlay)
- [tests/drivers/spi/spi_controller_peripheral/boards/esp32_devkitc_procpu.conf](tests/drivers/spi/spi_controller_peripheral/boards/esp32_devkitc_procpu.conf)
- [tests/drivers/spi/spi_controller_peripheral/boards/esp32_devkitc_procpu.overlay](tests/drivers/spi/spi_controller_peripheral/boards/esp32_devkitc_procpu.overlay)
- [tests/drivers/spi/spi_controller_peripheral/boards/esp32p4_function_ev_board_hpcore.conf](tests/drivers/spi/spi_controller_peripheral/boards/esp32p4_function_ev_board_hpcore.conf)
- [tests/drivers/spi/spi_controller_peripheral/boards/esp32p4_function_ev_board_hpcore.overlay](tests/drivers/spi/spi_controller_peripheral/boards/esp32p4_function_ev_board_hpcore.overlay)
- [tests/drivers/spi/spi_controller_peripheral/boards/esp32s2_saola.conf](tests/drivers/spi/spi_controller_peripheral/boards/esp32s2_saola.conf)
- [tests/drivers/spi/spi_controller_peripheral/boards/esp32s2_saola.overlay](tests/drivers/spi/spi_controller_peripheral/boards/esp32s2_saola.overlay)
- [tests/drivers/spi/spi_controller_peripheral/boards/esp32s3_devkitc_procpu.conf](tests/drivers/spi/spi_controller_peripheral/boards/esp32s3_devkitc_procpu.conf)
- [tests/drivers/spi/spi_controller_peripheral/boards/esp32s3_devkitc_procpu.overlay](tests/drivers/spi/spi_controller_peripheral/boards/esp32s3_devkitc_procpu.overlay)
- [tests/drivers/spi/spi_controller_peripheral/half-duplex.overlay](tests/drivers/spi/spi_controller_peripheral/half-duplex.overlay)
- [tests/drivers/spi/spi_controller_peripheral/src/main.c](tests/drivers/spi/spi_controller_peripheral/src/main.c)
- [tests/drivers/spi/spi_controller_peripheral/testcase.yaml](tests/drivers/spi/spi_controller_peripheral/testcase.yaml)
- [tests/drivers/spi/spi_loopback/boards/apard32690_max32690_m4.conf](tests/drivers/spi/spi_loopback/boards/apard32690_max32690_m4.conf)
- [tests/drivers/spi/spi_loopback/boards/apard32690_max32690_m4.overlay](tests/drivers/spi/spi_loopback/boards/apard32690_max32690_m4.overlay)
- [tests/drivers/spi/spi_loopback/overlay-max32-spi-dma.conf](tests/drivers/spi/spi_loopback/overlay-max32-spi-dma.conf)
- [tests/drivers/spi/spi_loopback/overlay-max32-spi-rtio-dma.conf](tests/drivers/spi/spi_loopback/overlay-max32-spi-rtio-dma.conf)
- [tests/drivers/spi/spi_loopback/src/spi_rtio.c](tests/drivers/spi/spi_loopback/src/spi_rtio.c)

</details>



## Purpose and Scope

This document describes DMA (Direct Memory Access) and interrupt handling mechanisms in Zephyr's driver subsystem, with a focus on STM32 and Silicon Labs implementations. It covers DMA configuration patterns, channel allocation, scatter-gather transfers, interrupt service routines (ISRs), and async I/O patterns using RTIO.

For general driver API patterns and device registration, see [Driver API Patterns and Registration](#5.1). For power management integration with DMA operations, see [Power Management Integration](#5.3).

---

## DMA Subsystem Architecture

DMA in Zephyr operates with a dual-API approach in many vendor drivers: drivers use both vendor-specific HAL DMA APIs and Zephyr's native DMA driver API. This hybrid model provides HAL compatibility while integrating with Zephyr's DMA subsystem for resource management.

### DMA Components and Data Flow

```mermaid
graph TB
    subgraph "Application/Driver Layer"
        Driver["Peripheral Driver<br/>(I2C, SPI, UART, etc.)"]
        DMAConfig["DMA Configuration<br/>struct dma_config"]
        HALConfig["HAL DMA Handle<br/>e.g., RSI_UDMA_DATACONTEXT_T"]
    end
    
    subgraph "Zephyr DMA Driver"
        DMADev["DMA Device<br/>device *dma_dev"]
        DMAChannel["Channel Management<br/>dma_config()"]
        DMAStart["Transfer Control<br/>dma_start()/dma_stop()"]
    end
    
    subgraph "Hardware Layer"
        DMARegs["DMA Registers<br/>UDMA0_Type / I2C_TypeDef"]
        Peripheral["Peripheral<br/>(I2C, SPI, etc.)"]
        Memory["Memory Buffer"]
    end
    
    Driver --> DMAConfig
    Driver --> HALConfig
    DMAConfig --> DMAChannel
    DMAChannel --> DMADev
    DMADev --> DMAStart
    
    DMAStart --> DMARegs
    DMARegs --> Peripheral
    DMARegs --> Memory
```

Sources: [drivers/dma/dma_silabs_siwx91x_udma.c:44-78](), [drivers/i2c/i2c_stm32_v2.c:158-185](), [drivers/spi/spi_max32.c:33-52]()

---

## DMA Channel Configuration

### Channel Allocation and Setup

DMA channels are specified in devicetree and configured at runtime. Drivers often define internal structures to manage DMA streams.

| Structure | Purpose | Source |
|-----------|---------|--------|
| `struct stream` | Stores DMA device and channel ID for STM32 | [drivers/i2c/i2c_stm32.h:47-51]() |
| `struct max32_spi_dma_config` | Stores channel and slot for Analog Devices MAX32 | [drivers/spi/spi_max32.c:33-37]() |
| `struct siwx91x_udma_chan` | Manages callback and direction for SiLabs uDMA | [drivers/dma/dma_silabs_siwx91x_udma.c:44-53]() |

### Scatter-Gather (SG) Transfers

Silicon Labs SiWG917 supports Scatter-Gather transfers, allowing a single DMA transaction to move data across non-contiguous memory blocks.

```mermaid
graph LR
    subgraph "Software Request"
        DmaCfg["dma_config<br/>head_block"]
        Block1["Block 1<br/>next_block ->"]
        Block2["Block 2"]
    end
    
    subgraph "uDMA Driver Logic"
        Count["siwx91x_udma_count_hw_desc()"]
        Fill["siwx91x_udma_fill_sg_descs()"]
        Table["RSI_UDMA_DESC_T Table"]
    end
    
    subgraph "Hardware"
        UDMA["uDMA Controller"]
        Xfer1["Xfer Block 1"]
        Xfer2["Xfer Block 2"]
    end
    
    DmaCfg --> Block1
    Block1 --> Block2
    Block1 --> Count
    Count --> Fill
    Fill --> Table
    Table --> UDMA
    UDMA --> Xfer1
    UDMA --> Xfer2
```

Sources: [drivers/dma/dma_silabs_siwx91x_udma.c:195-227](), [drivers/dma/dma_silabs_siwx91x_udma.c:229-245]()

---

## Interrupt Handling and Async I/O

### RTIO Integration

Zephyr's RTIO (Real-Time I/O) framework provides a submission/completion queue pattern for asynchronous transfers. Drivers like `i2c_stm32_rtio.c` implement this by bridging RTIO submissions to hardware interrupts or DMA.

**RTIO Transfer Flow:**
1. **Submission**: `i2c_stm32_submit()` adds an I/O request to the context.
2. **Start**: `i2c_stm32_start()` initiates the hardware transaction (e.g., via `i2c_stm32_msg_start()`).
3. **Interrupt**: Hardware triggers an ISR (e.g., `i2c_stm32_event_isr()`).
4. **Completion**: `i2c_stm32_rtio_complete()` marks the RTIO submission as finished.

Sources: [drivers/i2c/i2c_stm32_rtio.c:142-156](), [drivers/i2c/i2c_stm32_rtio.c:236-241](), [drivers/i2c/i2c_stm32_v2_rtio.c:155-166]()

### Common ISR Patterns

Drivers typically implement thin ISR wrappers that delegate to LL (Low-Layer) or HAL handlers:

```c
// Example from STM32 I2C
void i2c_stm32_event_isr(void *arg)
{
    const struct device *dev = (const struct device *)arg;
    i2c_stm32_event(dev); // Logic handled in common file
}
```

Sources: [drivers/i2c/i2c_stm32.h:194-210](), [drivers/i2c/i2c_stm32_v1.c:222-227]()

---

## Timeout Management

DMA and Interrupt-driven operations often require timeout safety to prevent system hangs.

### Kernel Timeout Mechanism

The kernel manages a `timeout_list` sorted by expiration time. Drivers use `z_add_timeout()` to arm a timer before starting a DMA transfer.

```mermaid
graph TB
    subgraph "Code Entity Space"
        AddTO["z_add_timeout()"]
        AbortTO["z_try_abort_timeout()"]
        TList["timeout_list"]
        TNode["struct _timeout"]
    end
    
    subgraph "Logic Flow"
        Start["Start DMA"]
        Wait["Wait for ISR"]
        Fire["Timeout Fires<br/>(Callback)"]
    end
    
    Start --> AddTO
    AddTO --> TNode
    TNode --> TList
    Wait --> AbortTO
    AbortTO --> TNode
    TNode -.-> Fire
```

Sources: [kernel/timeout.c:21-27](), [kernel/timeout.c:138-187](), [kernel/timeout.c:215-235]()

---

## Cache Coherency and Buffer Management

When using DMA, memory buffers must be handled carefully to avoid cache inconsistency, especially on architectures with data caches (e.g., Cortex-M7).

### Buffer Invalidation and Flushing

Drivers must flush the cache before a DMA transmit (TX) and invalidate it after a DMA receive (RX).

```c
// Example from STM32 I2C DMA RX
if ((data->dma_len != 0U) && !stm32_buf_in_nocache((uintptr_t)data->dma_buf, data->dma_len)) {
    sys_cache_data_invd_range(data->dma_buf, data->dma_len);
}
```

Sources: [drivers/i2c/i2c_stm32_v2_rtio.c:128-135](), [drivers/i2c/i2c_stm32_v2.c:18-27]()

---

## Power Management Integration

DMA operations must coordinate with the Power Management (PM) subsystem to prevent the SoC from entering a sleep state that would disable the DMA controller or the required clocks.

### PM Runtime Pattern

1. **Get**: `i2c_stm32_pm_get()` increments the usage count of the device, preventing suspension.
2. **Transfer**: Perform DMA/Interrupt transfer.
3. **Put**: `i2c_stm32_pm_put()` decrements the count, allowing the system to sleep once idle.

Sources: [drivers/i2c/i2c_stm32.c:192-196](), [drivers/i2c/i2c_stm32.c:215-215](), [drivers/i2c/i2c_stm32_rtio.c:151-154]()

---

## Summary of Key Functions

| Function | Role | File |
|----------|------|------|
| `dma_config()` | Configures a DMA channel with block and callback info | [drivers/i2c/i2c_stm32_v2.c:170-175]() |
| `dma_start()` | Enables the DMA channel to begin hardware transfer | [drivers/i2c/i2c_stm32_v2.c:177-182]() |
| `i2c_stm32_rtio_complete()` | Signals completion of an async RTIO request | [drivers/i2c/i2c_stm32_rtio.c:158-167]() |
| `z_add_timeout()` | Adds a kernel timeout for async operation tracking | [kernel/timeout.c:138-140]() |
| `siwx91x_udma_fill_sg_descs()` | Populates hardware descriptors for Scatter-Gather | [drivers/dma/dma_silabs_siwx91x_udma.c:195-197]() |

Sources: [drivers/i2c/i2c_stm32_v2.c:158-185](), [drivers/i2c/i2c_stm32_rtio.c:158-167](), [kernel/timeout.c:138-140](), [drivers/dma/dma_silabs_siwx91x_udma.c:195-227]()

---

# Page: Peripheral Drivers

# Peripheral Drivers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [boards/st/nucleo_n657x0_q/nucleo_n657x0_q_stm32n657xx_sb.dts](boards/st/nucleo_n657x0_q/nucleo_n657x0_q_stm32n657xx_sb.dts)
- [boards/st/stm32n6570_dk/stm32n6570_dk_stm32n657xx_fsbl.dts](boards/st/stm32n6570_dk/stm32n6570_dk_stm32n657xx_fsbl.dts)
- [boards/st/stm32n6570_dk/stm32n6570_dk_stm32n657xx_sb.dts](boards/st/stm32n6570_dk/stm32n6570_dk_stm32n657xx_sb.dts)
- [doc/build/dts/bindings-upstream.rst](doc/build/dts/bindings-upstream.rst)
- [doc/releases/migration-guide-4.4.rst](doc/releases/migration-guide-4.4.rst)
- [doc/releases/release-notes-4.4.rst](doc/releases/release-notes-4.4.rst)
- [drivers/display/Kconfig.stm32_ltdc](drivers/display/Kconfig.stm32_ltdc)
- [drivers/flash/Kconfig.stm32_xspi](drivers/flash/Kconfig.stm32_xspi)
- [drivers/flash/flash_stm32_ospi.c](drivers/flash/flash_stm32_ospi.c)
- [drivers/flash/flash_stm32_qspi.c](drivers/flash/flash_stm32_qspi.c)
- [drivers/flash/flash_stm32_xspi.c](drivers/flash/flash_stm32_xspi.c)
- [drivers/flash/flash_stm32_xspi.h](drivers/flash/flash_stm32_xspi.h)
- [drivers/flash/flash_stm32h7x.c](drivers/flash/flash_stm32h7x.c)
- [drivers/i2c/Kconfig.stm32](drivers/i2c/Kconfig.stm32)
- [drivers/i2c/i2c_stm32.c](drivers/i2c/i2c_stm32.c)
- [drivers/i2c/i2c_stm32.h](drivers/i2c/i2c_stm32.h)
- [drivers/i2c/i2c_stm32_common.c](drivers/i2c/i2c_stm32_common.c)
- [drivers/i2c/i2c_stm32_rtio.c](drivers/i2c/i2c_stm32_rtio.c)
- [drivers/i2c/i2c_stm32_v1.c](drivers/i2c/i2c_stm32_v1.c)
- [drivers/i2c/i2c_stm32_v1_rtio.c](drivers/i2c/i2c_stm32_v1_rtio.c)
- [drivers/i2c/i2c_stm32_v2.c](drivers/i2c/i2c_stm32_v2.c)
- [drivers/i2c/i2c_stm32_v2_rtio.c](drivers/i2c/i2c_stm32_v2_rtio.c)
- [drivers/i2s/Kconfig.siwx91x](drivers/i2s/Kconfig.siwx91x)
- [drivers/i2s/Kconfig.stm32](drivers/i2s/Kconfig.stm32)
- [drivers/memc/Kconfig.stm32](drivers/memc/Kconfig.stm32)
- [drivers/memc/memc_stm32_xspi_psram.c](drivers/memc/memc_stm32_xspi_psram.c)
- [drivers/mspi/mspi_stm32.h](drivers/mspi/mspi_stm32.h)
- [drivers/mspi/mspi_stm32_ospi.c](drivers/mspi/mspi_stm32_ospi.c)
- [drivers/mspi/mspi_stm32_qspi.c](drivers/mspi/mspi_stm32_qspi.c)
- [drivers/mspi/mspi_stm32_xspi.c](drivers/mspi/mspi_stm32_xspi.c)
- [drivers/spi/Kconfig.max32](drivers/spi/Kconfig.max32)
- [drivers/spi/Kconfig.stm32](drivers/spi/Kconfig.stm32)
- [drivers/spi/spi_max32.c](drivers/spi/spi_max32.c)
- [drivers/video/CMakeLists.txt](drivers/video/CMakeLists.txt)
- [drivers/video/Kconfig](drivers/video/Kconfig)
- [drivers/video/Kconfig.arducam_mega](drivers/video/Kconfig.arducam_mega)
- [drivers/video/Kconfig.hm01b0](drivers/video/Kconfig.hm01b0)
- [drivers/video/Kconfig.imx219](drivers/video/Kconfig.imx219)
- [drivers/video/Kconfig.sw_generator](drivers/video/Kconfig.sw_generator)
- [drivers/video/hm01b0.c](drivers/video/hm01b0.c)
- [drivers/video/hm0360.c](drivers/video/hm0360.c)
- [drivers/video/imx219.c](drivers/video/imx219.c)
- [drivers/video/imx335.c](drivers/video/imx335.c)
- [drivers/video/ov5640.c](drivers/video/ov5640.c)
- [drivers/video/video_arducam_mega.c](drivers/video/video_arducam_mega.c)
- [drivers/video/video_common.c](drivers/video/video_common.c)
- [drivers/video/video_ctrls.c](drivers/video/video_ctrls.c)
- [drivers/video/video_ctrls.h](drivers/video/video_ctrls.h)
- [drivers/video/video_emul_imager.c](drivers/video/video_emul_imager.c)
- [drivers/video/video_mcux_csi.c](drivers/video/video_mcux_csi.c)
- [drivers/video/video_stm32_dcmi.c](drivers/video/video_stm32_dcmi.c)
- [drivers/video/video_stm32_dcmipp.c](drivers/video/video_stm32_dcmipp.c)
- [drivers/video/video_sw_generator.c](drivers/video/video_sw_generator.c)
- [drivers/video/video_sw_generator_input/color_bar.jpg](drivers/video/video_sw_generator_input/color_bar.jpg)
- [drivers/video/video_sw_generator_input/color_bar.png](drivers/video/video_sw_generator_input/color_bar.png)
- [drivers/video/video_sw_generator_input/color_bar_hflip.jpg](drivers/video/video_sw_generator_input/color_bar_hflip.jpg)
- [drivers/video/video_sw_generator_input/color_bar_hflip.png](drivers/video/video_sw_generator_input/color_bar_hflip.png)
- [dts/bindings/flash_controller/st,stm32-xspi-nor.yaml](dts/bindings/flash_controller/st,stm32-xspi-nor.yaml)
- [dts/bindings/ospi/st,stm32-ospi.yaml](dts/bindings/ospi/st,stm32-ospi.yaml)
- [dts/bindings/video/arducam,mega.yaml](dts/bindings/video/arducam,mega.yaml)
- [dts/bindings/video/sony,imx219.yaml](dts/bindings/video/sony,imx219.yaml)
- [dts/bindings/xspi/st,stm32-xspim.yaml](dts/bindings/xspi/st,stm32-xspim.yaml)
- [include/zephyr/drivers/video-controls.h](include/zephyr/drivers/video-controls.h)
- [include/zephyr/drivers/video.h](include/zephyr/drivers/video.h)
- [include/zephyr/drivers/video/arducam_mega.h](include/zephyr/drivers/video/arducam_mega.h)
- [include/zephyr/sys/set.h](include/zephyr/sys/set.h)
- [include/zephyr/video/video.h](include/zephyr/video/video.h)
- [lib/utils/CMakeLists.txt](lib/utils/CMakeLists.txt)
- [lib/utils/set.c](lib/utils/set.c)
- [samples/drivers/video/capture/CMakeLists.txt](samples/drivers/video/capture/CMakeLists.txt)
- [samples/drivers/video/capture/Kconfig](samples/drivers/video/capture/Kconfig)
- [samples/drivers/video/capture/src/main.c](samples/drivers/video/capture/src/main.c)
- [samples/drivers/video/capture/src/transform.h](samples/drivers/video/capture/src/transform.h)
- [soc/st/stm32/common/CMakeLists.txt](soc/st/stm32/common/CMakeLists.txt)
- [soc/st/stm32/common/Kconfig](soc/st/stm32/common/Kconfig)
- [tests/drivers/spi/spi_controller_peripheral/Kconfig](tests/drivers/spi/spi_controller_peripheral/Kconfig)
- [tests/drivers/spi/spi_controller_peripheral/boards/apard32690_max32690_m4.conf](tests/drivers/spi/spi_controller_peripheral/boards/apard32690_max32690_m4.conf)
- [tests/drivers/spi/spi_controller_peripheral/boards/apard32690_max32690_m4.overlay](tests/drivers/spi/spi_controller_peripheral/boards/apard32690_max32690_m4.overlay)
- [tests/drivers/spi/spi_controller_peripheral/boards/esp32_devkitc_procpu.conf](tests/drivers/spi/spi_controller_peripheral/boards/esp32_devkitc_procpu.conf)
- [tests/drivers/spi/spi_controller_peripheral/boards/esp32_devkitc_procpu.overlay](tests/drivers/spi/spi_controller_peripheral/boards/esp32_devkitc_procpu.overlay)
- [tests/drivers/spi/spi_controller_peripheral/boards/esp32p4_function_ev_board_hpcore.conf](tests/drivers/spi/spi_controller_peripheral/boards/esp32p4_function_ev_board_hpcore.conf)
- [tests/drivers/spi/spi_controller_peripheral/boards/esp32p4_function_ev_board_hpcore.overlay](tests/drivers/spi/spi_controller_peripheral/boards/esp32p4_function_ev_board_hpcore.overlay)
- [tests/drivers/spi/spi_controller_peripheral/boards/esp32s2_saola.conf](tests/drivers/spi/spi_controller_peripheral/boards/esp32s2_saola.conf)
- [tests/drivers/spi/spi_controller_peripheral/boards/esp32s2_saola.overlay](tests/drivers/spi/spi_controller_peripheral/boards/esp32s2_saola.overlay)
- [tests/drivers/spi/spi_controller_peripheral/boards/esp32s3_devkitc_procpu.conf](tests/drivers/spi/spi_controller_peripheral/boards/esp32s3_devkitc_procpu.conf)
- [tests/drivers/spi/spi_controller_peripheral/boards/esp32s3_devkitc_procpu.overlay](tests/drivers/spi/spi_controller_peripheral/boards/esp32s3_devkitc_procpu.overlay)
- [tests/drivers/spi/spi_controller_peripheral/half-duplex.overlay](tests/drivers/spi/spi_controller_peripheral/half-duplex.overlay)
- [tests/drivers/spi/spi_controller_peripheral/src/main.c](tests/drivers/spi/spi_controller_peripheral/src/main.c)
- [tests/drivers/spi/spi_controller_peripheral/testcase.yaml](tests/drivers/spi/spi_controller_peripheral/testcase.yaml)
- [tests/drivers/spi/spi_loopback/boards/apard32690_max32690_m4.conf](tests/drivers/spi/spi_loopback/boards/apard32690_max32690_m4.conf)
- [tests/drivers/spi/spi_loopback/boards/apard32690_max32690_m4.overlay](tests/drivers/spi/spi_loopback/boards/apard32690_max32690_m4.overlay)
- [tests/drivers/spi/spi_loopback/overlay-max32-spi-dma.conf](tests/drivers/spi/spi_loopback/overlay-max32-spi-dma.conf)
- [tests/drivers/spi/spi_loopback/overlay-max32-spi-rtio-dma.conf](tests/drivers/spi/spi_loopback/overlay-max32-spi-rtio-dma.conf)
- [tests/drivers/spi/spi_loopback/src/spi_rtio.c](tests/drivers/spi/spi_loopback/src/spi_rtio.c)
- [tests/drivers/video/api/CMakeLists.txt](tests/drivers/video/api/CMakeLists.txt)
- [tests/drivers/video/api/src/video_common.c](tests/drivers/video/api/src/video_common.c)
- [tests/drivers/video/api/src/video_formats.c](tests/drivers/video/api/src/video_formats.c)
- [tests/drivers/video/test_pattern/src/main.c](tests/drivers/video/test_pattern/src/main.c)

</details>



## Purpose and Scope

This document details specific peripheral driver implementations across communication interfaces (UART, I2C, SPI, I3C), storage controllers (QSPI/OSPI/XSPI flash), video capture (DCMI/DCMIPP), audio interfaces (I2S/SAI), and general-purpose peripherals (ADC, GPIO, PWM, RTC, Watchdog). Each driver implements the APIs defined in the Device Driver Framework ([Driver API Patterns and Registration](#5.1)) and integrates with clock control ([Clock Control Subsystem](#5.2)), power management ([Power Management Integration](#5.3)), and DMA subsystems ([DMA and Interrupt Handling](#5.4)).

For vendor HAL integration patterns, see NXP MCUX SDK ([NXP MCUX SDK Integration](#4.1)), STM32 HAL/LL ([STM32 HAL and LL Drivers](#4.2)), and Silicon Labs WiseConnect ([Silicon Labs WiseConnect Integration](#4.3)). For higher-level networking and graphics drivers, see Networking Stack ([Networking Stack](#7)) and Graphics/Display ([Graphics and Display](#8)).

---

## Communication Drivers (UART, I2C, SPI, I3C)

Zephyr provides a unified interface for serial communication, supporting polling, interrupt-driven, and asynchronous (DMA-based) I/O.

### I2C and RTIO Integration
The STM32 I2C driver supports standard master/slave operations and integrates with the **RTIO (Real-Time I/O)** subsystem to enable non-blocking, asynchronous transfers [drivers/i2c/i2c_stm32_rtio.c:142-156](). It utilizes `struct i2c_rtio` for context management and supports "reload mode" on STM32 V2 peripherals to handle multi-message transfers without intermediate stop conditions [drivers/i2c/i2c_stm32_rtio.c:101-109]().

### SPI and MAX32 Implementation
The MAX32 SPI driver demonstrates integration with the `spi_context` framework [drivers/spi/spi_max32.c:27-28](). It supports half-duplex, dual, and quad modes [drivers/spi/spi_max32.c:135-158](). DMA support is managed through `max32_spi_dma_config`, allowing high-speed transfers with minimal CPU overhead [drivers/spi/spi_max32.c:32-38]().

For details, see [UART, I2C, SPI, and I3C Drivers](#6.1).

**Sources:** [drivers/i2c/i2c_stm32_v2.c:1-31](), [drivers/i2c/i2c_stm32_rtio.c:1-25](), [drivers/spi/spi_max32.c:1-26]().

---

## Flash Memory Controllers

Zephyr supports a wide array of flash controllers, including QSPI, OSPI, and XSPI, often utilizing **SFDP (Serial Flash Discoverable Parameters)** for automatic configuration [drivers/flash/flash_stm32_xspi.c:233-242]().

### XSPI and MSPI
The STM32 XSPI driver supports eXtended SPI interfaces, providing high-bandwidth access to external NOR flash [drivers/flash/flash_stm32_xspi.c:1-14](). Additionally, the **MSPI (Multi-SPI)** driver class provides a generic interface for controllers that can act as SPI, Dual-SPI, Quad-SPI, or Octo-SPI [drivers/mspi/mspi_stm32_ospi.c:21-31](). These drivers support **Memory-Mapped Mode**, allowing the CPU to execute code directly from external flash (XIP) [drivers/mspi/mspi_stm32_ospi.c:179-185]().

For details, see [Flash Memory Controllers](#6.2).

**Sources:** [drivers/flash/flash_stm32_xspi.c:49-50](), [drivers/mspi/mspi_stm32_ospi.c:1-13](), [doc/releases/release-notes-4.4.rst:85-89]().

---

## Video Capture Subsystem

The video subsystem provides a standardized API for camera interfaces and pixel processing pipelines [include/zephyr/drivers/video.h:18-25]().

### Video Pipeline Architecture
The STM32 DCMIPP (Digital Camera and Memory Interface Pixel Pipeline) driver manages complex data flows, including frame capture, decimation, and format conversion [drivers/video/video_stm32_dcmipp.c:1-20](). It utilizes a buffer management system where `video_buffer` structures are queued in `fifo_in` and retrieved from `fifo_out` upon completion [include/zephyr/drivers/video.h:146-173]().

```mermaid
graph TD
    subgraph "Video API [include/zephyr/drivers/video.h]"
        V_API["video_dequeue() / video_enqueue()"]
        V_BUF["struct video_buffer"]
    end

    subgraph "DCMIPP Driver [drivers/video/video_stm32_dcmipp.c]"
        PIPE["Pixel Pipeline (Pipe 0/1/2)"]
        DMA_M["DMA Buffer Management"]
        IRQ_H["HAL_DCMIPP_PIPE_FrameEventCallback()"]
    end

    V_API --> DMA_M
    DMA_M --> PIPE
    PIPE --> IRQ_H
    IRQ_H --> V_BUF
```

For details, see [Video Capture Subsystem](#6.3).

**Sources:** [include/zephyr/drivers/video.h:47-64](), [drivers/video/video_stm32_dcmipp.c:1-20]().

---

## Audio and Analog Peripherals

### I2S and Audio Streaming
The I2S (Inter-IC Sound) API facilitates digital audio streaming. Drivers for STM32 SAI (Serial Audio Interface) manage DMA-based transfers to ensure jitter-free audio playback and recording [drivers/i2s/Kconfig.stm32:1-10]().

### ADC, GPIO, and PWM
General-purpose peripherals provide the interface to the physical world:
*   **ADC**: Supports multi-channel sampling and hardware oversampling [drivers/adc/adc_stm32.c:692-700]().
*   **GPIO**: Implements pin configuration and interrupt management via EXTI [drivers/gpio/gpio_stm32.c:1-10]().
*   **PWM**: Used for motor control and LED dimming [drivers/pwm/Kconfig:1-10]().

For details, see [I2S Audio Interfaces](#6.4) and [ADC, GPIO, and PWM Peripherals](#6.5).

**Sources:** [drivers/i2s/Kconfig.stm32:1-10](), [drivers/adc/adc_stm32.c:1-20]().

---

## Watchdog and RTC Drivers

System stability and timekeeping are managed by Watchdog and Real-Time Clock (RTC) drivers.
*   **Watchdog (WDT)**: Prevents system lockups by requiring periodic "feeds" [doc/releases/release-notes-4.4.rst:67-68]().
*   **RTC**: Maintains wall-clock time and provides wake-up interrupts from low-power states [drivers/rtc/Kconfig:1-10]().

For details, see [Watchdog and RTC Drivers](#6.6).

**Sources:** [doc/releases/release-notes-4.4.rst:67-68](), [drivers/rtc/Kconfig:1-10]().

---

## Peripheral Driver Map

The following diagram maps high-level peripheral categories to their primary driver implementation files and entities.

```mermaid
graph LR
    subgraph "Natural Language Space"
        COMM["Serial Communication"]
        STOR["Flash Storage"]
        AUD["Digital Audio"]
        VID["Video Capture"]
    end

    subgraph "Code Entity Space"
        I2C_DRV["drivers/i2c/i2c_stm32_v2.c<br/>(I2C_TypeDef)"]
        SPI_DRV["drivers/spi/spi_max32.c<br/>(mxc_spi_regs_t)"]
        FLASH_DRV["drivers/flash/flash_stm32_xspi.c<br/>(XSPI_RegularCmdTypeDef)"]
        SAI_DRV["drivers/i2s/i2s_stm32_sai.c<br/>(SAI_HandleTypeDef)"]
        DCMI_DRV["drivers/video/video_stm32_dcmipp.c<br/>(DCMIPP_HandleTypeDef)"]
    end

    COMM --> I2C_DRV
    COMM --> SPI_DRV
    STOR --> FLASH_DRV
    AUD --> SAI_DRV
    VID --> DCMI_DRV
```

**Sources:** [drivers/i2c/i2c_stm32_v2.c:19](), [drivers/spi/spi_max32.c:41](), [drivers/flash/flash_stm32_xspi.c:65](), [drivers/video/video_stm32_dcmipp.c:1-20]().

---

# Page: UART, I2C, SPI, and I3C Drivers

# UART, I2C, SPI, and I3C Drivers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.clang-format](.clang-format)
- [drivers/clock_control/clock_control_mcux_sim.c](drivers/clock_control/clock_control_mcux_sim.c)
- [drivers/display/Kconfig.stm32_ltdc](drivers/display/Kconfig.stm32_ltdc)
- [drivers/gpio/Kconfig.nrfx](drivers/gpio/Kconfig.nrfx)
- [drivers/gpio/gpio_nrfx.c](drivers/gpio/gpio_nrfx.c)
- [drivers/i2c/Kconfig.dw](drivers/i2c/Kconfig.dw)
- [drivers/i2c/Kconfig.mcux](drivers/i2c/Kconfig.mcux)
- [drivers/i2c/Kconfig.rts5912](drivers/i2c/Kconfig.rts5912)
- [drivers/i2c/Kconfig.stm32](drivers/i2c/Kconfig.stm32)
- [drivers/i2c/i2c_ambiq.c](drivers/i2c/i2c_ambiq.c)
- [drivers/i2c/i2c_bitbang.c](drivers/i2c/i2c_bitbang.c)
- [drivers/i2c/i2c_cc13xx_cc26xx.c](drivers/i2c/i2c_cc13xx_cc26xx.c)
- [drivers/i2c/i2c_cc23x0.c](drivers/i2c/i2c_cc23x0.c)
- [drivers/i2c/i2c_dw.c](drivers/i2c/i2c_dw.c)
- [drivers/i2c/i2c_dw.h](drivers/i2c/i2c_dw.h)
- [drivers/i2c/i2c_dw_registers.h](drivers/i2c/i2c_dw_registers.h)
- [drivers/i2c/i2c_gecko.c](drivers/i2c/i2c_gecko.c)
- [drivers/i2c/i2c_imx.c](drivers/i2c/i2c_imx.c)
- [drivers/i2c/i2c_infineon.c](drivers/i2c/i2c_infineon.c)
- [drivers/i2c/i2c_mcux_flexcomm.c](drivers/i2c/i2c_mcux_flexcomm.c)
- [drivers/i2c/i2c_mcux_lpi2c.c](drivers/i2c/i2c_mcux_lpi2c.c)
- [drivers/i2c/i2c_mcux_lpi2c_rtio.c](drivers/i2c/i2c_mcux_lpi2c_rtio.c)
- [drivers/i2c/i2c_realtek_rts5912.c](drivers/i2c/i2c_realtek_rts5912.c)
- [drivers/i2c/i2c_rv32m1_lpi2c.c](drivers/i2c/i2c_rv32m1_lpi2c.c)
- [drivers/i2c/i2c_sedi.c](drivers/i2c/i2c_sedi.c)
- [drivers/i2c/i2c_shell.c](drivers/i2c/i2c_shell.c)
- [drivers/i2c/i2c_stm32.c](drivers/i2c/i2c_stm32.c)
- [drivers/i2c/i2c_stm32.h](drivers/i2c/i2c_stm32.h)
- [drivers/i2c/i2c_stm32_common.c](drivers/i2c/i2c_stm32_common.c)
- [drivers/i2c/i2c_stm32_rtio.c](drivers/i2c/i2c_stm32_rtio.c)
- [drivers/i2c/i2c_stm32_v1.c](drivers/i2c/i2c_stm32_v1.c)
- [drivers/i2c/i2c_stm32_v1_rtio.c](drivers/i2c/i2c_stm32_v1_rtio.c)
- [drivers/i2c/i2c_stm32_v2.c](drivers/i2c/i2c_stm32_v2.c)
- [drivers/i2c/i2c_stm32_v2_rtio.c](drivers/i2c/i2c_stm32_v2_rtio.c)
- [drivers/i2s/Kconfig.siwx91x](drivers/i2s/Kconfig.siwx91x)
- [drivers/i2s/Kconfig.stm32](drivers/i2s/Kconfig.stm32)
- [drivers/i3c/CMakeLists.txt](drivers/i3c/CMakeLists.txt)
- [drivers/i3c/Kconfig](drivers/i3c/Kconfig)
- [drivers/i3c/Kconfig.cdns](drivers/i3c/Kconfig.cdns)
- [drivers/i3c/i3c_cdns.c](drivers/i3c/i3c_cdns.c)
- [drivers/i3c/i3c_common.c](drivers/i3c/i3c_common.c)
- [drivers/i3c/i3c_dw.c](drivers/i3c/i3c_dw.c)
- [drivers/i3c/i3c_max32.c](drivers/i3c/i3c_max32.c)
- [drivers/i3c/i3c_mcux.c](drivers/i3c/i3c_mcux.c)
- [drivers/i3c/i3c_npcx.c](drivers/i3c/i3c_npcx.c)
- [drivers/i3c/i3c_renesas_ra.c](drivers/i3c/i3c_renesas_ra.c)
- [drivers/i3c/i3c_stm32.c](drivers/i3c/i3c_stm32.c)
- [drivers/i3c/i3cm_it51xxx.c](drivers/i3c/i3cm_it51xxx.c)
- [drivers/mbox/mbox_nxp_imx_mu.c](drivers/mbox/mbox_nxp_imx_mu.c)
- [drivers/pinctrl/pinctrl_nxp_port.c](drivers/pinctrl/pinctrl_nxp_port.c)
- [drivers/serial/CMakeLists.txt](drivers/serial/CMakeLists.txt)
- [drivers/serial/Kconfig](drivers/serial/Kconfig)
- [drivers/serial/Kconfig.bee](drivers/serial/Kconfig.bee)
- [drivers/serial/Kconfig.esp32](drivers/serial/Kconfig.esp32)
- [drivers/serial/Kconfig.mchp](drivers/serial/Kconfig.mchp)
- [drivers/serial/Kconfig.renesas_ra](drivers/serial/Kconfig.renesas_ra)
- [drivers/serial/Kconfig.rpmsg](drivers/serial/Kconfig.rpmsg)
- [drivers/serial/lpuart_esp32.c](drivers/serial/lpuart_esp32.c)
- [drivers/serial/serial_esp32_usb.c](drivers/serial/serial_esp32_usb.c)
- [drivers/serial/uart_altera.c](drivers/serial/uart_altera.c)
- [drivers/serial/uart_bee.c](drivers/serial/uart_bee.c)
- [drivers/serial/uart_ene_kb106x.c](drivers/serial/uart_ene_kb106x.c)
- [drivers/serial/uart_ene_kb1200.c](drivers/serial/uart_ene_kb1200.c)
- [drivers/serial/uart_esp32.c](drivers/serial/uart_esp32.c)
- [drivers/serial/uart_infineon.c](drivers/serial/uart_infineon.c)
- [drivers/serial/uart_infineon_pdl.c](drivers/serial/uart_infineon_pdl.c)
- [drivers/serial/uart_intel_lw.c](drivers/serial/uart_intel_lw.c)
- [drivers/serial/uart_lpc11u6x.c](drivers/serial/uart_lpc11u6x.c)
- [drivers/serial/uart_mchp_dbgu_g1.c](drivers/serial/uart_mchp_dbgu_g1.c)
- [drivers/serial/uart_mchp_sercom_g1.c](drivers/serial/uart_mchp_sercom_g1.c)
- [drivers/serial/uart_mcux_flexcomm.c](drivers/serial/uart_mcux_flexcomm.c)
- [drivers/serial/uart_mcux_iuart.c](drivers/serial/uart_mcux_iuart.c)
- [drivers/serial/uart_mcux_lpuart.c](drivers/serial/uart_mcux_lpuart.c)
- [drivers/serial/uart_renesas_ra_sau.c](drivers/serial/uart_renesas_ra_sau.c)
- [drivers/serial/uart_rpmsg.c](drivers/serial/uart_rpmsg.c)
- [drivers/spi/CMakeLists.txt](drivers/spi/CMakeLists.txt)
- [drivers/spi/Kconfig](drivers/spi/Kconfig)
- [drivers/spi/Kconfig.ameba](drivers/spi/Kconfig.ameba)
- [drivers/spi/Kconfig.infineon](drivers/spi/Kconfig.infineon)
- [drivers/spi/Kconfig.max32](drivers/spi/Kconfig.max32)
- [drivers/spi/Kconfig.mchp](drivers/spi/Kconfig.mchp)
- [drivers/spi/Kconfig.nrfx](drivers/spi/Kconfig.nrfx)
- [drivers/spi/Kconfig.stm32](drivers/spi/Kconfig.stm32)
- [drivers/spi/Kconfig.xlnx_zynqmp_gqspi](drivers/spi/Kconfig.xlnx_zynqmp_gqspi)
- [drivers/spi/spi_ameba.c](drivers/spi/spi_ameba.c)
- [drivers/spi/spi_infineon_pdl.c](drivers/spi/spi_infineon_pdl.c)
- [drivers/spi/spi_max32.c](drivers/spi/spi_max32.c)
- [drivers/spi/spi_mchp_flexcom_g1.c](drivers/spi/spi_mchp_flexcom_g1.c)
- [drivers/spi/spi_mchp_sercom_g1.c](drivers/spi/spi_mchp_sercom_g1.c)
- [drivers/spi/spi_mcux_flexcomm.c](drivers/spi/spi_mcux_flexcomm.c)
- [drivers/spi/spi_nrfx_spi.c](drivers/spi/spi_nrfx_spi.c)
- [drivers/spi/spi_nrfx_spim.c](drivers/spi/spi_nrfx_spim.c)
- [drivers/spi/spi_nrfx_spim_common.c](drivers/spi/spi_nrfx_spim_common.c)
- [drivers/spi/spi_nrfx_spim_common.h](drivers/spi/spi_nrfx_spim_common.h)
- [drivers/spi/spi_nrfx_spim_rtio.c](drivers/spi/spi_nrfx_spim_rtio.c)
- [drivers/spi/spi_nxp_lpspi/spi_nxp_lpspi_common.c](drivers/spi/spi_nxp_lpspi/spi_nxp_lpspi_common.c)
- [drivers/spi/spi_nxp_lpspi/spi_nxp_lpspi_priv.h](drivers/spi/spi_nxp_lpspi/spi_nxp_lpspi_priv.h)
- [drivers/spi/spi_stm32.c](drivers/spi/spi_stm32.c)
- [drivers/spi/spi_stm32.h](drivers/spi/spi_stm32.h)
- [drivers/spi/spi_xlnx_zynqmp_gqspi.c](drivers/spi/spi_xlnx_zynqmp_gqspi.c)
- [drivers/timer/Kconfig.nrf_grtc](drivers/timer/Kconfig.nrf_grtc)
- [drivers/timer/nrf_rtc_timer.c](drivers/timer/nrf_rtc_timer.c)
- [dts/arm/xilinx/zynqmp.dtsi](dts/arm/xilinx/zynqmp.dtsi)
- [dts/bindings/i2c/intel,sedi-i2c.yaml](dts/bindings/i2c/intel,sedi-i2c.yaml)
- [dts/bindings/i2c/snps,designware-i2c.yaml](dts/bindings/i2c/snps,designware-i2c.yaml)
- [dts/bindings/i3c/i3c-controller.yaml](dts/bindings/i3c/i3c-controller.yaml)
- [dts/bindings/misc/renesas,ra-sau-channel.yaml](dts/bindings/misc/renesas,ra-sau-channel.yaml)
- [dts/bindings/misc/renesas,ra-sau.yaml](dts/bindings/misc/renesas,ra-sau.yaml)
- [dts/bindings/serial/realtek,bee-uart.yaml](dts/bindings/serial/realtek,bee-uart.yaml)
- [dts/bindings/serial/renesas,ra-uart-sau.yaml](dts/bindings/serial/renesas,ra-uart-sau.yaml)
- [dts/bindings/serial/rpmsg-uart.yaml](dts/bindings/serial/rpmsg-uart.yaml)
- [dts/bindings/spi/xlnx,zynqmp-qspi-1.0.yaml](dts/bindings/spi/xlnx,zynqmp-qspi-1.0.yaml)
- [include/zephyr/drivers/i3c.h](include/zephyr/drivers/i3c.h)
- [include/zephyr/drivers/i3c/devicetree.h](include/zephyr/drivers/i3c/devicetree.h)
- [include/zephyr/drivers/i3c/target_device.h](include/zephyr/drivers/i3c/target_device.h)
- [kernel/include/wait_q.h](kernel/include/wait_q.h)
- [modules/hal_nordic/nrfx/Kconfig](modules/hal_nordic/nrfx/Kconfig)
- [modules/hal_nordic/nrfx/nrfx_kconfig.h](modules/hal_nordic/nrfx/nrfx_kconfig.h)
- [samples/boards/nordic/nrfx/prj.conf](samples/boards/nordic/nrfx/prj.conf)
- [samples/subsys/usb/uac2_explicit_feedback/boards/nrf54h20dk_nrf54h20_cpuapp.conf](samples/subsys/usb/uac2_explicit_feedback/boards/nrf54h20dk_nrf54h20_cpuapp.conf)
- [soc/nuvoton/npcx/common/npcxn/include/reg_def.h](soc/nuvoton/npcx/common/npcxn/include/reg_def.h)
- [soc/nxp/imx/imx8m/a53/mmu_regions.c](soc/nxp/imx/imx8m/a53/mmu_regions.c)
- [soc/nxp/imx/imx9/imx91/mmu_regions.c](soc/nxp/imx/imx9/imx91/mmu_regions.c)
- [soc/nxp/imx/imx9/imx93/a55/mmu_regions.c](soc/nxp/imx/imx9/imx93/a55/mmu_regions.c)
- [tests/drivers/build_all/i3c/prj.conf](tests/drivers/build_all/i3c/prj.conf)
- [tests/drivers/spi/spi_controller_peripheral/Kconfig](tests/drivers/spi/spi_controller_peripheral/Kconfig)
- [tests/drivers/spi/spi_controller_peripheral/boards/apard32690_max32690_m4.conf](tests/drivers/spi/spi_controller_peripheral/boards/apard32690_max32690_m4.conf)
- [tests/drivers/spi/spi_controller_peripheral/boards/apard32690_max32690_m4.overlay](tests/drivers/spi/spi_controller_peripheral/boards/apard32690_max32690_m4.overlay)
- [tests/drivers/spi/spi_controller_peripheral/boards/esp32_devkitc_procpu.conf](tests/drivers/spi/spi_controller_peripheral/boards/esp32_devkitc_procpu.conf)
- [tests/drivers/spi/spi_controller_peripheral/boards/esp32_devkitc_procpu.overlay](tests/drivers/spi/spi_controller_peripheral/boards/esp32_devkitc_procpu.overlay)
- [tests/drivers/spi/spi_controller_peripheral/boards/esp32p4_function_ev_board_hpcore.conf](tests/drivers/spi/spi_controller_peripheral/boards/esp32p4_function_ev_board_hpcore.conf)
- [tests/drivers/spi/spi_controller_peripheral/boards/esp32p4_function_ev_board_hpcore.overlay](tests/drivers/spi/spi_controller_peripheral/boards/esp32p4_function_ev_board_hpcore.overlay)
- [tests/drivers/spi/spi_controller_peripheral/boards/esp32s2_saola.conf](tests/drivers/spi/spi_controller_peripheral/boards/esp32s2_saola.conf)
- [tests/drivers/spi/spi_controller_peripheral/boards/esp32s2_saola.overlay](tests/drivers/spi/spi_controller_peripheral/boards/esp32s2_saola.overlay)
- [tests/drivers/spi/spi_controller_peripheral/boards/esp32s3_devkitc_procpu.conf](tests/drivers/spi/spi_controller_peripheral/boards/esp32s3_devkitc_procpu.conf)
- [tests/drivers/spi/spi_controller_peripheral/boards/esp32s3_devkitc_procpu.overlay](tests/drivers/spi/spi_controller_peripheral/boards/esp32s3_devkitc_procpu.overlay)
- [tests/drivers/spi/spi_controller_peripheral/half-duplex.overlay](tests/drivers/spi/spi_controller_peripheral/half-duplex.overlay)
- [tests/drivers/spi/spi_controller_peripheral/src/main.c](tests/drivers/spi/spi_controller_peripheral/src/main.c)
- [tests/drivers/spi/spi_controller_peripheral/testcase.yaml](tests/drivers/spi/spi_controller_peripheral/testcase.yaml)
- [tests/drivers/spi/spi_loopback/boards/apard32690_max32690_m4.conf](tests/drivers/spi/spi_loopback/boards/apard32690_max32690_m4.conf)
- [tests/drivers/spi/spi_loopback/boards/apard32690_max32690_m4.overlay](tests/drivers/spi/spi_loopback/boards/apard32690_max32690_m4.overlay)
- [tests/drivers/spi/spi_loopback/overlay-max32-spi-dma.conf](tests/drivers/spi/spi_loopback/overlay-max32-spi-dma.conf)
- [tests/drivers/spi/spi_loopback/overlay-max32-spi-rtio-dma.conf](tests/drivers/spi/spi_loopback/overlay-max32-spi-rtio-dma.conf)
- [tests/drivers/spi/spi_loopback/src/spi_rtio.c](tests/drivers/spi/spi_loopback/src/spi_rtio.c)

</details>



## Purpose and Scope

This document explains the peripheral driver implementations for serial communication interfaces (UART, I2C, SPI, and I3C) within the Zephyr RTOS. These drivers provide a standardized abstraction layer over hardware-specific registers, supporting multiple operating modes including polling, interrupt-driven, and asynchronous DMA-based transfers. While focusing on major implementations like STM32, DesignWare, and NXP, the patterns described apply across the Zephyr driver ecosystem.

For the general driver framework and initialization patterns, see [Driver API Patterns and Registration](#5.1). For clock control integration, see [Clock Control Subsystem](#5.2). For DMA configuration details, see [DMA and Interrupt Handling](#5.4).

## Serial Communication Driver Architecture

Serial drivers in Zephyr bridge portable application APIs with vendor-specific Hardware Abstraction Layers (HAL) or Low-Level (LL) libraries.

Title: Serial Driver Architecture
```mermaid
graph TB
    subgraph "Application Layer"
        APP["Application Code"]
    end
    
    subgraph "Zephyr Serial APIs"
        UART_API["UART API<br/>uart_poll_in/out<br/>uart_irq_*<br/>uart_async_*"]
        I2C_API["I2C API<br/>i2c_transfer<br/>i2c_configure"]
        SPI_API["SPI API<br/>spi_transceive<br/>spi_release"]
        I3C_API["I3C API<br/>i3c_transfer<br/>i3c_ccc_*"]
    end
    
    subgraph "Generic Driver Logic"
        SPI_CTX["spi_context.h<br/>spi_context_lock<br/>spi_context_buffers_setup"]
        I2C_RTIO["i2c_rtio.c<br/>i2c_rtio_transfer<br/>i2c_rtio_submit"]
    end
    
    subgraph "Vendor Driver Layer"
        STM32_DRV["i2c_stm32_v2.c<br/>spi_stm32.c<br/>uart_mcux_lpuart.c"]
        DW_DRV["i2c_dw.c<br/>i3c_dw.c"]
    end
    
    subgraph "Hardware Abstraction"
        LL["Low-Level Libraries<br/>stm32_ll_i2c.h<br/>fsl_lpuart.h<br/>nrfx_spim.h"]
    end
    
    APP --> UART_API
    APP --> I2C_API
    APP --> SPI_API
    
    SPI_API --> SPI_CTX
    I2C_API --> I2C_RTIO
    
    SPI_CTX --> STM32_DRV
    I2C_RTIO --> STM32_DRV
    UART_API --> STM32_DRV
    
    STM32_DRV --> LL
```
Sources: [drivers/i2c/i2c_stm32_v2.c:21-34](), [drivers/spi/spi_stm32.c:32-40](), [drivers/serial/uart_mcux_lpuart.c:13-32]()

---

## UART Driver Implementation

The UART drivers support high-speed serial communication with various hardware features like FIFO management and hardware flow control.

### UART Driver Structure
The NXP LPUART driver (`uart_mcux_lpuart.c`) and STM32 UART drivers exemplify the multi-mode approach.

*   **Polling Mode**: Synchronous byte-by-byte transfer. `mcux_lpuart_poll_in` checks `kLPUART_RxDataRegFullFlag` [drivers/serial/uart_mcux_lpuart.c:177-188]().
*   **Interrupt Mode**: Uses the peripheral ISR to fill/read FIFOs. `mcux_lpuart_fifo_fill` waits for `LPUART_STAT_TDRE_MASK` [drivers/serial/uart_mcux_lpuart.c:253-266]().
*   **Asynchronous Mode**: Utilizes DMA for zero-copy transfers. It manages `lpuart_dma_config` and `mcux_lpuart_async_data` [drivers/serial/uart_mcux_lpuart.c:55-118]().

### Power Management in UART
To prevent data corruption during low-power transitions, UART drivers implement PM locks. In `uart_mcux_lpuart.c`, `mcux_lpuart_pm_policy_state_lock_get` locks `PM_STATE_SUSPEND_TO_IDLE` and `PM_STATE_STANDBY` during active transmissions [drivers/serial/uart_mcux_lpuart.c:154-175]().

Sources: [drivers/serial/uart_mcux_lpuart.c:154-266]()

---

## I2C Driver Implementation

Zephyr's I2C drivers support standard (100kbps), fast (400kbps), and fast-plus (1Mbps) speeds.

### DesignWare I2C (DW)
The DesignWare I2C driver (`i2c_dw.c`) is widely used across Intel and other SoCs.
*   **Bus Recovery**: Implements `i2c_dw_recovery_bus` which takes a semaphore `dw->bus_sem` to safely perform recovery operations [drivers/i2c/i2c_dw.c:125-142]().
*   **Error Checking**: `i2c_dw_error_chk` reads `intr_stat` and `txabrt_src` to detect NACKs, SDA stuck low, or arbitration loss [drivers/i2c/i2c_dw.c:144-197]().
*   **DMA Integration**: Supports LPSS DMA via `i2c_dw_idma_rx_transfer`, configuring `dma_block_config` for peripheral-to-memory transfers [drivers/i2c/i2c_dw.c:247-271]().

### STM32 I2C V2 Timing Calculation
The STM32 V2 driver calculates complex timing parameters (prescaler, setup time, hold time) using `struct i2c_stm32_charac_t` for different speed frequencies [drivers/i2c/i2c_stm32_v2.c:65-128]().

Sources: [drivers/i2c/i2c_dw.c:125-271](), [drivers/i2c/i2c_stm32_v2.c:65-128]()

---

## SPI Driver Implementation

SPI drivers manage full-duplex synchronous communication. They heavily leverage `spi_context.h` to manage buffers and thread safety.

### SPI Context and Buffer Management
The `spi_context` structure is the heart of most SPI drivers (e.g., `spi_nrfx_spim.c`, `spi_max32.c`).

Title: SPI Buffer Data Flow
```mermaid
graph LR
    subgraph "SPI Request"
        TX_BUFS["spi_buf_set (TX)"]
        RX_BUFS["spi_buf_set (RX)"]
    end
    
    subgraph "spi_context Logic"
        CTX_SETUP["spi_context_buffers_setup"]
        CTX_UPDATE["spi_context_update_tx/rx"]
        CHUNK["spi_context_max_continuous_chunk"]
    end
    
    subgraph "Hardware Transfer"
        HW_START["spi_nrfx_spim_common_transfer_start"]
        DMA["DMA Controller"]
    end
    
    TX_BUFS --> CTX_SETUP
    RX_BUFS --> CTX_SETUP
    CTX_SETUP --> CHUNK
    CHUNK --> HW_START
    HW_START --> DMA
    DMA --"IRQ/Done"--> CTX_UPDATE
```
Sources: [drivers/spi/spi_nrfx_spim.c:43-79](), [drivers/spi/spi_max32.c:55-76]()

### SPI RTIO Support
Modern Zephyr SPI drivers support the RTIO (Real-Time I/O) framework for asynchronous, request-queue-based I/O.
*   **`spi_rtio_iodev_default_submit`**: Standard entry point for RTIO submissions in `spi_nrfx_spim.c` [drivers/spi/spi_nrfx_spim.c:219]().
*   **`spi_rtio` Context**: Drivers like `spi_max32.c` include a `struct spi_rtio *rtio_ctx` in their data structure to track RTIO state [drivers/spi/spi_max32.c:73-75]().

Sources: [drivers/spi/spi_nrfx_spim.c:180-222](), [drivers/spi/spi_max32.c:89-170]()

---

## I3C Driver Implementation

I3C (Improved Inter-Integrated Circuit) provides a higher-speed, lower-power alternative to I2C with backward compatibility.

### Cadence I3C Controller
The `i3c_cdns.c` driver manages complex I3C operations:
*   **Register Mapping**: Uses registers like `CONF_STATUS0` to determine hardware capabilities such as `DEV_ROLE` (Main Master, Secondary Master, or Slave) [drivers/i3c/i3c_cdns.c:23-42]().
*   **Interrupt Management**: Handles `MST_ISR` (Master Interrupt Status) for events like `MST_INT_MR_DONE` (Master Read Done) and `MST_INT_IBIR_THR` (In-Band Interrupt Receive Threshold) [drivers/i3c/i3c_cdns.c:102-122]().
*   **Command/Status FIFOs**: Manages `CMDR` (Command Register) and `IBIR` (IBI Response Register) for protocol execution and IBI handling [drivers/i3c/i3c_cdns.c:141-170]().

### Common I3C Operations
*   **Dynamic Address Assignment (DAA)**: Managed through `i3c_ccc_cmd` structures.
*   **In-Band Interrupts (IBI)**: Allows slaves to signal the master without extra wires. The Cadence driver checks `IBIR_TYPE` to distinguish between IBI, Hot-Join (HJ), and Master Request (MR) [drivers/i3c/i3c_cdns.c:166-169]().

Sources: [drivers/i3c/i3c_cdns.c:20-170]()

---

## Driver Configuration and RTIO Integration

### RTIO Integration Pattern (I2C Example)
I2C drivers are increasingly adopting RTIO for non-blocking operations. The STM32 RTIO implementation (`i2c_stm32_rtio.c`) demonstrates this:

Title: I2C RTIO Submission Path
```mermaid
sequenceDiagram
    participant APP as Application
    participant RTIO as RTIO Core
    participant DRV as i2c_stm32_rtio.c
    participant HW as I2C Hardware

    APP->>RTIO: rtio_sqe_submit(sqe)
    RTIO->>DRV: i2c_stm32_submit(dev, iodev_sqe)
    DRV->>DRV: i2c_stm32_start(dev, &status)
    DRV->>HW: i2c_stm32_msg_start()
    HW-->>DRV: ISR (Transfer Complete)
    DRV->>RTIO: i2c_rtio_complete(ctx, status)
    RTIO->>APP: Callback / CQE
```
Sources: [drivers/i2c/i2c_stm32_rtio.c:92-156](), [drivers/i2c/i2c_stm32_rtio.c:236-242]()

### Key Functions and Classes

| Driver Type | Key API Structure | Initialization Function | Important Data Struct |
| :--- | :--- | :--- | :--- |
| **UART** | `uart_driver_api` | `mcux_lpuart_init` | `mcux_lpuart_data` |
| **I2C** | `i2c_driver_api` | `i2c_stm32_init` | `i2c_stm32_data` |
| **SPI** | `spi_driver_api` | `driver_init` (NRF) | `spi_context` |
| **I3C** | `i3c_driver_api` | `i3c_cdns_init` | `i3c_cdns_data` |

Sources: [drivers/serial/uart_mcux_lpuart.c:128-146](), [drivers/i2c/i2c_stm32.h:76-145](), [drivers/spi/spi_nrfx_spim.c:15-27](), [drivers/i3c/i3c_cdns.c:1-20]()

---

# Page: Flash Memory Controllers

# Flash Memory Controllers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [boards/nxp/frdm_mcxe247/frdm_mcxe247.dts](boards/nxp/frdm_mcxe247/frdm_mcxe247.dts)
- [boards/nxp/frdm_mcxw23/frdm_mcxw23_common.dtsi](boards/nxp/frdm_mcxw23/frdm_mcxw23_common.dtsi)
- [boards/nxp/frdm_mcxw70/frdm_mcxw70.dts](boards/nxp/frdm_mcxw70/frdm_mcxw70.dts)
- [boards/nxp/frdm_mcxw71/frdm_mcxw71.dts](boards/nxp/frdm_mcxw71/frdm_mcxw71.dts)
- [boards/nxp/frdm_mcxw72/frdm_mcxw72.dts](boards/nxp/frdm_mcxw72/frdm_mcxw72.dts)
- [boards/nxp/lpcxpresso55s16/lpcxpresso55s16_common.dtsi](boards/nxp/lpcxpresso55s16/lpcxpresso55s16_common.dtsi)
- [boards/nxp/lpcxpresso55s28/lpcxpresso55s28_common.dtsi](boards/nxp/lpcxpresso55s28/lpcxpresso55s28_common.dtsi)
- [boards/nxp/lpcxpresso55s69/lpcxpresso55s69.dtsi](boards/nxp/lpcxpresso55s69/lpcxpresso55s69.dtsi)
- [boards/nxp/mcxw23_evk/mcxw23_evk_common.dtsi](boards/nxp/mcxw23_evk/mcxw23_evk_common.dtsi)
- [boards/nxp/mcxw72_evk/mcxw72_evk.dts](boards/nxp/mcxw72_evk/mcxw72_evk.dts)
- [boards/nxp/mimxrt1040_evk/mimxrt1040_evk.dts](boards/nxp/mimxrt1040_evk/mimxrt1040_evk.dts)
- [boards/nxp/mimxrt1050_evk/mimxrt1050_evk.dtsi](boards/nxp/mimxrt1050_evk/mimxrt1050_evk.dtsi)
- [boards/nxp/mimxrt1050_evk/mimxrt1050_evk_mimxrt1052_hyperflash.dts](boards/nxp/mimxrt1050_evk/mimxrt1050_evk_mimxrt1052_hyperflash.dts)
- [boards/nxp/mimxrt1060_evk/mimxrt1060_evk_mimxrt1062_hyperflash.dts](boards/nxp/mimxrt1060_evk/mimxrt1060_evk_mimxrt1062_hyperflash.dts)
- [boards/nxp/mimxrt1062_fmurt6/mimxrt1062_fmurt6.dts](boards/nxp/mimxrt1062_fmurt6/mimxrt1062_fmurt6.dts)
- [boards/nxp/mimxrt1160_evk/mimxrt1160_evk.dtsi](boards/nxp/mimxrt1160_evk/mimxrt1160_evk.dtsi)
- [boards/nxp/mimxrt1170_evk/mimxrt1170_evk.dtsi](boards/nxp/mimxrt1170_evk/mimxrt1170_evk.dtsi)
- [boards/nxp/mimxrt1170_evk/mimxrt1170_evk_mimxrt1176_cm7.dts](boards/nxp/mimxrt1170_evk/mimxrt1170_evk_mimxrt1176_cm7.dts)
- [boards/nxp/mimxrt1170_evk/mimxrt1170_evk_mimxrt1176_cm7_B.overlay](boards/nxp/mimxrt1170_evk/mimxrt1170_evk_mimxrt1176_cm7_B.overlay)
- [boards/nxp/mimxrt595_evk/mimxrt595_evk_mimxrt595s_cm33.dts](boards/nxp/mimxrt595_evk/mimxrt595_evk_mimxrt595s_cm33.dts)
- [boards/nxp/mimxrt685_evk/mimxrt685_evk_mimxrt685s_cm33.dts](boards/nxp/mimxrt685_evk/mimxrt685_evk_mimxrt685s_cm33.dts)
- [boards/nxp/rd_rw612_bga/rd_rw612_bga.dtsi](boards/nxp/rd_rw612_bga/rd_rw612_bga.dtsi)
- [boards/nxp/vmu_rt1170/vmu_rt1170-pinctrl.dtsi](boards/nxp/vmu_rt1170/vmu_rt1170-pinctrl.dtsi)
- [boards/nxp/vmu_rt1170/vmu_rt1170.dtsi](boards/nxp/vmu_rt1170/vmu_rt1170.dtsi)
- [boards/nxp/vmu_rt1170/vmu_rt1170_mimxrt1176_cm4.dts](boards/nxp/vmu_rt1170/vmu_rt1170_mimxrt1176_cm4.dts)
- [boards/nxp/vmu_rt1170/vmu_rt1170_mimxrt1176_cm7.dts](boards/nxp/vmu_rt1170/vmu_rt1170_mimxrt1176_cm7.dts)
- [boards/nxp/vmu_rt1170/vmu_rt1170_mimxrt1176_cm7_defconfig](boards/nxp/vmu_rt1170/vmu_rt1170_mimxrt1176_cm7_defconfig)
- [boards/st/nucleo_n657x0_q/nucleo_n657x0_q_stm32n657xx_sb.dts](boards/st/nucleo_n657x0_q/nucleo_n657x0_q_stm32n657xx_sb.dts)
- [boards/st/stm32n6570_dk/stm32n6570_dk_stm32n657xx_fsbl.dts](boards/st/stm32n6570_dk/stm32n6570_dk_stm32n657xx_fsbl.dts)
- [boards/st/stm32n6570_dk/stm32n6570_dk_stm32n657xx_sb.dts](boards/st/stm32n6570_dk/stm32n6570_dk_stm32n657xx_sb.dts)
- [drivers/flash/Kconfig.stm32_xspi](drivers/flash/Kconfig.stm32_xspi)
- [drivers/flash/flash_mcux_flexspi_hyperflash.c](drivers/flash/flash_mcux_flexspi_hyperflash.c)
- [drivers/flash/flash_mcux_flexspi_nor.c](drivers/flash/flash_mcux_flexspi_nor.c)
- [drivers/flash/flash_stm32_ospi.c](drivers/flash/flash_stm32_ospi.c)
- [drivers/flash/flash_stm32_qspi.c](drivers/flash/flash_stm32_qspi.c)
- [drivers/flash/flash_stm32_xspi.c](drivers/flash/flash_stm32_xspi.c)
- [drivers/flash/flash_stm32_xspi.h](drivers/flash/flash_stm32_xspi.h)
- [drivers/flash/flash_stm32h7x.c](drivers/flash/flash_stm32h7x.c)
- [drivers/ieee802154/Kconfig.mcxw](drivers/ieee802154/Kconfig.mcxw)
- [drivers/ieee802154/ieee802154_mcxw.c](drivers/ieee802154/ieee802154_mcxw.c)
- [drivers/ieee802154/ieee802154_mcxw_utils.c](drivers/ieee802154/ieee802154_mcxw_utils.c)
- [drivers/memc/Kconfig.stm32](drivers/memc/Kconfig.stm32)
- [drivers/memc/memc_stm32_xspi_psram.c](drivers/memc/memc_stm32_xspi_psram.c)
- [drivers/mspi/mspi_stm32.h](drivers/mspi/mspi_stm32.h)
- [drivers/mspi/mspi_stm32_ospi.c](drivers/mspi/mspi_stm32_ospi.c)
- [drivers/mspi/mspi_stm32_qspi.c](drivers/mspi/mspi_stm32_qspi.c)
- [drivers/mspi/mspi_stm32_xspi.c](drivers/mspi/mspi_stm32_xspi.c)
- [drivers/pwm/pwm_led_esp32.c](drivers/pwm/pwm_led_esp32.c)
- [dts/bindings/flash_controller/st,stm32-xspi-nor.yaml](dts/bindings/flash_controller/st,stm32-xspi-nor.yaml)
- [dts/bindings/misc/nxp,mcxw-hw-params.yaml](dts/bindings/misc/nxp,mcxw-hw-params.yaml)
- [dts/bindings/mtd/nxp,imx-flexspi-hyperflash.yaml](dts/bindings/mtd/nxp,imx-flexspi-hyperflash.yaml)
- [dts/bindings/mtd/nxp,imx-flexspi-nor.yaml](dts/bindings/mtd/nxp,imx-flexspi-nor.yaml)
- [dts/bindings/mtd/nxp,mcxw-ifr.yaml](dts/bindings/mtd/nxp,mcxw-ifr.yaml)
- [dts/bindings/ospi/st,stm32-ospi.yaml](dts/bindings/ospi/st,stm32-ospi.yaml)
- [dts/bindings/xspi/st,stm32-xspim.yaml](dts/bindings/xspi/st,stm32-xspim.yaml)
- [samples/net/openthread/shell/README.rst](samples/net/openthread/shell/README.rst)
- [samples/net/openthread/shell/boards/frdm_mcxw70.conf](samples/net/openthread/shell/boards/frdm_mcxw70.conf)
- [samples/net/openthread/shell/boards/frdm_mcxw70.overlay](samples/net/openthread/shell/boards/frdm_mcxw70.overlay)
- [samples/net/openthread/shell/boards/frdm_mcxw71.conf](samples/net/openthread/shell/boards/frdm_mcxw71.conf)
- [samples/net/openthread/shell/boards/frdm_mcxw71.overlay](samples/net/openthread/shell/boards/frdm_mcxw71.overlay)
- [samples/net/openthread/shell/boards/frdm_mcxw72.conf](samples/net/openthread/shell/boards/frdm_mcxw72.conf)
- [samples/net/openthread/shell/boards/mcxw72_evk.conf](samples/net/openthread/shell/boards/mcxw72_evk.conf)
- [samples/net/openthread/shell/sample.yaml](samples/net/openthread/shell/sample.yaml)
- [soc/espressif/common/Kconfig.flash](soc/espressif/common/Kconfig.flash)
- [soc/espressif/common/Kconfig.pm](soc/espressif/common/Kconfig.pm)
- [soc/espressif/common/include/power.h](soc/espressif/common/include/power.h)
- [soc/espressif/common/power.c](soc/espressif/common/power.c)
- [soc/espressif/common/poweroff.c](soc/espressif/common/poweroff.c)
- [soc/espressif/esp32/CMakeLists.txt](soc/espressif/esp32/CMakeLists.txt)
- [soc/espressif/esp32/default.ld](soc/espressif/esp32/default.ld)
- [soc/espressif/esp32/default_appcpu.ld](soc/espressif/esp32/default_appcpu.ld)
- [soc/espressif/esp32c2/CMakeLists.txt](soc/espressif/esp32c2/CMakeLists.txt)
- [soc/espressif/esp32c2/default.ld](soc/espressif/esp32c2/default.ld)
- [soc/espressif/esp32c3/CMakeLists.txt](soc/espressif/esp32c3/CMakeLists.txt)
- [soc/espressif/esp32c3/default.ld](soc/espressif/esp32c3/default.ld)
- [soc/espressif/esp32c5/CMakeLists.txt](soc/espressif/esp32c5/CMakeLists.txt)
- [soc/espressif/esp32c5/default.ld](soc/espressif/esp32c5/default.ld)
- [soc/espressif/esp32c6/default.ld](soc/espressif/esp32c6/default.ld)
- [soc/espressif/esp32h2/default.ld](soc/espressif/esp32h2/default.ld)
- [soc/espressif/esp32s2/default.ld](soc/espressif/esp32s2/default.ld)
- [soc/espressif/esp32s3/default.ld](soc/espressif/esp32s3/default.ld)
- [soc/espressif/esp32s3/default_appcpu.ld](soc/espressif/esp32s3/default_appcpu.ld)
- [soc/st/stm32/common/CMakeLists.txt](soc/st/stm32/common/CMakeLists.txt)
- [soc/st/stm32/common/Kconfig](soc/st/stm32/common/Kconfig)
- [tests/subsys/fs/littlefs/boards/mimxrt1050_evk_mimxrt1052_hyperflash.overlay](tests/subsys/fs/littlefs/boards/mimxrt1050_evk_mimxrt1052_hyperflash.overlay)

</details>



## Purpose and Scope

This document describes the flash memory controller drivers in Zephyr RTOS, with a primary focus on STM32 (QSPI, OSPI, XSPI) and NXP (FlexSPI) implementations. These controllers interface with external NOR flash memories via high-speed serial interfaces, supporting standard SPI, Quad-SPI (4 lines), Octo-SPI (8 lines), and Hexadeca-SPI (16 lines). The drivers enable both indirect command-based access and high-performance memory-mapped execution (XIP).

**Scope Coverage:**
- **STM32 Controllers:** QSPI (`flash_stm32_qspi.c`), OSPI (`flash_stm32_ospi.c`), and XSPI (`flash_stm32_xspi.c`).
- **NXP FlexSPI:** Flexible SPI controller driver (`flash_mcux_flexspi_nor.c`).
- **MSPI Abstraction:** Multi-SPI controller support (`mspi_stm32_ospi.c`, `mspi_stm32_xspi.c`).
- **Memory-Mapped Mode:** Direct CPU access for Execute-in-Place (XIP).
- **SFDP/JESD216:** Standardized flash parameter discovery.

## Flash Controller Architecture

### Controller Types and Hierarchy

Zephyr categorizes flash controllers based on their bus width and hardware capabilities. While standard SPI flash uses the generic SPI bus, QSPI/OSPI/XSPI controllers utilize dedicated hardware logic for command sequencing and memory mapping.

```mermaid
graph TB
    subgraph "NXP Ecosystem"
        FLEXSPI["FlexSPI Controller<br/>flash_mcux_flexspi_nor.c"]
        MEMC_FLEX["FlexSPI MEMC Driver<br/>memc_mcux_flexspi.c"]
    end

    subgraph "STM32 Ecosystem"
        QSPI["QSPI Controller<br/>flash_stm32_qspi.c"]
        OSPI["OSPI Controller<br/>flash_stm32_ospi.c"]
        XSPI["XSPI Controller<br/>flash_stm32_xspi.c"]
        MSPI["MSPI Abstraction Layer<br/>mspi_stm32_ospi.c"]
    end
    
    subgraph "Flash Protocols"
        1S["1-1-1 (Standard SPI)"]
        4S["1-1-4 / 1-4-4 (Quad)"]
        8S["1-1-8 / 8-8-8 (Octal)"]
        16S["Hexadeca (16-bit)"]
    end
    
    FLEXSPI --> MEMC_FLEX
    MEMC_FLEX --> 1S
    MEMC_FLEX --> 4S
    MEMC_FLEX --> 8S
    
    QSPI --> 4S
    OSPI --> 8S
    XSPI --> 16S
    MSPI --> OSPI
```

Sources: [drivers/flash/flash_mcux_flexspi_nor.c:7-16](), [drivers/flash/flash_stm32_xspi.c:9-15](), [drivers/mspi/mspi_stm32_ospi.c:9-14]()

### Core Data Structures

| Structure | Purpose | File Reference |
|-----------|---------|----------------|
| `flash_flexspi_nor_data` | Stores NXP FlexSPI LUTs, port config, and JEDEC ID. | [drivers/flash/flash_mcux_flexspi_nor.c:91-106]() |
| `flash_stm32_xspi_data` | Manages STM32 XSPI HAL handles and sync semaphores. | [drivers/flash/flash_stm32_xspi.c:115-165]() |
| `mspi_stm32_data` | Context for multi-SPI abstraction on STM32 peripherals. | [drivers/mspi/mspi_stm32_ospi.c:110-113]() |
| `XSPI_RegularCmdTypeDef` | STM32 HAL structure for defining instruction/address phases. | [drivers/flash/flash_stm32_xspi.c:65-74]() |

## Command Processing and LUTs

### Look-Up Table (LUT) Management (NXP FlexSPI)
NXP FlexSPI controllers use a hardware Look-Up Table to define command sequences. The driver pre-loads these sequences during initialization to handle standard operations like `READ`, `WRITE_ENABLE`, and `ERASE`.

```c
/* Initial LUT table for FlexSPI - flash_mcux_flexspi_nor.c:137-153 */
static const uint32_t flash_flexspi_nor_base_lut[][MEMC_FLEXSPI_CMD_PER_SEQ] = {
	[READ] = {
		FLEXSPI_LUT_SEQ(kFLEXSPI_Command_SDR, kFLEXSPI_1PAD, SPI_NOR_CMD_READ,
			kFLEXSPI_Command_RADDR_SDR, kFLEXSPI_1PAD, 24),
		FLEXSPI_LUT_SEQ(kFLEXSPI_Command_READ_SDR, kFLEXSPI_1PAD, 0x1,
			kFLEXSPI_Command_STOP, kFLEXSPI_1PAD, 0x0),
	},
	[READ_JESD216] = {
		FLEXSPI_LUT_SEQ(kFLEXSPI_Command_SDR, kFLEXSPI_1PAD, JESD216_CMD_READ_SFDP,
				kFLEXSPI_Command_RADDR_SDR, kFLEXSPI_1PAD, 24),
		FLEXSPI_LUT_SEQ(kFLEXSPI_Command_DUMMY_SDR, kFLEXSPI_1PAD, 8,
				kFLEXSPI_Command_READ_SDR, kFLEXSPI_1PAD, 0x4),
	},
};
```
Sources: [drivers/flash/flash_mcux_flexspi_nor.c:137-191]()

### STM32 Command Preparation
STM32 drivers dynamically prepare command structures based on the transfer mode (Single, Dual, Quad, Octal) and rate (SDR vs DTR).

```c
/* STM32 XSPI Command Preparation - drivers/flash/flash_stm32_xspi.c:164-190 */
static XSPI_RegularCmdTypeDef xspi_prepare_cmd(const uint8_t transfer_mode, const uint8_t transfer_rate)
{
	XSPI_RegularCmdTypeDef cmd_tmp = {
		.OperationType = HAL_XSPI_OPTYPE_COMMON_CFG,
		.InstructionWidth = ((transfer_mode == XSPI_OCTO_MODE) ? HAL_XSPI_INSTRUCTION_16_BITS : HAL_XSPI_INSTRUCTION_8_BITS),
		.InstructionDTRMode = ((transfer_rate == XSPI_DTR_TRANSFER) ? HAL_XSPI_INSTRUCTION_DTR_ENABLE : HAL_XSPI_INSTRUCTION_DTR_DISABLE),
        // ...
	};
    // ...
}
```
Sources: [drivers/flash/flash_stm32_xspi.c:164-220](), [drivers/mspi/mspi_stm32_xspi.c:46-118]()

## Memory-Mapped Mode and XIP

Memory-mapped mode (Execute-in-Place) allows the flash to appear in the CPU's address space. In this mode, the controller automatically generates SPI sequences when the CPU performs a load/store to the flash region.

### Memory-Mapped Transition (STM32 MSPI)
```mermaid
sequenceDiagram
    participant App
    participant MSPI as mspi_stm32_xspi
    participant HAL as HAL_XSPI
    participant HW as Hardware

    App->>MSPI: mspi_stm32_xspi_memmap_on()
    MSPI->>MSPI: mspi_stm32_xspi_prepare_cmd(READ_CFG)
    MSPI->>HAL: HAL_XSPI_Command(ReadConfig)
    MSPI->>MSPI: mspi_stm32_xspi_prepare_cmd(WRITE_CFG)
    MSPI->>HAL: HAL_XSPI_Command(WriteConfig)
    MSPI->>HAL: HAL_XSPI_MemoryMapped(s_MemMappedCfg)
    HAL->>HW: Set XSPI_CR_FMODE
    HW-->>App: Flash available at 0x90000000 (Example)
```
Sources: [drivers/mspi/mspi_stm32_xspi.c:148-215](), [drivers/mspi/mspi_stm32_ospi.c:198-265]()

## Data Transfer and DMA

High-speed flash controllers typically use DMA to offload data transfers from the CPU, especially for large block reads or page programs.

### DMA-Based Read (STM32 XSPI)
When `CONFIG_FLASH_STM32_XSPI_DMA` is enabled, the driver utilizes the STM32 DMA/GPDMA peripherals.

```c
/* XSPI DMA Read Access - drivers/flash/flash_stm32_xspi.c:84-116 */
static int xspi_read_access(const struct device *dev, XSPI_RegularCmdTypeDef *cmd,
			    uint8_t *data, const size_t size)
{
    // ...
	hal_ret = HAL_XSPI_Command(&dev_data->hxspi, cmd, HAL_XSPI_TIMEOUT_DEFAULT_VALUE);
#ifdef CONFIG_FLASH_STM32_XSPI_DMA
	hal_ret = HAL_XSPI_Receive_DMA(&dev_data->hxspi, data);
#else
	hal_ret = HAL_XSPI_Receive_IT(&dev_data->hxspi, data);
#endif
	k_sem_take(&dev_data->sync, K_FOREVER); // Wait for DMA completion
	return dev_data->cmd_status;
}
```
Sources: [drivers/flash/flash_stm32_xspi.c:84-116](), [drivers/mspi/mspi_stm32_ospi.c:433-470]()

## SFDP Parsing and JEDEC ID Discovery

The `JESD216` standard (Serial Flash Discoverable Parameters) allows drivers to query the flash chip for its capabilities (size, erase opcodes, dummy cycles) at runtime.

### JEDEC ID Verification (NXP FlexSPI)
```c
/* Reading ID helper - drivers/flash/flash_mcux_flexspi_nor.c:202-228 */
static int flash_flexspi_nor_read_id_helper(struct flash_flexspi_nor_data *data, uint8_t *vendor_id)
{
	flexspi_transfer_t transfer = {
		.deviceAddress = 0,
		.port = data->port,
		.cmdType = kFLEXSPI_Read,
		.seqIndex = READ_ID,
		.dataSize = JESD216_READ_ID_LEN,
	};
	return memc_flexspi_transfer(&data->controller, &transfer);
}
```
Sources: [drivers/flash/flash_mcux_flexspi_nor.c:202-228](), [drivers/flash/flash_stm32_xspi.c:239-270]()

## Memory Layout and Linker Integration

For systems using XIP, the linker script must define regions that map to the flash controller's memory-mapped aperture. In Espressif SoCs (ESP32 series), this is handled via `irom0_0_seg` and `drom0_0_seg`.

| SoC | Flash Region Alias | VMA Origin | Source |
|-----|--------------------|------------|--------|
| ESP32-S3 | `FLASH_CODE_REGION` | `ICACHE0_START` | [soc/espressif/esp32s3/default.ld:47-53]() |
| ESP32-C6 | `ROMABLE_REGION` | `FLASH` | [soc/espressif/esp32c6/default.ld:32-79]() |
| STM32 XSPI | `STM32_XSPI_BASE` | `0x70000000` or `0x90000000` | [drivers/flash/flash_stm32_xspi.h:49]() |

### Linker Section Mapping (ESP32 Example)
```c
/* ESP32-C5 Linker Mapping - soc/espressif/esp32c5/default.ld:86-91 */
MEMORY
{
  FLASH (R): org = 0x0, len = FLASH_SIZE - 0x100
  irom0_0_seg(RX): org = IROM_SEG_ORG, len = IROM_SEG_LEN
  drom0_0_seg(R):  org = DROM_SEG_ORG, len = DROM_SEG_LEN
}
```
Sources: [soc/espressif/esp32c5/default.ld:86-91](), [soc/espressif/esp32s2/default.ld:88-93]()

## Summary of Driver Key Functions

| Function | Role | Source |
|----------|------|--------|
| `xspi_send_cmd` | Executes a flash command without data phase (e.g., WREN). | [drivers/flash/flash_stm32_xspi.c:65-82]() |
| `flash_flexspi_nor_lock` | Thread-safety mutex for NXP FlexSPI operations. | [drivers/flash/flash_mcux_flexspi_nor.c:108-117]() |
| `mspi_stm32_ospi_prepare_cmd` | Configures STM32 OSPI hardware for specific IO modes. | [drivers/mspi/mspi_stm32_ospi.c:128-177]() |
| `stm32_xspi_read_jedec_id` | Retrieves manufacturer and device IDs via JEDEC 0x9F. | [drivers/flash/flash_stm32_xspi.c:239-270]() |

Sources: [drivers/flash/flash_stm32_xspi.c:65-82](), [drivers/flash/flash_mcux_flexspi_nor.c:108-117](), [drivers/mspi/mspi_stm32_ospi.c:128-177]()

---

# Page: Video Capture Subsystem

# Video Capture Subsystem

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [arch/xtensa/Kconfig](arch/xtensa/Kconfig)
- [arch/xtensa/core/CMakeLists.txt](arch/xtensa/core/CMakeLists.txt)
- [arch/xtensa/core/fatal.c](arch/xtensa/core/fatal.c)
- [arch/xtensa/core/gen_zsr.py](arch/xtensa/core/gen_zsr.py)
- [arch/xtensa/core/mpu/mpu_core.c](arch/xtensa/core/mpu/mpu_core.c)
- [arch/xtensa/core/mpu/mpu_regions.c](arch/xtensa/core/mpu/mpu_regions.c)
- [arch/xtensa/core/vector_handlers.c](arch/xtensa/core/vector_handlers.c)
- [arch/xtensa/core/xtensa_asm2_util.S](arch/xtensa/core/xtensa_asm2_util.S)
- [arch/xtensa/core/xtensa_backtrace.c](arch/xtensa/core/xtensa_backtrace.c)
- [arch/xtensa/include/xtensa_exc.h](arch/xtensa/include/xtensa_exc.h)
- [doc/build/dts/bindings-upstream.rst](doc/build/dts/bindings-upstream.rst)
- [doc/kernel/services/smp/smp.rst](doc/kernel/services/smp/smp.rst)
- [doc/releases/migration-guide-4.4.rst](doc/releases/migration-guide-4.4.rst)
- [doc/releases/migration-guide-4.5.rst](doc/releases/migration-guide-4.5.rst)
- [doc/releases/release-notes-4.4.rst](doc/releases/release-notes-4.4.rst)
- [doc/releases/release-notes-4.5.rst](doc/releases/release-notes-4.5.rst)
- [doc/services/connectivity/networking/net_config_guide.rst](doc/services/connectivity/networking/net_config_guide.rst)
- [drivers/audio/Kconfig.dmic_infineon](drivers/audio/Kconfig.dmic_infineon)
- [drivers/audio/dmic_ambiq_pdm.c](drivers/audio/dmic_ambiq_pdm.c)
- [drivers/audio/dmic_infineon.c](drivers/audio/dmic_infineon.c)
- [drivers/audio/dmic_mcux.c](drivers/audio/dmic_mcux.c)
- [drivers/audio/dmic_nrfx_pdm.c](drivers/audio/dmic_nrfx_pdm.c)
- [drivers/audio/dmic_nxp_micfil.c](drivers/audio/dmic_nxp_micfil.c)
- [drivers/video/CMakeLists.txt](drivers/video/CMakeLists.txt)
- [drivers/video/Kconfig](drivers/video/Kconfig)
- [drivers/video/Kconfig.arducam_mega](drivers/video/Kconfig.arducam_mega)
- [drivers/video/Kconfig.hm01b0](drivers/video/Kconfig.hm01b0)
- [drivers/video/Kconfig.imx219](drivers/video/Kconfig.imx219)
- [drivers/video/Kconfig.sw_generator](drivers/video/Kconfig.sw_generator)
- [drivers/video/hm01b0.c](drivers/video/hm01b0.c)
- [drivers/video/hm0360.c](drivers/video/hm0360.c)
- [drivers/video/imx219.c](drivers/video/imx219.c)
- [drivers/video/imx335.c](drivers/video/imx335.c)
- [drivers/video/ov5640.c](drivers/video/ov5640.c)
- [drivers/video/ov767x.c](drivers/video/ov767x.c)
- [drivers/video/video_arducam_mega.c](drivers/video/video_arducam_mega.c)
- [drivers/video/video_common.c](drivers/video/video_common.c)
- [drivers/video/video_ctrls.c](drivers/video/video_ctrls.c)
- [drivers/video/video_ctrls.h](drivers/video/video_ctrls.h)
- [drivers/video/video_emul_imager.c](drivers/video/video_emul_imager.c)
- [drivers/video/video_mcux_csi.c](drivers/video/video_mcux_csi.c)
- [drivers/video/video_stm32_dcmi.c](drivers/video/video_stm32_dcmi.c)
- [drivers/video/video_stm32_dcmipp.c](drivers/video/video_stm32_dcmipp.c)
- [drivers/video/video_sw_generator.c](drivers/video/video_sw_generator.c)
- [drivers/video/video_sw_generator_input/color_bar.jpg](drivers/video/video_sw_generator_input/color_bar.jpg)
- [drivers/video/video_sw_generator_input/color_bar.png](drivers/video/video_sw_generator_input/color_bar.png)
- [drivers/video/video_sw_generator_input/color_bar_hflip.jpg](drivers/video/video_sw_generator_input/color_bar_hflip.jpg)
- [drivers/video/video_sw_generator_input/color_bar_hflip.png](drivers/video/video_sw_generator_input/color_bar_hflip.png)
- [dts/bindings/video/arducam,mega.yaml](dts/bindings/video/arducam,mega.yaml)
- [dts/bindings/video/ovti,ov7670.yaml](dts/bindings/video/ovti,ov7670.yaml)
- [dts/bindings/video/ovti,ov7675.yaml](dts/bindings/video/ovti,ov7675.yaml)
- [dts/bindings/video/sony,imx219.yaml](dts/bindings/video/sony,imx219.yaml)
- [include/zephyr/arch/xtensa/atomic_xtensa.h](include/zephyr/arch/xtensa/atomic_xtensa.h)
- [include/zephyr/arch/xtensa/mpu.h](include/zephyr/arch/xtensa/mpu.h)
- [include/zephyr/audio/dmic.h](include/zephyr/audio/dmic.h)
- [include/zephyr/drivers/video-controls.h](include/zephyr/drivers/video-controls.h)
- [include/zephyr/drivers/video.h](include/zephyr/drivers/video.h)
- [include/zephyr/drivers/video/arducam_mega.h](include/zephyr/drivers/video/arducam_mega.h)
- [include/zephyr/sys/set.h](include/zephyr/sys/set.h)
- [include/zephyr/video/video.h](include/zephyr/video/video.h)
- [kernel/usage.c](kernel/usage.c)
- [lib/utils/CMakeLists.txt](lib/utils/CMakeLists.txt)
- [lib/utils/set.c](lib/utils/set.c)
- [samples/drivers/video/capture/CMakeLists.txt](samples/drivers/video/capture/CMakeLists.txt)
- [samples/drivers/video/capture/Kconfig](samples/drivers/video/capture/Kconfig)
- [samples/drivers/video/capture/src/main.c](samples/drivers/video/capture/src/main.c)
- [samples/drivers/video/capture/src/transform.h](samples/drivers/video/capture/src/transform.h)
- [soc/cdns/sample_controller32/include/xtensa-sample-controller32.ld](soc/cdns/sample_controller32/include/xtensa-sample-controller32.ld)
- [soc/cdns/sample_controller32/mpu.c](soc/cdns/sample_controller32/mpu.c)
- [tests/drivers/video/api/CMakeLists.txt](tests/drivers/video/api/CMakeLists.txt)
- [tests/drivers/video/api/src/video_common.c](tests/drivers/video/api/src/video_common.c)
- [tests/drivers/video/api/src/video_formats.c](tests/drivers/video/api/src/video_formats.c)
- [tests/drivers/video/test_pattern/src/main.c](tests/drivers/video/test_pattern/src/main.c)

</details>



## Purpose and Scope

The Video Capture Subsystem provides drivers and infrastructure for capturing video frames from camera sensors and other video sources on STM32 microcontrollers. This document covers the two main STM32 video capture peripherals and their Zephyr drivers:

- **DCMI** (Digital Camera Interface): Basic parallel video capture interface found on STM32F4, F7, and H7 series [drivers/video/video_stm32_dcmi.c:1-50]().
- **DCMIPP** (Digital Camera Memory Interface Pixel Pipeline): Advanced video capture with an integrated Image Signal Processor (ISP) and multiple output pipes found on STM32MP13x and MP15x series [drivers/video/video_stm32_dcmipp.c:1-100]().

The subsystem manages buffer allocation, format negotiation, scaling, and integration with external sensors through the standard Zephyr Video API [include/zephyr/drivers/video.h:1-35]().

## Video Capture Architecture

The following diagram illustrates the relationship between the generic Video API, vendor-specific drivers, and hardware peripherals.

### Architecture Data Flow
```mermaid
graph TB
    subgraph "Application Layer"
        APP["Application<br/>video_set_format()<br/>video_stream_start()"]
    end
    
    subgraph "Video API Layer"
        VIDEO_API["Video Device API<br/>include/zephyr/drivers/video.h"]
        V_COMMON["Video Common Helpers<br/>video_common.c"]
    end
    
    subgraph "STM32 Video Drivers"
        DCMIPP_DRV["DCMIPP Driver<br/>video_stm32_dcmipp.c<br/>DT_DRV_COMPAT: st_stm32_dcmipp"]
        DCMI_DRV["DCMI Driver<br/>video_stm32_dcmi.c<br/>DT_DRV_COMPAT: st_stm32_dcmi"]
    end
    
    subgraph "STM32 HAL Layer"
        DCMIPP_HAL["DCMIPP HAL<br/>HAL_DCMIPP_*<br/>DCMIPP_HandleTypeDef"]
        DCMI_HAL["DCMI HAL<br/>HAL_DCMI_*<br/>DCMI_HandleTypeDef"]
    end
    
    subgraph "Hardware Peripherals"
        DCMIPP_HW["DCMIPP<br/>MP13x/MP15x<br/>Parallel + CSI-2"]
        DCMI_HW["DCMI<br/>F4/F7/H7<br/>Parallel Only"]
    end
    
    subgraph "Camera/Source"
        SENSOR["Video Source<br/>Camera Sensor<br/>video_set_format()"]
    end
    
    APP --> VIDEO_API
    VIDEO_API --> DCMIPP_DRV
    VIDEO_API --> DCMI_DRV
    VIDEO_API --> V_COMMON
    
    DCMIPP_DRV --> DCMIPP_HAL
    DCMI_DRV --> DCMI_HAL
    
    DCMIPP_HAL --> DCMIPP_HW
    DCMI_HAL --> DCMI_HW
    
    DCMIPP_DRV -.configures.-> SENSOR
    DCMI_DRV -.configures.-> SENSOR
    
    SENSOR -.data.-> DCMIPP_HW
    SENSOR -.data.-> DCMI_HW
```

Sources: [drivers/video/video_stm32_dcmipp.c:25-134](), [drivers/video/video_stm32_dcmi.c:7-56](), [include/zephyr/drivers/video.h:18-32]()

## Buffer Management and Data Flow

Zephyr provides a centralized video buffer management system in `video_common.c` [drivers/video/video_common.c:1-20]().

### Video Buffer Structure
The `struct video_buffer` represents a single video frame [include/zephyr/drivers/video.h:146-173]().
- `buffer`: Pointer to the start of the memory [include/zephyr/drivers/video.h:154-154]().
- `bytesused`: Number of valid bytes in the buffer [include/zephyr/drivers/video.h:161-161]().
- `timestamp`: Time reference in milliseconds [include/zephyr/drivers/video.h:162-166]().

### Allocation and Enqueueing
Buffers can be allocated from an internal heap or imported from external memory [drivers/video/video_common.c:66-154]().
1. **Allocation**: `video_buffer_alloc()` or `video_buffer_aligned_alloc()` [drivers/video/video_common.c:66-99]().
2. **Enqueueing**: `video_enqueue()` adds the buffer to the driver's input FIFO (`fifo_in`) [drivers/video/video_common.c:156-173]().
3. **Completion**: Hardware triggers an interrupt (e.g., `HAL_DCMIPP_PIPE_FrameEventCallback`), and the driver moves the buffer to `fifo_out` [drivers/video/video_stm32_dcmipp.c:189-217]().

Sources: [drivers/video/video_common.c:66-173](), [include/zephyr/drivers/video.h:146-173]()

## DCMI (Digital Camera Interface)

### DCMI Overview
The DCMI is a synchronous parallel interface. It uses a DMA controller in circular mode to transfer data from the peripheral to a shadow buffer or directly to application buffers [drivers/video/video_stm32_dcmi.c:25-56]().

### DCMI Capture Sequence
```mermaid
sequenceDiagram
    participant App
    participant Driver as video_stm32_dcmi.c
    participant HAL as HAL_DCMI
    participant DMA
    participant HW as DCMI HW
    
    App->>Driver: video_stream_start()
    Driver->>Driver: k_fifo_get(fifo_in)
    Driver->>HAL: HAL_DCMI_Start_DMA()
    HAL->>DMA: Configure DMA_CIRCULAR
    HAL->>HW: Enable DCMI capture
    
    loop Each Frame
        HW->>HAL: Frame Complete
        HAL->>Driver: HAL_DCMI_FrameEventCallback()
        Driver->>HAL: HAL_DCMI_Suspend()
        Driver->>Driver: memcpy(app_buf, shadow_buf)
        Driver->>Driver: k_fifo_put(fifo_out)
        Driver->>HAL: HAL_DCMI_Resume()
    end
```

Sources: [drivers/video/video_stm32_dcmi.c:252-297](), [drivers/video/video_stm32_dcmi.c:85-110]()

## DCMIPP (Digital Camera Memory Interface Pixel Pipeline)

### DCMIPP Architecture
DCMIPP is significantly more complex, supporting CSI-2 inputs and multiple pixel pipes [drivers/video/video_stm32_dcmipp.c:33-60]().

- **PIPE0 (Dump Pipe)**: Direct raw data capture [drivers/video/video_stm32_dcmipp.c:72-72]().
- **PIPE1 (Main Pipe)**: Full ISP features, multi-planar support (NV12, YUV420) [drivers/video/video_stm32_dcmipp.c:171-184]().
- **PIPE2 (Aux Pipe)**: Format conversion and scaling [drivers/video/video_stm32_dcmipp.c:72-72]().

### Code Entity Mapping: DCMIPP Pipes
| Driver Entity | Peripheral ID | Role |
|:---|:---|:---|
| `struct stm32_dcmipp_pipe_data` | `DCMIPP_PIPE0` | Raw dump to memory [drivers/video/video_stm32_dcmipp.c:157-159]() |
| `struct stm32_dcmipp_pipe_data` | `DCMIPP_PIPE1` | Main processing, planar YUV [drivers/video/video_stm32_dcmipp.c:161-165]() |
| `struct stm32_dcmipp_pipe_data` | `DCMIPP_PIPE2` | Auxiliary processing [drivers/video/video_stm32_dcmipp.c:164-165]() |

### ISP Integration
DCMIPP includes an integrated ISP. The driver provides hooks for external ISP handlers [drivers/video/video_stm32_dcmipp.c:41-60]():
- `stm32_dcmipp_isp_init()`: Configures ISP based on sensor format [drivers/video/video_stm32_dcmipp.c:46-49]().
- `stm32_dcmipp_isp_vsync_update()`: Called during VSYNC to update ISP statistics [drivers/video/video_stm32_dcmipp.c:42-44]().

### Format Conversion and Scaling
The DCMIPP pipeline supports polynomial scaling and decimation [drivers/video/video_stm32_dcmipp.c:742-844]().
- **Decimation**: Downscales by factors of 1, 2, 4, or 8 [drivers/video/video_stm32_dcmipp.c:74-78]().
- **Color Conversion**: PIPE1 converts between RGB and YUV using programmable matrices [drivers/video/video_stm32_dcmipp.c:847-907]().

Sources: [drivers/video/video_stm32_dcmipp.c:33-110](), [drivers/video/video_stm32_dcmipp.c:742-907]()

## Frame Processing Pipeline

A typical video capture application (as seen in `samples/drivers/video/capture`) follows this pipeline:

1. **Initialization**: Query capabilities using `video_get_caps()` [samples/drivers/video/capture/src/main.c:168-172]().
2. **Configuration**: Set format and frame interval [samples/drivers/video/capture/src/main.c:204-245]().
3. **Buffer Prep**: Allocate buffers and enqueue them [samples/drivers/video/capture/src/main.c:277-285]().
4. **Streaming**: Call `video_stream_start()` [samples/drivers/video/capture/src/main.c:292-296]().
5. **Processing Loop**:
    - `video_dequeue()` to get a captured frame [samples/drivers/video/capture/src/main.c:304-308]().
    - Optional transformation (e.g., color space conversion) [samples/drivers/video/capture/src/main.c:310-311]().
    - `display_write()` to output to screen [samples/drivers/video/capture/src/main.c:317-317]().
    - `video_enqueue()` to return the buffer to the pool [samples/drivers/video/capture/src/main.c:321-321]().

### Pipeline Sequence Diagram
```mermaid
sequenceDiagram
    participant App as main.c
    participant Video as video.c
    participant Driver as video_stm32_dcmipp.c
    participant Display as display.c

    App->>Video: video_set_format()
    Video->>Driver: api->set_format()
    App->>Video: video_enqueue(vbuf)
    App->>Video: video_stream_start()
    
    loop Capture
        Driver->>Driver: Capture Complete Interrupt
        Driver->>Video: k_fifo_put(fifo_out, vbuf)
        App->>Video: video_dequeue(&vbuf)
        App->>Display: display_write(vbuf->buffer)
        App->>Video: video_enqueue(vbuf)
    end
```

Sources: [samples/drivers/video/capture/src/main.c:247-325](), [drivers/video/video_stm32_dcmipp.c:189-217](), [drivers/video/video_common.c:156-173]()

## Summary of Key Driver Functions

| Function | File | Description |
|:---|:---|:---|
| `video_buffer_alloc` | `video_common.c` | Allocates a video buffer from the internal heap [drivers/video/video_common.c:96-99](). |
| `video_enqueue` | `video_common.c` | Enqueues a buffer for capture [drivers/video/video_common.c:156-173](). |
| `HAL_DCMIPP_PIPE_FrameEventCallback` | `video_stm32_dcmipp.c` | HAL callback triggered when a frame is ready in memory [drivers/video/video_stm32_dcmipp.c:189-217](). |
| `stm32_dcmipp_set_next_buffer_addr` | `video_stm32_dcmipp.c` | Programs the hardware with the next buffer address [drivers/video/video_stm32_dcmipp.c:147-186](). |
| `app_display_frame` | `main.c` | Writes a video buffer to the display device [samples/drivers/video/capture/src/main.c:111-123](). |

Sources: [drivers/video/video_common.c:1-173](), [drivers/video/video_stm32_dcmipp.c:147-217](), [samples/drivers/video/capture/src/main.c:111-123]()

---

# Page: I2S Audio Interfaces

# I2S Audio Interfaces

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [drivers/display/Kconfig.stm32_ltdc](drivers/display/Kconfig.stm32_ltdc)
- [drivers/i2c/Kconfig.stm32](drivers/i2c/Kconfig.stm32)
- [drivers/i2c/i2c_stm32.c](drivers/i2c/i2c_stm32.c)
- [drivers/i2c/i2c_stm32.h](drivers/i2c/i2c_stm32.h)
- [drivers/i2c/i2c_stm32_common.c](drivers/i2c/i2c_stm32_common.c)
- [drivers/i2c/i2c_stm32_rtio.c](drivers/i2c/i2c_stm32_rtio.c)
- [drivers/i2c/i2c_stm32_v1.c](drivers/i2c/i2c_stm32_v1.c)
- [drivers/i2c/i2c_stm32_v1_rtio.c](drivers/i2c/i2c_stm32_v1_rtio.c)
- [drivers/i2c/i2c_stm32_v2.c](drivers/i2c/i2c_stm32_v2.c)
- [drivers/i2c/i2c_stm32_v2_rtio.c](drivers/i2c/i2c_stm32_v2_rtio.c)
- [drivers/i2s/Kconfig.renesas_ra](drivers/i2s/Kconfig.renesas_ra)
- [drivers/i2s/Kconfig.siwx91x](drivers/i2s/Kconfig.siwx91x)
- [drivers/i2s/Kconfig.stm32](drivers/i2s/Kconfig.stm32)
- [drivers/i2s/i2s_litex.c](drivers/i2s/i2s_litex.c)
- [drivers/i2s/i2s_litex.h](drivers/i2s/i2s_litex.h)
- [drivers/i2s/i2s_renesas_ra_ssie.c](drivers/i2s/i2s_renesas_ra_ssie.c)
- [drivers/i3c/i3c_ccc.c](drivers/i3c/i3c_ccc.c)
- [drivers/ieee802154/ieee802154_dw1000_regs.h](drivers/ieee802154/ieee802154_dw1000_regs.h)
- [drivers/ieee802154/ieee802154_mcxw.h](drivers/ieee802154/ieee802154_mcxw.h)
- [drivers/input/input_ch9350l.c](drivers/input/input_ch9350l.c)
- [drivers/input/input_gt911.c](drivers/input/input_gt911.c)
- [drivers/input/input_kbd_matrix.c](drivers/input/input_kbd_matrix.c)
- [drivers/input/input_stmpe811.c](drivers/input/input_stmpe811.c)
- [drivers/input/input_tsc_keys.c](drivers/input/input_tsc_keys.c)
- [drivers/spi/Kconfig.max32](drivers/spi/Kconfig.max32)
- [drivers/spi/Kconfig.stm32](drivers/spi/Kconfig.stm32)
- [drivers/spi/spi_max32.c](drivers/spi/spi_max32.c)
- [dts/bindings/input/kbd-matrix-common.yaml](dts/bindings/input/kbd-matrix-common.yaml)
- [include/zephyr/input/input_kbd_matrix.h](include/zephyr/input/input_kbd_matrix.h)
- [tests/drivers/input/kbd_matrix/boards/native_sim.overlay](tests/drivers/input/kbd_matrix/boards/native_sim.overlay)
- [tests/drivers/spi/spi_controller_peripheral/Kconfig](tests/drivers/spi/spi_controller_peripheral/Kconfig)
- [tests/drivers/spi/spi_controller_peripheral/boards/apard32690_max32690_m4.conf](tests/drivers/spi/spi_controller_peripheral/boards/apard32690_max32690_m4.conf)
- [tests/drivers/spi/spi_controller_peripheral/boards/apard32690_max32690_m4.overlay](tests/drivers/spi/spi_controller_peripheral/boards/apard32690_max32690_m4.overlay)
- [tests/drivers/spi/spi_controller_peripheral/boards/esp32_devkitc_procpu.conf](tests/drivers/spi/spi_controller_peripheral/boards/esp32_devkitc_procpu.conf)
- [tests/drivers/spi/spi_controller_peripheral/boards/esp32_devkitc_procpu.overlay](tests/drivers/spi/spi_controller_peripheral/boards/esp32_devkitc_procpu.overlay)
- [tests/drivers/spi/spi_controller_peripheral/boards/esp32p4_function_ev_board_hpcore.conf](tests/drivers/spi/spi_controller_peripheral/boards/esp32p4_function_ev_board_hpcore.conf)
- [tests/drivers/spi/spi_controller_peripheral/boards/esp32p4_function_ev_board_hpcore.overlay](tests/drivers/spi/spi_controller_peripheral/boards/esp32p4_function_ev_board_hpcore.overlay)
- [tests/drivers/spi/spi_controller_peripheral/boards/esp32s2_saola.conf](tests/drivers/spi/spi_controller_peripheral/boards/esp32s2_saola.conf)
- [tests/drivers/spi/spi_controller_peripheral/boards/esp32s2_saola.overlay](tests/drivers/spi/spi_controller_peripheral/boards/esp32s2_saola.overlay)
- [tests/drivers/spi/spi_controller_peripheral/boards/esp32s3_devkitc_procpu.conf](tests/drivers/spi/spi_controller_peripheral/boards/esp32s3_devkitc_procpu.conf)
- [tests/drivers/spi/spi_controller_peripheral/boards/esp32s3_devkitc_procpu.overlay](tests/drivers/spi/spi_controller_peripheral/boards/esp32s3_devkitc_procpu.overlay)
- [tests/drivers/spi/spi_controller_peripheral/half-duplex.overlay](tests/drivers/spi/spi_controller_peripheral/half-duplex.overlay)
- [tests/drivers/spi/spi_controller_peripheral/src/main.c](tests/drivers/spi/spi_controller_peripheral/src/main.c)
- [tests/drivers/spi/spi_controller_peripheral/testcase.yaml](tests/drivers/spi/spi_controller_peripheral/testcase.yaml)
- [tests/drivers/spi/spi_loopback/boards/apard32690_max32690_m4.conf](tests/drivers/spi/spi_loopback/boards/apard32690_max32690_m4.conf)
- [tests/drivers/spi/spi_loopback/boards/apard32690_max32690_m4.overlay](tests/drivers/spi/spi_loopback/boards/apard32690_max32690_m4.overlay)
- [tests/drivers/spi/spi_loopback/overlay-max32-spi-dma.conf](tests/drivers/spi/spi_loopback/overlay-max32-spi-dma.conf)
- [tests/drivers/spi/spi_loopback/overlay-max32-spi-rtio-dma.conf](tests/drivers/spi/spi_loopback/overlay-max32-spi-rtio-dma.conf)
- [tests/drivers/spi/spi_loopback/src/spi_rtio.c](tests/drivers/spi/spi_loopback/src/spi_rtio.c)

</details>



## Purpose and Scope

This document describes Zephyr's audio interface drivers, specifically the I2S/SAI (Inter-IC Sound / Serial Audio Interface) drivers, DMA-based streaming mechanisms, and sample format configuration. These drivers provide hardware abstraction for serial audio data transfer, enabling efficient data movement between memory and audio peripherals.

The page covers implementation details for multiple vendors including STM32, Renesas RA, and Litex, as well as the integration of DMA for zero-copy or low-overhead audio streaming.

## Overview

Zephyr's audio subsystem provides standardized APIs for serial audio data transfer. The primary audio interface on many platforms is the I2S (Inter-IC Sound) protocol or vendor-specific Serial Audio Interfaces (SAI). These peripherals support high-fidelity audio streaming by leveraging DMA controllers to handle data movement without CPU intervention.

### Audio Interface Architecture

The following diagram illustrates the relationship between the generic I2S API, vendor-specific drivers, and the underlying hardware abstractions.

```mermaid
graph TB
    subgraph "Application Space"
        APP["Application Code"]
    end
    
    subgraph "Zephyr I2S API [include/zephyr/drivers/i2s.h]"
        I2S_API["i2s_configure()<br/>i2s_read()<br/>i2s_write()<br/>i2s_trigger()"]
    end
    
    subgraph "Vendor Implementations"
        STM32_SAI["i2s_stm32_sai.c<br/>(STM32 SAI/I2S)"]
        RA_SSIE["i2s_renesas_ra_ssie.c<br/>(Renesas SSIE)"]
        LITEX_I2S["i2s_litex.c<br/>(Litex I2S)"]
    end
    
    subgraph "Data Movement"
        DMA["DMA Subsystem<br/>(dma_stm32.c / r_dtc.h)"]
        BUF_MGMT["Buffer Management<br/>(k_mem_slab / k_msgq)"]
    end
    
    subgraph "Hardware"
        I2S_HW["I2S/SAI Peripheral"]
        AUDIO_CLK["Audio PLL/Clock Tree"]
    end
    
    APP --> I2S_API
    I2S_API --> STM32_SAI
    I2S_API --> RA_SSIE
    I2S_API --> LITEX_I2S
    
    STM32_SAI --> DMA
    RA_SSIE --> DMA
    
    STM32_SAI --> BUF_MGMT
    RA_SSIE --> BUF_MGMT
    
    DMA --> I2S_HW
    AUDIO_CLK --> I2S_HW
```

Sources: [drivers/i2s/i2s_renesas_ra_ssie.c:13-20](), [drivers/i2s/i2s_litex.c:10-15](), [drivers/i2c/i2c_stm32_v2.c:158-185]()

## Driver Implementation Details

### Renesas RA SSIE Implementation
The Renesas RA Serial Sound Interface Enhanced (SSIE) driver demonstrates a modern implementation using the Flexible Software Package (FSP) and Data Transfer Controller (DTC).

#### SSIE Runtime Data
The driver maintains state using `struct renesas_ra_ssie_data`, which tracks the configuration and active streams for both TX and RX directions.

```mermaid
classDiagram
    class renesas_ra_ssie_data {
        +ssi_instance_ctrl_t fsp_ctrl
        +i2s_cfg_t fsp_cfg
        +enum i2s_state state
        +struct k_msgq rx_queue
        +struct k_msgq tx_queue
        +struct i2s_config tx_cfg
        +struct i2s_config rx_cfg
        +struct st_transfer_instance rx_transfer
        +struct st_transfer_instance tx_transfer
    }
    class renesas_ra_ssie_stream {
        +void* mem_block
        +size_t mem_block_len
    }
    renesas_ra_ssie_data *-- renesas_ra_ssie_stream : tx_stream
    renesas_ra_ssie_data *-- renesas_ra_ssie_stream : rx_stream
```
Sources: [drivers/i2s/i2s_renesas_ra_ssie.c:42-79]()

#### Clock Divider Calculation
The SSIE driver dynamically calculates the bit clock divider based on the target audio frequency and the audio clock source. It iterates through valid divisors to find the closest match to the target bit clock.

[drivers/i2s/i2s_renesas_ra_ssie.c:161-223]() defines `renesas_ra_ssie_set_clock_divider()`, which uses `clock_control_get_rate()` to fetch the audio clock frequency and determines the best `ssi_clock_div_t` value.

### Litex I2S Implementation
The Litex I2S driver provides a simpler memory-mapped interface typical of FPGA-based SoCs. It manages a circular buffer in hardware via memory-mapped registers.

[drivers/i2s/i2s_litex.c:15-35]() defines the configuration and data structures for the Litex implementation, including base addresses for the I2S peripheral.

## Audio Buffer Management

Efficient audio streaming requires asynchronous buffer management. Zephyr uses a combination of `k_mem_slab` for fixed-size buffer allocation and `k_msgq` for signaling buffer availability between the application and the ISR/DMA.

### Buffer Allocation Flow
1. **Allocation**: Buffers are allocated from a memory slab defined in the `i2s_config`.
2. **Queuing**: For TX, the application fills a buffer and calls `i2s_write()`, which puts the buffer address into the `tx_queue`.
3. **Streaming**: The driver pulls buffers from the queue and configures the DMA/Peripheral.
4. **Release**: Once the transfer is complete, the driver frees the buffer back to the slab.

Sources: [drivers/i2s/i2s_renesas_ra_ssie.c:233-255](), [drivers/i2s/i2s_renesas_ra_ssie.c:257-268]()

## DMA and Streaming Integration

DMA is essential for maintaining audio continuity (preventing underruns/overruns). Driver implementations typically use a "double-buffering" or "ping-pong" scheme.

### DMA Configuration Example (STM32)
In the STM32 I2C/I2S implementations, DMA is configured by linking a peripheral register (data register) to a memory address.

```c
static int configure_dma(struct stream const *dma, struct dma_config *dma_cfg,
			 struct dma_block_config *blk_cfg)
{
	dma_cfg->head_block = blk_cfg;
	dma_cfg->block_count = 1;

	dma_config(dma->dev_dma, dma->dma_channel, dma_cfg);
	return dma_start(dma->dev_dma, dma->dma_channel);
}
```
Sources: [drivers/i2c/i2c_stm32_v2.c:159-185]()

### Renesas RA DTC Integration
The Renesas RA driver uses the DTC (Data Transfer Controller) for SSIE transfers. The `st_transfer_instance` structure is used to configure the DTC for peripheral-to-memory (RX) or memory-to-peripheral (TX) transfers.

Sources: [drivers/i2s/i2s_renesas_ra_ssie.c:66-78]()

## Sample Format Configuration

The I2S API supports various data formats and word sizes.

### Word Size and Alignment
Standard word sizes include 8, 16, 24, and 32 bits. The word size dictates how many bits are transmitted per sample per channel.
- **STM32**: Uses `LL_I2C_DMA_GetRegAddr` to determine the register target for different word sizes. [drivers/i2c/i2c_stm32_v2.c:196-200]()
- **Renesas RA**: Supports word sizes through the `i2s_cfg_t` structure, calculating the bit clock as `word_size * channels * frame_clk_freq`. [drivers/i2s/i2s_renesas_ra_ssie.c:168-170]()

### Format Types
The drivers support several I2S-derived formats:
- **I2S Standard**: Data is delayed by one bit clock from the frame sync transition.
- **Left Justified**: Data is aligned with the frame sync transition.
- **Right Justified**: Data is aligned to the end of the word slot.

## State Management

The I2S driver operates as a state machine to manage the lifecycle of an audio stream.

| State | Description |
|-------|-------------|
| `I2S_STATE_NOT_READY` | Initial state, peripheral not configured. |
| `I2S_STATE_READY` | Peripheral configured, waiting for trigger. |
| `I2S_STATE_RUNNING` | Data is actively being transferred via DMA. |
| `I2S_STATE_STOPPING` | Stop command issued, finishing current buffer. |
| `I2S_STATE_ERROR` | Error condition (e.g., DMA error, underrun). |

Sources: [drivers/i2s/i2s_renesas_ra_ssie.c:47]()

### Trigger Operations
The `i2s_trigger()` function is used to transition between states.
- `I2S_TRIGGER_START`: Begins the DMA transfer.
- `I2S_TRIGGER_STOP`: Immediately stops the peripheral.
- `I2S_TRIGGER_DRAIN`: Stops the peripheral only after the current buffer queue is empty.

## Summary of Key Structures

| Entity | File Path | Role |
|--------|-----------|------|
| `struct i2s_config` | `include/zephyr/drivers/i2s.h` | Generic configuration (freq, format, slab). |
| `struct renesas_ra_ssie_data` | `drivers/i2s/i2s_renesas_ra_ssie.c` | Runtime state for Renesas SSIE. |
| `struct i2c_stm32_config` | `drivers/i2c/i2c_stm32.h` | Configuration including DMA streams for STM32. |
| `struct stream` | `drivers/i2c/i2c_stm32.h` | Abstraction for DMA device and channel. |

Sources: [drivers/i2s/i2s_renesas_ra_ssie.c:42-79](), [drivers/i2c/i2c_stm32.h:53-74]()

---

# Page: ADC, GPIO, and PWM Peripherals

# ADC, GPIO, and PWM Peripherals

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [drivers/comparator/Kconfig.infineon_lpcomp](drivers/comparator/Kconfig.infineon_lpcomp)
- [drivers/comparator/comparator_infineon_lpcomp.c](drivers/comparator/comparator_infineon_lpcomp.c)
- [drivers/gpio/CMakeLists.txt](drivers/gpio/CMakeLists.txt)
- [drivers/gpio/Kconfig](drivers/gpio/Kconfig)
- [drivers/gpio/Kconfig.m5pm1](drivers/gpio/Kconfig.m5pm1)
- [drivers/gpio/Kconfig.mmio_latch](drivers/gpio/Kconfig.mmio_latch)
- [drivers/gpio/Kconfig.pi4ioe5v6408](drivers/gpio/Kconfig.pi4ioe5v6408)
- [drivers/gpio/gpio_m5pm1.c](drivers/gpio/gpio_m5pm1.c)
- [drivers/gpio/gpio_max14906.c](drivers/gpio/gpio_max14906.c)
- [drivers/gpio/gpio_max14906.h](drivers/gpio/gpio_max14906.h)
- [drivers/gpio/gpio_max14916.c](drivers/gpio/gpio_max14916.c)
- [drivers/gpio/gpio_max14916.h](drivers/gpio/gpio_max14916.h)
- [drivers/gpio/gpio_mmio_latch.c](drivers/gpio/gpio_mmio_latch.c)
- [drivers/gpio/gpio_pi4ioe5v6408.c](drivers/gpio/gpio_pi4ioe5v6408.c)
- [drivers/gpio/gpio_stm32.c](drivers/gpio/gpio_stm32.c)
- [drivers/gpio/gpio_stm32.h](drivers/gpio/gpio_stm32.h)
- [drivers/misc/ethos_u/CMakeLists.txt](drivers/misc/ethos_u/CMakeLists.txt)
- [drivers/misc/ethos_u/Kconfig](drivers/misc/ethos_u/Kconfig)
- [drivers/misc/ethos_u/ethos_u_infineon.c](drivers/misc/ethos_u/ethos_u_infineon.c)
- [drivers/pinctrl/pinctrl_stm32.c](drivers/pinctrl/pinctrl_stm32.c)
- [drivers/pwm/CMakeLists.txt](drivers/pwm/CMakeLists.txt)
- [drivers/pwm/Kconfig](drivers/pwm/Kconfig)
- [drivers/pwm/Kconfig.bitbang](drivers/pwm/Kconfig.bitbang)
- [drivers/pwm/Kconfig.infineon_tcpwm](drivers/pwm/Kconfig.infineon_tcpwm)
- [drivers/pwm/pwm_bitbang.c](drivers/pwm/pwm_bitbang.c)
- [drivers/pwm/pwm_handlers.c](drivers/pwm/pwm_handlers.c)
- [drivers/pwm/pwm_infineon_m0s8tcpwm.c](drivers/pwm/pwm_infineon_m0s8tcpwm.c)
- [drivers/pwm/pwm_infineon_tcpwm.c](drivers/pwm/pwm_infineon_tcpwm.c)
- [drivers/pwm/pwm_stm32.c](drivers/pwm/pwm_stm32.c)
- [drivers/timer/Kconfig.infineon_lp](drivers/timer/Kconfig.infineon_lp)
- [drivers/usb/udc/udc_dwc2_infineon_usbhs.h](drivers/usb/udc/udc_dwc2_infineon_usbhs.h)
- [dts/bindings/arm/infineon,edge-npu.yaml](dts/bindings/arm/infineon,edge-npu.yaml)
- [dts/bindings/gpio/diodes,pi4ioe5v6408.yaml](dts/bindings/gpio/diodes,pi4ioe5v6408.yaml)
- [dts/bindings/gpio/gpio-mmio-latch.yaml](dts/bindings/gpio/gpio-mmio-latch.yaml)
- [dts/bindings/gpio/m5stack,m5pm1-gpio.yaml](dts/bindings/gpio/m5stack,m5pm1-gpio.yaml)
- [dts/bindings/pwm/st,stm32-pwm.yaml](dts/bindings/pwm/st,stm32-pwm.yaml)
- [dts/bindings/timer/st,stm32-lptim.yaml](dts/bindings/timer/st,stm32-lptim.yaml)
- [dts/bindings/timer/st,stm32-timers.yaml](dts/bindings/timer/st,stm32-timers.yaml)
- [include/zephyr/drivers/pwm.h](include/zephyr/drivers/pwm.h)
- [include/zephyr/dt-bindings/pinctrl/stm32-pinctrl.h](include/zephyr/dt-bindings/pinctrl/stm32-pinctrl.h)
- [include/zephyr/dt-bindings/pinctrl/stm32f1-pinctrl.h](include/zephyr/dt-bindings/pinctrl/stm32f1-pinctrl.h)
- [include/zephyr/dt-bindings/pwm/stm32_pwm.h](include/zephyr/dt-bindings/pwm/stm32_pwm.h)
- [modules/hal_ethos_u/Kconfig](modules/hal_ethos_u/Kconfig)
- [samples/boards/st/power_mgmt/stop3/src/main.c](samples/boards/st/power_mgmt/stop3/src/main.c)
- [samples/modules/tflite-micro/tflm_ethosu/CMakeLists.txt](samples/modules/tflite-micro/tflm_ethosu/CMakeLists.txt)
- [samples/modules/tflite-micro/tflm_ethosu/Kconfig](samples/modules/tflite-micro/tflm_ethosu/Kconfig)
- [samples/modules/tflite-micro/tflm_ethosu/boards/kit_pse84_ai_pse846gps2dbzc4a_m55.conf](samples/modules/tflite-micro/tflm_ethosu/boards/kit_pse84_ai_pse846gps2dbzc4a_m55.conf)
- [samples/modules/tflite-micro/tflm_ethosu/boards/kit_pse84_eval_pse846gps2dbzc4a_m55.conf](samples/modules/tflite-micro/tflm_ethosu/boards/kit_pse84_eval_pse846gps2dbzc4a_m55.conf)
- [soc/st/stm32/common/gpioport_mgr.c](soc/st/stm32/common/gpioport_mgr.c)
- [soc/st/stm32/common/pinctrl_soc.h](soc/st/stm32/common/pinctrl_soc.h)
- [soc/st/stm32/common/stm32_gpio_shared.h](soc/st/stm32/common/stm32_gpio_shared.h)
- [soc/st/stm32/stm32f1x/soc.c](soc/st/stm32/stm32f1x/soc.c)
- [tests/drivers/build_all/gpio/app.overlay](tests/drivers/build_all/gpio/app.overlay)
- [tests/drivers/gpio/gpio_mmio_latch/CMakeLists.txt](tests/drivers/gpio/gpio_mmio_latch/CMakeLists.txt)
- [tests/drivers/gpio/gpio_mmio_latch/boards/qemu_cortex_m3.overlay](tests/drivers/gpio/gpio_mmio_latch/boards/qemu_cortex_m3.overlay)
- [tests/drivers/gpio/gpio_mmio_latch/prj.conf](tests/drivers/gpio/gpio_mmio_latch/prj.conf)
- [tests/drivers/gpio/gpio_mmio_latch/src/main.c](tests/drivers/gpio/gpio_mmio_latch/src/main.c)
- [tests/drivers/gpio/gpio_mmio_latch/testcase.yaml](tests/drivers/gpio/gpio_mmio_latch/testcase.yaml)

</details>



## Purpose and Scope

This document details the implementation and architecture of analog-to-digital converters (ADC), general-purpose I/O (GPIO), and pulse-width modulation (PWM) generation within the Zephyr RTOS. These peripherals form the core of hardware interaction, providing digital control, analog sensing, and precise signal generation. This page covers the standard driver APIs, vendor-specific implementations (focusing on STM32 and Analog Devices), and interrupt handling mechanisms.

---

## General-Purpose I/O (GPIO)

### Architecture and Driver Model

The GPIO subsystem provides a unified API for controlling physical pins. In Zephyr, GPIO controllers are represented as `struct device` instances, and individual pins are accessed using a bitmask-based approach for port operations or a pin-number-based approach for individual access.

```mermaid
graph TD
    subgraph "Application Layer"
        APP["Application Code"]
        DT_SPEC["struct gpio_dt_spec"]
    end

    subgraph "GPIO API Layer"
        G_API["gpio_driver_api"]
        G_FUNC["gpio_pin_configure()<br/>gpio_port_set_masked_raw()<br/>gpio_pin_interrupt_configure()"]
    end

    subgraph "Driver Implementations"
        STM32_DRV["gpio_stm32.c<br/>(SoC GPIO)"]
        MAX14906["gpio_max14906.c<br/>(SPI GPIO Expander)"]
        MMIO_LATCH["gpio_mmio_latch.c<br/>(Memory-Mapped)"]
    end

    subgraph "Hardware Interface"
        LL_STM32["STM32 LL GPIO"]
        SPI_BUS["SPI Bus"]
        REG_IO["MMIO Registers"]
    end

    APP --> DT_SPEC
    DT_SPEC --> G_FUNC
    G_FUNC --> G_API
    G_API --> STM32_DRV
    G_API --> MAX14906
    G_API --> MMIO_LATCH

    STM32_DRV --> LL_STM32
    MAX14906 --> SPI_BUS
    MMIO_LATCH --> REG_IO
```
**Diagram: GPIO Driver Hierarchy**

**Sources:** [soc/st/stm32/common/stm32_gpio_shared.h:31-57](), [drivers/gpio/gpio_stm32.c:38-50](), [drivers/gpio/gpio_max14906.c:23-25]()

### STM32 GPIO Implementation

The STM32 GPIO driver utilizes a Port Manager (`gpioport_mgr.c`) to handle shared resources across multiple ports (GPIOA, GPIOB, etc.). It abstracts the hardware-specific register differences between series (e.g., F1 vs. others).

*   **Port Management:** The driver maintains an array of active ports `gpio_ports[]` [soc/st/stm32/common/gpioport_mgr.c:92-95]().
*   **Pin Configuration:** `stm32_gpioport_configure_pin` handles the mapping of Zephyr flags (Pull-up, Open-drain, Speed) to hardware registers like `MODER`, `OTYPER`, and `PUPDR` [soc/st/stm32/common/gpioport_mgr.c:133-136]().
*   **F1 Series Specialization:** The F1 series uses a combined `CNF/MODE` register structure [soc/st/stm32/common/pinctrl_soc.h:78-86](), which the driver handles via specific logic in `gpio_stm32_flags_to_conf` [drivers/gpio/gpio_stm32.c:81-96]().

**Sources:** [soc/st/stm32/common/gpioport_mgr.c:120-131](), [drivers/gpio/gpio_stm32.c:55-129](), [soc/st/stm32/common/pinctrl_soc.h:59-75]()

### SPI-Based GPIO Expanders (MAX14906/MAX14916)

Drivers like `gpio_max14906.c` implement the GPIO API over serial buses. These devices often include advanced diagnostic features.

*   **Diagnostic Integration:** The MAX14906 driver performs SPI transactions to read fault registers (`OVER_LD_FAULT`, `SHT_VDD_FAULT`) during GPIO operations [drivers/gpio/gpio_max14906.c:33-52]().
*   **Synchronous Operations:** Unlike SoC GPIO, these drivers involve SPI overhead, making `gpio_port_set_bits_raw` a blocking bus transaction [drivers/gpio/gpio_max14916.c:205-217]().

**Sources:** [drivers/gpio/gpio_max14906.c:77-101](), [drivers/gpio/gpio_max14916.c:110-203]()

---

## Pulse-Width Modulation (PWM)

### Architecture and Capture Support

The PWM subsystem provides a generic interface for generating periodic waveforms and, optionally, capturing input signal timings.

```mermaid
graph LR
    subgraph "Code Entity Space"
        PWM_API["include/zephyr/drivers/pwm.h"]
        PWM_STM32["drivers/pwm/pwm_stm32.c"]
        PWM_DT["struct pwm_dt_spec"]
    end

    subgraph "Hardware Entity Space"
        TIM["Timer Peripheral (TIMx)"]
        CH["Channels (CH1-CH4)"]
        AFIO["Alternate Function I/O"]
    end

    PWM_DT -->|Refers to| PWM_STM32
    PWM_STM32 -->|Controls| TIM
    TIM -->|Drives| CH
    CH -->|Mapped via| AFIO
```
**Diagram: PWM Code to Hardware Mapping**

**Key API Structures:**
*   `struct pwm_dt_spec`: Encapsulates the device, channel, period (ns), and flags (e.g., `PWM_POLARITY_INVERTED`) [include/zephyr/drivers/pwm.h:141-150]().
*   `pwm_set_cycles()`: The primary function to update duty cycle and period using hardware-specific clock ticks [include/zephyr/drivers/pwm.h:601-610]().

**Sources:** [include/zephyr/drivers/pwm.h:18-30](), [drivers/pwm/pwm_stm32.c:103-112]()

### STM32 PWM Implementation

The STM32 driver leverages the general-purpose timers (TIMx) to generate PWM signals.

*   **Complementary Channels:** Supports advanced timer features like complementary outputs (CHxN) and dead-time insertion [drivers/pwm/pwm_stm32.c:148-161]().
*   **PWM Capture:** When `CONFIG_PWM_CAPTURE` is enabled, the driver can measure the period and pulse width of incoming signals using input capture interrupts [drivers/pwm/pwm_stm32.c:60-92]().
*   **Center-Aligned Mode:** Supports center-aligned PWM patterns, often used in motor control to reduce EMI [drivers/pwm/pwm_stm32.c:239-251]().

**Sources:** [drivers/pwm/pwm_stm32.c:114-127](), [include/zephyr/dt-bindings/pwm/stm32_pwm.h:1-20]()

---

## Analog-to-Digital Converters (ADC)

While the provided files focus heavily on GPIO and PWM, ADC integration in Zephyr typically follows a similar pattern of devicetree-defined channels and a common API (`adc_read()`).

### STM32 ADC Considerations
In the STM32 ecosystem, ADC pins are configured via pinctrl as `ANALOG` mode [soc/st/stm32/common/pinctrl_soc.h:110](). The `gpio_stm32` driver explicitly handles transitions to analog mode to prevent digital input buffer leakage when the pin is used for sensing [drivers/gpio/gpio_stm32.c:105-111]().

---

## Interrupt Handling and Event Management

### GPIO Interrupts (EXTI)

For SoC-based GPIOs, interrupts are typically routed through an External Interrupt Controller (EXTI).

*   **Callback Dispatch:** `gpio_stm32_isr` is the entry point for hardware interrupts, which then fires user-registered callbacks via `gpio_fire_callbacks` [drivers/gpio/gpio_stm32.c:44-50]().
*   **Line Management:** The driver manages the mapping between GPIO pins and EXTI lines, ensuring that only one port can own a specific EXTI line at a time [drivers/gpio/gpio_stm32.c:193-206]().

### PWM Events

The experimental `PWM_EVENT` API allows triggering actions based on timer events:
*   **Period Event:** Triggered at the end of each PWM cycle [include/zephyr/drivers/pwm.h:89]().
*   **Compare/Capture Event:** Triggered when the counter matches a specific value [include/zephyr/drivers/pwm.h:99-103]().

**Sources:** [drivers/pwm/Kconfig:35-40](), [include/zephyr/drivers/pwm.h:81-105]()

---

## Configuration and Build System

### Kconfig Options

| Symbol | Purpose |
| :--- | :--- |
| `CONFIG_GPIO` | Enables the GPIO driver subsystem [drivers/gpio/Kconfig:1-10]() |
| `CONFIG_PWM` | Enables the PWM driver subsystem [drivers/pwm/Kconfig:6-9]() |
| `CONFIG_PWM_CAPTURE` | Enables API for capturing pulse/period widths [drivers/pwm/Kconfig:29-33]() |
| `CONFIG_GPIO_STM32` | Specific driver for STM32 SoC GPIOs [drivers/gpio/Kconfig]() |

### Devicetree Bindings

Peripherals are defined in DTS using specific compatibles:
*   `st,stm32-gpio`: SoC GPIO controllers [soc/st/stm32/common/gpioport_mgr.c:6]().
*   `st,stm32-pwm`: Timer-based PWM generation [drivers/pwm/pwm_stm32.c:9]().
*   `adi,max14906-gpio`: SPI-attached industrial digital IO [drivers/gpio/gpio_max14906.c:23]().

**Sources:** [drivers/gpio/CMakeLists.txt:1-20](), [drivers/pwm/CMakeLists.txt:1-20](), [tests/drivers/build_all/gpio/app.overlay:18-32]()

---

# Page: Watchdog and RTC Drivers

# Watchdog and RTC Drivers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [boards/nordic/nrf54h20dk/nrf54h20dk_nrf54h20-memory_map.dtsi](boards/nordic/nrf54h20dk/nrf54h20dk_nrf54h20-memory_map.dtsi)
- [boards/nordic/nrf54h20dk/nrf54h20dk_nrf54h20_cpurad.dts](boards/nordic/nrf54h20dk/nrf54h20dk_nrf54h20_cpurad.dts)
- [boards/nordic/nrf9280pdk/nrf9280pdk_nrf9280-memory_map.dtsi](boards/nordic/nrf9280pdk/nrf9280pdk_nrf9280-memory_map.dtsi)
- [drivers/entropy/Kconfig.nrf_cracen](drivers/entropy/Kconfig.nrf_cracen)
- [drivers/flash/Kconfig.nrf_mram](drivers/flash/Kconfig.nrf_mram)
- [drivers/flash/soc_flash_nrf_mram.c](drivers/flash/soc_flash_nrf_mram.c)
- [drivers/hwinfo/hwinfo_nrf.c](drivers/hwinfo/hwinfo_nrf.c)
- [drivers/ieee802154/CMakeLists.txt](drivers/ieee802154/CMakeLists.txt)
- [drivers/ieee802154/Kconfig](drivers/ieee802154/Kconfig)
- [drivers/ieee802154/Kconfig.silabs_efr32](drivers/ieee802154/Kconfig.silabs_efr32)
- [drivers/ieee802154/ieee802154_silabs_efr32.c](drivers/ieee802154/ieee802154_silabs_efr32.c)
- [drivers/ieee802154/ieee802154_silabs_efr32.h](drivers/ieee802154/ieee802154_silabs_efr32.h)
- [drivers/mbox/mbox_nrf_vevif_task_tx.c](drivers/mbox/mbox_nrf_vevif_task_tx.c)
- [drivers/serial/Kconfig.nrfx](drivers/serial/Kconfig.nrfx)
- [drivers/serial/uart_nrfx_uarte.c](drivers/serial/uart_nrfx_uarte.c)
- [drivers/watchdog/CMakeLists.txt](drivers/watchdog/CMakeLists.txt)
- [drivers/watchdog/Kconfig](drivers/watchdog/Kconfig)
- [drivers/watchdog/Kconfig.ameba](drivers/watchdog/Kconfig.ameba)
- [drivers/watchdog/Kconfig.nrf_gswdt](drivers/watchdog/Kconfig.nrf_gswdt)
- [drivers/watchdog/wdt_ameba.c](drivers/watchdog/wdt_ameba.c)
- [drivers/watchdog/wdt_nrf_gswdt.c](drivers/watchdog/wdt_nrf_gswdt.c)
- [dts/bindings/ieee802154/silabs,efr32-ieee802154.yaml](dts/bindings/ieee802154/silabs,efr32-ieee802154.yaml)
- [dts/bindings/watchdog/nordic,nrf-gswdt.yaml](dts/bindings/watchdog/nordic,nrf-gswdt.yaml)
- [dts/vendor/nordic/nrf54h20.dtsi](dts/vendor/nordic/nrf54h20.dtsi)
- [dts/vendor/nordic/nrf9280.dtsi](dts/vendor/nordic/nrf9280.dtsi)
- [modules/hal_nordic/nrfs/CMakeLists.txt](modules/hal_nordic/nrfs/CMakeLists.txt)
- [modules/hal_nordic/nrfs/Kconfig](modules/hal_nordic/nrfs/Kconfig)
- [modules/hal_nordic/nrfs/nrfs_config.h](modules/hal_nordic/nrfs/nrfs_config.h)
- [modules/hal_silabs/simplicity_sdk/CMakeLists.txt](modules/hal_silabs/simplicity_sdk/CMakeLists.txt)
- [modules/hal_silabs/simplicity_sdk/config/sl_rail_util_pa_config.h](modules/hal_silabs/simplicity_sdk/config/sl_rail_util_pa_config.h)
- [modules/hal_silabs/simplicity_sdk/config/sl_rail_util_pa_tables_config.h](modules/hal_silabs/simplicity_sdk/config/sl_rail_util_pa_tables_config.h)
- [modules/hal_silabs/simplicity_sdk/config/sl_rail_util_rf_path_switch_config.h](modules/hal_silabs/simplicity_sdk/config/sl_rail_util_rf_path_switch_config.h)
- [modules/hal_silabs/simplicity_sdk/config/sl_rail_util_sequencer_config.h](modules/hal_silabs/simplicity_sdk/config/sl_rail_util_sequencer_config.h)
- [modules/hal_silabs/simplicity_sdk/src/blob_stubs.c](modules/hal_silabs/simplicity_sdk/src/blob_stubs.c)
- [modules/hal_silabs/simplicity_sdk/src/blob_stubs_module.c](modules/hal_silabs/simplicity_sdk/src/blob_stubs_module.c)
- [samples/drivers/watchdog/boards/nrf54h20dk_nrf54h20_cpuapp_nrf_gswdt.overlay](samples/drivers/watchdog/boards/nrf54h20dk_nrf54h20_cpuapp_nrf_gswdt.overlay)
- [samples/drivers/watchdog/boards/nrf54lm20dk_nrf54lm20b_cpuapp.overlay](samples/drivers/watchdog/boards/nrf54lm20dk_nrf54lm20b_cpuapp.overlay)
- [samples/drivers/watchdog/sample.yaml](samples/drivers/watchdog/sample.yaml)
- [soc/nordic/CMakeLists.txt](soc/nordic/CMakeLists.txt)
- [soc/nordic/Kconfig](soc/nordic/Kconfig)
- [soc/nordic/Kconfig.defconfig](soc/nordic/Kconfig.defconfig)
- [soc/nordic/common/CMakeLists.txt](soc/nordic/common/CMakeLists.txt)
- [soc/nordic/common/Kconfig](soc/nordic/common/Kconfig)
- [soc/nordic/common/haltium_pm_s2ram.h](soc/nordic/common/haltium_pm_s2ram.h)
- [soc/nordic/common/haltium_power.h](soc/nordic/common/haltium_power.h)
- [soc/nordic/common/poweroff.c](soc/nordic/common/poweroff.c)
- [soc/nordic/common/shell_remote.c](soc/nordic/common/shell_remote.c)
- [soc/nordic/common/uicr/Kconfig.sysbuild](soc/nordic/common/uicr/Kconfig.sysbuild)
- [soc/nordic/common/vpr/Kconfig](soc/nordic/common/vpr/Kconfig)
- [soc/nordic/common/vpr/soc_idle.c](soc/nordic/common/vpr/soc_idle.c)
- [soc/nordic/common/vpr/soc_init.c](soc/nordic/common/vpr/soc_init.c)
- [soc/nordic/nrf53/soc.c](soc/nordic/nrf53/soc.c)
- [soc/nordic/nrf54h/CMakeLists.txt](soc/nordic/nrf54h/CMakeLists.txt)
- [soc/nordic/nrf54h/Kconfig](soc/nordic/nrf54h/Kconfig)
- [soc/nordic/nrf54h/soc.c](soc/nordic/nrf54h/soc.c)
- [soc/nordic/nrf71/Kconfig](soc/nordic/nrf71/Kconfig)
- [soc/nordic/nrf71/soc.c](soc/nordic/nrf71/soc.c)
- [soc/nordic/nrf71/soc.h](soc/nordic/nrf71/soc.h)
- [soc/nordic/nrf92/Kconfig](soc/nordic/nrf92/Kconfig)
- [soc/nordic/nrf92/soc.c](soc/nordic/nrf92/soc.c)
- [soc/silabs/silabs_s2/soc.c](soc/silabs/silabs_s2/soc.c)
- [soc/silabs/silabs_s2/soc_radio.c](soc/silabs/silabs_s2/soc_radio.c)
- [soc/silabs/silabs_s2/soc_radio.h](soc/silabs/silabs_s2/soc_radio.h)
- [tests/drivers/counter/counter_basic_api/Kconfig](tests/drivers/counter/counter_basic_api/Kconfig)
- [tests/drivers/counter/counter_basic_api/boards/ai_m62_12f_kit.overlay](tests/drivers/counter/counter_basic_api/boards/ai_m62_12f_kit.overlay)
- [tests/drivers/counter/counter_basic_api/boards/ai_wb2_12f_kit.overlay](tests/drivers/counter/counter_basic_api/boards/ai_wb2_12f_kit.overlay)
- [tests/drivers/counter/counter_basic_api/boards/dt_xt_zb1_devkit.overlay](tests/drivers/counter/counter_basic_api/boards/dt_xt_zb1_devkit.overlay)
- [tests/drivers/counter/counter_basic_api/boards/microchip/pic32cx_sg41_cult_tc0.overlay](tests/drivers/counter/counter_basic_api/boards/microchip/pic32cx_sg41_cult_tc0.overlay)
- [tests/drivers/counter/counter_basic_api/boards/microchip/pic32cx_sg61_cult_rtc.overlay](tests/drivers/counter/counter_basic_api/boards/microchip/pic32cx_sg61_cult_rtc.overlay)
- [tests/drivers/counter/counter_basic_api/boards/microchip/sam_e54_xpro_rtc.overlay](tests/drivers/counter/counter_basic_api/boards/microchip/sam_e54_xpro_rtc.overlay)
- [tests/drivers/counter/counter_basic_api/boards/microchip/sam_e54_xpro_tc0.overlay](tests/drivers/counter/counter_basic_api/boards/microchip/sam_e54_xpro_tc0.overlay)
- [tests/drivers/counter/counter_basic_api/boards/pic32cm_jh01_cpro_tc0.overlay](tests/drivers/counter/counter_basic_api/boards/pic32cm_jh01_cpro_tc0.overlay)
- [tests/drivers/counter/counter_basic_api/boards/rtl8752h_evb_rtl8752hjl.conf](tests/drivers/counter/counter_basic_api/boards/rtl8752h_evb_rtl8752hjl.conf)
- [tests/drivers/counter/counter_basic_api/boards/rtl8752h_evb_rtl8752hjl.overlay](tests/drivers/counter/counter_basic_api/boards/rtl8752h_evb_rtl8752hjl.overlay)
- [tests/drivers/counter/counter_basic_api/boards/rtl87x2g_evb_a_rtl8762gku.overlay](tests/drivers/counter/counter_basic_api/boards/rtl87x2g_evb_a_rtl8762gku.overlay)
- [tests/drivers/counter/counter_basic_api/src/test_counter.c](tests/drivers/counter/counter_basic_api/src/test_counter.c)
- [tests/drivers/counter/counter_basic_api/testcase.yaml](tests/drivers/counter/counter_basic_api/testcase.yaml)
- [tests/drivers/watchdog/wdt_basic_api/Kconfig](tests/drivers/watchdog/wdt_basic_api/Kconfig)
- [tests/drivers/watchdog/wdt_basic_api/boards/nrf54h20dk_nrf54h20_cpuapp_nrf_gswdt.overlay](tests/drivers/watchdog/wdt_basic_api/boards/nrf54h20dk_nrf54h20_cpuapp_nrf_gswdt.overlay)
- [tests/drivers/watchdog/wdt_basic_api/src/test_wdt.c](tests/drivers/watchdog/wdt_basic_api/src/test_wdt.c)
- [tests/drivers/watchdog/wdt_basic_api/testcase.yaml](tests/drivers/watchdog/wdt_basic_api/testcase.yaml)

</details>



## Purpose and Scope

This page documents the watchdog timer and real-time clock (RTC) driver implementations in the Zephyr RTOS. Watchdog drivers provide hardware-based system reset mechanisms for detecting and recovering from software hangs, while RTC and Counter drivers manage time-keeping, alarms, and high-precision timing peripherals. This documentation covers the driver architecture, configuration patterns, and hardware integration across Nordic Semiconductor, NXP, STM32, and other supported platforms.

---

## Watchdog Driver Architecture

Watchdog drivers in Zephyr follow the standard driver framework pattern defined in [Device Driver Framework](#5). The watchdog subsystem provides APIs for configuring timeout periods, feeding the watchdog to prevent resets, and handling timeout callbacks before an unconditional reset occurs.

### Core Watchdog API and Configuration

The watchdog driver interface, defined in `include/zephyr/drivers/watchdog.h`, supports the following operations:
*   **Install**: `wdt_install_timeout()` sets up a watchdog channel with specific `wdt_timeout_cfg` [tests/drivers/watchdog/wdt_basic_api/src/test_wdt.c:169-172]().
*   **Setup**: `wdt_setup()` enables the watchdog instance with global options (e.g., pause during sleep or halt during debugging).
*   **Feed**: `wdt_feed()` resets the watchdog counter to prevent system reset [tests/drivers/watchdog/wdt_basic_api/src/test_wdt.c:12-13]().

### Hardware-Specific Implementations

Zephyr supports a wide variety of hardware watchdog implementations via Kconfig and Device Tree:
*   **Nordic Semiconductor**: Supports the standard `nordic,nrf-wdt` and the newer Global Secure Watchdog `nordic,nrf-gswdt` [drivers/watchdog/Kconfig.nrf_gswdt:1-5]().
*   **NXP**: Includes support for `nxp,s32-wdog`, `nxp,imx-wdog`, and `nxp,rtwdog` [drivers/watchdog/CMakeLists.txt:38-54]().
*   **STM32**: Implements Independent Watchdog (IWDG) and Window Watchdog (WWDG) [drivers/watchdog/CMakeLists.txt:10-78]().
*   **Counter-based Watchdog**: A software-emulated watchdog (`zephyr,counter-watchdog`) that uses a standard counter peripheral to trigger resets or callbacks [drivers/watchdog/Kconfig:56-69]().

**Sources:** [drivers/watchdog/Kconfig:1-148](), [drivers/watchdog/CMakeLists.txt:1-82](), [tests/drivers/watchdog/wdt_basic_api/src/test_wdt.c:65-141]()

---

## RTC and Counter Driver Architecture

Real-Time Clock (RTC) and Counter drivers manage time-keeping and high-resolution timing. While RTCs typically focus on wall-clock time (seconds, minutes, hours), Zephyr's Counter API provides a unified interface for both high-frequency timers and low-frequency RTCs.

### Counter API Entities

The Counter API allows for fine-grained control over hardware timers:
*   **Alarms**: Scheduled interrupts based on a specific counter value [tests/drivers/counter/counter_basic_api/src/test_counter.c:24-25]().
*   **Top Value**: The maximum value of the counter before it wraps around.
*   **Guard Period**: A protection window to prevent setting alarms too close to the current counter value [tests/drivers/counter/counter_basic_api/src/test_counter.c:231-232]().

### Nordic nRF54H20 Clock Integration

The nRF54H20 SoC demonstrates complex RTC/Clock integration, where multiple clock sources (HFXO, LFXO, FLL) feed various domains [dts/vendor/nordic/nrf54h20.dtsi:166-215]().
*   **LFXO**: A 32.768 kHz oscillator used for low-power timekeeping [dts/vendor/nordic/nrf54h20.dtsi:174-179]().
*   **LFCLK**: The low-frequency clock derived from LFXO or LFRC, providing the base for RTC peripherals [dts/vendor/nordic/nrf54h20.dtsi:204-215]().

**Sources:** [tests/drivers/counter/counter_basic_api/src/test_counter.c:39-211](), [dts/vendor/nordic/nrf54h20.dtsi:166-222]()

---

## Code Entity Mapping

The following diagrams bridge the gap between hardware concepts and the specific C entities used in the Zephyr codebase.

### Watchdog Configuration and API Mapping

This diagram maps the `watchdog.h` API and Kconfig symbols to the driver lifecycle.

Title: Watchdog Code Entity Mapping
```mermaid
graph TD
    subgraph "Public API (watchdog.h)"
        WDT_INSTALL["wdt_install_timeout()"]
        WDT_SETUP["wdt_setup()"]
        WDT_FEED["wdt_feed()"]
    end

    subgraph "Driver Implementation Space"
        NRFX_WDT["wdt_nrfx.c"]
        GSWDT["wdt_nrf_gswdt.c"]
        STM32_IWDG["wdt_iwdg_stm32.c"]
    end

    subgraph "Kconfig Symbols"
        K_WDT["CONFIG_WATCHDOG"]
        K_GSWDT["CONFIG_WDT_NRF_GSWDT"]
        K_BOOT_DIS["CONFIG_WDT_DISABLE_AT_BOOT"]
    end

    K_WDT --> WDT_SETUP
    WDT_INSTALL -->|Configures| WDT_CFG["struct wdt_timeout_cfg"]
    WDT_CFG -->|Handled by| NRFX_WDT
    WDT_CFG -->|Handled by| GSWDT
    K_BOOT_DIS -->|Logic in| SYS_INIT["System Initialization"]
```
**Sources:** [drivers/watchdog/Kconfig:7-32](), [drivers/watchdog/CMakeLists.txt:1-82](), [tests/drivers/watchdog/wdt_basic_api/src/test_wdt.c:61-172]()

### Counter and RTC Peripheral Mapping

This diagram shows how various hardware compatibles are associated with the `counter` driver tests and API.

Title: Counter/RTC Peripheral Entity Mapping
```mermaid
graph LR
    subgraph "Hardware Compatibles (DTS)"
        N_RTC["nordic,nrf-rtc"]
        S_RTC["st,stm32-rtc"]
        NXP_RTC["nxp,rtc"]
        SIL_RTC["silabs,gecko-rtcc"]
    end

    subgraph "Test/API Logic"
        DEV_LIST["devices[] array"]
        ALARM_CFG["struct counter_alarm_cfg"]
        TOP_CFG["struct counter_top_cfg"]
    end

    N_RTC -->|CONFIG_COUNTER_NRF_RTC| DEV_LIST
    S_RTC -->|CONFIG_COUNTER_RTC_STM32| DEV_LIST
    NXP_RTC -->|CONFIG_COUNTER_MCUX_RTC| DEV_LIST
    SIL_RTC -->|CONFIG_COUNTER_GECKO_RTCC| DEV_LIST

    DEV_LIST -->|API Target| ALARM_CFG
```
**Sources:** [tests/drivers/counter/counter_basic_api/src/test_counter.c:39-107](), [tests/drivers/counter/counter_basic_api/testcase.yaml:26-37]()

---

## Hardware Integration: nRF MRAM and Retention

Modern SoCs like the nRF54 series utilize Magnetoresistive RAM (MRAM) which requires specific handling during system resets and watchdog events.

### MRAM Corruption Detection
The `flash_nrf_mram.c` driver implements a safety mechanism `nrf_mram_detect_corrupt_word` to probe MRAM words and detect BusFaults that might occur during unstable power states or resets [drivers/flash/soc_flash_nrf_mram.c:66-103](). It temporarily masks fault handling using `__set_FAULTMASK(1)` and ignores BusFault escalation via `SCB_CCR_BFHFNMIGN_Msk` [drivers/flash/soc_flash_nrf_mram.c:75-76]().

### Retention Across Reset
For testing watchdog resets, variables like `m_state` and `m_testcase_index` are placed in a `.noinit` section [tests/drivers/watchdog/wdt_basic_api/src/test_wdt.c:188-198](). This ensures that the state is preserved across the hardware reset triggered by the watchdog, allowing the test runner to verify that the reset actually occurred [tests/drivers/watchdog/wdt_basic_api/src/test_wdt.c:12-14]().

**Sources:** [drivers/flash/soc_flash_nrf_mram.c:66-103](), [tests/drivers/watchdog/wdt_basic_api/src/test_wdt.c:184-203]()

---

## Device Tree Configuration Examples

### Nordic Global Secure Watchdog (GSWDT)
The GSWDT is configured in the nRF54H20 device tree and is used for high-reliability applications where the watchdog must be serviced via a secure service [tests/drivers/watchdog/wdt_basic_api/testcase.yaml:210-218]().

```dts
/* Example GSWDT Overlay */
&gswdt {
    status = "okay";
    clock-frequency = <32768>;
};
```

### Counter-based Watchdog
When hardware watchdog limitations must be overcome (e.g., to allow time for printing debug logs before a hard reset), a counter-based watchdog can be used [drivers/watchdog/Kconfig:62-69]().

```dts
/ {
    aliases {
        watchdog0 = &wdt_counter;
    };

    wdt_counter: wdt-counter {
        compatible = "zephyr,counter-watchdog";
        counter = <&rtc0>;
    };
};
```

**Sources:** [tests/drivers/watchdog/wdt_basic_api/testcase.yaml:117-121](), [drivers/watchdog/Kconfig:56-69]()

---

## Power Management Integration

Watchdog and RTC drivers must interact with the Zephyr Power Management (PM) subsystem to ensure system stability during low-power transitions.

*   **Watchdog and PM**: Some watchdogs (like Silicon Labs SiWx91x) require PM device runtime support to stay active or properly suspend during deep sleep [tests/drivers/watchdog/wdt_basic_api/testcase.yaml:204-209]().
*   **RTC as Wakeup Source**: RTCs are frequently used as the primary wakeup source from `suspend-to-ram` (s2ram) or `suspend-to-idle` states [dts/vendor/nordic/nrf54h20.dtsi:135-157]().
*   **MRAM Latency**: On nRF54H series, MRAM latency and readiness must be checked via `NRF_MRAMC110->READY` before access if power management has transitioned the memory controller [drivers/flash/soc_flash_nrf_mram.c:180-192]().

**Sources:** [tests/drivers/watchdog/wdt_basic_api/testcase.yaml:204-209](), [dts/vendor/nordic/nrf54h20.dtsi:135-157](), [drivers/flash/soc_flash_nrf_mram.c:180-192]()

---

# Page: Networking Stack

# Networking Stack

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [boards/nxp/lpcxpresso55s69/Kconfig.defconfig](boards/nxp/lpcxpresso55s69/Kconfig.defconfig)
- [doc/services/connectivity/networking/api/net_shell.rst](doc/services/connectivity/networking/api/net_shell.rst)
- [include/zephyr/drivers/entropy.h](include/zephyr/drivers/entropy.h)
- [include/zephyr/net/coap.h](include/zephyr/net/coap.h)
- [include/zephyr/net/coap_client.h](include/zephyr/net/coap_client.h)
- [include/zephyr/net/coap_client_tcp.h](include/zephyr/net/coap_client_tcp.h)
- [include/zephyr/net/dhcpv4_server.h](include/zephyr/net/dhcpv4_server.h)
- [include/zephyr/net/icmp.h](include/zephyr/net/icmp.h)
- [include/zephyr/net/igmp.h](include/zephyr/net/igmp.h)
- [include/zephyr/net/ipv4_nat.h](include/zephyr/net/ipv4_nat.h)
- [include/zephyr/net/mld.h](include/zephyr/net/mld.h)
- [include/zephyr/net/net_if.h](include/zephyr/net/net_if.h)
- [include/zephyr/net/net_pkt.h](include/zephyr/net/net_pkt.h)
- [lib/uuid/CMakeLists.txt](lib/uuid/CMakeLists.txt)
- [modules/hal_nordic/nrf_802154/radio/platform/nrf_802154_random_zephyr.c](modules/hal_nordic/nrf_802154/radio/platform/nrf_802154_random_zephyr.c)
- [modules/mbedtls/CMakeLists.txt](modules/mbedtls/CMakeLists.txt)
- [modules/mbedtls/Kconfig](modules/mbedtls/Kconfig)
- [modules/mbedtls/Kconfig.ciphersuites](modules/mbedtls/Kconfig.ciphersuites)
- [modules/mbedtls/Kconfig.deprecated](modules/mbedtls/Kconfig.deprecated)
- [modules/mbedtls/Kconfig.mbedtls](modules/mbedtls/Kconfig.mbedtls)
- [modules/mbedtls/Kconfig.tf-psa-crypto](modules/mbedtls/Kconfig.tf-psa-crypto)
- [modules/mbedtls/configs/config-mbedtls.h](modules/mbedtls/configs/config-mbedtls.h)
- [modules/mbedtls/configs/config-tf-psa-crypto.h](modules/mbedtls/configs/config-tf-psa-crypto.h)
- [modules/mbedtls/legacy_support.cmake](modules/mbedtls/legacy_support.cmake)
- [modules/mbedtls/zephyr_entropy.c](modules/mbedtls/zephyr_entropy.c)
- [modules/mbedtls/zephyr_init.c](modules/mbedtls/zephyr_init.c)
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
- [samples/boards/st/power_mgmt/suspend_to_ram/src/main.c](samples/boards/st/power_mgmt/suspend_to_ram/src/main.c)
- [samples/net/cloud/aws_iot_mqtt/prj.conf](samples/net/cloud/aws_iot_mqtt/prj.conf)
- [samples/net/cloud/mqtt_azure/prj.conf](samples/net/cloud/mqtt_azure/prj.conf)
- [samples/net/lwm2m_client/overlay-dtls-cert.conf](samples/net/lwm2m_client/overlay-dtls-cert.conf)
- [samples/net/mqtt_publisher/src/main.c](samples/net/mqtt_publisher/src/main.c)
- [samples/net/mqtt_publisher/src/test_certs.h](samples/net/mqtt_publisher/src/test_certs.h)
- [samples/net/secure_mqtt_sensor_actuator/prj.conf](samples/net/secure_mqtt_sensor_actuator/prj.conf)
- [samples/net/sockets/big_http_download/overlay-tls.conf](samples/net/sockets/big_http_download/overlay-tls.conf)
- [samples/net/sockets/coap_server/src/observer.c](samples/net/sockets/coap_server/src/observer.c)
- [samples/subsys/mgmt/hawkbit/overlay-tls.conf](samples/subsys/mgmt/hawkbit/overlay-tls.conf)
- [samples/subsys/mgmt/mcumgr/smp_svr/udp-dtls.conf](samples/subsys/mgmt/mcumgr/smp_svr/udp-dtls.conf)
- [samples/tfm_integration/psa_crypto/prj.conf](samples/tfm_integration/psa_crypto/prj.conf)
- [soc/st/stm32/stm32wbax/hci_if/linklayer_plat_adapt.c](soc/st/stm32/stm32wbax/hci_if/linklayer_plat_adapt.c)
- [soc/st/stm32/stm32wbax/hci_if/sys_wireless_plat.c](soc/st/stm32/stm32wbax/hci_if/sys_wireless_plat.c)
- [subsys/bluetooth/controller/ll_sw/openisa/lll/lll.c](subsys/bluetooth/controller/ll_sw/openisa/lll/lll.c)
- [subsys/bluetooth/crypto/CMakeLists.txt](subsys/bluetooth/crypto/CMakeLists.txt)
- [subsys/bluetooth/mesh/CMakeLists.txt](subsys/bluetooth/mesh/CMakeLists.txt)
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
- [subsys/net/lib/coap/CMakeLists.txt](subsys/net/lib/coap/CMakeLists.txt)
- [subsys/net/lib/coap/Kconfig](subsys/net/lib/coap/Kconfig)
- [subsys/net/lib/coap/coap.c](subsys/net/lib/coap/coap.c)
- [subsys/net/lib/coap/coap_client.c](subsys/net/lib/coap/coap_client.c)
- [subsys/net/lib/coap/coap_client_tcp.c](subsys/net/lib/coap/coap_client_tcp.c)
- [subsys/net/lib/coap/coap_server.c](subsys/net/lib/coap/coap_server.c)
- [subsys/net/lib/dhcpv4/Kconfig](subsys/net/lib/dhcpv4/Kconfig)
- [subsys/net/lib/dhcpv4/dhcpv4_internal.h](subsys/net/lib/dhcpv4/dhcpv4_internal.h)
- [subsys/net/lib/dhcpv4/dhcpv4_server.c](subsys/net/lib/dhcpv4/dhcpv4_server.c)
- [subsys/net/lib/dns/mdns_responder.c](subsys/net/lib/dns/mdns_responder.c)
- [subsys/net/lib/lwm2m/Kconfig](subsys/net/lib/lwm2m/Kconfig)
- [subsys/net/lib/lwm2m/lwm2m_obj_firmware.c](subsys/net/lib/lwm2m/lwm2m_obj_firmware.c)
- [subsys/net/lib/ptp/Kconfig](subsys/net/lib/ptp/Kconfig)
- [subsys/net/lib/ptp/btca.c](subsys/net/lib/ptp/btca.c)
- [subsys/net/lib/ptp/clock.c](subsys/net/lib/ptp/clock.c)
- [subsys/net/lib/ptp/clock.h](subsys/net/lib/ptp/clock.h)
- [subsys/net/lib/ptp/msg.c](subsys/net/lib/ptp/msg.c)
- [subsys/net/lib/ptp/msg.h](subsys/net/lib/ptp/msg.h)
- [subsys/net/lib/ptp/port.c](subsys/net/lib/ptp/port.c)
- [subsys/net/lib/ptp/port.h](subsys/net/lib/ptp/port.h)
- [subsys/net/lib/ptp/ptp.c](subsys/net/lib/ptp/ptp.c)
- [subsys/net/lib/ptp/transport.c](subsys/net/lib/ptp/transport.c)
- [subsys/net/lib/sockets/Kconfig](subsys/net/lib/sockets/Kconfig)
- [subsys/net/lib/sockets/sockets_tls.c](subsys/net/lib/sockets/sockets_tls.c)
- [subsys/net/lib/zperf/zperf_shell.c](subsys/net/lib/zperf/zperf_shell.c)
- [subsys/portability/posix/c_lib_ext/getentropy.c](subsys/portability/posix/c_lib_ext/getentropy.c)
- [subsys/random/random_entropy_device.c](subsys/random/random_entropy_device.c)
- [subsys/secure_storage/CMakeLists.txt](subsys/secure_storage/CMakeLists.txt)
- [subsys/secure_storage/include/internal/zephyr/secure_storage/its/common.h](subsys/secure_storage/include/internal/zephyr/secure_storage/its/common.h)
- [subsys/secure_storage/include/psa/internal_trusted_storage.h](subsys/secure_storage/include/psa/internal_trusted_storage.h)
- [subsys/secure_storage/src/its/transform/aead.c](subsys/secure_storage/src/its/transform/aead.c)
- [tests/bluetooth/host/crypto/CMakeLists.txt](tests/bluetooth/host/crypto/CMakeLists.txt)
- [tests/bluetooth/mesh/brg/CMakeLists.txt](tests/bluetooth/mesh/brg/CMakeLists.txt)
- [tests/bluetooth/mesh/delayable_msg/CMakeLists.txt](tests/bluetooth/mesh/delayable_msg/CMakeLists.txt)
- [tests/bluetooth/mesh/net/CMakeLists.txt](tests/bluetooth/mesh/net/CMakeLists.txt)
- [tests/bluetooth/mesh/rpl/CMakeLists.txt](tests/bluetooth/mesh/rpl/CMakeLists.txt)
- [tests/boards/espressif/wifi/src/main.c](tests/boards/espressif/wifi/src/main.c)
- [tests/crypto/crypto_hash/prj_mtls_shim.conf](tests/crypto/crypto_hash/prj_mtls_shim.conf)
- [tests/net/checksum_offload/src/main.c](tests/net/checksum_offload/src/main.c)
- [tests/net/iface/src/main.c](tests/net/iface/src/main.c)
- [tests/net/igmp/src/main.c](tests/net/igmp/src/main.c)
- [tests/net/ipv6/prj.conf](tests/net/ipv6/prj.conf)
- [tests/net/ipv6/src/main.c](tests/net/ipv6/src/main.c)
- [tests/net/ipv6_fragment/src/main.c](tests/net/ipv6_fragment/src/main.c)
- [tests/net/lib/coap/src/main.c](tests/net/lib/coap/src/main.c)
- [tests/net/lib/lwm2m/lwm2m_engine/CMakeLists.txt](tests/net/lib/lwm2m/lwm2m_engine/CMakeLists.txt)
- [tests/net/lib/wifi_credentials_backend_psa/CMakeLists.txt](tests/net/lib/wifi_credentials_backend_psa/CMakeLists.txt)
- [tests/net/mld/src/main.c](tests/net/mld/src/main.c)
- [tests/net/ptp/msg_parse/CMakeLists.txt](tests/net/ptp/msg_parse/CMakeLists.txt)
- [tests/net/ptp/msg_parse/prj.conf](tests/net/ptp/msg_parse/prj.conf)
- [tests/net/ptp/msg_parse/src/main.c](tests/net/ptp/msg_parse/src/main.c)
- [tests/net/route/ipv4/CMakeLists.txt](tests/net/route/ipv4/CMakeLists.txt)
- [tests/net/route/ipv4/prj.conf](tests/net/route/ipv4/prj.conf)
- [tests/net/route/ipv4/src/main.c](tests/net/route/ipv4/src/main.c)
- [tests/net/route/ipv4/testcase.yaml](tests/net/route/ipv4/testcase.yaml)
- [tests/net/route/ipv6/CMakeLists.txt](tests/net/route/ipv6/CMakeLists.txt)
- [tests/net/route/ipv6/src/main.c](tests/net/route/ipv6/src/main.c)
- [tests/net/route/ipv6/testcase.yaml](tests/net/route/ipv6/testcase.yaml)
- [tests/net/route_mcast/prj.conf](tests/net/route_mcast/prj.conf)
- [tests/net/socket/tls/prj.conf](tests/net/socket/tls/prj.conf)
- [tests/net/socket/tls_configurations/prj.conf](tests/net/socket/tls_configurations/prj.conf)

</details>



## Purpose and Scope

This document describes the Zephyr RTOS networking stack architecture, covering the complete implementation from physical layer interfaces through application-level protocols. The networking stack provides IPv4/IPv6 networking, wireless protocol support (Wi-Fi, OpenThread, Bluetooth), BSD socket APIs, TLS/DTLS security, and various network services.

For specific subsystem details:
- IP protocol implementation and socket APIs: see [IP Stack and BSD Sockets](#7.1)
- Wi-Fi connection management and WPA security: see [Wi-Fi Management and WPA Supplicant](#7.2)
- Thread mesh networking: see [OpenThread and 802.15.4 Integration](#7.3)
- Bluetooth LE connectivity: see [Bluetooth Stack](#7.4)
- Cryptographic operations and TLS: see [Mbed TLS and PSA Crypto](#7.5)
- Application protocols (DHCP, DNS, etc.): see [Network Services and Protocols](#7.6)

## Architecture Overview

The networking stack implements a layered architecture with L2 network interfaces, IP protocol processing, transport protocols, and application-level services. The stack integrates with external protocol implementations (WPA Supplicant, OpenThread, Mbed TLS) through module interfaces.

### Networking Stack Layers

```mermaid
graph TB
    subgraph "Application Layer"
        ["APP"] -- "zsock_socket()" --> ["SOCKET"]
        ["SOCKET"] -- "NET_SOCKETS_SOCKOPT_TLS" --> ["TLS_SOCK"]
        ["HTTP"] -- "TCP" --> ["TCP"]
        ["COAP"] -- "UDP" --> ["UDP"]
    end
    
    subgraph "Transport Layer"
        ["TCP"] -- "net_tcp.c" --> ["IPV4"]
        ["UDP"] -- "net_udp.c" --> ["IPV6"]
        ["ICMP"] -- "net_icmp.c" --> ["IPV4"]
    end
    
    subgraph "Network Layer"
        ["IPV4"] -- "ipv4.c" --> ["ROUTING"]
        ["IPV6"] -- "ipv6.c" --> ["ROUTING"]
        ["ROUTING"] -- "route.c" --> ["NET_IF"]
    end
    
    subgraph "L2 Network Interfaces"
        ["WIFI_L2"] -- "wifi_mgmt.c" --> ["WIFI_DRV"]
        ["ETH_L2"] -- "ethernet.c" --> ["ETH_DRV"]
        ["IEEE802154_L2"] -- "ieee802154_mgmt.c" --> ["IEEE_DRV"]
    end
    
    subgraph "Security Layer"
        ["MBEDTLS"] -- "mbedtls_ssl_context" --> ["PSA_CRYPTO"]
        ["PSA_CRYPTO"] -- "psa_crypto.h" --> ["CRYPTO_DRV"]
    end
```
Sources: [subsys/net/ip/net_core.c:1-100](), [subsys/net/ip/net_if.c:1-50](), [subsys/net/ip/tcp.c:1-50](), [subsys/net/ip/ipv4.c:1-50](), [subsys/net/ip/ipv6.c:1-50]()

### Network Interface Management

Network interfaces (`struct net_if`) provide the abstraction layer between L2 protocols and the IP stack. Each interface is defined in a dedicated linker section and managed by `net_if.c`.

```mermaid
graph LR
    subgraph "Interface Storage"
        ["_net_if_list_start"] -- "struct net_if" --> ["net_if_0"]
        ["net_if_0"] -- "struct net_if" --> ["_net_if_list_end"]
    end

    subgraph "Interface Entities"
        ["net_if_0"] --> ["net_if_ipv6"]
        ["net_if_0"] --> ["net_if_ipv4"]
        ["net_if_0"] --> ["net_linkaddr"]
    end

    subgraph "Address Management"
        ["net_if_ipv6"] -- "CONFIG_NET_IF_MAX_IPV6_COUNT" --> ["net_if_addr"]
        ["net_if_ipv4"] -- "CONFIG_NET_IF_MAX_IPV4_COUNT" --> ["net_if_addr"]
    end
```
Sources: [subsys/net/ip/net_if.c:59-62](), [subsys/net/ip/net_if.c:95-107](), [include/zephyr/net/net_if.h:56-154]()

## Socket Layer Architecture

The socket layer provides BSD-compatible APIs (`zsock_*` functions) with support for native networking, TLS offload, and protocol-specific extensions.

### Socket Configuration Parameters

| Configuration Option | Default | Description |
|---------------------|---------|-------------|
| `CONFIG_NET_SOCKETS_CONNECT_TIMEOUT` | 3000ms | TCP connection timeout [subsys/net/lib/sockets/Kconfig:27-28]() |
| `CONFIG_NET_SOCKETS_DNS_TIMEOUT` | 2000ms | DNS query timeout [subsys/net/lib/sockets/Kconfig:35-37]() |
| `CONFIG_NET_SOCKETS_TLS_CONNECT_TIMEOUT` | 10000ms | TLS handshake timeout [subsys/net/lib/sockets/Kconfig:140-143]() |
| `CONFIG_NET_SOCKET_MAX_SEND_WAIT` | 10000ms | Maximum socket send wait time [subsys/net/lib/sockets/Kconfig:72-74]() |
| `CONFIG_NET_SOCKETS_PRIORITY_DEFAULT` | 50 | Default socket processing priority [subsys/net/lib/sockets/Kconfig:16-18]() |

## TLS/DTLS Security Layer

The security layer integrates Mbed TLS for TLS/DTLS protocols and implements PSA Crypto API for cryptographic operations.

### TLS Socket Context
The `struct tls_context` manages the state for secure sockets, linking BSD socket file descriptors to Mbed TLS sessions.

```mermaid
graph TB
    subgraph "Socket to TLS Mapping"
        ["tls_context"] -- "int sock" --> ["BSD_FD"]
        ["tls_context"] -- "sys_slist_t sessions" --> ["tls_session_context"]
    end

    subgraph "Mbed TLS Integration"
        ["tls_session_context"] -- "mbedtls_ssl_context ssl" --> ["MBEDTLS_API"]
        ["tls_context"] -- "sec_tag_list" --> ["TLS_CREDENTIALS"]
    end
```
Sources: [subsys/net/lib/sockets/sockets_tls.c:178-210](), [subsys/net/lib/sockets/sockets_tls.c:142-175]()

### PSA Crypto Configuration
PSA Crypto is configured via Kconfig to select specific algorithms and key types.

| Feature | Kconfig Symbol | Source |
|---------|----------------|--------|
| AES Support | `PSA_WANT_KEY_TYPE_AES` | [modules/mbedtls/Kconfig.tf-psa-crypto:29]() |
| SHA-256 Support | `PSA_WANT_ALG_SHA_256` | [modules/mbedtls/Kconfig.tf-psa-crypto:77]() |
| GCM Mode | `PSA_WANT_ALG_GCM` | [modules/mbedtls/Kconfig.tf-psa-crypto:32]() |
| HKDF Support | `PSA_WANT_ALG_HKDF_EXTRACT` | [modules/mbedtls/Kconfig.mbedtls:59]() |

## Network Services

The networking stack provides various application-level services including DHCPv4 server, DNS resolver, and Network MIDI 2.0.

### DHCPv4 Server
The DHCPv4 server (enabled via `CONFIG_NET_DHCPV4_SERVER`) manages IP address leases for local network segments. It utilizes the socket service to handle UDP traffic on ports 67 and 68.
Sources: [subsys/net/lib/dhcpv4/dhcpv4_server.c:1-100]()

### Hawkbit FOTA
The Hawkbit client (enabled via `CONFIG_HAWKBIT`) provides managed firmware updates over HTTP/HTTPS. It handles polling, downloading to flash partitions, and triggering MCUboot upgrades.
Sources: [subsys/mgmt/hawkbit/hawkbit.c:1-100](), [subsys/mgmt/hawkbit/Kconfig:1-100]()

## Configuration and Initialization

Network stack initialization is controlled by priority-based system initialization.

| Component | Init Function | Priority | Source |
|-----------|---------------|----------|--------|
| Core Network | `net_core_init()` | 13 | [subsys/net/ip/net_core.c:1-100]() |
| Network Interfaces | `net_if_init()` | Subsys | [subsys/net/ip/net_if.c:1-100]() |
| Mbed TLS | `mbedtls_init()` | Boot | [modules/mbedtls/Kconfig:161-167]() |

### Key Configuration Symbols

| Subsystem | Configuration Symbol | Source |
|-----------|---------------------|--------|
| BSD Sockets | `CONFIG_NET_SOCKETS` | [subsys/net/lib/sockets/Kconfig:6-7]() |
| TLS Sockets | `CONFIG_NET_SOCKETS_SOCKOPT_TLS` | [subsys/net/lib/sockets/Kconfig:131-132]() |
| DTLS Support | `CONFIG_NET_SOCKETS_ENABLE_DTLS` | [subsys/net/lib/sockets/Kconfig:174-175]() |
| Mbed TLS | `CONFIG_MBEDTLS` | [modules/mbedtls/Kconfig:30]() |
| PSA Crypto | `CONFIG_PSA_CRYPTO` | [modules/mbedtls/Kconfig:32]() |

---

# Page: IP Stack and BSD Sockets

# IP Stack and BSD Sockets

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [doc/services/connectivity/networking/api/net_shell.rst](doc/services/connectivity/networking/api/net_shell.rst)
- [include/zephyr/modem/ppp.h](include/zephyr/modem/ppp.h)
- [include/zephyr/net/coap.h](include/zephyr/net/coap.h)
- [include/zephyr/net/coap_client.h](include/zephyr/net/coap_client.h)
- [include/zephyr/net/coap_client_tcp.h](include/zephyr/net/coap_client_tcp.h)
- [include/zephyr/net/dhcpv4_server.h](include/zephyr/net/dhcpv4_server.h)
- [include/zephyr/net/dns_resolve.h](include/zephyr/net/dns_resolve.h)
- [include/zephyr/net/icmp.h](include/zephyr/net/icmp.h)
- [include/zephyr/net/igmp.h](include/zephyr/net/igmp.h)
- [include/zephyr/net/ipv4_nat.h](include/zephyr/net/ipv4_nat.h)
- [include/zephyr/net/mld.h](include/zephyr/net/mld.h)
- [include/zephyr/net/net_context.h](include/zephyr/net/net_context.h)
- [include/zephyr/net/net_event.h](include/zephyr/net/net_event.h)
- [include/zephyr/net/net_if.h](include/zephyr/net/net_if.h)
- [include/zephyr/net/net_ip.h](include/zephyr/net/net_ip.h)
- [include/zephyr/net/net_pkt.h](include/zephyr/net/net_pkt.h)
- [include/zephyr/net/ppp.h](include/zephyr/net/ppp.h)
- [include/zephyr/net/socket.h](include/zephyr/net/socket.h)
- [include/zephyr/net/socket_net_mgmt.h](include/zephyr/net/socket_net_mgmt.h)
- [include/zephyr/net/socketcan.h](include/zephyr/net/socketcan.h)
- [include/zephyr/posix/sys/ioctl.h](include/zephyr/posix/sys/ioctl.h)
- [include/zephyr/sys/fdtable.h](include/zephyr/sys/fdtable.h)
- [lib/uuid/CMakeLists.txt](lib/uuid/CMakeLists.txt)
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
- [samples/net/sockets/coap_server/src/observer.c](samples/net/sockets/coap_server/src/observer.c)
- [subsys/bluetooth/crypto/CMakeLists.txt](subsys/bluetooth/crypto/CMakeLists.txt)
- [subsys/bluetooth/mesh/CMakeLists.txt](subsys/bluetooth/mesh/CMakeLists.txt)
- [subsys/modem/modem_ppp.c](subsys/modem/modem_ppp.c)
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
- [subsys/net/ip/tcp_internal.h](subsys/net/ip/tcp_internal.h)
- [subsys/net/ip/udp.c](subsys/net/ip/udp.c)
- [subsys/net/ip/utils.c](subsys/net/ip/utils.c)
- [subsys/net/l2/ieee802154/ieee802154_6lo_fragment.c](subsys/net/l2/ieee802154/ieee802154_6lo_fragment.c)
- [subsys/net/l2/ppp/ipcp.c](subsys/net/l2/ppp/ipcp.c)
- [subsys/net/l2/ppp/ipv6cp.c](subsys/net/l2/ppp/ipv6cp.c)
- [subsys/net/l2/ppp/lcp.c](subsys/net/l2/ppp/lcp.c)
- [subsys/net/l2/ppp/link.c](subsys/net/l2/ppp/link.c)
- [subsys/net/l2/ppp/misc.c](subsys/net/l2/ppp/misc.c)
- [subsys/net/l2/ppp/options.c](subsys/net/l2/ppp/options.c)
- [subsys/net/l2/ppp/pap.c](subsys/net/l2/ppp/pap.c)
- [subsys/net/l2/ppp/ppp_internal.h](subsys/net/l2/ppp/ppp_internal.h)
- [subsys/net/l2/ppp/ppp_l2.c](subsys/net/l2/ppp/ppp_l2.c)
- [subsys/net/l2/virtual/ipip/ipip.c](subsys/net/l2/virtual/ipip/ipip.c)
- [subsys/net/lib/coap/CMakeLists.txt](subsys/net/lib/coap/CMakeLists.txt)
- [subsys/net/lib/coap/Kconfig](subsys/net/lib/coap/Kconfig)
- [subsys/net/lib/coap/coap.c](subsys/net/lib/coap/coap.c)
- [subsys/net/lib/coap/coap_client.c](subsys/net/lib/coap/coap_client.c)
- [subsys/net/lib/coap/coap_client_tcp.c](subsys/net/lib/coap/coap_client_tcp.c)
- [subsys/net/lib/coap/coap_server.c](subsys/net/lib/coap/coap_server.c)
- [subsys/net/lib/dhcpv4/Kconfig](subsys/net/lib/dhcpv4/Kconfig)
- [subsys/net/lib/dhcpv4/dhcpv4.c](subsys/net/lib/dhcpv4/dhcpv4.c)
- [subsys/net/lib/dhcpv4/dhcpv4_internal.h](subsys/net/lib/dhcpv4/dhcpv4_internal.h)
- [subsys/net/lib/dhcpv4/dhcpv4_server.c](subsys/net/lib/dhcpv4/dhcpv4_server.c)
- [subsys/net/lib/dhcpv6/dhcpv6.c](subsys/net/lib/dhcpv6/dhcpv6.c)
- [subsys/net/lib/dns/Kconfig](subsys/net/lib/dns/Kconfig)
- [subsys/net/lib/dns/dns_pack.c](subsys/net/lib/dns/dns_pack.c)
- [subsys/net/lib/dns/dns_pack.h](subsys/net/lib/dns/dns_pack.h)
- [subsys/net/lib/dns/mdns_responder.c](subsys/net/lib/dns/mdns_responder.c)
- [subsys/net/lib/dns/resolve.c](subsys/net/lib/dns/resolve.c)
- [subsys/net/lib/lwm2m/Kconfig](subsys/net/lib/lwm2m/Kconfig)
- [subsys/net/lib/lwm2m/lwm2m_obj_firmware.c](subsys/net/lib/lwm2m/lwm2m_obj_firmware.c)
- [subsys/net/lib/ptp/Kconfig](subsys/net/lib/ptp/Kconfig)
- [subsys/net/lib/ptp/btca.c](subsys/net/lib/ptp/btca.c)
- [subsys/net/lib/ptp/clock.c](subsys/net/lib/ptp/clock.c)
- [subsys/net/lib/ptp/clock.h](subsys/net/lib/ptp/clock.h)
- [subsys/net/lib/ptp/msg.c](subsys/net/lib/ptp/msg.c)
- [subsys/net/lib/ptp/msg.h](subsys/net/lib/ptp/msg.h)
- [subsys/net/lib/ptp/port.c](subsys/net/lib/ptp/port.c)
- [subsys/net/lib/ptp/port.h](subsys/net/lib/ptp/port.h)
- [subsys/net/lib/ptp/ptp.c](subsys/net/lib/ptp/ptp.c)
- [subsys/net/lib/ptp/transport.c](subsys/net/lib/ptp/transport.c)
- [subsys/net/lib/sockets/Kconfig](subsys/net/lib/sockets/Kconfig)
- [subsys/net/lib/sockets/getaddrinfo.c](subsys/net/lib/sockets/getaddrinfo.c)
- [subsys/net/lib/sockets/sockets.c](subsys/net/lib/sockets/sockets.c)
- [subsys/net/lib/sockets/sockets_inet.c](subsys/net/lib/sockets/sockets_inet.c)
- [subsys/net/lib/sockets/sockets_tls.c](subsys/net/lib/sockets/sockets_tls.c)
- [subsys/net/lib/zperf/zperf_shell.c](subsys/net/lib/zperf/zperf_shell.c)
- [tests/boards/espressif/wifi/src/main.c](tests/boards/espressif/wifi/src/main.c)
- [tests/net/checksum_offload/src/main.c](tests/net/checksum_offload/src/main.c)
- [tests/net/iface/src/main.c](tests/net/iface/src/main.c)
- [tests/net/igmp/src/main.c](tests/net/igmp/src/main.c)
- [tests/net/ipv6/prj.conf](tests/net/ipv6/prj.conf)
- [tests/net/ipv6/src/main.c](tests/net/ipv6/src/main.c)
- [tests/net/ipv6_fragment/src/main.c](tests/net/ipv6_fragment/src/main.c)
- [tests/net/lib/coap/src/main.c](tests/net/lib/coap/src/main.c)
- [tests/net/mld/src/main.c](tests/net/mld/src/main.c)
- [tests/net/ptp/msg_parse/CMakeLists.txt](tests/net/ptp/msg_parse/CMakeLists.txt)
- [tests/net/ptp/msg_parse/prj.conf](tests/net/ptp/msg_parse/prj.conf)
- [tests/net/ptp/msg_parse/src/main.c](tests/net/ptp/msg_parse/src/main.c)
- [tests/net/route/ipv4/CMakeLists.txt](tests/net/route/ipv4/CMakeLists.txt)
- [tests/net/route/ipv4/prj.conf](tests/net/route/ipv4/prj.conf)
- [tests/net/route/ipv4/src/main.c](tests/net/route/ipv4/src/main.c)
- [tests/net/route/ipv4/testcase.yaml](tests/net/route/ipv4/testcase.yaml)
- [tests/net/route/ipv6/CMakeLists.txt](tests/net/route/ipv6/CMakeLists.txt)
- [tests/net/route/ipv6/src/main.c](tests/net/route/ipv6/src/main.c)
- [tests/net/route/ipv6/testcase.yaml](tests/net/route/ipv6/testcase.yaml)
- [tests/net/route_mcast/prj.conf](tests/net/route_mcast/prj.conf)
- [tests/net/utils/src/main.c](tests/net/utils/src/main.c)
- [tests/subsys/modem/modem_ppp/src/main.c](tests/subsys/modem/modem_ppp/src/main.c)

</details>



This document covers Zephyr's TCP/IP networking stack and BSD Sockets API implementation. The IP stack provides IPv4 and IPv6 protocol support, while the BSD Sockets layer offers a POSIX-compatible API for network applications. The system also includes integrated TLS/DTLS support for secure communications.

For information about specific L2 implementations and network interface management, see page 6.2 (Bluetooth LE Host Stack) and page 6.4 (Wi-Fi Management and Security). For higher-level protocols and services, see page 6.7 (TLS/DTLS and Cryptography).

## Network Interface Architecture

The network interface management system is built around several key structures that provide abstraction from hardware devices to the IP stack.

### Core Interface Structures

Title: Network Interface Hierarchy
```mermaid
graph TB
    subgraph "Interface Hierarchy"
        device["Device Driver<br/>(struct device)"]
        net_if_dev["Network Interface Device<br/>(struct net_if_dev)"]
        net_if["Network Interface<br/>(struct net_if)"]
        net_if_config["Interface Configuration<br/>(struct net_if_config)"]
    end
    
    subgraph "Configuration Components"
        net_if_ip["IP Configuration<br/>(struct net_if_ip)"]
        net_if_ipv4["IPv4 Config<br/>(struct net_if_ipv4)"]
        net_if_ipv6["IPv6 Config<br/>(struct net_if_ipv6)"]
        net_if_addr["Interface Addresses<br/>(struct net_if_addr)"]
    end
    
    device --> net_if_dev
    net_if_dev --> net_if
    net_if --> net_if_config
    net_if_config --> net_if_ip
    net_if_ip --> net_if_ipv4
    net_if_ip --> net_if_ipv6
    net_if_ipv4 --> net_if_addr
    net_if_ipv6 --> net_if_addr
```

**Interface Device Layer**
The `struct net_if_dev` connects hardware devices to the network stack, containing the device pointer, L2 layer interface, link address, MTU, and operational state.

**Interface Instance Layer**  
The `struct net_if` represents an instance of a network interface that can have multiple instances per device, containing configuration, statistics, and synchronization primitives.

Sources: [include/zephyr/net/net_if.h:669-717](), [include/zephyr/net/net_if.h:726-769]()

### Interface Discovery and Management

Title: Interface Lookup and Selection
```mermaid
graph LR
    subgraph "Interface Discovery"
        net_if_get_by_index["net_if_get_by_index()"]
        net_if_get_default["net_if_get_default()"]
        net_if_get_first_by_type["net_if_get_first_by_type()"]
        net_if_get_first_up["net_if_get_first_up()"]
        net_if_get_first_wifi["net_if_get_first_wifi()"]
    end
    
    subgraph "Interface Array"
        net_if_list_start["_net_if_list_start[]"]
        net_if_list_end["_net_if_list_end[]"]
    end
    
    subgraph "Default Selection Logic"
        check_ethernet["Check CONFIG_NET_DEFAULT_IF_ETHERNET"]
        check_ieee802154["Check CONFIG_NET_DEFAULT_IF_IEEE802154"]
        check_dummy["Check CONFIG_NET_DEFAULT_IF_DUMMY"]
        check_offload["Check CONFIG_NET_DEFAULT_IF_OFFLOAD"]
        check_canbus["Check CONFIG_NET_DEFAULT_IF_CANBUS_RAW"]
        check_ppp["Check CONFIG_NET_DEFAULT_IF_PPP"]
        check_offloaded_netdev["Check CONFIG_NET_DEFAULT_IF_OFFLOADED_NETDEV"]
        check_up["Check CONFIG_NET_DEFAULT_IF_UP"]
        check_wifi["Check CONFIG_NET_DEFAULT_IF_WIFI"]
        fallback["Fallback to first interface"]
    end
    
    net_if_get_by_index --> net_if_list_start
    net_if_get_default --> check_ethernet
    check_ethernet --> check_ieee802154
    check_ieee802154 --> check_dummy
    check_dummy --> check_offload
    check_offload --> check_canbus
    check_canbus --> check_ppp
    check_ppp --> check_offloaded_netdev
    check_offloaded_netdev --> check_up
    check_up --> check_wifi
    check_wifi --> fallback
    net_if_get_first_by_type --> net_if_list_start
    net_if_get_first_up --> net_if_list_start
    net_if_get_first_wifi --> net_if_list_start
```

The system maintains interfaces in a static array section with dedicated lookup functions for different selection criteria. The default interface selection follows a priority order based on configuration options.

Sources: [subsys/net/ip/net_if.c:178-190](), [subsys/net/ip/net_if.c:580-652](), [subsys/net/ip/net_if.c:654-679]()

## Interface Initialization and Lifecycle

### Interface Initialization Process

Title: Interface Initialization Sequence
```mermaid
sequenceDiagram
    participant System
    participant net_if_init
    participant init_iface
    participant net_virtual_init
    participant L2_API
    participant IPv6_PE
    
    System->>net_if_init: Boot initialization
    net_if_init->>init_iface: For each interface
    init_iface->>init_iface: Set IPv4/IPv6 flags
    init_iface->>net_virtual_init: Initialize virtual interface support
    net_virtual_init-->>init_iface: Virtual support ready
    init_iface->>init_iface: Initialize mutexes
    init_iface->>L2_API: Call api->init()
    L2_API-->>init_iface: Interface ready
    init_iface->>IPv6_PE: net_ipv6_pe_init()
    IPv6_PE-->>init_iface: PE configured
    init_iface-->>net_if_init: Interface initialized
```

The `init_iface()` function handles the core interface initialization sequence, setting up protocol support flags, synchronization primitives, and calling the L2 layer initialization. It also initializes virtual interface support if enabled.

Sources: [subsys/net/ip/net_if.c:420-453]()

### Interface State Management

Title: Interface Flags and Operational States
```mermaid
graph TB
    subgraph "Interface Flags (enum net_if_flag)"
        NET_IF_UP["NET_IF_UP<br/>Admin up"]
        NET_IF_POINTOPOINT["NET_IF_POINTOPOINT<br/>Point-to-point interface"]
        NET_IF_PROMISC["NET_IF_PROMISC<br/>Promiscuous mode"]
        NET_IF_NO_AUTO_START["NET_IF_NO_AUTO_START<br/>Don't auto-start"]
        NET_IF_SUSPENDED["NET_IF_SUSPENDED<br/>Power mgmt suspended"]
        NET_IF_FORWARD_MULTICASTS["NET_IF_FORWARD_MULTICASTS<br/>Forward multicasts"]
        NET_IF_IPV4["NET_IF_IPV4<br/>IPv4 supported"]
        NET_IF_IPV6["NET_IF_IPV6<br/>IPv6 supported"]
        NET_IF_RUNNING["NET_IF_RUNNING<br/>Ready for traffic"]
        NET_IF_LOWER_UP["NET_IF_LOWER_UP<br/>L1 link up"]
        NET_IF_DORMANT["NET_IF_DORMANT<br/>Driver dormant"]
    end
    
    subgraph "Flag Operations"
        net_if_flag_set["net_if_flag_set()"]
        net_if_flag_clear["net_if_flag_clear()"]
        net_if_flag_is_set["net_if_flag_is_set()"]
        net_if_flag_test_and_set["net_if_flag_test_and_set()"]
        net_if_flag_test_and_clear["net_if_flag_test_and_clear()"]
    end
    
    subgraph "Operational State (RFC 2863)"
        oper_state["enum net_if_oper_state"]
        NET_IF_OPER_UNKNOWN["NET_IF_OPER_UNKNOWN<br/>Initial state"]
        NET_IF_OPER_NOTPRESENT["NET_IF_OPER_NOTPRESENT<br/>Hardware missing"]
        NET_IF_OPER_DOWN["NET_IF_OPER_DOWN<br/>Interface down"]
        NET_IF_OPER_LOWERLAYERDOWN["NET_IF_OPER_LOWERLAYERDOWN<br/>Lower layer down"]
        NET_IF_OPER_TESTING["NET_IF_OPER_TESTING<br/>Training mode"]
        NET_IF_OPER_DORMANT["NET_IF_OPER_DORMANT<br/>Waiting external action"]
        NET_IF_OPER_UP["NET_IF_OPER_UP<br/>Interface up"]
    end
    
    net_if_flag_set --> NET_IF_UP
    net_if_flag_set --> NET_IF_RUNNING
    net_if_flag_test_and_set --> NET_IF_LOWER_UP
    net_if_flag_test_and_clear --> NET_IF_DORMANT
    oper_state --> NET_IF_OPER_UP
    oper_state --> NET_IF_OPER_DOWN
```

Interface state is managed through atomic flag operations and RFC 2863 operational states tracked in the `net_if_dev` structure. The operational state includes timestamps for state changes to track how long an interface has been in a particular state.

Sources: [include/zephyr/net/net_if.h:254-303](), [include/zephyr/net/net_if.h:307-315](), [include/zephyr/net/net_if.h:820-896]()

## Packet Transmission System

### Transmission Path Architecture

Title: Network Packet Transmission Flow
```mermaid
flowchart TD
    subgraph "Application Layer"
        app_send["Application send()"]
        net_context["net_context"]
    end
    
    subgraph "Interface Layer"
        net_if_try_send_data["net_if_try_send_data()"]
        net_if_try_queue_tx["net_if_try_queue_tx()"]
        net_process_tx_packet["net_process_tx_packet()"]
        net_if_tx["net_if_tx()"]
    end
    
    subgraph "Traffic Control"
        tc_submit["net_tc_try_submit_to_tx_queue()"]
        tx_queues["TX Traffic Class Queues"]
        tc_threads["TC Handler Threads"]
    end
    
    subgraph "Packet Filtering"
        net_pkt_filter_send_ok["net_pkt_filter_send_ok()"]
        net_stats_update_filter_tx_drop["net_stats_update_filter_tx_drop()"]
    end
    
    subgraph "L2 Layer"
        l2_send["l2->send()"]
        device_driver["Device Driver"]
    end
    
    app_send --> net_context
    net_context --> net_if_try_send_data
    net_if_try_send_data --> net_if_try_queue_tx
    net_if_try_queue_tx --> net_pkt_filter_send_ok
    net_pkt_filter_send_ok -- "No" --> net_stats_update_filter_tx_drop
    net_pkt_filter_send_ok -- "Yes" --> tc_submit
    tc_submit --> tx_queues
    tx_queues --> tc_threads
    tc_threads --> net_process_tx_packet
    net_process_tx_packet --> net_if_tx
    net_if_tx --> l2_send
    l2_send --> device_driver
```

The transmission system implements traffic class-based queuing with dedicated threads for each priority level, ensuring proper Quality of Service handling. High-priority packets can bypass the queue system for faster processing. The system also includes packet filtering capabilities to drop packets based on configured rules.

Sources: [subsys/net/ip/net_if.c:344-390](), [subsys/net/ip/net_if.c:216-327](), [subsys/net/ip/net_if.c:329-342]()

### Transmission Statistics and Monitoring

Title: Network Statistics and Timing
```mermaid
graph LR
    subgraph "Packet Statistics"
        net_stats_update_bytes_sent["net_stats_update_bytes_sent()"]
        net_stats_update_tc_sent_pkt["net_stats_update_tc_sent_pkt()"]
        net_stats_update_tc_sent_bytes["net_stats_update_tc_sent_bytes()"]
        net_stats_update_tc_sent_priority["net_stats_update_tc_sent_priority()"]
        net_stats_update_tc_tx_time["net_stats_update_tc_tx_time()"]
        net_stats_update_tc_tx_time_detail["net_stats_update_tc_tx_time_detail()"]
    end
    
    subgraph "Timing Measurements"
        net_pkt_create_time["net_pkt_create_time()"]
        net_pkt_set_tx_stats_tick["net_pkt_set_tx_stats_tick()"]
        k_cycle_get_32["k_cycle_get_32()"]
        net_pkt_stats_tick["net_pkt_stats_tick()"]
    end
    
    subgraph "Traffic Class Stats"
        tc_sent_bytes["TC sent bytes"]
        tc_sent_packets["TC sent packets"]
        tc_sent_priority["TC sent priority"]
        tc_tx_time["TC transmission time"]
        tc_tx_time_detail["TC detailed timing"]
    end
    
    net_pkt_create_time --> net_stats_update_tc_tx_time
    net_pkt_set_tx_stats_tick --> net_stats_update_tc_tx_time
    net_pkt_stats_tick --> net_stats_update_tc_tx_time_detail
    net_stats_update_tc_sent_pkt --> tc_sent_packets
    net_stats_update_tc_sent_bytes --> tc_sent_bytes
    net_stats_update_tc_sent_priority --> tc_sent_priority
    net_stats_update_tc_tx_time --> tc_tx_time
    net_stats_update_tc_tx_time_detail --> tc_tx_time_detail
```

The system provides comprehensive transmission statistics including per-traffic-class metrics and detailed timing measurements for performance analysis. For TCP connections, the system can track detailed timing information to help diagnose performance issues. The statistics can be collected per interface when `CONFIG_NET_STATISTICS_PER_INTERFACE` is enabled.

Sources: [subsys/net/ip/net_if.c:250-301](), [subsys/net/ip/net_if.c:381-383]()

## Address Management

### Interface Address Structure

Title: Interface IP Address Management
```mermaid
graph TB
    subgraph "Address Management"
        net_if_addr["struct net_if_addr"]
        net_addr["struct net_addr"]
        atomic_ref["atomic_t atomic_ref"]
        addr_type["enum net_addr_type"]
        addr_state["enum net_addr_state"]
        lifetime["struct net_timeout lifetime"]
    end
    
    subgraph "Address Types"
        NET_ADDR_ANY["NET_ADDR_ANY<br/>Default value"]
        NET_ADDR_AUTOCONF["NET_ADDR_AUTOCONF<br/>Auto-configured"]
        NET_ADDR_DHCP["NET_ADDR_DHCP<br/>DHCP assigned"]
        NET_ADDR_MANUAL["NET_ADDR_MANUAL<br/>Manually set"]
        NET_ADDR_OVERRIDABLE["NET_ADDR_OVERRIDABLE<br/>Manual + DHCP override"]
    end
    
    subgraph "Address States"
        NET_ADDR_ANY_STATE["NET_ADDR_ANY_STATE<br/>Default state"]
        NET_ADDR_TENTATIVE["NET_ADDR_TENTATIVE<br/>DAD in progress"]
        NET_ADDR_PREFERRED["NET_ADDR_PREFERRED<br/>Valid and preferred"]
        NET_ADDR_DEPRECATED["NET_ADDR_DEPRECATED<br/>Valid but deprecated"]
    end
    
    subgraph "Address Flags"
        is_infinite["is_infinite<br/>Valid forever"]
        is_used["is_used<br/>Address in use"]
        is_mesh_local["is_mesh_local<br/>Limited to subnet"]
        is_temporary["is_temporary<br/>Privacy extension"]
    end
    
    net_if_addr --> net_addr
    net_if_addr --> atomic_ref
    net_if_addr --> lifetime
    net_if_addr --> addr_type
    net_if_addr --> addr_state
    net_if_addr --> is_infinite
    net_if_addr --> is_used
    net_if_addr --> is_mesh_local
    net_if_addr --> is_temporary
    addr_type --> NET_ADDR_ANY
    addr_type --> NET_ADDR_AUTOCONF
    addr_type --> NET_ADDR_DHCP
    addr_state --> NET_ADDR_ANY_STATE
    addr_state --> NET_ADDR_TENTATIVE
    addr_state --> NET_ADDR_PREFERRED
```

Interface addresses are managed with reference counting, type classification, and state tracking for proper lifecycle management. IPv6 addresses include additional fields for privacy extensions (RFC 8981) and address conflict detection. The reference counter prevents removal of addresses that are in use by sockets.

Sources: [include/zephyr/net/net_if.h:56-154](), [include/zephyr/net/net_ip.h:532-551]()

### IPv6 Address Configuration

Title: IPv6 DAD and Address Assignment
```mermaid
sequenceDiagram
    participant App
    participant net_if_config_ipv6_get
    participant ipv6_addresses_array
    participant DAD_System
    participant net_if_ipv6_start_dad
    participant net_if_start_dad
    
    App->>net_if_config_ipv6_get: Get IPv6 config
    net_if_config_ipv6_get->>ipv6_addresses_array: Allocate from pool
    ipv6_addresses_array-->>net_if_config_ipv6_get: IPv6 config
    net_if_config_ipv6_get-->>App: Configuration ready
    
    App->>net_if_start_dad: Interface up, start DAD
    net_if_start_dad->>net_ipv6_addr_generate_iid: Generate interface ID
    net_ipv6_addr_generate_iid-->>net_if_start_dad: IID generated
    net_if_start_dad->>net_if_ipv6_addr_add: Add autoconf address
    net_if_ipv6_addr_add-->>net_if_start_dad: Address added
    
    net_if_start_dad->>net_if_ipv6_start_dad: For each address
    net_if_ipv6_start_dad->>net_if_ipv6_start_dad: Set TENTATIVE state
    net_if_ipv6_start_dad->>net_ipv6_start_dad: Send DAD queries
    net_ipv6_start_dad-->>net_if_ipv6_start_dad: DAD started
    net_if_ipv6_start_dad->>DAD_System: Add to active_dad_timers
    DAD_System-->>App: Address configured when DAD completes
```

IPv6 configuration uses a pool-based allocation system with Duplicate Address Detection (DAD) for address validation. When an interface comes up, the system automatically starts DAD for all configured addresses. The system supports stable interface identifiers (IIDs) and privacy extensions (PE) for IPv6 addressing.

Sources: [subsys/net/ip/net_if.c:1053-1138](), [subsys/net/ip/net_if.c:1291-1417](), [subsys/net/ip/net_if.c:1231-1289]()

## Router Management

### Router Discovery and Lifecycle

Title: Router Entry Lifecycle
```mermaid
graph TB
    subgraph "Router Information"
        net_if_router["struct net_if_router"]
        router_address["struct net_addr address"]
        router_lifetime["uint16_t lifetime"]
        router_life_start["uint32_t life_start"]
        is_default["uint8_t is_default"]
        is_infinite["uint8_t is_infinite"]
    end
    
    subgraph "Router Management"
        iface_router_add["iface_router_add()"]
        iface_router_rm["iface_router_rm()"]
        iface_router_expired["iface_router_expired()"]
        iface_router_update_timer["iface_router_update_timer()"]
        iface_router_ends["iface_router_ends()"]
    end
    
    subgraph "Router Lists"
        active_router_timers["sys_slist_t active_router_timers"]
        router_timer["k_work_delayable router_timer"]
    end
    
    subgraph "Router Events"
        NET_EVENT_IPV6_ROUTER_ADD["NET_EVENT_IPV6_ROUTER_ADD"]
        NET_EVENT_IPV4_ROUTER_ADD["NET_EVENT_IPV4_ROUTER_ADD"]
        NET_EVENT_IPV6_ROUTER_DEL["NET_EVENT_IPV6_ROUTER_DEL"]
        NET_EVENT_IPV4_ROUTER_DEL["NET_EVENT_IPV4_ROUTER_DEL"]
    end
    
    iface_router_add --> net_if_router
    iface_router_add --> NET_EVENT_IPV6_ROUTER_ADD
    iface_router_add --> NET_EVENT_IPV4_ROUTER_ADD
    net_if_router --> active_router_timers
    active_router_timers --> router_timer
    router_timer --> iface_router_expired
    iface_router_expired --> iface_router_update_timer
    iface_router_expired --> iface_router_notify_deletion
    iface_router_notify_deletion --> NET_EVENT_IPV6_ROUTER_DEL
    iface_router_notify_deletion --> NET_EVENT_IPV4_ROUTER_DEL
    iface_router_rm --> iface_router_notify_deletion
    iface_router_update_timer --> iface_router_ends
```

The router management system tracks discovered routers with lifetime-based expiration and automatic cleanup through delayed work queues. When routers are added or removed, the system generates network management events to notify applications. The system supports both IPv4 and IPv6 routers.

Sources: [subsys/net/ip/net_if.c:852-923](), [subsys/net/ip/net_if.c:819-850](), [subsys/net/ip/net_if.c:780-817](), [subsys/net/ip/net_if.c:754-778]()

### Default Router Selection

Title: Router Selection Logic
```mermaid
flowchart TD
    subgraph "Router Selection Logic"
        iface_router_find_default["iface_router_find_default()"]
        check_used["Check is_used flag"]
        check_default["Check is_default flag"]
        check_family["Check address family"]
        check_iface["Check interface match"]
    end
    
    subgraph "Router Array"
        routers_array["routers[CONFIG_NET_MAX_ROUTERS]"]
        router_entry["struct net_if_router"]
    end
    
    subgraph "Router Lookup"
        iface_router_lookup["iface_router_lookup()"]
        net_ipv6_addr_cmp["net_ipv6_addr_cmp()"]
        net_ipv4_addr_cmp["net_ipv4_addr_cmp()"]
    end
    
    iface_router_find_default --> check_used
    check_used --> check_default
    check_default --> check_family
    check_family --> check_iface
    check_iface --> router_entry
    routers_array --> router_entry
    
    iface_router_lookup --> check_used
    iface_router_lookup --> check_family
    iface_router_lookup --> net_ipv6_addr_cmp
    iface_router_lookup --> net_ipv4_addr_cmp
```

Default router selection iterates through the router table checking usage, default status, address family, and interface matching criteria. The system also provides functions to look up specific routers by address. When a router is found, it can be used for routing outgoing packets.

Sources: [subsys/net/ip/net_if.c:962-993](), [subsys/net/ip/net_if.c:721-752]()

## Multicast and Link Callbacks

### Multicast Monitoring System

Title: Multicast Group Monitoring
```mermaid
graph TB
    subgraph "Multicast Monitoring"
        net_if_mcast_monitor["struct net_if_mcast_monitor"]
        mcast_monitor_callbacks["sys_slist_t mcast_monitor_callbacks"]
        net_if_mcast_callback_t["net_if_mcast_callback_t cb"]
    end
    
    subgraph "Monitor Operations"
        net_if_mcast_mon_register["net_if_mcast_mon_register()"]
        net_if_mcast_mon_unregister["net_if_mcast_mon_unregister()"]
        net_if_mcast_monitor_func["net_if_mcast_monitor()"]
    end
    
    subgraph "Multicast Events"
        join_event["Multicast join"]
        leave_event["Multicast leave"]
        notify_callbacks["Notify registered callbacks"]
    end
    
    subgraph "Hardware Filtering"
        ethernet_mcast_monitor_cb["ethernet_mcast_monitor_cb()"]
        net_eth_ipv4_mcast_to_mac_addr["net_eth_ipv4_mcast_to_mac_addr()"]
        net_eth_ipv6_mcast_to_mac_addr["net_eth_ipv6_mcast_to_mac_addr()"]
        set_config["api->set_config()"]
    end
    
    net_if_mcast_mon_register --> mcast_monitor_callbacks
    net_if_mcast_monitor_func --> notify_callbacks
    join_event --> net_if_mcast_monitor_func
    leave_event --> net_if_mcast_monitor_func
    
    net_if_mcast_monitor_func --> ethernet_mcast_monitor_cb
    ethernet_mcast_monitor_cb --> net_eth_ipv4_mcast_to_mac_addr
    ethernet_mcast_monitor_cb --> net_eth_ipv6_mcast_to_mac_addr
    ethernet_mcast_monitor_cb --> set_config
```

The multicast monitoring system allows registration of callbacks to track multicast group join/leave events across interfaces. For Ethernet interfaces with hardware filtering capabilities, the system automatically configures multicast address filters when groups are joined or left.

Sources: [subsys/net/ip/net_if.c:1004-1050](), [subsys/net/l2/ethernet/ethernet.c:207-250]()

## Network Interface Integration

### Integration with TCP Stack

Title: TCP and Interface Integration
```mermaid
graph LR
    subgraph "TCP Integration Points"
        tcp_context["struct tcp context"]
        net_if_iface["net_if *iface"]
        tcp_send["TCP packet send"]
        net_if_try_queue_tx_call["net_if_try_queue_tx()"]
    end
    
    subgraph "Interface Selection"
        net_context_get_iface["net_context_get_iface()"]
        route_lookup["Route lookup"]
        default_iface["Default interface"]
    end
    
    subgraph "Packet Processing"
        tcp_out["tcp_out()"]
        net_if_tx_path["Interface TX path"]
        l2_transmission["L2 transmission"]
    end
    
    tcp_context --> net_if_iface
    tcp_send --> net_context_get_iface
    net_context_get_iface --> route_lookup
    route_lookup --> net_if_try_queue_tx_call
    tcp_out --> net_if_tx_path
    net_if_tx_path --> l2_transmission
```

TCP connections maintain interface references for packet transmission and use the interface management system for route selection and packet queuing.

Sources: [subsys/net/ip/tcp.c:369-420](), [subsys/net/ip/net_context.c:150-187]()

This network interface management system provides the foundation for all network communication in Zephyr, abstracting hardware devices and providing a unified interface for higher-level protocols while maintaining efficient packet processing and comprehensive configuration management.

---

# Page: Wi-Fi Management and WPA Supplicant

# Wi-Fi Management and WPA Supplicant

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [boards/amd/acp_7_x_adsp/Kconfig.acp_7_x_adsp](boards/amd/acp_7_x_adsp/Kconfig.acp_7_x_adsp)
- [boards/amd/acp_7_x_adsp/acp_7_x_adsp.yml](boards/amd/acp_7_x_adsp/acp_7_x_adsp.yml)
- [boards/amd/acp_7_x_adsp/acp_7_x_adsp_defconfig](boards/amd/acp_7_x_adsp/acp_7_x_adsp_defconfig)
- [boards/amd/acp_7_x_adsp/board.cmake](boards/amd/acp_7_x_adsp/board.cmake)
- [boards/amd/acp_7_x_adsp/board.yml](boards/amd/acp_7_x_adsp/board.yml)
- [boards/amd/acp_7_x_adsp/doc/index.rst](boards/amd/acp_7_x_adsp/doc/index.rst)
- [boards/shields/nrf7002eb2/Kconfig.shield](boards/shields/nrf7002eb2/Kconfig.shield)
- [boards/shields/nrf7002eb2/boards/nrf54l15dk_nrf54l15_cpuapp.overlay](boards/shields/nrf7002eb2/boards/nrf54l15dk_nrf54l15_cpuapp.overlay)
- [boards/shields/nrf7002eb2/boards/nrf54l15dk_nrf54l15_cpuapp_ns.overlay](boards/shields/nrf7002eb2/boards/nrf54l15dk_nrf54l15_cpuapp_ns.overlay)
- [boards/shields/nrf7002eb2/boards/nrf54lm20dk_nrf54lm20a_cpuapp.overlay](boards/shields/nrf7002eb2/boards/nrf54lm20dk_nrf54lm20a_cpuapp.overlay)
- [boards/shields/nrf7002eb2/boards/nrf54lm20dk_nrf54lm20a_cpuapp_ns.overlay](boards/shields/nrf7002eb2/boards/nrf54lm20dk_nrf54lm20a_cpuapp_ns.overlay)
- [boards/shields/nrf7002eb2/boards/nrf54lm20dk_nrf54lm20b_cpuapp.overlay](boards/shields/nrf7002eb2/boards/nrf54lm20dk_nrf54lm20b_cpuapp.overlay)
- [boards/shields/nrf7002eb2/boards/nrf54lm20dk_nrf54lm20b_cpuapp_ns.overlay](boards/shields/nrf7002eb2/boards/nrf54lm20dk_nrf54lm20b_cpuapp_ns.overlay)
- [boards/shields/nrf7002eb2/doc/index.rst](boards/shields/nrf7002eb2/doc/index.rst)
- [boards/shields/nrf7002eb2/doc/nrf7002eb2.jpg](boards/shields/nrf7002eb2/doc/nrf7002eb2.jpg)
- [boards/shields/nrf7002eb2/nrf54l15.overlay](boards/shields/nrf7002eb2/nrf54l15.overlay)
- [doc/releases/migration-guide-3.7.rst](doc/releases/migration-guide-3.7.rst)
- [doc/releases/migration-guide-4.0.rst](doc/releases/migration-guide-4.0.rst)
- [doc/services/connectivity/networking/api/wifi.rst](doc/services/connectivity/networking/api/wifi.rst)
- [drivers/ethernet/CMakeLists.txt](drivers/ethernet/CMakeLists.txt)
- [drivers/ethernet/Kconfig](drivers/ethernet/Kconfig)
- [drivers/ethernet/Kconfig.cyclonev](drivers/ethernet/Kconfig.cyclonev)
- [drivers/ethernet/Kconfig.dm9051](drivers/ethernet/Kconfig.dm9051)
- [drivers/ethernet/Kconfig.nxp_s32_gmac](drivers/ethernet/Kconfig.nxp_s32_gmac)
- [drivers/ethernet/Kconfig.nxp_s32_netc](drivers/ethernet/Kconfig.nxp_s32_netc)
- [drivers/ethernet/Kconfig.stm32_hal](drivers/ethernet/Kconfig.stm32_hal)
- [drivers/ethernet/Kconfig.xilinx_axienet](drivers/ethernet/Kconfig.xilinx_axienet)
- [drivers/ethernet/Kconfig.xlnx_gem](drivers/ethernet/Kconfig.xlnx_gem)
- [drivers/ethernet/Kconfig.xmc4xxx](drivers/ethernet/Kconfig.xmc4xxx)
- [drivers/ethernet/dwc_mac/CMakeLists.txt](drivers/ethernet/dwc_mac/CMakeLists.txt)
- [drivers/ethernet/dwc_mac/Kconfig](drivers/ethernet/dwc_mac/Kconfig)
- [drivers/ethernet/dwc_mac/eth_dwmac_mmu.c](drivers/ethernet/dwc_mac/eth_dwmac_mmu.c)
- [drivers/ethernet/dwc_mac/eth_dwmac_priv.h](drivers/ethernet/dwc_mac/eth_dwmac_priv.h)
- [drivers/ethernet/dwc_mac/eth_stm32_dwc_ether_1000.c](drivers/ethernet/dwc_mac/eth_stm32_dwc_ether_1000.c)
- [drivers/ethernet/dwc_mac/eth_stm32_dwc_ether_qos.c](drivers/ethernet/dwc_mac/eth_stm32_dwc_ether_qos.c)
- [drivers/ethernet/dwc_xgmac/Kconfig](drivers/ethernet/dwc_xgmac/Kconfig)
- [drivers/ethernet/mdio/CMakeLists.txt](drivers/ethernet/mdio/CMakeLists.txt)
- [drivers/ethernet/mdio/Kconfig](drivers/ethernet/mdio/Kconfig)
- [drivers/ethernet/mdio/Kconfig.dwmac](drivers/ethernet/mdio/Kconfig.dwmac)
- [drivers/ethernet/mdio/Kconfig.renesas_ra](drivers/ethernet/mdio/Kconfig.renesas_ra)
- [drivers/ethernet/mdio/mdio_dwmac.c](drivers/ethernet/mdio/mdio_dwmac.c)
- [drivers/ethernet/mdio/mdio_renesas_ra_rmac.c](drivers/ethernet/mdio/mdio_renesas_ra_rmac.c)
- [drivers/ethernet/mdio/mdio_stm32_hal2.c](drivers/ethernet/mdio/mdio_stm32_hal2.c)
- [drivers/ethernet/nxp_imx_netc/Kconfig](drivers/ethernet/nxp_imx_netc/Kconfig)
- [drivers/wifi/esp32/Kconfig.esp32](drivers/wifi/esp32/Kconfig.esp32)
- [drivers/wifi/esp32/src/esp_wifi_drv.c](drivers/wifi/esp32/src/esp_wifi_drv.c)
- [drivers/wifi/nrf_wifi/Kconfig.nrfwifi](drivers/wifi/nrf_wifi/Kconfig.nrfwifi)
- [drivers/wifi/nxp/Kconfig.nxp](drivers/wifi/nxp/Kconfig.nxp)
- [dts/arm/st/f1/stm32f107.dtsi](dts/arm/st/f1/stm32f107.dtsi)
- [dts/arm/st/f2/stm32f207.dtsi](dts/arm/st/f2/stm32f207.dtsi)
- [dts/arm/st/f4/stm32f407.dtsi](dts/arm/st/f4/stm32f407.dtsi)
- [dts/arm/st/f7/stm32f745.dtsi](dts/arm/st/f7/stm32f745.dtsi)
- [dts/arm/st/f7/stm32f765.dtsi](dts/arm/st/f7/stm32f765.dtsi)
- [dts/bindings/ethernet/mdio/renesas,ra-mdio-rmac.yaml](dts/bindings/ethernet/mdio/renesas,ra-mdio-rmac.yaml)
- [dts/bindings/ethernet/mdio/snps,dwmac-mdio.yaml](dts/bindings/ethernet/mdio/snps,dwmac-mdio.yaml)
- [dts/bindings/ethernet/snps,designware-ethernet.yaml](dts/bindings/ethernet/snps,designware-ethernet.yaml)
- [include/zephyr/net/wifi.h](include/zephyr/net/wifi.h)
- [include/zephyr/net/wifi_mgmt.h](include/zephyr/net/wifi_mgmt.h)
- [kernel/sys/CMakeLists.txt](kernel/sys/CMakeLists.txt)
- [kernel/sys/sem.c](kernel/sys/sem.c)
- [kernel/sys/thread_entry.c](kernel/sys/thread_entry.c)
- [kernel/userspace/CMakeLists.txt](kernel/userspace/CMakeLists.txt)
- [kernel/userspace/mutex.c](kernel/userspace/mutex.c)
- [kernel/userspace/sem.c](kernel/userspace/sem.c)
- [kernel/userspace/user_work.c](kernel/userspace/user_work.c)
- [lib/os/CMakeLists.txt](lib/os/CMakeLists.txt)
- [lib/os/zvfs/Kconfig](lib/os/zvfs/Kconfig)
- [lib/os/zvfs/zvfs_eventfd.c](lib/os/zvfs/zvfs_eventfd.c)
- [modules/hostap/CMakeLists.txt](modules/hostap/CMakeLists.txt)
- [modules/hostap/Kconfig](modules/hostap/Kconfig)
- [modules/hostap/src/hapd_api.c](modules/hostap/src/hapd_api.c)
- [modules/hostap/src/supp_api.c](modules/hostap/src/supp_api.c)
- [modules/hostap/src/supp_api.h](modules/hostap/src/supp_api.h)
- [modules/hostap/src/supp_events.c](modules/hostap/src/supp_events.c)
- [modules/hostap/src/supp_main.c](modules/hostap/src/supp_main.c)
- [modules/hostap/src/supp_main.h](modules/hostap/src/supp_main.h)
- [samples/boards/espressif/xt_wdt/sample.yaml](samples/boards/espressif/xt_wdt/sample.yaml)
- [samples/net/ocpp/prj.conf](samples/net/ocpp/prj.conf)
- [samples/net/prometheus/prj.conf](samples/net/prometheus/prj.conf)
- [samples/net/sockets/echo_server/overlay-ws-console.conf](samples/net/sockets/echo_server/overlay-ws-console.conf)
- [samples/net/wifi/shell/esp32/overlay_enterprise.conf](samples/net/wifi/shell/esp32/overlay_enterprise.conf)
- [samples/net/wifi/shell/nxp/overlay_hosted_mcu.conf](samples/net/wifi/shell/nxp/overlay_hosted_mcu.conf)
- [samples/net/wifi/shell/nxp/overlay_iw610.conf](samples/net/wifi/shell/nxp/overlay_iw610.conf)
- [samples/net/wifi/shell/nxp/overlay_rw612.conf](samples/net/wifi/shell/nxp/overlay_rw612.conf)
- [samples/net/wifi/shell/sample.yaml](samples/net/wifi/shell/sample.yaml)
- [scripts/ci/undef_kconfig_allowlist.txt](scripts/ci/undef_kconfig_allowlist.txt)
- [soc/amd/acp_7_x/CMakeLists.txt](soc/amd/acp_7_x/CMakeLists.txt)
- [soc/amd/acp_7_x/Kconfig](soc/amd/acp_7_x/Kconfig)
- [soc/amd/acp_7_x/Kconfig.defconfig](soc/amd/acp_7_x/Kconfig.defconfig)
- [soc/amd/acp_7_x/Kconfig.soc](soc/amd/acp_7_x/Kconfig.soc)
- [subsys/net/l2/wifi/CMakeLists.txt](subsys/net/l2/wifi/CMakeLists.txt)
- [subsys/net/l2/wifi/Kconfig](subsys/net/l2/wifi/Kconfig)
- [subsys/net/l2/wifi/wifi_certs.c](subsys/net/l2/wifi/wifi_certs.c)
- [subsys/net/l2/wifi/wifi_mgmt.c](subsys/net/l2/wifi/wifi_mgmt.c)
- [subsys/net/l2/wifi/wifi_shell.c](subsys/net/l2/wifi/wifi_shell.c)
- [subsys/net/lib/wifi_credentials/CMakeLists.txt](subsys/net/lib/wifi_credentials/CMakeLists.txt)
- [subsys/net/lib/wifi_credentials/Kconfig](subsys/net/lib/wifi_credentials/Kconfig)
- [subsys/net/lib/wifi_credentials/wifi_credentials.c](subsys/net/lib/wifi_credentials/wifi_credentials.c)
- [subsys/net/lib/wifi_credentials/wifi_credentials_shell.c](subsys/net/lib/wifi_credentials/wifi_credentials_shell.c)
- [tests/boards/espressif/rtc_clk/README.rst](tests/boards/espressif/rtc_clk/README.rst)
- [tests/boards/espressif/wifi/testcase.yaml](tests/boards/espressif/wifi/testcase.yaml)
- [tests/boards/nrf/nrf70/ent_security/testcase.yaml](tests/boards/nrf/nrf70/ent_security/testcase.yaml)
- [tests/drivers/build_all/ethernet/testcase.yaml](tests/drivers/build_all/ethernet/testcase.yaml)
- [tests/drivers/wifi/nrf_wifi/prj.conf](tests/drivers/wifi/nrf_wifi/prj.conf)
- [tests/net/wifi/configs/testcase.yaml](tests/net/wifi/configs/testcase.yaml)
- [tests/subsys/debug/coredump_backends/testcase.yaml](tests/subsys/debug/coredump_backends/testcase.yaml)

</details>



## Purpose and Scope

This document describes the Wi-Fi management infrastructure and WPA Supplicant integration in Zephyr, covering station (STA) mode connectivity, access point (AP) mode operations, and security protocol implementations. This system provides a unified interface for Wi-Fi network operations including scanning, authentication, encryption, and connection management.

For general networking stack architecture, see [Networking Stack](#7). For specific wireless protocol implementations like OpenThread, see [OpenThread and 802.15.4 Integration](#7.3). For Bluetooth connectivity, see [Bluetooth Stack](#7.4). For Mbed TLS cryptographic primitives used by the Wi-Fi stack, see [Mbed TLS and PSA Crypto](#7.5).

## Architecture Overview

The Wi-Fi management system integrates the hostap project's WPA Supplicant and Hostapd components with Zephyr's networking stack to provide comprehensive Wi-Fi functionality. It relies on the POSIX API layer and ZVFS for socket and event management [modules/hostap/Kconfig:10-21]().

### High-Level Component Architecture

```mermaid
graph TB
    subgraph "Application Layer"
        APP["Application Code"]
        WIFI_SHELL["wifi_shell.c<br/>Shell Commands"]
    end
    
    subgraph "Wi-Fi Management Layer"
        WIFI_MGMT["wifi_mgmt.c<br/>NET_REQUEST_WIFI_CMD_*<br/>NET_EVENT_WIFI_*"]
        WIFI_NM["WiFi Network Manager<br/>CONFIG_WIFI_NM"]
    end
    
    subgraph "WPA Supplicant (hostap module)"
        SUPP_API["supp_api.c<br/>supplicant_connect()<br/>supplicant_disconnect()"]
        SUPP_MAIN["supp_main.c<br/>wpa_supplicant structure<br/>wpa_global"]
        WPA_CLI["wpa_cli_zephyr.c<br/>zephyr_wpa_cli_cmd_v()"]
        SUPP_EVENTS["supp_events.c<br/>supplicant_send_wifi_mgmt_event()"]
        
        subgraph "WPA Core"
            WPA_SUPPLICANT_I["wpa_supplicant_i.h<br/>struct wpa_supplicant"]
            WPA_SM["wpa.c<br/>WPA State Machine"]
            ELOOP["eloop.c<br/>Event Loop"]
        end
    end
    
    subgraph "Hostapd (AP Mode)"
        HAPD_API["hapd_api.c<br/>hostapd_enable_ap()"]
        HAPD_MAIN["hostapd.c<br/>struct hostapd_iface"]
    end
    
    subgraph "Security Layer"
        MBEDTLS["Mbed TLS<br/>CONFIG_MBEDTLS"]
        PSA_CRYPTO["PSA Crypto API<br/>CONFIG_PSA_CRYPTO"]
    end
    
    subgraph "Driver Interface"
        WIFI_DRV["Wi-Fi Driver<br/>struct wifi_mgmt_ops"]
        DRV_ZEPHYR["driver_zephyr.c<br/>wpa_driver_zephyr_ops"]
        HW["Hardware<br/>(e.g., ESP32, nRF70)"]
    end
    
    APP --> WIFI_SHELL
    WIFI_SHELL --> WIFI_MGMT
    APP --> WIFI_MGMT
    
    WIFI_MGMT --> WIFI_NM
    WIFI_NM --> SUPP_API
    WIFI_NM --> HAPD_API
    
    SUPP_API --> SUPP_MAIN
    SUPP_API --> WPA_CLI
    SUPP_MAIN --> WPA_SUPPLICANT_I
    WPA_SUPPLICANT_I --> WPA_SM
    
    HAPD_API --> HAPD_MAIN
    
    WPA_SM --> MBEDTLS
    WPA_SM --> PSA_CRYPTO
    
    SUPP_MAIN --> DRV_ZEPHYR
    DRV_ZEPHYR --> WIFI_DRV
    WIFI_DRV --> HW
    
    SUPP_EVENTS --> WIFI_MGMT
```

Sources: [modules/hostap/src/supp_api.c:23-31](), [subsys/net/l2/wifi/wifi_mgmt.c:11-24](), [modules/hostap/CMakeLists.txt:112-156]()

## WPA Supplicant Integration

The WPA Supplicant provides station mode functionality, handling authentication, key negotiation, and security protocol implementation.

### Core Components

*   **`struct wpa_supplicant`**: Central per-interface state structure containing connection parameters and state machines [modules/hostap/src/supp_api.c:109-130]().
*   **`supp_api.c`**: Implements the Zephyr-facing API for connection management, including `supplicant_connect` and `supplicant_disconnect`.
*   **`eloop.c`**: The hostap event loop, ported to Zephyr to handle timeouts and socket events [modules/hostap/CMakeLists.txt:126]().
*   **`os_zephyr.c`**: Zephyr-specific OS abstraction layer for memory, time, and threading used by hostap [modules/hostap/CMakeLists.txt:127]().

### Connection Flow

The connection process involves a status polling mechanism to track the state of the WPA state machine.

```mermaid
sequenceDiagram
    participant App
    participant wifi_mgmt
    participant supp_api
    participant wpa_s as "wpa_supplicant"
    participant driver as "esp_wifi_drv / nrf_wifi"
    
    App->>wifi_mgmt: net_mgmt(NET_REQUEST_WIFI_CMD_CONNECT)
    wifi_mgmt->>supp_api: supplicant_connect(params)
    
    supp_api->>wpa_s: wpa_cli_cmd_v("set_network")
    supp_api->>supp_api: k_work_reschedule(wpa_supp_status_work)
    
    loop Polling
        supp_api->>wpa_s: Check wpa_s->wpa_state
        Note over supp_api,wpa_s: Wait for WPA_COMPLETED
    end
    
    wpa_s->>driver: Associate/Authenticate
    driver-->>wpa_s: Success
    
    supp_api->>wifi_mgmt: supplicant_send_wifi_mgmt_event()
    wifi_mgmt-->>App: NET_EVENT_WIFI_CONNECT_RESULT
```

Sources: [modules/hostap/src/supp_api.c:159-206](), [modules/hostap/src/supp_events.c:1-30]()

### Security Protocol Support

The system supports a wide range of security protocols, with text descriptions provided by utility functions.

| Security Type | Description | Reference |
| :--- | :--- | :--- |
| `WIFI_SECURITY_TYPE_NONE` | Open network | [subsys/net/l2/wifi/wifi_mgmt.c:55-56]() |
| `WIFI_SECURITY_TYPE_PSK` | WPA2-PSK | [subsys/net/l2/wifi/wifi_mgmt.c:59-60]() |
| `WIFI_SECURITY_TYPE_SAE_AUTO` | WPA3-SAE (Automatic) | [subsys/net/l2/wifi/wifi_mgmt.c:67-68]() |
| `WIFI_SECURITY_TYPE_EAP_TLS` | Enterprise TLS | [subsys/net/l2/wifi/wifi_mgmt.c:71-72]() |
| `WIFI_SECURITY_TYPE_WEP` | Legacy WEP | [subsys/net/l2/wifi/wifi_mgmt.c:73-74]() |

**Legacy Crypto**: Enabled via `CONFIG_WIFI_NM_WPA_SUPPLICANT_LEGACY_CRYPTO`, re-enabling MD5 and RC4 for WPA1/TKIP and WEP compatibility [modules/hostap/Kconfig:168-195]().

Sources: [subsys/net/l2/wifi/wifi_mgmt.c:52-107](), [modules/hostap/Kconfig:168-195]()

### Enterprise Authentication

Enterprise authentication (802.1X) is supported through the `CONFIG_WIFI_NM_WPA_SUPPLICANT_CRYPTO_ENTERPRISE` option [modules/hostap/Kconfig:246]().

*   **Credentials**: Handled via `struct wifi_enterprise_creds_params` [modules/hostap/src/supp_api.c:61-62]().
*   **WPA3 Enterprise**: Supports Suite-B and Suite-B-192 configurations [subsys/net/l2/wifi/wifi_mgmt.c:122-134]().
*   **Stack Usage**: Enterprise mode significantly increases stack requirements, often requiring a stack size of 8600 bytes for the supplicant thread [modules/hostap/Kconfig:71-73]().

Sources: [modules/hostap/Kconfig:71-73](), [subsys/net/l2/wifi/wifi_mgmt.c:122-134]()

## Wi-Fi Management Layer

The management layer (`subsys/net/l2/wifi/`) abstracts driver-specific details and provides shell integration.

### Shell Commands and Events

The Wi-Fi shell (`wifi_shell.c`) provides a command-line interface for scanning and connection management.

**Shell Event Handlers**:
*   `handle_wifi_scan_result`: Formats and prints AP details including SSID, RSSI, Channel, and Security [subsys/net/l2/wifi/wifi_shell.c:211-242]().
*   `WIFI_SHELL_MGMT_EVENTS`: Listens for connect/disconnect results, AP status changes, and signal changes [subsys/net/l2/wifi/wifi_shell.c:44-54]().

### Scan Operations

Scanning results are processed through management events. The `wifi_scan_result` structure contains metadata for discovered APs.

| Field | Description |
| :--- | :--- |
| `ssid` | Network name (up to 32 chars) |
| `channel` | Primary operating channel |
| `band` | 2.4GHz, 5GHz, or 6GHz |
| `security` | Security type (WPA2, WPA3, etc.) |

Sources: [subsys/net/l2/wifi/wifi_shell.c:211-242](), [subsys/net/l2/wifi/wifi_mgmt.c:151-164]()

## Hostapd AP Mode Support

Zephyr supports Access Point (AP) mode through either the full `hostapd` stack or a lighter WPA Supplicant AP implementation.

*   **Hostapd AP**: Enabled with `CONFIG_WIFI_NM_HOSTAPD_AP`. It manages the beacon generation, authentication server, and station state [modules/hostap/Kconfig:366]().
*   **Station Management**: Tracks connected clients using `wifi_ap_sta_info`. Events are raised when stations connect or disconnect [subsys/net/l2/wifi/wifi_shell.c:48-51]().
*   **Coexistence**: Some drivers, like ESP32, support simultaneous STA and AP modes (AP-STA co-existence) [drivers/wifi/esp32/Kconfig.esp32:56-62]().

Sources: [modules/hostap/Kconfig:366-368](), [drivers/wifi/esp32/Kconfig.esp32:56-62]()

## Memory and Resource Management

The hostap module is memory-intensive and requires careful heap and stack configuration.

### Heap Configuration

Zephyr allows using either a dedicated memory pool or the global kernel heap for the supplicant.

*   **Dedicated Heap**: Configured via `CONFIG_WIFI_NM_WPA_SUPPLICANT_HEAP`. Sizes range from 30KB for basic STA to 66KB for full AP mode [modules/hostap/Kconfig:46-54]().
*   **Global Heap**: If `CONFIG_WIFI_NM_WPA_SUPPLICANT_GLOBAL_HEAP` is enabled, the system adds a specific size to the kernel heap pool [modules/hostap/Kconfig:57-66]().

### File Descriptors (ZVFS)

Hostap requires several file descriptors for internal communication (control interfaces and event sockets).

*   **Socket Descriptors**: Default 12 [modules/hostap/Kconfig:27-29]().
*   **Eventfds**: Default 8. These are used for local/global control interface socket pairs [modules/hostap/Kconfig:31-37]().
*   **Build Integration**: The build system automatically sums up `ZVFS_OPEN_ADD_SIZE_*` requirements to ensure `ZVFS_OPEN_SIZE` is sufficient [lib/os/CMakeLists.txt:51-82]().

Sources: [modules/hostap/Kconfig:27-66](), [lib/os/CMakeLists.txt:51-82]()

## Driver Implementations

### ESP32 Wi-Fi Driver
The ESP32 driver (`esp_wifi_drv.c`) interacts with the Espressif binary blobs. It supports:
*   **RX Path**: `eth_esp32_rx` allocates `net_pkt` and pushes data to the stack via `net_recv_data` [drivers/wifi/esp32/src/esp_wifi_drv.c:167-186]().
*   **TX Path**: `esp32_wifi_send` copies packet data to a frame buffer and calls `esp_wifi_internal_tx` [drivers/wifi/esp32/src/esp_wifi_drv.c:116-154]().

### Nordic nRF70 Driver
The nRF70 driver (`WIFI_NRF70`) supports advanced operating modes:
*   **Scan Only**: For location services [drivers/wifi/nrf_wifi/Kconfig.nrfwifi:54-61]().
*   **System Mode**: Normal STA/AP functionality [drivers/wifi/nrf_wifi/Kconfig.nrfwifi:63-69]().
*   **Radio Test**: For RF performance testing [drivers/wifi/nrf_wifi/Kconfig.nrfwifi:70-77]().

Sources: [drivers/wifi/esp32/src/esp_wifi_drv.c:116-205](), [drivers/wifi/nrf_wifi/Kconfig.nrfwifi:54-77]()

---

# Page: OpenThread and 802.15.4 Integration

# OpenThread and 802.15.4 Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [boards/nxp/frdm_mcxe247/frdm_mcxe247.dts](boards/nxp/frdm_mcxe247/frdm_mcxe247.dts)
- [boards/nxp/frdm_mcxw23/frdm_mcxw23_common.dtsi](boards/nxp/frdm_mcxw23/frdm_mcxw23_common.dtsi)
- [boards/nxp/frdm_mcxw70/frdm_mcxw70.dts](boards/nxp/frdm_mcxw70/frdm_mcxw70.dts)
- [boards/nxp/frdm_mcxw71/frdm_mcxw71.dts](boards/nxp/frdm_mcxw71/frdm_mcxw71.dts)
- [boards/nxp/frdm_mcxw72/frdm_mcxw72.dts](boards/nxp/frdm_mcxw72/frdm_mcxw72.dts)
- [boards/nxp/lpcxpresso55s16/lpcxpresso55s16_common.dtsi](boards/nxp/lpcxpresso55s16/lpcxpresso55s16_common.dtsi)
- [boards/nxp/lpcxpresso55s28/lpcxpresso55s28_common.dtsi](boards/nxp/lpcxpresso55s28/lpcxpresso55s28_common.dtsi)
- [boards/nxp/lpcxpresso55s69/lpcxpresso55s69.dtsi](boards/nxp/lpcxpresso55s69/lpcxpresso55s69.dtsi)
- [boards/nxp/mcxw23_evk/mcxw23_evk_common.dtsi](boards/nxp/mcxw23_evk/mcxw23_evk_common.dtsi)
- [boards/nxp/mcxw72_evk/mcxw72_evk.dts](boards/nxp/mcxw72_evk/mcxw72_evk.dts)
- [boards/nxp/mimxrt1040_evk/mimxrt1040_evk.dts](boards/nxp/mimxrt1040_evk/mimxrt1040_evk.dts)
- [boards/nxp/mimxrt1050_evk/mimxrt1050_evk.dtsi](boards/nxp/mimxrt1050_evk/mimxrt1050_evk.dtsi)
- [boards/nxp/mimxrt1050_evk/mimxrt1050_evk_mimxrt1052_hyperflash.dts](boards/nxp/mimxrt1050_evk/mimxrt1050_evk_mimxrt1052_hyperflash.dts)
- [boards/nxp/mimxrt1060_evk/mimxrt1060_evk_mimxrt1062_hyperflash.dts](boards/nxp/mimxrt1060_evk/mimxrt1060_evk_mimxrt1062_hyperflash.dts)
- [boards/nxp/mimxrt1062_fmurt6/mimxrt1062_fmurt6.dts](boards/nxp/mimxrt1062_fmurt6/mimxrt1062_fmurt6.dts)
- [boards/nxp/mimxrt1160_evk/mimxrt1160_evk.dtsi](boards/nxp/mimxrt1160_evk/mimxrt1160_evk.dtsi)
- [boards/nxp/mimxrt1170_evk/mimxrt1170_evk.dtsi](boards/nxp/mimxrt1170_evk/mimxrt1170_evk.dtsi)
- [boards/nxp/mimxrt1170_evk/mimxrt1170_evk_mimxrt1176_cm7.dts](boards/nxp/mimxrt1170_evk/mimxrt1170_evk_mimxrt1176_cm7.dts)
- [boards/nxp/mimxrt1170_evk/mimxrt1170_evk_mimxrt1176_cm7_B.overlay](boards/nxp/mimxrt1170_evk/mimxrt1170_evk_mimxrt1176_cm7_B.overlay)
- [boards/nxp/mimxrt595_evk/mimxrt595_evk_mimxrt595s_cm33.dts](boards/nxp/mimxrt595_evk/mimxrt595_evk_mimxrt595s_cm33.dts)
- [boards/nxp/mimxrt685_evk/mimxrt685_evk_mimxrt685s_cm33.dts](boards/nxp/mimxrt685_evk/mimxrt685_evk_mimxrt685s_cm33.dts)
- [boards/nxp/rd_rw612_bga/rd_rw612_bga.dtsi](boards/nxp/rd_rw612_bga/rd_rw612_bga.dtsi)
- [boards/nxp/vmu_rt1170/vmu_rt1170-pinctrl.dtsi](boards/nxp/vmu_rt1170/vmu_rt1170-pinctrl.dtsi)
- [boards/nxp/vmu_rt1170/vmu_rt1170.dtsi](boards/nxp/vmu_rt1170/vmu_rt1170.dtsi)
- [boards/nxp/vmu_rt1170/vmu_rt1170_mimxrt1176_cm4.dts](boards/nxp/vmu_rt1170/vmu_rt1170_mimxrt1176_cm4.dts)
- [boards/nxp/vmu_rt1170/vmu_rt1170_mimxrt1176_cm7.dts](boards/nxp/vmu_rt1170/vmu_rt1170_mimxrt1176_cm7.dts)
- [boards/nxp/vmu_rt1170/vmu_rt1170_mimxrt1176_cm7_defconfig](boards/nxp/vmu_rt1170/vmu_rt1170_mimxrt1176_cm7_defconfig)
- [doc/services/connectivity/networking/api/net_shell.rst](doc/services/connectivity/networking/api/net_shell.rst)
- [drivers/bluetooth/hci/hci_stm32wba.c](drivers/bluetooth/hci/hci_stm32wba.c)
- [drivers/flash/Kconfig.stm32](drivers/flash/Kconfig.stm32)
- [drivers/flash/flash_mcux_flexspi_hyperflash.c](drivers/flash/flash_mcux_flexspi_hyperflash.c)
- [drivers/flash/flash_mcux_flexspi_nor.c](drivers/flash/flash_mcux_flexspi_nor.c)
- [drivers/flash/flash_stm32.c](drivers/flash/flash_stm32.c)
- [drivers/flash/flash_stm32.h](drivers/flash/flash_stm32.h)
- [drivers/flash/flash_stm32c5x.c](drivers/flash/flash_stm32c5x.c)
- [drivers/flash/flash_stm32wba_fm.c](drivers/flash/flash_stm32wba_fm.c)
- [drivers/hwinfo/Kconfig.stm32](drivers/hwinfo/Kconfig.stm32)
- [drivers/hwinfo/hwinfo_stm32.c](drivers/hwinfo/hwinfo_stm32.c)
- [drivers/ieee802154/Kconfig.mcxw](drivers/ieee802154/Kconfig.mcxw)
- [drivers/ieee802154/ieee802154_mcxw.c](drivers/ieee802154/ieee802154_mcxw.c)
- [drivers/ieee802154/ieee802154_mcxw_utils.c](drivers/ieee802154/ieee802154_mcxw_utils.c)
- [drivers/ieee802154/ieee802154_stm32wba.c](drivers/ieee802154/ieee802154_stm32wba.c)
- [drivers/ieee802154/ieee802154_stm32wba.h](drivers/ieee802154/ieee802154_stm32wba.h)
- [drivers/otp/CMakeLists.txt](drivers/otp/CMakeLists.txt)
- [drivers/otp/Kconfig](drivers/otp/Kconfig)
- [drivers/otp/Kconfig.nxp_rt7xx_ocotp](drivers/otp/Kconfig.nxp_rt7xx_ocotp)
- [drivers/otp/Kconfig.stm32](drivers/otp/Kconfig.stm32)
- [drivers/otp/otp_nvm_stm32.c](drivers/otp/otp_nvm_stm32.c)
- [drivers/otp/otp_nxp_rt7xx_ocotp.c](drivers/otp/otp_nxp_rt7xx_ocotp.c)
- [drivers/otp/otp_shell.c](drivers/otp/otp_shell.c)
- [drivers/sensor/st/stm32_temp/Kconfig](drivers/sensor/st/stm32_temp/Kconfig)
- [drivers/sensor/st/stm32_temp/stm32_temp.c](drivers/sensor/st/stm32_temp/stm32_temp.c)
- [drivers/sensor/st/stm32_vref/Kconfig](drivers/sensor/st/stm32_vref/Kconfig)
- [drivers/sensor/st/stm32_vref/stm32_vref.c](drivers/sensor/st/stm32_vref/stm32_vref.c)
- [dts/arm/st/f0/stm32f030.dtsi](dts/arm/st/f0/stm32f030.dtsi)
- [dts/bindings/misc/nxp,mcxw-hw-params.yaml](dts/bindings/misc/nxp,mcxw-hw-params.yaml)
- [dts/bindings/mtd/nxp,imx-flexspi-hyperflash.yaml](dts/bindings/mtd/nxp,imx-flexspi-hyperflash.yaml)
- [dts/bindings/mtd/nxp,imx-flexspi-nor.yaml](dts/bindings/mtd/nxp,imx-flexspi-nor.yaml)
- [dts/bindings/mtd/nxp,mcxw-ifr.yaml](dts/bindings/mtd/nxp,mcxw-ifr.yaml)
- [dts/bindings/otp/nxp,rt7xx-ocotp.yaml](dts/bindings/otp/nxp,rt7xx-ocotp.yaml)
- [include/zephyr/net/dhcpv4_server.h](include/zephyr/net/dhcpv4_server.h)
- [include/zephyr/net/icmp.h](include/zephyr/net/icmp.h)
- [include/zephyr/net/igmp.h](include/zephyr/net/igmp.h)
- [include/zephyr/net/ipv4_nat.h](include/zephyr/net/ipv4_nat.h)
- [include/zephyr/net/mld.h](include/zephyr/net/mld.h)
- [include/zephyr/net/net_if.h](include/zephyr/net/net_if.h)
- [include/zephyr/net/net_pkt.h](include/zephyr/net/net_pkt.h)
- [lib/uuid/CMakeLists.txt](lib/uuid/CMakeLists.txt)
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
- [samples/net/openthread/shell/README.rst](samples/net/openthread/shell/README.rst)
- [samples/net/openthread/shell/boards/frdm_mcxw70.conf](samples/net/openthread/shell/boards/frdm_mcxw70.conf)
- [samples/net/openthread/shell/boards/frdm_mcxw70.overlay](samples/net/openthread/shell/boards/frdm_mcxw70.overlay)
- [samples/net/openthread/shell/boards/frdm_mcxw71.conf](samples/net/openthread/shell/boards/frdm_mcxw71.conf)
- [samples/net/openthread/shell/boards/frdm_mcxw71.overlay](samples/net/openthread/shell/boards/frdm_mcxw71.overlay)
- [samples/net/openthread/shell/boards/frdm_mcxw72.conf](samples/net/openthread/shell/boards/frdm_mcxw72.conf)
- [samples/net/openthread/shell/boards/mcxw72_evk.conf](samples/net/openthread/shell/boards/mcxw72_evk.conf)
- [samples/net/openthread/shell/sample.yaml](samples/net/openthread/shell/sample.yaml)
- [soc/st/stm32/stm32wbax/hci_if/hci_if.h](soc/st/stm32/stm32wbax/hci_if/hci_if.h)
- [soc/st/stm32/stm32wbax/hci_if/host_stack_if.c](soc/st/stm32/stm32wbax/hci_if/host_stack_if.c)
- [subsys/bluetooth/crypto/CMakeLists.txt](subsys/bluetooth/crypto/CMakeLists.txt)
- [subsys/bluetooth/mesh/CMakeLists.txt](subsys/bluetooth/mesh/CMakeLists.txt)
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
- [tests/subsys/fs/littlefs/boards/mimxrt1050_evk_mimxrt1052_hyperflash.overlay](tests/subsys/fs/littlefs/boards/mimxrt1050_evk_mimxrt1052_hyperflash.overlay)

</details>



## Purpose and Scope

This document covers the integration of OpenThread Thread protocol stack with Zephyr's IEEE 802.15.4 MAC/PHY layer. OpenThread provides a certified Thread 1.3 networking stack for low-power wireless mesh networks operating over 802.15.4 radios. This integration enables Thread networking capabilities including mesh networking, border router functionality, and commissioning.

For WiFi management and WPA Supplicant integration, see [Wi-Fi Management and WPA Supplicant](#7.2). For general IP stack and BSD sockets, see [IP Stack and BSD Sockets](#7.1). For Mbed TLS cryptographic services, see [Mbed TLS and PSA Crypto](#7.5).

## OpenThread Module Structure

OpenThread is integrated as an external module managed by the West manifest system. The module provides the Thread protocol implementation while Zephyr provides the platform abstraction layer and radio driver interface.

```mermaid
graph TB
    subgraph "West Manifest Integration"
        WEST_YML["west.yml<br/>Module Declaration"]
        OT_MODULE["openthread module<br/>External Repository"]
    end
    
    subgraph "OpenThread Stack"
        OT_CORE["OpenThread Core<br/>Thread Protocol"]
        OT_API["OpenThread API<br/>Public Interface"]
        OT_PLATFORM["Platform Abstraction<br/>Zephyr Integration"]
    end
    
    subgraph "Zephyr L2 Integration"
        NET_L2_OT["NET_L2_OPENTHREAD<br/>L2 Layer"]
        IEEE802154["IEEE 802.15.4<br/>MAC/PHY"]
        RADIO_DRV["Radio Driver<br/>Nordic, NXP, ST, etc"]
    end
    
    subgraph "Security Layer"
        PSA_CRYPTO["PSA Crypto API<br/>Cryptographic Operations"]
        MBEDTLS["Mbed TLS<br/>TLS/DTLS Support"]
        KEY_MGMT["Key Management<br/>Platform Key Refs"]
    end
    
    WEST_YML --> OT_MODULE
    OT_MODULE --> OT_CORE
    OT_CORE --> OT_API
    OT_CORE --> OT_PLATFORM
    
    OT_PLATFORM --> NET_L2_OT
    NET_L2_OT --> IEEE802154
    IEEE802154 --> RADIO_DRV
    
    OT_CORE --> PSA_CRYPTO
    PSA_CRYPTO --> MBEDTLS
    OT_CORE --> KEY_MGMT
```

**Sources:** [modules/openthread/Kconfig:1-524](), [drivers/ieee802154/ieee802154_stm32wba.c:22-25](), [drivers/ieee802154/ieee802154_mcxw.c:28-31]()

## Configuration System

OpenThread configuration in Zephyr is controlled through Kconfig options that select appropriate dependencies and configure the build system.

### Core Configuration Options

| Kconfig Symbol | Purpose | Dependencies |
|----------------|---------|--------------|
| `CONFIG_OPENTHREAD` | Enable OpenThread library | `CPP`, `REBOOT`, `ENTROPY_GENERATOR` |
| `CONFIG_OPENTHREAD_SOURCES` | Build from sources | Default implementation choice |
| `CONFIG_OPENTHREAD_MANUAL_START` | Manual network configuration | Disables auto-join |
| `CONFIG_OPENTHREAD_SYS_INIT` | Auto-initialize at boot | `!NET_L2_OPENTHREAD` |

```mermaid
graph LR
    subgraph "Configuration Flow"
        OPENTHREAD["CONFIG_OPENTHREAD"]
        FLASH["CONFIG_FLASH<br/>imply"]
        SETTINGS["CONFIG_SETTINGS<br/>select if FLASH"]
        CPP["CONFIG_CPP<br/>select"]
        ENTROPY["CONFIG_ENTROPY_GENERATOR<br/>select"]
    end
    
    subgraph "Security Config"
        SECURITY_CHOICE["Security Configuration"]
        DEFAULT_SEC["OPENTHREAD_SECURITY_DEFAULT_CONFIG"]
        CUSTOM_SEC["OPENTHREAD_SECURITY_CUSTOM_CONFIG"]
    end
    
    subgraph "Crypto Backend"
        CRYPTO_PSA["OPENTHREAD_CRYPTO_PSA"]
        PSA_SELECT["PSA_CRYPTO<br/>select"]
        PSA_CONFIG["PSA crypto symbols"]
    end
    
    OPENTHREAD --> FLASH
    OPENTHREAD --> CPP
    OPENTHREAD --> ENTROPY
    FLASH --> SETTINGS
    
    OPENTHREAD --> SECURITY_CHOICE
    SECURITY_CHOICE --> DEFAULT_SEC
    SECURITY_CHOICE --> CUSTOM_SEC
    
    DEFAULT_SEC --> CRYPTO_PSA
    CRYPTO_PSA --> PSA_SELECT
    PSA_SELECT --> PSA_CONFIG
```

**Sources:** [modules/openthread/Kconfig:5-58](), [modules/openthread/Kconfig:152-168]()

### Optimization and Resource Configuration

```mermaid
graph TB
    subgraph "Thread Configuration"
        THREAD_PRIO["OPENTHREAD_THREAD_PRIORITY<br/>default 0 or 8"]
        THREAD_STACK["OPENTHREAD_THREAD_STACK_SIZE<br/>3072-6240 bytes"]
        THREAD_PREEMPT["OPENTHREAD_THREAD_PREEMPTIVE<br/>bool"]
    end
    
    subgraph "Buffer Management"
        PKT_LIST["OPENTHREAD_PKT_LIST_SIZE<br/>default 10"]
        NUM_BUFFERS["OPENTHREAD_NUM_MESSAGE_BUFFERS<br/>128-512"]
        BUFFER_SIZE["OPENTHREAD_MESSAGE_BUFFER_SIZE<br/>default 128"]
    end
    
    subgraph "Radio Workqueue"
        RADIO_WQ_STACK["OPENTHREAD_RADIO_WORKQUEUE_STACK_SIZE<br/>512-608 bytes"]
        RADIO_WQ_PRIO["OPENTHREAD_RADIO_WORKQUEUE_PRIORITY<br/>default 0 or 7"]
    end
    
    THREAD_PREEMPT --> THREAD_PRIO
    THREAD_PRIO --> THREAD_STACK
    
    PKT_LIST -.IPv6 buffering.-> NUM_BUFFERS
    NUM_BUFFERS --> BUFFER_SIZE
```

**Sources:** [modules/openthread/Kconfig:114-143](), [modules/openthread/Kconfig:309-326]()

## Cryptographic Integration

OpenThread security relies heavily on PSA Crypto API, providing a unified cryptographic interface with hardware acceleration support.

### PSA Crypto Configuration

```mermaid
graph TB
    subgraph "OpenThread Crypto Choice"
        CRYPTO_PSA["OPENTHREAD_CRYPTO_PSA<br/>default y"]
        LEGACY_MBEDTLS["OPENTHREAD_CRYPTO_LEGACY_MBEDTLS_CONFIG"]
    end
    
    subgraph "PSA Crypto Requirements"
        PSA_BASE["PSA_CRYPTO<br/>select"]
        PLATFORM_KEY["OPENTHREAD_PLATFORM_KEY_REF<br/>if !RCP"]
        EXPORTABLE["OPENTHREAD_PLATFORM_KEYS_EXPORTABLE_ENABLE<br/>imply"]
    end
    
    subgraph "Cryptographic Primitives"
        AES["PSA_WANT_KEY_TYPE_AES"]
        ECB["PSA_WANT_ALG_ECB_NO_PADDING"]
        CCM["PSA_WANT_ALG_CCM"]
        SHA256["PSA_WANT_ALG_SHA_256"]
        CMAC["PSA_WANT_ALG_CMAC"]
    end
    
    subgraph "Commissioner/Joiner Support"
        JPAKE["PSA_WANT_ALG_JPAKE<br/>if COMMISSIONER_JOINER"]
        ECC_PAIR["PSA_WANT_KEY_TYPE_ECC_KEY_PAIR_*"]
        SECP256R1["PSA_WANT_ECC_SECP_R1_256"]
        TLS12_PRF["PSA_WANT_ALG_TLS12_PRF"]
    end
    
    CRYPTO_PSA --> PSA_BASE
    CRYPTO_PSA --> PLATFORM_KEY
    CRYPTO_PSA --> EXPORTABLE
    
    PSA_BASE --> AES
    PSA_BASE --> ECB
    PSA_BASE --> CCM
    PSA_BASE --> SHA256
    PSA_BASE --> CMAC
    
    PSA_BASE --> JPAKE
    JPAKE --> ECC_PAIR
    JPAKE --> SECP256R1
    JPAKE --> TLS12_PRF
```

**Sources:** [modules/openthread/Kconfig:170-212](), [modules/openthread/Kconfig:182-211]()

## Network Stack Integration

OpenThread integrates with Zephyr's networking stack as an L2 protocol layer, operating alongside other L2 implementations.

### L2 Layer Data Flow

When a packet is received from the radio hardware (e.g., `stm32wba`), it is wrapped in a `net_pkt` and passed to the interface via `net_recv_data`.

```mermaid
graph TD
    subgraph "Radio Driver (e.g. ieee802154_stm32wba.c)"
        RX_IRQ["Radio RX Interrupt"]
        RX_FIFO["stm32wba_radio->rx_fifo"]
        RX_THREAD["stm32wba_802154_rx_thread"]
    end

    subgraph "Zephyr Network Core"
        NET_PKT_ALLOC["net_pkt_rx_alloc_with_buffer()"]
        NET_RECV["net_recv_data()"]
        NET_IF_IN["net_if_recv_packet()"]
    end

    subgraph "OpenThread L2 Integration"
        OT_L2["net_l2_openthread"]
        OT_RECV["otIp6Receive()"]
    end

    RX_IRQ -->|Queue| RX_FIFO
    RX_FIFO -->|Get| RX_THREAD
    RX_THREAD -->|Alloc| NET_PKT_ALLOC
    NET_PKT_ALLOC -->|Recv| NET_RECV
    NET_RECV -->|Dispatch| NET_IF_IN
    NET_IF_IN -->|L2 Decap| OT_L2
    OT_L2 -->|Stack Entry| OT_RECV
```

**Sources:** [drivers/ieee802154/ieee802154_stm32wba.c:103-168](), [subsys/net/ip/net_if.c:250-264](), [subsys/net/ip/net_core.c:1-50]()

### IPv6 Routing and Neighbor Discovery

Thread networks rely on IPv6 Neighbor Discovery (ND) and routing. Zephyr provides a shared neighbor cache and routing table used by OpenThread interfaces.

| Component | Code Entity | Purpose |
|-----------|-------------|---------|
| Neighbor Cache | `net_neighbor_pool` | Stores L2-to-L3 address mappings |
| Routing Table | `route_ipv6_table` | Stores mesh-local and external routes |
| Neighbor Lock | `net_ipv6_nbr_lock()` | Synchronizes access to neighbor data |

```mermaid
graph LR
    subgraph "Neighbor Management (ipv6_nbr.c)"
        NBR_POOL["NET_NBR_POOL_INIT(net_neighbor_pool)"]
        NBR_LOOKUP["net_ipv6_nbr_lookup()"]
        NBR_LOCK["net_ipv6_nbr_lock()"]
    end

    subgraph "IPv6 Routing (route_ipv6.c)"
        RT_TABLE["route_ipv6_table"]
        RT_LOOKUP["net_route_ipv6_lookup()"]
        RT_ADD["net_route_ipv6_add()"]
    end

    NBR_LOOKUP --> NBR_POOL
    RT_LOOKUP --> RT_TABLE
    RT_ADD --> RT_TABLE
```

**Sources:** [subsys/net/ip/ipv6_nbr.c:92-107](), [subsys/net/ip/route_ipv6.c:32-33](), [subsys/net/ip/route_ipv6.c:83-89]()

## Radio Driver Implementation

Radio drivers for OpenThread (like `ieee802154_mcxw` or `ieee802154_stm32wba`) must implement the IEEE 802.15.4 radio API and handle time-sensitive operations like Coordinated Sample Listening (CSL).

### Channel and State Management

Drivers must manage hardware states and channel transitions, especially for CSL receivers that wake up for short periods.

```mermaid
graph TD
    subgraph "MCXW Radio Driver (ieee802154_mcxw.c)"
        RF_CHG["rf_change_channel()"]
        RF_RESTORE["rf_restore_main_channel()"]
        CSL_START["start_csl_receiver()"]
        SET_RX["set_rx_state()"]
    end

    subgraph "Hardware Interface"
        PHY_CH["gPhyPibCurrentChannel_c"]
        SAP_HDL["MAC_PLME_SapHandler()"]
    end

    CSL_START --> RF_CHG
    RF_CHG --> SAP_HDL
    SAP_HDL --> PHY_CH
    SET_RX --> SAP_HDL
```

**Sources:** [drivers/ieee802154/ieee802154_mcxw.c:209-232](), [drivers/ieee802154/ieee802154_mcxw.c:168-177](), [drivers/ieee802154/ieee802154_mcxw.c:108-122]()

## Border Router Support

OpenThread Border Router functionality enables Thread networks to connect to external IP networks, providing NAT64 and routing services.

### Border Router Configuration

| Service Type | Max Sockets | Config Symbol | Purpose |
|-------------|-------------|---------------|---------|
| UDP Services | 5 | `OPENTHREAD_ZEPHYR_BORDER_ROUTER_MAX_UDP_SERVICES` | Pollable UDP sockets |
| mDNS IPv6 | 1 | `OPENTHREAD_ZEPHYR_BORDER_ROUTER_MAX_MDNS_SERVICES` | mDNS for IPv6 only |
| TREL | 1 | `OPENTHREAD_ZEPHYR_BORDER_ROUTER_TREL_SERVICES` | Thread Radio Encapsulation Link |

**Sources:** [modules/openthread/Kconfig:408-513](), [modules/openthread/Kconfig:439-491]()

## Platform Abstraction Layer (PAL)

The Zephyr PAL implements OpenThread's requirements for timers, radio, and entropy.

| PAL Component | Zephyr Implementation | Functionality |
|---------------|-----------------------|---------------|
| Alarm | `k_timer` / `k_work` | Microsecond and millisecond timers |
| Radio | `ieee802154_radio_api` | Packet TX/RX, Energy Scan, CCA |
| Entropy | `z_impl_z_entropy_get_entropy` | Random number generation for security |

**Sources:** [modules/openthread/Kconfig:396-406](), [drivers/ieee802154/ieee802154_stm32wba.c:65-75]()

## Logging and Debug Support

OpenThread logging integrates with Zephyr's logging subsystem, allowing Thread stack traces to be captured alongside RTOS logs.

```mermaid
graph TB
    subgraph "Log Level Mapping"
        OT_LOG["OpenThread Log Level"]
        Z_LOG["Zephyr Log Level"]
    end
    
    OT_LOG -->|CRIT| Z_LOG_ERR
    OT_LOG -->|WARN| Z_LOG_WRN
    OT_LOG -->|INFO| Z_LOG_INF
    OT_LOG -->|DEBG| Z_LOG_DBG
```

**Sources:** [modules/openthread/Kconfig:59-110](), [subsys/net/ip/net_if.c:8-9]()

---

# Page: Bluetooth Stack

# Bluetooth Stack

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [boards/nxp/frdm_mcxw23/doc/index.rst](boards/nxp/frdm_mcxw23/doc/index.rst)
- [boards/nxp/mcxw23_evk/doc/index.rst](boards/nxp/mcxw23_evk/doc/index.rst)
- [boards/shields/x_nucleo_bnrg2a1/x_nucleo_bnrg2a1.overlay](boards/shields/x_nucleo_bnrg2a1/x_nucleo_bnrg2a1.overlay)
- [boards/shields/x_nucleo_idb05a1/x_nucleo_idb05a1.overlay](boards/shields/x_nucleo_idb05a1/x_nucleo_idb05a1.overlay)
- [boards/shields/x_nucleo_wb05kn1/x_nucleo_wb05kn1_spi.overlay](boards/shields/x_nucleo_wb05kn1/x_nucleo_wb05kn1_spi.overlay)
- [drivers/bluetooth/hci/CMakeLists.txt](drivers/bluetooth/hci/CMakeLists.txt)
- [drivers/bluetooth/hci/Kconfig](drivers/bluetooth/hci/Kconfig)
- [drivers/bluetooth/hci/Kconfig.bee](drivers/bluetooth/hci/Kconfig.bee)
- [drivers/bluetooth/hci/Kconfig.bflb](drivers/bluetooth/hci/Kconfig.bflb)
- [drivers/bluetooth/hci/hci_ambiq.c](drivers/bluetooth/hci/hci_ambiq.c)
- [drivers/bluetooth/hci/hci_bee.c](drivers/bluetooth/hci/hci_bee.c)
- [drivers/bluetooth/hci/hci_bflb.c](drivers/bluetooth/hci/hci_bflb.c)
- [drivers/bluetooth/hci/hci_da1469x.c](drivers/bluetooth/hci/hci_da1469x.c)
- [drivers/bluetooth/hci/hci_esp32.c](drivers/bluetooth/hci/hci_esp32.c)
- [drivers/bluetooth/hci/hci_infineon_cyw208xx.c](drivers/bluetooth/hci/hci_infineon_cyw208xx.c)
- [drivers/bluetooth/hci/hci_infineon_psoc6_bless.c](drivers/bluetooth/hci/hci_infineon_psoc6_bless.c)
- [drivers/bluetooth/hci/hci_nxp.c](drivers/bluetooth/hci/hci_nxp.c)
- [drivers/bluetooth/hci/hci_rtk_ameba.c](drivers/bluetooth/hci/hci_rtk_ameba.c)
- [drivers/bluetooth/hci/hci_silabs_efr32.c](drivers/bluetooth/hci/hci_silabs_efr32.c)
- [drivers/bluetooth/hci/hci_spi_st.c](drivers/bluetooth/hci/hci_spi_st.c)
- [drivers/bluetooth/hci/hci_stm32wb0.c](drivers/bluetooth/hci/hci_stm32wb0.c)
- [drivers/bluetooth/hci/util_hci_evt.c](drivers/bluetooth/hci/util_hci_evt.c)
- [drivers/bluetooth/hci/util_hci_evt.h](drivers/bluetooth/hci/util_hci_evt.h)
- [dts/bindings/bluetooth/realtek,bee-bt-hci.yaml](dts/bindings/bluetooth/realtek,bee-bt-hci.yaml)
- [include/zephyr/bluetooth/bluetooth.h](include/zephyr/bluetooth/bluetooth.h)
- [include/zephyr/bluetooth/classic/avdtp.h](include/zephyr/bluetooth/classic/avdtp.h)
- [include/zephyr/bluetooth/classic/classic.h](include/zephyr/bluetooth/classic/classic.h)
- [include/zephyr/bluetooth/classic/hfp_ag.h](include/zephyr/bluetooth/classic/hfp_ag.h)
- [include/zephyr/bluetooth/classic/hfp_hf.h](include/zephyr/bluetooth/classic/hfp_hf.h)
- [include/zephyr/bluetooth/conn.h](include/zephyr/bluetooth/conn.h)
- [include/zephyr/bluetooth/cs.h](include/zephyr/bluetooth/cs.h)
- [include/zephyr/bluetooth/data.h](include/zephyr/bluetooth/data.h)
- [include/zephyr/bluetooth/gap.h](include/zephyr/bluetooth/gap.h)
- [include/zephyr/bluetooth/hci.h](include/zephyr/bluetooth/hci.h)
- [include/zephyr/bluetooth/hci_types.h](include/zephyr/bluetooth/hci_types.h)
- [include/zephyr/bluetooth/hci_vs.h](include/zephyr/bluetooth/hci_vs.h)
- [include/zephyr/bluetooth/iso.h](include/zephyr/bluetooth/iso.h)
- [include/zephyr/bluetooth/l2cap.h](include/zephyr/bluetooth/l2cap.h)
- [include/zephyr/bluetooth/services/ets.h](include/zephyr/bluetooth/services/ets.h)
- [modules/hal_bouffalolab/CMakeLists.txt](modules/hal_bouffalolab/CMakeLists.txt)
- [modules/hal_bouffalolab/Kconfig](modules/hal_bouffalolab/Kconfig)
- [modules/hal_bouffalolab/shim/CMakeLists.txt](modules/hal_bouffalolab/shim/CMakeLists.txt)
- [modules/hal_bouffalolab/shim/btblecontroller_port_os.c](modules/hal_bouffalolab/shim/btblecontroller_port_os.c)
- [modules/hal_bouffalolab/shim/freertos_shim.c](modules/hal_bouffalolab/shim/freertos_shim.c)
- [modules/hal_bouffalolab/src/bl60x/CMakeLists.txt](modules/hal_bouffalolab/src/bl60x/CMakeLists.txt)
- [modules/hal_bouffalolab/src/bl61x/CMakeLists.txt](modules/hal_bouffalolab/src/bl61x/CMakeLists.txt)
- [modules/hal_bouffalolab/src/bl70xl/CMakeLists.txt](modules/hal_bouffalolab/src/bl70xl/CMakeLists.txt)
- [subsys/bluetooth/Kconfig.adv](subsys/bluetooth/Kconfig.adv)
- [subsys/bluetooth/controller/hci/hci.c](subsys/bluetooth/controller/hci/hci.c)
- [subsys/bluetooth/controller/ll_sw/isoal.c](subsys/bluetooth/controller/ll_sw/isoal.c)
- [subsys/bluetooth/controller/ll_sw/ull_scan_aux.c](subsys/bluetooth/controller/ll_sw/ull_scan_aux.c)
- [subsys/bluetooth/controller/ll_sw/ull_sched.c](subsys/bluetooth/controller/ll_sw/ull_sched.c)
- [subsys/bluetooth/controller/ll_sw/ull_sync.c](subsys/bluetooth/controller/ll_sw/ull_sync.c)
- [subsys/bluetooth/host/Kconfig.l2cap](subsys/bluetooth/host/Kconfig.l2cap)
- [subsys/bluetooth/host/adv.c](subsys/bluetooth/host/adv.c)
- [subsys/bluetooth/host/att.c](subsys/bluetooth/host/att.c)
- [subsys/bluetooth/host/classic/a2dp.c](subsys/bluetooth/host/classic/a2dp.c)
- [subsys/bluetooth/host/classic/at.c](subsys/bluetooth/host/classic/at.c)
- [subsys/bluetooth/host/classic/avdtp.c](subsys/bluetooth/host/classic/avdtp.c)
- [subsys/bluetooth/host/classic/avrcp.c](subsys/bluetooth/host/classic/avrcp.c)
- [subsys/bluetooth/host/classic/avrcp_cover_art.c](subsys/bluetooth/host/classic/avrcp_cover_art.c)
- [subsys/bluetooth/host/classic/br.c](subsys/bluetooth/host/classic/br.c)
- [subsys/bluetooth/host/classic/br.h](subsys/bluetooth/host/classic/br.h)
- [subsys/bluetooth/host/classic/conn_br.c](subsys/bluetooth/host/classic/conn_br.c)
- [subsys/bluetooth/host/classic/hfp_ag.c](subsys/bluetooth/host/classic/hfp_ag.c)
- [subsys/bluetooth/host/classic/hfp_hf.c](subsys/bluetooth/host/classic/hfp_hf.c)
- [subsys/bluetooth/host/classic/l2cap_br.c](subsys/bluetooth/host/classic/l2cap_br.c)
- [subsys/bluetooth/host/classic/sco.c](subsys/bluetooth/host/classic/sco.c)
- [subsys/bluetooth/host/classic/shell/bredr.c](subsys/bluetooth/host/classic/shell/bredr.c)
- [subsys/bluetooth/host/classic/shell/bredr.h](subsys/bluetooth/host/classic/shell/bredr.h)
- [subsys/bluetooth/host/classic/shell/hfp.c](subsys/bluetooth/host/classic/shell/hfp.c)
- [subsys/bluetooth/host/conn.c](subsys/bluetooth/host/conn.c)
- [subsys/bluetooth/host/conn_internal.h](subsys/bluetooth/host/conn_internal.h)
- [subsys/bluetooth/host/crypto_psa.c](subsys/bluetooth/host/crypto_psa.c)
- [subsys/bluetooth/host/cs.c](subsys/bluetooth/host/cs.c)
- [subsys/bluetooth/host/data.c](subsys/bluetooth/host/data.c)
- [subsys/bluetooth/host/direction.c](subsys/bluetooth/host/direction.c)
- [subsys/bluetooth/host/ecc.c](subsys/bluetooth/host/ecc.c)
- [subsys/bluetooth/host/gatt.c](subsys/bluetooth/host/gatt.c)
- [subsys/bluetooth/host/gatt_internal.h](subsys/bluetooth/host/gatt_internal.h)
- [subsys/bluetooth/host/hci_core.c](subsys/bluetooth/host/hci_core.c)
- [subsys/bluetooth/host/hci_core.h](subsys/bluetooth/host/hci_core.h)
- [subsys/bluetooth/host/hci_raw.c](subsys/bluetooth/host/hci_raw.c)
- [subsys/bluetooth/host/hci_raw_internal.h](subsys/bluetooth/host/hci_raw_internal.h)
- [subsys/bluetooth/host/id.c](subsys/bluetooth/host/id.c)
- [subsys/bluetooth/host/iso.c](subsys/bluetooth/host/iso.c)
- [subsys/bluetooth/host/keys.c](subsys/bluetooth/host/keys.c)
- [subsys/bluetooth/host/l2cap.c](subsys/bluetooth/host/l2cap.c)
- [subsys/bluetooth/host/shell/bt.c](subsys/bluetooth/host/shell/bt.c)
- [subsys/bluetooth/host/shell/bt.h](subsys/bluetooth/host/shell/bt.h)
- [subsys/bluetooth/host/shell/l2cap.c](subsys/bluetooth/host/shell/l2cap.c)
- [subsys/bluetooth/host/smp.c](subsys/bluetooth/host/smp.c)
- [subsys/bluetooth/services/CMakeLists.txt](subsys/bluetooth/services/CMakeLists.txt)
- [subsys/bluetooth/services/Kconfig](subsys/bluetooth/services/Kconfig)
- [subsys/bluetooth/services/Kconfig.ets](subsys/bluetooth/services/Kconfig.ets)
- [subsys/bluetooth/services/Kconfig.gap_svc](subsys/bluetooth/services/Kconfig.gap_svc)
- [subsys/bluetooth/services/ets.c](subsys/bluetooth/services/ets.c)
- [subsys/bluetooth/services/gap_svc.c](subsys/bluetooth/services/gap_svc.c)
- [tests/bluetooth/host/id/bt_br_oob_get_local/src/main.c](tests/bluetooth/host/id/bt_br_oob_get_local/src/main.c)
- [tests/bluetooth/host/id/bt_id_create/src/test_suite_invalid_inputs.c](tests/bluetooth/host/id/bt_id_create/src/test_suite_invalid_inputs.c)
- [tests/bluetooth/host/id/bt_id_init/src/test_suite_setup_static_random_identity.c](tests/bluetooth/host/id/bt_id_init/src/test_suite_setup_static_random_identity.c)
- [tests/bluetooth/host/id/bt_id_set_adv_own_addr/src/main.c](tests/bluetooth/host/id/bt_id_set_adv_own_addr/src/main.c)
- [tests/bluetooth/host/id/bt_id_set_adv_private_addr/src/main.c](tests/bluetooth/host/id/bt_id_set_adv_private_addr/src/main.c)
- [tests/bluetooth/host/id/bt_id_set_adv_private_addr/src/test_suite_invalid_cases.c](tests/bluetooth/host/id/bt_id_set_adv_private_addr/src/test_suite_invalid_cases.c)
- [tests/bluetooth/host/id/bt_id_set_adv_random_addr/src/main.c](tests/bluetooth/host/id/bt_id_set_adv_random_addr/src/main.c)
- [tests/bluetooth/host/id/bt_id_set_adv_random_addr/src/test_suite_invalid_cases.c](tests/bluetooth/host/id/bt_id_set_adv_random_addr/src/test_suite_invalid_cases.c)
- [tests/bluetooth/host/id/bt_id_set_create_conn_own_addr/src/main.c](tests/bluetooth/host/id/bt_id_set_create_conn_own_addr/src/main.c)
- [tests/bsim/bluetooth/host/iso/bis/CMakeLists.txt](tests/bsim/bluetooth/host/iso/bis/CMakeLists.txt)
- [tests/bsim/bluetooth/host/iso/bis/src/bis_broadcaster.c](tests/bsim/bluetooth/host/iso/bis/src/bis_broadcaster.c)
- [tests/bsim/bluetooth/host/iso/bis/src/bis_receiver.c](tests/bsim/bluetooth/host/iso/bis/src/bis_receiver.c)
- [tests/bsim/bluetooth/host/iso/bis/src/common.h](tests/bsim/bluetooth/host/iso/bis/src/common.h)
- [tests/bsim/bluetooth/host/iso/cis/CMakeLists.txt](tests/bsim/bluetooth/host/iso/cis/CMakeLists.txt)
- [tests/bsim/bluetooth/host/iso/cis/src/cis_central.c](tests/bsim/bluetooth/host/iso/cis/src/cis_central.c)
- [tests/bsim/bluetooth/host/iso/cis/src/cis_peripheral.c](tests/bsim/bluetooth/host/iso/cis/src/cis_peripheral.c)
- [tests/bsim/bluetooth/host/iso/common/iso_tx.c](tests/bsim/bluetooth/host/iso/common/iso_tx.c)
- [tests/bsim/bluetooth/host/iso/common/iso_tx.h](tests/bsim/bluetooth/host/iso/common/iso_tx.h)

</details>



## Purpose and Scope

This document describes the Bluetooth stack implementation in Zephyr RTOS, covering the Bluetooth Low Energy (BLE) host stack, Classic Bluetooth (BR/EDR) support, controller implementations, and HCI transport mechanisms. The stack is designed for modularity, allowing various combinations of hosts and controllers connected via standard or proprietary interfaces.

## Architecture Overview

The Zephyr Bluetooth stack follows a strictly layered architecture. The **Host Stack** implements high-level protocols (GAP, GATT, L2CAP, SMP), while the **Controller** manages the Link Layer and Physical Layer. Communication between them is standardized via the **Host Controller Interface (HCI)**.

### Bluetooth Stack Entity Mapping

The following diagram maps high-level Bluetooth concepts to their primary implementation files and data structures within the Zephyr codebase.

```mermaid
graph TB
    subgraph "Application Space"
        APP["Application"]
        BT_H["zephyr/bluetooth/bluetooth.h"]
    end

    subgraph "Host Stack (subsys/bluetooth/host/)"
        HCI_CORE["HCI Core<br/>hci_core.c<br/>struct bt_dev"]
        CONN_MGR["Connection Manager<br/>conn.c<br/>struct bt_conn"]
        L2CAP["L2CAP Layer<br/>l2cap.c<br/>struct bt_l2cap_chan"]
        GATT["GATT/ATT Layer<br/>gatt.c, att.c<br/>struct bt_gatt_attr"]
        ISO["ISO Layer<br/>iso.c<br/>struct bt_iso_chan"]
    end

    subgraph "HCI Transport (drivers/bluetooth/hci/)"
        HCI_DRV["HCI Driver Interface<br/>zephyr/drivers/bluetooth.h<br/>struct bt_hci_driver"]
        HCI_UART["H4 UART<br/>hci_h4.c"]
        HCI_BFLB["Bouffalo Lab<br/>hci_bflb.c"]
    end

    subgraph "Controller Space"
        CTLR["BLE Controller<br/>subsys/bluetooth/controller/"]
    end

    APP --> BT_H
    BT_H --> CONN_MGR
    CONN_MGR --> HCI_CORE
    L2CAP --> HCI_CORE
    GATT --> L2CAP
    ISO --> HCI_CORE
    HCI_CORE --> HCI_DRV
    HCI_DRV --> HCI_UART
    HCI_DRV --> HCI_BFLB
    HCI_UART --> CTLR
```

**Sources:** [subsys/bluetooth/host/hci_core.c:126-135](), [subsys/bluetooth/host/conn.c:110-113](), [include/zephyr/bluetooth/bluetooth.h:1-50](), [include/zephyr/bluetooth/conn.h:44-45]()

## Host Stack Components

### HCI Core and Device Management
The HCI Core acts as the central dispatcher for the host. It manages the `bt_dev` structure, which tracks the global state of the Bluetooth controller, including supported features, buffer counts, and identity addresses [subsys/bluetooth/host/hci_core.c:126-135]().

Key functions include:
- `bt_hci_cmd_send_sync()`: Sends an HCI command and blocks until a status/complete event is received [subsys/bluetooth/host/hci_core.c:153-155]().
- `rx_work_handler()`: Processes incoming HCI events and data packets from the controller [subsys/bluetooth/host/hci_core.c:117-122]().

### Connection Management
Connections are represented by `struct bt_conn`. The stack maintains pools for different connection types, such as ACL (for LE and Classic) and ISO (for Audio) [subsys/bluetooth/host/conn.c:110-113]().

- **ACL Connections**: Managed in `acl_conns` array [subsys/bluetooth/host/conn.c:110]().
- **ISO Connections**: Managed in `iso_conns` array [subsys/bluetooth/host/iso.c:77]().
- **Reference Counting**: Connections use reference counting (`bt_conn_ref()`, `bt_conn_unref()`) to manage lifecycle across multiple layers [subsys/bluetooth/host/conn.c:247-250]().

### L2CAP (Logical Link Control and Adaptation Protocol)
L2CAP provides data multiplexing and segmentation.
- **LE L2CAP**: Implemented in `subsys/bluetooth/host/l2cap.c`. It supports fixed channels (Signaling, ATT, SMP) and dynamic Credit-Based Flow Control channels [subsys/bluetooth/host/l2cap.c:53-68]().
- **Classic L2CAP**: Implemented in `subsys/bluetooth/host/classic/l2cap_br.c`. It handles BR/EDR specific features like Retransmission and Flow Control modes [subsys/bluetooth/host/classic/l2cap_br.c:133-137]().

### GATT and ATT
GATT (Generic Attribute Profile) defines the structure of data exchanged over a connection.
- **Service Registration**: Services are defined using the `BT_GATT_SERVICE_DEFINE` macro, which places attributes in a dedicated linker section [subsys/bluetooth/host/gatt.c:93-95]().
- **CCC Management**: Client Characteristic Configuration (CCC) descriptors are used for notifications/indications and are often persisted in flash [subsys/bluetooth/host/gatt.c:68-71]().

## Data Flow: Transmission and Reception

The stack uses `net_buf` for memory management. Different pools are allocated for HCI commands, ACL data, and ISO data to prevent resource exhaustion in one path from blocking another.

### TX Data Path (Host to Controller)
```mermaid
sequenceDiagram
    participant APP as Application
    participant L2CAP as L2CAP Layer
    participant CONN as Conn Manager
    participant HCI as HCI Core
    participant DRV as HCI Driver

    APP->>L2CAP: bt_l2cap_chan_send(buf)
    L2CAP->>CONN: bt_conn_send_cb(buf)
    CONN->>CONN: Segment if > MTU
    CONN->>HCI: bt_hci_send_acl(buf)
    HCI->>DRV: bt_hci_driver->send(buf)
```
**Sources:** [subsys/bluetooth/host/l2cap.c:173-186](), [subsys/bluetooth/host/conn.c:140-145](), [subsys/bluetooth/host/hci_core.c:1-100]()

## Controller Implementations

### Bouffalo Lab (BFLB) Integration
Zephyr supports the on-chip BLE controllers found in Bouffalo Lab SoCs (BL60x, BL70x). These drivers typically use precompiled binary blobs integrated via a HAL module [drivers/bluetooth/hci/Kconfig.bflb:21-23]().

**Configuration Variants:**
The BFLB controller supports multiple binary variants depending on the required roles (Master/Slave count) and features (Power Down Sleep - PDS) [drivers/bluetooth/hci/Kconfig.bflb:65-72]().
- `m0s1p`: Peripheral only, 1 connection, supports PDS [drivers/bluetooth/hci/Kconfig.bflb:80-83]().
- `m16s1`: All roles, 16 master + 1 slave connections, requires 16KB exchange memory [drivers/bluetooth/hci/Kconfig.bflb:104-109]().

## Classic Bluetooth (BR/EDR)

While LE is the primary focus, Zephyr maintains a robust Classic Bluetooth implementation for audio and legacy data.

### Supported Profiles and Protocols
- **AVRCP**: Audio/Video Remote Control Profile for media control [subsys/bluetooth/host/classic/avrcp.c:35-41]().
- **A2DP**: Advanced Audio Distribution Profile (via AVDTP) [subsys/bluetooth/host/classic/l2cap_br.c:29-30]().
- **HFP**: Hands-Free Profile for telephony [subsys/bluetooth/host/classic/hfp_hf.c:1-10]().
- **SDP**: Service Discovery Protocol for finding services on remote devices [subsys/bluetooth/host/classic/avrcp.c:150-160]().

## HCI Transport Layer

HCI packets are categorized into types as defined in `hci_types.h`:
- **0x01**: HCI Command [include/zephyr/bluetooth/hci_types.h:30]().
- **0x02**: HCI ACL Data [include/zephyr/bluetooth/hci_types.h:31]().
- **0x03**: HCI Synchronous (SCO) Data [include/zephyr/bluetooth/hci_types.h:32]().
- **0x04**: HCI Event [include/zephyr/bluetooth/hci_types.h:33]().
- **0x05**: HCI ISO Data [include/zephyr/bluetooth/hci_types.h:34]().

### HCI Driver Interface
Drivers must implement the `bt_hci_driver` struct, providing `open` and `send` callbacks. The host provides a `recv` callback to the driver during initialization [subsys/bluetooth/host/hci_core.c:32-35]().

## Bluetooth Shell
The stack includes a comprehensive shell module (`subsys/bluetooth/host/shell/bt.c`) for runtime debugging and testing. It allows developers to trigger scans, establish connections, and interact with GATT services via a command-line interface [subsys/bluetooth/host/shell/bt.c:1-5]().

| Command | Description |
|---------|-------------|
| `bt init` | Initialize the Bluetooth stack |
| `bt advertise on` | Start advertising |
| `bt scan on` | Start scanning for devices |
| `bt connect <addr>` | Connect to a remote device |

**Sources:** [subsys/bluetooth/host/shell/bt.c:235-255]()

## Sources
- [subsys/bluetooth/host/hci_core.c]()
- [subsys/bluetooth/host/conn.c]()
- [subsys/bluetooth/host/l2cap.c]()
- [subsys/bluetooth/host/gatt.c]()
- [subsys/bluetooth/host/iso.c]()
- [subsys/bluetooth/host/classic/l2cap_br.c]()
- [subsys/bluetooth/host/classic/avrcp.c]()
- [include/zephyr/bluetooth/hci_types.h]()
- [include/zephyr/bluetooth/conn.h]()
- [drivers/bluetooth/hci/Kconfig.bflb]()
- [subsys/bluetooth/host/shell/bt.c]()

---

# Page: Mbed TLS and PSA Crypto

# Mbed TLS and PSA Crypto

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [boards/nxp/lpcxpresso55s69/Kconfig.defconfig](boards/nxp/lpcxpresso55s69/Kconfig.defconfig)
- [include/zephyr/drivers/entropy.h](include/zephyr/drivers/entropy.h)
- [include/zephyr/net/net_stats.h](include/zephyr/net/net_stats.h)
- [include/zephyr/net/quic.h](include/zephyr/net/quic.h)
- [modules/hal_nordic/nrf_802154/radio/platform/nrf_802154_random_zephyr.c](modules/hal_nordic/nrf_802154/radio/platform/nrf_802154_random_zephyr.c)
- [modules/mbedtls/CMakeLists.txt](modules/mbedtls/CMakeLists.txt)
- [modules/mbedtls/Kconfig](modules/mbedtls/Kconfig)
- [modules/mbedtls/Kconfig.ciphersuites](modules/mbedtls/Kconfig.ciphersuites)
- [modules/mbedtls/Kconfig.deprecated](modules/mbedtls/Kconfig.deprecated)
- [modules/mbedtls/Kconfig.mbedtls](modules/mbedtls/Kconfig.mbedtls)
- [modules/mbedtls/Kconfig.tf-psa-crypto](modules/mbedtls/Kconfig.tf-psa-crypto)
- [modules/mbedtls/configs/config-mbedtls.h](modules/mbedtls/configs/config-mbedtls.h)
- [modules/mbedtls/configs/config-tf-psa-crypto.h](modules/mbedtls/configs/config-tf-psa-crypto.h)
- [modules/mbedtls/legacy_support.cmake](modules/mbedtls/legacy_support.cmake)
- [modules/mbedtls/zephyr_entropy.c](modules/mbedtls/zephyr_entropy.c)
- [modules/mbedtls/zephyr_init.c](modules/mbedtls/zephyr_init.c)
- [samples/boards/st/power_mgmt/suspend_to_ram/src/main.c](samples/boards/st/power_mgmt/suspend_to_ram/src/main.c)
- [samples/net/cloud/aws_iot_mqtt/prj.conf](samples/net/cloud/aws_iot_mqtt/prj.conf)
- [samples/net/cloud/mqtt_azure/prj.conf](samples/net/cloud/mqtt_azure/prj.conf)
- [samples/net/lwm2m_client/overlay-dtls-cert.conf](samples/net/lwm2m_client/overlay-dtls-cert.conf)
- [samples/net/mqtt_publisher/src/main.c](samples/net/mqtt_publisher/src/main.c)
- [samples/net/mqtt_publisher/src/test_certs.h](samples/net/mqtt_publisher/src/test_certs.h)
- [samples/net/secure_mqtt_sensor_actuator/prj.conf](samples/net/secure_mqtt_sensor_actuator/prj.conf)
- [samples/net/sockets/big_http_download/overlay-tls.conf](samples/net/sockets/big_http_download/overlay-tls.conf)
- [samples/subsys/mgmt/hawkbit/overlay-tls.conf](samples/subsys/mgmt/hawkbit/overlay-tls.conf)
- [samples/subsys/mgmt/mcumgr/smp_svr/udp-dtls.conf](samples/subsys/mgmt/mcumgr/smp_svr/udp-dtls.conf)
- [samples/tfm_integration/psa_crypto/prj.conf](samples/tfm_integration/psa_crypto/prj.conf)
- [soc/st/stm32/stm32wbax/hci_if/linklayer_plat_adapt.c](soc/st/stm32/stm32wbax/hci_if/linklayer_plat_adapt.c)
- [soc/st/stm32/stm32wbax/hci_if/sys_wireless_plat.c](soc/st/stm32/stm32wbax/hci_if/sys_wireless_plat.c)
- [subsys/bluetooth/controller/ll_sw/openisa/lll/lll.c](subsys/bluetooth/controller/ll_sw/openisa/lll/lll.c)
- [subsys/net/ip/Kconfig.stats](subsys/net/ip/Kconfig.stats)
- [subsys/net/ip/connection.c](subsys/net/ip/connection.c)
- [subsys/net/ip/net_stats.c](subsys/net/ip/net_stats.c)
- [subsys/net/ip/net_stats.h](subsys/net/ip/net_stats.h)
- [subsys/net/lib/quic/CMakeLists.txt](subsys/net/lib/quic/CMakeLists.txt)
- [subsys/net/lib/quic/Kconfig](subsys/net/lib/quic/Kconfig)
- [subsys/net/lib/quic/quic.c](subsys/net/lib/quic/quic.c)
- [subsys/net/lib/quic/quic_internal.h](subsys/net/lib/quic/quic_internal.h)
- [subsys/net/lib/quic/quic_packet.c](subsys/net/lib/quic/quic_packet.c)
- [subsys/net/lib/quic/quic_socket.c](subsys/net/lib/quic/quic_socket.c)
- [subsys/net/lib/quic/quic_stats.h](subsys/net/lib/quic/quic_stats.h)
- [subsys/net/lib/quic/quic_tls.c](subsys/net/lib/quic/quic_tls.c)
- [subsys/portability/posix/c_lib_ext/getentropy.c](subsys/portability/posix/c_lib_ext/getentropy.c)
- [subsys/random/random_entropy_device.c](subsys/random/random_entropy_device.c)
- [subsys/secure_storage/CMakeLists.txt](subsys/secure_storage/CMakeLists.txt)
- [subsys/secure_storage/include/internal/zephyr/secure_storage/its/common.h](subsys/secure_storage/include/internal/zephyr/secure_storage/its/common.h)
- [subsys/secure_storage/include/psa/internal_trusted_storage.h](subsys/secure_storage/include/psa/internal_trusted_storage.h)
- [subsys/secure_storage/src/its/transform/aead.c](subsys/secure_storage/src/its/transform/aead.c)
- [tests/bluetooth/host/crypto/CMakeLists.txt](tests/bluetooth/host/crypto/CMakeLists.txt)
- [tests/bluetooth/mesh/brg/CMakeLists.txt](tests/bluetooth/mesh/brg/CMakeLists.txt)
- [tests/bluetooth/mesh/delayable_msg/CMakeLists.txt](tests/bluetooth/mesh/delayable_msg/CMakeLists.txt)
- [tests/bluetooth/mesh/net/CMakeLists.txt](tests/bluetooth/mesh/net/CMakeLists.txt)
- [tests/bluetooth/mesh/rpl/CMakeLists.txt](tests/bluetooth/mesh/rpl/CMakeLists.txt)
- [tests/crypto/crypto_hash/prj_mtls_shim.conf](tests/crypto/crypto_hash/prj_mtls_shim.conf)
- [tests/net/lib/lwm2m/lwm2m_engine/CMakeLists.txt](tests/net/lib/lwm2m/lwm2m_engine/CMakeLists.txt)
- [tests/net/lib/quic/prj.conf](tests/net/lib/quic/prj.conf)
- [tests/net/lib/quic/src/main.c](tests/net/lib/quic/src/main.c)
- [tests/net/lib/quic/src/quic_helpers.c](tests/net/lib/quic/src/quic_helpers.c)
- [tests/net/lib/wifi_credentials_backend_psa/CMakeLists.txt](tests/net/lib/wifi_credentials_backend_psa/CMakeLists.txt)
- [tests/net/socket/tls/prj.conf](tests/net/socket/tls/prj.conf)
- [tests/net/socket/tls_configurations/prj.conf](tests/net/socket/tls_configurations/prj.conf)

</details>



## Purpose and Scope

This document describes the Mbed TLS cryptographic library integration and PSA Crypto API in Zephyr RTOS. It covers the configuration system, PSA Crypto architecture, cryptographic algorithm selection, and integration with networking components including WiFi (WPA supplicant), OpenThread, and TLS/QUIC sockets. The PSA Crypto API provides a modern, standardized cryptographic interface that can leverage hardware acceleration while maintaining portability.

## Mbed TLS and PSA Crypto Integration Architecture

Zephyr integrates Mbed TLS and the TF-PSA-Crypto module through the West meta-tool [modules/mbedtls/Kconfig:6-7](). The integration supports TLS/DTLS protocols for sockets and cryptographic primitives for WiFi security, OpenThread, and application-level encryption.

### High-Level Architecture

```mermaid
graph TB
    subgraph "Application & Protocol Layer"
        APP["Application Code"]
        SOCKET_API["BSD Socket API"]
        QUIC_STACK["QUIC Stack<br/>subsys/net/lib/quic"]
        WPA_SUPP["WPA Supplicant"]
    end
    
    subgraph "Zephyr Integration Layer"
        TLS_SOCK["tls.c<br/>Socket Integration"]
        TLS_CREDS["tls_credentials.c<br/>Credential Store"]
        ZEPHYR_INIT["zephyr_init.c<br/>Boot-time Init"]
        ZEPHYR_ENTROPY["zephyr_entropy.c<br/>Entropy Bridge"]
    end
    
    subgraph "Mbed TLS & PSA Crypto Core"
        MBEDTLS_SSL["mbedtls_ssl_*()<br/>TLS/DTLS Logic"]
        PSA_API["psa_*() API<br/>PSA Crypto Core"]
        PSA_DRIVERS["PSA Driver Interface"]
    end
    
    subgraph "Hardware/Backend"
        P256M["P-256m Driver<br/>Optimized SW"]
        HW_ACCEL["Platform HW Acceleration"]
        ENTROPY_DRV["Zephyr Entropy Driver"]
    end
    
    APP --> SOCKET_API
    SOCKET_API --> TLS_SOCK
    QUIC_STACK --> PSA_API
    WPA_SUPP --> PSA_API
    
    TLS_SOCK --> MBEDTLS_SSL
    TLS_SOCK --> TLS_CREDS
    MBEDTLS_SSL --> PSA_API
    
    PSA_API --> PSA_DRIVERS
    PSA_DRIVERS --> P256M
    PSA_DRIVERS --> HW_ACCEL
    
    ZEPHYR_INIT --> PSA_API
    ZEPHYR_ENTROPY --> ENTROPY_DRV
    PSA_API --> ZEPHYR_ENTROPY
```

**Key Integration Components:**

- **Boot Initialization**: `zephyr_init.c` handles automatic initialization of the Mbed TLS heap and PSA Crypto core during the system boot sequence if `CONFIG_MBEDTLS_INIT` is enabled [modules/mbedtls/Kconfig:161-167]().
- **Entropy Bridge**: `zephyr_entropy.c` connects Zephyr's hardware entropy drivers to the Mbed TLS/PSA entropy accumulator [modules/mbedtls/CMakeLists.txt:100-103]().
- **Credential Store**: `subsys/net/lib/tls_credentials` provides a unified repository for certificates and keys referenced by `sec_tag_t` [tests/net/lib/quic/src/main.c:17]().

Sources: [modules/mbedtls/CMakeLists.txt:99-115](), [modules/mbedtls/Kconfig:161-167](), [subsys/net/lib/quic/quic.c:33-44]()

## Configuration System

Zephyr uses a multi-layered configuration system to map Kconfig symbols to Mbed TLS and PSA Crypto macros.

### Configuration Header Mapping

| Component | Kconfig Symbol | Generated Header |
|-----------|----------------|------------------|
| Mbed TLS | `CONFIG_MBEDTLS_CONFIG_FILE` | `config-mbedtls.h` |
| PSA Crypto | `CONFIG_TF_PSA_CRYPTO_CONFIG_FILE` | `config-tf-psa-crypto.h` |
| User Overrides | `CONFIG_MBEDTLS_USER_CONFIG_FILE` | Included after default |

The build system defines these files via CMake and passes them as compiler definitions [modules/mbedtls/CMakeLists.txt:27-30]().

### PSA Crypto Algorithm Selection

PSA algorithms are selected using `PSA_WANT_*` symbols. The `config-tf-psa-crypto.h` file includes `config-psa.h`, which maps Kconfig selections to these macros [modules/mbedtls/configs/config-tf-psa-crypto.h:14-21]().

**Example Mapping for AES:**
- Kconfig: `PSA_WANT_KEY_TYPE_AES` [modules/mbedtls/Kconfig.tf-psa-crypto:53]()
- Result: `MBEDTLS_AES_C` and associated PSA key types are enabled.

Sources: [modules/mbedtls/CMakeLists.txt:7-30](), [modules/mbedtls/configs/config-tf-psa-crypto.h:1-21](), [modules/mbedtls/Kconfig.tf-psa-crypto:1-53]()

## QUIC and TLS 1.3 Integration

Zephyr's QUIC implementation relies heavily on PSA Crypto for its high-performance packet protection and TLS 1.3 handshake.

### QUIC Cryptographic Flow

```mermaid
graph TD
    subgraph "QUIC Packet Processing"
        RECV_PKT["quic_packet_decrypt()"]
        SEND_PKT["quic_packet_encrypt()"]
    end
    
    subgraph "PSA Crypto Operations"
        PSA_AEAD["psa_aead_decrypt/encrypt()"]
        PSA_HASH["psa_hash_update()"]
        PSA_KEY["psa_import_key()"]
    end
    
    subgraph "Transcript Management"
        TRANS_UPD["transcript_update()"]
        TRANS_HASH["transcript_hash_get()"]
    end
    
    RECV_PKT --> PSA_AEAD
    SEND_PKT --> PSA_AEAD
    
    TRANS_UPD --> PSA_HASH
    TRANS_HASH --> PSA_HASH
    
    PSA_AEAD --> PSA_KEY
```

**QUIC TLS Implementation Details:**
- **Transcript Hash**: The QUIC stack maintains a transcript of the handshake using `psa_hash_operation_t` [subsys/net/lib/quic/quic_tls.c:238-242]().
- **Peer Verification**: Peer certificates are parsed using `mbedtls_x509_crt_parse_der` and public keys are imported into PSA using `mbedtls_pk_import_into_psa` [subsys/net/lib/quic/quic_tls.c:145-193]().
- **Transport Parameters**: QUIC-specific TLS extensions are handled to exchange transport parameters [subsys/net/lib/quic/quic_tls.c:19]().

Sources: [subsys/net/lib/quic/quic_tls.c:129-213](), [subsys/net/lib/quic/quic_tls.c:224-267](), [subsys/net/lib/quic/quic_internal.h:160-176]()

## Cryptographic Primitives and Hardware Acceleration

### PSA Driver Interface
Zephyr supports the PSA Driver interface, allowing hardware accelerators to transparently replace software implementations.

- **P-256m Driver**: An optimized software implementation of the secp256r1 curve, enabled via `CONFIG_MBEDTLS_PSA_P256M_DRIVER_ENABLED` [modules/mbedtls/configs/config-tf-psa-crypto.h:149-151]().
- **Built-in Drivers**: Common algorithms like AES and SHA-256 can be accelerated by vendor-specific hardware through the `tfpsacrypto` library [modules/mbedtls/CMakeLists.txt:48-50]().

### Legacy Support and Migrations
Certain modules (like HostAP or MCUBoot) still require legacy Mbed TLS APIs. Zephyr provides a `legacy_support.cmake` to add back removed modules like DHM or DES when required [modules/mbedtls/legacy_support.cmake:28-40]().

**Legacy Modules Re-added for HostAP:**
- `dhm.c` (Diffie-Hellman)
- `des.c` (Data Encryption Standard)

Sources: [modules/mbedtls/CMakeLists.txt:93-97](), [modules/mbedtls/legacy_support.cmake:1-40](), [modules/mbedtls/configs/config-tf-psa-crypto.h:149-151]()

## Memory Management

Mbed TLS in Zephyr can be configured to use a global heap, which is critical for TLS handshakes involving large certificate chains.

- **Heap Initialization**: If `CONFIG_MBEDTLS_ENABLE_HEAP` is set, Zephyr initializes the heap automatically during device startup [modules/mbedtls/Kconfig:118-126]().
- **Heap Size**: Configured via `CONFIG_MBEDTLS_HEAP_SIZE`. Default values vary by application (e.g., 15KB for OpenThread, 512B for minimal crypto) [modules/mbedtls/Kconfig.tf-psa-crypto:130-142]().
- **Custom Section**: The heap can be placed in a custom memory region using `CONFIG_MBEDTLS_HEAP_CUSTOM_SECTION` [modules/mbedtls/Kconfig.tf-psa-crypto:144-150]().

Sources: [modules/mbedtls/Kconfig:118-126](), [modules/mbedtls/Kconfig.tf-psa-crypto:130-150]()

## Summary of Key Functions

| Function | File | Description |
|----------|------|-------------|
| `psa_crypto_init()` | `psa/crypto.h` | Initializes the PSA Crypto subsystem [subsys/net/lib/quic/quic.c:43]() |
| `mbedtls_pk_import_into_psa()` | `mbedtls/pk.h` | Bridges legacy PK contexts to PSA key IDs [subsys/net/lib/quic/quic_tls.c:193]() |
| `tls_credential_add()` | `zephyr/net/tls_credentials.h` | Registers security material in the global store [tests/net/lib/quic/src/main.c:249]() |
| `quic_tls_init()` | `quic_tls.c` | Initializes TLS context for a QUIC endpoint [subsys/net/lib/quic/quic_socket.c:119]() |

Sources: [subsys/net/lib/quic/quic.c:43](), [subsys/net/lib/quic/quic_tls.c:193](), [tests/net/lib/quic/src/main.c:249](), [subsys/net/lib/quic/quic_socket.c:119]()

---

# Page: Network Services and Protocols

# Network Services and Protocols

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [doc/services/connectivity/networking/api/http_server.rst](doc/services/connectivity/networking/api/http_server.rst)
- [include/zephyr/net/coap.h](include/zephyr/net/coap.h)
- [include/zephyr/net/coap_client.h](include/zephyr/net/coap_client.h)
- [include/zephyr/net/coap_client_tcp.h](include/zephyr/net/coap_client_tcp.h)
- [include/zephyr/net/dns_resolve.h](include/zephyr/net/dns_resolve.h)
- [include/zephyr/net/http/server.h](include/zephyr/net/http/server.h)
- [include/zephyr/net/http/service.h](include/zephyr/net/http/service.h)
- [include/zephyr/net/net_context.h](include/zephyr/net/net_context.h)
- [include/zephyr/net/net_event.h](include/zephyr/net/net_event.h)
- [include/zephyr/net/net_stats.h](include/zephyr/net/net_stats.h)
- [include/zephyr/net/quic.h](include/zephyr/net/quic.h)
- [include/zephyr/net/socket.h](include/zephyr/net/socket.h)
- [include/zephyr/net/wireguard.h](include/zephyr/net/wireguard.h)
- [include/zephyr/posix/sys/ioctl.h](include/zephyr/posix/sys/ioctl.h)
- [include/zephyr/sys/fdtable.h](include/zephyr/sys/fdtable.h)
- [samples/net/lwm2m_client/overlay-tickless.conf](samples/net/lwm2m_client/overlay-tickless.conf)
- [samples/net/mcp/mcp_server_hello_world/prj.conf](samples/net/mcp/mcp_server_hello_world/prj.conf)
- [samples/net/sockets/coap_server/src/observer.c](samples/net/sockets/coap_server/src/observer.c)
- [samples/net/sockets/http_server/overlay-dhcpv4.conf](samples/net/sockets/http_server/overlay-dhcpv4.conf)
- [samples/net/sockets/http_server/prj.conf](samples/net/sockets/http_server/prj.conf)
- [samples/net/ssh/prj.conf](samples/net/ssh/prj.conf)
- [subsys/net/ip/Kconfig.stats](subsys/net/ip/Kconfig.stats)
- [subsys/net/ip/connection.c](subsys/net/ip/connection.c)
- [subsys/net/ip/net_stats.c](subsys/net/ip/net_stats.c)
- [subsys/net/ip/net_stats.h](subsys/net/ip/net_stats.h)
- [subsys/net/ip/tcp_internal.h](subsys/net/ip/tcp_internal.h)
- [subsys/net/lib/coap/CMakeLists.txt](subsys/net/lib/coap/CMakeLists.txt)
- [subsys/net/lib/coap/Kconfig](subsys/net/lib/coap/Kconfig)
- [subsys/net/lib/coap/coap.c](subsys/net/lib/coap/coap.c)
- [subsys/net/lib/coap/coap_client.c](subsys/net/lib/coap/coap_client.c)
- [subsys/net/lib/coap/coap_client_tcp.c](subsys/net/lib/coap/coap_client_tcp.c)
- [subsys/net/lib/coap/coap_server.c](subsys/net/lib/coap/coap_server.c)
- [subsys/net/lib/dns/Kconfig](subsys/net/lib/dns/Kconfig)
- [subsys/net/lib/dns/dns_pack.c](subsys/net/lib/dns/dns_pack.c)
- [subsys/net/lib/dns/dns_pack.h](subsys/net/lib/dns/dns_pack.h)
- [subsys/net/lib/dns/resolve.c](subsys/net/lib/dns/resolve.c)
- [subsys/net/lib/http/CMakeLists.txt](subsys/net/lib/http/CMakeLists.txt)
- [subsys/net/lib/http/Kconfig](subsys/net/lib/http/Kconfig)
- [subsys/net/lib/http/headers/server_internal.h](subsys/net/lib/http/headers/server_internal.h)
- [subsys/net/lib/http/http_server_core.c](subsys/net/lib/http/http_server_core.c)
- [subsys/net/lib/http/http_server_http1.c](subsys/net/lib/http/http_server_http1.c)
- [subsys/net/lib/http/http_server_http2.c](subsys/net/lib/http/http_server_http2.c)
- [subsys/net/lib/http/http_server_http3.c](subsys/net/lib/http/http_server_http3.c)
- [subsys/net/lib/http/http_server_ws.c](subsys/net/lib/http/http_server_ws.c)
- [subsys/net/lib/lwm2m/Kconfig](subsys/net/lib/lwm2m/Kconfig)
- [subsys/net/lib/lwm2m/lwm2m_obj_firmware.c](subsys/net/lib/lwm2m/lwm2m_obj_firmware.c)
- [subsys/net/lib/ptp/Kconfig](subsys/net/lib/ptp/Kconfig)
- [subsys/net/lib/ptp/btca.c](subsys/net/lib/ptp/btca.c)
- [subsys/net/lib/ptp/clock.c](subsys/net/lib/ptp/clock.c)
- [subsys/net/lib/ptp/clock.h](subsys/net/lib/ptp/clock.h)
- [subsys/net/lib/ptp/msg.c](subsys/net/lib/ptp/msg.c)
- [subsys/net/lib/ptp/msg.h](subsys/net/lib/ptp/msg.h)
- [subsys/net/lib/ptp/port.c](subsys/net/lib/ptp/port.c)
- [subsys/net/lib/ptp/port.h](subsys/net/lib/ptp/port.h)
- [subsys/net/lib/ptp/ptp.c](subsys/net/lib/ptp/ptp.c)
- [subsys/net/lib/ptp/transport.c](subsys/net/lib/ptp/transport.c)
- [subsys/net/lib/quic/CMakeLists.txt](subsys/net/lib/quic/CMakeLists.txt)
- [subsys/net/lib/quic/Kconfig](subsys/net/lib/quic/Kconfig)
- [subsys/net/lib/quic/quic.c](subsys/net/lib/quic/quic.c)
- [subsys/net/lib/quic/quic_internal.h](subsys/net/lib/quic/quic_internal.h)
- [subsys/net/lib/quic/quic_packet.c](subsys/net/lib/quic/quic_packet.c)
- [subsys/net/lib/quic/quic_socket.c](subsys/net/lib/quic/quic_socket.c)
- [subsys/net/lib/quic/quic_stats.h](subsys/net/lib/quic/quic_stats.h)
- [subsys/net/lib/quic/quic_tls.c](subsys/net/lib/quic/quic_tls.c)
- [subsys/net/lib/sockets/Kconfig](subsys/net/lib/sockets/Kconfig)
- [subsys/net/lib/sockets/getaddrinfo.c](subsys/net/lib/sockets/getaddrinfo.c)
- [subsys/net/lib/sockets/sockets.c](subsys/net/lib/sockets/sockets.c)
- [subsys/net/lib/sockets/sockets_inet.c](subsys/net/lib/sockets/sockets_inet.c)
- [subsys/net/lib/sockets/sockets_tls.c](subsys/net/lib/sockets/sockets_tls.c)
- [subsys/net/lib/wireguard/CMakeLists.txt](subsys/net/lib/wireguard/CMakeLists.txt)
- [subsys/net/lib/wireguard/Kconfig](subsys/net/lib/wireguard/Kconfig)
- [subsys/net/lib/wireguard/crypto/LICENSE](subsys/net/lib/wireguard/crypto/LICENSE)
- [subsys/net/lib/wireguard/crypto/crypto.c](subsys/net/lib/wireguard/crypto/crypto.c)
- [subsys/net/lib/wireguard/crypto/crypto.h](subsys/net/lib/wireguard/crypto/crypto.h)
- [subsys/net/lib/wireguard/crypto/refc/blake2s-license.txt](subsys/net/lib/wireguard/crypto/refc/blake2s-license.txt)
- [subsys/net/lib/wireguard/crypto/refc/blake2s.c](subsys/net/lib/wireguard/crypto/refc/blake2s.c)
- [subsys/net/lib/wireguard/crypto/refc/blake2s.h](subsys/net/lib/wireguard/crypto/refc/blake2s.h)
- [subsys/net/lib/wireguard/crypto/refc/hchacha20.c](subsys/net/lib/wireguard/crypto/refc/hchacha20.c)
- [subsys/net/lib/wireguard/crypto/refc/hchacha20.h](subsys/net/lib/wireguard/crypto/refc/hchacha20.h)
- [subsys/net/lib/wireguard/ns_rtc.c](subsys/net/lib/wireguard/ns_rtc.c)
- [subsys/net/lib/wireguard/wg.c](subsys/net/lib/wireguard/wg.c)
- [subsys/net/lib/wireguard/wg_crypto.c](subsys/net/lib/wireguard/wg_crypto.c)
- [subsys/net/lib/wireguard/wg_internal.h](subsys/net/lib/wireguard/wg_internal.h)
- [subsys/net/lib/wireguard/wg_psa.c](subsys/net/lib/wireguard/wg_psa.c)
- [subsys/net/lib/wireguard/wg_stats.h](subsys/net/lib/wireguard/wg_stats.h)
- [tests/net/lib/coap/src/main.c](tests/net/lib/coap/src/main.c)
- [tests/net/lib/http_server/core/prj.conf](tests/net/lib/http_server/core/prj.conf)
- [tests/net/lib/http_server/crime/prj.conf](tests/net/lib/http_server/crime/prj.conf)
- [tests/net/lib/http_server/h3/CMakeLists.txt](tests/net/lib/http_server/h3/CMakeLists.txt)
- [tests/net/lib/http_server/h3/prj.conf](tests/net/lib/http_server/h3/prj.conf)
- [tests/net/lib/http_server/h3/sections-rom.ld](tests/net/lib/http_server/h3/sections-rom.ld)
- [tests/net/lib/http_server/h3/src/main.c](tests/net/lib/http_server/h3/src/main.c)
- [tests/net/lib/http_server/h3/testcase.yaml](tests/net/lib/http_server/h3/testcase.yaml)
- [tests/net/lib/http_server/tls/prj.conf](tests/net/lib/http_server/tls/prj.conf)
- [tests/net/lib/lwm2m/interop/prj.conf](tests/net/lib/lwm2m/interop/prj.conf)
- [tests/net/lib/quic/prj.conf](tests/net/lib/quic/prj.conf)
- [tests/net/lib/quic/src/main.c](tests/net/lib/quic/src/main.c)
- [tests/net/lib/quic/src/quic_helpers.c](tests/net/lib/quic/src/quic_helpers.c)
- [tests/net/lib/ssh/ssh_server/prj.conf](tests/net/lib/ssh/ssh_server/prj.conf)
- [tests/net/ptp/msg_parse/CMakeLists.txt](tests/net/ptp/msg_parse/CMakeLists.txt)
- [tests/net/ptp/msg_parse/prj.conf](tests/net/ptp/msg_parse/prj.conf)
- [tests/net/ptp/msg_parse/src/main.c](tests/net/ptp/msg_parse/src/main.c)

</details>



## Purpose and Scope

This document covers network application-layer services and protocol implementations in Zephyr that are not covered by the other networking subsections. These include:

- **DHCPv4 Server**: Dynamic host configuration for IPv4 networks.
- **DNS Resolution**: Domain name system client functionality and resolver caching.
- **HTTP Server**: HTTP/1.1, HTTP/2, and HTTP/3 (QUIC) server implementation.
- **QUIC Protocol**: Transport layer for HTTP/3 and secure UDP communication.
- **Firmware Update Services**: Hawkbit FOTA (Firmware-Over-The-Air) implementation.
- **Network MIDI 2.0**: Universal MIDI Packet transport over UDP.
- **Serial Network Protocols**: SLIP and PPP for serial line networking.

For IP stack fundamentals and BSD sockets, see [IP Stack and BSD Sockets](#7.1). For TLS/DTLS and cryptography, see [Mbed TLS and PSA Crypto](#7.5).

**Sources:** [subsys/net/lib/http/Kconfig:42-53](), [subsys/net/lib/quic/quic.c:1-18](), [subsys/net/lib/dns/resolve.c:1-16]()

---

## HTTP Server and QUIC

Zephyr provides a unified HTTP server capable of handling multiple protocol versions simultaneously.

### Architecture

The HTTP server uses the `zsock_pollfd` mechanism to monitor multiple listening and client sockets. It supports HTTP/1.x and HTTP/2 over TCP/TLS, and HTTP/3 over QUIC/UDP.

```mermaid
graph TB
    subgraph "HTTP Server Core [http_server_core.c]"
        CTX["http_server_ctx"]
        SVC["http_service_desc"]
        POLL["zsock_poll() Loop"]
    end

    subgraph "Transports"
        TCP["TCP/TLS (H1/H2)"]
        QUIC["QUIC/UDP (H3)"]
    end

    subgraph "QUIC Stack [quic.c]"
        QCTX["quic_context"]
        QEP["quic_endpoint"]
        QSTR["quic_stream"]
    end

    subgraph "Application Resources"
        STATIC["HTTP_RESOURCE_TYPE_STATIC"]
        DYNAMIC["HTTP_RESOURCE_TYPE_DYNAMIC"]
        WS["HTTP_RESOURCE_TYPE_WEBSOCKET"]
    end

    POLL --> TCP
    POLL --> QUIC
    QUIC --> QCTX
    QCTX --> QEP
    QEP --> QSTR
    
    TCP --> CTX
    QSTR --> CTX
    
    CTX --> SVC
    SVC --> STATIC
    SVC --> DYNAMIC
    SVC --> WS
```

**Sources:** [subsys/net/lib/http/http_server_core.c:50-61](), [subsys/net/lib/http/http_server_http3.c:1-25](), [subsys/net/lib/quic/quic.c:73-85]()

### QUIC Protocol Implementation

The QUIC implementation (`subsys/net/lib/quic`) provides a secure, multiplexed transport over UDP. It handles connection migration, loss detection, and integrated TLS 1.3 handshaking.

| Code Entity | Description | File |
|:---|:---|:---|
| `struct quic_context` | Represents a QUIC connection context. | [subsys/net/lib/quic/quic_internal.h:350-400]() |
| `struct quic_endpoint` | Manages the local/remote UDP address and underlying socket. | [subsys/net/lib/quic/quic_internal.h:250-300]() |
| `struct quic_stream` | An independent flow of data within a QUIC connection. | [subsys/net/lib/quic/quic_internal.h:450-500]() |
| `quic_svc_handler` | Main event dispatcher for QUIC socket services. | [subsys/net/lib/quic/quic.c:94-95]() |

**Sources:** [subsys/net/lib/quic/quic.c:73-95](), [subsys/net/lib/quic/quic_internal.h:1-200]()

### HTTP/3 and QPACK

HTTP/3 uses QUIC streams to transmit headers and data. Headers are compressed using QPACK, which is implemented in `subsys/net/lib/http/http_server_http3.c`.

**Key HTTP/3 Functions:**
- `setup_h3_socket()`: Initializes the QUIC listener for HTTP/3. [subsys/net/lib/http/http_server_core.c:193-210]()
- `http_hpack_huffman_decode()`: Decodes Huffman-encoded header fields. [subsys/net/lib/http/http_server_http3.c:31-32]()
- `qpack_static_table[]`: The static dictionary for QPACK header compression. [subsys/net/lib/http/http_server_http3.c:123-175]()

**Sources:** [subsys/net/lib/http/http_server_core.c:193-220](), [subsys/net/lib/http/http_server_http3.c:31-175]()

---

## DNS Resolution

The DNS resolver provides hostname-to-IP translation. It supports standard DNS (UDP port 53), mDNS (port 5353), and LLMNR (port 5355).

### DNS Resolver Data Flow

```mermaid
sequenceDiagram
    participant App as "Application"
    participant Res as "dns_resolve.c"
    participant Cache as "dns_cache.c"
    participant Net as "Network Interface"

    App->>Res: dns_get_addr_info(hostname)
    Res->>Cache: dns_cache_find(hostname)
    alt Cache Hit
        Cache-->>Res: IP Address
        Res-->>App: Result
    else Cache Miss
        Res->>Net: Send DNS Query (UDP)
        Net-->>Res: DNS Response
        Res->>Cache: dns_cache_add(hostname, IP, TTL)
        Res-->>App: Result
    end
```

**Sources:** [subsys/net/lib/dns/resolve.c:100-120](), [subsys/net/lib/dns/resolve.c:82-84]()

### DNS Configuration

- `CONFIG_DNS_RESOLVER_MAX_SERVERS`: Number of DNS servers to query. [subsys/net/lib/dns/resolve.c:40-41]()
- `CONFIG_DNS_RESOLVER_CACHE`: Enables the internal DNS result cache. [subsys/net/lib/dns/resolve.c:82-84]()
- `NET_SOCKET_SERVICE_SYNC_DEFINE_STATIC(resolve_svc, ...)`: Defines the socket service used for asynchronous DNS processing. [subsys/net/lib/dns/resolve.c:45-46]()

**Sources:** [subsys/net/lib/dns/resolve.c:40-84]()

---

## DHCPv4 Server

The DHCPv4 server provides dynamic IP allocation. It maintains an address pool and manages leases per network interface.

**Address Management:**
- `net_dhcpv4_server_start()`: Starts the server on a specific interface.
- `addr_pool[]`: Array of `dhcpv4_addr_slot` tracking `FREE`, `RESERVED`, and `ALLOCATED` states.

**Sources:** [subsys/net/lib/dhcpv4/dhcpv4_server.c:1-100](), [include/zephyr/net/dhcpv4_server.h:1-130]()

---

## Firmware Update Services (Hawkbit)

Hawkbit integration provides FOTA capabilities using a state machine (SMF) to handle the update lifecycle.

| State | Code Symbol | Role |
|:---|:---|:---|
| Initial | `S_HAWKBIT_START` | Validates boot image and confirms current version. |
| Polling | `S_HAWKBIT_PROBE` | Queries server for available updates. |
| Downloading | `S_HAWKBIT_DOWNLOAD` | Streams the update artifact to flash storage. |
| Reporting | `S_HAWKBIT_REPORT` | Sends feedback to the server on success/failure. |

**Sources:** [subsys/mgmt/hawkbit/hawkbit.c:85-177]()

---

## Network MIDI 2.0

Network MIDI 2.0 facilitates MIDI communication over UDP using Universal MIDI Packets (UMP).

**Core Components:**
- `netmidi2_ep`: Represents a MIDI endpoint. [include/zephyr/net/midi2.h:106-115]()
- `netmidi2_session`: Tracks active peer sessions and authentication state. [include/zephyr/net/midi2.h:136-150]()
- `netmidi2_dispatch_cmdpkt()`: Dispatches incoming MIDI command packets. [subsys/net/lib/midi2/netmidi2.c:538-550]()

**Sources:** [subsys/net/lib/midi2/netmidi2.c:1-132](), [include/zephyr/net/midi2.h:1-160]()

---

## Serial Network Protocols

### SLIP (Serial Line IP)
SLIP delimits IP packets over serial lines using special characters like `SLIP_END` (0xC0) and `SLIP_ESC` (0xDB).

### PPP (Point-to-Point Protocol)
PPP provides a more robust serial link with negotiation protocols:
- **LCP**: Link Control Protocol for establishing the link.
- **IPCP**: IP Control Protocol for configuring IPv4.
- **IPV6CP**: IPv6 Control Protocol for configuring IPv6.

**Sources:** [drivers/net/slip.c:1-90](), [drivers/net/ppp.c:1-122]()

---

# Page: Graphics and Display

# Graphics and Display

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CMakeLists.txt](CMakeLists.txt)
- [Kconfig.zephyr](Kconfig.zephyr)
- [boards/seeed/reterminal_e1002/Kconfig](boards/seeed/reterminal_e1002/Kconfig)
- [boards/seeed/reterminal_e1002/Kconfig.reterminal_e1002](boards/seeed/reterminal_e1002/Kconfig.reterminal_e1002)
- [boards/seeed/reterminal_e1002/Kconfig.sysbuild](boards/seeed/reterminal_e1002/Kconfig.sysbuild)
- [boards/seeed/reterminal_e1002/board.cmake](boards/seeed/reterminal_e1002/board.cmake)
- [boards/seeed/reterminal_e1002/board.yml](boards/seeed/reterminal_e1002/board.yml)
- [boards/seeed/reterminal_e1002/doc/img/reterminal_e1002.webp](boards/seeed/reterminal_e1002/doc/img/reterminal_e1002.webp)
- [boards/seeed/reterminal_e1002/doc/index.rst](boards/seeed/reterminal_e1002/doc/index.rst)
- [boards/seeed/reterminal_e1002/reterminal_e1002-pinctrl.dtsi](boards/seeed/reterminal_e1002/reterminal_e1002-pinctrl.dtsi)
- [boards/seeed/reterminal_e1002/reterminal_e1002_appcpu.dts](boards/seeed/reterminal_e1002/reterminal_e1002_appcpu.dts)
- [boards/seeed/reterminal_e1002/reterminal_e1002_appcpu.yaml](boards/seeed/reterminal_e1002/reterminal_e1002_appcpu.yaml)
- [boards/seeed/reterminal_e1002/reterminal_e1002_appcpu_defconfig](boards/seeed/reterminal_e1002/reterminal_e1002_appcpu_defconfig)
- [boards/seeed/reterminal_e1002/reterminal_e1002_procpu.dts](boards/seeed/reterminal_e1002/reterminal_e1002_procpu.dts)
- [boards/seeed/reterminal_e1002/reterminal_e1002_procpu.yaml](boards/seeed/reterminal_e1002/reterminal_e1002_procpu.yaml)
- [boards/solderedelectronics/inkplate_6color/inkplate_6color_procpu.dts](boards/solderedelectronics/inkplate_6color/inkplate_6color_procpu.dts)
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
- [doc/services/connectivity/networking/networking_with_multiple_instances.rst](doc/services/connectivity/networking/networking_with_multiple_instances.rst)
- [drivers/display/CMakeLists.txt](drivers/display/CMakeLists.txt)
- [drivers/display/Kconfig](drivers/display/Kconfig)
- [drivers/display/Kconfig.ac057tc1](drivers/display/Kconfig.ac057tc1)
- [drivers/display/Kconfig.ed2208_gca](drivers/display/Kconfig.ed2208_gca)
- [drivers/display/Kconfig.hx8353e](drivers/display/Kconfig.hx8353e)
- [drivers/display/Kconfig.it8951](drivers/display/Kconfig.it8951)
- [drivers/display/Kconfig.rpi_bcm2711_fb](drivers/display/Kconfig.rpi_bcm2711_fb)
- [drivers/display/display_ac057tc1.c](drivers/display/display_ac057tc1.c)
- [drivers/display/display_ed2208_gca.c](drivers/display/display_ed2208_gca.c)
- [drivers/display/display_hx8353e.c](drivers/display/display_hx8353e.c)
- [drivers/display/display_it8951.c](drivers/display/display_it8951.c)
- [drivers/display/display_rpi_bcm2711_fb.c](drivers/display/display_rpi_bcm2711_fb.c)
- [dts/bindings/display/eink,ac057tc1.yaml](dts/bindings/display/eink,ac057tc1.yaml)
- [dts/bindings/display/eink,ed2208-gca.yaml](dts/bindings/display/eink,ed2208-gca.yaml)
- [dts/bindings/display/himax,hx8353e.yaml](dts/bindings/display/himax,hx8353e.yaml)
- [dts/bindings/display/ite,it8951.yaml](dts/bindings/display/ite,it8951.yaml)
- [dts/bindings/display/panel/zephyr,panel-color-palette.yaml](dts/bindings/display/panel/zephyr,panel-color-palette.yaml)
- [dts/bindings/display/raspberrypi,bcm2711-framebuffer.yaml](dts/bindings/display/raspberrypi,bcm2711-framebuffer.yaml)
- [include/zephyr/arch/arm/cortex_a_r/scripts/linker.ld](include/zephyr/arch/arm/cortex_a_r/scripts/linker.ld)
- [include/zephyr/arch/arm/cortex_m/scripts/linker.ld](include/zephyr/arch/arm/cortex_m/scripts/linker.ld)
- [include/zephyr/arch/arm/mpu/arm_mpu_mem_cfg.h](include/zephyr/arch/arm/mpu/arm_mpu_mem_cfg.h)
- [include/zephyr/arch/arm64/scripts/linker.ld](include/zephyr/arch/arm64/scripts/linker.ld)
- [include/zephyr/arch/mips/linker.ld](include/zephyr/arch/mips/linker.ld)
- [include/zephyr/arch/openrisc/linker.ld](include/zephyr/arch/openrisc/linker.ld)
- [include/zephyr/arch/riscv/common/linker.ld](include/zephyr/arch/riscv/common/linker.ld)
- [include/zephyr/arch/rx/linker.ld](include/zephyr/arch/rx/linker.ld)
- [include/zephyr/arch/x86/memory.ld](include/zephyr/arch/x86/memory.ld)
- [include/zephyr/drivers/display.h](include/zephyr/drivers/display.h)
- [include/zephyr/drivers/display/ac057tc1.h](include/zephyr/drivers/display/ac057tc1.h)
- [include/zephyr/drivers/display/ed2208-gca.h](include/zephyr/drivers/display/ed2208-gca.h)
- [include/zephyr/dt-bindings/display/panel.h](include/zephyr/dt-bindings/display/panel.h)
- [include/zephyr/kernel/internal/mm.h](include/zephyr/kernel/internal/mm.h)
- [include/zephyr/linker/linker-tool-gcc.h](include/zephyr/linker/linker-tool-gcc.h)
- [include/zephyr/sys/byteorder.h](include/zephyr/sys/byteorder.h)
- [include/zephyr/toolchain/gcc.h](include/zephyr/toolchain/gcc.h)
- [misc/llext_edk/CMakeLists.txt](misc/llext_edk/CMakeLists.txt)
- [scripts/build/gen_offset_header.py](scripts/build/gen_offset_header.py)
- [scripts/schemas/build-schema.yml](scripts/schemas/build-schema.yml)
- [tests/drivers/build_all/display/app.overlay](tests/drivers/build_all/display/app.overlay)
- [tests/drivers/build_all/display/prj.conf](tests/drivers/build_all/display/prj.conf)
- [tests/kernel/common/testcase.yaml](tests/kernel/common/testcase.yaml)

</details>



This document covers the graphics and display subsystem in Zephyr RTOS, focusing on video capture interfaces and display driver infrastructure. For detailed information about the LVGL graphics library integration, see [LVGL Graphics Library](#8.1). For display output driver framework details, see [Display Driver Framework](#8.2).

The graphics and display subsystem provides:
- **Video Capture**: Hardware interfaces for capturing video frames from cameras and sensors.
- **Display Output**: Driver framework for controlling display panels and framebuffers [include/zephyr/drivers/display.h:18-29]().
- **Graphics Library Integration**: Support for LVGL and other graphics libraries via the `DISPLAY` menuconfig [drivers/display/Kconfig:6-11]().
- **Pixel Format Management**: Standardized definitions for RGB, ARGB, Mono, and Greyscale formats [include/zephyr/drivers/display.h:49-249]().

## Architecture Overview

```mermaid
graph TB
    subgraph "Application Layer"
        APP["Application Code"]
        LVGL["LVGL Graphics Library<br/>(see page 8.1)"]
    end
    
    subgraph "Video API Layer"
        VIDEO_API["Video Device API<br/>video_format<br/>video_buffer"]
        DISPLAY_API["Display API<br/>display_write<br/>display_get_capabilities"]
    end
    
    subgraph "STM32 Video Capture Drivers"
        DCMIPP["video_stm32_dcmipp<br/>3-pipe architecture"]
        DCMI["video_stm32_dcmi<br/>Single-pipe capture"]
    end
    
    subgraph "Display Drivers"
        DISPLAY_DRV["Display Drivers<br/>(see page 8.2)"]
        MIPI_DBI["MIPI DBI SPI/I80<br/>zephyr,mipi-dbi-spi"]
    end
    
    subgraph "Hardware Abstraction"
        HAL_STM32["STM32 HAL/LL"]
        DMA_ENGINE["DMA Controller"]
    end
    
    subgraph "Hardware"
        DCMIPP_HW["DCMIPP Peripheral"]
        DCMI_HW["DCMI Peripheral"]
        CAMERA["Camera Sensor"]
        PANEL["Display Panel<br/>(ILI9341, ST7789V, etc)"]
    end
    
    APP --> VIDEO_API
    APP --> DISPLAY_API
    LVGL --> DISPLAY_API
    
    VIDEO_API --> DCMIPP
    VIDEO_API --> DCMI
    DISPLAY_API --> DISPLAY_DRV
    
    DISPLAY_DRV --> MIPI_DBI
    DCMIPP --> HAL_STM32
    DCMI --> HAL_STM32
    
    HAL_STM32 --> DMA_ENGINE
    
    HAL_STM32 --> DCMIPP_HW
    HAL_STM32 --> DCMI_HW
    
    DCMIPP_HW --> CAMERA
    DCMI_HW --> CAMERA
    MIPI_DBI --> PANEL
```

Sources: [include/zephyr/drivers/display.h:18-35](), [drivers/display/CMakeLists.txt:1-75](), [tests/drivers/build_all/display/app.overlay:38-45]()

## Display Driver Infrastructure

The display subsystem is enabled via `CONFIG_DISPLAY=y` [drivers/display/Kconfig:6-7](). Drivers are registered using the standard Zephyr device model and initialized at a configurable priority, defaulting to `85` [drivers/display/Kconfig:13-15]().

### Pixel Format Definitions

Zephyr defines a wide range of pixel formats used across both display and video subsystems. These are shared between C code and Devicetree via specific headers [include/zephyr/dt-bindings/display/panel.h:13-15]().

| Format Identifier | Bits Per Pixel | Description | Code Entity |
|-------------------|----------------|-------------|-------------|
| `RGB_888` | 24 | 8 bits per component | `PIXEL_FORMAT_RGB_888` |
| `RGB_565` | 16 | 5 red, 6 green, 5 blue | `PIXEL_FORMAT_RGB_565` |
| `MONO01` | 1 | 0=Black, 1=White | `PIXEL_FORMAT_MONO01` |
| `ARGB_8888` | 32 | 8 bits per component + Alpha | `PIXEL_FORMAT_ARGB_8888` |
| `I_4` | 4 | Packed indexed color | `PIXEL_FORMAT_I_4` |

Sources: [include/zephyr/drivers/display.h:49-249](), [include/zephyr/dt-bindings/display/panel.h:30-44]()

### Display Interface Mapping

The system maps Devicetree nodes to specific driver implementations via `compatible` strings. For example, the `zephyr,mipi-dbi-spi` compatible allows driving panels over SPI using the MIPI Display Bus Interface protocol [tests/drivers/build_all/display/app.overlay:38-40]().

```mermaid
graph LR
    subgraph "Devicetree Entity"
        DT_NODE["ili9342c@0<br/>compatible = 'ilitek,ili9342c'"]
        DBI_NODE["test_mipi_dbi<br/>compatible = 'zephyr,mipi-dbi-spi'"]
    end

    subgraph "Code Entity Space"
        DRV_ILI["display_ili9xxx.c<br/>DEVICE_DT_INST_DEFINE"]
        DRV_DBI["mipi_dbi_spi.c<br/>MIPI_DBI_SPI_DEFINE"]
    end

    DT_NODE -- "child of" --> DBI_NODE
    DT_NODE -- "binds to" --> DRV_ILI
    DBI_NODE -- "binds to" --> DRV_DBI
```

Sources: [tests/drivers/build_all/display/app.overlay:38-54](), [drivers/display/CMakeLists.txt:32-35]()

## Hardware Abstraction and Integration

### MIPI DBI and Controller Drivers
Many modern small-form-factor displays use the MIPI DBI interface. Zephyr provides a layer to abstract the transport (SPI, parallel) from the controller commands (e.g., Sitronix ST7789V, Ilitek ILI9341) [tests/drivers/build_all/display/app.overlay:46-109]().

### Color Palettes
For low-power or e-ink displays, Zephyr supports color palettes defined in Devicetree using the `zephyr,panel-color-palette` compatible [boards/seeed/reterminal_e1002/reterminal_e1002_procpu.dts:121-123](). This allows mapping ARGB8888 values to hardware-specific color indices [boards/seeed/reterminal_e1002/reterminal_e1002_procpu.dts:124-130]().

### Build System Integration
Display drivers are conditionally compiled based on Kconfig symbols. The `drivers/display/CMakeLists.txt` file uses `zephyr_library_sources_ifdef` to include specific driver files like `display_ssd1306.c` or `display_st7789v.c` [drivers/display/CMakeLists.txt:55-69]().

Sources: [drivers/display/CMakeLists.txt:11-73](), [drivers/display/Kconfig:38-94](), [include/zephyr/dt-bindings/display/panel.h:56-64]()

## Sub-Topic Overview

### LVGL Graphics Library
Zephyr provides a deep integration with the LVGL library, including a dedicated OSAL that maps LVGL's internal tasks to Zephyr threads and semaphores. It supports various input devices (touchscreens, encoders) through the Zephyr input subsystem.
For details, see [LVGL Graphics Library](#8.1).

### Display Driver Framework
This framework defines the `struct display_driver_api`, which includes mandatory callbacks like `write` for sending pixel data and `get_capabilities` for retrieving screen resolution and supported pixel formats [include/zephyr/drivers/display.h:18-29]().
For details, see [Display Driver Framework](#8.2).

Sources: [include/zephyr/drivers/display.h:1-40](), [drivers/display/Kconfig:1-11]()

---

# Page: LVGL Graphics Library

# LVGL Graphics Library

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CMakeLists.txt](CMakeLists.txt)
- [Kconfig.zephyr](Kconfig.zephyr)
- [boards/seeed/reterminal_e1002/Kconfig](boards/seeed/reterminal_e1002/Kconfig)
- [boards/seeed/reterminal_e1002/Kconfig.reterminal_e1002](boards/seeed/reterminal_e1002/Kconfig.reterminal_e1002)
- [boards/seeed/reterminal_e1002/Kconfig.sysbuild](boards/seeed/reterminal_e1002/Kconfig.sysbuild)
- [boards/seeed/reterminal_e1002/board.cmake](boards/seeed/reterminal_e1002/board.cmake)
- [boards/seeed/reterminal_e1002/board.yml](boards/seeed/reterminal_e1002/board.yml)
- [boards/seeed/reterminal_e1002/doc/img/reterminal_e1002.webp](boards/seeed/reterminal_e1002/doc/img/reterminal_e1002.webp)
- [boards/seeed/reterminal_e1002/doc/index.rst](boards/seeed/reterminal_e1002/doc/index.rst)
- [boards/seeed/reterminal_e1002/reterminal_e1002-pinctrl.dtsi](boards/seeed/reterminal_e1002/reterminal_e1002-pinctrl.dtsi)
- [boards/seeed/reterminal_e1002/reterminal_e1002_appcpu.dts](boards/seeed/reterminal_e1002/reterminal_e1002_appcpu.dts)
- [boards/seeed/reterminal_e1002/reterminal_e1002_appcpu.yaml](boards/seeed/reterminal_e1002/reterminal_e1002_appcpu.yaml)
- [boards/seeed/reterminal_e1002/reterminal_e1002_appcpu_defconfig](boards/seeed/reterminal_e1002/reterminal_e1002_appcpu_defconfig)
- [boards/seeed/reterminal_e1002/reterminal_e1002_procpu.dts](boards/seeed/reterminal_e1002/reterminal_e1002_procpu.dts)
- [boards/seeed/reterminal_e1002/reterminal_e1002_procpu.yaml](boards/seeed/reterminal_e1002/reterminal_e1002_procpu.yaml)
- [boards/solderedelectronics/inkplate_6color/inkplate_6color_procpu.dts](boards/solderedelectronics/inkplate_6color/inkplate_6color_procpu.dts)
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
- [doc/services/connectivity/networking/networking_with_multiple_instances.rst](doc/services/connectivity/networking/networking_with_multiple_instances.rst)
- [drivers/display/CMakeLists.txt](drivers/display/CMakeLists.txt)
- [drivers/display/Kconfig](drivers/display/Kconfig)
- [drivers/display/Kconfig.ac057tc1](drivers/display/Kconfig.ac057tc1)
- [drivers/display/Kconfig.ed2208_gca](drivers/display/Kconfig.ed2208_gca)
- [drivers/display/Kconfig.hx8353e](drivers/display/Kconfig.hx8353e)
- [drivers/display/Kconfig.it8951](drivers/display/Kconfig.it8951)
- [drivers/display/Kconfig.rpi_bcm2711_fb](drivers/display/Kconfig.rpi_bcm2711_fb)
- [drivers/display/display_ac057tc1.c](drivers/display/display_ac057tc1.c)
- [drivers/display/display_ed2208_gca.c](drivers/display/display_ed2208_gca.c)
- [drivers/display/display_hx8353e.c](drivers/display/display_hx8353e.c)
- [drivers/display/display_it8951.c](drivers/display/display_it8951.c)
- [drivers/display/display_rpi_bcm2711_fb.c](drivers/display/display_rpi_bcm2711_fb.c)
- [dts/bindings/display/eink,ac057tc1.yaml](dts/bindings/display/eink,ac057tc1.yaml)
- [dts/bindings/display/eink,ed2208-gca.yaml](dts/bindings/display/eink,ed2208-gca.yaml)
- [dts/bindings/display/himax,hx8353e.yaml](dts/bindings/display/himax,hx8353e.yaml)
- [dts/bindings/display/ite,it8951.yaml](dts/bindings/display/ite,it8951.yaml)
- [dts/bindings/display/panel/zephyr,panel-color-palette.yaml](dts/bindings/display/panel/zephyr,panel-color-palette.yaml)
- [dts/bindings/display/raspberrypi,bcm2711-framebuffer.yaml](dts/bindings/display/raspberrypi,bcm2711-framebuffer.yaml)
- [include/zephyr/arch/arm/cortex_a_r/scripts/linker.ld](include/zephyr/arch/arm/cortex_a_r/scripts/linker.ld)
- [include/zephyr/arch/arm/cortex_m/scripts/linker.ld](include/zephyr/arch/arm/cortex_m/scripts/linker.ld)
- [include/zephyr/arch/arm/mpu/arm_mpu_mem_cfg.h](include/zephyr/arch/arm/mpu/arm_mpu_mem_cfg.h)
- [include/zephyr/arch/arm64/scripts/linker.ld](include/zephyr/arch/arm64/scripts/linker.ld)
- [include/zephyr/arch/mips/linker.ld](include/zephyr/arch/mips/linker.ld)
- [include/zephyr/arch/openrisc/linker.ld](include/zephyr/arch/openrisc/linker.ld)
- [include/zephyr/arch/riscv/common/linker.ld](include/zephyr/arch/riscv/common/linker.ld)
- [include/zephyr/arch/rx/linker.ld](include/zephyr/arch/rx/linker.ld)
- [include/zephyr/arch/x86/memory.ld](include/zephyr/arch/x86/memory.ld)
- [include/zephyr/drivers/display.h](include/zephyr/drivers/display.h)
- [include/zephyr/drivers/display/ac057tc1.h](include/zephyr/drivers/display/ac057tc1.h)
- [include/zephyr/drivers/display/ed2208-gca.h](include/zephyr/drivers/display/ed2208-gca.h)
- [include/zephyr/dt-bindings/display/panel.h](include/zephyr/dt-bindings/display/panel.h)
- [include/zephyr/kernel/internal/mm.h](include/zephyr/kernel/internal/mm.h)
- [include/zephyr/linker/linker-tool-gcc.h](include/zephyr/linker/linker-tool-gcc.h)
- [include/zephyr/sys/byteorder.h](include/zephyr/sys/byteorder.h)
- [include/zephyr/toolchain/gcc.h](include/zephyr/toolchain/gcc.h)
- [misc/llext_edk/CMakeLists.txt](misc/llext_edk/CMakeLists.txt)
- [scripts/build/gen_offset_header.py](scripts/build/gen_offset_header.py)
- [scripts/schemas/build-schema.yml](scripts/schemas/build-schema.yml)
- [tests/drivers/build_all/display/app.overlay](tests/drivers/build_all/display/app.overlay)
- [tests/drivers/build_all/display/prj.conf](tests/drivers/build_all/display/prj.conf)
- [tests/kernel/common/testcase.yaml](tests/kernel/common/testcase.yaml)

</details>



## Purpose and Scope

This document describes the integration of the LVGL (Light and Versatile Graphics Library) into Zephyr RTOS. It covers the Operating System Abstraction Layer (OSAL) implementation, display and input device frameworks, hardware acceleration backends, and build system configuration. For information about display driver APIs and frame buffer management, see **8.2 Display Driver Framework**.

LVGL is an external module managed through the West manifest system and provides a feature-rich embedded GUI framework with support for widgets, animations, themes, and hardware-accelerated rendering on resource-constrained devices.

**Sources:** [Kconfig.zephyr:42-42](), [drivers/display/Kconfig:6-9]()

## Module Integration and Directory Structure

LVGL is integrated as a West-managed external module. The module resides at `modules/lib/gui/lvgl` and is integrated into the Zephyr build system via the `modules/lvgl/` directory which contains the glue code, OSAL, and driver abstractions.

```mermaid
graph TB
    subgraph "West Manifest"
        WEST_YML["west.yml<br/>Module Definition"]
    end
    
    subgraph "LVGL Module Location"
        LVGL_DIR["modules/lib/gui/lvgl<br/>LVGL Core Sources"]
        LVGL_SRC["src/<br/>Core Library"]
        LVGL_DEMOS["demos/<br/>Demo Applications"]
    end
    
    subgraph "Zephyr Integration Layer"
        CMAKE["modules/lvgl/CMakeLists.txt<br/>Build Configuration"]
        OSAL["lvgl_zephyr_osal.c<br/>OS Abstraction Layer"]
        DISPLAY["lvgl_display*.c<br/>Display Drivers"]
        INPUT["input/<br/>Input Device Abstraction"]
        FS["lvgl_fs.c<br/>Filesystem Integration"]
        MEM["lvgl_mem.c<br/>Memory Pool"]
        SHELL["lvgl_shell.c<br/>Shell Commands"]
    end
    
    WEST_YML --> LVGL_DIR
    LVGL_DIR --> LVGL_SRC
    LVGL_DIR --> LVGL_DEMOS
    CMAKE --> LVGL_SRC
    CMAKE --> OSAL
    CMAKE --> DISPLAY
    CMAKE --> INPUT
    CMAKE --> FS
    CMAKE --> MEM
    CMAKE --> SHELL
```

**Sources:** [Kconfig.zephyr:40-44](), [CMakeLists.txt:119-122]()

## Build System Configuration

The LVGL library is conditionally compiled when `CONFIG_LVGL` is enabled. The build system uses CMake to include the upstream LVGL repository plus Zephyr-specific integration sources.

### Core Build Configuration

```mermaid
graph LR
    subgraph "CMake Logic"
        ZEPHYR_INTERFACE["zephyr_interface<br/>Compiler/Linker Flags"]
        LVGL_LIB["zephyr_library_named(lvgl)"]
    end
    
    subgraph "Compile Definitions"
        LV_CONF_SIMPLE["LV_CONF_INCLUDE_SIMPLE=1"]
        LV_CONF_PATH["LV_CONF_PATH=lv_conf.h"]
    end
    
    subgraph "Include Directories"
        ZEPHYR_INC["zephyr_include_directories(include)"]
        GEN_INC["zephyr_include_directories(include/generated)"]
    end
    
    LVGL_LIB --> ZEPHYR_INTERFACE
    LV_CONF_SIMPLE --> ZEPHYR_INTERFACE
    LV_CONF_PATH --> ZEPHYR_INTERFACE
    ZEPHYR_INC --> ZEPHYR_INTERFACE
    GEN_INC --> ZEPHYR_INTERFACE
```

**Sources:** [CMakeLists.txt:112-123](), [cmake/modules/extensions.cmake:105-109](), [cmake/modules/extensions.cmake:111-127]()

## Display Driver Integration

Zephyr provides a unified display driver framework that LVGL utilizes. Each display device is defined in the Devicetree and managed via the `struct device` and `display_driver_api`.

### Display Driver Architecture

```mermaid
graph TB
    subgraph "LVGL Display Abstraction"
        LV_DISP["lv_display_t<br/>LVGL Display Object"]
        FLUSH_CB["flush_cb<br/>Rendered Buffer Callback"]
    end
    
    subgraph "Zephyr Display Subsystem"
        Z_DEV["struct device *display_dev"]
        Z_API["struct display_driver_api"]
        WRITE_FUNC["api->write()<br/>Hardware Update"]
    end
    
    subgraph "Devicetree Hardware"
        DT_CHOSEN["chosen { zephyr,display = ... }"]
        DT_NODE["Display Controller Node<br/>(e.g., ilitek,ili9342c)"]
    end
    
    FLUSH_CB --> Z_DEV
    Z_DEV --> Z_API
    Z_API --> WRITE_FUNC
    DT_CHOSEN --> Z_DEV
    DT_NODE --> Z_DEV
```

**Sources:** [include/zephyr/drivers/display.h:31-35](), [include/zephyr/drivers/display.h:400-410](), [boards/seeed/reterminal_e1002/reterminal_e1002_procpu.dts:31-31]()

### Pixel Format Support
LVGL supports various pixel formats which must match the hardware configuration defined in the Devicetree and the Zephyr display driver.

| Pixel Format | Devicetree Identifier | Bits Per Pixel |
| :--- | :--- | :--- |
| `PIXEL_FORMAT_RGB_888` | `PANEL_PIXEL_FORMAT_RGB_888` | 24 |
| `PIXEL_FORMAT_RGB_565` | `PANEL_PIXEL_FORMAT_RGB_565` | 16 |
| `PIXEL_FORMAT_ARGB_8888` | `PANEL_PIXEL_FORMAT_ARGB_8888` | 32 |
| `PIXEL_FORMAT_MONO01` | `PANEL_PIXEL_FORMAT_MONO01` | 1 |

**Sources:** [include/zephyr/drivers/display.h:49-249](), [include/zephyr/dt-bindings/display/panel.h:30-44]()

## Zephyr OSAL Implementation

LVGL requires an Operating System Abstraction Layer to interface with Zephyr's kernel primitives.

### Synchronization and Threading
LVGL integration uses Zephyr kernel objects for thread safety and task scheduling.

- **Mutexes:** LVGL's internal protection is mapped to Zephyr `struct k_mutex`.
- **Threads:** LVGL task handler typically runs in a dedicated Zephyr thread, prioritized relative to other system tasks.
- **Timing:** LVGL tick increments are derived from the Zephyr system clock or a dedicated hardware timer.

**Sources:** [include/zephyr/drivers/display.h:425-430](), [Kconfig.zephyr:49-52]()

## Hardware Acceleration

Zephyr supports offloading LVGL drawing operations to hardware accelerators like NXP PXP, STM32 DMA2D (Chrom-ART), or Renesas Dave2D.

### Acceleration Data Flow
When hardware acceleration is enabled, LVGL bypasses the software renderer for supported operations (e.g., fills, blits, alpha blending).

```mermaid
graph LR
    subgraph "LVGL Engine"
        DRAW_REQ["Draw Request<br/>(Fill/Blit)"]
    end
    
    subgraph "Acceleration Logic"
        CHECK_HW["Is HW Acceleration<br/>Available?"]
        SW_FALLBACK["Software Renderer<br/>(CPU)"]
    end
    
    subgraph "Hardware Drivers"
        DMA2D["STM32 DMA2D"]
        PXP["NXP PXP"]
        LCDIF["MCUX LCDIF"]
    end
    
    DRAW_REQ --> CHECK_HW
    CHECK_HW -->|No| SW_FALLBACK
    CHECK_HW -->|Yes| DMA2D
    CHECK_HW -->|Yes| PXP
    DMA2D --> LCDIF
```

**Sources:** [drivers/display/Kconfig:57-60](), [drivers/display/CMakeLists.txt:15-18]()

## Input Device Abstraction

Input devices (touchscreens, buttons, encoders) are integrated into LVGL via Zephyr's `input` subsystem.

- **Pointers:** Touchscreens use absolute coordinates mapped to LVGL's pointer input type.
- **Keypads/Buttons:** Physical keys are mapped to LVGL's group navigation.
- **Encoders:** Rotary encoders increment/decrement LVGL focus or values.

**Sources:** [boards/seeed/reterminal_e1002/reterminal_e1002_procpu.dts:68-88](), [tests/drivers/build_all/display/app.overlay:23-29]()

## Configuration and Initialization

LVGL is initialized after the display hardware is ready. The initialization priority is governed by `CONFIG_DISPLAY_INIT_PRIORITY`.

| Kconfig Symbol | Default | Description |
| :--- | :--- | :--- |
| `CONFIG_LVGL` | `n` | Enable LVGL Graphics Library |
| `CONFIG_DISPLAY` | `n` | Enable Display Controller Drivers |
| `CONFIG_DISPLAY_INIT_PRIORITY` | `85` | Initialization priority for display devices |
| `CONFIG_DISPLAY_COLOR_PALETTE` | `n` | Support for indexed color palettes |

**Sources:** [drivers/display/Kconfig:6-15](), [drivers/display/Kconfig:19-22]()

### Devicetree Example (NXP/E-Ink)
Example of a display node using the `mipi-dbi-spi` abstraction which LVGL eventually targets.

```dts
mipi_dbi: mipi_dbi {
    compatible = "zephyr,mipi-dbi-spi";
    spi-dev = <&spi2>;
    dc-gpios = <&gpio0 11 GPIO_ACTIVE_HIGH>;
    
    epd_ed2208_gca: ed2208_gca@1 {
        compatible = "eink,ed2208-gca";
        reg = <1>;
        width = <800>;
        height = <480>;
    };
};
```

**Sources:** [boards/seeed/reterminal_e1002/reterminal_e1002_procpu.dts:104-118]()

---

# Page: Display Driver Framework

# Display Driver Framework

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [boards/seeed/reterminal_e1002/Kconfig](boards/seeed/reterminal_e1002/Kconfig)
- [boards/seeed/reterminal_e1002/Kconfig.reterminal_e1002](boards/seeed/reterminal_e1002/Kconfig.reterminal_e1002)
- [boards/seeed/reterminal_e1002/Kconfig.sysbuild](boards/seeed/reterminal_e1002/Kconfig.sysbuild)
- [boards/seeed/reterminal_e1002/board.cmake](boards/seeed/reterminal_e1002/board.cmake)
- [boards/seeed/reterminal_e1002/board.yml](boards/seeed/reterminal_e1002/board.yml)
- [boards/seeed/reterminal_e1002/doc/img/reterminal_e1002.webp](boards/seeed/reterminal_e1002/doc/img/reterminal_e1002.webp)
- [boards/seeed/reterminal_e1002/doc/index.rst](boards/seeed/reterminal_e1002/doc/index.rst)
- [boards/seeed/reterminal_e1002/reterminal_e1002-pinctrl.dtsi](boards/seeed/reterminal_e1002/reterminal_e1002-pinctrl.dtsi)
- [boards/seeed/reterminal_e1002/reterminal_e1002_appcpu.dts](boards/seeed/reterminal_e1002/reterminal_e1002_appcpu.dts)
- [boards/seeed/reterminal_e1002/reterminal_e1002_appcpu.yaml](boards/seeed/reterminal_e1002/reterminal_e1002_appcpu.yaml)
- [boards/seeed/reterminal_e1002/reterminal_e1002_appcpu_defconfig](boards/seeed/reterminal_e1002/reterminal_e1002_appcpu_defconfig)
- [boards/seeed/reterminal_e1002/reterminal_e1002_procpu.dts](boards/seeed/reterminal_e1002/reterminal_e1002_procpu.dts)
- [boards/seeed/reterminal_e1002/reterminal_e1002_procpu.yaml](boards/seeed/reterminal_e1002/reterminal_e1002_procpu.yaml)
- [boards/solderedelectronics/inkplate_6color/inkplate_6color_procpu.dts](boards/solderedelectronics/inkplate_6color/inkplate_6color_procpu.dts)
- [drivers/display/CMakeLists.txt](drivers/display/CMakeLists.txt)
- [drivers/display/Kconfig](drivers/display/Kconfig)
- [drivers/display/Kconfig.ac057tc1](drivers/display/Kconfig.ac057tc1)
- [drivers/display/Kconfig.ed2208_gca](drivers/display/Kconfig.ed2208_gca)
- [drivers/display/Kconfig.hx8353e](drivers/display/Kconfig.hx8353e)
- [drivers/display/Kconfig.it8951](drivers/display/Kconfig.it8951)
- [drivers/display/Kconfig.rpi_bcm2711_fb](drivers/display/Kconfig.rpi_bcm2711_fb)
- [drivers/display/display_ac057tc1.c](drivers/display/display_ac057tc1.c)
- [drivers/display/display_ed2208_gca.c](drivers/display/display_ed2208_gca.c)
- [drivers/display/display_hx8353e.c](drivers/display/display_hx8353e.c)
- [drivers/display/display_it8951.c](drivers/display/display_it8951.c)
- [drivers/display/display_rpi_bcm2711_fb.c](drivers/display/display_rpi_bcm2711_fb.c)
- [dts/bindings/display/eink,ac057tc1.yaml](dts/bindings/display/eink,ac057tc1.yaml)
- [dts/bindings/display/eink,ed2208-gca.yaml](dts/bindings/display/eink,ed2208-gca.yaml)
- [dts/bindings/display/himax,hx8353e.yaml](dts/bindings/display/himax,hx8353e.yaml)
- [dts/bindings/display/ite,it8951.yaml](dts/bindings/display/ite,it8951.yaml)
- [dts/bindings/display/panel/zephyr,panel-color-palette.yaml](dts/bindings/display/panel/zephyr,panel-color-palette.yaml)
- [dts/bindings/display/raspberrypi,bcm2711-framebuffer.yaml](dts/bindings/display/raspberrypi,bcm2711-framebuffer.yaml)
- [include/zephyr/drivers/display.h](include/zephyr/drivers/display.h)
- [include/zephyr/drivers/display/ac057tc1.h](include/zephyr/drivers/display/ac057tc1.h)
- [include/zephyr/drivers/display/ed2208-gca.h](include/zephyr/drivers/display/ed2208-gca.h)
- [include/zephyr/dt-bindings/display/panel.h](include/zephyr/dt-bindings/display/panel.h)
- [tests/drivers/build_all/display/app.overlay](tests/drivers/build_all/display/app.overlay)
- [tests/drivers/build_all/display/prj.conf](tests/drivers/build_all/display/prj.conf)

</details>



## Purpose and Scope

The Zephyr display driver framework provides a unified API for display controllers, including LCDs, OLEDs, and e-ink panels. It defines standard interfaces for pixel format negotiation, frame buffer management, blanking control, and device capability enumeration. The framework allows graphics libraries like [LVGL Graphics Library](#8.1) to interact with diverse hardware through a consistent set of function pointers.

This document covers the core display APIs, the MIPI DBI (Display Bus Interface) integration, and specific implementation patterns for e-ink controllers like the AC057TC1 and ED2208-GCA.

## Display Subsystem Architecture

The display subsystem is layered to separate high-level graphics operations from low-level bus protocols and hardware-specific register sequences.

**Display Subsystem Architecture**

```mermaid
graph TB
    subgraph "Application Layer"
        APP["Application Code"]
        LVGL["LVGL Graphics Library"]
    end
    
    subgraph "Display API Layer"
        DISPLAY_H["display.h API<br/>display_write()<br/>display_blanking_on/off()<br/>display_get_capabilities()"]
        FMT_MGMT["Format Management<br/>display_pixel_format<br/>DISPLAY_BITS_PER_PIXEL()"]
    end
    
    subgraph "Driver Layer"
        CONTROLLER["Display Controller Driver<br/>(e.g., display_st7789v.c,<br/>display_ed2208_gca.c)"]
        DITHER["Color Dithering<br/>color_dither.c"]
    end
    
    subgraph "Bus Abstraction"
        MIPI_DBI["MIPI DBI API<br/>mipi_dbi_command_write()<br/>mipi_dbi_write_display()"]
    end
    
    subgraph "Hardware Transport"
        SPI["SPI Driver"]
        I2C["I2C Driver"]
        GPIO["GPIO (DC, Reset, Busy)"]
    end
    
    APP --> DISPLAY_H
    LVGL --> DISPLAY_H
    DISPLAY_H --> CONTROLLER
    CONTROLLER --> DITHER
    CONTROLLER --> MIPI_DBI
    MIPI_DBI --> SPI
    MIPI_DBI --> I2C
    MIPI_DBI --> GPIO
```

Sources: [include/zephyr/drivers/display.h:18-29](), [drivers/display/display_ed2208_gca.c:10-20]()

## Core Display APIs

### Display Capabilities

Every display driver must report its capabilities via `display_get_capabilities()`. This structure informs the application about the physical constraints of the hardware.

| Field | Type | Description |
|-------|------|-------------|
| `x_resolution` | `uint16_t` | Horizontal resolution in pixels |
| `y_resolution` | `uint16_t` | Vertical resolution in pixels |
| `supported_pixel_formats` | `uint32_t` | Bitmask of `display_pixel_format` |
| `screen_info` | `uint32_t` | Flags (e.g., `SCREEN_INFO_MONO_VTILED`) |
| `current_pixel_format` | `enum` | Currently active format |
| `current_orientation` | `enum` | Display orientation/rotation |

Sources: [include/zephyr/drivers/display.h:415-430]()

### Pixel Formats

Zephyr supports a wide range of pixel formats, ranging from 1-bit monochrome to 32-bit ARGB. Byte order for multi-byte formats is typically big-endian unless specified (e.g., `RGB_565X`).

**Common Pixel Formats**

| Format | Bits/Pixel | Memory Layout |
|--------|------------|---------------|
| `PIXEL_FORMAT_RGB_565` | 16 | R5, G6, B5 packed into 2 bytes |
| `PIXEL_FORMAT_MONO01` | 1 | 0=Black, 1=White (8 pixels per byte) |
| `PIXEL_FORMAT_ARGB_8888` | 32 | Blue, Green, Red, Alpha (8 bits each) |
| `PIXEL_FORMAT_I_4` | 4 | Indexed color, 2 pixels per byte |

Sources: [include/zephyr/drivers/display.h:49-249](), [include/zephyr/dt-bindings/display/panel.h:30-45]()

## MIPI DBI Integration

Many display controllers (especially SPI/8-bit parallel ones) follow the MIPI Display Bus Interface (DBI) standard. Zephyr provides a `mipi_dbi` abstraction to simplify these drivers.

**MIPI DBI Driver Pattern**

```mermaid
graph LR
    subgraph "Display Driver (e.g. ST7789V)"
        INIT["Init Sequence"]
        WRITE["Write Buffer"]
    end
    
    subgraph "MIPI DBI Layer"
        CMD["mipi_dbi_command_write()"]
        DATA["mipi_dbi_write_display()"]
    end
    
    subgraph "SPI/GPIO"
        DC["Toggle D/C Pin"]
        XFER["SPI Transfer"]
    end
    
    INIT --> CMD
    WRITE --> DATA
    CMD --> DC
    CMD --> XFER
    DATA --> XFER
```

Sources: [drivers/display/display_ac057tc1.c:68-80](), [drivers/display/display_ed2208_gca.c:70-82]()

## E-Ink Display Implementation

E-ink (Electronic Paper) displays require specific handling due to their long refresh times and "busy" signals. Drivers for panels like the **ED2208-GCA** (Spectra 6) use the following patterns:

### Busy Signal Management

Since e-ink refreshes can take seconds (e.g., 40 seconds for full color), drivers use a GPIO interrupt and a semaphore to block the calling thread until the panel is ready.

**Busy Wait Flow**

```mermaid
sequenceDiagram
    participant App
    participant Drv as Display Driver
    participant Sem as busy_sem
    participant HW as E-Ink Panel
    
    App->>Drv: display_write()
    Drv->>HW: Send data & Refresh Command
    Note right of HW: Busy Pin goes LOW
    Drv->>Drv: gpio_pin_interrupt_configure(EDGE_TO_ACTIVE)
    Drv->>Sem: k_sem_take(timeout)
    Note over Sem: Thread Sleeps
    HW-->>Drv: Busy Pin goes HIGH (Refresh Done)
    Drv->>Sem: k_sem_give()
    Sem-->>Drv: Wake up
    Drv-->>App: Return
```

Sources: [drivers/display/display_ed2208_gca.c:115-150](), [drivers/display/display_ac057tc1.c:88-130]()

### Color Dithering and Palettes

High-color e-ink panels (like Spectra 6) often support a limited palette (e.g., 6 or 7 colors). The driver framework uses a color dithering utility to map high-depth input (like RGB888) to the hardware's specific color palette.

| Feature | Code Entity | Purpose |
|---------|-------------|---------|
| Palette Definition | `color_palette` | Defined in Devicetree using `ARGB8888()` macros |
| Dither State | `struct display_color_dither_state` | Maintains error diffusion state for smooth gradients |
| Preparation | `display_color_dither_prepare()` | Converts input buffer to indexed format before TX |

Sources: [drivers/display/display_ed2208_gca.c:205-225](), [boards/seeed/reterminal_e1002/reterminal_e1002_procpu.dts:121-131]()

## Device Tree Configuration

Display controllers are defined in Devicetree, often nested under a bus (SPI/I2C) or a `mipi_dbi` controller.

**Example: E-Ink Display on SPI Bus**

```dts
mipi_dbi: mipi_dbi {
    compatible = "zephyr,mipi-dbi-spi";
    spi-dev = <&spi2>;
    dc-gpios = <&gpio0 11 GPIO_ACTIVE_HIGH>;
    reset-gpios = <&gpio0 12 GPIO_ACTIVE_LOW>;

    epd_panel: ed2208_gca@1 {
        compatible = "eink,ed2208-gca";
        reg = <1>;
        width = <800>;
        height = <480>;
        busy-gpios = <&gpio0 13 GPIO_ACTIVE_LOW>;
        
        color-palette {
            compatible = "zephyr,panel-color-palette";
            colors = <ARGB8888(0,0,0,255) ARGB8888(255,255,255,255)>;
        };
    };
};
```

Sources: [boards/seeed/reterminal_e1002/reterminal_e1002_procpu.dts:104-133](), [tests/drivers/build_all/display/app.overlay:38-54]()

## Driver Initialization Sequence

Display drivers are initialized during the kernel boot process based on their `DISPLAY_INIT_PRIORITY`.

**Initialization Logic**

```mermaid
graph TD
    START["display_init()"]
    READY_BUS["device_is_ready(mipi_dev)"]
    GPIO_CFG["Configure Busy/Reset GPIOs"]
    SEM_INIT["k_sem_init(busy_sem)"]
    HW_INIT["hw_init() -> Reset & Power On"]
    INIT_SEQ["Run Controller-specific CMD Sequence"]
    
    START --> READY_BUS
    READY_BUS --> GPIO_CFG
    GPIO_CFG --> SEM_INIT
    SEM_INIT --> HW_INIT
    HW_INIT --> INIT_SEQ
```

Sources: [drivers/display/display_ac057tc1.c:230-280](), [drivers/display/display_ed2208_gca.c:152-198]()

## Configuration Symbols

The display framework is enabled via Kconfig, with specific drivers selected based on Devicetree compatibility.

| Kconfig Symbol | Description |
|----------------|-------------|
| `CONFIG_DISPLAY` | Main menuconfig to enable display support |
| `CONFIG_DISPLAY_INIT_PRIORITY` | Default priority (85) for display devices |
| `CONFIG_DISPLAY_COLOR_PALETTE` | Enables palette-based color mapping |
| `CONFIG_MIPI_DBI` | Required for drivers using the MIPI DBI abstraction |
| `CONFIG_ED2208_GCA` | Driver for Spectra 6 e-ink panels |

Sources: [drivers/display/Kconfig:6-25](), [drivers/display/Kconfig.ed2208_gca:4-13]()

---

# Page: Firmware Updates and Storage

# Firmware Updates and Storage

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/devicetree_checks.yml](.github/workflows/devicetree_checks.yml)
- [.github/workflows/hello_world_multiplatform.yaml](.github/workflows/hello_world_multiplatform.yaml)
- [.github/workflows/pylib_tests.yml](.github/workflows/pylib_tests.yml)
- [.github/workflows/scripts_tests.yml](.github/workflows/scripts_tests.yml)
- [.github/workflows/twister_tests.yml](.github/workflows/twister_tests.yml)
- [.github/workflows/west_cmds.yml](.github/workflows/west_cmds.yml)
- [.ruff.toml](.ruff.toml)
- [boards/nxp/frdm_mcxe247/frdm_mcxe247.dts](boards/nxp/frdm_mcxe247/frdm_mcxe247.dts)
- [boards/nxp/frdm_mcxw23/frdm_mcxw23_common.dtsi](boards/nxp/frdm_mcxw23/frdm_mcxw23_common.dtsi)
- [boards/nxp/frdm_mcxw70/frdm_mcxw70.dts](boards/nxp/frdm_mcxw70/frdm_mcxw70.dts)
- [boards/nxp/frdm_mcxw71/frdm_mcxw71.dts](boards/nxp/frdm_mcxw71/frdm_mcxw71.dts)
- [boards/nxp/frdm_mcxw72/frdm_mcxw72.dts](boards/nxp/frdm_mcxw72/frdm_mcxw72.dts)
- [boards/nxp/lpcxpresso55s16/lpcxpresso55s16_common.dtsi](boards/nxp/lpcxpresso55s16/lpcxpresso55s16_common.dtsi)
- [boards/nxp/lpcxpresso55s28/lpcxpresso55s28_common.dtsi](boards/nxp/lpcxpresso55s28/lpcxpresso55s28_common.dtsi)
- [boards/nxp/lpcxpresso55s69/lpcxpresso55s69.dtsi](boards/nxp/lpcxpresso55s69/lpcxpresso55s69.dtsi)
- [boards/nxp/mcxw23_evk/mcxw23_evk_common.dtsi](boards/nxp/mcxw23_evk/mcxw23_evk_common.dtsi)
- [boards/nxp/mcxw72_evk/mcxw72_evk.dts](boards/nxp/mcxw72_evk/mcxw72_evk.dts)
- [boards/nxp/mimxrt1040_evk/mimxrt1040_evk.dts](boards/nxp/mimxrt1040_evk/mimxrt1040_evk.dts)
- [boards/nxp/mimxrt1050_evk/mimxrt1050_evk.dtsi](boards/nxp/mimxrt1050_evk/mimxrt1050_evk.dtsi)
- [boards/nxp/mimxrt1050_evk/mimxrt1050_evk_mimxrt1052_hyperflash.dts](boards/nxp/mimxrt1050_evk/mimxrt1050_evk_mimxrt1052_hyperflash.dts)
- [boards/nxp/mimxrt1060_evk/mimxrt1060_evk_mimxrt1062_hyperflash.dts](boards/nxp/mimxrt1060_evk/mimxrt1060_evk_mimxrt1062_hyperflash.dts)
- [boards/nxp/mimxrt1062_fmurt6/mimxrt1062_fmurt6.dts](boards/nxp/mimxrt1062_fmurt6/mimxrt1062_fmurt6.dts)
- [boards/nxp/mimxrt1160_evk/mimxrt1160_evk.dtsi](boards/nxp/mimxrt1160_evk/mimxrt1160_evk.dtsi)
- [boards/nxp/mimxrt1170_evk/mimxrt1170_evk.dtsi](boards/nxp/mimxrt1170_evk/mimxrt1170_evk.dtsi)
- [boards/nxp/mimxrt1170_evk/mimxrt1170_evk_mimxrt1176_cm7.dts](boards/nxp/mimxrt1170_evk/mimxrt1170_evk_mimxrt1176_cm7.dts)
- [boards/nxp/mimxrt1170_evk/mimxrt1170_evk_mimxrt1176_cm7_B.overlay](boards/nxp/mimxrt1170_evk/mimxrt1170_evk_mimxrt1176_cm7_B.overlay)
- [boards/nxp/mimxrt595_evk/mimxrt595_evk_mimxrt595s_cm33.dts](boards/nxp/mimxrt595_evk/mimxrt595_evk_mimxrt595s_cm33.dts)
- [boards/nxp/mimxrt685_evk/mimxrt685_evk_mimxrt685s_cm33.dts](boards/nxp/mimxrt685_evk/mimxrt685_evk_mimxrt685s_cm33.dts)
- [boards/nxp/rd_rw612_bga/rd_rw612_bga.dtsi](boards/nxp/rd_rw612_bga/rd_rw612_bga.dtsi)
- [boards/nxp/vmu_rt1170/vmu_rt1170-pinctrl.dtsi](boards/nxp/vmu_rt1170/vmu_rt1170-pinctrl.dtsi)
- [boards/nxp/vmu_rt1170/vmu_rt1170.dtsi](boards/nxp/vmu_rt1170/vmu_rt1170.dtsi)
- [boards/nxp/vmu_rt1170/vmu_rt1170_mimxrt1176_cm4.dts](boards/nxp/vmu_rt1170/vmu_rt1170_mimxrt1176_cm4.dts)
- [boards/nxp/vmu_rt1170/vmu_rt1170_mimxrt1176_cm7.dts](boards/nxp/vmu_rt1170/vmu_rt1170_mimxrt1176_cm7.dts)
- [boards/nxp/vmu_rt1170/vmu_rt1170_mimxrt1176_cm7_defconfig](boards/nxp/vmu_rt1170/vmu_rt1170_mimxrt1176_cm7_defconfig)
- [cmake/modules/python.cmake](cmake/modules/python.cmake)
- [cmake/modules/west.cmake](cmake/modules/west.cmake)
- [doc/develop/application/index.rst](doc/develop/application/index.rst)
- [doc/develop/getting_started/index.rst](doc/develop/getting_started/index.rst)
- [doc/develop/west/manifest.rst](doc/develop/west/manifest.rst)
- [doc/services/storage/nvs/nvs.rst](doc/services/storage/nvs/nvs.rst)
- [doc/services/storage/zms/zms.rst](doc/services/storage/zms/zms.rst)
- [drivers/flash/flash_mcux_flexspi_hyperflash.c](drivers/flash/flash_mcux_flexspi_hyperflash.c)
- [drivers/flash/flash_mcux_flexspi_nor.c](drivers/flash/flash_mcux_flexspi_nor.c)
- [drivers/ieee802154/Kconfig.mcxw](drivers/ieee802154/Kconfig.mcxw)
- [drivers/ieee802154/ieee802154_mcxw.c](drivers/ieee802154/ieee802154_mcxw.c)
- [drivers/ieee802154/ieee802154_mcxw_utils.c](drivers/ieee802154/ieee802154_mcxw_utils.c)
- [dts/bindings/misc/nxp,mcxw-hw-params.yaml](dts/bindings/misc/nxp,mcxw-hw-params.yaml)
- [dts/bindings/mtd/nxp,imx-flexspi-hyperflash.yaml](dts/bindings/mtd/nxp,imx-flexspi-hyperflash.yaml)
- [dts/bindings/mtd/nxp,imx-flexspi-nor.yaml](dts/bindings/mtd/nxp,imx-flexspi-nor.yaml)
- [dts/bindings/mtd/nxp,mcxw-ifr.yaml](dts/bindings/mtd/nxp,mcxw-ifr.yaml)
- [include/zephyr/kvss/nvs.h](include/zephyr/kvss/nvs.h)
- [include/zephyr/kvss/zms.h](include/zephyr/kvss/zms.h)
- [samples/net/openthread/shell/README.rst](samples/net/openthread/shell/README.rst)
- [samples/net/openthread/shell/boards/frdm_mcxw70.conf](samples/net/openthread/shell/boards/frdm_mcxw70.conf)
- [samples/net/openthread/shell/boards/frdm_mcxw70.overlay](samples/net/openthread/shell/boards/frdm_mcxw70.overlay)
- [samples/net/openthread/shell/boards/frdm_mcxw71.conf](samples/net/openthread/shell/boards/frdm_mcxw71.conf)
- [samples/net/openthread/shell/boards/frdm_mcxw71.overlay](samples/net/openthread/shell/boards/frdm_mcxw71.overlay)
- [samples/net/openthread/shell/boards/frdm_mcxw72.conf](samples/net/openthread/shell/boards/frdm_mcxw72.conf)
- [samples/net/openthread/shell/boards/mcxw72_evk.conf](samples/net/openthread/shell/boards/mcxw72_evk.conf)
- [samples/net/openthread/shell/sample.yaml](samples/net/openthread/shell/sample.yaml)
- [samples/subsys/kvss/kvss.rst](samples/subsys/kvss/kvss.rst)
- [samples/subsys/kvss/nvs/CMakeLists.txt](samples/subsys/kvss/nvs/CMakeLists.txt)
- [samples/subsys/kvss/nvs/Kconfig](samples/subsys/kvss/nvs/Kconfig)
- [samples/subsys/kvss/nvs/README.rst](samples/subsys/kvss/nvs/README.rst)
- [samples/subsys/kvss/nvs/boards/b_u585i_iot02a.overlay](samples/subsys/kvss/nvs/boards/b_u585i_iot02a.overlay)
- [samples/subsys/kvss/nvs/boards/disco_l475_iot1.overlay](samples/subsys/kvss/nvs/boards/disco_l475_iot1.overlay)
- [samples/subsys/kvss/nvs/boards/esp32_devkitc_procpu.conf](samples/subsys/kvss/nvs/boards/esp32_devkitc_procpu.conf)
- [samples/subsys/kvss/nvs/src/main.c](samples/subsys/kvss/nvs/src/main.c)
- [samples/subsys/kvss/zms/src/main.c](samples/subsys/kvss/zms/src/main.c)
- [samples/subsys/kvss/zms/zms_cycle_count/CMakeLists.txt](samples/subsys/kvss/zms/zms_cycle_count/CMakeLists.txt)
- [samples/subsys/kvss/zms/zms_cycle_count/README.rst](samples/subsys/kvss/zms/zms_cycle_count/README.rst)
- [samples/subsys/kvss/zms/zms_cycle_count/prj.conf](samples/subsys/kvss/zms/zms_cycle_count/prj.conf)
- [samples/subsys/kvss/zms/zms_cycle_count/sample.yaml](samples/subsys/kvss/zms/zms_cycle_count/sample.yaml)
- [samples/subsys/kvss/zms/zms_cycle_count/src/main.c](samples/subsys/kvss/zms/zms_cycle_count/src/main.c)
- [scripts/west_commands/build.py](scripts/west_commands/build.py)
- [scripts/west_commands/build_helpers.py](scripts/west_commands/build_helpers.py)
- [scripts/west_commands/export.py](scripts/west_commands/export.py)
- [scripts/west_commands/flash.py](scripts/west_commands/flash.py)
- [scripts/west_commands/run_common.py](scripts/west_commands/run_common.py)
- [scripts/west_commands/sdk.py](scripts/west_commands/sdk.py)
- [scripts/west_commands/sign.py](scripts/west_commands/sign.py)
- [scripts/west_commands/tests/conftest.py](scripts/west_commands/tests/conftest.py)
- [scripts/west_commands/tests/test_build.py](scripts/west_commands/tests/test_build.py)
- [scripts/west_commands/tests/west_build/test_dir_fmt.py](scripts/west_commands/tests/west_build/test_dir_fmt.py)
- [scripts/west_commands/zcmake.py](scripts/west_commands/zcmake.py)
- [soc/raspberrypi/rpi_pico/rp2350/Kconfig](soc/raspberrypi/rpi_pico/rp2350/Kconfig)
- [subsys/kvss/nvs/nvs.c](subsys/kvss/nvs/nvs.c)
- [subsys/kvss/nvs/nvs_priv.h](subsys/kvss/nvs/nvs_priv.h)
- [subsys/kvss/zms/Kconfig](subsys/kvss/zms/Kconfig)
- [subsys/kvss/zms/zms.c](subsys/kvss/zms/zms.c)
- [subsys/kvss/zms/zms_priv.h](subsys/kvss/zms/zms_priv.h)
- [subsys/secure_storage/src/its/store/zms.c](subsys/secure_storage/src/its/store/zms.c)
- [subsys/settings/Kconfig](subsys/settings/Kconfig)
- [subsys/settings/include/settings/settings_nvs.h](subsys/settings/include/settings/settings_nvs.h)
- [subsys/settings/include/settings/settings_zms.h](subsys/settings/include/settings/settings_zms.h)
- [subsys/settings/src/settings_nvs.c](subsys/settings/src/settings_nvs.c)
- [subsys/settings/src/settings_zms.c](subsys/settings/src/settings_zms.c)
- [tests/subsys/fs/littlefs/boards/mimxrt1050_evk_mimxrt1052_hyperflash.overlay](tests/subsys/fs/littlefs/boards/mimxrt1050_evk_mimxrt1052_hyperflash.overlay)
- [tests/subsys/kvss/nvs/boards/native_sim_gc_pack.overlay](tests/subsys/kvss/nvs/boards/native_sim_gc_pack.overlay)
- [tests/subsys/kvss/nvs/src/main.c](tests/subsys/kvss/nvs/src/main.c)
- [tests/subsys/kvss/nvs/testcase.yaml](tests/subsys/kvss/nvs/testcase.yaml)
- [tests/subsys/kvss/zms/boards/qemu_x86_mcxw71.overlay](tests/subsys/kvss/zms/boards/qemu_x86_mcxw71.overlay)
- [tests/subsys/kvss/zms/prj.conf](tests/subsys/kvss/zms/prj.conf)
- [tests/subsys/kvss/zms/src/main.c](tests/subsys/kvss/zms/src/main.c)
- [tests/subsys/kvss/zms/testcase.yaml](tests/subsys/kvss/zms/testcase.yaml)

</details>



This document describes Zephyr's firmware update mechanisms and flash storage management. It covers the integration of the MCUboot bootloader for secure boot and image swapping, the hawkBit library for firmware-over-the-air (FOTA) updates via HTTP, and the flash_map abstraction layer for managing flash partitions. For build system integration details, see [Build System and Configuration](#2). For bootloader-specific implementation details, see [MCUboot Bootloader Integration](#9.1).

## Overview

Zephyr provides a comprehensive firmware update infrastructure that supports:
- **Secure Boot and Image Management**: MCUboot bootloader validates and swaps application images.
- **Over-the-Air Updates**: hawkBit DDI (Direct Device Integration) client polls update servers.
- **Flash Abstraction**: `flash_map` provides partition management independent of underlying flash drivers [subsys/storage/flash_map/Kconfig:1-10]().
- **Progressive Updates**: Images can be written incrementally using `stream_flash` to accommodate constrained memory [subsys/mgmt/hawkbit/hawkbit.c:146-158]().
- **Non-Volatile Storage**: Subsystems like NVS (Non-Volatile Storage) and ZMS (Zephyr Memory Storage) provide wear-leveled key-value storage [subsys/kvss/nvs/nvs.c:1-6](), [subsys/kvss/zms/zms.c:1-7]().

```mermaid
graph TB
    subgraph "Update Sources"
        HAWKBIT["hawkBit Server<br/>HTTP DDI API"]
        MCUMGR["MCUmgr<br/>Serial/UDP/BLE"]
        CUSTOM["Custom Update<br/>Application"]
    end
    
    subgraph "Update Management Layer"
        HAWKBIT_CLIENT["hawkBit Client<br/>subsys/mgmt/hawkbit"]
        IMG_MGMT["Image Management<br/>IMG_MANAGER"]
        SETTINGS["Settings Subsystem<br/>Action ID Storage"]
    end
    
    subgraph "Flash Abstraction"
        FLASH_MAP["flash_map<br/>subsys/storage/flash_map"]
        STREAM_FLASH["stream_flash<br/>Progressive Write"]
        FLASH_IMG["flash_img_context<br/>Image Context"]
    end
    
    subgraph "Flash Partitions"
        BOOT["MCUboot<br/>bootloader/mcuboot"]
        PRIMARY["Primary Slot<br/>slot0_partition"]
        SECONDARY["Secondary Slot<br/>slot1_partition"]
        STORAGE["Storage Area<br/>settings storage"]
    end
    
    subgraph "Flash Drivers"
        FLASH_DRV["Flash Device Driver<br/>drivers/flash"]
        QSPI["QSPI/OSPI<br/>External Flash"]
        INTERNAL["Internal Flash<br/>SOC Flash"]
    end
    
    HAWKBIT -->|"Download Artifact"| HAWKBIT_CLIENT
    MCUMGR -->|"Upload Image"| IMG_MGMT
    CUSTOM --> FLASH_MAP
    
    HAWKBIT_CLIENT -->|"Write Chunks"| STREAM_FLASH
    IMG_MGMT --> FLASH_IMG
    HAWKBIT_CLIENT -->|"Store action_id"| SETTINGS
    
    STREAM_FLASH --> FLASH_MAP
    FLASH_IMG --> FLASH_MAP
    SETTINGS --> FLASH_MAP
    
    FLASH_MAP -->|"Map Partition"| PRIMARY
    FLASH_MAP -->|"Map Partition"| SECONDARY
    FLASH_MAP -->|"Map Partition"| STORAGE
    
    PRIMARY --> FLASH_DRV
    SECONDARY --> FLASH_DRV
    STORAGE --> FLASH_DRV
    BOOT -.->|"Validate & Swap"| PRIMARY
    BOOT -.->|"Validate & Swap"| SECONDARY
    
    FLASH_DRV --> QSPI
    FLASH_DRV --> INTERNAL
```

Sources: [subsys/mgmt/hawkbit/hawkbit.c:1-40](), [subsys/storage/flash_map/Kconfig:1-48](), [include/zephyr/storage/flash_map.h:1-20]()

## Firmware Update Workflow

The typical firmware update process in Zephyr follows this sequence:

```mermaid
sequenceDiagram
    participant App as "Application"
    participant HB as "hawkBit Client<br/>hawkbit_context"
    participant Stream as "stream_flash"
    participant FMap as "flash_map"
    participant Flash as "Flash Driver"
    participant Boot as "MCUboot"
    
    App->>HB: hawkbit_autohandler()
    HB->>HB: Probe Server<br/>hawkbit_probe()
    HB->>HB: Check Deployment
    
    alt Update Available
        HB->>Stream: stream_flash_init()
        loop Download Chunks
            HB->>HB: HTTP GET chunk
            HB->>Stream: stream_flash_buffered_write()
            Stream->>FMap: flash_area_write()
            FMap->>Flash: flash_write()
        end
        HB->>HB: Verify SHA256
        HB->>Boot: boot_request_upgrade()
        HB->>App: sys_reboot()
    end
    
    Note over Boot: On Reboot
    Boot->>FMap: flash_area_open(SLOT0)
    Boot->>FMap: flash_area_open(SLOT1)
    Boot->>Boot: Validate Images
    Boot->>Flash: Swap Images
    Boot->>App: Jump to Primary
```

Sources: [subsys/mgmt/hawkbit/hawkbit.c:128-177](), [subsys/mgmt/hawkbit/hawkbit.c:464-530]()

## State Machine Architecture

The hawkBit client manages the update lifecycle via a state machine [subsys/mgmt/hawkbit/hawkbit.c:1300-1500]():

| State | Purpose | Key Functions |
|-------|---------|---------------|
| `S_HAWKBIT_START` | Initialize context, device ID | `hawkbit_device_id_get()` |
| `S_HAWKBIT_HTTP` | Establish HTTP connection | `start_http_client()` |
| `S_HAWKBIT_PROBE` | Poll base resource for actions | `hawkbit_probe()` |
| `S_HAWKBIT_DOWNLOAD` | Download firmware artifacts | `hawkbit_download()` |
| `S_HAWKBIT_TERMINATE` | Clean up, trigger reboot | `hawkbit_terminate()` |

Sources: [subsys/mgmt/hawkbit/hawkbit.c:165-177](), [subsys/mgmt/hawkbit/hawkbit.c:1300-1500]()

## Flash Storage Subsystems

Zephyr provides multiple high-level storage abstractions for managing data on flash devices:

### Non-Volatile Storage (NVS)
NVS is a wear-leveled key-value storage system designed for small chunks of data like configuration settings. It uses a circular buffer of sectors to distribute erase cycles [subsys/kvss/nvs/nvs.c:1-20]().

### Zephyr Memory Storage (ZMS)
ZMS is a modern key-value storage system supporting 64-bit IDs and enhanced lookup caching [include/zephyr/kvss/zms.h:105-109](). It uses Allocation Table Entries (ATEs) to track data stored in sectors [subsys/kvss/zms/zms.c:46-54]().

```mermaid
graph LR
    subgraph "ZMS Code Entity Space"
        ZMS_FS["struct zms_fs"]
        ZMS_MOUNT["zms_mount()"]
        ZMS_WRITE["zms_write()"]
        ZMS_CACHE["zms_lookup_cache_rebuild()"]
    end
    
    subgraph "NVS Code Entity Space"
        NVS_FS["struct nvs_fs"]
        NVS_MOUNT["nvs_mount()"]
        NVS_WRITE["nvs_write()"]
    end

    ZMS_FS --> ZMS_MOUNT
    ZMS_MOUNT --> ZMS_CACHE
    ZMS_WRITE --> ZMS_FS
    
    NVS_FS --> NVS_MOUNT
    NVS_MOUNT --> NVS_WRITE
```

Sources: [subsys/kvss/zms/zms.c:136-150](), [subsys/kvss/nvs/nvs.c:41-49](), [include/zephyr/kvss/zms.h:46-88]()

## Flash Partition Management

Flash partitions are defined in devicetree and accessed through the `flash_map` API. Partitions such as `slot0_partition` (Primary) and `slot1_partition` (Secondary) are standard for dual-slot update schemes [subsys/mgmt/hawkbit/hawkbit.c:54-55]().

| Function | Purpose |
|----------|---------|
| `flash_area_open()` | Retrieve a handle to a flash partition by ID [include/zephyr/storage/flash_map.h:138-143](). |
| `flash_area_read()` | Read data from a partition [include/zephyr/storage/flash_map.h:154-160](). |
| `flash_area_write()` | Write data to a partition [include/zephyr/storage/flash_map.h:172-178](). |
| `flash_area_erase()` | Erase sectors within a partition [include/zephyr/storage/flash_map.h:188-193](). |

Sources: [include/zephyr/storage/flash_map.h:138-193](), [subsys/mgmt/hawkbit/hawkbit.c:54-55]()

## Build System Integration for Signing

Firmware images must be signed before deployment to be accepted by MCUboot. The `west sign` command automates this by invoking tools like `imgtool` or vendor-specific signers [scripts/west_commands/sign.py:27-41]().

| Tool | Description |
|------|-------------|
| `rimage` | Used for signing audio DSP and Intel-specific images [scripts/west_commands/sign.py:44-59](). |
| `silabs_commander` | Used for signing Silabs SiWx91x binaries [scripts/west_commands/sign.py:60-79](). |
| `picotool` | Used for Raspberry Pi RP2-series signing [scripts/west_commands/sign.py:104-106](). |

Sources: [scripts/west_commands/sign.py:81-115](), [scripts/west_commands/build.py:1-20]()

## Configuration and Runtime Settings

The hawkBit client persists its state (such as the last processed `action_id`) using the Settings subsystem [subsys/mgmt/hawkbit/hawkbit.c:85-100]().

| Key | Value Type | Purpose |
|-----|------------|---------|
| `hawkbit/action_id` | `int32_t` | Last processed deployment action ID [subsys/mgmt/hawkbit/hawkbit.c:282-285](). |
| `hawkbit/server_addr` | `char[]` | Server IP or hostname [subsys/mgmt/hawkbit/hawkbit.c:292-295](). |
| `hawkbit/ddi_token` | `char[]` | Security token for authentication [subsys/mgmt/hawkbit/hawkbit.c:302-305](). |

Sources: [subsys/mgmt/hawkbit/hawkbit.c:282-312](), [subsys/mgmt/hawkbit/Kconfig:29-80]()

---
For details on specific implementations, see:
- [MCUboot Bootloader Integration](#9.1)
- [Hawkbit FOTA System](#9.2)
- [Flash Partitioning and Storage](#9.3)

---

# Page: MCUboot Bootloader Integration

# MCUboot Bootloader Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/devicetree_checks.yml](.github/workflows/devicetree_checks.yml)
- [.github/workflows/hello_world_multiplatform.yaml](.github/workflows/hello_world_multiplatform.yaml)
- [.github/workflows/pylib_tests.yml](.github/workflows/pylib_tests.yml)
- [.github/workflows/scripts_tests.yml](.github/workflows/scripts_tests.yml)
- [.github/workflows/twister_tests.yml](.github/workflows/twister_tests.yml)
- [.github/workflows/west_cmds.yml](.github/workflows/west_cmds.yml)
- [.ruff.toml](.ruff.toml)
- [boards/nxp/imx95_evk/Kconfig.defconfig](boards/nxp/imx95_evk/Kconfig.defconfig)
- [boards/nxp/imx95_evk/imx95_evk-pinctrl.dtsi](boards/nxp/imx95_evk/imx95_evk-pinctrl.dtsi)
- [boards/nxp/imx95_evk/imx95_evk_mimx9596_a55.dts](boards/nxp/imx95_evk/imx95_evk_mimx9596_a55.dts)
- [boards/nxp/imx95_evk/imx95_evk_mimx9596_a55.yaml](boards/nxp/imx95_evk/imx95_evk_mimx9596_a55.yaml)
- [boards/nxp/imx95_evk/imx95_evk_mimx9596_m7.dts](boards/nxp/imx95_evk/imx95_evk_mimx9596_m7.dts)
- [boards/nxp/imx95_evk/imx95_evk_mimx9596_m7.yaml](boards/nxp/imx95_evk/imx95_evk_mimx9596_m7.yaml)
- [boards/nxp/imx95_evk_15x15/imx95_evk_15x15-pinctrl.dtsi](boards/nxp/imx95_evk_15x15/imx95_evk_15x15-pinctrl.dtsi)
- [boards/nxp/imx95_evk_15x15/imx95_evk_15x15_mimx9596_m7.dts](boards/nxp/imx95_evk_15x15/imx95_evk_15x15_mimx9596_m7.dts)
- [boards/st/nucleo_c5a3zg/Kconfig.nucleo_c5a3zg](boards/st/nucleo_c5a3zg/Kconfig.nucleo_c5a3zg)
- [boards/st/nucleo_c5a3zg/arduino_r3_connector.dtsi](boards/st/nucleo_c5a3zg/arduino_r3_connector.dtsi)
- [boards/st/nucleo_c5a3zg/board.cmake](boards/st/nucleo_c5a3zg/board.cmake)
- [boards/st/nucleo_c5a3zg/board.yml](boards/st/nucleo_c5a3zg/board.yml)
- [boards/st/nucleo_c5a3zg/doc/img/nucleo_c5a3zg.webp](boards/st/nucleo_c5a3zg/doc/img/nucleo_c5a3zg.webp)
- [boards/st/nucleo_c5a3zg/doc/index.rst](boards/st/nucleo_c5a3zg/doc/index.rst)
- [boards/st/nucleo_c5a3zg/nucleo_c5a3zg.dts](boards/st/nucleo_c5a3zg/nucleo_c5a3zg.dts)
- [boards/st/nucleo_c5a3zg/nucleo_c5a3zg.yaml](boards/st/nucleo_c5a3zg/nucleo_c5a3zg.yaml)
- [boards/st/nucleo_c5a3zg/nucleo_c5a3zg_defconfig](boards/st/nucleo_c5a3zg/nucleo_c5a3zg_defconfig)
- [boards/st/nucleo_c5a3zg/st_morpho_connector.dtsi](boards/st/nucleo_c5a3zg/st_morpho_connector.dtsi)
- [cmake/modules/python.cmake](cmake/modules/python.cmake)
- [cmake/modules/west.cmake](cmake/modules/west.cmake)
- [doc/develop/application/index.rst](doc/develop/application/index.rst)
- [doc/develop/getting_started/index.rst](doc/develop/getting_started/index.rst)
- [doc/develop/west/manifest.rst](doc/develop/west/manifest.rst)
- [drivers/counter/counter_mcux_lptmr.c](drivers/counter/counter_mcux_lptmr.c)
- [drivers/timer/Kconfig.mcux_lptmr](drivers/timer/Kconfig.mcux_lptmr)
- [drivers/timer/mcux_lptmr_timer.c](drivers/timer/mcux_lptmr_timer.c)
- [dts/arm/nxp/imx/nxp_imx95_m7.dtsi](dts/arm/nxp/imx/nxp_imx95_m7.dtsi)
- [dts/arm/nxp/imxrt/nxp_rt1010.dtsi](dts/arm/nxp/imxrt/nxp_rt1010.dtsi)
- [dts/arm/nxp/imxrt/nxp_rt1020.dtsi](dts/arm/nxp/imxrt/nxp_rt1020.dtsi)
- [dts/arm/nxp/imxrt/nxp_rt1024.dtsi](dts/arm/nxp/imxrt/nxp_rt1024.dtsi)
- [dts/arm/nxp/imxrt/nxp_rt1050.dtsi](dts/arm/nxp/imxrt/nxp_rt1050.dtsi)
- [dts/arm/nxp/imxrt/nxp_rt1064.dtsi](dts/arm/nxp/imxrt/nxp_rt1064.dtsi)
- [dts/arm/nxp/imxrt/nxp_rt10xx.dtsi](dts/arm/nxp/imxrt/nxp_rt10xx.dtsi)
- [dts/arm/nxp/imxrt/nxp_rt118x_cm33.dtsi](dts/arm/nxp/imxrt/nxp_rt118x_cm33.dtsi)
- [dts/arm/nxp/imxrt/nxp_rt118x_cm33_ns.dtsi](dts/arm/nxp/imxrt/nxp_rt118x_cm33_ns.dtsi)
- [dts/arm/nxp/imxrt/nxp_rt118x_cm7.dtsi](dts/arm/nxp/imxrt/nxp_rt118x_cm7.dtsi)
- [dts/arm/nxp/mcx/nxp_mcxn94x_ns.dtsi](dts/arm/nxp/mcx/nxp_mcxn94x_ns.dtsi)
- [dts/arm/phytec/phycore_rt1170_common.dtsi](dts/arm/phytec/phycore_rt1170_common.dtsi)
- [dts/bindings/counter/nxp,lptmr.yaml](dts/bindings/counter/nxp,lptmr.yaml)
- [dts/bindings/display/socionext,dpu.yaml](dts/bindings/display/socionext,dpu.yaml)
- [samples/sysbuild/with_mcuboot/sample.yaml](samples/sysbuild/with_mcuboot/sample.yaml)
- [scripts/west_commands/build.py](scripts/west_commands/build.py)
- [scripts/west_commands/build_helpers.py](scripts/west_commands/build_helpers.py)
- [scripts/west_commands/export.py](scripts/west_commands/export.py)
- [scripts/west_commands/flash.py](scripts/west_commands/flash.py)
- [scripts/west_commands/run_common.py](scripts/west_commands/run_common.py)
- [scripts/west_commands/sdk.py](scripts/west_commands/sdk.py)
- [scripts/west_commands/sign.py](scripts/west_commands/sign.py)
- [scripts/west_commands/tests/conftest.py](scripts/west_commands/tests/conftest.py)
- [scripts/west_commands/tests/test_build.py](scripts/west_commands/tests/test_build.py)
- [scripts/west_commands/tests/west_build/test_dir_fmt.py](scripts/west_commands/tests/west_build/test_dir_fmt.py)
- [scripts/west_commands/zcmake.py](scripts/west_commands/zcmake.py)
- [soc/nxp/imx/imx9/imx95/Kconfig.defconfig.mimx95.m7](soc/nxp/imx/imx9/imx95/Kconfig.defconfig.mimx95.m7)
- [soc/raspberrypi/rpi_pico/rp2350/Kconfig](soc/raspberrypi/rpi_pico/rp2350/Kconfig)
- [tests/boards/espressif/memory_layout/CMakeLists.txt](tests/boards/espressif/memory_layout/CMakeLists.txt)
- [tests/boards/espressif/memory_layout/prj.conf](tests/boards/espressif/memory_layout/prj.conf)
- [tests/boards/espressif/memory_layout/src/main.c](tests/boards/espressif/memory_layout/src/main.c)
- [tests/boards/espressif/memory_layout/testcase.yaml](tests/boards/espressif/memory_layout/testcase.yaml)
- [tests/boards/espressif/rtc_clk/testcase.yaml](tests/boards/espressif/rtc_clk/testcase.yaml)
- [tests/boot/test_mcuboot/testcase.yaml](tests/boot/test_mcuboot/testcase.yaml)
- [tests/boot/with_mcumgr/README.rst](tests/boot/with_mcumgr/README.rst)
- [tests/boot/with_mcumgr/bt.conf](tests/boot/with_mcumgr/bt.conf)
- [tests/boot/with_mcumgr/pytest/test_upgrade.py](tests/boot/with_mcumgr/pytest/test_upgrade.py)
- [tests/boot/with_mcumgr/testcase.yaml](tests/boot/with_mcumgr/testcase.yaml)
- [tests/drivers/counter/counter_basic_api/socs/esp32c5_hpcore.overlay](tests/drivers/counter/counter_basic_api/socs/esp32c5_hpcore.overlay)
- [tests/drivers/i2s/i2s_api/boards/esp32c5_devkitc_hpcore.conf](tests/drivers/i2s/i2s_api/boards/esp32c5_devkitc_hpcore.conf)
- [tests/drivers/i2s/i2s_api/boards/esp32c5_devkitc_hpcore.overlay](tests/drivers/i2s/i2s_api/boards/esp32c5_devkitc_hpcore.overlay)
- [tests/drivers/pwm/pwm_api/boards/imx95_evk_mimx9596_m7.overlay](tests/drivers/pwm/pwm_api/boards/imx95_evk_mimx9596_m7.overlay)
- [tests/drivers/pwm/pwm_gpio_loopback/socs/esp32c5_hpcore.conf](tests/drivers/pwm/pwm_gpio_loopback/socs/esp32c5_hpcore.conf)
- [tests/drivers/pwm/pwm_loopback/socs/esp32c5_hpcore.overlay](tests/drivers/pwm/pwm_loopback/socs/esp32c5_hpcore.overlay)
- [tests/drivers/retained_mem/api/boards/esp32c5_devkitc_hpcore.overlay](tests/drivers/retained_mem/api/boards/esp32c5_devkitc_hpcore.overlay)

</details>



## Purpose and Scope

This document describes the integration of MCUboot, a secure bootloader for microcontrollers, within the Zephyr RTOS build system and project structure. MCUboot provides firmware update capabilities with cryptographic image validation, rollback protection, and support for dual-bank (A/B) firmware updates.

**Scope of this document:**
- West manifest integration and module management
- Build system configuration for bootloader and application images
- Flash partition layout and slot management
- Image signing and verification infrastructure
- Boot sequence and handoff mechanisms

For information about firmware-over-the-air (FOTA) update protocols, see [Hawkbit FOTA System](#9.2). For flash partitioning and storage abstractions, see [Flash Partitioning and Storage](#9.3).

## West Manifest Integration

MCUboot is integrated into Zephyr as an external project managed by the West meta-tool. The bootloader module is defined in the west manifest with explicit revision pinning and group classification.

### Module Definition

```mermaid
graph TB
    subgraph "West Manifest Structure"
        WEST_YML["west.yml<br/>Manifest Root"]
        PROJECTS["projects[]<br/>Module List"]
        MCUBOOT_ENTRY["mcuboot Entry"]
    end
    
    subgraph "MCUboot Module Configuration"
        NAME["name: mcuboot"]
        REVISION["revision:<br/>cb6e4ceaacd4dfe1..."]
        PATH["path:<br/>bootloader/mcuboot"]
        GROUP["groups:<br/>- bootloader"]
    end
    
    subgraph "Local Workspace"
        ZEPHYR_ROOT["zephyr/<br/>Main Repository"]
        MCUBOOT_DIR["bootloader/mcuboot/<br/>MCUboot Source"]
        BOOT_IMG["boot/<br/>Bootloader Images"]
        APP_IMG["app/<br/>Application Images"]
    end
    
    WEST_YML --> PROJECTS
    PROJECTS --> MCUBOOT_ENTRY
    MCUBOOT_ENTRY --> NAME
    MCUBOOT_ENTRY --> REVISION
    MCUBOOT_ENTRY --> PATH
    MCUBOOT_ENTRY --> GROUP
    
    REVISION -.West Update.-> MCUBOOT_DIR
    PATH -.Defines Location.-> MCUBOOT_DIR
    MCUBOOT_DIR --> BOOT_IMG
    MCUBOOT_DIR --> APP_IMG
```

The MCUboot module entry specifies the identifier used in West commands, the Git commit hash for reproducible builds, and the installation location relative to the workspace root.

Sources: [west.yml:328-332]()

## MCUboot Architecture in Zephyr

MCUboot operates as a first-stage bootloader that validates and launches application images. The integration involves specific memory layouts and handoff protocols.

### Boot Sequence and Image Slots

```mermaid
graph TB
    subgraph "Flash Memory Layout"
        BOOT["MCUboot Bootloader<br/>0x00000000"]
        SLOT0["Primary Slot (Slot 0)<br/>Active Firmware"]
        SLOT1["Secondary Slot (Slot 1)<br/>Update Staging"]
        SCRATCH["Scratch Partition<br/>Swap Area"]
    end
    
    subgraph "Boot Process"
        RESET["System Reset"]
        BOOT_START["MCUboot Entry"]
        VALIDATE["Image Validation"]
        SWAP_CHECK["Check Swap Status"]
        LAUNCH["Launch Application"]
    end
    
    RESET --> BOOT_START
    BOOT_START --> VALIDATE
    VALIDATE --> SWAP_CHECK
    SWAP_CHECK --> LAUNCH
    
    BOOT -.Executes.-> BOOT_START
    SLOT0 -.Contains.-> HEADER["Image Header"]
```

**Boot Flow:**
1. **Reset Vector**: CPU starts at MCUboot entry point in flash.
2. **Validation**: MCUboot verifies cryptographic signatures in slot headers.
3. **Swap Decision**: Based on boot status, determines if an image swap is needed.
4. **Handoff**: Jumps to application entry point.

Sources: [boards/st/nucleo_c5a3zg/nucleo_c5a3zg.dts:150-166](), [boards/nxp/imx95_evk/imx95_evk_mimx9596_m7.dts:115-131]()

## Build System Integration

The Zephyr build system provides infrastructure for building both MCUboot and application images.

### West Command Integration

The `west build` and `west sign` commands automate the creation of bootloader-compatible binaries.

```mermaid
graph LR
    subgraph "Command Space"
        W_BUILD["west build"]
        W_SIGN["west sign"]
    end

    subgraph "Code Entity Space"
        BUILD_PY["scripts/west_commands/build.py"]
        SIGN_PY["scripts/west_commands/sign.py"]
        ZCMAKE["scripts/west_commands/zcmake.py"]
        RUNNERS["scripts/west_commands/runners/core.py"]
    end

    W_BUILD --> BUILD_PY
    W_SIGN --> SIGN_PY
    BUILD_PY --> ZCMAKE
    SIGN_PY --> RUNNERS
```

- **Build Orchestration**: `scripts/west_commands/build.py` manages the CMake invocation for the application and optionally for the bootloader when using sysbuild [scripts/west_commands/build.py:32-35]().
- **Signing**: `scripts/west_commands/sign.py` handles post-processing of binaries to add MCUboot headers and signatures [scripts/west_commands/sign.py:27-41]().

Sources: [scripts/west_commands/build.py:92-120](), [scripts/west_commands/sign.py:81-115]()

## Flash Partition Management

MCUboot requires specific flash memory partitioning to manage bootloader, active firmware, and update staging areas. These are defined in Devicetree using the `zephyr,mapped-partition` compatible.

### Devicetree Configuration Example

For a board like the Nucleo C5A3ZG, partitions are defined under the flash controller:

| Partition | Label | Offset | Size |
|-----------|-------|--------|------|
| `boot_partition` | "mcuboot" | 0x00000000 | 48 KB |
| `slot0_partition` | "image-0" | 0x0000c000 | 472 KB |
| `slot1_partition` | "image-1" | 0x00082000 | 480 KB |

Sources: [boards/st/nucleo_c5a3zg/nucleo_c5a3zg.dts:150-166]()

For high-performance SoCs like the i.MX95, partition sizes are often much larger to accommodate complex applications:

| Partition | Label | Offset | Size |
|-----------|-------|--------|------|
| `boot_partition` | "mcuboot" | 0x00000000 | 128 KB |
| `slot0_partition` | "image-0" | 0x00020000 | 7 MB |
| `slot1_partition` | "image-1" | 0x00720000 | 7 MB |

Sources: [boards/nxp/imx95_evk/imx95_evk_mimx9596_m7.dts:115-131]()

## Image Signing and Verification

The `west sign` command is used to wrap raw binaries into MCUboot-compatible images. It supports various tools including `imgtool` (default) and vendor-specific tools like `rimage` or `silabs_commander`.

### Signing Workflow

```mermaid
graph TB
    subgraph "Input Artifacts"
        BIN["zephyr.bin"]
        ELF["zephyr.elf"]
    end

    subgraph "Signing Tool: Sign Class"
        DO_RUN["Sign.do_run()"]
        BUILD_CONF["BuildConfiguration"]
    end

    subgraph "Output"
        SIGNED_BIN["zephyr.signed.bin"]
        SIGNED_HEX["zephyr.signed.hex"]
    end

    BIN --> DO_RUN
    ELF --> BUILD_CONF
    BUILD_CONF --> DO_RUN
    DO_RUN --> SIGNED_BIN
    DO_RUN --> SIGNED_HEX
```

- **Tool Selection**: The signing tool is selected via `CONFIG_MCUBOOT_SIGNING_TOOL` or the `-t` flag in `west sign` [scripts/west_commands/sign.py:104-106]().
- **Configuration**: `BuildConfiguration` in `scripts/west_commands/runners/core.py` is used to extract Kconfig symbols like `CONFIG_BUILD_OUTPUT_BIN` to determine output formats [scripts/west_commands/sign.py:154-171]().

Sources: [scripts/west_commands/sign.py:141-175]()

## Multi-Image and Multi-Core Support

In complex SoCs like the NXP i.MX95, MCUboot integration must account for multiple cores (e.g., Cortex-A55 and Cortex-M7).

### Multicore Boot Management

On the i.MX95, the Cortex-M7 core may act as a system manager, starting early in the boot flow.

- **System Timer**: The `nxp,lptmr` is often chosen as the `zephyr,system-timer` to provide a consistent timebase during boot [dts/arm/nxp/imx/nxp_imx95_m7.dtsi:15-17]().
- **TCM Memory**: Application code is often linked to ITCM/DTCM for fast execution, while MCUboot resides in external Flash [boards/nxp/imx95_evk/imx95_evk_mimx9596_m7.dts:23-32]().

Sources: [dts/arm/nxp/imx/nxp_imx95_m7.dtsi:134-143](), [drivers/timer/mcux_lptmr_timer.c:17-20]()

## Summary

MCUboot integration in Zephyr provides:
- **West Commands**: `west build` and `west sign` for image lifecycle management.
- **Devicetree Partitions**: Standardized `slot0`, `slot1`, and `boot` partitions.
- **Vendor Support**: Integration with vendor-specific signing tools and multicore boot flows (e.g., NXP i.MX series).

Sources: [scripts/west_commands/build.py:32-46](), [scripts/west_commands/sign.py:27-41](), [boards/st/nucleo_c5a3zg/nucleo_c5a3zg.dts:150-166]()

---

# Page: Hawkbit FOTA System

# Hawkbit FOTA System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [boards/nxp/lpcxpresso55s69/Kconfig.defconfig](boards/nxp/lpcxpresso55s69/Kconfig.defconfig)
- [doc/services/connectivity/networking/api/http_server.rst](doc/services/connectivity/networking/api/http_server.rst)
- [include/zephyr/drivers/entropy.h](include/zephyr/drivers/entropy.h)
- [include/zephyr/net/http/server.h](include/zephyr/net/http/server.h)
- [include/zephyr/net/http/service.h](include/zephyr/net/http/service.h)
- [modules/hal_nordic/nrf_802154/radio/platform/nrf_802154_random_zephyr.c](modules/hal_nordic/nrf_802154/radio/platform/nrf_802154_random_zephyr.c)
- [modules/mbedtls/CMakeLists.txt](modules/mbedtls/CMakeLists.txt)
- [modules/mbedtls/Kconfig](modules/mbedtls/Kconfig)
- [modules/mbedtls/Kconfig.ciphersuites](modules/mbedtls/Kconfig.ciphersuites)
- [modules/mbedtls/Kconfig.deprecated](modules/mbedtls/Kconfig.deprecated)
- [modules/mbedtls/Kconfig.mbedtls](modules/mbedtls/Kconfig.mbedtls)
- [modules/mbedtls/Kconfig.tf-psa-crypto](modules/mbedtls/Kconfig.tf-psa-crypto)
- [modules/mbedtls/configs/config-mbedtls.h](modules/mbedtls/configs/config-mbedtls.h)
- [modules/mbedtls/configs/config-tf-psa-crypto.h](modules/mbedtls/configs/config-tf-psa-crypto.h)
- [modules/mbedtls/legacy_support.cmake](modules/mbedtls/legacy_support.cmake)
- [modules/mbedtls/zephyr_entropy.c](modules/mbedtls/zephyr_entropy.c)
- [modules/mbedtls/zephyr_init.c](modules/mbedtls/zephyr_init.c)
- [samples/boards/st/power_mgmt/suspend_to_ram/src/main.c](samples/boards/st/power_mgmt/suspend_to_ram/src/main.c)
- [samples/net/cloud/aws_iot_mqtt/prj.conf](samples/net/cloud/aws_iot_mqtt/prj.conf)
- [samples/net/cloud/mqtt_azure/prj.conf](samples/net/cloud/mqtt_azure/prj.conf)
- [samples/net/lwm2m_client/overlay-dtls-cert.conf](samples/net/lwm2m_client/overlay-dtls-cert.conf)
- [samples/net/lwm2m_client/overlay-tickless.conf](samples/net/lwm2m_client/overlay-tickless.conf)
- [samples/net/mcp/mcp_server_hello_world/prj.conf](samples/net/mcp/mcp_server_hello_world/prj.conf)
- [samples/net/mqtt_publisher/src/main.c](samples/net/mqtt_publisher/src/main.c)
- [samples/net/mqtt_publisher/src/test_certs.h](samples/net/mqtt_publisher/src/test_certs.h)
- [samples/net/secure_mqtt_sensor_actuator/prj.conf](samples/net/secure_mqtt_sensor_actuator/prj.conf)
- [samples/net/sockets/big_http_download/overlay-tls.conf](samples/net/sockets/big_http_download/overlay-tls.conf)
- [samples/net/sockets/http_server/overlay-dhcpv4.conf](samples/net/sockets/http_server/overlay-dhcpv4.conf)
- [samples/net/sockets/http_server/prj.conf](samples/net/sockets/http_server/prj.conf)
- [samples/net/ssh/prj.conf](samples/net/ssh/prj.conf)
- [samples/subsys/mgmt/hawkbit/overlay-tls.conf](samples/subsys/mgmt/hawkbit/overlay-tls.conf)
- [samples/subsys/mgmt/mcumgr/smp_svr/udp-dtls.conf](samples/subsys/mgmt/mcumgr/smp_svr/udp-dtls.conf)
- [samples/tfm_integration/psa_crypto/prj.conf](samples/tfm_integration/psa_crypto/prj.conf)
- [soc/st/stm32/stm32wbax/hci_if/linklayer_plat_adapt.c](soc/st/stm32/stm32wbax/hci_if/linklayer_plat_adapt.c)
- [soc/st/stm32/stm32wbax/hci_if/sys_wireless_plat.c](soc/st/stm32/stm32wbax/hci_if/sys_wireless_plat.c)
- [subsys/bluetooth/controller/ll_sw/openisa/lll/lll.c](subsys/bluetooth/controller/ll_sw/openisa/lll/lll.c)
- [subsys/net/lib/http/CMakeLists.txt](subsys/net/lib/http/CMakeLists.txt)
- [subsys/net/lib/http/Kconfig](subsys/net/lib/http/Kconfig)
- [subsys/net/lib/http/headers/server_internal.h](subsys/net/lib/http/headers/server_internal.h)
- [subsys/net/lib/http/http_server_core.c](subsys/net/lib/http/http_server_core.c)
- [subsys/net/lib/http/http_server_http1.c](subsys/net/lib/http/http_server_http1.c)
- [subsys/net/lib/http/http_server_http2.c](subsys/net/lib/http/http_server_http2.c)
- [subsys/net/lib/http/http_server_http3.c](subsys/net/lib/http/http_server_http3.c)
- [subsys/net/lib/http/http_server_ws.c](subsys/net/lib/http/http_server_ws.c)
- [subsys/portability/posix/c_lib_ext/getentropy.c](subsys/portability/posix/c_lib_ext/getentropy.c)
- [subsys/random/random_entropy_device.c](subsys/random/random_entropy_device.c)
- [subsys/secure_storage/CMakeLists.txt](subsys/secure_storage/CMakeLists.txt)
- [subsys/secure_storage/include/internal/zephyr/secure_storage/its/common.h](subsys/secure_storage/include/internal/zephyr/secure_storage/its/common.h)
- [subsys/secure_storage/include/psa/internal_trusted_storage.h](subsys/secure_storage/include/psa/internal_trusted_storage.h)
- [subsys/secure_storage/src/its/transform/aead.c](subsys/secure_storage/src/its/transform/aead.c)
- [tests/bluetooth/host/crypto/CMakeLists.txt](tests/bluetooth/host/crypto/CMakeLists.txt)
- [tests/bluetooth/mesh/brg/CMakeLists.txt](tests/bluetooth/mesh/brg/CMakeLists.txt)
- [tests/bluetooth/mesh/delayable_msg/CMakeLists.txt](tests/bluetooth/mesh/delayable_msg/CMakeLists.txt)
- [tests/bluetooth/mesh/net/CMakeLists.txt](tests/bluetooth/mesh/net/CMakeLists.txt)
- [tests/bluetooth/mesh/rpl/CMakeLists.txt](tests/bluetooth/mesh/rpl/CMakeLists.txt)
- [tests/crypto/crypto_hash/prj_mtls_shim.conf](tests/crypto/crypto_hash/prj_mtls_shim.conf)
- [tests/net/lib/http_server/core/prj.conf](tests/net/lib/http_server/core/prj.conf)
- [tests/net/lib/http_server/crime/prj.conf](tests/net/lib/http_server/crime/prj.conf)
- [tests/net/lib/http_server/h3/CMakeLists.txt](tests/net/lib/http_server/h3/CMakeLists.txt)
- [tests/net/lib/http_server/h3/prj.conf](tests/net/lib/http_server/h3/prj.conf)
- [tests/net/lib/http_server/h3/sections-rom.ld](tests/net/lib/http_server/h3/sections-rom.ld)
- [tests/net/lib/http_server/h3/src/main.c](tests/net/lib/http_server/h3/src/main.c)
- [tests/net/lib/http_server/h3/testcase.yaml](tests/net/lib/http_server/h3/testcase.yaml)
- [tests/net/lib/http_server/tls/prj.conf](tests/net/lib/http_server/tls/prj.conf)
- [tests/net/lib/lwm2m/interop/prj.conf](tests/net/lib/lwm2m/interop/prj.conf)
- [tests/net/lib/lwm2m/lwm2m_engine/CMakeLists.txt](tests/net/lib/lwm2m/lwm2m_engine/CMakeLists.txt)
- [tests/net/lib/ssh/ssh_server/prj.conf](tests/net/lib/ssh/ssh_server/prj.conf)
- [tests/net/lib/wifi_credentials_backend_psa/CMakeLists.txt](tests/net/lib/wifi_credentials_backend_psa/CMakeLists.txt)
- [tests/net/socket/tls/prj.conf](tests/net/socket/tls/prj.conf)
- [tests/net/socket/tls_configurations/prj.conf](tests/net/socket/tls_configurations/prj.conf)

</details>



## Purpose and Scope

The Hawkbit FOTA System provides HTTP-based firmware-over-the-air (FOTA) update capability for Zephyr devices by integrating with Eclipse hawkBit update servers. This system implements the hawkBit Direct Device Integration (DDI) API protocol with SHA-256 integrity verification and A/B image update support through MCUboot integration.

This page covers the hawkBit client implementation in Zephyr. For MCUboot bootloader integration details, see page 9.1. For the State Machine Framework (SMF) used by hawkBit's state machine, refer to external SMF documentation.

Sources: [subsys/net/lib/http/http_server_core.c:29-61](), [subsys/net/lib/http/Kconfig:42-53]()

## System Architecture

The hawkBit subsystem consists of several interconnected components that manage the complete firmware update lifecycle, from polling the server for updates to downloading and installing new firmware images.

### Core Components

```mermaid
graph TB
    subgraph "Application Layer"
        APP["Application Code"]
        AUTOHANDLER["Autohandler Thread<br/>CONFIG_HAWKBIT_AUTOHANDLER"]
        SHELL["Shell Commands<br/>CONFIG_HAWKBIT_SHELL"]
    end
    
    subgraph "hawkBit Client (subsys/mgmt/hawkbit)"
        SMF["State Machine<br/>hawkbit_states[]<br/>enum hawkbit_state"]
        CTX["Context<br/>struct hawkbit_context<br/>struct hawkbit_config"]
        PARSER["JSON Parser<br/>json_*_descr"]
        DEVICE["Device Info<br/>hawkbit_device.h"]
        FIRMWARE["Firmware Mgmt<br/>hawkbit_firmware.h"]
    end
    
    subgraph "Network Layer"
        HTTP["HTTP Client<br/>CONFIG_HTTP_CLIENT"]
        TLS["TLS<br/>CONFIG_NET_SOCKETS_SOCKOPT_TLS"]
        SOCK["BSD Sockets<br/>NET_SOCKETS"]
    end
    
    subgraph "Storage Layer"
        FLASH["Flash Driver<br/>flash_img_context"]
        SETTINGS["Settings<br/>hawkbit_settings_set"]
        MCUBOOT["MCUboot<br/>boot_is_img_confirmed<br/>boot_write_img_confirmed"]
    end
    
    subgraph "hawkBit Server"
        SERVER["Eclipse hawkBit<br/>DDI API Endpoints"]
    end
    
    APP --> AUTOHANDLER
    APP --> SHELL
    AUTOHANDLER --> SMF
    SHELL --> SMF
    
    SMF --> CTX
    SMF --> PARSER
    SMF --> DEVICE
    SMF --> FIRMWARE
    
    CTX --> HTTP
    HTTP --> TLS
    TLS --> SOCK
    
    FIRMWARE --> FLASH
    CTX --> SETTINGS
    FIRMWARE --> MCUBOOT
    
    SOCK --> SERVER
    
    style SMF fill:#f9f9f9
    style CTX fill:#f9f9f9
    style SERVER fill:#e6f3ff
```

Sources: [subsys/net/lib/http/http_server_core.c:50-61](), [subsys/net/lib/http/Kconfig:42-53]()

### Key Data Structures

The hawkBit subsystem maintains state through several critical data structures:

| Structure | Purpose | Location |
|-----------|---------|----------|
| `struct hawkbit_config` | Server address, port, security tokens, action ID | `subsys/mgmt/hawkbit/hawkbit.c` |
| `struct hawkbit_context` | Socket, response buffer, download state, JSON action ID | `subsys/mgmt/hawkbit/hawkbit.c` |
| `struct hawkbit_download` | Download progress tracking, file hash, size | `subsys/mgmt/hawkbit/hawkbit.c` |
| `struct s_object` | SMF context, hawkbit_context, device ID | `subsys/mgmt/hawkbit/hawkbit.c` |
| `union hawkbit_results` | Parsed JSON responses (deployment, control) | `subsys/mgmt/hawkbit/hawkbit.c` |

Sources: [subsys/net/lib/http/http_server_core.c:50-61](), [include/zephyr/net/http/server.h:210-217]()

## State Machine Workflow

The hawkBit client uses the State Machine Framework (SMF) to manage the update workflow. The state machine defines eight distinct states that handle different phases of the update process.

### State Definitions

```mermaid
stateDiagram-v2
    [*] --> S_HAWKBIT_START
    S_HAWKBIT_START --> S_HAWKBIT_HTTP: Initialize
    S_HAWKBIT_HTTP --> S_HAWKBIT_PROBE: Connect
    S_HAWKBIT_PROBE --> S_HAWKBIT_CONFIG_DEVICE: Server requests config
    S_HAWKBIT_PROBE --> S_HAWKBIT_CANCEL: Cancel action pending
    S_HAWKBIT_PROBE --> S_HAWKBIT_PROBE_DEPLOYMENT_BASE: Update available
    S_HAWKBIT_PROBE --> S_HAWKBIT_HTTP: No action / Poll sleep
    
    S_HAWKBIT_CONFIG_DEVICE --> S_HAWKBIT_REPORT: Config sent
    S_HAWKBIT_CANCEL --> S_HAWKBIT_REPORT: Cancel acknowledged
    
    S_HAWKBIT_PROBE_DEPLOYMENT_BASE --> S_HAWKBIT_DOWNLOAD: Deployment details parsed
    S_HAWKBIT_DOWNLOAD --> S_HAWKBIT_REPORT: Download complete
    S_HAWKBIT_DOWNLOAD --> S_HAWKBIT_TERMINATE: Download failed
    
    S_HAWKBIT_REPORT --> S_HAWKBIT_HTTP: Success reported
    S_HAWKBIT_REPORT --> S_HAWKBIT_TERMINATE: Reboot after success
    
    S_HAWKBIT_HTTP --> S_HAWKBIT_TERMINATE: Error
    S_HAWKBIT_TERMINATE --> [*]
```

Sources: [subsys/net/lib/http/http_server_core.c:64-65](), [subsys/net/lib/http/http_server_http3.c:118-216]()

### State Functions

Each state in the machine is represented by entry, run, and exit actions:

| State | Purpose |
|-------|---------|
| `S_HAWKBIT_START` | Initial state |
| `S_HAWKBIT_HTTP` | Establish HTTP connection |
| `S_HAWKBIT_PROBE` | Poll server for actions |
| `S_HAWKBIT_CONFIG_DEVICE` | Send device configuration |
| `S_HAWKBIT_CANCEL` | Acknowledge cancellation |
| `S_HAWKBIT_PROBE_DEPLOYMENT_BASE` | Parse deployment details |
| `S_HAWKBIT_DOWNLOAD` | Download firmware chunks |
| `S_HAWKBIT_REPORT` | Report status to server |
| `S_HAWKBIT_TERMINATE` | Final state |

Sources: [subsys/net/lib/http/http_server_core.c:82-87](), [subsys/net/lib/http/http_server_http3.c:30-77]()

## Communication Protocol

### DDI API Endpoints

The hawkBit client communicates with the server using specific REST API endpoints as defined by the DDI specification:

```mermaid
graph LR
    CLIENT["hawkBit Client"]
    
    subgraph "DDI API Endpoints"
        BASE["/{tenant}/controller/v1/{controllerId}"]
        CONFIG["/{tenant}/controller/v1/{controllerId}/configData"]
        CANCEL["/{tenant}/controller/v1/{controllerId}/cancelAction/{actionId}"]
        DEPLOY["/{tenant}/controller/v1/{controllerId}/deploymentBase/{actionId}"]
        FEEDBACK["/{tenant}/controller/v1/{controllerId}/deploymentBase/{actionId}/feedback"]
        DOWNLOAD["/{tenant}/controller/v1/{controllerId}/softwaremodules/..."]
    end
    
    CLIENT -->|"GET<br/>Poll for actions"| BASE
    CLIENT -->|"PUT<br/>Send config data"| CONFIG
    CLIENT -->|"POST<br/>Confirm cancel"| CANCEL
    CLIENT -->|"GET<br/>Fetch deployment"| DEPLOY
    CLIENT -->|"POST<br/>Report status"| FEEDBACK
    CLIENT -->|"GET<br/>Download artifact"| DOWNLOAD
```

Sources: [subsys/net/lib/http/http_server_http3.c:34-42](), [subsys/net/lib/http/http_server_http3.c:48-53]()

### JSON Response Parsing

The client uses Zephyr's JSON library with descriptor arrays to parse server responses:

```mermaid
graph TD
    RESPONSE["HTTP Response<br/>response_data buffer"]
    
    subgraph "JSON Descriptors"
        CTL["json_ctl_res_descr<br/>Control response<br/>polling config + links"]
        DEP["json_dep_res_descr<br/>Deployment response<br/>chunks + artifacts"]
        CFG["json_cfg_descr<br/>Config data<br/>mode + VIN"]
        STATUS["json_status_descr<br/>Status result<br/>execution + finished"]
    end
    
    RESPONSE -->|"json_obj_parse"| CTL
    RESPONSE -->|"json_obj_parse"| DEP
    RESPONSE -->|"json_obj_parse"| CFG
    RESPONSE -->|"json_obj_parse"| STATUS
```

Sources: [subsys/net/lib/http/http_server_http3.c:30-32](), [subsys/net/lib/http/http_server_http3.c:123-216]()

## Configuration and Security

### Authentication Modes

The hawkBit client supports three DDI authentication modes:

| Mode | Description | Token Location |
|------|-------------|----------------|
| No Security | No authentication (deprecated) | None |
| Target Token | Per-device unique token | `Authorization: TargetToken <token>` |
| Gateway Token | Shared tenant-wide token | `Authorization: GatewayToken <token>` |

Sources: [modules/mbedtls/Kconfig.mbedtls:146-159](), [modules/mbedtls/Kconfig.ciphersuites:127-148]()

### TLS Configuration

When `CONFIG_NET_SOCKETS_SOCKOPT_TLS` is enabled, the client establishes secure connections:

```mermaid
graph LR
    subgraph "TLS Setup"
        CERT["Certificate Tag"]
        SOCK["Socket Options<br/>TLS_SEC_TAG_LIST"]
        VERIFY["TLS_PEER_VERIFY<br/>TLS_DTLS_ROLE_CLIENT"]
    end
    
    CERT --> SOCK
    SOCK --> VERIFY
    VERIFY --> CONNECTION["Secure Connection"]
```

Sources: [subsys/net/lib/http/http_server_core.c:133-155](), [modules/mbedtls/configs/config-mbedtls.h:28-36]()

## Firmware Download and Installation

### Download Process

The download state manages firmware artifact retrieval with integrity verification:

```mermaid
sequenceDiagram
    participant SM as State Machine
    participant HTTP as HTTP Client
    participant FLASH as Flash Image Context
    participant VERIFY as SHA-256 Verifier
    
    SM->>SM: Parse deployment response
    SM->>SM: Extract artifact URL + hash
    SM->>HTTP: GET artifact URL
    
    loop Download chunks
        HTTP->>SM: Receive chunk
        SM->>FLASH: Write to secondary slot
    end
    
    HTTP->>SM: Download complete
    SM->>VERIFY: Compute SHA-256
    VERIFY->>SM: Compare with expected hash
```

Sources: [subsys/net/lib/http/http_server_http3.c:105-116](), [modules/mbedtls/Kconfig.tf-psa-crypto:72-88]()

## MCUboot Integration

### Image Confirmation

The hawkBit client integrates with MCUboot for dual-slot firmware updates. The confirmation ensures the current running image is marked permanent, preventing rollback on next boot.

Sources: [modules/mbedtls/legacy_support.cmake:11-18](), [subsys/net/lib/http/Kconfig:115-118]()

### Reboot Behavior

After successful firmware installation and reporting, the device reboots based on configuration (Warm, Cold, or None). The reboot occurs after the state machine successfully reports completion to the server, ensuring the server is notified before device restart.

Sources: [subsys/net/lib/http/http_server_core.c:44-49](), [subsys/net/lib/http/http_server_http3.c:54-72]()

## Event System

Applications can register callbacks for hawkBit lifecycle events (Check, No Update, Update Available, Progress, Done, Error).

Sources: [include/zephyr/net/http/server.h:174-183](), [include/zephyr/net/http/server.h:193-216]()

## Runtime Configuration API

### Configuration Management

Applications can dynamically configure hawkBit parameters including server address, port, security tokens, and device attributes.

Sources: [subsys/net/lib/http/http_server_core.c:170-188](), [include/zephyr/net/http/server.h:38-50]()

### Device Identity

Device identification can be customized using hardware-based unique identifiers (Hardware Info ID) or application-provided custom IDs.

Sources: [subsys/net/lib/http/http_server_core.c:123-131](), [subsys/net/lib/http/http_server_http3.c:78-96]()

---

# Page: Flash Partitioning and Storage

# Flash Partitioning and Storage

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [boards/nxp/frdm_mcxe247/frdm_mcxe247.dts](boards/nxp/frdm_mcxe247/frdm_mcxe247.dts)
- [boards/nxp/frdm_mcxw23/frdm_mcxw23_common.dtsi](boards/nxp/frdm_mcxw23/frdm_mcxw23_common.dtsi)
- [boards/nxp/frdm_mcxw70/frdm_mcxw70.dts](boards/nxp/frdm_mcxw70/frdm_mcxw70.dts)
- [boards/nxp/frdm_mcxw71/frdm_mcxw71.dts](boards/nxp/frdm_mcxw71/frdm_mcxw71.dts)
- [boards/nxp/frdm_mcxw72/frdm_mcxw72.dts](boards/nxp/frdm_mcxw72/frdm_mcxw72.dts)
- [boards/nxp/lpcxpresso55s16/lpcxpresso55s16_common.dtsi](boards/nxp/lpcxpresso55s16/lpcxpresso55s16_common.dtsi)
- [boards/nxp/lpcxpresso55s28/lpcxpresso55s28_common.dtsi](boards/nxp/lpcxpresso55s28/lpcxpresso55s28_common.dtsi)
- [boards/nxp/lpcxpresso55s69/lpcxpresso55s69.dtsi](boards/nxp/lpcxpresso55s69/lpcxpresso55s69.dtsi)
- [boards/nxp/mcxw23_evk/mcxw23_evk_common.dtsi](boards/nxp/mcxw23_evk/mcxw23_evk_common.dtsi)
- [boards/nxp/mcxw72_evk/mcxw72_evk.dts](boards/nxp/mcxw72_evk/mcxw72_evk.dts)
- [boards/nxp/mimxrt1040_evk/mimxrt1040_evk.dts](boards/nxp/mimxrt1040_evk/mimxrt1040_evk.dts)
- [boards/nxp/mimxrt1050_evk/mimxrt1050_evk.dtsi](boards/nxp/mimxrt1050_evk/mimxrt1050_evk.dtsi)
- [boards/nxp/mimxrt1050_evk/mimxrt1050_evk_mimxrt1052_hyperflash.dts](boards/nxp/mimxrt1050_evk/mimxrt1050_evk_mimxrt1052_hyperflash.dts)
- [boards/nxp/mimxrt1060_evk/mimxrt1060_evk_mimxrt1062_hyperflash.dts](boards/nxp/mimxrt1060_evk/mimxrt1060_evk_mimxrt1062_hyperflash.dts)
- [boards/nxp/mimxrt1062_fmurt6/mimxrt1062_fmurt6.dts](boards/nxp/mimxrt1062_fmurt6/mimxrt1062_fmurt6.dts)
- [boards/nxp/mimxrt1160_evk/mimxrt1160_evk.dtsi](boards/nxp/mimxrt1160_evk/mimxrt1160_evk.dtsi)
- [boards/nxp/mimxrt1170_evk/mimxrt1170_evk.dtsi](boards/nxp/mimxrt1170_evk/mimxrt1170_evk.dtsi)
- [boards/nxp/mimxrt1170_evk/mimxrt1170_evk_mimxrt1176_cm7.dts](boards/nxp/mimxrt1170_evk/mimxrt1170_evk_mimxrt1176_cm7.dts)
- [boards/nxp/mimxrt1170_evk/mimxrt1170_evk_mimxrt1176_cm7_B.overlay](boards/nxp/mimxrt1170_evk/mimxrt1170_evk_mimxrt1176_cm7_B.overlay)
- [boards/nxp/mimxrt595_evk/mimxrt595_evk_mimxrt595s_cm33.dts](boards/nxp/mimxrt595_evk/mimxrt595_evk_mimxrt595s_cm33.dts)
- [boards/nxp/mimxrt685_evk/mimxrt685_evk_mimxrt685s_cm33.dts](boards/nxp/mimxrt685_evk/mimxrt685_evk_mimxrt685s_cm33.dts)
- [boards/nxp/rd_rw612_bga/rd_rw612_bga.dtsi](boards/nxp/rd_rw612_bga/rd_rw612_bga.dtsi)
- [boards/nxp/vmu_rt1170/vmu_rt1170-pinctrl.dtsi](boards/nxp/vmu_rt1170/vmu_rt1170-pinctrl.dtsi)
- [boards/nxp/vmu_rt1170/vmu_rt1170.dtsi](boards/nxp/vmu_rt1170/vmu_rt1170.dtsi)
- [boards/nxp/vmu_rt1170/vmu_rt1170_mimxrt1176_cm4.dts](boards/nxp/vmu_rt1170/vmu_rt1170_mimxrt1176_cm4.dts)
- [boards/nxp/vmu_rt1170/vmu_rt1170_mimxrt1176_cm7.dts](boards/nxp/vmu_rt1170/vmu_rt1170_mimxrt1176_cm7.dts)
- [boards/nxp/vmu_rt1170/vmu_rt1170_mimxrt1176_cm7_defconfig](boards/nxp/vmu_rt1170/vmu_rt1170_mimxrt1176_cm7_defconfig)
- [boards/st/nucleo_n657x0_q/nucleo_n657x0_q_stm32n657xx_sb.dts](boards/st/nucleo_n657x0_q/nucleo_n657x0_q_stm32n657xx_sb.dts)
- [boards/st/stm32n6570_dk/stm32n6570_dk_stm32n657xx_fsbl.dts](boards/st/stm32n6570_dk/stm32n6570_dk_stm32n657xx_fsbl.dts)
- [boards/st/stm32n6570_dk/stm32n6570_dk_stm32n657xx_sb.dts](boards/st/stm32n6570_dk/stm32n6570_dk_stm32n657xx_sb.dts)
- [doc/services/storage/nvs/nvs.rst](doc/services/storage/nvs/nvs.rst)
- [doc/services/storage/zms/zms.rst](doc/services/storage/zms/zms.rst)
- [drivers/flash/Kconfig.stm32_xspi](drivers/flash/Kconfig.stm32_xspi)
- [drivers/flash/flash_mcux_flexspi_hyperflash.c](drivers/flash/flash_mcux_flexspi_hyperflash.c)
- [drivers/flash/flash_mcux_flexspi_nor.c](drivers/flash/flash_mcux_flexspi_nor.c)
- [drivers/flash/flash_stm32_ospi.c](drivers/flash/flash_stm32_ospi.c)
- [drivers/flash/flash_stm32_qspi.c](drivers/flash/flash_stm32_qspi.c)
- [drivers/flash/flash_stm32_xspi.c](drivers/flash/flash_stm32_xspi.c)
- [drivers/flash/flash_stm32_xspi.h](drivers/flash/flash_stm32_xspi.h)
- [drivers/flash/flash_stm32h7x.c](drivers/flash/flash_stm32h7x.c)
- [drivers/ieee802154/Kconfig.mcxw](drivers/ieee802154/Kconfig.mcxw)
- [drivers/ieee802154/ieee802154_mcxw.c](drivers/ieee802154/ieee802154_mcxw.c)
- [drivers/ieee802154/ieee802154_mcxw_utils.c](drivers/ieee802154/ieee802154_mcxw_utils.c)
- [drivers/memc/Kconfig.stm32](drivers/memc/Kconfig.stm32)
- [drivers/memc/memc_stm32_xspi_psram.c](drivers/memc/memc_stm32_xspi_psram.c)
- [drivers/mspi/mspi_stm32.h](drivers/mspi/mspi_stm32.h)
- [drivers/mspi/mspi_stm32_ospi.c](drivers/mspi/mspi_stm32_ospi.c)
- [drivers/mspi/mspi_stm32_qspi.c](drivers/mspi/mspi_stm32_qspi.c)
- [drivers/mspi/mspi_stm32_xspi.c](drivers/mspi/mspi_stm32_xspi.c)
- [dts/bindings/flash_controller/st,stm32-xspi-nor.yaml](dts/bindings/flash_controller/st,stm32-xspi-nor.yaml)
- [dts/bindings/misc/nxp,mcxw-hw-params.yaml](dts/bindings/misc/nxp,mcxw-hw-params.yaml)
- [dts/bindings/mtd/nxp,imx-flexspi-hyperflash.yaml](dts/bindings/mtd/nxp,imx-flexspi-hyperflash.yaml)
- [dts/bindings/mtd/nxp,imx-flexspi-nor.yaml](dts/bindings/mtd/nxp,imx-flexspi-nor.yaml)
- [dts/bindings/mtd/nxp,mcxw-ifr.yaml](dts/bindings/mtd/nxp,mcxw-ifr.yaml)
- [dts/bindings/ospi/st,stm32-ospi.yaml](dts/bindings/ospi/st,stm32-ospi.yaml)
- [dts/bindings/xspi/st,stm32-xspim.yaml](dts/bindings/xspi/st,stm32-xspim.yaml)
- [include/zephyr/kvss/nvs.h](include/zephyr/kvss/nvs.h)
- [include/zephyr/kvss/zms.h](include/zephyr/kvss/zms.h)
- [samples/net/openthread/shell/README.rst](samples/net/openthread/shell/README.rst)
- [samples/net/openthread/shell/boards/frdm_mcxw70.conf](samples/net/openthread/shell/boards/frdm_mcxw70.conf)
- [samples/net/openthread/shell/boards/frdm_mcxw70.overlay](samples/net/openthread/shell/boards/frdm_mcxw70.overlay)
- [samples/net/openthread/shell/boards/frdm_mcxw71.conf](samples/net/openthread/shell/boards/frdm_mcxw71.conf)
- [samples/net/openthread/shell/boards/frdm_mcxw71.overlay](samples/net/openthread/shell/boards/frdm_mcxw71.overlay)
- [samples/net/openthread/shell/boards/frdm_mcxw72.conf](samples/net/openthread/shell/boards/frdm_mcxw72.conf)
- [samples/net/openthread/shell/boards/mcxw72_evk.conf](samples/net/openthread/shell/boards/mcxw72_evk.conf)
- [samples/net/openthread/shell/sample.yaml](samples/net/openthread/shell/sample.yaml)
- [samples/subsys/kvss/kvss.rst](samples/subsys/kvss/kvss.rst)
- [samples/subsys/kvss/nvs/CMakeLists.txt](samples/subsys/kvss/nvs/CMakeLists.txt)
- [samples/subsys/kvss/nvs/Kconfig](samples/subsys/kvss/nvs/Kconfig)
- [samples/subsys/kvss/nvs/README.rst](samples/subsys/kvss/nvs/README.rst)
- [samples/subsys/kvss/nvs/boards/b_u585i_iot02a.overlay](samples/subsys/kvss/nvs/boards/b_u585i_iot02a.overlay)
- [samples/subsys/kvss/nvs/boards/disco_l475_iot1.overlay](samples/subsys/kvss/nvs/boards/disco_l475_iot1.overlay)
- [samples/subsys/kvss/nvs/boards/esp32_devkitc_procpu.conf](samples/subsys/kvss/nvs/boards/esp32_devkitc_procpu.conf)
- [samples/subsys/kvss/nvs/src/main.c](samples/subsys/kvss/nvs/src/main.c)
- [samples/subsys/kvss/zms/src/main.c](samples/subsys/kvss/zms/src/main.c)
- [samples/subsys/kvss/zms/zms_cycle_count/CMakeLists.txt](samples/subsys/kvss/zms/zms_cycle_count/CMakeLists.txt)
- [samples/subsys/kvss/zms/zms_cycle_count/README.rst](samples/subsys/kvss/zms/zms_cycle_count/README.rst)
- [samples/subsys/kvss/zms/zms_cycle_count/prj.conf](samples/subsys/kvss/zms/zms_cycle_count/prj.conf)
- [samples/subsys/kvss/zms/zms_cycle_count/sample.yaml](samples/subsys/kvss/zms/zms_cycle_count/sample.yaml)
- [samples/subsys/kvss/zms/zms_cycle_count/src/main.c](samples/subsys/kvss/zms/zms_cycle_count/src/main.c)
- [soc/st/stm32/common/CMakeLists.txt](soc/st/stm32/common/CMakeLists.txt)
- [soc/st/stm32/common/Kconfig](soc/st/stm32/common/Kconfig)
- [subsys/kvss/nvs/nvs.c](subsys/kvss/nvs/nvs.c)
- [subsys/kvss/nvs/nvs_priv.h](subsys/kvss/nvs/nvs_priv.h)
- [subsys/kvss/zms/Kconfig](subsys/kvss/zms/Kconfig)
- [subsys/kvss/zms/zms.c](subsys/kvss/zms/zms.c)
- [subsys/kvss/zms/zms_priv.h](subsys/kvss/zms/zms_priv.h)
- [subsys/secure_storage/src/its/store/zms.c](subsys/secure_storage/src/its/store/zms.c)
- [subsys/settings/Kconfig](subsys/settings/Kconfig)
- [subsys/settings/include/settings/settings_nvs.h](subsys/settings/include/settings/settings_nvs.h)
- [subsys/settings/include/settings/settings_zms.h](subsys/settings/include/settings/settings_zms.h)
- [subsys/settings/src/settings_nvs.c](subsys/settings/src/settings_nvs.c)
- [subsys/settings/src/settings_zms.c](subsys/settings/src/settings_zms.c)
- [tests/subsys/fs/littlefs/boards/mimxrt1050_evk_mimxrt1052_hyperflash.overlay](tests/subsys/fs/littlefs/boards/mimxrt1050_evk_mimxrt1052_hyperflash.overlay)
- [tests/subsys/kvss/nvs/boards/native_sim_gc_pack.overlay](tests/subsys/kvss/nvs/boards/native_sim_gc_pack.overlay)
- [tests/subsys/kvss/nvs/src/main.c](tests/subsys/kvss/nvs/src/main.c)
- [tests/subsys/kvss/nvs/testcase.yaml](tests/subsys/kvss/nvs/testcase.yaml)
- [tests/subsys/kvss/zms/boards/qemu_x86_mcxw71.overlay](tests/subsys/kvss/zms/boards/qemu_x86_mcxw71.overlay)
- [tests/subsys/kvss/zms/prj.conf](tests/subsys/kvss/zms/prj.conf)
- [tests/subsys/kvss/zms/src/main.c](tests/subsys/kvss/zms/src/main.c)
- [tests/subsys/kvss/zms/testcase.yaml](tests/subsys/kvss/zms/testcase.yaml)

</details>



## Purpose and Scope

This document describes Zephyr's flash partitioning and storage subsystems, which manage the organization and access of non-volatile memory regions. Flash partitioning divides physical flash memory into logical regions defined in devicetree, while storage abstractions provide APIs for persistent data management. This system underpins firmware updates, configuration storage, and filesystem integration.

For bootloader integration and image slot management, see [MCUboot Bootloader Integration](#9.1). For over-the-air firmware updates, see [Hawkbit FOTA System](#9.2). For devicetree hardware description, see [Device Tree System](#2.3).

## Flash Partition Architecture

### Devicetree-Based Partition Definition

Flash partitions are defined as child nodes of flash controller devicetree nodes using the `fixed-partitions` compatible string [boards/nxp/frdm_mcxw70/frdm_mcxw70.dts:119-120](). Each partition specifies a memory region with a fixed address offset and size via the `reg` property [boards/nxp/frdm_mcxw70/frdm_mcxw70.dts:124-127]().

**Standard Partition Types:**

| Partition Type | Label Pattern | Purpose |
|---------------|---------------|---------|
| Bootloader | `mcuboot`, `boot_partition` | First-stage bootloader code |
| Primary Slot | `image-0`, `slot0_partition` | Active application image |
| Secondary Slot | `image-1`, `slot1_partition` | Update candidate image |
| Storage | `storage`, `storage_partition` | Persistent configuration/data [boards/nxp/frdm_mcxw70/frdm_mcxw70.dts:124-127]() |

**Flash Partition Layout Diagram**

```mermaid
graph TB
    subgraph Flash["Physical Flash Memory"]
        direction TB
        Boot["Boot Partition<br/>mcuboot<br/>0x00000-0x0C000"]
        Slot0["Primary Slot<br/>image-0<br/>Active Image"]
        Slot1["Secondary Slot<br/>image-1<br/>Update Staging"]
        Storage["Storage Partition<br/>storage<br/>NVS/ZMS Data"]
    end
    
    Boot --> Slot0
    Slot0 --> Slot1
    Slot1 --> Storage
    
    Storage -.->|"NVS/ZMS/LittleFS"| StorageData["Persistent Data"]
```
Sources: [boards/nxp/frdm_mcxw70/frdm_mcxw70.dts:118-142]()

## Flash Map Subsystem

### Partition Address Resolution

The flash map subsystem resolves partition definitions from devicetree into absolute physical addresses and device handles. At runtime, the `flash_area` structure represents a specific partition [tests/subsys/kvss/zms/src/main.c:45-52]().

**Partition Access Pattern:**

```c
// Open partition for access
const struct flash_area *fa;
int rc = flash_area_open(TEST_ZMS_AREA_ID, &fa); // tests/subsys/kvss/zms/src/main.c:51

// Read/write/erase operations
rc = flash_area_read(fa, offset, buffer, len);
rc = flash_area_write(fa, offset, data, len);
rc = flash_area_erase(fa, offset, len); // tests/subsys/kvss/zms/src/main.c:141

// Close partition
flash_area_close(fa); // tests/subsys/kvss/zms/src/main.c:144
```

### Partition Identification Flow

```mermaid
graph LR
    DTS["Devicetree<br/>Partition Node"] --> DTMacro["DT_MTD_FROM_PARTITION"]
    DTMacro --> FlashDev["struct device<br/>Flash Controller"]
    FlashDev --> FlashMap["flash_map API<br/>flash_area_open"]
    FlashMap --> FlashArea["struct flash_area<br/>offset<br/>size"]
    
    FlashArea -.->|"Provides info to"| ZMS["ZMS / NVS FS"]
```
Sources: [tests/subsys/kvss/zms/src/main.c:21-23](), [tests/subsys/kvss/zms/src/main.c:51-60]()

## External Flash Controllers (QSPI/OSPI/XSPI)

STM32 microcontrollers integrate specialized controllers for external NOR flash. These drivers support indirect command modes and memory-mapped execution.

### Controller Implementation Patterns
The drivers utilize vendor HALs (e.g., `HAL_XSPI`, `HAL_OSPI`) to manage hardware registers and command sequences [drivers/flash/flash_stm32_xspi.c:74](), [drivers/flash/flash_stm32_ospi.c:205]().

**Key Features:**
- **SFDP Parsing**: Automatic detection of flash parameters using JEDEC JESD216 [drivers/flash/flash_stm32_xspi.c:29]().
- **Memory-Mapped Mode**: Flash appears in the CPU address space for XIP [drivers/mspi/mspi_stm32_xspi.c:123-129]().
- **DMA Integration**: Offloads bulk data transfers to the DMA controller [drivers/flash/flash_stm32_xspi.c:103]().

**XSPI Command Preparation:**
```c
static XSPI_RegularCmdTypeDef xspi_prepare_cmd(const uint8_t transfer_mode, const uint8_t transfer_rate)
{
    XSPI_RegularCmdTypeDef cmd_tmp = {
        .OperationType = HAL_XSPI_OPTYPE_COMMON_CFG,
        .InstructionWidth = (transfer_mode == XSPI_OCTO_MODE) ? HAL_XSPI_INSTRUCTION_16_BITS : HAL_XSPI_INSTRUCTION_8_BITS,
        .AddressWidth = HAL_XSPI_ADDRESS_32_BITS,
        // ...
    };
    return cmd_tmp;
}
```
Sources: [drivers/flash/flash_stm32_xspi.c:164-220](), [drivers/mspi/mspi_stm32_ospi.c:128-177]()

## Storage Abstractions

### Zephyr Memory Storage (ZMS)
ZMS is a wear-leveling storage system designed for high-density flash. It uses Allocation Table Entries (ATE) to track data locations [subsys/kvss/zms/zms.c:23-24]().

**ZMS Operational Flow:**
```mermaid
sequenceDiagram
    participant App as Application
    participant ZMS as ZMS Subsystem
    participant Cache as Lookup Cache
    participant Flash as Flash Driver

    App->>ZMS: zms_write(id, data, len)
    ZMS->>ZMS: Calculate ATE for new data
    ZMS->>Flash: flash_write(data)
    ZMS->>Flash: flash_write(ATE)
    ZMS->>Cache: zms_lookup_cache_update(id, addr)
    
    App->>ZMS: zms_read(id)
    ZMS->>Cache: zms_lookup_cache_addr(id)
    Cache-->>ZMS: Returns physical address
    ZMS->>Flash: flash_read(addr)
```
Sources: [subsys/kvss/zms/zms.c:105-119](), [subsys/kvss/zms/zms.c:182](), [include/zephyr/kvss/zms.h:160-182]()

### Non-Volatile Storage (NVS)
NVS is a lightweight key-value store optimized for small internal flash regions. It distributes writes across sectors to ensure even wear [subsys/kvss/nvs/nvs.c:1-18]().

**Key NVS Structures:**
- `struct nvs_fs`: File system state including `ate_wra` (ATE write address) and `data_wra` (data write address) [subsys/kvss/nvs/nvs.c:241-264]().
- `struct nvs_ate`: Allocation Table Entry describing an entry's ID, offset, and length [subsys/kvss/nvs/nvs.c:20-22]().

**NVS Write Implementation:**
NVS writes data followed by an ATE at the end of the sector, growing toward each other [subsys/kvss/nvs/nvs.c:229-244]().
```c
static int nvs_flash_ate_wrt(struct nvs_fs *fs, const struct nvs_ate *entry)
{
    int rc = nvs_flash_al_wrt(fs, fs->ate_wra, entry, sizeof(struct nvs_ate));
    fs->ate_wra -= nvs_al_size(fs, sizeof(struct nvs_ate));
    return rc;
}
```
Sources: [subsys/kvss/nvs/nvs.c:229-244](), [include/zephyr/kvss/nvs.h:13-15]()

## Comparison of Storage Backends

| Feature | NVS | ZMS |
|---------|-----|-----|
| **ID Width** | 16-bit | 32-bit or 64-bit [include/zephyr/kvss/zms.h:105-109]() |
| **Lookup** | Hash-based cache [subsys/kvss/nvs/nvs.c:26-39]() | Hash-based cache with collision handling [subsys/kvss/zms/zms.c:55-81]() |
| **Addressing** | 32-bit internal [subsys/kvss/nvs/nvs.c:44]() | 64-bit for high capacity [subsys/kvss/zms/zms.c:50-53]() |
| **CRC** | Optional per entry | Built-in data integrity |

## Hardware Integration: NXP MCXW

The MCXW series utilizes a Flash Management Unit (FMU) [boards/nxp/frdm_mcxw70/frdm_mcxw70.dts:144](). It also supports non-volatile memory (NVMEM) cells for hardware parameters like EUI64 addresses [drivers/ieee802154/ieee802154_mcxw.c:74-79]().

**NVMEM Cell Access:**
```c
#define EUI64_CELL ieee802154_eui64
static const struct nvmem_cell eui64_cell = NVMEM_CELL_GET_BY_NAME(DT_HW_PARAMS, EUI64_CELL);
```
Sources: [drivers/ieee802154/ieee802154_mcxw.c:74-79](), [boards/nxp/frdm_mcxw70/frdm_mcxw70.dts:144-146]()

---

# Page: Development Tools and Infrastructure

# Development Tools and Infrastructure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/SECURITY.md](.github/SECURITY.md)
- [.github/workflows/devicetree_checks.yml](.github/workflows/devicetree_checks.yml)
- [.github/workflows/hello_world_multiplatform.yaml](.github/workflows/hello_world_multiplatform.yaml)
- [.github/workflows/pylib_tests.yml](.github/workflows/pylib_tests.yml)
- [.github/workflows/scripts_tests.yml](.github/workflows/scripts_tests.yml)
- [.github/workflows/twister_tests.yml](.github/workflows/twister_tests.yml)
- [.github/workflows/west_cmds.yml](.github/workflows/west_cmds.yml)
- [.gitignore](.gitignore)
- [.ruff.toml](.ruff.toml)
- [cmake/modules/python.cmake](cmake/modules/python.cmake)
- [cmake/modules/west.cmake](cmake/modules/west.cmake)
- [doc/CMakeLists.txt](doc/CMakeLists.txt)
- [doc/Makefile](doc/Makefile)
- [doc/_static/css/custom.css](doc/_static/css/custom.css)
- [doc/_static/images/chatbot.webp](doc/_static/images/chatbot.webp)
- [doc/_static/js/.gitignore](doc/_static/js/.gitignore)
- [doc/_static/js/custom.js](doc/_static/js/custom.js)
- [doc/_templates/layout.html](doc/_templates/layout.html)
- [doc/conf.py](doc/conf.py)
- [doc/contribute/documentation/guidelines.rst](doc/contribute/documentation/guidelines.rst)
- [doc/develop/application/index.rst](doc/develop/application/index.rst)
- [doc/develop/getting_started/index.rst](doc/develop/getting_started/index.rst)
- [doc/develop/toolchains/zephyr_sdk.rst](doc/develop/toolchains/zephyr_sdk.rst)
- [doc/develop/west/manifest.rst](doc/develop/west/manifest.rst)
- [doc/package-lock.json](doc/package-lock.json)
- [doc/package.json](doc/package.json)
- [doc/releases/eol_releases.rst](doc/releases/eol_releases.rst)
- [doc/releases/index.rst](doc/releases/index.rst)
- [doc/requirements.in](doc/requirements.in)
- [doc/requirements.txt](doc/requirements.txt)
- [doc/templates/board.tmpl](doc/templates/board.tmpl)
- [scripts/ci/check_compliance.py](scripts/ci/check_compliance.py)
- [scripts/ci/pylintrc](scripts/ci/pylintrc)
- [scripts/pylib/pytest-twister-harness/src/twister_harness/__init__.py](scripts/pylib/pytest-twister-harness/src/twister_harness/__init__.py)
- [scripts/pylib/pytest-twister-harness/src/twister_harness/device/hardware_adapter.py](scripts/pylib/pytest-twister-harness/src/twister_harness/device/hardware_adapter.py)
- [scripts/pylib/pytest-twister-harness/src/twister_harness/fixtures.py](scripts/pylib/pytest-twister-harness/src/twister_harness/fixtures.py)
- [scripts/pylib/pytest-twister-harness/src/twister_harness/helpers/domains_helper.py](scripts/pylib/pytest-twister-harness/src/twister_harness/helpers/domains_helper.py)
- [scripts/pylib/pytest-twister-harness/src/twister_harness/plugin.py](scripts/pylib/pytest-twister-harness/src/twister_harness/plugin.py)
- [scripts/pylib/pytest-twister-harness/src/twister_harness/twister_harness_config.py](scripts/pylib/pytest-twister-harness/src/twister_harness/twister_harness_config.py)
- [scripts/pylib/pytest-twister-harness/tests/twister_harness_config_test.py](scripts/pylib/pytest-twister-harness/tests/twister_harness_config_test.py)
- [scripts/pylib/twister/twisterlib/constants.py](scripts/pylib/twister/twisterlib/constants.py)
- [scripts/pylib/twister/twisterlib/environment.py](scripts/pylib/twister/twisterlib/environment.py)
- [scripts/pylib/twister/twisterlib/error.py](scripts/pylib/twister/twisterlib/error.py)
- [scripts/pylib/twister/twisterlib/handlers.py](scripts/pylib/twister/twisterlib/handlers.py)
- [scripts/pylib/twister/twisterlib/hardwaredata.py](scripts/pylib/twister/twisterlib/hardwaredata.py)
- [scripts/pylib/twister/twisterlib/hardwaremap.py](scripts/pylib/twister/twisterlib/hardwaremap.py)
- [scripts/pylib/twister/twisterlib/harness.py](scripts/pylib/twister/twisterlib/harness.py)
- [scripts/pylib/twister/twisterlib/harnessconfig.py](scripts/pylib/twister/twisterlib/harnessconfig.py)
- [scripts/pylib/twister/twisterlib/platform.py](scripts/pylib/twister/twisterlib/platform.py)
- [scripts/pylib/twister/twisterlib/runner.py](scripts/pylib/twister/twisterlib/runner.py)
- [scripts/pylib/twister/twisterlib/testinstance.py](scripts/pylib/twister/twisterlib/testinstance.py)
- [scripts/pylib/twister/twisterlib/testplan.py](scripts/pylib/twister/twisterlib/testplan.py)
- [scripts/pylib/twister/twisterlib/testsuite.py](scripts/pylib/twister/twisterlib/testsuite.py)
- [scripts/pylib/twister/twisterlib/testsuitedata.py](scripts/pylib/twister/twisterlib/testsuitedata.py)
- [scripts/requirements-actions.txt](scripts/requirements-actions.txt)
- [scripts/schemas/twister/platform-schema.yaml](scripts/schemas/twister/platform-schema.yaml)
- [scripts/schemas/twister/testsuite-schema.yaml](scripts/schemas/twister/testsuite-schema.yaml)
- [scripts/tests/twister/pytest_integration/test_harness_pytest.py](scripts/tests/twister/pytest_integration/test_harness_pytest.py)
- [scripts/tests/twister/test_data/testsuites_integration/tests/test_integration/test_data.yaml](scripts/tests/twister/test_data/testsuites_integration/tests/test_integration/test_data.yaml)
- [scripts/tests/twister/test_environment.py](scripts/tests/twister/test_environment.py)
- [scripts/tests/twister/test_handlers.py](scripts/tests/twister/test_handlers.py)
- [scripts/tests/twister/test_hardwaremap.py](scripts/tests/twister/test_hardwaremap.py)
- [scripts/tests/twister/test_harness.py](scripts/tests/twister/test_harness.py)
- [scripts/tests/twister/test_runner.py](scripts/tests/twister/test_runner.py)
- [scripts/tests/twister/test_testplan.py](scripts/tests/twister/test_testplan.py)
- [scripts/tests/twister/test_testsuite.py](scripts/tests/twister/test_testsuite.py)
- [scripts/tests/twister/test_twister.py](scripts/tests/twister/test_twister.py)
- [scripts/tests/twister_blackbox/test_shuffle.py](scripts/tests/twister_blackbox/test_shuffle.py)
- [scripts/west_commands/build.py](scripts/west_commands/build.py)
- [scripts/west_commands/build_helpers.py](scripts/west_commands/build_helpers.py)
- [scripts/west_commands/export.py](scripts/west_commands/export.py)
- [scripts/west_commands/flash.py](scripts/west_commands/flash.py)
- [scripts/west_commands/run_common.py](scripts/west_commands/run_common.py)
- [scripts/west_commands/sdk.py](scripts/west_commands/sdk.py)
- [scripts/west_commands/sign.py](scripts/west_commands/sign.py)
- [scripts/west_commands/tests/conftest.py](scripts/west_commands/tests/conftest.py)
- [scripts/west_commands/tests/test_build.py](scripts/west_commands/tests/test_build.py)
- [scripts/west_commands/tests/west_build/test_dir_fmt.py](scripts/west_commands/tests/west_build/test_dir_fmt.py)
- [scripts/west_commands/zcmake.py](scripts/west_commands/zcmake.py)
- [soc/raspberrypi/rpi_pico/rp2350/Kconfig](soc/raspberrypi/rpi_pico/rp2350/Kconfig)
- [tests/robot/NativeSimLibrary.py](tests/robot/NativeSimLibrary.py)
- [tests/robot/QemuSimLibrary.py](tests/robot/QemuSimLibrary.py)
- [tests/robot/SimLibraryBase.py](tests/robot/SimLibraryBase.py)
- [tests/robot/common_native.robot](tests/robot/common_native.robot)
- [tests/robot/common_qemu.robot](tests/robot/common_qemu.robot)

</details>



## Purpose and Scope

This document covers the development tooling, infrastructure, and automation systems used in the Zephyr RTOS project. It focuses on the high-level orchestration of the project's ecosystem, including:

- **West meta-tool**: Project management, module dependency tracking, and custom extensions.
- **Twister Test Runner**: Architecture for testplan generation and execution.
- **Code Quality Tools**: Compliance checking, static analysis, and maintainership automation.
- **Board/SoC Definitions**: Hardware configuration schemas and organization.

For detailed technical implementation, refer to the child pages:
- [West Commands and Extensions](#10.1)
- [Board and SoC Definitions](#10.2)
- [Code Quality and Static Analysis](#10.3)
- [Twister Test Runner and Harnesses](#10.4)

---

## West Meta-Tool and Extensions

West is the primary entry point for Zephyr developers. It manages the multi-repo structure defined in `west.yml` and provides a pluggable command-line interface for building, flashing, and debugging.

### Project Orchestration
The manifest file defines remotes and projects, allowing Zephyr to integrate over 70 external modules (HALs, filesystems, networking stacks) while maintaining specific version pinning [west.yml:1-405]().

### Custom Extensions
Zephyr extends West with project-specific commands located in `scripts/west_commands`. Key extensions include:
- `west build`: A convenience wrapper around CMake and Ninja/Make [scripts/west_commands/build.py:48-57]().
- `west sign`: Automates the creation of signed binaries for bootloaders like MCUboot or rimage [scripts/west_commands/sign.py:27-41]().
- `west flash/debug`: Interface with various hardware runners (OpenOCD, J-Link, pyOCD).

For details on extending West or using specific runners, see [West Commands and Extensions](#10.1).

---

## Board and SoC Infrastructure

Zephyr uses a structured hierarchy to define hardware, moving from generic architecture code to specific SoC families and finally to board-level configurations.

### Hardware Hierarchy
Hardware definitions are organized in a YAML-based schema that maps physical silicon to build-system entities.
- **SoC Definitions**: Organized by vendor and series (e.g., `soc/nxp/mcx/mcxw/mcxw2xx/soc.yml`), these define CPU cores, memory maps, and base peripherals [soc/nxp/mcx/mcxw/mcxw2xx/Kconfig:1-8]().
- **Board Definitions**: Located in `boards/`, these include DeviceTree overlays, default Kconfig fragments (`_defconfig`), and `board.yml` metadata for the build system.

### Diagram: Hardware Code Entity Mapping
```mermaid
graph TD
    subgraph "Natural Language Space"
        Board["Physical Development Board"]
        SoC["Silicon Chip (SoC)"]
        Family["Chip Family"]
    end

    subgraph "Code Entity Space"
        BYML["board.yml<br/>(Metadata)"]
        DTS["board.dts<br/>(Devicetree)"]
        SYML["soc.yml<br/>(Hierarchy)"]
        KCON["Kconfig.soc<br/>(Symbols)"]
    end

    Board --> BYML
    Board --> DTS
    SoC --> SYML
    Family --> KCON

    SYML -->|"defines"| SOC_NAME["CONFIG_SOC_EFR32BG22"]
    KCON -->|"selects"| ARCH["CONFIG_ARM_CORTEX_M"]
```
Sources: [soc/silabs/soc.yml:1-233](), [soc/nxp/mcx/mcxw/mcxw7xx/Kconfig:1-18]()

For details on creating new board definitions, see [Board and SoC Definitions](#10.2).

---

## Code Quality and Maintainership

Zephyr employs a rigorous automated review system to maintain code quality across thousands of monthly contributions.

### Maintainership and PR Assignment
The project uses `MAINTAINERS.yml` to map file patterns to GitHub handles [MAINTAINERS.yml:1-13500](). The `set_assignees.py` script parses this file during PR creation to automatically request reviews from the correct subject matter experts [scripts/ci/set_assignees.py:220-480]().

### Compliance Checking
A dedicated compliance suite (`check_compliance.py`) runs on every PR to verify:
- **Checkpatch**: Coding style and formatting [scripts/ci/check_compliance.py:68-86]().
- **Kconfig/DTS**: Validation of configuration symbols and devicetree bindings.
- **Licensing**: Verification of SPDX headers using the REUSE tool [scripts/ci/check_compliance.py:48-49]().

For details on static analysis and compliance tools, see [Code Quality and Static Analysis](#10.3).

---

## Twister Test Runner

Twister is Zephyr's specialized test execution engine. It is responsible for discovering tests, building them for multiple platforms, and executing them in various environments (QEMU, hardware, or simulators).

### Execution Pipeline
Twister processes a `testplan.json` to determine which test scenarios apply to which hardware platforms [scripts/pylib/twister/twisterlib/testplan.py:147-164]().

### Diagram: Twister Execution Flow
```mermaid
graph LR
    subgraph "Test Discovery"
        YAML["testcase.yaml"]
        SCAN["scan_testsuite_path()"]
    end

    subgraph "Build & Run"
        PB["ProjectBuilder"]
        CM["CMake/Ninja"]
        HAND["Handler<br/>(Device/Sim/QEMU)"]
    end

    subgraph "Results"
        HARN["Harness<br/>(Ztest/Pytest)"]
        REP["ReportGenerator"]
    end

    YAML --> SCAN
    SCAN --> PB
    PB --> CM
    CM --> HAND
    HAND --> HARN
    HARN --> REP
```
Sources: [scripts/pylib/twister/twisterlib/runner.py:79-152](), [scripts/pylib/twister/twisterlib/harness.py:45-77]()

### Key Components
- **Harnesses**: Logic to parse test output (e.g., Ztest console output or Pytest scripts) [scripts/pylib/twister/twisterlib/harness.py:171-201]().
- **Handlers**: Abstractions for execution environments like `DeviceHandler` for serial-attached boards or `QEMUHandler` [scripts/pylib/twister/twisterlib/handlers.py:78-112]().

For details on the Twister architecture and adding new tests, see [Twister Test Runner and Harnesses](#10.4).

---

## Statistics and Analysis
Zephyr infrastructure includes reporting tools like `twister_report_analyzer.py` to identify flaky tests and `merged_prs.py` to track project velocity and maintainer responsiveness [scripts/ci/stats/merged_prs.py:46-141](), [scripts/ci/twister_report_analyzer.py:1-400]().

Sources:
- [scripts/ci/check_compliance.py:1-112]()
- [scripts/west_commands/build.py:37-57]()
- [scripts/pylib/twister/twisterlib/testplan.py:147-194]()
- [scripts/pylib/twister/twisterlib/runner.py:79-163]()
- [MAINTAINERS.yml:1-100]()

---

# Page: West Commands and Extensions

# West Commands and Extensions

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/devicetree_checks.yml](.github/workflows/devicetree_checks.yml)
- [.github/workflows/hello_world_multiplatform.yaml](.github/workflows/hello_world_multiplatform.yaml)
- [.github/workflows/pylib_tests.yml](.github/workflows/pylib_tests.yml)
- [.github/workflows/scripts_tests.yml](.github/workflows/scripts_tests.yml)
- [.github/workflows/twister_tests.yml](.github/workflows/twister_tests.yml)
- [.github/workflows/west_cmds.yml](.github/workflows/west_cmds.yml)
- [.ruff.toml](.ruff.toml)
- [boards/espressif/common/building-flashing.rst](boards/espressif/common/building-flashing.rst)
- [boards/shields/nxp_m2_wifi_bt/Kconfig.defconfig](boards/shields/nxp_m2_wifi_bt/Kconfig.defconfig)
- [cmake/modules/python.cmake](cmake/modules/python.cmake)
- [cmake/modules/west.cmake](cmake/modules/west.cmake)
- [doc/develop/application/index.rst](doc/develop/application/index.rst)
- [doc/develop/getting_started/index.rst](doc/develop/getting_started/index.rst)
- [doc/develop/west/manifest.rst](doc/develop/west/manifest.rst)
- [drivers/memc/memc_silabs_siwx91x_qspi.c](drivers/memc/memc_silabs_siwx91x_qspi.c)
- [dts/bindings/arm/nxp,nbu.yaml](dts/bindings/arm/nxp,nbu.yaml)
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
- [scripts/west_commands/build.py](scripts/west_commands/build.py)
- [scripts/west_commands/build_helpers.py](scripts/west_commands/build_helpers.py)
- [scripts/west_commands/export.py](scripts/west_commands/export.py)
- [scripts/west_commands/flash.py](scripts/west_commands/flash.py)
- [scripts/west_commands/run_common.py](scripts/west_commands/run_common.py)
- [scripts/west_commands/runners/core.py](scripts/west_commands/runners/core.py)
- [scripts/west_commands/runners/esp32.py](scripts/west_commands/runners/esp32.py)
- [scripts/west_commands/runners/jlink.py](scripts/west_commands/runners/jlink.py)
- [scripts/west_commands/runners/lldbac.py](scripts/west_commands/runners/lldbac.py)
- [scripts/west_commands/runners/openocd.py](scripts/west_commands/runners/openocd.py)
- [scripts/west_commands/runners/spi_burn.py](scripts/west_commands/runners/spi_burn.py)
- [scripts/west_commands/sdk.py](scripts/west_commands/sdk.py)
- [scripts/west_commands/sign.py](scripts/west_commands/sign.py)
- [scripts/west_commands/tests/conftest.py](scripts/west_commands/tests/conftest.py)
- [scripts/west_commands/tests/test_build.py](scripts/west_commands/tests/test_build.py)
- [scripts/west_commands/tests/test_esp32.py](scripts/west_commands/tests/test_esp32.py)
- [scripts/west_commands/tests/test_openocd.py](scripts/west_commands/tests/test_openocd.py)
- [scripts/west_commands/tests/west_build/test_dir_fmt.py](scripts/west_commands/tests/west_build/test_dir_fmt.py)
- [scripts/west_commands/zcmake.py](scripts/west_commands/zcmake.py)
- [soc/nxp/common/CMakeLists.txt](soc/nxp/common/CMakeLists.txt)
- [soc/nxp/common/nxp_nbu.c](soc/nxp/common/nxp_nbu.c)
- [soc/nxp/mcx/mcxw/CMakeLists.txt](soc/nxp/mcx/mcxw/CMakeLists.txt)
- [soc/nxp/rw/Kconfig.defconfig](soc/nxp/rw/Kconfig.defconfig)
- [soc/raspberrypi/rpi_pico/rp2350/Kconfig](soc/raspberrypi/rpi_pico/rp2350/Kconfig)
- [west.yml](west.yml)

</details>



This document describes Zephyr's West command system, including core build wrappers, extension mechanisms, and the binary runner framework for flashing and debugging. West provides a unified interface for application development, hardware interaction, and workspace management.

## West Command System Architecture

West commands are implemented as Python classes inheriting from `WestCommand`. Zephyr provides several built-in extensions for building, flashing, signing, and managing the development environment.

### Command Execution Flow

The `west` meta-tool discovers commands via `west-commands.yml` files defined in the manifest or modules. The following diagram illustrates the command lifecycle from the CLI to implementation.

```mermaid
graph TD
    subgraph "West Core"
        CLI["West CLI"]
        Loader["Extension Loader"]
    end
    
    subgraph "Zephyr Extension Commands"
        BuildCmd["Build Command<br/>scripts/west_commands/build.py"]
        FlashCmd["Flash Command<br/>scripts/west_commands/flash.py"]
        SignCmd["Sign Command<br/>scripts/west_commands/sign.py"]
        ExportCmd["Export Command<br/>scripts/west_commands/export.py"]
    end
    
    subgraph "Common Infrastructure"
        Forceable["Forceable Class<br/>zephyr_ext_common.py"]
        BuildHelpers["Build Helpers<br/>build_helpers.py"]
        ZCMake["ZCMake Wrapper<br/>zcmake.py"]
    end

    CLI --> Loader
    Loader --> BuildCmd
    Loader --> FlashCmd
    Loader --> SignCmd
    
    BuildCmd -- inherits --> Forceable
    FlashCmd -- inherits --> Forceable
    SignCmd -- inherits --> Forceable
    
    BuildCmd --> ZCMake
    BuildCmd --> BuildHelpers
    FlashCmd --> BuildHelpers
```

Sources: [scripts/west_commands/build.py:92-129](), [scripts/west_commands/flash.py:1-50](), [scripts/west_commands/sign.py:81-115]()

### Build Command (west build)
The `Build` command acts as a convenience wrapper for CMake and the underlying build tool (Ninja/Make). It handles build directory discovery, pristine build heuristics, and sysbuild (multi-image) orchestration.

| Feature | Implementation | Description |
| :--- | :--- | :--- |
| **Pristine Build** | `AlwaysIfMissing` | Controls build directory cleaning via `-p` [scripts/west_commands/build.py:87-91]() |
| **Sysbuild** | `SYSBUILD_PROJ_DIR` | Triggers multi-image build infrastructure [scripts/west_commands/build.py:32-33]() |
| **CMake Integration** | `run_cmake()` | Forwards board, shield, and snippet arguments to CMake [scripts/west_commands/build.py:27-27]() |

Sources: [scripts/west_commands/build.py:37-58](), [scripts/west_commands/build_helpers.py:1-50]()

## Binary Runner Framework

The binary runner framework provides a unified abstraction for flashing and debugging Zephyr applications across different hardware debug probes.

### Runner Class Hierarchy

All runners inherit from `ZephyrBinaryRunner` and implement methods for flashing, debugging, and attaching to targets.

```mermaid
graph TD
    subgraph "Core Interface"
        ZBR["ZephyrBinaryRunner<br/>runners/core.py"]
        RunnerCaps["RunnerCaps<br/>Capabilities"]
        RunnerConfig["RunnerConfig<br/>Build Configuration"]
    end
    
    subgraph "Runner Implementations"
        JLink["JLinkBinaryRunner<br/>runners/jlink.py"]
        OpenOCD["OpenOcdBinaryRunner<br/>runners/openocd.py"]
        ESP32["Esp32BinaryRunner<br/>runners/esp32.py"]
    end
    
    ZBR --> JLink
    ZBR --> OpenOCD
    ZBR --> ESP32
    
    JLink --> RunnerCaps
    OpenOCD --> RunnerCaps
    
    RunnerConfig --> BuildConf["BuildConfiguration<br/>(Parses .config & DT)"]
```

Sources: [scripts/west_commands/runners/core.py:329-350](), [scripts/west_commands/runners/jlink.py:47-130](), [scripts/west_commands/runners/openocd.py:52-145]()

### Implementation Details: J-Link and OpenOCD

#### J-Link Runner
The `JLinkBinaryRunner` interacts with `JLinkExe` and `JLinkGDBServer`. It supports RTT (Real Time Transfer) and sophisticated device identification.

- **Capabilities**: Supports `flash`, `debug`, `debugserver`, `attach`, `rtt`, and `reset` [scripts/west_commands/runners/jlink.py:128-130]().
- **Device Identification**: Can use serial numbers, IP addresses, or tunnels [scripts/west_commands/runners/jlink.py:98-121]().
- **RTT Support**: Automatically locates the `_SEGGER_RTT` symbol in ELF files using `find_rtt_block` [scripts/west_commands/runners/core.py:59-73]().

#### OpenOCD Runner
The `OpenOcdBinaryRunner` provides a front-end for OpenOCD, managing TCL, Telnet, and GDB ports.

- **Config Discovery**: Searches for `openocd.cfg` in the board directory's `support` folder [scripts/west_commands/runners/openocd.py:71-85]().
- **Port Management**: Uses `NetworkPortHelper` to find unused ports for GDB and Telnet [scripts/west_commands/runners/core.py:88-116]().

Sources: [scripts/west_commands/runners/jlink.py:168-210](), [scripts/west_commands/runners/openocd.py:148-185]()

## Image Signing (west sign)

The `sign` command automates the process of creating signed binaries for bootloaders like MCUboot or rimage.

### Signing Workflow

```mermaid
graph LR
    subgraph "Input Artifacts"
        UnsignedBin["zephyr.bin"]
        UnsignedHex["zephyr.hex"]
        BuildConf["BuildConfiguration<br/>(.config)"]
    end
    
    subgraph "Signing Tools"
        Rimage["rimage"]
        Silabs["silabs_commander"]
        Picotool["picotool"]
    end
    
    subgraph "Output"
        SignedBin["zephyr.signed.bin"]
        SignedHex["zephyr.signed.hex"]
    end
    
    BuildConf --> SignCmd["west sign<br/>scripts/west_commands/sign.py"]
    UnsignedBin --> SignCmd
    SignCmd --> Rimage
    SignCmd --> Silabs
    SignCmd --> Picotool
    Rimage --> SignedBin
    Silabs --> SignedHex
```

Sources: [scripts/west_commands/sign.py:27-41](), [scripts/west_commands/sign.py:156-180]()

## Extension Development

Custom West commands can be added by creating a Python script that implements a subclass of `WestCommand` and registering it in a `west-commands.yml` file.

### Key Extension Components

1.  **Command Class**: Must implement `do_add_parser()` to define CLI arguments and `do_run()` to implement the logic [scripts/west_commands/build.py:123-180]().
2.  **Registration**: The module must provide a YAML file pointing to the command implementation. For example, `hal_espressif` defines its extensions in `west/west-commands.yml` [west.yml:177-177]().
3.  **Build Integration**: Extensions often use `BuildConfiguration` to access Kconfig symbols and Devicetree data from the build directory [scripts/west_commands/runners/core.py:160-177]().

### Build Configuration Access
The `BuildConfiguration` class provides a dictionary-like interface to the build system's state:
- **Kconfig**: Parsed from `zephyr/.config` [scripts/west_commands/runners/core.py:175-175]().
- **Devicetree**: Loaded lazily from `zephyr/edt.pickle` [scripts/west_commands/runners/core.py:195-212]().

Sources: [scripts/west_commands/runners/core.py:160-220](), [scripts/west_commands/run_common.py:148-151]()

## Test Infrastructure

West commands are validated using a `pytest` suite, ensuring compatibility across Ubuntu, macOS, and Windows.

- **Test Runner**: `scripts/west_commands/run_tests.py` [scripts/west_commands/run_tests.py:1-20]().
- **CI Integration**: GitHub Actions run these tests on multiple Python versions (3.12, 3.13) [ .github/workflows/west_cmds.yml:32-38]().
- **Mocking**: The test suite uses `monkeypatch` and `_FakeConfig` to simulate West workspace environments [scripts/west_commands/tests/test_build.py:135-181]().

Sources: [.github/workflows/west_cmds.yml:1-63](), [scripts/west_commands/tests/test_build.py:1-132]()

---

# Page: Board and SoC Definitions

# Board and SoC Definitions

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [boards/infineon/cy8cproto_062_4343w/doc/index.rst](boards/infineon/cy8cproto_062_4343w/doc/index.rst)
- [boards/infineon/kit_psc3m5_evk/doc/img/kit_psc3m5_evk.webp](boards/infineon/kit_psc3m5_evk/doc/img/kit_psc3m5_evk.webp)
- [boards/infineon/kit_psc3m5_evk/doc/index.rst](boards/infineon/kit_psc3m5_evk/doc/index.rst)
- [boards/infineon/kit_pse84_ai/doc/index.rst](boards/infineon/kit_pse84_ai/doc/index.rst)
- [boards/infineon/kit_pse84_eval/doc/index.rst](boards/infineon/kit_pse84_eval/doc/index.rst)
- [boards/infineon/kit_t2g_b_h_evk/doc/index.rst](boards/infineon/kit_t2g_b_h_evk/doc/index.rst)
- [boards/infineon/kit_t2g_b_h_lite/doc/index.rst](boards/infineon/kit_t2g_b_h_lite/doc/index.rst)
- [boards/infineon/kit_xmc72_evk/doc/img/kit_xmc72_evk.webp](boards/infineon/kit_xmc72_evk/doc/img/kit_xmc72_evk.webp)
- [boards/infineon/kit_xmc72_evk/doc/index.rst](boards/infineon/kit_xmc72_evk/doc/index.rst)
- [boards/nxp/frdm_imxrt1186/CMakeLists.txt](boards/nxp/frdm_imxrt1186/CMakeLists.txt)
- [boards/nxp/frdm_imxrt1186/Kconfig](boards/nxp/frdm_imxrt1186/Kconfig)
- [boards/nxp/frdm_imxrt1186/Kconfig.defconfig](boards/nxp/frdm_imxrt1186/Kconfig.defconfig)
- [boards/nxp/frdm_imxrt1186/Kconfig.frdm_imxrt1186](boards/nxp/frdm_imxrt1186/Kconfig.frdm_imxrt1186)
- [boards/nxp/frdm_imxrt1186/board.c](boards/nxp/frdm_imxrt1186/board.c)
- [boards/nxp/frdm_imxrt1186/board.cmake](boards/nxp/frdm_imxrt1186/board.cmake)
- [boards/nxp/frdm_imxrt1186/board.yml](boards/nxp/frdm_imxrt1186/board.yml)
- [boards/nxp/frdm_imxrt1186/cm33_sram_dtcm.overlay](boards/nxp/frdm_imxrt1186/cm33_sram_dtcm.overlay)
- [boards/nxp/frdm_imxrt1186/cm7/dtcm.ld](boards/nxp/frdm_imxrt1186/cm7/dtcm.ld)
- [boards/nxp/frdm_imxrt1186/cm7/mpu_regions.c](boards/nxp/frdm_imxrt1186/cm7/mpu_regions.c)
- [boards/nxp/frdm_imxrt1186/doc/frdm_imxrt1186.webp](boards/nxp/frdm_imxrt1186/doc/frdm_imxrt1186.webp)
- [boards/nxp/frdm_imxrt1186/doc/index.rst](boards/nxp/frdm_imxrt1186/doc/index.rst)
- [boards/nxp/frdm_imxrt1186/frdm_imxrt1186-pinctrl.dtsi](boards/nxp/frdm_imxrt1186/frdm_imxrt1186-pinctrl.dtsi)
- [boards/nxp/frdm_imxrt1186/frdm_imxrt1186.dtsi](boards/nxp/frdm_imxrt1186/frdm_imxrt1186.dtsi)
- [boards/nxp/frdm_imxrt1186/frdm_imxrt1186_mimxrt1186_cm33.dts](boards/nxp/frdm_imxrt1186/frdm_imxrt1186_mimxrt1186_cm33.dts)
- [boards/nxp/frdm_imxrt1186/frdm_imxrt1186_mimxrt1186_cm33.yaml](boards/nxp/frdm_imxrt1186/frdm_imxrt1186_mimxrt1186_cm33.yaml)
- [boards/nxp/frdm_imxrt1186/frdm_imxrt1186_mimxrt1186_cm7.dts](boards/nxp/frdm_imxrt1186/frdm_imxrt1186_mimxrt1186_cm7.dts)
- [boards/nxp/frdm_imxrt1186/frdm_imxrt1186_mimxrt1186_cm7.yaml](boards/nxp/frdm_imxrt1186/frdm_imxrt1186_mimxrt1186_cm7.yaml)
- [boards/nxp/frdm_imxrt1186/frdm_imxrt1186_mimxrt1186_cm7_extmem.dts](boards/nxp/frdm_imxrt1186/frdm_imxrt1186_mimxrt1186_cm7_extmem.dts)
- [boards/nxp/frdm_imxrt1186/frdm_imxrt1186_mimxrt1186_cm7_extmem.yaml](boards/nxp/frdm_imxrt1186/frdm_imxrt1186_mimxrt1186_cm7_extmem.yaml)
- [boards/nxp/frdm_imxrt1186/frdm_imxrt1186_mimxrt1186_cm7_extmem_defconfig](boards/nxp/frdm_imxrt1186/frdm_imxrt1186_mimxrt1186_cm7_extmem_defconfig)
- [boards/nxp/frdm_mcxw70/Kconfig.frdm_mcxw70](boards/nxp/frdm_mcxw70/Kconfig.frdm_mcxw70)
- [boards/nxp/frdm_mcxw70/frdm_mcxw70-pinctrl.dtsi](boards/nxp/frdm_mcxw70/frdm_mcxw70-pinctrl.dtsi)
- [boards/nxp/mimxrt1180_evk/cm33_sram_dtcm.overlay](boards/nxp/mimxrt1180_evk/cm33_sram_dtcm.overlay)
- [boards/nxp/mimxrt1180_evk/doc/index.rst](boards/nxp/mimxrt1180_evk/doc/index.rst)
- [boards/nxp/mimxrt1180_evk/mimxrt1180_evk.dtsi](boards/nxp/mimxrt1180_evk/mimxrt1180_evk.dtsi)
- [boards/nxp/mimxrt1180_evk/mimxrt1180_evk_mimxrt1189_cm33.dts](boards/nxp/mimxrt1180_evk/mimxrt1180_evk_mimxrt1189_cm33.dts)
- [boards/nxp/mimxrt1180_evk/mimxrt1180_evk_mimxrt1189_cm33.yaml](boards/nxp/mimxrt1180_evk/mimxrt1180_evk_mimxrt1189_cm33.yaml)
- [boards/nxp/mimxrt1180_evk/mimxrt1180_evk_mimxrt1189_cm7.dts](boards/nxp/mimxrt1180_evk/mimxrt1180_evk_mimxrt1189_cm7.dts)
- [boards/nxp/mimxrt1180_evk/mimxrt1180_evk_mimxrt1189_cm7.yaml](boards/nxp/mimxrt1180_evk/mimxrt1180_evk_mimxrt1189_cm7.yaml)
- [boards/st/nucleo_c5a3zg/Kconfig.nucleo_c5a3zg](boards/st/nucleo_c5a3zg/Kconfig.nucleo_c5a3zg)
- [boards/st/nucleo_c5a3zg/arduino_r3_connector.dtsi](boards/st/nucleo_c5a3zg/arduino_r3_connector.dtsi)
- [boards/st/nucleo_c5a3zg/board.cmake](boards/st/nucleo_c5a3zg/board.cmake)
- [boards/st/nucleo_c5a3zg/board.yml](boards/st/nucleo_c5a3zg/board.yml)
- [boards/st/nucleo_c5a3zg/doc/img/nucleo_c5a3zg.webp](boards/st/nucleo_c5a3zg/doc/img/nucleo_c5a3zg.webp)
- [boards/st/nucleo_c5a3zg/doc/index.rst](boards/st/nucleo_c5a3zg/doc/index.rst)
- [boards/st/nucleo_c5a3zg/nucleo_c5a3zg.dts](boards/st/nucleo_c5a3zg/nucleo_c5a3zg.dts)
- [boards/st/nucleo_c5a3zg/nucleo_c5a3zg.yaml](boards/st/nucleo_c5a3zg/nucleo_c5a3zg.yaml)
- [boards/st/nucleo_c5a3zg/nucleo_c5a3zg_defconfig](boards/st/nucleo_c5a3zg/nucleo_c5a3zg_defconfig)
- [boards/st/nucleo_c5a3zg/st_morpho_connector.dtsi](boards/st/nucleo_c5a3zg/st_morpho_connector.dtsi)
- [drivers/clock_control/Kconfig.nxp](drivers/clock_control/Kconfig.nxp)
- [drivers/clock_control/clock_control_nxp_mcxw7x.c](drivers/clock_control/clock_control_nxp_mcxw7x.c)
- [drivers/flash/Kconfig.infineon](drivers/flash/Kconfig.infineon)
- [drivers/flash/flash_infineon_serial_memory_qspi.c](drivers/flash/flash_infineon_serial_memory_qspi.c)
- [dts/arm/nxp/imxrt/nxp_rt118x.dtsi](dts/arm/nxp/imxrt/nxp_rt118x.dtsi)
- [dts/arm/nxp/mcx/nxp_mcxw70.dtsi](dts/arm/nxp/mcx/nxp_mcxw70.dtsi)
- [dts/arm/nxp/mcx/nxp_mcxw71.dtsi](dts/arm/nxp/mcx/nxp_mcxw71.dtsi)
- [dts/arm/nxp/mcx/nxp_mcxw72.dtsi](dts/arm/nxp/mcx/nxp_mcxw72.dtsi)
- [dts/arm/nxp/mcx/nxp_mcxw7x_common.dtsi](dts/arm/nxp/mcx/nxp_mcxw7x_common.dtsi)
- [dts/bindings/clock/nxp,mcxw7x-clock.yaml](dts/bindings/clock/nxp,mcxw7x-clock.yaml)
- [dts/bindings/power/nxp,spc.yaml](dts/bindings/power/nxp,spc.yaml)
- [include/zephyr/dt-bindings/clock/nxp_mcxw7x_clock.h](include/zephyr/dt-bindings/clock/nxp_mcxw7x_clock.h)
- [samples/sysbuild/with_mcuboot/sample.yaml](samples/sysbuild/with_mcuboot/sample.yaml)
- [soc/infineon/cat1b/cyw20829/linker.ld](soc/infineon/cat1b/cyw20829/linker.ld)
- [soc/infineon/cat1b/cyw20829/mpu_regions.c](soc/infineon/cat1b/cyw20829/mpu_regions.c)
- [soc/infineon/edge/pse84/CMakeLists.txt](soc/infineon/edge/pse84/CMakeLists.txt)
- [soc/infineon/edge/pse84/Kconfig](soc/infineon/edge/pse84/Kconfig)
- [soc/infineon/edge/pse84/Kconfig.defconfig](soc/infineon/edge/pse84/Kconfig.defconfig)
- [soc/infineon/edge/pse84/itcm_mem.ld](soc/infineon/edge/pse84/itcm_mem.ld)
- [soc/infineon/edge/pse84/linker_exclude_syslib.ld](soc/infineon/edge/pse84/linker_exclude_syslib.ld)
- [soc/infineon/edge/pse84/lpm_timer.c](soc/infineon/edge/pse84/lpm_timer.c)
- [soc/infineon/edge/pse84/mpu_regions.c](soc/infineon/edge/pse84/mpu_regions.c)
- [soc/infineon/edge/pse84/mtb_ipc_config.h](soc/infineon/edge/pse84/mtb_ipc_config.h)
- [soc/infineon/edge/pse84/mtb_srf_config.h](soc/infineon/edge/pse84/mtb_srf_config.h)
- [soc/infineon/edge/pse84/power.c](soc/infineon/edge/pse84/power.c)
- [soc/infineon/edge/pse84/poweroff.c](soc/infineon/edge/pse84/poweroff.c)
- [soc/infineon/edge/pse84/pse84_metadata.cmake](soc/infineon/edge/pse84/pse84_metadata.cmake)
- [soc/infineon/edge/pse84/ramfunc_mem.ld](soc/infineon/edge/pse84/ramfunc_mem.ld)
- [soc/infineon/edge/pse84/rwdata.ld](soc/infineon/edge/pse84/rwdata.ld)
- [soc/infineon/edge/pse84/security_config/pse84_boot.c](soc/infineon/edge/pse84/security_config/pse84_boot.c)
- [soc/infineon/edge/pse84/security_config/pse84_boot.h](soc/infineon/edge/pse84/security_config/pse84_boot.h)
- [soc/infineon/edge/pse84/security_config/pse84_s_protection.c](soc/infineon/edge/pse84/security_config/pse84_s_protection.c)
- [soc/infineon/edge/pse84/shared_mem_m33.ld](soc/infineon/edge/pse84/shared_mem_m33.ld)
- [soc/infineon/edge/pse84/shared_mem_m55.ld](soc/infineon/edge/pse84/shared_mem_m55.ld)
- [soc/infineon/edge/pse84/shared_mem_sec.ld](soc/infineon/edge/pse84/shared_mem_sec.ld)
- [soc/infineon/edge/pse84/soc_pse84_m33_ns.c](soc/infineon/edge/pse84/soc_pse84_m33_ns.c)
- [soc/infineon/edge/pse84/soc_pse84_m33_s.c](soc/infineon/edge/pse84/soc_pse84_m33_s.c)
- [soc/infineon/edge/pse84/soc_pse84_m55.c](soc/infineon/edge/pse84/soc_pse84_m55.c)
- [soc/nxp/imxrt/imxrt118x/Kconfig.defconfig](soc/nxp/imxrt/imxrt118x/Kconfig.defconfig)
- [soc/nxp/mcx/mcxw/Kconfig](soc/nxp/mcx/mcxw/Kconfig)
- [soc/nxp/mcx/mcxw/Kconfig.soc](soc/nxp/mcx/mcxw/Kconfig.soc)
- [soc/nxp/mcx/mcxw/mcxw2xx/Kconfig](soc/nxp/mcx/mcxw/mcxw2xx/Kconfig)
- [soc/nxp/mcx/mcxw/mcxw2xx/Kconfig.soc](soc/nxp/mcx/mcxw/mcxw2xx/Kconfig.soc)
- [soc/nxp/mcx/mcxw/mcxw7xx/CMakeLists.txt](soc/nxp/mcx/mcxw/mcxw7xx/CMakeLists.txt)
- [soc/nxp/mcx/mcxw/mcxw7xx/Kconfig](soc/nxp/mcx/mcxw/mcxw7xx/Kconfig)
- [soc/nxp/mcx/mcxw/mcxw7xx/Kconfig.defconfig](soc/nxp/mcx/mcxw/mcxw7xx/Kconfig.defconfig)
- [soc/nxp/mcx/mcxw/mcxw7xx/Kconfig.soc](soc/nxp/mcx/mcxw/mcxw7xx/Kconfig.soc)
- [soc/nxp/mcx/mcxw/mcxw7xx/power.c](soc/nxp/mcx/mcxw/mcxw7xx/power.c)
- [soc/nxp/mcx/mcxw/mcxw7xx/sections.ld](soc/nxp/mcx/mcxw/mcxw7xx/sections.ld)
- [soc/nxp/mcx/mcxw/mcxw7xx/soc.c](soc/nxp/mcx/mcxw/mcxw7xx/soc.c)
- [soc/nxp/mcx/mcxw/mcxw7xx/soc.h](soc/nxp/mcx/mcxw/mcxw7xx/soc.h)
- [soc/nxp/mcx/mcxw/mcxw7xx/soc_dcdc.c](soc/nxp/mcx/mcxw/mcxw7xx/soc_dcdc.c)
- [tests/boards/espressif/memory_layout/CMakeLists.txt](tests/boards/espressif/memory_layout/CMakeLists.txt)
- [tests/boards/espressif/memory_layout/prj.conf](tests/boards/espressif/memory_layout/prj.conf)
- [tests/boards/espressif/memory_layout/src/main.c](tests/boards/espressif/memory_layout/src/main.c)
- [tests/boards/espressif/memory_layout/testcase.yaml](tests/boards/espressif/memory_layout/testcase.yaml)
- [tests/boards/espressif/rtc_clk/testcase.yaml](tests/boards/espressif/rtc_clk/testcase.yaml)
- [tests/boot/test_mcuboot/testcase.yaml](tests/boot/test_mcuboot/testcase.yaml)
- [tests/boot/with_mcumgr/README.rst](tests/boot/with_mcumgr/README.rst)
- [tests/boot/with_mcumgr/bt.conf](tests/boot/with_mcumgr/bt.conf)
- [tests/boot/with_mcumgr/pytest/test_upgrade.py](tests/boot/with_mcumgr/pytest/test_upgrade.py)
- [tests/boot/with_mcumgr/testcase.yaml](tests/boot/with_mcumgr/testcase.yaml)
- [tests/drivers/counter/counter_basic_api/boards/frdm_imxrt1186_mimxrt1186_cm33.overlay](tests/drivers/counter/counter_basic_api/boards/frdm_imxrt1186_mimxrt1186_cm33.overlay)
- [tests/drivers/counter/counter_basic_api/boards/frdm_imxrt1186_mimxrt1186_cm7.overlay](tests/drivers/counter/counter_basic_api/boards/frdm_imxrt1186_mimxrt1186_cm7.overlay)
- [tests/drivers/counter/counter_basic_api/boards/imx8mm_evk_mimx8mm6_a53.overlay](tests/drivers/counter/counter_basic_api/boards/imx8mm_evk_mimx8mm6_a53.overlay)
- [tests/drivers/counter/counter_basic_api/boards/imx8mn_evk_mimx8mn6_a53.overlay](tests/drivers/counter/counter_basic_api/boards/imx8mn_evk_mimx8mn6_a53.overlay)
- [tests/drivers/counter/counter_basic_api/boards/imx8mp_evk_mimx8ml8_a53.overlay](tests/drivers/counter/counter_basic_api/boards/imx8mp_evk_mimx8ml8_a53.overlay)
- [tests/drivers/counter/counter_basic_api/boards/mimxrt1170_evk_mimxrt1176_cm7.overlay](tests/drivers/counter/counter_basic_api/boards/mimxrt1170_evk_mimxrt1176_cm7.overlay)
- [tests/drivers/counter/counter_basic_api/boards/mimxrt1180_evk_mimxrt1189_cm33.overlay](tests/drivers/counter/counter_basic_api/boards/mimxrt1180_evk_mimxrt1189_cm33.overlay)
- [tests/drivers/counter/counter_basic_api/boards/mimxrt1180_evk_mimxrt1189_cm7.overlay](tests/drivers/counter/counter_basic_api/boards/mimxrt1180_evk_mimxrt1189_cm7.overlay)
- [tests/drivers/counter/counter_basic_api/socs/esp32c5_hpcore.overlay](tests/drivers/counter/counter_basic_api/socs/esp32c5_hpcore.overlay)
- [tests/drivers/i2s/i2s_api/boards/esp32c5_devkitc_hpcore.conf](tests/drivers/i2s/i2s_api/boards/esp32c5_devkitc_hpcore.conf)
- [tests/drivers/i2s/i2s_api/boards/esp32c5_devkitc_hpcore.overlay](tests/drivers/i2s/i2s_api/boards/esp32c5_devkitc_hpcore.overlay)
- [tests/drivers/pwm/pwm_gpio_loopback/socs/esp32c5_hpcore.conf](tests/drivers/pwm/pwm_gpio_loopback/socs/esp32c5_hpcore.conf)
- [tests/drivers/pwm/pwm_loopback/socs/esp32c5_hpcore.overlay](tests/drivers/pwm/pwm_loopback/socs/esp32c5_hpcore.overlay)
- [tests/drivers/retained_mem/api/boards/esp32c5_devkitc_hpcore.overlay](tests/drivers/retained_mem/api/boards/esp32c5_devkitc_hpcore.overlay)
- [tests/drivers/wuc/wuc_api/boards/frdm_mcxw72_mcxw727c_cpu0.overlay](tests/drivers/wuc/wuc_api/boards/frdm_mcxw72_mcxw727c_cpu0.overlay)

</details>



This document describes the board and SoC (System-on-Chip) definition system in Zephyr. It covers how hardware platforms are organized into families, series, and specific SoC variants, how boards are defined to reference these SoCs, and how this information is validated and integrated into the build system.

For information about HAL (Hardware Abstraction Layer) integration with vendor-specific code, see [Vendor HAL Integration](#4). For details on device tree hardware description, see [Device Tree System](#2.3). For toolchain-specific configuration, see [CMake Build System](#2.1).

## Hardware Model v2 Overview

Zephyr uses a hierarchical hardware model (v2) to organize SoC definitions. This model enables systematic organization of hundreds of SoC variants while allowing boards to reference specific hardware configurations.

```mermaid
graph TB
    HWM["Hardware Model v2<br/>(HWM_SCHEME=v2)"]
    
    subgraph "SoC Hierarchy"
        FAMILY["SoC Family<br/>(vendor/family)"]
        SERIES["SoC Series<br/>(series name)"]
        SOC["SoC Variant<br/>(specific part number)"]
    end
    
    subgraph "Board Definition"
        BOARD["Board<br/>(board.yml)"]
        BOARD_DIR["Board Directory<br/>(Kconfig, DTS, pinctrl)"]
    end
    
    subgraph "Build System"
        LIST_BOARDS["list_boards.find_v2_boards()"]
        LIST_HW["list_hardware.find_v2_systems()"]
        KCONFIG_GEN["Kconfig Generation<br/>(boards/Kconfig.boards)"]
    end
    
    HWM --> FAMILY
    FAMILY --> SERIES
    SERIES --> SOC
    
    BOARD --> SOC
    BOARD --> BOARD_DIR
    
    LIST_BOARDS --> BOARD
    LIST_HW --> FAMILY
    
    BOARD --> KCONFIG_GEN
    SOC --> KCONFIG_GEN
```

**SoC Hierarchy Organization**

Sources: [soc/silabs/soc.yml:1-200](), [scripts/ci/check_compliance.py:770-862]()

The SoC hierarchy consists of three levels, defined in `soc.yml` files within vendor directories:

```mermaid
graph LR
    subgraph "soc/silabs/soc.yml"
        F1["family: silabs_s2"]
        S1["series: efr32mg24"]
        SOC1["socs:<br/>efr32mg24b010f1024im48<br/>efr32mg24b020f1024im48<br/>..."]
        
        F1 --> S1
        S1 --> SOC1
    end
    
    subgraph "soc/nordic/"
        NORDIC_FAMILY["Multiple families"]
    end
    
    subgraph "soc/nxp/"
        NXP_FAMILY["Multiple families"]
    end
```

Sources: [soc/silabs/soc.yml:1-200]()

## SoC Definition Structure

### SoC YAML Schema

Each vendor directory contains a `soc.yml` file defining the complete SoC hierarchy. The schema follows a three-level structure:

| Level | Key | Description | Example |
|-------|-----|-------------|---------|
| 1 | `family.name` | Top-level SoC family grouping | `silabs_s2` |
| 2 | `series.name` | Series within family | `efr32mg24` |
| 3 | `socs.name` | Specific SoC part number | `efr32mg24b010f1024im48` |

**Example Structure:**

```yaml
family:
  - name: silabs_s2
    series:
      - name: efr32mg24
        socs:
          - name: efr32mg24b010f1024im48
          - name: efr32mg24b020f1024im48
          - name: efr32mg24b010f1536im40
```

Sources: [soc/silabs/soc.yml:45-91]()

### SoC Directory Organization

SoC definitions are organized into directories that contain the necessary logic for hardware initialization and memory layout. For example, NXP MCXW series SoCs are defined in `soc/nxp/mcx/mcxw/mcxw7xx/` [soc/nxp/mcx/mcxw/mcxw7xx/soc.c:1-5]().

```mermaid
graph TB
    SOC_ROOT["soc/&lt;vendor&gt;/"]
    
    SOC_YML["soc.yml<br/>(hierarchy definition)"]
    FAMILY_DIR["&lt;family&gt;/"]
    
    SERIES_DIR["&lt;series&gt;/"]
    SOC_DIR["&lt;soc&gt;/"]
    
    KCONFIG_SOC["Kconfig.soc"]
    KCONFIG_DEF["Kconfig.defconfig"]
    CMAKE["CMakeLists.txt"]
    SOC_C["soc.c (Init Logic)"]
    
    SOC_ROOT --> SOC_YML
    SOC_ROOT --> FAMILY_DIR
    
    FAMILY_DIR --> SERIES_DIR
    SERIES_DIR --> SOC_DIR
    
    SOC_DIR --> KCONFIG_SOC
    SOC_DIR --> KCONFIG_DEF
    SOC_DIR --> CMAKE
    SOC_DIR --> SOC_C
```

**Key SoC Files:**

- `Kconfig.soc` - SoC-specific Kconfig symbols (e.g., `config SOC_SERIES_MCXW7XX`) [soc/nxp/mcx/mcxw/mcxw7xx/Kconfig.defconfig:5-5]().
- `Kconfig.defconfig` - Default configurations for the SoC, such as `NUM_IRQS` or `SYS_CLOCK_TICKS_PER_SEC` [soc/nxp/mcx/mcxw/mcxw7xx/Kconfig.defconfig:22-31]().
- `CMakeLists.txt` - Build system integration (sources, includes) [soc/nxp/mcx/mcxw/mcxw7xx/CMakeLists.txt:1-10]().
- `soc.c` - Early hardware initialization routines like `soc_early_init_hook` [soc/nxp/mcx/mcxw/mcxw7xx/soc.c:94-127]().

Sources: [soc/nxp/mcx/mcxw/mcxw7xx/Kconfig.defconfig:1-103](), [soc/nxp/mcx/mcxw/mcxw7xx/soc.c:1-168]()

### SoC Initialization and Data Flow

The SoC layer is responsible for low-level platform setup before the kernel starts. In the NXP MCXW series, `soc_early_init_hook` handles clock enabling and power management initialization [soc/nxp/mcx/mcxw/mcxw7xx/soc.c:94-127]().

```mermaid
graph TD
    subgraph "Boot Sequence"
        RESET["z_arm_reset"]
        HOOK["soc_early_init_hook"]
        NBU["soc_nbu_init"]
        KERNEL["_C_prestart"]
    end

    subgraph "Implementation Entities"
        VBAT["vbat_init()"]
        DCDC["nxp_mcxw7x_dcdc_init()"]
        PWR["nxp_mcxw7x_power_init()"]
    end

    RESET --> HOOK
    HOOK --> VBAT
    HOOK --> DCDC
    HOOK --> PWR
    HOOK --> NBU
    NBU --> KERNEL
```

Sources: [soc/nxp/mcx/mcxw/mcxw7xx/soc.c:78-127](), [soc/nxp/mcx/mcxw/mcxw7xx/soc.c:129-167]()

## Board Definition Structure

### board.yml Schema

Every board must define a `board.yml` file (or `board.yaml`) that specifies the board's metadata. For example, the `nucleo_c5a3zg` board defines its architecture as `arm` and its vendor as `st` [boards/st/nucleo_c5a3zg/nucleo_c5a3zg.yaml:1-32]().

```yaml
identifier: nucleo_c5a3zg
name: ST Nucleo C5A3ZG
type: mcu
arch: arm
toolchain:
  - zephyr
  - gnuarmemb
ram: 256
flash: 1024
vendor: st
```

Sources: [boards/st/nucleo_c5a3zg/nucleo_c5a3zg.yaml:1-33]()

### Board Directory Structure

A board directory contains the hardware description (Device Tree), pin configurations, and default Kconfig settings.

```mermaid
graph TB
    BOARD_ROOT["boards/&lt;vendor&gt;/&lt;board&gt;/"]
    
    BOARD_YAML["&lt;board&gt;.yaml"]
    BOARD_DTS["&lt;board&gt;.dts"]
    PINCTRL["&lt;board&gt;-pinctrl.dtsi"]
    DOC["doc/index.rst"]
    
    BOARD_ROOT --> BOARD_YAML
    BOARD_ROOT --> BOARD_DTS
    BOARD_ROOT --> PINCTRL
    BOARD_ROOT --> DOC
```

**Key Board Files:**

- `board.yaml` - Board metadata and supported features [boards/st/nucleo_c5a3zg/nucleo_c5a3zg.yaml:1-33]().
- `<board>.dts` - Device tree hardware description including `chosen` nodes for console and flash [boards/st/nucleo_c5a3zg/nucleo_c5a3zg.dts:18-25]().
- `<board>-pinctrl.dtsi` - Pin control configuration for peripherals [boards/nxp/frdm_imxrt1186/frdm_imxrt1186.dtsi:7-7]().

Sources: [boards/st/nucleo_c5a3zg/nucleo_c5a3zg.dts:1-293](), [boards/nxp/frdm_imxrt1186/frdm_imxrt1186.dtsi:1-311]()

### Hardware Capabilities Mapping

The `board.yaml` file lists supported hardware features which the `twister` test runner uses to filter compatible tests. For the `nucleo_c5a3zg`, these include `adc`, `can`, `i2c`, and `netif:eth` [boards/st/nucleo_c5a3zg/nucleo_c5a3zg.yaml:8-29]().

| Feature | Support in nucleo_c5a3zg | Support in frdm_imxrt1186 |
|---------|-------------------------|---------------------------|
| ADC     | Yes                     | Yes                       |
| CAN     | Yes                     | Yes                       |
| Ethernet| Yes (netif:eth)         | Yes (netif:eth)           |
| I3C     | Yes                     | Yes                       |
| USB     | Yes (usbd)              | No                        |

Sources: [boards/st/nucleo_c5a3zg/nucleo_c5a3zg.yaml:8-29](), [boards/nxp/frdm_imxrt1186/frdm_imxrt1186_mimxrt1186_cm33.yaml:17-32]()

## Board-to-SoC Linkage

### Device Tree Hierarchy

Boards link to SoC definitions by including SoC-level `.dtsi` files. The `nucleo_c5a3zg.dts` includes `stm32c5a3Xg.dtsi` [boards/st/nucleo_c5a3zg/nucleo_c5a3zg.dts:8-8](). Similarly, NXP MCXW7x boards include `nxp_mcxw7x_common.dtsi` [dts/arm/nxp/mcx/nxp_mcxw7x_common.dtsi:1-10]().

```mermaid
graph TD
    BOARD_DTS["nucleo_c5a3zg.dts"]
    SOC_DTSI["stm32c5a3Xg.dtsi"]
    PINCTRL_DTSI["stm32c5...pinctrl.dtsi"]
    BINDINGS["dt-bindings/input/input-event-codes.h"]

    BOARD_DTS --> SOC_DTSI
    BOARD_DTS --> PINCTRL_DTSI
    BOARD_DTS --> BINDINGS
```

Sources: [boards/st/nucleo_c5a3zg/nucleo_c5a3zg.dts:7-12](), [dts/arm/nxp/mcx/nxp_mcxw7x_common.dtsi:7-15]()

### Multi-Core Board Targets

Complex boards like the `frdm_imxrt1186` support multiple cores (Cortex-M33 and Cortex-M7). Each core is defined as a separate board target with its own identifier [boards/nxp/frdm_imxrt1186/frdm_imxrt1186_mimxrt1186_cm33.yaml:7-7](), [boards/nxp/frdm_imxrt1186/frdm_imxrt1186_mimxrt1186_cm7.yaml:4-4]().

**Example Multi-Core Targets:**

- `frdm_imxrt1186/mimxrt1186/cm33` [boards/nxp/frdm_imxrt1186/frdm_imxrt1186_mimxrt1186_cm33.yaml:7-7]()
- `frdm_imxrt1186/mimxrt1186/cm7` [boards/nxp/frdm_imxrt1186/frdm_imxrt1186_mimxrt1186_cm7.yaml:4-4]()

Sources: [boards/nxp/frdm_imxrt1186/frdm_imxrt1186_mimxrt1186_cm33.yaml:1-34](), [boards/nxp/frdm_imxrt1186/frdm_imxrt1186_mimxrt1186_cm7.yaml:1-30]()

## Build System Integration

### Hardware Model Environment Variables

The build system uses specific environment variables to configure the hardware model:

| Variable | Purpose | Example Value |
|----------|---------|---------------|
| `HWM_SCHEME` | Hardware model version | `v2` |
| `BOARD_ROOT` | Custom board search paths | `/path/to/boards` |
| `SOC_ROOT` | Custom SoC search paths | `/path/to/socs` |

Sources: [scripts/ci/check_compliance.py:777-778]()

### CMake Integration

The SoC directory's `CMakeLists.txt` is responsible for adding source files to the build based on Kconfig symbols. For example, Infineon Edge PSE84 adds different SoC files depending on whether `CONFIG_CPU_CORTEX_M33` or `CONFIG_CPU_CORTEX_M55` is set [soc/infineon/edge/pse84/CMakeLists.txt:41-57]().

```cmake
if(CONFIG_CPU_CORTEX_M33 AND CONFIG_TRUSTED_EXECUTION_SECURE)
  zephyr_sources(soc_pse84_m33_s.c)
elseif(CONFIG_CPU_CORTEX_M33)
  zephyr_sources(soc_pse84_m33_ns.c)
elseif(CONFIG_CPU_CORTEX_M55)
  zephyr_sources(soc_pse84_m55.c)
endif()
```

Sources: [soc/infineon/edge/pse84/CMakeLists.txt:41-57]()

## Compliance Validation

### Board YAML Validation

The CI system validates `board.yml` files through the `BoardYmlCheck` compliance test. It ensures that the `vendor` field matches a valid prefix from `vendor-prefixes.txt` [scripts/ci/check_compliance.py:358-367]().

```mermaid
graph TB
    CHECK["BoardYmlCheck.run()"]
    PREFIXES["vendor-prefixes.txt"]
    BOARD_YML["board.yml"]
    
    CHECK --> PREFIXES
    CHECK --> BOARD_YML
    CHECK --> |"Invalid Vendor"| FAIL["Compliance Error"]
    CHECK --> |"Valid Vendor"| PASS["Pass"]
```

Sources: [scripts/ci/check_compliance.py:358-394]()

### SoC Metadata Verification

For advanced SoCs like the Infineon PSE84, metadata for secure hex files is handled via custom CMake functions defined in `pse84_metadata.cmake` [soc/infineon/edge/pse84/CMakeLists.txt:6-6](). This ensures that the generated binaries meet the hardware-specific security requirements [soc/infineon/edge/pse84/CMakeLists.txt:49-52]().

Sources: [soc/infineon/edge/pse84/CMakeLists.txt:1-95]()

---

# Page: Code Quality and Static Analysis

# Code Quality and Static Analysis

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/SECURITY.md](.github/SECURITY.md)
- [.gitignore](.gitignore)
- [doc/CMakeLists.txt](doc/CMakeLists.txt)
- [doc/Makefile](doc/Makefile)
- [doc/_static/css/custom.css](doc/_static/css/custom.css)
- [doc/_static/images/chatbot.webp](doc/_static/images/chatbot.webp)
- [doc/_static/js/.gitignore](doc/_static/js/.gitignore)
- [doc/_static/js/custom.js](doc/_static/js/custom.js)
- [doc/_templates/layout.html](doc/_templates/layout.html)
- [doc/conf.py](doc/conf.py)
- [doc/contribute/documentation/guidelines.rst](doc/contribute/documentation/guidelines.rst)
- [doc/develop/test/benchmark.rst](doc/develop/test/benchmark.rst)
- [doc/develop/test/ci_test_plan.rst](doc/develop/test/ci_test_plan.rst)
- [doc/develop/test/index.rst](doc/develop/test/index.rst)
- [doc/develop/toolchains/zephyr_sdk.rst](doc/develop/toolchains/zephyr_sdk.rst)
- [doc/package-lock.json](doc/package-lock.json)
- [doc/package.json](doc/package.json)
- [doc/releases/eol_releases.rst](doc/releases/eol_releases.rst)
- [doc/releases/index.rst](doc/releases/index.rst)
- [doc/requirements.in](doc/requirements.in)
- [doc/requirements.txt](doc/requirements.txt)
- [doc/templates/board.tmpl](doc/templates/board.tmpl)
- [scripts/ci/check_compliance.py](scripts/ci/check_compliance.py)
- [scripts/ci/set_assignees.py](scripts/ci/set_assignees.py)
- [scripts/ci/test_plan_v2.py](scripts/ci/test_plan_v2.py)
- [scripts/ci/twister_ignore.txt](scripts/ci/twister_ignore.txt)
- [scripts/requirements-actions.txt](scripts/requirements-actions.txt)
- [scripts/tests/ci/__init__.py](scripts/tests/ci/__init__.py)
- [scripts/tests/ci/test_set_assignees.py](scripts/tests/ci/test_set_assignees.py)
- [scripts/tests/ci/test_test_plan_v2.py](scripts/tests/ci/test_test_plan_v2.py)

</details>



**Purpose**: This document describes the code quality enforcement infrastructure in Zephyr, including static analysis tools, compliance checking systems, and automated code review workflows. It covers the mechanisms that ensure code style, configuration correctness, and devicetree validity across all contributions.

For information about the broader CI/CD pipeline and testing infrastructure, see [CI/CD Pipeline and Compliance Checks](#2.4). For build system configuration, see [CMake Build System](#2.1).

---

## Overview

Zephyr enforces code quality through a multi-layered compliance checking system executed both locally and in CI. The primary enforcement mechanism is [`scripts/ci/check_compliance.py`](scripts/ci/check_compliance.py:1-17), which orchestrates multiple static analysis tools and validators.

### Compliance Check Architecture

```mermaid
graph TB
    PR["Pull Request<br/>Opened/Updated"]
    
    GHA["GitHub Actions<br/>.github/workflows/"]
    
    COMPLIANCE["check_compliance.py<br/>ComplianceTest base class"]
    
    subgraph "Static Analysis Checks"
        CHECKPATCH["CheckPatch<br/>checkpatch.pl wrapper"]
        CLANGFMT["ClangFormatCheck<br/>clang-format-diff"]
        KCONFIG["KconfigCheck<br/>Kconfig validation"]
        DTBIND["DevicetreeBindingsCheck<br/>YAML property validation"]
        DTLINT["DevicetreeLintingCheck<br/>NPX dts-linter"]
        BOARDYML["BoardYmlCheck<br/>board.yml validation"]
    end
    
    subgraph "Results Processing"
        FMTFAIL["FmtdFailure<br/>Structured error output"]
        JUNIT["JUnit XML<br/>junitparser.TestSuite"]
    end
    
    ASSIGN["set_assignees.py<br/>MAINTAINERS.yml lookup"]
    DNM["do_not_merge.py<br/>Label validation"]
    
    PR --> GHA
    GHA --> COMPLIANCE
    GHA --> ASSIGN
    GHA --> DNM
    
    COMPLIANCE --> CHECKPATCH
    COMPLIANCE --> CLANGFMT
    COMPLIANCE --> KCONFIG
    COMPLIANCE --> DTBIND
    COMPLIANCE --> DTLINT
    COMPLIANCE --> BOARDYML
    
    CHECKPATCH --> FMTFAIL
    CLANGFMT --> FMTFAIL
    DTLINT --> FMTFAIL
    
    FMTFAIL --> JUNIT
```

**Sources**: [scripts/ci/check_compliance.py:1-17](), [scripts/ci/set_assignees.py:6-21]()

---

## Compliance Test Base Class

All compliance checks inherit from the `ComplianceTest` base class, which provides standardized result reporting and error handling.

### Test Lifecycle and Result Reporting

```mermaid
graph LR
    subgraph "ComplianceTest Base Class"
        INIT["__init__()<br/>TestCase creation"]
        RUN["run()<br/>Execute validation"]
        
        subgraph "Result Methods"
            ERROR["error()<br/>RuntimeError → EndTest"]
            SKIP["skip()<br/>Skipped → EndTest"]
            FAILURE["failure()<br/>Failure result"]
            FMTD["fmtd_failure()<br/>FmtdFailure result"]
        end
    end
    
    INIT --> RUN
    RUN --> ERROR
    RUN --> SKIP
    RUN --> FAILURE
    RUN --> FMTD
    
    ERROR --> ENDTEST["raise EndTest"]
    SKIP --> ENDTEST
    FAILURE --> RESULT["case.result list"]
    FMTD --> RESULT
    FMTD --> FMTLIST["fmtd_failures list"]
```

The `FmtdFailure` class extends JUnit's `Failure` with structured metadata:

| Field | Description | Example |
|-------|-------------|---------|
| `severity` | Error level | `"error"`, `"warning"`, `"notice"` |
| `title` | Short description | `"You may want to run clang-format"` |
| `file` | Source file path | `"drivers/serial/uart_nrf.c"` |
| `line` | Starting line number | `142` |
| `col` | Starting column | `8` |
| `end_line` | Ending line number | `145` |
| `end_col` | Ending column | `12` |
| `desc` | Detailed message | Full diff or error context |

**Sources**: [scripts/ci/check_compliance.py:189-212](), [scripts/ci/check_compliance.py:213-230]()

---

## Checkpatch: Linux Kernel Style Validation

The `CheckPatch` compliance test wraps the Linux kernel's `checkpatch.pl` script to enforce coding style guidelines.

### Checkpatch Execution Flow

```mermaid
graph TB
    CHECKPATCH["CheckPatch.run()"]
    
    SCRIPT["scripts/checkpatch.pl<br/>Perl script"]
    
    GITDIFF["git diff --no-ext-diff<br/>COMMIT_RANGE"]
    
    SUBPROCESS["subprocess.run()<br/>cmd input from diff"]
    
    REGEX["Regex Pattern<br/>ERROR|WARNING extraction"]
    
    FMTFAIL["fmtd_failure()<br/>severity, title, file, line"]
    
    CHECKPATCH --> SCRIPT
    CHECKPATCH --> GITDIFF
    
    GITDIFF --> SUBPROCESS
    SCRIPT --> SUBPROCESS
    
    SUBPROCESS --> REGEX
    
    REGEX --> FMTFAIL
    
    REGEX -.">500 matches".-> RAWFAIL["failure()<br/>Raw output dump"]
```

### Error Parsing

Checkpatch output is parsed to extract file names, line numbers, and error descriptions. If the number of violations exceeds 500, the script reports a raw failure to prevent JUnit XML bloat.

**Sources**: [scripts/ci/check_compliance.py:90-113](), [.gitignore:96-96]()

---

## ClangFormat: Code Formatting Validation

The `ClangFormatCheck` validates C/C++ code formatting using `clang-format-diff`.

### ClangFormat Validation Pipeline

```mermaid
graph LR
    CHANGED["get_files()<br/>Changed .c/.h files"]
    
    GITDIFF["git diff -U0<br/>--no-color COMMIT_RANGE"]
    
    CLANGFMT["clang-format-diff.exe/.py<br/>-p1 flag"]
    
    UNIDIFF["unidiff.PatchSet<br/>Parse diff output"]
    
    PROCESS["_process_patch_error()<br/>Extract hunks"]
    
    FMTFAIL["fmtd_failure()<br/>notice severity"]
    
    CHANGED --> GITDIFF
    GITDIFF --> CLANGFMT
    CLANGFMT --> UNIDIFF
    UNIDIFF --> PROCESS
    PROCESS --> FMTFAIL
```

The check uses platform-specific executables and pipes unified diff output to the formatting tool. It parses returned patchsets using the `unidiff` library [scripts/ci/check_compliance.py:44-44]().

**Sources**: [scripts/ci/check_compliance.py:44-44](), [.gitignore:97-97]()

---

## DeviceTree Binding Validation

The `DevicetreeBindingsCheck` validates YAML binding files for devicetree nodes.

### Binding Validation Flow

```mermaid
graph TB
    DTBIND["DevicetreeBindingsCheck.run()"]
    
    GETBIND["get_yaml_bindings()<br/>glob dts/bindings/**/*.yaml"]
    
    GITCHECK["git diff --quiet<br/>Check if bindings changed"]
    
    EDTLIB["edtlib.bindings_from_paths()<br/>Parse YAML bindings"]
    
    subgraph "Property Checks"
        PROPNAME["check_yaml_property_name()<br/>Underscore validation"]
        REQFALSE["required_false_check()<br/>Redundant 'required: false'"]
    end
    
    ALLOWLIST["BINDINGS_PROPERTIES_AL<br/>bindings_properties_allowlist.yaml"]
    
    DTBIND --> GETBIND
    GETBIND --> GITCHECK
    GITCHECK --> EDTLIB
    
    EDTLIB --> PROPNAME
    EDTLIB --> REQFALSE
    
    PROPNAME --> ALLOWLIST
```

### Property Naming Rules

Devicetree property names must use hyphens, not underscores, unless explicitly allowed by the `BINDINGS_PROPERTIES_AL` allowlist [scripts/ci/check_compliance.py:79-85](). The check utilizes `edtlib` for parsing YAML bindings [scripts/ci/check_compliance.py:66-66]().

**Sources**: [scripts/ci/check_compliance.py:66-66](), [scripts/ci/check_compliance.py:79-85]()

---

## MAINTAINERS System

The MAINTAINERS system automates code ownership and PR assignment based on file patterns.

### MAINTAINERS.yml Structure

```mermaid
graph TB
    MAINT["MAINTAINERS.yml"]
    
    subgraph "Area Definition"
        NAME["Area Name<br/>e.g., 'Bluetooth Host'"]
        STATUS["status:<br/>maintained|odd fixes|obsolete"]
        MAINTAINERS["maintainers:<br/>GitHub handles"]
        COLLABS["collaborators:<br/>GitHub handles"]
        LABELS["labels:<br/>GitHub labels to apply"]
        FILES["files:<br/>Path patterns"]
        REGEX["files-regex:<br/>Regex patterns"]
        EXCLUDE["files-exclude:<br/>Exclusion patterns"]
    end
    
    MAINT --> NAME
    NAME --> STATUS
    NAME --> MAINTAINERS
    NAME --> COLLABS
    NAME --> LABELS
    NAME --> FILES
    NAME --> REGEX
    NAME --> EXCLUDE
```

### Assignment Logic

The `set_assignees.py` script implementation handles reviewer selection and PR labeling [scripts/ci/set_assignees.py:6-21]().

**Size Label Assignment**:
PRs are categorized by size (XS to XL) based on the number of changed lines and commits [scripts/ci/set_assignees.py:38-50]().

| Label | Criteria |
|-------|----------|
| `size: XS` | 1 commit, ≤1 line changed, no manifest touched [scripts/ci/set_assignees.py:42-42]() |
| `size: S` | ≤9 lines changed [scripts/ci/set_assignees.py:43-43]() |
| `size: M` | ≤49 lines changed [scripts/ci/set_assignees.py:44-44]() |
| `size: L` | ≤499 lines changed [scripts/ci/set_assignees.py:45-45]() |
| `size: XL` | >499 lines changed [scripts/ci/set_assignees.py:46-46]() |

**Sources**: [scripts/ci/set_assignees.py:38-50](), [scripts/tests/ci/test_set_assignees.py:5-10]()

---

## Documentation Quality

Zephyr documentation follows strict guidelines to ensure readability and consistency across the project [doc/contribute/documentation/guidelines.rst:1-19]().

### Documentation Build Configuration

The documentation build is managed via Sphinx with custom extensions [doc/conf.py:72-99]().

| Extension | Purpose |
|-----------|---------|
| `zephyr.kconfig` | Renders Kconfig symbols [doc/conf.py:83-83]() |
| `zephyr.dtcompatible-role` | Links to Devicetree bindings [doc/conf.py:84-84]() |
| `sphinxcontrib.mermaid` | Renders mermaid diagrams [doc/conf.py:79-79]() |
| `zephyr.doxyrunner` | Orchestrates Doxygen for C API [doc/conf.py:88-88]() |

**Sources**: [doc/conf.py:72-99](), [doc/contribute/documentation/guidelines.rst:1-19]()

---

## Test Selection and CI Optimization

To optimize CI resource usage, Zephyr employs a modular test selection strategy [scripts/ci/test_plan_v2.py:5-9]().

### Test Selection Strategies

```mermaid
graph TB
    subgraph "Selection Strategies"
        IGNORE["IgnoreStrategy<br/>twister_ignore.txt"]
        DIRECT["DirectTestStrategy<br/>tests/ and samples/"]
        BOARD["BoardStrategy<br/>boards/ changes"]
        SOC["SoCStrategy<br/>soc/ changes"]
        MANIFEST["ManifestStrategy<br/>west.yml changes"]
        KCONFIG["KconfigImpactStrategy<br/>Symbol impact analysis"]
        MAINTAINER["MaintainerAreaStrategy<br/>MAINTAINERS.yml catch-all"]
    end
    
    FILES["Changed Files"]
    PLAN["testplan.json"]
    
    FILES --> IGNORE
    IGNORE --> DIRECT
    DIRECT --> BOARD
    BOARD --> SOC
    SOC --> MANIFEST
    MANIFEST --> KCONFIG
    KCONFIG --> MAINTAINER
    MAINTAINER --> PLAN
```

The `ComplexityStrategy` analyzes patchset complexity using `pydriller` and `lizard` to escalate testing for high-risk changes [scripts/ci/test_plan_v2.py:25-30]().

**Sources**: [scripts/ci/test_plan_v2.py:11-80](), [scripts/ci/test_plan_v2.py:132-155]()

---

## Summary

Zephyr's code quality infrastructure combines:

1. **Static Analysis**: Checkpatch, clang-format, and YAML validation [scripts/ci/check_compliance.py:1-51]().
2. **Compliance Checking**: Orchestrated by `check_compliance.py` using structured `FmtdFailure` reports [scripts/ci/check_compliance.py:189-212]().
3. **Automated Assignment**: Reviewer and label management based on `MAINTAINERS.yml` [scripts/ci/set_assignees.py:6-21]().
4. **Test Optimization**: Targeted test plan generation based on file impact [scripts/ci/test_plan_v2.py:5-9]().
5. **Documentation Standards**: Strict reStructuredText and Sphinx configuration [doc/conf.py:1-9]().

**Sources**: [scripts/ci/check_compliance.py:1-17](), [scripts/ci/set_assignees.py:1-10](), [scripts/ci/test_plan_v2.py:1-10]()

---

# Page: Twister Test Runner and Harnesses

# Twister Test Runner and Harnesses

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/bsim-tests-publish.yaml](.github/workflows/bsim-tests-publish.yaml)
- [.github/workflows/bsim-tests.yaml](.github/workflows/bsim-tests.yaml)
- [.github/workflows/clang.yaml](.github/workflows/clang.yaml)
- [.github/workflows/codecov.yaml](.github/workflows/codecov.yaml)
- [.github/workflows/codeql.yml](.github/workflows/codeql.yml)
- [.github/workflows/compliance.yml](.github/workflows/compliance.yml)
- [.github/workflows/daily_test_version.yml](.github/workflows/daily_test_version.yml)
- [.github/workflows/doc-build.yml](.github/workflows/doc-build.yml)
- [.github/workflows/doc-publish-pr.yml](.github/workflows/doc-publish-pr.yml)
- [.github/workflows/doc-publish.yml](.github/workflows/doc-publish.yml)
- [.github/workflows/doxygen-coverage-delta.yml](.github/workflows/doxygen-coverage-delta.yml)
- [.github/workflows/errno.yml](.github/workflows/errno.yml)
- [.github/workflows/footprint-tracking.yml](.github/workflows/footprint-tracking.yml)
- [.github/workflows/scorecards.yml](.github/workflows/scorecards.yml)
- [.github/workflows/stale_issue.yml](.github/workflows/stale_issue.yml)
- [.github/workflows/twister-publish.yaml](.github/workflows/twister-publish.yaml)
- [.github/workflows/twister.yaml](.github/workflows/twister.yaml)
- [cmake/linker_script/common/common-rom.cmake](cmake/linker_script/common/common-rom.cmake)
- [doc/develop/test/ztest.rst](doc/develop/test/ztest.rst)
- [include/zephyr/linker/common-rom/common-rom-ztest.ld](include/zephyr/linker/common-rom/common-rom-ztest.ld)
- [samples/subsys/testsuite/benchmark/CMakeLists.txt](samples/subsys/testsuite/benchmark/CMakeLists.txt)
- [samples/subsys/testsuite/benchmark/README.rst](samples/subsys/testsuite/benchmark/README.rst)
- [samples/subsys/testsuite/benchmark/prj.conf](samples/subsys/testsuite/benchmark/prj.conf)
- [samples/subsys/testsuite/benchmark/src/main.c](samples/subsys/testsuite/benchmark/src/main.c)
- [samples/subsys/testsuite/benchmark/testcase.yaml](samples/subsys/testsuite/benchmark/testcase.yaml)
- [scripts/ci/pylintrc](scripts/ci/pylintrc)
- [scripts/pylib/pytest-twister-harness/src/twister_harness/__init__.py](scripts/pylib/pytest-twister-harness/src/twister_harness/__init__.py)
- [scripts/pylib/pytest-twister-harness/src/twister_harness/device/hardware_adapter.py](scripts/pylib/pytest-twister-harness/src/twister_harness/device/hardware_adapter.py)
- [scripts/pylib/pytest-twister-harness/src/twister_harness/fixtures.py](scripts/pylib/pytest-twister-harness/src/twister_harness/fixtures.py)
- [scripts/pylib/pytest-twister-harness/src/twister_harness/helpers/domains_helper.py](scripts/pylib/pytest-twister-harness/src/twister_harness/helpers/domains_helper.py)
- [scripts/pylib/pytest-twister-harness/src/twister_harness/plugin.py](scripts/pylib/pytest-twister-harness/src/twister_harness/plugin.py)
- [scripts/pylib/pytest-twister-harness/src/twister_harness/twister_harness_config.py](scripts/pylib/pytest-twister-harness/src/twister_harness/twister_harness_config.py)
- [scripts/pylib/pytest-twister-harness/tests/twister_harness_config_test.py](scripts/pylib/pytest-twister-harness/tests/twister_harness_config_test.py)
- [scripts/pylib/twister/twisterlib/constants.py](scripts/pylib/twister/twisterlib/constants.py)
- [scripts/pylib/twister/twisterlib/environment.py](scripts/pylib/twister/twisterlib/environment.py)
- [scripts/pylib/twister/twisterlib/error.py](scripts/pylib/twister/twisterlib/error.py)
- [scripts/pylib/twister/twisterlib/handlers.py](scripts/pylib/twister/twisterlib/handlers.py)
- [scripts/pylib/twister/twisterlib/hardwaredata.py](scripts/pylib/twister/twisterlib/hardwaredata.py)
- [scripts/pylib/twister/twisterlib/hardwaremap.py](scripts/pylib/twister/twisterlib/hardwaremap.py)
- [scripts/pylib/twister/twisterlib/harness.py](scripts/pylib/twister/twisterlib/harness.py)
- [scripts/pylib/twister/twisterlib/harnessconfig.py](scripts/pylib/twister/twisterlib/harnessconfig.py)
- [scripts/pylib/twister/twisterlib/platform.py](scripts/pylib/twister/twisterlib/platform.py)
- [scripts/pylib/twister/twisterlib/runner.py](scripts/pylib/twister/twisterlib/runner.py)
- [scripts/pylib/twister/twisterlib/testinstance.py](scripts/pylib/twister/twisterlib/testinstance.py)
- [scripts/pylib/twister/twisterlib/testplan.py](scripts/pylib/twister/twisterlib/testplan.py)
- [scripts/pylib/twister/twisterlib/testsuite.py](scripts/pylib/twister/twisterlib/testsuite.py)
- [scripts/pylib/twister/twisterlib/testsuitedata.py](scripts/pylib/twister/twisterlib/testsuitedata.py)
- [scripts/schemas/twister/platform-schema.yaml](scripts/schemas/twister/platform-schema.yaml)
- [scripts/schemas/twister/testsuite-schema.yaml](scripts/schemas/twister/testsuite-schema.yaml)
- [scripts/tests/twister/pytest_integration/test_harness_pytest.py](scripts/tests/twister/pytest_integration/test_harness_pytest.py)
- [scripts/tests/twister/test_data/testsuites_integration/tests/test_integration/test_data.yaml](scripts/tests/twister/test_data/testsuites_integration/tests/test_integration/test_data.yaml)
- [scripts/tests/twister/test_environment.py](scripts/tests/twister/test_environment.py)
- [scripts/tests/twister/test_handlers.py](scripts/tests/twister/test_handlers.py)
- [scripts/tests/twister/test_hardwaremap.py](scripts/tests/twister/test_hardwaremap.py)
- [scripts/tests/twister/test_harness.py](scripts/tests/twister/test_harness.py)
- [scripts/tests/twister/test_runner.py](scripts/tests/twister/test_runner.py)
- [scripts/tests/twister/test_testplan.py](scripts/tests/twister/test_testplan.py)
- [scripts/tests/twister/test_testsuite.py](scripts/tests/twister/test_testsuite.py)
- [scripts/tests/twister/test_twister.py](scripts/tests/twister/test_twister.py)
- [scripts/tests/twister_blackbox/test_shuffle.py](scripts/tests/twister_blackbox/test_shuffle.py)
- [subsys/testsuite/ztest/CMakeLists.txt](subsys/testsuite/ztest/CMakeLists.txt)
- [subsys/testsuite/ztest/Kconfig](subsys/testsuite/ztest/Kconfig)
- [subsys/testsuite/ztest/benchmark/CMakeLists.txt](subsys/testsuite/ztest/benchmark/CMakeLists.txt)
- [subsys/testsuite/ztest/benchmark/Kconfig](subsys/testsuite/ztest/benchmark/Kconfig)
- [subsys/testsuite/ztest/benchmark/benchmark.ld](subsys/testsuite/ztest/benchmark/benchmark.ld)
- [subsys/testsuite/ztest/benchmark/src/benchmark.c](subsys/testsuite/ztest/benchmark/src/benchmark.c)
- [subsys/testsuite/ztest/include/zephyr/benchmark.h](subsys/testsuite/ztest/include/zephyr/benchmark.h)
- [subsys/testsuite/ztest/include/zephyr/ztest.h](subsys/testsuite/ztest/include/zephyr/ztest.h)
- [subsys/testsuite/ztest/include/zephyr/ztest_test.h](subsys/testsuite/ztest/include/zephyr/ztest_test.h)
- [subsys/testsuite/ztest/src/ztest.c](subsys/testsuite/ztest/src/ztest.c)
- [tests/robot/NativeSimLibrary.py](tests/robot/NativeSimLibrary.py)
- [tests/robot/QemuSimLibrary.py](tests/robot/QemuSimLibrary.py)
- [tests/robot/SimLibraryBase.py](tests/robot/SimLibraryBase.py)
- [tests/robot/common_native.robot](tests/robot/common_native.robot)
- [tests/robot/common_qemu.robot](tests/robot/common_qemu.robot)
- [tests/ztest/ztest_param/prj.conf](tests/ztest/ztest_param/prj.conf)
- [tests/ztest/ztest_param/src/main.c](tests/ztest/ztest_param/src/main.c)
- [tests/ztest/ztest_param/testcase.yaml](tests/ztest/ztest_param/testcase.yaml)

</details>



Twister is the primary test runner for the Zephyr RTOS, responsible for discovering test suites, managing build configurations across diverse hardware platforms, and orchestrating execution via various harnesses and handlers. It ensures code quality through extensive automation in both local development and Continuous Integration (CI) environments.

## Twister Architecture

Twister is implemented as a Python-based infrastructure located primarily in `scripts/pylib/twister/twisterlib/`. Its lifecycle consists of three major phases: Test Plan Generation, Build Orchestration, and Execution/Reporting.

### Test Plan Generation
The `TestPlan` class [scripts/pylib/twister/twisterlib/testplan.py:147-194]() is the central entity that coordinates the discovery of tests and platforms. 

1.  **Discovery**: Twister scans the repository for `testcase.yaml`, `tests.yaml`, or `sample.yaml` files [scripts/pylib/twister/twisterlib/testplan.py:159-163]().
2.  **Filtering**: Tests are filtered based on platform capabilities (RAM, Flash), toolchain compatibility, and tags [scripts/pylib/twister/twisterlib/testplan.py:50-69]().
3.  **Instance Creation**: For every valid combination of a `TestSuite` and a `Platform`, a `TestInstance` is created [scripts/pylib/twister/twisterlib/testplan.py:178]().

### Build and Execution Flow
The `TwisterRunner` manages the execution pipeline using a pool of worker processes. Each `TestInstance` is processed through a series of handlers that abstract the underlying execution environment.

#### Twister Core Data Flow
The following diagram illustrates how Twister transforms test definitions into execution results.

**Twister Execution Pipeline**
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Test Requirements (YAML)"]
        B["Platform Specs"]
    end

    subgraph "Code Entity Space"
        C["TestPlan.discover()"]
        D["TestSuite class"]
        E["Platform class"]
        F["TestInstance"]
        G["ProjectBuilder"]
        H["Handler (Base Class)"]
        I["Harness (Base Class)"]
    end

    A --> C
    B --> C
    C --> D
    C --> E
    D & E --> F
    F --> G
    G --> H
    H --> I
    I --> J["TwisterStatus (PASS/FAIL/SKIP)"]
```
Sources: [scripts/pylib/twister/twisterlib/testplan.py:210-215](), [scripts/pylib/twister/twisterlib/runner.py:55-61](), [scripts/pylib/twister/twisterlib/testinstance.py:1-50]()

## Harnesses and Handlers

Twister separates the *execution* of the binary (Handlers) from the *interpretation* of its output (Harnesses).

### Handlers
Handlers manage the lifecycle of the test execution process.
*   **`Handler` (Base)**: Defines the interface for terminating processes and tracking execution time [scripts/pylib/twister/twisterlib/handlers.py:78-112]().
*   **`DeviceHandler`**: Manages flashing and serial communication with physical hardware [scripts/pylib/twister/twisterlib/handlers.py:440-500]().
*   **`SimulationHandler`**: Handles execution in QEMU, Renode, or other simulators.

### Harnesses
Harnesses parse the output stream to determine success or failure.
*   **`Ztest` Harness**: The most common harness, looking for `PROJECT EXECUTION SUCCESSFUL` or specific Ztest suite results [scripts/pylib/twister/twisterlib/harness.py:45-78]().
*   **`Pytest` Harness**: Integrates with the Python `pytest` framework for complex integration scenarios [scripts/pylib/twister/twisterlib/harness.py:24-34]().
*   **`Robot` Harness**: Supports Robot Framework suites [scripts/pylib/twister/twisterlib/harness.py:202-205]().

**Harness-Handler Interaction**
```mermaid
sequenceDiagram
    participant R as TwisterRunner
    participant PB as ProjectBuilder
    participant H as Handler (e.g., DeviceHandler)
    participant HR as Harness (e.g., Ztest)

    R->>PB: build(instance)
    PB->>H: run()
    H->>H: Flash / Spawn Process
    loop Serial/Stdout Stream
        H->>HR: handle(line)
        HR->>HR: regex_match(line)
    end
    HR-->>H: set_status(TwisterStatus)
    H-->>R: report_out()
```
Sources: [scripts/pylib/twister/twisterlib/runner.py:430-460](), [scripts/pylib/twister/twisterlib/handlers.py:160-192](), [scripts/pylib/twister/twisterlib/harness.py:171-200]()

## Ztest Framework

Ztest is the C-based testing framework that runs on the target device. It provides macros like `ZTEST_SUITE` and `ZTEST` to define test structures [doc/develop/test/ztest.rst:16-52]().

Key features include:
*   **Fixtures**: Setup and teardown functions for suites [doc/develop/test/ztest.rst:67-107]().
*   **Parameterized Tests**: Running the same test logic with different input values [doc/develop/test/ztest.rst:129-165]().
*   **Output Format**: Ztest prints standardized strings (e.g., `TC_PASS`, `TC_FAIL`) that the Twister `Ztest` harness parses to update the `TestInstance` status [subsys/testsuite/ztest/src/ztest.c:97-105]().

Sources: [doc/develop/test/ztest.rst:1-110](), [subsys/testsuite/ztest/src/ztest.c:58-105]()

## CI Integration via GitHub Actions

Zephyr uses GitHub Actions to run Twister at scale. The workflow is defined in `.github/workflows/twister.yaml`.

1.  **Plan Preparation**: The `twister-build-prep` job invokes `scripts/ci/test_plan_v2.py` to determine which tests are affected by the PR [ .github/workflows/twister.yaml:26-101]().
2.  **Sharding**: The test plan is split into multiple shards (subsets) to run in parallel across a matrix of runners [ .github/workflows/twister.yaml:102-125]().
3.  **Execution**: Each runner executes a subset of tests using `twister` with specific CI options like `--integration` and `--clobber-output` [ .github/workflows/twister.yaml:147-150]().

Sources: [ .github/workflows/twister.yaml:1-150]()

## Adding and Maintaining Tests

### Adding a New Test
1.  **Create Directory**: Place test source in `tests/` or `samples/`.
2.  **Define YAML**: Create a `testcase.yaml` file defining the test scenarios.
    ```yaml
    tests:
      example.feature_x:
        tags: kernel bluetooth
        platform_allow: qemu_x86 nrf52840_dk
        harness: ztest
    ```
3.  **Implement C Code**: Use Ztest macros to implement the logic.
    ```c
    ZTEST_SUITE(feature_x_suite, NULL, NULL, NULL, NULL, NULL);
    ZTEST(feature_x_suite, test_logic) {
        zassert_true(true, "Logic failed");
    }
    ```

### Maintaining Tests
*   **Quarantine**: If a test becomes flaky, it can be added to a quarantine file to be skipped or tracked separately [scripts/pylib/twister/twisterlib/testplan.py:42]().
*   **Filtering**: Use `platform_exclude` or `arch_allow` in YAML to prevent tests from running on incompatible hardware [scripts/pylib/twister/twisterlib/testplan.py:118-128]().

Sources: [scripts/pylib/twister/twisterlib/testplan.py:152-163](), [doc/develop/test/ztest.rst:49-65](), [scripts/pylib/twister/twisterlib/testsuite.py:83-86]()

---

# Page: Release Documentation

# Release Documentation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [arch/xtensa/Kconfig](arch/xtensa/Kconfig)
- [arch/xtensa/core/CMakeLists.txt](arch/xtensa/core/CMakeLists.txt)
- [arch/xtensa/core/fatal.c](arch/xtensa/core/fatal.c)
- [arch/xtensa/core/gen_zsr.py](arch/xtensa/core/gen_zsr.py)
- [arch/xtensa/core/mpu/mpu_core.c](arch/xtensa/core/mpu/mpu_core.c)
- [arch/xtensa/core/mpu/mpu_regions.c](arch/xtensa/core/mpu/mpu_regions.c)
- [arch/xtensa/core/vector_handlers.c](arch/xtensa/core/vector_handlers.c)
- [arch/xtensa/core/xtensa_asm2_util.S](arch/xtensa/core/xtensa_asm2_util.S)
- [arch/xtensa/core/xtensa_backtrace.c](arch/xtensa/core/xtensa_backtrace.c)
- [arch/xtensa/include/xtensa_exc.h](arch/xtensa/include/xtensa_exc.h)
- [doc/build/dts/bindings-upstream.rst](doc/build/dts/bindings-upstream.rst)
- [doc/kernel/services/smp/smp.rst](doc/kernel/services/smp/smp.rst)
- [doc/releases/migration-guide-4.4.rst](doc/releases/migration-guide-4.4.rst)
- [doc/releases/migration-guide-4.5.rst](doc/releases/migration-guide-4.5.rst)
- [doc/releases/release-notes-4.4.rst](doc/releases/release-notes-4.4.rst)
- [doc/releases/release-notes-4.5.rst](doc/releases/release-notes-4.5.rst)
- [doc/security/vulnerabilities.rst](doc/security/vulnerabilities.rst)
- [doc/security/vulnerabilities/2017.rst](doc/security/vulnerabilities/2017.rst)
- [doc/security/vulnerabilities/2019.rst](doc/security/vulnerabilities/2019.rst)
- [doc/security/vulnerabilities/2020.rst](doc/security/vulnerabilities/2020.rst)
- [doc/security/vulnerabilities/2021.rst](doc/security/vulnerabilities/2021.rst)
- [doc/security/vulnerabilities/2022.rst](doc/security/vulnerabilities/2022.rst)
- [doc/security/vulnerabilities/2023.rst](doc/security/vulnerabilities/2023.rst)
- [doc/security/vulnerabilities/2024.rst](doc/security/vulnerabilities/2024.rst)
- [doc/security/vulnerabilities/2025.rst](doc/security/vulnerabilities/2025.rst)
- [doc/services/connectivity/networking/net_config_guide.rst](doc/services/connectivity/networking/net_config_guide.rst)
- [drivers/audio/Kconfig.dmic_infineon](drivers/audio/Kconfig.dmic_infineon)
- [drivers/audio/dmic_ambiq_pdm.c](drivers/audio/dmic_ambiq_pdm.c)
- [drivers/audio/dmic_infineon.c](drivers/audio/dmic_infineon.c)
- [drivers/audio/dmic_mcux.c](drivers/audio/dmic_mcux.c)
- [drivers/audio/dmic_nrfx_pdm.c](drivers/audio/dmic_nrfx_pdm.c)
- [drivers/audio/dmic_nxp_micfil.c](drivers/audio/dmic_nxp_micfil.c)
- [drivers/video/CMakeLists.txt](drivers/video/CMakeLists.txt)
- [drivers/video/Kconfig](drivers/video/Kconfig)
- [drivers/video/Kconfig.arducam_mega](drivers/video/Kconfig.arducam_mega)
- [drivers/video/Kconfig.hm01b0](drivers/video/Kconfig.hm01b0)
- [drivers/video/Kconfig.imx219](drivers/video/Kconfig.imx219)
- [drivers/video/Kconfig.sw_generator](drivers/video/Kconfig.sw_generator)
- [drivers/video/hm01b0.c](drivers/video/hm01b0.c)
- [drivers/video/hm0360.c](drivers/video/hm0360.c)
- [drivers/video/imx219.c](drivers/video/imx219.c)
- [drivers/video/imx335.c](drivers/video/imx335.c)
- [drivers/video/ov5640.c](drivers/video/ov5640.c)
- [drivers/video/ov767x.c](drivers/video/ov767x.c)
- [drivers/video/video_arducam_mega.c](drivers/video/video_arducam_mega.c)
- [drivers/video/video_common.c](drivers/video/video_common.c)
- [drivers/video/video_ctrls.c](drivers/video/video_ctrls.c)
- [drivers/video/video_ctrls.h](drivers/video/video_ctrls.h)
- [drivers/video/video_emul_imager.c](drivers/video/video_emul_imager.c)
- [drivers/video/video_mcux_csi.c](drivers/video/video_mcux_csi.c)
- [drivers/video/video_stm32_dcmi.c](drivers/video/video_stm32_dcmi.c)
- [drivers/video/video_stm32_dcmipp.c](drivers/video/video_stm32_dcmipp.c)
- [drivers/video/video_sw_generator.c](drivers/video/video_sw_generator.c)
- [drivers/video/video_sw_generator_input/color_bar.jpg](drivers/video/video_sw_generator_input/color_bar.jpg)
- [drivers/video/video_sw_generator_input/color_bar.png](drivers/video/video_sw_generator_input/color_bar.png)
- [drivers/video/video_sw_generator_input/color_bar_hflip.jpg](drivers/video/video_sw_generator_input/color_bar_hflip.jpg)
- [drivers/video/video_sw_generator_input/color_bar_hflip.png](drivers/video/video_sw_generator_input/color_bar_hflip.png)
- [dts/bindings/video/arducam,mega.yaml](dts/bindings/video/arducam,mega.yaml)
- [dts/bindings/video/ovti,ov7670.yaml](dts/bindings/video/ovti,ov7670.yaml)
- [dts/bindings/video/ovti,ov7675.yaml](dts/bindings/video/ovti,ov7675.yaml)
- [dts/bindings/video/sony,imx219.yaml](dts/bindings/video/sony,imx219.yaml)
- [include/zephyr/arch/xtensa/atomic_xtensa.h](include/zephyr/arch/xtensa/atomic_xtensa.h)
- [include/zephyr/arch/xtensa/mpu.h](include/zephyr/arch/xtensa/mpu.h)
- [include/zephyr/audio/dmic.h](include/zephyr/audio/dmic.h)
- [include/zephyr/drivers/video-controls.h](include/zephyr/drivers/video-controls.h)
- [include/zephyr/drivers/video.h](include/zephyr/drivers/video.h)
- [include/zephyr/drivers/video/arducam_mega.h](include/zephyr/drivers/video/arducam_mega.h)
- [include/zephyr/sys/set.h](include/zephyr/sys/set.h)
- [include/zephyr/video/video.h](include/zephyr/video/video.h)
- [kernel/usage.c](kernel/usage.c)
- [lib/utils/CMakeLists.txt](lib/utils/CMakeLists.txt)
- [lib/utils/set.c](lib/utils/set.c)
- [samples/drivers/video/capture/CMakeLists.txt](samples/drivers/video/capture/CMakeLists.txt)
- [samples/drivers/video/capture/Kconfig](samples/drivers/video/capture/Kconfig)
- [samples/drivers/video/capture/src/main.c](samples/drivers/video/capture/src/main.c)
- [samples/drivers/video/capture/src/transform.h](samples/drivers/video/capture/src/transform.h)
- [soc/cdns/sample_controller32/include/xtensa-sample-controller32.ld](soc/cdns/sample_controller32/include/xtensa-sample-controller32.ld)
- [soc/cdns/sample_controller32/mpu.c](soc/cdns/sample_controller32/mpu.c)
- [tests/drivers/video/api/CMakeLists.txt](tests/drivers/video/api/CMakeLists.txt)
- [tests/drivers/video/api/src/video_common.c](tests/drivers/video/api/src/video_common.c)
- [tests/drivers/video/api/src/video_formats.c](tests/drivers/video/api/src/video_formats.c)
- [tests/drivers/video/test_pattern/src/main.c](tests/drivers/video/test_pattern/src/main.c)

</details>



## Purpose and Scope

This page documents the Zephyr RTOS release documentation system, which provides version-specific information about features, changes, and migration requirements for each Zephyr release. Release documentation consists of two complementary components:

1.  **Release Notes**: Highlight new features, enhancements, security fixes, and additions.
2.  **Migration Guides**: Detail breaking changes and required code modifications when upgrading.

For information about the build system and CI/CD infrastructure that supports releases, see [Build System and Configuration](#2). For documentation about West meta-tool version management, see [West Manifest and Module Dependencies](#1.1).

---

## Release Documentation Structure

### Documentation Types and Their Purposes

```mermaid
graph TB
    subgraph "Release Documentation Ecosystem"
        RELEASE["Release X.Y.Z"]
        
        subgraph "Release Notes"
            RN_MAJOR["Major Enhancements<br/>New Features"]
            RN_SECURITY["Security Vulnerabilities<br/>CVE Listings"]
            RN_API["New APIs<br/>Deprecated APIs"]
            RN_BOARDS["New Boards<br/>New Shields"]
            RN_DRIVERS["New Drivers<br/>New Samples"]
        end
        
        subgraph "Migration Guide"
            MG_BREAKING["Breaking Changes<br/>by Subsystem"]
            MG_BUILD["Build System Changes"]
            MG_API["API Removals<br/>Replacements"]
            MG_CONFIG["Kconfig Changes"]
            MG_DTS["DeviceTree Changes"]
        end
        
        subgraph "Documentation Files"
            RN_FILE["doc/releases/release-notes-X.Y.rst"]
            MG_FILE["doc/releases/migration-guide-X.Y.rst"]
        end
    end
    
    RELEASE --> RN_MAJOR
    RELEASE --> MG_BREAKING
    
    RN_MAJOR --> RN_FILE
    RN_SECURITY --> RN_FILE
    RN_API --> RN_FILE
    RN_BOARDS --> RN_FILE
    RN_DRIVERS --> RN_FILE
    
    MG_BREAKING --> MG_FILE
    MG_BUILD --> MG_FILE
    MG_API --> MG_FILE
    MG_CONFIG --> MG_FILE
    MG_DTS --> MG_FILE
    
    RN_FILE -.references.-> MG_FILE
    MG_FILE -.references.-> RN_FILE
```

**Sources**: [doc/releases/release-notes-4.4.rst:4-25](), [doc/releases/migration-guide-4.4.rst:4-18]()

---

## Release Notes Structure

### Content Organization

Release notes files follow a standardized structure defined at the top of each file. The file begins with metadata directives and a reference anchor.

| Section | Purpose | Content Type |
| :--- | :--- | :--- |
| Security Vulnerability Related | CVE listings with links to advisories | Security fixes |
| API Changes | Removed, deprecated, and new APIs | Code interface changes |
| New Boards | Hardware platforms added | Board support |
| New Shields | Add-on hardware support | Shield definitions |
| New Drivers | Device driver additions | Driver implementations |
| New Samples | Example applications | Sample code |
| DeviceTree | DT macro additions | Hardware description |
| Libraries/Subsystems | Per-subsystem enhancements | Feature additions |

**Sources**: [doc/releases/release-notes-4.4.rst:124-290](), [doc/releases/release-notes-4.5.rst:41-216]()

### Security Vulnerability Tracking

```mermaid
graph LR
    CVE["CVE Identifier"]
    ADVISORY["Security Advisory"]
    GHSA["GitHub Security Advisory"]
    EMBARGO["Embargo Period"]
    RELEASE["Release Notes"]
    
    CVE --> ADVISORY
    ADVISORY --> GHSA
    CVE --> EMBARGO
    EMBARGO --> RELEASE
    GHSA --> RELEASE
    
    style RELEASE fill:#f9f9f9
```

Security vulnerabilities are documented with CVE identifiers and links to detailed advisories. Vulnerabilities are tracked in `doc/security/vulnerabilities.rst` and cross-referenced in releases.

**Example CVE Documentation Pattern**:
*   `:cve:`2026-0849``: crypto: ATAES132A response length allows stack buffer overflow [doc/security/vulnerabilities.rst:31-34]()
*   `:cve:`2026-1681``: net: Stack Overflow with Ping (to own IP Address) [doc/security/vulnerabilities.rst:112-115]()

**Sources**: [doc/releases/release-notes-4.4.rst:127-162](), [doc/security/vulnerabilities.rst:28-179]()

---

## Migration Guide Structure

### Subsystem-Organized Breaking Changes

Migration guides organize breaking changes by subsystem to help developers identify what needs updating in their applications.

```mermaid
graph TB
    subgraph "Migration Guide Sections"
        BUILD["Build System<br/>CMake, Kconfig changes"]
        KERNEL["Kernel<br/>Core API changes"]
        BOARDS["Boards<br/>Board renames, config changes"]
        DRIVERS["Device Drivers and Devicetree<br/>Driver API changes, DT updates"]
        BT["Bluetooth<br/>Host, Controller, Mesh changes"]
        NET["Networking<br/>Stack changes, protocol updates"]
        OTHER["Other Subsystems<br/>Cellular, Crypto, Flash Map, etc."]
    end
    
    APP["Application Code"]
    
    APP --> BUILD
    APP --> KERNEL
    APP --> BOARDS
    APP --> DRIVERS
    APP --> BT
    APP --> NET
    APP --> OTHER
```

**Sources**: [doc/releases/migration-guide-4.4.rst:29-150](), [doc/releases/migration-guide-4.5.rst:26-117]()

### Change Classification

Each migration guide entry includes the specific API or behavior change and the required developer action. For example, in v4.5.0, `_k_neg_eagain` is renamed to `_errno_neg_egain` as `errno` migrated to `lib/libc/common` [doc/releases/migration-guide-4.5.rst:32-33]().

**Sources**: [doc/releases/migration-guide-4.5.rst:32-45]()

---

## API Change Documentation

### API Lifecycle

```mermaid
graph TB
    subgraph "API Lifecycle"
        NEW["New APIs<br/>Just added"]
        DEPRECATED["Deprecated APIs<br/>Still work, warnings issued"]
        REMOVED["Removed APIs<br/>No longer available"]
    end
    
    subgraph "Documentation Location"
        RN["Release Notes<br/>New and Deprecated"]
        MG["Migration Guide<br/>Removed and Replacements"]
    end
    
    NEW --> RN
    DEPRECATED --> RN
    REMOVED --> MG
    
    DEPRECATED -.future removal.-> REMOVED
```

**Sources**: [doc/releases/release-notes-4.5.rst:56-189](), [doc/releases/migration-guide-4.5.rst:120-130]()

### Deprecated and Removed APIs

In v4.5.0, the `DEVICE_API` macro became mandatory for declaring device driver API instances [doc/releases/migration-guide-4.5.rst:123-125](). Audio codec drivers now use `DEVICE_API(audio_codec, ...)` instead of `struct audio_codec_api` [doc/releases/migration-guide-4.5.rst:150-154]().

**Removed APIs in v4.5.0**:
*   `net_if_ipv4_get_netmask()` [doc/releases/release-notes-4.5.rst:64]()
*   `openthread_start()` [doc/releases/release-notes-4.5.rst:69]()
*   West sign support for `imgtool` [doc/releases/release-notes-4.5.rst:81]()

**Sources**: [doc/releases/release-notes-4.5.rst:56-81](), [doc/releases/migration-guide-4.5.rst:120-157]()

---

## Architecture and Subsystem Updates

### Xtensa MMU and MPU Refactor
Release 4.5.0 introduces major updates to Xtensa memory management. The MPU core implementation in `arch/xtensa/core/mpu/mpu_core.c` manages foreground and background maps [arch/xtensa/core/mpu/mpu_core.c:38-60]().

### Video Subsystem Enhancements
The video driver API in `include/zephyr/drivers/video.h` defines structures for frame formats (`video_format`) and buffer management (`video_buffer`) [include/zephyr/drivers/video.h:71-173](). Common buffer allocation logic is centralized in `drivers/video/video_common.c` [drivers/video/video_common.c:66-94]().

**Sources**: [arch/xtensa/core/mpu/mpu_core.c:31-74](), [include/zephyr/drivers/video.h:146-173](), [drivers/video/video_common.c:156-173]()

---

## Board and Shield Documentation

### Board Rename and Removal Tracking
*   **v4.4.0**: Ai-Thinker `ai_m62_12f` renamed to `ai_m62_12f_kit` [doc/releases/migration-guide-4.4.rst:88-89]().
*   **v4.5.0**: Ezurio `bl54l15u_dvk` removed; users should migrate to `bl54l15_dvk` variants [doc/releases/migration-guide-4.5.rst:103-106]().

### New Board Support
Release 4.4.0 added support for 121 new boards and 31 new shields [doc/releases/release-notes-4.4.rst:115-117]().

---

## Child Pages

For detailed release-specific information, refer to the following pages:

*   [Zephyr 4.3.0 Release](#11.1) — Release features, API changes, and migration requirements.
*   [Zephyr 4.4.0 Release](#11.2) — Migration guide for C17 transition, board renames, and ARM Cortex-M performance updates [doc/releases/release-notes-4.4.rst:39-84]().
*   [Zephyr 4.5.0 Release](#11.3) — Migration guide for `DEVICE_API` requirements, Xtensa MPU refactor, and scheduler CPU mask semantics [doc/releases/migration-guide-4.5.rst:35-130]().

---

## Key Implementation Files

| File | Purpose |
| :--- | :--- |
| [doc/releases/release-notes-4.4.rst]() | 4.4.0 Release Notes |
| [doc/releases/migration-guide-4.4.rst]() | 4.4.0 Migration Guide |
| [doc/releases/release-notes-4.5.rst]() | 4.5.0 Release Notes (Working Draft) |
| [doc/releases/migration-guide-4.5.rst]() | 4.5.0 Migration Guide (Working Draft) |
| [doc/security/vulnerabilities.rst]() | Central Vulnerability Tracking |

**Sources**: [doc/releases/release-notes-4.4.rst:1](), [doc/releases/migration-guide-4.4.rst:1](), [doc/releases/release-notes-4.5.rst:1](), [doc/releases/migration-guide-4.5.rst:1](), [doc/security/vulnerabilities.rst:1]()

---

# Page: Zephyr 4.3.0 Release

# Zephyr 4.3.0 Release

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [boards/infineon/kit_pse84_ai/Kconfig.kit_pse84_ai](boards/infineon/kit_pse84_ai/Kconfig.kit_pse84_ai)
- [boards/infineon/kit_pse84_ai/board.cmake](boards/infineon/kit_pse84_ai/board.cmake)
- [boards/infineon/kit_pse84_ai/board.yml](boards/infineon/kit_pse84_ai/board.yml)
- [boards/infineon/kit_pse84_ai/kit_pse84_ai_m33_ns.dts](boards/infineon/kit_pse84_ai/kit_pse84_ai_m33_ns.dts)
- [boards/infineon/kit_pse84_ai/kit_pse84_ai_m33_ns.yaml](boards/infineon/kit_pse84_ai/kit_pse84_ai_m33_ns.yaml)
- [boards/infineon/kit_pse84_ai/kit_pse84_ai_m33_ns_defconfig](boards/infineon/kit_pse84_ai/kit_pse84_ai_m33_ns_defconfig)
- [boards/infineon/kit_pse84_eval/board.cmake](boards/infineon/kit_pse84_eval/board.cmake)
- [doc/releases/migration-guide-4.3.rst](doc/releases/migration-guide-4.3.rst)
- [doc/security/vulnerabilities.rst](doc/security/vulnerabilities.rst)
- [doc/security/vulnerabilities/2017.rst](doc/security/vulnerabilities/2017.rst)
- [doc/security/vulnerabilities/2019.rst](doc/security/vulnerabilities/2019.rst)
- [doc/security/vulnerabilities/2020.rst](doc/security/vulnerabilities/2020.rst)
- [doc/security/vulnerabilities/2021.rst](doc/security/vulnerabilities/2021.rst)
- [doc/security/vulnerabilities/2022.rst](doc/security/vulnerabilities/2022.rst)
- [doc/security/vulnerabilities/2023.rst](doc/security/vulnerabilities/2023.rst)
- [doc/security/vulnerabilities/2024.rst](doc/security/vulnerabilities/2024.rst)
- [doc/security/vulnerabilities/2025.rst](doc/security/vulnerabilities/2025.rst)
- [modules/trusted-firmware-m/CMakeLists.txt](modules/trusted-firmware-m/CMakeLists.txt)
- [modules/trusted-firmware-m/Kconfig.tfm](modules/trusted-firmware-m/Kconfig.tfm)

</details>



## Purpose and Scope

This document provides comprehensive release notes for Zephyr RTOS version 4.3.0, covering major enhancements, API changes, security fixes, new hardware support, and migration requirements. This release introduces significant new subsystems including USB Device "Next" stack, CPU frequency scaling, instrumentation framework, and OCPP 1.6 support, along with 105 new board definitions and 39 new shields.

For information about migrating applications from Zephyr 4.2.0 to 4.3.0, see the migration guide at [doc/releases/migration-guide-4.3.rst:1-562]().

## Major Enhancements

### USB Device "Next" Stack

The new USB device stack, built on the modern UDC (USB Device Controller) API, is now the default implementation, replacing the legacy stack. The new stack provides:

- Multiple simultaneous controller support
- Runtime configuration capabilities
- Improved architecture and maintainability
- The legacy stack is deprecated and will be removed in Zephyr 4.5

**Configuration**: `CONFIG_USB_DEVICE_STACK_NEXT` (enabled by default)

Sources: [doc/releases/release-notes-4.3.rst:36-40]()

### CPU Frequency Scaling Subsystem

A new experimental subsystem enables dynamic, policy-driven CPU clock adjustments to balance power consumption and performance. The subsystem includes:

- **CPU Frequency Control**: `CONFIG_CPU_FREQ` - Main subsystem enabler
- **CPU Load Tracking**: `CONFIG_CPU_LOAD` - Provides CPU usage metrics based on scheduler statistics
- Integration with power management policies

The CPU load subsystem allows applications to obtain usage metrics that can drive frequency scaling decisions.

Sources: [doc/releases/release-notes-4.3.rst:42-46](), [doc/releases/release-notes-4.3.rst:209-213]()

### Instrumentation Subsystem

The new instrumentation subsystem simplifies tracing and profiling by leveraging compiler-managed function instrumentation:

**Instrumentation Architecture**
```mermaid
graph TB
    subgraph "Instrumentation Modes"
        CALLGRAPH["CONFIG_INSTRUMENTATION_MODE_CALLGRAPH<br/>Call-graph tracing"]
        STATISTICAL["CONFIG_INSTRUMENTATION_MODE_STATISTICAL<br/>Statistical profiling"]
    end
    
    subgraph "Configuration Options"
        BUFFER["CONFIG_INSTRUMENTATION_MODE_CALLGRAPH_BUFFER_SIZE"]
        OVERWRITE["CONFIG_INSTRUMENTATION_MODE_CALLGRAPH_BUFFER_OVERWRITE"]
        MAX_FUNC["CONFIG_INSTRUMENTATION_MODE_STATISTICAL_MAX_NUM_FUNC"]
        MAX_DEPTH["CONFIG_INSTRUMENTATION_MODE_STATISTICAL_MAX_CALL_DEPTH"]
    end
    
    subgraph "Control Functions"
        TRIGGER["CONFIG_INSTRUMENTATION_TRIGGER_FUNCTION"]
        STOPPER["CONFIG_INSTRUMENTATION_STOPPER_FUNCTION"]
        EXCLUDE_FUNC["CONFIG_INSTRUMENTATION_EXCLUDE_FUNCTION_LIST"]
        EXCLUDE_FILE["CONFIG_INSTRUMENTATION_EXCLUDE_FILE_LIST"]
    end
    
    subgraph "Runtime API"
        INIT["instr_init()"]
        ENABLE["instr_enable()"]
        DISABLE["instr_disable()"]
        DUMP["instr_dump_buffer_uart()"]
    end
    
    CALLGRAPH --> BUFFER
    CALLGRAPH --> OVERWRITE
    STATISTICAL --> MAX_FUNC
    STATISTICAL --> MAX_DEPTH
    
    TRIGGER --> INIT
    STOPPER --> INIT
    EXCLUDE_FUNC --> INIT
    EXCLUDE_FILE --> INIT
    
    INIT --> ENABLE
    ENABLE --> DISABLE
    DISABLE --> DUMP
```

Key API functions:
- `instr_init()` - Initialize instrumentation
- `instr_enable()` / `instr_disable()` - Control data collection
- `instr_turn_on()` / `instr_turn_off()` - Start/stop instrumentation
- `instr_dump_buffer_uart()` - Export trace data via UART

Sources: [doc/releases/release-notes-4.3.rst:48-52](), [doc/releases/release-notes-4.3.rst:241-279]()

### OCPP 1.6 Library

The new Open Charge Point Protocol (OCPP) library enables EV charging station development:

- **Configuration**: `CONFIG_OCPP`
- **Protocol**: OCPP 1.6 Charge Point over WebSocket
- **Features**: Core profile operations including authorization, transaction management, and meter value reporting
- **Integration**: Communicates with Central System servers

Sources: [doc/releases/release-notes-4.3.rst:53-57](), [doc/releases/release-notes-4.3.rst:409]()

### Developer Experience Improvements

Three new tools enhance development and troubleshooting:

1. **dtdoctor**: Diagnoses Devicetree build errors
2. **traceconfig**: `CONFIG_KCONFIG_TRACECONFIG` - Traces Kconfig symbol origins and final values
3. **Interactive footprint charts**: Visualizes RAM/ROM usage

Sources: [doc/releases/release-notes-4.3.rst:64-72]()

### Twister Display Harness

Twister can now validate on-target display output by:
- Capturing frames from USB video cameras
- Matching captured frames against pre-recorded visual "fingerprints"
- Enabling automated testing of display functionality

Sources: [doc/releases/release-notes-4.3.rst:59-62]()

## Security Vulnerability Fixes

The following CVEs are addressed in this release:

| CVE ID | Status | Description |
|--------|--------|-------------|
| CVE-2026-1678 | Fixed | Memory-safety issue in the DNS name parser `dns_unpack_name()` |
| CVE-2026-5066 | Fixed | Potential out-of-bounds write/read in TLS socket connect |
| CVE-2026-5067 | Fixed | Out-of-bounds read/write in HTTP WebSocket upgrade |
| CVE-2025-9408 | Fixed | GHSA-3r6j-5mp3-75wr |
| CVE-2025-59438 | Fixed | Padding oracle through timing of cipher error reporting (Mbed TLS) |
| CVE-2025-54764 | Fixed | Side channel in RSA key generation and operations (SSBleed, M-Step) |

Sources: [doc/security/vulnerabilities.rst:68-190](), [doc/releases/release-notes-4.3.rst:82-98]()

## API Changes

### Removed APIs and Options

**API Evolution**
```mermaid
graph LR
    subgraph "Removed Components"
        TINYCRYPT["TinyCrypt Library<br/>→ Use PSA Crypto API"]
        LEGACY_PIPE["Legacy Pipe API<br/>→ Use new pipe API"]
        AUTO_CONN["bt_le_set_auto_conn()"]
        BUF_ACL["CONFIG_BT_BUF_ACL_RX_COUNT"]
        DT_OK["Devicetree 'ok' status<br/>→ Removed from base.yaml"]
        LPTIM["STM32 LPTIM Kconfig<br/>→ Use Devicetree"]
    end
    
    subgraph "Replacements"
        PSA["PSA Crypto API"]
        NEW_PIPE["New Pipe API"]
        DT_LPTIM["Devicetree clock source"]
    end
    
    TINYCRYPT --> PSA
    LEGACY_PIPE --> NEW_PIPE
    LPTIM --> DT_LPTIM
```

Key removals:
- **TinyCrypt library**: Upstream no longer maintained, replaced by PSA Crypto API
- **Legacy pipe object API**: Use new pipe API instead
- **`bt_le_set_auto_conn()`**: Bluetooth auto-connection function
- **`CONFIG_BT_BUF_ACL_RX_COUNT`**: Bluetooth buffer configuration
- **Devicetree `ok` status**: Removed from `base.yaml` binding
- **STM32 LPTIM Kconfig options**: `CONFIG_STM32_LPTIM_CLOCK_LSI` and `CONFIG_STM32_LPTIM_CLOCK_LSE` - Use Devicetree instead

Sources: [doc/releases/release-notes-4.3.rst:110-121]()

### Deprecated APIs

Selected deprecations:

- **RTC Driver**: `maxim,ds3231` → `maxim,ds3231-rtc`
- **SPI Macros**: Third argument to `SPI_CONFIG_DT`, `SPI_CONFIG_DT_INST`, etc. deprecated in favor of DT properties `spi-cs-setup-delay-ns` and `spi-cs-hold-delay-ns`
- **Bluetooth**: `bt_hci_bus` enum and `CONFIG_BT_AUTO_PHY_UPDATE` deprecated with role-specific replacements
- **POSIX**: `CONFIG_POSIX_READER_WRITER_LOCKS` → `CONFIG_POSIX_RW_LOCKS`
- **JWT**: `CONFIG_JWT_SIGN_RSA_LEGACY` → `CONFIG_JWT_SIGN_RSA_PSA`
- **RISC-V**: `CONFIG_EXTRA_EXCEPTION_INFO` → `CONFIG_EXCEPTION_DEBUG`

Sources: [doc/releases/release-notes-4.3.rst:122-144]()

### New APIs

#### Architecture-Specific

**x86 Intel CET Support**:
- `CONFIG_X86_CET` - Control-flow Enforcement Technology
- `CONFIG_X86_CET_IBT` - Indirect Branch Tracking
- Related kernel APIs for shadow stack management

**ARM System State Save/Restore**:
- `z_arm_save_scb_context()` / `z_arm_restore_scb_context()`
- `z_arm_save_mpu_context()` / `z_arm_restore_mpu_context()`

**Xtensa HiFi Support**:
- `CONFIG_XTENSA_HIFI_SHARING_MODEL`
- `CONFIG_XTENSA_EAGER_HIFI_SHARING`
- `CONFIG_XTENSA_LAZY_HIFI_SHARING`

Sources: [doc/releases/release-notes-4.3.rst:156-181]()

#### Networking Enhancements

**Network Feature Map**
```mermaid
graph TB
    subgraph "Network MIDI 2.0"
        NETMIDI["CONFIG_NETMIDI2_HOST<br/>Network MIDI 2.0 UMP over UDP"]
        MIDI_TYPES["netmidi2_ep<br/>netmidi2_session<br/>netmidi2_user"]
    end
    
    subgraph "OCPP"
        OCPP["CONFIG_OCPP<br/>Open Charge Point Protocol 1.6"]
    end
    
    subgraph "Connection Manager"
        IDLE_TIMEOUT["NET_EVENT_CONN_IF_IDLE_TIMEOUT<br/>conn_mgr_if_set_idle_timeout()"]
    end
    
    subgraph "DNS Enhancements"
        DNS_TYPES["DNS_QUERY_TYPE_CNAME<br/>DNS_QUERY_TYPE_TXT<br/>DNS_QUERY_TYPE_SRV"]
        DNS_FWD["dns_resolve_enable_packet_forwarding()"]
    end
    
    NETMIDI --> MIDI_TYPES
    OCPP --> IDLE_TIMEOUT
```

**Network MIDI 2.0**: New subsystem for Universal MIDI Packets over UDP
- Configuration: `CONFIG_NETMIDI2_HOST`
- Defined in [include/zephyr/net/midi2.h:1-234]()

**OCPP**: Open Charge Point Protocol for EV charging stations
- Configuration: `CONFIG_OCPP`

**Connection Manager**: Idle timeout support
- `NET_EVENT_CONN_IF_IDLE_TIMEOUT` event
- `conn_mgr_if_set_idle_timeout()` / `conn_mgr_if_get_idle_timeout()`

**DNS Enhancements**:
- New query types: `DNS_QUERY_TYPE_CNAME`, `DNS_QUERY_TYPE_TXT`, `DNS_QUERY_TYPE_SRV`
- `dns_resolve_enable_packet_forwarding()`

Sources: [doc/releases/release-notes-4.3.rst:359-436]()

## Hardware Support Additions

### New Board Support (105 Boards)

**Vendor Ecosystem**
```mermaid
graph TB
    subgraph "Major Vendors"
        SILABS["Silicon Labs<br/>31 boards<br/>bgm220_ek4314a - bg29_rb4420a"]
        NXP["NXP Semiconductors<br/>13 boards<br/>FRDM, i.MX RT, MCX series"]
        RENESAS["Renesas<br/>9 boards<br/>EK-RA, MCK-RA, RSSK series"]
        ADAFRUIT["Adafruit<br/>9 boards<br/>Feather, Metro, ItsyBitsy"]
        INFINEON["Infineon<br/>kit_pse84_ai / kit_pse84_eval"]
    end
    
    subgraph "SoC Families"
        ARM_M["ARM Cortex-M<br/>STM32, NXP, Microchip"]
        RISCV["RISC-V<br/>ESP32, Bouffalolab"]
        RP2040["Raspberry Pi RP2040<br/>Multiple vendors"]
    end
    
    SILABS --> ARM_M
    NXP --> ARM_M
    RENESAS --> ARM_M
    INFINEON --> ARM_M
    ADAFRUIT --> RP2040
```

Notable additions by vendor:

- **Silicon Labs (31 boards)**: EK, PK, RB, and DK series covering BG, PG, XG, and MGM modules
- **NXP (13 boards)**: FRDM development boards for i.MX RT, MCX-A, MCX-E, MCX-W series
- **Infineon**: Added `kit_pse84_ai` and `kit_pse84_eval` supporting Cortex-M55 and Cortex-M33 with TF-M integration [boards/infineon/kit_pse84_ai/board.yml:1-12]()

Sources: [doc/releases/release-notes-4.3.rst:517-747](), [boards/infineon/kit_pse84_ai/board.yml:1-12]()

## Subsystem Updates

### Trusted Firmware-M (TF-M) Integration

The TF-M module integration has been updated to support new boards and configuration patterns:

- **New Boards**: Added support for `adi/max32657`, `infineon/pse84`, and `nxp/frdmmcxa577` [modules/trusted-firmware-m/Kconfig.tfm:12-42]()
- **Isolation Levels**: Level 1, 2, and 3 are configurable, with level 1 as default for small profiles [modules/trusted-firmware-m/Kconfig.tfm:134-139]()
- **Build Integration**: Zephyr CMake now handles TFM argument propagation via `kconfig_bool_to_tfm` macro [modules/trusted-firmware-m/CMakeLists.txt:8-15]()

**TF-M Build Data Flow**
```mermaid
graph LR
    subgraph "Zephyr Kconfig"
        CFG_TFM["CONFIG_BUILD_WITH_TFM"]
        CFG_BL2["CONFIG_TFM_BL2"]
        CFG_PROF["CONFIG_TFM_PROFILE"]
    end

    subgraph "CMake Integration"
        K2T["kconfig_bool_to_tfm()"]
        ARGS["TFM_CMAKE_ARGS"]
    end

    subgraph "TF-M Build System"
        TFM_S["tfm_s.elf"]
        BL2["bl2.elf"]
    end

    CFG_TFM --> K2T
    CFG_BL2 --> K2T
    K2T --> ARGS
    ARGS --> TFM_S
    CFG_PROF --> TFM_S
```

Sources: [modules/trusted-firmware-m/CMakeLists.txt:1-107](), [modules/trusted-firmware-m/Kconfig.tfm:1-160]()

### Hawkbit FOTA System

New configuration options for reboot control and image confirmation:
- `CONFIG_HAWKBIT_REBOOT_NONE`: Disable automatic reboot after update
- `CONFIG_HAWKBIT_CONFIRM_IMG_ON_INIT`: Auto-confirm boot image at initialization
- `CONFIG_HAWKBIT_ERASE_SECOND_SLOT_ON_CONFIRM`: Erase secondary slot after confirming

Sources: [doc/releases/release-notes-4.3.rst:330-336]()

## Migration Considerations

### Critical Changes Requiring Application Updates

- **STM32 ADC**: Requires `clock-names` property matching `clocks` entries [doc/releases/migration-guide-4.3.rst:103-106]()
- **Ethernet PHY**: `reset-gpios` must specify `GPIO_ACTIVE_LOW` if active-low [doc/releases/migration-guide-4.3.rst:142-144]()
- **SPI timing**: Use DT properties `spi-cs-setup-delay-ns` and `spi-cs-hold-delay-ns` instead of macro arguments [doc/releases/migration-guide-4.3.rst:199-208]()
- **Bluetooth Audio**: `bt_audio_codec_cfg` requires explicit `target_latency` and `target_phy` settings [doc/releases/migration-guide-4.3.rst:254-260]()

Sources: [doc/releases/migration-guide-4.3.rst:23-475]()

### Board-Specific Changes

- **Flash Layout**: `b_u585i_iot02a/ns` expands partitions and moves secondary to external NOR [doc/releases/migration-guide-4.3.rst:66-69]()
- **OpenOCD**: ST boards updated for OpenOCD > v0.12.0 (HLA/SWD deprecated) [doc/releases/migration-guide-4.3.rst:82-90]()

Sources: [doc/releases/migration-guide-4.3.rst:63-91]()

## Summary of Key Changes

Zephyr 4.3.0 marks a transition toward modern subsystems (USB Next stack) and standardized security APIs (PSA Crypto). With over 100 new boards and 39 shields, it significantly expands the hardware ecosystem while addressing critical memory-safety vulnerabilities in networking and TLS components.

Sources: [doc/releases/release-notes-4.3.rst:1-2074](), [doc/releases/migration-guide-4.3.rst:1-562]()

---

# Page: Zephyr 4.4.0 Release

# Zephyr 4.4.0 Release

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [doc/build/dts/bindings-upstream.rst](doc/build/dts/bindings-upstream.rst)
- [doc/releases/migration-guide-4.4.rst](doc/releases/migration-guide-4.4.rst)
- [doc/releases/release-notes-4.4.rst](doc/releases/release-notes-4.4.rst)
- [doc/security/vulnerabilities.rst](doc/security/vulnerabilities.rst)
- [doc/security/vulnerabilities/2017.rst](doc/security/vulnerabilities/2017.rst)
- [doc/security/vulnerabilities/2019.rst](doc/security/vulnerabilities/2019.rst)
- [doc/security/vulnerabilities/2020.rst](doc/security/vulnerabilities/2020.rst)
- [doc/security/vulnerabilities/2021.rst](doc/security/vulnerabilities/2021.rst)
- [doc/security/vulnerabilities/2022.rst](doc/security/vulnerabilities/2022.rst)
- [doc/security/vulnerabilities/2023.rst](doc/security/vulnerabilities/2023.rst)
- [doc/security/vulnerabilities/2024.rst](doc/security/vulnerabilities/2024.rst)
- [doc/security/vulnerabilities/2025.rst](doc/security/vulnerabilities/2025.rst)
- [drivers/video/CMakeLists.txt](drivers/video/CMakeLists.txt)
- [drivers/video/Kconfig](drivers/video/Kconfig)
- [drivers/video/Kconfig.arducam_mega](drivers/video/Kconfig.arducam_mega)
- [drivers/video/Kconfig.hm01b0](drivers/video/Kconfig.hm01b0)
- [drivers/video/Kconfig.imx219](drivers/video/Kconfig.imx219)
- [drivers/video/Kconfig.sw_generator](drivers/video/Kconfig.sw_generator)
- [drivers/video/hm01b0.c](drivers/video/hm01b0.c)
- [drivers/video/hm0360.c](drivers/video/hm0360.c)
- [drivers/video/imx219.c](drivers/video/imx219.c)
- [drivers/video/imx335.c](drivers/video/imx335.c)
- [drivers/video/ov5640.c](drivers/video/ov5640.c)
- [drivers/video/video_arducam_mega.c](drivers/video/video_arducam_mega.c)
- [drivers/video/video_common.c](drivers/video/video_common.c)
- [drivers/video/video_ctrls.c](drivers/video/video_ctrls.c)
- [drivers/video/video_ctrls.h](drivers/video/video_ctrls.h)
- [drivers/video/video_emul_imager.c](drivers/video/video_emul_imager.c)
- [drivers/video/video_mcux_csi.c](drivers/video/video_mcux_csi.c)
- [drivers/video/video_stm32_dcmi.c](drivers/video/video_stm32_dcmi.c)
- [drivers/video/video_stm32_dcmipp.c](drivers/video/video_stm32_dcmipp.c)
- [drivers/video/video_sw_generator.c](drivers/video/video_sw_generator.c)
- [drivers/video/video_sw_generator_input/color_bar.jpg](drivers/video/video_sw_generator_input/color_bar.jpg)
- [drivers/video/video_sw_generator_input/color_bar.png](drivers/video/video_sw_generator_input/color_bar.png)
- [drivers/video/video_sw_generator_input/color_bar_hflip.jpg](drivers/video/video_sw_generator_input/color_bar_hflip.jpg)
- [drivers/video/video_sw_generator_input/color_bar_hflip.png](drivers/video/video_sw_generator_input/color_bar_hflip.png)
- [dts/bindings/video/arducam,mega.yaml](dts/bindings/video/arducam,mega.yaml)
- [dts/bindings/video/sony,imx219.yaml](dts/bindings/video/sony,imx219.yaml)
- [include/zephyr/drivers/video-controls.h](include/zephyr/drivers/video-controls.h)
- [include/zephyr/drivers/video.h](include/zephyr/drivers/video.h)
- [include/zephyr/drivers/video/arducam_mega.h](include/zephyr/drivers/video/arducam_mega.h)
- [include/zephyr/sys/set.h](include/zephyr/sys/set.h)
- [include/zephyr/video/video.h](include/zephyr/video/video.h)
- [lib/utils/CMakeLists.txt](lib/utils/CMakeLists.txt)
- [lib/utils/set.c](lib/utils/set.c)
- [samples/drivers/video/capture/CMakeLists.txt](samples/drivers/video/capture/CMakeLists.txt)
- [samples/drivers/video/capture/Kconfig](samples/drivers/video/capture/Kconfig)
- [samples/drivers/video/capture/src/main.c](samples/drivers/video/capture/src/main.c)
- [samples/drivers/video/capture/src/transform.h](samples/drivers/video/capture/src/transform.h)
- [tests/drivers/video/api/CMakeLists.txt](tests/drivers/video/api/CMakeLists.txt)
- [tests/drivers/video/api/src/video_common.c](tests/drivers/video/api/src/video_common.c)
- [tests/drivers/video/api/src/video_formats.c](tests/drivers/video/api/src/video_formats.c)
- [tests/drivers/video/test_pattern/src/main.c](tests/drivers/video/test_pattern/src/main.c)

</details>



## Purpose and Scope

This document provides comprehensive documentation of the Zephyr RTOS version 4.4.0 release, including major enhancements, API changes, breaking changes requiring application migration, and architectural updates. This release introduces significant improvements to the video driver subsystem, establishes C17 as the minimum C standard, and enhances the Xtensa MMU implementation.

For detailed information on migrating applications from version 4.3.0 to 4.4.0, see the migration guide in [doc/releases/migration-guide-4.4.rst:1-122]().

## Release Overview

Zephyr 4.4.0 is a major feature release focusing on subsystem modernization and expanded hardware support. Key highlights include:

- **C17 Standard Adoption**: C17 (ISO/IEC 9899:2018) is now the default minimum C standard version [doc/releases/release-notes-4.4.rst:44-45]().
- **Zephyr SDK 1.0**: The first release to support Zephyr SDK 1.0 with an upgraded GNU toolchain and experimental Clang/LLVM support [doc/releases/release-notes-4.4.rst:39-42]().
- **Bluetooth LE Host Qualification**: Includes a qualified Bluetooth Low Energy Host stack aligned with Core Specification 6.2 [doc/releases/release-notes-4.4.rst:109-113]().
- **Expanded Video Subsystem**: Significant updates to video capture drivers, including new support for STM32 DCMIPP and expanded control APIs [include/zephyr/drivers/video.h:1-25]().
- **OpenRISC Support**: Zephyr now supports the OpenRISC architecture [doc/releases/release-notes-4.4.rst:36-37]().

Sources: [doc/releases/release-notes-4.4.rst:29-122](), [doc/releases/migration-guide-4.4.rst:23-48]()

## Major Enhancements

### Video Driver Subsystem Refactor

Zephyr 4.4.0 introduces significant enhancements to the video driver framework, improving support for complex image signal processors (ISPs) and multi-pipe hardware like the STM32 DCMIPP.

#### Video Pipeline Architecture
The video subsystem now better handles devices that act as hosts for UVC cameras or internal parallel/CSI interfaces.

Title: Video Subsystem Entity Mapping
```mermaid
graph TD
    subgraph "Code Entity Space"
        V_BUF["struct video_buffer"]
        V_FMT["struct video_format"]
        V_CAPS["struct video_caps"]
        V_API["struct video_driver_api"]
        V_CTRL["struct video_ctrl"]
    end

    subgraph "System Concepts"
        BUF_POOL["Video Buffer Pool"]
        PIX_FMT["Pixel Format (FourCC)"]
        STREAM_PROC["Stream Processing"]
        DEV_CTRL["Device Controls"]
    end

    V_BUF -- "manages" --> BUF_POOL
    V_FMT -- "defines" --> PIX_FMT
    V_API -- "implements" --> STREAM_PROC
    V_CTRL -- "configures" --> DEV_CTRL

    style V_BUF stroke-dasharray: 5 5
    style V_FMT stroke-dasharray: 5 5
```
Sources: [include/zephyr/drivers/video.h:146-173](), [include/zephyr/drivers/video.h:71-99](), [drivers/video/video_ctrls.c:121-179]()

#### STM32 DCMIPP Implementation
The new STM32 DCMIPP (Digital Camera Memory Interface Pixel Processor) driver supports multiple "pipes" for concurrent processing of camera data [drivers/video/video_stm32_dcmipp.c:72-110]().

- **Multi-Pipe Support**: Handles up to 3 pipes (`DCMIPP_PIPE0` to `DCMIPP_PIPE2`) [drivers/video/video_stm32_dcmipp.c:157-165]().
- **ISP Integration**: Includes weak function hooks for external ISP handlers to process VSYNC events [drivers/video/video_stm32_dcmipp.c:41-60]().
- **Memory Management**: Implements direct register writes to pipe-specific memory address registers (e.g., `P0PPM0AR1`) for zero-copy frame capture [drivers/video/video_stm32_dcmipp.c:147-186]().

Sources: [drivers/video/video_stm32_dcmipp.c:1-217]()

### Software Video Generator
An enhanced `video_sw_generator` driver provides a way to develop video applications without physical hardware. It supports:
- **Patterns**: Color bars (RGB, YUV, Grey) [drivers/video/video_sw_generator.c:183-195]().
- **Static Formats**: Built-in JPEG and PNG frame buffers for testing compressed streams [drivers/video/video_sw_generator.c:44-60]().
- **Transformations**: Horizontal flip (`HFLIP`) implementation within the generator [drivers/video/video_sw_generator.c:197-204]().

Sources: [drivers/video/video_sw_generator.c:1-150]()

## Security Vulnerabilities Addressed

Zephyr 4.4.0 addresses several critical security vulnerabilities:

| CVE ID | Component | Description |
| :--- | :--- | :--- |
| **CVE-2026-0849** | Crypto | ATAES132A response length allows stack buffer overflow [doc/security/vulnerabilities.rst:31-43](). |
| **CVE-2026-1678** | DNS | Memory-safety issue in the DNS name parser `dns_unpack_name()` [doc/security/vulnerabilities.rst:68-87](). |
| **CVE-2026-1679** | WiFi | eswifi socket offload driver fixed-buffer overflow [doc/security/vulnerabilities.rst:97-110](). |
| **CVE-2026-1681** | Networking | Stack overflow when pinging own IP via shell [doc/security/vulnerabilities.rst:112-129](). |
| **CVE-2026-5066** | Sockets | Potential out-of-bounds write in `socket_op_vtable::connect` [doc/security/vulnerabilities.rst:146-168](). |

Sources: [doc/releases/release-notes-4.4.rst:127-161](), [doc/security/vulnerabilities.rst:28-180]()

## Migration Guide and Breaking Changes

### Build System and Infrastructure
- **Python 3.12**: The minimum required Python version is now 3.12 [doc/releases/migration-guide-4.4.rst:27-28]().
- **C17 Standard**: Applications must now support C17. Legacy `CONFIG_STD_C99` or `CONFIG_STD_C11` are deprecated [doc/releases/migration-guide-4.4.rst:32-35]().
- **Board Definitions**: The `full_name` property in `board.yml` is now mandatory for new boards [doc/releases/migration-guide-4.4.rst:36-37]().

### Kernel and Heap Hardening
A new heap hardening mechanism (`CONFIG_SYS_HEAP_HARDENING`) is introduced. This adds a build-time generated header `zephyr/heap_constants.h`. Downstream CMake libraries may need to add a dependency on `zephyr_generated_headers` to avoid race conditions [doc/releases/migration-guide-4.4.rst:52-57]().

### Architecture-Specific Changes (Xtensa)
The Xtensa MMU subsystem underwent significant refactoring to improve page table management.

Title: Xtensa MMU Data Flow
```mermaid
graph LR
    subgraph "Memory Protection"
        L1["L1 Page Table<br/>(4KB entries)"]
        L2["L2 Page Table<br/>(4KB entries)"]
        ASID["ASID (Address Space ID)"]
    end

    subgraph "Code Entities"
        PT_INIT["xtensa_init_page_tables()"]
        MAP_MEM["map_memory_range()"]
        SWAP_PG["xtensa_mmu_set_paging()"]
    end

    PT_INIT --> L1
    MAP_MEM --> L2
    SWAP_PG --> ASID
    L1 --> L2
```
Sources: [doc/releases/release-notes-4.4.rst:55-65](), [doc/releases/migration-guide-4.4.rst:136-145]()

### Driver Migration Highlights
- **NXP RTxxxx**: Compile flag `BOARD_FLASH_SIZE` is now local to the SoC layer to avoid global namespace pollution [doc/releases/migration-guide-4.4.rst:105-112]().
- **Nordic SoCs**: Multiple Kconfig symbols were renamed for consistency (e.g., `CONFIG_SOC_SERIES_NRF51X` to `CONFIG_SOC_SERIES_NRF51`) [doc/releases/migration-guide-4.4.rst:136-140]().
- **OpenOCD Runner**: Deprecated `--use-hex`, `--use-elf`, and `--use-bin` in favor of the standardized `--file-type` flag [doc/releases/migration-guide-4.4.rst:62-71]().

Sources: [doc/releases/migration-guide-4.4.rst:49-140]()

## API Changes

### New Driver Classes and APIs
- **OTP (One-Time Programmable)**: New API for permanent device data provisioning [doc/releases/release-notes-4.4.rst:61-63]().
- **Biometrics API**: Standardized interface for fingerprint and facial recognition sensors [doc/releases/release-notes-4.4.rst:64-66]().
- **Wake-up Controller (WUC)**: API for managing low-power wake-up sources [doc/releases/release-notes-4.4.rst:67-68]().
- **Zbus Enhancements**: Added async listeners and proxy agents for cross-domain messaging [doc/releases/release-notes-4.4.rst:70-74]().

### Video Subsystem Controls
The video control API (`video_controls.h`) has been expanded to include standardized IDs for:
- **Exposure**: `VIDEO_CID_EXPOSURE_AUTO`, `VIDEO_CID_EXPOSURE_ABSOLUTE` [include/zephyr/drivers/video-controls.h:195-212]().
- **Image Effects**: `VIDEO_CID_COLORFX` with options like Sepia, Negative, and Sketch [include/zephyr/drivers/video-controls.h:123-145]().
- **Orientation**: `VIDEO_CID_CAMERA_ORIENTATION` (Front/Back/External) [include/zephyr/drivers/video-controls.h:218-225]().

Sources: [doc/releases/release-notes-4.4.rst:58-80](), [include/zephyr/drivers/video-controls.h:1-230]()

---

# Page: Zephyr 4.5.0 Release

# Zephyr 4.5.0 Release

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [arch/arc/core/mpu/Kconfig](arch/arc/core/mpu/Kconfig)
- [arch/arm/core/cortex_a_r/CMakeLists.txt](arch/arm/core/cortex_a_r/CMakeLists.txt)
- [arch/arm/core/cortex_a_r/cpu_idle.c](arch/arm/core/cortex_a_r/cpu_idle.c)
- [arch/common/CMakeLists.txt](arch/common/CMakeLists.txt)
- [arch/common/pm.c](arch/common/pm.c)
- [arch/xtensa/Kconfig](arch/xtensa/Kconfig)
- [arch/xtensa/core/CMakeLists.txt](arch/xtensa/core/CMakeLists.txt)
- [arch/xtensa/core/fatal.c](arch/xtensa/core/fatal.c)
- [arch/xtensa/core/gen_zsr.py](arch/xtensa/core/gen_zsr.py)
- [arch/xtensa/core/mpu/mpu_core.c](arch/xtensa/core/mpu/mpu_core.c)
- [arch/xtensa/core/mpu/mpu_regions.c](arch/xtensa/core/mpu/mpu_regions.c)
- [arch/xtensa/core/vector_handlers.c](arch/xtensa/core/vector_handlers.c)
- [arch/xtensa/core/xtensa_asm2_util.S](arch/xtensa/core/xtensa_asm2_util.S)
- [arch/xtensa/core/xtensa_backtrace.c](arch/xtensa/core/xtensa_backtrace.c)
- [arch/xtensa/include/xtensa_exc.h](arch/xtensa/include/xtensa_exc.h)
- [doc/kernel/services/smp/smp.rst](doc/kernel/services/smp/smp.rst)
- [doc/releases/migration-guide-4.5.rst](doc/releases/migration-guide-4.5.rst)
- [doc/releases/release-notes-4.5.rst](doc/releases/release-notes-4.5.rst)
- [doc/security/vulnerabilities.rst](doc/security/vulnerabilities.rst)
- [doc/security/vulnerabilities/2017.rst](doc/security/vulnerabilities/2017.rst)
- [doc/security/vulnerabilities/2019.rst](doc/security/vulnerabilities/2019.rst)
- [doc/security/vulnerabilities/2020.rst](doc/security/vulnerabilities/2020.rst)
- [doc/security/vulnerabilities/2021.rst](doc/security/vulnerabilities/2021.rst)
- [doc/security/vulnerabilities/2022.rst](doc/security/vulnerabilities/2022.rst)
- [doc/security/vulnerabilities/2023.rst](doc/security/vulnerabilities/2023.rst)
- [doc/security/vulnerabilities/2024.rst](doc/security/vulnerabilities/2024.rst)
- [doc/security/vulnerabilities/2025.rst](doc/security/vulnerabilities/2025.rst)
- [doc/services/connectivity/networking/net_config_guide.rst](doc/services/connectivity/networking/net_config_guide.rst)
- [drivers/audio/Kconfig.dmic_infineon](drivers/audio/Kconfig.dmic_infineon)
- [drivers/audio/dmic_ambiq_pdm.c](drivers/audio/dmic_ambiq_pdm.c)
- [drivers/audio/dmic_infineon.c](drivers/audio/dmic_infineon.c)
- [drivers/audio/dmic_mcux.c](drivers/audio/dmic_mcux.c)
- [drivers/audio/dmic_nrfx_pdm.c](drivers/audio/dmic_nrfx_pdm.c)
- [drivers/audio/dmic_nxp_micfil.c](drivers/audio/dmic_nxp_micfil.c)
- [drivers/video/ov767x.c](drivers/video/ov767x.c)
- [dts/bindings/video/ovti,ov7670.yaml](dts/bindings/video/ovti,ov7670.yaml)
- [dts/bindings/video/ovti,ov7675.yaml](dts/bindings/video/ovti,ov7675.yaml)
- [include/zephyr/app_memory/mem_domain.h](include/zephyr/app_memory/mem_domain.h)
- [include/zephyr/arch/arch_interface.h](include/zephyr/arch/arch_interface.h)
- [include/zephyr/arch/xtensa/atomic_xtensa.h](include/zephyr/arch/xtensa/atomic_xtensa.h)
- [include/zephyr/arch/xtensa/mpu.h](include/zephyr/arch/xtensa/mpu.h)
- [include/zephyr/audio/dmic.h](include/zephyr/audio/dmic.h)
- [include/zephyr/kernel/thread.h](include/zephyr/kernel/thread.h)
- [include/zephyr/kernel_structs.h](include/zephyr/kernel_structs.h)
- [include/zephyr/spinlock.h](include/zephyr/spinlock.h)
- [include/zephyr/sys/time_units.h](include/zephyr/sys/time_units.h)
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
- [kernel/usage.c](kernel/usage.c)
- [kernel/userspace/futex.c](kernel/userspace/futex.c)
- [kernel/userspace/mem_domain.c](kernel/userspace/mem_domain.c)
- [kernel/userspace/userspace_handler.c](kernel/userspace/userspace_handler.c)
- [kernel/work.c](kernel/work.c)
- [lib/os/p4wq.c](lib/os/p4wq.c)
- [soc/cdns/sample_controller32/include/xtensa-sample-controller32.ld](soc/cdns/sample_controller32/include/xtensa-sample-controller32.ld)
- [soc/cdns/sample_controller32/mpu.c](soc/cdns/sample_controller32/mpu.c)
- [subsys/debug/Kconfig](subsys/debug/Kconfig)

</details>



This page documents the migration guide, breaking changes, and major subsystem updates for the Zephyr 4.5.0 release. Key architectural shifts include the refactoring of the Xtensa MPU driver, significant changes to the Digital Microphone (DMIC) API, and updated semantics for scheduler CPU mask operations.

## Migration Guide and Breaking Changes

The transition from v4.4.0 to v4.5.0 involves several critical API and configuration changes that may require application-level updates.

### Kernel and Scheduler Changes
*   **CPU Mask Semantics**: When `CONFIG_SCHED_CPU_MASK_PIN_ONLY` is enabled, functions such as `k_thread_cpu_mask_clear`, `k_thread_cpu_mask_enable_all`, and `k_thread_cpu_mask_disable` now trigger assertions if they would lead to an invalid state [doc/releases/migration-guide-4.5.rst:35-40](). Applications must use `k_thread_cpu_pin` instead.
*   **Scheduler Backends**: `CONFIG_SCHED_CPU_MASK` is no longer restricted to `CONFIG_SCHED_SIMPLE`. It now supports `SCHED_SCALABLE` and `SCHED_MULTIQ` directly [doc/releases/migration-guide-4.5.rst:41-46]().
*   **Errno Migration**: The internal symbol `_k_neg_eagain` has been renamed to `_errno_neg_egain` as part of moving `errno` from the kernel into common libc logic [doc/releases/migration-guide-4.5.rst:32-33]().

### Device Driver API Requirements
The `DEVICE_API` macro is now **mandatory** for declaring device driver API instances for all upstream driver classes [doc/releases/migration-guide-4.5.rst:123-129]().
*   `DEVICE_API_GET` now asserts that the API belongs to the requested class.
*   Out-of-tree drivers extending upstream APIs must use `DEVICE_API_EXTENDS`.

### Digital Microphone (DMIC) API
The DMIC subsystem has deprecated `struct _dmic_ops` in favor of the standard `DEVICE_API` pattern [doc/releases/release-notes-4.5.rst:91-94](). This affects drivers like `dmic_nrfx_pdm.c` and `dmic_nxp_micfil.c`.

### Sources:
* [doc/releases/migration-guide-4.5.rst:32-129]()
* [doc/releases/release-notes-4.5.rst:91-94]()

---

## Architecture Updates: Xtensa MPU Refactor

The Xtensa architecture has received a major refactor of its Memory Protection Unit (MPU) implementation. The new logic focuses on atomic region updates and standardized foreground/background map management.

### MPU Implementation Details
The Xtensa MPU driver manages memory regions using two entries per region: a start address and an end address (represented by the start of the next entry) [arch/xtensa/core/mpu/mpu_core.c:43-53](). 

**Key Logic Entities:**
*   `xtensa_mpu_lock`: A `k_spinlock` ensuring that writes to MPU registers are atomic [arch/xtensa/core/mpu/mpu_core.c:35-36]().
*   `xtensa_mpu_map_fg_kernel`: Stores the foreground map for kernel mode [arch/xtensa/core/mpu/mpu_core.c:32]().
*   `find_memory_type()`: Resolves the hardware memory type (cacheable, non-cacheable, etc.) based on address ranges defined in `xtensa_mpu_mem_type_ranges` [arch/xtensa/core/mpu/mpu_core.c:82-95]().

### Diagram: Xtensa MPU Data Flow
This diagram shows how memory regions are translated into MPU hardware entries.

| Hardware Entity | Code Representation | Role |
| --- | --- | --- |
| MPU Register | `struct xtensa_mpu_entry` | Binary format of an MPU slot [arch/xtensa/core/mpu/mpu_core.c:115]() |
| Memory Map | `struct xtensa_mpu_map` | Collection of foreground regions [arch/xtensa/core/mpu/mpu_core.c:32]() |

**Xtensa MPU Region Management**
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Memory Region Request"] --> B["Identify Memory Type"]
        B --> C["Sort Regions by Address"]
    end

    subgraph "Code Entity Space"
        C --> D["compare_entries()"]
        D --> E["xtensa_mpu_entry_start_address_get()"]
        E --> F["k_spin_lock(&xtensa_mpu_lock)"]
        F --> G["write_mpu_entry()"]
    end

    style G stroke-width:4px
```

### Sources:
* [arch/xtensa/core/mpu/mpu_core.c:32-210]()
* [include/zephyr/arch/xtensa/mpu.h:1-50]()

---

## Kernel Subsystem: Scheduler and Timeouts

Release 4.5.0 refines the interaction between the thread scheduler and the timeout queue, particularly for SMP systems.

### Scheduler Implementation
The core scheduler logic in `kernel/sched.c` utilizes `_sched_spinlock` to protect the ready queue [kernel/sched.c:35](). 

**Key Functions:**
*   `next_up()`: Selects the next thread to run. In SMP mode, it compares `_current` against the best choice in the queue using `z_sched_prio_cmp()` [kernel/sched.c:56-137]().
*   `update_cache()`: Updates the `ready_q.cache` to minimize scheduler overhead [kernel/sched.c:146-172]().
*   `z_ready_thread()`: Transitions a thread to the ready state and triggers an Inter-Processor Interrupt (IPI) if necessary [kernel/sched.c:216-223]().

### Timeout Management
The timeout subsystem manages `k_timer` and thread sleep operations. It uses a dedicated `timeout_lock` to avoid contention with the scheduler spinlock [kernel/timeout.c:27]().

**In-flight Timeout Handling:**
To prevent race conditions during timeout cancellation on SMP, the system tracks `inflight_timeout`. If an aborter attempts to cancel a timeout currently executing on another CPU, it receives `-EAGAIN` [kernel/timeout.c:57-70](), [kernel/include/timeout_q.h:49-51]().

### Diagram: Thread Readiness and Timeout Flow
This diagram bridges the high-level concept of "waking up" with the kernel's internal state transitions.

```mermaid
sequenceDiagram
    participant App as "Application Code"
    participant TQ as "timeout.c (z_add_timeout)"
    participant SCHED as "sched.c (z_ready_thread)"
    participant HW as "Hardware Timer/IPI"

    App->>TQ: k_sleep(timeout)
    TQ->>TQ: sys_dlist_insert(&timeout_list)
    Note over TQ: Timer Interrupt Fires
    HW->>TQ: sys_clock_announce()
    TQ->>SCHED: z_ready_thread(thread)
    SCHED->>SCHED: queue_thread()
    SCHED->>HW: flag_ipi(cpu_mask)
    Note over HW: Target CPU Reschedules
```

### Sources:
* [kernel/sched.c:35-223]()
* [kernel/timeout.c:27-236]()
* [kernel/include/ksched.h:41-118]()
* [kernel/include/timeout_q.h:25-56]()

---

## Security and Vulnerabilities

Zephyr 4.5.0 addresses several security vulnerabilities, including those under embargo.

| CVE ID | Component | Description |
| --- | --- | --- |
| CVE-2026-8718 | Kernel/Net | Under embargo until 2026-08-08 [doc/releases/release-notes-4.5.rst:46]() |
| CVE-2026-9263 | Kernel/Net | Under embargo until 2026-06-28 [doc/releases/release-notes-4.5.rst:48]() |
| CVE-2026-1678 | DNS | Memory-safety issue in `dns_unpack_name()` [doc/security/vulnerabilities.rst:68-78]() |
| CVE-2026-5066 | Sockets | Out-of-bounds write in `tls_session_store()` [doc/security/vulnerabilities.rst:146-161]() |

### Sources:
* [doc/releases/release-notes-4.5.rst:41-49]()
* [doc/security/vulnerabilities.rst:68-161]()

---

## Hardware Support and Boards

### New Boards
*   **Arduino Nesso N1**: Supported via `arduino_nesso_n1` [doc/releases/release-notes-4.5.rst:202]().
*   **Seeed Wio Tracker L1**: Supported via `wio_tracker_l1` [doc/releases/release-notes-4.5.rst:205]().

### Deprecated SoC Symbols (Nordic)
The internal symbols `NRF_PLATFORM_HALTIUM` and `NRF_PLATFORM_LUMOS` are deprecated. Developers should migrate to specific SoC series symbols:
*   `CONFIG_SOC_SERIES_NRF54H` or `CONFIG_SOC_SERIES_NRF92` (replaces HALTIUM) [doc/releases/migration-guide-4.5.rst:68-70]().
*   `CONFIG_SOC_SERIES_NRF54L` or `CONFIG_SOC_SERIES_NRF71` (replaces LUMOS) [doc/releases/migration-guide-4.5.rst:71-73]().

### Sources:
* [doc/releases/migration-guide-4.5.rst:56-73]()
* [doc/releases/release-notes-4.5.rst:200-205]()

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [arch/arc/core/mpu/Kconfig](arch/arc/core/mpu/Kconfig)
- [arch/arm/core/cortex_a_r/CMakeLists.txt](arch/arm/core/cortex_a_r/CMakeLists.txt)
- [arch/arm/core/cortex_a_r/cpu_idle.c](arch/arm/core/cortex_a_r/cpu_idle.c)
- [arch/common/CMakeLists.txt](arch/common/CMakeLists.txt)
- [arch/common/pm.c](arch/common/pm.c)
- [boards/nxp/lpcxpresso55s69/Kconfig.defconfig](boards/nxp/lpcxpresso55s69/Kconfig.defconfig)
- [boards/shields/nxp_m2_wifi_bt/Kconfig.defconfig](boards/shields/nxp_m2_wifi_bt/Kconfig.defconfig)
- [doc/services/connectivity/networking/api/net_shell.rst](doc/services/connectivity/networking/api/net_shell.rst)
- [drivers/memc/memc_silabs_siwx91x_qspi.c](drivers/memc/memc_silabs_siwx91x_qspi.c)
- [dts/bindings/arm/nxp,nbu.yaml](dts/bindings/arm/nxp,nbu.yaml)
- [include/zephyr/app_memory/mem_domain.h](include/zephyr/app_memory/mem_domain.h)
- [include/zephyr/arch/arch_interface.h](include/zephyr/arch/arch_interface.h)
- [include/zephyr/drivers/entropy.h](include/zephyr/drivers/entropy.h)
- [include/zephyr/kernel/thread.h](include/zephyr/kernel/thread.h)
- [include/zephyr/kernel_structs.h](include/zephyr/kernel_structs.h)
- [include/zephyr/net/dhcpv4_server.h](include/zephyr/net/dhcpv4_server.h)
- [include/zephyr/net/icmp.h](include/zephyr/net/icmp.h)
- [include/zephyr/net/igmp.h](include/zephyr/net/igmp.h)
- [include/zephyr/net/ipv4_nat.h](include/zephyr/net/ipv4_nat.h)
- [include/zephyr/net/mld.h](include/zephyr/net/mld.h)
- [include/zephyr/net/net_if.h](include/zephyr/net/net_if.h)
- [include/zephyr/net/net_pkt.h](include/zephyr/net/net_pkt.h)
- [include/zephyr/spinlock.h](include/zephyr/spinlock.h)
- [include/zephyr/sys/time_units.h](include/zephyr/sys/time_units.h)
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
- [modules/hal_nordic/nrf_802154/radio/platform/nrf_802154_random_zephyr.c](modules/hal_nordic/nrf_802154/radio/platform/nrf_802154_random_zephyr.c)
- [modules/hal_nxp/mcux/mcux-sdk-ng/components/components.cmake](modules/hal_nxp/mcux/mcux-sdk-ng/components/components.cmake)
- [modules/hal_nxp/mcux/mcux-sdk-ng/middleware/bluetooth_controller.cmake](modules/hal_nxp/mcux/mcux-sdk-ng/middleware/bluetooth_controller.cmake)
- [modules/hal_nxp/mcux/mcux-sdk-ng/middleware/connectivity_framework.cmake](modules/hal_nxp/mcux/mcux-sdk-ng/middleware/connectivity_framework.cmake)
- [modules/hal_silabs/wiseconnect/nwp_fw_version.c](modules/hal_silabs/wiseconnect/nwp_fw_version.c)
- [modules/mbedtls/CMakeLists.txt](modules/mbedtls/CMakeLists.txt)
- [modules/mbedtls/Kconfig](modules/mbedtls/Kconfig)
- [modules/mbedtls/Kconfig.ciphersuites](modules/mbedtls/Kconfig.ciphersuites)
- [modules/mbedtls/Kconfig.deprecated](modules/mbedtls/Kconfig.deprecated)
- [modules/mbedtls/Kconfig.mbedtls](modules/mbedtls/Kconfig.mbedtls)
- [modules/mbedtls/Kconfig.tf-psa-crypto](modules/mbedtls/Kconfig.tf-psa-crypto)
- [modules/mbedtls/configs/config-mbedtls.h](modules/mbedtls/configs/config-mbedtls.h)
- [modules/mbedtls/configs/config-tf-psa-crypto.h](modules/mbedtls/configs/config-tf-psa-crypto.h)
- [modules/mbedtls/legacy_support.cmake](modules/mbedtls/legacy_support.cmake)
- [modules/mbedtls/zephyr_entropy.c](modules/mbedtls/zephyr_entropy.c)
- [modules/mbedtls/zephyr_init.c](modules/mbedtls/zephyr_init.c)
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
- [samples/boards/st/power_mgmt/suspend_to_ram/src/main.c](samples/boards/st/power_mgmt/suspend_to_ram/src/main.c)
- [samples/net/cloud/aws_iot_mqtt/prj.conf](samples/net/cloud/aws_iot_mqtt/prj.conf)
- [samples/net/cloud/mqtt_azure/prj.conf](samples/net/cloud/mqtt_azure/prj.conf)
- [samples/net/lwm2m_client/overlay-dtls-cert.conf](samples/net/lwm2m_client/overlay-dtls-cert.conf)
- [samples/net/mqtt_publisher/src/main.c](samples/net/mqtt_publisher/src/main.c)
- [samples/net/mqtt_publisher/src/test_certs.h](samples/net/mqtt_publisher/src/test_certs.h)
- [samples/net/secure_mqtt_sensor_actuator/prj.conf](samples/net/secure_mqtt_sensor_actuator/prj.conf)
- [samples/net/sockets/big_http_download/overlay-tls.conf](samples/net/sockets/big_http_download/overlay-tls.conf)
- [samples/subsys/mgmt/hawkbit/overlay-tls.conf](samples/subsys/mgmt/hawkbit/overlay-tls.conf)
- [samples/subsys/mgmt/mcumgr/smp_svr/udp-dtls.conf](samples/subsys/mgmt/mcumgr/smp_svr/udp-dtls.conf)
- [samples/tfm_integration/psa_crypto/prj.conf](samples/tfm_integration/psa_crypto/prj.conf)
- [soc/nxp/common/CMakeLists.txt](soc/nxp/common/CMakeLists.txt)
- [soc/nxp/common/nxp_nbu.c](soc/nxp/common/nxp_nbu.c)
- [soc/nxp/mcx/mcxw/CMakeLists.txt](soc/nxp/mcx/mcxw/CMakeLists.txt)
- [soc/nxp/rw/Kconfig.defconfig](soc/nxp/rw/Kconfig.defconfig)
- [soc/st/stm32/stm32wbax/hci_if/linklayer_plat_adapt.c](soc/st/stm32/stm32wbax/hci_if/linklayer_plat_adapt.c)
- [soc/st/stm32/stm32wbax/hci_if/sys_wireless_plat.c](soc/st/stm32/stm32wbax/hci_if/sys_wireless_plat.c)
- [subsys/bluetooth/controller/ll_sw/openisa/lll/lll.c](subsys/bluetooth/controller/ll_sw/openisa/lll/lll.c)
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
- [subsys/portability/posix/c_lib_ext/getentropy.c](subsys/portability/posix/c_lib_ext/getentropy.c)
- [subsys/random/random_entropy_device.c](subsys/random/random_entropy_device.c)
- [subsys/secure_storage/CMakeLists.txt](subsys/secure_storage/CMakeLists.txt)
- [subsys/secure_storage/include/internal/zephyr/secure_storage/its/common.h](subsys/secure_storage/include/internal/zephyr/secure_storage/its/common.h)
- [subsys/secure_storage/include/psa/internal_trusted_storage.h](subsys/secure_storage/include/psa/internal_trusted_storage.h)
- [subsys/secure_storage/src/its/transform/aead.c](subsys/secure_storage/src/its/transform/aead.c)
- [tests/bluetooth/host/crypto/CMakeLists.txt](tests/bluetooth/host/crypto/CMakeLists.txt)
- [tests/bluetooth/mesh/brg/CMakeLists.txt](tests/bluetooth/mesh/brg/CMakeLists.txt)
- [tests/bluetooth/mesh/delayable_msg/CMakeLists.txt](tests/bluetooth/mesh/delayable_msg/CMakeLists.txt)
- [tests/bluetooth/mesh/net/CMakeLists.txt](tests/bluetooth/mesh/net/CMakeLists.txt)
- [tests/bluetooth/mesh/rpl/CMakeLists.txt](tests/bluetooth/mesh/rpl/CMakeLists.txt)
- [tests/boards/espressif/wifi/src/main.c](tests/boards/espressif/wifi/src/main.c)
- [tests/crypto/crypto_hash/prj_mtls_shim.conf](tests/crypto/crypto_hash/prj_mtls_shim.conf)
- [tests/net/checksum_offload/src/main.c](tests/net/checksum_offload/src/main.c)
- [tests/net/iface/src/main.c](tests/net/iface/src/main.c)
- [tests/net/igmp/src/main.c](tests/net/igmp/src/main.c)
- [tests/net/ipv6/prj.conf](tests/net/ipv6/prj.conf)
- [tests/net/ipv6/src/main.c](tests/net/ipv6/src/main.c)
- [tests/net/ipv6_fragment/src/main.c](tests/net/ipv6_fragment/src/main.c)
- [tests/net/lib/lwm2m/lwm2m_engine/CMakeLists.txt](tests/net/lib/lwm2m/lwm2m_engine/CMakeLists.txt)
- [tests/net/lib/wifi_credentials_backend_psa/CMakeLists.txt](tests/net/lib/wifi_credentials_backend_psa/CMakeLists.txt)
- [tests/net/mld/src/main.c](tests/net/mld/src/main.c)
- [tests/net/route/ipv4/CMakeLists.txt](tests/net/route/ipv4/CMakeLists.txt)
- [tests/net/route/ipv4/prj.conf](tests/net/route/ipv4/prj.conf)
- [tests/net/route/ipv4/src/main.c](tests/net/route/ipv4/src/main.c)
- [tests/net/route/ipv4/testcase.yaml](tests/net/route/ipv4/testcase.yaml)
- [tests/net/route/ipv6/CMakeLists.txt](tests/net/route/ipv6/CMakeLists.txt)
- [tests/net/route/ipv6/src/main.c](tests/net/route/ipv6/src/main.c)
- [tests/net/route/ipv6/testcase.yaml](tests/net/route/ipv6/testcase.yaml)
- [tests/net/route_mcast/prj.conf](tests/net/route_mcast/prj.conf)
- [tests/net/socket/tls/prj.conf](tests/net/socket/tls/prj.conf)
- [tests/net/socket/tls_configurations/prj.conf](tests/net/socket/tls_configurations/prj.conf)
- [west.yml](west.yml)

</details>



This page serves as a high-level index for Zephyr-specific terminology, architectural concepts, and acronyms. Zephyr utilizes a specialized ecosystem for building, configuring, and executing real-time applications across diverse hardware architectures.

For detailed definitions, please refer to the domain-specific child pages:
*   [Glossary — Build, Configuration, and Tooling](#12.1)
*   [Glossary — Kernel and Architecture](#12.2)
*   [Glossary — Networking, Bluetooth, and Security](#12.3)

## Architectural Overview

Zephyr's architecture bridges the gap between hardware description (Devicetree), software configuration (Kconfig), and a modular kernel. The following diagram illustrates the relationship between these core entities and their representations in the codebase.

### From Configuration to Execution
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Hardware Description"]
        B["Feature Selection"]
        C["Module Management"]
    end

    subgraph "Code Entity Space"
        D["Devicetree (.dts/.yaml)"]
        E["Kconfig (Kconfig symbols)"]
        F["West Manifest (west.yml)"]
        G["Kernel Scheduler (sched.c)"]
    end

    A --> D
    B --> E
    C --> F
    E --> G
    D --> G
```
Sources: [west.yml:17-32](), [kernel/sched.c:56-70](), [subsys/net/ip/net_if.c:25-35]()

## Core Concepts

### Build and Tooling
Zephyr uses `west` as its meta-tool to manage dependencies and multi-repo structures defined in a manifest file. The build process is orchestrated by CMake, which integrates Kconfig selections and Devicetree hardware definitions into the final binary.

*   **West Manifest**: A YAML file defining external repositories (modules) and their revisions. [west.yml:1-17]()
*   **Kconfig**: A configuration system used to enable/disable features (e.g., `CONFIG_NET_TCP`). [subsys/net/ip/tcp.c:8-18]()
*   **LLEXT**: Linkable Loadable Extensions for dynamic module loading.

For details, see [Glossary — Build, Configuration, and Tooling](#12.1).

### Kernel and Architecture
The Zephyr kernel provides a multi-threaded environment with support for preemptive and cooperative scheduling. It handles hardware abstraction across architectures like ARM, RISC-V, and Xtensa.

*   **Thread**: The basic unit of execution, managed by `struct k_thread`. [kernel/sched.c:40-44]()
*   **Scheduler**: The logic determining which thread runs next, often involving `next_up()` and `ready_thread()` calls. [kernel/sched.c:56-137]()
*   **Timeout**: A mechanism for timed events, managed via `struct _timeout`. [kernel/timeout.c:57-70]()

### System Entity Mapping
```mermaid
graph LR
    subgraph "System Logic"
        S1["Thread Management"]
        S2["Timed Events"]
        S3["Network Interfaces"]
    end

    subgraph "Code Implementation"
        C1["kernel/sched.c"]
        C2["kernel/timeout.c"]
        C3["subsys/net/ip/net_if.c"]
    end

    S1 -- "struct k_thread" --> C1
    S2 -- "struct _timeout" --> C2
    S3 -- "struct net_if" --> C3
```
Sources: [kernel/sched.c:40-54](), [kernel/timeout.c:61-72](), [subsys/net/ip/net_if.c:178-190]()

For details, see [Glossary — Kernel and Architecture](#12.2).

### Networking and Security
Zephyr includes a highly configurable IP stack and a native Bluetooth controller. Security is provided through integration with Mbed TLS and the PSA Crypto API.

*   **Net Interface (net_if)**: An abstraction for physical or virtual network hardware. [include/zephyr/net/net_if.h:56-74]()
*   **PSA Crypto**: A standardized API for cryptographic operations, configured via `TF_PSA_CRYPTO` symbols. [modules/mbedtls/Kconfig.tf-psa-crypto:4-15]()
*   **TCP/IP**: Implemented as a native stack with support for BSD sockets. [subsys/net/ip/tcp.c:1-30]()

For details, see [Glossary — Networking, Bluetooth, and Security](#12.3).

| Term | Domain | Definition | Code Reference |
| :--- | :--- | :--- | :--- |
| `west` | Tooling | Zephyr's meta-tool for repo management | [west.yml:1-15]() |
| `k_thread` | Kernel | Core thread structure | [kernel/sched.c:40-44]() |
| `net_if` | Networking | Network interface abstraction | [subsys/net/ip/net_if.c:178-190]() |
| `PSA` | Security | Platform Security Architecture (Crypto API) | [modules/mbedtls/Kconfig:30-35]() |

Sources: [west.yml:1-32](), [kernel/sched.c:1-137](), [subsys/net/ip/net_if.c:1-190](), [modules/mbedtls/Kconfig:1-35]()

---

# Page: Glossary — Build, Configuration, and Tooling

# Glossary — Build, Configuration, and Tooling

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/SECURITY.md](.github/SECURITY.md)
- [.gitignore](.gitignore)
- [CMakeLists.txt](CMakeLists.txt)
- [Kconfig.zephyr](Kconfig.zephyr)
- [arch/Kconfig](arch/Kconfig)
- [arch/arc/core/fault.c](arch/arc/core/fault.c)
- [arch/arc/core/mpu/arc_core_mpu.c](arch/arc/core/mpu/arc_core_mpu.c)
- [arch/arc/core/smp.c](arch/arc/core/smp.c)
- [arch/arc/core/timestamp.c](arch/arc/core/timestamp.c)
- [arch/arc/core/tls.c](arch/arc/core/tls.c)
- [arch/arc/include/swap_macros.h](arch/arc/include/swap_macros.h)
- [arch/arm/Kconfig](arch/arm/Kconfig)
- [arch/arm/core/CMakeLists.txt](arch/arm/core/CMakeLists.txt)
- [arch/arm/core/Kconfig](arch/arm/core/Kconfig)
- [arch/arm/core/arm9/Kconfig](arch/arm/core/arm9/Kconfig)
- [arch/arm/core/cortex_a_r/thread.c](arch/arm/core/cortex_a_r/thread.c)
- [arch/arm/core/cortex_m/CMakeLists.txt](arch/arm/core/cortex_m/CMakeLists.txt)
- [arch/arm/core/cortex_m/Kconfig](arch/arm/core/cortex_m/Kconfig)
- [arch/arm/core/cortex_m/arm-m-switch.c](arch/arm/core/cortex_m/arm-m-switch.c)
- [arch/arm/core/cortex_m/coredump.c](arch/arm/core/cortex_m/coredump.c)
- [arch/arm/core/cortex_m/fault.c](arch/arm/core/cortex_m/fault.c)
- [arch/arm/core/cortex_m/fault_s.S](arch/arm/core/cortex_m/fault_s.S)
- [arch/arm/core/cortex_m/svc.S](arch/arm/core/cortex_m/svc.S)
- [arch/arm/core/cortex_m/swap_helper.S](arch/arm/core/cortex_m/swap_helper.S)
- [arch/arm/core/cortex_m/thread.c](arch/arm/core/cortex_m/thread.c)
- [arch/arm/core/cortex_m/vector_table.S](arch/arm/core/cortex_m/vector_table.S)
- [arch/arm/core/elf.c](arch/arm/core/elf.c)
- [arch/arm/core/fatal.c](arch/arm/core/fatal.c)
- [arch/arm/core/mmu/Kconfig](arch/arm/core/mmu/Kconfig)
- [arch/arm/core/mpu/arm_core_mpu.c](arch/arm/core/mpu/arm_core_mpu.c)
- [arch/arm/core/offsets/offsets_aarch32.c](arch/arm/core/offsets/offsets_aarch32.c)
- [arch/arm/core/stacktrace.c](arch/arm/core/stacktrace.c)
- [arch/arm/core/tls.c](arch/arm/core/tls.c)
- [arch/arm/core/userspace.S](arch/arm/core/userspace.S)
- [arch/arm/include/cortex_m/kernel_arch_func.h](arch/arm/include/cortex_m/kernel_arch_func.h)
- [arch/arm64/core/fpu.c](arch/arm64/core/fpu.c)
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
- [doc/CMakeLists.txt](doc/CMakeLists.txt)
- [doc/Makefile](doc/Makefile)
- [doc/_static/css/custom.css](doc/_static/css/custom.css)
- [doc/_static/images/chatbot.webp](doc/_static/images/chatbot.webp)
- [doc/_static/js/.gitignore](doc/_static/js/.gitignore)
- [doc/_static/js/custom.js](doc/_static/js/custom.js)
- [doc/_templates/layout.html](doc/_templates/layout.html)
- [doc/conf.py](doc/conf.py)
- [doc/contribute/documentation/guidelines.rst](doc/contribute/documentation/guidelines.rst)
- [doc/develop/toolchains/zephyr_sdk.rst](doc/develop/toolchains/zephyr_sdk.rst)
- [doc/package-lock.json](doc/package-lock.json)
- [doc/package.json](doc/package.json)
- [doc/releases/eol_releases.rst](doc/releases/eol_releases.rst)
- [doc/releases/index.rst](doc/releases/index.rst)
- [doc/requirements.in](doc/requirements.in)
- [doc/requirements.txt](doc/requirements.txt)
- [doc/services/connectivity/networking/networking_with_multiple_instances.rst](doc/services/connectivity/networking/networking_with_multiple_instances.rst)
- [doc/templates/board.tmpl](doc/templates/board.tmpl)
- [drivers/memc/memc_silabs_siwx91x_qspi.c](drivers/memc/memc_silabs_siwx91x_qspi.c)
- [dts/bindings/arm/nxp,nbu.yaml](dts/bindings/arm/nxp,nbu.yaml)
- [include/zephyr/arch/arm/arm-m-switch.h](include/zephyr/arch/arm/arm-m-switch.h)
- [include/zephyr/arch/arm/cortex_a_r/scripts/linker.ld](include/zephyr/arch/arm/cortex_a_r/scripts/linker.ld)
- [include/zephyr/arch/arm/cortex_m/scripts/linker.ld](include/zephyr/arch/arm/cortex_m/scripts/linker.ld)
- [include/zephyr/arch/arm/mpu/arm_mpu_mem_cfg.h](include/zephyr/arch/arm/mpu/arm_mpu_mem_cfg.h)
- [include/zephyr/arch/arm/thread.h](include/zephyr/arch/arm/thread.h)
- [include/zephyr/arch/arm64/scripts/linker.ld](include/zephyr/arch/arm64/scripts/linker.ld)
- [include/zephyr/arch/mips/linker.ld](include/zephyr/arch/mips/linker.ld)
- [include/zephyr/arch/openrisc/linker.ld](include/zephyr/arch/openrisc/linker.ld)
- [include/zephyr/arch/riscv/common/linker.ld](include/zephyr/arch/riscv/common/linker.ld)
- [include/zephyr/arch/rx/linker.ld](include/zephyr/arch/rx/linker.ld)
- [include/zephyr/arch/x86/memory.ld](include/zephyr/arch/x86/memory.ld)
- [include/zephyr/kernel/internal/mm.h](include/zephyr/kernel/internal/mm.h)
- [include/zephyr/linker/linker-tool-gcc.h](include/zephyr/linker/linker-tool-gcc.h)
- [include/zephyr/llext/llext.h](include/zephyr/llext/llext.h)
- [include/zephyr/llext/llext_internal.h](include/zephyr/llext/llext_internal.h)
- [include/zephyr/llext/loader.h](include/zephyr/llext/loader.h)
- [include/zephyr/sys/byteorder.h](include/zephyr/sys/byteorder.h)
- [include/zephyr/toolchain/gcc.h](include/zephyr/toolchain/gcc.h)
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
- [samples/subsys/llext/modules/prj.conf](samples/subsys/llext/modules/prj.conf)
- [scripts/build/gen_offset_header.py](scripts/build/gen_offset_header.py)
- [scripts/ci/check_compliance.py](scripts/ci/check_compliance.py)
- [scripts/ci/pylintrc](scripts/ci/pylintrc)
- [scripts/coredump/gdbstubs/arch/arm_cortex_m.py](scripts/coredump/gdbstubs/arch/arm_cortex_m.py)
- [scripts/pylib/pytest-twister-harness/src/twister_harness/__init__.py](scripts/pylib/pytest-twister-harness/src/twister_harness/__init__.py)
- [scripts/pylib/pytest-twister-harness/src/twister_harness/device/hardware_adapter.py](scripts/pylib/pytest-twister-harness/src/twister_harness/device/hardware_adapter.py)
- [scripts/pylib/pytest-twister-harness/src/twister_harness/fixtures.py](scripts/pylib/pytest-twister-harness/src/twister_harness/fixtures.py)
- [scripts/pylib/pytest-twister-harness/src/twister_harness/helpers/domains_helper.py](scripts/pylib/pytest-twister-harness/src/twister_harness/helpers/domains_helper.py)
- [scripts/pylib/pytest-twister-harness/src/twister_harness/plugin.py](scripts/pylib/pytest-twister-harness/src/twister_harness/plugin.py)
- [scripts/pylib/pytest-twister-harness/src/twister_harness/twister_harness_config.py](scripts/pylib/pytest-twister-harness/src/twister_harness/twister_harness_config.py)
- [scripts/pylib/pytest-twister-harness/tests/twister_harness_config_test.py](scripts/pylib/pytest-twister-harness/tests/twister_harness_config_test.py)
- [scripts/pylib/twister/twisterlib/constants.py](scripts/pylib/twister/twisterlib/constants.py)
- [scripts/pylib/twister/twisterlib/environment.py](scripts/pylib/twister/twisterlib/environment.py)
- [scripts/pylib/twister/twisterlib/error.py](scripts/pylib/twister/twisterlib/error.py)
- [scripts/pylib/twister/twisterlib/handlers.py](scripts/pylib/twister/twisterlib/handlers.py)
- [scripts/pylib/twister/twisterlib/hardwaredata.py](scripts/pylib/twister/twisterlib/hardwaredata.py)
- [scripts/pylib/twister/twisterlib/hardwaremap.py](scripts/pylib/twister/twisterlib/hardwaremap.py)
- [scripts/pylib/twister/twisterlib/harness.py](scripts/pylib/twister/twisterlib/harness.py)
- [scripts/pylib/twister/twisterlib/harnessconfig.py](scripts/pylib/twister/twisterlib/harnessconfig.py)
- [scripts/pylib/twister/twisterlib/platform.py](scripts/pylib/twister/twisterlib/platform.py)
- [scripts/pylib/twister/twisterlib/runner.py](scripts/pylib/twister/twisterlib/runner.py)
- [scripts/pylib/twister/twisterlib/testinstance.py](scripts/pylib/twister/twisterlib/testinstance.py)
- [scripts/pylib/twister/twisterlib/testplan.py](scripts/pylib/twister/twisterlib/testplan.py)
- [scripts/pylib/twister/twisterlib/testsuite.py](scripts/pylib/twister/twisterlib/testsuite.py)
- [scripts/pylib/twister/twisterlib/testsuitedata.py](scripts/pylib/twister/twisterlib/testsuitedata.py)
- [scripts/requirements-actions.txt](scripts/requirements-actions.txt)
- [scripts/schemas/build-schema.yml](scripts/schemas/build-schema.yml)
- [scripts/schemas/twister/platform-schema.yaml](scripts/schemas/twister/platform-schema.yaml)
- [scripts/schemas/twister/testsuite-schema.yaml](scripts/schemas/twister/testsuite-schema.yaml)
- [scripts/tests/twister/pytest_integration/test_harness_pytest.py](scripts/tests/twister/pytest_integration/test_harness_pytest.py)
- [scripts/tests/twister/test_data/testsuites_integration/tests/test_integration/test_data.yaml](scripts/tests/twister/test_data/testsuites_integration/tests/test_integration/test_data.yaml)
- [scripts/tests/twister/test_environment.py](scripts/tests/twister/test_environment.py)
- [scripts/tests/twister/test_handlers.py](scripts/tests/twister/test_handlers.py)
- [scripts/tests/twister/test_hardwaremap.py](scripts/tests/twister/test_hardwaremap.py)
- [scripts/tests/twister/test_harness.py](scripts/tests/twister/test_harness.py)
- [scripts/tests/twister/test_runner.py](scripts/tests/twister/test_runner.py)
- [scripts/tests/twister/test_testplan.py](scripts/tests/twister/test_testplan.py)
- [scripts/tests/twister/test_testsuite.py](scripts/tests/twister/test_testsuite.py)
- [scripts/tests/twister/test_twister.py](scripts/tests/twister/test_twister.py)
- [scripts/tests/twister_blackbox/test_shuffle.py](scripts/tests/twister_blackbox/test_shuffle.py)
- [soc/nxp/common/CMakeLists.txt](soc/nxp/common/CMakeLists.txt)
- [soc/nxp/common/nxp_nbu.c](soc/nxp/common/nxp_nbu.c)
- [soc/nxp/mcx/mcxw/CMakeLists.txt](soc/nxp/mcx/mcxw/CMakeLists.txt)
- [soc/nxp/rw/Kconfig.defconfig](soc/nxp/rw/Kconfig.defconfig)
- [subsys/debug/thread_info.c](subsys/debug/thread_info.c)
- [subsys/llext/buf_loader.c](subsys/llext/buf_loader.c)
- [subsys/llext/llext.c](subsys/llext/llext.c)
- [subsys/llext/llext_link.c](subsys/llext/llext_link.c)
- [subsys/llext/llext_load.c](subsys/llext/llext_load.c)
- [subsys/llext/llext_mem.c](subsys/llext/llext_mem.c)
- [tests/benchmarks/sched_queues/testcase.yaml](tests/benchmarks/sched_queues/testcase.yaml)
- [tests/kernel/common/testcase.yaml](tests/kernel/common/testcase.yaml)
- [tests/robot/NativeSimLibrary.py](tests/robot/NativeSimLibrary.py)
- [tests/robot/QemuSimLibrary.py](tests/robot/QemuSimLibrary.py)
- [tests/robot/SimLibraryBase.py](tests/robot/SimLibraryBase.py)
- [tests/robot/common_native.robot](tests/robot/common_native.robot)
- [tests/robot/common_qemu.robot](tests/robot/common_qemu.robot)
- [tests/subsys/llext/CMakeLists.txt](tests/subsys/llext/CMakeLists.txt)
- [west.yml](west.yml)

</details>



This page provides a technical reference for the concepts, data structures, and implementation details of the Zephyr build system, configuration tools, and meta-tooling. It covers the lifecycle of a build from manifest resolution to test execution.

## 1. West and Manifest Infrastructure

West is Zephyr's meta-tool, responsible for managing multiple Git repositories (modules) through a `west.yml` manifest file.

### Key Concepts
*   **Manifest Project**: The repository containing the `west.yml` file. In a standard installation, this is the `zephyr` repository itself [west.yml:1-17]().
*   **Projects**: External repositories managed by west. Each project entry defines a `name`, `path` (where it is cloned), and a `revision` (SHA, tag, or branch) [west.yml:32-35]().
*   **Remotes**: Named URL bases for projects, such as `upstream` (Zephyr Project) or `babblesim` [west.yml:21-25]().
*   **Groups**: Tags used to filter which projects are cloned or updated. For example, `hal`, `fs`, or `tools` [west.yml:122-148]().

### West Manifest Structure
The manifest allows for complex multi-repo topologies, supporting out-of-tree applications that pull in Zephyr as a module [west.yml:7-11]().

**Project Resolution Flow**
```mermaid
graph TD
    A["west init"] --> B["Fetch Manifest (west.yml)"]
    B --> C["Parse Projects & Remotes"]
    C --> D["Apply group-filter (-babblesim, etc)"]
    D --> E["west update"]
    E --> F["Clone/Sync Submodules to modules/hal, modules/lib, etc"]
    F --> G["West Extension Discovery (west-commands.yml)"]

    subgraph "Manifest Entity Mapping"
    B1["Manifest Class"] --- B2["west.manifest.Manifest"]
    C1["Project Class"] --- C2["west.manifest.Project"]
    end
```
**Sources:** [west.yml:1-217](), [scripts/ci/check_compliance.py:50-50]()

---

## 2. CMake Build System Terminology

Zephyr's build system is a complex orchestration of CMake scripts that handle toolchain abstraction, Kconfig integration, and multi-stage linking.

### Build Stages
The system uses up to three linking stages to resolve dynamic dependencies like system calls and ISR tables [CMakeLists.txt:44-50]().
1.  **zephyr_pre0**: First pass; addresses may relocate as linker sections resize [CMakeLists.txt:66-66]().
2.  **zephyr_pre1**: Used when `CONFIG_USERSPACE` or `CONFIG_DEVICE_DEPS` is enabled; fixes section sizes [CMakeLists.txt:67-67](), [CMakeLists.txt:87-89]().
3.  **zephyr_final**: The final ELF image [CMakeLists.txt:68-68]().

### Library Types
*   **zephyr_interface**: An `INTERFACE` library containing global compiler options, include paths, and definitions shared by all source files [CMakeLists.txt:112-117](), [cmake/modules/extensions.cmake:96-127]().
*   **zephyr**: A catch-all library for kernel and subsystem source code [CMakeLists.txt:119-122]().

### Key Functions
*   `zephyr_library_named(name)`: Defines a Zephyr-aware library.
*   `zephyr_sources(...)`: Adds sources to the `zephyr` library [cmake/modules/extensions.cmake:86-93]().
*   `zephyr_linker_include_generated(...)`: Includes Kconfig or header data into the linker script generation process [CMakeLists.txt:74-79]().

**Sources:** [CMakeLists.txt:14-172](), [cmake/modules/extensions.cmake:1-213]()

---

## 3. Kconfig and Configuration

Kconfig manages the feature-set and hardware-specific software configurations.

*   **Symbols**: Configuration variables (e.g., `config ARM`) that can be `bool`, `hex`, `int`, or `string` [arch/Kconfig:31-31](), [Kconfig.zephyr:131-131]().
*   **Select/Imply**: Dependency mechanisms. `select` forces a symbol to 'y', while `imply` sets a default that can be overridden [arch/Kconfig:23-25]().
*   **Defconfig**: Files providing base configurations for boards (e.g., `boards/shields/*/Kconfig.defconfig`) [Kconfig.zephyr:26-30]().
*   **Choice**: A set of mutually exclusive options, such as linker orphan handling [Kconfig.zephyr:60-81]().

### Data Flow
```mermaid
graph LR
    A["Kconfig files"] --> B["Kconfig Parser"]
    C["defconfig / .config"] --> B
    B --> D["generated/autoconf.h"]
    B --> E[".config (Binary Dir)"]
    D --> F["C Compiler"]
    E --> G["CMake Build System"]
    
    subgraph "Code Entities"
    B1["KCONFIG_BINARY_DIR"]
    B2["APPLICATION_SOURCE_DIR"]
    end
```
**Sources:** [arch/Kconfig:1-163](), [Kconfig.zephyr:1-201]()

---

## 4. Twister Test Runner

Twister is the test orchestration tool used to discover, build, and run tests across various platforms (QEMU, hardware, native_sim).

### Vocabulary
*   **Test Suite**: A directory containing a `testcase.yaml` or `sample.yaml` defining one or more scenarios [scripts/pylib/twister/twisterlib/testplan.py:159-163]().
*   **Test Instance**: A specific combination of a test suite and a target platform [scripts/pylib/twister/twisterlib/testplan.py:44-44]().
*   **Harness**: The mechanism for detecting test success (e.g., `ztest`, `console`, `robot`) [scripts/pylib/twister/twisterlib/runner.py:56-56]().
*   **Handler**: Manages the execution lifecycle, including flashing hardware or launching QEMU [scripts/pylib/twister/twisterlib/handlers.py:78-85]().
*   **Quarantine**: A list of tests excluded from CI due to flakiness or known issues [scripts/pylib/twister/twisterlib/testplan.py:42-42]().

### Implementation Classes
| Class | Role | File |
| :--- | :--- | :--- |
| `TestPlan` | Discovers suites and filters them based on platform/config | [scripts/pylib/twister/twisterlib/testplan.py:147]() |
| `TestInstance` | Represents a buildable/runnable unit | [scripts/pylib/twister/twisterlib/testinstance.py]() |
| `Handler` | Base class for execution logic (QEMU, Device, etc.) | [scripts/pylib/twister/twisterlib/handlers.py:78]() |
| `ExecutionCounter` | Tracks pass/fail/skip statistics during run | [scripts/pylib/twister/twisterlib/runner.py:79]() |

**Sources:** [scripts/pylib/twister/twisterlib/testplan.py:40-211](), [scripts/pylib/twister/twisterlib/runner.py:79-195](), [scripts/pylib/twister/twisterlib/handlers.py:78-193]()

---

## 5. LLEXT and Sysbuild

### LLEXT (Linkable Loadable Extensions)
LLEXT allows loading binary extensions at runtime.
*   **Symbol Export**: Kernel symbols are exported via `llext_export_symbol` to be visible to extensions [subsys/llext/llext.c]().
*   **LLEXT Build**: Managed via CMake functions like `add_llext_target` [cmake/modules/extensions.cmake:40-40]().

### Sysbuild
A higher-level build system that can manage multiple Zephyr images (e.g., a bootloader and an application) as a single project.
*   **Domains**: Represents different images in a multi-image build. `Domains.from_file(domain_path)` is used to parse the multi-image configuration [scripts/pylib/twister/twisterlib/handlers.py:181-188]().

**Sources:** [subsys/llext/llext.c:1-50](), [cmake/modules/extensions.cmake:38-41](), [scripts/pylib/twister/twisterlib/handlers.py:180-191]()

---

## 6. CI and Compliance Tooling

Zephyr uses automated scripts to enforce coding standards and manifest integrity.

*   **check_compliance.py**: The primary entry point for CI checks, including Git linting, Kconfig validation, and Devicetree binding checks [scripts/ci/check_compliance.py:1-112]().
*   **Maintainers System**: Uses `MAINTAINERS.yml` and `get_maintainer.py` to identify code owners for PR assignment [scripts/ci/check_compliance.py:61-61]().
*   **Vendor Prefixes**: Enforced via `vendor-prefixes.txt` to ensure Devicetree compatibility [scripts/ci/check_compliance.py:159-172]().

**Sources:** [scripts/ci/check_compliance.py:1-172](), [doc/requirements.txt:1-99]()

---

# Page: Glossary — Kernel and Architecture

# Glossary — Kernel and Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [arch/arc/core/fault_s.S](arch/arc/core/fault_s.S)
- [arch/arc/core/irq_manage.c](arch/arc/core/irq_manage.c)
- [arch/arc/core/mpu/Kconfig](arch/arc/core/mpu/Kconfig)
- [arch/arc/core/regular_irq.S](arch/arc/core/regular_irq.S)
- [arch/arm/core/cortex_a_r/CMakeLists.txt](arch/arm/core/cortex_a_r/CMakeLists.txt)
- [arch/arm/core/cortex_a_r/cpu_idle.c](arch/arm/core/cortex_a_r/cpu_idle.c)
- [arch/arm/core/cortex_a_r/smp.c](arch/arm/core/cortex_a_r/smp.c)
- [arch/arm/core/gdbstub.c](arch/arm/core/gdbstub.c)
- [arch/arm64/core/Kconfig](arch/arm64/core/Kconfig)
- [arch/arm64/core/boot.h](arch/arm64/core/boot.h)
- [arch/arm64/core/cortex_r/arm_mpu.c](arch/arm64/core/cortex_r/arm_mpu.c)
- [arch/arm64/core/fatal.c](arch/arm64/core/fatal.c)
- [arch/arm64/core/header.S](arch/arm64/core/header.S)
- [arch/arm64/core/mmu.c](arch/arm64/core/mmu.c)
- [arch/arm64/core/mmu.h](arch/arm64/core/mmu.h)
- [arch/arm64/core/prep_c.c](arch/arm64/core/prep_c.c)
- [arch/arm64/core/smp.c](arch/arm64/core/smp.c)
- [arch/common/CMakeLists.txt](arch/common/CMakeLists.txt)
- [arch/common/pm.c](arch/common/pm.c)
- [arch/riscv/Kconfig](arch/riscv/Kconfig)
- [arch/riscv/Kconfig.isa](arch/riscv/Kconfig.isa)
- [arch/riscv/core/fatal.c](arch/riscv/core/fatal.c)
- [arch/riscv/core/fpu.c](arch/riscv/core/fpu.c)
- [arch/riscv/core/isr.S](arch/riscv/core/isr.S)
- [arch/riscv/core/pmp.S](arch/riscv/core/pmp.S)
- [arch/riscv/core/pmp.c](arch/riscv/core/pmp.c)
- [arch/riscv/core/reset.S](arch/riscv/core/reset.S)
- [arch/riscv/core/smp.c](arch/riscv/core/smp.c)
- [arch/riscv/core/switch.S](arch/riscv/core/switch.S)
- [arch/riscv/core/thread.c](arch/riscv/core/thread.c)
- [arch/riscv/core/tls.c](arch/riscv/core/tls.c)
- [arch/riscv/include/kernel_arch_func.h](arch/riscv/include/kernel_arch_func.h)
- [arch/rx/core/vects.c](arch/rx/core/vects.c)
- [arch/x86/core/efi.c](arch/x86/core/efi.c)
- [arch/xtensa/Kconfig](arch/xtensa/Kconfig)
- [arch/xtensa/core/CMakeLists.txt](arch/xtensa/core/CMakeLists.txt)
- [arch/xtensa/core/fatal.c](arch/xtensa/core/fatal.c)
- [arch/xtensa/core/gen_zsr.py](arch/xtensa/core/gen_zsr.py)
- [arch/xtensa/core/mpu/mpu_core.c](arch/xtensa/core/mpu/mpu_core.c)
- [arch/xtensa/core/mpu/mpu_regions.c](arch/xtensa/core/mpu/mpu_regions.c)
- [arch/xtensa/core/vector_handlers.c](arch/xtensa/core/vector_handlers.c)
- [arch/xtensa/core/xtensa_asm2_util.S](arch/xtensa/core/xtensa_asm2_util.S)
- [arch/xtensa/core/xtensa_backtrace.c](arch/xtensa/core/xtensa_backtrace.c)
- [arch/xtensa/include/xtensa_exc.h](arch/xtensa/include/xtensa_exc.h)
- [cmake/compiler/compiler_flags_template.cmake](cmake/compiler/compiler_flags_template.cmake)
- [cmake/compiler/gcc/compiler_flags.cmake](cmake/compiler/gcc/compiler_flags.cmake)
- [cmake/compiler/gcc/target_arm64.cmake](cmake/compiler/gcc/target_arm64.cmake)
- [cmake/linker_script/common/thread-local-storage.cmake](cmake/linker_script/common/thread-local-storage.cmake)
- [doc/kernel/services/smp/smp.rst](doc/kernel/services/smp/smp.rst)
- [doc/releases/migration-guide-4.5.rst](doc/releases/migration-guide-4.5.rst)
- [doc/releases/release-notes-4.5.rst](doc/releases/release-notes-4.5.rst)
- [doc/services/connectivity/networking/net_config_guide.rst](doc/services/connectivity/networking/net_config_guide.rst)
- [doc/services/crypto/random/index.rst](doc/services/crypto/random/index.rst)
- [drivers/audio/Kconfig.dmic_infineon](drivers/audio/Kconfig.dmic_infineon)
- [drivers/audio/dmic_ambiq_pdm.c](drivers/audio/dmic_ambiq_pdm.c)
- [drivers/audio/dmic_infineon.c](drivers/audio/dmic_infineon.c)
- [drivers/audio/dmic_mcux.c](drivers/audio/dmic_mcux.c)
- [drivers/audio/dmic_nrfx_pdm.c](drivers/audio/dmic_nrfx_pdm.c)
- [drivers/audio/dmic_nxp_micfil.c](drivers/audio/dmic_nxp_micfil.c)
- [drivers/entropy/CMakeLists.txt](drivers/entropy/CMakeLists.txt)
- [drivers/entropy/Kconfig](drivers/entropy/Kconfig)
- [drivers/entropy/Kconfig.ameba](drivers/entropy/Kconfig.ameba)
- [drivers/entropy/Kconfig.arm64](drivers/entropy/Kconfig.arm64)
- [drivers/entropy/Kconfig.bee](drivers/entropy/Kconfig.bee)
- [drivers/entropy/Kconfig.mcux](drivers/entropy/Kconfig.mcux)
- [drivers/entropy/entropy_ameba.c](drivers/entropy/entropy_ameba.c)
- [drivers/entropy/entropy_arm64.c](drivers/entropy/entropy_arm64.c)
- [drivers/entropy/entropy_bee.c](drivers/entropy/entropy_bee.c)
- [drivers/serial/Kconfig.virtio_console](drivers/serial/Kconfig.virtio_console)
- [drivers/video/ov767x.c](drivers/video/ov767x.c)
- [dts/bindings/rng/realtek,bee-trng.yaml](dts/bindings/rng/realtek,bee-trng.yaml)
- [dts/bindings/video/ovti,ov7670.yaml](dts/bindings/video/ovti,ov7670.yaml)
- [dts/bindings/video/ovti,ov7675.yaml](dts/bindings/video/ovti,ov7675.yaml)
- [include/zephyr/app_memory/mem_domain.h](include/zephyr/app_memory/mem_domain.h)
- [include/zephyr/arch/arch_interface.h](include/zephyr/arch/arch_interface.h)
- [include/zephyr/arch/arm64/thread_stack.h](include/zephyr/arch/arm64/thread_stack.h)
- [include/zephyr/arch/riscv/arch.h](include/zephyr/arch/riscv/arch.h)
- [include/zephyr/arch/riscv/csr.h](include/zephyr/arch/riscv/csr.h)
- [include/zephyr/arch/riscv/icsr.h](include/zephyr/arch/riscv/icsr.h)
- [include/zephyr/arch/xtensa/atomic_xtensa.h](include/zephyr/arch/xtensa/atomic_xtensa.h)
- [include/zephyr/arch/xtensa/mpu.h](include/zephyr/arch/xtensa/mpu.h)
- [include/zephyr/audio/dmic.h](include/zephyr/audio/dmic.h)
- [include/zephyr/kernel/thread.h](include/zephyr/kernel/thread.h)
- [include/zephyr/kernel_structs.h](include/zephyr/kernel_structs.h)
- [include/zephyr/linker/linker-defs.h](include/zephyr/linker/linker-defs.h)
- [include/zephyr/linker/thread-local-storage.ld](include/zephyr/linker/thread-local-storage.ld)
- [include/zephyr/spinlock.h](include/zephyr/spinlock.h)
- [include/zephyr/sys/device_mmio.h](include/zephyr/sys/device_mmio.h)
- [include/zephyr/sys/time_units.h](include/zephyr/sys/time_units.h)
- [kernel/CMakeLists.txt](kernel/CMakeLists.txt)
- [kernel/Kconfig](kernel/Kconfig)
- [kernel/compiler_stack_protect.c](kernel/compiler_stack_protect.c)
- [kernel/condvar.c](kernel/condvar.c)
- [kernel/deadline.c](kernel/deadline.c)
- [kernel/events.c](kernel/events.c)
- [kernel/idle.c](kernel/idle.c)
- [kernel/include/kernel_internal.h](kernel/include/kernel_internal.h)
- [kernel/include/kernel_tls.h](kernel/include/kernel_tls.h)
- [kernel/include/ksched.h](kernel/include/ksched.h)
- [kernel/include/kswap.h](kernel/include/kswap.h)
- [kernel/include/scheduler.h](kernel/include/scheduler.h)
- [kernel/include/timeout_q.h](kernel/include/timeout_q.h)
- [kernel/include/timeslicing.h](kernel/include/timeslicing.h)
- [kernel/include/usage.h](kernel/include/usage.h)
- [kernel/init.c](kernel/init.c)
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
- [kernel/usage.c](kernel/usage.c)
- [kernel/userspace/Kconfig](kernel/userspace/Kconfig)
- [kernel/userspace/Kconfig.mem_domain](kernel/userspace/Kconfig.mem_domain)
- [kernel/userspace/futex.c](kernel/userspace/futex.c)
- [kernel/userspace/mem_domain.c](kernel/userspace/mem_domain.c)
- [kernel/userspace/userspace_handler.c](kernel/userspace/userspace_handler.c)
- [kernel/work.c](kernel/work.c)
- [lib/os/Kconfig](lib/os/Kconfig)
- [lib/os/Kconfig.atomics](lib/os/Kconfig.atomics)
- [lib/os/atomic_c.c](lib/os/atomic_c.c)
- [lib/os/boot_args.c](lib/os/boot_args.c)
- [lib/os/boot_banner.c](lib/os/boot_banner.c)
- [lib/os/p4wq.c](lib/os/p4wq.c)
- [scripts/build/gen_relocate_app.py](scripts/build/gen_relocate_app.py)
- [soc/cdns/sample_controller32/include/xtensa-sample-controller32.ld](soc/cdns/sample_controller32/include/xtensa-sample-controller32.ld)
- [soc/cdns/sample_controller32/mpu.c](soc/cdns/sample_controller32/mpu.c)
- [soc/nxp/kinetis/kwx/Kconfig.defconfig](soc/nxp/kinetis/kwx/Kconfig.defconfig)
- [subsys/debug/Kconfig](subsys/debug/Kconfig)
- [subsys/random/CMakeLists.txt](subsys/random/CMakeLists.txt)
- [subsys/random/Kconfig](subsys/random/Kconfig)
- [subsys/random/random_arm64.c](subsys/random/random_arm64.c)
- [subsys/random/random_psa.c](subsys/random/random_psa.c)
- [tests/kernel/mem_protect/demand_paging/mem_map/boards/qemu_cortex_a53.conf](tests/kernel/mem_protect/demand_paging/mem_map/boards/qemu_cortex_a53.conf)
- [tests/kernel/mem_protect/mem_protect/src/mem_protect.h](tests/kernel/mem_protect/mem_protect/src/mem_protect.h)
- [tests/misc/check_init_priorities/validate_check_init_priorities_output.py](tests/misc/check_init_priorities/validate_check_init_priorities_output.py)
- [tests/subsys/openthread/prj.conf](tests/subsys/openthread/prj.conf)

</details>



This page provides a technical glossary and architectural overview of the Zephyr kernel, focusing on thread management, scheduling, Inter-Process Communication (IPC), memory protection, and architecture-specific bring-up for ARM64, RISC-V, and Xtensa.

## 1. Thread and Scheduler

The Zephyr kernel is a multi-threaded RTOS environment where the scheduler manages the execution of threads based on priority and state.

### Key Terms
*   **Thread (`k_thread`)**: The basic unit of execution. Each thread has its own stack and a `struct k_thread` control block [kernel/include/kthread.h:10-15]().
*   **Ready Queue (`ready_q`)**: A collection of threads that are eligible to run. The scheduler selects the "best" thread from this queue [kernel/sched.c:70-72]().
*   **Cooperative Thread**: A thread with a negative priority value. It runs until it yields or performs an operation that blocks it [kernel/Kconfig:27-43]().
*   **Preemptible Thread**: A thread with a non-negative priority. It can be interrupted by a higher-priority preemptible thread or any cooperative thread [kernel/Kconfig:52-69]().
*   **MetaIRQ**: A special class of high-priority threads that can preempt even cooperative threads that hold a scheduler lock [kernel/Kconfig:95-114]().
*   **CPU Affinity**: Restricting a thread to run on specific CPUs in an SMP system, managed via `k_thread_cpu_mask_...` functions [doc/releases/migration-guide-4.5.rst:35-39]().

### Scheduler Data Flow
The following diagram illustrates how the scheduler selects the next thread to run, particularly in SMP configurations.

**Scheduler Context Switch Logic**
```mermaid
graph TD
    subgraph "next_up() Logic [kernel/sched.c:56]"
        A["Start"] --> B{"Is current thread halting?"}
        B -- "Yes" --> C["halt_thread() [kernel/sched.c:65]"]
        B -- "No" --> D["runq_best() [kernel/sched.c:70]"]
        C --> D
        D --> E{"SMP Mode?"}
        E -- "No" --> F["Return best or idle"]
        E -- "Yes" --> G{"Is _current ready?"}
        G -- "Yes" --> H["Compare priorities [kernel/sched.c:102]"]
        H --> I{"Should preempt?"}
        I -- "Yes" --> J["Switch to new thread"]
        I -- "No" --> K["Keep _current"]
        G -- "No" --> J
    end
```
**Sources:** [kernel/sched.c:56-137](), [kernel/Kconfig:12-114]().

## 2. IPC and Timeouts

Inter-Process Communication (IPC) in Zephyr relies on kernel objects like semaphores, mutexes, and message queues. Timeouts are managed by a centralized delta-list.

### Key Terms
*   **Wait Queue (`_wait_q_t`)**: A queue of threads pended on a specific kernel object (e.g., a semaphore) [kernel/include/ksched.h:139-140]().
*   **Timeout (`_timeout`)**: A structure used to track timed events. Timeouts are stored in a `timeout_list` using relative "delta ticks" [kernel/timeout.c:21-27]().
*   **System Clock Announce**: The process where the system timer driver notifies the kernel that ticks have passed, triggering timeout processing [kernel/timeout.c:29-35]().

### Timeout Implementation
Timeouts are processed using a spinlock-protected list. When a timeout is added, its `dticks` (delta ticks) are calculated relative to the existing entries.

**Timeout Management Data Flow**
```mermaid
graph LR
    subgraph "Code Entities [kernel/timeout.c]"
        TO["struct _timeout"]
        TL["timeout_list (sys_dlist_t)"]
        SL["timeout_lock (k_spinlock)"]
    end

    API["z_add_timeout()"] -- "Takes" --> SL
    API -- "Calculates dticks" --> TO
    TO -- "Inserted into" --> TL
    
    ISR["sys_clock_announce()"] -- "Iterates" --> TL
    TL -- "Triggers" --> CB["timeout->fn()"]
```
**Sources:** [kernel/timeout.c:19-213](), [kernel/include/timeout_q.h:25-56]().

## 3. Memory Protection (MMU/MPU)

Zephyr supports both Memory Protection Units (MPU) for microcontrollers and Memory Management Units (MMU) for complex SoCs.

### Key Terms
*   **PMP (Physical Memory Protection)**: The RISC-V equivalent of an MPU. It uses CSRs (Control and Status Registers) to define memory regions [arch/riscv/core/pmp.c:6-12]().
*   **Xtensa MPU**: Manages memory via foreground and background maps. Regions must be aligned to `XCHAL_MPU_ALIGN` [arch/xtensa/core/mpu/mpu_core.c:31-74]().
*   **Domain**: A collection of memory regions that a thread is permitted to access.
*   **User Mode**: A restricted execution mode where threads cannot access kernel memory or hardware directly [arch/riscv/core/isr.S:176-190]().

### RISC-V PMP Configuration
PMP entries are decoded into start and end addresses. The kernel maintains shadow copies of PMP registers to avoid expensive CSR reads [arch/riscv/core/pmp.c:14-27]().

| Register Type | Function | Implementation |
| :--- | :--- | :--- |
| `pmpcfgX` | Configuration (Read/Write/Execute/Lock) | [arch/riscv/core/pmp.c:157-219]() |
| `pmpaddrX` | Region Address | [arch/riscv/core/pmp.c:222-250]() |

**Sources:** [arch/riscv/core/pmp.c:8-114](), [arch/xtensa/core/mpu/mpu_core.c:42-74]().

## 4. Architecture Bring-up and Context Switching

Bringing up an architecture involves setting up the initial stack, global pointers, and exception vectors.

### Key Terms
*   **ISR Wrapper (`_isr_wrapper`)**: The common entry point for all hardware interrupts and exceptions. It performs context saving before calling C handlers [arch/riscv/core/isr.S:171-175]().
*   **ESF (Exception Stack Frame)**: A structure on the stack containing the saved register state of a thread at the time of an interrupt [arch/riscv/core/isr.S:59-76]().
*   **Global Pointer (`gp`)**: Used in RISC-V for relative addressing to reduce code size. In SMP, it may store the `_current` thread pointer [arch/riscv/Kconfig:33-57]().
*   **Switch Handle**: An opaque pointer returned by `z_get_next_switch_handle` that the architecture layer uses to restore thread context [kernel/include/ksched.h:73-93]().

### Context Switch Flow (RISC-V Example)
When an interrupt occurs, the `_isr_wrapper` manages the transition from user to kernel space and handles the context switch if the scheduler determines a new thread should run.

**Interrupt Entry and Switch Diagram**
```mermaid
sequenceDiagram
    participant HW as Hardware Trap
    participant WRAP as _isr_wrapper [arch/riscv/core/isr.S]
    participant SCHED as Scheduler [kernel/sched.c]
    participant THREAD as New Thread

    HW->>WRAP: Exception/IRQ Triggered
    WRAP->>WRAP: Save Caller-Saved Regs (ESF)
    WRAP->>SCHED: z_get_next_switch_handle()
    SCHED-->>WRAP: Returns Switch Handle
    WRAP->>THREAD: Restore Context & mret/sret
```
**Sources:** [arch/riscv/core/isr.S:144-216](), [kernel/include/ksched.h:86-98](), [arch/riscv/Kconfig:141-176]().

---

# Page: Glossary — Networking, Bluetooth, and Security

# Glossary — Networking, Bluetooth, and Security

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [boards/nxp/lpcxpresso55s69/Kconfig.defconfig](boards/nxp/lpcxpresso55s69/Kconfig.defconfig)
- [doc/services/connectivity/bluetooth/shell/audio/bap_broadcast_assistant.rst](doc/services/connectivity/bluetooth/shell/audio/bap_broadcast_assistant.rst)
- [doc/services/connectivity/bluetooth/shell/audio/cap.rst](doc/services/connectivity/bluetooth/shell/audio/cap.rst)
- [doc/services/connectivity/networking/api/http_server.rst](doc/services/connectivity/networking/api/http_server.rst)
- [doc/services/connectivity/networking/api/net_shell.rst](doc/services/connectivity/networking/api/net_shell.rst)
- [doc/services/connectivity/networking/api/wifi.rst](doc/services/connectivity/networking/api/wifi.rst)
- [include/zephyr/bluetooth/audio/bap.h](include/zephyr/bluetooth/audio/bap.h)
- [include/zephyr/bluetooth/audio/cap.h](include/zephyr/bluetooth/audio/cap.h)
- [include/zephyr/bluetooth/bluetooth.h](include/zephyr/bluetooth/bluetooth.h)
- [include/zephyr/bluetooth/classic/classic.h](include/zephyr/bluetooth/classic/classic.h)
- [include/zephyr/bluetooth/classic/hfp_ag.h](include/zephyr/bluetooth/classic/hfp_ag.h)
- [include/zephyr/bluetooth/classic/hfp_hf.h](include/zephyr/bluetooth/classic/hfp_hf.h)
- [include/zephyr/bluetooth/conn.h](include/zephyr/bluetooth/conn.h)
- [include/zephyr/bluetooth/cs.h](include/zephyr/bluetooth/cs.h)
- [include/zephyr/bluetooth/data.h](include/zephyr/bluetooth/data.h)
- [include/zephyr/bluetooth/gap.h](include/zephyr/bluetooth/gap.h)
- [include/zephyr/bluetooth/hci.h](include/zephyr/bluetooth/hci.h)
- [include/zephyr/bluetooth/hci_types.h](include/zephyr/bluetooth/hci_types.h)
- [include/zephyr/bluetooth/hci_vs.h](include/zephyr/bluetooth/hci_vs.h)
- [include/zephyr/bluetooth/iso.h](include/zephyr/bluetooth/iso.h)
- [include/zephyr/drivers/entropy.h](include/zephyr/drivers/entropy.h)
- [include/zephyr/net/dhcpv4_server.h](include/zephyr/net/dhcpv4_server.h)
- [include/zephyr/net/http/server.h](include/zephyr/net/http/server.h)
- [include/zephyr/net/http/service.h](include/zephyr/net/http/service.h)
- [include/zephyr/net/icmp.h](include/zephyr/net/icmp.h)
- [include/zephyr/net/igmp.h](include/zephyr/net/igmp.h)
- [include/zephyr/net/ipv4_nat.h](include/zephyr/net/ipv4_nat.h)
- [include/zephyr/net/mld.h](include/zephyr/net/mld.h)
- [include/zephyr/net/net_if.h](include/zephyr/net/net_if.h)
- [include/zephyr/net/net_pkt.h](include/zephyr/net/net_pkt.h)
- [include/zephyr/net/net_stats.h](include/zephyr/net/net_stats.h)
- [include/zephyr/net/quic.h](include/zephyr/net/quic.h)
- [include/zephyr/net/wifi.h](include/zephyr/net/wifi.h)
- [include/zephyr/net/wifi_mgmt.h](include/zephyr/net/wifi_mgmt.h)
- [lib/uuid/CMakeLists.txt](lib/uuid/CMakeLists.txt)
- [modules/hal_nordic/nrf_802154/radio/platform/nrf_802154_random_zephyr.c](modules/hal_nordic/nrf_802154/radio/platform/nrf_802154_random_zephyr.c)
- [modules/hostap/CMakeLists.txt](modules/hostap/CMakeLists.txt)
- [modules/hostap/Kconfig](modules/hostap/Kconfig)
- [modules/hostap/src/hapd_api.c](modules/hostap/src/hapd_api.c)
- [modules/hostap/src/supp_api.c](modules/hostap/src/supp_api.c)
- [modules/hostap/src/supp_api.h](modules/hostap/src/supp_api.h)
- [modules/hostap/src/supp_events.c](modules/hostap/src/supp_events.c)
- [modules/hostap/src/supp_main.c](modules/hostap/src/supp_main.c)
- [modules/hostap/src/supp_main.h](modules/hostap/src/supp_main.h)
- [modules/mbedtls/CMakeLists.txt](modules/mbedtls/CMakeLists.txt)
- [modules/mbedtls/Kconfig](modules/mbedtls/Kconfig)
- [modules/mbedtls/Kconfig.ciphersuites](modules/mbedtls/Kconfig.ciphersuites)
- [modules/mbedtls/Kconfig.deprecated](modules/mbedtls/Kconfig.deprecated)
- [modules/mbedtls/Kconfig.mbedtls](modules/mbedtls/Kconfig.mbedtls)
- [modules/mbedtls/Kconfig.tf-psa-crypto](modules/mbedtls/Kconfig.tf-psa-crypto)
- [modules/mbedtls/configs/config-mbedtls.h](modules/mbedtls/configs/config-mbedtls.h)
- [modules/mbedtls/configs/config-tf-psa-crypto.h](modules/mbedtls/configs/config-tf-psa-crypto.h)
- [modules/mbedtls/legacy_support.cmake](modules/mbedtls/legacy_support.cmake)
- [modules/mbedtls/zephyr_entropy.c](modules/mbedtls/zephyr_entropy.c)
- [modules/mbedtls/zephyr_init.c](modules/mbedtls/zephyr_init.c)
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
- [samples/bluetooth/hap_ha/binaural.conf](samples/bluetooth/hap_ha/binaural.conf)
- [samples/bluetooth/tmap_peripheral/duo.conf](samples/bluetooth/tmap_peripheral/duo.conf)
- [samples/boards/st/power_mgmt/suspend_to_ram/src/main.c](samples/boards/st/power_mgmt/suspend_to_ram/src/main.c)
- [samples/net/cloud/aws_iot_mqtt/prj.conf](samples/net/cloud/aws_iot_mqtt/prj.conf)
- [samples/net/cloud/mqtt_azure/prj.conf](samples/net/cloud/mqtt_azure/prj.conf)
- [samples/net/lwm2m_client/overlay-dtls-cert.conf](samples/net/lwm2m_client/overlay-dtls-cert.conf)
- [samples/net/lwm2m_client/overlay-tickless.conf](samples/net/lwm2m_client/overlay-tickless.conf)
- [samples/net/mcp/mcp_server_hello_world/prj.conf](samples/net/mcp/mcp_server_hello_world/prj.conf)
- [samples/net/mqtt_publisher/src/main.c](samples/net/mqtt_publisher/src/main.c)
- [samples/net/mqtt_publisher/src/test_certs.h](samples/net/mqtt_publisher/src/test_certs.h)
- [samples/net/secure_mqtt_sensor_actuator/prj.conf](samples/net/secure_mqtt_sensor_actuator/prj.conf)
- [samples/net/sockets/big_http_download/overlay-tls.conf](samples/net/sockets/big_http_download/overlay-tls.conf)
- [samples/net/sockets/http_server/overlay-dhcpv4.conf](samples/net/sockets/http_server/overlay-dhcpv4.conf)
- [samples/net/sockets/http_server/prj.conf](samples/net/sockets/http_server/prj.conf)
- [samples/net/ssh/prj.conf](samples/net/ssh/prj.conf)
- [samples/subsys/mgmt/hawkbit/overlay-tls.conf](samples/subsys/mgmt/hawkbit/overlay-tls.conf)
- [samples/subsys/mgmt/mcumgr/smp_svr/udp-dtls.conf](samples/subsys/mgmt/mcumgr/smp_svr/udp-dtls.conf)
- [samples/tfm_integration/psa_crypto/prj.conf](samples/tfm_integration/psa_crypto/prj.conf)
- [soc/st/stm32/stm32wbax/hci_if/linklayer_plat_adapt.c](soc/st/stm32/stm32wbax/hci_if/linklayer_plat_adapt.c)
- [soc/st/stm32/stm32wbax/hci_if/sys_wireless_plat.c](soc/st/stm32/stm32wbax/hci_if/sys_wireless_plat.c)
- [subsys/bluetooth/audio/Kconfig.cap](subsys/bluetooth/audio/Kconfig.cap)
- [subsys/bluetooth/audio/Kconfig.csip](subsys/bluetooth/audio/Kconfig.csip)
- [subsys/bluetooth/audio/aics_client.c](subsys/bluetooth/audio/aics_client.c)
- [subsys/bluetooth/audio/ascs.c](subsys/bluetooth/audio/ascs.c)
- [subsys/bluetooth/audio/ascs_internal.h](subsys/bluetooth/audio/ascs_internal.h)
- [subsys/bluetooth/audio/audio.c](subsys/bluetooth/audio/audio.c)
- [subsys/bluetooth/audio/bap_broadcast_assistant.c](subsys/bluetooth/audio/bap_broadcast_assistant.c)
- [subsys/bluetooth/audio/bap_broadcast_sink.c](subsys/bluetooth/audio/bap_broadcast_sink.c)
- [subsys/bluetooth/audio/bap_broadcast_source.c](subsys/bluetooth/audio/bap_broadcast_source.c)
- [subsys/bluetooth/audio/bap_endpoint.h](subsys/bluetooth/audio/bap_endpoint.h)
- [subsys/bluetooth/audio/bap_stream.c](subsys/bluetooth/audio/bap_stream.c)
- [subsys/bluetooth/audio/bap_stream.h](subsys/bluetooth/audio/bap_stream.h)
- [subsys/bluetooth/audio/bap_unicast_client.c](subsys/bluetooth/audio/bap_unicast_client.c)
- [subsys/bluetooth/audio/bap_unicast_client_internal.h](subsys/bluetooth/audio/bap_unicast_client_internal.h)
- [subsys/bluetooth/audio/bap_unicast_server.c](subsys/bluetooth/audio/bap_unicast_server.c)
- [subsys/bluetooth/audio/cap_commander.c](subsys/bluetooth/audio/cap_commander.c)
- [subsys/bluetooth/audio/cap_common.c](subsys/bluetooth/audio/cap_common.c)
- [subsys/bluetooth/audio/cap_handover.c](subsys/bluetooth/audio/cap_handover.c)
- [subsys/bluetooth/audio/cap_initiator.c](subsys/bluetooth/audio/cap_initiator.c)
- [subsys/bluetooth/audio/cap_internal.h](subsys/bluetooth/audio/cap_internal.h)
- [subsys/bluetooth/audio/ccp_call_control_client.c](subsys/bluetooth/audio/ccp_call_control_client.c)
- [subsys/bluetooth/audio/csip_set_coordinator.c](subsys/bluetooth/audio/csip_set_coordinator.c)
- [subsys/bluetooth/audio/csip_set_member.c](subsys/bluetooth/audio/csip_set_member.c)
- [subsys/bluetooth/audio/has.c](subsys/bluetooth/audio/has.c)
- [subsys/bluetooth/audio/mcc.c](subsys/bluetooth/audio/mcc.c)
- [subsys/bluetooth/audio/micp_mic_ctlr.c](subsys/bluetooth/audio/micp_mic_ctlr.c)
- [subsys/bluetooth/audio/pacs.c](subsys/bluetooth/audio/pacs.c)
- [subsys/bluetooth/audio/shell/audio.h](subsys/bluetooth/audio/shell/audio.h)
- [subsys/bluetooth/audio/shell/bap.c](subsys/bluetooth/audio/shell/bap.c)
- [subsys/bluetooth/audio/shell/bap_broadcast_assistant.c](subsys/bluetooth/audio/shell/bap_broadcast_assistant.c)
- [subsys/bluetooth/audio/shell/bap_scan_delegator.c](subsys/bluetooth/audio/shell/bap_scan_delegator.c)
- [subsys/bluetooth/audio/shell/bap_usb.c](subsys/bluetooth/audio/shell/bap_usb.c)
- [subsys/bluetooth/audio/shell/cap_acceptor.c](subsys/bluetooth/audio/shell/cap_acceptor.c)
- [subsys/bluetooth/audio/shell/cap_commander.c](subsys/bluetooth/audio/shell/cap_commander.c)
- [subsys/bluetooth/audio/shell/cap_handover.c](subsys/bluetooth/audio/shell/cap_handover.c)
- [subsys/bluetooth/audio/shell/cap_initiator.c](subsys/bluetooth/audio/shell/cap_initiator.c)
- [subsys/bluetooth/audio/shell/csip_set_coordinator.c](subsys/bluetooth/audio/shell/csip_set_coordinator.c)
- [subsys/bluetooth/audio/shell/csip_set_member.c](subsys/bluetooth/audio/shell/csip_set_member.c)
- [subsys/bluetooth/audio/shell/gmap.c](subsys/bluetooth/audio/shell/gmap.c)
- [subsys/bluetooth/audio/shell/mcc.c](subsys/bluetooth/audio/shell/mcc.c)
- [subsys/bluetooth/audio/shell/pbp.c](subsys/bluetooth/audio/shell/pbp.c)
- [subsys/bluetooth/audio/shell/tbs_client.c](subsys/bluetooth/audio/shell/tbs_client.c)
- [subsys/bluetooth/audio/vcp_vol_ctlr.c](subsys/bluetooth/audio/vcp_vol_ctlr.c)
- [subsys/bluetooth/audio/vocs_client.c](subsys/bluetooth/audio/vocs_client.c)
- [subsys/bluetooth/controller/ll_sw/openisa/lll/lll.c](subsys/bluetooth/controller/ll_sw/openisa/lll/lll.c)
- [subsys/bluetooth/crypto/CMakeLists.txt](subsys/bluetooth/crypto/CMakeLists.txt)
- [subsys/bluetooth/host/adv.c](subsys/bluetooth/host/adv.c)
- [subsys/bluetooth/host/att.c](subsys/bluetooth/host/att.c)
- [subsys/bluetooth/host/classic/br.c](subsys/bluetooth/host/classic/br.c)
- [subsys/bluetooth/host/classic/br.h](subsys/bluetooth/host/classic/br.h)
- [subsys/bluetooth/host/classic/conn_br.c](subsys/bluetooth/host/classic/conn_br.c)
- [subsys/bluetooth/host/classic/shell/bredr.c](subsys/bluetooth/host/classic/shell/bredr.c)
- [subsys/bluetooth/host/classic/shell/bredr.h](subsys/bluetooth/host/classic/shell/bredr.h)
- [subsys/bluetooth/host/conn.c](subsys/bluetooth/host/conn.c)
- [subsys/bluetooth/host/conn_internal.h](subsys/bluetooth/host/conn_internal.h)
- [subsys/bluetooth/host/cs.c](subsys/bluetooth/host/cs.c)
- [subsys/bluetooth/host/hci_core.c](subsys/bluetooth/host/hci_core.c)
- [subsys/bluetooth/host/hci_core.h](subsys/bluetooth/host/hci_core.h)
- [subsys/bluetooth/host/hci_raw.c](subsys/bluetooth/host/hci_raw.c)
- [subsys/bluetooth/host/hci_raw_internal.h](subsys/bluetooth/host/hci_raw_internal.h)
- [subsys/bluetooth/host/id.c](subsys/bluetooth/host/id.c)
- [subsys/bluetooth/host/iso.c](subsys/bluetooth/host/iso.c)
- [subsys/bluetooth/host/keys.c](subsys/bluetooth/host/keys.c)
- [subsys/bluetooth/host/shell/bt.c](subsys/bluetooth/host/shell/bt.c)
- [subsys/bluetooth/host/shell/bt.h](subsys/bluetooth/host/shell/bt.h)
- [subsys/bluetooth/host/shell/l2cap.c](subsys/bluetooth/host/shell/l2cap.c)
- [subsys/bluetooth/host/smp.c](subsys/bluetooth/host/smp.c)
- [subsys/bluetooth/mesh/CMakeLists.txt](subsys/bluetooth/mesh/CMakeLists.txt)
- [subsys/net/ip/6lo.c](subsys/net/ip/6lo.c)
- [subsys/net/ip/CMakeLists.txt](subsys/net/ip/CMakeLists.txt)
- [subsys/net/ip/Kconfig](subsys/net/ip/Kconfig)
- [subsys/net/ip/Kconfig.ipv4](subsys/net/ip/Kconfig.ipv4)
- [subsys/net/ip/Kconfig.ipv6](subsys/net/ip/Kconfig.ipv6)
- [subsys/net/ip/Kconfig.stats](subsys/net/ip/Kconfig.stats)
- [subsys/net/ip/connection.c](subsys/net/ip/connection.c)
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
- [subsys/net/ip/net_stats.c](subsys/net/ip/net_stats.c)
- [subsys/net/ip/net_stats.h](subsys/net/ip/net_stats.h)
- [subsys/net/ip/route.c](subsys/net/ip/route.c)
- [subsys/net/ip/route_ipv4.c](subsys/net/ip/route_ipv4.c)
- [subsys/net/ip/route_ipv4.h](subsys/net/ip/route_ipv4.h)
- [subsys/net/ip/route_ipv6.c](subsys/net/ip/route_ipv6.c)
- [subsys/net/ip/route_ipv6.h](subsys/net/ip/route_ipv6.h)
- [subsys/net/ip/tcp.c](subsys/net/ip/tcp.c)
- [subsys/net/ip/udp.c](subsys/net/ip/udp.c)
- [subsys/net/l2/ieee802154/ieee802154_6lo_fragment.c](subsys/net/l2/ieee802154/ieee802154_6lo_fragment.c)
- [subsys/net/l2/virtual/ipip/ipip.c](subsys/net/l2/virtual/ipip/ipip.c)
- [subsys/net/l2/wifi/CMakeLists.txt](subsys/net/l2/wifi/CMakeLists.txt)
- [subsys/net/l2/wifi/Kconfig](subsys/net/l2/wifi/Kconfig)
- [subsys/net/l2/wifi/wifi_certs.c](subsys/net/l2/wifi/wifi_certs.c)
- [subsys/net/l2/wifi/wifi_mgmt.c](subsys/net/l2/wifi/wifi_mgmt.c)
- [subsys/net/l2/wifi/wifi_shell.c](subsys/net/l2/wifi/wifi_shell.c)
- [subsys/net/lib/dhcpv4/Kconfig](subsys/net/lib/dhcpv4/Kconfig)
- [subsys/net/lib/dhcpv4/dhcpv4_internal.h](subsys/net/lib/dhcpv4/dhcpv4_internal.h)
- [subsys/net/lib/dhcpv4/dhcpv4_server.c](subsys/net/lib/dhcpv4/dhcpv4_server.c)
- [subsys/net/lib/dns/mdns_responder.c](subsys/net/lib/dns/mdns_responder.c)
- [subsys/net/lib/http/CMakeLists.txt](subsys/net/lib/http/CMakeLists.txt)
- [subsys/net/lib/http/Kconfig](subsys/net/lib/http/Kconfig)
- [subsys/net/lib/http/headers/server_internal.h](subsys/net/lib/http/headers/server_internal.h)
- [subsys/net/lib/http/http_server_core.c](subsys/net/lib/http/http_server_core.c)
- [subsys/net/lib/http/http_server_http1.c](subsys/net/lib/http/http_server_http1.c)
- [subsys/net/lib/http/http_server_http2.c](subsys/net/lib/http/http_server_http2.c)
- [subsys/net/lib/http/http_server_http3.c](subsys/net/lib/http/http_server_http3.c)
- [subsys/net/lib/http/http_server_ws.c](subsys/net/lib/http/http_server_ws.c)
- [subsys/net/lib/quic/CMakeLists.txt](subsys/net/lib/quic/CMakeLists.txt)
- [subsys/net/lib/quic/Kconfig](subsys/net/lib/quic/Kconfig)
- [subsys/net/lib/quic/quic.c](subsys/net/lib/quic/quic.c)
- [subsys/net/lib/quic/quic_internal.h](subsys/net/lib/quic/quic_internal.h)
- [subsys/net/lib/quic/quic_packet.c](subsys/net/lib/quic/quic_packet.c)
- [subsys/net/lib/quic/quic_socket.c](subsys/net/lib/quic/quic_socket.c)
- [subsys/net/lib/quic/quic_stats.h](subsys/net/lib/quic/quic_stats.h)
- [subsys/net/lib/quic/quic_tls.c](subsys/net/lib/quic/quic_tls.c)
- [subsys/net/lib/wifi_credentials/CMakeLists.txt](subsys/net/lib/wifi_credentials/CMakeLists.txt)
- [subsys/net/lib/wifi_credentials/Kconfig](subsys/net/lib/wifi_credentials/Kconfig)
- [subsys/net/lib/wifi_credentials/wifi_credentials.c](subsys/net/lib/wifi_credentials/wifi_credentials.c)
- [subsys/net/lib/wifi_credentials/wifi_credentials_shell.c](subsys/net/lib/wifi_credentials/wifi_credentials_shell.c)
- [subsys/net/lib/zperf/zperf_shell.c](subsys/net/lib/zperf/zperf_shell.c)
- [subsys/portability/posix/c_lib_ext/getentropy.c](subsys/portability/posix/c_lib_ext/getentropy.c)
- [subsys/random/random_entropy_device.c](subsys/random/random_entropy_device.c)
- [subsys/secure_storage/CMakeLists.txt](subsys/secure_storage/CMakeLists.txt)
- [subsys/secure_storage/include/internal/zephyr/secure_storage/its/common.h](subsys/secure_storage/include/internal/zephyr/secure_storage/its/common.h)
- [subsys/secure_storage/include/psa/internal_trusted_storage.h](subsys/secure_storage/include/psa/internal_trusted_storage.h)
- [subsys/secure_storage/src/its/transform/aead.c](subsys/secure_storage/src/its/transform/aead.c)
- [tests/bluetooth/audio/bap_broadcast_source/src/main.c](tests/bluetooth/audio/bap_broadcast_source/src/main.c)
- [tests/bluetooth/audio/cap_commander/uut/bap_broadcast_assistant.c](tests/bluetooth/audio/cap_commander/uut/bap_broadcast_assistant.c)
- [tests/bluetooth/host/crypto/CMakeLists.txt](tests/bluetooth/host/crypto/CMakeLists.txt)
- [tests/bluetooth/host/id/bt_br_oob_get_local/src/main.c](tests/bluetooth/host/id/bt_br_oob_get_local/src/main.c)
- [tests/bluetooth/host/id/bt_id_create/src/test_suite_invalid_inputs.c](tests/bluetooth/host/id/bt_id_create/src/test_suite_invalid_inputs.c)
- [tests/bluetooth/host/id/bt_id_init/src/test_suite_setup_static_random_identity.c](tests/bluetooth/host/id/bt_id_init/src/test_suite_setup_static_random_identity.c)
- [tests/bluetooth/host/id/bt_id_set_adv_own_addr/src/main.c](tests/bluetooth/host/id/bt_id_set_adv_own_addr/src/main.c)
- [tests/bluetooth/host/id/bt_id_set_adv_private_addr/src/main.c](tests/bluetooth/host/id/bt_id_set_adv_private_addr/src/main.c)
- [tests/bluetooth/host/id/bt_id_set_adv_private_addr/src/test_suite_invalid_cases.c](tests/bluetooth/host/id/bt_id_set_adv_private_addr/src/test_suite_invalid_cases.c)
- [tests/bluetooth/host/id/bt_id_set_adv_random_addr/src/main.c](tests/bluetooth/host/id/bt_id_set_adv_random_addr/src/main.c)
- [tests/bluetooth/host/id/bt_id_set_adv_random_addr/src/test_suite_invalid_cases.c](tests/bluetooth/host/id/bt_id_set_adv_random_addr/src/test_suite_invalid_cases.c)
- [tests/bluetooth/host/id/bt_id_set_create_conn_own_addr/src/main.c](tests/bluetooth/host/id/bt_id_set_create_conn_own_addr/src/main.c)
- [tests/bluetooth/mesh/brg/CMakeLists.txt](tests/bluetooth/mesh/brg/CMakeLists.txt)
- [tests/bluetooth/mesh/delayable_msg/CMakeLists.txt](tests/bluetooth/mesh/delayable_msg/CMakeLists.txt)
- [tests/bluetooth/mesh/net/CMakeLists.txt](tests/bluetooth/mesh/net/CMakeLists.txt)
- [tests/bluetooth/mesh/rpl/CMakeLists.txt](tests/bluetooth/mesh/rpl/CMakeLists.txt)
- [tests/bluetooth/shell/audio.conf](tests/bluetooth/shell/audio.conf)
- [tests/bluetooth/tester/overlay-le-audio.conf](tests/bluetooth/tester/overlay-le-audio.conf)
- [tests/boards/espressif/wifi/src/main.c](tests/boards/espressif/wifi/src/main.c)
- [tests/boards/nrf/nrf70/ent_security/testcase.yaml](tests/boards/nrf/nrf70/ent_security/testcase.yaml)
- [tests/bsim/bluetooth/audio/prj.conf](tests/bsim/bluetooth/audio/prj.conf)
- [tests/bsim/bluetooth/audio/test_scripts/cap_broadcast_reception_error.sh](tests/bsim/bluetooth/audio/test_scripts/cap_broadcast_reception_error.sh)
- [tests/bsim/bluetooth/audio/test_scripts/cap_commander_cancel.sh](tests/bsim/bluetooth/audio/test_scripts/cap_commander_cancel.sh)
- [tests/bsim/bluetooth/host/iso/bis/CMakeLists.txt](tests/bsim/bluetooth/host/iso/bis/CMakeLists.txt)
- [tests/bsim/bluetooth/host/iso/bis/src/bis_broadcaster.c](tests/bsim/bluetooth/host/iso/bis/src/bis_broadcaster.c)
- [tests/bsim/bluetooth/host/iso/bis/src/bis_receiver.c](tests/bsim/bluetooth/host/iso/bis/src/bis_receiver.c)
- [tests/bsim/bluetooth/host/iso/bis/src/common.h](tests/bsim/bluetooth/host/iso/bis/src/common.h)
- [tests/bsim/bluetooth/host/iso/cis/CMakeLists.txt](tests/bsim/bluetooth/host/iso/cis/CMakeLists.txt)
- [tests/bsim/bluetooth/host/iso/cis/src/cis_central.c](tests/bsim/bluetooth/host/iso/cis/src/cis_central.c)
- [tests/bsim/bluetooth/host/iso/cis/src/cis_peripheral.c](tests/bsim/bluetooth/host/iso/cis/src/cis_peripheral.c)
- [tests/bsim/bluetooth/host/iso/common/iso_tx.c](tests/bsim/bluetooth/host/iso/common/iso_tx.c)
- [tests/bsim/bluetooth/host/iso/common/iso_tx.h](tests/bsim/bluetooth/host/iso/common/iso_tx.h)
- [tests/crypto/crypto_hash/prj_mtls_shim.conf](tests/crypto/crypto_hash/prj_mtls_shim.conf)
- [tests/net/checksum_offload/src/main.c](tests/net/checksum_offload/src/main.c)
- [tests/net/iface/src/main.c](tests/net/iface/src/main.c)
- [tests/net/igmp/src/main.c](tests/net/igmp/src/main.c)
- [tests/net/ipv6/prj.conf](tests/net/ipv6/prj.conf)
- [tests/net/ipv6/src/main.c](tests/net/ipv6/src/main.c)
- [tests/net/ipv6_fragment/src/main.c](tests/net/ipv6_fragment/src/main.c)
- [tests/net/lib/http_server/core/prj.conf](tests/net/lib/http_server/core/prj.conf)
- [tests/net/lib/http_server/crime/prj.conf](tests/net/lib/http_server/crime/prj.conf)
- [tests/net/lib/http_server/h3/CMakeLists.txt](tests/net/lib/http_server/h3/CMakeLists.txt)
- [tests/net/lib/http_server/h3/prj.conf](tests/net/lib/http_server/h3/prj.conf)
- [tests/net/lib/http_server/h3/sections-rom.ld](tests/net/lib/http_server/h3/sections-rom.ld)
- [tests/net/lib/http_server/h3/src/main.c](tests/net/lib/http_server/h3/src/main.c)
- [tests/net/lib/http_server/h3/testcase.yaml](tests/net/lib/http_server/h3/testcase.yaml)
- [tests/net/lib/http_server/tls/prj.conf](tests/net/lib/http_server/tls/prj.conf)
- [tests/net/lib/lwm2m/interop/prj.conf](tests/net/lib/lwm2m/interop/prj.conf)
- [tests/net/lib/lwm2m/lwm2m_engine/CMakeLists.txt](tests/net/lib/lwm2m/lwm2m_engine/CMakeLists.txt)
- [tests/net/lib/quic/prj.conf](tests/net/lib/quic/prj.conf)
- [tests/net/lib/quic/src/main.c](tests/net/lib/quic/src/main.c)
- [tests/net/lib/quic/src/quic_helpers.c](tests/net/lib/quic/src/quic_helpers.c)
- [tests/net/lib/ssh/ssh_server/prj.conf](tests/net/lib/ssh/ssh_server/prj.conf)
- [tests/net/lib/wifi_credentials_backend_psa/CMakeLists.txt](tests/net/lib/wifi_credentials_backend_psa/CMakeLists.txt)
- [tests/net/mld/src/main.c](tests/net/mld/src/main.c)
- [tests/net/route/ipv4/CMakeLists.txt](tests/net/route/ipv4/CMakeLists.txt)
- [tests/net/route/ipv4/prj.conf](tests/net/route/ipv4/prj.conf)
- [tests/net/route/ipv4/src/main.c](tests/net/route/ipv4/src/main.c)
- [tests/net/route/ipv4/testcase.yaml](tests/net/route/ipv4/testcase.yaml)
- [tests/net/route/ipv6/CMakeLists.txt](tests/net/route/ipv6/CMakeLists.txt)
- [tests/net/route/ipv6/src/main.c](tests/net/route/ipv6/src/main.c)
- [tests/net/route/ipv6/testcase.yaml](tests/net/route/ipv6/testcase.yaml)
- [tests/net/route_mcast/prj.conf](tests/net/route_mcast/prj.conf)
- [tests/net/socket/tls/prj.conf](tests/net/socket/tls/prj.conf)
- [tests/net/socket/tls_configurations/prj.conf](tests/net/socket/tls_configurations/prj.conf)
- [tests/net/wifi/configs/testcase.yaml](tests/net/wifi/configs/testcase.yaml)

</details>



This page provides a technical glossary of terms and architectural concepts for the Zephyr networking stack, Bluetooth LE host/controller, and security subsystems (Mbed TLS/PSA Crypto). It details the implementation of core data structures, state machines, and the data flow between layers.

## Networking Stack (IP, QUIC, HTTP)

The Zephyr IP stack is a highly configurable, native implementation supporting IPv4, IPv6, and advanced transport protocols like QUIC.

### Core IP Entities

| Term | Code Entity | Description |
|:---|:---|:---|
| **net_if** | `struct net_if` | Represents a network interface (Ethernet, Wi-Fi, 802.15.4). It manages IP addresses, gateway settings, and L2 configuration [subsys/net/ip/net_if.c:26-26](). |
| **net_pkt** | `struct net_pkt` | The primary container for network data. It tracks packet metadata, priority, and references a chain of data fragments [subsys/net/ip/net_if.c:25-25](). |
| **L2 Layer** | `struct net_l2` | Layer 2 abstraction (e.g., Ethernet, Dummy). Handles hardware-specific framing and initialization [subsys/net/ip/net_if.c:207-213](). |

### QUIC Implementation
QUIC is implemented as a transport layer that integrates with Mbed TLS for encryption and provides a socket-like API for streams.

*   **QUIC Endpoint**: Managed via `struct quic_endpoint`, representing a local UDP socket bound to a specific port for QUIC traffic [subsys/net/lib/quic/quic.c:82-84]().
*   **QUIC Context**: Represented by `struct quic_context`. It maintains the state of a single connection, including Connection IDs (CID), flow control, and recovery metrics [subsys/net/lib/quic/quic.c:73-73]().
*   **Packet Number Spaces**: QUIC uses separate spaces (Initial, Handshake, Application) to prevent packet number overlap across encryption levels [subsys/net/lib/quic/quic_internal.h:121-124]().

**QUIC Data Flow and Recovery**
The recovery mechanism tracks sent packets to calculate RTT and detect loss.
```mermaid
graph TD
    subgraph "Packet Tracking"
        PKT["struct quic_sent_pkt_info"] -->|Stored in| RING["Recovery Ring Buffer"]
    end
    
    subgraph "Loss Detection"
        RING -->|Check| THRESH["QUIC_TIME_THRESHOLD (1.125x SRTT)"]
        THRESH -->|Lost| RETRANS["Retransmit Pending"]
    end
    
    subgraph "RTT Calculation"
        ACK["ACK Frame Received"] -->|Update| SRTT["smoothed_rtt"]
        SRTT -->|Initial Value| IRTT["QUIC_INITIAL_RTT_US (333ms)"]
    end

    RETRANS -->|Trigger| SEND["quic_stream_send()"]
```
*Sources: [subsys/net/lib/quic/quic_internal.h:93-107](), [subsys/net/lib/quic/quic_internal.h:121-156]()*

### HTTP Server (H1, H2, H3)
The HTTP server subsystem supports multiple versions concurrently using a service-based architecture.
*   **HTTP Service**: Defined by `struct http_service_desc`, containing the port, listening sockets, and security tags [subsys/net/lib/http/http_server_core.c:50-61]().
*   **ALPN (Application-Layer Protocol Negotiation)**: Used during TLS handshakes to select "h2" (HTTP/2), "http/1.1", or "h3" (HTTP/3) [subsys/net/lib/http/http_server_core.c:67-80]().

## Bluetooth Stack

Zephyr features a fully-featured Bluetooth Low Energy (BLE) and Basic Rate/Enhanced Data Rate (BR/EDR) host stack.

### Host and Controller Interaction
The Host communicates with the Controller via the Host Controller Interface (HCI).

*   **HCI Core**: The central dispatcher for HCI commands and events. It uses `struct bt_dev` to track the local device state [subsys/bluetooth/host/hci_core.c:126-135]().
*   **HCI Packets**: Defined by standard headers:
    *   `bt_hci_cmd_hdr`: Command packets [include/zephyr/bluetooth/hci_types.h:133-136]().
    *   `bt_hci_acl_hdr`: Asynchronous Connection-oriented Logical (ACL) data [include/zephyr/bluetooth/hci_types.h:84-87]().
    *   `bt_hci_iso_hdr`: Isochronous data for Audio [include/zephyr/bluetooth/hci_types.h:126-129]().

### Connection Management
Connections are abstracted as `struct bt_conn` objects, managed by a reference-counting system.

**Bluetooth Connection Lifecycle**
```mermaid
stateDiagram-v2
    [*] --> BT_CONN_DISCONNECTED
    BT_CONN_DISCONNECTED --> BT_CONN_CONNECTING : bt_conn_le_create()
    BT_CONN_CONNECTING --> BT_CONN_CONNECTED : HCI LE Connection Complete
    BT_CONN_CONNECTED --> BT_CONN_DISCONNECTING : bt_conn_disconnect()
    BT_CONN_DISCONNECTING --> BT_CONN_DISCONNECTED : HCI Disconnection Complete
```
*Sources: [subsys/bluetooth/host/conn.c:247-250](), [subsys/bluetooth/host/conn.c:102-110]()*

### Bluetooth Audio (BAP)
The Basic Audio Profile (BAP) uses Isochronous channels (CIS/BIS) for streaming.
*   **ASCS (Audio Stream Control Service)**: A GATT service used to configure and control Audio Streams [subsys/bluetooth/audio/ascs.c]().
*   **ISO Handles**: 12-bit identifiers used at the HCI layer to route isochronous data [include/zephyr/bluetooth/hci_types.h:95-95]().

## Security and Cryptography

Zephyr integrates Mbed TLS and the PSA (Platform Security Architecture) Crypto API for cryptographic operations.

### Mbed TLS and PSA Integration
Zephyr uses a shim layer to map Mbed TLS operations to PSA Crypto primitives where possible, allowing for hardware acceleration.

| Term | Kconfig Symbol | Description |
|:---|:---|:---|
| **PSA Crypto** | `CONFIG_TF_PSA_CRYPTO` | The primary API for key management and crypto operations [modules/mbedtls/Kconfig.tf-psa-crypto:4-6](). |
| **Mbed TLS Heap** | `CONFIG_MBEDTLS_HEAP_SIZE` | Dedicated memory pool for TLS handshakes and X.509 parsing [modules/mbedtls/Kconfig.tf-psa-crypto:130-133](). |
| **Cipher Layer** | `CONFIG_MBEDTLS_CIPHER` | Generic abstraction for symmetric encryption (AES, ChaCha20) [modules/mbedtls/Kconfig.tf-psa-crypto:153-154](). |

### TLS Handshake and Transcript
In QUIC and HTTP/3, the handshake transcript is hashed to ensure integrity.
*   **Transcript Hash**: Managed via `psa_hash_operation_t`. Every handshake message is appended to the transcript via `psa_hash_update` [subsys/net/lib/quic/quic_tls.c:238-242]().
*   **Certificate Verification**: Peer certificates are parsed from DER format and verified against a CA chain using `mbedtls_x509_crt_verify` [subsys/net/lib/quic/quic_tls.c:145-155]().

## Wi-Fi and Hostap Terminology

The Wi-Fi subsystem often leverages the `hostap` (WPA Supplicant) project for security and management.

*   **WPA Supplicant**: Acts as a network management backend (`WIFI_NM_WPA_SUPPLICANT`) for Station (STA) mode [modules/hostap/Kconfig:8-17]().
*   **Hostapd**: The backend for Access Point (AP) mode.
*   **ZVFS EventFD**: Used by hostap to manage asynchronous events and socket pairs between the supplicant and the Zephyr kernel [modules/hostap/Kconfig:31-37]().
*   **Legacy Crypto**: Support for WEP and TKIP is explicitly controlled via `CONFIG_WIFI_NM_WPA_SUPPLICANT_LEGACY_CRYPTO` to allow interoperability with older hardware while maintaining a secure default [modules/hostap/Kconfig:168-180]().

## System Mapping: Code Entities to Concepts

This diagram bridges natural language networking concepts to the specific C structures used in the Zephyr repository.

**Network Data Flow Mapping**
```mermaid
graph LR
    subgraph "Application Space"
        SOCKET["BSD Socket (fd)"]
    end

    subgraph "Transport/Network Space"
        TCP["struct tcp (tcp.c)"]
        QUIC["struct quic_context (quic.c)"]
        IP["net_if_tx (net_if.c)"]
    end

    subgraph "Buffer Management"
        PKT["struct net_pkt (net_pkt.h)"]
        BUF["net_buf (net_buf.h)"]
    end

    SOCKET -->|calls| QUIC
    SOCKET -->|calls| TCP
    QUIC -->|allocates| PKT
    TCP -->|allocates| PKT
    PKT -->|contains| BUF
    PKT -->|passed to| IP
```
*Sources: [subsys/net/ip/net_if.c:250-260](), [subsys/net/lib/quic/quic.c:73-77](), [include/zephyr/net/net_pkt.h]()*

**Bluetooth Identity Mapping**
```mermaid
graph TD
    subgraph "Host Concepts"
        ID["Identity (struct bt_dev.id)"]
        CONN["Connection (struct bt_conn)"]
    end

    subgraph "HCI/Controller Layer"
        HDL["Connection Handle (uint16_t)"]
        ADDR["HCI Address (bt_addr_le_t)"]
    end

    ID -->|Uses| ADDR
    CONN -->|Identified by| HDL
    HDL -->|Mapped in| ACL_CONNS["acl_conns[] (conn.c)"]
```
*Sources: [subsys/bluetooth/host/hci_core.c:126-135](), [subsys/bluetooth/host/conn.c:110-110](), [include/zephyr/bluetooth/hci_types.h:84-88]()*
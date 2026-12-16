<!-- source: DeepWiki mcp.deepwiki.com · repo zephyrproject-rtos/zephyr · page 12 Glossary · fetched 2026-11-19 -->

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


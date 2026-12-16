<!-- source: DeepWiki mcp.deepwiki.com · repo zephyrproject-rtos/zephyr · page 7 Networking Stack · fetched 2026-11-19 -->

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


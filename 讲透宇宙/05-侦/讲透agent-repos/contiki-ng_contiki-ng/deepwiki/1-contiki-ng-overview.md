<!-- source: DeepWiki mcp.deepwiki.com · repo contiki-ng/contiki-ng · page 1 Contiki-NG Overview · fetched 2026-11-19 -->

# Contiki-NG Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Makefile.include](Makefile.include)
- [arch/cpu/arm/Makefile.arm](arch/cpu/arm/Makefile.arm)
- [arch/cpu/arm/cortex-m/Makefile.cortex-m](arch/cpu/arm/cortex-m/Makefile.cortex-m)
- [arch/cpu/arm/cortex-m/cm3/Makefile.cm3](arch/cpu/arm/cortex-m/cm3/Makefile.cm3)
- [arch/cpu/arm/cortex-m/cm4/Makefile.cm4](arch/cpu/arm/cortex-m/cm4/Makefile.cm4)
- [arch/cpu/gecko/dev/efr32-radio.c](arch/cpu/gecko/dev/efr32-radio.c)
- [arch/cpu/msp430/Makefile.msp430](arch/cpu/msp430/Makefile.msp430)
- [arch/cpu/msp430/dev/uart-putchar.c](arch/cpu/msp430/dev/uart-putchar.c)
- [arch/cpu/native/Makefile.native](arch/cpu/native/Makefile.native)
- [arch/cpu/native/int-master.c](arch/cpu/native/int-master.c)
- [arch/cpu/native/rtimer-arch.c](arch/cpu/native/rtimer-arch.c)
- [arch/cpu/native/rtimer-arch.h](arch/cpu/native/rtimer-arch.h)
- [arch/dev/radio/cc1200/cc1200.c](arch/dev/radio/cc1200/cc1200.c)
- [arch/platform/cc2538dk/Makefile.cc2538dk](arch/platform/cc2538dk/Makefile.cc2538dk)
- [arch/platform/cooja/Makefile.cooja](arch/platform/cooja/Makefile.cooja)
- [arch/platform/cooja/sys/cooja-log.c](arch/platform/cooja/sys/cooja-log.c)
- [arch/platform/native/Makefile.native](arch/platform/native/Makefile.native)
- [arch/platform/native/clock.c](arch/platform/native/clock.c)
- [arch/platform/native/platform.c](arch/platform/native/platform.c)
- [arch/platform/sky/Makefile.common](arch/platform/sky/Makefile.common)
- [arch/platform/sky/Makefile.sky](arch/platform/sky/Makefile.sky)
- [arch/platform/z1/Makefile.common](arch/platform/z1/Makefile.common)
- [arch/platform/zoul/Makefile.zoul](arch/platform/zoul/Makefile.zoul)
- [examples/slip-radio/slip-radio.c](examples/slip-radio/slip-radio.c)
- [os/contiki-main.c](os/contiki-main.c)
- [os/net/ipv6/multicast/esmrf.c](os/net/ipv6/multicast/esmrf.c)
- [os/net/ipv6/multicast/roll-tm.c](os/net/ipv6/multicast/roll-tm.c)
- [os/net/ipv6/multicast/smrf.c](os/net/ipv6/multicast/smrf.c)
- [os/net/ipv6/sicslowpan.c](os/net/ipv6/sicslowpan.c)
- [os/net/ipv6/tcpip.c](os/net/ipv6/tcpip.c)
- [os/net/ipv6/uip-ds6-route.c](os/net/ipv6/uip-ds6-route.c)
- [os/net/ipv6/uip-ds6-route.h](os/net/ipv6/uip-ds6-route.h)
- [os/net/ipv6/uip-icmp6.c](os/net/ipv6/uip-icmp6.c)
- [os/net/ipv6/uip-nd6.c](os/net/ipv6/uip-nd6.c)
- [os/net/ipv6/uip.h](os/net/ipv6/uip.h)
- [os/net/ipv6/uip6.c](os/net/ipv6/uip6.c)
- [os/net/ipv6/uipbuf.c](os/net/ipv6/uipbuf.c)
- [os/net/ipv6/uipbuf.h](os/net/ipv6/uipbuf.h)
- [os/net/ipv6/uipopt.h](os/net/ipv6/uipopt.h)
- [os/net/mac/anti-replay.c](os/net/mac/anti-replay.c)
- [os/net/mac/anti-replay.h](os/net/mac/anti-replay.h)
- [os/net/mac/csma/csma-output.c](os/net/mac/csma/csma-output.c)
- [os/net/mac/csma/csma-security.c](os/net/mac/csma/csma-security.c)
- [os/net/mac/csma/csma-security.h](os/net/mac/csma/csma-security.h)
- [os/net/mac/csma/csma.c](os/net/mac/csma/csma.c)
- [os/net/mac/csma/csma.h](os/net/mac/csma/csma.h)
- [os/net/mac/framer/framer-802154.h](os/net/mac/framer/framer-802154.h)
- [os/net/mac/framer/nullframer.c](os/net/mac/framer/nullframer.c)
- [os/net/mac/llsec802154.h](os/net/mac/llsec802154.h)
- [os/net/mac/tsch/tsch-adaptive-timesync.h](os/net/mac/tsch/tsch-adaptive-timesync.h)
- [os/net/mac/tsch/tsch-conf.h](os/net/mac/tsch/tsch-conf.h)
- [os/net/mac/tsch/tsch-const.h](os/net/mac/tsch/tsch-const.h)
- [os/net/mac/tsch/tsch-log.c](os/net/mac/tsch/tsch-log.c)
- [os/net/mac/tsch/tsch-log.h](os/net/mac/tsch/tsch-log.h)
- [os/net/mac/tsch/tsch-packet.c](os/net/mac/tsch/tsch-packet.c)
- [os/net/mac/tsch/tsch-packet.h](os/net/mac/tsch/tsch-packet.h)
- [os/net/mac/tsch/tsch-queue.c](os/net/mac/tsch/tsch-queue.c)
- [os/net/mac/tsch/tsch-queue.h](os/net/mac/tsch/tsch-queue.h)
- [os/net/mac/tsch/tsch-rpl.c](os/net/mac/tsch/tsch-rpl.c)
- [os/net/mac/tsch/tsch-rpl.h](os/net/mac/tsch/tsch-rpl.h)
- [os/net/mac/tsch/tsch-schedule.c](os/net/mac/tsch/tsch-schedule.c)
- [os/net/mac/tsch/tsch-schedule.h](os/net/mac/tsch/tsch-schedule.h)
- [os/net/mac/tsch/tsch-security.c](os/net/mac/tsch/tsch-security.c)
- [os/net/mac/tsch/tsch-security.h](os/net/mac/tsch/tsch-security.h)
- [os/net/mac/tsch/tsch-slot-operation.c](os/net/mac/tsch/tsch-slot-operation.c)
- [os/net/mac/tsch/tsch-slot-operation.h](os/net/mac/tsch/tsch-slot-operation.h)
- [os/net/mac/tsch/tsch-types.h](os/net/mac/tsch/tsch-types.h)
- [os/net/mac/tsch/tsch.c](os/net/mac/tsch/tsch.c)
- [os/net/mac/tsch/tsch.h](os/net/mac/tsch/tsch.h)
- [os/net/netstack.h](os/net/netstack.h)
- [os/net/routing/nullrouting/nullrouting.c](os/net/routing/nullrouting/nullrouting.c)
- [os/net/routing/routing.h](os/net/routing/routing.h)
- [os/net/routing/rpl-classic/rpl-dag-root.c](os/net/routing/rpl-classic/rpl-dag-root.c)
- [os/net/routing/rpl-classic/rpl-dag-root.h](os/net/routing/rpl-classic/rpl-dag-root.h)
- [os/net/routing/rpl-classic/rpl-dag.c](os/net/routing/rpl-classic/rpl-dag.c)
- [os/net/routing/rpl-classic/rpl-ext-header.c](os/net/routing/rpl-classic/rpl-ext-header.c)
- [os/net/routing/rpl-classic/rpl-icmp6.c](os/net/routing/rpl-classic/rpl-icmp6.c)
- [os/net/routing/rpl-classic/rpl-mrhof.c](os/net/routing/rpl-classic/rpl-mrhof.c)
- [os/net/routing/rpl-classic/rpl-nbr-policy.c](os/net/routing/rpl-classic/rpl-nbr-policy.c)
- [os/net/routing/rpl-classic/rpl-of0.c](os/net/routing/rpl-classic/rpl-of0.c)
- [os/net/routing/rpl-classic/rpl-private.h](os/net/routing/rpl-classic/rpl-private.h)
- [os/net/routing/rpl-classic/rpl-timers.c](os/net/routing/rpl-classic/rpl-timers.c)
- [os/net/routing/rpl-classic/rpl.c](os/net/routing/rpl-classic/rpl.c)
- [os/net/routing/rpl-classic/rpl.h](os/net/routing/rpl-classic/rpl.h)
- [os/net/routing/rpl-lite/rpl-ext-header.c](os/net/routing/rpl-lite/rpl-ext-header.c)
- [os/net/routing/rpl-lite/rpl-ext-header.h](os/net/routing/rpl-lite/rpl-ext-header.h)
- [os/net/routing/rpl-lite/rpl-icmp6.c](os/net/routing/rpl-lite/rpl-icmp6.c)
- [os/net/routing/rpl-lite/rpl-mrhof.c](os/net/routing/rpl-lite/rpl-mrhof.c)
- [os/net/routing/rpl-lite/rpl.c](os/net/routing/rpl-lite/rpl.c)
- [os/services/ip64/ip64-slip-interface.c](os/services/ip64/ip64-slip-interface.c)
- [os/services/orchestra/orchestra-conf.h](os/services/orchestra/orchestra-conf.h)
- [os/services/orchestra/orchestra-rule-default-common.c](os/services/orchestra/orchestra-rule-default-common.c)
- [os/services/orchestra/orchestra-rule-eb-per-time-source.c](os/services/orchestra/orchestra-rule-eb-per-time-source.c)
- [os/services/orchestra/orchestra-rule-special-for-root.c](os/services/orchestra/orchestra-rule-special-for-root.c)
- [os/services/orchestra/orchestra-rule-unicast-link-based.c](os/services/orchestra/orchestra-rule-unicast-link-based.c)
- [os/services/orchestra/orchestra-rule-unicast-per-neighbor-rpl-ns.c](os/services/orchestra/orchestra-rule-unicast-per-neighbor-rpl-ns.c)
- [os/services/orchestra/orchestra-rule-unicast-per-neighbor-rpl-storing.c](os/services/orchestra/orchestra-rule-unicast-per-neighbor-rpl-storing.c)
- [os/services/orchestra/orchestra.c](os/services/orchestra/orchestra.c)
- [os/services/orchestra/orchestra.h](os/services/orchestra/orchestra.h)
- [os/services/rpl-border-router/embedded/slip-bridge.c](os/services/rpl-border-router/embedded/slip-bridge.c)
- [os/services/rpl-border-router/native/border-router-mac.c](os/services/rpl-border-router/native/border-router-mac.c)
- [os/sys/platform.h](os/sys/platform.h)
- [tests/13-ieee802154/js/02-tsch-flush-nbr-queue.js](tests/13-ieee802154/js/02-tsch-flush-nbr-queue.js)
- [tools/viewconf/viewconf.c](tools/viewconf/viewconf.c)

</details>



## Purpose and Scope

This document provides a high-level introduction to Contiki-NG's architecture, explaining its major subsystems and how they interact. It covers the operating system core, network stack, platform abstraction, and build infrastructure. For detailed information on specific subsystems:
- Build system mechanics: see [Build System](#2)
- Network stack implementation: see [Network Stack](#3)
- Platform-specific details: see [Platform Support](#5)
- Application-layer protocols: see [Application Layer](#4)

## What is Contiki-NG

Contiki-NG is an open-source operating system for resource-constrained IoT devices, supporting networked embedded systems with full IPv6 connectivity. It is designed for:

- **Low-power wireless networks** using IEEE 802.15.4 radios
- **IPv6 networking** with 6LoWPAN header compression and fragmentation
- **Multiple hardware platforms** ranging from simulation environments to ARM Cortex-M and MSP430 microcontrollers
- **Standards compliance** including TSCH (Time-Slotted Channel Hopping), RPL (Routing Protocol for Low-Power and Lossy Networks), CoAP, and MQTT

The system follows a modular, event-driven architecture where components can be selected at compile-time via Makefile variables.

**Sources:** [Makefile.include:1-749](), [os/contiki-main.c:1-326]()

## High-Level System Architecture

```mermaid
graph TB
    subgraph "Application Space"
        APP[Application<br/>autostart_processes]
        COAP[CoAP Engine<br/>coap_engine_init]
        MQTT[MQTT Client<br/>mqtt.c]
        SHELL[Serial Shell<br/>serial_shell_init]
    end
    
    subgraph "Core OS"
        MAIN[contiki_main<br/>contiki-main.c]
        PROCESS[Process Scheduler<br/>process_run]
        ETIMER[Event Timers<br/>etimer_process]
        RTIMER[Real-time Timers<br/>rtimer_arch]
    end
    
    subgraph "Network Stack - NETSTACK"
        TCPIP[tcpip_process<br/>TCP/IP Orchestrator]
        NETWORK[NETSTACK_NETWORK<br/>sicslowpan]
        ROUTING[NETSTACK_ROUTING<br/>RPL-Lite/Classic]
        MAC[NETSTACK_MAC<br/>TSCH/CSMA]
        RADIO[NETSTACK_RADIO<br/>Platform Driver]
    end
    
    subgraph "Platform Abstraction"
        PLAT_INIT[platform_init_stage_one/two/three]
        PLAT_CONF[contiki-conf.h<br/>Platform Configuration]
        DRIVERS[Hardware Drivers<br/>UART, Radio, LEDs]
    end
    
    subgraph "Build Infrastructure"
        MAKEFILE[Makefile.include<br/>Build Orchestration]
        TARGET_MK[Platform Makefile<br/>Makefile.TARGET]
        CPU_MK[CPU Makefile<br/>Makefile.CPU]
    end
    
    MAIN --> PLAT_INIT
    PLAT_INIT --> PROCESS
    PROCESS --> ETIMER
    MAIN --> TCPIP
    MAIN --> APP
    
    APP --> COAP
    APP --> MQTT
    APP --> SHELL
    
    TCPIP --> NETWORK
    NETWORK --> ROUTING
    ROUTING --> MAC
    MAC --> RADIO
    RADIO --> DRIVERS
    
    PLAT_INIT --> PLAT_CONF
    PLAT_CONF --> DRIVERS
    
    MAKEFILE --> TARGET_MK
    TARGET_MK --> CPU_MK
    MAKEFILE -.configures.-> NETWORK
    MAKEFILE -.configures.-> MAC
    MAKEFILE -.configures.-> ROUTING
```

This diagram shows the major subsystems and their relationships. The build system configures which implementations are compiled, the core OS manages scheduling, and the network stack provides layered communication services.

**Sources:** [os/contiki-main.c:183-321](), [Makefile.include:88-373](), [os/net/netstack.h:1-150]()

## Core Operating System Components

### Process System and Main Loop

The operating system core is built around a cooperative multitasking process scheduler. The entry point `main()` in [os/contiki-main.c:184-321]() orchestrates system initialization in three stages:

1. **Stage One** ([os/contiki-main.c:198]()): Early hardware initialization via `platform_init_stage_one()`
2. **Stage Two** ([os/contiki-main.c:213]()): Network stack initialization, radio driver setup
3. **Stage Three** ([os/contiki-main.c:266]()): Application-level services and autostart

After initialization, the system enters the main event loop at [os/contiki-main.c:309-317]():

```mermaid
graph LR
    A[process_run] --> B{Events pending?}
    B -->|Yes| C[Execute Process]
    C --> D[watchdog_periodic]
    D --> A
    B -->|No| E[platform_idle]
    E --> A
```

The `process_run()` function executes all pending process events, `watchdog_periodic()` services the watchdog timer, and `platform_idle()` enters low-power mode when no work remains.

**Sources:** [os/contiki-main.c:183-321](), [arch/platform/native/platform.c:277-320]()

### Platform Abstraction Layer

Platform-specific code must implement three initialization stages defined in [os/sys/platform.h:1-150]():

| Stage | Function | Purpose |
|-------|----------|---------|
| 1 | `platform_init_stage_one()` | GPIO, button HAL, LEDs, early hardware setup |
| 2 | `platform_init_stage_two()` | Link-layer address, serial line, peripherals |
| 3 | `platform_init_stage_three()` | IPv6 address configuration, buffering setup |

Each platform provides a `contiki-conf.h` header that defines compile-time parameters such as:
- `CLOCK_SECOND`: System clock frequency
- `RTIMER_ARCH_SECOND`: Real-time timer frequency  
- `UIP_CONF_BUFFER_SIZE`: Network buffer sizes
- `QUEUEBUF_CONF_NUM`: Number of packet queue buffers

**Sources:** [os/sys/platform.h:50-90](), [arch/platform/native/platform.c:234-274](), [arch/platform/cooja/Makefile.cooja:1-81]()

## Network Stack Architecture

The network stack follows a layered NETSTACK design where each layer is selected via Makefile variables and implements a standard driver interface.

### NETSTACK Layer Configuration

```mermaid
graph TB
    subgraph "Configuration Variables"
        MAKE_NET["MAKE_NET<br/>(MAKE_NET_IPV6)"]
        MAKE_MAC["MAKE_MAC<br/>(MAKE_MAC_TSCH)"]
        MAKE_ROUTING["MAKE_ROUTING<br/>(MAKE_ROUTING_RPL_LITE)"]
    end
    
    subgraph "Driver Interfaces"
        NET_IF["network_driver<br/>.init .input .output"]
        MAC_IF["mac_driver<br/>.init .send .input"]
        ROUTING_IF["routing_driver<br/>.init .root_start .get_sr_node_ipaddr"]
        RADIO_IF["radio_driver<br/>.init .transmit .send .read"]
    end
    
    subgraph "Implementations"
        SICSLOWPAN["sicslowpan_driver<br/>os/net/ipv6/sicslowpan.c"]
        TSCH["tschmac_driver<br/>os/net/mac/tsch/tsch.c"]
        CSMA["csma_driver<br/>os/net/mac/csma/csma.c"]
        RPL_LITE["rpl_lite_driver<br/>os/net/routing/rpl-lite/"]
        RPL_CLASSIC["rpl_classic_driver<br/>os/net/routing/rpl-classic/"]
    end
    
    MAKE_NET -.selects.-> SICSLOWPAN
    MAKE_MAC -.selects.-> TSCH
    MAKE_MAC -.selects.-> CSMA
    MAKE_ROUTING -.selects.-> RPL_LITE
    MAKE_ROUTING -.selects.-> RPL_CLASSIC
    
    SICSLOWPAN -.implements.-> NET_IF
    TSCH -.implements.-> MAC_IF
    CSMA -.implements.-> MAC_IF
    RPL_LITE -.implements.-> ROUTING_IF
    RPL_CLASSIC -.implements.-> ROUTING_IF
    
    NET_IF --> MAC_IF
    MAC_IF --> RADIO_IF
```

At compile time, the build system sets preprocessor flags based on these variables:
- `MAKE_NET=MAKE_NET_IPV6` → `CFLAGS += -DNETSTACK_CONF_WITH_IPV6=1` ([Makefile.include:339-342]())
- `MAKE_MAC=MAKE_MAC_TSCH` → `CFLAGS += -DMAC_CONF_WITH_TSCH=1` ([Makefile.include:307-310]())
- `MAKE_ROUTING=MAKE_ROUTING_RPL_LITE` → `CFLAGS += -DROUTING_CONF_RPL_LITE=1` ([Makefile.include:367-369]())

**Sources:** [Makefile.include:285-373](), [os/net/netstack.h:40-150]()

### Packet Flow Through Network Layers

```mermaid
sequenceDiagram
    participant App as Application
    participant TCP as tcpip_process
    participant Net as sicslowpan_driver
    participant Route as rpl_lite_driver
    participant MAC as tschmac_driver
    participant Radio as NETSTACK_RADIO
    
    App->>TCP: tcpip_output()
    TCP->>Net: network_driver.output()
    Net->>Net: compress_hdr_iphc()<br/>IPHC Compression
    Net->>Route: routing_driver.ext_header_update()
    Route->>Route: Insert RPL Hop-by-Hop Option
    Route->>MAC: mac_driver.send()
    MAC->>MAC: tsch_queue.c: Queue packet
    Note over MAC: Wait for TSCH timeslot
    MAC->>Radio: radio_driver.transmit()
    Radio-->>MAC: TX_OK/TX_NOACK
    MAC-->>App: mac_call_sent_callback()
```

On output, packets traverse from application → TCP/IP → 6LoWPAN compression → routing header insertion → MAC queueing → radio transmission. On input, the path reverses with decompression at the 6LoWPAN layer.

**Sources:** [os/net/ipv6/tcpip.c:108-133](), [os/net/ipv6/sicslowpan.c:686-1200](), [os/net/mac/tsch/tsch.c:1-1500]()

## System Initialization Flow

The following diagram shows the actual function call sequence during system startup:

```mermaid
graph TD
    A["main()<br/>contiki-main.c:184"] --> B["platform_init_stage_one()"]
    B --> C["clock_init()<br/>rtimer_init()<br/>process_init()"]
    C --> D["process_start(&etimer_process)"]
    D --> E["ctimer_init()<br/>watchdog_init()"]
    E --> F["platform_init_stage_two()"]
    F --> G["queuebuf_init()"]
    G --> H["NETSTACK_RADIO.init()"]
    H --> I["random_init()"]
    I --> J["NETSTACK_MAC.init()"]
    J --> K["NETSTACK_NETWORK.init()"]
    K --> L["node_id_init()"]
    L --> M["process_start(&tcpip_process)"]
    M --> N["platform_init_stage_three()"]
    N --> O["autostart_start(autostart_processes)"]
    O --> P["watchdog_start()"]
    P --> Q["Main Event Loop"]
    
    style A fill:#e1f5ff
    style Q fill:#ffe1e1
```

Key initialization points:
- **Line 198-205**: Stage one hardware initialization
- **Line 213-225**: Network stack initialization in dependency order (radio → MAC → network)
- **Line 257**: TCP/IP process started for IPv6 networking
- **Line 266**: Platform-specific final setup
- **Line 302**: Application processes started
- **Line 309**: Enter cooperative multitasking loop

**Sources:** [os/contiki-main.c:184-321]()

## Build System Integration

The build system uses a hierarchical Makefile structure that selects and configures components based on target platform and user choices.

### Build System Hierarchy

```mermaid
graph TD
    A["Makefile.include<br/>Top-level orchestrator"] --> B["Makefile.identify-target<br/>Sets TARGET variable"]
    A --> C["Makefile.tools<br/>Tool chain paths"]
    
    B --> D["Makefile.zoul<br/>Platform-specific"]
    B --> E["Makefile.native<br/>Simulation platform"]
    B --> F["Makefile.cooja<br/>Network simulator"]
    
    D --> G["Makefile.cc2538<br/>CPU-specific"]
    E --> H["Makefile.native<br/>CPU: native"]
    
    G --> I["Makefile.arm<br/>Architecture"]
    I --> J["Makefile.cortex-m<br/>ARM Cortex-M"]
    
    A --> K["Module Aggregation<br/>MODULES variable"]
    K --> L["MODULES += os/net/ipv6<br/>MODULES += os/net/mac/tsch"]
    
    A --> M["Source File Collection<br/>MODULES_SOURCES"]
    M --> N["Filtered by<br/>MODULES_SOURCES_EXCLUDES"]
    
    style A fill:#e1f5ff
```

The build process ([Makefile.include:1-749]()):
1. **Line 32**: Include target identification to determine platform
2. **Line 125**: Include platform-specific Makefile (`Makefile.$(TARGET)`)
3. **Line 88-92**: Add core OS modules to `MODULES` variable
4. **Line 285-373**: Configure network stack modules based on `MAKE_MAC`, `MAKE_NET`, `MAKE_ROUTING`
5. **Line 375-392**: Aggregate source files from all module directories
6. **Line 486-490**: Filter sources using exclusion lists for platform-specific builds

**Sources:** [Makefile.include:1-749](), [arch/platform/zoul/Makefile.zoul:1-96](), [arch/cpu/arm/Makefile.arm:1-107]()

### Platform Configuration Example

For the Zoul platform (RE-Mote hardware):

| Build Component | File | Key Configuration |
|----------------|------|-------------------|
| Platform | `arch/platform/zoul/Makefile.zoul` | Sets `CONTIKI_CPU`, board options |
| CPU | `arch/cpu/cc2538/Makefile.cc2538` | ARM Cortex-M3, radio driver |
| Architecture | `arch/cpu/arm/Makefile.arm` | ARM GCC toolchain, CFLAGS |
| Config Header | `arch/platform/zoul/contiki-conf.h` | Buffer sizes, features |

**Sources:** [arch/platform/zoul/Makefile.zoul:1-96](), [arch/cpu/arm/Makefile.arm:1-107]()

## Configuration and Modularity

### Compile-Time Configuration

Contiki-NG uses a layered configuration approach:

1. **System defaults** in `os/contiki-default-conf.h`
2. **Platform overrides** in `arch/platform/*/contiki-conf.h`  
3. **Application overrides** in `project-conf.h` (if present, [Makefile.include:94-97]())

Example configuration pattern for enabling TSCH:
```c
// In project-conf.h
#define MAKE_MAC MAKE_MAC_TSCH
#define TSCH_CONF_DEFAULT_HOPPING_SEQUENCE TSCH_HOPPING_SEQUENCE_16_16
```

### Runtime Modularity via NETSTACK

The NETSTACK system allows runtime initialization of selected drivers. Each driver implements a standard interface:

**Network Driver Interface** (defined in network-driver.h):
- `init()`: Initialize the network layer
- `input()`: Process incoming packet from MAC layer  
- `output()`: Send packet to MAC layer

**MAC Driver Interface** (defined in mac.h):
- `init()`: Initialize MAC protocol
- `send()`: Queue packet for transmission
- `input()`: Receive packet from radio
- `on()/off()`: Power management

At runtime, `main()` calls each layer's `init()` function in dependency order ([os/contiki-main.c:219-226]()):
```c
NETSTACK_RADIO.init();   // Initialize radio hardware
NETSTACK_MAC.init();     // Initialize MAC layer (TSCH/CSMA)
NETSTACK_NETWORK.init(); // Initialize 6LoWPAN/IPv6
```

**Sources:** [os/net/netstack.h:40-150](), [Makefile.include:285-373](), [os/contiki-main.c:219-226]()

## Key Design Principles

### Event-Driven Cooperative Multitasking

Contiki-NG uses **protothreads** for lightweight, stackless cooperative multithreading. Processes yield control at explicit points, eliminating preemption overhead:

- No stack per thread (minimal RAM usage)
- Deterministic scheduling (no race conditions)
- Clear control flow (`PROCESS_BEGIN`/`PROCESS_END` macros)

### Zero-Copy Packet Buffering

The network stack uses a single shared buffer (`uip_buf`) with layered access macros:
- `UIP_IP_BUF`: Access IPv6 header
- `UIP_UDP_BUF`: Access UDP header  
- `UIP_ICMP_BUF`: Access ICMP header

Packets are processed in-place through compression/decompression without copying.

**Sources:** [os/net/ipv6/uip.h:71-82](), [os/net/ipv6/sicslowpan.c:100-115]()

### Time-Critical Operations via Interrupts

Real-time MAC protocols (TSCH) run slot operations from interrupt context using `rtimer` (real-time timer). The slot operation state machine in [os/net/mac/tsch/tsch-slot-operation.c:175]() uses protothreads within the interrupt handler to manage precise timing for:
- Radio on/off switching
- Packet transmission/reception
- ACK processing  
- Synchronization

**Sources:** [os/net/mac/tsch/tsch-slot-operation.c:1-1500](), [os/net/mac/tsch/tsch.c:1-1500]()

### Platform Independence Through Abstraction

Platform-specific code is isolated in `arch/platform/` and `arch/cpu/` directories. The platform abstraction layer provides:

- **Three-stage initialization** for proper dependency ordering
- **Hardware abstraction layers** (HAL) for GPIO, buttons, LEDs
- **Driver interfaces** standardized across platforms
- **Configuration headers** for platform-specific tuning

This allows the same application to run on:
- Native/POSIX simulation ([arch/platform/native/platform.c:1-323]())
- Cooja network simulator ([arch/platform/cooja/Makefile.cooja:1-81]())  
- Embedded ARM platforms (Zoul, nRF52, etc.)
- MSP430 platforms (Sky, Z1)

**Sources:** [os/sys/platform.h:1-150](), [arch/platform/native/platform.c:234-274](), [arch/cpu/arm/Makefile.arm:1-107]()

---


# Page: Contiki-NG Overview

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

# Page: Build System

# Build System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Makefile.include](Makefile.include)
- [arch/cpu/arm/Makefile.arm](arch/cpu/arm/Makefile.arm)
- [arch/cpu/arm/cortex-m/Makefile.cortex-m](arch/cpu/arm/cortex-m/Makefile.cortex-m)
- [arch/cpu/arm/cortex-m/cm3/Makefile.cm3](arch/cpu/arm/cortex-m/cm3/Makefile.cm3)
- [arch/cpu/arm/cortex-m/cm4/Makefile.cm4](arch/cpu/arm/cortex-m/cm4/Makefile.cm4)
- [arch/cpu/msp430/Makefile.msp430](arch/cpu/msp430/Makefile.msp430)
- [arch/cpu/msp430/dev/uart-putchar.c](arch/cpu/msp430/dev/uart-putchar.c)
- [arch/cpu/native/Makefile.native](arch/cpu/native/Makefile.native)
- [arch/cpu/native/int-master.c](arch/cpu/native/int-master.c)
- [arch/cpu/native/rtimer-arch.c](arch/cpu/native/rtimer-arch.c)
- [arch/cpu/native/rtimer-arch.h](arch/cpu/native/rtimer-arch.h)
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

</details>



The Contiki-NG build system is responsible for compiling applications across a diverse range of target platforms and managing configurations for networking stacks, modules, and hardware-specific settings. It uses GNU Make as its foundation and provides a flexible, modular approach to building embedded applications for IoT devices.

## Overview

The build system manages:
- Compilation for different hardware targets and boards
- Configuration of networking stacks (MAC, IPv6, routing)
- Module inclusion and dependency management
- Build artifact organization
- Cross-compiler toolchain integration

```mermaid
graph TD
    subgraph "Build Invocation"
        A["make TARGET=xyz BOARD=abc"]
    end

    subgraph "Core Build System"
        B["Makefile.include"]
        C["Target-specific Makefile\n(e.g., Makefile.sky)"]
        D["CPU-specific Makefile\n(e.g., Makefile.msp430)"]
        E["Module Makefiles"]
    end

    subgraph "Compilation Process"
        F["Compilation Rules"]
        G["Object Files"]
        H["Binary Output"]
    end

    A --> B
    B --> C
    C --> D
    B --> E
    B --> F
    E --> F
    D --> F
    F --> G
    G --> H
```

Sources: [Makefile.include:1-748](), [arch/platform/sky/Makefile.sky:1-10](), [arch/cpu/msp430/Makefile.msp430:1-100]()

## Basic Usage

To build a Contiki-NG application:

```
make TARGET=<platform> [BOARD=<board>]
```

For example:
```
make TARGET=sky
make TARGET=zoul BOARD=remote-revb
```

### Common Make Targets

| Target | Description |
|--------|-------------|
| `all` | Default target, builds the application |
| `clean` | Removes build artifacts for the current target |
| `distclean` | Removes build artifacts for all targets |
| `%.upload` | Uploads the firmware to a device |
| `savetarget` | Saves the current target settings in Makefile.target |
| `targets` | Lists all available target platforms |
| `boards` | Lists available boards for the current target |
| `viewconf` | Shows current configuration settings |

Sources: [Makefile.include:492-716]()

## Build System Architecture

### Central Makefiles

The build system centers around several key makefiles:

1. **Makefile.include**: The core file that orchestrates the entire build process
2. **Target-specific Makefiles**: Define platform-specific settings and source files
3. **CPU-specific Makefiles**: Define architecture-specific compiler flags and build rules
4. **Module Makefiles**: Define module-specific source files and dependencies

```mermaid
graph TD
    A["Application Makefile"] -->|includes| B["Makefile.include"]
    B -->|identifies| C["Target Makefile\n(Makefile.TARGET)"]
    C -->|includes| D["CPU Makefile\n(Makefile.CPU)"]
    B -->|includes| E["Module Makefiles"]
    
    B -->|defines| F["CONTIKI_SOURCEFILES"]
    C -->|adds to| F
    D -->|adds to| F
    E -->|adds to| F
    
    B -->|defines| G["MODULES"]
    C -->|adds to| G
    D -->|adds to| G
    
    F -->|compiled to| H["OBJECTFILES"]
    G -->|resolved to| I["UNIQUEMODULES"]
    I -->|adds sources to| F
    
    H -->|linked to| J["Binary (.TARGET)"]
```

Sources: [Makefile.include:20-135](), [Makefile.include:374-398](), [Makefile.include:483-491]()

### Build Directory Structure

The build system uses a structured output directory to organize build artifacts:

```
build/
├── TARGET/                # E.g., sky, zoul
│   └── BOARD/            # E.g., remote-revb (if applicable)
│       ├── obj/          # Object files
│       │   └── .deps/    # Dependency files
│       └── gen/          # Generated files
```

The path is controlled by these variables:

```
BUILD_DIR_TARGET = $(BUILD_DIR)/$(TARGET)
BUILD_DIR_TARGET_BOARD = $(BUILD_DIR_TARGET)/$(BOARD)
BUILD_DIR_BOARD = $(BUILD_DIR_TARGET_BOARD:/=)/$(BUILD_DIR_CONFIG)
OBJECTDIR = $(BUILD_DIR_BOARD)/obj
DEPDIR = $(OBJECTDIR)/.deps
GENDIR = $(BUILD_DIR_BOARD)/gen
```

Sources: [Makefile.include:67-74](), [Makefile.include:275-277]()

## Platform and Target Configuration

The build system is designed to support multiple platforms and boards. Each platform is defined by a target makefile.

### Target and Board Selection

Targets are specified using the `TARGET` variable, and some targets support different boards via the `BOARD` variable:

```mermaid
graph LR
    subgraph "Target Selection"
        A["TARGET\n(e.g., sky, zoul, native)"]
    end
    
    subgraph "Board Selection"
        B["BOARD\n(e.g., remote-revb, firefly)"]
    end
    
    subgraph "Makefile Inclusion"
        C["platform/TARGET/Makefile.TARGET"]
        D["platform/TARGET/BOARD/Makefile.BOARD"]
        E["cpu/CPU/Makefile.CPU"]
    end
    
    A --> C
    B --> D
    C --> E
```

Sources: [Makefile.include:112-125](), [Makefile.include:148-152](), [arch/platform/zoul/Makefile.zoul:8-15]()

### Target and Board Validation

The build system validates the selected target and board:

```
# Check if the target makefile exists
target_makefile := $(wildcard $(CONTIKI_NG_RELOC_PLATFORM_DIR)/$(TARGET)/Makefile.$(TARGET) \
                   $(foreach TDIR, $(TARGETDIRS), $(TDIR)/$(TARGET)/Makefile.$(TARGET)))

# Ensure there is exactly one target makefile found
ifeq ($(strip $(target_makefile)),)
  ${error The target platform "$(TARGET)" does not exist (maybe it was misspelled?)}
endif
```

For boards, the validation is similar:
```
ifdef BOARD
  ifeq ("$(filter $(BOARD), $(BOARDS))", "")
    $(info Available boards: $(BOARDS))
    $(error Board '$(BOARD)' not available for target '$(TARGET)'.)
  endif
endif
```

Sources: [Makefile.include:112-125](), [Makefile.include:148-152]()

## Network Stack Configuration

Contiki-NG's build system allows configuration of the network stack through make variables:

### MAC Layer Configuration

```
# The different options
MAKE_MAC_NULLMAC = 0
MAKE_MAC_CSMA = 1
MAKE_MAC_TSCH = 2
MAKE_MAC_BLE = 3
MAKE_MAC_OTHER = 4

# Make CSMA the default MAC
MAKE_MAC ?= MAKE_MAC_CSMA
```

### Network Layer Configuration

```
MAKE_NET_NULLNET = 0
MAKE_NET_IPV6 = 1
MAKE_NET_OTHER = 2

# Make IPv6 the default stack
MAKE_NET ?= MAKE_NET_IPV6
```

### Routing Protocol Configuration

```
MAKE_ROUTING_NULLROUTING = 0
MAKE_ROUTING_RPL_CLASSIC = 1
MAKE_ROUTING_RPL_LITE = 2

# Default routing protocol: RPL for IPv6, None otherwise
ifeq ($(MAKE_NET),MAKE_NET_IPV6)
MAKE_ROUTING ?= MAKE_ROUTING_RPL_LITE
else
MAKE_ROUTING ?= MAKE_ROUTING_NULLROUTING
endif
```

Sources: [Makefile.include:285-373]()

## Module System

The module system allows for modular inclusion of functionality:

```mermaid
graph TD
    A["MODULES variable"] -->|lists module paths| B["MODULEDIRS"]
    B -->|uniqueify| C["UNIQUEMODULES"]
    
    C -->|finds sources| D["MODULES_SOURCES"]
    C -->|includes makefiles| E["MODULES_INCLUDES"]
    C -->|includes macros| F["MODULES_IMACROS"]
    
    D -->|adds to| G["CONTIKI_SOURCEFILES"]
    E -->|processed| H["Additional configuration"]
    F -->|adds to| I["CFLAGS"]
    
    G -->|compiles to| J["CONTIKI_OBJECTFILES"]
```

Modules are added to the `MODULES` variable either by the application or by the target/CPU makefiles:

```
MODULES += $(CONTIKI_NG_OS_DIR) $(CONTIKI_NG_ARCH_DIR)
MODULES += $(CONTIKI_NG_SYS_DIR) $(CONTIKI_NG_LIB_DIR) $(CONTIKI_NG_DEV_DIR)
MODULES += $(CONTIKI_NG_NET_DIR) $(CONTIKI_NG_ROUTING_DIR)
MODULES += $(CONTIKI_NG_MAC_DIR) $(CONTIKI_NG_MAC_DIR)/framer
MODULES += $(CONTIKI_NG_STORAGE_DIR) $(CONTIKI_NG_SERVICES_DIR)
```

Sources: [Makefile.include:88-92](), [Makefile.include:374-398]()

## Compiler Flags and Optimization

The build system manages compiler and linker flags, providing consistent behavior across targets:

### Default Flags

```
CFLAGS += -DCONTIKI=1 -DCONTIKI_TARGET_$(TARGET_UPPERCASE)=1
CFLAGS += -DCONTIKI_TARGET_STRING=\"$(TARGET)\"
```

If a board is specified:
```
CFLAGS += -DCONTIKI_BOARD_$(TARGET_BOARD_UPPERCASE)=1
CFLAGS += -DCONTIKI_BOARD_STRING=\"$(BOARD)\"
```

### Optimization Levels

```
ifndef OPTIMIZATIONS
### Are we building with code size optimisations?
SMALL ?= 1
ifeq ($(SMALL),1)
  OPTIMIZATIONS = -Os
else
  OPTIMIZATIONS = -O2
endif
endif

CFLAGS += $(OPTIMIZATIONS)
```

Sources: [Makefile.include:79-86](), [Makefile.include:280-283](), [arch/cpu/arm/Makefile.arm:58-71]()

## Dependency Management

The build system uses automatic dependency generation to track file dependencies:

```
DEPFLAGS ?= -MT $@ -MMD -MP -MF $(DEPDIR)/$(notdir $<).d

DEPFILES := $(TARGET_DEPFILES) \
            $(addprefix $(DEPDIR)/, \
               $(addsuffix .c.d, $(CONTIKI_PROJECT)) \
               $(addsuffix .cpp.d, $(CONTIKI_PROJECT)) \
               $(addsuffix .d, \
                  $(notdir $(CONTIKI_SOURCEFILES)) \
                  $(notdir $(PROJECT_SOURCEFILES)) \
                  $(notdir $(LDSCRIPT))))

$(DEPFILES):
include $(wildcard $(DEPFILES))
```

This enables proper rebuilding of files when dependencies change.

Sources: [Makefile.include:516-534]()

## Build Rules

The build system defines rules for various file types and operations:

### Compilation Rules

For C files:
```
$(OBJECTDIR)/%.o: %.c | $(DEPDIR)
	$(TRACE_CC)
	$(Q)$(CCACHE) $(CC) $(CFLAGS) $(DEPFLAGS) -c $< -o $@
```

For C++ files:
```
$(OBJECTDIR)/%.o: %.cpp | $(DEPDIR)
	$(TRACE_CXX)
	$(Q)$(CCACHE) $(CXX) $(CXXFLAGS) $(DEPFLAGS) -c $< -o $@
```

### Linking Rule

```
$(BUILD_DIR_BOARD)/%.$(TARGET): $(OBJECTDIR)/%.o $(LDSCRIPT) $(PROJECT_OBJECTFILES) $(PROJECT_LIBRARIES) $(CONTIKI_OBJECTFILES) $(INTERNAL_DEPS)
	$(TRACE_LD)
	$(Q)$(LD) $(LDFLAGS) $(TARGET_STARTFILES) $(sort ${filter-out FORCE $(LDSCRIPT) %.a,$^}) ${filter %.a,$^} $(TARGET_LIBEXTRAS) $(LDLIBS) -o $(LIBNAME)
```

Sources: [Makefile.include:561-657]()

## Platform-Specific Adaptations

Different platforms may override default rules or add custom ones:

### Custom Rules

```
ifndef CUSTOM_RULE_C_TO_OBJECTDIR_O
$(OBJECTDIR)/%.o: %.c | $(DEPDIR)
	...
endif
```

### Platform-specific Variables

Platforms can set their own values for various variables:
- `TARGET_LIBFILES`: Libraries to link
- `CONTIKI_TARGET_SOURCEFILES`: Platform-specific source files
- `CONTIKI_CPU_DIRS`: CPU-specific directories

Sources: [Makefile.include:540-600](), [arch/platform/sky/Makefile.common:1-14](), [arch/cpu/msp430/Makefile.msp430:32-42]()

## Docker and CI Integration

The build system has special provisions for running in Docker and CI environments:

```
# Display more build information when running in CI, less when quiet.
ifeq ($(CI),true)
  V = 1
else ifeq ($(QUIET),1)
  V = 1
  Q = @
endif

ifneq (, $(shell which ccache))
  CCACHE ?= ccache
endif
```

This supports the Docker-based development environment covered in [Docker and CI Environment](#2.1).

Sources: [Makefile.include:46-56]()

## Conclusion

The Contiki-NG build system provides a flexible and powerful framework for building applications across a wide range of IoT platforms. By understanding its architecture and configuration options, developers can efficiently customize builds and create applications that target specific hardware with the appropriate networking stack configurations.

---

# Page: Docker and CI Environment

# Docker and CI Environment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/build.yml](.github/workflows/build.yml)
- [.github/workflows/codeql.yml](.github/workflows/codeql.yml)
- [.readthedocs.yaml](.readthedocs.yaml)
- [arch/platform/cooja/cooja.ld](arch/platform/cooja/cooja.ld)
- [examples/benchmarks/result-visualization/README.md](examples/benchmarks/result-visualization/README.md)
- [examples/benchmarks/result-visualization/run-cooja.py](examples/benchmarks/result-visualization/run-cooja.py)
- [os/sys/pt.h](os/sys/pt.h)
- [tests/00-documentation/Makefile](tests/00-documentation/Makefile)
- [tests/04-renode-simulation/01-rpl-udp.sh](tests/04-renode-simulation/01-rpl-udp.sh)
- [tests/04-renode-simulation/Makefile](tests/04-renode-simulation/Makefile)
- [tests/Makefile.compile-test](tests/Makefile.compile-test)
- [tests/Makefile.simulation-test](tests/Makefile.simulation-test)
- [tools/docker/Dockerfile](tools/docker/Dockerfile)
- [tools/docker/files/cooja](tools/docker/files/cooja)
- [tools/docker/files/remap-user.sh](tools/docker/files/remap-user.sh)
- [tools/docker/files/rtd_requirements.txt](tools/docker/files/rtd_requirements.txt)
- [tools/doxygen/Doxyfile](tools/doxygen/Doxyfile)
- [tools/doxygen/DoxygenLayout.xml](tools/doxygen/DoxygenLayout.xml)
- [tools/doxygen/Makefile](tools/doxygen/Makefile)
- [tools/doxygen/doxygen-awesome.css](tools/doxygen/doxygen-awesome.css)
- [tools/doxygen/doxygen-mainpage.md](tools/doxygen/doxygen-mainpage.md)
- [tools/doxygen/doxygen-modules.txt](tools/doxygen/doxygen-modules.txt)
- [tools/readthedocs/requirements.txt](tools/readthedocs/requirements.txt)

</details>



This document describes the Docker-based development environment and GitHub Actions CI/CD infrastructure used in Contiki-NG. It covers the Docker image construction, CI workflow orchestration, test execution, caching strategies, and image management. For information about the testing framework details (test types, test execution), see [Testing Framework](#2.2). For general build system architecture, see [Build System](#2).

## Purpose and Scope

The Contiki-NG project uses a reproducible Docker-based environment for both local development and continuous integration. This ensures that all builds and tests run in a consistent environment with identical toolchains and dependencies. The CI system is implemented using GitHub Actions and employs a matrix strategy to run multiple test suites across different operating systems.

## Docker Image Architecture

The Docker image `contiker/contiki-ng` provides a complete development environment with all necessary compilers, tools, and dependencies. The image is based on Ubuntu 22.04 and contains multiple cross-compilation toolchains, simulation environments, and testing utilities.

### Image Components

```mermaid
graph TB
    subgraph "Base System"
        UBUNTU["Ubuntu 22.04<br/>FROM ubuntu:22.04"]
        BASE_TOOLS["Base Tools<br/>build-essential<br/>git, git-lfs<br/>python3"]
    end
    
    subgraph "Compilation Toolchains"
        ARM_GCC["ARM Toolchain<br/>gcc-arm-none-eabi-10.3-2021.10<br/>/usr/local/bin"]
        MSP_GCC["MSP430 Toolchain<br/>mspgcc-4.7.4<br/>/usr/local/bin"]
        CLANG["clang-15<br/>Additional warnings"]
    end
    
    subgraph "Simulation & Testing"
        JAVA["GraalVM JDK 21<br/>/usr/local"]
        COOJA["Cooja Simulator<br/>Gradle-based build"]
        RENODE["Renode 1.15.2<br/>/opt/renode"]
    end
    
    subgraph "Hardware Programming Tools"
        NRF["nRF Util & Command Line Tools<br/>nrfutil, JLink"]
        SIMPL["Simplicity Commander<br/>/opt/SimplicityCommander"]
    end
    
    subgraph "Documentation Tools"
        DOXYGEN["Doxygen 1.10.0<br/>~/.local/doxygen-1.10.0"]
        SPHINX["Sphinx + Extensions<br/>sphinx==5.0.2<br/>sphinx_rtd_theme"]
    end
    
    subgraph "Testing Utilities"
        MOSQUITTO["mosquitto<br/>MQTT broker for tests"]
        VALGRIND["valgrind<br/>Memory testing"]
        LIBCOAP["libcoap2-bin<br/>CoAP testing"]
    end
    
    subgraph "Build Optimization"
        CCACHE["ccache 4.10.2<br/>~/.local/bin/ccache"]
        TINI["tini<br/>Process cleanup"]
    end
    
    UBUNTU --> BASE_TOOLS
    BASE_TOOLS --> ARM_GCC
    BASE_TOOLS --> MSP_GCC
    BASE_TOOLS --> CLANG
    BASE_TOOLS --> JAVA
    JAVA --> COOJA
    BASE_TOOLS --> RENODE
    BASE_TOOLS --> NRF
    BASE_TOOLS --> SIMPL
    BASE_TOOLS --> DOXYGEN
    BASE_TOOLS --> SPHINX
    BASE_TOOLS --> MOSQUITTO
    BASE_TOOLS --> VALGRIND
    BASE_TOOLS --> LIBCOAP
    BASE_TOOLS --> CCACHE
    BASE_TOOLS --> TINI
```

**Sources:** [tools/docker/Dockerfile:1-178]()

### Dockerfile Structure

The Docker image is built in multiple stages:

| Stage | Purpose | Key Components |
|-------|---------|----------------|
| Base Setup | System dependencies | apt packages, ca-certificates |
| Java Installation | Cooja simulation | GraalVM JDK 21 |
| Toolchain Installation | Cross-compilation | ARM GCC 10.3, MSP430 GCC 4.7.4 |
| Hardware Tools | Device programming | nRF Util, Simplicity Commander |
| Simulation Tools | Network simulation | Renode 1.15.2 |
| Documentation | Docs generation | Doxygen 1.10.0, Sphinx |
| User Configuration | Development environment | User remapping, environment variables |

**Sources:** [tools/docker/Dockerfile:1-178]()

### Environment Variables and User Setup

```mermaid
graph LR
    subgraph "Container User Configuration"
        ROOT["root user<br/>Image build stage"]
        USER_CREATE["adduser user<br/>--disabled-password"]
        USER_GROUPS["usermod -aG dialout,plugdev,sudo<br/>Hardware access"]
        SUDOERS["NOPASSWD:ALL<br/>/etc/sudoers"]
    end
    
    subgraph "Environment Setup"
        HOME["HOME=/home/user"]
        CONTIKI_NG["CONTIKI_NG=$HOME/contiki-ng"]
        COOJA_PATH["COOJA=$CONTIKI_NG/tools/cooja"]
        PATH_EXT["PATH=$HOME/.local/bin:$PATH"]
        LOCALE["LC_ALL=C.UTF-8<br/>LANG=C.UTF-8"]
    end
    
    subgraph "Entry Point"
        REMAP["remap-user.sh<br/>UID/GID remapping"]
        TINI_WRAP["tini wrapper<br/>Process cleanup"]
        GOSU["gosu user<br/>Run as mapped user"]
    end
    
    ROOT --> USER_CREATE
    USER_CREATE --> USER_GROUPS
    USER_GROUPS --> SUDOERS
    SUDOERS --> HOME
    HOME --> CONTIKI_NG
    CONTIKI_NG --> COOJA_PATH
    COOJA_PATH --> PATH_EXT
    PATH_EXT --> LOCALE
    LOCALE --> REMAP
    REMAP --> TINI_WRAP
    TINI_WRAP --> GOSU
```

The container uses a user remapping script to match the container user's UID/GID with the host user, enabling seamless file access when using bind mounts.

**Sources:** [tools/docker/Dockerfile:126-178](), [tools/docker/files/remap-user.sh:1-13]()

## GitHub Actions CI Workflow

### Workflow Structure

```mermaid
graph TB
    subgraph "Triggers"
        PUSH["Push to master/develop"]
        PR["Pull Request<br/>master/develop/release-*"]
        MANUAL["Manual workflow_dispatch"]
    end
    
    subgraph "Concurrency Control"
        CANCEL["Cancel in-progress<br/>group: workflow-head_ref"]
    end
    
    subgraph "Job Matrix"
        OS["OS Matrix<br/>ubuntu-latest<br/>macos-15-intel"]
        TEST["Test Matrix<br/>14 test types"]
        EXCLUDE["Exclusions<br/>Platform-specific"]
    end
    
    subgraph "Build Steps"
        CHECKOUT["Checkout with LFS<br/>fetch-depth: 2<br/>submodules: recursive"]
        HASH["Figure out Docker hash<br/>print-dockerhash.sh"]
        PULL["Pull Docker image<br/>contiker/contiki-ng:$DOCKER_IMG"]
        BUILD["Build if needed<br/>docker build --no-cache"]
        PUSH_IMG["Push to dockerhub<br/>If merge to main repo"]
    end
    
    subgraph "Cache Setup"
        CCACHE["ccache action<br/>key: compilation-$test<br/>max-size: 160M"]
        COOJA_CACHE["Cooja artifacts<br/>tools/cooja/build<br/>.gradle, .gradle_home"]
    end
    
    subgraph "Test Execution"
        DOCKER_RUN["docker run<br/>Execute tests"]
        NATIVE_RUN["Native make<br/>macOS tests"]
        CHECK["check-test.sh<br/>Verify results"]
    end
    
    PUSH --> CANCEL
    PR --> CANCEL
    MANUAL --> CANCEL
    CANCEL --> OS
    OS --> TEST
    TEST --> EXCLUDE
    EXCLUDE --> CHECKOUT
    CHECKOUT --> HASH
    HASH --> PULL
    PULL --> BUILD
    BUILD --> PUSH_IMG
    PUSH_IMG --> CCACHE
    CCACHE --> COOJA_CACHE
    COOJA_CACHE --> DOCKER_RUN
    COOJA_CACHE --> NATIVE_RUN
    DOCKER_RUN --> CHECK
    NATIVE_RUN --> CHECK
```

**Sources:** [.github/workflows/build.yml:1-232]()

### CI Test Matrix

The CI workflow uses a matrix strategy to run multiple test types across operating systems:

| Test Type | Ubuntu | macOS | Description |
|-----------|--------|-------|-------------|
| documentation | ✓ | ✓ | Doxygen + Sphinx docs |
| compile-base | ✓ | ✓ | Native platform compilation |
| compile-arm-ports | ✓ | ✗ | ARM platforms (CC26xx, nRF52, etc.) |
| rpl-lite | ✓ | ✓ | RPL-Lite routing tests |
| rpl-classic | ✓ | ✓ | RPL-Classic routing tests |
| renode-simulation | ✓ | ✗ | Renode hardware emulation |
| simulation-base | ✓ | ✗ | Cooja simulation tests |
| ipv6 | ✓ | ✓ | IPv6 stack tests |
| ieee802154 | ✓ | ✗ | IEEE 802.15.4 MAC tests |
| tun-rpl-br | ✓ | ✗ | Border router tests |
| script-base | ✓ | ✓ | Script-based tests |
| native-runs | ✓ | ✗ | Native platform execution |
| ipv6-nbr | ✓ | ✓ | IPv6 neighbor discovery |
| coap-lwm2m | ✓ | ✗ | CoAP and LwM2M tests |
| packet-parsing | ✓ | ✓ | Packet parsing tests |

**Sources:** [.github/workflows/build.yml:34-62]()

## Docker Image Versioning and Caching

### Content-Addressed Image Naming

Contiki-NG uses a content-addressed naming scheme for Docker images to enable efficient caching. The image tag is a SHA-256 hash of the files that comprise the Docker build context.

```mermaid
graph LR
    subgraph "Hash Calculation"
        DOCKERFILE["tools/docker/Dockerfile"]
        FILES["tools/docker/files/*<br/>cooja, bash_aliases<br/>remap-user.sh<br/>rtd_requirements.txt"]
        HASH_SCRIPT["tools/docker/print-dockerhash.sh<br/>tar + sha256sum"]
        HASH_VALUE["DOCKER_IMG=contiker/contiki-ng:SHA256"]
    end
    
    subgraph "Image Pull Strategy"
        PULL_TRY["docker pull $DOCKER_IMG"]
        PULL_FAIL["Set DOCKER_NEED_BUILD=1"]
        BUILD_IMG["docker build -t $DOCKER_IMG"]
    end
    
    subgraph "Image Push Strategy"
        CHECK_REPO["github.repository ==<br/>contiki-ng/contiki-ng"]
        CHECK_EVENT["github.event_name == push"]
        CHECK_BUILD["DOCKER_NEED_BUILD == 1"]
        PUSH_SHA["docker push $DOCKER_IMG"]
        TAG_BRANCH["docker tag + push<br/>develop/master/latest"]
    end
    
    DOCKERFILE --> HASH_SCRIPT
    FILES --> HASH_SCRIPT
    HASH_SCRIPT --> HASH_VALUE
    HASH_VALUE --> PULL_TRY
    PULL_TRY --> PULL_FAIL
    PULL_FAIL --> BUILD_IMG
    BUILD_IMG --> CHECK_BUILD
    CHECK_BUILD --> CHECK_REPO
    CHECK_REPO --> CHECK_EVENT
    CHECK_EVENT --> PUSH_SHA
    PUSH_SHA --> TAG_BRANCH
```

This approach ensures that:
- Identical Docker contexts produce identical image tags
- Images are only rebuilt when the Docker context changes
- CI jobs can reuse cached images from previous runs
- Pull requests on forks build images locally without pushing to DockerHub

**Sources:** [.github/workflows/build.yml:107-159]()

### Build Cache Strategy

Two caching mechanisms are used to accelerate CI builds:

#### ccache for Compilation

```mermaid
graph TB
    subgraph "ccache Configuration"
        CCACHE_ACTION["hendrikmuhs/ccache-action@v1.2.20"]
        CACHE_KEY["key: compilation-$test"]
        MAX_SIZE["max-size: 160M"]
    end
    
    subgraph "Container Usage"
        CONTAINER_CCACHE["Container: ~/.ccache<br/>ccache 4.10.2"]
        HOST_CCACHE["Host: $GITHUB_WORKSPACE/.ccache"]
        VOLUME_MOUNT["-v .ccache:/home/user/.ccache"]
    end
    
    subgraph "Cache Management"
        SET_SIZE["ccache --set-config=max_size=160M"]
        CLEAN["ccache -c<br/>Periodic cleanup"]
        STATS["ccache -s<br/>Statistics"]
    end
    
    CCACHE_ACTION --> CACHE_KEY
    CACHE_KEY --> MAX_SIZE
    MAX_SIZE --> HOST_CCACHE
    HOST_CCACHE --> VOLUME_MOUNT
    VOLUME_MOUNT --> CONTAINER_CCACHE
    CONTAINER_CCACHE --> SET_SIZE
    SET_SIZE --> CLEAN
```

The ccache is keyed per test type, allowing different test suites to maintain separate caches optimized for their compilation patterns.

**Sources:** [.github/workflows/build.yml:171-204]()

#### Gradle Cache for Cooja

```mermaid
graph TB
    subgraph "Gradle Artifacts"
        BUILD_DIR["tools/cooja/build<br/>Compiled classes"]
        GRADLE_DIR["tools/cooja/.gradle<br/>Build metadata"]
        GRADLE_HOME["tools/cooja/.gradle_home<br/>Dependencies"]
    end
    
    subgraph "Cache Configuration"
        CACHE_ACTION["actions/cache@v5"]
        CACHE_KEY["key: cooja-$runner.os-gradle-deps-$COOJA_COMMIT"]
        COOJA_COMMIT["git -C tools/cooja log -1 --oneline"]
    end
    
    subgraph "Usage in Container"
        TOUCH_FILES["touch to update timestamps<br/>Cache-restored files"]
        GRADLE_ENV["GRADLE_USER_HOME=<br/>tools/cooja/.gradle_home"]
        GRADLEW["tools/cooja/gradlew run"]
    end
    
    BUILD_DIR --> CACHE_ACTION
    GRADLE_DIR --> CACHE_ACTION
    GRADLE_HOME --> CACHE_ACTION
    CACHE_ACTION --> CACHE_KEY
    COOJA_COMMIT --> CACHE_KEY
    CACHE_KEY --> TOUCH_FILES
    TOUCH_FILES --> GRADLE_ENV
    GRADLE_ENV --> GRADLEW
```

The Gradle cache is keyed on the Cooja submodule commit, ensuring a clean rebuild when Cooja is updated.

**Sources:** [.github/workflows/build.yml:184-191](), [.github/workflows/build.yml:197-201]()

## Test Execution Flow

### Docker Container Execution

The main test execution happens inside Docker containers with the repository mounted as a volume:

```mermaid
graph TB
    subgraph "Container Configuration"
        PRIVILEGED["--privileged<br/>Hardware access"]
        SYSCTL["--sysctl net.ipv6.conf.all.disable_ipv6=0<br/>IPv6 enabled"]
        ENV_VARS["-e GITHUB_*<br/>CI environment"]
        VOLUME["-v pwd:/home/user/contiki-ng"]
        CCACHE_VOL["-v .ccache:/home/user/.ccache"]
        UID_GID["-e LOCAL_UID=$(id -u)<br/>-e LOCAL_GID=$(id -g)"]
        GRADLE_HOME["-e GRADLE_USER_HOME=<br/>tools/cooja/.gradle_home"]
    end
    
    subgraph "Container Entry"
        ENTRYPOINT["remap-user.sh<br/>UID/GID mapping"]
        BASH_LOGIN["bash --login"]
        BASH_ALIASES["source .bash_aliases<br/>cimake alias"]
    end
    
    subgraph "Test Execution"
        CCACHE_CONFIG["ccache --set-config=max_size=160M"]
        MAKE_TEST["cimake -C tests/??-$test"]
        CCACHE_CLEAN["ccache -c"]
    end
    
    subgraph "Result Validation"
        CHECK_SCRIPT["tests/check-test.sh<br/>tests/??-$test"]
        SUMMARY["Check summary file<br/>TEST FAIL lines"]
        EXIT_CODE["Exit 0 or 1"]
    end
    
    PRIVILEGED --> ENTRYPOINT
    SYSCTL --> ENTRYPOINT
    ENV_VARS --> ENTRYPOINT
    VOLUME --> ENTRYPOINT
    CCACHE_VOL --> ENTRYPOINT
    UID_GID --> ENTRYPOINT
    GRADLE_HOME --> ENTRYPOINT
    ENTRYPOINT --> BASH_LOGIN
    BASH_LOGIN --> BASH_ALIASES
    BASH_ALIASES --> CCACHE_CONFIG
    CCACHE_CONFIG --> MAKE_TEST
    MAKE_TEST --> CCACHE_CLEAN
    CCACHE_CLEAN --> CHECK_SCRIPT
    CHECK_SCRIPT --> SUMMARY
    SUMMARY --> EXIT_CODE
```

**Sources:** [.github/workflows/build.yml:194-206]()

### macOS Native Execution

On macOS runners, tests execute natively without Docker:

```mermaid
graph TB
    subgraph "macOS Setup"
        BREW_INSTALL["brew install<br/>coreutils, doxygen<br/>mosquitto, mtr, rlwrap"]
        PIP_INSTALL["pip install matplotlib<br/>rtd_requirements.txt"]
        MSP_TOOLCHAIN["wget mspgcc-4.7.4-macos<br/>tar -C /usr/local"]
        PATH_UPDATE["Update PATH<br/>Homebrew make, tar"]
    end
    
    subgraph "Test Execution"
        DOXYGEN_FIX["Disable CLANG_ASSISTED_PARSING<br/>Doxygen warnings"]
        TOUCH_CACHE["touch tools/cooja/build<br/>Update timestamps"]
        SOURCE_BASHRC["source ~/.bashrc<br/>PATH setup"]
        MAKE_TEST["make -C tests/??-$test"]
    end
    
    subgraph "Result Validation"
        CHECK_SCRIPT["./tests/check-test.sh"]
    end
    
    BREW_INSTALL --> PIP_INSTALL
    PIP_INSTALL --> MSP_TOOLCHAIN
    MSP_TOOLCHAIN --> PATH_UPDATE
    PATH_UPDATE --> DOXYGEN_FIX
    DOXYGEN_FIX --> TOUCH_CACHE
    TOUCH_CACHE --> SOURCE_BASHRC
    SOURCE_BASHRC --> MAKE_TEST
    MAKE_TEST --> CHECK_SCRIPT
```

**Sources:** [.github/workflows/build.yml:82-231]()

## CodeQL Static Analysis

A separate workflow runs CodeQL security analysis on a nightly schedule:

```mermaid
graph TB
    subgraph "Trigger"
        SCHEDULE["cron: 0 3 * * *<br/>Daily at 3 AM UTC"]
        MANUAL["workflow_dispatch<br/>Manual trigger"]
    end
    
    subgraph "Container Environment"
        CODEQL_CONTAINER["mcr.microsoft.com/cstsectools/codeql-container"]
        GIT_LFS["apt-get install git-lfs"]
        ARM_TOOLCHAIN["arm-none-eabi-gcc-action<br/>Release 10.3-2021.10"]
    end
    
    subgraph "CodeQL Analysis"
        INIT["codeql-action/init<br/>language: cpp<br/>queries: security-and-quality"]
        BUILD_SCRIPT[".github/workflows/codeql-buildscript.sh"]
        ANALYZE["codeql-action/analyze<br/>upload: false"]
    end
    
    subgraph "Result Filtering"
        FILTER["filter-sarif@v1<br/>Remove low-severity<br/>Exclude third-party"]
        PATTERNS["Exclude patterns:<br/>cpp/fixme-comment<br/>cpp/path-injection<br/>**/third*party/**"]
    end
    
    subgraph "Upload Results"
        UPLOAD["codeql-action/upload-sarif<br/>category: /language:cpp"]
        GITHUB_SECURITY["GitHub Security Tab"]
        ARTIFACT["upload-artifact<br/>retention-days: 2"]
    end
    
    SCHEDULE --> CODEQL_CONTAINER
    MANUAL --> CODEQL_CONTAINER
    CODEQL_CONTAINER --> GIT_LFS
    GIT_LFS --> ARM_TOOLCHAIN
    ARM_TOOLCHAIN --> INIT
    INIT --> BUILD_SCRIPT
    BUILD_SCRIPT --> ANALYZE
    ANALYZE --> FILTER
    FILTER --> PATTERNS
    PATTERNS --> UPLOAD
    UPLOAD --> GITHUB_SECURITY
    UPLOAD --> ARTIFACT
```

The CodeQL workflow filters out numerous false positives and low-severity warnings to focus on actionable security issues.

**Sources:** [.github/workflows/codeql.yml:1-147]()

## Compilation Test Infrastructure

### Test Definition and Execution

Compilation tests verify that examples build successfully for various platforms:

```mermaid
graph TB
    subgraph "Test Configuration"
        EXAMPLES["EXAMPLES variable<br/>directory/target:define1=value1:..."]
        EXAMPLESDIR["EXAMPLESDIR=../../examples"]
        NUMCORES["NUMCORES or nproc<br/>Parallel jobs"]
    end
    
    subgraph "Target Parsing"
        DELIMIT["Delimiter mangling<br/>: → __@__<br/>= → _@-@_"]
        EVAL["eval _example, _target, _defines"]
    end
    
    subgraph "Build Execution"
        CLEAN["make clean<br/>TARGET=$_target"]
        BUILD["make -j$CPUS<br/>$_defines TARGET=$_target<br/>WERROR=1"]
        RUN_FILE["Optional run file<br/>RUN_FILE=1"]
    end
    
    subgraph "Result Collection"
        SUCCESS["Build succeeds<br/>Continue"]
        FAILURE["printf TEST FAIL >> summary<br/>Record failure"]
        FINAL["Check summary file<br/>All tests OK or failures"]
    end
    
    EXAMPLES --> DELIMIT
    EXAMPLESDIR --> DELIMIT
    DELIMIT --> EVAL
    EVAL --> CLEAN
    CLEAN --> BUILD
    BUILD --> RUN_FILE
    RUN_FILE --> SUCCESS
    BUILD --> FAILURE
    SUCCESS --> FINAL
    FAILURE --> FINAL
```

**Sources:** [tests/Makefile.compile-test:1-106]()

### Binary Size Logging

Compilation tests can optionally log binary sizes:

| Variable | Purpose |
|----------|---------|
| `BINARY_SIZE_LOGFILE` | File to store binary sizes |
| `WERROR=1` | Treat warnings as errors |
| `V` / `Q` | Verbosity control |
| `MAKEOPTIONS` | Additional make options |

**Sources:** [tests/Makefile.compile-test:48-54]()

## Simulation Test Infrastructure

### Cooja Simulation Execution

```mermaid
graph TB
    subgraph "Test Discovery"
        TESTS["TESTS = wildcard ??-*.csc<br/>Cooja simulation scripts"]
        BASESEED["BASESEED ?= 1<br/>Random seed start"]
        RUNCOUNT["RUNCOUNT ?= 1<br/>Number of runs"]
    end
    
    subgraph "Gradle Execution"
        GRADLE["tools/cooja/gradlew"]
        GRADLE_OPTS["--no-watch-fs --parallel<br/>--build-cache"]
        GRADLE_RUN["run -Dslf4j.provider=...<br/>--args='--no-gui --contiki=...'"]
        SEED_LOOP["for SEED in BASESEED..BASESEED+RUNCOUNT"]
    end
    
    subgraph "Simulation Arguments"
        NO_GUI["--no-gui<br/>Headless mode"]
        CONTIKI_PATH["--contiki=$(realpath CONTIKI)"]
        LOGDIR["--logdir=$(dir script)"]
        RANDOM_SEED["--random-seed=$SEED"]
        CSC_FILE["Simulation script .csc"]
    end
    
    subgraph "Result Handling"
        SUCCESS["Exit 0<br/>Continue"]
        FAILURE["echo TEST FAIL >> summary<br/>Record seed"]
        SUMMARY_CHECK["Check summary file<br/>All tests OK or list failures"]
    end
    
    TESTS --> SEED_LOOP
    BASESEED --> SEED_LOOP
    RUNCOUNT --> SEED_LOOP
    SEED_LOOP --> GRADLE
    GRADLE --> GRADLE_OPTS
    GRADLE_OPTS --> GRADLE_RUN
    GRADLE_RUN --> NO_GUI
    NO_GUI --> CONTIKI_PATH
    CONTIKI_PATH --> LOGDIR
    LOGDIR --> RANDOM_SEED
    RANDOM_SEED --> CSC_FILE
    CSC_FILE --> SUCCESS
    CSC_FILE --> FAILURE
    SUCCESS --> SUMMARY_CHECK
    FAILURE --> SUMMARY_CHECK
```

**Sources:** [tests/Makefile.simulation-test:1-81]()

## Documentation Generation

### Doxygen Configuration

The Docker image includes Doxygen 1.10.0 for API documentation generation:

| Configuration | Value |
|---------------|-------|
| Doxygen Version | 1.10.0 (static binary) |
| Installation Path | `~/.local/doxygen-1.10.0` |
| Project Name | `Contiki-NG` |
| Output Format | HTML |
| Theme | doxygen-awesome-css |

**Sources:** [tools/docker/Dockerfile:154-157](), [tools/doxygen/Doxyfile:1-100]()

### Sphinx/ReadTheDocs Setup

Python packages for documentation are installed from a shared requirements file:

```mermaid
graph LR
    subgraph "Shared Requirements"
        RTD_REQ["tools/docker/files/rtd_requirements.txt"]
        SPHINX["sphinx==5.0.2"]
        RTD_THEME["sphinx_rtd_theme==1.0.0"]
        MYST["myst_parser==0.18.0"]
    end
    
    subgraph "Docker Installation"
        DOCKER_PIP["python3 -m pip install<br/>-r rtd_requirements.txt"]
        MATPLOTLIB["matplotlib<br/>Result visualization"]
    end
    
    subgraph "ReadTheDocs Build"
        RTD_YAML[".readthedocs.yaml<br/>requirements: tools/readthedocs/requirements.txt"]
        RTD_REQ_LINK["Symlink to same file"]
        DOXYGEN_DL["Download Doxygen 1.10.0<br/>post_install job"]
    end
    
    RTD_REQ --> SPHINX
    RTD_REQ --> RTD_THEME
    RTD_REQ --> MYST
    RTD_REQ --> DOCKER_PIP
    DOCKER_PIP --> MATPLOTLIB
    RTD_REQ --> RTD_YAML
    RTD_YAML --> RTD_REQ_LINK
    RTD_YAML --> DOXYGEN_DL
```

The same requirements file is shared between Docker and ReadTheDocs to ensure documentation build consistency.

**Sources:** [tools/docker/files/rtd_requirements.txt:1-7](), [.readthedocs.yaml:1-23]()

## Helper Scripts and Utilities

### UID/GID Remapping

The `remap-user.sh` script ensures the container user matches the host user's UID/GID:

```bash
# Environment variables: LOCAL_UID, LOCAL_GID
# Default: 1000 (first user in Ubuntu)
# Uses: usermod, groupmod, gosu, tini
```

**Sources:** [tools/docker/files/remap-user.sh:1-13]()

### Cooja Shortcut Script

A convenience script to launch Cooja with proper configuration:

```bash
#!/bin/bash
# Periodically prints invisible character (Windows Docker keepalive)
# Executes: gradlew run with --no-watch-fs --parallel --build-cache
```

**Sources:** [tools/docker/files/cooja:1-17]()

### Bash Aliases for CI

The `.bash_aliases` file provides shortcuts used in CI:

| Alias | Purpose |
|-------|---------|
| `cimake` | Make with appropriate verbosity for CI |

**Sources:** [tools/docker/files/bash_aliases]() (referenced in [tools/docker/Dockerfile:145]())

## Platform-Specific Considerations

### Ubuntu (Linux) Runners

- Full Docker support with all test types
- Uses privileged mode for hardware access simulation
- Enables IPv6 via sysctl
- ccache installed natively for statistics
- All 14 test types executed

**Sources:** [.github/workflows/build.yml:125-206]()

### macOS Runners

- No Docker support (tests run natively)
- Limited to tests that don't require ARM toolchain
- Uses Homebrew for dependencies
- Separate setup for GNU make and tar
- Excluded tests: `compile-arm-ports`, `renode-simulation`, `simulation-base`, `tun-rpl-br`, `native-runs`, `coap-lwm2m`, `ieee802154`

**Sources:** [.github/workflows/build.yml:82-105](), [.github/workflows/build.yml:38-62]()

## Image Size Optimization

Several techniques are used to minimize Docker image size:

| Technique | Location | Savings |
|-----------|----------|---------|
| Remove PDFs and HTML | Doxygen installation | Significant |
| Clean apt cache | After each apt-get | ~100MB |
| Remove downloaded archives | After extraction | ~500MB |
| Use specific file copies | COPY specific files only | N/A |
| Multi-stage pattern | User in final stage only | N/A |

**Sources:** [tools/docker/Dockerfile:71](), [tools/docker/Dockerfile:95](), [tools/docker/Dockerfile:104](), [tools/docker/Dockerfile:154-160]()

## Maintenance and Updates

### Updating Docker Image

To update the Docker image:

1. Modify `tools/docker/Dockerfile` or files in `tools/docker/files/`
2. Commit changes to a branch
3. Create a pull request - image will be built but not pushed
4. After merge to `develop` or `master`, image is automatically pushed to DockerHub
5. Image is tagged with both SHA hash and branch name

**Sources:** [.github/workflows/build.yml:143-159]()

### Updating Dependencies

| Component | Update Method |
|-----------|---------------|
| ARM Toolchain | Modify download URL in Dockerfile |
| MSP430 Toolchain | Modify download URL in Dockerfile |
| Renode | Update `RENODE_VERSION` ARG |
| Java/GraalVM | Update `JAVA_VERSION` ARG |
| Doxygen | Update download URL |
| ccache | Update version in download URL |
| Python packages | Edit `rtd_requirements.txt` |

**Sources:** [tools/docker/Dockerfile:73-163]()

---

# Page: Testing Framework

# Testing Framework

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/build.yml](.github/workflows/build.yml)
- [.github/workflows/codeql.yml](.github/workflows/codeql.yml)
- [.readthedocs.yaml](.readthedocs.yaml)
- [arch/dev/sensor/dht11/dht11-sensor.c](arch/dev/sensor/dht11/dht11-sensor.c)
- [arch/dev/sensor/dht11/dht11-sensor.h](arch/dev/sensor/dht11/dht11-sensor.h)
- [arch/platform/cooja/cooja.ld](arch/platform/cooja/cooja.ld)
- [examples/benchmarks/result-visualization/README.md](examples/benchmarks/result-visualization/README.md)
- [examples/benchmarks/result-visualization/run-cooja.py](examples/benchmarks/result-visualization/run-cooja.py)
- [examples/dev/dht11/Makefile](examples/dev/dht11/Makefile)
- [examples/dev/dht11/dht11.c](examples/dev/dht11/dht11.c)
- [os/sys/pt.h](os/sys/pt.h)
- [tests/00-documentation/Makefile](tests/00-documentation/Makefile)
- [tests/01-compile-base/Makefile](tests/01-compile-base/Makefile)
- [tests/02-compile-arm-ports/Makefile](tests/02-compile-arm-ports/Makefile)
- [tests/04-renode-simulation/01-rpl-udp.sh](tests/04-renode-simulation/01-rpl-udp.sh)
- [tests/04-renode-simulation/Makefile](tests/04-renode-simulation/Makefile)
- [tests/Makefile](tests/Makefile)
- [tests/Makefile.compile-test](tests/Makefile.compile-test)
- [tests/Makefile.simulation-test](tests/Makefile.simulation-test)
- [tests/scan_build/Makefile](tests/scan_build/Makefile)
- [tools/docker/Dockerfile](tools/docker/Dockerfile)
- [tools/docker/files/cooja](tools/docker/files/cooja)
- [tools/docker/files/remap-user.sh](tools/docker/files/remap-user.sh)
- [tools/docker/files/rtd_requirements.txt](tools/docker/files/rtd_requirements.txt)
- [tools/doxygen/Doxyfile](tools/doxygen/Doxyfile)
- [tools/doxygen/DoxygenLayout.xml](tools/doxygen/DoxygenLayout.xml)
- [tools/doxygen/Makefile](tools/doxygen/Makefile)
- [tools/doxygen/doxygen-awesome.css](tools/doxygen/doxygen-awesome.css)
- [tools/doxygen/doxygen-mainpage.md](tools/doxygen/doxygen-mainpage.md)
- [tools/doxygen/doxygen-modules.txt](tools/doxygen/doxygen-modules.txt)
- [tools/readthedocs/requirements.txt](tools/readthedocs/requirements.txt)

</details>



The Contiki-NG Testing Framework provides automated mechanisms to ensure code quality, verify platform compatibility, and validate functionality across the diverse hardware targets supported by the operating system. This page documents the structure, components, and usage of the testing infrastructure.

## Overview

The testing framework consists of multiple test categories that validate different aspects of the Contiki-NG system. Tests are automated through Makefiles and executed both locally by developers and in the GitHub Actions CI environment (see page 2.1 for CI infrastructure details).

**Testing Framework Architecture**

```mermaid
graph TD
    subgraph "Test Categories"
        Documentation["00-documentation<br/>Doxygen + ReadTheDocs"]
        CompileBase["01-compile-base<br/>Native/MSP430 platforms"]
        CompileARM["02-compile-arm-ports<br/>ARM-based platforms"]
        RPLTests["03-rpl-*/04-*/etc.<br/>Network simulations"]
        Renode["04-renode-simulation<br/>Hardware emulation"]
    end
    
    subgraph "Test Infrastructure"
        CompileTest["Makefile.compile-test<br/>Compilation orchestration"]
        SimTest["Makefile.simulation-test<br/>Cooja test runner"]
        CheckScript["check-test.sh<br/>Result validation"]
    end
    
    subgraph "Test Execution Flow"
        MainMakefile["tests/Makefile"]
        MainMakefile --> Documentation
        MainMakefile --> CompileBase
        MainMakefile --> CompileARM
        MainMakefile --> RPLTests
        MainMakefile --> Renode
        
        CompileBase --> CompileTest
        CompileARM --> CompileTest
        RPLTests --> SimTest
        
        Documentation --> Summary["summary files"]
        CompileBase --> Summary
        CompileARM --> Summary
        RPLTests --> Summary
        Renode --> Summary
        
        Summary --> CheckScript
    end
```

**Test Types:**

| Test Type | Directory Pattern | Purpose | Key Files |
|-----------|------------------|---------|-----------|
| Documentation | `00-documentation/` | Validate Doxygen and ReadTheDocs builds | `Doxyfile`, `conf.py` |
| Compilation | `01-compile-base/`, `02-compile-arm-ports/` | Verify code compiles for all platforms | `Makefile.compile-test` |
| Network Simulation | `03-*`, `05-*`, etc. | Test protocols in Cooja simulator | `*.csc`, `Makefile.simulation-test` |
| Hardware Emulation | `04-renode-simulation/` | Test on Renode hardware emulator | `*.robot` files |
| Static Analysis | Scheduled in CI | CodeQL security scanning | `codeql.yml` |

Sources: [tests/Makefile:28-41](), [tests/Makefile.compile-test:28-99](), [tests/Makefile.simulation-test:30-78](), [tests/00-documentation/Makefile:42-76]()

## Test Directory Structure

Each test category resides in a numbered directory following the pattern `??-<test-name>`. The main `tests/Makefile` discovers all directories matching `??-*` and aggregates their results.

**Directory Layout and Test Orchestration**

```mermaid
graph TD
    TestsDir["tests/"]
    
    TestsDir --> MainMakefile["Makefile<br/>(discovers ??-* dirs)"]
    TestsDir --> CompileTestLib["Makefile.compile-test<br/>(shared infrastructure)"]
    TestsDir --> SimTestLib["Makefile.simulation-test<br/>(Cooja runner)"]
    TestsDir --> CheckScript["check-test.sh<br/>(validates results)"]
    
    TestsDir --> Doc["00-documentation/"]
    TestsDir --> Base["01-compile-base/"]
    TestsDir --> ARM["02-compile-arm-ports/"]
    TestsDir --> RPL["03-rpl-lite/, 04-*, etc."]
    TestsDir --> Renode["04-renode-simulation/"]
    
    Doc --> DocMake["Makefile<br/>runs Doxygen + Sphinx"]
    Doc --> DocSum["summary"]
    
    Base --> BaseMake["Makefile<br/>includes Makefile.compile-test"]
    Base --> BaseSum["summary"]
    
    ARM --> ARMMake["Makefile<br/>includes Makefile.compile-test"]
    ARM --> ARMSum["summary"]
    ARM --> SizeLog["sizes.log<br/>(binary size tracking)"]
    
    RPL --> RPLSim["*.csc<br/>(Cooja simulation files)"]
    RPL --> RPLMake["Makefile<br/>includes Makefile.simulation-test"]
    RPL --> RPLSum["summary"]
    
    Renode --> RenScript["*.sh<br/>(test scripts)"]
    Renode --> RenRobot["*.robot<br/>(Robot Framework tests)"]
    Renode --> RenSum["summary"]
    
    MainMakefile --> AggSum["summary<br/>(aggregated from all tests)"]
```

The test discovery pattern in [tests/Makefile:28-29]() uses `TESTS=$(wildcard ??-*)` to automatically find all test directories, and [tests/Makefile:36-37]() concatenates individual summary files into the main summary.

Sources: [tests/Makefile:28-41](), [tests/02-compile-arm-ports/Makefile:3](), [tests/Makefile.simulation-test:30-33]()

## Test Types

### Compilation Tests

Compilation tests verify that examples build successfully for all supported platforms. They use the shared `Makefile.compile-test` infrastructure to parallelize builds and collect results.

**Compilation Test Flow**

```mermaid
flowchart LR
    subgraph "Makefile.compile-test Pipeline"
        Examples["EXAMPLES variable<br/>(dir/target:DEFINE=val)"]
        Examples --> Parse["Parse into _example,<br/>_target, _defines"]
        Parse --> Parallel["Parallel compilation<br/>make -j$(CPUS)"]
        Parallel --> Success["Build succeeds"]
        Parallel --> Fail["Build fails"]
        Success --> Summary["summary file<br/>(empty if all pass)"]
        Fail --> Summary2["Append failure to summary"]
    end
    
    subgraph "Example Format"
        ExFormat["hello-world/zoul:BOARD=firefly"]
        ExFormat --> ExDir["example dir:<br/>hello-world"]
        ExFormat --> ExTgt["target:<br/>zoul"]
        ExFormat --> ExDef["defines:<br/>BOARD=firefly"]
    end
```

The compilation infrastructure in [tests/Makefile.compile-test:62-86]() parses each example specification, determines the number of CPU cores with `nproc` [tests/Makefile.compile-test:31-40](), and runs builds in parallel using `make -j$(CPUS)`.

#### Base Compilation Tests (01-compile-base)

Tests native platform and MSP430-based platforms (sky, z1). Includes additional CLANG warnings on non-macOS systems [tests/01-compile-base/Makefile:11-16]().

**Key Examples Tested:**
- Basic examples: `hello-world/native`, `hello-world/z1`
- Network stacks: `rpl-border-router/native`, `nullnet/sky`
- Application protocols: `mqtt-client/native`, `coap/coap-example-client/native`
- Libraries: `libs/logging/native`, `libs/data-structures/native`
- DTLS variants: LwM2M with PSK and certificate-based DTLS [tests/01-compile-base/Makefile:42-43]()
- Tools: `serial-io/native` [tests/01-compile-base/Makefile:18-26]()

Sources: [tests/01-compile-base/Makefile:31-62](), [tests/Makefile.compile-test:62-86]()

#### ARM Platform Compilation Tests (02-compile-arm-ports)

Comprehensive testing of ARM Cortex-M platforms with extensive board variant coverage.

**Platform Coverage:**
- **TI CC26xx/CC13xx**: SimpleLink SDK platforms (cc2650, cc1310, cc1350, cc1352p, cc1352r, cc26x2r1)
- **Nordic nRF52**: nRF52840 DK/Dongle, nRF5340 application/network cores
- **Zolertia**: Zoul (Firefly, Orion, Remote), OpenMote variants
- **Silicon Labs**: Gecko EFR32 (brd4162a, brd4166a)
- **Sub-GHz**: CC1200 radio configurations [tests/02-compile-arm-ports/Makefile:83-84]()

**Special Configurations Tested:**
- TSCH with security: `MAKE_WITH_SECURITY=1` [tests/02-compile-arm-ports/Makefile:58]()
- Orchestra autonomous scheduling: `MAKE_WITH_ORCHESTRA=1` [tests/02-compile-arm-ports/Makefile:58]()
- Native USB: `NRF_NATIVE_USB=1` [tests/02-compile-arm-ports/Makefile:105-107]()
- TrustZone: nRF5340 TrustZone examples [tests/02-compile-arm-ports/Makefile:163]()

Sources: [tests/02-compile-arm-ports/Makefile:56-189]()

### Out-of-Tree Build Testing

The framework verifies that Contiki-NG can be used as an external library from projects outside the source tree, which is critical for application developers.

**Out-of-Tree Test Process**

```mermaid
flowchart TD
    Start["OUT_OF_TREE_TEST=1"] --> CheckCI{"CI environment?"}
    CheckCI -->|Yes| FixedDir["OUT_OF_TREE_BASE=$HOME<br/>(fixed for ccache hits)"]
    CheckCI -->|No| TempDir["OUT_OF_TREE_BASE=$(mktemp -d)<br/>(temporary directory)"]
    
    FixedDir --> CreateBase["Create out-of-tree-tests/"]
    TempDir --> CreateBase
    
    CreateBase --> CopyEx["Copy examples/hello-world/<br/>to OUT_OF_TREE_EXAMPLESDIR"]
    CopyEx --> ModMakefile["perl -pi -e 's|^CONTIKI =.*|CONTIKI = $(CONTIKI_DIR)|'<br/>Modify Makefile"]
    ModMakefile --> Build["Build OUT_OF_TREE_EXAMPLES:<br/>hello-world/native, zoul, etc."]
    Build --> Cleanup{"CI?"}
    Cleanup -->|No| Remove["rm -rf OUT_OF_TREE_BASE"]
    Cleanup -->|Yes| Keep["Keep for artifacts"]
    Remove --> InTreeTests["Run OUT_OF_TREE_TEST=0"]
    Keep --> InTreeTests
```

The test is controlled by the `OUT_OF_TREE_TEST` variable [tests/02-compile-arm-ports/Makefile:6]() and uses conditional logic to determine directory placement based on the `CI` environment variable [tests/02-compile-arm-ports/Makefile:5-19](). The Makefile modification uses Perl to update the `CONTIKI` path [tests/02-compile-arm-ports/Makefile:41]().

**Out-of-Tree Examples:**
```
hello-world/native
hello-world/zoul
hello-world/openmote
hello-world/cc26x0-cc13x0
hello-world/simplelink:BOARD=launchpad/cc26x2r1
hello-world/simplelink:BOARD=sensortag/cc2650
```

Sources: [tests/02-compile-arm-ports/Makefile:5-52]()

### Simulation Tests

Simulation tests validate network protocol behavior and application functionality using the Cooja network simulator and Renode hardware emulator.

#### Cooja Simulation Tests

Cooja tests run headless simulations defined in `.csc` (Cooja Simulation Configuration) files using the Gradle-based Cooja build system.

**Cooja Test Infrastructure**

```mermaid
flowchart TD
    subgraph "Makefile.simulation-test"
        TestDir["Test directory<br/>(e.g., 03-rpl-lite/)"]
        TestDir --> Discovery["Discover *.csc files<br/>TESTS=$(wildcard ??-*.csc)"]
        Discovery --> Params["Set test parameters<br/>BASESEED, RUNCOUNT"]
        Params --> GradleRun["Run Gradle wrapper:<br/>gradlew run --args='--no-gui'"]
    end
    
    subgraph "Cooja Execution"
        GradleRun --> CoojaJava["Cooja (Java)"]
        CoojaJava --> CompileMotes["Compile mote firmware<br/>(ContikiMoteType)"]
        CompileMotes --> LoadSim["Load simulation from .csc"]
        LoadSim --> RunSim["Execute simulation"]
        RunSim --> TestLog["Output to *.testlog"]
    end
    
    subgraph "Result Validation"
        TestLog --> CheckSuccess{"TEST OK in log?"}
        CheckSuccess -->|No| AppendSummary["Append to summary file"]
        CheckSuccess -->|Yes| Pass["Test passes"]
    end
```

The simulation test infrastructure is defined in [tests/Makefile.simulation-test:1-81](). Key components:

- **Test Discovery**: [tests/Makefile.simulation-test:32-33]() finds all `.csc` files matching `??-*.csc`
- **Random Seed Control**: `BASESEED` and `RUNCOUNT` variables allow multiple runs with different seeds [tests/Makefile.simulation-test:36-38]()
- **Gradle Execution**: [tests/Makefile.simulation-test:64-68]() runs Cooja with `--no-gui --contiki=$(CONTIKI) --logdir=... --random-seed=$$SEED`
- **Result Checking**: Test passes if no `summary` file is created [tests/Makefile.simulation-test:73-77]()

**Example Simulation Test:**
```
# Run simulation test
cd tests/03-rpl-lite
make summary

# Run with specific seed and count
make summary BASESEED=42 RUNCOUNT=5
```

Sources: [tests/Makefile.simulation-test:1-81](), [tools/docker/files/cooja:14]()

#### Renode Simulation Tests

Renode tests provide hardware-in-the-loop emulation for ARM platforms using the Robot Framework test syntax.

**Renode Test Structure**

```mermaid
flowchart LR
    subgraph "Renode Test Execution"
        ShScript["*.sh test script"]
        ShScript --> RenodeTest["renode-test --show-log"]
        RenodeTest --> RobotFile["*.robot<br/>(Robot Framework test)"]
        RobotFile --> RenodeCore["Renode emulator"]
        RenodeCore --> Platform["Emulated platform<br/>(e.g., cc2538dk)"]
        Platform --> TestResult["Test result"]
    end
```

Example from [tests/04-renode-simulation/01-rpl-udp.sh:1-3]():
```bash
#!/bin/sh -e
renode-test --show-log ../../examples/rpl-udp/rpl-udp.robot
```

The test uses the `RUN_FILE` mechanism [tests/04-renode-simulation/Makefile:4]() to execute the shell script after compilation. The Robot Framework files (`.robot`) define test scenarios, assertions, and expected outputs.

Sources: [tests/04-renode-simulation/Makefile:1-11](), [tests/04-renode-simulation/01-rpl-udp.sh:1-3]()

### Documentation Tests

Documentation tests ensure that API documentation (Doxygen) and user guides (ReadTheDocs/Sphinx) build without errors or warnings.

**Documentation Test Flow**

```mermaid
flowchart TD
    subgraph "00-documentation Test"
        DocTest["tests/00-documentation/Makefile"]
        DocTest --> Doxygen["make -C tools/doxygen"]
        DocTest --> ReadTheDocs["make -C tools/readthedocs"]
        
        Doxygen --> DoxyLog["doxygen.log"]
        Doxygen --> DoxyErr["doxygen.err"]
        
        ReadTheDocs --> RTDLog["readthedocs.log"]
        ReadTheDocs --> RTDErr["readthedocs.err"]
        
        DoxyLog --> CheckEmpty{"Files empty?"}
        DoxyErr --> CheckEmpty
        RTDLog --> CheckEmpty
        RTDErr --> CheckEmpty
        
        CheckEmpty -->|Yes| Pass["TEST OK"]
        CheckEmpty -->|No| Fail["TEST FAIL<br/>(append to summary)"]
    end
```

The documentation test infrastructure in [tests/00-documentation/Makefile:42-76]() runs both documentation systems and checks for errors:

1. **Doxygen**: Generates API documentation from code comments using [tools/doxygen/Doxyfile:1-1500](). Configuration includes:
   - Project name: `Contiki-NG` [tools/doxygen/Doxyfile:45]()
   - Optimize for C: `OPTIMIZE_OUTPUT_FOR_C = YES` [tools/doxygen/Doxyfile:290]()
   - Custom styling: `doxygen-awesome.css` [tools/doxygen/doxygen-awesome.css:1-2138]()

2. **ReadTheDocs**: Builds user documentation with Sphinx using configuration from `.readthedocs.yaml` [.readthedocs.yaml:1-23]() and requirements from [tools/docker/files/rtd_requirements.txt:1-7]()

**Test Success Criteria:**
- `doxygen.err` must be empty (no warnings) [tests/00-documentation/Makefile:54-58]()
- `doxygen.log` must be empty (no warnings) [tests/00-documentation/Makefile:59-63]()
- `readthedocs.err` must be empty [tests/00-documentation/Makefile:64-68]()

Sources: [tests/00-documentation/Makefile:42-76](), [tools/doxygen/Doxyfile:1-1500](), [.readthedocs.yaml:1-23]()

### Static Analysis (CodeQL)

CodeQL performs deep semantic analysis to detect security vulnerabilities and code quality issues. It runs on a scheduled basis rather than for every commit.

**CodeQL Workflow**

```mermaid
flowchart TD
    subgraph "CodeQL Analysis Pipeline"
        Schedule["Scheduled trigger<br/>cron: '0 3 * * *'"]
        Schedule --> Container["Microsoft CodeQL container"]
        Container --> Checkout["Checkout with LFS"]
        Checkout --> InstallARM["Install arm-none-eabi-gcc"]
        InstallARM --> InitCodeQL["Initialize CodeQL<br/>language: cpp"]
        InitCodeQL --> BuildScript["Run codeql-buildscript.sh"]
        BuildScript --> Analyze["Perform CodeQL Analysis<br/>queries: security-and-quality"]
        Analyze --> Filter["Filter unwanted warnings<br/>filter-sarif"]
        Filter --> Upload["Upload SARIF to<br/>GitHub Security tab"]
    end
```

The CodeQL workflow in [.github/workflows/codeql.yml:1-147]() includes:

- **Scheduling**: Runs daily at 3 AM UTC [.github/workflows/codeql.yml:17-18]()
- **Query Pack**: Uses `security-and-quality` queries [.github/workflows/codeql.yml:84]()
- **Filtering**: Excludes low-severity issues and third-party code [.github/workflows/codeql.yml:110-133]():
  ```
  -**:cpp/fixme-comment
  -**:cpp/poorly-documented-function
  -**:cpp/use-of-goto
  -**/third*party/**
  -**/external/**
  ```
- **Upload**: Results appear in GitHub's Security tab [.github/workflows/codeql.yml:135-139]()

The analysis provides findings on:
- Memory safety issues
- Integer overflow/underflow
- Resource leaks
- Security vulnerabilities

Sources: [.github/workflows/codeql.yml:1-147]()

## Test Infrastructure Components

### Makefile.compile-test

The shared compilation test infrastructure provides parallelization, error handling, and result aggregation for all compilation tests.

**Key Features:**

| Feature | Implementation | Purpose |
|---------|----------------|---------|
| CPU Detection | `CPUS := $(shell nproc)` [tests/Makefile.compile-test:34-36]() | Auto-detect parallelism |
| Quiet Mode | `V ?= 1`, `Q ?= @` [tests/Makefile.compile-test:43-46]() | Reduce output noise |
| Error Logging | `WERROR=1` [tests/Makefile.compile-test:54]() | Treat warnings as errors |
| Binary Sizing | `BINARY_SIZE_LOGFILE` [tests/Makefile.compile-test:48-51]() | Track code size |
| Format Parsing | Delimiters for `:`, `=`, `\`, `"` [tests/Makefile.compile-test:64-69]() | Parse complex example specs |

**Example Specification Parsing:**

The format `example/target:DEFINE1=val1:DEFINE2=val2` is parsed using delimiter substitution [tests/Makefile.compile-test:64-72]():
```makefile
DELIMIT1 := __@__    # Replaces :
DELIMIT2 := _@-@_    # Replaces =
DELIMIT3 := _@_@_    # Replaces "
DELIMIT4 := _@@@_    # Replaces \
```

This allows complex build configurations like:
```
hello-world/zoul:BOARD=firefly-reva:DEFINES=ZOUL_CONF_USE_CC1200_RADIO=1,CC1200_CONF_802154G=1
```

Sources: [tests/Makefile.compile-test:1-106]()

### Makefile.simulation-test

The Cooja simulation test infrastructure handles multiple simulation runs with different random seeds.

**Simulation Loop:**

```mermaid
flowchart LR
    Start["BASESEED=1, RUNCOUNT=1"] --> Loop{"For SEED in<br/>BASESEED..<br/>BASESEED+RUNCOUNT"}
    Loop --> RunGradle["$(GRADLE) run<br/>--random-seed=$$SEED"]
    RunGradle --> Check{"Success?"}
    Check -->|No| AppendFail["Echo 'TEST FAIL' >> summary"]
    Check -->|Yes| NextSeed["Next seed"]
    AppendFail --> NextSeed
    NextSeed --> Loop
    Loop -->|Done| Complete["All runs complete"]
```

The bash loop in [tests/Makefile.simulation-test:64-68]() executes:
```bash
for (( SEED=$(BASESEED); SEED < $$(( $(BASESEED) + $(RUNCOUNT) )); SEED++ )); do
  $(GRADLE) run --args="--no-gui --contiki=$(CONTIKI) --random-seed=$$SEED ..." || \
    echo "TEST FAIL: $^ seed $$SEED" >> summary
done
```

**Gradle Configuration:**
- Uses `--no-watch-fs --parallel --build-cache` for performance [tests/Makefile.simulation-test:66]()
- Caches build artifacts in `tools/cooja/.gradle_home` [.github/workflows/build.yml:187-191]()
- Disables print directory to avoid log pollution [tests/Makefile.simulation-test:53-58]()

Sources: [tests/Makefile.simulation-test:1-81](), [.github/workflows/build.yml:184-191]()

### Test Result Checking (check-test.sh)

The `check-test.sh` script validates that tests completed successfully by examining the summary file.

**Result Validation Logic:**

```mermaid
flowchart TD
    CheckScript["./tests/check-test.sh <test-dir>"]
    CheckScript --> FindSummary["Look for summary file"]
    FindSummary --> Exists{"summary exists?"}
    Exists -->|No| Pass["All tests passed"]
    Exists -->|Yes| HasContent{"summary has content?"}
    HasContent -->|No| Pass2["All tests passed"]
    HasContent -->|Yes| Fail["Test failures detected<br/>Display summary<br/>Exit 1"]
```

The script is referenced in the CI workflow at [.github/workflows/build.yml:206]() where it's called after test execution to determine if the CI job should fail.

Sources: [.github/workflows/build.yml:194-206]()

## Running Tests

### Local Execution

**Run all tests:**
```bash
cd tests
make run
```

This executes `make clean` followed by `make summary` [tests/Makefile:33-34](), which runs all `??-*` test directories.

**Run specific test category:**
```bash
cd tests/01-compile-base
make summary
```

**Run with custom configuration:**
```bash
# Limit CPU cores
make summary NUMCORES=4

# Run multiple simulation iterations
cd tests/03-rpl-lite
make summary BASESEED=1 RUNCOUNT=10

# Enable CLANG warnings
cd tests/01-compile-base
make summary CLANG_WARNINGS=1
```

Sources: [tests/Makefile:33-41](), [tests/Makefile.compile-test:31-40]()

### CI Environment

The CI environment is configured in [.github/workflows/build.yml:1-232]() with the following test matrix:

**Test Matrix Configuration:**

```yaml
matrix:
  os: [ ubuntu-latest, macos-15-intel ]
  test: [ documentation, compile-base, compile-arm-ports, 
          rpl-lite, rpl-classic, renode-simulation, 
          simulation-base, ipv6, ieee802154, tun-rpl-br, 
          script-base, native-runs, ipv6-nbr, 
          coap-lwm2m, packet-parsing ]
```

**Platform-Specific Exclusions:**

The matrix excludes certain test/OS combinations [.github/workflows/build.yml:40-61]():
- Renode tests only on Linux (more CI runners)
- ARM compilation only on Linux (no `arm-none-eabi-gcc` on macOS)
- Simulation tests with known issues excluded from macOS

**CI Execution Flow:**

```mermaid
flowchart TD
    subgraph "GitHub Actions Job"
        Trigger["Push/PR to develop/master"]
        Trigger --> Checkout["Checkout with LFS"]
        Checkout --> DockerHash["Calculate Docker hash<br/>print-dockerhash.sh"]
        DockerHash --> TryPull{"Docker image<br/>exists?"}
        TryPull -->|Yes| UseImage["Pull and use image"]
        TryPull -->|No| BuildImage["Build image<br/>docker build tools/docker"]
        UseImage --> SetupCache["Setup ccache<br/>max-size: 160M"]
        BuildImage --> Push{"Push event on<br/>contiki-ng/contiki-ng?"}
        Push -->|Yes| PushImage["Push to DockerHub"]
        Push -->|No| NoUpload["Continue without push"]
        PushImage --> SetupCache
        NoUpload --> SetupCache
        SetupCache --> SetupCooja["Cache Cooja artifacts<br/>keyed on COOJA_COMMIT"]
        SetupCooja --> RunTest["docker run ... cimake -C tests/??-${{matrix.test}}"]
        RunTest --> CheckResult["./tests/check-test.sh"]
    end
```

**Docker Image Management:**

The Docker image hash is calculated from the contents of `tools/docker/` [.github/workflows/build.yml:108-113](). If the image doesn't exist on DockerHub, it's built and optionally pushed for future reuse.

**Caching Strategy:**
- **ccache**: Compilation cache, max 160M per test [.github/workflows/build.yml:176-180]()
- **Cooja Gradle**: Build cache keyed on Cooja commit hash [.github/workflows/build.yml:184-191]()
- **Docker image**: Tagged with content hash for efficient reuse

Sources: [.github/workflows/build.yml:1-232]()

## Test Configuration

### Adding New Tests

To add a new test to an existing category, add the test to the `EXAMPLES` variable in the category's Makefile:

```
EXAMPLES = \
hello-world/native \
hello-world/z1 \
your-new-test/platform[:MAKE_VAR=VALUE]
```

The format follows the pattern `example-directory/platform[:MAKE_VAR=VALUE]`, where:
- `example-directory` is the directory relative to `examples/`
- `platform` is the target platform
- Optional `:MAKE_VAR=VALUE` specifies additional Makefile variables

Sources: [tests/01-compile-base/Makefile:31-62](), [tests/02-compile-arm-ports/Makefile:56-145]()

### Platform-Specific Testing

Different platforms may have specific configuration requirements or limitations. The framework supports excluding certain platforms using `PLATFORMS_EXCLUDE`:

```
# Example from dht11 test
PLATFORMS_EXCLUDE += sky z1
PLATFORMS_EXCLUDE += native
```

This excludes platforms that are missing required hardware or functionality.

Sources: [examples/dev/dht11/Makefile:8-12]()

## Summary Generation

Test results are collected in summary files within each test directory and then concatenated into a main summary file.

```
tests/01-compile-base/summary
tests/02-compile-arm-ports/summary
...
tests/summary (consolidated)
```

The summary file contains the results of each individual test, making it easy to identify failures.

Sources: [tests/Makefile:36-37]()

## Static Analysis with scan-build

The testing framework includes integration with LLVM's scan-build static analyzer, which can detect potential bugs:

```
cd tests
make scan-build
```

This runs static analysis on a subset of examples.

Sources: [tests/Makefile:45-46](), [tests/scan_build/Makefile:1-7]()

## Binary Size Tracking

For ARM-based tests, the framework can log binary sizes to track code size over time:

```
# Binary size logfile
BINARY_SIZE_LOGFILE = $(CURDIR)/sizes.log
```

This helps monitor the impact of changes on binary size, which is crucial for resource-constrained devices.

Sources: [tests/02-compile-arm-ports/Makefile:3]()

---

# Page: Network Stack

# Network Stack

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [arch/cpu/gecko/dev/efr32-radio.c](arch/cpu/gecko/dev/efr32-radio.c)
- [arch/dev/radio/cc1200/cc1200.c](arch/dev/radio/cc1200/cc1200.c)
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



The Contiki-NG network stack is a modular, configurable IPv6 protocol stack designed for resource-constrained IoT devices. It uses a plugin-based architecture where each layer can be swapped at compile time through the NETSTACK abstraction. This page explains the overall architecture, layer interactions, and configuration mechanisms.

For detailed information on specific layers, see:
- [IPv6 and 6LoWPAN (page 3.1)](#3.1) - uIP implementation and header compression
- [MAC Layer Protocols (page 3.2)](#3.2) - TSCH and CSMA implementations
- [Routing Protocols (page 3.3)](#3.3) - RPL-Classic, RPL-Lite, and Orchestra
- [Border Router (page 3.4)](#3.4) - Native border router implementation

## NETSTACK Abstraction

The NETSTACK abstraction defines a set of interfaces and macros that allow different protocol implementations to be selected at compile time. Each layer exposes a driver structure with standardized function pointers.

### NETSTACK Layer Definitions

The core NETSTACK components are defined as global driver structures:

| Layer | Macro | Driver Structure Type | Selection Variable |
|-------|-------|-----------------------|-------------------|
| Routing | `NETSTACK_ROUTING` | `struct routing_driver` | `MAKE_ROUTING` |
| Network | `NETSTACK_NETWORK` | `struct network_driver` | `MAKE_NET` |
| MAC | `NETSTACK_MAC` | `struct mac_driver` | `MAKE_MAC` |
| Framer | `NETSTACK_FRAMER` | `struct framer` | `NETSTACK_CONF_FRAMER` |
| Radio | `NETSTACK_RADIO` | `struct radio_driver` | `NETSTACK_CONF_RADIO` |

**NETSTACK Layer Selection Diagram**

```mermaid
graph TD
    MakefileVars["Makefile Variables:<br/>MAKE_ROUTING<br/>MAKE_NET<br/>MAKE_MAC"]
    
    NetstackH["os/net/netstack.h"]
    
    MakefileVars -->|"Configure"| NetstackH
    
    NetstackH --> RoutingDef["NETSTACK_ROUTING =<br/>rpl_lite_driver or<br/>rpl_classic_driver or<br/>nullrouting_driver"]
    
    NetstackH --> NetworkDef["NETSTACK_NETWORK =<br/>sicslowpan_driver or<br/>nullnet_driver"]
    
    NetstackH --> MacDef["NETSTACK_MAC =<br/>tschmac_driver or<br/>csma_driver or<br/>nullmac_driver"]
    
    NetstackH --> FramerDef["NETSTACK_FRAMER =<br/>framer_802154"]
    
    NetstackH --> RadioDef["NETSTACK_RADIO =<br/>platform_specific_driver"]
```

Sources: [os/net/netstack.h:44-97]()

### Driver Structure Interfaces

Each NETSTACK layer implements a standard driver interface:

**Network Driver Interface**
```c
struct network_driver {
  char *name;
  void (*init)(void);           /* Initialize network driver */
  void (*input)(void);          /* Callback for incoming packet in packetbuf */
  uint8_t (*output)(const linkaddr_t *localdest); /* Output from uipbuf */
};
```

**MAC Driver Interface**
```c
struct mac_driver {
  char *name;
  void (*init)(void);
  void (*send)(mac_callback_t sent_callback, void *ptr);
  void (*input)(void);
  int (*on)(void);
  int (*off)(void);
  int (*max_payload)(void);
};
```

Sources: [os/net/netstack.h:112-126](), [os/net/mac/mac.h:60-78]()

## Modular Stack Architecture

The network stack layers interact through well-defined interfaces, allowing different implementations to be mixed and matched.

**Stack Component Interactions**

```mermaid
graph TB
    subgraph "Application Process"
        AppProc["application_process"]
    end
    
    subgraph "Network Process"
        TcpipProc["tcpip_process"]
    end
    
    subgraph "NETSTACK Layers"
        Routing["NETSTACK_ROUTING<br/>{.init, .root_start,<br/>.ext_header_update}"]
        Network["NETSTACK_NETWORK<br/>(sicslowpan_driver)<br/>{.init, .input, .output}"]
        Mac["NETSTACK_MAC<br/>(tschmac_driver or csma_driver)<br/>{.init, .send, .input}"]
        Framer["NETSTACK_FRAMER<br/>(framer_802154)<br/>{.create, .parse}"]
        Radio["NETSTACK_RADIO<br/>{.init, .transmit, .read}"]
    end
    
    AppProc -->|"process_post"| TcpipProc
    TcpipProc -->|"calls .output"| Routing
    Routing -->|"calls .output"| Network
    Network -->|"calls .send"| Mac
    Mac -->|"calls .create"| Framer
    Framer --> Radio
    
    Radio -->|"interrupt"| Mac
    Mac -->|"calls .input"| Network
    Network -->|"process_post"| TcpipProc
    TcpipProc -->|"process_post"| AppProc
```

Sources: [os/net/netstack.h:128-132](), [os/net/ipv6/tcpip.c:135-192]()

## Stack Initialization Sequence

The network stack is initialized during system startup in `contiki-main.c`. The initialization follows a specific order to ensure dependencies are satisfied.

**Initialization Sequence in main()**

```mermaid
sequenceDiagram
    participant Main as "main()"
    participant Platform as "platform_init_stage_two()"
    participant Radio as "NETSTACK_RADIO.init()"
    participant MAC as "NETSTACK_MAC.init()"
    participant Network as "NETSTACK_NETWORK.init()"
    participant Tcpip as "tcpip_process"
    participant Routing as "NETSTACK_ROUTING.init()"
    
    Main->>Platform: platform_init_stage_two()
    Platform-->>Main: return
    
    Main->>Radio: NETSTACK_RADIO.init()
    Note over Radio: Initialize radio hardware
    Radio-->>Main: return
    
    Main->>MAC: NETSTACK_MAC.init()
    Note over MAC: Initialize MAC protocol<br/>(TSCH or CSMA)
    MAC-->>Main: return
    
    Main->>Network: NETSTACK_NETWORK.init()
    Note over Network: Initialize sicslowpan<br/>or nullnet
    Network-->>Main: return
    
    Main->>Tcpip: process_start(&tcpip_process, NULL)
    Note over Tcpip: Start TCP/IP process<br/>Initialize uIP
    
    Tcpip->>Routing: NETSTACK_ROUTING.init()
    Note over Routing: Initialize RPL-Lite/Classic<br/>or nullrouting
```

Sources: [os/contiki-main.c:198-227](), [os/net/ipv6/tcpip.c:432-460]()

### Layer Initialization Details

Each layer performs specific initialization tasks:

**Radio Layer** (`NETSTACK_RADIO.init()`)
- Configure radio hardware
- Set default channel and PAN ID
- Initialize packet buffers

**MAC Layer** (`NETSTACK_MAC.init()`)
- TSCH: Initialize schedule, queues, and timeslot timing
- CSMA: Initialize neighbor queues and backoff parameters
- Register framer functions

**Network Layer** (`NETSTACK_NETWORK.init()`)
- sicslowpan: Initialize fragmentation buffers and compression contexts
- Register input callback from MAC layer

**TCP/IP Process** (`tcpip_process`)
- Call `uip_init()` to initialize IPv6 stack
- Initialize ICMPv6, UDP, TCP structures
- Start periodic timer for connection maintenance

Sources: [os/net/ipv6/uip6.c:387-416](), [os/net/mac/tsch/tsch.c:1044-1134](), [os/net/ipv6/sicslowpan.c:1713-1745]()

## Packet Flow Through Stack

Understanding how packets traverse the network stack is essential for debugging and optimization. The flow differs for input (receive) and output (transmit) paths.

### Input Path (Packet Reception)

**Packet Input Flow from Radio to Application**

```mermaid
flowchart TD
    RadioInt["Radio Interrupt:<br/>NETSTACK_RADIO.pending_packet()"]
    
    RadioInt --> TschSlot["tsch_rx_slot() or<br/>csma_driver.input()"]
    
    TschSlot --> FrameParse["framer_802154.parse()<br/>Parse 802.15.4 header"]
    
    FrameParse --> MacInput["NETSTACK_MAC.input()<br/>Copy to packetbuf"]
    
    MacInput --> NetInput["NETSTACK_NETWORK.input()<br/>sicslowpan_input()"]
    
    NetInput --> Reassemble{"Fragmented?"}
    
    Reassemble -->|"Yes"| ReassembleFrag["Reassemble fragments<br/>copy_frags2uip()"]
    Reassemble -->|"No"| Decompress
    
    ReassembleFrag --> Decompress["Decompress headers<br/>uncompress_hdr_iphc()"]
    
    Decompress --> PostTcpip["process_post(&tcpip_process,<br/>PACKET_INPUT, NULL)"]
    
    PostTcpip --> TcpipProc["tcpip_process:<br/>packet_input()"]
    
    TcpipProc --> UipInput["uip_input()<br/>Process IPv6 packet"]
    
    UipInput --> ProtoCheck{"Protocol?"}
    
    ProtoCheck -->|"UDP"| UdpDeliver["Deliver to UDP app<br/>tcpip_event"]
    ProtoCheck -->|"TCP"| TcpDeliver["Deliver to TCP app<br/>tcpip_event"]
    ProtoCheck -->|"ICMPv6"| IcmpHandle["Handle ICMPv6<br/>(ND6, RPL, etc)"]
```

Sources: [os/net/mac/tsch/tsch-slot-operation.c:493-530](), [os/net/ipv6/sicslowpan.c:1536-1621](), [os/net/ipv6/tcpip.c:166-191]()

### Output Path (Packet Transmission)

**Packet Output Flow from Application to Radio**

```mermaid
flowchart TD
    AppSend["Application:<br/>udp_send() or tcp_send()"]
    
    AppSend --> UipOutput["uip_process(UIP_UDP_SEND)<br/>Build IPv6 packet in uip_buf"]
    
    UipOutput --> TcpipOutput["tcpip_ipv6_output()"]
    
    TcpipOutput --> RoutingOutput["NETSTACK_ROUTING.ext_header_update()<br/>Add RPL hop-by-hop header"]
    
    RoutingOutput --> NetworkOutput["NETSTACK_NETWORK.output()<br/>sicslowpan_output()"]
    
    NetworkOutput --> Compress["compress_hdr_iphc()<br/>Compress IPv6 header"]
    
    Compress --> Fragment{"Packet > MAC MTU?"}
    
    Fragment -->|"Yes"| FragmentPkt["Fragment into<br/>multiple frames"]
    Fragment -->|"No"| SingleFrame["Single frame"]
    
    FragmentPkt --> MacSend
    SingleFrame --> MacSend["NETSTACK_MAC.send()<br/>Copy to packetbuf"]
    
    MacSend --> FrameCreate["framer_802154.create()<br/>Add 802.15.4 header"]
    
    FrameCreate --> MacTx{"MAC protocol?"}
    
    MacTx -->|"TSCH"| TschQueue["tsch_queue_add_packet()<br/>Queue for timeslot"]
    MacTx -->|"CSMA"| CsmaQueue["csma_output_packet()<br/>Queue for neighbor"]
    
    TschQueue --> RadioTx["NETSTACK_RADIO.transmit()<br/>Transmit over radio"]
    CsmaQueue --> RadioTx
```

Sources: [os/net/ipv6/tcpip.c:107-133](), [os/net/ipv6/sicslowpan.c:1310-1428](), [os/net/mac/tsch/tsch.c:978-1022]()

## Buffer Management

The network stack uses different buffers at different layers to minimize memory usage while supporting packet processing.

### Key Buffers in the Stack

**Buffer Usage Across Layers**

```mermaid
graph TB
    subgraph "Application Layer"
        AppBuf["Application buffer<br/>(user-defined)"]
    end
    
    subgraph "IPv6 Layer"
        UipBuf["uip_buf[UIP_BUFSIZE]<br/>Global IPv6 buffer<br/>Default: 1280 bytes"]
    end
    
    subgraph "6LoWPAN Layer"
        FragInfo["frag_info[]<br/>Reassembly contexts"]
        FragBuf["frag_buf[]<br/>Fragment storage"]
    end
    
    subgraph "MAC Layer"
        Packetbuf["packetbuf<br/>Single packet buffer<br/>~127 bytes"]
        Queuebuf["queuebuf[]<br/>Queued packet storage"]
    end
    
    AppBuf -->|"Copy"| UipBuf
    UipBuf -->|"Process"| FragInfo
    FragInfo --> FragBuf
    UipBuf -->|"Compress/Fragment"| Packetbuf
    Packetbuf -->|"Queue"| Queuebuf
```

Sources: [os/net/ipv6/uip.h:142-159](), [os/net/ipv6/sicslowpan.c:243-275](), [os/net/packetbuf.h:1-40]()

### Buffer Flow in Transmission

| Layer | Buffer | Operations | Size |
|-------|--------|------------|------|
| Application | User buffer | Application data | Variable |
| uIP | `uip_buf` | IPv6 packet construction | 1280 bytes |
| sicslowpan | `uip_buf` | Header compression, fragmentation | 1280 bytes |
| MAC | `packetbuf` | Single frame with headers | ~127 bytes |
| MAC Queue | `queuebuf` | Buffered packets awaiting transmission | 8 slots default |

Sources: [os/net/ipv6/uipbuf.c:1-100](), [os/net/queuebuf.c:1-80]()

## Layer Interaction Patterns

The network stack layers interact through specific patterns that enable modularity while maintaining efficiency.

### Callback Registration Pattern

Layers register callbacks with lower layers to receive notifications:

**MAC to Network Layer Callback**

```mermaid
sequenceDiagram
    participant Net as "sicslowpan_driver"
    participant Mac as "tschmac_driver"
    participant Radio as "NETSTACK_RADIO"
    
    Note over Net: Initialization phase
    Net->>Mac: Register sicslowpan_driver.input
    Mac->>Radio: Register interrupt handler
    
    Note over Radio: Packet arrives
    Radio->>Radio: Interrupt triggered
    Radio->>Mac: MAC interrupt handler
    Mac->>Mac: Process in tsch_rx_slot()
    Mac->>Net: Call sicslowpan_driver.input()
    Net->>Net: Process packet in sicslowpan_input()
```

Sources: [os/net/ipv6/sicslowpan.c:1713-1745](), [os/net/mac/tsch/tsch.c:1044-1134]()

### Process Communication Pattern

Upper layers use Contiki processes and events for asynchronous communication:

**tcpip_process Event Handling**

```mermaid
flowchart TD
    LowerLayer["Lower Layer<br/>(MAC, Network)"]
    
    LowerLayer -->|"process_post"| TcpipProc["tcpip_process"]
    
    TcpipProc --> EventHandler["PROCESS_THREAD:<br/>eventhandler()"]
    
    EventHandler --> EventType{"Event Type?"}
    
    EventType -->|"PACKET_INPUT"| PacketIn["packet_input():<br/>Call uip_input()"]
    
    EventType -->|"UDP_POLL"| UdpPoll["UDP periodic<br/>processing"]
    
    EventType -->|"TCP_POLL"| TcpPoll["TCP periodic<br/>processing"]
    
    PacketIn --> AppNotify["process_post to<br/>application"]
    UdpPoll --> AppNotify
    TcpPoll --> AppNotify
```

Sources: [os/net/ipv6/tcpip.c:316-432]()

## Configuration and Customization

The network stack's modularity allows extensive customization through compile-time configuration.

### Common Configuration Options

**Network Stack Configuration**

| Parameter | Default | Description | Location |
|-----------|---------|-------------|----------|
| `MAKE_NET` | `MAKE_NET_IPV6` | Network layer selection | Makefile |
| `MAKE_MAC` | `MAKE_MAC_TSCH` | MAC layer selection | Makefile |
| `MAKE_ROUTING` | `MAKE_ROUTING_RPL_LITE` | Routing protocol selection | Makefile |
| `UIP_CONF_BUFFER_SIZE` | 1280 | Size of uip_buf in bytes | contiki-conf.h |
| `QUEUEBUF_CONF_NUM` | 8 | Number of queue buffers | contiki-conf.h |
| `NBR_TABLE_CONF_MAX_NEIGHBORS` | 16 | Maximum neighbor table size | contiki-conf.h |
| `SICSLOWPAN_CONF_FRAG` | 1 | Enable 6LoWPAN fragmentation | contiki-conf.h |

Sources: [os/contiki-default-conf.h:38-120]()

### Makefile Configuration Example

To configure the network stack for a specific deployment:

```
# IPv6 with RPL-Lite routing and TSCH MAC
MAKE_NET = MAKE_NET_IPV6
MAKE_ROUTING = MAKE_ROUTING_RPL_LITE
MAKE_MAC = MAKE_MAC_TSCH

# Alternative: Minimal NullNet configuration
MAKE_NET = MAKE_NET_NULLNET
MAKE_ROUTING = MAKE_ROUTING_NULLROUTING
MAKE_MAC = MAKE_MAC_CSMA
```

The build system resolves these variables in [os/net/netstack.h:44-97]() to select the appropriate driver implementations.

## Network Stack Packet Flow

The following diagram illustrates the full path of a packet through the network stack, from application to radio (for outgoing) and vice versa:

```mermaid
sequenceDiagram
    participant App as "Application"
    participant uIP as "uIP (IPv6)"
    participant SICSLOWPAN as "6LoWPAN"
    participant MAC as "MAC Layer (CSMA/TSCH)"
    participant FRAME as "802.15.4 Framer"
    participant RADIO as "Radio Driver"
    
    Note over App,RADIO: Outgoing Packet
    
    App->>uIP: Send data
    uIP->>uIP: Create IPv6 packet
    uIP->>SICSLOWPAN: Pass to 6LoWPAN
    SICSLOWPAN->>SICSLOWPAN: Compress headers
    SICSLOWPAN->>SICSLOWPAN: Fragment if needed
    SICSLOWPAN->>MAC: Pass to MAC layer
    MAC->>MAC: CSMA/TSCH processing
    MAC->>FRAME: Create 802.15.4 frame
    FRAME->>RADIO: Transmit packet
    
    Note over App,RADIO: Incoming Packet
    
    RADIO->>FRAME: Receive packet
    FRAME->>FRAME: Parse 802.15.4 frame
    FRAME->>MAC: Pass to MAC layer
    MAC->>MAC: Process & validate
    MAC->>SICSLOWPAN: Pass to 6LoWPAN
    SICSLOWPAN->>SICSLOWPAN: Reassemble if fragmented
    SICSLOWPAN->>SICSLOWPAN: Decompress headers
    SICSLOWPAN->>uIP: Pass to IPv6 layer
    uIP->>uIP: Process IPv6 packet
    uIP->>App: Deliver to application
```

Sources: [os/net/ipv6/tcpip.c:132-142](), [os/net/ipv6/tcpip.c:432-440](), [os/net/ipv6/sicslowpan.c:493-530]()

## Configuration Options

The Contiki-NG network stack is highly configurable through a set of compile-time options:

| Configuration | Default | Description |
|---------------|---------|-------------|
| `UIP_CONF_BUFFER_SIZE` | 1280 | Size of uIP buffer (bytes) |
| `SICSLOWPAN_CONF_FRAG` | 1 | Enable/disable 6LoWPAN fragmentation |
| `SICSLOWPAN_CONF_COMPRESSION` | SICSLOWPAN_COMPRESSION_IPHC | Compression method |
| `IEEE802154_CONF_PANID` | 0xabcd | Default PAN ID for 802.15.4 |
| `IEEE802154_CONF_DEFAULT_CHANNEL` | 26 | Default channel for 802.15.4 |
| `CSMA_CONF_MAX_FRAME_RETRIES` | 7 | Maximum frame retries for CSMA |
| `RPL_CONF_MOP` | RPL_MOP_DEFAULT | RPL Mode of Operation |
| `NETSTACK_MAX_ROUTE_ENTRIES` | 128 | Maximum route table entries |
| `NBR_TABLE_CONF_MAX_NEIGHBORS` | 16 | Maximum number of neighbors |
| `QUEUEBUF_CONF_NUM` | 8 | Number of queue buffers |

Sources: [os/contiki-default-conf.h:38-62](), [os/contiki-default-conf.h:69-111]()

## Advanced Features

### Link Layer Security

Contiki-NG supports IEEE 802.15.4 link-layer security with AES-CCM* encryption and authentication. Security mechanisms include:

- Per-frame security level configuration
- Key management
- Frame counters for replay protection

Sources: [os/net/mac/csma/csma-security.c:1-30]()

### IPv6 Extension Headers

The stack supports standard IPv6 extension headers:

- Hop-by-Hop Options
- Routing
- Fragment
- Destination Options

RPL also defines its own extension headers for network maintenance and routing.

Sources: [os/net/routing/rpl-classic/rpl-ext-header.c:32-43](), [os/net/ipv6/uip6.c:490-516]()

### Multicast Support

IPv6 multicast is supported via:

- Link-local multicast groups
- Extended multicast routing protocols (ESMRF)
- RPL-aware multicast forwarding

Sources: [os/net/ipv6/multicast/esmrf.c:1-15]()

## Conclusion

The Contiki-NG network stack provides a complete IPv6 solution for constrained IoT devices. Its layered architecture enables efficient communication over low-power wireless networks while adhering to standard Internet protocols. The stack's modularity and configurability allow it to be adapted to various hardware platforms and application requirements.

When developing applications with Contiki-NG, understanding the network stack's architecture and components is essential for efficient implementation and debugging.

---

# Page: IPv6 and 6LoWPAN

# IPv6 and 6LoWPAN

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [arch/cpu/gecko/dev/efr32-radio.c](arch/cpu/gecko/dev/efr32-radio.c)
- [arch/dev/radio/cc1200/cc1200.c](arch/dev/radio/cc1200/cc1200.c)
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



This page documents the IPv6 and 6LoWPAN implementation in Contiki-NG. It covers the architecture, components, and key functionality of the IPv6 stack and the 6LoWPAN adaptation layer that enables IPv6 communication over IEEE 802.15.4 low-power wireless networks. For information about specific routing protocols that work with this stack, see [Network Stack](#3) and [RPL Classic](#3.2).

## Architecture Overview

The IPv6 and 6LoWPAN implementation in Contiki-NG is based on the uIP stack, a lightweight TCP/IP stack designed for constrained devices. The architecture follows a layered approach, with IPv6 as the network layer and 6LoWPAN as an adaptation layer between IPv6 and the link layer.

### IPv6 and 6LoWPAN Network Stack Architecture

```mermaid
graph TD
    subgraph "Application Layer"
        App["Applications"]
        UDP_APP["UDP Applications"]
        TCP_APP["TCP Applications (optional)"]
    end
    
    subgraph "Transport Layer"
        UDP["UDP"]
        TCP["TCP (optional)"]
    end
    
    subgraph "Network Layer"
        IPv6["IPv6/uIP"]
        ICMP6["ICMPv6"]
        ND6["Neighbor Discovery"]
        RPL["RPL Routing"]
    end
    
    subgraph "Adaptation Layer"
        SixLoWPAN["6LoWPAN Adaptation"]
        HC["Header Compression"]
        FRAG["Fragmentation"]
    end
    
    subgraph "Link Layer"
        MAC["MAC (CSMA/TSCH)"]
        FRAMER["802.15.4 Framer"]
    end
    
    subgraph "Physical Layer"
        RADIO["Radio Driver"]
    end
    
    App --> UDP_APP
    App --> TCP_APP
    UDP_APP --> UDP
    TCP_APP --> TCP
    UDP --> IPv6
    TCP --> IPv6
    IPv6 --> ICMP6
    IPv6 --> ND6
    IPv6 --> RPL
    IPv6 --> SixLoWPAN
    SixLoWPAN --> HC
    SixLoWPAN --> FRAG
    SixLoWPAN --> MAC
    MAC --> FRAMER
    FRAMER --> RADIO
```

Sources: [os/net/ipv6/uip.h](), [os/net/netstack.h](), [os/contiki-default-conf.h]()

## IPv6 Core Implementation (uIP)

The IPv6 implementation is based on the uIP (micro IP) stack, which is a small and efficient implementation of the TCP/IP protocol stack designed for constrained devices.

### Key Components of the IPv6 Stack

```mermaid
graph TD
    subgraph "IPv6 Core Components"
        UIP_CORE["uIP IPv6 Core<br>uip6.c"]
        PKT_PROC["Packet Processing"]
        ADDR_MGMT["Address Management"]
        HDR_PROC["Header Processing"]
        EXT_HDR["Extension Headers"]
    end
    
    subgraph "Upper Layer Protocols"
        UDP_P["UDP"]
        TCP_P["TCP (optional)"]
        ICMP6["ICMPv6"]
    end
    
    subgraph "ICMPv6 Components"
        ND["Neighbor Discovery<br>uip-nd6.c"]
        NS["Neighbor Solicitation"]
        NA["Neighbor Advertisement"]
        RS["Router Solicitation"]
        RA["Router Advertisement"]
        ECHO["Echo Request/Reply"]
        ERROR["Error Messages"]
    end
    
    UIP_CORE --> PKT_PROC
    UIP_CORE --> ADDR_MGMT
    UIP_CORE --> HDR_PROC
    UIP_CORE --> EXT_HDR
    UIP_CORE --> UDP_P
    UIP_CORE --> TCP_P
    UIP_CORE --> ICMP6
    
    ICMP6 --> ND
    ND --> NS
    ND --> NA
    ND --> RS
    ND --> RA
    ICMP6 --> ECHO
    ICMP6 --> ERROR
```

Sources: [os/net/ipv6/uip6.c](), [os/net/ipv6/uip-nd6.c](), [os/net/ipv6/uip-icmp6.c]()

### IPv6 Packet Processing

The IPv6 stack in Contiki-NG handles the following key functions:

1. **Packet Reception and Validation**: When a packet arrives, the IPv6 stack validates headers, checks checksums, and ensures compliance with IPv6 standards.

2. **Extension Header Processing**: Handles IPv6 extension headers like Hop-by-Hop options, routing headers, and fragment headers.

3. **Address Management**: Supports different types of IPv6 addresses (link-local, global, multicast) and manages address configuration.

4. **Packet Transmission**: Constructs outgoing IPv6 packets, including header creation and option handling.

The core of the IPv6 implementation is in [os/net/ipv6/uip6.c](). It implements the packet processing pipeline through the `uip_process()` function that handles both incoming and outgoing IPv6 traffic.

#### IPv6 Packet Flow

```mermaid
sequenceDiagram
    participant Net as Network Interface
    participant IPv6 as IPv6 Stack
    participant Proto as Upper Layer Protocol
    participant App as Application
    
    Note over Net,App: Incoming Packet Flow
    Net->>IPv6: uip_input()
    IPv6->>IPv6: Validate IPv6 header
    IPv6->>IPv6: Process extension headers
    IPv6->>IPv6: Route packet (forward or local)
    alt Local Delivery
        IPv6->>Proto: Dispatch to protocol handler
        Proto->>App: Deliver data
    else Forwarding
        IPv6->>Net: Forward to next hop
    end
    
    Note over Net,App: Outgoing Packet Flow
    App->>Proto: Send data
    Proto->>IPv6: Pass to IP layer
    IPv6->>IPv6: Add IPv6 header
    IPv6->>IPv6: Add extension headers (if needed)
    IPv6->>IPv6: Select next hop
    IPv6->>Net: Send packet
```

Sources: [os/net/ipv6/uip6.c](), [os/net/ipv6/tcpip.c]()

## 6LoWPAN Adaptation Layer

The 6LoWPAN (IPv6 over Low-Power Wireless Personal Area Networks) adaptation layer enables IPv6 packets to be sent and received over IEEE 802.15.4 networks. It provides header compression and fragmentation mechanisms to make IPv6 viable on constrained networks.

### 6LoWPAN Key Features

1. **Header Compression**: 6LoWPAN compresses IPv6 headers (which are typically 40 bytes) to reduce overhead. It uses stateless compression techniques defined in RFC 6282.

2. **Fragmentation and Reassembly**: Since the maximum IEEE 802.15.4 frame size (127 bytes) is smaller than the IPv6 minimum MTU (1280 bytes), 6LoWPAN provides fragmentation and reassembly capabilities.

3. **Mesh Addressing**: Supports multi-hop transmission within the 6LoWPAN network.

4. **Stateless Address Autoconfiguration**: Enables devices to generate IPv6 addresses based on their link-layer addresses.

The implementation in Contiki-NG is selected as the network layer in the network stack configuration when IPv6 is enabled:

```c
#if NETSTACK_CONF_WITH_IPV6
#define NETSTACK_NETWORK sicslowpan_driver
#endif
```

The `sicslowpan_driver` implements the 6LoWPAN adaptation functions.

Sources: [os/net/netstack.h:65-67]()

## Neighbor Discovery

The IPv6 Neighbor Discovery protocol is implemented in [os/net/ipv6/uip-nd6.c](). It provides mechanisms for:

1. **Address Resolution**: Maps IPv6 addresses to link-layer addresses
2. **Neighbor Unreachability Detection**: Monitors neighbor reachability
3. **Duplicate Address Detection**: Ensures address uniqueness
4. **Router and Prefix Discovery**: Discovers routers and network prefixes

### Neighbor Discovery Messages

Contiki-NG implements the following ICMPv6 message types for Neighbor Discovery:

| Message Type | Purpose | Function |
|--------------|---------|----------|
| Neighbor Solicitation (NS) | Request a neighbor's link-layer address | `ns_input()` |
| Neighbor Advertisement (NA) | Respond with link-layer address | `na_input()` |
| Router Solicitation (RS) | Request router advertisements | `rs_input()` |
| Router Advertisement (RA) | Advertise router presence and prefixes | `ra_input()` |

The Neighbor Discovery implementation is optimized for low-power networks and can be configured through several parameters such as `UIP_CONF_ND6_SEND_NA` and `UIP_CONF_ND6_SEND_NS`.

Sources: [os/net/ipv6/uip-nd6.c:171-354](), [os/net/ipv6/uip-nd6.c:595-783](), [os/contiki-default-conf.h:144-170]()

## IPv6 Configuration Options

Contiki-NG provides various configuration options to customize the IPv6 and 6LoWPAN stack according to the application needs. Key configuration options include:

| Configuration Option | Default Value | Description |
|----------------------|---------------|-------------|
| `UIP_CONF_BUFFER_SIZE` | 1280 | Maximum IPv6 packet size |
| `UIP_CONF_ROUTER` | 1 | Enables router functionality |
| `UIP_CONF_UDP` | 1 | Enables UDP support |
| `UIP_CONF_TCP` | 0 | Enables/disables TCP support |
| `UIP_CONF_ND6_SEND_RA` | 0/1 | Controls sending of Router Advertisements |
| `UIP_CONF_ND6_SEND_NS` | 0/1 | Controls sending of Neighbor Solicitations |
| `UIP_CONF_IPV6_RPL` | (depends) | Enables RPL routing |
| `RPL_CONF_WITH_STORING` | (depends) | Enables storing mode for RPL |
| `RPL_CONF_WITH_NON_STORING` | (depends) | Enables non-storing mode for RPL |

Sources: [os/contiki-default-conf.h:84-180]()

## IPv6 Packet Structure and Processing

The IPv6 header structure is defined in [os/net/ipv6/uip.h]() and processed in [os/net/ipv6/uip6.c](). The system uses buffer macros to access different parts of the packet.

### Packet Buffer Access

```c
/* Direct access to IPv6 header */
#define UIP_IP_BUF                             ((struct uip_ip_hdr *)uip_buf)
#define UIP_IP_PAYLOAD(ext)                    ((unsigned char *)uip_buf + UIP_IPH_LEN + (ext))

/* Access to ICMP, UDP, and TCP headers */
#define UIP_ICMP_BUF                         ((struct uip_icmp_hdr *)UIP_IP_PAYLOAD(uip_ext_len))
#define UIP_UDP_BUF                           ((struct uip_udp_hdr *)UIP_IP_PAYLOAD(uip_ext_len))
#define UIP_TCP_BUF                           ((struct uip_tcp_hdr *)UIP_IP_PAYLOAD(uip_ext_len))
```

Sources: [os/net/ipv6/uip.h:71-82]()

### IPv6 Extension Headers

Contiki-NG supports IPv6 extension headers as defined in RFC 8200, including:

1. **Hop-by-Hop Options Header**: Processed by each node along the path
2. **Routing Header**: Specifies routing information
3. **Fragment Header**: Enables fragmentation and reassembly

The extension header handling is implemented in [os/net/ipv6/uip6.c]() and [os/net/routing/rpl-classic/rpl-ext-header.c]() (for RPL-specific extension headers).

Sources: [os/net/ipv6/uip6.c:820-913](), [os/net/routing/rpl-classic/rpl-ext-header.c:62-216]()

## Integration with Routing Protocols

The IPv6 stack integrates with routing protocols, particularly RPL (Routing Protocol for Low-Power and Lossy Networks), which is designed specifically for low-power and lossy networks typically found in IoT deployments.

### IPv6 and RPL Integration

```mermaid
graph TD
    subgraph "IPv6 Stack"
        UIP_CORE["uIP IPv6 Core"]
        ICMP["ICMPv6"]
        ND["Neighbor Discovery"]
    end
    
    subgraph "RPL Components"
        RPL["RPL Core"]
        DIO["DIO Messages"]
        DAO["DAO Messages"]
        DIS["DIS Messages"]
        EXT_HDR["RPL Extension Headers"]
        OF["Objective Functions<br>(MRHOF/OF0)"]
    end
    
    subgraph "Data Structures"
        DODAG["DODAG (Topology)"]
        ROUTES["Routing Tables"]
        PARENTS["Parent Sets"]
    end
    
    UIP_CORE --> RPL
    ICMP --> DIO
    ICMP --> DAO
    ICMP --> DIS
    UIP_CORE --> EXT_HDR
    
    RPL --> OF
    RPL --> DODAG
    RPL --> ROUTES
    RPL --> PARENTS
    
    ND --> PARENTS
```

Sources: [os/net/routing/rpl-classic/rpl-dag.c](), [os/net/routing/rpl-classic/rpl-icmp6.c](), [os/net/routing/rpl-classic/rpl-ext-header.c]()

## Low Power Optimizations

Contiki-NG's IPv6 and 6LoWPAN implementation includes several optimizations for low-power operation:

1. **Efficient Header Compression**: Reduces packet sizes through 6LoWPAN compression
2. **Stateless Address Autoconfiguration**: Minimizes configuration overhead
3. **Optional Neighbor Discovery Features**: Can disable certain features to save memory and processing
4. **Configurable Buffer Sizes**: Adjust memory usage based on needs
5. **Sleeping Routers Support**: Optimized for duty-cycled operation

Sources: [os/contiki-default-conf.h:164-180]()

## Summary

Contiki-NG's IPv6 and 6LoWPAN implementation provides a complete and efficient solution for connecting constrained IoT devices to IPv6 networks. The modular design allows for flexibility and customization according to application needs, while the integrated routing protocols enable effective multi-hop networking in low-power wireless networks.

Sources: [os/net/ipv6/uip6.c](), [os/net/ipv6/uip.h](), [os/net/ipv6/uip-nd6.c](), [os/net/ipv6/tcpip.c](), [os/net/netstack.h]()

---

# Page: MAC Layer Protocols

# MAC Layer Protocols

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [arch/cpu/gecko/dev/efr32-radio.c](arch/cpu/gecko/dev/efr32-radio.c)
- [arch/dev/radio/cc1200/cc1200.c](arch/dev/radio/cc1200/cc1200.c)
- [examples/platform-specific/cc2538-common/Makefile](examples/platform-specific/cc2538-common/Makefile)
- [examples/platform-specific/cc2538-common/crypto/Makefile](examples/platform-specific/cc2538-common/crypto/Makefile)
- [examples/sensniff/sensniff-mac.c](examples/sensniff/sensniff-mac.c)
- [examples/slip-radio/slip-radio.c](examples/slip-radio/slip-radio.c)
- [os/contiki-main.c](os/contiki-main.c)
- [os/net/ipv6/sicslowpan.c](os/net/ipv6/sicslowpan.c)
- [os/net/ipv6/uip-ds6-route.c](os/net/ipv6/uip-ds6-route.c)
- [os/net/ipv6/uip-ds6-route.h](os/net/ipv6/uip-ds6-route.h)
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
- [os/services/orchestra/orchestra-conf.h](os/services/orchestra/orchestra-conf.h)
- [os/services/orchestra/orchestra-rule-default-common.c](os/services/orchestra/orchestra-rule-default-common.c)
- [os/services/orchestra/orchestra-rule-eb-per-time-source.c](os/services/orchestra/orchestra-rule-eb-per-time-source.c)
- [os/services/orchestra/orchestra-rule-special-for-root.c](os/services/orchestra/orchestra-rule-special-for-root.c)
- [os/services/orchestra/orchestra-rule-unicast-link-based.c](os/services/orchestra/orchestra-rule-unicast-link-based.c)
- [os/services/orchestra/orchestra-rule-unicast-per-neighbor-rpl-ns.c](os/services/orchestra/orchestra-rule-unicast-per-neighbor-rpl-ns.c)
- [os/services/orchestra/orchestra-rule-unicast-per-neighbor-rpl-storing.c](os/services/orchestra/orchestra-rule-unicast-per-neighbor-rpl-storing.c)
- [os/services/orchestra/orchestra.c](os/services/orchestra/orchestra.c)
- [os/services/orchestra/orchestra.h](os/services/orchestra/orchestra.h)
- [os/services/rpl-border-router/native/border-router-mac.c](os/services/rpl-border-router/native/border-router-mac.c)
- [os/sys/platform.h](os/sys/platform.h)
- [tests/13-ieee802154/js/02-tsch-flush-nbr-queue.js](tests/13-ieee802154/js/02-tsch-flush-nbr-queue.js)
- [tools/viewconf/viewconf.c](tools/viewconf/viewconf.c)

</details>



This document describes the MAC (Medium Access Control) layer protocols available in Contiki-NG. The MAC layer sits between the network layer (IPv6/6LoWPAN) and the physical radio layer, managing medium access and frame formatting. Contiki-NG implements two primary MAC protocols: CSMA (Carrier Sense Multiple Access) and TSCH (Time Slotted Channel Hopping).

## Overview of MAC Layer in Contiki-NG

The MAC layer in Contiki-NG is responsible for controlling how devices access the shared wireless medium. It handles channel access, frame formatting, addressing, and link-layer reliability.

**MAC Layer in Contiki-NG Network Stack**

```mermaid
graph TD
    subgraph "Application Layer"
        App["Applications"]
    end
    
    subgraph "Network Layer"
        IPv6["IPv6/6LoWPAN"]
        Routing["Routing Protocols"]
    end
    
    subgraph "MAC Layer"
        CSMA["CSMA Protocol"]
        TSCH["TSCH Protocol"]
        Framer["802.15.4 Framer"]
        Security["Link Layer Security"]
    end
    
    subgraph "Radio Layer"
        Radio["Radio Drivers"]
    end
    
    App --> IPv6
    IPv6 --> Routing
    Routing --> CSMA
    Routing --> TSCH
    CSMA --> Framer
    TSCH --> Framer
    Framer --> Security
    Security --> Radio
```

Sources: [os/net/mac/csma/csma.c](), [os/net/mac/tsch/tsch.c](), [os/net/mac/framer/framer-802154.c]()

## Common MAC Interface

Both CSMA and TSCH implement a common MAC interface defined in Contiki-NG, which provides a consistent API for the networking stack:

```mermaid
classDiagram
    class mac_driver {
        +char* name
        +void init()
        +void send_packet(mac_callback_t, void*)
        +void input_packet()
        +int on()
        +int off()
        +int max_payload()
    }
    
    mac_driver <|-- csma_driver
    mac_driver <|-- tsch_driver
```

The MAC interface includes functions for:
- Initialization
- Packet transmission
- Packet reception
- Radio power management
- Maximum payload size determination

Sources: [os/net/mac/csma/csma.c:202-211](), [os/net/mac/tsch/tsch.c]()

## CSMA Protocol

CSMA (Carrier Sense Multiple Access) is a contention-based MAC protocol that follows the IEEE 802.15.4 standard (non-beacon enabled mode). It implements CSMA/CA (Collision Avoidance) where nodes check if the channel is clear before transmitting.

### CSMA Architecture

```mermaid
graph TD
    Input["Input Packet"] --> CSMA["CSMA Protocol"]
    CSMA --> MAC_Seq["MAC Sequence Number"]
    CSMA --> Framer["802.15.4 Framer"]
    CSMA --> Neighbor_Queue["Neighbor Queue"]
    CSMA --> Backoff["Backoff Mechanism"]
    CSMA --> Security["CSMA Security"]
    
    Neighbor_Queue --> Packet_Queue["Packet Queue"]
    Backoff --> Transmit["Transmit Function"]
    Transmit --> Radio["Radio Driver"]
    
    Radio --> ACK["ACK Processing"]
    ACK --> CSMA
```

Sources: [os/net/mac/csma/csma.c](), [os/net/mac/csma/csma-output.c]()

### Key Components of CSMA

1. **Neighbor Queues**: CSMA maintains separate packet queues for each neighbor, allowing independent packet transmissions to different destinations.

2. **Backoff Mechanism**: To avoid collisions, CSMA uses a binary exponential backoff mechanism with configurable parameters:
   - `CSMA_MIN_BE`: Initial backoff exponent (default: 3)
   - `CSMA_MAX_BE`: Maximum backoff exponent (default: 5)
   - `CSMA_MAX_BACKOFF`: Maximum number of backoffs (default: 5)
   - `CSMA_MAX_FRAME_RETRIES`: Maximum retransmissions (default: 7)

3. **ACK Handling**: CSMA requests acknowledgments for unicast packets and processes incoming ACKs to confirm delivery.

4. **MAC Sequence Numbers**: Used to detect and filter duplicate packets.

5. **Frame Creation**: The `framer-802154` module handles frame formatting according to the IEEE 802.15.4 standard.

Sources: [os/net/mac/csma/csma.h:63-89](), [os/net/mac/csma/csma-output.c:141-255]()

### CSMA Packet Transmission Process

1. A packet enters CSMA via the `send_packet` function.
2. It is assigned a sequence number via `mac_sequence_set_dsn`.
3. The packet is added to the appropriate neighbor queue.
4. The transmission timer is set based on the backoff calculation.
5. When the timer expires, the packet is transmitted if the channel is clear.
6. If an ACK is expected (unicast), the node waits for it after transmission.
7. If no ACK is received, the packet is retransmitted up to the configured maximum.

Sources: [os/net/mac/csma/csma.c:65-72](), [os/net/mac/csma/csma-output.c:441-518]()

### CSMA Configuration

CSMA provides several configuration options that can be adjusted through defines:

```
CSMA_MIN_BE               // Initial backoff exponent
CSMA_MAX_BE               // Maximum backoff exponent
CSMA_MAX_BACKOFF          // Maximum number of backoffs
CSMA_MAX_FRAME_RETRIES    // Maximum retransmission attempts
CSMA_MAX_NEIGHBOR_QUEUES  // Maximum number of neighbor queues
CSMA_MAX_PACKET_PER_NEIGHBOR // Maximum packets per neighbor
CSMA_SEND_SOFT_ACK        // Enable/disable software ACKs
```

Sources: [os/net/mac/csma/csma.h:60-76](), [os/net/mac/csma/csma-output.c:109-120]()

## TSCH Protocol

TSCH (Time Slotted Channel Hopping) is a synchronous MAC protocol defined in the IEEE 802.15.4e standard. It combines time synchronization with channel hopping to provide highly reliable, low-power communication.

### TSCH Architecture

```mermaid
graph TD
    subgraph "TSCH Protocol"
        Slot_Op["Slot Operation"]
        Channel_Hop["Channel Hopping"]
        Schedule["Schedule Management"]
        Time_Sync["Time Synchronization"]
        Joining["Joining Process"]
        Security["TSCH Security"]
    end
    
    Input["Input Packet"] --> TSCH
    
    Slot_Op --> Tx_Slot["Transmit Slot"]
    Slot_Op --> Rx_Slot["Receive Slot"]
    
    Channel_Hop --> Hopping_Seq["Hopping Sequence"]
    Schedule --> Slotframe["Slotframe Structure"]
    Slotframe --> Links["Links (Tx/Rx/Shared)"]
    
    Time_Sync --> ASN["Absolute Slot Number (ASN)"]
    Time_Sync --> Drift_Corr["Drift Correction"]
    
    Joining --> EB["Enhanced Beacon (EB)"]
    
    Tx_Slot --> Radio["Radio Driver"]
    Rx_Slot --> Radio
```

Sources: [os/net/mac/tsch/tsch.c]()

### Key Components of TSCH

1. **Time Synchronization**: TSCH maintains network-wide time synchronization using:
   - Absolute Slot Number (ASN): A global timeslot counter
   - Time Drift Correction: Adjusts local timers based on received packets

2. **Slotframe Structure**: Communication is organized in repeating slotframes:
   - Each slotframe contains multiple timeslots
   - Links are assigned to specific slots and channel offsets
   - Link types: TX (transmit), RX (receive), SHARED (contention-based)

3. **Channel Hopping**: TSCH uses a channel hopping sequence to mitigate interference:
   - Each transmission uses a different channel
   - The channel is calculated using ASN and channel offset

4. **Schedule Management**: The TSCH schedule determines when a node transmits or receives:
   - Can be statically configured or dynamically adjusted
   - 6TiSCH protocols can be used for distributed scheduling

5. **Joining Process**: New nodes join the TSCH network by:
   - Scanning for Enhanced Beacons (EBs)
   - Synchronizing to the network time
   - Obtaining the initial schedule

Sources: [os/net/mac/tsch/tsch.c:112-130]()

### TSCH Operation

TSCH operates in synchronized timeslots, where all nodes wake up at specific times to transmit or receive. The process includes:

1. **Slot Operation**: For each timeslot, a node:
   - Wakes up at the precise time
   - If TX: Sends the frame and waits for ACK
   - If RX: Listens for incoming frames
   - If SHARED: Uses CSMA-CA to resolve contention

2. **Time Synchronization**: Nodes maintain synchronization by:
   - Including time correction information in ACKs
   - Processing time correction from received packets
   - Tracking timing of successful transmissions

3. **Association Process**: New nodes join by:
   - Scanning for Enhanced Beacons (EBs)
   - Extracting network information (ASN, schedule, etc.)
   - Setting up initial communication schedules

Sources: [os/net/mac/tsch/tsch.c:594-773]()

### TSCH Configuration

TSCH provides several configuration options:

```
TSCH_CONF_DEFAULT_HOPPING_SEQUENCE     // Default channel hopping sequence
TSCH_CONF_DEFAULT_TIMESLOT_TIMING      // Default timeslot timing
TSCH_CONF_SCHEDULE_WITH_6TISCH_MINIMAL // Enable minimal schedule
TSCH_CONF_MAX_EB_PERIOD                // Maximum EB transmission period
TSCH_CONF_AUTOSELECT_TIME_SOURCE       // Enable automatic time source selection
```

Sources: [os/net/mac/tsch/tsch.c:92-96](), [os/net/mac/tsch/tsch.c:569-582]()

## Packet Buffer System

The packet buffer (`packetbuf`) is a central component used by MAC protocols to handle packet data and attributes.

```mermaid
graph TD
    NET["Network Layer"] --> Packetbuf["Packet Buffer"]
    Packetbuf --> MAC["MAC Layer (CSMA/TSCH)"]
    
    subgraph "Packet Buffer"
        Data["Data Buffer"]
        Header["Header Buffer"]
        Attributes["Packet Attributes"]
        Addresses["Link Addresses"]
    end
```

The `packetbuf` provides:
- Storage for packet data and headers
- Attributes for packet metadata (sequence numbers, security levels, etc.)
- Source and destination addresses
- Functions for manipulating packet contents and headers

Sources: [os/net/packetbuf.h](), [os/net/packetbuf.c]()

## Framer Layer

The framer layer creates and parses IEEE 802.15.4 frames, providing a standard interface for MAC protocols.

```mermaid
graph TD
    MAC["MAC Protocol (CSMA/TSCH)"] --> Framer["802.15.4 Framer"]
    Framer --> Frame["IEEE 802.15.4 Frame"]
    
    subgraph "Framer Operations"
        Create["Create Frame"]
        Parse["Parse Frame"]
        Length["Calculate Length"]
    end
    
    Framer --> Create
    Framer --> Parse
    Framer --> Length
```

The framer handles:
- Frame header creation
- Field setting (addresses, sequence numbers, security levels)
- Frame parsing
- Header compression (when applicable)

Sources: [os/net/mac/framer/framer-802154.c](), [os/net/mac/framer/framer-802154.h]()

## Security in MAC Layer

Both CSMA and TSCH support link-layer security mechanisms defined in IEEE 802.15.4.

```mermaid
graph TD
    MAC["MAC Protocol"] --> Security["Link Layer Security"]
    
    subgraph "Security Operations"
        Key_Mgmt["Key Management"]
        Encryption["Encryption/Decryption"]
        Authentication["Authentication (MIC)"]
        Anti_Replay["Anti-Replay Protection"]
    end
    
    Security --> Key_Mgmt
    Security --> Encryption
    Security --> Authentication
    Security --> Anti_Replay
```

Security features include:
- Frame encryption and authentication
- Key management
- Frame counter for anti-replay protection
- Security levels (none, authentication, encryption+authentication)

Sources: [os/net/mac/csma/csma-security.c](), [os/net/mac/anti-replay.c](), [os/net/mac/llsec802154.h]()

## Choosing Between CSMA and TSCH

| Feature | CSMA | TSCH |
|---------|------|------|
| **Synchronization** | Asynchronous | Synchronous |
| **Channel Utilization** | Single channel with CSMA/CA | Multiple channels with hopping |
| **Reliability** | Medium (collisions possible) | High (dedicated timeslots) |
| **Power Efficiency** | Medium (radio on for longer) | High (precise wake-up times) |
| **Complexity** | Lower | Higher |
| **Deployment Scenarios** | Simple, less demanding applications | Critical applications requiring reliability |

CSMA is simpler and well-suited for less demanding applications or networks with limited traffic. TSCH provides higher reliability and deterministic latency, making it appropriate for industrial applications and scenarios where reliability is critical.

Sources: [os/net/mac/csma/csma.c](), [os/net/mac/tsch/tsch.c]()

## Integration with Network Stack

Both MAC protocols integrate with the rest of the Contiki-NG network stack through standardized interfaces:

```mermaid
graph TD
    App["Application"] --> UDP["UDP"]
    UDP --> IPv6["IPv6/6LoWPAN"]
    IPv6 --> NETSTACK["NETSTACK_MAC (MAC Interface)"]
    
    subgraph "MAC Implementation"
        NETSTACK --> CSMA
        NETSTACK --> TSCH
    end
    
    CSMA --> FRAMER["NETSTACK_FRAMER"]
    TSCH --> FRAMER
    FRAMER --> RADIO["NETSTACK_RADIO"]
```

The `NETSTACK_MAC` component provides a unified interface to the selected MAC protocol, allowing the upper layers to operate independently of the specific MAC implementation.

Sources: [os/net/mac/csma/csma.c:202-211](), [os/net/mac/tsch/tsch.c]()

---

# Page: Routing Protocols

# Routing Protocols

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [os/net/ipv6/multicast/esmrf.c](os/net/ipv6/multicast/esmrf.c)
- [os/net/ipv6/multicast/roll-tm.c](os/net/ipv6/multicast/roll-tm.c)
- [os/net/ipv6/multicast/smrf.c](os/net/ipv6/multicast/smrf.c)
- [os/net/ipv6/tcpip.c](os/net/ipv6/tcpip.c)
- [os/net/ipv6/uip-icmp6.c](os/net/ipv6/uip-icmp6.c)
- [os/net/ipv6/uip-nd6.c](os/net/ipv6/uip-nd6.c)
- [os/net/ipv6/uip.h](os/net/ipv6/uip.h)
- [os/net/ipv6/uip6.c](os/net/ipv6/uip6.c)
- [os/net/ipv6/uipbuf.c](os/net/ipv6/uipbuf.c)
- [os/net/ipv6/uipbuf.h](os/net/ipv6/uipbuf.h)
- [os/net/ipv6/uipopt.h](os/net/ipv6/uipopt.h)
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
- [os/services/rpl-border-router/embedded/slip-bridge.c](os/services/rpl-border-router/embedded/slip-bridge.c)

</details>



This page documents the routing protocol implementations in Contiki-NG, with a focus on RPL (Routing Protocol for Low-Power and Lossy Networks) as defined in RFC 6550. Contiki-NG provides two RPL implementations: **RPL-Classic** (full-featured, multi-instance support) and **RPL-Lite** (simplified, single-instance). The routing layer sits above the MAC layer and below the IPv6 network layer, providing path selection and forwarding decisions for multi-hop networks.

For information about the overall network stack architecture and NETSTACK abstraction, see [Network Stack](#3). For MAC layer protocols (TSCH/CSMA) that operate below the routing layer, see [MAC Layer Protocols](#3.2). For border router functionality that bridges RPL networks to external networks, see [Border Router](#3.4).

---

## Routing Abstraction Layer

Contiki-NG uses a modular routing abstraction that allows different routing protocols to be selected at compile time via the `MAKE_ROUTING` variable. The routing driver interface is defined in [os/net/routing/routing.h]() and provides a standard API that the network layer uses to interact with the routing protocol.

```mermaid
graph TB
    subgraph "Network Layer"
        TCPIP["tcpip_ipv6_output()<br/>tcpip.c"]
        UIP6["uip_process()<br/>uip6.c"]
    end
    
    subgraph "Routing Abstraction"
        NETSTACK["NETSTACK_ROUTING<br/>netstack.h:128"]
        ROUTING_IF["struct routing_driver<br/>routing.h:49-82"]
    end
    
    subgraph "Routing Implementations"
        RPL_LITE["rpl_lite_driver<br/>rpl-lite/rpl.c"]
        RPL_CLASSIC["rpl_classic_driver<br/>rpl-classic/rpl.c"]
        NULL_ROUTING["nullrouting_driver<br/>nullrouting/nullrouting.c"]
    end
    
    TCPIP --> NETSTACK
    UIP6 --> NETSTACK
    NETSTACK --> ROUTING_IF
    ROUTING_IF -.selects.-> RPL_LITE
    ROUTING_IF -.selects.-> RPL_CLASSIC
    ROUTING_IF -.selects.-> NULL_ROUTING
```

**Routing Driver Interface**

The `struct routing_driver` interface defines the operations that any routing protocol must implement:

| Function | Purpose |
|----------|---------|
| `init()` | Initialize the routing protocol |
| `root_start()` | Start operating as a DAG root |
| `root_set_prefix()` | Configure the network prefix at the root |
| `get_root_ipaddr()` | Retrieve the root's IPv6 address |
| `get_sr_node_ipaddr()` | Get IPv6 address from source routing node |
| `ext_header_update()` | Update extension headers during forwarding |
| `ext_header_hbh_update()` | Process Hop-by-Hop extension headers |
| `ext_header_srh_update()` | Process Source Routing Headers |
| `ext_header_srh_get_next_hop()` | Extract next hop from SRH |
| `ext_header_remove()` | Remove routing-specific extension headers |
| `drop_route()` | Handle route removal notification |
| `global_repair()` | Trigger network-wide repair |
| `local_repair()` | Trigger local topology repair |
| `leave_network()` | Detach from the routing topology |
| `node_has_joined()` | Check if node has joined a network |
| `node_is_reachable()` | Check if node has reachable path to root |
| `node_is_root()` | Check if node is a DAG root |
| `link_callback()` | Notification of link-layer transmission result |
| `neighbor_state_changed()` | Notification of neighbor state change |

**Sources:** [os/net/routing/routing.h:49-82](), [os/net/netstack.h:46-58](), [os/net/ipv6/tcpip.c:641]()

---

## RPL Overview

RPL constructs and maintains a **Directed Acyclic Graph (DAG)** rooted at a border router or sink node. The protocol operates in two primary modes of operation (MOP):

- **Storing Mode (MOP 2/3)**: Each node maintains downward routing tables; used in RPL-Classic
- **Non-Storing Mode (MOP 1)**: Only the root maintains routing state; source routing headers are used; supported in both implementations

```mermaid
graph TB
    subgraph "RPL Network Topology"
        ROOT["DAG Root<br/>Rank: 256"]
        N1["Node 1<br/>Rank: 512"]
        N2["Node 2<br/>Rank: 512"]
        N3["Node 3<br/>Rank: 768"]
        N4["Node 4<br/>Rank: 768"]
        N5["Node 5<br/>Rank: 1024"]
        
        ROOT --> N1
        ROOT --> N2
        N1 --> N3
        N2 --> N4
        N3 --> N5
        N4 --> N5
    end
    
    subgraph "RPL Instance Structure"
        INST["rpl_instance_t<br/>Instance ID: 0x1e"]
        DAG["rpl_dag_t<br/>DAG ID: Root IPv6"]
        PARENT["rpl_parent_t<br/>Neighbor + Metrics"]
        
        INST --> DAG
        DAG --> PARENT
    end
```

**Key RPL Concepts**

- **Instance**: A separate routing topology identified by an Instance ID (typically 0x1e for default)
- **DODAG (Destination Oriented DAG)**: A DAG with a single root, identified by DAG ID (root's IPv6 address)
- **Rank**: Scalar representation of distance/cost to the DAG root; increases as you move away from root
- **Objective Function (OF)**: Algorithm for computing rank and selecting parents (OF0 or MRHOF)
- **Parent**: A neighbor node closer to the root (lower rank) through which traffic can be forwarded
- **Preferred Parent**: The primary parent currently used for upward routing

**Sources:** [os/net/routing/rpl-classic/rpl-private.h:113-182](), [os/net/routing/rpl-lite/rpl.h:78-134]()

---

## RPL-Classic Implementation

RPL-Classic is a full-featured implementation supporting multiple instances and multiple DAGs per instance. It implements RFC 6550 with support for both storing and non-storing modes.

### Instance and DAG Management

```mermaid
graph LR
    subgraph "Instance Table"
        IT["instance_table[RPL_MAX_INSTANCES]<br/>rpl-dag.c:87"]
        INST0["instance_table[0]"]
        INST1["instance_table[1]"]
    end
    
    subgraph "Instance Structure"
        INSTANCE["rpl_instance_t<br/>rpl-private.h:113-182"]
        DAG_TABLE["dag_table[RPL_MAX_DAG_PER_INSTANCE]<br/>rpl-private.h:156"]
        CURRENT_DAG["current_dag<br/>Active DAG pointer"]
        OF["of<br/>Objective Function"]
    end
    
    subgraph "DAG Structure"
        DAG["rpl_dag_t<br/>rpl-private.h:89-111"]
        PREF_PARENT["preferred_parent<br/>Selected parent"]
        RANK["rank<br/>Current rank value"]
        VERSION["version<br/>DAG version number"]
    end
    
    IT --> INST0
    IT --> INST1
    INST0 -.-> INSTANCE
    INSTANCE --> DAG_TABLE
    INSTANCE --> CURRENT_DAG
    INSTANCE --> OF
    CURRENT_DAG --> DAG
    DAG --> PREF_PARENT
    DAG --> RANK
    DAG --> VERSION
```

**Parent Management**

Parents are stored in a neighbor table and tracked per instance:

```c
// Parent structure: os/net/routing/rpl-classic/rpl-private.h:57-70
NBR_TABLE_GLOBAL(rpl_parent_t, rpl_parents);

struct rpl_parent {
  rpl_dag_t *dag;                  // Associated DAG
  rpl_rank_t rank;                 // Parent's rank
  uint8_t dtsn;                    // DAO Trigger Sequence Number
  uint8_t flags;                   // Status flags
};
```

Parent selection is performed by the objective function, which evaluates:
- Link metrics (ETX, latency, etc.)
- Parent rank
- Freshness of link statistics
- Reachability (via NDP neighbor state)

**Sources:** [os/net/routing/rpl-classic/rpl-private.h:57-182](), [os/net/routing/rpl-classic/rpl-dag.c:84-143]()

### Control Message Processing

RPL-Classic handles four types of ICMPv6 control messages:

```mermaid
graph TB
    subgraph "ICMPv6 Message Handlers"
        DIS_H["dis_handler<br/>ICMP6_RPL, RPL_CODE_DIS<br/>rpl-icmp6.c:95"]
        DIO_H["dio_handler<br/>ICMP6_RPL, RPL_CODE_DIO<br/>rpl-icmp6.c:96"]
        DAO_H["dao_handler<br/>ICMP6_RPL, RPL_CODE_DAO<br/>rpl-icmp6.c:97"]
        DAO_ACK_H["dao_ack_handler<br/>ICMP6_RPL, RPL_CODE_DAO_ACK<br/>rpl-icmp6.c:98"]
    end
    
    subgraph "Input Functions"
        DIS_IN["dis_input()<br/>rpl-icmp6.c:213"]
        DIO_IN["dio_input()<br/>rpl-icmp6.c:283"]
        DAO_IN["dao_input()<br/>rpl-icmp6.c:73"]
        DAO_ACK_IN["dao_ack_input()<br/>rpl-icmp6.c:74"]
    end
    
    subgraph "Output Functions"
        DIS_OUT["dis_output()<br/>rpl-icmp6.c:253"]
        DIO_OUT["dio_output()<br/>rpl-icmp6.c"]
        DAO_OUT["dao_output()<br/>rpl-icmp6.c"]
        DAO_ACK_OUT["dao_ack_output()<br/>rpl-icmp6.c"]
    end
    
    DIS_H --> DIS_IN
    DIO_H --> DIO_IN
    DAO_H --> DAO_IN
    DAO_ACK_H --> DAO_ACK_IN
    
    DIS_IN -.triggers.-> DIO_OUT
    DIO_IN -.may trigger.-> DAO_OUT
```

**DIO (DODAG Information Object)**: Advertises DAG membership, rank, and configuration
- Sent periodically using Trickle timer algorithm [os/net/routing/rpl-classic/rpl-timers.c:68-522]()
- Contains: Instance ID, Version, Rank, DODAG ID, Objective Function, metrics
- Processing: [os/net/routing/rpl-classic/rpl-icmp6.c:283-617]()

**DIS (DODAG Information Solicitation)**: Requests immediate DIO from neighbors
- Multicast to all RPL nodes or unicast to specific node
- Processing: [os/net/routing/rpl-classic/rpl-icmp6.c:213-250]()

**DAO (Destination Advertisement Object)**: Advertises reachable destinations (storing mode) or confirms connectivity (non-storing mode)
- Sent to preferred parent or root
- Processing: [os/net/routing/rpl-classic/rpl-icmp6.c:820-1122]()

**DAO-ACK**: Acknowledges DAO reception
- Used to confirm route installation
- Processing: [os/net/routing/rpl-classic/rpl-icmp6.c:1124-1161]()

**Sources:** [os/net/routing/rpl-classic/rpl-icmp6.c:95-98](), [os/net/routing/rpl-classic/rpl-icmp6.c:213-1161]()

### Timer Management

```mermaid
graph LR
    subgraph "Timer Infrastructure"
        PERIODIC["periodic_timer<br/>ctimer<br/>rpl-timers.c:68"]
        DIO_TIMER["DIO Timer<br/>Trickle Algorithm"]
        DAO_TIMER["DAO Timer<br/>Delayed Transmission"]
        PROBE_TIMER["Probing Timer<br/>Parent Probing"]
    end
    
    subgraph "Trickle Parameters"
        I_MIN["dio_intmin<br/>Minimum interval"]
        I_DOUBL["dio_intdoubl<br/>Doublings"]
        I_CUR["dio_intcurrent<br/>Current interval"]
        REDUN["dio_redundancy<br/>Suppression threshold"]
    end
    
    PERIODIC --> DIO_TIMER
    PERIODIC --> DAO_TIMER
    PERIODIC --> PROBE_TIMER
    
    DIO_TIMER --> I_MIN
    DIO_TIMER --> I_DOUBL
    DIO_TIMER --> I_CUR
    DIO_TIMER --> REDUN
```

The Trickle algorithm controls DIO transmission rate:
- Starts with minimum interval (`RPL_DIO_INTERVAL_MIN`, typically 4096 ms)
- Doubles interval up to maximum doublings (`RPL_DIO_INTERVAL_DOUBLINGS`, typically 8)
- Resets to minimum on topology changes
- Suppresses redundant transmissions when `dio_redundancy` DIOs heard

**Sources:** [os/net/routing/rpl-classic/rpl-timers.c:68-522](), [os/net/routing/rpl-classic/rpl-private.h:135-147]()

---

## RPL-Lite Implementation

RPL-Lite is a streamlined implementation optimized for single-instance deployments. It reduces code size and RAM usage while maintaining core RPL functionality.

### Simplified Instance Model

```mermaid
graph TB
    subgraph "RPL-Lite Data Structures"
        CURR_INST["curr_instance<br/>Global instance<br/>rpl.c:52-54"]
        CURR_DAG["curr_instance.dag<br/>Single DAG<br/>rpl-dag.c:52-54"]
        NBR_TABLE["rpl_neighbors<br/>NBR_TABLE<br/>rpl-neighbor.c"]
    end
    
    subgraph "Instance State"
        USED["used<br/>Instance active?"]
        DAG_STATE["dag.state<br/>DAG_INITIALIZED<br/>DAG_JOINED<br/>DAG_REACHABLE"]
        PREF_PARENT["dag.preferred_parent<br/>rpl_nbr_t*"]
    end
    
    CURR_INST --> USED
    CURR_INST --> CURR_DAG
    CURR_DAG --> DAG_STATE
    CURR_DAG --> PREF_PARENT
    CURR_DAG --> NBR_TABLE
```

**Key Differences from RPL-Classic:**

| Feature | RPL-Classic | RPL-Lite |
|---------|-------------|----------|
| Instances | Multiple instances supported | Single instance only |
| DAGs per instance | Multiple DODAGs per instance | Single DODAG |
| Storage modes | Both storing and non-storing | Non-storing only |
| Parent table | Separate neighbor table | Integrated with nbr_table |
| Code size | ~13 KB | ~8 KB |
| RAM usage | Higher (multiple instances) | Lower (single instance) |

**Sources:** [os/net/routing/rpl-lite/rpl.c:44-221](), [os/net/routing/rpl-lite/rpl-dag.c:52-738]()

### Probing Mechanism

RPL-Lite includes an active probing mechanism to maintain link quality information:

```c
// Probing configuration: os/net/routing/rpl-lite/rpl-conf.h
#define RPL_PROBING_INTERVAL (60 * CLOCK_SECOND)
#define RPL_PROBING_EXPIRATION_TIME (10 * 60 * CLOCK_SECOND)
```

The probing process:
1. Selects neighbors with stale link statistics
2. Sends unicast DIS to selected neighbor
3. Expects DIO response to refresh link metrics
4. Urgent probing targets nodes needed for parent selection

**Sources:** [os/net/routing/rpl-lite/rpl-timers.c:234-315](), [os/net/routing/rpl-lite/rpl-dag.c:368-459]()

---

## DAG Management

### DAG Construction

```mermaid
graph TD
    START["Node Initialization"]
    LISTEN["Listen for DIOs"]
    RECEIVE_DIO["Receive DIO"]
    EVAL["Evaluate Parent"]
    JOIN["Join DAG"]
    SELECT["Select Preferred Parent"]
    CALC_RANK["Calculate Own Rank"]
    SEND_DIO["Send DIO to Children"]
    SEND_DAO["Send DAO to Parent"]
    
    START --> LISTEN
    LISTEN --> RECEIVE_DIO
    RECEIVE_DIO --> EVAL
    EVAL --> |"Acceptable rank"| JOIN
    EVAL --> |"Unacceptable"| LISTEN
    JOIN --> SELECT
    SELECT --> CALC_RANK
    CALC_RANK --> SEND_DIO
    SEND_DIO --> SEND_DAO
    SEND_DAO --> LISTEN
```

**Rank Calculation**

Rank represents the node's distance from the root and is computed using the objective function:

```c
// Rank calculation: os/net/routing/rpl-classic/rpl-dag.c:175-186
rpl_rank_t rpl_rank_via_parent(rpl_parent_t *p) {
  if(p != NULL && p->dag != NULL) {
    rpl_instance_t *instance = p->dag->instance;
    if(instance != NULL && instance->of != NULL &&
       instance->of->rank_via_parent != NULL) {
      return instance->of->rank_via_parent(p);
    }
  }
  return RPL_INFINITE_RANK;
}
```

A node's rank must be:
- Greater than parent's rank (enforces DAG property)
- Within `max_rankinc` of the minimum rank in the DAG (prevents excessive rank inflation)
- Increased by at least `min_hoprankinc` per hop (typically 256)

**Sources:** [os/net/routing/rpl-classic/rpl-dag.c:175-337](), [os/net/routing/rpl-lite/rpl-dag.c:141-282]()

### Parent Selection

The objective function evaluates candidate parents and selects the best one:

```mermaid
graph LR
    subgraph "Parent Evaluation"
        CANDIDATES["Candidate Parents<br/>from Neighbor Table"]
        FILTER["Filter by Rank<br/>acceptable_rank()"]
        EVAL_LINK["Evaluate Link Metrics<br/>parent_link_metric()"]
        CALC_RANK["Calculate Rank via Parent<br/>rank_via_parent()"]
        COMPARE["Compare Candidates<br/>best_parent()"]
        SELECT["Select Preferred Parent"]
    end
    
    CANDIDATES --> FILTER
    FILTER --> EVAL_LINK
    EVAL_LINK --> CALC_RANK
    CALC_RANK --> COMPARE
    COMPARE --> SELECT
```

**Parent Selection Criteria:**
1. Parent must have acceptable rank (not infinite, within max_rankinc)
2. Parent must be reachable (NDP neighbor state)
3. Link statistics must be fresh or parent must be usable
4. Objective function determines best parent based on metrics

**Sources:** [os/net/routing/rpl-classic/rpl-dag.c:218-337](), [os/net/routing/rpl-lite/rpl-dag.c:283-367]()

---

## Objective Functions

Contiki-NG implements two objective functions as defined in RFC 6552 (OF0) and RFC 6719 (MRHOF):

### OF0 (Objective Function Zero)

OF0 uses hop count as the primary metric:

```c
// OF0 rank calculation: os/net/routing/rpl-classic/rpl-of0.c:138-148
static rpl_rank_t calculate_rank(rpl_parent_t *p, rpl_rank_t base_rank) {
  rpl_rank_t increment;
  if(base_rank == 0) {
    return RPL_INFINITE_RANK;
  }
  
  increment = p != NULL ? p->dag->instance->min_hoprankinc : 
                          RPL_MIN_HOPRANKINC;
  return base_rank + increment;
}
```

**OF0 Characteristics:**
- Simple hop-count based routing
- Minimum rank increase per hop (typically 256)
- Fast computation
- May not select best quality paths

**Sources:** [os/net/routing/rpl-classic/rpl-of0.c:138-175]()

### MRHOF (Minimum Rank with Hysteresis Objective Function)

MRHOF uses link metrics (typically ETX - Expected Transmission Count) for parent selection:

```c
// MRHOF parent selection: os/net/routing/rpl-classic/rpl-mrhof.c:200-245
static rpl_parent_t *best_parent(rpl_parent_t *p1, rpl_parent_t *p2) {
  rpl_rank_t r1, r2;
  rpl_rank_t p1_metric, p2_metric;
  
  p1_metric = rpl_get_parent_link_metric(p1);
  p2_metric = rpl_get_parent_link_metric(p2);
  
  r1 = DAG_RANK(p1_metric, instance) * MRHOF_ETX_DIVISOR + p1->rank;
  r2 = DAG_RANK(p2_metric, instance) * MRHOF_ETX_DIVISOR + p2->rank;
  
  // Apply hysteresis to prevent parent switching oscillation
  if(p1 == preferred_parent || p2 == preferred_parent) {
    if(r1 < r2 + PARENT_SWITCH_THRESHOLD || 
       r1 > r2 - PARENT_SWITCH_THRESHOLD) {
      return preferred_parent;
    }
  }
  
  return r1 < r2 ? p1 : p2;
}
```

**MRHOF Characteristics:**
- Uses link quality metrics (ETX, latency, etc.)
- Hysteresis prevents frequent parent switching
- Better path quality than OF0
- Higher computational cost

**Sources:** [os/net/routing/rpl-classic/rpl-mrhof.c:96-305]()

---

## Extension Headers

RPL uses IPv6 extension headers to carry routing information in data packets.

### Hop-by-Hop (HBH) Header

The HBH header includes the RPL Option for rank verification and loop detection:

```mermaid
graph LR
    subgraph "HBH RPL Option Format"
        OPT_TYPE["Option Type: 0x63<br/>UIP_EXT_HDR_OPT_RPL"]
        OPT_LEN["Option Length"]
        FLAGS["Flags<br/>O|R|F|0"]
        INSTANCE["RPL Instance ID"]
        SENDER_RANK["Sender Rank<br/>2 bytes"]
    end
    
    OPT_TYPE --> OPT_LEN
    OPT_LEN --> FLAGS
    FLAGS --> INSTANCE
    INSTANCE --> SENDER_RANK
    
    subgraph "Flag Bits"
        O_FLAG["O: Down direction"]
        R_FLAG["R: Rank Error"]
        F_FLAG["F: Forwarding Error"]
    end
```

**HBH Processing:**

```c
// HBH option processing: os/net/routing/rpl-classic/rpl-ext-header.c:62-180
int rpl_ext_header_hbh_update(uint8_t *ext_buf, int opt_offset) {
  struct uip_ext_hdr_opt_rpl *rpl_opt = 
      (struct uip_ext_hdr_opt_rpl *)(ext_buf + opt_offset);
  
  uint16_t sender_rank = UIP_HTONS(rpl_opt->senderrank);
  int down = rpl_opt->flags & RPL_HDR_OPT_DOWN;
  
  // Check for rank errors (loop detection)
  if((down && sender_rank >= instance->current_dag->rank) ||
     (!down && sender_rank <= instance->current_dag->rank)) {
    // Potential loop detected
    rpl_opt->flags |= RPL_HDR_OPT_RANK_ERR;
    
    if(rpl_opt->flags & RPL_HDR_OPT_RANK_ERR) {
      // Drop packet, reset DIO timer
      rpl_reset_dio_timer(instance);
      return 0;
    }
  }
  
  return 1; // Packet OK to forward
}
```

**Sources:** [os/net/routing/rpl-classic/rpl-ext-header.c:62-180](), [os/net/routing/rpl-lite/rpl-ext-header.c:57-89]()

### Source Routing Header (SRH)

In non-storing mode, the root uses SRH to specify the complete path to destinations:

```mermaid
graph TB
    subgraph "SRH Format"
        RH_TYPE["Routing Type: 3<br/>RPL_RH_TYPE_SRH"]
        SEG_LEFT["Segments Left"]
        CMPR["CmprI | CmprE<br/>Compression"]
        PAD["Pad"]
        ADDRESSES["Compressed Addresses"]
    end
    
    RH_TYPE --> SEG_LEFT
    SEG_LEFT --> CMPR
    CMPR --> PAD
    PAD --> ADDRESSES
    
    subgraph "SRH Processing Steps"
        VALIDATE["Validate SRH<br/>srh_is_valid()"]
        DECOMPRESS["Decompress Next Hop"]
        UPDATE_DEST["Update IPv6 Dest"]
        DECREMENT["Decrement Segments Left"]
    end
    
    ADDRESSES --> VALIDATE
    VALIDATE --> DECOMPRESS
    DECOMPRESS --> UPDATE_DEST
    UPDATE_DEST --> DECREMENT
```

**SRH Update Processing:**

The SRH is processed at each hop to extract the next destination:

```c
// SRH update: os/net/routing/rpl-lite/rpl-ext-header.c:154-237
int rpl_ext_header_srh_update(void) {
  struct uip_routing_hdr *rh_header = 
      (struct uip_routing_hdr *)uipbuf_search_header(uip_buf, uip_len, 
                                                     UIP_PROTO_ROUTING);
  
  if(rh_header == NULL || rh_header->routing_type != RPL_RH_TYPE_SRH) {
    return 0;
  }
  
  uint8_t segments_left = rh_header->seg_left;
  
  if(segments_left == 0) {
    return 1; // We are the final destination
  }
  
  // Decompress next hop address
  uint8_t i = path_len - segments_left;
  uint8_t *addr_ptr = ((uint8_t *)rh_header) + addr_offset;
  memcpy((uint8_t *)&current_dest_addr + cmpr, addr_ptr, 16 - cmpr);
  
  // Swap IPv6 destination with address[i]
  uip_ipaddr_copy(&UIP_IP_BUF->destipaddr, &current_dest_addr);
  
  // Decrement segments left
  rh_header->seg_left--;
  
  return 1;
}
```

**Sources:** [os/net/routing/rpl-classic/rpl-ext-header.c:219-519](), [os/net/routing/rpl-lite/rpl-ext-header.c:154-237]()

---

## Orchestra

Orchestra is an autonomous TSCH scheduling mechanism that uses RPL topology information to allocate transmission slots without requiring explicit negotiation. While Orchestra is primarily a MAC-layer feature (detailed in [MAC Layer Protocols](#3.2)), it integrates tightly with RPL by:

**Orchestra's RPL Integration:**

1. **Parent-Child Relationships**: Allocates dedicated slots for parent-child communication based on preferred parent
2. **Rank-Based Scheduling**: Uses RPL rank to determine slot ownership in shared slots
3. **Topology Awareness**: Adapts schedule automatically as RPL topology changes

```mermaid
graph LR
    subgraph "RPL Topology Events"
        PARENT_CHANGE["Parent Switch<br/>RPL_CALLBACK_PARENT_SWITCH"]
        NEW_PARENT["New Parent Selected"]
        RANK_CHANGE["Rank Updated"]
    end
    
    subgraph "Orchestra Actions"
        UPDATE_SCHED["Update TSCH Schedule<br/>orchestra_callback_parent_switch()"]
        ADD_LINK["Add Link to New Parent"]
        REMOVE_LINK["Remove Link to Old Parent"]
        RECOMPUTE["Recompute Slot Ownership"]
    end
    
    PARENT_CHANGE --> UPDATE_SCHED
    NEW_PARENT --> ADD_LINK
    RANK_CHANGE --> RECOMPUTE
    UPDATE_SCHED --> ADD_LINK
    UPDATE_SCHED --> REMOVE_LINK
```

Orchestra rules determine which nodes can transmit in which slots based on:
- Sender-based rule: Nodes transmit in slots based on their own address
- Receiver-based rule: Nodes receive in slots based on their own address  
- Common shared rule: All nodes share slots based on RPL rank

**Sources:** [os/services/orchestra/](), [os/net/routing/rpl-classic/rpl-dag.c:259-268]()

---

## Configuration and Build Options

RPL implementation is selected at compile time via `MAKE_ROUTING` in the Makefile:

```makefile
# Select RPL-Lite (default)
MAKE_ROUTING = rpl-lite

# Select RPL-Classic
MAKE_ROUTING = rpl-classic

# Select null routing
MAKE_ROUTING = nullrouting
```

**Key Configuration Parameters:**

| Parameter | Default | Purpose |
|-----------|---------|---------|
| `RPL_DEFAULT_INSTANCE` | 0x1e | Default RPL instance ID |
| `RPL_MIN_HOPRANKINC` | 256 | Minimum rank increase per hop |
| `RPL_MAX_RANKINC` | 0 (unlimited) | Maximum rank increase from min_rank |
| `RPL_DIO_INTERVAL_MIN` | 12 (4096ms) | Minimum DIO interval (2^12 ms) |
| `RPL_DIO_INTERVAL_DOUBLINGS` | 8 | Number of interval doublings |
| `RPL_DIO_REDUNDANCY` | 10 | Trickle redundancy constant |
| `RPL_DEFAULT_LIFETIME` | 0xff | Default route lifetime |
| `RPL_PROBING_INTERVAL` | 60s | Parent probing interval (RPL-Lite) |
| `RPL_MOP_DEFAULT` | 2 | Mode of operation (storing) |

**Sources:** [os/net/routing/rpl-classic/rpl-conf.h](), [os/net/routing/rpl-lite/rpl-conf.h](), [Makefile.include:204-238]()

---

## Multicast Support

Both RPL implementations support multicast routing with RPL-specific multicast forwarding engines:

**Multicast Engines:**

- **SMRF (Stateless Multicast RPL Forwarding)**: Simple flooding with loop prevention [os/net/ipv6/multicast/smrf.c]()
- **ESMRF (Enhanced SMRF)**: SMRF with reduced duplicate transmissions [os/net/ipv6/multicast/esmrf.c:1-400]()
- **ROLL-TM (RPL Optimized multicast routing)**: Stateful multicast using RPL topology [os/net/ipv6/multicast/roll-tm.c:1-700]()

Multicast packets use the all-RPL-nodes multicast address (`ff02::1a`) for control messages and application-specific groups for data.

**Sources:** [os/net/ipv6/multicast/esmrf.c:53-54](), [os/net/routing/rpl-classic/rpl-icmp6.c:271-272]()

---

# Page: Border Router

# Border Router

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Makefile.embedded](Makefile.embedded)
- [Makefile.identify-target](Makefile.identify-target)
- [Makefile.tools](Makefile.tools)
- [arch/cpu/native/net/tun6-net.c](arch/cpu/native/net/tun6-net.c)
- [arch/cpu/native/net/tun6-net.h](arch/cpu/native/net/tun6-net.h)
- [arch/cpu/native/watchdog.c](arch/cpu/native/watchdog.c)
- [arch/platform/native/cfs-posix-dir.c](arch/platform/native/cfs-posix-dir.c)
- [arch/platform/native/cfs-posix.c](arch/platform/native/cfs-posix.c)
- [examples/rpl-border-router/webserver/httpd-simple.c](examples/rpl-border-router/webserver/httpd-simple.c)
- [examples/rpl-border-router/webserver/httpd-simple.h](examples/rpl-border-router/webserver/httpd-simple.h)
- [os/services/rpl-border-router/embedded/Makefile.embedded](os/services/rpl-border-router/embedded/Makefile.embedded)
- [os/services/rpl-border-router/embedded/README.md](os/services/rpl-border-router/embedded/README.md)
- [os/services/rpl-border-router/embedded/border-router-embedded.c](os/services/rpl-border-router/embedded/border-router-embedded.c)
- [os/services/rpl-border-router/native/Makefile.native](os/services/rpl-border-router/native/Makefile.native)
- [os/services/rpl-border-router/native/border-router-cmds.c](os/services/rpl-border-router/native/border-router-cmds.c)
- [os/services/rpl-border-router/native/border-router-native.c](os/services/rpl-border-router/native/border-router-native.c)
- [os/services/rpl-border-router/native/border-router.h](os/services/rpl-border-router/native/border-router.h)
- [os/services/rpl-border-router/native/slip-config.c](os/services/rpl-border-router/native/slip-config.c)
- [os/services/rpl-border-router/native/slip-dev.c](os/services/rpl-border-router/native/slip-dev.c)
- [os/services/rpl-border-router/native/tun-bridge.c](os/services/rpl-border-router/native/tun-bridge.c)
- [tools/serial-io/Makefile](tools/serial-io/Makefile)
- [tools/serial-io/serialdump.c](tools/serial-io/serialdump.c)
- [tools/serial-io/tools-utils.c](tools/serial-io/tools-utils.c)
- [tools/serial-io/tools-utils.h](tools/serial-io/tools-utils.h)
- [tools/serial-io/tunslip6.c](tools/serial-io/tunslip6.c)

</details>



This page describes the border router implementation in Contiki-NG, which provides connectivity between an IPv6-based 6LoWPAN network and the external IP network. The border router acts as a gateway, enabling communication between low-power wireless sensor nodes and standard IPv6 hosts.

For information about the routing protocols used within the 6LoWPAN network (RPL), see [Routing Protocols](#3.3). For details about the IPv6 and 6LoWPAN stack, see [IPv6 and 6LoWPAN](#3.1).

## Overview

Contiki-NG provides two distinct border router deployment models:

1. **Native Border Router**: Runs on the host operating system (Linux/macOS) using the native platform, bridging between a host network interface and a 6LoWPAN network via SLIP
2. **Embedded Border Router**: Runs on embedded hardware with the host-side `tunslip6` tool providing the network bridge

Both implementations share the common goal of routing packets between IPv6 networks and 6LoWPAN networks, performing necessary protocol translations and acting as the RPL DAG root.

## Border Router Architectures

The following diagram illustrates the two deployment models:

```mermaid
graph TB
    subgraph "Native Border Router Deployment"
        NATIVE_HOST[Host OS Network]
        TUN_IFACE[TUN Interface<br/>tun6-net.c<br/>fd00::1/64]
        NATIVE_BR[Native Border Router<br/>border-router.native]
        SLIP_NATIVE[SLIP Connection<br/>slip-dev.c]
        RADIO_DEV[Slip Radio Device<br/>or other BR]
    end
    
    subgraph "Embedded Border Router Deployment"
        HOST_NET[Host OS Network]
        TUNSLIP[tunslip6 Tool<br/>tunslip6.c]
        SERIAL[Serial Connection<br/>UART]
        EMBEDDED_BR[Embedded Border Router<br/>border-router-embedded.c]
        RADIO_HW[Radio Hardware<br/>CC2538/nRF52]
    end
    
    NATIVE_HOST <--> TUN_IFACE
    TUN_IFACE <--> NATIVE_BR
    NATIVE_BR <--> SLIP_NATIVE
    SLIP_NATIVE <-.Serial/TCP.-> RADIO_DEV
    
    HOST_NET <--> TUNSLIP
    TUNSLIP <-.Serial.-> SERIAL
    SERIAL <--> EMBEDDED_BR
    EMBEDDED_BR <--> RADIO_HW
    
    style TUN_IFACE fill:#e1f5ff
    style TUNSLIP fill:#e1f5ff
    style NATIVE_BR fill:#ffe1e1
    style EMBEDDED_BR fill:#ffe1e1
```

**Sources:** [arch/cpu/native/net/tun6-net.c](), [os/services/rpl-border-router/native/border-router-native.c](), [os/services/rpl-border-router/embedded/border-router-embedded.c](), [tools/serial-io/tunslip6.c]()

## Native Border Router

The native border router runs as a regular POSIX process and creates a virtual TUN network interface to bridge the host OS network with a 6LoWPAN network.

### TUN/TAP Interface Management

The TUN interface is created and managed by `tun6_net_init()` in [arch/cpu/native/net/tun6-net.c:391-419](). This function:

1. Allocates a TUN device using platform-specific system calls
2. Configures the interface with IPv6 address and MTU
3. Registers file descriptor callbacks for packet I/O
4. Sets up signal handlers for cleanup

Platform-specific TUN allocation:

| Platform | Implementation | Device Path |
|----------|----------------|-------------|
| Linux | `ioctl(TUNSETIFF)` with `IFF_TUN` flag | `/dev/net/tun` |
| macOS | `connect()` to `UTUN_CONTROL_NAME` | `utun10` (default) |
| Other BSD | `open()` device file | `/dev/tunN` |

The TUN device name and IPv6 prefix are configurable via command-line options:

- `-t <device>` - TUN device name (default: `tun0` on Linux, `utun10` on macOS)
- `--prefix <prefix>` - IPv6 subnet prefix (default: `fd00::1/64`)
- `--mtu <size>` - MTU size (default: 1500)

**Sources:** [arch/cpu/native/net/tun6-net.c:279-389](), [arch/cpu/native/net/tun6-net.c:108-177]()

### Network Driver Implementation

The native border router implements the `network_driver` interface defined in [arch/cpu/native/net/tun6-net.c:545-550]():

```mermaid
graph LR
    subgraph "TUN Network Driver tun6_net_driver"
        INIT[network_init]
        INPUT[network_input]
        OUTPUT[network_output]
    end
    
    subgraph "Packet Flow"
        TUN_IN[tun_input]
        TUN_OUT[tun6_net_output]
        UIP_BUF[uip_buf]
        TCPIP[tcpip_input]
    end
    
    INIT --> TUN_IN
    OUTPUT --> TUN_OUT
    
    TUN_IN -->|read from TUN fd| UIP_BUF
    UIP_BUF --> TCPIP
    
    UIP_BUF -->|write to TUN fd| TUN_OUT
```

The packet flow:

1. **Incoming packets** (from host OS): The select callback `handle_fd()` [arch/cpu/native/net/tun6-net.c:493-504]() detects readable data, calls `tun_input()` [arch/cpu/native/net/tun6-net.c:509-516](), which reads into `uip_buf` and invokes `tcpip_input()`
2. **Outgoing packets** (to host OS): `network_output()` [arch/cpu/native/net/tun6-net.c:526-536]() writes `uip_buf` contents to the TUN file descriptor via `tun6_net_output()` [arch/cpu/native/net/tun6-net.c:421-448]()

Platform differences in packet framing:
- **Linux**: Raw IPv6 packets (with `IFF_NO_PI` flag)
- **macOS**: 4-byte header containing `AF_INET6` prepended to each packet

**Sources:** [arch/cpu/native/net/tun6-net.c:509-550](), [arch/cpu/native/net/tun6-net.c:421-477]()

### SLIP Connection to Radio

The native border router can connect to a slip-radio device or another border router via SLIP over serial or TCP. This is handled by `slip_init()` in [os/services/rpl-border-router/native/slip-dev.c:506-561]().

Connection options:
- `-s <device>` - Serial device (e.g., `/dev/ttyUSB0`)
- `-a <host> -p <port>` - TCP connection to remote host
- Default: Tries `/dev/ttyUSB0`, `/dev/cuaU0`, `/dev/ucom0`

**Sources:** [os/services/rpl-border-router/native/slip-dev.c:506-561](), [os/services/rpl-border-router/native/slip-config.c:126-166]()

### Border Router Process

The main border router process is defined in [os/services/rpl-border-router/native/border-router-native.c:107-157]():

```mermaid
stateDiagram-v2
    [*] --> Initialize
    Initialize --> RequestMAC: Start processes
    RequestMAC --> WaitMAC: Send "?M"
    WaitMAC --> WaitMAC: Timeout, retry
    WaitMAC --> ConfigPrefix: MAC received
    ConfigPrefix --> ConfigureRouting: Parse prefix
    ConfigureRouting --> Running: Init routing
    Running --> Running: Process events
```

**Initialization sequence:**

1. Start `border_router_cmd_process` for command handling
2. Parse command-line arguments via `slip_config_handle_arguments()`
3. Initialize TUN interface via `tun_init()`
4. Request MAC address from slip-radio device by sending `"?M"` command
5. Wait for MAC address response (retrying every second)
6. Set MAC address via `border_router_set_mac()` [os/services/rpl-border-router/native/border-router-native.c:79-98]()
7. Initialize routing (RPL) with `NETSTACK_ROUTING.init()`
8. Configure IPv6 prefix from command-line or default
9. Enter main event loop

**Sources:** [os/services/rpl-border-router/native/border-router-native.c:107-157](), [os/services/rpl-border-router/native/tun-bridge.c:71-81]()

## Embedded Border Router

The embedded border router runs directly on sensor hardware and requires the `tunslip6` host-side tool to bridge to the host network.

### tunslip6 Host Tool

The `tunslip6` utility [tools/serial-io/tunslip6.c]() creates a TUN interface on the host and forwards packets via SLIP to/from the embedded device.

Command-line usage:
```
tunslip6 [-s <serial>] [-B <baudrate>] [-t <tun>] <ipv6prefix>
```

Key parameters:

| Option | Purpose | Default |
|--------|---------|---------|
| `-s` | Serial device | `/dev/ttyUSB0` |
| `-B` | Baud rate | 115200 |
| `-t` | TUN device name | `tun0` |
| `-a <host> -p <port>` | TCP connection (for Cooja) | - |
| `-d <ms>` | Delay between packets | 0 |
| `-v <level>` | Verbosity (0-5) | 2 |

The tool performs three main functions:

1. **TUN interface creation**: Platform-specific allocation [tools/serial-io/tunslip6.c:598-706]()
2. **Serial port configuration**: Sets baud rate, raw mode, flow control [tools/serial-io/tunslip6.c:535-583]()
3. **Packet bridging**: Bidirectional forwarding between TUN and serial

**Sources:** [tools/serial-io/tunslip6.c:845-1178](), [Makefile.tools:9-16]()

### Embedded Process

The embedded border router process [os/services/rpl-border-router/embedded/border-router-embedded.c:57-106]() follows a simpler initialization:

```mermaid
stateDiagram-v2
    [*] --> PowerOn
    PowerOn --> RadioOff: Prevent joining DAG
    RadioOff --> WaitPrefix: Request prefix
    WaitPrefix --> WaitPrefix: Timeout, retry
    WaitPrefix --> RadioOn: Prefix received
    RadioOn --> InitRouting: Turn on MAC
    InitRouting --> Running: Become DAG root
    Running --> Running: Handle events
```

The radio is kept off initially to prevent the node from joining an existing DAG before it's configured as a border router. Once the prefix is received via SLIP, the node turns on its radio, initializes routing, and becomes the RPL DAG root.

**Sources:** [os/services/rpl-border-router/embedded/border-router-embedded.c:57-106]()

## SLIP Protocol Implementation

The Serial Line Internet Protocol (SLIP) encapsulates IPv6 packets for transmission over serial connections. Both the native border router and `tunslip6` implement SLIP with the following framing:

### SLIP Character Encoding

| Byte Value | Constant | Purpose |
|------------|----------|---------|
| `0300` (octal) | `SLIP_END` | Frame delimiter |
| `0333` (octal) | `SLIP_ESC` | Escape character |
| `0334` (octal) | `SLIP_ESC_END` | Escaped END |
| `0335` (octal) | `SLIP_ESC_ESC` | Escaped ESC |

Encoding algorithm [os/services/rpl-border-router/native/slip-dev.c:359-411]():
- Each packet starts and ends with `SLIP_END`
- If data contains `SLIP_END`, send `SLIP_ESC` + `SLIP_ESC_END`
- If data contains `SLIP_ESC`, send `SLIP_ESC` + `SLIP_ESC_ESC`

### Packet Flow Diagram

```mermaid
sequenceDiagram
    participant Host as Host OS
    participant TUN as TUN Interface
    participant BR as Border Router
    participant SLIP as SLIP Encoder
    participant Serial as Serial Port
    participant Radio as Radio Device
    
    Host->>TUN: IPv6 packet
    TUN->>BR: tun_input()
    BR->>BR: tcpip_input()
    BR->>BR: 6LoWPAN processing
    BR->>SLIP: write_to_serial()
    SLIP->>SLIP: SLIP encoding
    SLIP->>Serial: Write bytes
    Serial->>Radio: Transmit
    
    Radio->>Serial: Receive
    Serial->>SLIP: Read bytes
    SLIP->>SLIP: SLIP decoding
    SLIP->>BR: slip_packet_input()
    BR->>BR: NETSTACK_MAC.input()
    BR->>BR: 6LoWPAN processing
    BR->>TUN: tun6_net_output()
    TUN->>Host: IPv6 packet
```

**Sources:** [os/services/rpl-border-router/native/slip-dev.c:169-286](), [os/services/rpl-border-router/native/slip-dev.c:359-411](), [tools/serial-io/tunslip6.c:176-363]()

## Border Router Command Protocol

The border router implements a command protocol over SLIP for configuration and diagnostics. Commands are ASCII strings prefixed with special characters.

### Command Format

Commands start with either `!` (configuration) or `?` (query):

```mermaid
graph TD
    CMD[Command Byte]
    CMD -->|"! (0x21)"| CONFIG[Configuration Command]
    CMD -->|"? (0x3F)"| QUERY[Query Command]
    
    CONFIG --> MAC[M - Set MAC address]
    CONFIG --> PARAM[V - Set radio parameter]
    CONFIG --> REPORT[R - Packet report]
    
    QUERY --> MAC_Q[M - Request MAC]
    QUERY --> CHAN_Q[C - Request channel]
    QUERY --> PAN_Q[P - Request PAN ID]
    QUERY --> STAT_Q[S - Request statistics]
```

### Command Implementations

Command handler in [os/services/rpl-border-router/native/border-router-cmds.c:113-201]():

**Configuration commands (`!`):**
- `!M<16-hex-digits>` - Set MAC address [os/services/rpl-border-router/native/border-router-cmds.c:149-152]()
- `!V<id><param><value>` - Set radio parameter (channel, PAN ID)
- `!G` - Trigger global repair (from stdin)

**Query commands (`?`):**
- `?M` - Request MAC address [os/services/rpl-border-router/native/border-router-cmds.c:172-184]()
- `?C` - Request radio channel
- `?P` - Request PAN ID
- `?S` - Request border router statistics

The command context (`CMD_CONTEXT_STDIO` or `CMD_CONTEXT_RADIO`) determines whether the command came from the console or the radio device, affecting how responses are routed.

**Sources:** [os/services/rpl-border-router/native/border-router-cmds.c:113-201](), [os/services/rpl-border-router/native/border-router.h:44-52]()

## Network Prefix Configuration

The border router configures the IPv6 network prefix for the 6LoWPAN network. This prefix is used by all nodes to form their global IPv6 addresses.

### Prefix Setting Mechanisms

```mermaid
graph TB
    START[Border Router Start]
    START --> CMD_ARG{Command Line<br/>Argument?}
    CMD_ARG -->|Yes| PARSE[Parse Prefix]
    CMD_ARG -->|No| DEFAULT[Use Default]
    
    PARSE --> SET_DEFAULT[set_default_prefix]
    DEFAULT --> SET_DEFAULT
    
    SET_DEFAULT --> UIP_DS6[uip_ds6_set_default_prefix]
    UIP_DS6 --> ROUTING[NETSTACK_ROUTING.init]
    ROUTING --> DAG_ROOT[Become DAG Root]
    
    style SET_DEFAULT fill:#e1f5ff
    style DAG_ROOT fill:#ffe1e1
```

**Native border router:** Prefix specified as command-line argument [os/services/rpl-border-router/native/border-router-native.c:133-146]():
```
./border-router.native fd00::1/64
```

**Embedded border router:** Prefix sent from host via `tunslip6` [tools/serial-io/tunslip6.c:1004]():
```
sudo tunslip6 -s /dev/ttyUSB0 fd00::1/64
```

The prefix is parsed in [arch/cpu/native/net/tun6-net.c:108-128]() and applied via `uip_ds6_set_default_prefix()`. The border router then advertises this prefix in RPL DIO messages so other nodes can auto-configure their addresses.

**Sources:** [arch/cpu/native/net/tun6-net.c:108-143](), [os/services/rpl-border-router/native/border-router-native.c:133-146]()

## Build System Integration

The border router can be built and run using make targets defined in platform-specific Makefiles.

### Native Border Router Targets

[os/services/rpl-border-router/native/Makefile.native:6-21]():

| Target | Purpose | Command |
|--------|---------|---------|
| `connect-router` | Run border router with serial connection | `sudo rlwrap build/native/border-router.native -s $(PORT) $(PREFIX)` |
| `connect-router-cooja` | Run border router with TCP to Cooja | `sudo rlwrap build/native/border-router.native -a localhost $(PREFIX)` |

Configuration variables:
- `PORT` - Serial device path
- `PREFIX` - IPv6 prefix (default: `fd00::1/64`)
- `MAKE_MAC` - Set to `MAKE_MAC_OTHER` (bypass normal MAC layer)
- `MAKE_NET` - Set to `MAKE_NET_IPV6` (full IPv6 stack)

### Embedded Border Router Targets

[os/services/rpl-border-router/embedded/Makefile.embedded:1-14]():

| Target | Purpose | Command |
|--------|---------|---------|
| `connect-router` | Bridge via tunslip6 | `sudo $(TUNSLIP6) -s $(PORT) $(PREFIX)` |
| `connect-router-cooja` | Bridge to Cooja simulation | `sudo $(TUNSLIP6) -a 127.0.0.1 $(PREFIX)` |

The `tunslip6` binary is built automatically when needed via [Makefile.tools:9-16]().

**Sources:** [os/services/rpl-border-router/native/Makefile.native](), [os/services/rpl-border-router/embedded/Makefile.embedded](), [Makefile.tools]()

## Platform-Specific Considerations

### Interface Configuration

The border router configures the TUN interface differently per platform:

**Linux** [arch/cpu/native/net/tun6-net.c:263-266]():
```bash
ifconfig tun0 inet `hostname` mtu 1500 up
ifconfig tun0 add fd00::1/64
```

**macOS** [arch/cpu/native/net/tun6-net.c:266-269]():
```bash
ifconfig utun10 inet6 mtu 1500 up
ifconfig utun10 inet6 fd00::1/64 add
sysctl -w net.inet6.ip6.forwarding=1
```

The cleanup process [arch/cpu/native/net/tun6-net.c:209-246]() ensures the interface is properly shut down on exit, removing routes and IPv6 addresses.

### Serial Device Defaults

Different platforms use different default serial device paths:

| Platform | Default Device | Alternative |
|----------|----------------|-------------|
| Linux | `/dev/ttyUSB0` | - |
| FreeBSD 6 | `/dev/cuaU0` | - |
| FreeBSD 5 | `/dev/ucom0` | - |

**Sources:** [arch/cpu/native/net/tun6-net.c:209-277](), [os/services/rpl-border-router/native/slip-dev.c:530-539]()

---

# Page: Application Layer

# Application Layer

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [arch/platform/cc26x0-cc13x0/launchpad/board-buttons.c](arch/platform/cc26x0-cc13x0/launchpad/board-buttons.c)
- [examples/6tisch/timesync-demo/Makefile](examples/6tisch/timesync-demo/Makefile)
- [examples/6tisch/timesync-demo/README.md](examples/6tisch/timesync-demo/README.md)
- [examples/6tisch/timesync-demo/node.c](examples/6tisch/timesync-demo/node.c)
- [examples/6tisch/timesync-demo/project-conf.h](examples/6tisch/timesync-demo/project-conf.h)
- [examples/libs/logging/Makefile](examples/libs/logging/Makefile)
- [examples/libs/logging/README.md](examples/libs/logging/README.md)
- [examples/libs/logging/logging.c](examples/libs/logging/logging.c)
- [examples/libs/logging/project-conf.h](examples/libs/logging/project-conf.h)
- [examples/libs/timers/Makefile](examples/libs/timers/Makefile)
- [examples/libs/timers/all-timers.c](examples/libs/timers/all-timers.c)
- [examples/libs/trickle-library/Makefile](examples/libs/trickle-library/Makefile)
- [examples/mqtt-client/mqtt-client.c](examples/mqtt-client/mqtt-client.c)
- [examples/mqtt-client/project-conf.h](examples/mqtt-client/project-conf.h)
- [examples/platform-specific/cc26x0-cc13x0/cc26x0-web-demo/cc26x0-web-demo.c](examples/platform-specific/cc26x0-cc13x0/cc26x0-web-demo/cc26x0-web-demo.c)
- [examples/platform-specific/cc26x0-cc13x0/cc26x0-web-demo/mqtt-client.c](examples/platform-specific/cc26x0-cc13x0/cc26x0-web-demo/mqtt-client.c)
- [os/net/app-layer/mqtt/mqtt-prop.c](os/net/app-layer/mqtt/mqtt-prop.c)
- [os/net/app-layer/mqtt/mqtt-prop.h](os/net/app-layer/mqtt/mqtt-prop.h)
- [os/net/app-layer/mqtt/mqtt.c](os/net/app-layer/mqtt/mqtt.c)
- [os/net/app-layer/mqtt/mqtt.h](os/net/app-layer/mqtt/mqtt.h)
- [os/net/ipv6/sicslowpan.h](os/net/ipv6/sicslowpan.h)
- [os/net/ipv6/uip-debug.h](os/net/ipv6/uip-debug.h)
- [os/net/ipv6/uiplib.c](os/net/ipv6/uiplib.c)
- [os/net/ipv6/uiplib.h](os/net/ipv6/uiplib.h)
- [os/services/lwm2m/lwm2m-queue-mode-object.h](os/services/lwm2m/lwm2m-queue-mode-object.h)
- [os/services/lwm2m/lwm2m-queue-mode.h](os/services/lwm2m/lwm2m-queue-mode.h)
- [os/services/shell/shell-commands.c](os/services/shell/shell-commands.c)
- [os/services/shell/shell-commands.h](os/services/shell/shell-commands.h)
- [os/services/shell/shell.c](os/services/shell/shell.c)
- [os/services/shell/shell.h](os/services/shell/shell.h)
- [os/sys/autostart.c](os/sys/autostart.c)
- [os/sys/autostart.h](os/sys/autostart.h)
- [os/sys/log-conf.h](os/sys/log-conf.h)
- [os/sys/log.c](os/sys/log.c)
- [os/sys/log.h](os/sys/log.h)

</details>



The Application Layer in Contiki-NG provides abstractions, protocols, and utilities for building IoT applications. This document covers the core components that enable application development, including the process and event system, timers, MQTT client, shell interface, and logging system. For information about the network stack that supports these application layer components, see [Network Stack](#3).

## Overview

The Contiki-NG Application Layer sits atop the operating system core and network stack, providing developers with the tools needed to build applications for resource-constrained IoT devices. The key components include:

```mermaid
graph TD
    subgraph "Application Layer"
        Process["Process & Event System"]
        Timers["Timer Subsystems"]
        MQTT["MQTT Client"]
        Shell["Shell Interface"]
        Logging["Logging System"]
    end

    Process --> Timers
    Process --> MQTT
    Process --> Shell
    
    Logging -->|"Used by"| Process
    Logging -->|"Used by"| MQTT
    Logging -->|"Used by"| Shell
    
    MQTT -->|"Uses"| NetworkStack["Network Stack"]
    Shell -->|"Interfaces with"| NetworkStack
    
    style Process fill:#f5f5f5,stroke:#333
    style Timers fill:#f5f5f5,stroke:#333
    style MQTT fill:#f5f5f5,stroke:#333
    style Shell fill:#f5f5f5,stroke:#333
    style Logging fill:#f5f5f5,stroke:#333
    style NetworkStack fill:#f5f5f5,stroke:#333
```

Sources: [os/sys/process.h](), [os/sys/ctimer.h](), [os/net/app-layer/mqtt/mqtt.h](), [os/services/shell/shell.h](), [os/sys/log.h]()

## Process and Event System

The Process and Event System forms the foundation of Contiki-NG's application model, providing a lightweight cooperative threading mechanism based on protothreads.

### Process Abstraction

A process in Contiki-NG is defined using the `PROCESS()` macro, which creates a protothread function that runs when events are delivered to it. Processes are scheduled cooperatively, meaning they must yield control explicitly.

```mermaid
graph TD
    subgraph "Process Lifecycle"
        Init["PROCESS_BEGIN()"]
        Running["Running State"]
        Waiting["Waiting (yield)"]
        Exit["PROCESS_END()"]
    end
    
    Init --> Running
    Running -->|"PROCESS_YIELD()"| Waiting
    Waiting -->|"Event received"| Running
    Running -->|"Task complete"| Exit
    
    subgraph "Event Types"
        NONE["PROCESS_EVENT_NONE"]
        INIT["PROCESS_EVENT_INIT"]
        POLL["PROCESS_EVENT_POLL"]
        EXIT["PROCESS_EVENT_EXIT"]
        CONTINUE["PROCESS_EVENT_CONTINUE"]
        TIMER["PROCESS_EVENT_TIMER"]
    end
    
    style Init fill:#f5f5f5,stroke:#333
    style Running fill:#f5f5f5,stroke:#333
    style Waiting fill:#f5f5f5,stroke:#333
    style Exit fill:#f5f5f5,stroke:#333
    style NONE fill:#f5f5f5,stroke:#333
    style INIT fill:#f5f5f5,stroke:#333
    style POLL fill:#f5f5f5,stroke:#333
    style EXIT fill:#f5f5f5,stroke:#333
    style CONTINUE fill:#f5f5f5,stroke:#333
    style TIMER fill:#f5f5f5,stroke:#333
```

Sources: [os/sys/process.c](), [os/sys/process.h](), [doc/programming/Processes-and-events.md]()

### Process API

The key functions and macros for process management include:

| Function/Macro | Description |
|----------------|-------------|
| `PROCESS(name, strname)` | Defines a process |
| `PROCESS_THREAD(name, ev, data)` | Defines a process thread function |
| `PROCESS_BEGIN()` | Starts a process thread |
| `PROCESS_END()` | Ends a process thread |
| `PROCESS_WAIT_EVENT()` | Waits for any event |
| `PROCESS_WAIT_EVENT_UNTIL(c)` | Waits for an event with a condition |
| `PROCESS_YIELD()` | Yields execution to other processes |
| `process_start(p, data)` | Starts a process |
| `process_exit(p)` | Exits a process |
| `process_post(p, ev, data)` | Posts an event to a process |
| `process_poll(p)` | Polls a process |

Sources: [os/sys/process.c:119-225](), [os/sys/process.h:121-201]()

## Timer Subsystems

Contiki-NG provides several timer abstractions for various timing needs:

### Timer Types

```mermaid
graph TD
    subgraph "Timer Subsystems"
        Timer["Timer - Simple timer"]
        STimer["STimer - Second-level timer"]
        ETimer["ETimer - Event timer"]
        CTimer["CTimer - Callback timer"]
    end
    
    Timer -->|"Basic timing"| App["Applications"]
    STimer -->|"Second-level timing"| App
    ETimer -->|"Event-based timing"| Process["Process system"]
    CTimer -->|"Callback-based timing"| App
    
    CTimer -->|"Uses"| ETimer
    ETimer -->|"Posts events to"| Process
    
    style Timer fill:#f5f5f5,stroke:#333
    style STimer fill:#f5f5f5,stroke:#333
    style ETimer fill:#f5f5f5,stroke:#333
    style CTimer fill:#f5f5f5,stroke:#333
    style App fill:#f5f5f5,stroke:#333
    style Process fill:#f5f5f5,stroke:#333
```

Sources: [os/sys/ctimer.c](), [os/sys/ctimer.h](), [os/sys/etimer.c](), [os/sys/etimer.h](), [os/sys/stimer.c](), [os/sys/stimer.h]()

### Callback Timers (CTimer)

Callback timers execute a specified function when they expire, providing a convenient way to schedule actions.

```c
struct ctimer {
  struct ctimer *next;
  struct etimer etimer;
  struct process *p;
  void (*f)(void *);
  void *ptr;
};
```

Key functions for callback timers:

| Function | Description |
|----------|-------------|
| `ctimer_set(c, t, f, ptr)` | Sets a callback timer |
| `ctimer_reset(c)` | Resets a timer with the same interval |
| `ctimer_restart(c)` | Restarts a timer from current time |
| `ctimer_stop(c)` | Stops a timer |
| `ctimer_expired(c)` | Checks if a timer has expired |

Sources: [os/sys/ctimer.c:84-168](), [os/sys/ctimer.h:62-69]()

## MQTT Client

The MQTT client provides a publish/subscribe messaging protocol implementation for IoT applications. It supports MQTT versions 3.1, 3.1.1, and 5, with various quality of service levels.

### MQTT Architecture

```mermaid
graph TD
    subgraph "MQTT Client Architecture"
        API["MQTT API"]
        Conn["Connection Management"]
        PubSub["Pub/Sub Handling"]
        QoS["QoS Implementation"]
        Will["Last Will & Testament"]
        Auth["Authentication"]
        Props["MQTTv5 Properties"]
    end
    
    App["Application"] -->|"Uses"| API
    API -->|"Manages"| Conn
    API -->|"Uses"| PubSub
    API -->|"Configures"| QoS
    API -->|"Sets"| Will
    API -->|"Provides"| Auth
    API -->|"Sets"| Props
    
    Conn -->|"Sends/Receives"| TCP["TCP Socket"]
    
    subgraph "Event Handling"
        Callbacks["Event Callbacks"]
        Events["MQTT Events"]
    end
    
    Conn -->|"Triggers"| Events
    Events -->|"Call"| Callbacks
    Callbacks -->|"Notify"| App
    
    style API fill:#f5f5f5,stroke:#333
    style Conn fill:#f5f5f5,stroke:#333
    style PubSub fill:#f5f5f5,stroke:#333
    style QoS fill:#f5f5f5,stroke:#333
    style Will fill:#f5f5f5,stroke:#333
    style Auth fill:#f5f5f5,stroke:#333
    style Props fill:#f5f5f5,stroke:#333
    style App fill:#f5f5f5,stroke:#333
    style TCP fill:#f5f5f5,stroke:#333
    style Callbacks fill:#f5f5f5,stroke:#333
    style Events fill:#f5f5f5,stroke:#333
```

Sources: [os/net/app-layer/mqtt/mqtt.c](), [os/net/app-layer/mqtt/mqtt.h](), [examples/mqtt-client/mqtt-client.c]()

### MQTT Connection States

The MQTT client maintains various connection states:

```mermaid
stateDiagram-v2
    [*] --> MQTT_CONN_STATE_NOT_CONNECTED
    MQTT_CONN_STATE_NOT_CONNECTED --> MQTT_CONN_STATE_DNS_LOOKUP: mqtt_connect()
    MQTT_CONN_STATE_DNS_LOOKUP --> MQTT_CONN_STATE_TCP_CONNECTING: DNS resolved
    MQTT_CONN_STATE_TCP_CONNECTING --> MQTT_CONN_STATE_TCP_CONNECTED: TCP connected
    MQTT_CONN_STATE_TCP_CONNECTED --> MQTT_CONN_STATE_CONNECTING_TO_BROKER: Send CONNECT
    MQTT_CONN_STATE_CONNECTING_TO_BROKER --> MQTT_CONN_STATE_CONNECTED_TO_BROKER: CONNACK received
    
    MQTT_CONN_STATE_CONNECTED_TO_BROKER --> MQTT_CONN_STATE_DISCONNECTING: mqtt_disconnect()
    MQTT_CONN_STATE_DISCONNECTING --> MQTT_CONN_STATE_NOT_CONNECTED: Disconnected
    
    MQTT_CONN_STATE_DNS_LOOKUP --> MQTT_CONN_STATE_DNS_ERROR: DNS error
    MQTT_CONN_STATE_TCP_CONNECTING --> MQTT_CONN_STATE_ERROR: TCP error
    MQTT_CONN_STATE_CONNECTING_TO_BROKER --> MQTT_CONN_STATE_ERROR: Connection error
```

Sources: [os/net/app-layer/mqtt/mqtt.h:274-287](), [os/net/app-layer/mqtt/mqtt.c:278-302]()

### MQTT API

The key functions of the MQTT client API include:

| Function | Description |
|----------|-------------|
| `mqtt_register()` | Initializes the MQTT engine |
| `mqtt_connect()` | Connects to an MQTT broker |
| `mqtt_disconnect()` | Disconnects from a broker |
| `mqtt_publish()` | Publishes a message to a topic |
| `mqtt_subscribe()` | Subscribes to a topic |
| `mqtt_unsubscribe()` | Unsubscribes from a topic |
| `mqtt_set_username_password()` | Sets authentication credentials |
| `mqtt_set_last_will()` | Configures a last will message |

Sources: [os/net/app-layer/mqtt/mqtt.h:591-754](), [os/net/app-layer/mqtt/mqtt.c:376-455]()

### MQTT Events

The client provides event callbacks for various MQTT events:

| Event | Description |
|-------|-------------|
| `MQTT_EVENT_CONNECTED` | Connected to the broker |
| `MQTT_EVENT_DISCONNECTED` | Disconnected from the broker |
| `MQTT_EVENT_PUBLISH` | Received a message from a subscribed topic |
| `MQTT_EVENT_SUBACK` | Subscription acknowledgment received |
| `MQTT_EVENT_UNSUBACK` | Unsubscription acknowledgment received |
| `MQTT_EVENT_PUBACK` | Publish acknowledgment received (QoS 1) |
| `MQTT_EVENT_ERROR` | Generic error occurred |

Sources: [os/net/app-layer/mqtt/mqtt.h:218-236](), [examples/mqtt-client/mqtt-client.c:351-421]()

## Shell Interface

The shell interface provides a command-line interface for interacting with the device. It allows executing commands for system management, diagnostics, and network operations.

### Shell Architecture

```mermaid
graph TD
    subgraph "Shell Architecture"
        Input["Shell Input"]
        Command["Command Processing"]
        Output["Shell Output"]
        Registry["Command Registry"]
    end
    
    Input -->|"Parses"| Command
    Command -->|"Looks up"| Registry
    Command -->|"Executes"| PT["Protothread function"]
    PT -->|"Produces"| Output
    
    subgraph "Command Sets"
        Built["Built-in Commands"]
        User["User Commands"]
    end
    
    Registry -->|"Contains"| Built
    Registry -->|"Contains"| User
    
    subgraph "Built-in Commands"
        Help["help"]
        Ping["ping"]
        IP["ipaddr"]
        Routes["routes"]
        RPL["rpl-*"]
        Log["log"]
    end
    
    style Input fill:#f5f5f5,stroke:#333
    style Command fill:#f5f5f5,stroke:#333
    style Output fill:#f5f5f5,stroke:#333
    style Registry fill:#f5f5f5,stroke:#333
    style Built fill:#f5f5f5,stroke:#333
    style User fill:#f5f5f5,stroke:#333
    style PT fill:#f5f5f5,stroke:#333
    style Help fill:#f5f5f5,stroke:#333
    style Ping fill:#f5f5f5,stroke:#333
    style IP fill:#f5f5f5,stroke:#333
    style Routes fill:#f5f5f5,stroke:#333
    style RPL fill:#f5f5f5,stroke:#333
    style Log fill:#f5f5f5,stroke:#333
```

Sources: [os/services/shell/shell.c](), [os/services/shell/shell.h](), [os/services/shell/shell-commands.c]()

### Shell Command Structure

Commands are defined using a protothread function that outputs text via a provided output function:

```c
PT_THREAD(cmd_help(struct pt *pt, shell_output_func output, char *args)) {
  PT_BEGIN(pt);
  // Command implementation
  SHELL_OUTPUT(output, "Help text\n");
  PT_END(pt);
}
```

The shell maintains a registry of commands in linked lists of command sets, allowing modular extension of the shell functionality.

Sources: [os/services/shell/shell-commands.c:378-393](), [os/services/shell/shell.c:88-120]()

## Logging System

The logging system provides a flexible and configurable facility for debugging and runtime diagnostics, with module-specific log levels.

### Log Levels

The logging system defines several log levels:

| Level | Value | Description |
|-------|-------|-------------|
| `LOG_LEVEL_NONE` | 0 | No logging |
| `LOG_LEVEL_ERR` | 1 | Error messages |
| `LOG_LEVEL_WARN` | 2 | Warning messages |
| `LOG_LEVEL_INFO` | 3 | Informational messages |
| `LOG_LEVEL_DBG` | 4 | Debug messages |

Sources: [os/sys/log.h:62-66]()

### Module-Specific Logging

The logging system supports per-module log levels, allowing fine-grained control over what gets logged:

```mermaid
graph TD
    subgraph "Logging System"
        LogAPI["LOG_* Macros"]
        ModuleLevel["Module-specific Levels"]
        Output["Output Formatting"]
    end
    
    App["Application"] -->|"Uses"| LogAPI
    LogAPI -->|"Checks"| ModuleLevel
    LogAPI -->|"Formats using"| Output
    
    subgraph "Module Levels"
        RPL["rpl"]
        TCPIP["tcpip"]
        IPV6["ipv6"]
        MAC["mac"]
        App_Module["Application modules"]
    end
    
    ModuleLevel -->|"Controls"| RPL
    ModuleLevel -->|"Controls"| TCPIP
    ModuleLevel -->|"Controls"| IPV6
    ModuleLevel -->|"Controls"| MAC
    ModuleLevel -->|"Controls"| App_Module
    
    style LogAPI fill:#f5f5f5,stroke:#333
    style ModuleLevel fill:#f5f5f5,stroke:#333
    style Output fill:#f5f5f5,stroke:#333
    style App fill:#f5f5f5,stroke:#333
    style RPL fill:#f5f5f5,stroke:#333
    style TCPIP fill:#f5f5f5,stroke:#333
    style IPV6 fill:#f5f5f5,stroke:#333
    style MAC fill:#f5f5f5,stroke:#333
    style App_Module fill:#f5f5f5,stroke:#333
```

Sources: [os/sys/log.c:71-87](), [os/sys/log.h:109-139](), [os/sys/log-conf.h]()

### Log API

The logging API provides various macros for different log levels:

| Macro | Description |
|-------|-------------|
| `LOG_ERR(...)` | Logs an error message |
| `LOG_WARN(...)` | Logs a warning message |
| `LOG_INFO(...)` | Logs an info message |
| `LOG_DBG(...)` | Logs a debug message |
| `LOG_PRINT(...)` | Always prints a message |

The logger also provides special macros for logging data structures:

| Macro | Description |
|-------|-------------|
| `LOG_INFO_LLADDR(lladdr)` | Logs a link-layer address |
| `LOG_INFO_6ADDR(ipaddr)` | Logs an IPv6 address |
| `LOG_INFO_BYTES(data, length)` | Logs a byte array as hex |
| `LOG_INFO_STRING(str, length)` | Logs a string of specific length |

Sources: [os/sys/log.h:204-239](), [os/sys/log.c:92-190]()

## Conclusion

The Application Layer in Contiki-NG provides a comprehensive set of abstractions and utilities for IoT application development. Built on a lightweight event-driven process system, it offers timer services, an MQTT client for network communication, a shell interface for interaction, and a flexible logging system for debugging and diagnostics. These components work together to enable efficient applications on resource-constrained IoT devices.

---

# Page: MQTT Client

# MQTT Client

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/6tisch/timesync-demo/Makefile](examples/6tisch/timesync-demo/Makefile)
- [examples/6tisch/timesync-demo/README.md](examples/6tisch/timesync-demo/README.md)
- [examples/6tisch/timesync-demo/node.c](examples/6tisch/timesync-demo/node.c)
- [examples/6tisch/timesync-demo/project-conf.h](examples/6tisch/timesync-demo/project-conf.h)
- [examples/mqtt-client/mqtt-client.c](examples/mqtt-client/mqtt-client.c)
- [examples/mqtt-client/project-conf.h](examples/mqtt-client/project-conf.h)
- [examples/platform-specific/cc26x0-cc13x0/cc26x0-web-demo/cc26x0-web-demo.c](examples/platform-specific/cc26x0-cc13x0/cc26x0-web-demo/cc26x0-web-demo.c)
- [examples/platform-specific/cc26x0-cc13x0/cc26x0-web-demo/mqtt-client.c](examples/platform-specific/cc26x0-cc13x0/cc26x0-web-demo/mqtt-client.c)
- [os/net/app-layer/mqtt/mqtt-prop.c](os/net/app-layer/mqtt/mqtt-prop.c)
- [os/net/app-layer/mqtt/mqtt-prop.h](os/net/app-layer/mqtt/mqtt-prop.h)
- [os/net/app-layer/mqtt/mqtt.c](os/net/app-layer/mqtt/mqtt.c)
- [os/net/app-layer/mqtt/mqtt.h](os/net/app-layer/mqtt/mqtt.h)
- [os/net/ipv6/sicslowpan.h](os/net/ipv6/sicslowpan.h)

</details>



This document describes the MQTT client implementation in Contiki-NG, which allows IoT devices to connect to MQTT brokers for publishing data and subscribing to topics. The MQTT client supports different protocol versions including MQTT v3.1, v3.1.1, and v5.0, with various Quality of Service (QoS) levels.

For information about the general networking architecture, see [Network Stack](#3), and for information about TCP sockets that MQTT runs on top of, see the TCP section in [IPv6 and 6LoWPAN](#3.1).

## MQTT Client Architecture

The MQTT client in Contiki-NG is implemented as a library that interfaces with the TCP/IP stack. The client provides a simple API for connecting to MQTT brokers, publishing messages, subscribing to topics, and handling callbacks for various MQTT events.

```mermaid
graph TD
    subgraph "Application Layer"
        App["Application"]
        MQTTClient["MQTT Client Process"]
    end
    
    subgraph "MQTT Library"
        MQTTEngine["MQTT Engine"]
        MQTTProps["MQTT Properties<br/>(v5.0 only)"]
        MQTTConn["Connection Management"]
        MQTTPubSub["Publish/Subscribe"]
        MQTTAuth["Authentication"]
    end
    
    subgraph "Network Stack"
        TCP["TCP Socket"]
        IPv6["IPv6/uIP"]
        Lower["Lower Network Layers"]
    end
    
    App -->|"Uses"| MQTTClient
    MQTTClient -->|"Registers<br/>with"| MQTTEngine
    MQTTEngine -->|"Uses"| MQTTConn
    MQTTEngine -->|"Uses"| MQTTPubSub
    MQTTEngine -->|"Uses"| MQTTAuth
    MQTTEngine -->|"Uses"| MQTTProps
    MQTTEngine -->|"Uses"| TCP
    TCP --> IPv6
    IPv6 --> Lower
```

Sources: [os/net/app-layer/mqtt/mqtt.c](), [os/net/app-layer/mqtt/mqtt.h](), [examples/mqtt-client/mqtt-client.c]()

## MQTT Connection States

The MQTT client operates as a state machine with distinct connection states. The state transitions occur based on network conditions, user actions, and MQTT protocol operations.

```mermaid
stateDiagram-v2
    direction LR
    
    NOT_CONNECTED --> DNS_LOOKUP: Start connection
    DNS_LOOKUP --> TCP_CONNECTING: DNS resolved
    DNS_LOOKUP --> DNS_ERROR: DNS failure
    
    TCP_CONNECTING --> TCP_CONNECTED: TCP connected
    TCP_CONNECTING --> ERROR: TCP failure
    
    TCP_CONNECTED --> CONNECTING_TO_BROKER: Send CONNECT
    CONNECTING_TO_BROKER --> CONNECTED_TO_BROKER: CONNACK received
    CONNECTING_TO_BROKER --> DISCONNECTING: Timeout/Error
    
    CONNECTED_TO_BROKER --> SENDING_MQTT_DISCONNECT: User disconnect
    CONNECTED_TO_BROKER --> DISCONNECTING: Connection lost
    
    SENDING_MQTT_DISCONNECT --> DISCONNECTING: DISCONNECT sent
    DISCONNECTING --> NOT_CONNECTED: Cleanup complete
    
    ERROR --> NOT_CONNECTED: Reset
    DNS_ERROR --> NOT_CONNECTED: Reset
    
    state NOT_CONNECTED as "MQTT_CONN_STATE_NOT_CONNECTED"
    state DNS_LOOKUP as "MQTT_CONN_STATE_DNS_LOOKUP"
    state TCP_CONNECTING as "MQTT_CONN_STATE_TCP_CONNECTING" 
    state TCP_CONNECTED as "MQTT_CONN_STATE_TCP_CONNECTED"
    state CONNECTING_TO_BROKER as "MQTT_CONN_STATE_CONNECTING_TO_BROKER"
    state CONNECTED_TO_BROKER as "MQTT_CONN_STATE_CONNECTED_TO_BROKER"
    state SENDING_MQTT_DISCONNECT as "MQTT_CONN_STATE_SENDING_MQTT_DISCONNECT"
    state DISCONNECTING as "MQTT_CONN_STATE_DISCONNECTING"
    state DNS_ERROR as "MQTT_CONN_STATE_DNS_ERROR"
    state ERROR as "MQTT_CONN_STATE_ERROR"
```

Sources: [os/net/app-layer/mqtt/mqtt.h:274-286](), [os/net/app-layer/mqtt/mqtt.c:262-275](), [os/net/app-layer/mqtt/mqtt.c:278-302]()

## Key Data Structures

### MQTT Connection Structure

The `mqtt_connection` structure is the core data structure that holds all connection-related information and state.

```mermaid
classDiagram
    class mqtt_connection {
        +mqtt_string client_id
        +uint8_t connect_vhdr_flags
        +uint8_t auto_reconnect
        +uint16_t keep_alive
        +mqtt_will will
        +mqtt_credentials credentials
        +mqtt_conn_state_t state
        +mqtt_event_callback_t event_callback
        +uint16_t mid_counter
        +struct process *app_process
        +uint8_t *out_buffer_ptr
        +uint8_t out_buffer[MQTT_TCP_OUTPUT_BUFF_SIZE]
        +struct mqtt_out_packet out_packet
        +uint8_t in_buffer[MQTT_TCP_INPUT_BUFF_SIZE]
        +struct mqtt_in_packet in_packet
        +struct mqtt_message in_publish_msg
        +char *server_host
        +uip_ipaddr_t server_ip
        +uint16_t server_port
        +struct tcp_socket socket
    }
```

Sources: [os/net/app-layer/mqtt/mqtt.h:520-572]()

### MQTT Message Structure

Messages sent and received by the MQTT client are represented by the `mqtt_message` structure.

```mermaid
classDiagram
    class mqtt_message {
        +uint32_t mid
        +char topic[MQTT_MAX_TOPIC_LENGTH + 1]
        +uint8_t *payload_chunk
        +uint16_t payload_chunk_length
        +uint8_t first_chunk
        +uint16_t payload_length
        +uint16_t payload_left
    }
```

Sources: [os/net/app-layer/mqtt/mqtt.h:410-420]()

## MQTT Client API

The MQTT client provides a comprehensive API for applications to interact with MQTT brokers.

| Function | Description |
|----------|-------------|
| `mqtt_register` | Initializes the MQTT engine and registers the client |
| `mqtt_connect` | Connects to an MQTT broker |
| `mqtt_disconnect` | Disconnects from the broker |
| `mqtt_publish` | Publishes a message to a topic |
| `mqtt_subscribe` | Subscribes to a topic |
| `mqtt_unsubscribe` | Unsubscribes from a topic |
| `mqtt_set_username_password` | Sets authentication credentials |
| `mqtt_set_last_will` | Sets Last Will and Testament message |

Sources: [os/net/app-layer/mqtt/mqtt.h:576-756]()

### API Usage Flow

```mermaid
sequenceDiagram
    participant App as "Application"
    participant Client as "MQTT Client"
    participant Broker as "MQTT Broker"
    
    App->>Client: mqtt_register(conn, process, client_id, callback, segment_size)
    App->>Client: mqtt_set_username_password(conn, username, password)
    App->>Client: mqtt_set_last_will(conn, topic, message, qos)
    App->>Client: mqtt_connect(conn, host, port, keep_alive, clean_session)
    Client->>Broker: CONNECT
    Broker-->>Client: CONNACK
    Client->>App: MQTT_EVENT_CONNECTED callback
    
    App->>Client: mqtt_subscribe(conn, &mid, topic, qos)
    Client->>Broker: SUBSCRIBE
    Broker-->>Client: SUBACK
    Client->>App: MQTT_EVENT_SUBACK callback
    
    App->>Client: mqtt_publish(conn, &mid, topic, payload, length, qos, retain)
    Client->>Broker: PUBLISH
    Broker-->>Client: PUBACK (if QoS > 0)
    Client->>App: MQTT_EVENT_PUBACK callback (if QoS > 0)
    
    Broker->>Client: PUBLISH (for subscribed topics)
    Client->>App: MQTT_EVENT_PUBLISH callback
    
    App->>Client: mqtt_disconnect(conn)
    Client->>Broker: DISCONNECT
    Client->>App: MQTT_EVENT_DISCONNECTED callback
```

Sources: [os/net/app-layer/mqtt/mqtt.c:277-356](), [os/net/app-layer/mqtt/mqtt.c:501-646](), [os/net/app-layer/mqtt/mqtt.c:649-672](), [os/net/app-layer/mqtt/mqtt.c:674-753](), [os/net/app-layer/mqtt/mqtt.c:755-828](), [os/net/app-layer/mqtt/mqtt.c:830-934](), [os/net/app-layer/mqtt/mqtt.c:936-963]()

## Event Handling

The MQTT client delivers events to the application through a callback function. The following events are defined:

| Event | Description |
|-------|-------------|
| `MQTT_EVENT_CONNECTED` | Connection established with broker |
| `MQTT_EVENT_DISCONNECTED` | Disconnected from broker |
| `MQTT_EVENT_SUBACK` | Subscription acknowledgment received |
| `MQTT_EVENT_UNSUBACK` | Unsubscription acknowledgment received |
| `MQTT_EVENT_PUBLISH` | Message received for a subscribed topic |
| `MQTT_EVENT_PUBACK` | Publish acknowledgment received (for QoS > 0) |
| `MQTT_EVENT_ERROR` | Generic error occurred |
| `MQTT_EVENT_PROTOCOL_ERROR` | MQTT protocol error |
| `MQTT_EVENT_CONNECTION_REFUSED_ERROR` | Connection refused by broker |
| `MQTT_EVENT_DNS_ERROR` | DNS resolution failed |
| `MQTT_EVENT_NOT_IMPLEMENTED_ERROR` | Requested feature not implemented |
| `MQTT_EVENT_AUTH` | Authentication event (MQTTv5 only) |

Sources: [os/net/app-layer/mqtt/mqtt.h:218-236](), [os/net/app-layer/mqtt/mqtt.c:1005-1063](), [examples/mqtt-client/mqtt-client.c:349-421]()

## QoS Levels

The MQTT client supports different Quality of Service (QoS) levels for reliable message delivery.

| QoS Level | Description |
|-----------|-------------|
| 0 (At most once) | Messages are delivered according to the best efforts of the network, message loss can occur |
| 1 (At least once) | Messages are assured to arrive but duplicates may occur |
| 2 (Exactly once) | Messages are assured to arrive exactly once (not fully implemented) |

Sources: [os/net/app-layer/mqtt/mqtt.h:251-254](), [os/net/app-layer/mqtt/mqtt.h:33-70]()

## Protocol Version Support

The MQTT client supports multiple protocol versions with conditional compilation.

| Version | Macro | Description |
|---------|-------|-------------|
| MQTT v3.1 | `MQTT_31` | Original MQTT protocol |
| MQTT v3.1.1 | `MQTT_311` | Updated MQTT protocol (added features like session present flag) |
| MQTT v5.0 | `MQTT_5` | Latest MQTT protocol (adds properties and new features) |

Sources: [os/net/app-layer/mqtt/mqtt.h:104-120]()

## MQTTv5 Properties

When compiled with MQTTv5 support (`MQTT_5` defined), the client supports MQTT properties for enhanced functionality.

```mermaid
graph TD
    subgraph "MQTTv5 Properties System"
        PropManager["mqtt_prop Functions"]
        PropList["mqtt_prop_list"]
        PropOut["mqtt_prop_out_property"]
    end
    
    subgraph "MQTT Packets"
        Connect["CONNECT"]
        Publish["PUBLISH"]
        Subscribe["SUBSCRIBE"]
        Unsubscribe["UNSUBSCRIBE"]
        Auth["AUTH"]
    end
    
    PropManager -->|"Adds properties to"| PropList
    PropList -->|"Contains list of"| PropOut
    PropOut -->|"Encoded in"| Connect
    PropOut -->|"Encoded in"| Publish
    PropOut -->|"Encoded in"| Subscribe
    PropOut -->|"Encoded in"| Unsubscribe
    PropOut -->|"Encoded in"| Auth
```

Sources: [os/net/app-layer/mqtt/mqtt-prop.h](), [os/net/app-layer/mqtt/mqtt-prop.c](), [os/net/app-layer/mqtt/mqtt.c:464-498]()

## Example Usage

Below is an example of how to use the MQTT client in an application:

1. Include the MQTT header and define necessary variables
2. Register the MQTT client
3. Configure the connection (username, password, will message)
4. Connect to the broker
5. Subscribe to topics
6. Publish messages
7. Implement the event callback function

The example below is from the MQTT client example application:

```c
/* Register with MQTT engine */
mqtt_register(&conn, &mqtt_client_process, client_id, mqtt_event,
               MAX_TCP_SEGMENT_SIZE);

/* Configure connection with credentials if required */
if(strncasecmp(conf.org_id, QUICKSTART, strlen(conf.org_id)) != 0) {
  mqtt_set_username_password(&conn, MQTT_CLIENT_USERNAME,
                           conf.auth_token);
}

/* Connect to broker */
mqtt_connect(&conn, conf.broker_ip, conf.broker_port,
           (conf.pub_interval * 3) / CLOCK_SECOND,
           MQTT_CLEAN_SESSION_ON);

/* Subscribe to a topic */
mqtt_subscribe(&conn, NULL, sub_topic, MQTT_QOS_LEVEL_0);

/* Publish a message */
mqtt_publish(&conn, NULL, pub_topic, (uint8_t *)app_buffer,
           strlen(app_buffer), MQTT_QOS_LEVEL_0, MQTT_RETAIN_OFF);
```

Sources: [examples/mqtt-client/mqtt-client.c:726-759](), [examples/mqtt-client/mqtt-client.c:544-560](), [examples/mqtt-client/mqtt-client.c:562-662]()

## Keep-Alive and Ping Mechanism

The MQTT client maintains a keep-alive mechanism to detect disconnections. It sends PINGREQ packets to the broker and expects PINGRESP responses.

```mermaid
sequenceDiagram
    participant Client as "MQTT Client"
    participant Broker as "MQTT Broker"
    
    Note over Client: keep_alive timer expires
    Client->>Broker: PINGREQ
    Client->>Client: Start PINGRESP timeout
    Broker-->>Client: PINGRESP
    Client->>Client: Clear waiting_for_pingresp flag
    Note over Client: Restart keep_alive timer
    
    Note over Client: Alternative: No PINGRESP received
    Client->>Client: PINGRESP timeout expires
    Client->>Client: Initiate disconnect
```

Sources: [os/net/app-layer/mqtt/mqtt.c:441-456](), [os/net/app-layer/mqtt/mqtt.c:936-963]()

## Additional Features

### Last Will and Testament

The MQTT client supports the Last Will and Testament feature, which allows a message to be published automatically when a client disconnects unexpectedly.

```c
/* Set Last Will and Testament */
void mqtt_set_last_will(struct mqtt_connection *conn,
                       char *topic,
                       char *message,
                       mqtt_qos_level_t qos);
```

Sources: [os/net/app-layer/mqtt/mqtt.h:730-756](), [os/net/app-layer/mqtt/mqtt.c:507-596]()

### Clean Session

The client supports the Clean Session flag, which determines whether the broker should forget all subscriptions for the client after disconnection.

```c
/* Clean session flag in connect */
mqtt_connect(&conn, host, port, keep_alive, MQTT_CLEAN_SESSION_ON);
```

Sources: [os/net/app-layer/mqtt/mqtt.h:211-213](), [os/net/app-layer/mqtt/mqtt.c:507-596]()

## Limitations

- QoS Level 2 (Exactly Once) is not fully implemented
- Some MQTTv5 features may have limited implementation
- Buffer sizes are fixed at compile time and may need adjustment for specific applications

Sources: [os/net/app-layer/mqtt/mqtt.h:124-127](), [os/net/app-layer/mqtt/mqtt.c:922-924]()

## Integration with Contiki-NG

The MQTT client is designed to work with Contiki-NG's event-driven programming model and process scheduler.

```mermaid
graph TD
    subgraph "Contiki-NG Core"
        Process["Process Scheduler"]
        Event["Event System"]
        Timer["Timers (ctimer, etimer)"]
        TCP["TCP Socket API"]
    end
    
    subgraph "MQTT Client"
        MQTTProcess["mqtt_client_process"]
        MQTTEngine["MQTT Engine"]
        MQTTConnection["mqtt_connection"]
        MQTTEvents["MQTT Events"]
    end
    
    subgraph "Application"
        AppProcess["Application Process"]
        EventCallback["Event Callback Function"]
    end
    
    AppProcess -->|"Registers"| MQTTProcess
    MQTTProcess -->|"Uses"| Process
    MQTTProcess -->|"Posts events to"| Event
    MQTTProcess -->|"Uses"| Timer
    MQTTEngine -->|"Uses"| TCP
    MQTTEvents -->|"Triggers"| EventCallback
    Event -->|"Delivers to"| MQTTProcess
    MQTTConnection -->|"References"| AppProcess
```

Sources: [os/net/app-layer/mqtt/mqtt.c:238-267](), [examples/mqtt-client/mqtt-client.c:267-267](), [examples/mqtt-client/mqtt-client.c:349-421]()

## Configuration Options

The MQTT client can be configured with various compile-time options:

| Option | Description |
|--------|-------------|
| `MQTT_PROTOCOL_VERSION` | Sets the MQTT protocol version (3.1, 3.1.1, 5) |
| `MQTT_TCP_INPUT_BUFF_SIZE` | Size of the TCP input buffer |
| `MQTT_TCP_OUTPUT_BUFF_SIZE` | Size of the TCP output buffer |
| `MQTT_INPUT_BUFF_SIZE` | Size of the MQTT input buffer |
| `MQTT_MAX_TOPIC_LENGTH` | Maximum length of MQTT topics |
| `MQTT_CLIENT_ID_MAX_LEN` | Maximum length of client identifiers |

Sources: [os/net/app-layer/mqtt/mqtt.h:108-127](), [os/net/app-layer/mqtt/mqtt.h:122-130](), [examples/mqtt-client/project-conf.h:35-74]()

---

# Page: Shell and Logging

# Shell and Logging

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [arch/platform/cc26x0-cc13x0/launchpad/board-buttons.c](arch/platform/cc26x0-cc13x0/launchpad/board-buttons.c)
- [examples/libs/logging/Makefile](examples/libs/logging/Makefile)
- [examples/libs/logging/README.md](examples/libs/logging/README.md)
- [examples/libs/logging/logging.c](examples/libs/logging/logging.c)
- [examples/libs/logging/project-conf.h](examples/libs/logging/project-conf.h)
- [examples/libs/timers/Makefile](examples/libs/timers/Makefile)
- [examples/libs/timers/all-timers.c](examples/libs/timers/all-timers.c)
- [examples/libs/trickle-library/Makefile](examples/libs/trickle-library/Makefile)
- [os/net/ipv6/uip-debug.h](os/net/ipv6/uip-debug.h)
- [os/net/ipv6/uiplib.c](os/net/ipv6/uiplib.c)
- [os/net/ipv6/uiplib.h](os/net/ipv6/uiplib.h)
- [os/services/lwm2m/lwm2m-queue-mode-object.h](os/services/lwm2m/lwm2m-queue-mode-object.h)
- [os/services/lwm2m/lwm2m-queue-mode.h](os/services/lwm2m/lwm2m-queue-mode.h)
- [os/services/shell/shell-commands.c](os/services/shell/shell-commands.c)
- [os/services/shell/shell-commands.h](os/services/shell/shell-commands.h)
- [os/services/shell/shell.c](os/services/shell/shell.c)
- [os/services/shell/shell.h](os/services/shell/shell.h)
- [os/sys/autostart.c](os/sys/autostart.c)
- [os/sys/autostart.h](os/sys/autostart.h)
- [os/sys/log-conf.h](os/sys/log-conf.h)
- [os/sys/log.c](os/sys/log.c)
- [os/sys/log.h](os/sys/log.h)

</details>



The Shell and Logging systems in Contiki-NG provide interactive control and debugging capabilities for embedded devices. The Shell offers a command-line interface that allows users to execute commands for monitoring and controlling system behavior, while the Logging system provides configurable output with different verbosity levels for debugging applications. Together, they form a crucial part of the development and operational toolset for Contiki-NG applications.

## Shell System

The Contiki-NG shell provides an interactive command-line interface for users to execute commands and receive formatted output. It processes text commands and maps them to corresponding functions that perform various operations on the system.

### Shell Architecture

The shell system processes input commands through a simple but effective pipeline, from input parsing to command execution and output formatting.

```mermaid
graph TD
    Input["User Input"] --> ShellInput["shell_input()"]
    ShellInput --> CommandLookup["shell_command_lookup()"]
    CommandLookup --> CommandExec["Command Execution via PT_SPAWN"]
    CommandExec --> Output["SHELL_OUTPUT()"]
    
    CommandRegistry["Command Registry List"] --> CommandLookup
    BuiltInCommands["builtin_shell_commands[]"] --> CommandRegistry
    CustomCommands["Custom Command Sets"] --> CommandRegistry
```

Sources: [os/services/shell/shell.c:88-120](), [os/services/shell/shell-commands.h:50-59](), [os/services/shell/shell-commands.c:978-994]()

The shell is initialized with `shell_init()`, which sets up the command registry. When input is received, `shell_input()` parses the command and arguments, then uses `shell_command_lookup()` to find the corresponding command handler function.

### Command Execution Process

Command execution in the shell uses Contiki's protothread mechanism, allowing commands to yield control during execution without blocking the system.

```mermaid
sequenceDiagram
    participant User as "User"
    participant Shell as "shell_input()"
    participant Lookup as "shell_command_lookup()"
    participant Command as "Command PT_THREAD"
    participant Output as "SHELL_OUTPUT()"
    
    User->>Shell: Enter "command args"
    Shell->>Lookup: Find "command"
    Lookup-->>Shell: Return cmd_function
    Shell->>Command: PT_SPAWN(cmd_function, args)
    Command->>Output: Generate results
    Output-->>User: Display formatted output
    Command-->>Shell: Return when complete
    Shell->>User: Display prompt
```

Sources: [os/services/shell/shell.c:88-120](), [os/services/shell/shell-commands.c]()

### Command Structure

Each shell command is defined using the `shell_command_t` structure, which connects a command name to its implementation and help text.

```
struct shell_command_t {
  const char *name;      // Command name string
  shell_commands_func *func;  // Function pointer to command implementation
  const char *help;      // Help text shown by the "help" command
};
```

Command implementations use the Protothreads API (PT_BEGIN, PT_WAIT_UNTIL, etc.) to allow non-blocking execution.

Sources: [os/services/shell/shell-commands.h:50-54]()

### Built-in Commands

Contiki-NG includes numerous built-in commands for system management and network operations:

| Command | Description |
|---------|-------------|
| help | Lists available commands |
| reboot | Reboots the device using watchdog |
| log | Controls logging levels for modules |
| mac-addr | Displays the node's MAC address |
| ip-addr | Shows IPv6 addresses |
| ip-nbr | Shows IPv6 neighbors |
| ping | Pings an IPv6 address |
| routes | Shows routing table entries |
| rpl-status | Shows RPL routing status |
| rpl-nbr | Shows RPL neighbors |
| tsch-status | Shows TSCH status |

Sources: [os/services/shell/shell-commands.c:996-1036]()

### Extending the Shell

Applications can add custom commands by defining a command set and registering it with the shell:

```c
// Define command function
static PT_THREAD(cmd_mycommand(struct pt *pt, shell_output_func output, char *args)) {
  PT_BEGIN(pt);
  // Command implementation
  SHELL_OUTPUT(output, "Command executed with args: %s\n", args);
  PT_END(pt);
}

// Define command set
const struct shell_command_t my_commands[] = {
  { "mycommand", cmd_mycommand, "'> mycommand <args>': My custom command" },
  { NULL, NULL, NULL } // Array terminator
};

struct shell_command_set_t my_command_set = {
  .next = NULL,
  .commands = my_commands
};

// Register commands
void initialize_my_commands(void) {
  shell_command_set_register(&my_command_set);
}
```

Sources: [os/services/shell/shell-commands.h:61-62](), [os/services/shell/shell-commands.c:962-966]()

## Logging System

The Logging system provides flexible, module-specific output for debugging and monitoring. It supports multiple verbosity levels and specialized formatters for different data types.

### Logging Architecture

The Contiki-NG logging system uses preprocessor macros to efficiently implement conditional logging based on module-specific levels.

```mermaid
graph TD
    AppCode["Application Code"] --> LogMacros["LOG_XXX() Macros"]
    LogMacros --> LevelCheck["Current Level Check"]
    LevelCheck --> Formatting["Message Formatting"]
    Formatting --> Output["LOG_OUTPUT()"]
    
    ModuleConfig["Module Log Configuration"] --> LevelCheck
    LogLevels["Log Level Constants"] --> LevelCheck
    
    subgraph "Configuration"
        CompileTimeConfig["Compile-time Configuration"]
        RuntimeConfig["Runtime Configuration"]
        ShellCommand["log shell command"]
    end
    
    CompileTimeConfig --> ModuleConfig
    RuntimeConfig --> ModuleConfig
    ShellCommand --> RuntimeConfig
```

Sources: [os/sys/log.h:143-161](), [os/sys/log.c:192-205]()

### Log Levels

Contiki-NG defines five standard log levels with increasing verbosity:

| Level | Value | Macro | Description |
|-------|-------|-------|-------------|
| NONE | 0 | LOG_LEVEL_NONE | Logging disabled |
| ERR | 1 | LOG_LEVEL_ERR | Critical errors only |
| WARN | 2 | LOG_LEVEL_WARN | Warnings and errors |
| INFO | 3 | LOG_LEVEL_INFO | General information |
| DBG | 4 | LOG_LEVEL_DBG | Detailed debug info |

Sources: [os/sys/log.h:62-66]()

### Module-specific Logging

Each module in Contiki-NG has its own independent log level, allowing fine-grained control of verbosity. Module configurations are stored in the `all_modules[]` array:

```c
struct log_module all_modules[] = {
  {"rpl", &curr_log_level_rpl, LOG_CONF_LEVEL_RPL},
  {"tcpip", &curr_log_level_tcpip, LOG_CONF_LEVEL_TCPIP},
  {"ipv6", &curr_log_level_ipv6, LOG_CONF_LEVEL_IPV6},
  {"6lowpan", &curr_log_level_6lowpan, LOG_CONF_LEVEL_6LOWPAN},
  {"mac", &curr_log_level_mac, LOG_CONF_LEVEL_MAC},
  {"sys", &curr_log_level_sys, LOG_CONF_LEVEL_SYS},
  /* ... more modules ... */
  {NULL, NULL, 0} // Array terminator
};
```

Sources: [os/sys/log.c:71-86]()

### Using Logging Macros

The logging system provides several families of macros for outputting different types of data:

```c
// Standard log messages
LOG_ERR("Error: Failed to allocate memory");
LOG_WARN("Warning: Battery low (%u%%)", battery_level);
LOG_INFO("Device started with address: %u", node_id);
LOG_DBG("Debug: packet sequence number %u", seq_no);

// Special data types
LOG_INFO_LLADDR(&link_addr);       // Link-layer address
LOG_INFO_6ADDR(&ipv6_addr);        // IPv6 address
LOG_INFO_BYTES(packet_data, len);  // Byte array as hex
LOG_INFO_STRING(text, length);     // String data
```

Sources: [os/sys/log.h:204-239]()

When a log macro is called, it checks if the current module's log level is high enough to display the message. This check happens at compile time for compile-time constants, resulting in zero runtime overhead for disabled log levels.

### Controlling Log Levels

Log levels can be controlled in three ways:

1. **At compile time** through `log-conf.h` configurations
2. **At runtime** through the `log_set_level()` function
3. **Interactively** using the shell's `log` command

The `log` shell command is particularly useful for debugging:

```
> log             # Show current log levels for all modules
> log all 0       # Disable all logging
> log mac 4       # Set MAC module to debug level (most verbose)
> log sys 2       # Set system module to warning level
```

Sources: [os/services/shell/shell-commands.c:316-375](), [os/sys/log.c:192-205]()

## Shell and Logging Integration

The Shell and Logging systems are integrated through the `log` command, which serves as a powerful runtime control point for the logging system.

```mermaid
graph TD
    UserInput["User Input: log mac 4"] --> ShellCmd["log Shell Command"]
    ShellCmd --> LogSetLevel["log_set_level()"]
    LogSetLevel --> LogState["Module Log Levels"]
    
    App["Application Code"] --> LogMacros["LOG_XXX() Macros"]
    LogMacros --> LogState
    LogState --> ConditionalOutput["Conditional Output"]
    
    ConditionalOutput --> Terminal["Terminal Display"]
    Terminal --> User["User"]
```

Sources: [os/services/shell/shell-commands.c:316-375](), [os/sys/log.c:192-205](), [os/sys/log.h:143-161]()

The `cmd_log()` function in [os/services/shell/shell-commands.c:316-375]() implements the `log` command, allowing users to view and modify logging levels at runtime. When a module's log level is changed, it immediately affects which logging statements will produce output.

## Example Usage Scenarios

### Debugging a Network Issue

When troubleshooting network issues, you can enable detailed logging for relevant modules:

```
> log mac 4       # Enable detailed MAC layer logging
> log ipv6 4      # Enable detailed IPv6 logging
> ping fe80::1    # Try to ping another device to reproduce the issue
```

The increased verbosity helps identify where in the network stack the problem occurs.

### Monitoring System Status

For long-running systems, you may want to reduce logging to important events only:

```
> log all 2       # Set all modules to warning level
> log sys 3       # Keep system module at info level
```

This configuration reduces output while still capturing important system events and warnings.

### Custom Diagnostic Commands

You can create custom shell commands that perform diagnostics using the logging system:

```c
static PT_THREAD(cmd_diagnose(struct pt *pt, shell_output_func output, char *args)) {
  PT_BEGIN(pt);
  
  // Temporarily increase log levels
  int prev_mac_level = log_get_level("mac");
  log_set_level("mac", LOG_LEVEL_DBG);
  
  // Perform diagnostic operations
  SHELL_OUTPUT(output, "Running diagnostics...\n");
  // ... diagnostic code ...
  
  // Restore previous log levels
  log_set_level("mac", prev_mac_level);
  
  PT_END(pt);
}
```

This approach allows temporary detailed logging during specific diagnostic procedures.

## Technical Implementation Details

### Log Level Implementation

The logging system uses preprocessor macros to efficiently implement log level checks. For example, the core LOG macro:

```c
#define LOG(newline, level, levelstr, levelcolor, ...) do {  \
  if(level <= (LOG_LEVEL)) { \
    /* Format and output log message */ \
    LOG_OUTPUT(__VA_ARGS__); \
  } \
} while (0)
```

Sources: [os/sys/log.h:143-161]()

This design ensures that disabled log statements add minimal overhead to the compiled code, which is crucial for resource-constrained devices.

### Shell Command Execution

Shell commands use the Protothreads API to implement non-blocking execution:

```c
PT_THREAD(shell_input(struct pt *pt, shell_output_func output, const char *cmd)) {
  static char *args;
  static const struct shell_command_t *cmd_descr = NULL;
  
  PT_BEGIN(pt);
  
  /* Command processing */
  
  cmd_descr = shell_command_lookup(cmd);
  if(cmd_descr != NULL && cmd_descr->func != NULL) {
    static struct pt cmd_pt;
    PT_SPAWN(pt, &cmd_pt, cmd_descr->func(&cmd_pt, output, args));
  }
  
  /* Output prompt */
  
  PT_END(pt);
}
```

Sources: [os/services/shell/shell.c:88-120]()

This allows commands to perform operations that take time (like network pings) without blocking the entire system.

## Conclusion

The Shell and Logging systems in Contiki-NG work together to provide a comprehensive environment for interactive control and debugging of IoT devices. The Shell offers a user-friendly interface for executing commands and viewing system status, while the Logging system provides flexible and configurable output for debugging at different verbosity levels. Together, they significantly enhance the development experience and operational capabilities of Contiki-NG applications.

---

# Page: Platform Support

# Platform Support

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [arch/platform/cc2538dk/contiki-conf.h](arch/platform/cc2538dk/contiki-conf.h)
- [arch/platform/cc2538dk/platform.c](arch/platform/cc2538dk/platform.c)
- [arch/platform/cc26x0-cc13x0/platform.c](arch/platform/cc26x0-cc13x0/platform.c)
- [arch/platform/cooja/contiki-conf.h](arch/platform/cooja/contiki-conf.h)
- [arch/platform/cooja/dev/moteid.c](arch/platform/cooja/dev/moteid.c)
- [arch/platform/gecko/platform.c](arch/platform/gecko/platform.c)
- [arch/platform/native/contiki-conf.h](arch/platform/native/contiki-conf.h)
- [arch/platform/nrf/platform.c](arch/platform/nrf/platform.c)
- [arch/platform/nrf52840/platform.c](arch/platform/nrf52840/platform.c)
- [arch/platform/openmote/platform.c](arch/platform/openmote/platform.c)
- [arch/platform/simplelink/cc13xx-cc26xx/platform.c](arch/platform/simplelink/cc13xx-cc26xx/platform.c)
- [arch/platform/sky/contiki-conf.h](arch/platform/sky/contiki-conf.h)
- [arch/platform/sky/platform.c](arch/platform/sky/platform.c)
- [arch/platform/z1/platform.c](arch/platform/z1/platform.c)
- [arch/platform/zoul/contiki-conf.h](arch/platform/zoul/contiki-conf.h)
- [arch/platform/zoul/platform.c](arch/platform/zoul/platform.c)
- [examples/hello-world/Makefile](examples/hello-world/Makefile)
- [examples/hello-world/hello-world.c](examples/hello-world/hello-world.c)

</details>



Platform support in Contiki-NG provides a hardware abstraction layer that enables the operating system to run across diverse embedded devices and simulation environments. This abstraction allows applications to be portable across different microcontroller architectures, radio chipsets, and peripheral configurations while maintaining platform-specific optimizations where needed.

This page provides an overview of the platform abstraction architecture, supported hardware targets, and the mechanisms used to adapt Contiki-NG to different platforms. For detailed information about platform initialization and configuration macros, see [Platform Configuration](#5.1). For information about the Cooja network simulator, see [COOJA Simulator](#5.2). For guidance on building applications for different platforms, see [Example Applications](#5.3).

## Platform Abstraction Layer

Contiki-NG defines a standard platform API that all platforms must implement. This API is declared in `os/sys/platform.h` and consists of initialization functions, idle handling, and optional main loop customization.

### Core Platform Functions

Every platform must implement the following functions in its `platform.c` file:

```c
void platform_init_stage_one(void)
void platform_init_stage_two(void)
void platform_init_stage_three(void)
void platform_idle(void)
```

The three-stage initialization provides controlled sequencing of hardware setup, driver initialization, and system services:

**Stage One**: Early hardware initialization before interrupts are enabled. Typical tasks include CPU/SoC initialization, LED setup, and basic GPIO configuration.

**Stage Two**: Peripheral initialization with interrupts enabled. Typical tasks include UART setup, serial line initialization, network address population, button HAL initialization, and CSPRNG seeding.

**Stage Three**: Final system initialization and process startup. Typical tasks include radio parameter configuration, sensor process startup, and board-specific finalization.

```mermaid
sequenceDiagram
    participant Main as contiki-main.c
    participant Platform as platform.c
    participant Drivers as Hardware Drivers
    participant Network as Network Stack
    
    Main->>Platform: platform_init_stage_one()
    Platform->>Drivers: Initialize LEDs, GPIO
    Note over Platform: Interrupts disabled
    
    Main->>Main: Enable interrupts
    
    Main->>Platform: platform_init_stage_two()
    Platform->>Drivers: Initialize UART, buttons
    Platform->>Platform: Populate link address
    Platform->>Platform: Seed CSPRNG
    Note over Platform: Interrupts enabled
    
    Main->>Main: Initialize network stack
    
    Main->>Platform: platform_init_stage_three()
    Platform->>Network: Set radio parameters
    Platform->>Main: Start sensors_process
    
    Main->>Main: Event loop begins
    loop Event Processing
        Main->>Platform: platform_idle()
        Platform->>Drivers: Enter low power mode
    end
```

**Sources:**
- [arch/platform/simplelink/cc13xx-cc26xx/platform.c:146-265]()
- [arch/platform/zoul/platform.c:177-254]()
- [arch/platform/sky/platform.c:113-235]()
- [arch/platform/nrf52840/platform.c:92-157]()

### Platform Idle Handling

The `platform_idle()` function is called when the event queue is empty, allowing platforms to enter low-power modes. The implementation varies significantly across platforms:

**Embedded platforms** typically check for pending events and enter sleep modes using LPM (Low Power Mode) APIs specific to their microcontroller.

**Native platform** uses `select()` to multiplex I/O operations and sleep until file descriptors become ready.

**Cooja platform** has special requirements for the JNI interface and does not implement deep sleep.

```mermaid
graph TB
    IDLE[platform_idle called]
    
    IDLE --> CHECK_EVENTS{Events pending?}
    CHECK_EVENTS -->|Yes| RETURN[Return immediately]
    CHECK_EVENTS -->|No| PLATFORM_TYPE{Platform type?}
    
    PLATFORM_TYPE -->|ARM Cortex-M| ARM_LPM["Check watchdog<br/>Clock arch idle<br/>Power_idleFunc()"]
    PLATFORM_TYPE -->|MSP430| MSP_LPM["Check DCO required<br/>LPM1 or LPM3"]
    PLATFORM_TYPE -->|Native| NATIVE_SELECT["select() on FDs<br/>TUN/TAP ready"]
    PLATFORM_TYPE -->|Cooja| COOJA_NOP["No deep sleep<br/>Simulator control"]
    
    ARM_LPM --> WAKEUP[Wake on interrupt]
    MSP_LPM --> WAKEUP
    NATIVE_SELECT --> WAKEUP
    COOJA_NOP --> RETURN
    WAKEUP --> RETURN
```

**Sources:**
- [arch/platform/simplelink/cc13xx-cc26xx/platform.c:267-289]()
- [arch/platform/sky/platform.c:196-235]()
- [arch/platform/native/contiki-conf.h:44-50]()

## Supported Platforms

Contiki-NG supports a wide range of embedded platforms and simulation environments, organized by CPU architecture and use case.

### Platform Categories

| Category | Platforms | CPU Architecture | Primary Use |
|----------|-----------|------------------|-------------|
| **Simulation** | Native, Cooja | x86/x64, POSIX | Development, testing, border router |
| **ARM Cortex-M** | CC26xx/CC13xx, nRF52840, EFR32, CC2538 | ARM Cortex-M3/M4 | Production IoT devices |
| **MSP430** | Sky/TelosB, Z1 | TI MSP430 | Legacy IoT devices, research |

### Simulation Platforms

**Native**: Runs Contiki-NG as a POSIX process on Linux/macOS. Provides TUN/TAP networking for border router functionality and uses real-time system clocks. The native platform defines `PLATFORM_CONF_PROVIDES_MAIN_LOOP` and implements a custom main loop using `select()` for I/O multiplexing.

**Cooja**: Compiles to shared libraries (`.so`/`.dll`) loaded by the Java-based Cooja network simulator. Provides deterministic simulation of wireless sensor networks with controllable time progression and radio propagation. The platform defines special symbols like `simMoteID` and `simRandomSeed` for JNI communication.

**Sources:**
- [arch/platform/native/contiki-conf.h:1-109]()
- [arch/platform/cooja/contiki-conf.h:1-156]()
- [arch/platform/cooja/dev/moteid.c:38-60]()

### ARM Cortex-M Platforms

**CC26xx/CC13xx (SimpleLink)**: Texas Instruments dual-band (2.4GHz and Sub-1GHz) SoCs. Uses TI's DriverLib and NoRTOS framework. Supports IEEE 802.15.4, BLE, and proprietary modes. Platforms include LaunchPads and SensorTags.

**nRF52840**: Nordic Semiconductor SoC with BLE and IEEE 802.15.4 support. Uses Nordic's SDK and nrfx drivers. Supports USB device mode for DFU and serial communication.

**EFR32 (Gecko)**: Silicon Labs EFR32 family with multi-protocol wireless capabilities. Uses Silicon Labs SDK with hardware abstraction layers for power management and peripherals.

**CC2538**: Earlier TI SoC with integrated IEEE 802.15.4 radio and AES-128 crypto accelerator. Used in Zoul and OpenMote platforms. Supports both 2.4GHz (CC2538 RF) and Sub-1GHz (with external CC1200) operation.

**Sources:**
- [arch/platform/simplelink/cc13xx-cc26xx/platform.c:1-294]()
- [arch/platform/nrf52840/platform.c:1-162]()
- [arch/platform/gecko/platform.c:1-129]()
- [arch/platform/zoul/platform.c:1-303]()

### MSP430 Platforms

**Sky/TelosB**: Classic TI MSP430-based mote with CC2420 radio (2.4GHz IEEE 802.15.4). Includes sensors, external flash (xmem), and low power operation. Still used in research and education.

**Z1**: Zolertia Z1 mote with MSP430 and CC2420 radio, plus ADXL345 accelerometer. Similar architecture to Sky with additional sensors.

**Sources:**
- [arch/platform/sky/platform.c:1-236]()
- [arch/platform/sky/contiki-conf.h:1-42]()
- [arch/platform/z1/platform.c:1-284]()

```mermaid
graph TB
    subgraph "Simulation Platforms"
        NATIVE["Native<br/>arch/platform/native<br/>POSIX, TUN/TAP"]
        COOJA["Cooja<br/>arch/platform/cooja<br/>JNI, Shared Library"]
    end
    
    subgraph "ARM Cortex-M Platforms"
        CC26XX["CC26xx/CC13xx<br/>arch/platform/simplelink<br/>TI DriverLib, NoRTOS"]
        NRF52["nRF52840<br/>arch/platform/nrf52840<br/>Nordic SDK, nrfx"]
        GECKO["EFR32 Gecko<br/>arch/platform/gecko<br/>Silicon Labs SDK"]
        CC2538["CC2538<br/>arch/platform/zoul<br/>arch/platform/cc2538dk"]
    end
    
    subgraph "MSP430 Platforms"
        SKY["Sky/TelosB<br/>arch/platform/sky<br/>MSP430, CC2420"]
        Z1["Z1<br/>arch/platform/z1<br/>MSP430, CC2420"]
    end
    
    subgraph "CPU Architectures"
        ARM_CPU["ARM Cortex-M3/M4<br/>arch/cpu/arm"]
        MSP_CPU["MSP430<br/>arch/cpu/msp430"]
        NATIVE_CPU["Native CPU<br/>arch/cpu/native"]
    end
    
    NATIVE --> NATIVE_CPU
    COOJA --> NATIVE_CPU
    
    CC26XX --> ARM_CPU
    NRF52 --> ARM_CPU
    GECKO --> ARM_CPU
    CC2538 --> ARM_CPU
    
    SKY --> MSP_CPU
    Z1 --> MSP_CPU
```

**Sources:**
- [arch/platform/native/contiki-conf.h:1-109]()
- [arch/platform/cooja/contiki-conf.h:1-156]()
- [arch/platform/simplelink/cc13xx-cc26xx/platform.c:1-294]()
- [arch/platform/nrf52840/platform.c:1-162]()
- [arch/platform/sky/platform.c:1-236]()

## Platform Configuration System

Each platform provides a `contiki-conf.h` header that defines platform-specific configuration macros. This header is included by the core system and allows platforms to customize:

- **Network stack configuration**: Buffer sizes, queue depths, neighbor table sizes
- **Radio driver selection**: `NETSTACK_CONF_RADIO` macro
- **Clock and timer parameters**: `CLOCK_CONF_SECOND`, `RTIMER_CONF_CLOCK_SIZE`
- **Hardware capabilities**: `PLATFORM_HAS_BUTTON`, `PLATFORM_HAS_LEDS`
- **Low power mode settings**: `LPM_CONF_ENABLE`, `LPM_CONF_MAX_PM`
- **Feature enablement**: `UART_CONF_ENABLE`, `USB_SERIAL_CONF_ENABLE`, `CRYPTO_CONF_INIT`

### Configuration Hierarchy

The configuration system follows an inclusion hierarchy that allows overrides at multiple levels:

```mermaid
graph TB
    PROJECT["Project Makefile<br/>defines PROJECT_CONF_PATH"]
    PROJECT_CONF["project-conf.h<br/>(application-specific)"]
    PLATFORM_CONF["contiki-conf.h<br/>(platform-specific)"]
    CPU_CONF["CPU configuration<br/>cc2538-conf.h, msp430-conf.h"]
    ARCH_DEF["Architecture defaults<br/>cc2538-def.h, sky-def.h"]
    SYSTEM_DEFAULT["System defaults<br/>contiki-default-conf.h"]
    
    PROJECT -->|defines| PROJECT_CONF
    PROJECT_CONF -->|included by| PLATFORM_CONF
    PLATFORM_CONF -->|includes| ARCH_DEF
    PLATFORM_CONF -->|includes| CPU_CONF
    CPU_CONF -->|fallback to| SYSTEM_DEFAULT
```

**Sources:**
- [arch/platform/cooja/contiki-conf.h:36-43]()
- [arch/platform/zoul/contiki-conf.h:52-55]()
- [arch/platform/native/contiki-conf.h:36-39]()

### Common Configuration Macros

Platforms commonly define or override these macros in their `contiki-conf.h`:

| Macro | Purpose | Example Values |
|-------|---------|----------------|
| `NETSTACK_CONF_RADIO` | Radio driver to use | `cc2538_rf_driver`, `cc1200_driver`, `cooja_radio_driver` |
| `CLOCK_CONF_SECOND` | System clock ticks per second | `1000` (1ms tick), `1000000` (1μs tick) |
| `NETSTACK_MAX_ROUTE_ENTRIES` | Maximum routing table entries | `300` (simulation), `30` (constrained) |
| `QUEUEBUF_CONF_NUM` | Number of packet queue buffers | `64` (simulation), `8` (constrained) |
| `PLATFORM_CONF_PROVIDES_MAIN_LOOP` | Platform has custom main loop | `1` (native), `0` (most platforms) |

**Sources:**
- [arch/platform/cooja/contiki-conf.h:74-96]()
- [arch/platform/native/contiki-conf.h:64-92]()
- [arch/platform/zoul/contiki-conf.h:117-138]()

## Radio and Network Configuration

Platforms configure their radio parameters during `platform_init_stage_three()` by calling `NETSTACK_RADIO` API functions. The standard pattern involves:

1. Reading IEEE 802.15.4 address from hardware-specific location (e.g., Info Page, FICR)
2. Deriving short address from last two bytes of extended address
3. Setting PAN ID, channel, short address, and extended address

```mermaid
graph LR
    HW_ADDR["Hardware Address<br/>ieee_addr_cpy_to()<br/>FICR, Info Page"]
    
    HW_ADDR --> EXT_ADDR["Extended Address<br/>64-bit IEEE"]
    EXT_ADDR --> SHORT_ADDR["Short Address<br/>Last 2 bytes"]
    EXT_ADDR --> LINK_ADDR["linkaddr_node_addr<br/>Global node address"]
    
    SHORT_ADDR --> RADIO_PARAMS["NETSTACK_RADIO.set_value()<br/>RADIO_PARAM_16BIT_ADDR"]
    EXT_ADDR --> RADIO_PARAMS2["NETSTACK_RADIO.set_object()<br/>RADIO_PARAM_64BIT_ADDR"]
    
    CONFIG["IEEE802154_PANID<br/>IEEE802154_DEFAULT_CHANNEL"] --> RADIO_PARAMS3["NETSTACK_RADIO.set_value()<br/>PAN_ID, CHANNEL"]
```

**Example from CC2538DK:**
```c
// arch/platform/cc2538dk/platform.c:95-110
static void
set_rf_params(void)
{
  uint16_t short_addr;
  uint8_t ext_addr[8];

  ieee_addr_cpy_to(ext_addr, 8);

  short_addr = ext_addr[7];
  short_addr |= ext_addr[6] << 8;

  NETSTACK_RADIO.set_value(RADIO_PARAM_PAN_ID, IEEE802154_PANID);
  NETSTACK_RADIO.set_value(RADIO_PARAM_16BIT_ADDR, short_addr);
  NETSTACK_RADIO.set_value(RADIO_PARAM_CHANNEL, IEEE802154_DEFAULT_CHANNEL);
  NETSTACK_RADIO.set_object(RADIO_PARAM_64BIT_ADDR, ext_addr, 8);
}
```

**Sources:**
- [arch/platform/cc2538dk/platform.c:95-110]()
- [arch/platform/zoul/platform.c:160-175]()
- [arch/platform/simplelink/cc13xx-cc26xx/platform.c:126-144]()
- [arch/platform/sky/platform.c:159-171]()

## Platform-Specific Features

### LED Fading Pattern

Many embedded platforms implement a visual LED "fade" pattern during initialization stages to provide visual feedback. This is typically implemented using busy-wait loops with direct LED manipulation:

```c
// Common pattern across platforms
static void
fade(leds_mask_t l)
{
  volatile int i;
  int k, j;
  for(k = 0; k < 800; ++k) {
    j = k > 400 ? 800 - k : k;
    
    leds_on(l);
    for(i = 0; i < j; ++i) {
      __asm("nop");
    }
    leds_off(l);
    for(i = 0; i < 400 - j; ++i) {
      __asm("nop");
    }
  }
}
```

The fade color typically indicates the initialization stage:
- **Stage One**: Red or Yellow (early hardware init)
- **Stage Two**: Blue or Green (peripherals ready)
- **Stage Three**: Orange or final color (system ready)

**Sources:**
- [arch/platform/zoul/platform.c:85-102]()
- [arch/platform/cc2538dk/platform.c:76-93]()
- [arch/platform/simplelink/cc13xx-cc26xx/platform.c:101-122]()

### CSPRNG Seeding

Platforms with hardware random number generators seed the Cryptographically Secure Pseudo-Random Number Generator (CSPRNG) during `platform_init_stage_two()`:

**CC13xx/CC26xx (SimpleLink)**:
```c
// arch/platform/simplelink/cc13xx-cc26xx/platform.c:211-217
#if CSPRNG_ENABLED
  struct csprng_seed seed;
  if(trng_rand(seed.u8, sizeof(seed.u8), TRNG_WAIT_FOREVER)) {
    csprng_feed(&seed);
  }
#endif
```

**nRF52**:
```c
// arch/platform/nrf52840/platform.c:99-112
#if CSPRNG_ENABLED
  struct csprng_seed seed;
  NRF_RNG->TASKS_START = 1;
  for(size_t i = 0; i < sizeof(seed.u8); i++) {
    NRF_RNG->EVENTS_VALRDY = 0;
    while(!NRF_RNG->EVENTS_VALRDY);
    seed.u8[i] = NRF_RNG->VALUE;
  }
  NRF_RNG->TASKS_STOP = 1;
  csprng_feed(&seed);
#endif
```

**Cooja** (simulation):
```c
// arch/platform/cooja/dev/moteid.c:44-57
sha_256_hkdf(NULL, 0,
             (const uint8_t *)&simRandomSeed, sizeof(simRandomSeed),
             NULL, 0,
             csprng_seed.u8, sizeof(csprng_seed.u8));
csprng_feed(&csprng_seed);
```

**Sources:**
- [arch/platform/simplelink/cc13xx-cc26xx/platform.c:211-217]()
- [arch/platform/nrf52840/platform.c:99-112]()
- [arch/platform/cooja/dev/moteid.c:44-57]()

### Dynamic Radio Parameter Functions

Some platforms (notably Zoul with dual-radio support for CC2538 RF and CC1200) implement dynamic radio parameter functions that query the current radio driver at runtime:

```c
// arch/platform/zoul/platform.c:256-297
unsigned
radio_phy_overhead(void) {
  radio_value_t ret;
  NETSTACK_RADIO.get_value(RADIO_CONST_PHY_OVERHEAD, &ret);
  return (unsigned)ret;
}

unsigned
radio_byte_air_time(void) {
  radio_value_t ret;
  NETSTACK_RADIO.get_value(RADIO_CONST_BYTE_AIR_TIME, &ret);
  return (unsigned)ret;
}

uint16_t *
radio_tsch_timeslot_timing(void) {
  uint16_t *ret;
  NETSTACK_RADIO.get_object(RADIO_CONST_TSCH_TIMING, &ret, sizeof(ret));
  return ret;
}
```

These functions are then referenced in the platform's `contiki-conf.h`:

```c
// arch/platform/zoul/contiki-conf.h:69-76
#define RADIO_PHY_OVERHEAD        radio_phy_overhead()
#define RADIO_BYTE_AIR_TIME       radio_byte_air_time()
#define RADIO_DELAY_BEFORE_TX     radio_delay_before_tx()
#define RADIO_DELAY_BEFORE_RX     radio_delay_before_rx()
#define RADIO_DELAY_BEFORE_DETECT radio_delay_before_detect()

#define TSCH_CONF_DYNAMIC_TIMESLOT_TEMPLATE 1
#define TSCH_CONF_DEFAULT_TIMESLOT_TIMING   radio_tsch_timeslot_timing()
```

This allows TSCH and other protocols to automatically adapt to different radio characteristics.

**Sources:**
- [arch/platform/zoul/platform.c:256-297]()
- [arch/platform/zoul/contiki-conf.h:69-76]()

## Platform Selection During Build

The build system selects the platform based on the `TARGET` variable in the application's Makefile. The platform-specific Makefile is included through the hierarchical inclusion chain:

```
examples/hello-world/Makefile
  -> Makefile.include
    -> Makefile.identify-target
      -> arch/platform/$(TARGET)/Makefile.$(TARGET)
        -> arch/cpu/$(CPU)/Makefile.$(CPU)
          -> arch/cpu/$(ARCH)/Makefile.$(ARCH)
```

For example, building for the Zoul platform:
```bash
make TARGET=zoul
```

This causes `arch/platform/zoul/Makefile.zoul` to be included, which sets `CPU=cc26xx-cc13xx`, which in turn includes `arch/cpu/cc26xx-cc13xx/Makefile.cc26xx-cc13xx`.

**Sources:**
- [examples/hello-world/Makefile:1-6]()

## Platform-Specific Initialization Examples

### SimpleLink CC13xx/CC26xx

```c
// arch/platform/simplelink/cc13xx-cc26xx/platform.c:146-196
void
platform_init_stage_one(void)
{
  DRIVERLIB_ASSERT_CURR_RELEASE();
  
  /* Enable flash cache */
  VIMSModeSet(VIMS_BASE, VIMS_MODE_ENABLED);
  VIMSConfigure(VIMS_BASE, true, true);
  
  Power_init();
  
  if(PIN_init(BoardGpioInitTable) != PIN_SUCCESS) {
    for(;;) { /* hang */ }
  }
  
  Board_initHook();
  
  gpio_hal_init();
  leds_init();
  fade(Board_PIN_LED0);
  
  /* Initialize TI Drivers */
#if TI_UART_CONF_ENABLE
  UART_init();
#endif
  
  TRNG_init();
  NoRTOS_start();
}
```

Key features:
- Vendor-specific DriverLib initialization
- Board-specific GPIO table initialization via PIN API
- TI-RTOS driver framework (UART, I2C, SPI, NVS)
- NoRTOS compatibility layer for power management

**Sources:**
- [arch/platform/simplelink/cc13xx-cc26xx/platform.c:146-196]()

### Sky/TelosB (MSP430)

```c
// arch/platform/sky/platform.c:114-157
void
platform_init_stage_one(void)
{
  msp430_cpu_init();
  leds_init();
  leds_on(LEDS_RED);
}

void
platform_init_stage_two(void)
{
  uart1_init(BAUD2UBR(115200));
  leds_on(LEDS_GREEN);
  ds2411_init();
  
  /* Fix MAC address to be even (compatible with Ethernet) */
  ds2411_id[2] &= 0xfe;
  
  leds_on(LEDS_BLUE);
  xmem_init();
  leds_off(LEDS_RED);
  leds_off(LEDS_BLUE);
  
  set_lladdr();
  cc2420_init();
}
```

Key features:
- MSP430-specific CPU initialization
- DS2411 1-wire ID chip for unique addresses
- External memory (xmem) support
- CC2420 radio early initialization

**Sources:**
- [arch/platform/sky/platform.c:114-157]()

### Native Platform

The native platform has special requirements because it runs as a POSIX process. It implements a custom main loop using `select()`:

```c
// arch/platform/native/contiki-conf.h:44-50
struct select_callback {
  int  (* set_fd)(fd_set *fdr, fd_set *fdw);
  void (* handle_fd)(fd_set *fdr, fd_set *fdw);
};
int select_set_callback(int fd, const struct select_callback *callback);
```

This allows the TUN/TAP driver and other I/O subsystems to register file descriptors for multiplexing.

**Sources:**
- [arch/platform/native/contiki-conf.h:44-50]()

## Summary

Platform support in Contiki-NG provides:

1. **Unified initialization sequence** via three-stage `platform_init_*()` functions
2. **Configuration flexibility** through `contiki-conf.h` macro overrides
3. **Hardware abstraction** for LEDs, buttons, UART, radio, and sensors
4. **Portable applications** that compile for simulation, ARM, and MSP430 targets
5. **Platform-specific optimizations** such as low-power modes, crypto accelerators, and dynamic radio parameters

The abstraction layer balances portability with performance, allowing platform-specific features to be leveraged when available while maintaining a common API for application development.

**Sources:**
- [arch/platform/simplelink/cc13xx-cc26xx/platform.c:1-294]()
- [arch/platform/zoul/platform.c:1-303]()
- [arch/platform/sky/platform.c:1-236]()
- [arch/platform/native/contiki-conf.h:1-109]()
- [arch/platform/cooja/contiki-conf.h:1-156]()
- [arch/platform/nrf52840/platform.c:1-162]()

---

# Page: Platform Configuration

# Platform Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [arch/platform/cc2538dk/contiki-conf.h](arch/platform/cc2538dk/contiki-conf.h)
- [arch/platform/cc2538dk/platform.c](arch/platform/cc2538dk/platform.c)
- [arch/platform/cc26x0-cc13x0/platform.c](arch/platform/cc26x0-cc13x0/platform.c)
- [arch/platform/cooja/contiki-conf.h](arch/platform/cooja/contiki-conf.h)
- [arch/platform/cooja/dev/moteid.c](arch/platform/cooja/dev/moteid.c)
- [arch/platform/gecko/platform.c](arch/platform/gecko/platform.c)
- [arch/platform/native/contiki-conf.h](arch/platform/native/contiki-conf.h)
- [arch/platform/nrf/platform.c](arch/platform/nrf/platform.c)
- [arch/platform/nrf52840/platform.c](arch/platform/nrf52840/platform.c)
- [arch/platform/openmote/platform.c](arch/platform/openmote/platform.c)
- [arch/platform/simplelink/cc13xx-cc26xx/platform.c](arch/platform/simplelink/cc13xx-cc26xx/platform.c)
- [arch/platform/sky/contiki-conf.h](arch/platform/sky/contiki-conf.h)
- [arch/platform/sky/platform.c](arch/platform/sky/platform.c)
- [arch/platform/z1/platform.c](arch/platform/z1/platform.c)
- [arch/platform/zoul/contiki-conf.h](arch/platform/zoul/contiki-conf.h)
- [arch/platform/zoul/platform.c](arch/platform/zoul/platform.c)

</details>



This page documents the platform configuration system in Contiki-NG, which allows the operating system to adapt to different hardware platforms through compile-time configuration headers and runtime initialization stages. This covers the `contiki-conf.h` configuration system, the three-stage platform initialization API (`platform_init_stage_one/two/three`), and platform-specific parameter definitions.

For information about specific hardware platforms and their drivers, see [Platform Support](#5). For the Cooja simulator platform specifics, see [COOJA Simulator](#5.2).

---

## Configuration Header System

Each platform provides a `contiki-conf.h` header file that defines platform-specific compile-time configuration through preprocessor macros. This header is the primary mechanism for customizing system behavior, buffer sizes, driver selection, and hardware capabilities.

### Configuration Header Structure

Every platform's `contiki-conf.h` follows a common pattern:

```mermaid
graph TB
    PROJECT["PROJECT_CONF_PATH<br/>(Application Override)"]
    PLATFORM["contiki-conf.h<br/>(Platform Config)"]
    CPU["cpu-conf.h / platform-def.h<br/>(CPU/Architecture Config)"]
    DEFAULTS["System Defaults<br/>(os/contiki-default-conf.h)"]
    
    PROJECT -->|"#include if defined"| PLATFORM
    PLATFORM -->|"#include"| CPU
    CPU -->|"Used by"| DEFAULTS
    
    PLATFORM -.->|"Defines"| NETSTACK_CONF["NETSTACK_CONF_RADIO<br/>NETSTACK_CONF_NETWORK<br/>NETSTACK_CONF_MAC"]
    PLATFORM -.->|"Defines"| BUFFER["UIP_CONF_BUFFER_SIZE<br/>QUEUEBUF_CONF_NUM<br/>NBR_TABLE_CONF_MAX_NEIGHBORS"]
    PLATFORM -.->|"Defines"| CLOCK["CLOCK_CONF_SECOND<br/>RTIMER_CONF_CLOCK_SIZE"]
    PLATFORM -.->|"Defines"| FEATURES["PLATFORM_HAS_BUTTON<br/>PLATFORM_SUPPORTS_BUTTON_HAL<br/>LOG_CONF_ENABLED"]
```

**Sources:** [arch/platform/cooja/contiki-conf.h:33-156](), [arch/platform/native/contiki-conf.h:33-109](), [arch/platform/zoul/contiki-conf.h:45-207]()

### Configuration Macro Categories

Platform configuration macros fall into several categories:

| Category | Example Macros | Purpose |
|----------|---------------|----------|
| **Network Stack** | `NETSTACK_CONF_RADIO`, `NETSTACK_CONF_MAC`, `NETSTACK_CONF_NETWORK` | Select radio driver, MAC layer, network layer implementations |
| **Buffer Sizing** | `UIP_CONF_BUFFER_SIZE`, `QUEUEBUF_CONF_NUM`, `NBR_TABLE_CONF_MAX_NEIGHBORS` | Configure memory allocation for network buffers and neighbor tables |
| **Clock Configuration** | `CLOCK_CONF_SECOND`, `RTIMER_CONF_CLOCK_SIZE` | Define system clock frequency and rtimer word size |
| **Radio Parameters** | `RADIO_PHY_OVERHEAD`, `RADIO_BYTE_AIR_TIME`, `RADIO_DELAY_BEFORE_TX` | Specify radio-specific timing constants |
| **Feature Flags** | `PLATFORM_HAS_BUTTON`, `LOG_CONF_ENABLED`, `CSPRNG_CONF_ENABLED` | Enable/disable platform capabilities |
| **Low-Power Mode** | `LPM_CONF_ENABLE`, `LPM_CONF_MAX_PM`, `PLATFORM_CONF_PROVIDES_MAIN_LOOP` | Configure power management behavior |

**Sources:** [arch/platform/cooja/contiki-conf.h:45-156](), [arch/platform/zoul/contiki-conf.h:69-181](), [arch/platform/sky/contiki-conf.h:15-38]()

### Project Configuration Override

Applications can override platform defaults by defining `PROJECT_CONF_PATH` to point to a custom configuration header:

```c
// In Makefile
CFLAGS += -DPROJECT_CONF_PATH=\"project-conf.h\"

// In project-conf.h
#define UIP_CONF_BUFFER_SIZE 1280
#define QUEUEBUF_CONF_NUM 16
```

The inclusion order ensures project configurations take precedence: [arch/platform/cooja/contiki-conf.h:36-39](), [arch/platform/native/contiki-conf.h:37-39]().

**Sources:** [arch/platform/cooja/contiki-conf.h:36-39](), [arch/platform/native/contiki-conf.h:37-39](), [arch/platform/zoul/contiki-conf.h:52-55]()

---

## Platform Configuration Examples

### Cooja Simulator Configuration

The Cooja platform is optimized for simulation with larger buffers and network tables:

```c
#define COOJA 1
#define PLATFORM_CONF_PROVIDES_MAIN_LOOP 1
#define NETSTACK_CONF_RADIO cooja_radio_driver
#define NETSTACK_MAX_ROUTE_ENTRIES   300
#define NBR_TABLE_CONF_MAX_NEIGHBORS 300
#define QUEUEBUF_CONF_NUM 64
#define CLOCK_CONF_SECOND 1000L
#define RTIMER_CONF_CLOCK_SIZE 8  /* 64-bit rtimer */
```

**Sources:** [arch/platform/cooja/contiki-conf.h:45-108]()

### Native Platform Configuration

The native (POSIX) platform uses TUN/TAP networking and provides a custom main loop with `select()`:

```c
#define NETSTACK_CONF_NETWORK tun6_net_driver
#define NETSTACK_CONF_RADIO   nullradio_driver
#define PLATFORM_CONF_PROVIDES_MAIN_LOOP 1
#define PLATFORM_CONF_MAIN_ACCEPTS_ARGS  1
#define UIP_CONF_IPV6_QUEUE_PKT  1
```

The native platform also defines a `select_callback` structure for file descriptor multiplexing: [arch/platform/native/contiki-conf.h:46-50]().

**Sources:** [arch/platform/native/contiki-conf.h:64-92]()

### Zoul Platform Configuration

Embedded platforms like Zoul define radio-specific parameters as function calls to support dynamic radio selection (CC2538 RF vs CC1200):

```c
#define RADIO_PHY_OVERHEAD        radio_phy_overhead()
#define RADIO_BYTE_AIR_TIME       radio_byte_air_time()
#define RADIO_DELAY_BEFORE_TX     radio_delay_before_tx()
#define TSCH_CONF_DYNAMIC_TIMESLOT_TEMPLATE 1
```

These functions query the active radio driver at runtime: [arch/platform/zoul/platform.c:256-297]().

**Sources:** [arch/platform/zoul/contiki-conf.h:69-77](), [arch/platform/zoul/platform.c:256-297]()

---

## Three-Stage Platform Initialization

Contiki-NG platforms implement a three-stage initialization API to ensure proper hardware and software component initialization order. Each stage has specific responsibilities.

### Initialization Stage Flow

```mermaid
graph LR
    BOOT["Boot / Reset"]
    STAGE1["platform_init_stage_one()"]
    NETSTACK["netstack_init()"]
    STAGE2["platform_init_stage_two()"]
    AUTOSTART["autostart_start()"]
    STAGE3["platform_init_stage_three()"]
    MAINLOOP["Main Event Loop"]
    
    BOOT --> STAGE1
    STAGE1 --> NETSTACK
    NETSTACK --> STAGE2
    STAGE2 --> AUTOSTART
    AUTOSTART --> STAGE3
    STAGE3 --> MAINLOOP
    
    STAGE1 -.->|"Initialize"| HW1["LEDs<br/>GPIO HAL<br/>Basic Clocks"]
    STAGE2 -.->|"Initialize"| HW2["UART<br/>Serial Line<br/>Link Address<br/>Buttons<br/>Interrupts"]
    STAGE3 -.->|"Initialize"| HW3["Radio Params<br/>Sensors<br/>Platform Info"]
```

**Sources:** [arch/platform/simplelink/cc13xx-cc26xx/platform.c:146-265](), [arch/platform/zoul/platform.c:177-247](), [arch/platform/sky/platform.c:113-193]()

### Stage One: Early Hardware Initialization

`platform_init_stage_one()` performs the earliest hardware initialization before any networking components are active. This typically includes:

- System-on-chip (SoC) initialization
- GPIO HAL initialization  
- LED initialization
- Flash cache configuration (on platforms with flash)
- Power management initialization

#### SimpleLink CC13xx/CC26xx Example

```c
void platform_init_stage_one(void) {
  DRIVERLIB_ASSERT_CURR_RELEASE();
  
  /* Enable flash cache */
  VIMSModeSet(VIMS_BASE, VIMS_MODE_ENABLED);
  VIMSConfigure(VIMS_BASE, true, true);
  
  Power_init();
  
  if(PIN_init(BoardGpioInitTable) != PIN_SUCCESS) {
    for(;;) { /* hang */ }
  }
  
  Board_initHook();
  gpio_hal_init();
  leds_init();
  fade(Board_PIN_LED0);
  
  /* Initialize TI Drivers */
  UART_init();
  I2C_init();
  SPI_init();
  NVS_init();
  TRNG_init();
  
  NoRTOS_start();
}
```

**Sources:** [arch/platform/simplelink/cc13xx-cc26xx/platform.c:146-196](), [arch/platform/zoul/platform.c:177-184](), [arch/platform/cc2538dk/platform.c:112-119]()

#### Zoul Platform Example

```c
void platform_init_stage_one(void) {
  soc_init();
  leds_init();
  fade(LEDS_RED);
}
```

**Sources:** [arch/platform/zoul/platform.c:177-184]()

### Stage Two: Peripheral and Communication Initialization

`platform_init_stage_two()` runs after `netstack_init()` but before application processes start. This stage initializes communication peripherals and populates the node's link-layer address.

Key responsibilities:
- UART initialization and serial line input configuration
- USB serial initialization (if supported)
- Cryptographic accelerator initialization
- DMA/UDMA initialization
- Link-layer address population from IEEE address or device ID
- Button HAL initialization
- Interrupt enablement

#### Zoul Platform Example

```c
void platform_init_stage_two() {
  /* Character I/O Initialisation */
  uart_init(0);
  uart_init(1);
  uart_set_input(SERIAL_LINE_CONF_UART, serial_line_input_byte);
  
  usb_serial_init();
  usb_serial_set_input(serial_line_input_byte);
  
  serial_line_init();
  udma_init();
  
  crypto_init();
  crypto_disable();
  
  /* Populate linkaddr_node_addr */
  ieee_addr_cpy_to(linkaddr_node_addr.u8, LINKADDR_SIZE);
  
  button_hal_init();
  INTERRUPTS_ENABLE();
  
  fade(LEDS_BLUE);
}
```

**Sources:** [arch/platform/zoul/platform.c:186-229](), [arch/platform/cc2538dk/platform.c:121-162]()

#### SimpleLink CC13xx/CC26xx Example

```c
void platform_init_stage_two(void) {
  serial_line_init();
  uart0_init();
  uart0_set_callback(serial_line_input_byte);
  
  /* Use TRNG to seed CSPRNG */
  struct csprng_seed seed;
  if(trng_rand(seed.u8, sizeof(seed.u8), TRNG_WAIT_FOREVER)) {
    csprng_feed(&seed);
  }
  
  /* Populate linkaddr_node_addr */
  ieee_addr_cpy_to(linkaddr_node_addr.u8, LINKADDR_SIZE);
  
  button_hal_init();
  fade(Board_PIN_LED0);
}
```

**Sources:** [arch/platform/simplelink/cc13xx-cc26xx/platform.c:198-225]()

### Stage Three: Final Configuration and Sensor Initialization

`platform_init_stage_three()` performs final configuration after all core systems are initialized but before entering the main event loop.

Key responsibilities:
- Configure radio parameters (PAN ID, short/long addresses, channel)
- Print platform information and diagnostics
- Start sensor processes
- Enable BLE beacons (if configured)

#### SimpleLink CC13xx/CC26xx Example

```c
void platform_init_stage_three(void) {
  rf_ble_beacond_init();
  
  radio_value_t chan = 0;
  radio_value_t pan = 0;
  
  set_rf_params();
  
  LOG_DBG("With DriverLib v%u.%u\n", DRIVERLIB_RELEASE_GROUP,
          DRIVERLIB_RELEASE_BUILD);
  LOG_DBG("IEEE 802.15.4: %s, Sub-1 GHz: %s, BLE: %s\n",
          ChipInfo_SupportsIEEE_802_15_4() ? "Yes" : "No",
          ChipInfo_SupportsPROPRIETARY() ? "Yes" : "No",
          ChipInfo_SupportsBLE() ? "Yes" : "No");
  
  NETSTACK_RADIO.get_value(RADIO_PARAM_CHANNEL, &chan);
  LOG_INFO("RF: Channel %d", chan);
  
  if(NETSTACK_RADIO.get_value(RADIO_PARAM_PAN_ID, &pan) == RADIO_RESULT_OK) {
    LOG_INFO_(", PANID 0x%04X", pan);
  }
  
  process_start(&sensors_process, NULL);
  fade(Board_PIN_LED1);
}
```

**Sources:** [arch/platform/simplelink/cc13xx-cc26xx/platform.c:227-265]()

#### Zoul Platform Example

```c
void platform_init_stage_three() {
  LOG_INFO("%s\n", BOARD_STRING);
  set_rf_params();
  board_init();
  rtc_init();
  soc_print_info();
  process_start(&sensors_process, NULL);
  fade(LEDS_GREEN);
}
```

**Sources:** [arch/platform/zoul/platform.c:231-247]()

---

## Radio Parameter Configuration

Platforms configure radio parameters during initialization, typically in `platform_init_stage_three()` via a `set_rf_params()` helper function.

### Radio Configuration Pattern

```mermaid
graph TB
    IEEE_ADDR["ieee_addr_cpy_to()<br/>(IEEE Address from Flash/FICR)"]
    SHORT_ADDR["Derive Short Address<br/>(Last 2 bytes of IEEE addr)"]
    SET_PARAMS["NETSTACK_RADIO.set_value()"]
    
    IEEE_ADDR -->|"8-byte extended address"| SHORT_ADDR
    IEEE_ADDR -->|"RADIO_PARAM_64BIT_ADDR"| SET_PARAMS
    SHORT_ADDR -->|"RADIO_PARAM_16BIT_ADDR"| SET_PARAMS
    
    SET_PARAMS -.->|"Set"| PAN["RADIO_PARAM_PAN_ID<br/>(IEEE802154_PANID)"]
    SET_PARAMS -.->|"Set"| CHAN["RADIO_PARAM_CHANNEL<br/>(IEEE802154_DEFAULT_CHANNEL)"]
    SET_PARAMS -.->|"Set"| SHORT["RADIO_PARAM_16BIT_ADDR"]
    SET_PARAMS -.->|"Set"| LONG["RADIO_PARAM_64BIT_ADDR"]
```

**Sources:** [arch/platform/zoul/platform.c:160-175](), [arch/platform/simplelink/cc13xx-cc26xx/platform.c:127-144](), [arch/platform/cc2538dk/platform.c:95-110]()

### Example Implementation (Zoul)

```c
static void set_rf_params(void) {
  uint16_t short_addr;
  uint8_t ext_addr[8];
  
  ieee_addr_cpy_to(ext_addr, 8);
  
  short_addr = ext_addr[7];
  short_addr |= ext_addr[6] << 8;
  
  NETSTACK_RADIO.set_value(RADIO_PARAM_PAN_ID, IEEE802154_PANID);
  NETSTACK_RADIO.set_value(RADIO_PARAM_16BIT_ADDR, short_addr);
  NETSTACK_RADIO.set_value(RADIO_PARAM_CHANNEL, IEEE802154_DEFAULT_CHANNEL);
  NETSTACK_RADIO.set_object(RADIO_PARAM_64BIT_ADDR, ext_addr, 8);
}
```

**Sources:** [arch/platform/zoul/platform.c:160-175]()

### Example Implementation (SimpleLink)

```c
static void set_rf_params(void) {
  uint8_t ext_addr[8];
  uint16_t short_addr;
  
  memset(ext_addr, 0x0, sizeof(ext_addr));
  ieee_addr_cpy_to(ext_addr, sizeof(ext_addr));
  
  /* Short address is the last two bytes of the MAC address */
  short_addr = (((uint16_t)ext_addr[7] << 0) |
                ((uint16_t)ext_addr[6] << 8));
  
  NETSTACK_RADIO.set_value(RADIO_PARAM_PAN_ID, IEEE802154_PANID);
  NETSTACK_RADIO.set_value(RADIO_PARAM_16BIT_ADDR, short_addr);
  NETSTACK_RADIO.set_object(RADIO_PARAM_64BIT_ADDR, ext_addr, sizeof(ext_addr));
}
```

**Sources:** [arch/platform/simplelink/cc13xx-cc26xx/platform.c:127-144]()

---

## Platform Idle and Low-Power Mode

Each platform implements `platform_idle()` to enter low-power mode when the event queue is empty. The implementation varies significantly between simulation platforms and embedded hardware.

### Platform Idle Implementations

```mermaid
graph TB
    IDLE["platform_idle()"]
    
    NATIVE["Native Platform<br/>POSIX select()"]
    COOJA["Cooja Platform<br/>Cooja-controlled"]
    EMBEDDED["Embedded Platforms<br/>lpm_enter()"]
    
    IDLE -->|"Native"| NATIVE
    IDLE -->|"Cooja"| COOJA
    IDLE -->|"CC2538/Zoul/nRF52"| EMBEDDED
    
    NATIVE -.->|"Calls"| SELECT["select() on file descriptors<br/>Blocks until I/O or timeout"]
    COOJA -.->|"Note"| SIMCONTROL["Simulator controls<br/>when to wake"]
    EMBEDDED -.->|"Calls"| LPM["lpm_enter()<br/>Watchdog, energest tracking<br/>CPU sleep modes"]
    
    LPM -->|"Zoul/CC2538"| LPMMODES["LPM1/LPM3 (MSP430)<br/>PM0/PM1/PM2 (CC2538)"]
    LPM -->|"SimpleLink"| POWER["Power_idleFunc()<br/>TI Power Manager"]
    LPM -->|"nRF52"| NRFLPM["lpm_drop()<br/>Nordic SDK"]
```

**Sources:** [arch/platform/zoul/platform.c:249-254](), [arch/platform/simplelink/cc13xx-cc26xx/platform.c:267-289](), [arch/platform/native/platform.c (not shown, but mentioned in diagram 2)]()

### Embedded Platform Example (Zoul)

```c
void platform_idle() {
  /* We have serviced all pending events. Enter a Low-Power mode. */
  lpm_enter();
}
```

The `lpm_enter()` function performs watchdog maintenance and enters a platform-specific low-power mode defined by `LPM_CONF_MAX_PM`: [arch/platform/zoul/platform.c:249-254]().

**Sources:** [arch/platform/zoul/platform.c:249-254](), [arch/platform/cc2538dk/platform.c:180-185]()

### SimpleLink Platform Example

```c
void platform_idle(void) {
  /* Clear the Watchdog before we potentially go to some low power mode */
  watchdog_periodic();
  
  /* Arm the wakeup clock. If it returns false, some timers already expired
   * and we shouldn't go to low-power yet. */
  if(clock_arch_enter_idle()) {
    /* Drop to some low power mode */
    ENERGEST_SWITCH(ENERGEST_TYPE_CPU, ENERGEST_TYPE_LPM);
    Power_idleFunc();
    
    /* Clear the Watchdog immediately after wakeup */
    watchdog_periodic();
    ENERGEST_SWITCH(ENERGEST_TYPE_LPM, ENERGEST_TYPE_CPU);
    clock_arch_exit_idle();
  }
}
```

**Sources:** [arch/platform/simplelink/cc13xx-cc26xx/platform.c:267-289]()

### MSP430 Platform Example (Sky)

MSP430-based platforms like Sky use different low-power modes (LPM1 for DMA, LPM3 for deep sleep):

```c
void platform_idle(void) {
  int s = splhigh();  /* Disable interrupts. */
  
  if(process_nevents() != 0 || uart1_active()) {
    splx(s);  /* Re-enable interrupts. */
  } else {
    ENERGEST_SWITCH(ENERGEST_TYPE_CPU, ENERGEST_TYPE_LPM);
    watchdog_stop();
    
    /* Check if the DCO needs to be on - if so - only LPM 1 */
    if (msp430_dco_required) {
      _BIS_SR(GIE | CPUOFF); /* LPM1 sleep for DMA to work */
    } else {
      _BIS_SR(GIE | SCG0 | SCG1 | CPUOFF); /* LPM3 sleep */
    }
    
    watchdog_start();
    ENERGEST_SWITCH(ENERGEST_TYPE_LPM, ENERGEST_TYPE_CPU);
  }
}
```

**Sources:** [arch/platform/sky/platform.c:195-235](), [arch/platform/z1/platform.c:242-282]()

---

## Platform-Specific Parameters

### Radio Timing Parameters

Platforms define radio timing parameters either as constants or runtime-queried values. These parameters are critical for MAC layer timing, especially TSCH:

| Parameter | Macro/Function | Unit | Purpose |
|-----------|---------------|------|---------|
| **PHY Overhead** | `RADIO_PHY_OVERHEAD` | bytes | Bytes added by PHY layer (preamble, SFD, CRC) |
| **Byte Air Time** | `RADIO_BYTE_AIR_TIME` | µs | Time to transmit one byte at current data rate |
| **TX Delay** | `RADIO_DELAY_BEFORE_TX` | µs | Radio turnaround time from idle to transmitting |
| **RX Delay** | `RADIO_DELAY_BEFORE_RX` | µs | Radio turnaround time from idle to receiving |
| **Detect Delay** | `RADIO_DELAY_BEFORE_DETECT` | µs | Time to detect preamble/SFD |

#### Cooja Platform (Constant Values)

```c
/* 1 len byte, 2 bytes CRC */
#define RADIO_PHY_OVERHEAD         3
/* 250kbps data rate. One byte = 32us */
#define RADIO_BYTE_AIR_TIME       32
#define RADIO_DELAY_BEFORE_TX      0
#define RADIO_DELAY_BEFORE_RX      0
#define RADIO_DELAY_BEFORE_DETECT  0
```

**Sources:** [arch/platform/cooja/contiki-conf.h:110-116]()

#### Zoul Platform (Runtime Query)

```c
#define RADIO_PHY_OVERHEAD        radio_phy_overhead()
#define RADIO_BYTE_AIR_TIME       radio_byte_air_time()
#define RADIO_DELAY_BEFORE_TX     radio_delay_before_tx()

unsigned radio_phy_overhead(void) {
  radio_value_t ret;
  NETSTACK_RADIO.get_value(RADIO_CONST_PHY_OVERHEAD, &ret);
  return (unsigned)ret;
}

unsigned radio_byte_air_time(void) {
  radio_value_t ret;
  NETSTACK_RADIO.get_value(RADIO_CONST_BYTE_AIR_TIME, &ret);
  return (unsigned)ret;
}
```

This allows the Zoul platform to support multiple radios (CC2538 RF at 2.4 GHz, CC1200 at sub-GHz) with different timing characteristics: [arch/platform/zoul/contiki-conf.h:69-77](), [arch/platform/zoul/platform.c:256-289]().

**Sources:** [arch/platform/zoul/contiki-conf.h:69-77](), [arch/platform/zoul/platform.c:256-297]()

### TSCH Timeslot Configuration

Platforms can provide dynamic TSCH timeslot templates:

```c
#define TSCH_CONF_DYNAMIC_TIMESLOT_TEMPLATE 1
#define TSCH_CONF_DEFAULT_TIMESLOT_TIMING   radio_tsch_timeslot_timing()

uint16_t *radio_tsch_timeslot_timing(void) {
  uint16_t *ret;
  /* Get and return pointer to TSCH timings in usec */
  NETSTACK_RADIO.get_object(RADIO_CONST_TSCH_TIMING, &ret, sizeof(ret));
  return ret;
}
```

**Sources:** [arch/platform/zoul/contiki-conf.h:75-76](), [arch/platform/zoul/platform.c:291-297]()

### Clock Configuration

Platforms define their system clock frequency and rtimer word size:

```c
/* Cooja: 1000 ticks/second, 64-bit rtimer */
#define CLOCK_CONF_SECOND 1000L
#define RTIMER_CONF_CLOCK_SIZE 8

/* Native: 1000 ticks/second (default rtimer) */
#define CLOCK_CONF_SECOND 1000
```

**Sources:** [arch/platform/cooja/contiki-conf.h:105-108](), [arch/platform/native/contiki-conf.h:96]()

### GPIO and LED Configuration

Platforms using the GPIO HAL define pin configurations:

```c
/* Cooja GPIO HAL */
#define GPIO_HAL_CONF_ARCH_HDR_PATH      "dev/gpio-hal-arch.h"
#define GPIO_HAL_CONF_ARCH_SW_TOGGLE     1
#define GPIO_HAL_CONF_PORT_PIN_NUMBERING 0
#define GPIO_HAL_CONF_PIN_COUNT          4

/* Virtual LED pins */
#define COOJA_LED_GREEN_PIN              0
#define COOJA_LED_RED_PIN                1
#define COOJA_LED_YELLOW_PIN             2

/* Virtual button */
#define COOJA_BTN_PIN                    3

/* LED color configuration */
#define LEDS_CONF_COUNT                  3
#define LEDS_CONF_GREEN                  1
#define LEDS_CONF_RED                    2
#define LEDS_CONF_YELLOW                 4
```

**Sources:** [arch/platform/cooja/contiki-conf.h:129-155]()

---

## Platform Feature Flags

Platforms declare their capabilities through feature flags that control conditional compilation:

### Common Feature Flags

| Flag | Purpose |
|------|---------|
| `PLATFORM_HAS_BUTTON` | Platform has physical buttons |
| `PLATFORM_SUPPORTS_BUTTON_HAL` | Platform uses button HAL API |
| `PLATFORM_HAS_LEDS` | Platform has LEDs |
| `PLATFORM_CONF_PROVIDES_MAIN_LOOP` | Platform provides custom main loop (e.g., native, cooja) |
| `PLATFORM_CONF_MAIN_ACCEPTS_ARGS` | Platform main accepts command-line args (native) |
| `PLATFORM_CONF_SUPPORTS_STACK_CHECK` | Platform supports stack overflow checking |
| `LOG_CONF_ENABLED` | Enable logging system |

#### Example (Cooja)

```c
#define PLATFORM_CONF_PROVIDES_MAIN_LOOP 1
#define LOG_CONF_ENABLED 1
#define ASSERT_CONF_RETURNS  1
#define PLATFORM_HAS_BUTTON    1
#define PLATFORM_SUPPORTS_BUTTON_HAL 1
#define PLATFORM_HAS_LEDS    1
#define PLATFORM_CONF_SUPPORTS_STACK_CHECK  0
```

**Sources:** [arch/platform/cooja/contiki-conf.h:45-148]()

#### Example (Native)

```c
#define LOG_CONF_ENABLED 1
#define PLATFORM_SUPPORTS_BUTTON_HAL 1
#define PLATFORM_CONF_PROVIDES_MAIN_LOOP 1
#define PLATFORM_CONF_MAIN_ACCEPTS_ARGS  1
#define PLATFORM_CONF_SUPPORTS_STACK_CHECK 0
```

**Sources:** [arch/platform/native/contiki-conf.h:98-103]()

---

## Complete Platform Configuration Example

The following table summarizes the complete configuration workflow for the Zoul platform:

| Stage | File | Key Actions |
|-------|------|-------------|
| **Compile-time** | [arch/platform/zoul/contiki-conf.h]() | Define `RADIO_PHY_OVERHEAD`, `NETSTACK_CONF_RADIO`, buffer sizes, bootloader config, LPM settings |
| | [arch/cpu/cc2538/cc2538-conf.h]() | CPU-level defaults inherited by platform config |
| **Stage 1** | [arch/platform/zoul/platform.c:177-184]() | `soc_init()`, `leds_init()`, `fade(LEDS_RED)` |
| **Stage 2** | [arch/platform/zoul/platform.c:186-229]() | Initialize UART(s), USB serial, UDMA, crypto, populate `linkaddr_node_addr`, enable interrupts |
| **Stage 3** | [arch/platform/zoul/platform.c:231-247]() | `set_rf_params()`, `board_init()`, `rtc_init()`, `soc_print_info()`, start sensors |
| **Idle** | [arch/platform/zoul/platform.c:249-254]() | `lpm_enter()` for low-power sleep |

**Sources:** [arch/platform/zoul/contiki-conf.h:45-207](), [arch/platform/zoul/platform.c:177-254]()

---

# Page: COOJA Simulator

# COOJA Simulator

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/build.yml](.github/workflows/build.yml)
- [.github/workflows/codeql.yml](.github/workflows/codeql.yml)
- [.readthedocs.yaml](.readthedocs.yaml)
- [arch/platform/cc2538dk/contiki-conf.h](arch/platform/cc2538dk/contiki-conf.h)
- [arch/platform/cc2538dk/platform.c](arch/platform/cc2538dk/platform.c)
- [arch/platform/cc26x0-cc13x0/platform.c](arch/platform/cc26x0-cc13x0/platform.c)
- [arch/platform/cooja/contiki-conf.h](arch/platform/cooja/contiki-conf.h)
- [arch/platform/cooja/cooja.ld](arch/platform/cooja/cooja.ld)
- [arch/platform/cooja/dev/moteid.c](arch/platform/cooja/dev/moteid.c)
- [arch/platform/gecko/platform.c](arch/platform/gecko/platform.c)
- [arch/platform/native/contiki-conf.h](arch/platform/native/contiki-conf.h)
- [arch/platform/nrf/platform.c](arch/platform/nrf/platform.c)
- [arch/platform/nrf52840/platform.c](arch/platform/nrf52840/platform.c)
- [arch/platform/openmote/platform.c](arch/platform/openmote/platform.c)
- [arch/platform/simplelink/cc13xx-cc26xx/platform.c](arch/platform/simplelink/cc13xx-cc26xx/platform.c)
- [arch/platform/sky/contiki-conf.h](arch/platform/sky/contiki-conf.h)
- [arch/platform/sky/platform.c](arch/platform/sky/platform.c)
- [arch/platform/z1/platform.c](arch/platform/z1/platform.c)
- [arch/platform/zoul/contiki-conf.h](arch/platform/zoul/contiki-conf.h)
- [arch/platform/zoul/platform.c](arch/platform/zoul/platform.c)
- [examples/benchmarks/result-visualization/README.md](examples/benchmarks/result-visualization/README.md)
- [examples/benchmarks/result-visualization/run-cooja.py](examples/benchmarks/result-visualization/run-cooja.py)
- [os/sys/pt.h](os/sys/pt.h)
- [tests/00-documentation/Makefile](tests/00-documentation/Makefile)
- [tests/04-renode-simulation/01-rpl-udp.sh](tests/04-renode-simulation/01-rpl-udp.sh)
- [tests/04-renode-simulation/Makefile](tests/04-renode-simulation/Makefile)
- [tests/Makefile.compile-test](tests/Makefile.compile-test)
- [tests/Makefile.simulation-test](tests/Makefile.simulation-test)
- [tools/docker/Dockerfile](tools/docker/Dockerfile)
- [tools/docker/files/cooja](tools/docker/files/cooja)
- [tools/docker/files/remap-user.sh](tools/docker/files/remap-user.sh)
- [tools/docker/files/rtd_requirements.txt](tools/docker/files/rtd_requirements.txt)
- [tools/doxygen/Doxyfile](tools/doxygen/Doxyfile)
- [tools/doxygen/DoxygenLayout.xml](tools/doxygen/DoxygenLayout.xml)
- [tools/doxygen/Makefile](tools/doxygen/Makefile)
- [tools/doxygen/doxygen-awesome.css](tools/doxygen/doxygen-awesome.css)
- [tools/doxygen/doxygen-mainpage.md](tools/doxygen/doxygen-mainpage.md)
- [tools/doxygen/doxygen-modules.txt](tools/doxygen/doxygen-modules.txt)
- [tools/readthedocs/requirements.txt](tools/readthedocs/requirements.txt)

</details>



The COOJA Simulator is a network simulation environment for Contiki-NG that enables developers to test and debug their IoT applications without deploying to physical hardware. COOJA allows you to run actual Contiki-NG code in a simulated environment with virtual motes, radio mediums, and extensive debugging and visualization tools.

For information about specific platforms that can be simulated in COOJA, see their respective platform documentation pages.

## Architecture Overview

COOJA consists of two major components: a Java-based simulator frontend and platform-specific native code that executes Contiki-NG applications in a simulated environment.

### COOJA Simulation Architecture

```mermaid
graph TD
    subgraph "COOJA Simulator"
        JavaGUI["Java GUI\nCooja class"]
        SimControl["Simulation Controller"]
        RadioMedium["Radio Medium"]
        Logger["Logger/Visualizer"]
        JNI["JNI Interface"]
    end
    
    subgraph "Contiki-NG Node Simulation"
        NativeLib["Native Library\n(.cooja file)"]
        ContikiMain["contiki_main()\nmain() function"]
        ContikiMT["cooja_mt\nThread System"]
        RTimerArch["rtimer-arch"]
        CoojaRadio["cooja-radio"]
        CoojaLog["cooja-log"]
    end
    
    JavaGUI -- "controls" --> SimControl
    SimControl -- "manages" --> RadioMedium
    SimControl -- "invokes" --> JNI
    JNI -- "calls" --> NativeLib
    Logger -- "reads" --> CoojaLog
    
    NativeLib -- "initializes" --> ContikiMT
    ContikiMT -- "executes" --> ContikiMain
    NativeLib -- "simulates" --> RTimerArch
    NativeLib -- "integrates" --> CoojaRadio
    NativeLib -- "communicates via" --> CoojaLog
    RadioMedium -- "interfaces with" --> CoojaRadio
```

Sources: [arch/platform/cooja/sys/cooja-log.c](), [arch/platform/cooja/mtype.c](), [arch/platform/cooja/Makefile.cooja]()

## Build System Integration

COOJA is integrated into the Contiki-NG build system, allowing seamless compilation of Contiki-NG applications for the simulator.

### Compilation Process

```mermaid
flowchart TD
    ContikiApp["Contiki-NG Application"] --> MakeTarget["make TARGET=cooja app.cooja"]
    MakeTarget --> CompileC["Compile C Code to Native Library"]
    MakeTarget --> LaunchCooja["Launch COOJA with .csc Simulation"]
    
    subgraph "Build Process"
        CompileC --> CoojaLib[".cooja Native Library"]
        CoojaConf["contiki-conf.h\nPlatform Configuration"] --> CompileC
        CoojaSource["COOJA Platform\nSource Files"] --> CompileC
    end
    
    CoojaLib --> SimExec["Execute in COOJA"]
    LaunchCooja --> SimExec
    
    SimConfig["Simulation Configuration\n(.csc file)"] --> LaunchCooja
```

Sources: [Makefile.include:509-510](), [arch/platform/cooja/Makefile.cooja]()

## COOJA Platform Implementation

The COOJA platform in Contiki-NG provides a simulated environment that mimics actual hardware platforms. It includes implementations for all the necessary device drivers and hardware abstractions that are accessed by Contiki-NG applications.

| Component | File | Purpose |
|-----------|------|---------|
| Platform Initialization | platform.c | Initializes the simulated platform |
| Radio | cooja-radio.c | Simulated radio communication |
| Clock | clock.c | Simulated clock for timing |
| LEDs | leds-arch.c | LED interface for visualization |
| EEPROM | eeprom.c | Simulated non-volatile memory |
| Sensors | sensors.c | Simulated sensor interfaces |
| Multithreading | cooja_mt.c | Thread system for simulation |
| Logging | cooja-log.c | Communication with COOJA GUI |
| Watchdog | watchdog.c | Simulated watchdog timer |

Sources: [arch/platform/cooja/Makefile.cooja:60-67]()

## Simulation Execution Model

COOJA uses a cooperative multithreading approach to simulate multiple Contiki-NG nodes concurrently.

### Simulation Execution Flow

```mermaid
sequenceDiagram
    participant Java as "COOJA Java"
    participant Native as "Native Code (.cooja)"
    participant Contiki as "Contiki-NG Process"
    participant RT as "rtimer Thread"
    
    Java->>Native: cooja_init()
    Native->>RT: Create rtimer thread
    Native->>Contiki: Create main process thread
    
    loop Simulation
        Java->>Native: cooja_tick()
        Native->>Native: pre_tick_actions()
        Native->>RT: Run rtimer thread
        Native->>Contiki: Run process thread
        Native->>Native: post_tick_actions()
        Native-->>Java: Return control
    end
```

Sources: [arch/platform/cooja/mtype.c:138-209]()

## Memory and Communication

COOJA uses shared memory areas between the Java-based simulator and the native Contiki-NG code for communication. The simulation provides several variables that are accessed by both the Java and C sides.

### Shared Variables

| Variable | Type | Purpose |
|----------|------|---------|
| simLoggedData | char[] | Buffer for log messages |
| simLoggedLength | int | Current length of log buffer |
| simLoggedFlag | char | Flag indicating new log data |
| simProcessRunValue | int | Indicates if processes to be run |
| simEtimerPending | int | Flag indicating pending etimer |
| simEtimerNextExpirationTime | int | Next etimer expiration time |

Sources: [arch/platform/cooja/sys/cooja-log.c:46-48](), [arch/platform/cooja/mtype.c]()

## Key Configuration Settings

The COOJA platform defines several important configuration parameters in `contiki-conf.h` that affect simulation behavior:

| Parameter | Value | Description |
|-----------|-------|-------------|
| CLOCK_CONF_SECOND | 1000L | Ticks per second in simulation |
| RTIMER_CONF_CLOCK_SIZE | 8 | 64-bit rtimer for simulation |
| NETSTACK_CONF_RADIO | cooja_radio_driver | Radio driver for simulation |
| NETSTACK_MAX_ROUTE_ENTRIES | 300 | Maximum route table entries |
| NBR_TABLE_CONF_MAX_NEIGHBORS | 300 | Maximum neighbors in table |
| QUEUEBUF_CONF_NUM | 64 | Size of packet queue buffer |

Sources: [arch/platform/cooja/contiki-conf.h:105-116]()

## Running Simulations

To run a COOJA simulation:

1. Create a simulation configuration file (`.csc`)
2. Use the Contiki-NG build system to launch COOJA with the configuration:
   ```
   make file.csc
   ```

The build system will automatically run the Gradle build for COOJA and launch the simulator with the specified configuration.

Sources: [Makefile.include:509-510]()

## Logging and Debugging

COOJA provides comprehensive logging capabilities through its simulated serial interface. The `cooja-log.c` implementation overrides standard output functions to redirect them to the simulator.

### Log Handling Process

```mermaid
flowchart LR
    subgraph "Contiki-NG Application"
        PrintFunc["printf()/putchar()"]
    end
    
    subgraph "COOJA Platform"
        CoojaLog["cooja-log.c\nprintf()/putchar()"]
        LogBuf["simLoggedData\nBuffer"]
    end
    
    subgraph "COOJA Simulator"
        LogMonitor["Log Listener\nSerial Socket"]
        Visualizer["Log Visualizer"]
    end
    
    PrintFunc --> CoojaLog
    CoojaLog --> LogBuf
    LogBuf --> LogMonitor
    LogMonitor --> Visualizer
```

Sources: [arch/platform/cooja/sys/cooja-log.c:51-147]()

## Platform-Specific Features

The COOJA platform implementation provides several unique features for simulation:

1. **Virtual LEDs**: Simulated LEDs that are visible in the COOJA GUI
2. **Sensors**: Virtual sensors that can be controlled through the COOJA interface
3. **Buttons**: Simulated buttons that can be pressed through the GUI
4. **Radio**: Configurable radio models with different characteristics
5. **Address Management**: Simulated IEEE addresses for nodes
6. **Thread Handling**: Special multithreading support for simulating concurrent nodes

Sources: [arch/platform/cooja/contiki-conf.h:126-150]()

## Version Compatibility

COOJA version compatibility is enforced in the build system. The COOJA platform checks that the simulator version matches the expected version to prevent incompatibility issues.

```
EXPECTED_COOJA_VERSION = 2023090701
```

If the versions don't match, the build will fail with an error message.

Sources: [arch/platform/cooja/Makefile.cooja:1-21]()

## Integration with Contiki-NG Main Process

The COOJA simulator executes the actual Contiki-NG main process, allowing real application code to run in the simulation. The platform provides the necessary implementations for the platform-specific initialization functions required by Contiki-NG.

The COOJA platform implements `platform_main_loop()` which is called by the Contiki-NG main process and handles the simulation execution.

Sources: [os/contiki-main.c:195-307](), [arch/platform/cooja/mtype.c:149-157]()

---

# Page: Example Applications

# Example Applications

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/hello-world/Makefile](examples/hello-world/Makefile)
- [examples/hello-world/hello-world.c](examples/hello-world/hello-world.c)

</details>



## Purpose and Scope

This document describes the example applications provided in the Contiki-NG repository. Example applications serve as reference implementations that demonstrate core Contiki-NG programming patterns, system features, and platform capabilities. They are designed to help developers understand how to structure Contiki applications, use the process system, interact with hardware peripherals, and leverage networking protocols.

For information about platform-specific configuration and initialization, see [Platform Configuration](#5.1). For simulation and testing of applications, see [COOJA Simulator](#5.2).

## Example Application Repository Structure

Example applications are located in the `examples/` directory and are organized by functionality. Each example application typically consists of:

| Component | Purpose | Example File |
|-----------|---------|--------------|
| Source files | Application logic implementing Contiki processes | `hello-world.c` |
| Makefile | Build configuration specifying project name and dependencies | `Makefile` |
| README | Documentation explaining the example's purpose and usage | `README.md` |
| Project configuration | Optional project-specific configuration overrides | `project-conf.h` |

The build system integration allows examples to be compiled for any supported platform using the `TARGET` variable, as described in section 2.

**Sources:** `examples/hello-world/` directory structure

## The Hello World Example

The `hello-world` example located at `examples/hello-world/` serves as the canonical first application for developers learning Contiki-NG. It demonstrates the fundamental structure of a Contiki application and introduces the process-based programming model.

### Application Structure

```mermaid
graph TB
    subgraph "hello-world.c Structure"
        INCLUDES["#include directives<br/>contiki.h<br/>stdio.h"]
        PROCESS_DECL["PROCESS declaration<br/>PROCESS(hello_world_process, ...)"]
        AUTOSTART["AUTOSTART_PROCESSES<br/>(&hello_world_process)"]
        PROCESS_THREAD["PROCESS_THREAD implementation<br/>hello_world_process"]
    end
    
    subgraph "Process Thread Execution Flow"
        BEGIN["PROCESS_BEGIN()"]
        ETIMER_SET["etimer_set(&timer, CLOCK_SECOND * 10)"]
        WHILE["while(1) loop"]
        PRINTF["printf(\"Hello, world\\n\")"]
        WAIT["PROCESS_WAIT_EVENT_UNTIL<br/>(etimer_expired(&timer))"]
        RESET["etimer_reset(&timer)"]
        END["PROCESS_END()"]
    end
    
    INCLUDES --> PROCESS_DECL
    PROCESS_DECL --> AUTOSTART
    AUTOSTART --> PROCESS_THREAD
    PROCESS_THREAD --> BEGIN
    BEGIN --> ETIMER_SET
    ETIMER_SET --> WHILE
    WHILE --> PRINTF
    PRINTF --> WAIT
    WAIT --> RESET
    RESET --> WHILE
    WHILE -.exit.-> END
```

**Sources:** [examples/hello-world/hello-world.c:1-67]()

### Process Declaration and Autostart

The application defines a process using the `PROCESS` macro and registers it for automatic startup:

```c
PROCESS(hello_world_process, "Hello world process");
AUTOSTART_PROCESSES(&hello_world_process);
```

- [examples/hello-world/hello-world.c:44]() declares the process with name `hello_world_process` and description string "Hello world process"
- [examples/hello-world/hello-world.c:45]() adds the process to the autostart list, ensuring it starts automatically when the system boots

The `AUTOSTART_PROCESSES` macro is a Contiki-specific construct that allows processes to be automatically initialized and started by the platform initialization code without explicit invocation.

**Sources:** [examples/hello-world/hello-world.c:44-45]()

### Process Thread Implementation

The process thread is implemented using the `PROCESS_THREAD` macro, which provides a cooperative threading model:

```mermaid
graph LR
    subgraph "Process Thread Lifecycle"
        ENTRY["PROCESS_THREAD entry<br/>(hello_world_process, ev, data)"]
        STATIC_VAR["Static variable declaration<br/>struct etimer timer"]
        PROC_BEGIN["PROCESS_BEGIN()"]
        LOGIC["Application logic<br/>Timer setup and loop"]
        PROC_END["PROCESS_END()"]
    end
    
    ENTRY --> STATIC_VAR
    STATIC_VAR --> PROC_BEGIN
    PROC_BEGIN --> LOGIC
    LOGIC --> PROC_END
```

The process thread function signature [examples/hello-world/hello-world.c:47]() accepts three parameters:
- Process name (`hello_world_process`)
- Event type (`ev`)
- Event data pointer (`data`)

Static variables are declared before `PROCESS_BEGIN()` [examples/hello-world/hello-world.c:49]() to preserve state across process invocations, as the process thread is implemented as a protothread that can yield and resume execution.

**Sources:** [examples/hello-world/hello-world.c:47-65]()

### Event Timer Usage

The example demonstrates the event timer (`etimer`) mechanism for periodic task execution:

| Timer Operation | Line Reference | Description |
|----------------|----------------|-------------|
| Timer initialization | [examples/hello-world/hello-world.c:54]() | `etimer_set(&timer, CLOCK_SECOND * 10)` sets 10-second period |
| Event waiting | [examples/hello-world/hello-world.c:60]() | `PROCESS_WAIT_EVENT_UNTIL(etimer_expired(&timer))` blocks until timer expires |
| Timer reset | [examples/hello-world/hello-world.c:61]() | `etimer_reset(&timer)` restarts timer with same period |

The `CLOCK_SECOND` constant represents the number of system ticks per second and is platform-dependent, defined in `contiki-conf.h` for each platform.

**Sources:** [examples/hello-world/hello-world.c:54-61]()

## Build System Integration

Example applications integrate with the Contiki-NG build system through a minimal Makefile:

```mermaid
graph LR
    subgraph "Example Makefile Structure"
        PROJ_VAR["CONTIKI_PROJECT variable<br/>Specifies binary name"]
        ALL_TARGET["all: target<br/>Default build target"]
        CONTIKI_VAR["CONTIKI variable<br/>Path to Contiki root"]
        INCLUDE["include Makefile.include<br/>Core build system"]
    end
    
    PROJ_VAR --> ALL_TARGET
    ALL_TARGET --> CONTIKI_VAR
    CONTIKI_VAR --> INCLUDE
    
    subgraph "Build System Chain"
        INCLUDE --> MAKEINCLUDE["Makefile.include"]
        MAKEINCLUDE --> PLATFORM["Platform selection"]
        MAKEINCLUDE --> MODULES["Module aggregation"]
        MAKEINCLUDE --> COMPILE["Compilation rules"]
    end
```

**Sources:** [examples/hello-world/Makefile:1-6]()

### Makefile Components

The example Makefile consists of four essential lines:

1. [examples/hello-world/Makefile:1]() - `CONTIKI_PROJECT = hello-world` defines the output binary name
2. [examples/hello-world/Makefile:2]() - `all: $(CONTIKI_PROJECT)` creates the default make target
3. [examples/hello-world/Makefile:4]() - `CONTIKI = ../..` points to the Contiki-NG root directory (two levels up from examples/hello-world/)
4. [examples/hello-world/Makefile:5]() - `include $(CONTIKI)/Makefile.include` imports the core build system

This minimal structure allows the build system (described in section 2) to handle platform selection, toolchain configuration, module linking, and compilation automatically.

**Sources:** [examples/hello-world/Makefile:1-5]()

### Building for Different Platforms

Examples can be built for any supported platform using the `TARGET` make variable:

```bash
make TARGET=native          # Build for native/simulation
make TARGET=zoul            # Build for Zoul platform
make TARGET=nrf52840        # Build for nRF52840
make TARGET=cooja           # Build for Cooja simulator
```

The build system automatically selects the appropriate toolchain, platform-specific drivers, and configuration based on the `TARGET` value. For details on platform configuration, see [Platform Configuration](#5.1).

**Sources:** Build system knowledge from section 2, [examples/hello-world/Makefile:1-5]()

## Common Programming Patterns

Example applications demonstrate several fundamental programming patterns used throughout Contiki-NG applications:

### Process-Based Architecture

```mermaid
graph TB
    subgraph "Process Lifecycle"
        DECLARE["Process Declaration<br/>PROCESS(name, description)"]
        AUTOSTART_REG["Autostart Registration<br/>AUTOSTART_PROCESSES(&process)"]
        IMPL["Process Implementation<br/>PROCESS_THREAD(name, ev, data)"]
    end
    
    subgraph "Process Thread Execution"
        PROC_BEGIN["PROCESS_BEGIN()"]
        INIT["Initialization code<br/>Setup timers, variables"]
        EVENT_LOOP["Event loop<br/>PROCESS_WAIT_EVENT_*"]
        HANDLER["Event handlers<br/>Process events"]
        PROC_EXIT["PROCESS_EXIT() or<br/>PROCESS_END()"]
    end
    
    DECLARE --> AUTOSTART_REG
    AUTOSTART_REG --> IMPL
    IMPL --> PROC_BEGIN
    PROC_BEGIN --> INIT
    INIT --> EVENT_LOOP
    EVENT_LOOP --> HANDLER
    HANDLER --> EVENT_LOOP
    EVENT_LOOP -.exit condition.-> PROC_EXIT
```

**Sources:** [examples/hello-world/hello-world.c:44-65]()

### Event-Driven Programming

Contiki applications use an event-driven model where processes wait for events and react to them:

| Pattern | Macro | Usage in Hello World |
|---------|-------|---------------------|
| Wait for specific event | `PROCESS_WAIT_EVENT_UNTIL(condition)` | [examples/hello-world/hello-world.c:60]() waits for timer expiration |
| Wait for any event | `PROCESS_WAIT_EVENT()` | Not used in hello-world |
| Yield execution | `PROCESS_YIELD()` | Not used in hello-world |
| Pause for time | `PROCESS_PAUSE()` | Not used in hello-world |

The event-driven model allows cooperative multitasking without explicit threading, reducing memory overhead and simplifying concurrency management.

**Sources:** [examples/hello-world/hello-world.c:60]()

### Timer Mechanisms

Contiki provides multiple timer types for different use cases:

```mermaid
graph LR
    subgraph "Timer Types"
        ETIMER["etimer<br/>Event timer<br/>Process synchronization"]
        CTIMER["ctimer<br/>Callback timer<br/>Function callbacks"]
        RTIMER["rtimer<br/>Real-time timer<br/>Precise timing"]
    end
    
    subgraph "Hello World Usage"
        ETIMER --> SET["etimer_set(&timer, duration)"]
        SET --> WAIT["PROCESS_WAIT_EVENT_UNTIL<br/>(etimer_expired(&timer))"]
        WAIT --> RESET["etimer_reset(&timer)"]
        RESET --> WAIT
    end
```

The hello-world example uses `etimer` [examples/hello-world/hello-world.c:49]() for periodic execution. The event timer integrates with the process system, allowing processes to yield while waiting for timer expiration.

**Sources:** [examples/hello-world/hello-world.c:49-61]()

### Static Variable Declaration

Process threads use static variables to maintain state across invocations:

```c
PROCESS_THREAD(hello_world_process, ev, data)
{
  static struct etimer timer;  // Declared before PROCESS_BEGIN()
  
  PROCESS_BEGIN();
  // ... rest of process logic
```

[examples/hello-world/hello-world.c:49]() declares the timer as static before `PROCESS_BEGIN()`. This is required because process threads are implemented as protothreads, which use local continuation and require variables to persist across context switches. Variables declared after `PROCESS_BEGIN()` would be lost when the process yields.

**Sources:** [examples/hello-world/hello-world.c:47-51]()

## Example Application Categories

Beyond hello-world, Contiki-NG provides numerous example applications organized by functionality:

| Category | Example Directory | Demonstrates |
|----------|------------------|--------------|
| Basic applications | `examples/hello-world/` | Process system, timers, basic I/O |
| Networking | `examples/rpl-udp/` | RPL routing, UDP communication |
| Application protocols | `examples/mqtt-client/` | MQTT client usage (see [MQTT Client](#4.1)) |
| CoAP services | `examples/coap/` | CoAP server/client implementation |
| Platform-specific | `examples/platform-specific/` | Platform-specific peripheral access |
| Storage | `examples/storage/` | File system and persistent storage |
| IPv6 networking | `examples/ipv6/` | IPv6 features, multicast, addressing |
| Border router | `examples/rpl-border-router/` | Border router setup (see [Border Router](#3.4)) |
| Shell applications | `examples/shell/` | Shell command implementation (see [Shell and Logging](#4.2)) |

Each example directory contains a README file explaining the purpose, usage, and expected behavior of the application.

**Sources:** Examples directory structure knowledge

## Compilation and Execution Workflow

```mermaid
graph TB
    subgraph "Developer Actions"
        WRITE["Write application code<br/>*.c files"]
        CREATE_MK["Create Makefile<br/>Set CONTIKI_PROJECT"]
        COMPILE["Run make TARGET=platform"]
    end
    
    subgraph "Build System Processing"
        MAKE_INC["Makefile.include<br/>Platform selection"]
        MODULES["Module aggregation<br/>Network, drivers, OS"]
        TOOLCHAIN["Toolchain selection<br/>GCC for platform"]
        LINK["Link application<br/>with Contiki libraries"]
    end
    
    subgraph "Output Artifacts"
        BINARY["Platform-specific binary<br/>hello-world.native<br/>hello-world.zoul"]
        UPLOAD["Upload to device or<br/>load in simulator"]
        EXECUTE["Execute on target<br/>platform"]
    end
    
    WRITE --> CREATE_MK
    CREATE_MK --> COMPILE
    COMPILE --> MAKE_INC
    MAKE_INC --> MODULES
    MODULES --> TOOLCHAIN
    TOOLCHAIN --> LINK
    LINK --> BINARY
    BINARY --> UPLOAD
    UPLOAD --> EXECUTE
```

For the hello-world example:
1. Source code is written in [examples/hello-world/hello-world.c:1-67]()
2. Makefile is configured in [examples/hello-world/Makefile:1-5]()
3. Running `make` invokes the build system (section 2)
4. Output binary is generated (e.g., `hello-world.native`)
5. For native platform, execute `./hello-world.native`
6. For hardware platforms, upload binary using platform-specific tools
7. For Cooja simulator, load `.cooja` file as described in [COOJA Simulator](#5.2)

**Sources:** [examples/hello-world/Makefile:1-5](), build system workflow from section 2

## Best Practices for Example Applications

When creating or studying example applications, follow these patterns demonstrated by hello-world:

1. **Minimal dependencies**: Include only necessary headers [examples/hello-world/hello-world.c:40-42]()
2. **Single process focus**: Demonstrate one concept per example when possible
3. **Clear process naming**: Use descriptive process names and descriptions [examples/hello-world/hello-world.c:44]()
4. **Static variable usage**: Declare persistent state before `PROCESS_BEGIN()` [examples/hello-world/hello-world.c:49]()
5. **Proper process structure**: Always bracket process logic with `PROCESS_BEGIN()` and `PROCESS_END()` [examples/hello-world/hello-world.c:51-64]()
6. **Resource cleanup**: Reset timers and release resources appropriately
7. **Standard Makefile pattern**: Follow the four-line Makefile structure [examples/hello-world/Makefile:1-5]()

**Sources:** [examples/hello-world/hello-world.c:1-67](), [examples/hello-world/Makefile:1-5]()
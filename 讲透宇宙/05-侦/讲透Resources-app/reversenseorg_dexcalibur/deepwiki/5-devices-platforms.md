<!-- source: DeepWiki mcp.deepwiki.com · repo reversenseorg/dexcalibur · page 5 Devices & Platforms · fetched 2026-11-16 -->

# Devices & Platforms

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/AdbWrapper.ts](src/AdbWrapper.ts)
- [src/Bridge.ts](src/Bridge.ts)
- [src/Device.ts](src/Device.ts)
- [src/DeviceManager.ts](src/DeviceManager.ts)
- [src/webapi/device.web.api.ts](src/webapi/device.web.api.ts)
- [src/webapi/probe-server.web.api.ts](src/webapi/probe-server.web.api.ts)

</details>



## Purpose & Scope

The Devices & Platforms subsystem manages physical and virtual target environments where applications and binaries are deployed, analyzed, and dynamically instrumented. It abstracts communication channels through bridge interfaces, models device capabilities and kernels, provisions emulators, and coordinates external analysis tools (such as Frida and Radare2). 

As a parent page, this section provides a high-level architecture overview of device management. For deep technical implementation details, refer to the following child pages:
- [Device Manager & ADB Bridges](#5.1)
- [Virtual Devices & Emulators](#5.2)
- [Platform Models & Input Events](#5.3)
- [External Tool Helpers](#5.4)

---

## Device & Bridge Architecture Overview

Dexcalibur interacts with connected hardware and emulators through a unified bridge abstraction layer. The `DeviceManager` coordinates device discovery, state tracking, and persistence, while concrete implementations like `AdbWrapper` handle platform-specific protocol execution (such as ADB commands, file pushing/pulling, and shell spawning).

```mermaid
graph TD
    DM["DeviceManager"] -->|manages| DEV["Device"]
    DM -->|uses| BSF["BridgeSuperFactory"]
    BSF -->|creates| ADB["AdbWrapper"]
    ADB -.implements.-> BRG["IBridge"]
    DEV -->|bound to| BRG

    subgraph "Code Entity Space"
        DM
        DEV
        BSF
        ADB
        BRG
    end
```
*Sources: [src/DeviceManager.ts:84-190](), [src/Device.ts:130-187](), [src/Bridge.ts:56-226](), [src/AdbWrapper.ts:101-140]()*

---

## 5.1 Device Manager & ADB Bridges

The `DeviceManager` class (`[src/DeviceManager.ts:84-112]`) serves as the central registry for all connected targets. Devices are represented as persistent entities via the `Device` class (`[src/Device.ts:130-187]()`), which implements the `INode` interface for storage in the engine database. 

Communication over Android Debug Bridge is encapsulated by `AdbWrapper` (`[src/AdbWrapper.ts:101-115]()`), which implements the `IBridge` interface (`[src/Bridge.ts:56-180]()`). This enables unified execution of shell commands, privilege escalation strategies (EoP via `su` or root), app installations, and file system traversals exposed through `DEVICE_WEB_API` (`[src/webapi/device.web.api.ts:50-112]()`) and the probe server (`[src/webapi/probe-server.web.api.ts:35-99]()`).

For complete details on enrollment workflows, device profiling options, and bridge commands, see [Device Manager & ADB Bridges](#5.1).

*Sources: [src/DeviceManager.ts:84-190](), [src/Device.ts:130-187](), [src/Bridge.ts:56-180](), [src/AdbWrapper.ts:101-115](), [src/webapi/device.web.api.ts:50-112](), [src/webapi/probe-server.web.api.ts:35-99]*

---

## 5.2 Virtual Devices & Emulators

Dexcalibur features automated provisioning for virtual devices and Android Virtual Devices (AVDs). The `VirtualDeviceFactory` automates emulator generation, configuration tuning, and lifecycle control (startup, shutdown, and process monitoring). Templates define baseline properties for emulated targets to ensure reproducible analysis environments.

For complete details on AVD/AEMU helper utilities, device template schemas, and emulator configuration parameters, see [Virtual Devices & Emulators](#5.2).

*Sources: [src/DeviceManager.ts:43-53]()*

---

## 5.3 Platform Models & Input Events

Platform modeling tracks OS versions, SDK levels, kernel architectures, and subsystem capabilities through `PlatformManager` and associated profile structures. Additionally, the platform subsystem captures input events, coordinates touch/key injection, and manages device-level recording sessions for automated user-journey analysis.

For complete details on kernel modeling, input subsystems, and recording sessions, see [Platform Models & Input Events](#5.3).

*Sources: [src/DeviceManager.ts:31-32](), [src/Device.ts:28-29]*

---

## 5.4 External Tool Helpers

Binary analysis and instrumentation rely heavily on external tools. Dexcalibur integrates these utilities through dedicated helper classes and the `External` abstraction layer. This includes `FridaHelper` for dynamic instrumentation server management, `R2Helper` for Radare2 binary parsing, along with specialized helpers for APKs, DEX files, and archive extraction via Binwalk.

```mermaid
graph TD
    EXT["External Abstraction"] --> FH["FridaHelper"]
    EXT --> R2["R2Helper"]
    EXT --> AH["ApkHelper"]
    EXT --> DH["DexHelper"]
    FH -->|controls| PROBE["Probe Server API"]

    subgraph "Code Entity Space"
        EXT
        FH
        R2
        AH
        DH
        PROBE
    end
```
*Sources: [src/DeviceManager.ts:34-36](), [src/webapi/probe-server.web.api.ts:35-99]*

For complete details on tool wrappers, process execution abstractions, and binary utility integrations, see [External Tool Helpers](#5.4).

---


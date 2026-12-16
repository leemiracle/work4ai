<!-- source: DeepWiki mcp.deepwiki.com · repo seemoo-lab/internalblue · page 7 Hardware Analysis Tools · fetched 2026-11-16 -->

# Hardware Analysis Tools

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/eval_cyw20719/rand.py](examples/eval_cyw20719/rand.py)
- [examples/eval_cyw20719/randp.py](examples/eval_cyw20719/randp.py)
- [examples/eval_cyw20819/rand.py](examples/eval_cyw20819/rand.py)
- [examples/eval_cyw20819/randp.py](examples/eval_cyw20819/randp.py)
- [examples/iphone6/rand.py](examples/iphone6/rand.py)
- [examples/iphone6/randp.py](examples/iphone6/randp.py)
- [examples/iphone7/rand.py](examples/iphone7/rand.py)
- [examples/rpi3p_rpi4/BLE_Reception_PoC.py](examples/rpi3p_rpi4/BLE_Reception_PoC.py)
- [examples/rpi3p_rpi4/rand.py](examples/rpi3p_rpi4/rand.py)
- [examples/rpi3p_rpi4/randp.py](examples/rpi3p_rpi4/randp.py)

</details>



This document covers InternalBlue's hardware analysis capabilities for examining the behavior and characteristics of Bluetooth controller hardware. These tools enable deep inspection of random number generators, reception statistics, and other hardware-level behaviors by injecting custom assembly code into firmware and capturing data through various mechanisms.

For vulnerability research using these hardware analysis capabilities, see [Security Research Examples](#6). For platform-specific setup requirements, see [Platform-Specific Guides](#8).

## Overview

InternalBlue provides hardware analysis tools that operate by injecting custom assembly code directly into Bluetooth firmware memory and hooking critical functions. These tools enable researchers to analyze hardware behavior that would otherwise be inaccessible, including:

- **Random Number Generator Analysis**: Testing both hardware RNG and pseudo-random number generators across different Bluetooth chips
- **BLE Reception Analysis**: Capturing detailed statistics about Bluetooth Low Energy connection events and signal characteristics
- **Hardware Register Monitoring**: Direct access to chip-specific registers for timing, signal processing, and control information

The tools work by leveraging InternalBlue's core capabilities for memory manipulation, firmware patching, and HCI communication to create specialized monitoring and data collection systems.

## Technical Architecture

### Hardware Analysis Workflow

```mermaid
graph TD
    User["User Script"] --> IB["InternalBlue Core"]
    IB --> Patch["Firmware Patching"]
    IB --> Memory["Memory Management"]
    IB --> HCI["HCI Communication"]
    
    Patch --> Hook["Function Hooking"]
    Patch --> ASM["Assembly Injection"]
    Memory --> Read["Memory Read/Write"]
    Memory --> RAM["RAM Allocation"]
    
    Hook --> RNG_HOOK["RNG Function Hooks"]
    Hook --> BLE_HOOK["BLE Reception Hooks"]
    ASM --> RNG_CODE["RNG Analysis Code"]
    ASM --> BLE_CODE["BLE Analysis Code"]
    
    RNG_CODE --> HW_RNG["Hardware RNG Access"]
    RNG_CODE --> PSEUDO_RNG["Pseudo RNG Access"]
    BLE_CODE --> CONN_STATS["Connection Statistics"]
    BLE_CODE --> RSSI["RSSI Information"]
    
    HW_RNG --> HCI_EVENT["HCI Event Notification"]
    PSEUDO_RNG --> HCI_EVENT
    CONN_STATS --> HCI_EVENT
    RSSI --> HCI_EVENT
    
    HCI_EVENT --> Callback["Python Callback"]
    Callback --> Analysis["Data Analysis"]
    Analysis --> Output["Binary Output Files"]
```

Sources: [examples/eval_cyw20719/rand.py:1-250](), [examples/rpi3p_rpi4/BLE_Reception_PoC.py:1-88]()

### Core Implementation Components

```mermaid
graph LR
    subgraph "Platform Cores"
        HCI_CORE["HCICore"]
        IOS_CORE["iOSCore"]
    end
    
    subgraph "Analysis Tools"
        RNG_TOOLS["RNG Analysis Tools"]
        BLE_TOOLS["BLE Reception Tools"]
    end
    
    subgraph "Hardware Access"
        MEM_ACCESS["Memory Access"]
        REG_ACCESS["Register Access"]
        PATCH_ROM["ROM Patching"]
        LAUNCH_RAM["RAM Execution"]
    end
    
    subgraph "Data Collection"
        HCI_CALLBACK["HCI Callbacks"]
        VENDOR_EVENT["Vendor Events"]
        DATA_STORAGE["Binary Data Files"]
    end
    
    HCI_CORE --> RNG_TOOLS
    IOS_CORE --> RNG_TOOLS
    HCI_CORE --> BLE_TOOLS
    
    RNG_TOOLS --> MEM_ACCESS
    RNG_TOOLS --> REG_ACCESS
    RNG_TOOLS --> PATCH_ROM
    RNG_TOOLS --> LAUNCH_RAM
    
    BLE_TOOLS --> MEM_ACCESS
    BLE_TOOLS --> PATCH_ROM
    
    MEM_ACCESS --> HCI_CALLBACK
    REG_ACCESS --> HCI_CALLBACK
    HCI_CALLBACK --> VENDOR_EVENT
    VENDOR_EVENT --> DATA_STORAGE
```

Sources: [examples/eval_cyw20719/rand.py:131-137](), [examples/iphone6/rand.py:123-129](), [examples/rpi3p_rpi4/BLE_Reception_PoC.py:10-15]()

## Implementation Details

### Assembly Code Injection

Hardware analysis tools inject custom ARM assembly code into firmware memory to perform low-level data collection. The typical workflow involves:

1. **Memory Allocation**: Finding suitable RAM regions for code injection
2. **Function Hooking**: Patching original functions or handlers
3. **Data Collection**: Implementing custom assembly routines
4. **Event Notification**: Signaling completion via HCI events

#### Memory Layout Strategy

| Platform | Code Location | Data Storage | Memory Size | Notes |
|----------|---------------|--------------|-------------|-------|
| CYW20719 | `0x222400` | `ASM_LOCATION_RNG + 0xf0` | `0x3400` bytes | Free memory region |
| CYW20819 | `0x219000` | `ASM_LOCATION_RNG + 0xf0` | Variable | Requires function disabling |
| iPhone 6 | `0x212800` | `ASM_LOCATION_RNG + 0xf0` | `0xd00` bytes | Limited available space |
| iPhone 7 | `0x229000` | `ASM_LOCATION_RNG + 0xf0` | `0x3000` bytes | Larger memory region |
| Raspberry Pi | `0x21f000` | `ASM_LOCATION_RNG + 0xf0` | Ample space | Most flexible platform |

Sources: [examples/eval_cyw20719/rand.py:39-44](), [examples/eval_cyw20819/rand.py:40-47](), [examples/iphone6/rand.py:36-44]()

### HCI Event-Based Communication

The tools use vendor-specific HCI events to communicate between firmware and host:

```mermaid
graph TD
    ASM_CODE["Assembly Code"] --> ALLOCATE["bthci_event_AllocateEventAndFillHeader"]
    ALLOCATE --> BUFFER["HCI Event Buffer"]
    BUFFER --> MARKER["Add Completion Marker"]
    MARKER --> SEND["bthci_event_AttemptToEnqueueEventToTransport"]
    SEND --> HCI_LAYER["HCI Layer"]
    HCI_LAYER --> CALLBACK["Python Callback"]
    CALLBACK --> STATUS["Global Status Update"]
    STATUS --> MEMORY_READ["Memory Read Operation"]
    MEMORY_READ --> DATA_FILE["Binary Data File"]
```

Sources: [examples/eval_cyw20719/rand.py:104-126](), [examples/rpi3p_rpi4/BLE_Reception_PoC.py:29-57]()

### Data Integrity Mechanisms

To ensure data integrity during collection, the tools implement several protective measures:

- **Corruption Detection**: Every 5th byte is set to `0x42` as a corruption marker
- **Memory Validation**: Immediate verification of collected data
- **Round Repetition**: Automatic retry when corruption is detected
- **Process Isolation**: Disabling interfering firmware functions

Sources: [examples/eval_cyw20719/rand.py:91-94](), [examples/eval_cyw20819/randp.py:217-227]()

## Platform-Specific Implementations

### Broadcom CYW20719/CYW20819 Evaluation Boards

These platforms require special handling for the `Launch_RAM` functionality:

```mermaid
graph TD
    LAUNCH_ISSUE["Launch_RAM Broken"] --> HCI_HANDLER["Custom HCI Handler"]
    HCI_HANDLER --> PATCH_TABLE["Patch Handler Table"]
    PATCH_TABLE --> CUSTOM_ENTRY["Custom Entry Point"]
    CUSTOM_ENTRY --> ASM_CODE["Assembly Code Execution"]
    ASM_CODE --> COMPLETE_EVENT["Command Complete Event"]
    COMPLETE_EVENT --> RNG_EXECUTION["RNG Data Collection"]
```

The fix involves overwriting unused HCI handler table entries:
- **CYW20719**: Handler table at `0x1AB218` points to custom code
- **CYW20819**: Handler table at `0xF2884` points to custom code

Sources: [examples/eval_cyw20719/rand.py:158-164](), [examples/eval_cyw20819/rand.py:156-161]()

### iOS Devices (iPhone 6/7)

iOS implementations face unique challenges due to memory constraints and system integration:

- **Memory Limitations**: Careful selection of available RAM regions
- **Wi-Fi Interference**: Manual Wi-Fi disable required for iPhone 6
- **Modified Launch Sequence**: iPhone 7 requires different patch approach

The iPhone 7 uses a direct branch patch instead of handler table modification:

Sources: [examples/iphone7/rand.py:153-158](), [examples/iphone6/rand.py:32]()

### Raspberry Pi 3/4

Raspberry Pi platforms offer the most flexibility with ample memory and fewer constraints:

- **Large Memory Regions**: `0x21f000` with significant available space
- **Wi-Fi Coordination**: Automatic Wi-Fi disable via `rfkill`
- **Simplified Event Handling**: Direct event generation without complex workarounds

Sources: [examples/rpi3p_rpi4/rand.py:144-148](), [examples/rpi3p_rpi4/randp.py:144-148]()

# Hardware Analysis Tools

This document covers InternalBlue's hardware analysis capabilities for examining the behavior and characteristics of Bluetooth controller hardware. These tools enable deep inspection of random number generators, reception statistics, and other hardware-level behaviors by injecting custom assembly code into firmware and capturing data through various mechanisms.

For vulnerability research using these hardware analysis capabilities, see [Security Research Examples](#6). For platform-specific setup requirements, see [Platform-Specific Guides](#8).

## Overview

InternalBlue provides hardware analysis tools that operate by injecting custom assembly code directly into Bluetooth firmware memory and hooking critical functions. These tools enable researchers to analyze hardware behavior that would otherwise be inaccessible, including:

- **Random Number Generator Analysis**: Testing both hardware RNG and pseudo-random number generators across different Bluetooth chips
- **BLE Reception Analysis**: Capturing detailed statistics about Bluetooth Low Energy connection events and signal characteristics
- **Hardware Register Monitoring**: Direct access to chip-specific registers for timing, signal processing, and control information

The tools work by leveraging InternalBlue's core capabilities for memory manipulation, firmware patching, and HCI communication to create specialized monitoring and data collection systems.

## Technical Architecture

### Hardware Analysis Workflow

```mermaid
graph TD
    User["User Script"] --> IB["InternalBlue Core"]
    IB --> Patch["Firmware Patching"]
    IB --> Memory["Memory Management"]
    IB --> HCI["HCI Communication"]
    
    Patch --> Hook["Function Hooking"]
    Patch --> ASM["Assembly Injection"]
    Memory --> Read["Memory Read/Write"]
    Memory --> RAM["RAM Allocation"]
    
    Hook --> RNG_HOOK["RNG Function Hooks"]
    Hook --> BLE_HOOK["BLE Reception Hooks"]
    ASM --> RNG_CODE["RNG Analysis Code"]
    ASM --> BLE_CODE["BLE Analysis Code"]
    
    RNG_CODE --> HW_RNG["Hardware RNG Access"]
    RNG_CODE --> PSEUDO_RNG["Pseudo RNG Access"]
    BLE_CODE --> CONN_STATS["Connection Statistics"]
    BLE_CODE --> RSSI["RSSI Information"]
    
    HW_RNG --> HCI_EVENT["HCI Event Notification"]
    PSEUDO_RNG --> HCI_EVENT
    CONN_STATS --> HCI_EVENT
    RSSI --> HCI_EVENT
    
    HCI_EVENT --> Callback["Python Callback"]
    Callback --> Analysis["Data Analysis"]
    Analysis --> Output["Binary Output Files"]
```

Sources: [examples/eval_cyw20719/rand.py:1-250](), [examples/rpi3p_rpi4/BLE_Reception_PoC.py:1-88]()

### Core Implementation Components

```mermaid
graph LR
    subgraph "Platform Cores"
        HCI_CORE["HCICore"]
        IOS_CORE["iOSCore"]
    end
    
    subgraph "Analysis Tools"
        RNG_TOOLS["RNG Analysis Tools"]
        BLE_TOOLS["BLE Reception Tools"]
    end
    
    subgraph "Hardware Access"
        MEM_ACCESS["Memory Access"]
        REG_ACCESS["Register Access"]
        PATCH_ROM["ROM Patching"]
        LAUNCH_RAM["RAM Execution"]
    end
    
    subgraph "Data Collection"
        HCI_CALLBACK["HCI Callbacks"]
        VENDOR_EVENT["Vendor Events"]
        DATA_STORAGE["Binary Data Files"]
    end
    
    HCI_CORE --> RNG_TOOLS
    IOS_CORE --> RNG_TOOLS
    HCI_CORE --> BLE_TOOLS
    
    RNG_TOOLS --> MEM_ACCESS
    RNG_TOOLS --> REG_ACCESS
    RNG_TOOLS --> PATCH_ROM
    RNG_TOOLS --> LAUNCH_RAM
    
    BLE_TOOLS --> MEM_ACCESS
    BLE_TOOLS --> PATCH_ROM
    
    MEM_ACCESS --> HCI_CALLBACK
    REG_ACCESS --> HCI_CALLBACK
    HCI_CALLBACK --> VENDOR_EVENT
    VENDOR_EVENT --> DATA_STORAGE
```

Sources: [examples/eval_cyw20719/rand.py:131-137](), [examples/iphone6/rand.py:123-129](), [examples/rpi3p_rpi4/BLE_Reception_PoC.py:10-15]()

## Implementation Details

### Assembly Code Injection

Hardware analysis tools inject custom ARM assembly code into firmware memory to perform low-level data collection. The typical workflow involves:

1. **Memory Allocation**: Finding suitable RAM regions for code injection
2. **Function Hooking**: Patching original functions or handlers
3. **Data Collection**: Implementing custom assembly routines
4. **Event Notification**: Signaling completion via HCI events

#### Memory Layout Strategy

| Platform | Code Location | Data Storage | Memory Size | Notes |
|----------|---------------|--------------|-------------|-------|
| CYW20719 | `0x222400` | `ASM_LOCATION_RNG + 0xf0` | `0x3400` bytes | Free memory region |
| CYW20819 | `0x219000` | `ASM_LOCATION_RNG + 0xf0` | Variable | Requires function disabling |
| iPhone 6 | `0x212800` | `ASM_LOCATION_RNG + 0xf0` | `0xd00` bytes | Limited available space |
| iPhone 7 | `0x229000` | `ASM_LOCATION_RNG + 0xf0` | `0x3000` bytes | Larger memory region |
| Raspberry Pi | `0x21f000` | `ASM_LOCATION_RNG + 0xf0` | Ample space | Most flexible platform |

Sources: [examples/eval_cyw20719/rand.py:39-44](), [examples/eval_cyw20819/rand.py:40-47](), [examples/iphone6/rand.py:36-44]()

### HCI Event-Based Communication

The tools use vendor-specific HCI events to communicate between firmware and host:

```mermaid
graph TD
    ASM_CODE["Assembly Code"] --> ALLOCATE["bthci_event_AllocateEventAndFillHeader"]
    ALLOCATE --> BUFFER["HCI Event Buffer"]
    BUFFER --> MARKER["Add Completion Marker"]
    MARKER --> SEND["bthci_event_AttemptToEnqueueEventToTransport"]
    SEND --> HCI_LAYER["HCI Layer"]
    HCI_LAYER --> CALLBACK["Python Callback"]
    CALLBACK --> STATUS["Global Status Update"]
    STATUS --> MEMORY_READ["Memory Read Operation"]
    MEMORY_READ --> DATA_FILE["Binary Data File"]
```

Sources: [examples/eval_cyw20719/rand.py:104-126](), [examples/rpi3p_rpi4/BLE_Reception_PoC.py:29-57]()

### Data Integrity Mechanisms

To ensure data integrity during collection, the tools implement several protective measures:

- **Corruption Detection**: Every 5th byte is set to `0x42` as a corruption marker
- **Memory Validation**: Immediate verification of collected data
- **Round Repetition**: Automatic retry when corruption is detected
- **Process Isolation**: Disabling interfering firmware functions

Sources: [examples/eval_cyw20719/rand.py:91-94](), [examples/eval_cyw20819/randp.py:217-227]()

## Platform-Specific Implementations

### Broadcom CYW20719/CYW20819 Evaluation Boards

These platforms require special handling for the `Launch_RAM` functionality:

```mermaid
graph TD
    LAUNCH_ISSUE["Launch_RAM Broken"] --> HCI_HANDLER["Custom HCI Handler"]
    HCI_HANDLER --> PATCH_TABLE["Patch Handler Table"]
    PATCH_TABLE --> CUSTOM_ENTRY["Custom Entry Point"]
    CUSTOM_ENTRY --> ASM_CODE["Assembly Code Execution"]
    ASM_CODE --> COMPLETE_EVENT["Command Complete Event"]
    COMPLETE_EVENT --> RNG_EXECUTION["RNG Data Collection"]
```

The fix involves overwriting unused HCI handler table entries:
- **CYW20719**: Handler table at `0x1AB218` points to custom code
- **CYW20819**: Handler table at `0xF2884` points to custom code

Sources: [examples/eval_cyw20719/rand.py:158-164](), [examples/eval_cyw20819/rand.py:156-161]()

### iOS Devices (iPhone 6/7)

iOS implementations face unique challenges due to memory constraints and system integration:

- **Memory Limitations**: Careful selection of available RAM regions
- **Wi-Fi Interference**: Manual Wi-Fi disable required for iPhone 6
- **Modified Launch Sequence**: iPhone 7 requires different patch approach

The iPhone 7 uses a direct branch patch instead of handler table modification at address `0x607AC`.

Sources: [examples/iphone7/rand.py:153-158](), [examples/iphone6/rand.py:32]()

### Raspberry Pi 3/4

Raspberry Pi platforms offer the most flexibility with ample memory and fewer constraints:

- **Large Memory Regions**: `0x21f000` with significant available space
- **Wi-Fi Coordination**: Automatic Wi-Fi disable via `rfkill`
- **Simplified Event Handling**: Direct event generation without complex workarounds

Sources: [examples/rpi3p_rpi4/rand.py:144-148](), [examples/rpi3p_rpi4/randp.py:144-148]()

---


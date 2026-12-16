<!-- source: DeepWiki mcp.deepwiki.com · repo AsahiLinux/m1n1 · page 7 Hypervisor Architecture · fetched 2026-11-16 -->

# Hypervisor Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [proxyclient/m1n1/hv/__init__.py](proxyclient/m1n1/hv/__init__.py)
- [proxyclient/m1n1/hv/types.py](proxyclient/m1n1/hv/types.py)
- [proxyclient/m1n1/hv/virtio.py](proxyclient/m1n1/hv/virtio.py)
- [proxyclient/m1n1/proxy.py](proxyclient/m1n1/proxy.py)
- [proxyclient/m1n1/tgtypes.py](proxyclient/m1n1/tgtypes.py)
- [proxyclient/tools/chainload.py](proxyclient/tools/chainload.py)
- [src/hv.c](src/hv.c)
- [src/hv.h](src/hv.h)
- [src/hv_exc.c](src/hv_exc.c)
- [src/hv_vm.c](src/hv_vm.c)
- [src/proxy.c](src/proxy.c)
- [src/proxy.h](src/proxy.h)
- [src/uartproxy.h](src/uartproxy.h)

</details>



## Purpose and Scope

This document describes m1n1's hypervisor architecture, which enables running a guest operating system (macOS or Linux) under EL2 supervision. The hypervisor provides Stage-2 memory translation, MMIO tracing, exception interception, and debugging capabilities. For details about the boot sequence that leads to hypervisor initialization, see [Boot Entry Point and Main Flow](#3.1). For information about the Python client tools that control the hypervisor, see [Python Hypervisor and Tracing Framework](#7.2).

## Architecture Overview

m1n1's hypervisor is split between a C implementation running at EL2 on the device and a Python framework running on the host. The C code handles low-level virtualization (exception handling, page tables, guest entry/exit), while Python provides high-level control, tracing, and analysis.

```mermaid
graph TB
    subgraph "Host System (Python)"
        HV_Py["HV Class<br/>proxyclient/m1n1/hv/__init__.py"]
        Tracer["Tracer Framework<br/>proxyclient/m1n1/hv/types.py"]
    end
    
    subgraph "Device - EL2 Hypervisor (C)"
        hv_init["hv_init()<br/>src/hv.c"]
        hv_start["hv_start()<br/>src/hv.c"]
        hv_exc["hv_exc_proxy()<br/>src/hv_exc.c"]
        hv_pt["hv_pt_init()<br/>src/hv_vm.c"]
        hv_enter["hv_enter_guest()<br/>src/hv.c"]
    end
    
    subgraph "Guest VM - EL1"
        Guest["Guest OS<br/>macOS/Linux"]
    end
    
    HV_Py -->|"P_HV_* ProxyOps"| hv_init
    HV_Py -->|"P_HV_START"| hv_start
    
    hv_init --> hv_pt
    hv_start --> hv_enter
    hv_enter --> Guest
    Guest -->|"Exception"| hv_exc
    hv_exc -->|"uartproxy_run()"| HV_Py
    
    hv_pt --> Guest
```

**Sources:** [src/hv.c:56-108](), [src/hv_exc.c:112-140](), [src/hv_vm.c:117-140](), [proxyclient/m1n1/hv/__init__.py:21-116]()

## Core Hypervisor Components

### Initialization and Entry

The hypervisor initialization sequence configures EL2 system registers and prepares the virtualization environment.

| Function | Location | Purpose |
|----------|----------|---------|
| `hv_init()` | [src/hv.c:56-108]() | Initialize HCR_EL2, VTCR_EL2, and timers |
| `hv_pt_init()` | [src/hv_vm.c:117-140]() | Create Stage-2 page tables for guest isolation |
| `hv_start()` | [src/hv.c:115-192]() | Launch guest on primary CPU |
| `hv_start_secondary()` | [src/hv.c:238-255]() | Launch guest on secondary CPUs |

**HCR_EL2 Configuration:**
The hypervisor sets up `HCR_EL2` with flags such as `HCR_VM` (Stage 2 enable), `HCR_RW` (64-bit guest), and `HCR_E2H` (Virtualization Host Extensions) [src/hv.c:71-77]().

**Sources:** [src/hv.c:56-192](), [src/hv_vm.c:117-140]()

### Exception Handling

The hypervisor intercepts guest exceptions at EL2. Fast-path traps (like certain MSRs) are handled in C, while others are forwarded to the Python host via the proxy.

```mermaid
graph TB
    Guest["Guest OS"]
    Trap["EL2 Exception Vector"]
    C_Handler["hv_exc_proxy()<br/>src/hv_exc.c"]
    Proxy["uartproxy_run()<br/>src/hv_exc.c:73"]
    Host["Python HV Handler"]

    Guest --> Trap
    Trap --> C_Handler
    C_Handler --> Proxy
    Proxy --> Host
```

**Sources:** [src/hv_exc.c:45-93](), [src/hv_exc.c:112-140](), [src/uartproxy.h:10-28]()

### System Register Trapping

The hypervisor traps and emulates specific system registers to virtualize hardware or provide debugging info. This is primarily handled in `hv_handle_msr_unlocked()` [src/hv_exc.c:200-332]() and `hv_handle_msr()` [src/hv_exc.c:334-383](). It uses a `MSR_REDIRECTS` map in Python to track EL1 to EL12 register mappings [proxyclient/m1n1/hv/__init__.py:41-72]().

**Sources:** [src/hv_exc.c:200-383](), [proxyclient/m1n1/hv/__init__.py:41-72]()

## Stage-2 Memory Translation

The hypervisor implements a multi-level page table structure for Stage-2 (IPA → PA) translation with 16KB pages [src/hv_vm.c:86-113]().

### Page Table Structure

| Level | Granularity | Details |
|-------|-------------|---------|
| L1 | 64GB+ | Optional level for >36-bit PA [src/hv_vm.c:110-112]() |
| L2 | 32MB | Block mappings [src/hv_vm.c:93-95]() |
| L3 | 16KB | Standard page mappings [src/hv_vm.c:89-91]() |
| L4 | 4-byte | Software-only sub-page granularity for MMIO hooks [src/hv_vm.c:97-103]() |

**Sources:** [src/hv_vm.c:86-113](), [src/hv_vm.c:142-162]()

### Memory Mapping Functions

- `hv_map_hw()`: Maps Guest IPA directly to Physical PA [src/hv_vm.c:375-378]().
- `hv_map_sw()`: Creates software-managed mappings [src/hv_vm.c:380-383]().
- `hv_map_hook()`: Installs a C callback for memory access [src/hv_vm.c:385-388]().

**Sources:** [src/hv_vm.c:306-388]()

## CPU Management and Synchronization

The hypervisor uses a "Big Hypervisor Lock" (`bhl`) to synchronize access between multiple guest CPUs [src/hv.c:18]().

| Feature | Description |
|---------|-------------|
| **Rendezvous** | `hv_rendezvous()` ensures all CPUs exit to HV before proceeding [src/hv.c:264-285](). |
| **CPU Switching** | `hv_switch_cpu()` allows the host to target specific cores [src/hv.c:287-297](). |
| **Time Stealing** | `stolen_time` tracks time spent in HV to hide it from guest timers [src/hv_exc.c:36-83](). |

**Sources:** [src/hv.c:18-35](), [src/hv.c:264-297](), [src/hv_exc.c:36-83]()

## Python Hypervisor Framework

The Python `HV` class provides the high-level interface for managing the guest VM and tracing MMIO.

### Key Capabilities

- **Memory Management**: Methods like `map_hw()`, `map_sw()`, and `map_hook()` wrap the proxy commands [proxyclient/m1n1/hv/__init__.py:155-199]().
- **Tracing**: The `Tracer` framework allows monitoring MMIO via software hooks and defined `TraceMode` levels (e.g., `SYNC`, `ASYNC`, `UNBUF`) [proxyclient/m1n1/hv/types.py:50-62]().
- **GDB Integration**: Includes a GDB server for remote debugging of the guest [proxyclient/m1n1/hv/__init__.py:14]().

**Sources:** [proxyclient/m1n1/hv/__init__.py:1-116](), [proxyclient/m1n1/hv/types.py:1-62]()

## Sub-Pages and Details

For deeper technical implementation details, see the following child pages:

- [Hypervisor Core (C Implementation)](#7.1) — Detailed breakdown of `hv_init`, `hv_pt_init`, and exception vectors.
- [Python Hypervisor and Tracing Framework](#7.2) — Detailed breakdown of the `HV` class and MMIO tracing scripts.

**Sources:** [src/hv.c](), [proxyclient/m1n1/hv/__init__.py]()

---


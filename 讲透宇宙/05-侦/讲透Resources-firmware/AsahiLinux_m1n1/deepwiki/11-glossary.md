<!-- source: DeepWiki mcp.deepwiki.com · repo AsahiLinux/m1n1 · page 11 Glossary · fetched 2026-11-16 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.clang-format](.clang-format)
- [.gitignore](.gitignore)
- [Makefile](Makefile)
- [m1n1.conf.example](m1n1.conf.example)
- [proxyclient/hv/README.md](proxyclient/hv/README.md)
- [proxyclient/hv/trace_all.py](proxyclient/hv/trace_all.py)
- [proxyclient/hv/trace_dart.py](proxyclient/hv/trace_dart.py)
- [proxyclient/m1n1/constructutils.py](proxyclient/m1n1/constructutils.py)
- [proxyclient/m1n1/fw/agx/handoff.py](proxyclient/m1n1/fw/agx/handoff.py)
- [proxyclient/m1n1/hw/dart.py](proxyclient/m1n1/hw/dart.py)
- [proxyclient/m1n1/hw/dart8020.py](proxyclient/m1n1/hw/dart8020.py)
- [proxyclient/m1n1/hw/uat.py](proxyclient/m1n1/hw/uat.py)
- [proxyclient/m1n1/proxy.py](proxyclient/m1n1/proxy.py)
- [proxyclient/m1n1/proxyutils.py](proxyclient/m1n1/proxyutils.py)
- [proxyclient/m1n1/shell.py](proxyclient/m1n1/shell.py)
- [proxyclient/m1n1/trace/__init__.py](proxyclient/m1n1/trace/__init__.py)
- [proxyclient/m1n1/trace/agx.py](proxyclient/m1n1/trace/agx.py)
- [proxyclient/m1n1/trace/dart.py](proxyclient/m1n1/trace/dart.py)
- [proxyclient/m1n1/utils.py](proxyclient/m1n1/utils.py)
- [rust/src/adt.rs](rust/src/adt.rs)
- [src/adt.c](src/adt.c)
- [src/adt.h](src/adt.h)
- [src/chickens.c](src/chickens.c)
- [src/cpu_regs.h](src/cpu_regs.h)
- [src/exception.c](src/exception.c)
- [src/exception.h](src/exception.h)
- [src/exception_asm.S](src/exception_asm.S)
- [src/hv.c](src/hv.c)
- [src/hv.h](src/hv.h)
- [src/hv_asm.S](src/hv_asm.S)
- [src/hv_exc.c](src/hv_exc.c)
- [src/hv_vm.c](src/hv_vm.c)
- [src/kboot.c](src/kboot.c)
- [src/main.c](src/main.c)
- [src/midr.h](src/midr.h)
- [src/mitigations.c](src/mitigations.c)
- [src/mitigations.h](src/mitigations.h)
- [src/proxy.c](src/proxy.c)
- [src/proxy.h](src/proxy.h)
- [src/smp.c](src/smp.c)
- [src/smp.h](src/smp.h)
- [src/soc.h](src/soc.h)
- [src/startup.c](src/startup.c)
- [src/uartproxy.h](src/uartproxy.h)
- [src/vsprintf.c](src/vsprintf.c)
- [tools/kmutil.sh](tools/kmutil.sh)

</details>



This glossary defines codebase-specific terms, jargon, abbreviations, and domain concepts used throughout the `m1n1` project. It serves as a technical reference for engineers onboarding to the Apple Silicon firmware environment.

## Core System Terms

| Term | Definition | Code Pointer |
|:---|:---|:---|
| **ADT** | **Apple Device Tree**. A proprietary binary format used by Apple's bootloaders (iBoot) to describe hardware. `m1n1` parses this to discover registers, interrupts, and power domains. | [src/adt.c:1-5]() |
| **Proxy** | The communication protocol and system that allows a host computer to control `m1n1` over USB or UART. It enables remote memory access, function calls, and hardware manipulation. | [src/proxy.c:34-41]() |
| **Chicken Bits** | Implementation-defined CPU registers (usually prefixed with `SYS_IMP_APL_`) used to enable/disable specific hardware features or workarounds for CPU errata. | [src/chickens.c:171-180]() |
| **DART** | **Device Address Resolution Table**. Apple's implementation of an IOMMU, used to provide virtual memory mapping for peripherals like USB, PCIe, and the GPU. | [src/kboot.c:19-27]() |
| **PMGR** | **Power Management Manager**. The subsystem responsible for clock gating, power domains, and resetting hardware blocks. | [src/kboot.c:21-21]() |
| **VIC / AIC** | **Apple Interrupt Controller**. The proprietary interrupt controller used in Apple Silicon SoCs. | [src/exception.c:4-5]() |
| **GXF** | **Guard eXecution Framework**. A proprietary Apple hardware feature that provides additional protection levels (Guard Levels) within an Exception Level (e.g., GL1, GL2). | [src/gxf.c:1-10]() |
| **Kboot** | The subsystem in `m1n1` responsible for preparing the environment to boot a Linux kernel, including FDT generation and initrd setup. | [src/kboot.c:1-5]() |

---

## Technical Concept Mapping

The following diagram bridges natural language hardware concepts to their specific implementation entities within the `m1n1` codebase.

### Hardware-to-Code Entity Map
```mermaid
graph TD
    subgraph "Hardware_Domain"
        ["Apple Silicon CPU"]
        ["IOMMU"]
        ["Power/Clock Management"]
        ["Apple Device Tree"]
    end

    subgraph "Code_Entity_Space_m1n1"
        init_cpu["init_cpu() in chickens.c"]
        dart_init["dart_init() in dart.c"]
        pmgr_enable["pmgr_adt_power_enable() in pmgr.c"]
        adt_parse["ADTNode in rust/src/adt.rs"]
    end

    ["Apple Silicon CPU"] --> init_cpu
    ["IOMMU"] --> dart_init
    ["Power/Clock Management"] --> pmgr_enable
    ["Apple Device Tree"] --> adt_parse
```
**Sources:** [src/chickens.c:173-182](), [src/proxy.h:125-129](), [src/proxy.h:107-112](), [rust/src/adt.rs:25-28]()

---

## Proxy and Communication

The **Proxy** system is the heart of `m1n1`'s debugging capabilities. It uses a request/reply mechanism defined by `ProxyRequest` and `ProxyReply` structures.

### Proxy Flow Diagram
```mermaid
sequenceDiagram
    participant Host as "Python Client (proxyclient/m1n1/proxy.py)"
    participant Dev as "m1n1 (src/proxy.c)"
    participant HW as "Hardware / Memory"

    Host->>Dev: Send UartInterface.cmd(REQ_PROXY, payload)
    Note over Dev: proxy_process() dispatches opcode
    Dev->>HW: write64() / read64() / call()
    HW-->>Dev: Data / Retval
    Dev->>Host: Send ProxyReply (opcode, status, retval)
```
**Sources:** [src/proxy.c:34-41](), [proxyclient/m1n1/proxy.py:201-211](), [src/proxy.h:183-192]()

---

## AGX (GPU) Specific Jargon

| Term | Definition | Code Pointer |
|:---|:---|:---|
| **UAT** | **Unified Address Translation**. The GPU-specific MMU and page table format used by Apple's AGX GPUs. | [proxyclient/m1n1/hw/uat.py:5-10]() |
| **ASC** | **Apple System Coprocessor**. A dedicated microcontroller (often ARM-based) that manages the GPU firmware and power states. | [proxyclient/m1n1/trace/agx.py:4-8]() |
| **Kick** | A doorbell mechanism used to notify the GPU/firmware that new work is available in a command queue. | [proxyclient/m1n1/trace/agx.py:56-62]() |
| **RTKit** | A proprietary real-time operating system framework used by Apple for various coprocessors (GPU, NVMe, DCP). | [src/rtkit.c:1-10]() |

---

## Exception and Execution States

`m1n1` operates across multiple ARM Exception Levels and Apple-specific Guard Levels.

| Symbol | Description | Implementation |
|:---|:---|:---|
| `exc_guard` | A software flag used to handle expected data aborts during memory probing. | [src/exception.c:21-22]() |
| `VBAR_EL1` | Vector Base Address Register for EL1. Points to `_vectors_start`. | [src/exception.c:126-132]() |
| `SPSR_EL12` | Saved Program Status Register for EL1 when running under EL2 (Host/Hypervisor). | [src/exception.c:193-195]() |
| `GUARD_MARK` | A state for `exc_guard` that marks a memory access as potentially failing. | [src/proxy.c:145-147]() |

### Exception Handling Logic
```mermaid
graph TD
    ["Exception Occurs"] --> B{"exc_guard State?"}
    B -- "GUARD_SKIP" --> C["Increment PC & Return"]
    B -- "GUARD_MARK" --> D["Set exc_count & Return"]
    B -- "GUARD_OFF" --> E["Panic / print_regs()"]
    E --> F["Reboot"]
```
**Sources:** [src/exception.c:21-25](), [src/proxy.c:127-160](), [src/exception.c:185-225]()

---

## Build and Utility Definitions

*   **Heapblock**: A simple, linear allocator used before the full `dlmalloc` heap is initialized. [src/heapblock.c:1-10]()
*   **iodev**: An abstraction layer for console I/O, supporting UART, USB-VUART, and framebuffers. [src/iodev.c:1-15]()
*   **m1n1.macho**: The final executable format uploaded to Apple Silicon devices via `kmutil` or `m1n1loader`. [Makefile:194-194]()
*   **Chainloading**: The process where `m1n1` loads another version of itself or a different bootloader into memory and executes it. [src/chainload.c:1-10]()
*   **Spin Table**: A structure used during SMP (Symmetric Multi-Processing) startup to manage secondary CPU entry and command execution. [src/smp.c:30-36]()

**Sources:** [src/heapblock.c:1-10](), [src/proxy.h:113-118](), [Makefile:194-251](), [src/proxy.h:20-20](), [src/smp.c:30-36]()
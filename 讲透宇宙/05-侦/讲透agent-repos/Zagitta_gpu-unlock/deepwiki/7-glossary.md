<!-- source: DeepWiki mcp.deepwiki.com · repo Zagitta/gpu-unlock · page 7 Glossary · fetched 2026-11-19 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [kernel/gpu_unlock/gfw_eval.c](kernel/gpu_unlock/gfw_eval.c)
- [kernel/gpu_unlock/gfw_eval.h](kernel/gpu_unlock/gfw_eval.h)
- [kernel/gpu_unlock/payload.h](kernel/gpu_unlock/payload.h)
- [kernel/gpu_unlock/unlock_610.c](kernel/gpu_unlock/unlock_610.c)

</details>



## Purpose and Scope

This page provides full technical definitions, hardware architectures, and protocol descriptions for the specialized terminology, registers, memory layouts, firmware components, and subsystem abstractions used throughout the `gpu-unlock` codebase. Each entry details its specific role in the pre-driver unlock transaction engine and provides direct code pointers to where it is implemented, handled, or referenced.

---

## 1. Hardware and Microarchitectures

### Turing (RTX 20) / GA10x (Ampere RTX 30) / GA100 / AD10x (Ada Lovelace RTX 40)
- **Definition:** GPU microarchitectures supported or referenced by the codebase. Turing (`tu10x`) and Ampere (`ga10x`, `ga100`) as well as Ada Lovelace (`ad10x`) share microcode and register conventions adapted by the transaction engine. Consumer variants ship with capped tensor core throughput that the module restores.
- **Code Pointers:**
  - PCI device IDs and chip families: [kernel/gpu_unlock/recipes.c:1-50]()
  - README architecture scope: [README.md:22-30]()

### BF16 (Bfloat16) / TF32 (TensorFloat-32)
- **Definition:** 16-bit floating-point (`BF16`) and 19-bit/10-bit tensor formats (`TF32`) that execute matrix multiplication with FP32 accumulation on NVIDIA tensor cores. Consumer GeForce cards have their full-rate tensor core throughput restricted in firmware; the unlock procedure removes this limitation.
- **Code Pointers:**
  - Tensor throughput descriptions: [README.md:13-18]()

---

## 2. Registers and Security Controls

### SS0 / SS1 (Speed Selectors)
- **Definition:** Hardware feature configuration registers (`GU_FEAT_SS0_OFFSET` and `GU_FEAT_SS1_OFFSET`). SS0 holds fields written with configuration masks (e.g. `0x88888888`) to select full BF16 tensor rates; SS1 configures adjacent feature bitfields.
- **Code Pointers:**
  - Speed selector constants and writes: [kernel/gpu_unlock/unlock_610.c:26-29]()

### PLM (Privileged Level Mask)
- **Definition:** A hardware protection register (`GU_FEAT_PLM_OFFSET`) governing security privileges within NVIDIA microcontroller execution environments. Unlocking validates and resets PLM status so management firmware accepts configuration writes.
- **Code Pointers:**
  - PLM assessments: [kernel/gpu_unlock/gfw_eval.h:22]()

### FLR (Function Level Reset)
- **Definition:** A PCI Express capability-based hardware reset mechanism (`pcie_flr`) executed at the conclusion of the unlock pipeline. This places the GPU into a pristine, halted state so the unmodified stock NVIDIA driver (`nvidia.ko`) initializes cleanly.
- **Code Pointers:**
  - Transaction flow overview: [kernel/gpu_unlock/unlock_610.c:3-6]()

### WPR / WPR2 (Write-Protected Region)
- **Definition:** Hardware-enforced write-protected memory ranges in the GPU's frame buffer or system address space configured by FWSEC/FRTS to isolate secure firmware code and data from unauthorized modification.
- **Code Pointers:**
  - FRTS/WPR tracking in transaction work: [kernel/gpu_unlock/unlock_610.c:59-73]()

### BAR0 / BME
- **Definition:** 
  - **BAR0:** Base Address Register 0, providing memory-mapped I/O (MMIO) access to the GPU's primary register space (`work->bar`, `work->bar_len`).
  - **BME:** Bus Master Enable, a PCI command register flag controlling whether the device can initiate DMA transactions. The module clears dangling bus master states left by firmware before proceeding.
- **Code Pointers:**
  - BAR read/write helpers: [kernel/gpu_unlock/unlock_610.c:162-186]()
  - Transaction work state: [kernel/gpu_unlock/unlock_610.c:45-54]()

### PMCSR / D0
- **Definition:** Power Management Control/Status Register (`PMCSR`) fields and power state `D0` (fully powered on). The GFW evaluation helpers verify that devices have returned to power state D0 during initialization assessment.
- **Code Pointers:**
  - PMCSR D0 assessment functions: [kernel/gpu_unlock/gfw_eval.h:28-45](), [kernel/gpu_unlock/gfw_eval.c:34-37]()

Sources for Section 2: [README.md:13-18](), [kernel/gpu_unlock/unlock_610.c:3-7](), [kernel/gpu_unlock/gfw_eval.h:22-45](), [kernel/gpu_unlock/gfw_eval.c:34-37]()

---

## 3. Firmware and Microcontrollers

### GSP (GPU System Processor)
- **Definition:** A RISC-V or Falcon-based management processor embedded on modern NVIDIA GPUs that runs core GPU initialization and Resource Manager tasks. The unlock engine coordinates boot sequences, halts, and handoffs with the GSP.
- **Code Pointers:**
  - Transaction work structures: [kernel/gpu_unlock/unlock_610.c:33-84]()

### SEC2 (Security Controller 2)
- **Definition:** A primary Falcon-based security engine (`SEC2_BASE`) responsible for cryptographic validation, secure boot staging, and handling firmware authentication commands.
- **Code Pointers:**
  - SEC2 base offset definitions: [kernel/gpu_unlock/unlock_610.c:221]()

### Falcon
- **Definition:** NVIDIA's proprietary microcontroller architecture used throughout the GPU for subsystems like SEC2, GSP, and FECS. Falcons utilize dedicated instruction/data TCM (Tightly Coupled Memory), control registers, and DMA engines.
- **Code Pointers:**
  - Falcon I/O transport setup: [kernel/gpu_unlock/unlock_610.c:179-193]()

### FWSEC / FRTS
- **Definition:** Firmware Security (`FWSEC`) routines and Fast Region/ROM Table Scans (`FRTS`) extracted from the board's internal VBIOS/ROM. These routines establish secure memory windows and set up WPR regions before secondary bootloaders execute.
- **Code Pointers:**
  - FRTS extraction state variables: [kernel/gpu_unlock/unlock_610.c:59-73]()

### GFW (Graphics Firmware)
- **Definition:** The bundled graphics subsystem firmware package. The unlock engine evaluates GFW boot progress by polling status registers and CPU control flags (`GU_GFW_CPUCTL_OFFSET`) to verify successful microcode execution.
- **Code Pointers:**
  - GFW sample and assess definitions: [kernel/gpu_unlock/gfw_eval.h:21-36](), [kernel/gpu_unlock/gfw_eval.c:10-25]()

### Payload / Booter
- **Definition:** Signed SEC2 booter bundles and DMEM signature payloads (`struct gu_payload`) loaded into the GPU to authorize privileged register modifications.
- **Code Pointers:**
  - Payload structure and completion enums: [kernel/gpu_unlock/payload.h:35-57]()

### Recipe / Family
- **Definition:** Data structures mapping specific PCI device IDs and PMC chip IDs to families (`gu_card`, `gu_family`) defining register write tables, firmware descriptors, and Booter bindings.
- **Code Pointers:**
  - Recipe card structures: [kernel/gpu_unlock/unlock_610.c:69]()

### VBIOS / PROM
- **Definition:** Video BIOS and Programmable Read-Only Memory residing on the graphics card. The module parses VBIOS image structures and PROM descriptors to extract board-specific configuration data.
- **Code Pointers:**
  - VBIOS header module include: [kernel/gpu_unlock/unlock_610.c:30]()

Sources for Section 3: [kernel/gpu_unlock/unlock_610.c:30-84](), [kernel/gpu_unlock/gfw_eval.h:21-36](), [kernel/gpu_unlock/gfw_eval.c:10-25](), [kernel/gpu_unlock/payload.h:35-57]()

---

## 4. Kernel Subsystem and Build Concepts

### DKMS (Dynamic Kernel Module Support)
- **Definition:** A framework used to generate and recompile kernel modules automatically when a new Linux kernel version is installed on the host system.
- **Code Pointers:**
  - README installation reference: [README.md:1-2]()

### Initramfs
- **Definition:** An initial root filesystem loaded into memory during boot. The package installs drop-in hooks for initramfs generators to ensure `gpu_unlock` executes before the `nvidia` driver binds.
- **Code Pointers:**
  - Installation and initramfs integration: [README.md:104-107]()

### Radix Tree
- **Definition:** A space-efficient radix tree structure utilized by the memory layout subsystem to plan, map, and organize scatter-gather DMA page mappings across the GPU address space.
- **Code Pointers:**
  - Transaction page allocation fields: [kernel/gpu_unlock/unlock_610.c:33-62]()

### Cold Boot
- **Definition:** A system startup initiated from a completely powered-down state (AC power removed/reapplied). Warm reboots preserve card state and firmware configuration, causing pre-driver unlocks to fail safely.
- **Code Pointers:**
  - Usage documentation: [README.md:85-108]()

### Targets / Resume Parameters (`gpu_unlock.targets`, `gpu_unlock.resume`)
- **Definition:** Kernel module parameters acting as explicit opt-in mechanisms. `gpu_unlock.targets` accepts PCI addresses or `all`, while `gpu_unlock.resume` coordinates post-suspend re-unlock transactions.
- **Code Pointers:**
  - Module parameters usage: [README.md:95-103](), [kernel/gpu_unlock/unlock_610.c:47]()

Sources for Section 4: [README.md:1-108](), [kernel/gpu_unlock/unlock_610.c:33-84]()

---

## 5. Architectural Terminology to Code Entity Mapping

```mermaid
graph TD
    subgraph "Natural Language Concepts"
        A["Speed Selectors SS0/SS1"]
        B["SEC2 / GSP Falcons"]
        C["GFW Boot & PLM"]
        D["V67 Payload / Booter"]
    end

    subgraph "Code Entity Space"
        E["unlock_610.c:transport_write"]
        F["gfw_eval.c:gpu_unlock_gfw_assess"]
        G["payload.h:struct_gu_payload"]
        H["unlock_610.c:gu_read_boot_state"]
    end

    A --> E
    B --> H
    C --> F
    D --> G

    style A fill:#fff,stroke:#333,stroke-width:2px
    style E fill:#fff,stroke:#333,stroke-width:2px
    style B fill:#fff,stroke:#333,stroke-width:2px
    style H fill:#fff,stroke:#333,stroke-width:2px
    style C fill:#fff,stroke:#333,stroke-width:2px
    style F fill:#fff,stroke:#333,stroke-width:2px
    style D fill:#fff,stroke:#333,stroke-width:2px
    style G fill:#fff,stroke:#333,stroke-width:2px
```

Sources: [kernel/gpu_unlock/unlock_610.c:179-221](), [kernel/gpu_unlock/gfw_eval.c:10-25](), [kernel/gpu_unlock/payload.h:47-57]()
<!-- source: DeepWiki mcp.deepwiki.com · repo Zagitta/gpu-unlock · extra page Speed Selectors, FLR and Driver Handoff · fetched 2026-11-19 -->

# Speed Selectors, FLR and Driver Handoff

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [kernel/gpu_unlock/gfw_eval.c](kernel/gpu_unlock/gfw_eval.c)
- [kernel/gpu_unlock/gfw_eval.h](kernel/gpu_unlock/gfw_eval.h)
- [kernel/gpu_unlock/unlock_610.c](kernel/gpu_unlock/unlock_610.c)

</details>



This leaf page covers the final execution stages of the pre-driver unlock transaction implemented in `kernel/gpu_unlock/unlock_610.c` [kernel/gpu_unlock/unlock_610.c:1-7](). Once firmware assets are loaded, the V67 signature is verified, and the bootstrap completes, the module executes speed selector programming (from both host and payload), framebuffer conflict removal via kernel aperture APIs, PCI Function Level Reset (`pcie_flr`), PCI state restoration, post-FLR BAR and GFW re-checks, and error unwind/retention handling. These steps leave the hardware in a fully unlocked state (enabling full-rate FP16/BF16/TF32 tensor throughput) with a halted GSP, ready for the stock `nvidia` driver to bind safely without interference.

## Purpose and Scope

The operations detailed on this page represent the transition from bootstrap execution to driver readiness and safety handoff. The scope includes:
- Writing the `SS0` and `SS1` speed selector magic values into MMIO space from both host routines and SEC2 payload programs.
- Removing conflicting `simpledrm` and firmware framebuffers via kernel aperture management APIs [`kernel/gpu_unlock/unlock_610.c:10-13]()`.
- Executing a PCI Express Function Level Reset (`pcie_flr`) and preserving/restoring essential PCI configuration state [kernel/gpu_unlock/unlock_610.c:1-7]().
- Performing post-FLR BAR re-mapping verification and GFW boot evaluation via `gpu_unlock_gfw_assess()` [kernel/gpu_unlock/gfw_eval.h:39-39]().
- Executing cleanup unwinds or retaining transaction structures on failure before the stock `nvidia` driver binds [kernel/gpu_unlock/unlock_610.c:95-103]().

Sources: [`kernel/gpu_unlock/unlock_610.c:1-7]()`, [`kernel/gpu_unlock/gfw_eval.h:1-47]()`

---

## SS0 and SS1 Speed Selector Programming

To unlock full-rate tensor operations on target architectures, the transaction pipeline programs specific configuration values into the chip's Speed Selector registers (`SS0` and `SS1`). These are written both directly from the host via MMIO writes (`write_bar`) and embedded within SEC2 payload programs executed by the booter [kernel/gpu_unlock/unlock_610.c:174-177]()]:

- **`SS0` Unlock**: Configures performance profiles across architectural speed selector fields.
- **`SS1` Unlock**: Adjusts secondary speed selector bits while preserving required cold-boot defaults.

```mermaid
graph TD
    subgraph "Code Entity Space"
        NodeAssess["gpu_unlock_gfw_assess()"] --> NodeHostWrite["write_bar(work, SS0_OFFSET, GU_SS0_UNLOCK)"]
        NodeHostWrite --> NodePayloadWrite["SEC2 Payload Program Execution"]
        NodePayloadWrite --> NodeAperture["aperture_remove_conflicting_pci_framebuffers()"]
    end

    Sources: ["kernel/gpu_unlock/unlock_610.c:174-177()", "kernel/gpu_unlock/gfw_eval.h:39-39()"]
```

Sources: [`kernel/gpu_unlock/unlock_610.c:174-177()`, [`kernel/gpu_unlock/gfw_eval.h:39-39]()`

---

## Aperture and SimpleDRM Framebuffer Removal

Before resetting the device or allowing the stock `nvidia` driver to bind, active firmware framebuffers or `simpledrm` instances occupying the GPU's memory address space must be cleanly unregistered. 

Depending on the kernel version, the module invokes kernel aperture management helpers to clear out conflicting PCI framebuffers:
- On modern kernels (`LINUX_VERSION_CODE >= KERNEL_VERSION(6, 0, 0)`), it includes `<linux/aperture.h>` [kernel/gpu_unlock/unlock_610.c:9-10]().
- On older kernels, it falls back to legacy framebuffer headers [`kernel/gpu_unlock/unlock_610.c:11-13]()`.
- Calls `aperture_remove_conflicting_pci_framebuffers()` to ensure the boot console or splash screen releases memory ranges cleanly, avoiding resource collision errors or kernel panics during subsequent PCI resets.

Sources: [`kernel/gpu_unlock/unlock_610.c:8-13]()`

---

## PCI Function Level Reset (FLR) and State Restoration

After writing speed selectors and clearing conflicting framebuffers, the hardware undergoes a PCI Express Function Level Reset (`pcie_flr`) to return internal state machines, Falcon engines, and GSP coprocessors to a clean power-on-reset condition [kernel/gpu_unlock/unlock_610.c:1-7]().

Because FLR disrupts PCI configuration registers (such as command registers, BAR mappings, and power management states), the transaction manager preserves critical state prior to the reset and restores it afterward:
- Saves current PCI configuration and command states (`original_cmd`) using diagnostic helpers like `diag_pci_word()` and `diag_pci_dword()` [kernel/gpu_unlock/unlock_610.c:106-130]()].
- Invokes `pcie_flr()` to cycle the device function.
- Restores configuration headers using standard kernel PCI state helpers (`pci_restore_state()`).
- Re-enables bus mastering (`pci_set_master()`) and restores command bits via `gpu_unlock_command_restore()` [kernel/gpu_unlock/gfw_eval.h:41-42]()].

Sources: [`kernel/gpu_unlock/unlock_610.c:106-130]()`, [`kernel/gpu_unlock/gfw_eval.h:41-42]()`

---

## Post-FLR BAR and GFW Re-Check

Following the FLR cycle and PCI state restoration, the module re-evaluates device accessibility and GFW boot completion to ensure the hardware has successfully initialized its secure firmware processor:
- Assesses GFW sample metrics using `gpu_unlock_gfw_assess()` with a timeout bounded by `GU_GFW_TIMEOUT_US` [kernel/gpu_unlock/gfw_eval.h:21-39]()].
- Verifies that PLM level (`GU_GFW_PLM_LEVEL0`), boot completion (`GU_GFW_BOOT_COMPLETED`), and CPUCTL halted states (`GU_GFW_CPUCTL_HALTED`) meet expected criteria [kernel/gpu_unlock/gfw_eval.h:21-28]().
- Confirms PMCSR power state indicates `D0` via `gpu_unlock_pmcsr_d0()` [kernel/gpu_unlock/gfw_eval.h:44-45]()].

```mermaid
sequenceDiagram
    participant Worker as "unlock_transaction_work"
    participant GFW as "gfw_eval.c"
    participant Hardware as "PCI Device / BAR0"

    Worker->>Hardware: "pcie_flr(pdev)"
    Worker->>Hardware: "pci_restore_state(pdev)"
    Worker->>Hardware: "Read GFW state samples"
    Worker->>GFW: "gpu_unlock_gfw_assess(&sample)"
    GFW-->>Worker: "Returns 0 (success) or -EAGAIN"
    Worker->>Hardware: "gpu_unlock_pmcsr_d0(pmcsr)"

    Sources: ["kernel/gpu_unlock/unlock_610.c:1-85()", "kernel/gpu_unlock/gfw_eval.c:10-38()"]
```

Sources: [`kernel/gpu_unlock/unlock_610.c:1-85]()`, [`kernel/gpu_unlock/gfw_eval.c:10-38]()`

---

## Unwind and Retention on Failure

If any stage of the transaction pipeline encounters an error prior to final driver handoff, the module executes robust error handling via `unlock_transaction_result()` [kernel/gpu_unlock/unlock_610.c:95-103]():
- **Snapshot Generation**: Triggers `gu_snapshot()` on the first encountered error to capture diagnostic registers, transaction state flags (`work->state`), and attempt counters [kernel/gpu_unlock/unlock_610.c:98-101]()].
- **Unwind Path**: Deallocates temporary coherent DMA buffers (`boot`, `booter_buf`, `buffer`, `fwsec`, `meta`), releases mapped BAR regions, and unbinds resources cleanly.
- **Retention on Failure**: If configured for debugging or persistent retention, state flags (`work->retained`) prevent destructive teardown so developers can inspect register state via diagnostic interfaces before the stock `nvidia` driver binds [kernel/gpu_unlock/unlock_610.c:75-84]()].

Sources: [`kernel/gpu_unlock/unlock_610.c:33-105]()`

---


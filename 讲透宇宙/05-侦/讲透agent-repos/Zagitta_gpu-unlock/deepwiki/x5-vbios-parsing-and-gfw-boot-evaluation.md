<!-- source: DeepWiki mcp.deepwiki.com · repo Zagitta/gpu-unlock · extra page VBIOS Parsing and GFW Boot Evaluation · fetched 2026-11-19 -->

# VBIOS Parsing and GFW Boot Evaluation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [kernel/gpu_unlock/gfw_eval.c](kernel/gpu_unlock/gfw_eval.c)
- [kernel/gpu_unlock/gfw_eval.h](kernel/gpu_unlock/gfw_eval.h)
- [kernel/gpu_unlock/vbios_610.c](kernel/gpu_unlock/vbios_610.c)
- [kernel/gpu_unlock/vbios_610.h](kernel/gpu_unlock/vbios_610.h)

</details>



## Purpose and Scope

This page documents the implementation of VBIOS image parsing, PROM/ROM expansion traversal, FWSEC descriptor extraction (`kernel/gpu_unlock/vbios_610.c` [kernel/gpu_unlock/vbios_610.c:1-202](), `kernel/gpu_unlock/vbios_610.h` [kernel/gpu_unlock/vbios_610.h:1-44]()), and the polling/evaluation of Global Firmware (GFW) boot completion, Privilege Level Mask (PLM), CPU control halt states, PCI command restoration, and Power Management Control Status Register (PMCSR) D0 state checks (`kernel/gpu_unlock/gfw_eval.c` [kernel/gpu_unlock/gfw_eval.c:1-37](), `kernel/gpu_unlock/gfw_eval.h` [kernel/gpu_unlock/gfw_eval.h:1-47]()).

Sources: `kernel/gpu_unlock/vbios_610.c` [kernel/gpu_unlock/vbios_610.c:1-202](), `kernel/gpu_unlock/vbios_610.h` [kernel/gpu_unlock/vbios_610.h:1-44](), `kernel/gpu_unlock/gfw_eval.c` [kernel/gpu_unlock/gfw_eval.c:1-37](), `kernel/gpu_unlock/gfw_eval.h` [kernel/gpu_unlock/gfw_eval.h:1-47]()

---

## VBIOS Parsing and FWSEC Extraction (`vbios_610.c`)

The VBIOS parser operates independently without trusting firmware-owned pointers as host pointers [kernel/gpu_unlock/vbios_610.c:3-7](). It extracts ROM expansion structures, validates signatures, and parses the `gpu_unlock_fwsec` descriptor structure.

### Helper Functions and Bounds Checking
- `r16()` and `r32()` read 16-bit and 32-bit values little-endian from byte arrays [kernel/gpu_unlock/vbios_610.c:22-30]().
- `w32()` writes a 32-bit value little-endian [kernel/gpu_unlock/vbios_610.c:32-38]().
- `range()` verifies that a requested offset and length stay within buffer bounds [kernel/gpu_unlock/vbios_610.c:40-43]().

### ROM and Data Signatures
- `rom_signature()` checks for image signatures `0xaa55`, `0x4e56` ("VN"), and `0xbb77` [kernel/gpu_unlock/vbios_610.c:48-51]().
- `data_signature()` checks for data signatures `PCIR` (`0x52494350`), `NPDS` (`0x5344504e`), and `RGIS` (`0x53494752`) [kernel/gpu_unlock/vbios_610.c:53-56]().

### Expansion ROM Traversal (`expansion`)
The function `expansion()` iterates through ROM expansion images up to a limit of 8, validating PCIR and NPDE structures, calculating image lengths, and computing adjustment offsets [kernel/gpu_unlock/vbios_610.c:58-115]().

```mermaid
graph TD
    Start["expansion(rom, length, adjust)"] --> CheckSig["rom_signature(r16(rom))"]
    CheckSig --> Loop{"Iterate Images <= 8"}
    Loop --> CheckPCIR["PCIR Offset Validation"]
    CheckPCIR --> CheckNPDE["NPDE Extension Check"]
    CheckNPDE --> AccumulateBytes["Calculate Image Bytes & Last Flag"]
    AccumulateBytes --> CheckLast{"last == true?"}
    CheckLast -- No --> Loop
    CheckLast -- Yes --> CalcAdjust["Compute ext - base adjust"]
    CalcAdjust --> End["Return 0 or GU_DIAG(-EINVAL)"]

    classDef default fill:#fff,stroke:#000,stroke-width:1px;
```
*Figure 1: VBIOS ROM Parsing and FWSEC Extraction Pipeline (`expansion` and `descriptor` routines)*

Sources: `kernel/gpu_unlock/vbios_610.c` [kernel/gpu_unlock/vbios_610.c:1-202]()

### FWSEC Descriptor Parsing (`descriptor`)
The `descriptor()` function parses the production FWSEC descriptor located inside the VBIOS image [kernel/gpu_unlock/vbios_610.c:117-176]():
- Supports v2 generic-loader descriptors (shared layout between TU102 and GA100) [kernel/gpu_unlock/vbios_610.c:130-176]() and v3 descriptors (`((hdr >> 8) & 0xff) == 3`) [kernel/gpu_unlock/vbios_610.c:177-202]().
- Populates the `gpu_unlock_fwsec` structure (`kernel/gpu_unlock/vbios_610.h` [kernel/gpu_unlock/vbios_610.h:17-36]()) with image geometry, IMEM/DMEM physical and virtual addresses, PKC offsets, interface offsets, engine masks, and signature counts.

Sources: `kernel/gpu_unlock/vbios_610.c` [kernel/gpu_unlock/vbios_610.c:117-202](), `kernel/gpu_unlock/vbios_610.h` [kernel/gpu_unlock/vbios_610.h:17-36]()

---

## GFW Boot Evaluation and Polling (`gfw_eval.c`)

The Global Firmware (GFW) evaluation module polls hardware registers to verify that GFW boot has completed, Privilege Level Masks (PLM) are active, and the Falcon CPU control block is halted (`kernel/gpu_unlock/gfw_eval.c` [kernel/gpu_unlock/gfw_eval.c:10-25](), `kernel/gpu_unlock/gfw_eval.h` [kernel/gpu_unlock/gfw_eval.h:1-47]()).

### Constants and Data Structures
Defined in `kernel/gpu_unlock/gfw_eval.h` [kernel/gpu_unlock/gfw_eval.h:21-36]():
- `GU_GFW_TIMEOUT_US` (`2050000u`)
- `GU_GFW_PLM_LEVEL0` (`0x1u`)
- `GU_GFW_BOOT_COMPLETED` (`0xffu`)
- `GU_GFW_CPUCTL_HALTED` (`0x10u`) (uses `kflcnWaitForHalt_TU102` Falcon CPUCTL semantics)
- `GU_PCI_COMMAND_IO` (`0x1u`), `GU_PCI_COMMAND_MEMORY` (`0x2u`), `GU_PCI_COMMAND_MASTER` (`0x4u`)
- `struct gpu_unlock_gfw_sample`: holds `config_ok`, `plm`, `boot`, and `cpuctl` sample values.

### Assessment Logic (`gpu_unlock_gfw_assess`)
The function `gpu_unlock_gfw_assess()` evaluates a sample struct (`struct gpu_unlock_gfw_sample`) against expected GFW operational criteria (`kernel/gpu_unlock/gfw_eval.c` [kernel/gpu_unlock/gfw_eval.c:10-25]()):
1. Returns `-ENODEV` if `sample` is null, `config_ok` is false, or any sampled register equals all-ones (`(u32)~0U`) indicating an inaccessible device (`kernel/gpu_unlock/gfw_eval.c` [kernel/gpu_unlock/gfw_eval.c:12-17]()).
2. Returns `-EAGAIN` if `cpuctl` lacks `GU_GFW_CPUCTL_HALTED` (`kernel/gpu_unlock/gfw_eval.c` [kernel/gpu_unlock/gfw_eval.c:18-19]()).
3. Returns `-EAGAIN` if `plm` lacks `GU_GFW_PLM_LEVEL0` (`kernel/gpu_unlock/gfw_eval.c` [kernel/gpu_unlock/gfw_eval.c:20-21]()).
4. Returns `-EAGAIN` if `boot` low byte does not match `GU_GFW_BOOT_COMPLETED` (`kernel/gpu_unlock/gfw_eval.c` [kernel/gpu_unlock/gfw_eval.c:22-23]()).
5. Returns `0` on successful completion (`kernel/gpu_unlock/gfw_eval.c` [kernel/gpu_unlock/gfw_eval.c:24]()).

```mermaid
graph TD
    Start["gpu_unlock_gfw_assess(sample)"] --> CheckConfig{"sample valid && config_ok?"}
    CheckConfig -- No --> ErrDev["Return -ENODEV"]
    CheckConfig -- Yes --> CheckWildcard{"Any register == ~0U?"}
    CheckWildcard -- Yes --> ErrDev
    CheckWildcard -- No --> CheckCPUCTL{"cpuctl & GU_GFW_CPUCTL_HALTED?"}
    CheckCPUCTL -- No --> ErrAgain["Return -EAGAIN"]
    CheckCPUCTL -- Yes --> CheckPLM{"plm & GU_GFW_PLM_LEVEL0?"}
    CheckPLM -- No --> ErrAgain
    CheckPLM -- Yes --> CheckBoot{"(boot & 0xff) == GU_GFW_BOOT_COMPLETED?"}
    CheckBoot -- No --> ErrAgain
    CheckBoot -- Yes --> Success["Return 0"]

    classDef default fill:#fff,stroke:#000,stroke-width:1px;
```
*Figure 2: GFW State Assessment Pipeline (`gpu_unlock_gfw_assess` evaluation flow)*

Sources: `kernel/gpu_unlock/gfw_eval.c` [kernel/gpu_unlock/gfw_eval.c:10-25](), `kernel/gpu_unlock/gfw_eval.h` [kernel/gpu_unlock/gfw_eval.h:31-36]()

### PCI Command Restoration (`gpu_unlock_command_restore`)
`gpu_unlock_command_restore()` merges live PCI command register states with original configuration memory and bus-master bit settings (`kernel/gpu_unlock/gfw_eval.c` [kernel/gpu_unlock/gfw_eval.c:27-32](), `kernel/gpu_unlock/gfw_eval.h` [kernel/gpu_unlock/gfw_eval.h:41-43]()):
- Masks `GU_PCI_COMMAND_MEMORY` (`0x2u`) and `GU_PCI_COMMAND_MASTER` (`0x4u`) (`kernel/gpu_unlock/gfw_eval.h` [kernel/gpu_unlock/gfw_eval.h:26-27]()).
- Preserves all other command bits from the live register while restoring the saved memory and master access bits (`kernel/gpu_unlock/gfw_eval.c` [kernel/gpu_unlock/gfw_eval.c:27-32]()).

Sources: `kernel/gpu_unlock/gfw_eval.c` [kernel/gpu_unlock/gfw_eval.c:27-32](), `kernel/gpu_unlock/gfw_eval.h` [kernel/gpu_unlock/gfw_eval.h:25-43]()

### PMCSR D0 State Check (`gpu_unlock_pmcsr_d0`)
`gpu_unlock_pmcsr_d0()` evaluates whether the Power Management Control Status Register (PMCSR) reports that the device is in the D0 power state (`kernel/gpu_unlock/gfw_eval.c` [kernel/gpu_unlock/gfw_eval.c:34-37](), `kernel/gpu_unlock/gfw_eval.h` [kernel/gpu_unlock/gfw_eval.h:45-46]()):
- Masks PMCSR with `GU_PCI_PM_CTRL_STATE_MASK` (`0x3u`) and compares against `GU_PCI_PM_STATE_D0` (`0x0u`) (`kernel/gpu_unlock/gfw_eval.h` [kernel/gpu_unlock/gfw_eval.h:28-29]()).

Sources: `kernel/gpu_unlock/gfw_eval.c` [kernel/gpu_unlock/gfw_eval.c:34-37](), `kernel/gpu_unlock/gfw_eval.h` [kernel/gpu_unlock/gfw_eval.h:28-46]()

---


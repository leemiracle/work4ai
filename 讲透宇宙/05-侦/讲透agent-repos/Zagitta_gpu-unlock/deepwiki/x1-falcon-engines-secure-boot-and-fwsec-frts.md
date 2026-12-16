<!-- source: DeepWiki mcp.deepwiki.com · repo Zagitta/gpu-unlock · extra page Falcon Engines, Secure Boot and FWSEC/FRTS · fetched 2026-11-19 -->

# Falcon Engines, Secure Boot and FWSEC/FRTS

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [kernel/gpu_unlock/device.h](kernel/gpu_unlock/device.h)
- [kernel/gpu_unlock/falcon.c](kernel/gpu_unlock/falcon.c)
- [kernel/gpu_unlock/falcon.h](kernel/gpu_unlock/falcon.h)
- [kernel/gpu_unlock/unlock_610.c](kernel/gpu_unlock/unlock_610.c)

</details>



## Purpose and Scope

This page details the low-level interaction with NVIDIA Falcon microcontrollers (specifically GSP and SEC2), the handling of Secure Boot handshakes, the extraction of FWSEC-FRTS (Firmware Security and Framebuffer Region Table Secure) parameters from board ROM, Write-Protected Region (WPR2) carveout configurations, and the V67 signature patching mechanism. These operations constitute the core cryptographic and microcontroller provisioning steps performed before the stock NVIDIA graphics driver binds to supported hardware.

Sources: `[kernel/gpu_unlock/unlock_610.c:1-36]()`, `[kernel/gpu_unlock/falcon.c:1-20]()`, `[kernel/gpu_unlock/falcon.h:1-16]()`

---

## GSP and SEC2 Falcon Interaction

The NVIDIA GA102/GA104 architectures utilize internal Falcon RISC processors to manage secure initialization, power transitions, and system processor handoffs. The unlock transaction engine targets the SEC2 Falcon engine through `struct gu_falcon_io` wrappers that map generic read/write transports to board MMIO regions `[kernel/gpu_unlock/unlock_610.c:178-193]()`, `[kernel/gpu_unlock/falcon.h:10-15]()`.

```mermaid
graph TD
  subgraph "NaturalLanguageSpace"
    HW[""Hardware Falcon MMIO Registers""]
  end
  subgraph "CodeEntitySpace"
    IO[""struct gu_falcon_io""] -->|Invokes| TR[""transport_read / transport_write""]
    TR -->|Accesses BAR| BR[""read_bar / write_bar""]
    BR -->|Operates Within| WORK[""struct unlock_transaction_work""]
  end
  HW --> IO
```
Sources: `[kernel/gpu_unlock/unlock_610.c:178-193]()`, `[kernel/gpu_unlock/falcon.h:10-15]()`

---

## Falcon Reset, DMA, and Handshake Helpers

Falcon engines require precise sequencing of reset lines, instruction/data memory (IMEM/DMEM) DMA transfers, and execution handshakes to load untrusted or semi-trusted microcode securely. 

The transaction engine interacts with memory via DMA allocation routines such as `diag_dma_alloc()`, which wraps `dma_alloc_coherent()` to ensure proper device-visible memory alignment for Falcon DMA engines `[kernel/gpu_unlock/unlock_610.c:138-146]()`. 

Key operational primitives implemented in `falcon.c` include:
- `gu_falcon_poll()`: Polls a Falcon register until a target bitmask matches expected states within a bounded budget `[kernel/gpu_unlock/falcon.c:26-59]()`.
- `gu_falcon_engine_reset()`: Asserts and deasserts the engine reset signal while verifying hardware configuration states and scrubbing completion `[kernel/gpu_unlock/falcon.c:61-128]()`.
- `gu_falcon_reset()`: Handles full Falcon pre-reset waits, RISC-V BCR control checks, and chip ID registration `[kernel/gpu_unlock/falcon.c:130-164]()`.
- `gu_falcon_dma()`: Validates DMA parameters (`falcon_dma_valid()`) and submits block transfer commands across 49-bit physical addresses `[kernel/gpu_unlock/falcon.c:166-186]()`.

Sources: `[kernel/gpu_unlock/falcon.c:26-186]()`, `[kernel/gpu_unlock/falcon.h:52-65]()`

---

## FWSEC-FRTS Extraction and WPR Configuration

The V67 unlock sequence requires extracting firmware security descriptors and establishing the Write-Protected Region (WPR2) bounds in the framebuffer.

```mermaid
graph TD
  subgraph "Data Preparation Space"
    ROM["Board ROM / VBIOS PROM"] -->|Extracts FWSEC/FRTS| PARSE["gpu_unlock_boot_desc_parse()"]
    PARSE -->|Decodes Manifest| DESC["struct gpu_unlock_boot_desc"]
    DESC -->|Combines Layout| WPR["gpu_unlock_wpr_meta_pack()"]
  end

  subgraph "Memory Target Space"
    WPR -->|Packs Metadata (256B)| META["Meta Buffer (dma/cpu)"]
    META -->|Configures Bounds| WPR_REG["WPR Registers / Radix Tree"]
  end
```
The function `gpu_unlock_boot_desc_parse()` validates the version-5 production boot descriptor from wire format data, ensuring code offset, data offset, manifest offset, and image size constraints are satisfied `[kernel/gpu_unlock/prep_610.c:161-190]()`. 

The WPR metadata structure is packed via `gpu_unlock_wpr_meta_pack()`, which verifies layout boundaries (`nonwpr_start`, `wpr_start`, `heap_offset`, `gsp_offset`, `boot_offset`) and enforces signature size and DMA alignment constraints `[kernel/gpu_unlock/prep_610.c:207-223]()`.

Sources: `[kernel/gpu_unlock/prep_610.c:161-223]()`, `[kernel/gpu_unlock/prep_610.h:58-71]()`

---

## V67 Signature Swap and Booter Patching

To bypass stock verification checks and inject the V67 unlock payload, the module patches the Booter image with hardware-specific signature blobs corresponding to the board's fuse version.

1. **Fuse Version Decoding**: `gpu_unlock_fuse_version()` translates raw SEC2 fuse register values into an indexed security version by computing the least significant bit set `[kernel/gpu_unlock/prep_610.c:14-26]()`.
2. **Booter Patching**: `gpu_unlock_booter_patch()` checks application counts, signature bounds, and header patch locations (`hdr->patch_loc`), then copies the correct signature block into the Booter image buffer `[kernel/gpu_unlock/prep_610.c:28-54]()`.
3. **ELF Section Extraction**: `gpu_unlock_elf_section()` parses ELF headers and section headers within firmware binaries to locate specific payload sections required during the transaction pipeline `[kernel/gpu_unlock/prep_610.c:71-123]()`.

Sources: `[kernel/gpu_unlock/prep_610.c:14-123]()`, `[kernel/gpu_unlock/prep_610.h:28-43]()`

---

## Generic Falcon Loader vs HS Booter Launch

The codebase supports multiple firmware launch mechanisms depending on the engine state and security requirements. These are defined via specific image structures and dispatched through dedicated helper functions in `falcon.h` and implemented across the module.

```mermaid
graph TD
  subgraph "NaturalLanguageSpace"
    LaunchDispatcher[""Microcode Launch Dispatcher""]
  end
  subgraph "CodeEntitySpace"
    HSImg[""struct gu_falcon_hs_image""] -->|Passed To| HS[""gu_falcon_hs()""]
    DirImg[""struct gu_falcon_direct_image""] -->|Passed To| DIR[""gu_falcon_direct()""]
    LdImg[""struct gu_falcon_loader_image""] -->|Passed To| LDR[""gu_falcon_loader()""]
    HS --> Ev[""struct gu_falcon_evidence""]
    DIR --> Ev
    LDR --> Ev
  end
  LaunchDispatcher --> HSImg
```

- **HS Booter Launch (`gu_falcon_hs`)**: Provisions secure boot images containing signed code, data spans, mailbox values, and OS stubs, verifying execution reaches a halted or waiting state tracked in `struct gu_falcon_evidence` `[kernel/gpu_unlock/falcon.h:27-38]()`, `[kernel/gpu_unlock/falcon.h:60-61]()`.
- **Direct Launch (`gu_falcon_direct`)**: Directly pushes pre-parsed instruction words and data offsets into Falcon memories for lower-level routines `[kernel/gpu_unlock/falcon.h:39-44]`, `[kernel/gpu_unlock/falcon.h:62-63]()`.
- **Generic Falcon Loader (`gu_falcon_loader`)**: Loads custom loader blobs into IMEM/DMEM via DMA addressing to bootstrap subsequent firmware stages `[kernel/gpu_unlock/falcon.h:45-50]`, `[kernel/gpu_unlock/falcon.h:64-65]()`.

Sources: `[kernel/gpu_unlock/falcon.h:27-66]()`, `[kernel/gpu_unlock/falcon.c:61-186]()`

---


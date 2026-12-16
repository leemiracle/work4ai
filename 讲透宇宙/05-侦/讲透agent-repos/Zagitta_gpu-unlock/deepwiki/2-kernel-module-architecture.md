<!-- source: DeepWiki mcp.deepwiki.com · repo Zagitta/gpu-unlock · page 2 Kernel Module Architecture · fetched 2026-11-19 -->

# Kernel Module Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [kernel/gpu_unlock/firmware_610.c](kernel/gpu_unlock/firmware_610.c)
- [kernel/gpu_unlock/main.c](kernel/gpu_unlock/main.c)
- [kernel/gpu_unlock/recipes.h](kernel/gpu_unlock/recipes.h)
- [kernel/gpu_unlock/registers.h](kernel/gpu_unlock/registers.h)
- [kernel/gpu_unlock/unlock_610.c](kernel/gpu_unlock/unlock_610.c)
- [kernel/gpu_unlock/unlock_610.h](kernel/gpu_unlock/unlock_610.h)

</details>



## Purpose and Scope

The `gpu-unlock` kernel module architecture provides a pre-driver execution pipeline that restores full-rate tensor throughput (FP16/BF16/TF32) on consumer GeForce RTX 20/30/40 cards (Turing, GA100, GA10x, AD10x architectures). Loaded prior to the stock `nvidia` kernel driver, the module intercepts uninitialized devices, performs secure boot and firmware interactions via Falcon engines, executes signed firmware injection, configures speed selectors, and issues a Function Level Reset (FLR) to leave the GPU in a pristine state ready for the proprietary driver.

As a parent page, this section provides a high-level overview of the kernel module components. For detailed technical specifications, see the respective child pages:
- [Module Entry, Targeting and Resume](#2.1)
- [Device Recipes and Register Tables](#2.2)
- [The Unlock Transaction Pipeline](#2.3)
- [Firmware Loading in the Module](#2.4)
- [Kernel Build Integration](#2.5)

---

## 2.1. Module Entry, Targeting and Resume

Module initialization and lifecycle management are orchestrated in `kernel/gpu_unlock/main.c`. The module exposes `targets` and `resume` parameters to control target card filtering and post-suspend re-unlocking [kernel/gpu_unlock/main.c:14-21](). During `gpu_unlock_init()`, supported devices are enumerated via `next_supported()` and scheduled into an exclusive asynchronous domain (`unlock_domain`) for concurrent processing before the proprietary driver binds [kernel/gpu_unlock/main.c:35-61]().

```mermaid
graph TD
    Title["Module Initialization Flow"]
    Init[gpu_unlock_init] --> CheckTargets{targets configured?}
    CheckTargets -->|No| Exit[Return 0]
    CheckTargets -->|Yes| Enum[next_supported loop]
    Enum --> Match{Matches targets?}
    Match -->|Yes| LoadShared[gpu_unlock_610_load_shared]
    LoadShared --> Async[async_schedule_domain unlock_domain]
    Async --> Worker[unlock_one]
    Worker --> Unlock[gpu_unlock_610_unlock]
    Unlock --> PmNotif[register_pm_notifier]
```
*Figure 2.1: Module entry, target enumeration, and asynchronous unlock dispatch.*

Additionally, a power management notifier (`gpu_unlock_pm_notify`) listens for `PM_POST_SUSPEND` events to re-apply the unlock sequence via `unlock_again` after resuming from suspend-to-RAM, which otherwise clears volatile hardware speed selectors [kernel/gpu_unlock/main.c:65-127]().

For details, see [Module Entry, Targeting and Resume](#2.1).

**Sources:**
- `kernel/gpu_unlock/main.c:1-217`
- `kernel/gpu_unlock/unlock_610.h:1-23`

---

## 2.2. Device Recipes and Register Tables

Device behaviors and register offsets are defined across `kernel/gpu_unlock/recipes.h`, `kernel/gpu_unlock/recipes.c`, and `kernel/gpu_unlock/registers.h`. The architecture models hardware using `gu_card` and `gu_family` structures that map PCI device IDs and `PMC_BOOT_0` chip IDs across Turing, GA100, GA10x, and AD10x generations [kernel/gpu_unlock/recipes.h:1-74]() [kernel/gpu_unlock/registers.h:1-100]().

```mermaid
graph TD
    Title["Device Recipe Model"]
    Card[gu_card lookup] --> Family[gu_family definition]
    Family --> WriteTables[Privileged and Host Write Tables]
    Family --> FirmwareDesc[Firmware Descriptors GU_FW]
    Family --> BooterMap[Signed SEC2 Booter Bindings]
    Family --> SpeedConfig[Feature PLM and SS0/SS1 Values]
```
*Figure 2.2: Relationship between device cards, families, write tables, and firmware assets.*

Recipes encapsulate family-specific privileged versus host write tables, feature Protection Level Mask (`PLM`) values, speed selector unlock targets (`SS0`/`SS1`), and firmware descriptor bindings [kernel/gpu_unlock/recipes.h:23-70]().

For details, see [Device Recipes and Register Tables](#2.2).

**Sources:**
- `kernel/gpu_unlock/recipes.h:1-74`
- `kernel/gpu_unlock/registers.h:1-100`

---

## 2.3. The Unlock Transaction Pipeline

The core transactional engine resides in `kernel/gpu_unlock/unlock_610.c`, managed by `gpu_unlock_610_unlock()` and governed by the `gu_lifecycle` state machine (`GU_ALLOCATED`, `GU_PUBLISHED`, `GU_ACTIVE`, `GU_STOCK`, `GU_QUIESCED`) [kernel/gpu_unlock/unlock_610.c:29-84](). The pipeline executes an ordered series of stages including asset claims, layout resolution, DMA/radix setup, GFW boot evaluation, FWSEC extraction, privileged and host writes, device reset, and unwind handling [kernel/gpu_unlock/unlock_610.c:33-84]().

```mermaid
graph TD
    Title["Unlock Transaction Pipeline Stages"]
    Start[gpu_unlock_610_unlock] --> Assets[Asset Claim]
    Assets --> Layout[Memory Layout & MMU Bounds]
    Layout --> DMA[Coherent Buffers & Radix Plan]
    DMA --> GFW[GFW Boot & CPUCTL Evaluation]
    GFW --> FWSEC[FWSEC-FRTS Extraction]
    FWSEC --> Payload[SEC2 Payload & Privileged Writes]
    Payload --> Speed[SS0/SS1 Speed Selectors]
    Speed --> Reset[Function Level Reset FLR]
    Reset --> Handoff[Driver Handoff Verification]
```
*Figure 2.3: Ordered stages of the unlock transaction engine.*

The pipeline relies on several supporting helper subsystems:
- **Falcon Engines & Secure Boot (`2.3.1`)**: GSP and SEC2 Falcon interaction, secure boot, FWSEC-FRTS extraction, and WPR2 carveouts via `kernel/gpu_unlock/falcon.c` [kernel/gpu_unlock/unlock_610.c:24]().
- **Memory Layout & DMA (`2.3.2`)**: Framebuffer size reads, VGA workspace bounds, MMU locking, coherent buffer allocations, and radix page table planning via `kernel/gpu_unlock/prep_610.c` [kernel/gpu_unlock/unlock_610.c:26]().
- **SEC2 Payloads & Privileged Writes (`2.3.3`)**: V67-style DMEM program construction, batching register tables into SEC2 launches via `kernel/gpu_unlock/payload.c` [kernel/gpu_unlock/recipes.h:4]().
- **VBIOS Parsing & GFW Evaluation (`2.3.4`)**: ROM PROM parsing and polling GFW boot status, PLM levels, and CPUCTL halts via `kernel/gpu_unlock/vbios_610.c` and `kernel/gpu_unlock/gfw_eval.c` [kernel/gpu_unlock/unlock_610.c:25]().
- **Speed Selectors & FLR (`2.3.5`)**: Writing `SS0`/`SS1` values, clearing simpledrm/aperture, triggering `pcie_flr`, and validating post-FLR BAR state [kernel/gpu_unlock/unlock_610.c:1-13]().

For details, see [The Unlock Transaction Pipeline](#2.3).

**Sources:**
- `kernel/gpu_unlock/unlock_610.c:1-105`
- `kernel/gpu_unlock/unlock_610.h:1-23`

---

## 2.4. Firmware Loading in the Module

Firmware management is handled by `kernel/gpu_unlock/firmware_610.c` and `kernel/gpu_unlock/firmware_610.h`. The module uses `request_firmware()` to load shared binary assets from `/lib/firmware/gpu-unlock/610.43.03/`, including GSP images, boot descriptors, signed SEC2 Booters, and generic Falcon loaders [kernel/gpu_unlock/firmware_610.c:21-198]() [kernel/gpu_unlock/recipes.h:6-21]().

Assets are cached in a shared structure (`gpu_unlock_610_shared`) to allow multiple cards of the same family to reuse allocations [kernel/gpu_unlock/firmware_610.c:125-141](). Booter headers are strictly validated against expected geometric profiles (`gu_booter_expect`) before execution [kernel/gpu_unlock/firmware_610.c:41-74]().

For details, see [Firmware Loading in the Module](#2.4).

**Sources:**
- `kernel/gpu_unlock/firmware_610.c:1-207`
- `kernel/gpu_unlock/recipes.h:1-22`

---

## 2.5. Kernel Build Integration

Out-of-tree module compilation is structured around a standard Kbuild and Makefile system, integrated with Dynamic Kernel Module Support (`dkms.conf`). The build infrastructure enforces module version synchronization against the repository's root `VERSION` file and incorporates strict `-Werror` build checks across target compiler matrices.

For details, see [Kernel Build Integration](#2.5).

**Sources:**
- `kernel/gpu_unlock/main.c:212-217`

---


<!-- source: DeepWiki mcp.deepwiki.com · repo dbalsom/martypc · extra page Memory Expansion Devices · fetched 2026-11-16 -->

# Memory Expansion Devices

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/binaries/martypc_desktop_wgpu/src/event_loop/egui_events.rs](crates/binaries/martypc_desktop_wgpu/src/event_loop/egui_events.rs)
- [crates/binaries/martypc_desktop_wgpu/src/event_loop/egui_update.rs](crates/binaries/martypc_desktop_wgpu/src/event_loop/egui_update.rs)
- [crates/binaries/martypc_eframe/src/event_loop/egui_update.rs](crates/binaries/martypc_eframe/src/event_loop/egui_update.rs)
- [crates/lib/frontend/marty_egui/src/lib.rs](crates/lib/frontend/marty_egui/src/lib.rs)
- [crates/lib/frontend/marty_egui/src/menu/debug.rs](crates/lib/frontend/marty_egui/src/menu/debug.rs)
- [crates/lib/frontend/marty_egui/src/state.rs](crates/lib/frontend/marty_egui/src/state.rs)
- [crates/lib/frontend/marty_egui/src/windows/ems_virtual_memory_viewer.rs](crates/lib/frontend/marty_egui/src/windows/ems_virtual_memory_viewer.rs)
- [crates/lib/frontend/marty_egui/src/windows/mod.rs](crates/lib/frontend/marty_egui/src/windows/mod.rs)
- [crates/lib/frontend/marty_egui/src/workspace.rs](crates/lib/frontend/marty_egui/src/workspace.rs)
- [crates/marty_core/src/devices/fantasy_ems.rs](crates/marty_core/src/devices/fantasy_ems.rs)

</details>



This page documents the Fantasy EMS 4.0 card emulated in MartyPC: its design rationale, physical memory layout, I/O register scheme, page address translation, and conventional backfill behavior. The device is implemented entirely within `marty_core`.

For information on how the associated debug windows are built and rendered, see [GUI Components and Debugger](#4.5). For how devices in general register I/O ports and MMIO ranges, see [Device Emulation Overview](#3.3).

---

## Design Overview

The Fantasy EMS card (`FantasyEmsCard`) is a **non-existent, fictional** EMS 4.0 expansion board. It does not correspond to any real hardware. Its I/O register scheme is loosely modeled on the VLSI SCAMP chipset's EMS register layout. The intent is to provide a simple, well-understood EMS 4.0 target that DOS memory managers (e.g., EMM386, QEMM) can use when conventional and expanded memory support is needed in emulation.

**Key characteristics:**

| Property | Value |
|---|---|
| Physical EMS pool size | 8 MB (`FANTASY_EMS_SIZE = 0x800000`) |
| EMS page frame size | 64 KB (`FANTASY_EMS_WINDOW_SIZE = 0x10000`) |
| Default page frame segment | `0xD000` (`FANTASY_DEFAULT_EMS_WINDOW_SEG`) |
| Total page registers | 52 (`FANTASY_PAGE_COUNT`) |
| Writable page registers | 36 (`FANTASY_WRITABLE_PAGE_COUNT`) |
| Page size | 16 KB (`1 << FANTASY_PAGE_SHIFT`, shift = 14) |
| Default I/O base | `0x260` (`FANTASY_DEFAULT_IO_BASE`) |
| I/O ports used | `0xE8`, `0xEA`, `0xEB` |

Sources: [crates/marty_core/src/devices/fantasy_ems.rs:56-87]()

---

## MMIO Memory Regions

The card registers three distinct MMIO regions via `get_mapping()`:

**Figure 1: MMIO regions registered by `FantasyEmsCard`**

```mermaid
graph TD
    CARD["FantasyEmsCard"]

    CARD --> EW["EMS Page Frame Window\n0xD0000–0xDFFFF (64 KB)\nwindow_addr = FANTASY_DEFAULT_EMS_WINDOW_SEG << 4"]
    CARD --> NPC["Non-Pageable Conventional\n0x00000–0x3FFFF (256 KB)\nnon_pageable_conventional_base_addr"]
    CARD --> PC["Pageable Conventional\n0x40000–0x9FFFF (384 KB)\npageable_conventional_base_addr"]

    EW --> EMSPOOL["EMS Physical Pool\nmem: Vec[u8] (8 MB)"]
    NPC --> EMSPOOL
    PC --> EMSPOOL
```

All three regions are backed by the same `mem` vector. Reads and writes translate the physical CPU address into an offset within `mem` using the page register array.

Sources: [crates/marty_core/src/devices/fantasy_ems.rs:630-661]()

---

## Page Register Array

The card maintains 52 `PageRegister` entries in the `pages` field. Each register holds a `page_addr` — the byte offset within `mem` to which a 16 KB physical address window is mapped.

```rust
struct PageRegister {
    page_addr: usize,       // byte offset into self.mem
    unmapped_default: u8    // reset value (page index)
}
```

**Page register index assignment:**

| Index range | Covers physical segment | Notes |
|---|---|---|
| 0–3 | `0xC000`–`0xCFFF` | EMS frame, window at `0xC000` |
| 4–7 | `0xD000`–`0xDFFF` | EMS frame, window at `0xD000` (default) |
| 8–11 | `0xE000`–`0xEFFF` | EMS frame, window at `0xE000` |
| 12–35 | `0x4000`–`0x9FFF` | Pageable conventional |
| 36–51 | `0x0000`–`0x3FFF` | Non-pageable conventional (read-only index) |

Only indices 0–35 (`FANTASY_WRITABLE_PAGE_COUNT`) are writable via I/O registers. Indices 36–51 are fixed identity mappings for conventional memory below 0x40000.

Sources: [crates/marty_core/src/devices/fantasy_ems.rs:90-124](), [crates/marty_core/src/devices/fantasy_ems.rs:143-152]()

---

## Address Translation

**Figure 2: Physical address → EMS memory offset translation (`mmio_read_u8` / `mmio_write_u8`)**

```mermaid
flowchart LR
    CPUADDR["CPU Physical Address\n(20-bit)"]
    PAGEMASK["Apply FANTASY_PAGE_MASK\n0xFC000\nbits 19:14"]
    PAGESHIFT[">> FANTASY_PAGE_SHIFT\n(14)"]
    LOOKUP["PAGE_LOOKUP_TABLE\nstatic table of 64 u8 entries"]
    PAGEREG["pages[page_index].page_addr\nbyte offset in mem"]
    BASEMASK["address & FANTASY_BASE_MASK\n0x03FFF\nbits 13:0 (offset within page)"]
    ADD["ems_addr =\npage_addr + offset"]
    MEM["self.mem[ems_addr]"]

    CPUADDR --> PAGEMASK --> PAGESHIFT --> LOOKUP --> PAGEREG --> ADD
    CPUADDR --> BASEMASK --> ADD
    ADD --> MEM
```

The translation is performed identically in `mmio_read_u8`, `mmio_peek_u8`, and `mmio_write_u8`:

```
page = PAGE_LOOKUP_TABLE[(address & FANTASY_PAGE_MASK) >> FANTASY_PAGE_SHIFT]
ems_addr = pages[page].page_addr + (address & FANTASY_BASE_MASK)
```

Sources: [crates/marty_core/src/devices/fantasy_ems.rs:579-622](), [crates/marty_core/src/devices/fantasy_ems.rs:73-108]()

---

## I/O Registers

The card implements the `IoDevice` trait and responds to three ports:

| Port | Constant | Direction | Description |
|---|---|---|---|
| `0xE8` | `FANTASY_PAGE_SELECT_REGISTER` | R/W | Selects the active page index (0–35). Bit 6 enables auto-increment. |
| `0xEA` | `FANTASY_PAGE_SET_REGISTER_LO` | R/W | Latches the low 8 bits of the target EMS page number. |
| `0xEB` | `FANTASY_PAGE_SET_REGISTER_HI` | W | Combines with latched lo byte, commits mapping. Writing `0xFFFF` resets to default. |

### Auto-increment

If bit 6 (`FANTASY_AUTOINCREMENT_PAGE_FLAG = 0x40`) is set in the value written to `0xE8`, `page_index_auto_increment_on` is set to `true`. After each write to `0xEB`, `current_page_index` increments automatically (wrapping at `FANTASY_WRITABLE_PAGE_COUNT = 36`). This allows a driver to rapidly map a contiguous sequence of EMS pages.

**Figure 3: I/O write sequence to map an EMS page**

```mermaid
sequenceDiagram
    participant Driver
    participant Port0xE8 as "IoDevice::write_u8 (0xE8)"
    participant Port0xEA as "IoDevice::write_u8 (0xEA)"
    participant Port0xEB as "IoDevice::write_u8 (0xEB)"
    participant PageReg as "pages[N].page_addr"

    Driver->>Port0xE8: Write page_index N (bit6=autoincrement)
    Port0xE8->>Port0xE8: current_page_index = N\npage_index_auto_increment_on = (data & 0x40) != 0
    Driver->>Port0xEA: Write lo_byte of EMS page number
    Port0xEA->>Port0xEA: current_page_set_register_lo_value = lo_byte
    Driver->>Port0xEB: Write hi_byte of EMS page number
    Port0xEB->>Port0xEB: combined = (hi << 8) | lo
    alt combined == 0xFFFF
        Port0xEB->>PageReg: page_reg_unmap(N) - restore unmapped_default
    else
        Port0xEB->>PageReg: page_reg_write(N, combined)\npage_addr = combined << 14
    end
    alt auto_increment on
        Port0xEB->>Port0xEB: current_page_index += 1 (wrap at 36)
    end
```

Sources: [crates/marty_core/src/devices/fantasy_ems.rs:500-571](), [crates/marty_core/src/devices/fantasy_ems.rs:394-402]()

### Read Behavior

Reading port `0xE8` returns `current_page_index`. Reading `0xEA` returns the low byte of the currently selected page's `page_addr`. Reading `0xEB` returns the high byte. This allows software to query the current mapping state.

Sources: [crates/marty_core/src/devices/fantasy_ems.rs:501-517]()

---

## Conventional Backfill

Beyond the EMS page frame, the card also maps conventional memory regions. This allows the card to supply RAM for address ranges that would otherwise fall into a memory hole on IBM PC hardware.

- **Non-pageable conventional** (`0x00000`–`0x3FFFF`): Backed by page registers 36–51, which have fixed identity mappings. These cannot be reassigned by software.
- **Pageable conventional** (`0x40000`–`0x9FFFF`): Backed by page registers 12–35. These are writable and can be remapped like EMS pages.

The `non_pageable_conventional_base_addr` field controls where the non-pageable region starts. It can be passed via `FantasyEmsCard::new(window_seg, base_addr)`.

Sources: [crates/marty_core/src/devices/fantasy_ems.rs:386-392](), [crates/marty_core/src/devices/fantasy_ems.rs:630-661]()

---

## Reset Behavior

Two reset methods are provided:

| Method | Clears `mem` | Resets page registers | Resets control state |
|---|---|---|---|
| `reset()` | No (commented out) | Yes → `unmapped_default` | Yes |
| `reset_warm()` | No | Yes → `unmapped_default` | Yes |

Both methods restore all writable page registers to their `unmapped_default` identity mappings and clear `current_page_index`, `current_page_set_register_lo_value`, and `page_index_auto_increment_on`. The EMS physical memory contents are preserved across resets to reflect real-world warm-boot behavior.

Sources: [crates/marty_core/src/devices/fantasy_ems.rs:466-495]()

---

## Struct and Trait Relationships

**Figure 4: `FantasyEmsCard` struct and trait implementations**

```mermaid
classDiagram
    class FantasyEmsCard {
        +window_addr: usize
        +non_pageable_conventional_base_addr: usize
        +pageable_conventional_base_addr: usize
        +pages: [PageRegister; 52]
        +mem: Vec~u8~
        +page_index_auto_increment_on: bool
        +current_page_set_register_lo_value: u8
        +current_page_index: u8
        +new(window_seg, base_addr) Self
        +page_reg_write(port_num, data)
        +page_reg_unmap(port_num)
        +get_ems_debug_state() EMSDebugState
        +peek_virtual_u8(address) u8
        +get_mem_blob() Vec~u8~
        +eval_virtual_address(expr) Option~CpuAddress~
        +reset()
        +reset_warm()
    }

    class PageRegister {
        +page_addr: usize
        +unmapped_default: u8
    }

    class IoDevice {
        <<trait>>
        +read_u8(port, delta) u8
        +write_u8(port, data, bus, delta, analyzer)
        +port_list() Vec
    }

    class MemoryMappedDevice {
        <<trait>>
        +mmio_read_u8(address, cycles, cpumem) (u8, u32)
        +mmio_write_u8(address, byte, cycles, cpumem) u32
        +mmio_peek_u8(address, cpumem) u8
        +get_mapping() Vec~MemRangeDescriptor~
    }

    class EMSDebugState {
        +current_page_index_state: u8
        +current_page_set_register_lo_value_state: u8
        +page_index_auto_increment_on_state: bool
        +page_register_state: Vec~(u8, u16, usize)~
    }

    FantasyEmsCard "1" *-- "52" PageRegister
    FantasyEmsCard ..|> IoDevice
    FantasyEmsCard ..|> MemoryMappedDevice
    FantasyEmsCard ..> EMSDebugState : produces
```

Sources: [crates/marty_core/src/devices/fantasy_ems.rs:127-152](), [crates/marty_core/src/devices/fantasy_ems.rs:500-665]()

---

## Debug and Inspection Tools

Two egui debug windows expose EMS state at runtime:

### `FantasyEMSStatsViewerControl`

Displays the current page register table. The frontend calls `get_ems_debug_state()` to obtain an `EMSDebugState` snapshot, then passes it to `fantasy_ems_stats_viewer.update_state(&ems_state)`. Available under **Debug → Memory → EMS Stats Viewer**.

### `EMSVirtualMemoryViewerControl`

A scrollable hex dump viewer that reads directly from the EMS physical memory pool. The frontend calls `eval_virtual_address()` on the card to resolve a hex address string (6 hex digits), then fetches the region via `bus().dump_virtual_flat_tokens_ex()`. Available under **Debug → Memory → EMS Virtual Memory Viewer**.

The `get_mem_blob()` method returns a full copy of the EMS physical pool as a `Vec<u8>`, for use by diagnostic tooling.

Sources: [crates/marty_core/src/devices/fantasy_ems.rs:405-463](), [crates/lib/frontend/marty_egui/src/windows/ems_virtual_memory_viewer.rs:42-171](), [crates/binaries/martypc_eframe/src/event_loop/egui_update.rs:172-198](), [crates/binaries/martypc_eframe/src/event_loop/egui_update.rs:247-255]()

---


<!-- source: DeepWiki mcp.deepwiki.com · repo infinition/capybara · extra page SPI Flash Model · fetched 2026-11-16 -->

# SPI Flash Model

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/partie_probe.rs](examples/partie_probe.rs)
- [examples/temps_probe.rs](examples/temps_probe.rs)
- [src/emulator/mmu/flash.rs](src/emulator/mmu/flash.rs)
- [src/hw_bridge/flash_map.rs](src/hw_bridge/flash_map.rs)
- [src/hw_bridge/mod.rs](src/hw_bridge/mod.rs)
- [src/hw_bridge/uart_terminal.rs](src/hw_bridge/uart_terminal.rs)

</details>



The SPI Flash Model provides a 16 MB (128 Mbit) non-volatile memory emulation layer for the Sonix SNC73410 microcontroller powering Tamagotchi Paradise devices. It handles memory-mapped reads and writes, dirty page tracking for high-performance snapshotting, section inspection (`flash_map`), and reference-state restoration.

Sources: `src/emulator/mmu/flash.rs:1-102`[], `src/hw_bridge/flash_map.rs:1-156`[]

---

## 1. Flash Layout and Section Mapping (`FlashInspector`)

The 16 MB SPI flash storage is partitioned into well-defined operational regions ranging from boot descriptors and encrypted payload vectors to large asset containers and user save spaces. The `FlashInspector` struct (`[src/hw_bridge/flash_map.rs:16-25]()`) inspects raw binary dumps to identify these segments, parse headers, and detect device editions.

### Flash Memory Segments

| Section Name | Start Offset | End Offset | Size (Bytes) | Description / Role |
| :--- | :--- | :--- | :--- | :--- |
| **Firmware Header** | `0x000000` | `0x000FFF` | `0x1000` (4 KB) | Sonix SNC73410 boot descriptor & entry vectors [src/hw_bridge/flash_map.rs:36-43]() |
| **Encrypted PRAM** | `0x001000` | `0x010FFF` | `0x10000` (64 KB) | Protected RAM firmware payload (AES encrypted) [src/hw_bridge/flash_map.rs:44-51]() |
| **XIP Firmware** | `0x011000` | `0x10FFFF` | `0xFF000` (1020 KB) | ARM Cortex-M3 game code mapped at `0x60011000` [src/hw_bridge/flash_map.rs:52-59]() |
| **DPD Firmware** | `0x110000` | `0x110FFF` | `0x1000` (4 KB) | Deep Power Down low-power wake routines [src/hw_bridge/flash_map.rs:60-67]() |
| **ARC2 Assets** | `0x111000` | `0x8286C3` | `0x7176C4` (~7.1 MB) | ARC2 asset container: sprites, sounds, island maps [src/hw_bridge/flash_map.rs:68-75]() |
| **User Save Data** | `0xD49000` | `0xFFFFFF` | `0x2B7000` (~2.7 MB) | Paradise pet state & diary memory [src/hw_bridge/flash_map.rs:76-83]() |

The `FlashInspector::inspect_file` function (`[src/hw_bridge/flash_map.rs:98-155]`) scans the binary file, verifies the `SONIXDEV` magic header (`[src/hw_bridge/flash_map.rs:108]()`), evaluates checksum CRCs or filename patterns to auto-detect device editions (Jade Forest, Water, Earth, Land, Sky) (`[src/hw_bridge/flash_map.rs:118-131]()`), and parses the ARC2 container metadata at offset `0x111000` (`[src/hw_bridge/flash_map.rs:134-143]()`).

```mermaid
graph TD
    RawFile["Raw Binary File Path"] -->|inspect_file| Inspector[FlashInspector]
    Inspector --> CheckHeader["Verify 'SONIXDEV' Magic Header"]
    CheckHeader --> DetectEdition["Evaluate CRC / Filename for Edition"]
    Inspector --> ScanSections["Map 6 Standard Flash Sections"]
    ScanSections --> InspectARC2["Parse ARC2 Header at 0x111000"]
    
    subclass CodeSpace
        Inspector
        FlashInspector
        inspect_file
    end
```
*Figure 1: Natural Language Space to Code Entity Space mapping for `FlashInspector` file processing.*

Sources: `src/hw_bridge/flash_map.rs:1-156`[]

---

## 2. The `SpiFlash` Core Model

The runtime state of the SPI flash is encapsulated by the `SpiFlash` struct (`[src/emulator/mmu/flash.rs:1-16]()`). It maintains the primary data buffer (`data`), a baseline reference image (`reference`), a collection of modified 4 KB sectors (`pages_salies`), and a revision counter (`revision`).

```rust
pub struct SpiFlash {
    pub data: Vec<u8>,
    pub size: usize,
    pub reference: Vec<u8>,
    pub pages_salies: std::collections::BTreeSet<usize>,
    pub revision: u64,
}
```

### Core Memory Operations

*   **Initialization**: `SpiFlash::new(size)` allocates a `Vec<u8>` initialized to `0xFF` of the specified size (defaulting to 16 MB) (`[src/emulator/mmu/flash.rs:25-33]()`).
*   **Binary Loading**: `load_binary(offset, bytes)` copies firmware binaries into the flash array at the designated offset boundaries (`[src/emulator/mmu/flash.rs:35-41]()`).
*   **Aligned Reads**: `read_u8`, `read_u16`, and `read_u32` provide safe data extraction from arbitrary offsets, returning `0xFF` for out-of-bound reads (`[src/emulator/mmu/flash.rs:43-63]()`).

Sources: `src/emulator/mmu/flash.rs:1-64`[]

---

## 3. Dirty Page Tracking and Revisions

To optimize performance during execution and state snapshots, `SpiFlash` tracks modifications at a 4 KB page granularity rather than diffing or serializing the entire 16 MB block.

When a byte write occurs via `write_u8(offset, val)` (`[src/emulator/mmu/flash.rs:65-75]()`):
1. The model checks if the target byte differs from the current value (`[src/emulator/mmu/flash.rs:67]()`). If changed, the `revision` counter is wrapped-incremented (`[src/emulator/mmu/flash.rs:68]()`).
2. The data byte is updated (`[src/emulator/mmu/flash.rs:70]()`).
3. The affected 4 KB page index (`offset / PAGE_FLASH`) is inserted into the `pages_salies` `BTreeSet` (`[src/emulator/mmu/flash.rs:73]()`).

```mermaid
sequenceDiagram
    participant CPU as "ARMv7-M CPU / Bus"
    participant Flash as "SpiFlash"
    participant Pages as "pages_salies (BTreeSet)"

    CPU->>Flash: write_u8(offset, val)
    Flash->>Flash: Check if data[offset] != val
    alt Value Changed
        Flash->>Flash: revision = revision.wrapping_add(1)
        Flash->>Flash: data[offset] = val
        Flash->>Pages: insert(offset / 0x1000)
    end
```
*Fixture 2: Write interception and dirty page tracking data flow.*

Sources: `src/emulator/mmu/flash.rs:65-75`[]

---

## 4. Reference State and Snapshot Interoperability

To support save states (`Instantane`) and quick recovery points without heavy memory duplication, `SpiFlash` utilizes a reference baseline pattern.

*   **`figer_reference()`**: Clones the active `data` buffer into `reference` and clears all entries in `pages_salies` (`[src/emulator/mmu/flash.rs:96-100]()`).
*   **`revenir_a_la_reference()`**: Restores the flash memory to its initial boot/reference state by iterating exclusively over the tracked `pages_salies` set and copying back the original bytes from `reference` (`[src/emulator/mmu/flash.rs:81-94]()`). This avoids touching unmodified regions (such as 7+ MB of ARC2 assets), ensuring lightning-fast rollbacks.

Sources: `src/emulator/mmu/flash.rs:81-100`[]

---


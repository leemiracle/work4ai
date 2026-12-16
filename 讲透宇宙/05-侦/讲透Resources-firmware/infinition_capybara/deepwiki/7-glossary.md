<!-- source: DeepWiki mcp.deepwiki.com · repo infinition/capybara · page 7 Glossary · fetched 2026-11-16 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/rejeu_liaison.rs](examples/rejeu_liaison.rs)
- [src/app.rs](src/app.rs)
- [src/emulator/mmu/mod.rs](src/emulator/mmu/mod.rs)
- [src/emulator/peripherals/uart.rs](src/emulator/peripherals/uart.rs)
- [src/emulator/sauvegarde.rs](src/emulator/sauvegarde.rs)
- [src/gui/fond.rs](src/gui/fond.rs)
- [src/ui/console_panel.rs](src/ui/console_panel.rs)
- [src/ui/lcd_panel.rs](src/ui/lcd_panel.rs)

</details>



## Purpose and Scope

This page provides comprehensive technical definitions for the domain-specific French nomenclature and low-level hardware jargon used throughout the Capybara codebase. Because the project models a Japanese Tamagotchi Paradise firmware running on a Sonix SNC73410 microcontroller, the developers chose natural French terminology for user-facing structures, UI panels, persistence layers, and debugging concepts, while retaining precise technical terminology for ARMv7-M core mechanics and SoC peripherals. Each entry includes direct code pointers, architectural context, and behavioral explanations.

Sources: [`src/app.rs:1-150`](), [`src/emulator/mmu/mod.rs:1-146`](), [`src/emulator/sauvegarde.rs:1-55`]()

---

## 1. UI, Appearance, and State Concepts (French Nomenclature)

### Habillage
* **Definition**: Represents the physical skinning layer of the virtual console shell (`src/gui/fond.rs`). Bandai provides printed paper inserts for physical Tamagotchi Pix and Paradise devices; Capybara emulates this via custom wallpaper images, cutting masks, shell colors, and window framing [src/gui/fond.rs:1-19]().
* **Implementation**: Managed by the `Habillage` struct, which stores cropping/zoom parameters (`Cadrage`), file paths for custom papers, masks, shell backgrounds, and bezel styling [src/gui/fond.rs:23-180]().
* **Code Pointer**: [`src/gui/fond.rs:50-180]()

Sources: [`src/gui/fond.rs:1-180]()

### Coque
* **Definition**: The physical shell or body of the Tamagotchi device. 
* **Implementation**: Rendered geometrically using egg-shaped contour algorithms (`contour_oeuf`) that emulate the narrow top and wide base of the Paradise/Pix housing, coupled with window cutting silhouettes [src/ui/lcd_panel.rs:62-147]().
* **Code Pointer**: [`src/ui/lcd_panel.rs:62-147]()

Sources: [`src/ui/lcd_panel.rs:62-147]()

### Molette
* **Definition**: The touch scroll wheel located on the right side of the device housing.
* **Implementation**: Tracked via `Commandes` and `Enfonces` structures in the LCD panel, translating mouse drag deltas or scroll wheel events into hardware input rotation ticks (`molette_tournee`) [src/ui/lcd_panel.rs:24-58]().
* **Code Pointer**: [`src/ui/lcd_panel.rs:24-58]()

Sources: [`src/ui/lcd_panel.rs:24-58]()

### Onglet
* **Definition**: A sidebar tab in the inspection interface (`src/app.rs`).
* **Implementation**: Defined as the `Onglet` enum, separating functional areas into `Console`, `Uart`, `Sauvegardes`, `Inspection`, `Personnalisation`, and `Aide` [src/app.rs:134-150]().
* **Code Pointer**: [`src/app.rs:134-150]()

Sources: [`src/app.rs:134-150]()

### Partie & Sauvegarde
* **Definition**: 
  * `Partie`: A logical save slot on disk representing a distinct game session.
  * `Sauvegarde`: Persistent save state representing the guest flash memory pages written by the game (e.g., character age, stats, inventory) along with RTC clock state and system registers (`SN_SYS0`), ensuring that a stored Tamagotchi ages correctly even when the emulator is closed [src/emulator/sauvegarde.rs:1-55]().
* **Implementation**: Managed via the `Sauvegarde` struct, serializing dirty flash pages (`pages_salies`) into `.tamasave` files [src/emulator/sauvegarde.rs:40-106]().
* **Code Pointer**: [`src/emulator/sauvegarde.rs:1-55]()

Sources: [`src/emulator/sauvegarde.rs:1-55]()

### Instantané & Historique
* **Definition**: 
  * `Instantané`: A complete machine snapshot (`Instantane`) capturing the entire CPU core state, registers, memory busses, and peripheral states for debugging and rollback.
  * `Historique`: A rollback ring buffer maintaining recent snapshots for instant time-travel debugging.
* **Code Pointer**: [`src/emulator/etat.rs:1-50`]() (implied by module structure)

Sources: [`src/emulator/sauvegarde.rs:1-7`](), [`src/emulator/etat.rs:1-50`]()

### Reprises
* **Definition**: Recovery points or journals used during data transfer and session restoration.
* **Code Pointer**: [`src/app.rs:134-150]()

Sources: [`src/app.rs:134-150]()

### Édition
* **Definition**: The specific firmware variant/edition loaded into the emulator (different firmware editions have distinct asset layouts and flash memory mappings).
* **Code Pointer**: [`src/emulator/sauvegarde.rs:13-16`]()

Sources: [`src/emulator/sauvegarde.rs:13-16`]()

---

## Conceptual Mapping Diagram (Natural Language to Code Entities)

```mermaid
graph TD
    A["Habillage (UI Skin)"] --> B["struct Habillage src/gui/fond.rs"]
    C["Coque (Device Shell)"] --> D["fn contour_oeuf src/ui/lcd_panel.rs"]
    E["Molette (Scroll Wheel)"] --> F["struct Commandes src/ui/lcd_panel.rs"]
    G["Onglet (Sidebar Tab)"] --> H["enum Onglet src/app.rs"]
    I["Sauvegarde (Persistent Save)"] --> J["struct Sauvegarde src/emulator/sauvegarde.rs"]
    K["Instantané (Full Snapshot)"] --> L["struct Instantane src/emulator/etat.rs"]

    subgraph "Natural Language Space"
        A
        C
        E
        G
        I
        K
    end

    subgraph "Code Entity Space"
        B
        D
        F
        H
        J
        L
    end
```
*Sources: [`src/app.rs:134-150](), [`src/gui/fond.rs:50-180](), [`src/ui/lcd_panel.rs:24-79](), [`src/emulator/sauvegarde.rs:40-55]()*

---

## 2. Emulation & Hardware Jargon

### Refus
* **Definition**: UART transmission rejection diagnostics. When external transfer tools or host scripts send data that the firmware rejects (resulting in NAK or CAN responses), the `UartController` sets `refus_emis` so the emulation core can snapshot the CPU registers and call stack right at the rejection site [src/emulator/peripherals/uart.rs:42-46]().
* **Code Pointer**: [`src/emulator/peripherals/uart.rs:42-46]()

Sources: [`src/emulator/peripherals/uart.rs:42-46]()

### PRAM
* **Definition**: Program RAM (`0x0000_0000` to `0x0000_FFFF`), a 64 KB internal RAM region where the boot ROM copies and decrypts user firmware code upon startup [src/emulator/mmu/mod.rs:17-19]().
* **Code Pointer**: [`src/emulator/mmu/mod.rs:17-19]()

Sources: [`src/emulator/mmu/mod.rs:17-19]()

### XIP
* **Definition**: eXecute-In-Place (`0x1000_0000` to `0x100F_FFFF`), an instruction cache window mapping external SPI flash memory so the CPU can execute code directly from flash without prior copying [src/emulator/mmu/mod.rs:23-25]().
* **Code Pointer**: [`src/emulator/mmu/mod.rs:23-25]()

Sources: [`src/emulator/mmu/mod.rs:23-25]()

### DLAB
* **Definition**: Divisor Latch Access Bit (bit 7 of the UART `LCR` register). When set, read/write accesses to offset `0x00` and `0x04` access the baud rate divisor latches (`DLL` and `DLM`) instead of the RX/TX FIFO and Interrupt Enable Register (`IER`) [src/emulator/peripherals/uart.rs:141-157]() [src/emulator/peripherals/uart.rs:172-189]().
* **Code Pointer**: [`src/emulator/peripherals/uart.rs:141-189]()

Sources: [`src/emulator/peripherals/uart.rs:141-189]()

### bit-band
* **Definition**: Cortex-M memory-mapped bit-banding feature. Maps individual bits in SRAM (`0x2000_0000`) or peripheral (`0x4000_0000`) memory to 32-bit words in alias regions (`0x2200_0000` and `0x4200_0000`), allowing atomic single-bit read/modify-free access [src/emulator/mmu/mod.rs:39-62]().
* **Implementation**: Handled by `bitband_target` in the MMU module [src/emulator/mmu/mod.rs:52-62]().
* **Code Pointer**: [`src/emulator/mmu/mod.rs:39-62]()

Sources: [`src/emulator/mmu/mod.rs:39-62]()

### TE
* **Definition**: Tearing Effect synchronization signal generated by the display controller to synchronize frame buffer updates with LCD panel refresh cycles.
* **Code Pointer**: [`src/emulator/mmu/mod.rs:1-146]() (peripheral routing context)

Sources: [`src/emulator/mmu/mod.rs:1-146]()

### PMU
* **Definition**: Power Management Unit (`0x4000_1000`), responsible for deep sleep modes, power gating, and wakeup triggers [src/emulator/mmu/mod.rs:67]() [src/emulator/mmu/mod.rs:117]().
* **Code Pointer**: [`src/emulator/mmu/mod.rs:67]()

Sources: [`src/emulator/mmu/mod.rs:67]()

### snsys
* **Definition**: System control zone (`0x4500_0000`), housing system registers, the core seconds counter, alarm configurations, and hardware fuses (`FEUSE`) [src/emulator/mmu/mod.rs:111]() [src/emulator/sauvegarde.rs:40-55]().
* **Code Pointer**: [`src/emulator/mmu/mod.rs:111]()

Sources: [`src/emulator/mmu/mod.rs:111](), [`src/emulator/sauvegarde.rs:40-55]()

---

## Hardware Jargon & Peripheral Mapping Diagram

```mermaid
graph TD
    A["PRAM (Program RAM)"] --> B["0x0000_0000 src/emulator/mmu/mod.rs"]
    C["XIP (Flash Cache)"] --> D["0x1000_0000 src/emulator/mmu/mod.rs"]
    E["bit-band (Alias Map)"] --> F["0x2200_0000 / 0x4200_0000 src/emulator/mmu/mod.rs"]
    G["PMU (Power Unit)"] --> H["0x4000_1000 src/emulator/mmu/mod.rs"]
    I["UART Controller"] --> J["0x4000_A000 / DLAB src/emulator/peripherals/uart.rs"]
    K["snsys (System / RTC)"] --> L["0x4500_0000 src/emulator/mmu/mod.rs"]

    subgraph "Hardware / Protocol Jargon"
        A
        C
        E
        G
        I
        K
    end

    subgraph "Code Entity Space"
        B
        D
        F
        H
        J
        L
    end
```
*Sources: [`src/emulator/mmu/mod.rs:17-112](), [`src/emulator/peripherals/uart.rs:13-189]()*
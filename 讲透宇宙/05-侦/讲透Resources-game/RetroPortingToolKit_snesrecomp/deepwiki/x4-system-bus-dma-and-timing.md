<!-- source: DeepWiki mcp.deepwiki.com · repo RetroPortingToolKit/snesrecomp · extra page System Bus, DMA and Timing · fetched 2026-11-16 -->

# System Bus, DMA and Timing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [README.md](README.md)
- [THIRD_PARTY_ATTRIBUTION.md](THIRD_PARTY_ATTRIBUTION.md)
- [runner/src/keybinds.c](runner/src/keybinds.c)
- [runner/src/keybinds.h](runner/src/keybinds.h)
- [runner/src/snes/cart.c](runner/src/snes/cart.c)
- [runner/src/snes/cart.h](runner/src/snes/cart.h)
- [runner/src/snes/dma.c](runner/src/snes/dma.c)
- [runner/src/snes/dma.h](runner/src/snes/dma.h)
- [runner/src/snes/joypad.c](runner/src/snes/joypad.c)
- [runner/src/snes/joypad.h](runner/src/snes/joypad.h)
- [runner/src/snes/sdd1.c](runner/src/snes/sdd1.c)
- [runner/src/snes/sdd1.h](runner/src/snes/sdd1.h)
- [runner/src/snes/snes.c](runner/src/snes/snes.c)
- [runner/src/snes/snes.h](runner/src/snes/snes.h)
- [runner/src/snes/snes_other.c](runner/src/snes/snes_other.c)
- [tests/dma/hdma_timing_test.c](tests/dma/hdma_timing_test.c)
- [tests/joypad/auto_joypad_test.c](tests/joypad/auto_joypad_test.c)
- [tests/joypad/keybinds_runner_layout_test.c](tests/joypad/keybinds_runner_layout_test.c)
- [tests/run_c_tests.sh](tests/run_c_tests.sh)

</details>



## Purpose and Scope

This page details the core hardware emulation modules responsible for memory routing, master timing, raster beam positioning, DMA/HDMA transfers, joypad auto-reading, and cartridge mapping within the `snesrecomp` C runtime (`runner/src/snes/`). These systems coordinate the interaction between the recompiled 65816 CPU code, peripheral hardware registers, and memory-mapped storage.

---

## 1. System Bus Architecture & Address Space (A/B Bus)

The SNES memory architecture is split into two primary buses:
- **A-Bus (CPU Bus):** A 24-bit address bus ($00:0000$ to $FF:FFFF$) used by the CPU for general instruction fetch, WRAM access, and cartridge ROM/SRAM mapping.
- **B-Bus (PPU/APU/Register Bus):** An 8-bit secondary bus dedicated to hardware control registers, mapped within banks $00\text{--}3F$ and $80\text{--}BF$ at addresses $2100\text{--}21FF$ (PPU), $4000\text{--}42FF$ (CPU support registers and controllers), and $4300\text{--}43FF$ (DMA control).

Bus routing and dispatch functions are implemented across `snes.c` and `cart.c`, exposing unified read/write primitives for the runner [runner/src/snes/snes.h:113-116]().

```mermaid
graph TD
    CPUCore["CPU Execution (Generated C / interp816)"] -->|24-bit A-Bus Access| BusRouter["snes_read() / snes_write()"]
    BusRouter -->|WRAM $7E-$7F| WRAM["Snes->ram (128KB)"]
    BusRouter -->|Cartridge Banks| CartMap["cart_read() / cart_write()"]
    BusRouter -->|B-Bus Regs $2100-$21FF| BBus["snes_readBBus() / snes_writeBBus()"]
    BBus -->|PPU Registers| PPUMod["ppu.c"]
    BBus -->|APU Ports| APUMod["apu.c"]
    BBus -->|DMA Registers| DMAMod["dma.c"]
```

Sources: [runner/src/snes/snes.h:113-116](), [runner/src/snes/snes.c:54-55]()

---

## 2. Master Clock and Beam Tracking (Timing & Raster Engine)

Timing is anchored to the SNES master clock and raster beam position. The runtime tracks horizontal position (`hPos`) and vertical position (`vPos`) inside the `Snes` struct [runner/src/snes/snes.h:43-44](). 

- **Scanline Metrics:** Each standard NTSC scanline spans $1364$ master clock cycles. A full frame consists of $262$ scanlines.
- **IRQs and Timers:** Raster interrupts are governed by horizontal and vertical timer comparators (`hTimer`, `vTimer`), evaluated by `snes_next_irq_master()` [runner/src/snes/snes.c:29-52]() to schedule precise CPU trip-points and avoid raster split drift.

```mermaid
graph TD
    MasterTick["snes_advance_master_cycles()"] --> UpdateBeam["Advance hPos and vPos"]
    UpdateBeam --> CheckIRQ["snes_next_irq_master()"]
    CheckIRQ -->|Match Found| AssertIRQ["Trigger Raster IRQ / NMI"]
    UpdateBeam --> CheckHDMA["dma_doHdma() / hPos == 1024"]
```

Sources: [runner/src/snes/snes.c:29-52](), [runner/src/snes/snes.h:40-54]()

---

## 3. DMA and HDMA Subsystem

Direct Memory Access (DMA) and Horizontal DMA (HDMA) are managed by `dma.c` and structured via `Dma` and `DmaChannel` descriptors [runner/src/snes/dma.h:19-39]().

### Channels and Data Flow
- Eight independent DMA channels support memory-to-register, register-to-memory, and fixed or incrementing address modes.
- **HDMA Operation:** HDMA initializes at the start of a frame (`dma_initHdma`) and performs scanline-synced table updates during H-Blank (`dma_doHdma`) [runner/src/snes/dma.h:84-85](). The helper `dma_primeHdmaFirstLine()` ensures initial register values are applied before the first visible scanline render [runner/src/snes/dma.h:92-93]().

```mermaid
graph TD
    HDMAInit["dma_initHdma() [Frame Start]"] --> PrimeFirst["dma_primeHdmaFirstLine()"]
    PrimeFirst --> ScanlineLoop["Scanline Rasterization"]
    ScanlineLoop --> HDMATransfer["dma_doHdma() [H-Blank / hPos=1024]"]
    HDMATransfer --> ReadTable["Fetch Table Address from DmaChannel"]
    ReadTable --> WriteBBus["Write B-Bus Target via snes_writeBBus()"]
```

Sources: [runner/src/snes/dma.h:19-94](), [runner/src/snes/dma.c:62-238]()

---

## 4. Joypad Auto-Read and Hardware Polling

Joypad state updating is managed through strobe handling, latched input registers, and automatic read timers (`autoJoyRead`, `autoJoyTimer`) [runner/src/snes/snes.h:98-101](). Controller states for standard gamepads or multitap extensions are sampled by the hardware during V-Blank and exposed to the CPU via memory-mapped registers ($4218\text{--}421F$).

Sources: [runner/src/snes/snes.h:98-101](), [runner/src/snes/snes.c:145-163]()

---

## 5. Cartridge Mapping Subsystem

Cartridge types, ROM banks, and battery-backed RAM configurations are resolved during ROM ingestion in `snes_other.c` and instantiated in `cart.c` [runner/src/snes/cart.c:71-113]() [runner/src/snes/snes_other.c:46-147]().

### Supported Mapping Modes
- **LoROM / FastROM:** Maps banks $00\text{--}7F/80\text{--}FF$ with ROM segments occupying the upper half ($8000\text{--}FFFF$) of banks.
- **HiROM / FastROM:** Maps banks linearly across the upper address space.
- **Coprocessor Mappings:** Detects specialized enhancement chips via header signatures (`coprocessor` and `chips` bytes), instantiating dedicated controller modules such as:
  - **Super FX (`CART_SUPERFX`):** [runner/src/snes/cart.c:95-97]()
  - **Cx4 (`CART_CX4`):** [runner/src/snes/cart.c:98-103]()
  - **DSP-1 / DSP-1B (`CART_DSP1`):** [runner/src/snes/cart.c:104-107]()
  - **SA-1 (`CART_SA1`):** [runner/src/snes/cart.c:110-112]()
  - **S-DD1 (`CART_SDD1`):** [runner/src/snes/cart.c:108-109]()

```mermaid
graph TD
    LoadROM["snes_loadRom()"] --> ReadHdr["readHeader() [snes_other.c]"]
    ReadHdr --> DetectType["Evaluate Coprocessor & Speed Flags"]
    DetectType -->|LoROM / HiROM| StandardCart["cart_load() [CART_LOROM / CART_HIROM]"]
    DetectType -->|Super FX / SA-1 / Cx4 / DSP-1| CoprocCart["cart_load() [Instantiates Coprocessor Core]"]
    StandardCart --> InitMem["Allocate ROM and SRAM Buffers"]
    CoprocCart --> InitMem
```

Sources: [runner/src/snes/cart.c:71-126](), [runner/src/snes/snes_other.c:46-147]()

---


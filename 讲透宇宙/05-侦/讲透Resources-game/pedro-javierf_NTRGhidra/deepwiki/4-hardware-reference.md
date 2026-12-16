<!-- source: DeepWiki mcp.deepwiki.com · repo pedro-javierf/NTRGhidra · page 4 Hardware Reference · fetched 2026-11-16 -->

# Hardware Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/main/java/ntrghidra/NDSLabelList.java](src/main/java/ntrghidra/NDSLabelList.java)
- [src/main/java/ntrghidra/NDSMemRegionList.java](src/main/java/ntrghidra/NDSMemRegionList.java)

</details>



This section provides comprehensive reference documentation for Nintendo DS hardware architecture, including memory maps, I/O registers, and processor-specific peripheral definitions. The hardware reference information is used by NTRGhidra to create accurate memory layouts and apply meaningful labels during ROM analysis.

For information about how these definitions are applied during ROM loading, see [Loader System](#3.1). For DSi-specific hardware extensions, see [DSi Enhancements](#4.3).

## Purpose and Scope

The Nintendo DS hardware reference defines the physical address space, memory-mapped I/O registers, and peripheral configurations for both ARM9 and ARM7 processors. This information is critical for reverse engineering NDS ROMs because:

- **Memory regions** define the layout, size, and access permissions of different address ranges
- **Hardware labels** identify specific I/O registers and their functions
- **Processor-specific mappings** account for the dual-processor architecture where each CPU has different memory visibility

NTRGhidra encodes this hardware knowledge in dedicated classes that provide singleton instances of label and memory region lists. These definitions are based on the authoritative GBATEK documentation (https://problemkaputt.de/gbatek.htm).

**Sources**: [src/main/java/ntrghidra/NDSLabelList.java:1-11](), [src/main/java/ntrghidra/NDSMemRegionList.java:1-10]()

## Dual-Processor Architecture

The Nintendo DS employs a heterogeneous dual-processor architecture with distinct responsibilities:

| Processor | Primary Role | Memory Access | Clock Speed |
|-----------|-------------|---------------|-------------|
| **ARM9** | Game logic, 3D graphics, display engines | Main memory, VRAM, shared WRAM | 66.67 MHz |
| **ARM7** | Audio, touchscreen, wireless, peripherals | ARM7 WRAM, shared WRAM, wireless regions | 33.51 MHz |

Each processor has its own memory map, I/O register space, and peripheral access. The loader must know which processor is being analyzed to apply the correct hardware definitions.

```mermaid
graph TB
    subgraph "ARM9 Processor"
        ARM9CPU["ARM9 CPU<br/>66.67 MHz"]
        ARM9Mem["Main Memory<br/>4MB"]
        ARM9IO["I/O Ports<br/>0x04000000"]
        ARM9VRAM["VRAM<br/>656KB"]
        ARM9Display["Display Engines A/B<br/>3D Engine"]
    end
    
    subgraph "ARM7 Processor"
        ARM7CPU["ARM7 CPU<br/>33.51 MHz"]
        ARM7WRAM["ARM7 WRAM<br/>64KB"]
        ARM7IO["I/O Ports<br/>0x04000000"]
        ARM7Sound["Sound System<br/>16 Channels"]
        ARM7Wireless["Wireless<br/>802.11b"]
        ARM7Touch["Touchscreen/RTC"]
    end
    
    subgraph "Shared Resources"
        SharedWRAM["Shared WRAM<br/>32KB"]
        IPCFifo["IPC FIFO"]
        Gamecard["Gamecard Bus"]
    end
    
    ARM9CPU --> ARM9Mem
    ARM9CPU --> ARM9IO
    ARM9CPU --> ARM9VRAM
    ARM9CPU --> ARM9Display
    ARM9CPU --> SharedWRAM
    ARM9CPU --> IPCFifo
    
    ARM7CPU --> ARM7WRAM
    ARM7CPU --> ARM7IO
    ARM7CPU --> ARM7Sound
    ARM7CPU --> ARM7Wireless
    ARM7CPU --> ARM7Touch
    ARM7CPU --> SharedWRAM
    ARM7CPU --> IPCFifo
    
    ARM9CPU --> Gamecard
    ARM7CPU --> Gamecard
```

**Sources**: [src/main/java/ntrghidra/NDSMemRegionList.java:51-70]()

## Hardware Definition System

NTRGhidra organizes hardware definitions into four singleton classes that provide label and region lists for NDS and DSi platforms:

```mermaid
classDiagram
    class NDSLabelList {
        -List~NDSLabel~ _ARM9labels
        -List~NDSLabel~ _ARM7labels
        +getInstance() NDSLabelList
        +getARM9Labels() List~NDSLabel~
        +getARM7Labels() List~NDSLabel~
    }
    
    class NDSLabel {
        -String name
        -int addr
        +name() String
        +addr() int
    }
    
    class NDSMemRegionList {
        -List~NDSMemRegion~ _ARM9regions
        -List~NDSMemRegion~ _ARM7regions
        +getInstance() NDSMemRegionList
        +getARM9Regions() List~NDSMemRegion~
        +getARM7Regions() List~NDSMemRegion~
    }
    
    class NDSMemRegion {
        -String name
        -int addr
        -long size
        -boolean read
        -boolean write
        -boolean execute
        +name() String
        +addr() int
        +size() long
        +read() boolean
        +write() boolean
        +execute() boolean
    }
    
    class DSILabelList {
        +getInstance() DSILabelList
        +getARM9Labels() List~NDSLabel~
        +getARM7Labels() List~NDSLabel~
    }
    
    class DSIMemRegionList {
        +getInstance() DSIMemRegionList
        +getARM9Regions() List~NDSMemRegion~
        +getARM7Regions() List~NDSMemRegion~
    }
    
    NDSLabelList "1" *-- "many" NDSLabel
    NDSMemRegionList "1" *-- "many" NDSMemRegion
    DSILabelList --|> NDSLabelList : extends
    DSIMemRegionList --|> NDSMemRegionList : extends
```

Each class implements the singleton pattern to ensure only one instance exists and uses separate lists for ARM9 and ARM7 definitions. The `NDSLabel` and `NDSMemRegion` inner classes represent individual hardware elements.

**Sources**: [src/main/java/ntrghidra/NDSLabelList.java:18-32](), [src/main/java/ntrghidra/NDSMemRegionList.java:17-41](), [src/main/java/ntrghidra/NDSLabelList.java:213-229](), [src/main/java/ntrghidra/NDSMemRegionList.java:73-89]()

## Memory Map Overview

The Nintendo DS memory space is organized into distinct regions with different purposes and access characteristics. This high-level view shows the major memory areas for each processor:

### ARM9 Memory Map

```mermaid
graph TD
    subgraph "ARM9 Address Space"
        MainMem["0x02000000-0x023FFFFF<br/>Main Memory (4MB)<br/>RWX"]
        SharedWRAM["0x03000000-0x03007FFF<br/>Shared WRAM (32KB)<br/>RW-"]
        IO["0x04000000-0x04FFFFFF<br/>I/O Ports (16MB)<br/>RW-"]
        Pal["0x05000000-0x05FFFFFF<br/>Palettes (16MB)<br/>RW-"]
        VRAM_BG_A["0x06000000-0x061FFFFF<br/>VRAM Engine A BG (2MB)<br/>RW-"]
        VRAM_BG_B["0x06200000-0x063FFFFF<br/>VRAM Engine B BG (2MB)<br/>RW-"]
        VRAM_OBJ_A["0x06400000-0x065FFFFF<br/>VRAM Engine A OBJ (2MB)<br/>RW-"]
        VRAM_OBJ_B["0x06600000-0x067FFFFF<br/>VRAM Engine B OBJ (2MB)<br/>RW-"]
        VRAM_LCDC["0x06800000-0x069FFFFF<br/>VRAM LCDC (2MB)<br/>RW-"]
    end
```

### ARM7 Memory Map

```mermaid
graph TD
    subgraph "ARM7 Address Space"
        SharedWRAM7["0x03000000-0x03007FFF<br/>Shared WRAM (32KB)<br/>RW-"]
        ARM7WRAM["0x03800000-0x0380FFFF<br/>ARM7 WRAM (64KB)<br/>RW-"]
        IO7["0x04000000-0x047FFFFF<br/>I/O Ports (8MB)<br/>RW-"]
        WiFi0["0x04800000-0x04807FFF<br/>Wireless WS0 (8KB RAM)<br/>RW-"]
        WiFi1["0x04808000-0x04A07FFF<br/>Wireless WS1 (I/O)<br/>RW-"]
        VRAM7["0x06000000-0x0603FFFF<br/>VRAM as ARM7 RAM (256KB)<br/>RW-"]
        GBA_ROM["0x08000000-0x09FFFFFF<br/>GBA Slot ROM (32MB)<br/>RW-"]
        GBA_RAM["0x0A000000-0x0A00FFFF<br/>GBA Slot RAM (64KB)<br/>RW-"]
    end
```

Note that both processors share the same address for Shared WRAM (0x03000000) but have completely different mappings for other regions. The I/O port space at 0x04000000 exists on both processors but contains different registers.

**Sources**: [src/main/java/ntrghidra/NDSMemRegionList.java:51-70]()

## I/O Register Categories

Hardware labels are organized by functional area. Both ARM9 and ARM7 have distinct register sets for their respective peripherals:

### ARM9 Register Groups

| Category | Address Range | Examples |
|----------|---------------|----------|
| **Display Engine A** | 0x04000000-0x0400006F | `REG_A_DISPCNT`, `REG_VCOUNT`, `REG_DISP3DCNT` |
| **DMA/Timers/Keypad** | 0x040000B0-0x04000132 | `DMA_CHANNEL_0_to_3`, `TIMERS`, `REG_KEYINPUT` |
| **IPC/ROM** | 0x04000180-0x040001BA | `REG_IPCSYNC`, `REG_IPCFIFOCNT`, Gamecard encryption |
| **Memory/IRQ Control** | 0x04000204-0x04000249 | `REG_EXMEMCNT`, `REG_IME`, `VRAMCNT_A-I`, `WRAMCNT` |
| **Math Coprocessor** | 0x04000280-0x040002B8 | `REG_DIVCNT`, `REG_DIV_NUMER`, `REG_SQRTCNT` |
| **3D Engine** | 0x04000320-... | `3d_Engine` |
| **Display Engine B** | 0x04001000-0x04001006 | `REG_B_DISPCNT`, `REG_B_MASTER_BRIGHT` |
| **Debug Registers** | 0x04FFF000, 0x04FFFA00 | Ensata/NoSgba emulator registers |

### ARM7 Register Groups

| Category | Address Range | Examples |
|----------|---------------|----------|
| **DMA/Timers** | 0x040000B0-0x04000132 | `DMA_Channels_0_to_3`, `Timers_0_to_3` |
| **Debug/Input** | 0x04000120-0x04000138 | `Debug_SIODATA32`, `REG_keyinput`, `RTC_Realtime_Clock_Bus` |
| **IPC/ROM** | 0x04000180-0x040001C2 | `REG_IPCSYNC`, `IPCFIFOSEND`, `SPI_bus_Control` |
| **Memory/IRQ Control** | 0x04000204-0x04000308 | `REG_EXMEMSTAT`, `REG_IME`, `REG_BIOSPROT` |
| **Sound System** | 0x04000400-0x0400051C | `Sound_Channels_0_to_15`, `REG_SOUNDCNT` |
| **Wireless** | 0x04800000-0x04808000 | `Wifi_WS0_Region`, `Wifi_WS1_Region` |

**Sources**: [src/main/java/ntrghidra/NDSLabelList.java:43-128](), [src/main/java/ntrghidra/NDSLabelList.java:135-209]()

## Integration with Loader

The loader applies hardware definitions during program creation:

```mermaid
sequenceDiagram
    participant Loader as NTRGhidraLoader
    participant MemAPI as Ghidra Memory API
    participant LabelAPI as Ghidra Symbol API
    participant Labels as NDSLabelList
    participant Regions as NDSMemRegionList
    
    Loader->>Regions: getInstance()
    Regions-->>Loader: NDSMemRegionList instance
    
    alt Loading ARM9
        Loader->>Regions: getARM9Regions()
        Regions-->>Loader: List of ARM9 memory regions
    else Loading ARM7
        Loader->>Regions: getARM7Regions()
        Regions-->>Loader: List of ARM7 memory regions
    end
    
    loop For each memory region
        Loader->>MemAPI: createUninitializedBlock(name, addr, size, permissions)
        MemAPI-->>Loader: Memory block created
    end
    
    Loader->>Labels: getInstance()
    Labels-->>Loader: NDSLabelList instance
    
    alt Loading ARM9
        Loader->>Labels: getARM9Labels()
        Labels-->>Loader: List of ARM9 labels
    else Loading ARM7
        Loader->>Labels: getARM7Labels()
        Labels-->>Loader: List of ARM7 labels
    end
    
    loop For each label
        Loader->>LabelAPI: createLabel(addr, name, namespace)
        LabelAPI-->>Loader: Symbol created
    end
```

This process creates a Ghidra program with accurate memory blocks representing hardware regions and meaningful labels at I/O register addresses, enabling effective reverse engineering.

**Sources**: [src/main/java/ntrghidra/NDSLabelList.java:213-229](), [src/main/java/ntrghidra/NDSMemRegionList.java:73-89]()

## Hardcoded Exception Vectors

Both processors use hardcoded RAM addresses for interrupt handling and debugging:

### ARM9 Exception Addresses

| Address | Purpose |
|---------|---------|
| 0x027FFD9C | Debug stacktop and debug vector |
| 0x027FFFFE | Main memory control register |

### ARM7 Exception Addresses

| Address | Purpose |
|---------|---------|
| 0x0380FFC0 | DSi7 IRQ IF2 check bits (DSi only) |
| 0x0380FFDC | Debug stacktop and debug vector |
| 0x0380FFF8 | IRQ IF check bits |
| 0x0380FFFC | IRQ handler address |

These addresses are critical for understanding interrupt handling and are automatically labeled by the loader.

**Sources**: [src/main/java/ntrghidra/NDSLabelList.java:120-127](), [src/main/java/ntrghidra/NDSLabelList.java:205-209]()

## Reference Organization

The hardware reference is divided into the following sub-sections:

- **[Memory Regions](#4.1)** - Detailed documentation of all memory regions for ARM9 and ARM7, including addresses, sizes, and access permissions
- **[Hardware Registers and Labels](#4.2)** - Complete listing of I/O register addresses organized by functional area
- **[DSi Enhancements](#4.3)** - DSi-specific extensions to the base NDS hardware (currently documented in code but planned for future implementation)

Each sub-section provides tables and detailed descriptions of individual hardware elements based on the GBATEK specification.

**Sources**: [src/main/java/ntrghidra/NDSLabelList.java:40](), [src/main/java/ntrghidra/NDSLabelList.java:110](), [src/main/java/ntrghidra/NDSLabelList.java:190]()

---


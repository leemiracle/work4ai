<!-- source: DeepWiki mcp.deepwiki.com · repo bochs-emu/Bochs · extra page Advanced Graphics (Cirrus and Voodoo) · fetched 2026-11-19 -->

# Advanced Graphics (Cirrus and Voodoo)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [bochs/iodev/display/banshee.cc](bochs/iodev/display/banshee.cc)
- [bochs/iodev/display/svga_cirrus.cc](bochs/iodev/display/svga_cirrus.cc)
- [bochs/iodev/display/svga_cirrus.h](bochs/iodev/display/svga_cirrus.h)
- [bochs/iodev/display/vga.cc](bochs/iodev/display/vga.cc)
- [bochs/iodev/display/vga.h](bochs/iodev/display/vga.h)
- [bochs/iodev/display/vgacore.cc](bochs/iodev/display/vgacore.cc)
- [bochs/iodev/display/vgacore.h](bochs/iodev/display/vgacore.h)
- [bochs/iodev/display/voodoo.cc](bochs/iodev/display/voodoo.cc)
- [bochs/iodev/display/voodoo.h](bochs/iodev/display/voodoo.h)
- [bochs/iodev/display/voodoo_data.h](bochs/iodev/display/voodoo_data.h)
- [bochs/iodev/display/voodoo_func.h](bochs/iodev/display/voodoo_func.h)
- [bochs/iodev/display/voodoo_main.h](bochs/iodev/display/voodoo_main.h)
- [bochs/iodev/display/voodoo_types.h](bochs/iodev/display/voodoo_types.h)

</details>



This document covers the advanced graphics capabilities in Bochs, specifically the Cirrus Logic and 3dfx Voodoo graphics adapters. These extensions provide enhanced graphics capabilities beyond the standard VGA implementation. For information about the standard VGA implementation, see [VGA Emulation](#4.2.1).

## Overview

Bochs supports two advanced graphics adapters:

1. **Cirrus Logic** - Emulates the CL-GD5430 (ISA) or CL-GD5446 (PCI) SVGA chips
2. **3dfx Voodoo** - Emulates several Voodoo models:
   - Voodoo 1 (SST-1)
   - Voodoo 2 (SST-2)
   - Voodoo Banshee
   - Voodoo 3

Both adapters extend the standard VGA capabilities with higher resolutions, color depths, and additional features like hardware acceleration for 2D (Cirrus) or 3D (Voodoo) operations.

Sources: [bochs/iodev/display/svga_cirrus.cc:1-36](), [bochs/iodev/display/voodoo.cc:1-60]()

## Architecture

```mermaid
graph TD
    subgraph "Core VGA System"
        VGACORE["bx_vgacore_c<br>(Base VGA Class)"]
    end

    subgraph "Advanced Graphics Extensions"
        CIRRUS["bx_svga_cirrus_c<br>(Cirrus Logic)"]
        VOODOO_BASE["bx_voodoo_base_c<br>(Voodoo Base)"]
        VOODOO_12["bx_voodoo_1_2_c<br>(Voodoo 1/2)"]
        BANSHEE["bx_banshee_c<br>(Voodoo Banshee/3)"]
        VOODOO_VGA["bx_voodoo_vga_c<br>(Voodoo VGA)"]
    end

    VGACORE --> CIRRUS
    VGACORE --> VOODOO_VGA
    VOODOO_BASE --> VOODOO_12
    VOODOO_BASE --> BANSHEE

    subgraph "Hardware Interfaces"
        PCI["PCI Bus Interface"]
        ISA["ISA Bus Interface"]
        MMIO["Memory-Mapped I/O"]
        LFB["Linear Framebuffer"]
    end

    CIRRUS --> PCI
    CIRRUS --> ISA
    CIRRUS --> MMIO
    VOODOO_12 --> PCI
    BANSHEE --> PCI
    BANSHEE --> MMIO
    BANSHEE --> LFB
    
    subgraph "Rendering Features"
        BLT["2D BitBLT<br>Operations"]
        TEXTURE["Texture Mapping"]
        TRIANGLE["Triangle Rendering"]
        HWCURSOR["Hardware Cursor"]
    end

    CIRRUS --> BLT
    CIRRUS --> HWCURSOR
    VOODOO_12 --> TEXTURE
    VOODOO_12 --> TRIANGLE
    BANSHEE --> BLT
    BANSHEE --> TEXTURE
    BANSHEE --> TRIANGLE
    BANSHEE --> HWCURSOR
```

Sources: [bochs/iodev/display/vgacore.h:83-196](), [bochs/iodev/display/svga_cirrus.h:60-170](), [bochs/iodev/display/voodoo.h:58-141]()

## Cirrus Logic Graphics

The Cirrus Logic graphics adapter emulates either the CL-GD5430 (ISA) or CL-GD5446 (PCI) SVGA chips, providing enhanced 2D graphics capabilities.

### Features

- Resolutions up to 1600x1200
- Color depths: 8, 15, 16, 24, and 32 bits per pixel
- Hardware cursor
- BitBLT (Bit Block Transfer) hardware acceleration
- Memory sizes: 2MB (ISA) or 4MB (PCI)

### Architecture

```mermaid
graph TD
    subgraph "Cirrus Logic Core"
        CIRRUS_CORE["bx_svga_cirrus_c"]
        SEQUENCER["Sequencer Registers<br>(0x3C4-0x3C5)"]
        CRTC["CRTC Registers<br>(0x3D4-0x3D5)"]
        CONTROL["Graphics Controller<br>(0x3CE-0x3CF)"]
        HIDDEN_DAC["Hidden DAC Registers"]
    end

    subgraph "Hardware Acceleration"
        BITBLT["BitBLT Engine"]
        BLT_SRC["Source Data"]
        BLT_DST["Destination"]
        BLT_PAT["Pattern"]
        BLT_MMIO["Memory-Mapped I/O<br>Registers"]
    end

    CIRRUS_CORE --> SEQUENCER
    CIRRUS_CORE --> CRTC
    CIRRUS_CORE --> CONTROL
    CIRRUS_CORE --> HIDDEN_DAC
    CIRRUS_CORE --> BITBLT

    BITBLT --> BLT_SRC
    BITBLT --> BLT_DST
    BITBLT --> BLT_PAT
    BITBLT --> BLT_MMIO

    subgraph "Memory Management"
        VRAM["Video RAM<br>(2MB/4MB)"]
        BANK["Bank Switching"]
        LFB["Linear Framebuffer"]
    end

    CIRRUS_CORE --> VRAM
    CIRRUS_CORE --> BANK
    CIRRUS_CORE --> LFB
```

Sources: [bochs/iodev/display/svga_cirrus.cc:232-356](), [bochs/iodev/display/svga_cirrus.h:60-170]()

### BitBLT Operations

The Cirrus Logic adapter supports hardware-accelerated BitBLT (Bit Block Transfer) operations, which are used for fast copying, filling, and manipulating rectangular areas of graphics memory.

| Operation Type | Description | Control Register Bits |
|----------------|-------------|----------------------|
| Screen-to-Screen | Copy from one area of video memory to another | `CIRRUS_BLTMODE_MEMSYSDEST` = 0, `CIRRUS_BLTMODE_MEMSYSSRC` = 0 |
| CPU-to-Screen | Copy from system memory to video memory | `CIRRUS_BLTMODE_MEMSYSSRC` = 1 |
| Screen-to-CPU | Copy from video memory to system memory | `CIRRUS_BLTMODE_MEMSYSDEST` = 1 |
| Color Expansion | Expand monochrome data to color | `CIRRUS_BLTMODE_COLOREXPAND` = 1 |
| Pattern Fill | Fill using 8x8 pattern | `CIRRUS_BLTMODE_PATTERNCOPY` = 1 |
| Transparent Compare | Skip pixels matching transparent color | `CIRRUS_BLTMODE_TRANSPARENTCOMP` = 1 |
| Solid Fill | Fill with solid color | `CIRRUS_BLTMODEEXT_SOLIDFILL` = 1 |

Sources: [bochs/iodev/display/svga_cirrus.cc:102-148](), [bochs/iodev/display/svga_cirrus.cc:1000-1200]()

### Register Map

The Cirrus Logic adapter uses the standard VGA register set with extensions:

| Register Range | Access Port | Description |
|----------------|-------------|-------------|
| 0x00-0x18 | 0x3C4/0x3C5 | Standard VGA Sequencer |
| 0x19-0x1F | 0x3C4/0x3C5 | Cirrus Extensions (Memory Configuration, etc.) |
| 0x00-0x18 | 0x3D4/0x3D5 | Standard VGA CRTC |
| 0x19-0x27 | 0x3D4/0x3D5 | Cirrus Extensions (Extended Display, etc.) |
| 0x00-0x08 | 0x3CE/0x3CF | Standard VGA Graphics Controller |
| 0x09-0x39 | 0x3CE/0x3CF | Cirrus Extensions (BitBLT, etc.) |

Key BitBLT registers:

| Register | Address | Description |
|----------|---------|-------------|
| BLT Mode | 0x30 (GR) | BitBLT mode control |
| BLT Status | 0x31 (GR) | BitBLT status and start trigger |
| BLT ROP | 0x32 (GR) | Raster operation (ROP) code |
| BLT Mode Extension | 0x33 (GR) | Additional BitBLT mode flags |
| BLT Transparent Color | 0x34/0x35 (GR) | Color key for transparent operations |
| BLT Background Color | 0x00-0x03 (MMIO) | Background color for color expansion |
| BLT Foreground Color | 0x04-0x07 (MMIO) | Foreground color for color expansion |

Sources: [bochs/iodev/display/svga_cirrus.cc:70-148](), [bochs/iodev/display/svga_cirrus.cc:150-165]()

## 3dfx Voodoo Graphics

The Voodoo graphics adapter emulates several models from the 3dfx Voodoo family, providing 3D acceleration capabilities.

### Supported Models

| Model | Class | Features | Memory |
|-------|-------|----------|--------|
| Voodoo 1 (SST-1) | `bx_voodoo_1_2_c` | Basic 3D acceleration | 4MB (2MB texture, 2MB framebuffer) |
| Voodoo 2 (SST-2) | `bx_voodoo_1_2_c` | Enhanced 3D, dual TMU | 8MB (4MB texture, 4MB framebuffer) |
| Voodoo Banshee | `bx_banshee_c` | Integrated 2D/3D | 16MB shared |
| Voodoo 3 | `bx_banshee_c` | Enhanced 2D/3D | 16MB shared |

Sources: [bochs/iodev/display/voodoo.cc:93-174](), [bochs/iodev/display/voodoo_main.h:44-58]()

### Architecture

```mermaid
graph TD
    subgraph "Voodoo Core Components"
        FBI["FBI (Framebuffer Interface)"]
        TMU0["TMU0 (Texture Mapping Unit)"]
        TMU1["TMU1 (Texture Mapping Unit)<br>(Voodoo 2 only)"]
        PCI_INTERFACE["PCI Interface"]
        FIFO["Command FIFO"]
        REGISTERS["Register Set"]
    end

    subgraph "Banshee/Voodoo3 Additional Components"
        VGA["Integrated VGA Core<br>(bx_voodoo_vga_c)"]
        D2D["2D Graphics Engine"]
        VIDEO["Video Overlay"]
    end

    subgraph "Memory Subsystems"
        FB_MEM["Framebuffer Memory"]
        TEX_MEM["Texture Memory"]
        LFB["Linear Framebuffer"]
        CMDFIFO["Command FIFO Memory<br>(Voodoo 2+)"]
    end

    FBI --> FB_MEM
    FBI --> LFB
    TMU0 --> TEX_MEM
    TMU1 --> TEX_MEM
    FIFO --> FBI
    PCI_INTERFACE --> REGISTERS
    REGISTERS --> FBI
    REGISTERS --> TMU0
    REGISTERS --> TMU1
    
    VGA --> FBI
    D2D --> FBI
    VIDEO --> FBI
    CMDFIFO --> FIFO
```

Sources: [bochs/iodev/display/voodoo.h:58-141](), [bochs/iodev/display/voodoo_data.h:121-262]()

### 3D Rendering Pipeline

The Voodoo 3D rendering pipeline processes triangles through several stages:

```mermaid
flowchart TD
    CMD["Command Processing<br>(Register Writes/FIFO)"]
    SETUP["Triangle Setup<br>(Compute Gradients)"]
    RASTER["Rasterization<br>(Convert to Fragments)"]
    
    subgraph "Per-Fragment Operations"
        TEX0["TMU0 Texturing"]
        TEX1["TMU1 Texturing<br>(Voodoo 2 only)"]
        COLOR["Color Combine"]
        FOG["Fog Processing"]
        ALPHA["Alpha Blending"]
        DEPTH["Depth (Z) Test"]
        MASK["Color/Depth Masking"]
    end
    
    FB["Framebuffer Write"]
    
    CMD --> SETUP
    SETUP --> RASTER
    RASTER --> TEX1
    TEX1 --> TEX0
    TEX0 --> COLOR
    COLOR --> FOG
    FOG --> ALPHA
    ALPHA --> DEPTH
    DEPTH --> MASK
    MASK --> FB
```

Sources: [bochs/iodev/display/voodoo_func.h:83-226](), [bochs/iodev/display/voodoo_data.h:121-262]()

### Banshee/Voodoo3 2D Acceleration

The Banshee and Voodoo3 models include a 2D graphics engine similar to the Cirrus Logic BitBLT engine:

| Operation | Description |
|-----------|-------------|
| Screen-to-Screen BLT | Copy between areas of video memory |
| Host-to-Screen BLT | Copy from system memory to video memory |
| Pattern Fill | Fill using pattern |
| Solid Fill | Fill with solid color |
| Line Drawing | Draw lines with various styles |
| Polygon Fill | Fill polygons |
| Color Expansion | Expand monochrome to color |
| Transparent BLT | Copy with transparency |

Sources: [bochs/iodev/display/banshee.cc:167-185](), [bochs/iodev/display/banshee.cc:1000-1200]()

### Hardware Cursor

Both the Voodoo Banshee/3 and Cirrus Logic adapters support hardware cursors:

| Feature | Cirrus Logic | Voodoo Banshee/3 |
|---------|--------------|------------------|
| Size | 64x64 | 32x32 or 64x64 |
| Color Modes | Monochrome | 2-color or ARGB |
| Positioning | X/Y registers | X/Y registers |
| Visibility | Enable/disable | Enable/disable |
| Hot Spot | Fixed | Programmable |

Sources: [bochs/iodev/display/banshee.cc:382-544](), [bochs/iodev/display/svga_cirrus.cc:88-91]()

## Register Interfaces

### Cirrus Logic Registers

The Cirrus Logic adapter uses the standard VGA register interface with extensions:

```mermaid
graph LR
    subgraph "I/O Port Access"
        SEQ_IDX["Sequencer Index<br>0x3C4"]
        SEQ_DATA["Sequencer Data<br>0x3C5"]
        GRC_IDX["Graphics Controller Index<br>0x3CE"]
        GRC_DATA["Graphics Controller Data<br>0x3CF"]
        CRTC_IDX["CRTC Index<br>0x3D4"]
        CRTC_DATA["CRTC Data<br>0x3D5"]
    end

    subgraph "Memory-Mapped Access"
        VGA_MMIO["VGA MMIO<br>0xB8000-0xB8FFF"]
        BLT_MMIO["BitBLT MMIO<br>0xB8000-0xB8FFF"]
    end

    subgraph "Memory Access"
        VGA_MEM["VGA Memory Window<br>0xA0000-0xAFFFF"]
        LFB["Linear Framebuffer<br>(PCI BAR0)"]
    end

    SEQ_IDX --> SEQ_DATA
    GRC_IDX --> GRC_DATA
    CRTC_IDX --> CRTC_DATA
```

Sources: [bochs/iodev/display/svga_cirrus.cc:107-165](), [bochs/iodev/display/svga_cirrus.cc:209-237]()

### Voodoo Registers

The Voodoo adapters use a different register interface:

```mermaid
graph TD
    subgraph "Voodoo 1/2 Interface"
        MEM_MAP["Memory-Mapped Registers<br>0xFC000000-0xFCFFFFFF"]
        LFB1["Linear Framebuffer<br>0xE0000000-0xE1FFFFFF"]
        TEX_MEM["Texture Memory<br>0xE4000000-0xE5FFFFFF"]
    end

    subgraph "Banshee/Voodoo3 Interface"
        IO_REG["I/O Registers<br>0x03D0-0x03DF"]
        MEM_REG["Memory-Mapped Registers<br>(PCI BAR0 + 0x800000)"]
        LFB2["Linear Framebuffer<br>(PCI BAR0)"]
        MMIO["2D/3D MMIO<br>(PCI BAR1)"]
    end
```

Key register groups for Voodoo:

| Address Range | Description |
|---------------|-------------|
| 0x000-0x03F | Triangle Setup |
| 0x040-0x07F | Triangle Gradients |
| 0x080-0x0FF | Triangle Drawing |
| 0x100-0x13F | Rendering Configuration |
| 0x140-0x17F | Stipple and Color Patterns |
| 0x1C0-0x1CF | FIFO Management |
| 0x200-0x23F | Video Timing (Voodoo 1/2) |
| 0x200-0x23F | 2D Registers (Banshee/3) |

Sources: [bochs/iodev/display/voodoo_data.h:121-262](), [bochs/iodev/display/voodoo.cc:93-174]()

## Implementation Details

### Cirrus Logic Implementation

The Cirrus Logic implementation is contained in the `bx_svga_cirrus_c` class, which extends the base `bx_vgacore_c` class. Key components include:

1. **Register Emulation**: Implements the extended Cirrus Logic registers
2. **BitBLT Engine**: Hardware-accelerated 2D operations
3. **Memory Management**: Bank switching and linear framebuffer access
4. **Hardware Cursor**: Cursor overlay on the display

The BitBLT engine supports various operations including screen-to-screen copies, pattern fills, color expansion, and transparent operations.

Sources: [bochs/iodev/display/svga_cirrus.cc:232-356](), [bochs/iodev/display/svga_cirrus.cc:1000-1200]()

### Voodoo Implementation

The Voodoo implementation is more complex, with several classes:

1. **bx_voodoo_base_c**: Base class for all Voodoo models
2. **bx_voodoo_1_2_c**: Implements Voodoo 1 and Voodoo 2
3. **bx_banshee_c**: Implements Voodoo Banshee and Voodoo 3
4. **bx_voodoo_vga_c**: VGA component for Banshee/Voodoo 3

The implementation includes:

1. **3D Rendering Pipeline**: Triangle setup, rasterization, texturing, etc.
2. **FIFO Management**: Command and data FIFO handling
3. **2D Acceleration**: For Banshee/Voodoo 3
4. **Memory Management**: Framebuffer, texture memory, and LFB

Sources: [bochs/iodev/display/voodoo.cc:93-174](), [bochs/iodev/display/banshee.cc:135-210]()

### Threading Model

The Voodoo implementation uses a separate thread for processing the command FIFO:

```mermaid
sequenceDiagram
    participant Main as "Main Thread"
    participant FIFO as "FIFO Thread"
    participant Render as "Rendering"
    
    Main->>FIFO: Start FIFO Thread
    activate FIFO
    
    loop FIFO Processing
        Main->>FIFO: Write Command/Data
        FIFO->>FIFO: Wait for Commands
        FIFO->>Render: Process Command
        Render-->>FIFO: Complete Rendering
    end
    
    Main->>FIFO: Vertical Retrace
    FIFO->>Render: Swap Buffers
    Render-->>Main: Update Display
```

Sources: [bochs/iodev/display/voodoo.cc:180-243](), [bochs/iodev/display/voodoo.cc:523-531]()

## Configuration

### Cirrus Logic Configuration

To enable the Cirrus Logic adapter, set the following in the Bochs configuration:

```
display_library: x, options="gui_debug"
vga: extension=cirrus
```

For PCI mode (CL-GD5446):

```
pci: enabled=1, chipset=i440fx
vga: extension=cirrus
```

Sources: [bochs/iodev/display/svga_cirrus.cc:232-356]()

### Voodoo Configuration

To enable the Voodoo adapter, set the following in the Bochs configuration:

```
display_library: x, options="gui_debug"
vga: extension=voodoo
voodoo: enabled=1, model=voodoo1
```

Available models:
- voodoo1
- voodoo2
- banshee
- voodoo3

Sources: [bochs/iodev/display/voodoo.cc:93-117]()

## Performance Considerations

Both advanced graphics adapters have performance implications:

1. **Memory Usage**: 
   - Cirrus Logic: 2-4MB
   - Voodoo: 4-16MB

2. **CPU Overhead**:
   - BitBLT operations offload CPU for 2D operations
   - 3D rendering can be CPU-intensive, especially for complex scenes

3. **Threading**:
   - Voodoo uses a separate thread for command processing
   - Can impact multi-core performance

Sources: [bochs/iodev/display/voodoo.cc:180-243](), [bochs/iodev/display/svga_cirrus.cc:232-356]()

## Limitations and Known Issues

### Cirrus Logic Limitations

- Limited to 4MB of video memory
- Some advanced BitBLT modes not fully implemented
- No 3D acceleration

Sources: [bochs/iodev/display/svga_cirrus.cc:26-36]()

### Voodoo Limitations

- Voodoo 1/2:
  - No 2D acceleration
  - Limited to 800x600 resolution
  - Must be used with standard VGA

- Banshee/Voodoo3:
  - Some 2D acceleration features incomplete
  - Pattern stretching not fully implemented
  - Some pixel format conversions not supported

Sources: [bochs/iodev/display/banshee.cc:60-72](), [bochs/iodev/display/voodoo.cc:59-60]()

## Debugging

Both adapters support debugging through the Bochs debugger:

```
vgadump cirrus    # Dump Cirrus Logic state
vgadump voodoo    # Dump Voodoo state
```

The Voodoo implementation also includes extensive logging options that can be enabled by modifying the debug flags in `voodoo_func.h`.

Sources: [bochs/iodev/display/voodoo_func.h:47-59](), [bochs/iodev/display/svga_cirrus.cc:263-266]()

---


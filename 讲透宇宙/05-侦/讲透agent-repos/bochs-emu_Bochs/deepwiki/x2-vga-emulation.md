<!-- source: DeepWiki mcp.deepwiki.com · repo bochs-emu/Bochs · extra page VGA Emulation · fetched 2026-11-19 -->

# VGA Emulation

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



This document provides technical details about the VGA (Video Graphics Array) emulation in Bochs. It covers the standard VGA implementation's core architecture, memory organization, register access, and display update mechanisms. For information about specific graphics extensions like Cirrus Logic SVGA, see [Display and Graphics](#4.2), and for advanced 3D accelerated options, see [Advanced Graphics](#4.2.2).

## VGA Emulation Architecture

The VGA emulation in Bochs is implemented through a hierarchy of classes that provide increasing levels of functionality:

```mermaid
classDiagram
    class bx_vgacore_c {
        +init()
        +mem_read(addr)
        +mem_write(addr, value)
        +read_handler(address, io_len)
        +write_handler(address, value, io_len)
        +update()
        +vga_timer_handler(this_ptr)
        +vertical_timer_handler(this_ptr)
        +set_update_timer(usec)
        +start_vertical_timer()
    }
    class bx_vga_c {
        +init_vga_extension()
        +reset(type)
        +mem_read_handler(addr, len, data, param)
        +mem_write_handler(addr, len, data, param)
        +vbe_read_handler(this_ptr, address, io_len)
        +vbe_write_handler(this_ptr, address, value, io_len)
    }
    class bx_svga_cirrus_c {
        +init_vga_extension()
        +svga_update()
        +svga_init_members()
        +svga_reset_bitblt()
        +svga_bitblt()
    }
    class bx_voodoo_base_c {
        +init()
        +start_fifo_thread()
        +update()
        +set_tile_updated(xti, yti, flag)
        +refresh_display(this_ptr, redraw)
        +redraw_area(x0, y0, width, height)
    }
    
    bx_vgacore_c <|-- bx_vga_c
    bx_vgacore_c <|-- bx_svga_cirrus_c
    bx_vgacore_c <|-- bx_voodoo_base_c
```

The core architecture revolves around `bx_vgacore_c`, which implements the basic VGA functionality, with derived classes extending this functionality for specific VGA implementations. The `bx_vgacore_c` class provides the foundation for all VGA emulation, handling memory access, I/O port operations, and display updates. The derived classes add specialized functionality for different VGA implementations:

- `bx_vga_c`: Standard VGA implementation with optional VESA BIOS Extensions (VBE)
- `bx_svga_cirrus_c`: Cirrus Logic SVGA implementation with enhanced graphics capabilities
- `bx_voodoo_base_c`: Base class for 3dfx Voodoo Graphics emulation

Sources: [bochs/iodev/display/vgacore.h:83-116](), [bochs/iodev/display/vga.h:91-114](), [bochs/iodev/display/svga_cirrus.h:60-93](), [bochs/iodev/display/voodoo.h:58-92]()

## VGA Memory and Registers

VGA hardware provides a specific memory organization and register set that Bochs emulates accurately:

```mermaid
graph TD
    subgraph "VGA_Core_Components"
        mem["VGA Memory (s.memory)<br>text/graphics data"]
        crtc["CRTC Registers (s.CRTC.reg[])<br>Cathode Ray Tube Controller"]
        seq["Sequencer Registers (s.sequencer)"]
        gfx["Graphics Controller (s.graphics_ctrl)"]
        attr["Attribute Controller (s.attribute_ctrl)"]
        dac["DAC (s.pel)<br>Digital-to-Analog Converter"]
    end
    
    subgraph "Memory_Organization"
        tmode["Text Mode<br>Character/Attribute data"]
        gmode["Graphics Mode<br>Pixel data in planes"]
        cmap["Character Maps<br>(s.charmap_address1/2)"]
    end
    
    mem --> tmode
    mem --> gmode
    tmode --> cmap
    
    crtc --> mem
    seq --> mem
    gfx --> mem
    attr --> mem
    dac --> output["Display Output"]
    mem --> output
```

### Memory Organization

The VGA memory is organized differently depending on the current display mode:

- **Text Mode**: Memory contains character codes and attribute data (colors, blinking)
  - Each character position requires 2 bytes (character code + attribute byte)
  - Character data is stored in the `s.text_buffer` array
  - Character maps (font data) are stored in VGA memory at locations specified by `s.charmap_address1` and `s.charmap_address2`

- **Graphics Mode**: Memory stores pixel data arranged in color planes
  - Up to 4 planes in standard VGA (1 bit per plane = 16 colors)
  - Plane selection controlled by `s.sequencer.map_mask` and `s.graphics_ctrl.read_map_select`
  - Memory access modes include: Chain-4, Odd/Even, and Planar modes

- **Memory Size**: Typically 256KB in standard VGA, expandable in extensions
  - Stored in `s.memory` array with size `s.memsize`
  - Memory access is masked by `s.vgamem_mask` (typically 0x3FFFF for 256KB)

The way memory is accessed is controlled by the Graphics Controller's memory mapping registers (`s.graphics_ctrl.memory_mapping`), which determine how CPU addresses are translated to VGA memory addresses.

Sources: [bochs/iodev/display/vgacore.cc:130-145](), [bochs/iodev/display/vgacore.h:286-308](), [bochs/iodev/display/vgacore.cc:434-491](), [bochs/iodev/display/vgacore.cc:493-586]()

### Register Sets

VGA has several register sets, each controlling different aspects of the display:

| Register Set | I/O Ports | Bochs Structure | Purpose |
|--------------|-----------|-----------------|---------|
| CRTC | 0x3B4/0x3B5 or 0x3D4/0x3D5 | `s.CRTC` | Display timing and screen size |
| Sequencer | 0x3C4/0x3C5 | `s.sequencer` | Memory access and clocking |
| Graphics Controller | 0x3CE/0x3CF | `s.graphics_ctrl` | Memory mapping and bit operations |
| Attribute Controller | 0x3C0/0x3C1 | `s.attribute_ctrl` | Color palette and video enable |
| DAC | 0x3C8/0x3C9 | `s.pel` | Color output control |
| Miscellaneous | 0x3C2 | `s.misc_output` | Synchronization and I/O address selection |

These registers are accessed through I/O ports and are implemented in Bochs via the `read_handler` and `write_handler` methods. The I/O handlers are registered in the `init_iohandlers` method, which sets up handlers for all VGA I/O ports.

Key register fields include:

- **CRTC**: Controls display timing parameters like horizontal/vertical sync, display enable, and cursor position
  - `s.CRTC.reg[0x00-0x18]`: Various timing parameters
  - `s.CRTC.address`: Index register for CRTC access
  - `s.CRTC.write_protect`: Write protection flag

- **Sequencer**: Controls memory access modes and clocking
  - `s.sequencer.map_mask`: Plane write enable mask
  - `s.sequencer.char_map_select`: Character map selection
  - `s.sequencer.extended_mem`: Extended memory flag
  - `s.sequencer.chain_four`: Chain-4 mode flag

- **Graphics Controller**: Controls memory mapping and data operations
  - `s.graphics_ctrl.memory_mapping`: Memory mapping mode
  - `s.graphics_ctrl.read_map_select`: Plane read selection
  - `s.graphics_ctrl.write_mode`: Write mode (0-3)
  - `s.graphics_ctrl.read_mode`: Read mode (0-1)

- **Attribute Controller**: Controls color palette and video output
  - `s.attribute_ctrl.palette_reg[16]`: Color palette registers
  - `s.attribute_ctrl.mode_ctrl`: Mode control register
  - `s.attribute_ctrl.video_enabled`: Video output enable flag

Sources: [bochs/iodev/display/vgacore.cc:208-236](), [bochs/iodev/display/vgacore.cc:274-307](), [bochs/iodev/display/vgacore.cc:603-1086]()

## Initialization and Operation

The VGA emulation in Bochs is initialized through several steps:

```mermaid
sequenceDiagram
    participant Main as "Main Program"
    participant VGACore as "bx_vgacore_c"
    participant VGAExt as "VGA Extension"
    participant GUI as "GUI System"
    participant Timer as "Timer System"
    participant Memory as "Memory System"
    
    Main->>VGACore: init()
    VGACore->>VGACore: init_standard_vga()
    Note over VGACore: Initialize VGA registers and memory
    VGACore->>Memory: DEV_register_memory_handlers(mem_read_handler, mem_write_handler)
    Note over Memory: Register handlers for 0xA0000-0xBFFFF
    VGACore->>VGACore: init_iohandlers(read_handler, write_handler)
    Note over VGACore: Register I/O port handlers
    VGACore->>VGACore: init_systemtimer()
    VGACore->>Timer: register_timer(update_timer_id)
    VGACore->>Timer: register_timer(vertical_timer_id)
    VGACore->>VGAExt: init_vga_extension()
    Note over VGAExt: Initialize VGA extension (if any)
    VGACore->>GUI: init_gui()
    Note over GUI: Initialize GUI interface
    VGACore->>VGACore: set_update_timer(update_interval)
    VGACore->>VGACore: start_vertical_timer()
```

### Core Initialization

The initialization process in `bx_vgacore_c::init()` includes:

1. Setting up the core VGA state with default values in `init_standard_vga()`
   - Initializes all VGA registers with default values
   - Sets up memory for VGA frame buffer (`s.memory`)
   - Sets up text buffer and snapshot memory
   - Registers memory handlers for the VGA memory range (0xA0000-0xBFFFF)

2. Registering I/O handlers in `init_iohandlers()`
   - Sets up handlers for all VGA I/O ports (0x3B4-0x3B5, 0x3BA, 0x3C0-0x3CF, 0x3D4-0x3D5, 0x3DA)
   - Each port is mapped to the appropriate read/write handler

3. Initializing the timer system in `init_systemtimer()`
   - Registers the update timer (`update_timer_id`) for screen refresh
   - Registers the vertical timer (`vertical_timer_id`) for vertical sync emulation
   - Sets up the update interval based on configuration

4. Setting up the GUI interface in `init_gui()`
   - Initializes the GUI system with the maximum resolution and tile size
   - Prepares the display for output

5. Initializing VGA extensions (if any) through `init_vga_extension()`
   - Called by derived classes to add extended functionality

The core VGA state includes registers for the CRTC, Sequencer, Graphics Controller, Attribute Controller, and DAC, as well as memory for the VGA frame buffer.

Sources: [bochs/iodev/display/vgacore.cc:97-126](), [bochs/iodev/display/vgacore.cc:130-184](), [bochs/iodev/display/vgacore.cc:208-236](), [bochs/iodev/display/vgacore.cc:239-271]()

### Memory Access

VGA memory access is controlled through the `mem_read_handler` and `mem_write_handler` methods, which translate CPU memory accesses to VGA memory accesses based on the current VGA mode and register settings.

```mermaid
flowchart TD
    CPU["CPU Memory Access<br>0xA0000-0xBFFFF"] --> MemHandler["mem_read_handler/<br>mem_write_handler"]
    MemHandler --> MemAccess["mem_read/mem_write"]
    MemAccess --> GraphicsMode{"Graphics Mode?"}
    
    GraphicsMode -->|Yes| MemMapping{"Memory Mapping<br>s.graphics_ctrl.memory_mapping"}
    GraphicsMode -->|No| TextMode["Text Mode Access<br>s.text_buffer"]
    
    MemMapping -->|0| Mode0["Odd/Even Mode<br>s.sequencer.odd_even_dis"]
    MemMapping -->|1| Mode1["Chain-4 Mode<br>s.sequencer.chain_four"]
    MemMapping -->|2| Mode2["Sequential Mode"]
    
    Mode0 --> PlaneSelect["Plane Selection<br>s.graphics_ctrl.read_map_select"]
    Mode1 --> ByteSelect["Byte Selection<br>(addr & 0x03)"]
    Mode2 --> DirectAccess["Direct Memory Access"]
    
    PlaneSelect --> MemoryArray["VGA Memory Array<br>s.memory"]
    ByteSelect --> MemoryArray
    DirectAccess --> MemoryArray
    TextMode --> MemoryArray
```

The actual implementation of memory access is in `mem_read` and `mem_write`, which handle the complexities of VGA memory addressing modes:

- **Planar Mode (Odd/Even)**: 
  - Memory is organized into 4 color planes
  - Each plane contributes 1 bit to each pixel's color
  - Read access selects a plane via `s.graphics_ctrl.read_map_select`
  - Write access can modify multiple planes based on `s.sequencer.map_mask`
  - Controlled by `s.sequencer.odd_even_dis` (0 = enabled)

- **Chain-4 Mode**: 
  - Byte-sequential access where each byte goes to a different plane
  - Address bits 0-1 select the plane (0-3)
  - Simplifies access for 256-color modes
  - Controlled by `s.sequencer.chain_four` (1 = enabled)

- **Sequential Mode**:
  - Direct access to memory without plane translation
  - Used for text modes and some graphics modes

The memory write operation also depends on the write mode (`s.graphics_ctrl.write_mode`):
- Mode 0: Write data is rotated, masked with `s.graphics_ctrl.bitmask`, and combined with latched data
- Mode 1: Latched data is written directly
- Mode 2: Each bit in the value selects between background and foreground color
- Mode 3: Data is ANDed with `s.graphics_ctrl.bitmask`, then XORed with rotated data

Sources: [bochs/iodev/display/vgacore.cc:434-491](), [bochs/iodev/display/vgacore.cc:493-586](), [bochs/iodev/display/vgacore.h:286-308]()

### Display Update Process

The display is updated through a two-step process:

1. A timer regularly calls `vga_timer_handler`, which updates the display if needed
2. The `update` method performs the actual screen update based on the current VGA state

The update process involves:

```mermaid
flowchart TD
    Timer["Timer System"] -->|"Calls (100ms)"| VGATimerHandler["vga_timer_handler()"]
    VGATimerHandler -->|"Check s.vga_override"| Override{"VGA Override?"}
    Override -->|"No"| Update["update()"]
    Override -->|"Yes"| ExtUpdate["Extension update()"]
    
    Update -->|"Check s.graphics_ctrl.graphics_alpha"| DisplayMode{"Display Mode?"}
    DisplayMode -->|"Text (0)"| TextMode["Text Mode Update"]
    DisplayMode -->|"Graphics (1)"| GraphicsMode["Graphics Mode Update"]
    
    TextMode -->|"Check s.text_buffer_updated"| TextUpdate{"Text Updated?"}
    TextUpdate -->|"Yes"| TextSnapshot["get_text_snapshot()"]
    TextSnapshot -->|"Update s.text_snapshot"| TextDraw["text_update()"]
    
    GraphicsMode -->|"Check vga_tile_updated[]"| TileUpdate{"Tile Updated?"}
    TileUpdate -->|"Yes"| CalculatePixel["get_vga_pixel()"]
    CalculatePixel -->|"For each pixel"| GraphicsDraw["graphics_tile_update()"]
    
    TextDraw --> GUI["GUI System"]
    GraphicsDraw --> GUI
    ExtUpdate --> GUI
```

The update process is optimized to only update areas of the screen that have changed, using a tile-based approach where the screen is divided into tiles and only modified tiles are redrawn:

1. **Timer-Based Updates**:
   - `vga_timer_handler` is called at regular intervals (controlled by `update_interval`)
   - It checks if the VGA is in override mode (`s.vga_override`) and calls the appropriate update method

2. **Text Mode Updates**:
   - If `s.text_buffer_updated` is true, the text buffer has changed
   - `get_text_snapshot` copies the current text buffer to `s.text_snapshot`
   - The GUI's `text_update` method is called to update the display

3. **Graphics Mode Updates**:
   - The screen is divided into tiles (typically 16x24 pixels)
   - Each tile's update status is tracked in `s.vga_tile_updated[]`
   - For each updated tile, `get_vga_pixel` calculates the pixel values
   - The GUI's `graphics_tile_update` method is called to update the display

4. **Pixel Calculation**:
   - `get_vga_pixel` handles the complex task of converting VGA memory to pixel values
   - It accounts for the current graphics mode, color planes, and palette
   - Different logic is used for different graphics modes (CGA, EGA, VGA)

The vertical sync is simulated using the `vertical_timer_handler`, which is called at the vertical refresh rate to simulate the VGA's vertical retrace period.

Sources: [bochs/iodev/display/vgacore.cc:2162-2282](), [bochs/iodev/display/vgacore.cc:2283-2427](), [bochs/iodev/display/vgacore.cc:1088-1183](), [bochs/iodev/display/vgacore.cc:239-271]()

## I/O Port Handling

VGA I/O port access is handled through the `read_handler` and `write_handler` methods, which process accesses to the various VGA register sets based on the port address.

```mermaid
flowchart TD
    CPU["CPU I/O Access"] -->|"Port Address"| IOHandler["read_handler/write_handler"]
    
    IOHandler -->|"0x3B4-0x3B5<br>0x3D4-0x3D5"| CRTC["CRTC Handler<br>s.CRTC"]
    IOHandler -->|"0x3C4-0x3C5"| SEQ["Sequencer Handler<br>s.sequencer"]
    IOHandler -->|"0x3CE-0x3CF"| GC["Graphics Controller Handler<br>s.graphics_ctrl"]
    IOHandler -->|"0x3C0-0x3C1"| AC["Attribute Controller Handler<br>s.attribute_ctrl"]
    IOHandler -->|"0x3C8-0x3C9"| DAC["DAC Handler<br>s.pel"]
    IOHandler -->|"0x3C2-0x3C3<br>0x3CC"| MISC["Miscellaneous Handler<br>s.misc_output"]
    IOHandler -->|"0x3BA<br>0x3DA"| STATUS["Status Register"]
    
    CRTC -->|"Index/Data"| CRTCRegisters["CRTC Registers<br>s.CRTC.reg[0x00-0x18]"]
    SEQ -->|"Index/Data"| SEQRegisters["Sequencer Registers<br>s.sequencer.reg[0x00-0x04]"]
    GC -->|"Index/Data"| GCRegisters["Graphics Controller Registers<br>s.graphics_ctrl.reg[0x00-0x08]"]
    AC -->|"Index/Data"| ACRegisters["Attribute Controller Registers<br>s.attribute_ctrl.palette_reg[0x00-0x0F]"]
    DAC -->|"Index/Data"| DACRegisters["DAC Registers<br>s.pel.data[0-255]"]
    MISC --> MiscRegisters["Miscellaneous Registers<br>s.misc_output"]
    STATUS --> StatusReg["Status Register<br>(read-only)"]
    
    CRTCRegisters --> VGAState["VGA State Update"]
    SEQRegisters --> VGAState
    GCRegisters --> VGAState
    ACRegisters --> VGAState
    DACRegisters --> VGAState
    MiscRegisters --> VGAState
    
    VGAState -->|"Mode Change"| UpdateMode["Update Display Mode"]
    VGAState -->|"Palette Change"| UpdatePalette["Update Color Palette"]
    VGAState -->|"Register Change"| SetDirty["Set Update Flags"]
```

The port handlers are registered in `init_iohandlers`, which sets up handlers for all VGA I/O ports in the range 0x3B0-0x3DF. These handlers then delegate to register-specific handlers for the CRTC, Sequencer, Graphics Controller, Attribute Controller, and DAC.

Key aspects of I/O port handling:

1. **Index/Data Port Pairs**:
   - Most VGA registers are accessed through index/data port pairs
   - The index port selects a register, and the data port reads/writes its value
   - For example, CRTC uses 0x3D4 (index) and 0x3D5 (data)

2. **CRTC Registers** (0x3B4/0x3B5 or 0x3D4/0x3D5):
   - The address is selected by `s.misc_output.color_emulation` (0 = monochrome, 1 = color)
   - Index is stored in `s.CRTC.address`
   - Registers control display timing, cursor, and screen dimensions

3. **Sequencer Registers** (0x3C4/0x3C5):
   - Index is stored in `s.sequencer.index`
   - Controls memory access modes and character map selection

4. **Graphics Controller Registers** (0x3CE/0x3CF):
   - Index is stored in `s.graphics_ctrl.index`
   - Controls memory mapping, bit operations, and color compare

5. **Attribute Controller Registers** (0x3C0/0x3C1):
   - Uses a flip-flop mechanism (`s.attribute_ctrl.flip_flop`) to determine if the access is index or data
   - Controls color palette and video output

6. **DAC Registers** (0x3C8/0x3C9):
   - Uses a state machine (`s.pel.dac_state`) to track read/write operations
   - Controls color output through RGB triplets

7. **Status Register** (0x3BA or 0x3DA):
   - Read-only register providing status information
   - Reading resets the Attribute Controller flip-flop

Each register access can trigger updates to the display state, such as mode changes, palette updates, or setting flags to indicate that the display needs to be redrawn.

Sources: [bochs/iodev/display/vgacore.cc:208-236](), [bochs/iodev/display/vgacore.cc:603-1086](), [bochs/iodev/display/vgacore.h:286-308]()

## Display Mode Handling

The VGA supports multiple display modes, controlled by the various register sets. The mode determines how memory is organized and how the display is drawn.

```mermaid
flowchart TD
    subgraph "Display_Mode_Control"
        GraphicsAlpha["s.graphics_ctrl.graphics_alpha<br>0=Text Mode, 1=Graphics Mode"]
        MemoryMapping["s.graphics_ctrl.memory_mapping<br>Memory Access Mode"]
        Chain4["s.sequencer.chain_four<br>Chain-4 Mode"]
        OddEven["s.sequencer.odd_even_dis<br>Odd/Even Mode"]
        LineCompare["s.line_compare<br>Split Screen"]
    end
    
    subgraph "Text_Mode_Components"
        CharMap["Character Maps<br>s.charmap_address1/2"]
        TextBuffer["Text Buffer<br>s.text_buffer"]
        Attributes["Attribute Handling<br>s.attribute_ctrl"]
        Cursor["Cursor Control<br>s.CRTC.reg[0x0A-0x0F]"]
    end
    
    subgraph "Graphics_Mode_Components"
        Planes["Color Planes<br>Up to 4 planes"]
        ReadMode["s.graphics_ctrl.read_mode<br>0=Direct, 1=Compare"]
        WriteMode["s.graphics_ctrl.write_mode<br>0-3"]
        BitMask["s.graphics_ctrl.bitmask<br>Bit Manipulation"]
        SetReset["s.graphics_ctrl.set_reset<br>Bit Setting"]
    end
    
    GraphicsAlpha -->|"0"| TextMode["Text Mode Processing"]
    GraphicsAlpha -->|"1"| GraphicsMode["Graphics Mode Processing"]
    
    TextMode --> TextBuffer
    TextMode --> CharMap
    TextMode --> Attributes
    TextMode --> Cursor
    
    GraphicsMode --> MemoryMapping
    MemoryMapping -->|"0"| OddEven
    MemoryMapping -->|"1"| Chain4
    MemoryMapping -->|"2"| DirectMode["Direct Mode"]
    
    GraphicsMode --> Planes
    GraphicsMode --> ReadMode
    GraphicsMode --> WriteMode
    GraphicsMode --> BitMask
    GraphicsMode --> SetReset
    
    LineCompare --> SplitScreen["Split Screen<br>Different modes above/below"]
```

### Text Mode

In text mode (`s.graphics_ctrl.graphics_alpha = 0`), memory contains character codes and attribute bytes:

- Each character position on screen requires two bytes:
  - One byte for the character code (ASCII or extended character set)
  - One byte for attributes (foreground/background colors, blinking, etc.)
- Character data is stored in `s.text_buffer`
- Character data is translated to pixel data using the character generator
- Character maps (fonts) are selected by `s.sequencer.char_map_select`
- Character map addresses are stored in `s.charmap_address1` and `s.charmap_address2`
- Cursor position and appearance are controlled by CRTC registers 0x0A-0x0F
- Text mode resolution is typically 80x25 characters (720x400 pixels)

### Graphics Modes

In graphics modes (`s.graphics_ctrl.graphics_alpha = 1`), memory directly contains pixel data, organized into color planes:

- Memory organization depends on `s.graphics_ctrl.memory_mapping`:
  - 0: Odd/Even mode (controlled by `s.sequencer.odd_even_dis`)
  - 1: Chain-4 mode (controlled by `s.sequencer.chain_four`)
  - 2: Direct mode (sequential memory access)
- The number of planes and how they are accessed depends on the specific graphics mode
- Pixel data is read using `s.graphics_ctrl.read_mode`:
  - 0: Direct read from selected plane
  - 1: Color compare mode (returns result of comparison)
- Pixel data is written using `s.graphics_ctrl.write_mode` (0-3)
- Bit manipulation is controlled by `s.graphics_ctrl.bitmask`
- Color selection is controlled by `s.graphics_ctrl.set_reset` and `s.graphics_ctrl.enable_set_reset`

Common graphics modes include:
- CGA-compatible modes (320x200 with 4 colors, 640x200 with 2 colors)
- EGA-compatible modes (up to 640x350 with 16 colors)
- VGA-specific modes (up to 640x480 with 16 colors, 320x200 with 256 colors)

The mode setting is handled by the `write` method, which processes writes to the various VGA registers that control the display mode. Key registers for mode setting include:
- `s.graphics_ctrl.graphics_alpha`: Text/Graphics selection
- `s.attribute_ctrl.mode_ctrl`: Various mode control bits
- `s.sequencer.reg[1]`: Clocking mode
- `s.CRTC.reg[0x00-0x18]`: Display timing parameters

Sources: [bochs/iodev/display/vgacore.cc:603-1086](), [bochs/iodev/display/vgacore.cc:2010-2160](), [bochs/iodev/display/vgacore.cc:1088-1183]()

## Host System Integration

The VGA emulation in Bochs interfaces with the host system through the GUI subsystem, which is initialized in `init_gui`:

```mermaid
flowchart TD
    subgraph "VGA_Emulation"
        VGACore["bx_vgacore_c"]
        Update["update()"]
        TextSnapshot["get_text_snapshot()"]
        VGAPixel["get_vga_pixel()"]
        PaletteUpdate["palette_change_common()"]
    end
    
    subgraph "GUI_Subsystem"
        GUIInterface["bx_gui_c Interface"]
        GraphicsTile["graphics_tile_update()"]
        TextUpdate["text_update()"]
        PaletteChange["palette_change()"]
        MouseKeyboard["keyboard/mouse handlers"]
    end
    
    subgraph "Host_System"
        DisplayDriver["Host Display Driver"]
        InputDevices["Host Input Devices"]
    end
    
    VGACore --> Update
    Update -->|"Graphics Mode"| VGAPixel
    Update -->|"Text Mode"| TextSnapshot
    VGACore -->|"Palette Changes"| PaletteUpdate
    
    VGAPixel --> GraphicsTile
    TextSnapshot --> TextUpdate
    PaletteUpdate --> PaletteChange
    
    GraphicsTile --> GUIInterface
    TextUpdate --> GUIInterface
    PaletteChange --> GUIInterface
    
    GUIInterface --> DisplayDriver
    InputDevices --> MouseKeyboard
    MouseKeyboard --> GUIInterface
```

The GUI subsystem provides an abstraction layer that allows Bochs to work with various host systems (Windows, Linux, macOS) and display technologies. It handles both drawing to the screen and capturing user input.

The primary interface points between the VGA emulation and the GUI are:

1. **Graphics Mode Interface**:
   - `graphics_tile_update` - Updates a rectangular area of pixels
   - Called from `update()` when in graphics mode
   - Passes pixel data calculated by `get_vga_pixel()`
   - Uses a tile-based approach for efficiency (only updated tiles are redrawn)

2. **Text Mode Interface**:
   - `text_update` - Updates a rectangular area in text mode
   - Called from `update()` when in text mode
   - Passes character and attribute data from `get_text_snapshot()`
   - Host system renders the characters using its own font rendering

3. **Palette Interface**:
   - `palette_change_common` - Updates the color palette
   - Called when DAC registers are modified
   - Translates VGA color values to host system color format

4. **Configuration Interface**:
   - `init_gui` - Initializes the GUI subsystem with display parameters
   - Sets up the maximum resolution and tile size
   - Configures the GUI based on command-line options

5. **Input Interface**:
   - The GUI subsystem captures keyboard and mouse input
   - Input events are passed to the appropriate device emulation
   - Not directly handled by the VGA emulation

The GUI abstraction allows Bochs to support multiple display technologies (X11, Win32, SDL, etc.) without changing the VGA emulation code. Each GUI implementation provides the same interface functions but implements them differently for the specific host platform.

Sources: [bochs/iodev/display/vgacore.cc:187-206](), [bochs/iodev/display/vgacore.cc:2162-2282](), [bochs/iodev/display/vgacore.cc:372-386]()

## VGA State Management

The VGA emulation maintains a comprehensive state representation that includes all registers and memory. This state is saved and restored during system checkpoints to ensure proper emulation continuity.

```mermaid
flowchart TD
    subgraph "VGA_State_Components"
        CoreState["bx_vgacore_c::s Structure"]
        CRTC["s.CRTC<br>Display Timing"]
        Sequencer["s.sequencer<br>Memory Access"]
        GraphicsCtrl["s.graphics_ctrl<br>Memory Mapping"]
        AttributeCtrl["s.attribute_ctrl<br>Color Control"]
        DAC["s.pel<br>Color Output"]
        MiscOutput["s.misc_output<br>Sync Control"]
        Memory["s.memory<br>VGA Memory"]
        TextBuffer["s.text_buffer<br>Text Mode Data"]
    end
    
    subgraph "State_Management"
        RegisterState["vgacore_register_state()<br>Register all state components"]
        SaveState["SIM->save_state()<br>Save state to file"]
        RestoreState["SIM->restore_state()<br>Restore state from file"]
        AfterRestore["after_restore_state()<br>Post-restore processing"]
    end
    
    CoreState --> CRTC
    CoreState --> Sequencer
    CoreState --> GraphicsCtrl
    CoreState --> AttributeCtrl
    CoreState --> DAC
    CoreState --> MiscOutput
    CoreState --> Memory
    CoreState --> TextBuffer
    
    RegisterState --> SaveState
    RestoreState --> AfterRestore
    
    CRTC --> RegisterState
    Sequencer --> RegisterState
    GraphicsCtrl --> RegisterState
    AttributeCtrl --> RegisterState
    DAC --> RegisterState
    MiscOutput --> RegisterState
    Memory --> RegisterState
    TextBuffer --> RegisterState
    
    AfterRestore -->|"Update Palette"| PaletteUpdate["Update Color Palette"]
    AfterRestore -->|"Calculate Timing"| TimingUpdate["Calculate Retrace Timing"]
    AfterRestore -->|"Force Redraw"| Redraw["Redraw Display"]
```

The state is registered using the `vgacore_register_state` method, which creates a state structure containing all VGA registers and memory. This state can be saved to and restored from a snapshot file.

Key state components include:

1. **Register State**:
   - CRTC registers (`s.CRTC.reg[]`): Display timing and cursor control
   - Sequencer registers (`s.sequencer`): Memory access modes and clocking
   - Graphics Controller registers (`s.graphics_ctrl`): Memory mapping and bit operations
   - Attribute Controller registers (`s.attribute_ctrl`): Color palette and video enable
   - DAC registers (`s.pel`): Color output control
   - Miscellaneous Output register (`s.misc_output`): Synchronization and I/O address selection

2. **Memory State**:
   - VGA memory (`s.memory`): The main VGA memory array
   - Text buffer (`s.text_buffer`): Buffer for text mode data
   - Text snapshot (`s.text_snapshot`): Snapshot of text mode data for comparison

3. **Display State**:
   - Line offset (`s.line_offset`): Bytes per scan line
   - Line compare (`s.line_compare`): Split screen position
   - Vertical display end (`s.vertical_display_end`): Last displayed scan line
   - Character map addresses (`s.charmap_address1/2`): Font selection
   - Display timing parameters (`s.htotal_usec`, `s.vtotal_usec`): Horizontal and vertical timing

After state restoration, the `after_restore_state` method is called to:
1. Update the color palette in the GUI
2. Recalculate display timing parameters
3. Force a complete redraw of the display

The state management system ensures that the VGA emulation can be saved and restored with perfect fidelity, allowing for system snapshots and migration.

Sources: [bochs/iodev/display/vgacore.cc:273-370](), [bochs/iodev/display/vgacore.cc:372-386](), [bochs/iodev/display/vgacore.h:286-308]()

## Conclusion

The VGA emulation in Bochs provides a faithful reproduction of the behavior of a real VGA controller, including all standard modes and features. It forms the foundation for the more advanced graphics capabilities provided by the extended VGA implementations.

The modular architecture allows for different VGA implementations (standard VGA, Cirrus Logic SVGA, 3dfx Voodoo) while sharing common core functionality. This approach ensures compatibility with a wide range of software while providing options for enhanced graphics capabilities.

Sources: [bochs/iodev/display/vgacore.cc](), [bochs/iodev/display/vga.cc](), [bochs/iodev/display/vgacore.h](), [bochs/iodev/display/vga.h]()

---


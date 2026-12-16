<!-- source: DeepWiki mcp.deepwiki.com · repo GlasgowEmbedded/glasgow · page 11 Display, Audio, and Video Applets · fetched 2026-11-16 -->

# Display, Audio, and Video Applets

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [software/glasgow/applet/audio/yamaha_opx/__init__.py](software/glasgow/applet/audio/yamaha_opx/__init__.py)
- [software/glasgow/applet/audio/yamaha_opx/index.html](software/glasgow/applet/audio/yamaha_opx/index.html)
- [software/glasgow/applet/display/hd44780/__init__.py](software/glasgow/applet/display/hd44780/__init__.py)
- [software/glasgow/applet/interface/jtag_pinout/__init__.py](software/glasgow/applet/interface/jtag_pinout/__init__.py)
- [software/glasgow/applet/interface/ps2_host/__init__.py](software/glasgow/applet/interface/ps2_host/__init__.py)
- [software/glasgow/applet/interface/sbw_probe/__init__.py](software/glasgow/applet/interface/sbw_probe/__init__.py)
- [software/glasgow/applet/internal/benchmark/__init__.py](software/glasgow/applet/internal/benchmark/__init__.py)
- [software/glasgow/applet/internal/selftest/__init__.py](software/glasgow/applet/internal/selftest/__init__.py)
- [software/glasgow/applet/memory/floppy/__init__.py](software/glasgow/applet/memory/floppy/__init__.py)
- [software/glasgow/applet/memory/floppy/mfm.py](software/glasgow/applet/memory/floppy/mfm.py)
- [software/glasgow/applet/memory/onfi/__init__.py](software/glasgow/applet/memory/onfi/__init__.py)
- [software/glasgow/applet/memory/prom/__init__.py](software/glasgow/applet/memory/prom/__init__.py)
- [software/glasgow/applet/program/m16c/__init__.py](software/glasgow/applet/program/m16c/__init__.py)
- [software/glasgow/applet/sensor/hx711/__init__.py](software/glasgow/applet/sensor/hx711/__init__.py)
- [software/glasgow/applet/sensor/mouse_ps2/__init__.py](software/glasgow/applet/sensor/mouse_ps2/__init__.py)
- [software/glasgow/applet/video/hub75_output/__init__.py](software/glasgow/applet/video/hub75_output/__init__.py)
- [software/glasgow/applet/video/rgb_input/__init__.py](software/glasgow/applet/video/rgb_input/__init__.py)
- [software/glasgow/database/jedec.py](software/glasgow/database/jedec.py)
- [software/glasgow/protocol/bsdl.py](software/glasgow/protocol/bsdl.py)

</details>



## Overview

This page documents Glasgow applets for controlling displays, synthesizing audio, and capturing/generating video signals. These applets interface with character LCDs, e-paper displays, LED matrices, retro audio synthesizers, and video capture hardware. They demonstrate Glasgow's capability to handle real-time multimedia data streams and complex timing-sensitive protocols.

For general protocol interface applets (UART, SPI, I2C, etc.), see [Interface Applets](#6). For sensor data acquisition, see [Sensor and Measurement Applets](#10).

The display, audio, and video applets share common architectural patterns:
- **Gateware subtargets** handle real-time signal generation and capture
- **Host interfaces** provide Python APIs for control and data streaming  
- **Format conversion** between hardware protocols and standard formats (VGM, image files, etc.)
- **Web interfaces** for interactive use cases (audio playback)

## Applet Categories

The following applets are implemented in this category:

| Category | Applet | Hardware | Key Features |
|----------|---------|----------|--------------|
| Display | HD44780 | Character LCD | Asynchronous parallel bus, 4/8-bit modes |
| Display | PDI | E-paper display | SPI-based update protocol |
| Audio | Yamaha OPx | FM synthesizers | VGM playback, multiple chip support |
| Video | HUB75 | LED matrices | Row-scanning output, pattern generation |
| Video | RGB Input | Parallel RGB | Frame capture, synchronization |
| Video | WS2812 | Addressable LEDs | Serial RGB protocol |
| Video | VGA | Analog video | Not documented here |

Sources: [software/glasgow/applet/audio/yamaha_opx/__init__.py:137-156](), [software/glasgow/applet/display/hd44780/__init__.py:1-10](), [software/glasgow/applet/video/hub75_output/__init__.py:1-7](), [software/glasgow/applet/video/rgb_input/__init__.py:1-8]()

---

## Display Applets

### HD44780 Character LCD Driver

The HD44780 applet interfaces with character LCD modules using the ubiquitous Hitachi HD44780 controller. These displays are found in embedded systems, test equipment, and hobbyist projects.

#### Hardware Interface

The HD44780 uses an asynchronous parallel interface with the following signals:

```mermaid
graph LR
    subgraph "Glasgow I/O"
        RS["RS (Register Select)"]
        RW["RW (Read/Write)"]
        E["E (Enable)"]
        D["D[3:0] or D[7:0]<br/>(Data Bus)"]
    end
    
    subgraph "HD44780 Controller"
        RegDec["Register Decoder"]
        BusyFlag["Busy Flag<br/>Logic"]
        DDRAM["DDRAM<br/>(Display Data)"]
        CGRAM["CGRAM<br/>(Custom Chars)"]
    end
    
    RS --> RegDec
    RW --> RegDec
    E --> RegDec
    D <--> RegDec
    
    RegDec --> BusyFlag
    RegDec --> DDRAM
    RegDec --> CGRAM
```

**HD44780 Signal Protocol**
- **RS=0**: Command register access
- **RS=1**: Data register access
- **RW=0**: Write operation
- **RW=1**: Read operation (busy flag polling)
- **E**: Active-high strobe (data valid on falling edge)

Sources: [software/glasgow/applet/display/hd44780/__init__.py:1-10]()

#### Gateware Architecture

```mermaid
graph TB
    subgraph "HD44780Subtarget"
        FSM["Command FSM"]
        OutFIFO["OUT FIFO<br/>(Commands from Host)"]
        InFIFO["IN FIFO<br/>(Responses to Host)"]
        
        Timers["Timing Counters<br/>rx_setup_cyc<br/>e_pulse_cyc<br/>e_hold_cyc"]
        
        BusLogic["Bus Control Logic"]
    end
    
    subgraph "I/O Buffers"
        RSBuf["io.Buffer RS"]
        RWBuf["io.Buffer RW"]
        EBuf["io.Buffer E"]
        DBuf["io.Buffer D (bidir)"]
    end
    
    OutFIFO --> FSM
    FSM --> InFIFO
    FSM --> Timers
    FSM --> BusLogic
    
    BusLogic --> RSBuf
    BusLogic --> RWBuf
    BusLogic --> EBuf
    BusLogic <--> DBuf
```

**Key Gateware Components**:
- `HD44780Subtarget` [61-136](): Main gateware module with FSM
- Timing parameters [80-85](): `rx_setup_cyc` (60ns), `e_pulse_cyc` (500ns), `e_hold_cyc` (10ns)
- Transfer modes [21-31](): `XFER_COMMAND`, `XFER_WRITE`, `XFER_READ`, `XFER_POLL`, `XFER_INIT`
- Busy flag polling [105-133](): Monitors BF bit on falling E edge

The FSM implements the complete HD44780 bus protocol:
1. **RECV-COMMAND**: Reads transfer type from OUT FIFO
2. **WAIT**: Implements required setup/hold delays
3. **WRITE-BYTE-HI/LO**: Writes data in 4-bit mode nibbles
4. **READ-BYTE**: Polls busy flag or reads data
5. **SEND-BYTE**: Returns read data to IN FIFO

Sources: [software/glasgow/applet/display/hd44780/__init__.py:61-136]()

#### Host Interface API

```mermaid
graph LR
    subgraph "HD44780Interface"
        Init["__init__"]
        Write["write"]
        Read["read"]
        Clear["clear"]
        Home["home"]
        Print["print"]
    end
    
    subgraph "Command Methods"
        SetCursorPos["set_cursor_pos"]
        SetCursorVisible["set_cursor_visible"]
        SetDisplayVisible["set_display_visible"]
        DefineChar["define_char"]
    end
    
    Init --> Write
    Write --> Read
    
    Clear --> Write
    Home --> Write
    Print --> Write
    SetCursorPos --> Write
    SetCursorVisible --> Write
    SetDisplayVisible --> Write
    DefineChar --> Write
```

**Key Interface Methods**:
- `write(data, rs)` [141-150](): Low-level write with register select
- `read(rs)` [152-159](): Low-level read with busy flag handling
- `clear()` [161-163](): Clear display command
- `home()` [165-167](): Move cursor to home position
- `set_cursor_pos(x, y)` [177-186](): Position cursor at (x,y)
- `print(s)` [206-209](): Write string to display
- `define_char(index, data)` [235-244](): Program custom characters

The interface supports both 4-bit and 8-bit modes, 1-line and 2-line displays, and 5x8 or 5x10 character fonts.

Sources: [software/glasgow/applet/display/hd44780/__init__.py:139-254]()

#### Applet Commands

The `DisplayHD44780Applet` provides CLI commands:

| Command | Description |
|---------|-------------|
| `print` | Display text string |
| `input` | Interactive text input |
| `stress` | Stress test display updates |
| `custom-char` | Define custom character glyphs |

Sources: [software/glasgow/applet/display/hd44780/__init__.py:257-425]()

---

## Audio Applets

### Yamaha OPx FM Synthesizer

The Yamaha OPx applet interfaces with vintage FM synthesis chips used in sound cards, arcade machines, and synthesizers. It supports multiple Yamaha OPL/OPM chip families and plays VGM (Video Game Music) files.

#### Supported Chips

| Chip | Name | Channels | Features |
|------|------|----------|----------|
| YM3526 | OPL | 1 (mono) | 9 channels, 2 operators |
| YM3812 | OPL2 | 1 (mono) | 9 channels, waveform select |
| YMF262 | OPL3 | 2 (stereo) | 18 channels, 4 operators |
| YM2151 | OPM | 2 (stereo) | 8 channels, LFO |

Sources: [software/glasgow/applet/audio/yamaha_opx/__init__.py:595-767]()

#### Hardware Architecture

```mermaid
graph TB
    subgraph "YamahaOPxSubtarget"
        CPUFSM["CPU Bus FSM"]
        DACFSM["DAC Capture FSM"]
        
        OutFIFO["OUT FIFO<br/>(Commands)"]
        InFIFO["IN FIFO<br/>(Audio Samples)"]
    end
    
    subgraph "YamahaCPUBus"
        ClkGen["Clock Generator<br/>(master_cyc)"]
        ABuf["Address Buffer<br/>(A[1:0])"]
        DBuf["Data Buffer (bidir)<br/>(D[7:0])"]
        RDBuf["~RD Buffer"]
        WRBuf["~WR Buffer"]
        CSBuf["~CS Buffer"]
        ICBuf["~IC Buffer (reset)"]
    end
    
    subgraph "YamahaDACBus"
        SYFF["FFSynchronizer<br/>(clk_sy)"]
        SHFF["FFSynchronizer<br/>(sh)"]
        MOFF["FFSynchronizer<br/>(mo)"]
        
        Decoder["Sample Decoder<br/>(13-bit float → 16-bit)"]
    end
    
    subgraph "Yamaha Chip"
        Registers["Register File<br/>(Bucket Brigade)"]
        Operators["Operator Engine"]
        DACOut["Serial DAC<br/>(YM3014B)"]
    end
    
    OutFIFO --> CPUFSM
    CPUFSM --> ClkGen
    CPUFSM --> ABuf
    CPUFSM --> DBuf
    CPUFSM --> RDBuf
    CPUFSM --> WRBuf
    CPUFSM --> CSBuf
    CPUFSM --> ICBuf
    
    ClkGen --> Registers
    ABuf --> Registers
    DBuf --> Registers
    RDBuf --> Registers
    WRBuf --> Registers
    
    Registers --> Operators
    Operators --> DACOut
    
    DACOut --> SYFF
    DACOut --> SHFF
    DACOut --> MOFF
    
    SYFF --> DACFSM
    SHFF --> DACFSM
    MOFF --> DACFSM
    DACFSM --> Decoder
    Decoder --> InFIFO
```

**CPU Bus Protocol** [158-209]():
- **A[1:0]**: Address lines (selects register address/data)
- **D[7:0]**: Bidirectional data bus
- **~RD/~WR**: Active-low read/write strobes
- **~CS**: Active-low chip select
- **clk_m**: Master clock (3.58 MHz typical)

**DAC Bus Protocol** [211-248]():
- **clk_sy**: Sample clock (49.7 kHz for OPL2)
- **sh**: Sample-and-hold strobe (marks sample boundaries)
- **mo**: Serial data output (LSB first)
- Format: 13-bit floating point (3-bit exponent, 9-bit mantissa, 1-bit sign)

Sources: [software/glasgow/applet/audio/yamaha_opx/__init__.py:158-248](), [software/glasgow/applet/audio/yamaha_opx/__init__.py:257-390]()

#### Sample Format and Decoding

The Yamaha DAC uses a proprietary 13-bit floating-point format transmitted serially:

```
Bit Position:  15 14 13 12 11 10  9  8  7  6  5  4  3  2  1  0
Format:        E2 E1 E0  S M8 M7 M6 M5 M4 M3 M2 M1 M0  0  0  0
               └─Exp─┘  │ └────────Mantissa────────┘  └─Pad──┘
                        └── Sign
```

The decoder [580-593]() converts this to unsigned 16-bit PCM:
```python
V = {S, {{7{~S}}, M, 7'b0000000}[E+:15]}
```

This format provides 16-bit dynamic range with only 13 bits transmitted per sample.

Sources: [software/glasgow/applet/audio/yamaha_opx/__init__.py:26-46](), [software/glasgow/applet/audio/yamaha_opx/__init__.py:573-593]()

#### Register Timing and Latency

Yamaha chips implement register files as shift registers (bucket brigade devices) rather than multiport RAM. This introduces write latency:

| Chip | Address Latency | Data Latency | Sample Period |
|------|----------------|--------------|---------------|
| OPL/OPL2 | 12 master clocks | 84 master clocks | 72 master clocks |
| OPL3 | 144 master clocks | 144 master clocks | 288 master clocks |
| OPM | 12 master clocks | 68 master clocks | 64 master clocks |

The `write_register()` method [495-518]() accounts for this latency using instant write mode: earlier writes "borrow" time from later delays, compensating for the physical write duration.

Sources: [software/glasgow/applet/audio/yamaha_opx/__init__.py:75-95](), [software/glasgow/applet/audio/yamaha_opx/__init__.py:495-518](), [software/glasgow/applet/audio/yamaha_opx/__init__.py:605-743]()

#### VGM File Playback

```mermaid
graph TB
    subgraph "VGM File Format"
        Header["VGM Header<br/>(Clock Rates)"]
        Commands["Command Stream"]
        Wait["Wait Commands"]
    end
    
    subgraph "YamahaVGMStreamPlayer"
        Reader["VGMStreamReader"]
        Player["Command Parser"]
        Recorder["Sample Recorder"]
    end
    
    subgraph "YamahaOPxInterface"
        WriteReg["write_register"]
        WaitClk["wait_clocks"]
        ReadSamples["read_samples"]
    end
    
    subgraph "Web Interface"
        HTTP["HTTP Server"]
        WebSocket["WebSocket Streams"]
        Queue["Sample Queue"]
    end
    
    Header --> Reader
    Commands --> Player
    Wait --> Player
    
    Reader --> Player
    Player --> WriteReg
    Player --> WaitClk
    Player --> Recorder
    
    Recorder --> ReadSamples
    ReadSamples --> Queue
    Queue --> WebSocket
    WebSocket --> HTTP
```

The VGM player [769-818]() implements:
- **Command dispatch**: Routes chip-specific writes (ym2151_write, ym3812_write, etc.)
- **Timing compensation**: Adjusts VGM delays for physical write latency
- **Sample recording**: Captures audio output during playback
- **Web streaming**: Serves audio via WebSocket to browser clients

The web interface [820-1030]() provides:
- HTML5 audio player interface
- VGM file upload (local files or URLs)
- Real-time streaming with queue management
- Chip compatibility detection

Sources: [software/glasgow/applet/audio/yamaha_opx/__init__.py:769-818](), [software/glasgow/applet/audio/yamaha_opx/__init__.py:820-1030]()

#### Chip Compatibility and Feature Levels

The OPx interface hierarchy provides chip-specific features:

```mermaid
graph TB
    Base["YamahaOPxInterface<br/>(Abstract Base)"]
    
    OPL["YamahaOPLInterface<br/>(YM3526)"]
    OPL2["YamahaOPL2Interface<br/>(YM3812)"]
    OPL3["YamahaOPL3Interface<br/>(YMF262)"]
    OPM["YamahaOPMInterface<br/>(YM2151)"]
    
    Base --> OPL
    OPL --> OPL2
    OPL2 --> OPL3
    Base --> OPM
    
    OPL -.->|"Feature Level 1"| OPLReg["Basic OPL Registers"]
    OPL2 -.->|"Feature Level 2"| WaveSelect["Waveform Select<br/>(0xE0-0xF5)"]
    OPL3 -.->|"Feature Level 3"| Stereo["4-Op Mode<br/>OPL3 Registers"]
```

Feature levels [441-487]():
- **Level 1**: Basic OPL functionality
- **Level 2**: OPL2 waveform selection (register 0x01 bit 5)
- **Level 3**: OPL3 stereo and 4-operator modes (register 0x105 bit 0)

The interface automatically enables higher feature levels when detecting their use, and can reset chips to baseline compatibility modes.

Sources: [software/glasgow/applet/audio/yamaha_opx/__init__.py:392-551](), [software/glasgow/applet/audio/yamaha_opx/__init__.py:595-767]()

---

## Video Applets

### HUB75 LED Matrix Output

The HUB75 applet drives LED matrix panels using the common HUB75 protocol. These panels are used in large displays, scoreboards, and video walls.

#### HUB75 Protocol

```mermaid
graph LR
    subgraph "HUB75 Signals"
        RGB1["RGB1[2:0]<br/>(Top Half)"]
        RGB2["RGB2[2:0]<br/>(Bottom Half)"]
        ADDR["ADDR[n:0]<br/>(Row Select)"]
        CLK["CLK<br/>(Shift Clock)"]
        LAT["LAT<br/>(Latch)"]
        OE["~OE<br/>(Output Enable)"]
    end
    
    subgraph "LED Panel"
        ShiftReg["Shift Registers<br/>(per row)"]
        RowDec["Row Decoder"]
        LEDArray["LED Array<br/>(multiplexed)"]
    end
    
    RGB1 --> ShiftReg
    RGB2 --> ShiftReg
    CLK --> ShiftReg
    LAT --> ShiftReg
    ADDR --> RowDec
    OE --> LEDArray
    
    ShiftReg --> LEDArray
    RowDec --> LEDArray
```

**Scanning Sequence**:
1. Select row with ADDR lines
2. Shift pixel data for top/bottom halves via RGB1/RGB2
3. Clock data into shift registers with CLK
4. Latch data with LAT strobe
5. Enable output with ~OE
6. Repeat for next row

Sources: [software/glasgow/applet/video/hub75_output/__init__.py:8-38]()

#### Gateware Implementation

```mermaid
graph TB
    subgraph "VideoHub75OutputSubtarget"
        FSM["Output FSM"]
        PixGen["Pixel Generator<br/>(Test Pattern)"]
        Counter["Column Counter"]
        RowReg["Row Register"]
    end
    
    subgraph "VideoHub75Output"
        RGB1Buf["RGB1 Buffer"]
        RGB2Buf["RGB2 Buffer"]
        AddrBuf["Addr Buffer"]
        ClkBuf["Clk Buffer"]
        LatBuf["Lat Buffer"]
        OEBuf["~OE Buffer"]
    end
    
    FSM --> Counter
    FSM --> RowReg
    Counter --> PixGen
    RowReg --> PixGen
    PixGen --> FSM
    
    FSM --> RGB1Buf
    FSM --> RGB2Buf
    FSM --> AddrBuf
    FSM --> ClkBuf
    FSM --> LatBuf
    FSM --> OEBuf
```

**FSM States** [68-140]():
1. **ROW-SHIFT**: Shift pixel data for entire row
2. **ROW-LATCH**: Latch data into display
3. **ROW-BLANK**: Disable output during row change
4. **ROW-EXPOSE**: Enable output for timed exposure
5. **FRAME-BLANK**: Frame blanking interval

The built-in test pattern generator [50-51]() creates a gradient based on X and Y coordinates.

Sources: [software/glasgow/applet/video/hub75_output/__init__.py:41-142]()

### RGB Video Input

The RGB input applet captures parallel RGB video with an external pixel clock. It's useful for capturing retro computer video output or custom video sources.

#### Input Interface

```mermaid
graph LR
    subgraph "Video Source"
        RGBOUT["R[4:0], G[4:0], B[4:0]<br/>(15-bit RGB)"]
        DCKOUT["DCK<br/>(Pixel Clock)"]
    end
    
    subgraph "VideoRGBInputSubtarget"
        FFSync["FFSynchronizer<br/>(CDC)"]
        EdgeDet["Edge Detector<br/>(DCK)"]
        CaptureFSM["Capture FSM"]
        FrameBuf["Frame Buffer"]
    end
    
    subgraph "Host"
        InFIFO["IN FIFO"]
        ImageFile["PNG/Raw File"]
    end
    
    RGBOUT --> FFSync
    DCKOUT --> FFSync
    FFSync --> EdgeDet
    EdgeDet --> CaptureFSM
    FFSync --> CaptureFSM
    CaptureFSM --> FrameBuf
    FrameBuf --> InFIFO
    InFIFO --> ImageFile
```

**Capture Process** [69-120]():
1. **CAPTURE-ROW**: Capture pixels on DCK rising edges
2. Count rows and columns
3. Send complete frames to host
4. Track frame numbers and overflow conditions

The applet supports configurable resolution and vertical blanking intervals. Output can be saved as PNG or raw RGB files.

Sources: [software/glasgow/applet/video/rgb_input/__init__.py:10-122]()

#### Image Format Conversion

The applet interface [147-220]() provides:
- **Pillow integration**: Convert captured frames to PNG using PIL
- **Raw output**: Save 15-bit RGB555 data directly
- **Frame streaming**: Continuous capture mode
- **Overflow detection**: Alerts on FIFO overrun

Example usage pattern:
```python
# Capture single frame
frame_data = await iface.capture_frame()

# Convert to image
from PIL import Image
img = Image.frombytes('RGB', (width, height), frame_data)
img.save('output.png')
```

Sources: [software/glasgow/applet/video/rgb_input/__init__.py:125-220]()

---

## Common Patterns

### Timing-Critical Gateware

All display, audio, and video applets share timing-critical gateware patterns:

1. **Clock Domain Crossing**: FFSynchronizer for external signals
2. **Precise Timing**: Counters for protocol timing (setup, hold, pulse widths)
3. **FSM-Based Control**: State machines for protocol sequences
4. **FIFO Buffering**: Decouple host and hardware timing

### Data Streaming Architecture

```mermaid
graph TB
    Host["Python Host"]
    OutFIFO["OUT FIFO<br/>(Commands)"]
    InFIFO["IN FIFO<br/>(Data)"]
    Gateware["Gateware FSM"]
    Hardware["External Hardware"]
    
    Host -->|"write()"| OutFIFO
    OutFIFO -->|"r_data, r_rdy"| Gateware
    Gateware -->|"w_data, w_en"| InFIFO
    InFIFO -->|"read()"| Host
    
    Gateware <-->|"Protocol Signals"| Hardware
```

This architecture allows:
- **Asynchronous operation**: Host timing independent of hardware
- **Flow control**: FIFOs prevent data loss
- **Buffering**: Compensates for USB latency
- **Error detection**: Overflow flags on saturation

Sources: [software/glasgow/applet/display/hd44780/__init__.py:61-136](), [software/glasgow/applet/audio/yamaha_opx/__init__.py:257-390](), [software/glasgow/applet/video/rgb_input/__init__.py:10-122]()

### Real-Time Requirements

| Applet | Critical Timing | Typical Rate | Buffer Size |
|--------|----------------|--------------|-------------|
| HD44780 | 500ns E pulse | ~100 Hz updates | 512 bytes |
| Yamaha OPx | 12-84 clock cycles | 49.7 kHz audio | 4 KB |
| HUB75 | Row scan rate | 60 Hz refresh | N/A (pattern gen) |
| RGB Input | Pixel clock | 25 MHz typical | 16 KB |

The gateware handles real-time constraints, while Python provides higher-level control and data processing.

Sources: [software/glasgow/applet/display/hd44780/__init__.py:80-85](), [software/glasgow/applet/audio/yamaha_opx/__init__.py:605-743](), [software/glasgow/applet/video/rgb_input/__init__.py:10-220]()

---


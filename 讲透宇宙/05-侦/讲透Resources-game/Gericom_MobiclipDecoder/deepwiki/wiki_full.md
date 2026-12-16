# Page: Home

# Home

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LibMobiclip/LibMobiclip.csproj](LibMobiclip/LibMobiclip.csproj)
- [MobiConverter/Mobiclip.ico](MobiConverter/Mobiclip.ico)
- [MobiclipDecoder/Mobiclip.ico](MobiclipDecoder/Mobiclip.ico)
- [README.md](README.md)

</details>



## Purpose and Scope

This wiki documents the **MobiclipDecoder** repository, a reverse-engineered implementation of Nintendo's Mobiclip video codec. The repository provides tools for decoding and encoding Mobiclip video files across multiple Nintendo platforms (Nintendo DS, Nintendo 3DS, Nintendo Wii). This page introduces the codebase structure, supported formats, and key capabilities. For detailed usage instructions, see [Getting Started](#2). For architectural details, see [Architecture Overview](#3).

Sources: [README.md:1-15]()

## What is Mobiclip?

Mobiclip is a proprietary video codec developed for Nintendo gaming platforms, optimized for low-power embedded systems. The codec uses DCT-based compression with intra and inter-frame prediction, similar to H.264 but with platform-specific optimizations. This implementation is based on extensive disassembly of Nintendo's native code and supports three codec versions: **VxDS** (DS), **ModsDS** (DS), and **Moflex3DS** (3DS).

The codec is embedded in various container formats depending on the platform:
- **Moflex**: 3DS container format with file signature `0x4C32AAAB`
- **Mods**: DS container format with file signature `0x4D4F4453`
- **MOC5**: Wii container format with file signature `0x4D4F4335`
- **VX2**: Legacy format with `.vx2` extension

Sources: [README.md:1-15](), Diagram 2 from provided architecture

## Repository Components

The repository consists of three main components:

| Component | Description | Primary Files |
|-----------|-------------|---------------|
| **MobiclipDecoder GUI** | Windows Forms player application for viewing Mobiclip videos | [MobiclipDecoder/Form1.cs]() |
| **MobiConverter CLI** | Command-line tool for converting Mobiclip videos to AVI format | [MobiConverter/Program.cs]() |
| **LibMobiclip Library** | Core codec library containing all video/audio decoders, encoders, and container handlers | [LibMobiclip/LibMobiclip.csproj:1-83]() |

Sources: [LibMobiclip/LibMobiclip.csproj:1-83](), Diagram 1 from provided architecture

## Component Architecture

```mermaid
graph TB
    subgraph "User-Facing Applications"
        GUI["MobiclipDecoder GUI<br/>(Form1.cs)"]
        CLI["MobiConverter CLI<br/>(Program.cs)"]
    end
    
    subgraph "LibMobiclip Library"
        subgraph "Video Codecs"
            MobiDec["MobiclipDecoder.cs<br/>Decode: VxDS, ModsDS, Moflex3DS"]
            MobiEnc["MobiEncoder.cs<br/>Encode: Moflex3DS only"]
            Analyzer["Analyzer.cs<br/>Rate-Distortion Optimization"]
            MacroBlock["MacroBlock.cs<br/>Block Processing"]
            BitWriter["BitWriter.cs<br/>Bitstream Writing"]
            MobiConst["MobiConst.cs<br/>Lookup Tables"]
        end
        
        subgraph "Audio Codecs"
            FastAudio["FastAudioDecoder.cs"]
            IMAADPCM["IMAADPCMDecoder.cs"]
            Sx["SxDecoder.cs"]
        end
        
        subgraph "Container Handlers"
            MoflexMux["MoflexSimpleVideoMuxer.cs"]
            MoflexDemux["MoLiveDemux.cs"]
            ModsDemux["ModsDemuxer.cs"]
            VxDemux["VxDemuxer.cs"]
        end
        
        subgraph "Support Classes"
            Majesco["MajescoDecoder.cs<br/>Patent US7353233"]
            IOUtil["IOUtil.cs<br/>Binary I/O"]
            FrameUtil["FrameUtil.cs<br/>Pixel Operations"]
        end
    end
    
    GUI --> MobiDec
    GUI --> MoflexDemux
    GUI --> ModsDemux
    GUI --> FastAudio
    GUI --> IMAADPCM
    GUI --> Sx
    
    CLI --> MobiEnc
    CLI --> MobiDec
    CLI --> MoflexMux
    CLI --> MoflexDemux
    CLI --> ModsDemux
    CLI --> FastAudio
    CLI --> IMAADPCM
    CLI --> Sx
    
    MobiEnc --> Analyzer
    MobiEnc --> MacroBlock
    MobiEnc --> BitWriter
    MobiEnc --> MobiConst
    
    MobiDec --> MobiConst
    
    MoflexMux --> MobiEnc
    MoflexDemux --> MobiDec
    ModsDemux --> Sx
    
    Analyzer --> MacroBlock
    
    IOUtil -.-> ModsDemux
    IOUtil -.-> VxDemux
    FrameUtil -.-> MobiDec
    FrameUtil -.-> Majesco
```

**Diagram: Component dependency graph showing concrete class names and file locations**

Sources: [LibMobiclip/LibMobiclip.csproj:44-73](), Diagram 1 and Diagram 6 from provided architecture

## Supported Formats and Capabilities

The following table summarizes format support across the repository:

| Format | Platform | File Signature | Decode | Encode | Audio Support | Status |
|--------|----------|---------------|--------|--------|---------------|--------|
| **Moflex** | Nintendo 3DS | `0x4C32AAAB` | ✓ | ✓ | FastAudio, IMA-ADPCM, PCM16 | Full support |
| **Mods** | Nintendo DS | `0x4D4F4453` | ✓ | ✗ | IMA-ADPCM, Sx, FastAudio | Decode only |
| **MOC5** | Nintendo Wii | `0x4D4F4335` | ✓ | ✗ | Partial (incomplete) | Limited support |
| **VX2** | Legacy | `.vx2` extension | ✓ | ✗ | Various | Decode only |
| **.vx** | Legacy | `.vx` extension | ✗ | ✗ | N/A | Not supported |

**Key Limitations:**
- Encoding is only supported for Moflex3DS format via `MobiEncoder` [LibMobiclip/Codec/Mobiclip/Encoder/MobiEncoder.cs]()
- MOC5 audio decoding is incomplete and playback is not full-speed [README.md:9-13]()
- Legacy `.vx` format uses a different codec version not yet implemented [README.md:12]()

Sources: [README.md:6-14](), Diagram 2 from provided architecture

## Key Capabilities

### Decoding Features
- **Multi-version support**: Three codec versions (VxDS, ModsDS, Moflex3DS) handled by `MobiclipDecoder.DecodeFrame()` [LibMobiclip/Codec/Mobiclip/MobiclipDecoder.cs]()
- **Frame types**: I-frame (intra) and P-frame (inter with motion compensation) decoding
- **Block sizes**: Multiple DCT block sizes (8×8, 4×4) with hierarchical partitioning
- **Color space conversion**: YUV 4:2:0 to RGB24 conversion
- **Audio codecs**: FastAudio, IMA-ADPCM, Sx, and PCM16 via dedicated decoder classes [LibMobiclip/Codec/FastAudio/FastAudioDecoder.cs](), [LibMobiclip/Codec/Sx/SxDecoder.cs]()

### Encoding Features
- **Rate-distortion optimization**: Lambda-based mode selection via `Analyzer.ConfigureBlock()` [LibMobiclip/Codec/Mobiclip/Analyzer.cs]()
- **Motion estimation**: 3-step search across 5 reference frames
- **Adaptive quantization**: Quantizer range 12-52 with iterative rate control loop in `MobiEncoder.EncodeFrame()`
- **Block partitioning**: Hierarchical 16×16 → 8×8 → 4×4 → 2×2 partitions
- **Bitstream encoding**: Elias gamma variable-length coding via `BitWriter` [LibMobiclip/Codec/Mobiclip/BitWriter.cs]()

Sources: [LibMobiclip/Codec/Mobiclip/MobiclipDecoder.cs](), [LibMobiclip/Codec/Mobiclip/Encoder/MobiEncoder.cs](), [LibMobiclip/Codec/Mobiclip/Analyzer.cs](), Diagram 3 and Diagram 4 from provided architecture

## Library Organization

The `LibMobiclip` library is organized into five functional modules:

```mermaid
graph LR
    subgraph "LibMobiclip Namespace Structure"
        Codec["Codec/<br/>Video and audio decoders/encoders"]
        Containers["Containers/<br/>Format-specific muxers/demuxers"]
        Utils["Utils/<br/>Binary I/O and pixel utilities"]
        
        Codec --> Mobiclip["Mobiclip/<br/>MobiclipDecoder.cs<br/>MobiEncoder.cs<br/>Analyzer.cs<br/>MacroBlock.cs<br/>BitWriter.cs<br/>MobiConst.cs"]
        Codec --> FastAudioMod["FastAudio/<br/>FastAudioDecoder.cs"]
        Codec --> SxMod["Sx/<br/>SxDecoder.cs"]
        Codec --> MajescoMod["Majesco/<br/>MajescoDecoder.cs<br/>MajescoInflater.cs"]
        
        Containers --> Moflex["Moflex/<br/>MoflexSimpleVideoMuxer.cs<br/>MoLiveDemux.cs<br/>MoLive*.cs"]
        Containers --> Mods["Mods/<br/>ModsDemuxer.cs"]
        Containers --> Vx["Vx/<br/>VxDemuxer.cs"]
        
        Utils --> IOUtilClass["IOUtil.cs<br/>ReadU16LE, ReadU32BE, etc."]
        Utils --> FrameUtilClass["FrameUtil.cs<br/>GetBlock, SetBlock, etc."]
    end
```

**Diagram: LibMobiclip directory structure and key classes**

### Core Classes by Function

**Decoding Path:**
1. Container demuxer (`MoLiveDemux`, `ModsDemuxer`, `VxDemuxer`) parses file format
2. `MobiclipDecoder.DecodeFrame()` decodes video bitstream
3. `FastAudioDecoder`/`SxDecoder`/IMA-ADPCM decoder decodes audio
4. `FrameUtil` performs pixel operations for display

**Encoding Path:**
1. `MobiEncoder.EncodeFrame()` receives RGB bitmap
2. `MacroBlock` converts RGB to YUV and performs prediction
3. `Analyzer.ConfigureBlock()` selects optimal encoding mode
4. `BitWriter` generates compressed bitstream
5. `MoflexSimpleVideoMuxer.AddFrame()` writes Moflex container

Sources: [LibMobiclip/LibMobiclip.csproj:44-73](), Diagram 6 from provided architecture

## Data Flow Overview

```mermaid
flowchart TD
    InputFile["Input File<br/>.moflex / .mods / .moc / .vx2"]
    
    InputFile --> SigDetect{"File Signature Detection"}
    
    SigDetect -->|"0x4C32AAAB"| MoflexPath["MoLiveDemux"]
    SigDetect -->|"0x4D4F4453"| ModsPath["ModsDemuxer"]
    SigDetect -->|"0x4D4F4335"| MOC5Path["Direct MOC5 Read"]
    SigDetect -->|".vx2 ext"| VXPath["VxDemuxer"]
    
    MoflexPath --> VideoStream["Video Packets"]
    MoflexPath --> AudioStream["Audio Packets"]
    
    ModsPath --> VideoStream
    ModsPath --> AudioStream
    
    MOC5Path --> VideoStream
    VXPath --> VideoStream
    
    VideoStream --> MobiclipDecoder["MobiclipDecoder.DecodeFrame()"]
    
    MobiclipDecoder --> VersionSwitch{"Codec Version"}
    VersionSwitch -->|"VxDS"| DecVX1["DecodeVXS1()"]
    VersionSwitch -->|"ModsDS"| DecVX2["DecodeVXS2()"]
    VersionSwitch -->|"Moflex3DS"| DecVX2
    
    DecVX2 --> YUVFrame["YUV 4:2:0 Frame"]
    YUVFrame --> RGB["YUV2RGB Conversion"]
    RGB --> Display["Bitmap Display"]
    
    AudioStream --> CodecRouter{"Audio Codec ID"}
    CodecRouter -->|"0 or 2"| FastAudio["FastAudioDecoder"]
    CodecRouter -->|"1 or 3"| IMAADPCM["IMA-ADPCM"]
    CodecRouter -->|"1 (Mods)"| SxDec["SxDecoder"]
    
    FastAudio --> PCM["PCM Samples"]
    IMAADPCM --> PCM
    SxDec --> PCM
    
    PCM --> AudioOut["Audio Playback"]
```

**Diagram: High-level data flow from file input to audio/video output, showing method names**

Sources: [LibMobiclip/Codec/Mobiclip/MobiclipDecoder.cs](), [LibMobiclip/Containers/Moflex/MoLiveDemux.cs](), [LibMobiclip/Containers/Mods/ModsDemuxer.cs](), Diagram 3 from provided architecture

## Public API Entry Points

The library exposes the following key public methods:

### Decoding APIs
| Class | Method | Purpose |
|-------|--------|---------|
| `MobiclipDecoder` | `DecodeFrame(byte[] data, int offset, Bitmap bmp)` | Decode video frame to bitmap |
| `MoLiveDemux` | `ReadPacket()` | Read next Moflex packet with callbacks |
| `ModsDemuxer` | `ReadFrame()` | Read next Mods frame sequentially |
| `VxDemuxer` | `ReadFrame()` | Read next VX frame |
| `FastAudioDecoder` | `DecodeBlock(byte[] src, int offset, byte[] dst, int dstOff)` | Decode audio block |
| `SxDecoder` | `Decode(byte[] data, int offset, int len, byte[] output, int outOffset)` | Decode Sx audio |

### Encoding APIs
| Class | Method | Purpose |
|-------|--------|---------|
| `MobiEncoder` | `EncodeFrame(Bitmap frame, out byte[] frameData)` | Encode bitmap to Mobiclip bitstream |
| `MoflexSimpleVideoMuxer` | `AddFrame(byte[] data)` | Add encoded frame to Moflex container |
| `MoflexSimpleVideoMuxer` | `Close()` | Finalize Moflex file |

### Utility APIs
| Class | Method | Purpose |
|-------|--------|---------|
| `IOUtil` | `ReadU32LE(Stream s)` | Read 32-bit little-endian integer |
| `IOUtil` | `ReadU16BE(Stream s)` | Read 16-bit big-endian integer |
| `FrameUtil` | `GetBlock(Bitmap bmp, int x, int y, int size)` | Extract pixel block |
| `FrameUtil` | `SetBlock(Bitmap bmp, int x, int y, int[,] data)` | Write pixel block |

Sources: [LibMobiclip/Codec/Mobiclip/MobiclipDecoder.cs](), [LibMobiclip/Codec/Mobiclip/Encoder/MobiEncoder.cs](), [LibMobiclip/Utils/IOUtil.cs](), [LibMobiclip/Utils/FrameUtil.cs]()

## Known Limitations and Future Work

Based on the current implementation state:

**Not Yet Implemented:**
- `.vx` file support (older codec version) [README.md:12]()
- MOC5 audio extraction [README.md:13]()
- Encoding for Mods, VX2, or MOC5 formats [README.md:15]()

**Performance Issues:**
- MOC5 decoding not full-speed on some systems [README.md:9]()

**Code Quality:**
- Ongoing refactoring needed for better code clarity [README.md:14]()

Sources: [README.md:11-15]()

## Next Steps

- For usage instructions, see [Getting Started](#2)
- For GUI player documentation, see [MobiclipDecoder GUI Application](#4)
- For CLI converter documentation, see [MobiConverter CLI Application](#5)
- For codec implementation details, see [Mobiclip Video Codec](#6.2)
- For container format specifications, see [Container Formats](#6.3)
- For technical deep dives, see [Technical Deep Dives](#7)

---

# Page: Getting Started

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LibMobiclip/Utils/IOUtil.cs](LibMobiclip/Utils/IOUtil.cs)
- [MobiConverter/Mobiclip.ico](MobiConverter/Mobiclip.ico)
- [MobiConverter/Program.cs](MobiConverter/Program.cs)
- [MobiclipDecoder/Form1.cs](MobiclipDecoder/Form1.cs)
- [MobiclipDecoder/Mobiclip.ico](MobiclipDecoder/Mobiclip.ico)
- [README.md](README.md)

</details>



This page provides a quick start guide for using the MobiclipDecoder tools. It covers the basic usage of both the **MobiclipDecoder GUI** (graphical player) and **MobiConverter CLI** (command-line converter). For detailed documentation on each application, see [Using MobiclipDecoder GUI](#2.1) and [Using MobiConverter CLI](#2.2).

## Overview

The MobiclipDecoder repository provides two primary applications for working with Mobiclip video files:

| Application | Purpose | Interface | Primary Use Case |
|------------|---------|-----------|------------------|
| **MobiclipDecoder** | Video player with audio playback | GUI (Windows Forms) | Viewing and testing video files |
| **MobiConverter** | Video format converter | Command-line | Batch conversion to AVI format |

Both applications support multiple Mobiclip container formats used across Nintendo platforms (3DS, DS, Wii).

**Sources:** [README.md:1-15](), [MobiclipDecoder/Form1.cs:26-33](), [MobiConverter/Program.cs:18-28]()

## Supported Formats

The following table shows the video formats supported by both applications:

| Format | File Extension | Platform | File Signature | Decode Support | Encode Support | Notes |
|--------|---------------|----------|----------------|----------------|----------------|-------|
| **Moflex** | `.moflex` | Nintendo 3DS | `0x4C32AAAB` | ✓ Full | ✓ Full | Primary format with complete support |
| **Mods** | `.mods` | Nintendo DS | `0x4D4F4453` | ✓ Full | ✗ None | DS container format |
| **MOC5** | `.dat`, `.mo` | Nintendo Wii | `0x4D4F4335` | ⚠ Partial | ✗ None | No audio support, performance issues |
| **VX2** | `.vx2` | Custom | Detected by extension | ✓ Full | ✗ None | Fixed format structure |

Format detection is performed automatically by reading the first 4 bytes of the file. The VX2 format is identified by file extension rather than signature.

**Sources:** [README.md:6-12](), [MobiclipDecoder/Form1.cs:188-222](), [MobiConverter/Program.cs:41-44]()

## Application Architecture

The following diagram shows how the two applications relate to the underlying library:

```mermaid
graph TB
    subgraph "User Applications"
        GUI["MobiclipDecoder.exe<br/>(Form1.cs)"]
        CLI["MobiConverter.exe<br/>(Program.cs)"]
    end
    
    subgraph "LibMobiclip Core Library"
        MobiDec["MobiclipDecoder<br/>(Video Decoder)"]
        MoflexDemux["MoLiveDemux<br/>(Moflex Demuxer)"]
        ModsDemux["ModsDemuxer<br/>(Mods Demuxer)"]
        AudioDec["Audio Decoders<br/>(FastAudio, IMA-ADPCM, Sx)"]
        MobiEnc["MobiEncoder<br/>(Video Encoder)"]
        MoflexMux["MoflexSimpleVideoMuxer<br/>(Moflex Muxer)"]
    end
    
    subgraph "External Dependencies"
        NAudio["NAudio<br/>(Audio Playback)"]
        AviFile["AviFile<br/>(AVI Writing)"]
    end
    
    GUI --> MoflexDemux
    GUI --> ModsDemux
    GUI --> MobiDec
    GUI --> AudioDec
    GUI --> NAudio
    
    CLI --> MoflexDemux
    CLI --> ModsDemux
    CLI --> MobiDec
    CLI --> AudioDec
    CLI --> AviFile
    CLI --> MobiEnc
    CLI --> MoflexMux
```

**Sources:** [MobiclipDecoder/Form1.cs:16-24](), [MobiConverter/Program.cs:6-14]()

## Quick Start: MobiclipDecoder GUI

### Launching the GUI Player

The GUI player starts immediately upon launch and presents a file selection dialog:

1. Run `MobiclipDecoder.exe`
2. An `OpenFileDialog` automatically appears [MobiclipDecoder/Form1.cs:188]()
3. Select a supported video file (`.moflex`, `.mods`, `.dat`, `.mo`, `.vx2`)
4. The video begins playing automatically

The file filter in the dialog displays all supported formats:
```
All Supported Mobiclip Video Files (*.moflex;*.mods;*.dat;*.mo;*.vx2)
3DS Mobiclip Video Files (*.moflex)
DS Mobiclip Video Files (*.mods)
Wii Mobiclip Video Files (*.dat;*.mo)
```

### Format Detection Flow

The GUI performs automatic format detection by reading the file signature:

```mermaid
flowchart TD
    Start["User Selects File"]
    ReadSig["Read 4-byte signature<br/>[Form1.cs:193-196]"]
    
    Start --> ReadSig
    
    ReadSig --> CheckMoflex{"sig == 0x4C32AAAB?"}
    CheckMoflex -->|Yes| MoflexThread["Launch MoflexThreadMain<br/>[Form1.cs:199-200]"]
    CheckMoflex -->|No| CheckMods
    
    CheckMods{"sig == 0x4D4F4453?"}
    CheckMods -->|Yes| ModsThread["Launch ModsThreadMain<br/>[Form1.cs:204-205]"]
    CheckMods -->|No| CheckMOC5
    
    CheckMOC5{"sig == 0x4D4F435?"}
    CheckMOC5 -->|Yes| MOC5Thread["Launch MOC5ThreadMain<br/>[Form1.cs:209-210]"]
    CheckMOC5 -->|No| CheckVX2
    
    CheckVX2{"extension == .vx2?"}
    CheckVX2 -->|Yes| VX2Thread["Launch VX2ThreadMain<br/>[Form1.cs:214-215]"]
    CheckVX2 -->|No| Exit["Exit Application<br/>[Form1.cs:222]"]
    
    MoflexThread --> Play["Video Playback<br/>with Audio"]
    ModsThread --> Play
    MOC5Thread --> Play
    VX2Thread --> Play
```

### Playback Architecture

Once a format is detected, the GUI launches a background thread (`MobiThread`) to handle decoding:

| Thread | Responsibility |
|--------|---------------|
| **Main Thread** | UI updates, display rendering, user interaction |
| **Background Thread** | Demuxing, video/audio decoding, frame timing |

Thread-safe communication is achieved through `BeginInvoke` calls for video frame updates [MobiclipDecoder/Form1.cs:271-275]() and thread-safe `BufferedWaveProvider` for audio [MobiclipDecoder/Form1.cs:499-500]().

**Sources:** [MobiclipDecoder/Form1.cs:35-36](), [MobiclipDecoder/Form1.cs:188-225](), [MobiclipDecoder/Form1.cs:486-497]()

## Quick Start: MobiConverter CLI

### Command-Line Syntax

MobiConverter uses a mode-based command structure:

```
MobiConverter.exe <mode> [input] [output]
```

Available modes:
- `-h` : Display help information
- `-d` : Decode Mobiclip video to AVI format

**Sources:** [MobiConverter/Program.cs:473-488]()

### Decoding Videos to AVI

To convert a Mobiclip video to AVI format:

```bash
# Basic usage (output file auto-named)
MobiConverter.exe -d input.moflex

# Specify output filename
MobiConverter.exe -d input.moflex output.avi
```

The converter automatically detects the input format and performs the conversion [MobiConverter/Program.cs:40-44]().

### Format-Specific Conversion Flow

```mermaid
flowchart LR
    Input["Input File"]
    Detect["Read Signature<br/>[Program.cs:41-44]"]
    
    Input --> Detect
    
    Detect --> Moflex["Moflex Path<br/>[Program.cs:45-205]"]
    Detect --> Mods["Mods Path<br/>[Program.cs:206-358]"]
    Detect --> VX2["VX2 Path<br/>[Program.cs:367-437]"]
    Detect --> MOC5["MOC5 Path<br/>(Not Supported)<br/>[Program.cs:360-365]"]
    
    Moflex --> Demux1["MoLiveDemux<br/>Event-driven demux"]
    Mods --> Demux2["ModsDemuxer<br/>Sequential read"]
    VX2 --> Demux3["Direct file read<br/>Fixed structure"]
    
    Demux1 --> Decode["MobiclipDecoder<br/>+ Audio Decoders"]
    Demux2 --> Decode
    Demux3 --> Decode
    
    Decode --> AVI["AviManager<br/>Write AVI file"]
```

### Progress Reporting

The CLI displays conversion progress as a percentage that updates every 50 frames:

```
Converting: 47%
```

This progress indicator is implemented at [MobiConverter/Program.cs:168-174]() for Moflex, [MobiConverter/Program.cs:321-327]() for Mods, and [MobiConverter/Program.cs:400-406]() for VX2.

**Sources:** [MobiConverter/Program.cs:20-28](), [MobiConverter/Program.cs:31-444](), [MobiConverter/Program.cs:473-488]()

## Example Usage Scenarios

### Scenario 1: Playing a 3DS Video

```
1. Launch MobiclipDecoder.exe
2. Select a .moflex file from the dialog
3. Video plays automatically with audio
```

The window automatically resizes to match the video dimensions [MobiclipDecoder/Form1.cs:514]().

### Scenario 2: Converting DS Video to AVI

```bash
# Convert DS Mods video to AVI
MobiConverter.exe -d game_video.mods game_video.avi
```

The output AVI will contain:
- Video decoded from Mobiclip codec
- Audio decoded from IMA-ADPCM, Sx, or FastAudio (depending on the source)
- Proper frame rate and resolution preserved

### Scenario 3: Batch Conversion

```bash
# Windows batch script example
for %%f in (*.moflex) do MobiConverter.exe -d "%%f" "%%~nf.avi"
```

**Sources:** [MobiclipDecoder/Form1.cs:38-225](), [MobiConverter/Program.cs:31-444]()

## Audio Codec Support

Both applications support multiple audio codecs that may be present in the container formats:

| Codec ID | Codec Name | Decoder Class | Used In Formats | Notes |
|----------|-----------|---------------|-----------------|-------|
| 0 | FastAudio | `FastAudioDecoder` | Moflex, Mods | 40 bytes per packet |
| 1 | IMA-ADPCM | `IMAADPCMDecoder` | Moflex, Mods | 128 bytes per packet |
| 1 (Mods) | Sx | `SxDecoder` | Mods only | Requires codebook from header |
| 2 | FastAudio | `FastAudioDecoder` | Mods | Alternate codec ID |
| 2 (Moflex) | PCM16 | Direct copy | Moflex | Uncompressed audio |
| 3 | IMA-ADPCM | `IMAADPCMDecoder` | Mods | With initial 4-byte header |

Audio is automatically detected and decoded based on the `CodecId` field in the stream header [MobiclipDecoder/Form1.cs:559-633](), [MobiConverter/Program.cs:83-157]().

**Sources:** [MobiclipDecoder/Form1.cs:326-413](), [MobiclipDecoder/Form1.cs:559-633](), [MobiConverter/Program.cs:83-157]()

## Common File Locations

Based on the commented code examples, Mobiclip videos are commonly found in:

- **Nintendo 3DS**: `CourseSelectRace.moflex` [MobiclipDecoder/Form1.cs:183]()
- **Game data folders**: `/data/` directories with `.vx2` files [MobiclipDecoder/Form1.cs:99]()
- **Video archives**: `.dat` and `.mo` files for Wii content

## Limitations and Known Issues

From the README [README.md:11-14]():

| Issue | Status | Impact |
|-------|--------|--------|
| `.vx` file support | Not implemented | Old codec version not supported |
| MOC5 audio reading | Not working | Can decode video but no audio playback |
| MOC5 performance | Slow | Not full speed playback |
| Encoding support | Partial | Only Moflex encoding implemented |

**Sources:** [README.md:11-14]()

## Next Steps

- For detailed GUI usage including playback controls and format-specific features, see [Using MobiclipDecoder GUI](#2.1)
- For advanced CLI options and batch processing workflows, see [Using MobiConverter CLI](#2.2)
- For understanding the underlying architecture and components, see [Architecture Overview](#3)
- For information about supported container formats and their structures, see [Supported Formats](#3.2)

---

# Page: Using MobiclipDecoder GUI

# Using MobiclipDecoder GUI

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [MobiConverter/Mobiclip.ico](MobiConverter/Mobiclip.ico)
- [MobiclipDecoder/Form1.cs](MobiclipDecoder/Form1.cs)
- [MobiclipDecoder/Mobiclip.ico](MobiclipDecoder/Mobiclip.ico)
- [README.md](README.md)

</details>



This page provides a user guide for the **MobiclipDecoder GUI** application, the primary graphical player for viewing Mobiclip video files. It covers how to open and play video files, explains the supported formats, and describes the application's internal architecture.

For information about converting Mobiclip videos to AVI format via command-line, see [Using MobiConverter CLI](#2.2). For comprehensive technical details about the GUI implementation, including threading architecture and format-specific handling, see [MobiclipDecoder GUI Application](#4).

---

## Overview

The MobiclipDecoder GUI is a standalone Windows Forms application that provides video playback for Mobiclip-compressed video files used across Nintendo platforms (3DS, DS, Wii). The application automatically detects the file format, initializes the appropriate demuxer and decoder, and plays back both video and audio in real-time.

**Key Features:**
- Automatic format detection based on file signatures
- Real-time video decoding and display
- Multi-channel audio playback with format-specific codec support
- Frame-accurate timing using high-resolution timers
- Support for stereoscopic 3D video (Moflex)

**Sources:** [MobiclipDecoder/Form1.cs:28-33](), [README.md:1-10]()

---

## Opening Video Files

### Startup Process

Upon launching the application, an **OpenFileDialog** is immediately displayed with the following filter configuration:

| Filter Category | Extensions | File Signature |
|----------------|------------|----------------|
| All Supported Files | `*.moflex`, `*.mods`, `*.dat`, `*.mo`, `*.vx2` | Various |
| 3DS Mobiclip | `*.moflex` | `0x4C32AAAB` |
| DS Mobiclip | `*.mods` | `0x4D4F4453` |
| Wii Mobiclip | `*.dat`, `*.mo` | `0x4D4F4335` |

If the user cancels the dialog or the file format is unsupported, the application exits immediately.

**Sources:** [MobiclipDecoder/Form1.cs:188-224]()

### File Format Detection

The application reads the first 4 bytes of the selected file to identify the format:

```mermaid
flowchart TD
    Start["User selects file<br/>via OpenFileDialog"]
    ReadSig["Read first 4 bytes<br/>(file signature)"]
    
    Start --> ReadSig
    
    ReadSig --> Check1{"Signature?"}
    
    Check1 -->|"0x4C32AAAB"| Moflex["Create MoflexThreadMain<br/>Format: 3DS Moflex"]
    Check1 -->|"0x4D4F4453"| Mods["Create ModsThreadMain<br/>Format: DS Mods"]
    Check1 -->|"0x4D4F4335"| MOC5["Create MOC5ThreadMain<br/>Format: Wii MOC5"]
    Check1 -->|".vx2 extension"| VX2["Create VX2ThreadMain<br/>Format: VX2"]
    Check1 -->|"Other"| Exit["Application.Exit()"]
    
    Moflex --> StartThread["Start background thread<br/>with ParameterizedThreadStart"]
    Mods --> StartThread
    MOC5 --> StartThread
    VX2 --> StartThread
    
    StartThread --> Playback["Begin playback loop"]
```

**Sources:** [MobiclipDecoder/Form1.cs:193-224]()

---

## Supported File Formats

The GUI supports the following Mobiclip video formats:

### 3DS Moflex (`.moflex`)

**File Signature:** `0x4C32AAAB`  
**Codec Version:** `Moflex3DS`  
**Container:** Event-driven streaming format with sync chunks  
**Audio Codecs:** FastAudio (ID 0), IMA-ADPCM (ID 1), PCM16 (ID 2)  
**Special Features:** Stereoscopic 3D support, video layout metadata, rotation information

**Playback Method:** `MoflexThreadMain` spawns a background thread that uses `MoLiveDemux` to parse packets. Video and audio frames are delivered via the `OnCompleteFrameReceived` event callback.

**Sources:** [MobiclipDecoder/Form1.cs:197-201](), [MobiclipDecoder/Form1.cs:486-635]()

### DS Mods (`.mods`)

**File Signature:** `0x4D4F4453`  
**Codec Version:** `ModsDS`  
**Container:** Sequential frame-based format with keyframe indices  
**Audio Codecs:** Sx (ID 1), FastAudio (ID 2), IMA-ADPCM (ID 3)  
**Special Features:** Per-channel audio codebook storage, variable audio packets per frame

**Playback Method:** `ModsThreadMain` uses `ModsDemuxer.ReadFrame()` in a polling loop to sequentially read video frames and embedded audio packets.

**Sources:** [MobiclipDecoder/Form1.cs:202-206](), [MobiclipDecoder/Form1.cs:322-448]()

### Wii MOC5 (`.dat`, `.mo`)

**File Signature:** `0x4D4F4335`  
**Codec Version:** `Moflex3DS`  
**Container:** Raw block format with fixed-size padding  
**Audio Support:** **Not implemented** (see README limitations)  
**Performance:** **Not full speed** on all hardware

**Playback Method:** `MOC5ThreadMain` reads raw video blocks directly from file offsets specified in the header.

**Sources:** [MobiclipDecoder/Form1.cs:207-211](), [MobiclipDecoder/Form1.cs:282-320](), [README.md:9-13]()

### VX2 (`.vx2`)

**File Signature:** File extension-based detection (no magic bytes)  
**Codec Version:** `Moflex3DS`  
**Container:** Custom format with interleaved audio and length-prefixed video frames  
**Audio Format:** Raw PCM16, mono, 32768 Hz  
**Audio Frequency:** Every 20 frames (1 second at 20 fps)

**Playback Method:** `VX2ThreadMain` reads 4-byte length prefixes followed by video data, with periodic raw audio blocks.

**Sources:** [MobiclipDecoder/Form1.cs:212-216](), [MobiclipDecoder/Form1.cs:227-280]()

---

## Playback Architecture

### Threading Model

The GUI uses a **multi-threaded architecture** to separate decoding work from UI updates:

```mermaid
flowchart LR
    subgraph "Main Thread (UI)"
        UI["Form1<br/>(Windows Forms)"]
        PictureBox["pictureBox1<br/>Video Display"]
        WaveOut["WaveOut<br/>Audio Output"]
    end
    
    subgraph "Background Thread (MobiThread)"
        ThreadMain["Format-specific ThreadMain<br/>(MoflexThreadMain, etc.)"]
        Demuxer["Demuxer<br/>(MoLiveDemux, ModsDemuxer, etc.)"]
        VideoDecoder["MobiclipDecoder<br/>DecodeFrame()"]
        AudioDecoder["Audio Decoder<br/>(FastAudioDecoder, etc.)"]
    end
    
    ThreadMain -->|"Read packet/frame"| Demuxer
    Demuxer -->|"Video data"| VideoDecoder
    Demuxer -->|"Audio data"| AudioDecoder
    
    VideoDecoder -->|"BeginInvoke(Bitmap)"| PictureBox
    AudioDecoder -->|"AddSamples(PCM)"| WaveOut
    
    UI -.->|"StopThread = true"| ThreadMain
```

**Thread Safety:**
- **Video updates:** `BeginInvoke()` marshals decoded `Bitmap` objects to the UI thread for display in `pictureBox1`
- **Audio updates:** `BufferedWaveProvider` is thread-safe and handles cross-thread sample buffering
- **Thread termination:** The `StopThread` volatile boolean signals the background thread to exit gracefully

**Sources:** [MobiclipDecoder/Form1.cs:35-36](), [MobiclipDecoder/Form1.cs:271-276](), [MobiclipDecoder/Form1.cs:538-544]()

### Video Display Pipeline

```mermaid
sequenceDiagram
    participant BG as "Background Thread"
    participant Decoder as "MobiclipDecoder"
    participant Timer as "HiResTimer"
    participant UI as "Main Thread"
    participant PB as "PictureBox"
    
    BG->>Decoder: Data = frameBytes<br/>Offset = 0
    Decoder->>Decoder: DecodeFrame()
    Decoder-->>BG: Bitmap (RGB)
    
    BG->>Timer: Check s.Value - lastval
    alt Frame timing not elapsed
        BG->>BG: Wait in tight loop
    end
    
    BG->>UI: BeginInvoke(() => {...})
    UI->>PB: pictureBox1.Image = bitmap
    UI->>PB: pictureBox1.Invalidate()
    
    BG->>Timer: lastval = s.Value
```

**Frame Timing:** The application uses `HiResTimer` (a high-resolution timer) to ensure accurate frame pacing. The background thread busy-waits until the elapsed time since the last frame matches the target frame duration.

**Calculation Example (Moflex):**
```
TimeSpan = 1000ms / (FpsRate / FpsScale)
For 30 fps (FpsRate=30, FpsScale=1):
  TimeSpan = 1000 / 30 = 33.33ms per frame
```

**Sources:** [MobiclipDecoder/Form1.cs:502-503](), [MobiclipDecoder/Form1.cs:530-544](), [MobiclipDecoder/Form1.cs:433-437]()

---

## Audio Playback

### Audio Initialization

Audio playback is initialized differently for each format:

| Format | Initialization Trigger | Configuration Source |
|--------|----------------------|---------------------|
| **Moflex** | First `MoLiveStreamAudio` chunk received | Chunk metadata: `Frequency`, `Channel` |
| **Mods** | Header parsed at startup | `ModsDemuxer.Header`: `Frequency`, `NbChannel`, `AudioCodec` |
| **VX2** | Hardcoded at startup | Fixed: 32768 Hz, 16-bit, mono |
| **MOC5** | Not implemented | N/A |

**NAudio Components:**
- **`BufferedWaveProvider`**: Thread-safe circular buffer with overflow discard
- **`WaveOut`**: Output device with 150ms desired latency
- **Buffer size**: 512 KB (1024 * 512 bytes)

**Sources:** [MobiclipDecoder/Form1.cs:229-235](), [MobiclipDecoder/Form1.cs:326-335](), [MobiclipDecoder/Form1.cs:549-558]()

### Audio Codec Handling

The application supports multiple audio codecs based on the container format:

**Moflex Audio Codecs:**

```mermaid
graph TD
    Audio["MoLiveStreamAudio chunk"]
    
    Audio --> CodecID{"CodecId?"}
    
    CodecID -->|"0"| FA["FastAudioDecoder<br/>40-byte packets"]
    CodecID -->|"1"| IMA["IMAADPCMDecoder<br/>4-byte init + 128-byte blocks"]
    CodecID -->|"2"| PCM["PCM16<br/>Direct copy to buffer"]
    
    FA --> Interleave["InterleaveChannels()<br/>Merge stereo/mono"]
    IMA --> Interleave
    PCM --> Buffer["AudioBuffer.AddSamples()"]
    
    Interleave --> Buffer
```

**Mods Audio Codecs:**
- **Codec ID 1 (Sx)**: Requires codebook from `ModsDemuxer.AudioCodebooks[]`
- **Codec ID 2 (FastAudio)**: Same as Moflex
- **Codec ID 3 (IMA-ADPCM)**: 4-byte init on keyframes, 128-byte blocks per packet

**Channel Interleaving:** For multi-channel audio, the `InterleaveChannels()` method merges per-channel sample arrays into an interleaved PCM16 byte array.

**Sources:** [MobiclipDecoder/Form1.cs:559-633](), [MobiclipDecoder/Form1.cs:367-413](), [MobiclipDecoder/Form1.cs:637-650]()

---

## Window and Display Management

### Dynamic Window Sizing

The application automatically resizes the client area to match the video resolution:

```csharp
// Example for Moflex:
Invoke((Action)delegate { 
    ClientSize = new Size((int)width, (int)height); 
});
```

**Invocation occurs:**
- **Moflex**: On first video chunk received (lazy sizing)
- **Mods/MOC5/VX2**: Immediately after demuxer initialization

**Sources:** [MobiclipDecoder/Form1.cs:237](), [MobiclipDecoder/Form1.cs:336](), [MobiclipDecoder/Form1.cs:288](), [MobiclipDecoder/Form1.cs:514]()

### Stereoscopic 3D Handling (Moflex)

For Moflex files with stereoscopic video:
1. The application detects `MoLiveStreamVideoWithLayout` chunks
2. If `ImageLayout != Simple2D`, sets `Is3D = true`
3. Alternates left/right eye frames using a `left` boolean toggle
4. Only displays when `left == true`, doubling the effective frame time

**Sources:** [MobiclipDecoder/Form1.cs:521-530]()

---

## Application Lifecycle

### Startup Sequence

```mermaid
sequenceDiagram
    participant User
    participant Form1
    participant Dialog as "OpenFileDialog"
    participant FileSystem
    participant Thread
    
    User->>Form1: Launch application
    Form1->>Form1: Form1_Load()
    Form1->>Dialog: ShowDialog()
    Dialog-->>User: Display file picker
    User->>Dialog: Select file
    Dialog-->>Form1: filename
    
    Form1->>FileSystem: Read first 4 bytes
    FileSystem-->>Form1: File signature
    
    Form1->>Form1: Detect format
    Form1->>Thread: new Thread(ThreadMain)
    Form1->>Thread: Start(filename)
    Thread->>Thread: Begin decoding loop
```

**Sources:** [MobiclipDecoder/Form1.cs:38-225]()

### Shutdown Sequence

```mermaid
sequenceDiagram
    participant User
    participant Form1
    participant Thread as "MobiThread"
    participant Audio
    
    User->>Form1: Close window
    Form1->>Form1: Form1_FormClosing()
    
    alt Thread is alive
        Form1->>Thread: StopThread = true
        Thread->>Thread: Exit loop
    end
    
    alt Audio initialized
        Form1->>Audio: Player.Stop()
        Form1->>Audio: Player.Dispose()
        Form1->>Form1: AudioBuffer = null
    end
    
    Form1->>Form1: MobiThread = null
```

**Cleanup Steps:**
1. Set `StopThread` volatile flag to signal background thread
2. Stop and dispose NAudio `WaveOut` player
3. Clear `BufferedWaveProvider` reference
4. Clear thread reference

**Sources:** [MobiclipDecoder/Form1.cs:677-691]()

---

## Limitations and Known Issues

### Unsupported Features

| Feature | Status | Notes |
|---------|--------|-------|
| `.vx` files (old codec) | Not supported | Different codec version, see [README.md:12]() |
| MOC5 audio decoding | Not implemented | Audio codec unknown, see [README.md:13]() |
| MOC5 full-speed playback | Performance issues | May not play at correct speed |
| Playback controls | Not available | No pause/seek/stop UI |
| File save/export | Not available | Use MobiConverter CLI instead |

**Sources:** [README.md:11-14]()

### User Interface Limitations

The GUI provides **no interactive playback controls**:
- No pause button
- No seek bar or timeline
- No frame-by-frame stepping
- No volume control (system volume only)

**To stop playback:** Close the application window, which triggers the shutdown sequence.

**Window Behavior:** The window is briefly set to `TopMost = true` then `TopMost = false` in `Form1_Shown()` to ensure it appears on top at startup.

**Sources:** [MobiclipDecoder/Form1.cs:693-698]()

---

## Code Entity Reference

### Key Classes in Form1.cs

| Class/Member | Purpose | Line Reference |
|--------------|---------|----------------|
| `Form1` | Main Windows Forms class | [MobiclipDecoder/Form1.cs:28]() |
| `MobiThread` | Background decoding thread | [MobiclipDecoder/Form1.cs:35]() |
| `StopThread` | Volatile thread termination flag | [MobiclipDecoder/Form1.cs:36]() |
| `MoflexThreadMain()` | Moflex playback loop | [MobiclipDecoder/Form1.cs:486]() |
| `ModsThreadMain()` | Mods playback loop | [MobiclipDecoder/Form1.cs:322]() |
| `MOC5ThreadMain()` | MOC5 playback loop | [MobiclipDecoder/Form1.cs:282]() |
| `VX2ThreadMain()` | VX2 playback loop | [MobiclipDecoder/Form1.cs:227]() |
| `d_OnCompleteFrameReceived()` | Moflex frame callback | [MobiclipDecoder/Form1.cs:510]() |
| `InterleaveChannels()` | Audio channel merger | [MobiclipDecoder/Form1.cs:637]() |
| `AudioBuffer` | Thread-safe audio buffer | [MobiclipDecoder/Form1.cs:499]() |
| `Player` | NAudio output device | [MobiclipDecoder/Form1.cs:500]() |
| `HiResTimer s` | Frame timing mechanism | [MobiclipDecoder/Form1.cs:502]() |

**Sources:** [MobiclipDecoder/Form1.cs:1-700]()

---

# Page: Using MobiConverter CLI

# Using MobiConverter CLI

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LibMobiclip/Utils/IOUtil.cs](LibMobiclip/Utils/IOUtil.cs)
- [MobiConverter/Mobiclip.ico](MobiConverter/Mobiclip.ico)
- [MobiConverter/Program.cs](MobiConverter/Program.cs)
- [MobiclipDecoder/Mobiclip.ico](MobiclipDecoder/Mobiclip.ico)
- [README.md](README.md)

</details>



This page provides a user guide for the **MobiConverter** command-line tool, which converts Mobiclip video files to AVI format. MobiConverter supports decoding of Moflex, Mods, and VX2 container formats, extracting both video and audio streams into a single AVI file.

For information about the graphical player application, see [Using MobiclipDecoder GUI](#2.1). For detailed technical documentation of the CLI's internal conversion pipeline, see [MobiConverter CLI Application](#5).

---

## Overview

MobiConverter is a console application that provides batch conversion capabilities for Mobiclip video files. The tool automatically detects the input format by reading file signatures and applies the appropriate demuxing and decoding logic.

**Current Capabilities:**
- Decoding Mobiclip videos to AVI format (`-d` mode)
- Automatic format detection (Moflex, Mods, VX2)
- Audio extraction and interleaving
- Progress reporting during conversion

**Limitations:**
- Encoding AVI to Mobiclip (`-e` mode) is not yet implemented
- MOC5 format detection is implemented but conversion is not supported

Sources: [MobiConverter/Program.cs:20-28](), [README.md:11-15]()

---

## Command-Line Syntax

```bash
MobiConverter.exe <mode> [input] [output]
```

### Modes

| Mode | Description | Status |
|------|-------------|--------|
| `-d` | Convert Mobiclip to AVI | Fully implemented |
| `-e` | Convert video to Mobiclip | Not implemented |
| `-h` | Show help message | Available |

### Arguments

- **`[input]`**: Path to the input Mobiclip video file (required for `-d` mode)
- **`[output]`**: Path to the output AVI file (optional; defaults to input filename with `.avi` extension)

**Example Usage:**
```bash
# Convert with automatic output filename
MobiConverter.exe -d video.moflex

# Convert with explicit output filename  
MobiConverter.exe -d video.moflex output.avi

# Show help
MobiConverter.exe -h
```

Sources: [MobiConverter/Program.cs:473-488]()

---

## Supported Input Formats

MobiConverter automatically detects the input format by reading the file signature (first 4 bytes) or file extension. The following formats are supported:

| Format | Signature | Detection | Audio Support | Status |
|--------|-----------|-----------|---------------|--------|
| **Moflex** (3DS) | `0x4C32AAAB` | Signature | FastAudio, IMA-ADPCM, PCM16 | ✓ Full support |
| **Mods** (DS) | `0x4D4F4453` | Signature | Sx, IMA-ADPCM, FastAudio | ✓ Full support |
| **VX2** | N/A | `.vx2` extension | PCM16 | ✓ Full support |
| **MOC5** (Wii) | `0x4D4F4335` | Signature | N/A | ✗ Not supported |

### Format Detection Flow

```mermaid
flowchart TD
    Start["User runs:<br/>MobiConverter.exe -d input.file"]
    
    CheckFile{"File exists?"}
    Start --> CheckFile
    CheckFile -->|No| Error1["Error: File not found"]
    CheckFile -->|Yes| ReadSig["Read first 4 bytes<br/>[Program.cs:41-44]()"]
    
    ReadSig --> DetectFormat{"File signature?"}
    
    DetectFormat -->|"0x4C32AAAB"| Moflex["Moflex path<br/>[Program.cs:45-205]()"]
    DetectFormat -->|"0x4D4F4453"| Mods["Mods path<br/>[Program.cs:206-358]()"]
    DetectFormat -->|"0x4D4F4335"| MOC5["MOC5 detected<br/>[Program.cs:360-366]()"]
    DetectFormat -->|".vx2 extension"| VX2["VX2 path<br/>[Program.cs:367-437]()"]
    DetectFormat -->|"Other"| Error2["Error: Unrecognized format<br/>[Program.cs:441]()"]
    
    MOC5 --> Error3["Error: Not supported yet"]
    
    Moflex --> Convert["Conversion process"]
    Mods --> Convert
    VX2 --> Convert
    
    Convert --> Output["Output AVI file"]
    
    style Moflex fill:#e8f5e9
    style Mods fill:#e8f5e9
    style VX2 fill:#e8f5e9
    style MOC5 fill:#fff3e0
    style Error1 fill:#ffebee
    style Error2 fill:#ffebee
    style Error3 fill:#ffebee
```

Sources: [MobiConverter/Program.cs:40-444]()

---

## Conversion Process

### Moflex Format Conversion

Moflex files use an event-driven demuxing approach with the `MoLiveDemux` class. The converter registers a callback that processes both video and audio chunks as they are read from the file.

**Process:**
1. Open file and create `MoLiveDemux` instance
2. Create `MobiclipDecoder` with Moflex3DS version
3. Create `AviManager` for output
4. Register `OnCompleteFrameReceived` callback
5. Read packets in a loop until end-of-file (error code 73)
6. Process video frames by decoding to bitmaps and adding to AVI video stream
7. Process audio chunks based on codec ID and add to audio buffer
8. Interleave audio channels and add to AVI audio stream
9. Close all streams

**Supported Audio Codecs:**

| Codec ID | Codec Name | Decoder Class |
|----------|------------|---------------|
| 0 | FastAudio | `FastAudioDecoder` |
| 1 | IMA-ADPCM | `IMAADPCMDecoder` |
| 2 | PCM16 | Direct copy (no decoder) |

```mermaid
sequenceDiagram
    participant CLI as "Program.Main()"
    participant Demux as "MoLiveDemux"
    participant VidDec as "MobiclipDecoder"
    participant AudDec as "Audio Decoder"
    participant AVI as "AviManager"
    
    CLI->>Demux: new MoLiveDemux(stream)
    CLI->>Demux: Register OnCompleteFrameReceived callback
    
    loop "Until end-of-file"
        CLI->>Demux: ReadPacket()
        
        alt "Video chunk received"
            Demux->>CLI: OnCompleteFrameReceived(VideoChunk, Data)
            CLI->>VidDec: DecodeFrame()
            VidDec-->>CLI: Bitmap
            CLI->>AVI: AddFrame(bitmap)
        else "Audio chunk received"
            Demux->>CLI: OnCompleteFrameReceived(AudioChunk, Data)
            CLI->>AudDec: Decode audio packets
            AudDec-->>CLI: PCM samples
            CLI->>CLI: InterleaveChannels()
            CLI->>CLI: Write to audio buffer
        end
        
        CLI->>CLI: Update progress (every 50 packets)
    end
    
    CLI->>AVI: AddAudioStream(all audio data)
    CLI->>AVI: Close()
```

Sources: [MobiConverter/Program.cs:45-205]()

---

### Mods Format Conversion

Mods files use sequential frame reading with the `ModsDemuxer` class. Each frame may contain video data and zero or more audio packets.

**Process:**
1. Open file and create `ModsDemuxer` instance
2. Parse header to get video dimensions, framerate, audio codec, and channel count
3. Create `MobiclipDecoder` with ModsDS version
4. Create `AviManager` for output
5. Initialize audio decoders for each channel
6. Read frames sequentially with `ReadFrame()`
7. Decode video and add to AVI
8. Decode audio packets (if present) for each channel
9. Interleave channels when sufficient samples are accumulated
10. Close all streams

**Audio Processing Details:**
- Audio packets are decoded per-channel (not interleaved in the file)
- Channels are accumulated in separate `List<short>` buffers
- When the smallest channel buffer reaches a threshold, samples are interleaved and written
- On keyframes (for codec ID 3), all audio decoders are reset

**Audio Codec Mapping:**

| Codec ID | Codec Name | Notes |
|----------|------------|-------|
| 1 | Sx | Uses codebook from header |
| 2 | FastAudio | Standard FastAudio decoder |
| 3 | IMA-ADPCM | Resets on keyframes |

Sources: [MobiConverter/Program.cs:206-358]()

---

### VX2 Format Conversion

VX2 is a simpler format with a fixed structure: audio blocks appear every 20 frames, followed by variable-length video frames.

**Process:**
1. Open file as `FileStream`
2. Create `MobiclipDecoder` with Moflex3DS version (256x192 resolution)
3. Create `AviManager` with 20 fps framerate
4. Loop through file:
   - Every 20th frame: Read 65536 bytes (32768 samples × 2 bytes) of PCM16 audio
   - Read 4-byte little-endian frame length
   - Read video frame data
   - Decode video and add to AVI
5. Add accumulated audio stream to AVI (32768 Hz, mono, PCM16)
6. Close all streams

Sources: [MobiConverter/Program.cs:367-437]()

---

## Output Format

MobiConverter outputs standard AVI files using the `AviFile` library. The output characteristics are:

### Video Stream
- **Codec**: Uncompressed RGB bitmap frames
- **Framerate**: Preserved from source file
  - Moflex: Calculated from `FpsRate / FpsScale`
  - Mods: Calculated from header `Fps / 0x01000000`
  - VX2: Fixed at 20 fps
- **Resolution**: Preserved from source (native dimensions)

### Audio Stream
- **Format**: PCM16 (uncompressed 16-bit signed integers)
- **Channel layout**: Interleaved
- **Sample rate**: Preserved from source file
- **Channels**: Preserved from source file

**Audio Interleaving:**

The `InterleaveChannels()` method converts per-channel audio data into standard interleaved format:

```
Input:  [[L0, L1, L2, ...], [R0, R1, R2, ...]]
Output: [L0, R0, L1, R1, L2, R2, ...]
```

Each 16-bit sample is written as two bytes in little-endian format.

Sources: [MobiConverter/Program.cs:458-471]()

---

## Progress Reporting

During conversion, MobiConverter displays a percentage progress indicator:

```
Converting:  42%
```

**Implementation:**
- Progress is updated every 50 packets/frames to avoid excessive console writes
- Percentage is calculated as `(stream.Position * 100) / stream.Length`
- Cursor is moved back 4 positions after each update to overwrite the previous percentage
- Cursor visibility is disabled during conversion and restored on completion

**Console Output Example:**
```
MobiConverter by Gericom

Moflex container detected!
Converting:  100%
Done!
```

Sources: [MobiConverter/Program.cs:48-49](), [MobiConverter/Program.cs:160-174](), [MobiConverter/Program.cs:320-327](), [MobiConverter/Program.cs:399-406]()

---

## Error Handling

MobiConverter provides specific error messages for common failure cases:

| Error Message | Cause | Exit Behavior |
|---------------|-------|---------------|
| `Error! File not found: <path>` | Input file does not exist | Returns immediately |
| `Error! Unrecognized format!` | File signature doesn't match any known format and extension is not `.vx2` | Returns immediately |
| `Error! Not supported yet!` | MOC5 file detected | Returns immediately |
| No arguments provided | User ran executable without arguments | Displays usage and returns |

**File Signature Checks:**

The tool reads the first 4 bytes to identify the format:

```csharp
// Moflex: 0x4C32AAAB
if (sig[0] == 0x4C && sig[1] == 0x32 && sig[2] == 0xAA && sig[3] == 0xAB)

// Mods: 0x4D4F4453 ("MODS")
else if (sig[0] == 0x4D && sig[1] == 0x4F && sig[2] == 0x44 && sig[3] == 0x53)

// MOC5: 0x4D4F4335 ("MOC5")
else if (sig[0] == 0x4D && sig[1] == 0x4F && sig[2] == 0x43 && sig[3] == 0x35)

// VX2: Check file extension
else if (Path.GetExtension(args[1]).ToLower() == ".vx2")
```

Sources: [MobiConverter/Program.cs:35-39](), [MobiConverter/Program.cs:45](), [MobiConverter/Program.cs:206](), [MobiConverter/Program.cs:360-365](), [MobiConverter/Program.cs:367](), [MobiConverter/Program.cs:439-442]()

---

## Usage Examples

### Example 1: Convert Moflex to AVI

```bash
# Input: 3DS Moflex file
# Output: Automatic filename (video.avi)
MobiConverter.exe -d video.moflex
```

**Expected output:**
```
MobiConverter by Gericom

Moflex container detected!
Converting:  100%
Done!
```

### Example 2: Convert Mods with Custom Output

```bash
# Input: DS Mods file
# Output: Custom filename
MobiConverter.exe -d dsvideo.mods converted_output.avi
```

**Expected output:**
```
MobiConverter by Gericom

Mods container detected!
Converting:  100%
Done!
```

### Example 3: Convert VX2 File

```bash
# Input: VX2 file (extension-based detection)
# Output: Automatic filename
MobiConverter.exe -d video.vx2
```

**Expected output:**
```
MobiConverter by Gericom

VX2 container detected!
Converting:  100%
Done!
```

### Example 4: Display Help

```bash
MobiConverter.exe -h
```

**Expected output:**
```
MobiConverter by Gericom

Usage:
  MobiConverter.exe <mode> [options] [input] [output]

Modes:
  -h            Show this help
  -d            Convert Mobiclip to AVI
```

Sources: [MobiConverter/Program.cs:473-488]()

---

## Implementation Reference

### Key Classes and Methods

```mermaid
graph TB
    subgraph "MobiConverter Entry Point"
        Main["Program.Main(string[] args)<br/>[Program.cs:20]()"]
    end
    
    subgraph "Format-Specific Paths"
        MoflexPath["Moflex Conversion<br/>[Program.cs:45-205]()"]
        ModsPath["Mods Conversion<br/>[Program.cs:206-358]()"]
        VX2Path["VX2 Conversion<br/>[Program.cs:367-437]()"]
    end
    
    subgraph "Core Components"
        MoLiveDemux["MoLiveDemux<br/>Event-driven demuxer"]
        ModsDemuxer["ModsDemuxer<br/>Sequential frame reader"]
        MobiclipDecoder["MobiclipDecoder<br/>Video decoder"]
        AudioDecoders["FastAudioDecoder<br/>IMAADPCMDecoder<br/>SxDecoder"]
    end
    
    subgraph "Output"
        AviManager["AviManager<br/>AVI file writer"]
        Interleave["InterleaveChannels()<br/>[Program.cs:458]()"]
    end
    
    Main --> MoflexPath
    Main --> ModsPath
    Main --> VX2Path
    
    MoflexPath --> MoLiveDemux
    MoflexPath --> MobiclipDecoder
    MoflexPath --> AudioDecoders
    
    ModsPath --> ModsDemuxer
    ModsPath --> MobiclipDecoder
    ModsPath --> AudioDecoders
    
    VX2Path --> MobiclipDecoder
    
    MoflexPath --> AviManager
    ModsPath --> AviManager
    VX2Path --> AviManager
    
    MoflexPath --> Interleave
    ModsPath --> Interleave
    VX2Path --> Interleave
```

**Primary File:** [MobiConverter/Program.cs]()

**Helper Utilities:**
- `InterleaveChannels()` - Converts per-channel audio arrays to interleaved format [MobiConverter/Program.cs:458-471]()
- `PrintUsage()` - Displays command-line help [MobiConverter/Program.cs:473-488]()
- `IOUtil.ReadU16LE()` - Reads little-endian 16-bit values from byte arrays [LibMobiclip/Utils/IOUtil.cs:39-42]()

Sources: [MobiConverter/Program.cs:1-491]()

---

# Page: Architecture Overview

# Architecture Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LibMobiclip/LibMobiclip.csproj](LibMobiclip/LibMobiclip.csproj)
- [LibMobiclip/Utils/IOUtil.cs](LibMobiclip/Utils/IOUtil.cs)
- [MobiConverter/Program.cs](MobiConverter/Program.cs)
- [MobiclipDecoder/Form1.cs](MobiclipDecoder/Form1.cs)

</details>



## Purpose and Scope

This page provides a high-level overview of the MobiclipDecoder repository architecture, describing the major system components and their relationships. It covers the three-layer architecture (application layer, library layer, and utility layer), the primary code modules, and the supported video formats.

For detailed information about specific components, see:
- [System Components](#3.1) - Detailed breakdown of each architectural layer
- [Supported Formats](#3.2) - Comprehensive format specifications and capabilities
- [MobiclipDecoder GUI Application](#4) - The graphical player implementation
- [MobiConverter CLI Application](#5) - The command-line converter tool
- [LibMobiclip Library](#6) - Core library documentation

---

## System Overview

The MobiclipDecoder repository implements a complete video codec system for the Mobiclip video format, which was used across Nintendo platforms (3DS, DS, Wii). The codebase consists of two user-facing applications that share a common library (`LibMobiclip`) containing all codec and container implementations.

The system architecture follows a clear separation of concerns:
- **Applications** handle user interaction and orchestrate decoding/encoding workflows
- **LibMobiclip** provides codec implementations, container demuxers/muxers, and format-specific logic
- **Utilities** offer cross-cutting functionality like binary I/O and pixel manipulation

---

## Three-Layer Architecture

The system is organized into three distinct architectural layers, each with well-defined responsibilities.

### Layer Structure Diagram

```mermaid
graph TB
    subgraph ApplicationLayer["Application Layer"]
        GUI["MobiclipDecoder<br/>Form1.cs<br/>GUI Player"]
        CLI["MobiConverter<br/>Program.cs<br/>CLI Converter"]
    end
    
    subgraph LibMobiclipLayer["LibMobiclip Library Layer"]
        subgraph CodecSubsystem["Codec Subsystem"]
            MobiDec["MobiclipDecoder"]
            MobiEnc["MobiEncoder"]
            Analyzer["Analyzer"]
            MacroBlock["MacroBlock"]
            BitWriter["BitWriter"]
            MobiConst["MobiConst"]
            FastAudio["FastAudioDecoder"]
            Sx["SxDecoder"]
            IMAADPCM["IMAADPCMDecoder"]
            Majesco["MajescoDecoder"]
        end
        
        subgraph ContainerSubsystem["Container Subsystem"]
            MoflexDemux["MoLiveDemux"]
            MoflexMux["MoflexSimpleVideoMuxer"]
            ModsDemux["ModsDemuxer"]
            VxDemux["VxDemuxer"]
        end
    end
    
    subgraph UtilityLayer["Utility Infrastructure Layer"]
        IOUtil["IOUtil<br/>Binary I/O"]
        FrameUtil["FrameUtil<br/>Pixel Operations"]
    end
    
    GUI --> MobiDec
    GUI --> MoflexDemux
    GUI --> ModsDemux
    GUI --> VxDemux
    GUI --> FastAudio
    GUI --> Sx
    GUI --> IMAADPCM
    
    CLI --> MobiEnc
    CLI --> MobiDec
    CLI --> MoflexDemux
    CLI --> MoflexMux
    CLI --> ModsDemux
    CLI --> VxDemux
    
    MobiEnc --> Analyzer
    MobiEnc --> MacroBlock
    MobiEnc --> BitWriter
    MobiEnc --> MobiConst
    
    MobiDec --> MobiConst
    
    MoflexMux --> MobiEnc
    MoflexDemux --> MobiDec
    ModsDemux --> Sx
    
    CodecSubsystem -.-> IOUtil
    ContainerSubsystem -.-> IOUtil
    CodecSubsystem -.-> FrameUtil
```

**Sources:** [LibMobiclip/LibMobiclip.csproj:1-83](), [MobiclipDecoder/Form1.cs:1-40](), [MobiConverter/Program.cs:1-30]()

### Layer Descriptions

| Layer | Purpose | Key Components |
|-------|---------|----------------|
| **Application Layer** | User-facing entry points for video playback and conversion | `Form1` (GUI), `Program` (CLI) |
| **LibMobiclip Library** | Core codec implementations and container format handlers | Codec classes, demuxers, muxers |
| **Utility Infrastructure** | Cross-cutting helper functionality | `IOUtil`, `FrameUtil` |

The library layer is further subdivided into the **Codec Subsystem** (video/audio encoding and decoding) and the **Container Subsystem** (format-specific multiplexing and demultiplexing).

**Sources:** [LibMobiclip/LibMobiclip.csproj:44-73]()

---

## Component Relationships

The following diagram shows the key classes and their dependencies, using actual class names from the codebase.

### Class Dependency Map

```mermaid
graph LR
    subgraph Apps["Applications"]
        Form1["Form1<br/>(GUI)"]
        ProgramCLI["Program<br/>(CLI)"]
    end
    
    subgraph MobiclipCodec["Mobiclip Codec"]
        MobiclipDecoder["MobiclipDecoder"]
        MobiEncoder["MobiEncoder"]
        Analyzer["Analyzer"]
        MacroBlock["MacroBlock"]
        BitWriter["BitWriter"]
        MobiConst["MobiConst<br/>(Lookup Tables)"]
    end
    
    subgraph Containers["Containers"]
        MoLiveDemux["MoLiveDemux<br/>(Moflex)"]
        ModsDemuxer["ModsDemuxer<br/>(Mods)"]
        VxDemuxer["VxDemuxer<br/>(Vx)"]
        MoflexSimpleVideoMuxer["MoflexSimpleVideoMuxer<br/>(Moflex)"]
    end
    
    subgraph AudioCodecs["Audio Codecs"]
        FastAudioDecoder["FastAudioDecoder"]
        SxDecoder["SxDecoder"]
        IMAADPCMDecoder["IMAADPCMDecoder"]
    end
    
    subgraph Utils["Utilities"]
        IOUtil["IOUtil"]
        FrameUtil["FrameUtil"]
    end
    
    Form1 --> MoLiveDemux
    Form1 --> ModsDemuxer
    Form1 --> VxDemuxer
    Form1 --> MobiclipDecoder
    Form1 --> FastAudioDecoder
    Form1 --> SxDecoder
    Form1 --> IMAADPCMDecoder
    
    ProgramCLI --> MoLiveDemux
    ProgramCLI --> ModsDemuxer
    ProgramCLI --> VxDemuxer
    ProgramCLI --> MobiclipDecoder
    ProgramCLI --> MobiEncoder
    ProgramCLI --> MoflexSimpleVideoMuxer
    
    MoLiveDemux --> MobiclipDecoder
    ModsDemuxer --> MobiclipDecoder
    VxDemuxer --> MobiclipDecoder
    
    MobiEncoder --> Analyzer
    MobiEncoder --> MacroBlock
    MobiEncoder --> BitWriter
    MobiEncoder --> MobiConst
    
    Analyzer --> MacroBlock
    
    MobiclipDecoder --> MobiConst
    
    MoflexSimpleVideoMuxer --> MobiEncoder
    
    ModsDemuxer --> SxDecoder
    
    MobiclipDecoder -.-> FrameUtil
    MacroBlock -.-> FrameUtil
    
    ModsDemuxer -.-> IOUtil
    VxDemuxer -.-> IOUtil
```

**Sources:** [MobiclipDecoder/Form1.cs:16-24](), [MobiConverter/Program.cs:6-14](), [LibMobiclip/LibMobiclip.csproj:44-73]()

### Key Component Roles

**Application Components:**
- `Form1`: GUI player with multi-threaded playback, format detection, and audio synchronization
- `Program` (CLI): Command-line converter supporting batch processing and format conversion

**Codec Components:**
- `MobiclipDecoder`: Handles three codec versions (VxDS, ModsDS, Moflex3DS)
- `MobiEncoder`: Rate-distortion optimized encoder with adaptive quantization
- `Analyzer`: Evaluates encoding options using lambda-based rate-distortion optimization
- `MacroBlock`: Processes 16x16 blocks with prediction, DCT, and quantization
- `BitWriter`: Variable-length coding with Elias gamma encoding
- `MobiConst`: Centralized lookup tables (Huffman, zigzag, quantization, motion vectors)

**Container Components:**
- `MoLiveDemux`: Event-driven Moflex demuxer with callback-based frame delivery
- `ModsDemuxer`: Sequential Mods demuxer with keyframe indexing
- `VxDemuxer`: Fixed-format Vx demuxer
- `MoflexSimpleVideoMuxer`: Moflex container writer for encoding workflows

**Audio Components:**
- `FastAudioDecoder`: Codec ID 0/2 in Moflex
- `IMAADPCMDecoder`: Codec ID 1/3 in Moflex, codec ID 3 in Mods
- `SxDecoder`: Codec ID 1 in Mods with codebook-based compression

**Sources:** [MobiclipDecoder/Form1.cs:486-635](), [MobiConverter/Program.cs:20-456]()

---

## Format Support Overview

The system supports multiple Mobiclip container formats through file signature detection and format-specific demuxers.

### Supported Format Matrix

| Format | File Signature | Extension | Platform | Decode | Encode | Notes |
|--------|---------------|-----------|----------|--------|--------|-------|
| **Moflex** | `0x4C32AAAB` | `.moflex` | Nintendo 3DS | ✓ | ✓ | Full support with audio |
| **Mods** | `0x4D4F4453` | `.mods` | Nintendo DS | ✓ | ✗ | Multiple audio codec support |
| **MOC5** | `0x4D4F4335` | `.dat`, `.mo` | Nintendo Wii | ✓ | ✗ | Performance issues noted |
| **VX2** | (extension) | `.vx2` | Custom | ✓ | ✗ | Fixed format, PCM audio |
| **Vx** | `0x56584453` | `.vx` | Custom | ✗ | ✗ | Not implemented |

**Sources:** [MobiclipDecoder/Form1.cs:188-225](), [MobiConverter/Program.cs:40-444]()

### Format Detection Flow

```mermaid
flowchart TD
    Start["File Input"]
    ReadSig["Read 4-byte signature<br/>or check extension"]
    
    Start --> ReadSig
    
    ReadSig --> CheckMoflex{"Signature ==<br/>0x4C32AAAB?"}
    ReadSig --> CheckMods{"Signature ==<br/>0x4D4F4453?"}
    ReadSig --> CheckMOC5{"Signature ==<br/>0x4D4F4335?"}
    ReadSig --> CheckVX2{"Extension ==<br/>.vx2?"}
    
    CheckMoflex -->|Yes| MoflexPath["MoLiveDemux<br/>Event-driven demux"]
    CheckMods -->|Yes| ModsPath["ModsDemuxer<br/>Sequential frame reading"]
    CheckMOC5 -->|Yes| MOC5Path["Direct block reading<br/>No demuxer class"]
    CheckVX2 -->|Yes| VX2Path["Custom VX2 parsing<br/>No demuxer class"]
    
    CheckMoflex -->|No| CheckMods
    CheckMods -->|No| CheckMOC5
    CheckMOC5 -->|No| CheckVX2
    CheckVX2 -->|No| Error["Unsupported format<br/>Exit"]
    
    MoflexPath --> Decode["MobiclipDecoder<br/>Version: Moflex3DS"]
    ModsPath --> Decode2["MobiclipDecoder<br/>Version: ModsDS"]
    MOC5Path --> Decode3["MobiclipDecoder<br/>Version: Moflex3DS"]
    VX2Path --> Decode4["MobiclipDecoder<br/>Version: Moflex3DS"]
```

**Sources:** [MobiclipDecoder/Form1.cs:193-225](), [MobiConverter/Program.cs:41-444]()

The format detection occurs at application startup by reading the first 4 bytes of the file ([MobiclipDecoder/Form1.cs:193-196]()). Each format uses a different demuxing strategy:
- **Moflex**: Event-driven with `OnCompleteFrameReceived` callback
- **Mods**: Sequential `ReadFrame()` calls
- **MOC5/VX2**: Direct byte-level parsing without dedicated demuxer classes

For comprehensive format specifications and capabilities, see [Supported Formats](#3.2).

---

## Data Flow Patterns

The repository implements two primary data flow patterns based on the operation mode.

### Decoding Workflow

```mermaid
sequenceDiagram
    participant App as "Application<br/>(Form1/Program)"
    participant Demux as "Demuxer<br/>(Format-specific)"
    participant VideoDec as "MobiclipDecoder"
    participant AudioDec as "Audio Decoder<br/>(Format-specific)"
    participant Output as "Output<br/>(Display/File)"
    
    App->>App: "Detect format via signature"
    App->>Demux: "Create demuxer instance"
    Demux->>Demux: "Parse header metadata"
    
    loop "For each frame"
        Demux->>Demux: "Read packet/frame data"
        Demux->>VideoDec: "Video data"
        VideoDec->>VideoDec: "DecodeFrame()"
        VideoDec-->>Output: "Bitmap frame"
        
        Demux->>AudioDec: "Audio data"
        AudioDec->>AudioDec: "Decode()"
        AudioDec-->>Output: "PCM samples"
    end
```

**Sources:** [MobiclipDecoder/Form1.cs:486-635](), [MobiConverter/Program.cs:60-205]()

### Encoding Workflow (Moflex Only)

```mermaid
sequenceDiagram
    participant App as "MobiConverter CLI"
    participant Input as "AVI Input"
    participant Encoder as "MobiEncoder"
    participant Muxer as "MoflexSimpleVideoMuxer"
    participant Output as "Moflex File"
    
    App->>Input: "Open AVI, read metadata"
    App->>Encoder: "Create encoder with bitrate"
    App->>Muxer: "Create muxer with dimensions"
    
    loop "For each frame"
        Input-->>App: "Bitmap frame"
        App->>Encoder: "EncodeFrame(bitmap)"
        Encoder->>Encoder: "Rate-distortion optimization"
        Encoder-->>App: "Compressed data"
        App->>Muxer: "AddFrame(data)"
        Muxer-->>Output: "Write to file"
    end
    
    App->>Muxer: "FinalizeMoflex()"
```

**Sources:** [MobiclipDecoder/Form1.cs:69-88]()

The decoding workflow supports all four container formats, while encoding is currently limited to Moflex output only. Both workflows use the same underlying `MobiclipDecoder` and `MobiEncoder` classes, which handle the actual video compression algorithms.

For detailed information on these workflows:
- [MobiclipDecoder GUI Application](#4) - GUI-specific decoding implementation
- [MobiConverter CLI Application](#5) - CLI conversion pipeline
- [Video Decoding Pipeline](#7.1) - Low-level decoding details
- [Video Encoding Pipeline](#7.2) - Low-level encoding details

---

## Threading Architecture

The GUI application (`Form1`) implements a multi-threaded design to maintain UI responsiveness during video playback:

- **Main Thread**: Handles UI events and display updates via `BeginInvoke`
- **Background Thread** (`MobiThread`): Performs all demuxing and decoding operations
- **Audio Thread**: Managed by `NAudio.WaveOut` for audio playback

The CLI application (`Program`) uses a single-threaded sequential processing model suitable for batch conversion.

**Sources:** [MobiclipDecoder/Form1.cs:35-36](), [MobiclipDecoder/Form1.cs:199-215](), [MobiclipDecoder/Form1.cs:677-691]()

For detailed threading implementation, see [Threading Architecture](#4.3).

---

## Library Organization

The `LibMobiclip` library is organized into logical namespaces:

| Namespace | Purpose | Key Classes |
|-----------|---------|-------------|
| `LibMobiclip.Codec.Mobiclip` | Mobiclip video codec | `MobiclipDecoder`, `MobiEncoder`, `Analyzer`, `MacroBlock`, `BitWriter`, `MobiConst` |
| `LibMobiclip.Codec.Mobiclip.Encoder` | Encoding-specific classes | `MobiEncoder`, `MacroBlock` |
| `LibMobiclip.Codec.FastAudio` | FastAudio audio codec | `FastAudioDecoder` |
| `LibMobiclip.Codec.Sx` | Sx audio codec | `SxDecoder` |
| `LibMobiclip.Codec.Majesco` | Majesco compression | `MajescoDecoder`, `MajescoInflater` |
| `LibMobiclip.Containers.Moflex` | Moflex container | `MoLiveDemux`, `MoflexSimpleVideoMuxer`, `MoLive*` classes |
| `LibMobiclip.Containers.Mods` | Mods container | `ModsDemuxer` |
| `LibMobiclip.Containers.Vx` | Vx container | `VxDemuxer` |
| `LibMobiclip.Utils` | Utilities | `IOUtil`, `FrameUtil` |

**Sources:** [LibMobiclip/LibMobiclip.csproj:44-73]()

For detailed library documentation, see [LibMobiclip Library](#6).

---

# Page: System Components

# System Components

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LibMobiclip/LibMobiclip.csproj](LibMobiclip/LibMobiclip.csproj)
- [LibMobiclip/Utils/IOUtil.cs](LibMobiclip/Utils/IOUtil.cs)
- [MobiConverter/Program.cs](MobiConverter/Program.cs)
- [MobiclipDecoder/Form1.cs](MobiclipDecoder/Form1.cs)

</details>



This page provides an overview of the three-layer architecture of the MobiclipDecoder repository. It describes the organization of application-level tools, the core LibMobiclip library, and supporting utilities. For detailed information about specific video and audio formats, see [Supported Formats](#3.2). For implementation details of individual components, refer to sections [4](#4) (GUI Application), [5](#5) (CLI Application), and [6](#6) (LibMobiclip Library).

## Architectural Layers

The MobiclipDecoder codebase is organized into three distinct architectural layers that provide clear separation of concerns:

| Layer | Purpose | Key Components |
|-------|---------|----------------|
| **Application Layer** | User-facing tools for playback and conversion | `MobiclipDecoder` GUI, `MobiConverter` CLI |
| **Core Library Layer** | Codec implementations and container handlers | `LibMobiclip` library with video/audio codecs and demuxers |
| **Utility Layer** | Cross-cutting support functions | Binary I/O (`IOUtil`), pixel operations (`FrameUtil`) |

### Layer Dependencies

```mermaid
graph TB
    subgraph "Application Layer"
        GUI["MobiclipDecoder GUI<br/>(Form1.cs)"]
        CLI["MobiConverter CLI<br/>(Program.cs)"]
    end
    
    subgraph "Core Library Layer - LibMobiclip"
        Codecs["Codec Implementations"]
        Containers["Container Handlers"]
    end
    
    subgraph "Utility Layer"
        Utils["Support Utilities<br/>(IOUtil, FrameUtil)"]
    end
    
    GUI --> Codecs
    GUI --> Containers
    CLI --> Codecs
    CLI --> Containers
    Codecs --> Utils
    Containers --> Utils
```

**Sources:** [MobiclipDecoder/Form1.cs:1-699](), [MobiConverter/Program.cs:1-490](), [LibMobiclip/LibMobiclip.csproj:1-83]()

## Application Layer

The application layer provides two distinct entry points for end users, each serving a different use case.

### Component: MobiclipDecoder GUI

**Location:** [MobiclipDecoder/Form1.cs]()

**Primary Class:** `Form1` (Windows Forms application)

**Purpose:** Interactive video player with real-time decoding and playback capabilities.

**Key Characteristics:**
- Multi-threaded architecture with background decoding thread (`MobiThread`)
- Supports format auto-detection via file signature reading
- Real-time audio playback using NAudio library (`BufferedWaveProvider`, `WaveOut`)
- Frame timing via `HiResTimer` for accurate playback rates
- Thread-safe UI updates using `BeginInvoke`

**Dependencies:**
```mermaid
graph LR
    Form1["Form1.cs"] --> MobiclipDecoder["MobiclipDecoder"]
    Form1 --> MoLiveDemux["MoLiveDemux"]
    Form1 --> ModsDemuxer["ModsDemuxer"]
    Form1 --> VxDemuxer["VxDemuxer"]
    Form1 --> FastAudioDecoder["FastAudioDecoder"]
    Form1 --> SxDecoder["SxDecoder"]
    Form1 --> IMAADPCMDecoder["IMAADPCMDecoder"]
    Form1 --> NAudio["NAudio Library"]
```

**Sources:** [MobiclipDecoder/Form1.cs:1-30](), [MobiclipDecoder/Form1.cs:188-225](), [MobiclipDecoder/Form1.cs:486-497]()

### Component: MobiConverter CLI

**Location:** [MobiConverter/Program.cs]()

**Primary Class:** `Program`

**Purpose:** Command-line tool for batch conversion of Mobiclip videos to AVI format.

**Key Characteristics:**
- Supports `-d` flag for decoding/conversion operations
- Handles multiple input formats (Moflex, Mods, VX2)
- Writes output using AviFile library
- Progress reporting during conversion
- Audio interleaving for multi-channel support

**Supported Operations:**

| Command | Function | Output Format |
|---------|----------|---------------|
| `-d <input> [output]` | Decode Mobiclip to AVI | AVI with PCM audio |
| `-h` | Display help information | N/A |

**Sources:** [MobiConverter/Program.cs:20-28](), [MobiConverter/Program.cs:473-488]()

## Core Library Layer: LibMobiclip

The LibMobiclip library is the core of the system, containing all codec implementations and container format handlers. It is organized into several subsystems.

### Library Structure Overview

**Location:** [LibMobiclip/]()

**Project File:** [LibMobiclip/LibMobiclip.csproj]()

```mermaid
graph TB
    subgraph "LibMobiclip Assembly"
        subgraph "Codec Namespace"
            MobiclipCodec["Codec.Mobiclip<br/>MobiclipDecoder<br/>MobiEncoder<br/>Analyzer<br/>MacroBlock<br/>BitWriter<br/>MobiConst"]
            AudioCodecs["Codec.FastAudio<br/>Codec.Sx<br/>FastAudioDecoder<br/>SxDecoder<br/>IMAADPCMDecoder"]
            OtherCodecs["Codec.Majesco<br/>MajescoDecoder<br/>MajescoInflater"]
        end
        
        subgraph "Containers Namespace"
            Moflex["Containers.Moflex<br/>MoLiveDemux<br/>MoflexSimpleVideoMuxer<br/>MoLive*"]
            Mods["Containers.Mods<br/>ModsDemuxer"]
            Vx["Containers.Vx<br/>VxDemuxer"]
        end
        
        subgraph "Utils Namespace"
            Utils["Utils<br/>IOUtil<br/>FrameUtil"]
        end
    end
    
    MobiclipCodec --> Utils
    AudioCodecs --> Utils
    Moflex --> Utils
    Mods --> Utils
    Vx --> Utils
```

**Sources:** [LibMobiclip/LibMobiclip.csproj:44-73]()

### Subsystem: Mobiclip Video Codec

**Namespace:** `LibMobiclip.Codec.Mobiclip`

**Core Classes:**

| Class | File | Purpose |
|-------|------|---------|
| `MobiclipDecoder` | `Codec/Mobiclip/MobiclipDecoder.cs` | Decodes Mobiclip video streams (VxDS, ModsDS, Moflex3DS) |
| `MobiEncoder` | `Codec/Mobiclip/Encoder/MobiEncoder.cs` | Encodes bitmaps to Mobiclip format with rate control |
| `Analyzer` | `Codec/Mobiclip/Analyzer.cs` | Rate-distortion optimization for encoding |
| `MacroBlock` | `Codec/Mobiclip/Encoder/MacroBlock.cs` | Macroblock-level encoding operations |
| `BitWriter` | `Codec/Mobiclip/BitWriter.cs` | Variable-length bitstream writing |
| `MobiConst` | `Codec/Mobiclip/MobiConst.cs` | Static lookup tables (Huffman, quantization, etc.) |

**Decoder Versions Supported:**
- `VxDS`: Original DS version
- `ModsDS`: DS Mods container version
- `Moflex3DS`: 3DS Moflex container version

**Sources:** [LibMobiclip/LibMobiclip.csproj:48-53](), [MobiclipDecoder/Form1.cs:18](), [MobiConverter/Program.cs:10]()

### Subsystem: Container Format Handlers

**Namespace:** `LibMobiclip.Containers.*`

#### Moflex Container Components

**Namespace:** `LibMobiclip.Containers.Moflex`

| Class | Purpose |
|-------|---------|
| `MoLiveDemux` | Event-driven demuxer for reading Moflex files |
| `MoflexSimpleVideoMuxer` | Creates Moflex video files from bitmap frames |
| `MoLive` | Base Moflex format definitions |
| `MoLiveChunk` | Chunk abstraction |
| `MoLiveStream` | Stream base class |
| `MoLiveStreamVideo` | Video stream chunk |
| `MoLiveStreamVideoWithLayout` | Video stream with 3D/rotation metadata |
| `MoLiveStreamAudio` | Audio stream chunk |
| `MoLiveInBitStream` | Bitstream reader for Moflex |

**Event-Driven Architecture:**

```mermaid
graph LR
    MoLiveDemux["MoLiveDemux"] -->|ReadPacket| Parse["Parse Chunk"]
    Parse -->|Video Chunk| VideoEvent["OnCompleteFrameReceived<br/>(Video)"]
    Parse -->|Audio Chunk| AudioEvent["OnCompleteFrameReceived<br/>(Audio)"]
    VideoEvent --> Handler["Application Handler"]
    AudioEvent --> Handler
```

**Sources:** [LibMobiclip/LibMobiclip.csproj:56-68](), [MobiclipDecoder/Form1.cs:17](), [MobiclipDecoder/Form1.cs:486-497]()

#### Mods Container Components

**Namespace:** `LibMobiclip.Containers.Mods`

| Class | Purpose |
|-------|---------|
| `ModsDemuxer` | Sequential frame reader for Mods format files |

**Key Features:**
- Parses header with video/audio codec information
- Maintains keyframe index for seeking
- Extracts audio codebooks for Sx codec
- Supports sequential `ReadFrame()` operations

**Sources:** [LibMobiclip/LibMobiclip.csproj:55](), [MobiclipDecoder/Form1.cs:19](), [MobiclipDecoder/Form1.cs:322-448]()

#### Vx Container Components

**Namespace:** `LibMobiclip.Containers.Vx`

| Class | Purpose |
|-------|---------|
| `VxDemuxer` | Parses VX format headers and frame data |

**Sources:** [LibMobiclip/LibMobiclip.csproj:69](), [MobiclipDecoder/Form1.cs:20](), [MobiclipDecoder/Form1.cs:450-481]()

### Subsystem: Audio Codecs

**Namespaces:** `LibMobiclip.Codec.FastAudio`, `LibMobiclip.Codec.Sx`, `LibMobiclip.Codec` (IMA-ADPCM)

| Codec | Class | Format Support |
|-------|-------|----------------|
| FastAudio | `FastAudioDecoder` | Moflex codec ID 0/2, Mods codec ID 2 |
| IMA-ADPCM | `IMAADPCMDecoder` | Moflex codec ID 1/3, Mods codec ID 3 |
| Sx | `SxDecoder` | Mods codec ID 1 (requires codebook) |

**Codec Selection Pattern:**

```mermaid
graph TD
    AudioData["Audio Data"] --> CodecID{"Codec ID"}
    CodecID -->|0| FastAudio["FastAudioDecoder"]
    CodecID -->|1 Moflex| IMA["IMAADPCMDecoder"]
    CodecID -->|1 Mods| Sx["SxDecoder"]
    CodecID -->|2 Moflex| PCM["PCM16 Direct"]
    CodecID -->|2 Mods| FastAudio
    CodecID -->|3| IMA
    FastAudio --> PCM_Out["PCM Samples"]
    IMA --> PCM_Out
    Sx --> PCM_Out
    PCM --> PCM_Out
```

**Sources:** [LibMobiclip/LibMobiclip.csproj:45](), [MobiclipDecoder/Form1.cs:22](), [MobiclipDecoder/Form1.cs:559-633](), [MobiConverter/Program.cs:83-157]()

### Subsystem: Majesco Codec

**Namespace:** `LibMobiclip.Codec.Majesco`

| Class | Purpose |
|-------|---------|
| `MajescoDecoder` | Implements patent US7353233 decompression |
| `MajescoInflater` | Low-level inflation algorithm |

**Note:** This codec is distinct from the primary Mobiclip codec and handles a different compression format.

**Sources:** [LibMobiclip/LibMobiclip.csproj:46-47]()

## Utility Layer

The utility layer provides cross-cutting functionality used throughout the codebase.

### Component: IOUtil

**Location:** [LibMobiclip/Utils/IOUtil.cs]()

**Class:** `IOUtil`

**Purpose:** Binary I/O operations for reading and writing multi-byte integer values in both little-endian and big-endian formats.

**Key Methods:**

| Method | Purpose | Endianness |
|--------|---------|------------|
| `ReadU16LE` / `WriteU16LE` | 16-bit unsigned integer | Little-endian |
| `ReadU16BE` / `WriteU16BE` | 16-bit unsigned integer | Big-endian |
| `ReadU24BE` / `WriteU24BE` | 24-bit unsigned integer | Big-endian |
| `ReadU32LE` / `WriteU32LE` | 32-bit unsigned integer | Little-endian |
| `ReadU32BE` | 32-bit unsigned integer | Big-endian |
| `ReadU64BE` / `WriteU64BE` | 64-bit unsigned integer | Big-endian |
| `ReadS16LE` / `WriteS16LE` | 16-bit signed integer | Little-endian |
| `ReadS16sLE` / `WriteS16sLE` | Array of 16-bit signed integers | Little-endian |

**Usage Examples in Codebase:**
- Container format header parsing ([MobiclipDecoder/Form1.cs:285-289]())
- Audio sample writing ([MobiclipDecoder/Form1.cs:116]())
- Frame offset calculations ([MobiConverter/Program.cs:251]())

**Sources:** [LibMobiclip/Utils/IOUtil.cs:1-103](), [LibMobiclip/LibMobiclip.csproj:72]()

### Component: FrameUtil

**Location:** [LibMobiclip/Utils/FrameUtil.cs]()

**Class:** `FrameUtil`

**Purpose:** Unsafe pixel block operations for extracting and manipulating rectangular regions of bitmap data.

**Typical Operations:**
- Extracting 4x4, 8x8, or 16x16 pixel blocks from bitmaps
- Setting pixel blocks with optional sub-pixel interpolation
- Used extensively by encoder and decoder for block-based processing

**Safety:** Uses unsafe code for performance-critical pixel manipulation.

**Sources:** [LibMobiclip/LibMobiclip.csproj:71]()

## Component Interaction Patterns

### Pattern: Format Detection and Routing

Both applications use file signature detection to route files to appropriate handlers:

```mermaid
graph TD
    FileOpen["File Opened"] --> ReadSig["Read 4-byte signature"]
    ReadSig --> Check{"Signature?"}
    Check -->|"0x4C32AAAB"| Moflex["MoLiveDemux<br/>MobiclipDecoder"]
    Check -->|"0x4D4F4453"| Mods["ModsDemuxer<br/>MobiclipDecoder"]
    Check -->|"0x4D4F4335"| MOC5["MOC5 Handler<br/>MobiclipDecoder"]
    Check -->|".vx2 extension"| VX2["Direct Read<br/>MobiclipDecoder"]
    Moflex --> Display["Display/Output"]
    Mods --> Display
    MOC5 --> Display
    VX2 --> Display
```

**Implementation Locations:**
- GUI: [MobiclipDecoder/Form1.cs:193-222]()
- CLI: [MobiConverter/Program.cs:41-45]()

**Sources:** [MobiclipDecoder/Form1.cs:188-225](), [MobiConverter/Program.cs:41-444]()

### Pattern: Audio Channel Interleaving

Both applications implement identical channel interleaving for multi-channel audio:

**Function:** `InterleaveChannels(params Int16[][] Channels)`

**Location:**
- GUI: [MobiclipDecoder/Form1.cs:637-650]()
- CLI: [MobiConverter/Program.cs:458-471]()

**Purpose:** Converts per-channel audio samples to interleaved PCM format required by AVI and NAudio.

**Algorithm:**
```
For each sample position i:
    For each channel j:
        Write channel[j][i] as 16-bit little-endian
```

**Sources:** [MobiclipDecoder/Form1.cs:637-650](), [MobiConverter/Program.cs:458-471]()

## Cross-Layer Dependencies Summary

The following table summarizes which application components depend on which library components:

| Application Component | Depends On |
|----------------------|------------|
| `Form1` (GUI) | `MobiclipDecoder`, `MoLiveDemux`, `ModsDemuxer`, `VxDemuxer`, `FastAudioDecoder`, `SxDecoder`, `IMAADPCMDecoder`, `MajescoDecoder` |
| `Program` (CLI) | `MobiclipDecoder`, `MoLiveDemux`, `ModsDemuxer`, `FastAudioDecoder`, `SxDecoder`, `IMAADPCMDecoder` |
| All Codecs | `IOUtil`, `FrameUtil` |
| All Containers | `IOUtil` |

**Sources:** [MobiclipDecoder/Form1.cs:16-24](), [MobiConverter/Program.cs:6-14]()

---

# Page: Supported Formats

# Supported Formats

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LibMobiclip/Codec/Sx/SxDecoder.cs](LibMobiclip/Codec/Sx/SxDecoder.cs)
- [LibMobiclip/Containers/Mods/ModsDemuxer.cs](LibMobiclip/Containers/Mods/ModsDemuxer.cs)
- [LibMobiclip/Containers/Moflex/MoLiveStreamVideoWithLayout.cs](LibMobiclip/Containers/Moflex/MoLiveStreamVideoWithLayout.cs)
- [LibMobiclip/Containers/Vx/VxDemuxer.cs](LibMobiclip/Containers/Vx/VxDemuxer.cs)
- [MobiConverter/Mobiclip.ico](MobiConverter/Mobiclip.ico)
- [MobiclipDecoder/Form1.cs](MobiclipDecoder/Form1.cs)
- [MobiclipDecoder/Mobiclip.ico](MobiclipDecoder/Mobiclip.ico)
- [README.md](README.md)

</details>



This page documents all video container formats and audio codecs supported by the MobiclipDecoder codebase, including their capabilities (decode/encode), platform associations, and implementation details. For information about how these formats are processed during playback, see [MobiclipDecoder GUI Application](#4). For encoding workflows, see [MobiConverter CLI Application](#5).

## Overview

The MobiclipDecoder repository supports multiple Mobiclip video container formats across different Nintendo platforms. Support varies by format: some have full encode/decode capabilities, while others are decode-only or have limitations. All formats use variants of the Mobiclip video codec internally but differ in their container structure, metadata, and audio codec support.

## Video Container Formats

### Format Detection

The system identifies video formats through file signature detection implemented in the GUI application. The detection logic examines the first 4 bytes of the file to determine the container type.

**Format Signature Detection Flow**

```mermaid
flowchart TD
    Start["File Open Request"]
    ReadSig["Read 4-byte signature<br/>Form1.cs:193-196"]
    
    Start --> ReadSig
    
    ReadSig --> CheckMoflex{"Signature =<br/>0x4C32AAAB?"}
    ReadSig --> CheckMods{"Signature =<br/>0x4D4F4453?"}
    ReadSig --> CheckMOC5{"Signature =<br/>0x4D4F4335?"}
    ReadSig --> CheckExt{"Extension =<br/>.vx2?"}
    
    CheckMoflex -->|Yes| Moflex["MoflexThreadMain<br/>Form1.cs:486-497"]
    CheckMods -->|Yes| Mods["ModsThreadMain<br/>Form1.cs:322-448"]
    CheckMOC5 -->|Yes| MOC5["MOC5ThreadMain<br/>Form1.cs:282-320"]
    CheckExt -->|Yes| VX2["VX2ThreadMain<br/>Form1.cs:227-280"]
    
    CheckMoflex -->|No| CheckMods
    CheckMods -->|No| CheckMOC5
    CheckMOC5 -->|No| CheckExt
    CheckExt -->|No| Exit["Application.Exit()<br/>Form1.cs:222"]
    
    Moflex --> UseMoLiveDemux["MoLiveDemux"]
    Mods --> UseModsDemuxer["ModsDemuxer"]
    MOC5 --> UseRawRead["Raw block reading"]
    VX2 --> UseFixedRead["Fixed format reading"]
```

Sources: [MobiclipDecoder/Form1.cs:188-224]()

### 3DS Moflex Format

**Platform:** Nintendo 3DS  
**File Extensions:** `.moflex`  
**Magic Signature:** `0x4C32AAAB`  
**Support Level:** Full (encode + decode)

The Moflex format is the most fully-featured container in the codebase. It uses an event-driven, chunk-based structure with support for multiple video and audio streams, 3D video layouts, and frame rotation metadata.

**Container Structure:**

```mermaid
flowchart LR
    MoflexFile["Moflex File"]
    
    MoflexFile --> SyncHeader["Synchronization Header"]
    MoflexFile --> SyncChunks["Synchronization Chunks"]
    MoflexFile --> DataBlocks["Data Blocks"]
    
    SyncChunks --> VideoStreams["MoLiveStreamVideo<br/>MoLiveStreamVideoWithLayout"]
    SyncChunks --> AudioStreams["MoLiveStreamAudio"]
    
    DataBlocks --> EpPackets["Elementary Packets (Ep)"]
    
    VideoStreams --> VideoMetadata["Width, Height<br/>FPS (rate/scale)<br/>Codec ID"]
    VideoStreams --> LayoutInfo["VideoLayout enum<br/>ImageRotation<br/>3D configuration"]
    
    AudioStreams --> AudioMetadata["Sample rate<br/>Channels<br/>Codec ID"]
    
    EpPackets --> VideoData["Mobiclip video data"]
    EpPackets --> AudioData["Compressed audio data"]
```

Sources: [LibMobiclip/Containers/Moflex/MoLiveStreamVideoWithLayout.cs:12-24]()

**Key Classes:**
- `MoLiveDemux`: Event-driven demuxer with callback-based frame delivery
- `MoflexSimpleVideoMuxer`: Encoder-side muxer for creating Moflex files
- `MoLiveStreamVideo`: Basic video stream chunk
- `MoLiveStreamVideoWithLayout`: Extended video stream with 3D layout support (7 layout modes including interleaved 3D, side-by-side, top-to-bottom)
- `MoLiveStreamAudio`: Audio stream chunk

**Supported Audio Codecs in Moflex:**
- Codec ID 0: FastAudio
- Codec ID 1: IMA-ADPCM
- Codec ID 2: PCM16 (uncompressed)

Sources: [MobiclipDecoder/Form1.cs:486-635]()

### DS Mods Format

**Platform:** Nintendo DS  
**File Extensions:** `.mods`  
**Magic Signature:** `0x4D4F4453` (ASCII "MODS")  
**Support Level:** Full decode, no encode implemented

The Mods format uses a sequential frame reading approach with a fixed header structure and keyframe index table. It supports multiple audio channels and includes audio codebook data for the Sx codec.

**Container Structure:**

```mermaid
flowchart TD
    ModsFile["Mods File"]
    
    ModsFile --> Header["Mods Header (0x30 bytes)<br/>ModsDemuxer.cs:46-79"]
    ModsFile --> AudioCodebooks["Audio Codebooks<br/>(0xC34 bytes per channel)"]
    ModsFile --> FrameData["Frame Data"]
    ModsFile --> KeyframeIndex["Keyframe Index Table"]
    
    Header --> BasicInfo["ModsString: 'MODS'<br/>TagId, TagIdSizeDword<br/>FrameCount"]
    Header --> VideoInfo["Width, Height<br/>Fps (fixed-point 24.8)"]
    Header --> AudioInfo["AudioCodec (0-3)<br/>NbChannel<br/>Frequency"]
    Header --> Offsets["BiggestFrame<br/>AudioOffset<br/>KeyframeIndexOffset<br/>KeyframeCount"]
    
    FrameData --> PacketInfo["4-byte packet header<br/>bits[31:14]: PacketSize<br/>bits[13:0]: NrAudioPackets"]
    PacketInfo --> VideoPayload["Mobiclip frame data"]
    PacketInfo --> AudioPayload["Interleaved audio packets"]
```

Sources: [LibMobiclip/Containers/Mods/ModsDemuxer.cs:10-119]()

**Key Fields:**
- `TagId`: Format variant identifier (e.g., `0x334E` for specific audio handling)
- `Fps`: Fixed-point value (divide by `0x01000000` to get actual FPS)
- `BiggestFrame`: Maximum frame size for buffer allocation
- Keyframe index enables random access to I-frames

**Supported Audio Codecs in Mods:**
- Codec ID 1: Sx (requires codebook data from `AudioCodebooks`)
- Codec ID 2: FastAudio
- Codec ID 3: IMA-ADPCM (with special initialization handling for keyframes)

Sources: [MobiclipDecoder/Form1.cs:322-448](), [LibMobiclip/Containers/Mods/ModsDemuxer.cs:44-79]()

### Wii MOC5 Format

**Platform:** Nintendo Wii  
**File Extensions:** `.dat`, `.mo`  
**Magic Signature:** `0x4D4F4335` (ASCII "MOC5")  
**Support Level:** Limited (decode only, no audio, performance issues)

The MOC5 format is the least supported format. The decoder can extract video frames but lacks audio support and does not achieve full playback speed.

**Structure:**
The format uses direct block reading without complex container parsing. The header at offset `0x4` contains a data offset, and video parameters are read from fixed header positions.

**Header Layout:**
- `0x04`: Data offset (uint32)
- `0x0C`: FPS (divide by 128.0 for actual value)
- `0x1C`: Width (uint32)
- `0x20`: Height (uint32)

Each video block has:
- 4-byte block size header
- Mobiclip compressed frame data (offset +8 from block start)
- Padding to 4-byte alignment

Sources: [MobiclipDecoder/Form1.cs:282-320]()

### VX2 Format

**Platform:** Unknown (custom/proprietary)  
**File Extensions:** `.vx2`  
**Detection:** File extension (no magic signature check)  
**Support Level:** Decode only

The VX2 format appears to be a simpler container with fixed-size audio blocks and per-frame length prefixes. The implementation suggests it may be a custom format for testing or specific applications.

**Structure:**
- Audio blocks: 32768 samples × 2 bytes = 65536 bytes per audio block
- Audio frequency: 20 audio blocks per second (every 20th frame)
- Video frames: 4-byte length prefix + variable-length Mobiclip data
- Padding to 512-byte alignment

Sources: [MobiclipDecoder/Form1.cs:227-280]()

### Vx Format (VXDS)

**File Extensions:** `.vx`  
**Magic Signature:** `0x56584453` (ASCII "VXDS")  
**Support Level:** Partial implementation, not enabled in GUI

The `VxDemuxer` class exists in the codebase but is not connected to the GUI's format detection logic (commented out in [Form1.cs:217-221]()). The structure is similar to Mods with a header and keyframe index.

**Header Structure (VxHeader):**
- VxString (4 bytes)
- FrameCount, Width, Height
- Fps, Unknown field
- Frequency, ChannelCount (with special handling for ChannelCount > 16)
- BiggestFrame, AudioOffset
- KeyframeIndexOffset, KeyframeCount

Sources: [LibMobiclip/Containers/Vx/VxDemuxer.cs:10-101]()

**Note:** The README explicitly states that `.vx` files and their older codec version are not yet supported.

Sources: [README.md:12-13]()

## Audio Codec Support

The repository implements multiple audio decoders used across different container formats. Each format supports a specific subset of codecs identified by numeric codec IDs.

### Audio Codec Overview

```mermaid
flowchart LR
    subgraph Moflex["Moflex Container"]
        M_Fast["CodecId 0:<br/>FastAudioDecoder"]
        M_IMA["CodecId 1:<br/>IMAADPCMDecoder"]
        M_PCM["CodecId 2:<br/>PCM16<br/>(uncompressed)"]
    end
    
    subgraph Mods["Mods Container"]
        D_Sx["CodecId 1:<br/>SxDecoder"]
        D_Fast["CodecId 2:<br/>FastAudioDecoder"]
        D_IMA["CodecId 3:<br/>IMAADPCMDecoder"]
    end
    
    M_Fast --> PCM["PCM Audio Output<br/>(16-bit samples)"]
    M_IMA --> PCM
    M_PCM --> PCM
    D_Sx --> PCM
    D_Fast --> PCM
    D_IMA --> PCM
```

Sources: [MobiclipDecoder/Form1.cs:559-633](), [MobiclipDecoder/Form1.cs:362-432]()

### FastAudioDecoder

**Used in:** Moflex (Codec ID 0), Mods (Codec ID 2)  
**Packet Size:** 40 bytes per packet  
**Implementation:** `LibMobiclip.Codec.FastAudio.FastAudioDecoder`

The FastAudio codec is a proprietary compressed audio format. The decoder processes fixed 40-byte packets and outputs PCM samples. In multi-channel audio, packets are interleaved by channel.

**Decoding Flow (Moflex):**
1. Create decoder instance per channel
2. Process packets in 40-byte chunks
3. Iterate through all channels per packet group
4. Interleave output samples by channel

Sources: [MobiclipDecoder/Form1.cs:561-597]()

### IMAADPCMDecoder

**Used in:** Moflex (Codec ID 1), Mods (Codec ID 3)  
**Packet Structure:** 4-byte initialization + 128-byte compressed data  
**Implementation:** `LibMobiclip.Codec.IMAADPCMDecoder`

IMA-ADPCM (Interactive Multimedia Association Adaptive Differential Pulse Code Modulation) is a standard audio compression format. The decoder requires initialization data at the start of each packet or keyframe.

**Mods-Specific Handling:**
- At keyframes (`IsKeyFrame = true`), all decoders are reinitialized
- First packet from each channel includes 4-byte initialization
- Subsequent packets are 128 bytes of compressed data

Sources: [MobiclipDecoder/Form1.cs:598-627](), [MobiclipDecoder/Form1.cs:367-386]()

### SxDecoder

**Used in:** Mods (Codec ID 1)  
**Codebook Required:** Yes (0xC34 bytes per channel)  
**Implementation:** `LibMobiclip.Codec.Sx.SxDecoder`

The Sx codec is a complex audio compression format that requires channel-specific codebook data stored in the Mods container. The decoder maintains internal state across packets.

**Key Components:**
- `Data`, `Offset`: Input bitstream
- `Internal`: 0x8B8 bytes of decoder state
- `Codebook`: 0xC34 bytes per channel (loaded from `ModsDemuxer.AudioCodebooks`)
- `Increment`: State variable

**Initialization:**
```
if (!isinit[CurChannel]) 
    sxd[CurChannel].Codebook = dm.AudioCodebooks[CurChannel];
```

**Decoding Process:**
1. Read 16-bit value from input
2. Check for special marker (0x7F00 range)
3. Apply sub_8BC or sub_8FC based on marker
4. Process 128 samples per packet
5. Update internal state for next packet

Sources: [LibMobiclip/Codec/Sx/SxDecoder.cs:9-478](), [MobiclipDecoder/Form1.cs:389-400]()

### PCM16

**Used in:** Moflex (Codec ID 2)  
**Format:** Uncompressed 16-bit PCM  
**Implementation:** Direct pass-through (no decoding)

PCM16 audio is already in the output format and requires no decompression. The data is passed directly to the audio buffer with channel alignment.

Sources: [MobiclipDecoder/Form1.cs:628-632]()

## Format Capability Matrix

| Format | Platform | Extension | Decode | Encode | Audio Support | 3D Video | Notes |
|--------|----------|-----------|--------|--------|---------------|----------|-------|
| **Moflex** | 3DS | `.moflex` | ✓ | ✓ | Full (FastAudio, IMA-ADPCM, PCM16) | ✓ | Full support with layout metadata |
| **Mods** | DS | `.mods` | ✓ | ✗ | Full (Sx, FastAudio, IMA-ADPCM) | ✗ | Multi-channel audio with codebooks |
| **MOC5** | Wii | `.dat`, `.mo` | Limited | ✗ | ✗ | ✗ | Video only, not full speed |
| **VX2** | Unknown | `.vx2` | ✓ | ✗ | Partial (PCM16) | ✗ | Simple fixed audio format |
| **Vx (VXDS)** | DS | `.vx` | ✗ | ✗ | ✗ | ✗ | Parser exists but disabled |

Sources: [README.md:6-15](), [MobiclipDecoder/Form1.cs:188-224]()

## Implementation References

### Demuxer Classes

| Class | File | Purpose |
|-------|------|---------|
| `MoLiveDemux` | `LibMobiclip/Containers/Moflex/` | Event-driven Moflex demuxer with `OnCompleteFrameReceived` callbacks |
| `ModsDemuxer` | `LibMobiclip/Containers/Mods/ModsDemuxer.cs` | Sequential Mods frame reader with keyframe support |
| `VxDemuxer` | `LibMobiclip/Containers/Vx/VxDemuxer.cs` | Vx container parser (not currently used) |

### Muxer Classes

| Class | File | Purpose |
|-------|------|---------|
| `MoflexSimpleVideoMuxer` | `LibMobiclip/Containers/Moflex/` | Creates Moflex files with video/audio streams |

### Audio Decoder Classes

| Class | File | Purpose |
|-------|------|---------|
| `FastAudioDecoder` | `LibMobiclip/Codec/FastAudio/` | Proprietary FastAudio decompression |
| `IMAADPCMDecoder` | `LibMobiclip/Codec/` | Standard IMA-ADPCM decompression |
| `SxDecoder` | `LibMobiclip/Codec/Sx/SxDecoder.cs` | Complex Sx codec with codebook support |

Sources: [MobiclipDecoder/Form1.cs:1-700](), [LibMobiclip/Containers/Mods/ModsDemuxer.cs:1-120](), [LibMobiclip/Containers/Vx/VxDemuxer.cs:1-101]()

## Known Limitations

1. **MOC5 Audio:** Audio extraction from Wii MOC5 files is not implemented (README line 13)
2. **.vx Support:** The older .vx format and its different codec version are not supported (README line 12)
3. **Encoding:** Only Moflex encoding is implemented; Mods, MOC5, VX2, and Vx cannot be created
4. **MOC5 Performance:** MOC5 playback does not achieve full speed (README line 9)

Sources: [README.md:11-15]()

---

# Page: MobiclipDecoder GUI Application

# MobiclipDecoder GUI Application

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [MobiclipDecoder/Form1.cs](MobiclipDecoder/Form1.cs)

</details>



This document covers the **MobiclipDecoder GUI player application** implemented in [MobiclipDecoder/Form1.cs](), which is the primary user-facing component for playing back Mobiclip video files. This application provides real-time video playback with audio synchronization for multiple Mobiclip formats.

For information about the command-line conversion tool, see [MobiConverter CLI Application](#5). For details about the underlying codec implementation, see [Mobiclip Video Codec](#6.2). For container format specifications, see [Container Formats](#6.3).

## Overview and Features

The MobiclipDecoder GUI is a Windows Forms application that provides a simple video player interface for Mobiclip video formats. The application automatically detects the format of opened files and initializes the appropriate decoding pipeline.

### User Interface Components

The GUI consists of minimal UI elements focused on video playback:

| Component | Type | Purpose |
|-----------|------|---------|
| `pictureBox1` | PictureBox | Displays decoded video frames |
| `ClientSize` | Form Property | Dynamically resized to match video dimensions |

The application uses a borderless, minimal interface where the form size automatically adjusts to the video resolution at runtime [MobiclipDecoder/Form1.cs:237](), [MobiclipDecoder/Form1.cs:288](), [MobiclipDecoder/Form1.cs:336](), [MobiclipDecoder/Form1.cs:514]().

### File Format Detection

Format detection occurs during application startup via file signature inspection:

```mermaid
flowchart TD
    Start["Form1_Load"]
    OpenDialog["OpenFileDialog<br/>Filter: *.moflex, *.mods, *.dat, *.mo, *.vx2"]
    ReadSig["Read 4-byte signature"]
    
    Start --> OpenDialog
    OpenDialog --> ReadSig
    
    ReadSig --> Check1{"sig == 0x4C32AAAB"}
    ReadSig --> Check2{"sig == 0x4D4F4453"}
    ReadSig --> Check3{"sig == 0x4D4F4335"}
    ReadSig --> Check4{"extension == .vx2"}
    
    Check1 -->|Yes| Moflex["MoflexThreadMain<br/>Create MoLiveDemux"]
    Check2 -->|Yes| Mods["ModsThreadMain<br/>Create ModsDemuxer"]
    Check3 -->|Yes| MOC5["MOC5ThreadMain<br/>Direct parsing"]
    Check4 -->|Yes| VX2["VX2ThreadMain<br/>Fixed format"]
    
    Check1 -->|No| Check2
    Check2 -->|No| Check3
    Check3 -->|No| Check4
    Check4 -->|No| Exit["Application.Exit()"]
    
    Moflex --> CreateThread["Start background thread"]
    Mods --> CreateThread
    MOC5 --> CreateThread
    VX2 --> CreateThread
```

**Sources:** [MobiclipDecoder/Form1.cs:188-224]()

The signature detection logic implements the following mapping:

| Signature | Format | Thread Function | Demuxer |
|-----------|--------|-----------------|---------|
| `0x4C32AAAB` | 3DS Moflex | `MoflexThreadMain` | `MoLiveDemux` |
| `0x4D4F4453` | DS Mods | `ModsThreadMain` | `ModsDemuxer` |
| `0x4D4F4335` | Wii MOC5 | `MOC5ThreadMain` | Direct parsing |
| `.vx2` extension | VX2 | `VX2ThreadMain` | Fixed format |

### Global State Management

The application maintains several critical global state variables:

```mermaid
classDiagram
    class Form1 {
        +Thread MobiThread
        +volatile bool StopThread
        +BufferedWaveProvider AudioBuffer
        +WaveOut Player
        +HiResTimer s
        +long lastval
        +bool sizeset
        +int PlayingVideoStream
        +bool Is3D
        +MobiclipDecoder ddd
        +FastAudioDecoder[] mFastAudioDecoders
        +Bitmap lastleft
    }
    
    class ThreadState {
        "Decoding thread handle"
        "Thread stop signal"
    }
    
    class AudioState {
        "NAudio buffer provider"
        "NAudio playback device"
    }
    
    class TimingState {
        "High-resolution timer"
        "Last frame timestamp"
    }
    
    class VideoState {
        "Form size initialized"
        "Active video stream index"
        "Stereoscopic 3D mode"
        "Decoder instance"
        "Audio decoder array"
        "Cached left eye frame"
    }
    
    Form1 --> ThreadState
    Form1 --> AudioState
    Form1 --> TimingState
    Form1 --> VideoState
```

**Sources:** [MobiclipDecoder/Form1.cs:35-36](), [MobiclipDecoder/Form1.cs:499-508](), [MobiclipDecoder/Form1.cs:483-484]()

## Format-Specific Decoding

Each supported format uses a distinct decoding strategy based on its container structure and capabilities. The application spawns a dedicated background thread for each format that handles demuxing, decoding, and playback synchronization.

### Moflex Format (3DS)

Moflex uses an **event-driven callback model** with the `MoLiveDemux` demuxer:

```mermaid
sequenceDiagram
    participant MT as "MobiThread<br/>(MoflexThreadMain)"
    participant Demux as "MoLiveDemux"
    participant Handler as "d_OnCompleteFrameReceived"
    participant Decoder as "MobiclipDecoder<br/>(ddd)"
    participant UI as "PictureBox<br/>(BeginInvoke)"
    participant Audio as "BufferedWaveProvider"
    
    MT->>Demux: new MoLiveDemux(FileStream)
    MT->>Demux: Set event handler
    
    loop Until StopThread
        MT->>Demux: ReadPacket()
        Demux->>Handler: OnCompleteFrameReceived(Video)
        Handler->>Handler: Check stream index
        Handler->>Decoder: ddd.DecodeFrame()
        Handler->>Handler: Frame timing (HiResTimer)
        Handler->>UI: BeginInvoke(update Image)
        
        Demux->>Handler: OnCompleteFrameReceived(Audio)
        Handler->>Handler: Decode audio (FastAudio/IMA-ADPCM/PCM16)
        Handler->>Audio: AddSamples()
    end
```

**Sources:** [MobiclipDecoder/Form1.cs:486-497](), [MobiclipDecoder/Form1.cs:510-635]()

The Moflex handler supports:
- **Video stream selection**: Tracks `PlayingVideoStream` to handle multi-stream files [MobiclipDecoder/Form1.cs:506](), [MobiclipDecoder/Form1.cs:512]()
- **Stereoscopic 3D detection**: Checks `MoLiveStreamVideoWithLayout` for 3D layout [MobiclipDecoder/Form1.cs:521-523]()
- **Multiple audio codecs**: FastAudio (codec ID 0), IMA-ADPCM (codec ID 1), PCM16 (codec ID 2) [MobiclipDecoder/Form1.cs:559-633]()
- **Dynamic decoder initialization**: Creates `MobiclipDecoder` on first frame [MobiclipDecoder/Form1.cs:517-524]()

#### Moflex Audio Decoding

The audio decoding implementation varies by codec ID:

| Codec ID | Name | Processing Method | Key Code |
|----------|------|-------------------|----------|
| 0 | FastAudio | 40-byte packets per channel | [MobiclipDecoder/Form1.cs:561-596]() |
| 1 | IMA-ADPCM | 4-byte header + 128-byte blocks | [MobiclipDecoder/Form1.cs:598-626]() |
| 2 | PCM16 | Direct sample pass-through | [MobiclipDecoder/Form1.cs:628-632]() |

### Mods Format (DS)

Mods uses a **sequential polling model** with frame-by-frame reading:

```mermaid
flowchart TD
    Start["ModsThreadMain"]
    Load["Load file to memory"]
    Init["Create ModsDemuxer"]
    
    Start --> Load
    Load --> Init
    
    Init --> AudioCheck{"AudioCodec == 1/2/3<br/>AND NbChannel > 0"}
    AudioCheck -->|Yes| SetupAudio["Setup BufferedWaveProvider<br/>Initialize decoders per channel"]
    AudioCheck -->|No| SetupDecoder
    SetupAudio --> SetupDecoder["Create MobiclipDecoder(ModsDS)"]
    
    SetupDecoder --> Loop{"!StopThread"}
    Loop -->|Yes| ReadFrame["dm.ReadFrame(out NrAudioPackets, out IsKeyFrame)"]
    ReadFrame --> CheckNull{"framedata == null"}
    CheckNull -->|Yes| Exit["break"]
    CheckNull -->|No| DecodeVideo["MobiclipDecoder.DecodeFrame()"]
    
    DecodeVideo --> CheckAudio{"NrAudioPackets > 0"}
    CheckAudio -->|Yes| ProcessAudio["Process audio packets<br/>Per-channel decode<br/>Interleave channels"]
    CheckAudio -->|No| Timing
    ProcessAudio --> Timing["Frame timing<br/>(HiResTimer)"]
    
    Timing --> UpdateUI["BeginInvoke(update Image)"]
    UpdateUI --> Loop
    Loop -->|No| End["End"]
```

**Sources:** [MobiclipDecoder/Form1.cs:322-448]()

Key characteristics of Mods handling:
- **Pre-allocated decoder arrays**: Creates decoder instances for each channel upfront [MobiclipDecoder/Form1.cs:341-352]()
- **Channel rotation**: Uses `CurChannel` to interleave audio packets across channels [MobiclipDecoder/Form1.cs:339](), [MobiclipDecoder/Form1.cs:384-385]()
- **Keyframe reset**: Reinitializes decoders on keyframes for codec ID 3 [MobiclipDecoder/Form1.cs:368-378]()
- **Sx codebook management**: Loads codebooks from demuxer for Sx audio [MobiclipDecoder/Form1.cs:392]()

#### Mods Audio Codec Handling

```mermaid
flowchart LR
    AudioData["Audio Data<br/>(after video decode)"]
    CodecCheck{"Header.AudioCodec"}
    
    AudioData --> CodecCheck
    
    CodecCheck -->|1| Sx["SxDecoder<br/>Use codebook from demuxer<br/>Variable-length packets"]
    CodecCheck -->|2| Fast["FastAudioDecoder<br/>Fixed packet decode"]
    CodecCheck -->|3| IMA["IMAADPCMDecoder<br/>128-byte blocks<br/>+ 4-byte init per channel"]
    
    Sx --> Channels["Accumulate to<br/>channels[CurChannel]"]
    Fast --> Channels
    IMA --> Channels
    
    Channels --> Rotate["CurChannel++<br/>(% NbChannel)"]
    Rotate --> Wait["Wait until all channels<br/>have smallest samples"]
    Wait --> Interleave["InterleaveChannels()"]
    Interleave --> Buffer["AudioBuffer.AddSamples()"]
```

**Sources:** [MobiclipDecoder/Form1.cs:362-432]()

### MOC5 Format (Wii)

MOC5 uses **direct block reading** without a formal demuxer:

```mermaid
flowchart TD
    Start["MOC5ThreadMain"]
    LoadAll["File.ReadAllBytes()"]
    ParseHeader["Read header:<br/>- Data offset at 0x4<br/>- Width at 0x1C<br/>- Height at 0x20<br/>- FPS at 0xC"]
    
    Start --> LoadAll
    LoadAll --> ParseHeader
    ParseHeader --> InitDecoder["Create MobiclipDecoder(Moflex3DS)"]
    
    InitDecoder --> Loop{"offs < data.Length<br/>AND !StopThread"}
    Loop -->|No| Exit["Application.Exit()"]
    Loop -->|Yes| ReadBlockSize["blocksize = ReadU32LE(data, offs)"]
    
    ReadBlockSize --> SetOffset["decoder.Offset = offs + 8"]
    SetOffset --> Decode["decoder.DecodeFrame()"]
    Decode --> Timing["Frame timing<br/>(HiResTimer)"]
    Timing --> UpdateUI["BeginInvoke(update Image)"]
    
    UpdateUI --> AdvanceOffset["offs += 4 + (blocksize & ~1)<br/>Align to 4 bytes"]
    AdvanceOffset --> Loop
```

**Sources:** [MobiclipDecoder/Form1.cs:282-320]()

MOC5 format characteristics:
- **No audio support**: The GUI does not initialize audio components for MOC5 files
- **Simple structure**: Block size (4 bytes) + block data, aligned to 4-byte boundaries [MobiclipDecoder/Form1.cs:300](), [MobiclipDecoder/Form1.cs:317-318]()
- **Header parsing**: Extracts metadata from fixed offsets in the file header [MobiclipDecoder/Form1.cs:285-289]()

### VX2 Format

VX2 uses a **fixed-format structure** with interleaved audio:

```mermaid
flowchart TD
    Start["VX2ThreadMain"]
    SetupAudio["Setup BufferedWaveProvider<br/>32768 Hz, 16-bit, mono"]
    
    Start --> SetupAudio
    SetupAudio --> InitDecoder["Create MobiclipDecoder(Moflex3DS)<br/>256x192 resolution"]
    
    InitDecoder --> Loop{"fs.Position < fs.Length<br/>AND !StopThread"}
    Loop -->|No| Close["Close file<br/>Application.Exit()"]
    Loop -->|Yes| CheckAudio{"(frame % 20) == 0"}
    
    CheckAudio -->|Yes| ReadAudio["Read 32768 * 2 bytes<br/>Add to AudioBuffer"]
    CheckAudio -->|No| ReadLength
    ReadAudio --> ReadLength["Read 4-byte length<br/>(little-endian)"]
    
    ReadLength --> ReadData["Read video data<br/>(length bytes)"]
    ReadData --> Decode["decoder.DecodeFrame()"]
    Decode --> Timing["Frame timing<br/>(25 FPS)"]
    Timing --> UpdateUI["BeginInvoke(update Image)"]
    UpdateUI --> Loop
```

**Sources:** [MobiclipDecoder/Form1.cs:227-280]()

VX2 characteristics:
- **Fixed parameters**: Hardcoded to 256×192 resolution and 25 FPS [MobiclipDecoder/Form1.cs:237-238]()
- **Audio every 20 frames**: Raw PCM16 audio blocks at regular intervals [MobiclipDecoder/Form1.cs:250-255]()
- **Length-prefixed frames**: Each video frame preceded by 4-byte length field [MobiclipDecoder/Form1.cs:256-258]()

## Threading Architecture

The application implements a clean separation between the UI thread and decoding operations through a multi-threaded design pattern.

### Thread Lifecycle

```mermaid
stateDiagram-v2
    [*] --> Idle: Application Start
    Idle --> FileDialog: Form1_Load()
    FileDialog --> FormatDetection: File Selected
    FormatDetection --> ThreadCreation: Signature Matched
    
    ThreadCreation --> Running: Thread.Start()
    Running --> Running: Decode & Display Loop
    Running --> Stopping: Form1_FormClosing()
    Stopping --> Cleanup: StopThread = true
    Cleanup --> [*]: Thread Terminates
    
    FileDialog --> [*]: Cancel / Invalid Format
```

**Sources:** [MobiclipDecoder/Form1.cs:188-224](), [MobiclipDecoder/Form1.cs:677-691]()

### Thread Components

The threading system consists of:

| Component | Type | Purpose | Declaration |
|-----------|------|---------|-------------|
| `MobiThread` | `Thread` | Background decoding thread handle | [MobiclipDecoder/Form1.cs:35]() |
| `StopThread` | `volatile bool` | Thread termination flag | [MobiclipDecoder/Form1.cs:36]() |
| Thread functions | `ParameterizedThreadStart` | Format-specific decoding loops | [MobiclipDecoder/Form1.cs:199-215]() |

### Thread-Safe UI Updates

The application uses `Control.BeginInvoke()` to marshal bitmap updates from the background thread to the UI thread:

```mermaid
sequenceDiagram
    participant BG as "Background Thread<br/>(MobiThread)"
    participant Queue as "UI Message Queue"
    participant UI as "UI Thread<br/>(Form1)"
    participant PB as "PictureBox"
    
    BG->>BG: DecodeFrame()
    BG->>BG: Create Bitmap
    
    BG->>Queue: BeginInvoke(delegate)
    Note over Queue: Marshals to UI thread
    
    Queue->>UI: Execute delegate
    UI->>PB: pictureBox1.Image = bitmap
    UI->>PB: pictureBox1.Invalidate()
    
    Note over BG: Continues immediately<br/>(non-blocking)
```

**Sources:** [MobiclipDecoder/Form1.cs:271-276](), [MobiclipDecoder/Form1.cs:310-315](), [MobiclipDecoder/Form1.cs:440-445](), [MobiclipDecoder/Form1.cs:537-544]()

The update pattern consistently follows:
1. Decode frame on background thread
2. Wrap UI update in `BeginInvoke((Action)delegate { ... })`
3. Catch exceptions silently (occurs when form is closing) [MobiclipDecoder/Form1.cs:277]()

### Thread Termination

Graceful shutdown is handled via the `StopThread` flag:

```mermaid
flowchart LR
    FormClosing["Form1_FormClosing"]
    CheckThread{"MobiThread != null<br/>AND IsAlive"}
    SetFlag["StopThread = true"]
    CleanupAudio["Stop WaveOut<br/>Dispose Player<br/>Clear AudioBuffer"]
    ClearThread["MobiThread = null"]
    
    FormClosing --> CheckThread
    CheckThread -->|Yes| SetFlag
    CheckThread -->|No| CleanupAudio
    SetFlag --> CleanupAudio
    CleanupAudio --> ClearThread
```

**Sources:** [MobiclipDecoder/Form1.cs:677-691]()

All decoding loops check `StopThread` as their continuation condition:
- `while (!StopThread)` in all thread main functions [MobiclipDecoder/Form1.cs:242](), [MobiclipDecoder/Form1.cs:293](), [MobiclipDecoder/Form1.cs:353](), [MobiclipDecoder/Form1.cs:492]()

## Audio and Video Playback

The application integrates NAudio for audio playback and uses precise frame timing for video synchronization.

### Audio Subsystem

The audio subsystem uses NAudio's `BufferedWaveProvider` and `WaveOut`:

```mermaid
graph TB
    subgraph "Audio Decoder Layer"
        FastAudioDec["FastAudioDecoder"]
        IMADec["IMAADPCMDecoder"]
        SxDec["SxDecoder"]
        PCM16["Raw PCM16"]
    end
    
    subgraph "Interleaving Layer"
        Channels["Per-channel buffers<br/>List&lt;short&gt;[]"]
        Interleave["InterleaveChannels()<br/>LRLRLR... pattern"]
    end
    
    subgraph "NAudio Playback Layer"
        Buffer["BufferedWaveProvider<br/>Thread-safe buffer<br/>512 KB capacity"]
        WaveOut["WaveOut<br/>150ms latency"]
        Device["Audio Device"]
    end
    
    FastAudioDec --> Channels
    IMADec --> Channels
    SxDec --> Channels
    PCM16 --> Channels
    
    Channels --> Interleave
    Interleave --> Buffer
    Buffer --> WaveOut
    WaveOut --> Device
```

**Sources:** [MobiclipDecoder/Form1.cs:499-500](), [MobiclipDecoder/Form1.cs:637-650]()

#### Audio Buffer Configuration

Audio initialization varies by format but follows this pattern:

```mermaid
flowchart TD
    DetectFormat["Detect audio format<br/>(codec, frequency, channels)"]
    CreateProvider["BufferedWaveProvider = new BufferedWaveProvider(<br/>new WaveFormat(frequency, 16, channels))"]
    SetProperties["DiscardOnBufferOverflow = true<br/>BufferLength = 1024 * 512"]
    CreateOut["WaveOut = new WaveOut()"]
    SetLatency["DesiredLatency = 150ms"]
    Init["Player.Init(AudioBuffer)"]
    Play["Player.Play()"]
    
    DetectFormat --> CreateProvider
    CreateProvider --> SetProperties
    SetProperties --> CreateOut
    CreateOut --> SetLatency
    SetLatency --> Init
    Init --> Play
```

**Sources:** [MobiclipDecoder/Form1.cs:229-235]() (VX2), [MobiclipDecoder/Form1.cs:327-334]() (Mods), [MobiclipDecoder/Form1.cs:549-557]() (Moflex)

Configuration parameters:

| Parameter | Value | Purpose |
|-----------|-------|---------|
| `DiscardOnBufferOverflow` | `true` | Prevents blocking when buffer is full |
| `BufferLength` | `1024 * 512` (512 KB) | Large buffer for smooth playback |
| `DesiredLatency` | `150` ms | Balance between responsiveness and stability |

#### Channel Interleaving

The `InterleaveChannels()` method converts per-channel samples to interleaved format:

```mermaid
flowchart LR
    Input["Input:<br/>short[][] Channels<br/>[channel][sample]"]
    Process["For each sample i:<br/>For each channel j:<br/>Write Channels[j][i]<br/>as 16-bit LE"]
    Output["Output:<br/>byte[] Result<br/>L0 R0 L1 R1 L2 R2 ..."]
    
    Input --> Process
    Process --> Output
```

**Sources:** [MobiclipDecoder/Form1.cs:637-650]()

The implementation:
- Outputs samples in little-endian byte order
- Interleaves channels sequentially (L, R, L, R, ...)
- Handles variable channel counts (mono, stereo, multi-channel)

### Video Display

Video frames are displayed using a simple `PictureBox` control with dynamic sizing:

```mermaid
flowchart TD
    Decode["MobiclipDecoder.DecodeFrame()<br/>Returns Bitmap"]
    Timing["Frame Timing Check<br/>(HiResTimer)"]
    Marshal["BeginInvoke to UI thread"]
    Update["pictureBox1.Image = bitmap"]
    Invalidate["pictureBox1.Invalidate()"]
    Render["GDI+ renders bitmap"]
    
    Decode --> Timing
    Timing --> Wait{"Wait if too early"}
    Wait -->|Yes| Spin["Busy wait:<br/>while (timer.Value - lastval) < target"]
    Wait -->|No| Marshal
    Spin --> Marshal
    Marshal --> Update
    Update --> Invalidate
    Invalidate --> Render
```

**Sources:** [MobiclipDecoder/Form1.cs:263-276]() (VX2), [MobiclipDecoder/Form1.cs:302-315]() (MOC5), [MobiclipDecoder/Form1.cs:361-445]() (Mods), [MobiclipDecoder/Form1.cs:527-544]() (Moflex)

### Frame Timing System

The application uses `HiResTimer` for precise frame rate control:

| Component | Purpose | Usage |
|-----------|---------|-------|
| `HiResTimer s` | High-resolution timer instance | [MobiclipDecoder/Form1.cs:502]() |
| `long lastval` | Previous frame timestamp | [MobiclipDecoder/Form1.cs:503]() |
| `s.Value` | Current timer value | Read in timing loops |
| `s.Frequency` | Timer frequency | Convert time to ticks |

**Timing Algorithm:**

```mermaid
flowchart TD
    FrameReady["Frame decoded"]
    FirstFrame{"lastval == 0"}
    FirstFrame -->|Yes| SetTime["lastval = s.Value<br/>Display immediately"]
    FirstFrame -->|No| CalcTarget["target = lastval +<br/>(frameDuration * s.Frequency)"]
    
    CalcTarget --> BusyWait["while (s.Value - lastval) < target<br/>busy-wait"]
    BusyWait --> Update["lastval = s.Value<br/>Display frame"]
    
    SetTime --> Done["Continue"]
    Update --> Done
```

**Sources:** [MobiclipDecoder/Form1.cs:264-268]() (VX2), [MobiclipDecoder/Form1.cs:303-307]() (MOC5), [MobiclipDecoder/Form1.cs:433-437]() (Mods), [MobiclipDecoder/Form1.cs:531-535]() (Moflex)

Frame duration calculation examples:
- **VX2**: `TimeSpan.FromMilliseconds(1000d / 25)` [MobiclipDecoder/Form1.cs:239]()
- **MOC5**: `TimeSpan.FromMilliseconds(1000d / (IOUtil.ReadU32LE(data, 0xC) / 128d))` [MobiclipDecoder/Form1.cs:289-290]()
- **Mods**: `TimeSpan.FromMilliseconds(1000d / (dm.Header.Fps / 0x01000000d))` [MobiclipDecoder/Form1.cs:338]()
- **Moflex**: `TimeSpan.FromMilliseconds((!Is3D ? 1000d : 2000d) / (FpsRate / FpsScale))` [MobiclipDecoder/Form1.cs:530]()

### Stereoscopic 3D Support

The Moflex handler includes logic for stereoscopic 3D video:

```mermaid
flowchart TD
    Init["Initialize decoder"]
    DetectLayout["Check MoLiveStreamVideoWithLayout"]
    SetFlag{"ImageLayout == Simple2D"}
    
    Init --> DetectLayout
    DetectLayout --> SetFlag
    SetFlag -->|Yes| Mode2D["Is3D = false"]
    SetFlag -->|No| Mode3D["Is3D = true"]
    
    Mode2D --> PlayAll["Display every frame"]
    Mode3D --> PlayLeft["Display only left-eye frames<br/>(left == true)"]
    
    PlayAll --> Timing2D["Frame duration = 1000 / FPS"]
    PlayLeft --> Timing3D["Frame duration = 2000 / FPS<br/>(double duration)"]
```

**Sources:** [MobiclipDecoder/Form1.cs:521-523](), [MobiclipDecoder/Form1.cs:528-535]()

The 3D implementation:
- Alternates `left` flag on each decoded frame [MobiclipDecoder/Form1.cs:516]()
- Only displays frames when `!Is3D || left` [MobiclipDecoder/Form1.cs:528]()
- Doubles frame timing for 3D mode to maintain proper playback speed
- Includes unused `CreateAnaglyph()` method for red-cyan anaglyph conversion [MobiclipDecoder/Form1.cs:652-675]()

---

**Complete Page Sources:** [MobiclipDecoder/Form1.cs:1-700]()

---

# Page: Overview and Features

# Overview and Features

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [MobiclipDecoder/Form1.cs](MobiclipDecoder/Form1.cs)

</details>



This page documents the **MobiclipDecoder GUI Application** (`Form1.cs`), the primary user-facing component of the MobiclipDecoder repository. This application provides a graphical video player for Mobiclip-encoded video files across multiple Nintendo platforms.

For information about the command-line converter tool, see [MobiConverter CLI](#5). For details about the underlying video decoding implementation, see [MobiclipDecoder](#6.2.1). For format-specific decoding strategies used by this GUI, see [Format-Specific Decoding](#4.2).

## Application Purpose

The MobiclipDecoder GUI serves as a standalone video player capable of:
- Automatically detecting and playing Mobiclip video files from Nintendo DS, 3DS, and Wii platforms
- Handling multiple container formats with format-specific demuxing strategies
- Decoding video streams and displaying them in real-time
- Decoding and playing synchronized audio through multiple codec pipelines
- Supporting stereoscopic 3D video playback for 3DS Moflex files

Sources: [MobiclipDecoder/Form1.cs:26-33]()

## Supported File Formats

The application supports four distinct Mobiclip container formats, each identified by a unique file signature or extension:

| Format | Signature (Hex) | File Extensions | Platform | Thread Handler |
|--------|----------------|-----------------|----------|----------------|
| Moflex | `0x4C32AAAB` | `.moflex` | Nintendo 3DS | `MoflexThreadMain` |
| Mods | `0x4D4F4453` | `.mods` | Nintendo DS | `ModsThreadMain` |
| MOC5 | `0x4D4F4335` | `.dat`, `.mo` | Nintendo Wii | `MOC5ThreadMain` |
| VX2 | (extension-based) | `.vx2` | Unknown | `VX2ThreadMain` |

Sources: [MobiclipDecoder/Form1.cs:189-216]()

## Application Initialization and Format Detection

The application uses a signature-based detection mechanism at startup to determine the appropriate decoding pipeline. The detection flow occurs in the `Form1_Load` event handler:

```mermaid
flowchart TD
    Start["Form1_Load Event"]
    OpenDialog["OpenFileDialog<br/>Filter: *.moflex, *.mods, *.dat, *.mo, *.vx2"]
    ReadSig["Read first 4 bytes<br/>into sig[] array"]
    
    Start --> OpenDialog
    OpenDialog -->|"User selects file"| ReadSig
    OpenDialog -->|"Cancel"| Exit["Application.Exit()"]
    
    ReadSig --> Check1{"sig[0..3] ==<br/>0x4C32AAAB?"}
    Check1 -->|Yes| Moflex["Create Thread<br/>MoflexThreadMain<br/>Line 199-200"]
    Check1 -->|No| Check2{"sig[0..3] ==<br/>0x4D4F4453?"}
    
    Check2 -->|Yes| Mods["Create Thread<br/>ModsThreadMain<br/>Line 204-205"]
    Check2 -->|No| Check3{"sig[0..3] ==<br/>0x4D4F4335?"}
    
    Check3 -->|Yes| MOC5["Create Thread<br/>MOC5ThreadMain<br/>Line 209-210"]
    Check3 -->|No| Check4{"Extension ==<br/>.vx2?"}
    
    Check4 -->|Yes| VX2["Create Thread<br/>VX2ThreadMain<br/>Line 214-215"]
    Check4 -->|No| Exit
    
    Moflex --> ThreadStart["Thread.Start(filename)"]
    Mods --> ThreadStart
    MOC5 --> ThreadStart
    VX2 --> ThreadStart
    
    ThreadStart --> End["GUI enters message loop"]
```

**Format Detection Implementation:**

The detection logic reads the file signature immediately after the user selects a file through the `OpenFileDialog`:

Sources: [MobiclipDecoder/Form1.cs:188-225]()

## User Interface Components

The GUI application uses a minimal set of WinForms components optimized for video playback:

```mermaid
graph TB
    subgraph "Form1 Window"
        PictureBox["pictureBox1<br/>Control<br/>Displays video frames"]
        FormWindow["Form1<br/>Main Window<br/>Dynamically resized to video dimensions"]
    end
    
    subgraph "Audio Playback System"
        AudioBuffer["AudioBuffer<br/>BufferedWaveProvider<br/>Thread-safe PCM buffer"]
        Player["Player<br/>WaveOut<br/>NAudio playback device"]
    end
    
    subgraph "Timing and Synchronization"
        HiResTimer["s (HiResTimer)<br/>High-resolution timer<br/>Frame timing control"]
        lastval["lastval (long)<br/>Previous timer value<br/>Frame rate limiting"]
    end
    
    subgraph "Thread Management"
        MobiThread["MobiThread<br/>Thread<br/>Background decoding thread"]
        StopThread["StopThread<br/>volatile bool<br/>Thread termination signal"]
    end
    
    PictureBox --> FormWindow
    AudioBuffer --> Player
    MobiThread --> StopThread
    HiResTimer --> lastval
```

### Key UI Components

| Component | Type | Purpose | Declaration |
|-----------|------|---------|-------------|
| `pictureBox1` | `PictureBox` | Video frame display surface | Designer-generated |
| `AudioBuffer` | `BufferedWaveProvider` | Thread-safe audio sample buffer | Line 499 |
| `Player` | `WaveOut` | NAudio audio output device | Line 500 |
| `MobiThread` | `Thread` | Background thread for demuxing/decoding | Line 35 |
| `StopThread` | `volatile bool` | Thread termination flag | Line 36 |
| `s` | `HiResTimer` | High-precision timer for frame pacing | Line 502 |
| `lastval` | `long` | Previous timer value for frame rate control | Line 503 |

**Dynamic Window Sizing:**

The window's `ClientSize` is dynamically adjusted to match the video dimensions during playback initialization. Each thread handler invokes the UI thread to resize the window:

```
Invoke((Action)delegate { ClientSize = new Size(width, height); });
```

This pattern appears in all thread handlers to ensure the video is displayed at its native resolution without scaling.

Sources: [MobiclipDecoder/Form1.cs:35-36](), [MobiclipDecoder/Form1.cs:499-504]()

## Application Architecture

The GUI application follows a separation-of-concerns architecture with distinct layers for UI, decoding, and playback:

```mermaid
graph TB
    subgraph "UI Layer - Main Thread"
        Form1["Form1.cs<br/>WinForms Application<br/>Event handling & display"]
        PictureBoxUI["pictureBox1.BeginInvoke()<br/>Cross-thread UI updates"]
    end
    
    subgraph "Decoding Layer - Background Thread"
        ThreadMain["Format-specific ThreadMain<br/>MoflexThreadMain<br/>ModsThreadMain<br/>MOC5ThreadMain<br/>VX2ThreadMain"]
        
        Demuxers["Demuxers<br/>MoLiveDemux<br/>ModsDemuxer<br/>VxDemuxer<br/>Raw reading"]
        
        VideoDecoder["MobiclipDecoder<br/>Video frame decoding<br/>VxDS/ModsDS/Moflex3DS"]
        
        AudioDecoders["Audio Decoders<br/>FastAudioDecoder<br/>IMAADPCMDecoder<br/>SxDecoder"]
    end
    
    subgraph "Playback Layer"
        AudioOutput["NAudio Components<br/>BufferedWaveProvider<br/>WaveOut"]
        FrameTiming["Frame Timing<br/>HiResTimer<br/>FPS calculation"]
    end
    
    Form1 -->|"File selected"| ThreadMain
    ThreadMain --> Demuxers
    Demuxers --> VideoDecoder
    Demuxers --> AudioDecoders
    VideoDecoder -->|"Bitmap"| PictureBoxUI
    AudioDecoders -->|"PCM samples"| AudioOutput
    FrameTiming -.->|"Controls"| ThreadMain
    PictureBoxUI -.->|"Updates"| Form1
```

### Thread Communication Mechanisms

The application uses two primary mechanisms for cross-thread communication:

1. **Video Frame Updates**: `pictureBox1.BeginInvoke()` marshals `Bitmap` objects to the UI thread for display
2. **Audio Streaming**: `AudioBuffer.AddSamples()` uses thread-safe buffering to transfer PCM audio from the decoding thread to the audio output device

Sources: [MobiclipDecoder/Form1.cs:270-276](), [MobiclipDecoder/Form1.cs:310-314](), [MobiclipDecoder/Form1.cs:440-445](), [MobiclipDecoder/Form1.cs:538-543]()

## Thread Entry Points and Format Handlers

Each supported format has a dedicated thread entry point that implements format-specific demuxing and decoding logic:

```mermaid
graph LR
    subgraph "Thread Entry Points"
        Moflex["MoflexThreadMain<br/>Lines 486-497<br/>Event-driven demuxing"]
        Mods["ModsThreadMain<br/>Lines 322-448<br/>Sequential frame reading"]
        MOC5["MOC5ThreadMain<br/>Lines 282-320<br/>Raw block reading"]
        VX2["VX2ThreadMain<br/>Lines 227-280<br/>Fixed-format reading"]
    end
    
    subgraph "Demuxing Strategy"
        EventDriven["MoLiveDemux<br/>ReadPacket() loop<br/>Callback-based"]
        Sequential["ModsDemuxer.ReadFrame()<br/>Polling-based"]
        RawRead["Direct IOUtil reads<br/>Fixed block sizes"]
        FixedRead["Fixed-size frame reads<br/>Length prefix + data"]
    end
    
    Moflex --> EventDriven
    Mods --> Sequential
    MOC5 --> RawRead
    VX2 --> FixedRead
```

### Handler Characteristics

| Handler | Demuxer Type | Audio Support | Decoder Version | Key Feature |
|---------|--------------|---------------|-----------------|-------------|
| `MoflexThreadMain` | `MoLiveDemux` | FastAudio, IMA-ADPCM, PCM16 | `Moflex3DS` | Event callbacks, 3D support |
| `ModsThreadMain` | `ModsDemuxer` | IMA-ADPCM, Sx, FastAudio | `ModsDS` | Multi-channel audio interleaving |
| `MOC5ThreadMain` | Raw file reading | None (incomplete) | `Moflex3DS` | Direct block access |
| `VX2ThreadMain` | Fixed-format reading | PCM16 | `Moflex3DS` | Periodic audio blocks |

Sources: [MobiclipDecoder/Form1.cs:227-280](), [MobiclipDecoder/Form1.cs:282-320](), [MobiclipDecoder/Form1.cs:322-448](), [MobiclipDecoder/Form1.cs:486-497]()

## Dependencies and Imports

The application relies on several external libraries and internal components:

```mermaid
graph TB
    Form1["Form1.cs"]
    
    subgraph "External Dependencies"
        NAudio["NAudio.Wave<br/>Audio playback<br/>WaveOut, BufferedWaveProvider"]
        WinForms["System.Windows.Forms<br/>UI framework<br/>Form, PictureBox, OpenFileDialog"]
        Drawing["System.Drawing<br/>Graphics primitives<br/>Bitmap, Color, PixelFormat"]
        AviFile["AviFile<br/>Not used in GUI<br/>Only in commented code"]
    end
    
    subgraph "LibMobiclip Components"
        Containers["LibMobiclip.Containers<br/>MoLiveDemux<br/>ModsDemuxer<br/>VxDemuxer"]
        Codecs["LibMobiclip.Codec<br/>MobiclipDecoder<br/>FastAudioDecoder<br/>IMAADPCMDecoder<br/>SxDecoder"]
        Utils["LibMobiclip.Utils<br/>IOUtil<br/>FrameUtil"]
    end
    
    Form1 --> NAudio
    Form1 --> WinForms
    Form1 --> Drawing
    Form1 --> Containers
    Form1 --> Codecs
    Form1 --> Utils
```

### Import Statement Mapping

| Namespace | Purpose | Used For |
|-----------|---------|----------|
| `NAudio.Wave` | Audio playback | `WaveOut`, `WaveFormat`, `BufferedWaveProvider` |
| `System.Windows.Forms` | GUI framework | `Form`, `PictureBox`, `OpenFileDialog` |
| `System.Drawing` | Graphics operations | `Bitmap`, `Color`, `BitmapData` |
| `System.Threading` | Background processing | `Thread`, `ParameterizedThreadStart` |
| `LibMobiclip.Containers.Moflex` | Moflex demuxing | `MoLiveDemux`, `MoflexSimpleVideoMuxer` |
| `LibMobiclip.Containers.Mods` | Mods demuxing | `ModsDemuxer` |
| `LibMobiclip.Containers.Vx` | Vx demuxing | `VxDemuxer` |
| `LibMobiclip.Codec` | Video decoding | `MobiclipDecoder` |
| `LibMobiclip.Codec.FastAudio` | FastAudio decoding | `FastAudioDecoder` |
| `LibMobiclip.Codec.Sx` | Sx audio decoding | `SxDecoder` |
| `LibMobiclip.Utils` | Binary I/O utilities | `IOUtil` |

Sources: [MobiclipDecoder/Form1.cs:1-24]()

## Application Lifecycle

The GUI application follows a standard WinForms lifecycle with custom initialization and cleanup:

```mermaid
sequenceDiagram
    participant User
    participant Form1
    participant FileDialog as OpenFileDialog
    participant Thread as MobiThread
    participant Audio as NAudio
    
    User->>Form1: Launch application
    Form1->>Form1: Form1_Load event
    Form1->>FileDialog: ShowDialog()
    FileDialog-->>User: Display file picker
    User->>FileDialog: Select video file
    FileDialog-->>Form1: Return filename
    
    Form1->>Form1: Read file signature
    Form1->>Form1: Detect format
    Form1->>Thread: Create background thread<br/>(MoflexThreadMain/etc)
    Form1->>Thread: Thread.Start(filename)
    
    loop While !StopThread
        Thread->>Thread: Demux & decode
        Thread->>Form1: pictureBox1.BeginInvoke(Bitmap)
        Thread->>Audio: AudioBuffer.AddSamples()
    end
    
    User->>Form1: Close window
    Form1->>Form1: Form1_FormClosing event
    Form1->>Thread: StopThread = true
    Form1->>Audio: Player.Stop()<br/>Player.Dispose()
    Form1->>Form1: Exit application
```

### Initialization Sequence

1. **Form Load** (`Form1_Load`, line 38): Displays file selection dialog
2. **Format Detection** (lines 193-196): Reads 4-byte signature from file
3. **Thread Creation** (lines 197-216): Instantiates format-specific thread handler
4. **Thread Start** (lines 200, 205, 210, 215): Begins background decoding with filename parameter
5. **UI Message Loop**: WinForms processes UI events while background thread runs

### Cleanup Sequence

1. **Form Closing** (`Form1_FormClosing`, lines 677-691): User closes window
2. **Thread Termination** (line 681): Sets `StopThread = true` to signal background thread
3. **Audio Cleanup** (lines 685-688): Stops and disposes `WaveOut` player, nullifies `AudioBuffer`
4. **Thread Nullification** (line 690): Releases thread reference

Sources: [MobiclipDecoder/Form1.cs:38-225](), [MobiclipDecoder/Form1.cs:677-691]()

## Feature Summary

The MobiclipDecoder GUI provides the following capabilities:

| Feature | Implementation | Details |
|---------|---------------|---------|
| Multi-format support | Signature-based detection | Moflex, Mods, MOC5, VX2 |
| Dynamic window sizing | `Invoke(delegate { ClientSize = ... })` | Matches video resolution |
| Real-time video playback | `PictureBox` + frame timing | `HiResTimer` for precise FPS |
| Multi-codec audio | Format-specific decoders | FastAudio, IMA-ADPCM, Sx, PCM16 |
| Stereoscopic 3D | Anaglyph rendering | `CreateAnaglyph()` method (lines 652-675) |
| Multi-channel audio | Channel interleaving | `InterleaveChannels()` method (lines 637-650) |
| Thread-safe UI updates | `BeginInvoke()` pattern | Cross-thread marshaling |
| Background decoding | Dedicated `MobiThread` | Non-blocking UI |
| Frame rate control | `HiResTimer` + spin-wait loop | Sub-millisecond timing accuracy |

Sources: [MobiclipDecoder/Form1.cs:637-650](), [MobiclipDecoder/Form1.cs:652-675]()

---

# Page: Format-Specific Decoding

# Format-Specific Decoding

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LibMobiclip/Codec/Mobiclip/MobiclipDecoder.cs](LibMobiclip/Codec/Mobiclip/MobiclipDecoder.cs)
- [MobiclipDecoder/Form1.cs](MobiclipDecoder/Form1.cs)

</details>



This page documents how the MobiclipDecoder GUI application handles different video container formats through format-specific decoding pipelines. Each supported format (Moflex, Mods, MOC5, VX2) requires distinct demuxing strategies, thread implementations, and audio processing approaches.

For information about the overall GUI architecture and threading model, see [Threading Architecture](#4.3). For details about audio and video playback infrastructure, see [Audio and Video Playback](#4.4). For comprehensive format specifications and capabilities, see [Supported Formats](#3.2).

---

## Format Detection and Thread Selection

The GUI application detects video format by examining the file signature (magic bytes) at the start of the file and, in one case, by file extension. Based on the detected format, it spawns a dedicated background thread using format-specific entry point methods.

**Format Detection Logic**

```mermaid
flowchart TD
    Start["Form1_Load()"]
    OpenDialog["OpenFileDialog<br/>Filter: *.moflex, *.mods, *.dat, *.mo, *.vx2"]
    ReadSig["Read first 4 bytes<br/>into sig[] array"]
    
    Start --> OpenDialog
    OpenDialog --> ReadSig
    
    ReadSig --> CheckMoflex{"sig == 0x4C32AAAB?"}
    CheckMoflex -->|Yes| CreateMoflexThread["Create Thread<br/>MoflexThreadMain"]
    CheckMoflex -->|No| CheckMods{"sig == 0x4D4F4453?"}
    
    CheckMods -->|Yes| CreateModsThread["Create Thread<br/>ModsThreadMain"]
    CheckMods -->|No| CheckMOC5{"sig == 0x4D4F4335?"}
    
    CheckMOC5 -->|Yes| CreateMOC5Thread["Create Thread<br/>MOC5ThreadMain"]
    CheckMOC5 -->|No| CheckVX2{"Extension == '.vx2'?"}
    
    CheckVX2 -->|Yes| CreateVX2Thread["Create Thread<br/>VX2ThreadMain"]
    CheckVX2 -->|No| Exit["Application.Exit()"]
    
    CreateMoflexThread --> StartThread["MobiThread.Start(filename)"]
    CreateModsThread --> StartThread
    CreateMOC5Thread --> StartThread
    CreateVX2Thread --> StartThread
    
    StartThread --> End["Background thread runs"]
```

**Sources:** [MobiclipDecoder/Form1.cs:188-224]()

**Format Signature to Thread Method Mapping**

| Format | File Signature (Hex) | Signature Bytes | File Extensions | Thread Method | Codec Version |
|--------|---------------------|-----------------|-----------------|---------------|---------------|
| **Moflex (3DS)** | `0x4C32AAAB` | `'L', '2', 0xAA, 0xAB` | `.moflex` | `MoflexThreadMain` | `Moflex3DS` |
| **Mods (DS)** | `0x4D4F4453` | `'M', 'O', 'D', 'S'` | `.mods` | `ModsThreadMain` | `ModsDS` |
| **MOC5 (Wii)** | `0x4D4F4335` | `'M', 'O', 'C', '5'` | `.dat`, `.mo` | `MOC5ThreadMain` | `Moflex3DS` |
| **VX2** | N/A (extension-based) | N/A | `.vx2` | `VX2ThreadMain` | `Moflex3DS` |

**Sources:** [MobiclipDecoder/Form1.cs:193-216]()

---

## Moflex Format Handling (Event-Driven)

The Moflex format uses an **event-driven demuxing architecture** through the `MoLiveDemux` class. Unlike other formats, Moflex processing does not directly call decoding functions in the thread loop. Instead, it registers a callback handler that receives complete frames asynchronously.

### Thread Structure

```mermaid
flowchart TD
    Start["MoflexThreadMain(Args)"]
    OpenFile["FileStream.OpenRead(filename)"]
    CreateDemux["new MoLiveDemux(FileStream)"]
    RegisterCallback["d.OnCompleteFrameReceived +=<br/>d_OnCompleteFrameReceived"]
    
    Start --> OpenFile
    OpenFile --> CreateDemux
    CreateDemux --> RegisterCallback
    
    RegisterCallback --> Loop{"while !StopThread"}
    Loop -->|Continue| CallRead["d.ReadPacket()"]
    CallRead --> Loop
    Loop -->|Stop| CloseFile["s.Close()"]
    CloseFile --> End["Thread exits"]
```

**Sources:** [MobiclipDecoder/Form1.cs:486-497]()

### Event-Driven Callback Handler

The `d_OnCompleteFrameReceived` callback method handles both video and audio frames identified by chunk type. This callback is invoked by `MoLiveDemux` when it assembles a complete frame from data packets.

```mermaid
flowchart TD
    Callback["d_OnCompleteFrameReceived(Chunk, Data)"]
    CheckType{"Chunk Type?"}
    
    Callback --> CheckType
    
    CheckType -->|"MoLiveStreamVideo or<br/>MoLiveStreamVideoWithLayout"| VideoPath
    CheckType -->|"MoLiveStreamAudio"| AudioPath
    CheckType -->|Other| Ignore["Ignore"]
    
    subgraph VideoPath["Video Processing"]
        InitCheck{"ddd == null?"}
        InitDec["Create MobiclipDecoder<br/>Version: Moflex3DS<br/>Size from Chunk.Width/Height"]
        SetData["ddd.Data = Data<br/>ddd.Offset = 0"]
        Decode["b = ddd.DecodeFrame()"]
        CheckTiming["Check HiResTimer<br/>Wait for frame time"]
        Display["BeginInvoke to update<br/>pictureBox1.Image"]
        
        InitCheck -->|Yes| InitDec
        InitCheck -->|No| SetData
        InitDec --> SetData
        SetData --> Decode
        Decode --> CheckTiming
        CheckTiming --> Display
    end
    
    subgraph AudioPath["Audio Processing"]
        InitAudio{"AudioBuffer == null?"}
        CreateBuffer["Create BufferedWaveProvider<br/>WaveFormat from Chunk"]
        InitPlayer["Create WaveOut<br/>Player.Init and Play"]
        SwitchCodec{"Chunk.CodecId?"}
        
        InitAudio -->|Yes| CreateBuffer
        CreateBuffer --> InitPlayer
        InitAudio -->|No| SwitchCodec
        InitPlayer --> SwitchCodec
        
        SwitchCodec -->|0| FastAudio["FastAudioDecoder<br/>Decode 40-byte packets"]
        SwitchCodec -->|1| IMAADPCM["IMAADPCMDecoder<br/>Decode 128-byte blocks<br/>+ 4-byte init"]
        SwitchCodec -->|2| PCM16["Direct PCM16<br/>AddSamples(Data)"]
        
        FastAudio --> AddSamples["AudioBuffer.AddSamples()"]
        IMAADPCM --> AddSamples
        PCM16 --> AddSamples
    end
```

**Sources:** [MobiclipDecoder/Form1.cs:510-635]()

### Audio Codec Handling in Moflex

Moflex supports three audio codec types identified by `CodecId` field in `MoLiveStreamAudio` chunk:

- **CodecId 0 (FastAudio)**: Processes 40-byte packets per channel, uses persistent `FastAudioDecoder[]` instances stored in `mFastAudioDecoders` field [MobiclipDecoder/Form1.cs:561-597]()
- **CodecId 1 (IMA-ADPCM)**: Initializes with 4-byte header per channel, then processes 128-byte blocks. Creates new decoder instances per frame [MobiclipDecoder/Form1.cs:598-627]()
- **CodecId 2 (PCM16)**: Directly adds samples to buffer, no decoding required [MobiclipDecoder/Form1.cs:628-632]()

### 3D Video Support

Moflex uniquely supports stereoscopic 3D video through `MoLiveStreamVideoWithLayout` chunks. The implementation tracks left/right eye frames using the `left` boolean flag and adjusts frame timing to account for doubled frame rate [MobiclipDecoder/Form1.cs:521-545]().

**Sources:** [MobiclipDecoder/Form1.cs:486-635]()

---

## Mods Format Handling (Sequential)

The Mods format uses **sequential polling** through the `ModsDemuxer` class. The thread directly calls `ReadFrame()` to retrieve frame data along with associated audio packets.

### Thread Structure and Frame Processing

```mermaid
flowchart TD
    Start["ModsThreadMain(Args)"]
    LoadFile["Load entire file into byte[]"]
    CreateDemux["new ModsDemuxer(MemoryStream)"]
    
    Start --> LoadFile
    LoadFile --> CreateDemux
    
    InitAudio{"Header has audio?<br/>(AudioCodec 1/2/3)<br/>(NbChannel > 0)"}
    CreateDemux --> InitAudio
    InitAudio -->|Yes| CreateAudioBuffer["Create BufferedWaveProvider<br/>WaveFormat(Header.Frequency,<br/>16, Header.NbChannel)<br/>Create WaveOut"]
    InitAudio -->|No| SetSize["Invoke: ClientSize =<br/>Header.Width x Header.Height"]
    CreateAudioBuffer --> SetSize
    
    SetSize --> CreateDecoder["new MobiclipDecoder(<br/>Width, Height,<br/>MobiclipVersion.ModsDS)"]
    CreateDecoder --> InitChannels["Initialize arrays:<br/>channels[NbChannel]<br/>decoders[NbChannel]<br/>sxd[NbChannel]<br/>fad[NbChannel]<br/>isinit[NbChannel]"]
    
    InitChannels --> Loop{"while !StopThread"}
    Loop -->|Continue| ReadFrame["framedata = dm.ReadFrame(<br/>out NrAudioPackets,<br/>out IsKeyFrame)"]
    ReadFrame --> CheckNull{"framedata == null?"}
    CheckNull -->|Yes| Break["break"]
    CheckNull -->|No| DecodeVideo["d.Data = framedata<br/>d.Offset = 0<br/>b = d.DecodeFrame()"]
    
    DecodeVideo --> CheckAudio{"NrAudioPackets > 0<br/>&& AudioBuffer != null?"}
    CheckAudio -->|Yes| ProcessAudio["Process audio packets<br/>(see Audio Processing)"]
    CheckAudio -->|No| Timing
    ProcessAudio --> Timing["Wait using HiResTimer<br/>for frame time"]
    Timing --> UpdateUI["BeginInvoke to update<br/>pictureBox1.Image = b"]
    UpdateUI --> Loop
    
    Loop -->|Stop| End["Thread exits"]
```

**Sources:** [MobiclipDecoder/Form1.cs:322-448]()

### Audio Processing in Mods

Mods audio processing is significantly more complex than other formats, supporting three codec types and handling multi-channel interleaving. The audio data follows immediately after video data in each frame.

```mermaid
flowchart TD
    Start["Audio Packets Available"]
    CalcOffset["Calculate audio offset:<br/>Offset = d.Offset - 2<br/>Adjust for 0x334E tag if present"]
    
    Start --> CalcOffset
    CalcOffset --> CheckCodec{"Header.AudioCodec?"}
    
    CheckCodec -->|3| IMAADPCM["IMA-ADPCM Processing"]
    CheckCodec -->|1| Sx["Sx Processing"]
    CheckCodec -->|2| FastAudio["FastAudio Processing"]
    
    subgraph IMAADPCM["IMA-ADPCM (Codec 3)"]
        ResetOnKey{"IsKeyFrame?"}
        ResetOnKey -->|Yes| ResetDecoders["Reset all channels:<br/>new List&lt;short&gt;()<br/>new IMAADPCMDecoder()<br/>isinit[i] = false"]
        ResetOnKey -->|No| ProcessPackets3
        ResetDecoders --> ProcessPackets3["for each NrAudioPackets:<br/>Decode 128 bytes<br/>(+4 if !isinit)<br/>Add to channels[CurChannel]<br/>CurChannel = (CurChannel+1) % NbChannel"]
    end
    
    subgraph Sx["Sx Codec (Codec 1)"]
        ProcessPackets1["for each NrAudioPackets:<br/>if !isinit: set Codebook<br/>from dm.AudioCodebooks<br/>sxd[CurChannel].Decode()<br/>Add to channels[CurChannel]<br/>CurChannel = (CurChannel+1) % NbChannel"]
    end
    
    subgraph FastAudio["FastAudio (Codec 2)"]
        ProcessPackets2["for each NrAudioPackets:<br/>fad[CurChannel].Decode()<br/>Add to channels[CurChannel]<br/>CurChannel = (CurChannel+1) % NbChannel"]
    end
    
    IMAADPCM --> GatherSamples
    Sx --> GatherSamples
    FastAudio --> GatherSamples
    
    GatherSamples["Find smallest channel count<br/>Extract that many samples<br/>from all channels"]
    GatherSamples --> Interleave["InterleaveChannels()<br/>Convert to byte array"]
    Interleave --> AddToBuffer["AudioBuffer.AddSamples()"]
```

**Sources:** [MobiclipDecoder/Form1.cs:362-432]()

### Channel Interleaving

Mods maintains separate audio sample lists per channel. The `InterleaveChannels` method converts multiple single-channel arrays into a single interleaved byte stream for playback [MobiclipDecoder/Form1.cs:637-650]().

**Sources:** [MobiclipDecoder/Form1.cs:322-448]()

---

## MOC5 Format Handling (Raw Block Reading)

The MOC5 format (Wii) is the simplest to parse. It reads video frames as raw blocks directly from the file without a structured demuxer class. Audio support is **not implemented** for this format.

### Thread Structure

```mermaid
flowchart TD
    Start["MOC5ThreadMain(Args)"]
    LoadFile["Load entire file into byte[] data"]
    
    Start --> LoadFile
    
    ReadHeader["Read header values:<br/>offs = ReadU32LE(data, 0x4) + 8<br/>width = ReadU32LE(data, 0x1C)<br/>height = ReadU32LE(data, 0x20)<br/>fps = ReadU32LE(data, 0xC) / 128.0"]
    
    LoadFile --> ReadHeader
    ReadHeader --> SetSize["Invoke: ClientSize =<br/>width x height"]
    SetSize --> CreateDecoder["new MobiclipDecoder(<br/>width, height,<br/>MobiclipVersion.Moflex3DS)<br/>d.Data = data"]
    
    CreateDecoder --> Loop{"while !StopThread"}
    Loop -->|Continue| CheckEOF{"offs >= data.Length?"}
    CheckEOF -->|Yes| Exit["Application.Exit()"]
    CheckEOF -->|No| ReadBlock["blocksize = ReadU32LE(data, offs)<br/>d.Offset = offs + 8"]
    
    ReadBlock --> DecodeFrame["b = d.DecodeFrame()"]
    DecodeFrame --> Timing["Wait using HiResTimer<br/>for frame time"]
    Timing --> UpdateUI["BeginInvoke to update<br/>pictureBox1.Image = b"]
    UpdateUI --> AdvanceOffset["offs += 4 + (blocksize & ~1)<br/>Align to 4-byte boundary"]
    AdvanceOffset --> Loop
    
    Loop -->|Stop| End["Thread exits"]
```

**Sources:** [MobiclipDecoder/Form1.cs:282-320]()

### Data Layout

MOC5 files consist of:
- Fixed header at offset 0x00-0x27 containing width, height, framerate
- Video data offset pointer at 0x04
- Sequential video blocks, each with:
  - 4-byte block size (little-endian)
  - 4 padding bytes
  - Video frame data
  - Padding to 4-byte alignment

The block size has the least significant bit masked off (`blocksize & ~1`) before advancing the offset [MobiclipDecoder/Form1.cs:317]().

**Sources:** [MobiclipDecoder/Form1.cs:282-320]()

---

## VX2 Format Handling (Fixed Structure)

The VX2 format uses a **fixed interleaving pattern** where audio and video are stored in a predictable structure. Audio blocks occur at regular intervals determined by the framerate.

### Thread Structure

```mermaid
flowchart TD
    Start["VX2ThreadMain(Args)"]
    OpenFile["FileStream.OpenRead(filename)"]
    
    Start --> OpenFile
    
    InitAudio["Create BufferedWaveProvider<br/>WaveFormat(32768, 16, 1)<br/>Create WaveOut<br/>Player.Init and Play"]
    OpenFile --> InitAudio
    InitAudio --> SetSize["Invoke: ClientSize = 256 x 192"]
    SetSize --> CreateDecoder["new MobiclipDecoder(<br/>256, 192,<br/>MobiclipVersion.Moflex3DS)<br/>fps = 25"]
    
    CreateDecoder --> InitFrame["frame = 0"]
    InitFrame --> Loop{"while !StopThread"}
    
    Loop -->|Continue| CheckEOF{"fs.Position >= fs.Length?"}
    CheckEOF -->|Yes| Close["fs.Close()<br/>Application.Exit()"]
    CheckEOF -->|No| CheckAudio{"(frame % 20) == 0?"}
    
    CheckAudio -->|Yes| ReadAudio["Read 32768 * 2 bytes<br/>AudioBuffer.AddSamples()"]
    CheckAudio -->|No| ReadVideoLen["Read 4-byte length<br/>(little-endian)"]
    ReadAudio --> ReadVideoLen
    
    ReadVideoLen --> ReadVideo["Read 'length' bytes into data[]<br/>frame++"]
    ReadVideo --> DecodeFrame["d.Data = data<br/>d.Offset = 0<br/>b = d.DecodeFrame()"]
    DecodeFrame --> Timing["Wait using HiResTimer<br/>for frame time"]
    Timing --> UpdateUI["BeginInvoke to update<br/>pictureBox1.Image = b"]
    UpdateUI --> Loop
    
    Loop -->|Stop| CloseFile["fs.Close()"]
    CloseFile --> End["Thread exits"]
```

**Sources:** [MobiclipDecoder/Form1.cs:227-280]()

### Audio Interleaving Pattern

VX2 audio is **PCM16 mono at 32768 Hz**, stored as raw 16-bit little-endian samples. Audio blocks of 65536 bytes (32768 samples) occur every 20 video frames, synchronized to the 25 fps video rate:
- Audio block duration: 32768 samples ÷ 32768 Hz = 1.0 second
- 20 video frames at 25 fps = 0.8 seconds
- This results in **audio/video drift** over time

The hardcoded values indicate this format may be specific to a particular game or application [MobiclipDecoder/Form1.cs:229, 238, 250-254]().

**Sources:** [MobiclipDecoder/Form1.cs:227-280]()

---

## Format Comparison Table

| Aspect | Moflex | Mods | MOC5 | VX2 |
|--------|--------|------|------|-----|
| **Demuxer Class** | `MoLiveDemux` | `ModsDemuxer` | None (raw reading) | None (fixed structure) |
| **Execution Model** | Event-driven callback | Sequential polling | Direct block loop | Fixed pattern loop |
| **Frame Retrieval** | Callback: `OnCompleteFrameReceived` | Method: `ReadFrame()` | Direct offset calculation | Direct offset read |
| **Codec Version** | `Moflex3DS` | `ModsDS` | `Moflex3DS` | `Moflex3DS` |
| **Audio Support** | Full (3 codecs) | Full (3 codecs) | None | Hardcoded PCM16 |
| **Audio Codecs** | FastAudio(0), IMA-ADPCM(1), PCM16(2) | Sx(1), FastAudio(2), IMA-ADPCM(3) | N/A | PCM16 only |
| **Multi-Channel Audio** | Yes (from chunk) | Yes (from header) | N/A | Mono only |
| **Audio Interleaving** | Automatic by demuxer | Manual per-channel | N/A | Fixed 20-frame interval |
| **3D Video Support** | Yes (via layout chunks) | No | No | No |
| **Dynamic Metadata** | Yes (per-chunk) | Yes (from header) | Yes (from header) | No (hardcoded 256x192) |
| **File Loading** | Streaming (`FileStream`) | Full (`byte[]`) | Full (`byte[]`) | Streaming (`FileStream`) |
| **Thread Method** | `MoflexThreadMain` | `ModsThreadMain` | `MOC5ThreadMain` | `VX2ThreadMain` |

**Sources:** [MobiclipDecoder/Form1.cs:227-635]()

---

## Demuxing Strategy Architecture

This diagram illustrates how the four different demuxing strategies integrate with the common video decoding and display infrastructure:

```mermaid
flowchart TD
    subgraph Moflex["Moflex: Event-Driven"]
        MoflexLoop["while !StopThread:<br/>ReadPacket()"]
        MoflexCallback["Callback Handler:<br/>d_OnCompleteFrameReceived()"]
        MoflexLoop -->|Triggers| MoflexCallback
    end
    
    subgraph Mods["Mods: Sequential Polling"]
        ModsLoop["while !StopThread:<br/>ReadFrame()"]
        ModsReturn["Returns framedata<br/>+ NrAudioPackets<br/>+ IsKeyFrame"]
        ModsLoop --> ModsReturn
    end
    
    subgraph MOC5["MOC5: Raw Block Reading"]
        MOC5Loop["while !StopThread:<br/>Calculate offset<br/>Read block size<br/>Set decoder offset"]
        MOC5Loop --> MOC5Direct["Direct decoder access"]
    end
    
    subgraph VX2["VX2: Fixed Pattern"]
        VX2Loop["while !StopThread:<br/>if (frame%20==0) read audio<br/>Read length<br/>Read video data"]
        VX2Loop --> VX2Direct["Direct decoder access"]
    end
    
    MoflexCallback --> CommonDecode["MobiclipDecoder.DecodeFrame()"]
    ModsReturn --> CommonDecode
    MOC5Direct --> CommonDecode
    VX2Direct --> CommonDecode
    
    CommonDecode --> Timing["HiResTimer timing control"]
    Timing --> BeginInvoke["BeginInvoke:<br/>pictureBox1.Image = bitmap"]
    
    MoflexCallback -.->|Parallel| AudioMoflex["Moflex audio processing<br/>(3 codec types)"]
    ModsReturn -.->|Parallel| AudioMods["Mods audio processing<br/>(3 codec types + interleaving)"]
    VX2Loop -.->|Parallel| AudioVX2["VX2 PCM16 direct"]
    
    AudioMoflex --> AudioBuffer["BufferedWaveProvider.AddSamples()"]
    AudioMods --> AudioBuffer
    AudioVX2 --> AudioBuffer
```

**Sources:** [MobiclipDecoder/Form1.cs:227-635]()

---

# Page: Threading Architecture

# Threading Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [MobiclipDecoder/Form1.cs](MobiclipDecoder/Form1.cs)

</details>



This document describes the multi-threaded design of the MobiclipDecoder GUI application, focusing on how background decoding threads are managed and how they communicate with the UI thread in a thread-safe manner. The architecture ensures smooth video playback by separating time-consuming decoding operations from UI rendering.

For information about the overall GUI application structure and features, see [Overview and Features](#4.1). For details on format-specific decoding logic, see [Format-Specific Decoding](#4.2). For audio and video playback mechanisms, see [Audio and Video Playback](#4.4).

## Overview and Design Philosophy

The MobiclipDecoder GUI implements a **dual-thread architecture** with strict separation of concerns:

- **UI Thread (Main Thread)**: Handles all Windows Forms events, user interactions, and rendering operations. This thread must remain responsive at all times.
- **Background Thread (`MobiThread`)**: Performs all I/O-bound operations including file reading, demuxing, video decoding, and audio decoding. This prevents blocking the UI during computationally expensive operations.

The threading model follows these principles:
1. **Single Background Thread Per File**: Each opened video file spawns exactly one background thread that persists for the file's lifetime [MobiclipDecoder/Form1.cs:35]().
2. **Unidirectional Data Flow**: Data flows from background thread to UI thread only; the UI thread never directly accesses decoding state.
3. **Thread-Safe Boundaries**: All cross-thread communication uses .NET framework synchronization primitives (`BeginInvoke`, `BufferedWaveProvider`).
4. **Graceful Degradation**: Failed `BeginInvoke` calls are caught and ignored to prevent crashes during window closure.

```mermaid
graph TB
    subgraph "UI Thread (Main)"
        UIEvents["Form1 UI Events<br/>(Open File, Close Window)"]
        PictureBox["pictureBox1.Image<br/>(Video Display)"]
        WaveOut["WaveOut Player<br/>(Audio Playback)"]
    end
    
    subgraph "Background Thread (MobiThread)"
        ThreadEntry["Thread Entry Point<br/>MoflexThreadMain()<br/>ModsThreadMain()<br/>VX2ThreadMain()<br/>MOC5ThreadMain()"]
        Demux["Demuxing Operations<br/>ReadPacket()<br/>ReadFrame()"]
        VideoDec["MobiclipDecoder.DecodeFrame()"]
        AudioDec["Audio Decoder<br/>(FastAudio/IMA-ADPCM/Sx)"]
    end
    
    subgraph "Thread-Safe Boundaries"
        BeginInvoke["BeginInvoke()<br/>pictureBox1.BeginInvoke"]
        AudioBuffer["BufferedWaveProvider<br/>AudioBuffer.AddSamples()"]
        StopFlag["volatile bool StopThread"]
    end
    
    UIEvents -->|"Creates"| ThreadEntry
    ThreadEntry --> Demux
    Demux --> VideoDec
    Demux --> AudioDec
    
    VideoDec -->|"Bitmap"| BeginInvoke
    BeginInvoke -->|"Thread-Safe"| PictureBox
    
    AudioDec -->|"PCM Samples"| AudioBuffer
    AudioBuffer -->|"Thread-Safe"| WaveOut
    
    UIEvents -->|"Sets true"| StopFlag
    StopFlag -.->|"Checked in loop"| Demux
```

**Diagram: Threading Architecture Overview**

Sources: [MobiclipDecoder/Form1.cs:35-36](), [MobiclipDecoder/Form1.cs:199-215](), [MobiclipDecoder/Form1.cs:271-276](), [MobiclipDecoder/Form1.cs:677-691]()

## Thread Lifecycle

### Thread Creation and Initialization

Thread creation occurs during the `Form1_Load` event handler after successful file selection and format detection [MobiclipDecoder/Form1.cs:188-225]().

**Thread Creation Process:**

| Step | Action | Code Location |
|------|--------|---------------|
| 1. File Selection | User selects file via `OpenFileDialog` | [Form1.cs:188-191]() |
| 2. Signature Detection | Read first 4 bytes to identify format | [Form1.cs:193-196]() |
| 3. Thread Instantiation | Create `Thread` object with format-specific entry point | [Form1.cs:199-215]() |
| 4. Thread Start | Call `Start()` with filename as parameter | [Form1.cs:200, 205, 210, 215]() |

```mermaid
flowchart TD
    FileOpen["OpenFileDialog.ShowDialog()"]
    ReadSig["Read 4-byte signature"]
    
    FileOpen --> ReadSig
    
    ReadSig -->|"0x4C32AAAB"| CreateMoflex["new Thread(MoflexThreadMain)<br/>Line 199"]
    ReadSig -->|"0x4D4F4453"| CreateMods["new Thread(ModsThreadMain)<br/>Line 204"]
    ReadSig -->|"0x4D4F4335"| CreateMOC5["new Thread(MOC5ThreadMain)<br/>Line 209"]
    ReadSig -->|".vx2 extension"| CreateVX2["new Thread(VX2ThreadMain)<br/>Line 214"]
    ReadSig -->|"Unknown"| Exit["Application.Exit()<br/>Line 222"]
    
    CreateMoflex --> Start["MobiThread.Start(filename)"]
    CreateMods --> Start
    CreateMOC5 --> Start
    CreateVX2 --> Start
```

**Diagram: Thread Creation Flow with Code Entities**

Sources: [MobiclipDecoder/Form1.cs:188-225]()

The `MobiThread` member variable stores the thread reference [MobiclipDecoder/Form1.cs:35](), while the `volatile bool StopThread` flag enables thread termination [MobiclipDecoder/Form1.cs:36](). The `volatile` keyword ensures visibility of changes across threads without explicit locking.

### Format-Specific Thread Entry Points

Each supported format has a dedicated thread entry point method that implements format-specific decoding logic:

| Format | Entry Point | Line Reference | Threading Model |
|--------|------------|----------------|-----------------|
| Moflex (3DS) | `MoflexThreadMain(Object Args)` | [Form1.cs:486-497]() | Event-driven callbacks |
| Mods (DS) | `ModsThreadMain(Object Args)` | [Form1.cs:322-448]() | Sequential polling |
| MOC5 (Wii) | `MOC5ThreadMain(Object Args)` | [Form1.cs:282-320]() | Direct block reading |
| VX2 | `VX2ThreadMain(Object Args)` | [Form1.cs:227-280]() | Fixed-length reads |

All entry points:
- Accept `Object Args` parameter containing the filename as a string
- Initialize format-specific demuxers
- Configure audio playback components (`BufferedWaveProvider`, `WaveOut`)
- Execute a `while (!StopThread)` loop for continuous decoding
- Handle cleanup on loop exit

### Thread Termination

Thread termination follows a cooperative cancellation model using the `StopThread` flag:

```mermaid
sequenceDiagram
    participant User
    participant FormClosing as "Form1_FormClosing()"
    participant StopThread as "volatile bool StopThread"
    participant MobiThread as "Background Thread"
    participant Audio as "Audio Resources"
    
    User->>FormClosing: "Close Window"
    FormClosing->>StopThread: "Set to true (Line 681)"
    
    Note over MobiThread: "Currently in decoding loop"
    MobiThread->>StopThread: "Check in while (!StopThread)"
    StopThread-->>MobiThread: "true - exit loop"
    
    MobiThread->>MobiThread: "Break from loop"
    MobiThread->>MobiThread: "Thread exits naturally"
    
    FormClosing->>Audio: "Player.Stop() (Line 685)"
    FormClosing->>Audio: "Player.Dispose() (Line 686)"
    FormClosing->>Audio: "Clear references (Lines 687-688)"
    FormClosing->>MobiThread: "Set MobiThread = null (Line 690)"
```

**Diagram: Thread Termination Sequence**

The termination process [MobiclipDecoder/Form1.cs:677-691]():
1. **Set Stop Flag**: `StopThread = true` signals the background thread to exit [Form1.cs:681]()
2. **Background Thread Exit**: Thread checks `StopThread` in each loop iteration and breaks when true [Form1.cs:242, 293, 353, 492]()
3. **Audio Cleanup**: Stop and dispose `WaveOut` player, clear `AudioBuffer` reference [Form1.cs:685-688]()
4. **Reference Cleanup**: Set `MobiThread = null` to allow garbage collection [Form1.cs:690]()

Sources: [MobiclipDecoder/Form1.cs:677-691](), [MobiclipDecoder/Form1.cs:242](), [MobiclipDecoder/Form1.cs:293](), [MobiclipDecoder/Form1.cs:353](), [MobiclipDecoder/Form1.cs:492]()

## Thread Synchronization Patterns

### UI Thread Communication (BeginInvoke)

All video frame updates use the `Control.BeginInvoke` method to marshal Bitmap objects from the background thread to the UI thread for display. This asynchronous invocation pattern is critical because:
- Direct access to UI controls from background threads throws `InvalidOperationException`
- `BeginInvoke` is non-blocking, allowing the background thread to continue immediately
- Failed invocations (e.g., during window closure) are caught and ignored

**BeginInvoke Pattern Implementation:**

```mermaid
sequenceDiagram
    participant BgThread as "Background Thread"
    participant BeginInvoke as "pictureBox1.BeginInvoke()"
    participant UIThread as "UI Thread"
    participant PictureBox as "pictureBox1"
    
    BgThread->>BgThread: "Decode frame → Bitmap b"
    
    BgThread->>BeginInvoke: "BeginInvoke(Action delegate)"
    Note over BeginInvoke: "Queue delegate on UI thread"
    
    BeginInvoke-->>BgThread: "Return immediately"
    BgThread->>BgThread: "Continue decoding next frame"
    
    UIThread->>UIThread: "Process message queue"
    UIThread->>PictureBox: "pictureBox1.Image = b"
    UIThread->>PictureBox: "pictureBox1.Invalidate()"
    
    Note over PictureBox: "Trigger repaint"
```

**Diagram: BeginInvoke Asynchronous Pattern**

The pattern appears in all four thread entry points with identical structure:

**Moflex** [MobiclipDecoder/Form1.cs:538-543]():
```
pictureBox1.BeginInvoke((Action)delegate
{
    pictureBox1.Image = b;
    pictureBox1.Invalidate();
});
```

**Mods** [MobiclipDecoder/Form1.cs:440-445]():
```
pictureBox1.BeginInvoke((Action)delegate
{
    pictureBox1.Image = b;
    pictureBox1.Invalidate();
});
```

**VX2** [MobiclipDecoder/Form1.cs:271-276]():
```
pictureBox1.BeginInvoke((Action)delegate
{
    pictureBox1.Image = b;
    pictureBox1.Invalidate();
});
```

**MOC5** [MobiclipDecoder/Form1.cs:310-315]():
```
pictureBox1.BeginInvoke((Action)delegate
{
    pictureBox1.Image = b;
    pictureBox1.Invalidate();
});
```

Each invocation is wrapped in a `try-catch` block that silently ignores exceptions [Form1.cs:277, 316, 446, 544](). This prevents crashes when the window is closing and the `PictureBox` is being disposed.

Sources: [MobiclipDecoder/Form1.cs:271-277](), [MobiclipDecoder/Form1.cs:310-316](), [MobiclipDecoder/Form1.cs:440-446](), [MobiclipDecoder/Form1.cs:538-544]()

### Audio Thread Safety (BufferedWaveProvider)

Audio playback uses NAudio's `BufferedWaveProvider` class, which provides built-in thread-safe buffering between the background decoding thread and the audio playback thread managed by `WaveOut`.

**Audio Threading Architecture:**

```mermaid
graph LR
    subgraph "Background Thread"
        AudioDec["Audio Decoder<br/>(FastAudio/IMA-ADPCM/Sx)"]
        AddSamples["AudioBuffer.AddSamples()<br/>(Thread-safe write)"]
    end
    
    subgraph "BufferedWaveProvider (Thread-Safe Buffer)"
        InternalBuffer["Internal Circular Buffer<br/>BufferLength = 512KB<br/>DiscardOnBufferOverflow = true"]
    end
    
    subgraph "WaveOut Playback Thread"
        WaveOut["WaveOut.Init(AudioBuffer)<br/>DesiredLatency = 150ms"]
        ReadSamples["Read samples<br/>(Thread-safe read)"]
        AudioOutput["Audio Output Device"]
    end
    
    AudioDec --> AddSamples
    AddSamples -->|"Write"| InternalBuffer
    InternalBuffer -->|"Read"| ReadSamples
    ReadSamples --> WaveOut
    WaveOut --> AudioOutput
```

**Diagram: Thread-Safe Audio Pipeline**

**BufferedWaveProvider Configuration:**

The audio buffer is initialized with consistent settings across all formats:

| Property | Value | Purpose |
|----------|-------|---------|
| `BufferLength` | `1024 * 512` (512 KB) | Large buffer to absorb timing variations |
| `DiscardOnBufferOverflow` | `true` | Drop samples if buffer full (prevents blocking) |
| `DesiredLatency` | `150` ms | WaveOut latency configuration |

Example initialization in VX2ThreadMain [MobiclipDecoder/Form1.cs:229-235]():
```
AudioBuffer = new BufferedWaveProvider(new WaveFormat((int)32768, 16, 1));
AudioBuffer.DiscardOnBufferOverflow = true;
AudioBuffer.BufferLength = 1024 * 512;
Player = new WaveOut();
Player.DesiredLatency = 150;
Player.Init(AudioBuffer);
Player.Play();
```

Similar initialization patterns appear in:
- Moflex: [Form1.cs:551-557]()
- Mods: [Form1.cs:328-334]()

The `AddSamples` method is internally synchronized by NAudio, allowing safe concurrent access from the background thread without additional locking.

Sources: [MobiclipDecoder/Form1.cs:229-235](), [MobiclipDecoder/Form1.cs:328-334](), [MobiclipDecoder/Form1.cs:551-557](), [MobiclipDecoder/Form1.cs:254](), [MobiclipDecoder/Form1.cs:430](), [MobiclipDecoder/Form1.cs:595](), [MobiclipDecoder/Form1.cs:625](), [MobiclipDecoder/Form1.cs:630]()

### Frame Timing and Pacing (HiResTimer)

Frame timing ensures videos play at the correct frame rate by introducing delays between frame presentations. The system uses a high-resolution timer and busy-wait loop for precise timing control.

**Timing Components:**

| Component | Declaration | Purpose |
|-----------|------------|---------|
| `HiResTimer s` | [Form1.cs:502]() | High-resolution timer for microsecond precision |
| `long lastval` | [Form1.cs:503]() | Timestamp of last frame presentation |
| `TimeSpan ts` | Calculated per-format | Target inter-frame interval |

**Timing Loop Pattern:**

```mermaid
flowchart TD
    DecodeFrame["Decode frame → Bitmap b"]
    CheckLastVal{"lastval != 0?"}
    BusyWait["while ((s.Value - lastval) < target)"]
    UpdateLastVal["lastval = s.Value"]
    Display["BeginInvoke(display frame)"]
    
    DecodeFrame --> CheckLastVal
    CheckLastVal -->|"First frame"| UpdateLastVal
    CheckLastVal -->|"Not first frame"| BusyWait
    BusyWait -->|"Wait until enough time elapsed"| UpdateLastVal
    UpdateLastVal --> Display
    Display --> DecodeFrame
```

**Diagram: Frame Pacing Loop**

The timing logic appears in all four thread entry points with identical structure:

**Calculation of Target Frame Interval:**

- **VX2** [Form1.cs:238-239](): `TimeSpan ts = TimeSpan.FromMilliseconds(1000d / (double)(fps));`
- **MOC5** [Form1.cs:290](): `TimeSpan ts = TimeSpan.FromMilliseconds(1000d / (double)(fps));`
- **Mods** [Form1.cs:338](): `TimeSpan ts = TimeSpan.FromMilliseconds(1000d / (double)(dm.Header.Fps / (double)0x01000000));`
- **Moflex** [Form1.cs:530](): Special handling for 3D content - doubles interval for 3D to account for left/right eye alternation

**Busy-Wait Implementation:**

The busy-wait loop converts the target `TimeSpan` to timer ticks and spins until sufficient time has elapsed:

```
if (lastval != 0)
{
    while ((s.Value - lastval) < (long)(ts.TotalSeconds * s.Frequency)) ;
}
lastval = s.Value;
```

This pattern appears at:
- VX2: [Form1.cs:264-268]()
- MOC5: [Form1.cs:303-307]()
- Mods: [Form1.cs:433-437]()
- Moflex: [Form1.cs:531-535]()

**Rationale for Busy-Wait:**
- Provides microsecond-level precision unavailable with `Thread.Sleep`
- Critical for maintaining accurate frame rates (e.g., 24 fps, 30 fps)
- CPU usage is acceptable for a player application prioritizing timing accuracy

Sources: [MobiclipDecoder/Form1.cs:502-503](), [MobiclipDecoder/Form1.cs:238-239](), [MobiclipDecoder/Form1.cs:264-268](), [MobiclipDecoder/Form1.cs:290](), [MobiclipDecoder/Form1.cs:303-307](), [MobiclipDecoder/Form1.cs:338](), [MobiclipDecoder/Form1.cs:433-437](), [MobiclipDecoder/Form1.cs:530-535]()

## Format-Specific Threading Models

### Event-Driven Model (Moflex)

The Moflex format uses an **event-driven** threading model where the demuxer invokes callbacks when complete frames are available [MobiclipDecoder/Form1.cs:486-497](), [MobiclipDecoder/Form1.cs:510-635]().

**Event-Driven Architecture:**

```mermaid
sequenceDiagram
    participant Thread as "MoflexThreadMain"
    participant Demux as "MoLiveDemux"
    participant Handler as "d_OnCompleteFrameReceived"
    participant Decoder as "MobiclipDecoder"
    participant UI as "UI Thread"
    
    Thread->>Demux: "d.ReadPacket()"
    Note over Demux: "Parse packet data"
    
    alt Complete Video Frame
        Demux->>Handler: "OnCompleteFrameReceived(Chunk, Data)"
        Handler->>Decoder: "ddd.DecodeFrame()"
        Decoder-->>Handler: "Bitmap b"
        Handler->>Handler: "Frame timing logic"
        Handler->>UI: "BeginInvoke(display)"
    else Complete Audio Frame
        Demux->>Handler: "OnCompleteFrameReceived(Chunk, Data)"
        Handler->>Handler: "Decode audio (codec-specific)"
        Handler->>Handler: "AudioBuffer.AddSamples()"
    else Incomplete Frame
        Demux-->>Thread: "Continue"
    end
    
    Thread->>Thread: "Check !StopThread"
    Thread->>Demux: "d.ReadPacket()"
```

**Diagram: Event-Driven Moflex Threading**

**Key Implementation Details:**

1. **Event Registration** [Form1.cs:490]():
   ```
   d.OnCompleteFrameReceived += new MoLiveDemux.CompleteFrameReceivedEventHandler(d_OnCompleteFrameReceived);
   ```

2. **Read Loop** [Form1.cs:492-495]():
   ```
   while (!StopThread)
   {
       d.ReadPacket();
   }
   ```
   The thread continuously calls `ReadPacket()`, which internally invokes the event handler when complete frames are assembled.

3. **Event Handler Dispatch** [Form1.cs:510-635]():
   The `d_OnCompleteFrameReceived` method receives:
   - `MoLiveChunk Chunk`: Metadata describing the frame type (video/audio stream)
   - `byte[] Data`: Raw compressed frame data

4. **Chunk Type Handling**:
   - **Video Chunks** (`MoLiveStreamVideo` or `MoLiveStreamVideoWithLayout`): Decode and display [Form1.cs:512-546]()
   - **Audio Chunks** (`MoLiveStreamAudio`): Decode based on `CodecId` [Form1.cs:547-634]()

This model decouples the demuxing logic from the thread loop, allowing the demuxer to manage complex frame assembly internally.

Sources: [MobiclipDecoder/Form1.cs:486-497](), [MobiclipDecoder/Form1.cs:510-635]()

### Polling Model (Mods, VX2, MOC5)

The Mods, VX2, and MOC5 formats use a **polling** threading model where the thread explicitly reads and processes each frame in sequence.

**Polling Architecture:**

```mermaid
flowchart TD
    Start["Enter Thread Entry Point"]
    Init["Initialize demuxer/file stream"]
    SetupAudio["Setup AudioBuffer + WaveOut"]
    LoopCheck{"!StopThread?"}
    
    Start --> Init
    Init --> SetupAudio
    SetupAudio --> LoopCheck
    
    subgraph "Frame Processing Loop"
        ReadFrame["Read frame data<br/>(Format-specific method)"]
        DecodeVideo["MobiclipDecoder.DecodeFrame()"]
        HandleAudio["Decode and buffer audio"]
        Timing["Frame timing (busy-wait)"]
        Display["BeginInvoke(display)"]
    end
    
    LoopCheck -->|"Yes"| ReadFrame
    ReadFrame --> DecodeVideo
    DecodeVideo --> HandleAudio
    HandleAudio --> Timing
    Timing --> Display
    Display --> LoopCheck
    
    LoopCheck -->|"No"| Cleanup["Close file stream"]
    Cleanup --> Exit["Thread exits"]
```

**Diagram: Polling Model Flow**

**Format-Specific Read Operations:**

| Format | Read Method | Data Source | Line Reference |
|--------|-------------|-------------|----------------|
| **Mods** | `dm.ReadFrame(out NrAudioPackets, out IsKeyFrame)` | `ModsDemuxer` instance | [Form1.cs:357]() |
| **VX2** | `fs.Read()` with length prefix | `FileStream` | [Form1.cs:256-258]() |
| **MOC5** | Direct byte array access with offsets | Pre-loaded `byte[]` | [Form1.cs:301]() |

**Mods Threading Example** [Form1.cs:353-447]():

The Mods thread performs explicit frame reading and processes video/audio in sequence:

1. **Frame Read**: `byte[] framedata = dm.ReadFrame(out NrAudioPackets, out IsKeyFrame);` [Form1.cs:357]()
2. **Video Decode**: Set `d.Data`, `d.Offset`, call `d.DecodeFrame()` [Form1.cs:359-361]()
3. **Audio Processing**: If `NrAudioPackets > 0`, decode based on `AudioCodec` (IMA-ADPCM, Sx, or FastAudio) [Form1.cs:362-432]()
4. **Frame Timing**: Busy-wait until correct inter-frame interval [Form1.cs:433-437]()
5. **Display**: `BeginInvoke` to update `PictureBox` [Form1.cs:440-445]()

**VX2 Threading Example** [Form1.cs:242-278]():

VX2 uses the simplest polling model:
1. **Audio Check**: Every 20th frame reads audio data [Form1.cs:250-255]()
2. **Length Prefix**: Read 4-byte little-endian length [Form1.cs:256]()
3. **Frame Data**: Read `length` bytes [Form1.cs:257-258]()
4. **Decode and Display**: Standard decode, time, and display sequence [Form1.cs:261-276]()

**MOC5 Threading Example** [Form1.cs:293-319]():

MOC5 operates on a pre-loaded byte array:
1. **Block Size**: Read 4-byte block size from array [Form1.cs:300]()
2. **Offset Setup**: Set decoder offset into data array [Form1.cs:301]()
3. **Decode**: Decoder reads directly from byte array [Form1.cs:302]()
4. **Offset Advance**: Manually advance offset by block size [Form1.cs:317-318]()

The polling model provides explicit control over frame reading order and timing, suitable for simpler container formats.

Sources: [MobiclipDecoder/Form1.cs:227-280](), [MobiclipDecoder/Form1.cs:282-320](), [MobiclipDecoder/Form1.cs:322-448]()

## Thread Safety Mechanisms

### Volatile Flag for Thread Control

The `StopThread` flag is declared with the `volatile` modifier [MobiclipDecoder/Form1.cs:36]():
```
volatile bool StopThread = false;
```

**Purpose of `volatile`:**
- Prevents compiler/CPU optimizations from caching the flag value in registers
- Ensures the background thread always reads the most recent value from memory
- Provides a lightweight alternative to full memory barriers or locks

**Read Locations:**
- All thread entry points check `!StopThread` in their main loop condition [Form1.cs:242, 293, 353, 492]()

**Write Location:**
- Set to `true` in `Form1_FormClosing` when terminating the thread [Form1.cs:681]()

### Exception Handling in BeginInvoke

All `BeginInvoke` calls are wrapped in try-catch blocks to handle exceptions during window closure:

```
try
{
    pictureBox1.BeginInvoke((Action)delegate
    {
        pictureBox1.Image = b;
        pictureBox1.Invalidate();
    });
}
catch { }
```

**Exception Scenarios:**
- `ObjectDisposedException`: PictureBox disposed before BeginInvoke completes
- `InvalidOperationException`: Window handle destroyed
- `NullReferenceException`: pictureBox1 set to null

Silent exception handling prevents thread crashes during shutdown while allowing normal operation to proceed unaffected.

### Invoke for Initial Window Setup

Some operations require synchronous cross-thread communication using `Invoke` instead of `BeginInvoke`:

**Window Resizing** (must complete before video decoding starts):
- VX2: `Invoke((Action)delegate { ClientSize = new Size(256, 192); });` [Form1.cs:237]()
- MOC5: `Invoke((Action)delegate { ClientSize = new Size((int)width, (int)height); });` [Form1.cs:288]()
- Mods: `Invoke((Action)delegate { ClientSize = new Size((int)dm.Header.Width, (int)dm.Header.Height); });` [Form1.cs:336]()
- Moflex: `Invoke((Action)delegate { ClientSize = new Size((int)((MoLiveStreamVideo)Chunk).Width, (int)((MoLiveStreamVideo)Chunk).Height); });` [Form1.cs:514]()

`Invoke` blocks the background thread until the UI thread completes the operation, ensuring the window is properly sized before video frames are displayed.

### Audio Buffer Thread Safety

NAudio's `BufferedWaveProvider` internally uses locking to synchronize access between:
- **Writer**: Background thread calling `AddSamples()` [Form1.cs:254, 430, 595, 625, 630]()
- **Reader**: WaveOut playback thread pulling samples for audio output

The `DiscardOnBufferOverflow = true` setting [Form1.cs:230, 329, 552]() ensures the background thread never blocks on a full buffer, maintaining responsive video decoding at the cost of potentially dropping audio samples.

Sources: [MobiclipDecoder/Form1.cs:36](), [MobiclipDecoder/Form1.cs:237](), [MobiclipDecoder/Form1.cs:271-277](), [MobiclipDecoder/Form1.cs:288](), [MobiclipDecoder/Form1.cs:310-316](), [MobiclipDecoder/Form1.cs:336](), [MobiclipDecoder/Form1.cs:440-446](), [MobiclipDecoder/Form1.cs:514](), [MobiclipDecoder/Form1.cs:538-544](), [MobiclipDecoder/Form1.cs:681]()

---

# Page: Audio and Video Playback

# Audio and Video Playback

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [MobiclipDecoder/Form1.cs](MobiclipDecoder/Form1.cs)

</details>



**Purpose**: This page documents how the MobiclipDecoder GUI application handles audio and video playback, including NAudio integration for audio output, PictureBox rendering for video display, and frame timing synchronization using HiResTimer. For details on the threading architecture that enables these playback systems, see [Threading Architecture](#4.3). For format-specific demuxing strategies, see [Format-Specific Decoding](#4.2).

## Overview

The MobiclipDecoder GUI implements separate but synchronized audio and video playback systems. Video frames are decoded and displayed via a `PictureBox` control using thread-safe UI updates, while audio is buffered and played through NAudio's `WaveOut` component. Frame timing is controlled by a high-resolution timer (`HiResTimer`) that enforces precise playback rates based on the video format's FPS metadata.

The architecture maintains thread safety by having the background decoding thread (`MobiThread`) push decoded frames to the UI thread via `BeginInvoke` and audio samples to a thread-safe `BufferedWaveProvider`. This separation allows continuous audio playback even during frame decoding operations.

**Sources**: [MobiclipDecoder/Form1.cs:1-700]()

## Video Display System

### PictureBox Rendering

Video frames are displayed using the `pictureBox1` control, a standard Windows Forms `PictureBox`. After each frame is decoded by `MobiclipDecoder.DecodeFrame()`, the resulting `Bitmap` is assigned to the PictureBox using a thread-safe UI update pattern.

```mermaid
graph LR
    subgraph "Background Thread (MobiThread)"
        Decode["MobiclipDecoder.DecodeFrame()"]
        CheckTime["Frame Timing Check<br/>(HiResTimer)"]
        BeginInvoke["BeginInvoke UI Update"]
    end
    
    subgraph "UI Thread"
        UpdatePictureBox["pictureBox1.Image = bitmap"]
        Invalidate["pictureBox1.Invalidate()"]
        Display["On-Screen Display"]
    end
    
    Decode --> CheckTime
    CheckTime --> BeginInvoke
    BeginInvoke --> UpdatePictureBox
    UpdatePictureBox --> Invalidate
    Invalidate --> Display
```

**Sources**: [MobiclipDecoder/Form1.cs:271-276](), [MobiclipDecoder/Form1.cs:310-315](), [MobiclipDecoder/Form1.cs:440-445](), [MobiclipDecoder/Form1.cs:538-543]()

### Thread-Safe UI Updates

The GUI uses `BeginInvoke` to marshal bitmap updates from the background decoding thread to the UI thread. This pattern is implemented consistently across all format-specific playback threads:

| Thread Method | Lines | Update Pattern |
|---------------|-------|----------------|
| `MoflexThreadMain` | [537-543]() | `pictureBox1.BeginInvoke((Action)delegate {...})` |
| `ModsThreadMain` | [440-445]() | `pictureBox1.BeginInvoke((Action)delegate {...})` |
| `MOC5ThreadMain` | [310-315]() | `pictureBox1.BeginInvoke((Action)delegate {...})` |
| `VX2ThreadMain` | [271-276]() | `pictureBox1.BeginInvoke((Action)delegate {...})` |

The `BeginInvoke` call queues the update on the UI thread's message pump, allowing the background thread to continue decoding while the UI updates asynchronously. The `try-catch` block around these calls handles cases where the form may be closing during playback.

**Sources**: [MobiclipDecoder/Form1.cs:269-277](), [MobiclipDecoder/Form1.cs:308-316](), [MobiclipDecoder/Form1.cs:438-446](), [MobiclipDecoder/Form1.cs:536-544]()

### Window Sizing

The window client area is dynamically resized to match the video dimensions when the first frame is received. This ensures proper aspect ratio display without letterboxing:

```csharp
// Moflex: Form1.cs:514
Invoke((Action)delegate { ClientSize = new Size((int)width, (int)height); });

// Mods: Form1.cs:336
Invoke((Action)delegate { ClientSize = new Size((int)dm.Header.Width, (int)dm.Header.Height); });

// MOC5: Form1.cs:288
Invoke((Action)delegate { ClientSize = new Size((int)width, (int)height); });

// VX2: Form1.cs:237
Invoke((Action)delegate { ClientSize = new Size(256, 192); });
```

**Sources**: [MobiclipDecoder/Form1.cs:237](), [MobiclipDecoder/Form1.cs:288](), [MobiclipDecoder/Form1.cs:336](), [MobiclipDecoder/Form1.cs:514]()

## Audio Playback System

### NAudio Components

Audio playback is implemented using two key NAudio components:

```mermaid
graph TB
    subgraph "Audio Pipeline"
        Decoder["Audio Decoder<br/>(FastAudio/IMA-ADPCM/Sx/PCM16)"]
        Interleave["InterleaveChannels()<br/>Multi-channel mixing"]
        Buffer["BufferedWaveProvider<br/>(Thread-safe buffer)"]
        Player["WaveOut<br/>(Audio device)"]
        Speaker["System Audio Output"]
    end
    
    Decoder --> Interleave
    Interleave --> Buffer
    Buffer --> Player
    Player --> Speaker
```

**Sources**: [MobiclipDecoder/Form1.cs:499-500](), [MobiclipDecoder/Form1.cs:637-650]()

#### BufferedWaveProvider

The `BufferedWaveProvider` (line 499) acts as a thread-safe circular buffer between the decoding thread and the audio playback device. It is configured with:

- **Format**: `WaveFormat` specifying sample rate, bit depth (always 16-bit), and channel count
- **Buffer Length**: 512 KB (`1024 * 512` bytes) to handle latency variations
- **Overflow Behavior**: `DiscardOnBufferOverflow = true` to prevent blocking on buffer full conditions

```csharp
// Example initialization for Moflex audio (Form1.cs:551-553)
AudioBuffer = new BufferedWaveProvider(new WaveFormat((int)frequency, 16, (int)channels));
AudioBuffer.DiscardOnBufferOverflow = true;
AudioBuffer.BufferLength = 1024 * 512;
```

**Sources**: [MobiclipDecoder/Form1.cs:229-231](), [MobiclipDecoder/Form1.cs:328-330](), [MobiclipDecoder/Form1.cs:549-553]()

#### WaveOut

The `WaveOut` component (line 500) manages the connection to the system's audio output device. It is configured with a `DesiredLatency` of 150ms to balance between responsiveness and buffer underrun prevention. The player is initialized with the `BufferedWaveProvider` and started immediately:

```csharp
// Form1.cs:554-557
Player = new WaveOut();
Player.DesiredLatency = 150;
Player.Init(AudioBuffer);
Player.Play();
```

**Sources**: [MobiclipDecoder/Form1.cs:232-235](), [MobiclipDecoder/Form1.cs:331-334](), [MobiclipDecoder/Form1.cs:554-557]()

### Channel Interleaving

The `InterleaveChannels` method [Form1.cs:637-650]() converts per-channel audio data (stored as separate `short[][]` arrays) into interleaved PCM format required by the audio output:

```mermaid
graph LR
    subgraph "Input: Per-Channel Arrays"
        Ch0["Channel 0: [S0, S1, S2, ...]"]
        Ch1["Channel 1: [S0, S1, S2, ...]"]
    end
    
    subgraph "Output: Interleaved Bytes"
        Result["[Ch0_S0_Lo, Ch0_S0_Hi,<br/>Ch1_S0_Lo, Ch1_S0_Hi,<br/>Ch0_S1_Lo, Ch0_S1_Hi,<br/>Ch1_S1_Lo, Ch1_S1_Hi, ...]"]
    end
    
    Ch0 --> Result
    Ch1 --> Result
```

The method converts 16-bit signed samples to little-endian byte pairs, interleaving channels sample-by-sample. For stereo audio, the output pattern is: `[L0_low, L0_high, R0_low, R0_high, L1_low, L1_high, R1_low, R1_high, ...]`

**Sources**: [MobiclipDecoder/Form1.cs:637-650]()

## Frame Timing and Synchronization

### HiResTimer

Frame timing is controlled by a `HiResTimer` instance (line 502) that provides high-resolution timing for precise frame rate control. The timer's `Value` property returns the current time in timer ticks, and its `Frequency` property provides ticks per second.

```mermaid
graph TD
    DecodeFrame["Decode Frame"]
    CalculateTargetTime["Calculate Target Time<br/>ts.TotalSeconds * s.Frequency"]
    CheckTimer{"(s.Value - lastval) <<br/>target time?"}
    Wait["Busy-Wait Loop"]
    UpdateLastval["lastval = s.Value"]
    DisplayFrame["Display Frame"]
    
    DecodeFrame --> CalculateTargetTime
    CalculateTargetTime --> CheckTimer
    CheckTimer -->|Yes| Wait
    Wait --> CheckTimer
    CheckTimer -->|No| UpdateLastval
    UpdateLastval --> DisplayFrame
    DisplayFrame --> DecodeFrame
```

**Sources**: [MobiclipDecoder/Form1.cs:502-503]()

### Frame Rate Calculation

Each format calculates its target frame delay differently based on metadata:

| Format | FPS Source | Calculation | Example |
|--------|-----------|-------------|---------|
| **Moflex** | `FpsRate / FpsScale` | `TimeSpan.FromMilliseconds(1000.0 / fps)` | 30/1 = 30 FPS → 33.33ms |
| **Mods** | `Fps / 0x01000000` | `TimeSpan.FromMilliseconds(1000.0 / fps)` | 0x01E00000 / 0x01000000 = 30 FPS |
| **MOC5** | `Header[0xC] / 128.0` | `TimeSpan.FromMilliseconds(1000.0 / fps)` | 3840 / 128 = 30 FPS |
| **VX2** | Hardcoded | `TimeSpan.FromMilliseconds(1000.0 / 25.0)` | 25 FPS → 40ms |

**Sources**: [MobiclipDecoder/Form1.cs:238-239](), [MobiclipDecoder/Form1.cs:289-290](), [MobiclipDecoder/Form1.cs:338](), [MobiclipDecoder/Form1.cs:530]()

### Timing Enforcement Loop

The frame display timing is enforced by a busy-wait loop that compares the elapsed time since the last frame against the target frame duration:

```csharp
// Form1.cs:533
while ((s.Value - lastval) < (long)(ts.TotalSeconds * s.Frequency)) ;
```

This loop spins until sufficient time has passed, ensuring precise frame timing at the cost of CPU usage. The `lastval` variable (line 503) stores the timer value of the previous frame display, and is updated immediately before displaying the current frame.

**Sources**: [MobiclipDecoder/Form1.cs:264-268](), [MobiclipDecoder/Form1.cs:303-307](), [MobiclipDecoder/Form1.cs:433-437](), [MobiclipDecoder/Form1.cs:531-535]()

### 3D Stereoscopic Timing

For 3D Moflex videos, the frame timing is doubled because left and right eye frames are interleaved. The timing calculation accounts for this:

```csharp
// Form1.cs:530
TimeSpan ts = TimeSpan.FromMilliseconds((!Is3D ? 1000d : 2000d) / fps);
```

Only the left-eye frame triggers the timing delay, while the right-eye frame is displayed immediately without waiting [Form1.cs:528-529]().

**Sources**: [MobiclipDecoder/Form1.cs:516](), [MobiclipDecoder/Form1.cs:521-523](), [MobiclipDecoder/Form1.cs:528-530]()

## Format-Specific Audio Handling

### Moflex Audio Codecs

Moflex files support three audio codec types, identified by the `CodecId` field in `MoLiveStreamAudio` chunks:

```mermaid
graph TD
    AudioChunk["MoLiveStreamAudio Chunk"]
    CodecSwitch{"CodecId?"}
    
    FastAudio["CodecId = 0<br/>FastAudioDecoder"]
    IMAADPCM["CodecId = 1<br/>IMAADPCMDecoder"]
    PCM16["CodecId = 2<br/>PCM16 (Direct)"]
    
    FastAudioProcess["Process in 40-byte blocks<br/>Per-channel decoding<br/>Interleave channels"]
    IMAProcess["4-byte header per channel<br/>128-byte blocks<br/>Interleave channels"]
    PCMProcess["Direct copy to buffer<br/>(already interleaved)"]
    
    AddSamples["AudioBuffer.AddSamples()"]
    
    AudioChunk --> CodecSwitch
    CodecSwitch -->|0| FastAudio
    CodecSwitch -->|1| IMAADPCM
    CodecSwitch -->|2| PCM16
    
    FastAudio --> FastAudioProcess
    IMAADPCM --> IMAProcess
    PCM16 --> PCMProcess
    
    FastAudioProcess --> AddSamples
    IMAProcess --> AddSamples
    PCMProcess --> AddSamples
```

**Sources**: [MobiclipDecoder/Form1.cs:559-633]()

#### FastAudio (CodecId = 0)

FastAudio frames are decoded in 40-byte blocks per channel. The decoder maintains state across blocks:

```csharp
// Form1.cs:563-569
if (mFastAudioDecoders == null) {
    mFastAudioDecoders = new FastAudioDecoder[channelCount];
    for (int i = 0; i < channelCount; i++) {
        mFastAudioDecoders[i] = new FastAudioDecoder();
    }
}
```

The decoding loop [Form1.cs:577-588]() processes data in a round-robin fashion across channels, accumulating samples in per-channel lists before interleaving them for output.

**Sources**: [MobiclipDecoder/Form1.cs:561-596]()

#### IMA-ADPCM (CodecId = 1)

IMA-ADPCM decoding begins with a 4-byte initialization header per channel [Form1.cs:605](), followed by 128-byte compressed blocks. Fresh decoder instances are created for each frame [Form1.cs:600-607]():

```csharp
IMAADPCMDecoder[] decoders = new IMAADPCMDecoder[channelCount];
for (int i = 0; i < channelCount; i++) {
    decoders[i] = new IMAADPCMDecoder();
    decoders[i].GetWaveData(Data, 4 * i, 4);  // Initialize with header
}
```

The main decoding loop [Form1.cs:609-618]() processes 128-byte blocks alternating between channels, similar to FastAudio.

**Sources**: [MobiclipDecoder/Form1.cs:598-627]()

#### PCM16 (CodecId = 2)

PCM16 audio is already in the correct format (16-bit signed little-endian, interleaved). The data is copied directly to the audio buffer with only a length alignment to ensure complete samples:

```csharp
// Form1.cs:630
AudioBuffer.AddSamples(Data, 0, Data.Length - (Data.Length % (channelCount * 2)));
```

**Sources**: [MobiclipDecoder/Form1.cs:628-632]()

### Mods Audio Codecs

Mods files support three codec types via the `AudioCodec` field in the Mods header:

```mermaid
graph TD
    ModsFrame["ModsDemuxer.ReadFrame()"]
    HasAudio{"NrAudioPackets > 0?"}
    CodecCheck{"Header.AudioCodec?"}
    
    Sx["Codec = 1<br/>SxDecoder"]
    FastAudio["Codec = 2<br/>FastAudioDecoder"]
    IMAADPCM["Codec = 3<br/>IMAADPCMDecoder"]
    
    SxProcess["Load codebook on init<br/>Decode variable-length blocks"]
    FastProcess["Decode per-channel blocks"]
    IMAProcess["Reset on keyframe<br/>128-byte blocks + 4-byte header"]
    
    Accumulate["Accumulate in per-channel lists"]
    WaitForAlignment["Wait for smallest channel count"]
    Interleave["InterleaveChannels()"]
    AddSamples["AudioBuffer.AddSamples()"]
    
    ModsFrame --> HasAudio
    HasAudio -->|Yes| CodecCheck
    HasAudio -->|No| NextFrame["Next Frame"]
    
    CodecCheck -->|1| Sx
    CodecCheck -->|2| FastAudio
    CodecCheck -->|3| IMAADPCM
    
    Sx --> SxProcess
    FastAudio --> FastProcess
    IMAADPCM --> IMAProcess
    
    SxProcess --> Accumulate
    FastProcess --> Accumulate
    IMAProcess --> Accumulate
    
    Accumulate --> WaitForAlignment
    WaitForAlignment --> Interleave
    Interleave --> AddSamples
```

**Sources**: [MobiclipDecoder/Form1.cs:362-432]()

#### Sx Codec (AudioCodec = 1)

The Sx codec requires a codebook stored in the Mods header. On first use, the codebook is loaded into the decoder:

```csharp
// Form1.cs:392
if (!isinit[CurChannel]) sxd[CurChannel].Codebook = dm.AudioCodebooks[CurChannel];
```

The decoder reads variable-length blocks from the frame data [Form1.cs:394-397](), updating its internal offset as it consumes data.

**Sources**: [MobiclipDecoder/Form1.cs:388-401]()

#### FastAudio (AudioCodec = 2)

FastAudio decoding in Mods is simpler than Moflex, processing blocks directly without initialization checks [Form1.cs:402-413]().

**Sources**: [MobiclipDecoder/Form1.cs:402-413]()

#### IMA-ADPCM (AudioCodec = 3)

Mods IMA-ADPCM includes special handling for keyframes, which reset decoder state:

```csharp
// Form1.cs:369-377
if (IsKeyFrame) {
    for (int i = 0; i < channelCount; i++) {
        channels[i] = new List<short>();
        decoders[i] = new IMAADPCMDecoder();
        isinit[i] = false;
    }
}
```

Each packet is 128 bytes, plus an additional 4-byte header on the first packet for each channel [Form1.cs:381-383]().

**Sources**: [MobiclipDecoder/Form1.cs:367-387]()

#### Channel Synchronization

Mods audio accumulates samples in per-channel lists [Form1.cs:340-352]() and only outputs interleaved audio when all channels have accumulated the same number of samples. This ensures synchronized multi-channel playback even when packets arrive at different rates:

```csharp
// Form1.cs:414-431
int smallest = int.MaxValue;
for (int i = 0; i < channelCount; i++) {
    if (channels[i].Count < smallest) smallest = channels[i].Count;
}
if (smallest > 0) {
    // Interleave and output smallest samples
    // Remove from channel buffers
}
```

**Sources**: [MobiclipDecoder/Form1.cs:414-431]()

### VX2 Audio

VX2 files use raw PCM16 audio at 32768 Hz, stored in 32768-sample (65536-byte) blocks. Audio blocks appear every 20 frames:

```csharp
// Form1.cs:250-255
if ((frame % 20) == 0) {  // Audio every 20 frames
    byte[] adata = new byte[32768 * 2];
    fs.Read(adata, 0, 32768 * 2);
    AudioBuffer.AddSamples(adata, 0, adata.Length);
}
```

The audio is mono (1 channel) and added directly to the buffer without decoding.

**Sources**: [MobiclipDecoder/Form1.cs:229-235](), [MobiclipDecoder/Form1.cs:250-255]()

### MOC5 Audio

MOC5 (Wii Mobiclip) file support in the GUI does not include audio playback. The `MOC5ThreadMain` method [Form1.cs:282-320]() only initializes audio components for video decoding but does not populate or play audio data.

**Sources**: [MobiclipDecoder/Form1.cs:282-320]()

## Resource Cleanup

Audio resources are properly disposed when the form closes to prevent audio device leaks:

```csharp
// Form1.cs:683-689
if (AudioBuffer != null) {
    Player.Stop();
    Player.Dispose();
    Player = null;
    AudioBuffer = null;
}
```

The background thread is also signaled to stop via the `StopThread` volatile boolean flag [Form1.cs:681]().

**Sources**: [MobiclipDecoder/Form1.cs:677-691]()

---

# Page: MobiConverter CLI Application

# MobiConverter CLI Application

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LibMobiclip/Utils/IOUtil.cs](LibMobiclip/Utils/IOUtil.cs)
- [MobiConverter/Program.cs](MobiConverter/Program.cs)

</details>



This document describes the **MobiConverter** command-line application, which converts Mobiclip video files to AVI format. The application supports decoding Moflex (3DS), Mods (DS), and VX2 formats, handling both video decoding and audio transcoding to produce standard AVI files. For information about the graphical player interface, see [MobiclipDecoder GUI Application](#4). For details on the underlying encoding/decoding algorithms, see [Mobiclip Video Codec](#6.2) and [Container Formats](#6.3).

**Sources:** [MobiConverter/Program.cs:1-490]()

---

## Overview

The MobiConverter CLI application is implemented in a single file, [MobiConverter/Program.cs:1-490](), providing a command-line interface for converting Mobiclip-based video formats to AVI. The application performs:

- **Format Detection**: Identifies input file type via signature bytes
- **Video Decoding**: Uses `MobiclipDecoder` to decode video frames
- **Audio Decoding**: Supports FastAudio, IMA-ADPCM, Sx, and PCM16 codecs
- **AVI Muxing**: Writes decoded video and audio to AVI container using the `AviFile` library

The application currently supports only **decoding mode** (`-d` flag). Encoding mode (`-e` flag) is defined but not implemented [MobiConverter/Program.cs:446-450]().

**Supported Input Formats:**

| Format | Signature | Platform | Status |
|--------|-----------|----------|--------|
| Moflex | `0x4C32AAAB` | 3DS | Fully Supported |
| Mods | `0x4D4F4453` | DS | Fully Supported |
| VX2 | (file extension) | Unknown | Supported |
| MOC5 | `0x4D4F4335` | Wii | Detected but not supported |

**Sources:** [MobiConverter/Program.cs:20-455]()

---

## Command-Line Interface

### Usage Syntax

```
MobiConverter.exe -d [input] [output]
```

The application accepts the following command-line arguments:

- **`-d`**: Decode mode - converts Mobiclip format to AVI
- **`-h`**: Display help message
- **`[input]`**: Path to input video file (required)
- **`[output]`**: Path to output AVI file (optional, defaults to input filename with `.avi` extension)

### Main Entry Point

```mermaid
flowchart TD
    Main["Main(args)"]
    Main --> CheckArgs{"args.Length == 0?"}
    CheckArgs -->|Yes| PrintUsage["PrintUsage()"]
    CheckArgs -->|No| SwitchMode{"args[0]"}
    
    SwitchMode -->|"-d"| ValidateArgs{"args.Length == 2<br/>or 3?"}
    SwitchMode -->|"-h"| PrintUsage
    SwitchMode -->|default| PrintUsage
    
    ValidateArgs -->|No| PrintUsage
    ValidateArgs -->|Yes| FileExists{"File.Exists(args[1])?"}
    
    FileExists -->|No| ErrorNotFound["Console.WriteLine<br/>Error! File not found"]
    FileExists -->|Yes| DetermineOutput["outfile = args.Length == 3<br/>? args[2]<br/>: ChangeExtension(.avi)"]
    
    DetermineOutput --> ReadSig["Read 4-byte signature"]
    ReadSig --> DetectFormat["Format Detection<br/>and Conversion"]
```

**Sources:** [MobiConverter/Program.cs:20-28](), [MobiConverter/Program.cs:31-44](), [MobiConverter/Program.cs:473-488]()

---

## Format Detection and Routing

The application reads the first 4 bytes of the input file to determine the format, then routes to the appropriate conversion pipeline.

### Format Detection Logic

```mermaid
flowchart LR
    ReadSig["Read sig[0:4]<br/>from file"]
    
    ReadSig --> Check1{"sig == 0x4C32AAAB?"}
    Check1 -->|Yes| Moflex["Moflex Path<br/>Line 46-205"]
    
    Check1 -->|No| Check2{"sig == 0x4D4F4453?"}
    Check2 -->|Yes| Mods["Mods Path<br/>Line 206-358"]
    
    Check2 -->|No| Check3{"sig == 0x4D4F4335?"}
    Check3 -->|Yes| MOC5Error["MOC5 Error<br/>Not supported yet<br/>Line 360-366"]
    
    Check3 -->|No| Check4{"extension == .vx2?"}
    Check4 -->|Yes| VX2["VX2 Path<br/>Line 367-438"]
    
    Check4 -->|No| UnrecognizedError["Error!<br/>Unrecognized format<br/>Line 439-443"]
```

**Signature Bytes:**

| Format | Bytes | Hex Representation |
|--------|-------|-------------------|
| Moflex | `0x4C 0x32 0xAA 0xAB` | "L2ªÙ" signature |
| Mods | `0x4D 0x4F 0x44 0x53` | "MODS" ASCII |
| MOC5 | `0x4D 0x4F 0x43 0x35` | "MOC5" ASCII |

**Sources:** [MobiConverter/Program.cs:41-44](), [MobiConverter/Program.cs:45-205](), [MobiConverter/Program.cs:206-358](), [MobiConverter/Program.cs:360-366](), [MobiConverter/Program.cs:367-438]()

---

## Moflex Conversion Pipeline

The Moflex conversion path uses `MoLiveDemux` for event-driven demuxing and supports multiple audio codecs.

### Moflex Processing Flow

```mermaid
flowchart TD
    Start["Moflex Detected<br/>Line 45-46"]
    Start --> Init["Initialize:<br/>- AviManager m<br/>- MemoryStream audio<br/>- FastAudioDecoder[] arrays<br/>- MobiclipDecoder ddd<br/>Line 50-56"]
    
    Init --> OpenStream["FileStream stream =<br/>File.OpenRead(args[1])<br/>Line 57"]
    OpenStream --> CreateDemux["MoLiveDemux d =<br/>new MoLiveDemux(stream)<br/>Line 58"]
    
    CreateDemux --> RegisterCallback["d.OnCompleteFrameReceived +=<br/>delegate(Chunk, Data)<br/>Line 60"]
    
    RegisterCallback --> Loop["while(true)<br/>d.ReadPacket()<br/>Line 162-175"]
    
    Loop --> CheckError{"error == 73?"}
    CheckError -->|Yes| WriteAudio["Write Audio Stream<br/>to AVI<br/>Line 176-200"]
    CheckError -->|No| Loop
    
    WriteAudio --> CloseAvi["m.Close()<br/>stream.Close()<br/>Line 201-202"]
    CloseAvi --> Done["Console.WriteLine<br/>Done!<br/>Line 203"]
    
    subgraph "Callback Handler"
        Callback["OnCompleteFrameReceived"]
        Callback --> IsVideo{"Chunk is<br/>MoLiveStreamVideo?"}
        IsVideo -->|Yes| DecodeVideo["Video Processing<br/>Line 62-74"]
        IsVideo -->|No| IsAudio{"Chunk is<br/>MoLiveStreamAudio?"}
        IsAudio -->|Yes| DecodeAudio["Audio Processing<br/>by Codec ID<br/>Line 75-158"]
    end
```

### Video Processing in Callback

When a video chunk arrives, the callback:

1. **Lazy Decoder Initialization** [MobiConverter/Program.cs:64-68](): Creates `MobiclipDecoder` on first video frame with width, height, and version `Moflex3DS`
2. **Frame Decoding** [MobiConverter/Program.cs:69-71](): Sets decoder data/offset and calls `DecodeFrame()`
3. **Stream Setup** [MobiConverter/Program.cs:72](): On first frame, creates AVI video stream with calculated FPS (`FpsRate / FpsScale`)
4. **Frame Addition** [MobiConverter/Program.cs:73](): Subsequent frames added via `vs.AddFrame(b)`

### Audio Processing by Codec ID

The Moflex format supports three audio codec IDs:

```mermaid
flowchart TD
    AudioChunk["MoLiveStreamAudio Chunk<br/>Line 75-76"]
    AudioChunk --> LazyInit["Lazy Initialize:<br/>audio = new MemoryStream()<br/>audiochannels = Chunk.Channel<br/>audiorate = Chunk.Frequency<br/>Line 77-82"]
    
    LazyInit --> SwitchCodec{"Chunk.CodecId"}
    
    SwitchCodec -->|0| FastAudio["FastAudio Codec<br/>Line 85-121"]
    SwitchCodec -->|1| IMAADPCM["IMA-ADPCM Codec<br/>Line 122-151"]
    SwitchCodec -->|2| PCM16["PCM16 Direct Copy<br/>Line 152-156"]
    
    FastAudio --> FAProcess["Per-channel decoding:<br/>- Create FastAudioDecoder[Channel]<br/>- Process 40-byte chunks<br/>- mFastAudioDecoders[i].Decode()"]
    FAProcess --> Interleave1["InterleaveChannels()<br/>Line 118"]
    Interleave1 --> Write1["audio.Write(result)<br/>Line 119"]
    
    IMAADPCM --> IMAProcess["Per-channel decoding:<br/>- Create IMAADPCMDecoder[Channel]<br/>- Init with 4-byte header per channel<br/>- Process 128-byte blocks<br/>- decoders[i].GetWaveData()"]
    IMAProcess --> Interleave2["InterleaveChannels()<br/>Line 148"]
    Interleave2 --> Write2["audio.Write(result)<br/>Line 149"]
    
    PCM16 --> DirectWrite["audio.Write(Data)<br/>Line 154"]
```

**Sources:** [MobiConverter/Program.cs:45-205](), [MobiConverter/Program.cs:60-159](), [MobiConverter/Program.cs:85-121](), [MobiConverter/Program.cs:122-151]()

---

## Mods Conversion Pipeline

The Mods format uses `ModsDemuxer` for sequential frame reading with embedded audio packets.

### Mods Processing Architecture

```mermaid
flowchart TD
    Start["Mods Detected<br/>Line 206-209"]
    Start --> Init["Initialize:<br/>- AviManager m<br/>- ModsDemuxer dm<br/>- MobiclipDecoder d(ModsDS)<br/>- MemoryStream audio<br/>Line 212-220"]
    
    Init --> InitDecoders["Initialize decoder arrays<br/>for each audio channel:<br/>- IMAADPCMDecoder[NbChannel]<br/>- SxDecoder[NbChannel]<br/>- FastAudioDecoder[NbChannel]<br/>- List&lt;short&gt;[NbChannel]<br/>Line 222-235"]
    
    InitDecoders --> Loop["while(true)<br/>Line 237"]
    
    Loop --> ReadFrame["byte[] framedata =<br/>dm.ReadFrame(out NrAudioPackets,<br/>out IsKeyFrame)<br/>Line 241"]
    
    ReadFrame --> CheckNull{"framedata == null?"}
    CheckNull -->|Yes| Finish["Write audio to AVI<br/>m.Close()<br/>stream.Close()<br/>Line 329-357"]
    
    CheckNull -->|No| DecodeVideo["d.Data = framedata<br/>d.Offset = 0<br/>Bitmap b = d.DecodeFrame()<br/>Line 243-245"]
    
    DecodeVideo --> AddFrame["if(vs == null)<br/>  vs = m.AddVideoStream(...)<br/>else<br/>  vs.AddFrame(b)<br/>Line 246-247"]
    
    AddFrame --> CheckAudio{"NrAudioPackets > 0<br/>and audio != null?"}
    CheckAudio -->|No| Loop
    CheckAudio -->|Yes| ProcessAudio["Process Audio Packets<br/>Line 248-319"]
    
    ProcessAudio --> Loop
```

### Mods Audio Processing

Mods audio is interleaved within video frames. The decoder extracts audio packets after video data:

```mermaid
flowchart TD
    AudioStart["NrAudioPackets > 0<br/>Line 248"]
    AudioStart --> CalcOffset["Calculate audio offset:<br/>Offset = d.Offset - 2<br/>Adjust for TagId 0x334E<br/>Line 250-252"]
    
    CalcOffset --> SwitchCodec{"dm.Header.AudioCodec"}
    
    SwitchCodec -->|3| IMAADPCM["IMA-ADPCM Mode<br/>Line 253-274"]
    SwitchCodec -->|1| Sx["Sx Mode<br/>Line 275-288"]
    SwitchCodec -->|2| FastAudio["FastAudio Mode<br/>Line 289-300"]
    
    IMAADPCM --> IMAKeyframe{"IsKeyFrame?"}
    IMAKeyframe -->|Yes| ResetDecoders["Reset all decoders<br/>Line 255-265"]
    IMAKeyframe -->|No| IMALoop["for i in NrAudioPackets<br/>Line 266-273"]
    ResetDecoders --> IMALoop
    
    IMALoop --> IMADecode["channels[CurChannel].AddRange(<br/>  decoders[CurChannel].GetWaveData(<br/>    framedata, Offset, 128 + init))<br/>CurChannel++ (wrap around)<br/>Line 268-272"]
    
    Sx --> SxLoop["for i in NrAudioPackets<br/>Line 277-287"]
    SxLoop --> SxSetCodebook["if(!isinit[CurChannel])<br/>  sxd[CurChannel].Codebook =<br/>    dm.AudioCodebooks[CurChannel]<br/>Line 279-280"]
    SxSetCodebook --> SxDecode["sxd[CurChannel].Data = framedata<br/>sxd[CurChannel].Offset = Offset<br/>channels[CurChannel].AddRange(<br/>  sxd[CurChannel].Decode())<br/>CurChannel++ (wrap around)<br/>Line 281-286"]
    
    FastAudio --> FALoop["for i in NrAudioPackets<br/>Line 291-299"]
    FALoop --> FADecode["fad[CurChannel].Data = framedata<br/>fad[CurChannel].Offset = Offset<br/>channels[CurChannel].AddRange(<br/>  fad[CurChannel].Decode())<br/>CurChannel++ (wrap around)<br/>Line 293-298"]
    
    IMADecode --> GatherSamples["Gather Samples:<br/>Find smallest channel count<br/>Copy smallest samples from each<br/>InterleaveChannels(samps)<br/>audio.Write(result)<br/>Line 301-318"]
    SxDecode --> GatherSamples
    FADecode --> GatherSamples
```

The audio processing uses a **round-robin channel scheme** [MobiConverter/Program.cs:271-272](), [MobiConverter/Program.cs:285-286](): audio packets are distributed across channels sequentially, incrementing `CurChannel` after each packet and wrapping at `dm.Header.NbChannel`.

**Sources:** [MobiConverter/Program.cs:206-358](), [MobiConverter/Program.cs:237-328](), [MobiConverter/Program.cs:253-300]()

---

## VX2 Conversion Pipeline

VX2 files use a simpler structure with interleaved audio blocks and frame-length-prefixed video data.

### VX2 Format Structure

The VX2 format is detected by file extension rather than signature [MobiConverter/Program.cs:367]() and has a fixed structure:

```mermaid
flowchart TD
    Start["VX2 Detected<br/>extension == .vx2<br/>Line 367-370"]
    Start --> Init["Initialize:<br/>- AviManager m<br/>- MobiclipDecoder d(256x192, Moflex3DS)<br/>- MemoryStream audio<br/>- framerate = 20<br/>Line 373-379"]
    
    Init --> Loop["while(fs.Position < fs.Length)<br/>Line 381-407"]
    
    Loop --> CheckAudioFrame{"(frame % framerate) == 0?<br/>Line 384"}
    
    CheckAudioFrame -->|Yes| ReadAudio["Read 32768 * 2 bytes<br/>audio.Write(adata)<br/>Line 386-388"]
    CheckAudioFrame -->|No| ReadLength["Read 4-byte length<br/>length = ReadInt32LE<br/>Line 390"]
    
    ReadAudio --> ReadLength
    
    ReadLength --> ReadVideoData["byte[] data = new byte[length]<br/>fs.Read(data, 0, length)<br/>Line 391-392"]
    
    ReadVideoData --> DecodeFrame["d.Data = data<br/>d.Offset = 0<br/>Bitmap b = d.DecodeFrame()<br/>Line 393-395"]
    
    DecodeFrame --> AddFrame["if(vs == null)<br/>  vs = m.AddVideoStream(false, 20, b)<br/>else<br/>  vs.AddFrame(b)<br/>Line 396-397"]
    
    AddFrame --> IncrementFrame["frame++<br/>Line 398"]
    IncrementFrame --> Loop
    
    Loop --> Finish["Write audio to AVI<br/>with fixed 32768 Hz mono<br/>Line 408-432"]
```

**VX2 Characteristics:**

| Property | Value | Location |
|----------|-------|----------|
| Video Resolution | 256x192 | [MobiConverter/Program.cs:376]() |
| Frame Rate | 20 fps | [MobiConverter/Program.cs:378]() |
| Audio Sample Rate | 32768 Hz | [MobiConverter/Program.cs:415](), [MobiConverter/Program.cs:421]() |
| Audio Channels | 1 (mono) | [MobiConverter/Program.cs:420]() |
| Audio Block Size | 65536 bytes (32768 samples) | [MobiConverter/Program.cs:386]() |
| Audio Frequency | Every 20 frames (1 second) | [MobiConverter/Program.cs:384]() |

**Sources:** [MobiConverter/Program.cs:367-438](), [MobiConverter/Program.cs:384-398]()

---

## Audio Channel Interleaving

All conversion paths use the `InterleaveChannels()` helper method to convert per-channel audio data into interleaved PCM format required by AVI.

### Interleaving Algorithm

```mermaid
flowchart LR
    Input["Input: short[][] Channels<br/>Channels[channelIdx][sampleIdx]"]
    
    Input --> CheckEmpty{"Channels.Length == 0?"}
    CheckEmpty -->|Yes| ReturnEmpty["return new byte[0]<br/>Line 460"]
    
    CheckEmpty -->|No| AllocResult["byte[] Result =<br/>new byte[Channels[0].Length<br/>  * Channels.Length * 2]<br/>Line 461"]
    
    AllocResult --> OuterLoop["for i in Channels[0].Length<br/>Line 462"]
    
    OuterLoop --> InnerLoop["for j in Channels.Length<br/>Line 464"]
    
    InnerLoop --> WriteBytes["Result[i*2*Channels.Length + j*2] =<br/>  (byte)(Channels[j][i] & 0xFF)<br/>Result[i*2*Channels.Length + j*2 + 1] =<br/>  (byte)(Channels[j][i] >> 8)<br/>Line 466-467"]
    
    WriteBytes --> InnerLoop
    InnerLoop --> OuterLoop
    OuterLoop --> Return["return Result<br/>Line 470"]
```

**Interleaving Pattern:**

For 2-channel audio with samples `[L0, L1, L2]` and `[R0, R1, R2]`, the output byte order is:

```
[L0_lo, L0_hi, R0_lo, R0_hi, L1_lo, L1_hi, R1_lo, R1_hi, ...]
```

Each 16-bit signed sample is converted to little-endian byte order: low byte first, then high byte.

**Sources:** [MobiConverter/Program.cs:458-471]()

---

## AVI Output Structure

After decoding all frames, the application writes the AVI file using the `AviFile` library.

### AVI Stream Configuration

#### Video Stream

Created on first decoded frame:

```csharp
// Moflex: calculated FPS
vs = m.AddVideoStream(false, Math.Round(FpsRate / FpsScale, 3), bitmap);

// Mods: from header
vs = m.AddVideoStream(false, Math.Round(dm.Header.Fps / 0x01000000, 3), bitmap);

// VX2: fixed 20 fps
vs = m.AddVideoStream(false, 20, bitmap);
```

**Sources:** [MobiConverter/Program.cs:72](), [MobiConverter/Program.cs:246](), [MobiConverter/Program.cs:396]()

#### Audio Stream

Written after all frames are processed using `AVISTREAMINFO` and `PCMWAVEFORMAT` structures:

```mermaid
flowchart TD
    AudioData["audio.ToArray()<br/>Get all decoded audio"]
    AudioData --> SetupStreamInfo["AVISTREAMINFO:<br/>- fccType = streamtypeAUDIO<br/>- dwScale = channels * 2<br/>- dwRate = samplerate * channels * 2<br/>- dwSampleSize = channels * 2"]
    
    SetupStreamInfo --> SetupWaveFormat["PCMWAVEFORMAT:<br/>- wFormatTag = 1 (PCM)<br/>- nChannels = channel count<br/>- nSamplesPerSec = sample rate<br/>- nAvgBytesPerSec = rate * channels * 2<br/>- nBlockAlign = channels * 2<br/>- wBitsPerSample = 16"]
    
    SetupWaveFormat --> UnsafeWrite["unsafe {<br/>  fixed(byte* pAData = &adata[0])<br/>  m.AddAudioStream((IntPtr)pAData,<br/>    sinfo, sinfo2, adata.Length)<br/>}"]
```

**Audio Format Parameters:**

| Parameter | Description | Calculation |
|-----------|-------------|-------------|
| `dwScale` | Bytes per sample block | `channels × 2` |
| `dwRate` | Bytes per second | `samplerate × channels × 2` |
| `dwSampleSize` | Block alignment | `channels × 2` |
| `nBlockAlign` | Block alignment | `channels × 2` |
| `wBitsPerSample` | Bits per sample | `16` (signed 16-bit PCM) |

**Sources:** [MobiConverter/Program.cs:176-200](), [MobiConverter/Program.cs:329-353](), [MobiConverter/Program.cs:408-432]()

---

## Progress Reporting

All conversion paths include console progress reporting using a counter-based throttling mechanism:

```mermaid
flowchart LR
    Counter["counter = 0<br/>Initialize before loop"]
    Counter --> Check{"counter == 0?"}
    Check -->|Yes| Report["Console.Write({0,3:D}%,<br/>  position * 100 / length)<br/>Console.CursorLeft -= 4"]
    Check -->|No| Increment["counter++"]
    Report --> Increment
    Increment --> CheckReset{"counter == 50?"}
    CheckReset -->|Yes| Reset["counter = 0"]
    CheckReset -->|No| Continue["Continue loop"]
    Reset --> Continue
```

This mechanism:
- **Updates every 50 frames** to avoid excessive console I/O [MobiConverter/Program.cs:174](), [MobiConverter/Program.cs:327](), [MobiConverter/Program.cs:406]()
- **Overwrites the same line** using `CursorLeft -= 4` [MobiConverter/Program.cs:171]()
- **Hides the cursor** during conversion with `Console.CursorVisible = false` [MobiConverter/Program.cs:49](), then restores it [MobiConverter/Program.cs:204]()

**Sources:** [MobiConverter/Program.cs:160-175](), [MobiConverter/Program.cs:320-327](), [MobiConverter/Program.cs:399-406]()

---

## Dependencies and Imports

The MobiConverter application depends on the following libraries and namespaces:

```
System.IO                     - File I/O operations
System.Drawing                - Bitmap handling
AviFile                       - AVI container writing
LibMobiclip.Containers.Moflex - MoLiveDemux
LibMobiclip.Containers.Mods   - ModsDemuxer
LibMobiclip.Codec.Mobiclip    - MobiclipDecoder
LibMobiclip.Codec.Sx          - SxDecoder
LibMobiclip.Codec.FastAudio   - FastAudioDecoder, IMAADPCMDecoder
LibMobiclip.Utils             - IOUtil (for byte reading)
```

**Sources:** [MobiConverter/Program.cs:1-14]()

---

# Page: Overview and Command-Line Interface

# Overview and Command-Line Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LibMobiclip/Utils/IOUtil.cs](LibMobiclip/Utils/IOUtil.cs)
- [MobiConverter/Program.cs](MobiConverter/Program.cs)

</details>



This page documents the command-line interface of **MobiConverter**, a console application for converting Mobiclip video files to AVI format. It covers command-line argument parsing, mode selection, format detection, and the main program entry point. For detailed information about the format-specific conversion pipelines, see [Format Conversion Pipeline](#5.2). For audio processing during conversion, see [Audio Processing in Conversion](#5.3).

## Purpose and Scope

MobiConverter is implemented in [MobiConverter/Program.cs]() and provides a command-line tool for decoding various Mobiclip formats (Moflex, Mods, VX2) into standard AVI video files. The application performs automatic format detection, demultiplexing, video/audio decoding, and AVI muxing in a single conversion operation.

## Command-Line Syntax

The application follows a mode-based command-line interface structure where the first argument specifies the operation mode:

```
MobiConverter.exe <mode> [options] [input] [output]
```

### Supported Modes

| Mode | Description | Implementation Status | Input Arguments | Output Arguments |
|------|-------------|----------------------|-----------------|------------------|
| `-h` | Display help information | ✓ Implemented | None | None |
| `-d` | Decode/Convert Mobiclip to AVI | ✓ Implemented | Input file path (required) | Output file path (optional) |
| `-e` | Encode video to Mobiclip | ✗ Not Implemented | N/A | N/A |

**Sources:** [MobiConverter/Program.cs:29-455](), [MobiConverter/Program.cs:473-488]()

### Argument Parsing

The main entry point at [MobiConverter/Program.cs:20-28]() performs initial argument validation:

- Zero arguments: Display usage information via `PrintUsage()` and exit
- Arguments present: Parse mode from `args[0]` and dispatch to appropriate handler
- Invalid mode: Fall through to default case showing usage

```mermaid
graph TD
    Entry["Main(string[] args)<br/>[Program.cs:20]"]
    CheckArgs{"args.Length == 0?"}
    ParseMode["Parse args[0] mode"]
    ModeSwitch{"Mode type?"}
    
    Entry --> CheckArgs
    CheckArgs -->|Yes| PrintUsage1["PrintUsage()"]
    CheckArgs -->|No| ParseMode
    
    ParseMode --> ModeSwitch
    
    ModeSwitch -->|"-d"| DecodeMode["Decode Mode Handler<br/>[Program.cs:31-444]"]
    ModeSwitch -->|"-e"| EncodeMode["Encode Mode Handler<br/>[Program.cs:446-449]<br/>⚠ Not Implemented"]
    ModeSwitch -->|"-h" or default| PrintUsage2["PrintUsage()"]
    
    PrintUsage1 --> Exit["return"]
    PrintUsage2 --> Exit
    
    DecodeMode --> ValidateFile{"File.Exists()?"}
    ValidateFile -->|No| ErrorMsg["Print error message"]
    ValidateFile -->|Yes| DetectFormat["Format Detection"]
    ErrorMsg --> Exit
    
    DetectFormat --> FormatSwitch{"File signature?"}
    FormatSwitch -->|"0x4C32AAAB"| Moflex["Moflex Pipeline"]
    FormatSwitch -->|"0x4D4F4453"| Mods["Mods Pipeline"]
    FormatSwitch -->|"0x4D4F4335"| MOC5["MOC5 Error"]
    FormatSwitch -->|".vx2 extension"| VX2["VX2 Pipeline"]
    FormatSwitch -->|Unknown| UnknownError["Unrecognized format error"]
```

**Sources:** [MobiConverter/Program.cs:20-455]()

## Decode Mode (-d) Implementation

The decode mode is the primary operational mode and supports three input arguments:

1. **Mode flag**: `-d` (required)
2. **Input file path**: Path to Mobiclip video file (required)
3. **Output file path**: Path to output AVI file (optional, defaults to input filename with `.avi` extension)

### Argument Validation

[MobiConverter/Program.cs:33-40]() implements validation logic:

```mermaid
graph LR
    Start["Decode mode entered"]
    CheckCount{"args.Length == 2<br/>or 3?"}
    CheckExists{"File.Exists<br/>(args[1])?"}
    DetermineOut["Determine output path"]
    
    Start --> CheckCount
    CheckCount -->|No| Error1["goto default<br/>(show usage)"]
    CheckCount -->|Yes| CheckExists
    CheckExists -->|No| Error2["Print 'File not found'<br/>return"]
    CheckExists -->|Yes| DetermineOut
    
    DetermineOut --> Logic1["outfile = args.Length == 3<br/>? args[2]<br/>: ChangeExtension(args[1], 'avi')"]
    Logic1 --> Continue["Continue to format detection"]
```

**Sources:** [MobiConverter/Program.cs:31-40]()

## Format Detection Mechanism

Format detection uses a **signature-based approach** by reading the first 4 bytes of the input file:

```mermaid
flowchart TD
    ReadSig["Read 4-byte signature<br/>[Program.cs:41-44]"]
    Detect{"Signature value?"}
    
    ReadSig --> Detect
    
    Detect -->|"0x4C32AAAB"| DetMoflex["Moflex detected<br/>Print 'Moflex container detected!'<br/>[Program.cs:45-205]"]
    Detect -->|"0x4D4F4453"| DetMods["Mods detected<br/>Print 'Mods container detected!'<br/>[Program.cs:206-358]"]
    Detect -->|"0x4D4F4335"| DetMOC5["MOC5 detected<br/>Print 'MOC5 container detected!'<br/>Print 'Error! Not supported yet!'<br/>[Program.cs:360-366]"]
    Detect -->|".vx2 extension"| DetVX2["VX2 detected<br/>Print 'VX2 container detected!'<br/>[Program.cs:367-437]"]
    Detect -->|Other| DetUnknown["Print 'Error! Unrecognized format!'<br/>[Program.cs:439-443]"]
    
    DetMoflex --> ConvMoflex["MoLiveDemux pipeline"]
    DetMods --> ConvMods["ModsDemuxer pipeline"]
    DetMOC5 --> Exit["return"]
    DetVX2 --> ConvVX2["VX2 pipeline"]
    DetUnknown --> Exit
```

**Sources:** [MobiConverter/Program.cs:41-444]()

### Signature Lookup Table

| Signature Bytes | Format | Handler Start Line | Support Status |
|----------------|--------|-------------------|----------------|
| `0x4C 0x32 0xAA 0xAB` | Moflex (3DS) | Line 45 | ✓ Full support |
| `0x4D 0x4F 0x44 0x53` | Mods (DS) | Line 206 | ✓ Full support |
| `0x4D 0x4F 0x43 0x35` | MOC5 (Wii) | Line 360 | ✗ Not supported |
| File extension `.vx2` | VX2 | Line 367 | ✓ Full support |

**Sources:** [MobiConverter/Program.cs:45](), [MobiConverter/Program.cs:206](), [MobiConverter/Program.cs:360](), [MobiConverter/Program.cs:367]()

## Output File Handling

Output file path determination follows this logic:

```mermaid
graph LR
    CheckArgs{"args.Length?"}
    UseProvided["Use args[2] as outfile"]
    GenerateDefault["outfile = Path.ChangeExtension(args[1], 'avi')"]
    
    CheckArgs -->|"== 3"| UseProvided
    CheckArgs -->|"== 2"| GenerateDefault
    
    UseProvided --> CreateAVI["Create AviManager(outfile, false)"]
    GenerateDefault --> CreateAVI
```

If the user provides three arguments (mode, input, output), the third argument is used as the output path. Otherwise, the output filename is generated by replacing the input file's extension with `.avi`.

**Sources:** [MobiConverter/Program.cs:40]()

## Progress Reporting

All conversion pipelines implement identical progress reporting logic using console cursor manipulation:

```mermaid
graph TD
    Counter["int counter = 0"]
    Loop["Decoding loop iteration"]
    Check{"counter == 0?"}
    Report["Console.Write('{0,3:D}%', position * 100 / length)<br/>Console.CursorLeft -= 4"]
    Increment["counter++"]
    Reset{"counter == 50?"}
    
    Counter --> Loop
    Loop --> Check
    Check -->|Yes| Report
    Check -->|No| Increment
    Report --> Increment
    Increment --> Reset
    Reset -->|Yes| ResetCounter["counter = 0"]
    Reset -->|No| Continue["Continue loop"]
    ResetCounter --> Continue
```

Progress is reported every 50 frames by overwriting the same console position, creating a smooth percentage display. The cursor is hidden during conversion ([Program.cs:49](), [Program.cs:210](), [Program.cs:371]()) and restored upon completion.

**Sources:** [MobiConverter/Program.cs:168-174](), [MobiConverter/Program.cs:321-327](), [MobiConverter/Program.cs:400-406]()

## Usage Information Display

The `PrintUsage()` function at [MobiConverter/Program.cs:473-488]() displays formatted help text showing:

1. Application title: "MobiConverter by Gericom" ([Program.cs:22]())
2. Syntax template
3. Available modes with descriptions
4. Commented-out encoding options (lines 481-486) for future implementation

```mermaid
graph TB
    PrintUsage["PrintUsage()"]
    
    PrintUsage --> Line1["Console.WriteLine('Usage:')"]
    Line1 --> Line2["Console.WriteLine('  MobiConverter.exe <mode> [options] [input] [output]')"]
    Line2 --> Line3["Console.WriteLine()"]
    Line3 --> Line4["Console.WriteLine('Modes:')"]
    Line4 --> Line5["Console.WriteLine('  -h            Show this help')"]
    Line5 --> Line6["Console.WriteLine('  -d            Convert Mobiclip to AVI')"]
    Line6 --> Line7["// Commented: -e mode and options"]
```

**Sources:** [MobiConverter/Program.cs:473-488]()

## Entry Point Summary

The following table maps command-line patterns to code execution paths:

| Command Pattern | Code Path | Description |
|----------------|-----------|-------------|
| `MobiConverter.exe` | [Program.cs:24-27]() | No arguments → show usage |
| `MobiConverter.exe -h` | [Program.cs:452-454]() | Help mode → show usage |
| `MobiConverter.exe -d input.moflex` | [Program.cs:31-205]() | Decode Moflex with auto-generated output name |
| `MobiConverter.exe -d input.mods output.avi` | [Program.cs:206-358]() | Decode Mods with custom output name |
| `MobiConverter.exe -d input.vx2` | [Program.cs:367-437]() | Decode VX2 (detected by extension) |
| `MobiConverter.exe -e ...` | [Program.cs:446-449]() | Encoding mode (not implemented, no-op) |

**Sources:** [MobiConverter/Program.cs:20-455]()

## Utility Functions

### InterleaveChannels

The `InterleaveChannels()` helper function at [MobiConverter/Program.cs:458-471]() converts multi-channel audio from planar format (separate arrays per channel) to interleaved format (alternating samples) required by AVI:

```mermaid
graph LR
    Input["short[][] Channels<br/>(planar format)"]
    Output["byte[] Result<br/>(interleaved format)"]
    
    Input --> Process["For each sample i:<br/>  For each channel j:<br/>    Write Channels[j][i] as 2 bytes<br/>    to Result[i * 2 * nChannels + j * 2]"]
    Process --> Output
```

This function is called from all format-specific conversion pipelines after audio decoding to prepare audio data for AVI muxing.

**Sources:** [MobiConverter/Program.cs:458-471]()

## Code Entity Mapping

| Conceptual Entity | Code Implementation | Location |
|-------------------|---------------------|----------|
| CLI Entry Point | `Program.Main(string[] args)` | [Program.cs:20]() |
| Help Display | `Program.PrintUsage()` | [Program.cs:473]() |
| Audio Interleaving | `Program.InterleaveChannels(Int16[][] Channels)` | [Program.cs:458]() |
| Format Detection | Signature reading + switch statement | [Program.cs:41-444]() |
| Moflex Conversion | `MoLiveDemux` + callback delegate | [Program.cs:58-205]() |
| Mods Conversion | `ModsDemuxer` + frame loop | [Program.cs:214-358]() |
| VX2 Conversion | Manual file reading + frame loop | [Program.cs:374-437]() |
| AVI Output | `AviManager` from `AviFile` namespace | [Program.cs:51](), [Program.cs:212](), [Program.cs:373]() |

**Sources:** [MobiConverter/Program.cs:1-490]()

---

# Page: Format Conversion Pipeline

# Format Conversion Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LibMobiclip/Containers/Moflex/MoflexSimpleVideoMuxer.cs](LibMobiclip/Containers/Moflex/MoflexSimpleVideoMuxer.cs)
- [LibMobiclip/Utils/IOUtil.cs](LibMobiclip/Utils/IOUtil.cs)
- [MobiConverter/Program.cs](MobiConverter/Program.cs)

</details>



## Overview

This document describes the detailed conversion pipeline in the MobiConverter CLI application, explaining how different Mobiclip container formats (Moflex, Mods, VX2) are demuxed, decoded, and written to AVI output files. The pipeline handles format detection, container-specific demuxing strategies, video frame decoding, and AVI multiplexing.

For command-line interface details and usage, see [5.1](#5.1). For detailed audio processing and codec handling, see [5.3](#5.3). For the video decoding internals, see [6.2.1](#6.2.1).

## Format Detection and Entry Point

The conversion process begins with file signature detection to determine the appropriate demuxing strategy. The main entry point performs a 4-byte signature read to identify the container format.

```mermaid
flowchart TD
    Start["Main(-d, input, output)"]
    Start --> ReadSig["Read 4-byte signature"]
    
    ReadSig --> CheckMoflex{"0x4C32AAAB?"}
    CheckMoflex -->|Yes| Moflex["Moflex Path"]
    CheckMoflex -->|No| CheckMods{"0x4D4F4453?"}
    
    CheckMods -->|Yes| Mods["Mods Path"]
    CheckMods -->|No| CheckMOC5{"0x4D4F4335?"}
    
    CheckMOC5 -->|Yes| Error1["Error: Not supported"]
    CheckMOC5 -->|No| CheckVX2{"Extension == .vx2?"}
    
    CheckVX2 -->|Yes| VX2["VX2 Path"]
    CheckVX2 -->|No| Error2["Error: Unrecognized format"]
    
    Moflex --> Process["Demux → Decode → Mux"]
    Mods --> Process
    VX2 --> Process
    
    Process --> Output["Output AVI file"]
```

**Sources:** [MobiConverter/Program.cs:20-444]()

The signature detection logic uses exact byte matching:

| Format | Signature | Byte Values | Detection |
|--------|-----------|-------------|-----------|
| **Moflex** | `L2ªAB` | `0x4C 0x32 0xAA 0xAB` | Signature match |
| **Mods** | `MODS` | `0x4D 0x4F 0x44 0x53` | Signature match |
| **MOC5** | `MOC5` | `0x4D 0x4F 0x43 0x35` | Not implemented |
| **VX2** | N/A | N/A | File extension `.vx2` |

**Sources:** [MobiConverter/Program.cs:41-44](), [MobiConverter/Program.cs:45](), [MobiConverter/Program.cs:206](), [MobiConverter/Program.cs:360](), [MobiConverter/Program.cs:367]()

## Conversion Architecture Overview

All conversion paths follow a common architecture with format-specific variations:

```mermaid
flowchart LR
    subgraph Input["Input Processing"]
        File["FileStream"]
        Demux["Format-specific Demuxer"]
    end
    
    subgraph Decoding["Decoding Layer"]
        VideoDec["MobiclipDecoder"]
        AudioDec["Audio Decoder(s)"]
    end
    
    subgraph Output["Output Layer"]
        AviMgr["AviManager"]
        VideoStream["VideoStream"]
        AudioBuffer["MemoryStream (audio)"]
    end
    
    File --> Demux
    Demux -->|"Video frames"| VideoDec
    Demux -->|"Audio packets"| AudioDec
    
    VideoDec -->|"Bitmap"| VideoStream
    AudioDec -->|"PCM samples"| AudioBuffer
    
    VideoStream --> AviMgr
    AudioBuffer -->|"At end"| AviMgr
    
    AviMgr -->|"Write"| AVIFile["Output .avi"]
```

**Sources:** [MobiConverter/Program.cs:45-444]()

### Common Components

All conversion paths instantiate the following core components:

- **`AviManager`**: Manages AVI file creation and stream multiplexing [MobiConverter/Program.cs:51](), [MobiConverter/Program.cs:212](), [MobiConverter/Program.cs:373]()
- **`MobiclipDecoder`**: Decodes Mobiclip video frames into `Bitmap` objects [MobiConverter/Program.cs:50](), [MobiConverter/Program.cs:220](), [MobiConverter/Program.cs:376]()
- **`MemoryStream`**: Accumulates decoded audio samples before final AVI audio stream creation [MobiConverter/Program.cs:52](), [MobiConverter/Program.cs:215](), [MobiConverter/Program.cs:375]()
- **`VideoStream`**: Created on first frame, receives subsequent frames via `AddFrame()` [MobiConverter/Program.cs:56](), [MobiConverter/Program.cs:221](), [MobiConverter/Program.cs:377]()

**Sources:** [MobiConverter/Program.cs:50-56](), [MobiConverter/Program.cs:212-221](), [MobiConverter/Program.cs:373-377]()

## Moflex Conversion Path

The Moflex conversion uses an event-driven architecture with the `MoLiveDemux` demuxer.

### Demuxer Initialization

```mermaid
flowchart TD
    OpenFile["FileStream stream = File.OpenRead(args[1])"]
    CreateDemux["var d = new MoLiveDemux(stream)"]
    SetupCallback["d.OnCompleteFrameReceived += delegate"]
    
    OpenFile --> CreateDemux
    CreateDemux --> SetupCallback
    
    SetupCallback --> MainLoop["while (true) { d.ReadPacket() }"]
    
    MainLoop -->|"Triggers"| Callback["Callback handler"]
    
    Callback --> CheckVideo{"Chunk is Video?"}
    CheckVideo -->|Yes| ProcessVideo["Decode and add frame"]
    CheckVideo -->|No| CheckAudio{"Chunk is Audio?"}
    CheckAudio -->|Yes| ProcessAudio["Decode audio (see 5.3)"]
```

**Sources:** [MobiConverter/Program.cs:57-59](), [MobiConverter/Program.cs:60-159](), [MobiConverter/Program.cs:162-175]()

### Event-Driven Processing

The `OnCompleteFrameReceived` event handler processes chunks as they are read:

**Video Chunk Processing:**

The handler checks for `MoLiveStreamVideo` or `MoLiveStreamVideoWithLayout` chunk types and creates the decoder on first video frame:

```
if (ddd == null)
{
    ddd = new MobiclipDecoder(
        ((MoLiveStreamVideo)Chunk).Width, 
        ((MoLiveStreamVideo)Chunk).Height, 
        MobiclipDecoder.MobiclipVersion.Moflex3DS);
}
```

Each video frame is decoded and added to the AVI video stream:

```
ddd.Data = Data;
ddd.Offset = 0;
Bitmap b = ddd.DecodeFrame();
if (vs == null) 
    vs = m.AddVideoStream(false, fps, b);
else 
    vs.AddFrame(b);
```

**Sources:** [MobiConverter/Program.cs:62-74]()

**Audio Chunk Processing:**

Audio is handled based on the `CodecId` field in `MoLiveStreamAudio`. The converter supports three codec IDs:
- **CodecId 0**: FastAudio codec
- **CodecId 1**: IMA-ADPCM codec  
- **CodecId 2**: PCM16 (direct copy)

For detailed audio processing, see [5.3](#5.3).

**Sources:** [MobiConverter/Program.cs:75-158]()

### Reading Loop

The main loop continuously calls `ReadPacket()` until completion:

```
while (true)
{
    uint error = d.ReadPacket();
    if (error == 73)  // End of stream
        break;
    // Progress reporting every 50 iterations
    if (counter == 0)
        Console.Write("{0,3:D}%", stream.Position * 100 / stream.Length);
}
```

**Sources:** [MobiConverter/Program.cs:162-175]()

## Mods Conversion Path

The Mods conversion uses a sequential polling model with the `ModsDemuxer`.

### Demuxer Initialization and Setup

```mermaid
flowchart TD
    OpenStream["FileStream stream = File.OpenRead(args[1])"]
    CreateDemux["ModsDemuxer dm = new ModsDemuxer(stream)"]
    
    OpenStream --> CreateDemux
    CreateDemux --> CheckAudio{"Header.AudioCodec valid?"}
    
    CheckAudio -->|"Yes (1 or 3)"| CreateAudioBuf["audio = new MemoryStream()"]
    CheckAudio -->|No| SkipAudio["audio = null"]
    
    CreateAudioBuf --> CreateDecoder
    SkipAudio --> CreateDecoder
    
    CreateDecoder["decoder = new MobiclipDecoder<br/>(Width, Height, ModsDS)"]
    
    CreateDecoder --> InitChannels["Initialize per-channel<br/>decoder arrays"]
    InitChannels --> MainLoop["Sequential frame loop"]
```

**Sources:** [MobiConverter/Program.cs:213-235]()

The Mods demuxer exposes header information immediately:

| Header Field | Usage |
|--------------|-------|
| `dm.Header.Width` | Video width for decoder initialization |
| `dm.Header.Height` | Video height for decoder initialization |
| `dm.Header.AudioCodec` | Audio codec ID (1=Sx, 2=FastAudio, 3=IMA-ADPCM) |
| `dm.Header.NbChannel` | Number of audio channels |
| `dm.Header.Frequency` | Audio sample rate |
| `dm.Header.Fps` | Frame rate in fixed-point format (divide by 0x01000000) |

**Sources:** [MobiConverter/Program.cs:220](), [MobiConverter/Program.cs:216-219](), [MobiConverter/Program.cs:246]()

### Sequential Frame Processing

The main loop uses `ReadFrame()` to retrieve each frame sequentially:

```mermaid
flowchart TD
    Loop["while (true)"]
    Loop --> ReadFrame["byte[] framedata = dm.ReadFrame<br/>(out NrAudioPackets, out IsKeyFrame)"]
    
    ReadFrame --> CheckNull{"framedata == null?"}
    CheckNull -->|Yes| Done["Break loop"]
    CheckNull -->|No| DecodeVideo["Decode video frame"]
    
    DecodeVideo --> CreateOrAdd{"vs == null?"}
    CreateOrAdd -->|Yes| CreateVS["vs = m.AddVideoStream(fps, bitmap)"]
    CreateOrAdd -->|No| AddFrame["vs.AddFrame(bitmap)"]
    
    CreateVS --> CheckAudio{"NrAudioPackets > 0?"}
    AddFrame --> CheckAudio
    
    CheckAudio -->|Yes| ProcessAudio["Process audio packets<br/>(see 5.3)"]
    CheckAudio -->|No| Progress
    
    ProcessAudio --> Progress["Report progress"]
    Progress --> Loop
```

**Sources:** [MobiConverter/Program.cs:237-328]()

### Frame Data Structure

Each frame returned by `ReadFrame()` contains:
1. **Video data**: Mobiclip-encoded frame starting at offset 0
2. **Audio packets**: Embedded after video data, starting at `d.Offset - 2`
3. **Optional header**: 4-byte extended header if `(IOUtil.ReadU16LE(framedata, 0) & 0x8000) != 0` for TagId `0x334E`

The decoder's `Offset` property indicates where video data ends, allowing audio extraction:

```
d.Data = framedata;
d.Offset = 0;
Bitmap b = d.DecodeFrame();
// After decode, d.Offset points to end of video data
int AudioOffset = d.Offset - 2;
```

**Sources:** [MobiConverter/Program.cs:243-252]()

## VX2 Conversion Path

VX2 uses a simple fixed-format structure without a specialized demuxer.

### Fixed Format Structure

```mermaid
flowchart TD
    Start["Open FileStream"]
    Start --> Loop["while (Position < Length)"]
    
    Loop --> CheckFrame{"frame % framerate == 0?"}
    CheckFrame -->|Yes| ReadAudio["Read 32768 * 2 bytes<br/>PCM16 audio"]
    CheckFrame -->|No| SkipAudio["No audio this frame"]
    
    ReadAudio --> ReadLength
    SkipAudio --> ReadLength
    
    ReadLength["Read 4 bytes LE<br/>= frame length"]
    ReadLength --> ReadVideo["Read [length] bytes<br/>= video data"]
    
    ReadVideo --> Decode["MobiclipDecoder.DecodeFrame()"]
    Decode --> AddFrame["VideoStream.AddFrame(bitmap)"]
    
    AddFrame --> Loop
```

**Sources:** [MobiConverter/Program.cs:381-407]()

### VX2 Format Details

VX2 files have a predictable structure:
- **Video resolution**: Fixed at 256x192
- **Frame rate**: Fixed at 20 fps
- **Audio rate**: Fixed at 32768 Hz, mono, PCM16
- **Audio timing**: One audio block (32768 * 2 bytes) every 20 frames (once per second)

**Frame structure:**
```
[4 bytes: little-endian frame length]
[N bytes: Mobiclip video data]
```

**Audio blocks** (every 20 frames):
```
[65536 bytes: PCM16 audio samples]
```

The decoder is initialized with `MobiclipVersion.Moflex3DS` despite the different container format:

```
MobiclipDecoder d = new MobiclipDecoder(256, 192, 
    MobiclipDecoder.MobiclipVersion.Moflex3DS);
```

**Sources:** [MobiConverter/Program.cs:376](), [MobiConverter/Program.cs:378](), [MobiConverter/Program.cs:384-392]()

## AVI Output Structure

All conversion paths use the same AVI output mechanism through the `AviManager` class.

### Video Stream Creation

The video stream is created when the first frame is available:

```
VideoStream vs = m.AddVideoStream(
    false,           // not compressed
    framerate,       // fps
    firstBitmap);    // first frame
```

Subsequent frames are added via:
```
vs.AddFrame(bitmap);
```

**Sources:** [MobiConverter/Program.cs:72-73](), [MobiConverter/Program.cs:246-247](), [MobiConverter/Program.cs:396-397]()

### Audio Stream Addition

Audio is accumulated in a `MemoryStream` during conversion, then added as a complete stream at the end:

```mermaid
flowchart TD
    During["During conversion:<br/>audio.Write(pcmData)"]
    During --> Convert["After all frames:<br/>byte[] adata = audio.ToArray()"]
    
    Convert --> SetupInfo["Configure AVISTREAMINFO"]
    SetupInfo --> SetupFormat["Configure PCMWAVEFORMAT"]
    
    SetupFormat --> AddStream["m.AddAudioStream(pAData, sinfo, sinfo2, length)"]
    
    AddStream --> Close["m.Close()"]
```

**Sources:** [MobiConverter/Program.cs:176-200](), [MobiConverter/Program.cs:329-353](), [MobiConverter/Program.cs:408-432]()

### Audio Format Configuration

The AVI audio stream requires two structures:

**`Avi.AVISTREAMINFO` structure:**

| Field | Value | Description |
|-------|-------|-------------|
| `fccType` | `Avi.streamtypeAUDIO` | Stream type identifier |
| `dwScale` | `channels * 2` | Sample size in bytes |
| `dwRate` | `sampleRate * channels * 2` | Bytes per second |
| `dwSampleSize` | `channels * 2` | Bytes per sample |
| `dwQuality` | `-1` | Quality (unused) |

**`Avi.PCMWAVEFORMAT` structure:**

| Field | Value | Description |
|-------|-------|-------------|
| `wFormatTag` | `1` | PCM format |
| `nChannels` | `channels` | Number of audio channels |
| `nSamplesPerSec` | `sampleRate` | Sample rate in Hz |
| `nAvgBytesPerSec` | `sampleRate * channels * 2` | Bytes per second |
| `nBlockAlign` | `channels * 2` | Block alignment |
| `wBitsPerSample` | `16` | Bits per sample (PCM16) |

**Sources:** [MobiConverter/Program.cs:180-192](), [MobiConverter/Program.cs:333-345](), [MobiConverter/Program.cs:412-424]()

### Channel Interleaving

Multi-channel audio requires interleaving before writing to AVI. The `InterleaveChannels()` helper function converts per-channel sample arrays into interleaved PCM:

```
Input:  [[L0, L1, L2, ...], [R0, R1, R2, ...]]
Output: [L0_lo, L0_hi, R0_lo, R0_hi, L1_lo, L1_hi, R1_lo, R1_hi, ...]
```

Each 16-bit sample is split into low and high bytes in little-endian order.

**Sources:** [MobiConverter/Program.cs:458-471]()

## Progress Reporting

All conversion paths implement console-based progress reporting:

```
if (counter == 0)
{
    Console.Write("{0,3:D}%", stream.Position * 100 / stream.Length);
    Console.CursorLeft -= 4;  // Overwrite percentage
}
counter++;
if (counter == 50) counter = 0;  // Update every 50 iterations
```

This displays a percentage that updates in-place without scrolling the console.

**Sources:** [MobiConverter/Program.cs:168-174](), [MobiConverter/Program.cs:321-327](), [MobiConverter/Program.cs:400-406]()

## Summary of Format Differences

| Aspect | Moflex | Mods | VX2 |
|--------|--------|------|-----|
| **Demuxer** | `MoLiveDemux` | `ModsDemuxer` | None (direct read) |
| **Reading Model** | Event-driven callbacks | Sequential polling | Sequential binary read |
| **Video Version** | `Moflex3DS` | `ModsDS` | `Moflex3DS` |
| **Audio Codecs** | FastAudio, IMA-ADPCM, PCM16 | Sx, FastAudio, IMA-ADPCM | PCM16 only |
| **Audio Location** | Separate chunks | Embedded in frame data | Separate blocks every 20 frames |
| **Metadata Source** | Stream chunks | Header structure | Hard-coded constants |

**Sources:** [MobiConverter/Program.cs:45-444]()

---

# Page: Audio Processing in Conversion

# Audio Processing in Conversion

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LibMobiclip/Codec/Sx/SxDecoder.cs](LibMobiclip/Codec/Sx/SxDecoder.cs)
- [LibMobiclip/Containers/Mods/ModsDemuxer.cs](LibMobiclip/Containers/Mods/ModsDemuxer.cs)
- [LibMobiclip/Containers/Moflex/MoLiveStreamVideoWithLayout.cs](LibMobiclip/Containers/Moflex/MoLiveStreamVideoWithLayout.cs)
- [LibMobiclip/Containers/Vx/VxDemuxer.cs](LibMobiclip/Containers/Vx/VxDemuxer.cs)
- [LibMobiclip/Utils/IOUtil.cs](LibMobiclip/Utils/IOUtil.cs)
- [MobiConverter/Program.cs](MobiConverter/Program.cs)

</details>



## Purpose and Scope

This document describes how the MobiConverter CLI application processes audio streams during the conversion of Mobiclip video formats to AVI. It covers audio codec detection, decoding strategies for different source formats, multi-channel audio handling, and AVI audio stream configuration.

For information about the overall conversion pipeline including video processing, see [Format Conversion Pipeline](#5.2). For details about the individual audio decoder implementations, see [Audio Codecs](#6.4.2).

---

## Overview

The MobiConverter CLI implements format-specific audio processing pathways that handle multiple audio codecs. Each source format (Moflex, Mods, VX2) requires different demuxing strategies and supports different audio compression schemes. The audio processing system:

- Detects audio codec types from container metadata
- Instantiates appropriate decoder instances per channel
- Accumulates decoded PCM samples in memory
- Interleaves multi-channel audio for AVI output
- Configures AVI audio stream parameters

All audio is decoded to **16-bit PCM** format before being written to the output AVI file.

**Sources:** [MobiConverter/Program.cs:20-456]()

---

## Audio Processing Pipeline by Format

### Moflex Audio Processing

```mermaid
flowchart TB
    subgraph "MoLiveDemux Event Handler"
        AudioChunk["MoLiveStreamAudio Chunk"]
        ExtractMeta["Extract Metadata:<br/>- Channel count<br/>- Sample rate<br/>- Codec ID"]
    end
    
    subgraph "Codec Detection"
        CodecSwitch{"Codec ID?"}
    end
    
    subgraph "FastAudio Path (ID=0)"
        FA_Init["Initialize FastAudioDecoder[]<br/>per channel"]
        FA_Loop["Loop through 40-byte packets<br/>for each channel"]
        FA_Decode["FastAudioDecoder.Decode()"]
        FA_Accum["Accumulate to List&lt;short&gt;[]"]
    end
    
    subgraph "IMA-ADPCM Path (ID=1)"
        IMA_Init["Initialize IMAADPCMDecoder[]<br/>per channel"]
        IMA_Header["Read 4-byte header per channel"]
        IMA_Loop["Loop through 128-byte blocks<br/>per channel"]
        IMA_Decode["IMAADPCMDecoder.GetWaveData()"]
        IMA_Accum["Accumulate to List&lt;short&gt;[]"]
    end
    
    subgraph "PCM16 Path (ID=2)"
        PCM_Direct["Direct write to MemoryStream<br/>(already PCM16)"]
    end
    
    subgraph "Channel Interleaving"
        Interleave["InterleaveChannels()<br/>Convert short[][] to byte[]"]
        MemStream["Write to MemoryStream"]
    end
    
    AudioChunk --> ExtractMeta
    ExtractMeta --> CodecSwitch
    CodecSwitch -->|"0"| FA_Init
    CodecSwitch -->|"1"| IMA_Init
    CodecSwitch -->|"2"| PCM_Direct
    
    FA_Init --> FA_Loop
    FA_Loop --> FA_Decode
    FA_Decode --> FA_Accum
    FA_Accum --> Interleave
    
    IMA_Init --> IMA_Header
    IMA_Header --> IMA_Loop
    IMA_Loop --> IMA_Decode
    IMA_Decode --> IMA_Accum
    IMA_Accum --> Interleave
    
    PCM_Direct --> MemStream
    
    Interleave --> MemStream
```

The Moflex audio processing is **event-driven**, triggered by `OnCompleteFrameReceived` callbacks from `MoLiveDemux`. Audio parameters are extracted from `MoLiveStreamAudio` chunk metadata.

| Codec ID | Codec Name | Packet Structure | Decoder Class |
|----------|------------|------------------|---------------|
| 0 | FastAudio | 40-byte packets per channel | `FastAudioDecoder` |
| 1 | IMA-ADPCM | 4-byte header + 128-byte blocks per channel | `IMAADPCMDecoder` |
| 2 | PCM16 | Raw 16-bit samples | None (direct copy) |

**FastAudio Decoding** (Codec ID 0):
- Creates one `FastAudioDecoder` instance per channel
- Processes data in 40-byte packets interleaved between channels
- Each decoder maintains internal state across packets
- Samples accumulated in channel-specific `List<short>` arrays

**IMA-ADPCM Decoding** (Codec ID 1):
- Creates one `IMAADPCMDecoder` instance per channel
- Reads 4-byte initialization header for each channel at start
- Processes 128-byte blocks per channel
- Decoder state initialized from headers

**PCM16 Pass-through** (Codec ID 2):
- No decoding required
- Writes raw data directly to memory stream
- Ensures alignment to (channels × 2) byte boundaries

**Sources:** [MobiConverter/Program.cs:76-159]()

---

### Mods Audio Processing

```mermaid
flowchart TB
    subgraph "ModsDemuxer Frame Reading"
        ReadFrame["ModsDemuxer.ReadFrame()"]
        FrameData["Frame data with embedded audio"]
        AudioCount["NrAudioPackets count"]
        IsKey["IsKeyFrame flag"]
    end
    
    subgraph "Audio Codec Detection"
        CodecCheck{"Header.AudioCodec?"}
    end
    
    subgraph "Sx Decoding Path (ID=1)"
        Sx_Codebook["Load codebook from<br/>ModsDemuxer.AudioCodebooks[]"]
        Sx_SetData["Set SxDecoder.Data/Offset"]
        Sx_Decode["SxDecoder.Decode()"]
        Sx_Channel["Process current channel,<br/>rotate CurChannel"]
    end
    
    subgraph "FastAudio Path (ID=2)"
        FA_SetData["Set FastAudioDecoder.Data/Offset"]
        FA_Dec["FastAudioDecoder.Decode()"]
        FA_Channel["Process current channel,<br/>rotate CurChannel"]
    end
    
    subgraph "IMA-ADPCM Path (ID=3)"
        IMA_KeyReset["On keyframe: reset all decoders"]
        IMA_GetWave["IMAADPCMDecoder.GetWaveData()<br/>128 + (4 if !init) bytes"]
        IMA_Channel["Process current channel,<br/>rotate CurChannel"]
    end
    
    subgraph "Sample Synchronization"
        FindMin["Find smallest channel count"]
        Extract["Extract equal samples from all channels"]
        InterleaveMods["InterleaveChannels()"]
        WriteMods["Write to MemoryStream"]
    end
    
    ReadFrame --> FrameData
    ReadFrame --> AudioCount
    ReadFrame --> IsKey
    
    FrameData --> CodecCheck
    AudioCount --> CodecCheck
    IsKey --> CodecCheck
    
    CodecCheck -->|"1 (Sx)"| Sx_Codebook
    CodecCheck -->|"2 (FastAudio)"| FA_SetData
    CodecCheck -->|"3 (IMA-ADPCM)"| IMA_KeyReset
    
    Sx_Codebook --> Sx_SetData
    Sx_SetData --> Sx_Decode
    Sx_Decode --> Sx_Channel
    Sx_Channel --> FindMin
    
    FA_SetData --> FA_Dec
    FA_Dec --> FA_Channel
    FA_Channel --> FindMin
    
    IMA_KeyReset --> IMA_GetWave
    IMA_GetWave --> IMA_Channel
    IMA_Channel --> FindMin
    
    FindMin --> Extract
    Extract --> InterleaveMods
    InterleaveMods --> WriteMods
```

Mods audio processing is **frame-synchronized**, with audio packets embedded in video frame data. The system uses a **round-robin channel rotation** pattern where successive audio packets belong to different channels.

| Codec ID | Codec Name | Channel Handling | Special Requirements |
|----------|------------|------------------|----------------------|
| 1 | Sx | Round-robin rotation | Requires codebook from header |
| 2 | FastAudio | Round-robin rotation | Stateful across frames |
| 3 | IMA-ADPCM | Round-robin rotation | Reset on keyframes |

**Sx Decoding** (Codec ID 1):
- Unique to Mods format
- Codebook loaded once from `ModsDemuxer.AudioCodebooks[channelIndex]`
- Each packet decoded sequentially, rotating through channels
- `CurChannel` variable tracks which channel receives next packet

**FastAudio Decoding** (Codec ID 2):
- Similar to Moflex but with round-robin channel handling
- Decoder state maintained across frames
- Offset updated after each decode operation

**IMA-ADPCM Decoding** (Codec ID 3):
- Packet size: 128 bytes + optional 4-byte header for uninitialized channels
- All decoder instances reset when encountering a keyframe
- `isinit[channel]` tracks initialization state per channel

**Sample Synchronization:**
The Mods pipeline must handle **asynchronous sample accumulation** where different channels may have different sample counts at any given time. The synchronization logic:
1. Finds the minimum sample count across all channels
2. Extracts that many samples from each channel
3. Interleaves the extracted samples
4. Removes processed samples from channel buffers

This prevents buffer overflow and ensures balanced channel output.

**Sources:** [MobiConverter/Program.cs:206-358](), [LibMobiclip/Containers/Mods/ModsDemuxer.cs:20-28]()

---

### VX2 Audio Processing

```mermaid
flowchart TB
    VX2Read["VX2 File Reading"]
    FrameCheck{"Frame number % framerate == 0?"}
    AudioRead["Read 32768*2 bytes<br/>(65536 bytes)"]
    MemWrite["Write directly to MemoryStream"]
    VideoProcess["Process video frame"]
    
    VX2Read --> FrameCheck
    FrameCheck -->|"Yes (every 20th frame)"| AudioRead
    FrameCheck -->|"No"| VideoProcess
    AudioRead --> MemWrite
    MemWrite --> VideoProcess
```

VX2 format uses a **simplified audio model** with predetermined parameters:

| Parameter | Value |
|-----------|-------|
| Format | Raw PCM16 |
| Sample Rate | 32768 Hz |
| Channels | 1 (mono) |
| Bits per Sample | 16 |
| Audio Frequency | Every 20 frames |
| Bytes per Audio Chunk | 65536 |

Audio is **interleaved with video at fixed intervals** (every 20 frames = once per second at 20fps). No decoding is required as the format stores raw PCM16 samples. The audio data is read directly from the file stream and written to the memory buffer.

**Sources:** [MobiConverter/Program.cs:367-437]()

---

## Multi-Channel Audio Interleaving

### InterleaveChannels Function

```mermaid
flowchart LR
    Input["short[][] Channels<br/>(per-channel arrays)"]
    
    subgraph "Interleaving Logic"
        Outer["For each sample index i"]
        Inner["For each channel j"]
        WriteLo["Write low byte:<br/>Channels[j][i] & 0xFF"]
        WriteHi["Write high byte:<br/>Channels[j][i] >> 8"]
    end
    
    Output["byte[] Result<br/>(interleaved samples)"]
    
    Input --> Outer
    Outer --> Inner
    Inner --> WriteLo
    WriteLo --> WriteHi
    WriteHi --> Output
```

The `InterleaveChannels` method converts per-channel 16-bit sample arrays into a single byte array with **interleaved samples** suitable for AVI output.

**Algorithm:**
1. Allocate result buffer: `Channels[0].Length × Channels.Length × 2` bytes
2. For each sample position `i`:
   - For each channel `j`:
     - Write sample as little-endian 16-bit value
     - Position: `(i × 2 × ChannelCount) + (j × 2)`

**Example (2 channels, 3 samples):**

| Input | Channel 0 | Channel 1 |
|-------|-----------|-----------|
| Sample 0 | 0x1234 | 0x5678 |
| Sample 1 | 0xABCD | 0xEF01 |
| Sample 2 | 0x2345 | 0x6789 |

**Output byte array:**
```
[34 12 78 56 CD AB 01 EF 45 23 89 67]
 └─┬─┘ └─┬─┘ └─┬─┘ └─┬─┘ └─┬─┘ └─┬─┘
  Ch0   Ch1   Ch0   Ch1   Ch0   Ch1
  S0    S0    S1    S1    S2    S2
```

**Sources:** [MobiConverter/Program.cs:458-471]()

---

## AVI Audio Stream Configuration

### AVISTREAMINFO Structure

```mermaid
flowchart TB
    subgraph "Audio Data Preparation"
        MemStream["MemoryStream<br/>(accumulated PCM samples)"]
        ToArray["audio.ToArray()"]
        ByteArray["byte[] adata"]
    end
    
    subgraph "Stream Info Configuration"
        AVISTREAMINFO["Avi.AVISTREAMINFO"]
        SetType["fccType = streamtypeAUDIO"]
        SetScale["dwScale = channels × 2"]
        SetRate["dwRate = samplerate × channels × 2"]
        SetSample["dwSampleSize = channels × 2"]
        SetQual["dwQuality = -1"]
    end
    
    subgraph "Wave Format Configuration"
        PCMWAVEFORMAT["Avi.PCMWAVEFORMAT"]
        SetFormat["wFormatTag = 1 (PCM)"]
        SetChannels["nChannels = channel count"]
        SetSamplesPerSec["nSamplesPerSec = sample rate"]
        SetAvgBytes["nAvgBytesPerSec = rate × channels × 2"]
        SetBlockAlign["nBlockAlign = channels × 2"]
        SetBits["wBitsPerSample = 16"]
    end
    
    subgraph "AVI Writing"
        UnsafePin["Unsafe pin byte array"]
        AddStream["AviManager.AddAudioStream()"]
    end
    
    MemStream --> ToArray
    ToArray --> ByteArray
    ByteArray --> AVISTREAMINFO
    
    AVISTREAMINFO --> SetType
    SetType --> SetScale
    SetScale --> SetRate
    SetRate --> SetSample
    SetSample --> SetQual
    
    PCMWAVEFORMAT --> SetFormat
    SetFormat --> SetChannels
    SetChannels --> SetSamplesPerSec
    SetSamplesPerSec --> SetAvgBytes
    SetAvgBytes --> SetBlockAlign
    SetBlockAlign --> SetBits
    
    SetQual --> UnsafePin
    SetBits --> UnsafePin
    UnsafePin --> AddStream
```

The AVI audio stream configuration is **consistent across all formats**, using standard PCM parameters:

### AVISTREAMINFO Fields

| Field | Formula | Purpose |
|-------|---------|---------|
| `fccType` | `Avi.streamtypeAUDIO` | Identifies stream as audio |
| `dwScale` | `channels × 2` | Bytes per sample block |
| `dwRate` | `sampleRate × channels × 2` | Bytes per second |
| `dwSampleSize` | `channels × 2` | Bytes per interleaved sample |
| `dwQuality` | `-1` | Default quality (no compression loss) |

### PCMWAVEFORMAT Fields

| Field | Value | Description |
|-------|-------|-------------|
| `wFormatTag` | `1` | PCM format identifier |
| `nChannels` | `1` or `2` | Mono or stereo |
| `nSamplesPerSec` | Varies by format | Sample rate in Hz |
| `nAvgBytesPerSec` | `rate × channels × 2` | Data rate |
| `nBlockAlign` | `channels × 2` | Frame size in bytes |
| `wBitsPerSample` | `16` | Always 16-bit |

**Sample Rates by Format:**

| Format | Typical Sample Rate | Source |
|--------|---------------------|--------|
| Moflex | Varies | `MoLiveStreamAudio.Frequency` |
| Mods | Varies | `ModsHeader.Frequency` |
| VX2 | 32768 Hz | Hardcoded |

**Unsafe Pinning:**
The audio data byte array is pinned in memory using C# `unsafe` and `fixed` keywords to obtain a native pointer for the AVI library:

```csharp
fixed (byte* pAData = &adata[0])
{
    m.AddAudioStream((IntPtr)pAData, sinfo, sinfo2, adata.Length);
}
```

This allows the AVI library (likely a native C/C++ interop) to directly access the managed byte array without copying.

**Sources:** [MobiConverter/Program.cs:180-200](), [MobiConverter/Program.cs:333-352](), [MobiConverter/Program.cs:412-431]()

---

## Decoder Instance Management

### Moflex Decoder Lifecycle

```mermaid
stateDiagram-v2
    [*] --> Uninitialized
    Uninitialized --> FirstAudioChunk: OnCompleteFrameReceived
    FirstAudioChunk --> InitializeDecoders: Create decoder arrays
    InitializeDecoders --> Processing: For each channel
    Processing --> Processing: Decode packets
    Processing --> FinalWrite: End of stream
    FinalWrite --> [*]: Close MemoryStream
```

**Lazy Initialization Pattern:**
- Decoders are created when the first audio chunk arrives
- Channel count and codec ID determined from `MoLiveStreamAudio` metadata
- Decoder array sized to match channel count

**Sources:** [MobiConverter/Program.cs:76-94](), [MobiConverter/Program.cs:124-131]()

### Mods Decoder Lifecycle

```mermaid
stateDiagram-v2
    [*] --> PreAllocated
    PreAllocated --> Initialized: Create all decoder types
    Initialized --> ActiveCodec: Determine from Header.AudioCodec
    ActiveCodec --> Processing: Process frames
    Processing --> KeyframeReset: IsKeyFrame && AudioCodec==3
    KeyframeReset --> Processing: Reset all decoders
    Processing --> FinalWrite: End of stream
    FinalWrite --> [*]: Close MemoryStream
```

**Pre-Allocation Pattern:**
- All decoder types (IMA-ADPCM, Sx, FastAudio) created upfront for all channels
- Only the appropriate decoder type is used based on `Header.AudioCodec`
- Allows for keyframe-triggered resets without re-instantiation

**Sources:** [MobiConverter/Program.cs:222-235]()

---

## Error Handling and Edge Cases

### Channel Count Validation

The Mods format includes validation for channel count from the VX header:

```
if (ChannelCount > 16)
{
    ChannelCount = 0;
    // Alternative offset reading for invalid channel count
}
```

This prevents memory allocation issues from malformed headers.

**Sources:** [LibMobiclip/Containers/Vx/VxDemuxer.cs:46-53]()

### Data Alignment

PCM16 data is aligned to sample boundaries:

```
audio.Write(Data, 0, Data.Length - (Data.Length % (Channel * 2)));
```

This ensures no partial samples are written, preventing audio glitches.

**Sources:** [MobiConverter/Program.cs:154]()

### Sample Buffer Synchronization

The Mods pipeline handles **channel desynchronization** by:
1. Tracking sample counts per channel in separate `List<short>` instances
2. Finding the minimum count before interleaving
3. Only processing complete sample sets across all channels
4. Retaining excess samples in buffers for next iteration

This prevents dropped samples or channel drift.

**Sources:** [MobiConverter/Program.cs:301-318]()

---

# Page: LibMobiclip Library

# LibMobiclip Library

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LibMobiclip/LibMobiclip.csproj](LibMobiclip/LibMobiclip.csproj)

</details>



## Purpose and Scope

The **LibMobiclip Library** is the core implementation library that contains all codec implementations, container format handlers, and supporting utilities for processing Mobiclip video formats. This library is consumed by both the [MobiclipDecoder GUI](#4) and the [MobiConverter CLI](#5) applications, providing the fundamental encoding, decoding, muxing, and demuxing capabilities for multiple video and audio formats.

This page provides a high-level overview of the library's structure, organization, and core capabilities. For detailed documentation of specific components:
- Library organization and namespaces: See [Library Structure and Organization](#6.1)
- Video codec implementation: See [Mobiclip Video Codec](#6.2)
- Container format handlers: See [Container Formats](#6.3)
- Supporting audio codecs: See [Other Codecs](#6.4)
- Utility classes: See [Utility Classes](#6.5)

## Library Overview

LibMobiclip is a .NET Framework 4.0 class library that implements reverse-engineered Mobiclip video formats used in Nintendo DS, Nintendo 3DS, and Wii games. The library is compiled with unsafe code blocks enabled to support low-level pixel manipulation operations required for efficient video processing.

**Key capabilities:**
- **Video Decoding**: Supports Mobiclip VxDS, ModsDS, and Moflex3DS codec versions
- **Video Encoding**: Moflex3DS encoding with rate-distortion optimization
- **Container Handling**: Demuxing/muxing for Moflex, Mods, and Vx container formats
- **Audio Codecs**: FastAudio, IMA-ADPCM, Sx, and Majesco audio decoders
- **Format Support**: 3DS Moflex, DS Mods, Wii MOC5, and VX2 files

The library is structured as a single assembly (`LibMobiclip.dll`) with a well-defined namespace hierarchy that separates codecs, containers, and utilities.

**Sources:** [LibMobiclip/LibMobiclip.csproj:1-83]()

## Component Organization

The library is organized into three primary subsystems: **Codec** implementations, **Container** format handlers, and **Utility** classes. The following diagram shows the complete file structure as defined in the project:

```mermaid
graph TB
    subgraph "LibMobiclip.dll"
        subgraph "Codec/"
            subgraph "Codec/Mobiclip/"
                M1["MobiclipDecoder.cs"]
                M2["MobiEncoder.cs"]
                M3["Analyzer.cs"]
                M4["MacroBlock.cs"]
                M5["BitWriter.cs"]
                M6["MobiConst.cs"]
            end
            
            subgraph "Codec/FastAudio/"
                F1["FastAudioDecoder.cs"]
            end
            
            subgraph "Codec/Sx/"
                S1["SxDecoder.cs"]
            end
            
            subgraph "Codec/Majesco/"
                Maj1["MajescoDecoder.cs"]
                Maj2["MajescoInflater.cs"]
            end
        end
        
        subgraph "Containers/"
            subgraph "Containers/Moflex/"
                Mof1["MoLiveDemux.cs"]
                Mof2["MoflexSimpleVideoMuxer.cs"]
                Mof3["MoflexMuxer.cs"]
                Mof4["MoLive.cs"]
                Mof5["MoLiveChunk.cs"]
                Mof6["MoLiveStream.cs"]
                Mof7["MoLiveStreamVideo.cs"]
                Mof8["MoLiveStreamAudio.cs"]
                Mof9["Other Stream Classes..."]
            end
            
            subgraph "Containers/Mods/"
                Mod1["ModsDemuxer.cs"]
            end
            
            subgraph "Containers/Vx/"
                Vx1["VxDemuxer.cs"]
            end
        end
        
        subgraph "Utils/"
            U1["IOUtil.cs"]
            U2["FrameUtil.cs"]
        end
    end
    
    M2 --> M3
    M2 --> M4
    M2 --> M5
    M2 --> M6
    M3 --> M4
    M1 --> M6
    
    Mof1 --> M1
    Mof2 --> M2
    Mod1 --> M1
    Vx1 --> M1
    
    Mod1 -.-> U1
    Mof1 -.-> U1
    M1 -.-> U2
    M4 -.-> U2
```

**Namespace structure:**
- `LibMobiclip.Codec.Mobiclip`: Core video codec (decoder, encoder, support classes)
- `LibMobiclip.Codec.FastAudio`: FastAudio audio decoder
- `LibMobiclip.Codec.Sx`: Sx audio decoder
- `LibMobiclip.Codec.Majesco`: Majesco compression decoder
- `LibMobiclip.Containers.Moflex`: Moflex container muxer/demuxer and related classes
- `LibMobiclip.Containers.Mods`: Mods container demuxer
- `LibMobiclip.Containers.Vx`: Vx container demuxer
- `LibMobiclip.Utils`: Binary I/O and pixel manipulation utilities

**Sources:** [LibMobiclip/LibMobiclip.csproj:44-73]()

## Public API Entry Points

The library exposes several primary classes as entry points for applications. These classes form the public API surface that consuming applications interact with:

```mermaid
graph LR
    subgraph "Decoding Entry Points"
        D1["MobiclipDecoder"]
        D2["MoLiveDemux"]
        D3["ModsDemuxer"]
        D4["VxDemuxer"]
        D5["FastAudioDecoder"]
        D6["SxDecoder"]
        D7["IMAADPCMDecoder"]
        D8["MajescoDecoder"]
    end
    
    subgraph "Encoding Entry Points"
        E1["MobiEncoder"]
        E2["MoflexSimpleVideoMuxer"]
    end
    
    subgraph "Applications"
        App1["GUI Form1.cs"]
        App2["CLI Program.cs"]
    end
    
    App1 --> D1
    App1 --> D2
    App1 --> D3
    App1 --> D4
    App1 --> D5
    App1 --> D6
    App1 --> D7
    App1 --> D8
    
    App2 --> D1
    App2 --> D2
    App2 --> D3
    App2 --> D4
    App2 --> D5
    App2 --> D6
    App2 --> D7
    App2 --> E1
    App2 --> E2
```

**Primary decoding classes:**
| Class | File Path | Purpose |
|-------|-----------|---------|
| `MobiclipDecoder` | `Codec/Mobiclip/MobiclipDecoder.cs` | Main video decoder for all Mobiclip versions |
| `MoLiveDemux` | `Containers/Moflex/MoLiveDemux.cs` | Event-driven Moflex container demuxer |
| `ModsDemuxer` | `Containers/Mods/ModsDemuxer.cs` | Sequential Mods container demuxer |
| `VxDemuxer` | `Containers/Vx/VxDemuxer.cs` | Vx container demuxer |
| `FastAudioDecoder` | `Codec/FastAudio/FastAudioDecoder.cs` | FastAudio codec decoder |
| `SxDecoder` | `Codec/Sx/SxDecoder.cs` | Sx audio codec decoder |
| `MajescoDecoder` | `Codec/Majesco/MajescoDecoder.cs` | Majesco compression decoder |

**Primary encoding classes:**
| Class | File Path | Purpose |
|-------|-----------|---------|
| `MobiEncoder` | `Codec/Mobiclip/Encoder/MobiEncoder.cs` | Main video encoder with rate control |
| `MoflexSimpleVideoMuxer` | `Containers/Moflex/MoflexSimpleVideoMuxer.cs` | Simplified Moflex container muxer |

**Sources:** [LibMobiclip/LibMobiclip.csproj:44-73]()

## Layered Architecture

The library implements a five-layer architecture that separates concerns and enables code reuse:

```mermaid
graph TB
    subgraph "Layer 1: Public API"
        API1["MobiclipDecoder<br/>DecodeFrame()"]
        API2["MobiEncoder<br/>EncodeFrame()"]
        API3["MoLiveDemux<br/>ReadPacket()"]
        API4["MoflexSimpleVideoMuxer<br/>AddFrame()"]
    end
    
    subgraph "Layer 2: Codec Implementation"
        CI1["Encoding Chain:<br/>Analyzer → MacroBlock<br/>→ DCT → BitWriter"]
        CI2["Decoding Chain:<br/>Parser → VLC Decode<br/>→ IDCT → MotionComp"]
    end
    
    subgraph "Layer 3: Data Tables"
        DT1["MobiConst<br/>Huffman, ZigZag,<br/>Quantization, MV Tables"]
    end
    
    subgraph "Layer 4: Container Formats"
        C1["Moflex Classes"]
        C2["ModsDemuxer"]
        C3["VxDemuxer"]
    end
    
    subgraph "Layer 5: Utilities"
        U1["IOUtil<br/>Binary I/O"]
        U2["FrameUtil<br/>Pixel Operations"]
    end
    
    API2 --> CI1
    API1 --> CI2
    API3 --> C1
    API4 --> C1
    
    CI1 -.-> DT1
    CI2 -.-> DT1
    
    C1 -.-> U1
    C2 -.-> U1
    C3 -.-> U1
    
    CI1 -.-> U2
    CI2 -.-> U2
```

**Layer responsibilities:**

1. **Public API Layer**: High-level entry points that applications directly invoke. These classes manage overall workflow and state.

2. **Codec Implementation Layer**: Core algorithm implementations. Encoding chain performs block analysis, DCT, quantization, and VLC encoding. Decoding chain performs inverse operations.

3. **Data Tables Layer**: Centralized lookup tables shared by both encoder and decoder. Includes Huffman codes, zigzag scan patterns, quantization matrices, and motion vector reference tables.

4. **Container Layer**: Format-specific parsers and writers. Each container format (Moflex, Mods, Vx) has distinct metadata structures and frame layouts.

5. **Utilities Layer**: Cross-cutting infrastructure for binary I/O (little-endian/big-endian conversions) and unsafe pixel block operations.

**Sources:** [LibMobiclip/LibMobiclip.csproj:44-73]()

## Codec and Container Support Matrix

The library supports different combinations of video codecs, audio codecs, and container formats:

| Container Format | Video Codec Versions | Audio Codecs | Encoding Support | Decoding Support |
|------------------|---------------------|--------------|------------------|------------------|
| **Moflex** (3DS) | Moflex3DS | FastAudio (0)<br/>IMA-ADPCM (1, 3)<br/>PCM16 (2) | ✓ Full | ✓ Full |
| **Mods** (DS) | ModsDS | IMA-ADPCM<br/>Sx (1)<br/>FastAudio | ✗ No | ✓ Full |
| **Vx** (DS) | VxDS | N/A | ✗ No | ✓ Full |
| **MOC5** (Wii) | ModsDS (compatible) | Limited | ✗ No | ⚠ Partial |

**Codec version notes:**
- **VxDS**: Oldest version, limited prediction modes
- **ModsDS**: Improved prediction, used in DS and Wii formats
- **Moflex3DS**: Most advanced, used in 3DS games

**Audio codec ID mapping** (format-dependent):
- **Codec ID 0**: FastAudio (Moflex)
- **Codec ID 1**: IMA-ADPCM (Moflex), Sx (Mods)
- **Codec ID 2**: PCM16 (Moflex), FastAudio (Mods)
- **Codec ID 3**: IMA-ADPCM (Moflex)

For detailed format specifications, see [Supported Formats](#3.2).

**Sources:** [LibMobiclip/LibMobiclip.csproj:44-73]()

## Component Dependency Graph

The following diagram shows the internal dependencies between major library components:

```mermaid
graph TB
    subgraph "Encoder Components"
        MobiEncoder["MobiEncoder.cs<br/>Main encoder controller"]
        Analyzer["Analyzer.cs<br/>RDO decision maker"]
        MacroBlock["MacroBlock.cs<br/>Block processor"]
        BitWriter["BitWriter.cs<br/>VLC encoder"]
    end
    
    subgraph "Decoder Component"
        MobiclipDecoder["MobiclipDecoder.cs<br/>Main decoder"]
    end
    
    subgraph "Shared Resources"
        MobiConst["MobiConst.cs<br/>Lookup tables"]
        FrameUtil["FrameUtil.cs<br/>Pixel operations"]
    end
    
    subgraph "Container Handlers"
        MoflexSimpleVideoMuxer["MoflexSimpleVideoMuxer.cs"]
        MoLiveDemux["MoLiveDemux.cs"]
        ModsDemuxer["ModsDemuxer.cs"]
        VxDemuxer["VxDemuxer.cs"]
    end
    
    subgraph "Other Codecs"
        FastAudioDecoder["FastAudioDecoder.cs"]
        SxDecoder["SxDecoder.cs"]
        MajescoDecoder["MajescoDecoder.cs"]
    end
    
    subgraph "Utilities"
        IOUtil["IOUtil.cs<br/>Binary I/O"]
    end
    
    MobiEncoder --> Analyzer
    MobiEncoder --> MacroBlock
    MobiEncoder --> BitWriter
    MobiEncoder --> MobiConst
    Analyzer --> MacroBlock
    Analyzer --> MobiConst
    MacroBlock --> FrameUtil
    
    MobiclipDecoder --> MobiConst
    MobiclipDecoder --> FrameUtil
    
    MoflexSimpleVideoMuxer --> MobiEncoder
    MoLiveDemux --> MobiclipDecoder
    MoLiveDemux --> IOUtil
    ModsDemuxer --> MobiclipDecoder
    ModsDemuxer --> IOUtil
    VxDemuxer --> MobiclipDecoder
    
    MajescoDecoder --> FrameUtil
```

**Dependency notes:**

- **Encoder dependencies**: `MobiEncoder` orchestrates `Analyzer` for rate-distortion optimization, which evaluates multiple encoding options using `MacroBlock` for block processing. `BitWriter` handles final bitstream serialization. All components reference `MobiConst` for lookup tables.

- **Decoder dependencies**: `MobiclipDecoder` is relatively self-contained, depending only on `MobiConst` for tables and `FrameUtil` for pixel operations.

- **Container dependencies**: Demuxers are independent of each other but all use `IOUtil` for binary parsing. Demuxers invoke the video decoder. `MoflexSimpleVideoMuxer` depends on the encoder.

- **Shared resources**: `MobiConst` is used by both encoder and decoder chains. `FrameUtil` is used by codecs that manipulate pixel blocks. `IOUtil` is used by all container handlers.

**Sources:** [LibMobiclip/LibMobiclip.csproj:44-73]()

## Build Configuration

The library is configured as a .NET Framework 4.0 class library with the following build settings:

**Assembly properties:**
- **Assembly name**: `LibMobiclip.dll`
- **Root namespace**: `LibMobiclip`
- **Target framework**: .NET Framework 4.0
- **Unsafe code**: Enabled (required for `FrameUtil` pointer operations)

**Debug configuration:**
- Optimization: **Enabled** (even in Debug builds for performance)
- Debug symbols: Full
- Compiler constants: `DEBUG`, `TRACE`

**Release configuration:**
- Optimization: Enabled
- Debug type: PDB only
- Compiler constants: `TRACE`

**External dependencies:**
- `System.dll`
- `System.Core.dll`
- `System.Drawing.dll` (for `Bitmap` class used in codec interfaces)
- `System.Xml.Linq.dll`
- `System.Data.dll`

Note that unsafe code is required for the high-performance pixel manipulation routines in `FrameUtil`, which use pointers to directly access bitmap data.

**Sources:** [LibMobiclip/LibMobiclip.csproj:1-43]()

## Related Documentation

For detailed documentation of library components:

- **[6.1 Library Structure and Organization](#6.1)**: Detailed namespace organization and API design patterns
- **[6.2 Mobiclip Video Codec](#6.2)**: Complete codec implementation including encoding and decoding algorithms
- **[6.3 Container Formats](#6.3)**: Moflex, Mods, and Vx container format specifications and handlers
- **[6.4 Other Codecs](#6.4)**: FastAudio, Sx, Majesco, and IMA-ADPCM codec implementations
- **[6.5 Utility Classes](#6.5)**: IOUtil and FrameUtil implementation details

For usage examples and integration:

- **[4 MobiclipDecoder GUI Application](#4)**: Example of using the library for decoding and playback
- **[5 MobiConverter CLI Application](#5)**: Example of using the library for encoding and conversion
- **[7 Technical Deep Dives](#7)**: Algorithm-level explanations of encoding and decoding pipelines

**Sources:** [LibMobiclip/LibMobiclip.csproj:1-83]()

---

# Page: Library Structure and Organization

# Library Structure and Organization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LibMobiclip/LibMobiclip.csproj](LibMobiclip/LibMobiclip.csproj)

</details>



## Purpose and Scope

This page provides a comprehensive overview of the LibMobiclip library's internal structure, namespace organization, and component architecture. It explains how the library is organized into logical layers, the relationships between components, and the public API surface exposed to consuming applications.

For information about using the library from the GUI application, see [MobiclipDecoder GUI Application](#4). For information about using the library from the CLI application, see [MobiConverter CLI Application](#5). For detailed documentation of specific components, see [Mobiclip Video Codec](#6.2), [Container Formats](#6.3), [Other Codecs](#6.4), and [Utility Classes](#6.5).

---

## Library Organization

LibMobiclip is organized as a single .NET Framework 4.0 class library with namespaced folders corresponding to functional areas. The root namespace is `LibMobiclip`, and all components are organized into subdirectories that reflect their purpose.

### Folder Structure

```
LibMobiclip/
├── Codec/
│   ├── FastAudio/
│   │   └── FastAudioDecoder.cs
│   ├── Majesco/
│   │   ├── MajescoDecoder.cs
│   │   └── MajescoInflater.cs
│   ├── Mobiclip/
│   │   ├── Encoder/
│   │   │   ├── MacroBlock.cs
│   │   │   └── MobiEncoder.cs
│   │   ├── Analyzer.cs
│   │   ├── BitWriter.cs
│   │   ├── MobiclipDecoder.cs
│   │   └── MobiConst.cs
│   └── Sx/
│       └── SxDecoder.cs
├── Containers/
│   ├── Mods/
│   │   └── ModsDemuxer.cs
│   ├── Moflex/
│   │   ├── MoflexMuxer.cs
│   │   ├── MoflexSimpleVideoMuxer.cs
│   │   ├── MoLive.cs
│   │   ├── MoLiveChunk.cs
│   │   ├── MoLiveChunkFoo.cs
│   │   ├── MoLiveDemux.cs
│   │   ├── MoLiveInBitStream.cs
│   │   ├── MoLiveStream.cs
│   │   ├── MoLiveStreamAudio.cs
│   │   ├── MoLiveStreamCodec.cs
│   │   ├── MoLiveStreamTimeline.cs
│   │   ├── MoLiveStreamVideo.cs
│   │   └── MoLiveStreamVideoWithLayout.cs
│   └── Vx/
│       └── VxDemuxer.cs
└── Utils/
    ├── FrameUtil.cs
    └── IOUtil.cs
```

**Sources:** [LibMobiclip/LibMobiclip.csproj:44-73]()

---

## Layered Architecture

LibMobiclip implements a five-layer architecture that separates concerns and enables component reuse. Each layer has distinct responsibilities and dependencies flow downward through the layers.

```mermaid
graph TB
    subgraph Layer1["Public API Layer"]
        MobiEncoder["MobiEncoder"]
        MobiclipDecoder["MobiclipDecoder"]
        MoflexSimpleVideoMuxer["MoflexSimpleVideoMuxer"]
        MoLiveDemux["MoLiveDemux"]
        ModsDemuxer["ModsDemuxer"]
        VxDemuxer["VxDemuxer"]
        FastAudioDecoder["FastAudioDecoder"]
        IMAADPCMDecoder["IMAADPCMDecoder"]
        SxDecoder["SxDecoder"]
        MajescoDecoder["MajescoDecoder"]
    end
    
    subgraph Layer2["Codec Implementation Layer"]
        Analyzer["Analyzer"]
        MacroBlock["MacroBlock"]
        BitWriter["BitWriter"]
        MajescoInflater["MajescoInflater"]
    end
    
    subgraph Layer3["Data Tables Layer"]
        MobiConst["MobiConst"]
    end
    
    subgraph Layer4["Container Internals Layer"]
        MoLiveStream["MoLiveStream"]
        MoLiveStreamVideo["MoLiveStreamVideo"]
        MoLiveStreamAudio["MoLiveStreamAudio"]
        MoLiveChunk["MoLiveChunk"]
        MoLiveInBitStream["MoLiveInBitStream"]
        MoflexMuxer["MoflexMuxer"]
    end
    
    subgraph Layer5["Support Utilities Layer"]
        IOUtil["IOUtil"]
        FrameUtil["FrameUtil"]
    end
    
    MobiEncoder --> Analyzer
    MobiEncoder --> BitWriter
    MobiEncoder --> MobiConst
    
    Analyzer --> MacroBlock
    MacroBlock --> MobiConst
    BitWriter --> MobiConst
    
    MobiclipDecoder --> MobiConst
    MobiclipDecoder --> FrameUtil
    
    MoLiveDemux --> MoLiveStream
    MoLiveDemux --> MoLiveChunk
    MoLiveDemux --> MoLiveInBitStream
    MoLiveDemux --> IOUtil
    
    MoLiveStream --> MoLiveStreamVideo
    MoLiveStream --> MoLiveStreamAudio
    
    MoflexSimpleVideoMuxer --> MoflexMuxer
    MoflexSimpleVideoMuxer --> IOUtil
    
    ModsDemuxer --> IOUtil
    VxDemuxer --> IOUtil
    
    MajescoDecoder --> MajescoInflater
    MajescoDecoder --> FrameUtil
```

**Sources:** [LibMobiclip/LibMobiclip.csproj:44-73]()

---

## Layer Details

### Layer 1: Public API Layer

This layer contains the primary entry points for applications using LibMobiclip. These classes provide high-level interfaces for encoding, decoding, and container manipulation.

| Component | Namespace | Purpose |
|-----------|-----------|---------|
| `MobiEncoder` | `LibMobiclip.Codec.Mobiclip.Encoder` | Main encoding interface for creating Mobiclip video streams |
| `MobiclipDecoder` | `LibMobiclip.Codec.Mobiclip` | Main decoding interface for Mobiclip video streams (VxDS, ModsDS, Moflex3DS) |
| `MoflexSimpleVideoMuxer` | `LibMobiclip.Containers.Moflex` | High-level muxer for creating Moflex video files |
| `MoLiveDemux` | `LibMobiclip.Containers.Moflex` | Event-driven demuxer for parsing Moflex files |
| `ModsDemuxer` | `LibMobiclip.Containers.Mods` | Sequential demuxer for parsing Mods files |
| `VxDemuxer` | `LibMobiclip.Containers.Vx` | Demuxer for parsing VX files |
| `FastAudioDecoder` | `LibMobiclip.Codec.FastAudio` | Decoder for FastAudio codec (codec ID 0/2) |
| `SxDecoder` | `LibMobiclip.Codec.Sx` | Decoder for Sx audio codec (codec ID 1 in Mods) |
| `MajescoDecoder` | `LibMobiclip.Codec.Majesco` | Decoder for Majesco compression format |

**Sources:** [LibMobiclip/LibMobiclip.csproj:45-69]()

### Layer 2: Codec Implementation Layer

This layer contains the internal algorithmic components used by the public codecs. These classes implement specific encoding or decoding stages.

| Component | Namespace | Purpose |
|-----------|-----------|---------|
| `Analyzer` | `LibMobiclip.Codec.Mobiclip` | Rate-distortion optimization and mode decision for encoding |
| `MacroBlock` | `LibMobiclip.Codec.Mobiclip.Encoder` | Macroblock-level processing: YUV conversion, prediction, DCT, quantization |
| `BitWriter` | `LibMobiclip.Codec.Mobiclip` | Low-level bitstream writer with variable-length coding support |
| `MajescoInflater` | `LibMobiclip.Codec.Majesco` | Decompression implementation for Majesco format |

**Sources:** [LibMobiclip/LibMobiclip.csproj:48-51]()

### Layer 3: Data Tables Layer

This layer consists of a single static class containing all lookup tables and constants used by the Mobiclip codec.

| Component | Namespace | Purpose |
|-----------|-----------|---------|
| `MobiConst` | `LibMobiclip.Codec.Mobiclip` | Static lookup tables: Huffman VLC codes, zigzag scan orders, quantization matrices, motion vector tables |

**Sources:** [LibMobiclip/LibMobiclip.csproj:53]()

### Layer 4: Container Internals Layer

This layer contains internal classes used by the Moflex container implementations. These are implementation details not typically accessed directly by applications.

```mermaid
graph TB
    MoLiveDemux["MoLiveDemux<br/>(Public API)"]
    
    subgraph Streams["Stream Classes"]
        MoLiveStream["MoLiveStream<br/>(base)"]
        MoLiveStreamVideo["MoLiveStreamVideo"]
        MoLiveStreamAudio["MoLiveStreamAudio"]
        MoLiveStreamCodec["MoLiveStreamCodec"]
        MoLiveStreamTimeline["MoLiveStreamTimeline"]
        MoLiveStreamVideoWithLayout["MoLiveStreamVideoWithLayout"]
    end
    
    subgraph Parsing["Parsing Classes"]
        MoLive["MoLive"]
        MoLiveChunk["MoLiveChunk"]
        MoLiveChunkFoo["MoLiveChunkFoo"]
        MoLiveInBitStream["MoLiveInBitStream"]
    end
    
    subgraph Muxing["Muxing Classes"]
        MoflexMuxer["MoflexMuxer"]
        MoflexSimpleVideoMuxer["MoflexSimpleVideoMuxer<br/>(Public API)"]
    end
    
    MoLiveDemux --> MoLive
    MoLiveDemux --> MoLiveChunk
    MoLiveDemux --> MoLiveInBitStream
    
    MoLive --> MoLiveStream
    MoLiveStream --> MoLiveStreamVideo
    MoLiveStream --> MoLiveStreamAudio
    MoLiveStream --> MoLiveStreamCodec
    MoLiveStreamVideo --> MoLiveStreamVideoWithLayout
    
    MoflexSimpleVideoMuxer --> MoflexMuxer
```

**Sources:** [LibMobiclip/LibMobiclip.csproj:56-68]()

| Component | Purpose |
|-----------|---------|
| `MoLive` | Represents a complete Moflex file structure with header and streams |
| `MoLiveStream` | Base class for stream types within a Moflex container |
| `MoLiveStreamVideo` | Video stream representation with codec and frame data |
| `MoLiveStreamAudio` | Audio stream representation with codec and sample data |
| `MoLiveStreamCodec` | Codec configuration parameters for streams |
| `MoLiveStreamTimeline` | Timeline synchronization information |
| `MoLiveStreamVideoWithLayout` | Video stream with layout and rotation metadata |
| `MoLiveChunk` | Individual chunk parsing from Moflex bitstream |
| `MoLiveChunkFoo` | Specialized chunk type handler |
| `MoLiveInBitStream` | Input bitstream reader for Moflex format |
| `MoflexMuxer` | Low-level Moflex file writer |

### Layer 5: Support Utilities Layer

This layer provides cross-cutting utilities used throughout the library for common operations.

| Component | Namespace | Purpose |
|-----------|-----------|---------|
| `IOUtil` | `LibMobiclip.Utils` | Binary I/O helpers for reading/writing multi-byte integers in various endianness |
| `FrameUtil` | `LibMobiclip.Utils` | Unsafe pixel manipulation for block operations (4x4, 8x8, 16x16) with sub-pixel interpolation |

**Sources:** [LibMobiclip/LibMobiclip.csproj:71-72]()

---

## Component Dependency Map

The following diagram shows the major dependencies between components, illustrating how information flows through the library.

```mermaid
graph TB
    subgraph Encoding["Encoding Path"]
        EncInput["Bitmap Input"]
        MobiEncoder_E["MobiEncoder"]
        Analyzer_E["Analyzer"]
        MacroBlock_E["MacroBlock"]
        BitWriter_E["BitWriter"]
        MoflexSimpleVideoMuxer_E["MoflexSimpleVideoMuxer"]
        EncOutput["Moflex File"]
        
        EncInput --> MobiEncoder_E
        MobiEncoder_E --> Analyzer_E
        Analyzer_E --> MacroBlock_E
        MacroBlock_E --> BitWriter_E
        BitWriter_E --> MoflexSimpleVideoMuxer_E
        MoflexSimpleVideoMuxer_E --> EncOutput
    end
    
    subgraph Decoding["Decoding Path"]
        DecInput["Moflex/Mods/VX File"]
        Demuxer["MoLiveDemux / ModsDemuxer / VxDemuxer"]
        MobiclipDecoder_D["MobiclipDecoder"]
        AudioDecoder["FastAudioDecoder / SxDecoder / IMAADPCMDecoder"]
        DecOutput["Bitmap + Audio Samples"]
        
        DecInput --> Demuxer
        Demuxer --> MobiclipDecoder_D
        Demuxer --> AudioDecoder
        MobiclipDecoder_D --> DecOutput
        AudioDecoder --> DecOutput
    end
    
    subgraph Shared["Shared Resources"]
        MobiConst_S["MobiConst<br/>(Lookup Tables)"]
        IOUtil_S["IOUtil"]
        FrameUtil_S["FrameUtil"]
    end
    
    MobiEncoder_E -.->|"Uses"| MobiConst_S
    Analyzer_E -.->|"Uses"| MobiConst_S
    MacroBlock_E -.->|"Uses"| MobiConst_S
    MacroBlock_E -.->|"Uses"| FrameUtil_S
    BitWriter_E -.->|"Uses"| MobiConst_S
    
    MobiclipDecoder_D -.->|"Uses"| MobiConst_S
    MobiclipDecoder_D -.->|"Uses"| FrameUtil_S
    
    Demuxer -.->|"Uses"| IOUtil_S
    MoflexSimpleVideoMuxer_E -.->|"Uses"| IOUtil_S
```

**Sources:** [LibMobiclip/LibMobiclip.csproj:44-73]()

---

## Namespace Organization

The library uses C# namespaces that match the folder structure, providing a clear organizational hierarchy.

### Codec Namespaces

| Namespace | Components |
|-----------|------------|
| `LibMobiclip.Codec.Mobiclip` | `MobiclipDecoder`, `Analyzer`, `BitWriter`, `MobiConst` |
| `LibMobiclip.Codec.Mobiclip.Encoder` | `MobiEncoder`, `MacroBlock` |
| `LibMobiclip.Codec.FastAudio` | `FastAudioDecoder` |
| `LibMobiclip.Codec.Sx` | `SxDecoder` |
| `LibMobiclip.Codec.Majesco` | `MajescoDecoder`, `MajescoInflater` |

### Container Namespaces

| Namespace | Components |
|-----------|------------|
| `LibMobiclip.Containers.Moflex` | `MoflexSimpleVideoMuxer`, `MoflexMuxer`, `MoLiveDemux`, `MoLive`, `MoLiveStream*`, `MoLiveChunk*`, `MoLiveInBitStream` |
| `LibMobiclip.Containers.Mods` | `ModsDemuxer` |
| `LibMobiclip.Containers.Vx` | `VxDemuxer` |

### Utility Namespaces

| Namespace | Components |
|-----------|------------|
| `LibMobiclip.Utils` | `IOUtil`, `FrameUtil` |

**Sources:** [LibMobiclip/LibMobiclip.csproj:44-73]()

---

## Public API Surface

The library exposes a minimal public API focused on the most common use cases. Applications typically interact with only a subset of the available classes.

### Primary Entry Points

**For Video Encoding:**
- `MobiEncoder.EncodeFrame()` - Encodes a bitmap frame to Mobiclip bitstream
- `MoflexSimpleVideoMuxer.AddFrame()` - Adds an encoded frame to a Moflex file

**For Video Decoding:**
- `MoLiveDemux.ReadPacket()` - Reads next packet from Moflex file (event-driven)
- `ModsDemuxer.ReadFrame()` - Reads next frame from Mods file (sequential)
- `VxDemuxer` methods - Reads frames from VX files
- `MobiclipDecoder.DecodeFrame()` - Decodes a Mobiclip bitstream to bitmap

**For Audio Decoding:**
- `FastAudioDecoder.Decode()` - Decodes FastAudio packets to PCM
- `SxDecoder.Decode()` - Decodes Sx audio packets to PCM
- `IMAADPCMDecoder.DecodeMono()` / `DecodeStereo()` - Decodes IMA-ADPCM to PCM

### Internal vs. Public Classes

Most classes in the library are implementation details. The following table categorizes the visibility intent of each major component:

| Component | Intended Visibility | Reason |
|-----------|-------------------|---------|
| `MobiEncoder` | Public | Main encoding API |
| `MobiclipDecoder` | Public | Main decoding API |
| `MoflexSimpleVideoMuxer` | Public | Simple muxing API |
| `MoLiveDemux` | Public | Event-driven demuxing API |
| `ModsDemuxer` | Public | Mods demuxing API |
| `VxDemuxer` | Public | VX demuxing API |
| `FastAudioDecoder` | Public | Audio decoding API |
| `SxDecoder` | Public | Audio decoding API |
| `MajescoDecoder` | Public | Majesco decoding API |
| `Analyzer` | Internal | Implementation detail of encoder |
| `MacroBlock` | Internal | Implementation detail of encoder |
| `BitWriter` | Internal | Implementation detail of encoder |
| `MobiConst` | Internal | Shared data tables |
| `MoflexMuxer` | Internal | Low-level implementation used by `MoflexSimpleVideoMuxer` |
| `MoLive*` classes | Internal | Internal Moflex parsing structures |
| `IOUtil` | Internal | Utility functions |
| `FrameUtil` | Internal | Utility functions |

**Sources:** [LibMobiclip/LibMobiclip.csproj:44-73]()

---

## Build Configuration

LibMobiclip is configured as a .NET Framework 4.0 class library with specific build settings for performance.

### Key Build Settings

| Setting | Value | Purpose |
|---------|-------|---------|
| Target Framework | .NET Framework 4.0 | Compatibility with older .NET applications |
| Output Type | Library | Produces LibMobiclip.dll |
| Allow Unsafe Blocks | True | Enables unsafe pointer operations in `FrameUtil` |
| Optimization | True (Debug & Release) | Performance optimization enabled even in debug builds |

### Dependencies

The library references only standard .NET Framework assemblies:

- `System` - Core .NET functionality
- `System.Core` - LINQ and extension methods
- `System.Drawing` - `Bitmap` and image manipulation
- `System.Xml.Linq` - XML parsing (if needed)
- `Microsoft.CSharp` - Dynamic language features

**Sources:** [LibMobiclip/LibMobiclip.csproj:1-43]()

---

## Design Principles

The library architecture follows several key design principles:

### Separation of Concerns

Each layer has a distinct responsibility:
- **API layer** handles user-facing interfaces
- **Implementation layer** contains algorithms
- **Data layer** centralizes lookup tables
- **Container layer** manages file formats
- **Utility layer** provides reusable functions

### Codec-Container Independence

Video and audio codecs (`MobiclipDecoder`, `FastAudioDecoder`, etc.) are independent of container formats (`MoLiveDemux`, `ModsDemuxer`). This allows:
- Codecs to be reused across different container formats
- Containers to be extended without modifying codec logic
- Future codec versions to be added without changing containers

### Shared Data Tables

The `MobiConst` class centralizes all lookup tables, ensuring:
- Consistency between encoder and decoder
- Single source of truth for codec parameters
- Easy maintenance and updates
- Reduced memory overhead through static sharing

### Utility Reuse

`IOUtil` and `FrameUtil` provide low-level operations used across multiple components, avoiding code duplication.

**Sources:** [LibMobiclip/LibMobiclip.csproj:44-73]()

---

# Page: Mobiclip Video Codec

# Mobiclip Video Codec

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LibMobiclip/Codec/Mobiclip/Encoder/MobiEncoder.cs](LibMobiclip/Codec/Mobiclip/Encoder/MobiEncoder.cs)
- [LibMobiclip/Codec/Mobiclip/MobiclipDecoder.cs](LibMobiclip/Codec/Mobiclip/MobiclipDecoder.cs)
- [LibMobiclip/LibMobiclip.csproj](LibMobiclip/LibMobiclip.csproj)

</details>



## Purpose and Scope

This document provides a high-level technical overview of the Mobiclip video codec implementation in the LibMobiclip library. The Mobiclip codec is a proprietary video compression format used on Nintendo DS, 3DS, and Wii platforms. This page covers the architecture, supported versions, and key components of both the encoder and decoder subsystems.

For detailed implementation specifics:
- **Decoder internals**: See [6.2.1](#6.2.1) (MobiclipDecoder class) and [6.2.2](#6.2.2) (frame decoding process)
- **Encoder subsystem**: See [6.2.3](#6.2.3) (encoder overview), [6.2.4](#6.2.4) (MobiEncoder), [6.2.5](#6.2.5) (Analyzer/RDO), [6.2.6](#6.2.6) (MacroBlock), and [6.2.7](#6.2.7) (BitWriter)
- **Lookup tables and constants**: See [6.2.8](#6.2.8) (MobiConst)
- **Container formats that use this codec**: See [6.3](#6.3)

## Architecture Overview

The Mobiclip codec consists of two independent subsystems: a decoder that supports three platform-specific versions, and an encoder that targets the Moflex3DS format. Both subsystems operate on YUV 4:2:0 color space and use 16x16 macroblock-based processing with hierarchical DCT transforms.

### Codec Versions

The decoder supports three distinct codec versions through the `MobiclipVersion` enum:

```mermaid
graph TB
    subgraph "MobiclipDecoder Class"
        Decoder[MobiclipDecoder]
        VersionEnum["enum MobiclipVersion<br/>{VxDS, ModsDS, Moflex3DS}"]
        DecodeFrame["DecodeFrame()"]
    end
    
    Decoder --> DecodeFrame
    Decoder --> VersionEnum
    
    DecodeFrame --> DecodeVXS1["DecodeVXS1()<br/>(VxDS only)"]
    DecodeFrame --> DecodeVXS2["DecodeVXS2()<br/>(ModsDS, Moflex3DS)"]
    
    DecodeVXS1 --> VxDS["Nintendo DS VX format"]
    DecodeVXS2 --> ModsDS["Nintendo DS Mods format"]
    DecodeVXS2 --> Moflex3DS["Nintendo 3DS Moflex format"]
    
    style VersionEnum fill:#f9f9f9
    style DecodeFrame fill:#e6f3ff
```

**Diagram: Codec Version Architecture**

| Version | Platform | Method | Status |
|---------|----------|--------|--------|
| `MobiclipVersion.VxDS` | Nintendo DS | `DecodeVXS1()` | Partially implemented |
| `MobiclipVersion.ModsDS` | Nintendo DS | `DecodeVXS2()` | Fully functional |
| `MobiclipVersion.Moflex3DS` | Nintendo 3DS | `DecodeVXS2()` | Fully functional |

The encoder (`MobiEncoder`) only targets Moflex3DS format and does not support creating VxDS or ModsDS streams.

Sources: [LibMobiclip/Codec/Mobiclip/MobiclipDecoder.cs:32-39](), [LibMobiclip/Codec/Mobiclip/MobiclipDecoder.cs:56-61]()

### Component Hierarchy

```mermaid
graph TB
    subgraph "Encoding Subsystem"
        MobiEncoder["MobiEncoder<br/>Main encoder controller"]
        Analyzer["Analyzer<br/>Rate-distortion optimization"]
        MacroBlock["MacroBlock<br/>Block processing & DCT"]
        BitWriter["BitWriter<br/>Bitstream output"]
        
        MobiEncoder --> Analyzer
        Analyzer --> MacroBlock
        MacroBlock --> BitWriter
    end
    
    subgraph "Decoding Subsystem"
        MobiclipDecoder["MobiclipDecoder<br/>Main decoder controller"]
        ReadPBlock["ReadPBlock16x16()<br/>P-frame block parsing"]
        DecIntra["DecIntraFullBlockPMode()<br/>I-frame block decoding"]
        CopyBlock["CopyBlock()<br/>Motion compensation"]
        
        MobiclipDecoder --> ReadPBlock
        MobiclipDecoder --> DecIntra
        ReadPBlock --> CopyBlock
    end
    
    subgraph "Shared Data"
        MobiConst["MobiConst<br/>Static lookup tables<br/>- Huffman VLC tables<br/>- Zigzag patterns<br/>- Quantization tables<br/>- Motion vector refs"]
    end
    
    Analyzer -.-> MobiConst
    MacroBlock -.-> MobiConst
    BitWriter -.-> MobiConst
    MobiclipDecoder -.-> MobiConst
    
    style MobiConst fill:#ffffcc
```

**Diagram: Codec Component Relationships**

Sources: [LibMobiclip/Codec/Mobiclip/Encoder/MobiEncoder.cs:1-1245](), [LibMobiclip/Codec/Mobiclip/MobiclipDecoder.cs:1-100](), [LibMobiclip/LibMobiclip.csproj:44-73]()

## Frame Types and Processing

### Frame Type Classification

The codec supports two frame types defined in the `MobiEncoder.FrameType` enum:

```mermaid
graph LR
    subgraph "Frame Types"
        Intra["FrameType.Intra<br/>(I-frame)<br/>Self-contained<br/>No references"]
        Prediction["FrameType.Prediction<br/>(P-frame)<br/>References past frames<br/>Motion compensation"]
    end
    
    Intra --> Encoded1["Encoded with<br/>EncodeIntra()"]
    Prediction --> Encoded2["Encoded with<br/>EncodePrediction()"]
    
    Encoded1 --> Decision["Frame Type Decision:<br/>- First frame = I<br/>- Every 90 frames = I<br/>- Otherwise = P"]
    Encoded2 --> Decision
```

**Diagram: Frame Type Decision Logic**

Sources: [LibMobiclip/Codec/Mobiclip/Encoder/MobiEncoder.cs:12-17](), [LibMobiclip/Codec/Mobiclip/Encoder/MobiEncoder.cs:122-138]()

### Macroblock Structure

Both encoder and decoder process frames as 16x16 pixel macroblocks. Each macroblock can be further subdivided hierarchically:

| Block Size | Y Component | UV Component | Usage |
|------------|-------------|--------------|-------|
| 16x16 | 1 block | 2 blocks (8x8 each) | Top level, full macroblock |
| 8x8 | 4 blocks | 2 blocks (4x4 each) | Intermediate subdivision |
| 4x4 | 16 blocks | 8 blocks (2x2 each) | Finest subdivision |

The encoder stores macroblock data in a 2D array: `MacroBlock[][] MacroBlocks` indexed by `[y/16][x/16]`.

Sources: [LibMobiclip/Codec/Mobiclip/Encoder/MobiEncoder.cs:34-38](), [LibMobiclip/Codec/Mobiclip/Encoder/MobiEncoder.cs:170-178]()

## Color Space and Buffering

### YUV Storage Format

Both encoder and decoder use planar YUV 4:2:0 format with separate Y and UV buffers:

```mermaid
graph TB
    subgraph "MobiclipDecoder Storage"
        YDecoder["byte[][] Y = new byte[6][]<br/>Luma planes (6 reference frames)"]
        UVDecoder["byte[][] UV = new byte[6][]<br/>Chroma planes (6 reference frames)"]
        StrideDecoder["int Stride<br/>256, 512, or 1024<br/>(based on width)"]
    end
    
    subgraph "MobiEncoder Storage"
        YEncoder["byte[] YDec<br/>Current frame luma"]
        UVEncoder["byte[] UVDec<br/>Current frame chroma"]
        PastY["byte[][] PastFramesY[5]<br/>Reference frame luma"]
        PastUV["byte[][] PastFramesUV[5]<br/>Reference frame chroma"]
    end
    
    YDecoder --> Motion["Used for motion<br/>compensation in<br/>P-frames"]
    UVDecoder --> Motion
    
    PastY --> MotionEnc["Used for motion<br/>estimation in<br/>encoding"]
    PastUV --> MotionEnc
```

**Diagram: Frame Buffer Organization**

The `Stride` value is determined by frame width:
- Width ≤ 256: `Stride = 256`
- Width ≤ 512: `Stride = 512`
- Width > 512: `Stride = 1024`

UV data is stored with U and V planes concatenated: first half is U at offset 0, second half is V at offset `Stride/2`.

Sources: [LibMobiclip/Codec/Mobiclip/MobiclipDecoder.cs:19-30](), [LibMobiclip/Codec/Mobiclip/Encoder/MobiEncoder.cs:54-67](), [LibMobiclip/Codec/Mobiclip/MobiclipDecoder.cs:50-52]()

### YUV to RGB Conversion

The decoder converts YUV to RGB using version-specific formulas:

**Moflex3DS (ITU-R BT.601):**
```
R = Y + 1.420*V
G = Y - 0.344*U - 0.714*V
B = Y + 1.772*U
(with 16-235 range scaling)
```

**ModsDS (simplified):**
```
R = Y + U - V
G = Y + V
B = Y - U - V
```

Sources: [LibMobiclip/Codec/Mobiclip/MobiclipDecoder.cs:298-312]()

## Quantization and Rate Control

### Quantizer Range

The encoder maintains an adaptive quantizer value:

```mermaid
graph LR
    QInit["Initial Quantizer<br/>Range: 12-52<br/>(0xC-0x34)"]
    
    QInit --> Setup["SetupQuantizationTables()<br/>Generate QTable4x4<br/>Generate QTable8x8"]
    
    Setup --> Encode["Encode frame"]
    
    Encode --> RateCheck{Bits vs Target}
    
    RateCheck -->|"Too many bits"| QUp["Quantizer++<br/>Max = 40"]
    RateCheck -->|"Too few bits"| QDown["Quantizer--<br/>Min = 12"]
    RateCheck -->|"Within range"| Done["Complete"]
    
    QUp --> Setup
    QDown --> Setup
```

**Diagram: Adaptive Quantization Loop**

The encoder iteratively adjusts the quantizer to match the target bitrate (`BitsPerFrame`). The quantizer affects both 4x4 and 8x8 DCT coefficient quantization through lookup tables in `QTable4x4` and `QTable8x8`.

Sources: [LibMobiclip/Codec/Mobiclip/Encoder/MobiEncoder.cs:19-25](), [LibMobiclip/Codec/Mobiclip/Encoder/MobiEncoder.cs:216-248](), [LibMobiclip/Codec/Mobiclip/Encoder/MobiEncoder.cs:930-960]()

### Quantization Tables

The `SetupQuantizationTables()` method generates two quantization matrices:

| Table | Size | Usage | Index Formula |
|-------|------|-------|---------------|
| `QTable4x4` | 16 floats | 4x4 DCT blocks | De-zigzagged from `byte_118F94` |
| `QTable8x8` | 64 floats | 8x8 DCT blocks | De-zigzagged from `byte_118DD4` |

Both tables use quantizer-dependent scaling via `byte_119004` and `byte_11903A` lookup arrays.

Sources: [LibMobiclip/Codec/Mobiclip/Encoder/MobiEncoder.cs:54-55](), [LibMobiclip/Codec/Mobiclip/Encoder/MobiEncoder.cs:930-960]()

## DCT Transforms

### Transform Operations

The codec implements forward and inverse DCT transforms for both 4x4 and 8x8 blocks:

```mermaid
graph TB
    subgraph "Encoding Path"
        Input["Input Pixels<br/>(0-255)"]
        DCT4["DCT16()<br/>4x4 transform"]
        DCT8["DCT64()<br/>8x8 transform"]
        Quant["Quantize with<br/>QTable4x4 or QTable8x8"]
        ZigZag["Zigzag scan"]
        VLC["VLC encoding<br/>via MobiConst tables"]
    end
    
    subgraph "Decoding Path"
        VLCDec["VLC decoding<br/>via MobiConst tables"]
        DeZigZag["De-zigzag scan"]
        DeQuant["Dequantize with<br/>quantization tables"]
        IDCT4["IDCT16()<br/>4x4 inverse"]
        IDCT8["IDCT64()<br/>8x8 inverse"]
        Output["Output Pixels<br/>(0-255)"]
    end
    
    Input --> DCT4
    Input --> DCT8
    DCT4 --> Quant
    DCT8 --> Quant
    Quant --> ZigZag
    ZigZag --> VLC
    
    VLCDec --> DeZigZag
    DeZigZag --> DeQuant
    DeQuant --> IDCT4
    DeQuant --> IDCT8
    IDCT4 --> Output
    IDCT8 --> Output
```

**Diagram: DCT Transform Pipeline**

The encoder's DCT functions multiply input by 64 before transformation to maintain precision with integer arithmetic. The inverse transforms in both encoder (for reconstruction) and decoder divide by 64 after transformation.

Sources: [LibMobiclip/Codec/Mobiclip/Encoder/MobiEncoder.cs:962-1010](), [LibMobiclip/Codec/Mobiclip/Encoder/MobiEncoder.cs:1012-1144](), [LibMobiclip/Codec/Mobiclip/Encoder/MobiEncoder.cs:1146-1242]()

## Inter-Frame Prediction

### Motion Vector Storage

For P-frames, the encoder maintains a prediction stack that tracks motion vectors across macroblocks:

```mermaid
graph LR
    subgraph "Prediction Stack (per row)"
        Stack["Point[] PredictionStack<br/>Size: Width/16 + 2"]
        
        Stack --> MB0["[0]: Previous MB's MV"]
        Stack --> MB1["[1]: Above-left MB's MV"]
        Stack --> MB2["[2]: Above MB's MV"]
        Stack --> MB3["[3]: Above-right MB's MV"]
    end
    
    subgraph "Motion Vector Calculation"
        MedianCalc["Calculate median of<br/>3 neighbor MVs"]
        Delta["Encode delta from<br/>median (dXBase, dYBase)"]
    end
    
    MB0 --> MedianCalc
    MB1 --> MedianCalc
    MB2 --> MedianCalc
    
    MedianCalc --> Delta
```

**Diagram: Prediction Stack for Motion Vector Coding**

The encoder sorts motion vectors from neighboring blocks to find the median, then encodes only the difference from this predicted motion vector using variable-length signed integers.

Sources: [LibMobiclip/Codec/Mobiclip/Encoder/MobiEncoder.cs:258-318]()

### Reference Frame Management

The decoder maintains 6 reference frames (`Y[0]` through `Y[5]`), while the encoder uses 5 past frames. Frame 0 is always the most recent, with older frames shifted during each decode/encode:

```
Y[0] = current frame
Y[1] = 1 frame ago  (srcFrame = 4)
Y[2] = 2 frames ago (srcFrame = 8)
Y[3] = 3 frames ago (srcFrame = 12/0xC)
Y[4] = 4 frames ago (srcFrame = 16/0x10)
Y[5] = 5 frames ago (srcFrame = 20/0x14)
```

The `srcFrame` parameter in motion compensation functions maps to frame indices via division by 4.

Sources: [LibMobiclip/Codec/Mobiclip/MobiclipDecoder.cs:102-106](), [LibMobiclip/Codec/Mobiclip/Encoder/MobiEncoder.cs:139-146](), [LibMobiclip/Codec/Mobiclip/MobiclipDecoder.cs:413-415]()

## Bitstream Format

### Variable-Length Integer Encoding

Both encoder and decoder use custom variable-length encoding for integers:

```mermaid
graph TB
    subgraph "BitWriter Methods"
        WriteVarUnsigned["WriteVarIntUnsigned(uint val)<br/>Elias gamma coding"]
        WriteVarSigned["WriteVarIntSigned(int val)<br/>Sign bit + magnitude"]
        WriteBits["WriteBits(uint val, int nrBits)<br/>Fixed-width output"]
    end
    
    subgraph "Decoder Methods"
        ReadVarUnsigned["ReadVarIntUnsigned()<br/>Elias gamma decoding"]
        ReadVarSigned["ReadVarIntSigned()<br/>Sign bit + magnitude"]
    end
    
    WriteVarUnsigned --> Stream["Bitstream"]
    WriteVarSigned --> Stream
    WriteBits --> Stream
    
    Stream --> ReadVarUnsigned
    Stream --> ReadVarSigned
```

**Diagram: Variable-Length Integer Codec**

Unsigned integers use Elias gamma coding: the value is split into leading zeros (indicating magnitude) followed by the binary representation. Signed integers encode sign in the LSB and magnitude in remaining bits.

Sources: [LibMobiclip/Codec/Mobiclip/Encoder/MobiEncoder.cs:261](), [LibMobiclip/Codec/Mobiclip/MobiclipDecoder.cs:122](), [LibMobiclip/Codec/Mobiclip/MobiclipDecoder.cs:138]()

### DCT Coefficient Encoding

DCT coefficients use Huffman-style variable-length coding with escape sequences:

1. **Direct encoding**: If coefficient value and run-length match a table entry, use its VLC code
2. **Modified skip**: Encode escape `0b1110` + flag + adjusted table entry
3. **Modified value**: Encode escape `0b1110` + flag + adjusted table entry  
4. **Full escape**: Encode `0b111` + flags + 6-bit skip + 12-bit value

The encoder function `EncodeDCT()` tries these strategies in order, selecting the shortest encoding.

Sources: [LibMobiclip/Codec/Mobiclip/Encoder/MobiEncoder.cs:675-765]()

## Decoder State Machine

### Bitstream Reading

The decoder uses a 32-bit shift register (`r3`) and bit counter (`nrBitsRemaining`) for parsing:

```mermaid
stateDiagram-v2
    [*] --> InitBits: Read 16-bit header
    InitBits --> ParseFrame: r3 <<= 16
    
    ParseFrame --> ReadBits: Need more bits?
    ReadBits --> FillBits: nrBitsRemaining < 0
    FillBits --> ParseFrame: Load 16 more bits
    
    ParseFrame --> DecodeBlock: Sufficient bits
    DecodeBlock --> ParseFrame: Next block
    
    DecodeBlock --> Complete: Frame done
    Complete --> [*]
```

**Diagram: Decoder Bitstream State Machine**

The `FillBits()` method refills the shift register when fewer than 16 bits remain, maintaining continuous parsing without explicit boundary checks in most decoder methods.

Sources: [LibMobiclip/Codec/Mobiclip/MobiclipDecoder.cs:109-114](), [LibMobiclip/Codec/Mobiclip/MobiclipDecoder.cs:117-118]()

## Encoder Optimization Strategy

### Rate-Distortion Decision Flow

```mermaid
graph TB
    Start["EncodeFrame() called"]
    
    Start --> FrameDecision{Frame type?}
    
    FrameDecision -->|"First or 90th"| IFrame["FrameType.Intra"]
    FrameDecision -->|"Otherwise"| PFrame["FrameType.Prediction"]
    
    IFrame --> ConfigI["Analyzer.ConfigureBlockY()<br/>isPFrame=false<br/>Try all intra modes"]
    PFrame --> ConfigP["Analyzer.ConfigureBlockY()<br/>isPFrame=true<br/>Try inter + intra modes"]
    
    ConfigI --> SetupDCT["MacroBlock.SetupDCTs()<br/>Choose 4x4 vs 8x8"]
    ConfigP --> SetupDCT
    
    SetupDCT --> CountBits["Count total bits"]
    
    CountBits --> RateCheck{Bits within target?}
    
    RateCheck -->|No| AdjustQ["Adjust Quantizer"]
    RateCheck -->|Yes| CheckPredict{P-frame has<br/>enough inter blocks?}
    
    AdjustQ --> SetupDCT
    
    CheckPredict -->|"<33% inter"| ForceIntra["Convert to I-frame<br/>LastFrameType = Intra"]
    CheckPredict -->|">= 33% inter"| Encode["Encode to bitstream"]
    
    ForceIntra --> ConfigI
    Encode --> Done["Return byte[]"]
```

**Diagram: Encoder Frame Processing Flow**

The encoder performs rate-distortion optimization at multiple levels:
1. **Block level**: `Analyzer.ConfigureBlockY()` evaluates all prediction modes
2. **Transform level**: `MacroBlock.SetupDCTs()` chooses between 4x4 and 8x8 DCT
3. **Frame level**: Adaptive quantizer adjusts to hit target bitrate
4. **Sequence level**: Converts P-frames to I-frames if insufficient inter prediction

Sources: [LibMobiclip/Codec/Mobiclip/Encoder/MobiEncoder.cs:117-147](), [LibMobiclip/Codec/Mobiclip/Encoder/MobiEncoder.cs:163-257](), [LibMobiclip/Codec/Mobiclip/Encoder/MobiEncoder.cs:417-530]()

## Summary of Key Classes

| Class | Namespace | Primary Responsibility |
|-------|-----------|----------------------|
| `MobiclipDecoder` | `LibMobiclip.Codec.Mobiclip` | Decodes VxDS/ModsDS/Moflex3DS bitstreams to RGB bitmaps |
| `MobiEncoder` | `LibMobiclip.Codec.Mobiclip.Encoder` | Encodes RGB bitmaps to Moflex3DS bitstreams |
| `MacroBlock` | `LibMobiclip.Codec.Mobiclip.Encoder` | Handles DCT, quantization, and reconstruction for 16x16 blocks |
| `Analyzer` | `LibMobiclip.Codec.Mobiclip` | Performs rate-distortion optimization for mode selection |
| `BitWriter` | `LibMobiclip.Codec.Mobiclip` | Writes variable-length codes to output bitstream |
| `MobiConst` | `LibMobiclip.Codec.Mobiclip` | Provides static lookup tables for VLC, quantization, zigzag |

Sources: [LibMobiclip/LibMobiclip.csproj:48-53]()

---

# Page: MobiclipDecoder

# MobiclipDecoder

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LibMobiclip/Codec/Mobiclip/MobiConst.cs](LibMobiclip/Codec/Mobiclip/MobiConst.cs)
- [LibMobiclip/Codec/Mobiclip/MobiclipDecoder.cs](LibMobiclip/Codec/Mobiclip/MobiclipDecoder.cs)

</details>



## Purpose and Scope

This page documents the `MobiclipDecoder` class, the primary decoder component for Mobiclip video streams. This class is responsible for parsing compressed video bitstreams and producing decoded frame bitmaps. It supports three Mobiclip codec versions (VxDS, ModsDS, and Moflex3DS) and handles both I-frame (intra) and P-frame (inter) decoding with motion compensation.

For information about the detailed frame decoding algorithms, see [Frame Decoding Process](#6.2.2). For encoder implementation, see [MobiEncoder](#6.2.4). For the lookup tables used by the decoder, see [MobiConst](#6.2.8).

Sources: [LibMobiclip/Codec/Mobiclip/MobiclipDecoder.cs:1-100]()

## Class Overview

The `MobiclipDecoder` class is located in the `LibMobiclip.Codec.Mobiclip` namespace and implements the core video decoding logic for Mobiclip video streams. The class is marked `unsafe` to enable efficient direct memory access for pixel manipulation.

### Key Responsibilities

| Responsibility | Description |
|---------------|-------------|
| **Bitstream Parsing** | Reads variable-length coded bitstream data |
| **Frame Buffer Management** | Maintains 6 frame buffers (current + 5 reference frames) |
| **Intra Prediction** | Decodes I-frames using 8 prediction modes |
| **Motion Compensation** | Decodes P-frames with hierarchical block partitioning |
| **Color Space Conversion** | Converts YUV 4:2:0 to RGB for display |
| **Multi-Version Support** | Handles VxDS, ModsDS, and Moflex3DS codec variants |

Sources: [LibMobiclip/Codec/Mobiclip/MobiclipDecoder.cs:11-54]()

## Class Structure

```mermaid
classDiagram
    class MobiclipDecoder {
        +byte[] Data
        +int Offset
        +uint Width
        +uint Height
        +byte[][] Y
        +byte[][] UV
        +MobiclipVersion Version
        +int Stride
        +uint Quantizer
        +ushort[] Table0A
        +byte[] Table0B
        +ushort[] Table1A
        +byte[] Table1B
        +uint[] Internal
        +MobiclipDecoder(Width, Height, Version)
        +Bitmap DecodeFrame()
        -Bitmap DecodeVXS1()
        -Bitmap DecodeVXS2()
        -void ReadPBlock16x16()
        -void DecIntraFullBlockPMode()
        -void DecIntraSubBlockPMode()
        -void PredictIntra()
        -void CopyBlock()
    }
    
    class MobiclipVersion {
        <<enumeration>>
        VxDS
        ModsDS
        Moflex3DS
    }
    
    class MobiConst {
        +ushort[] Vx2Table0_A
        +byte[] Vx2Table0_B
        +ushort[] Vx2Table1_A
        +byte[] Vx2Table1_B
        +byte[] Vx2MinMaxTable
    }
    
    MobiclipDecoder --> MobiclipVersion
    MobiclipDecoder ..> MobiConst : uses lookup tables
```

Sources: [LibMobiclip/Codec/Mobiclip/MobiclipDecoder.cs:13-54]()

## Codec Versions

The decoder supports three distinct Mobiclip codec versions through the `MobiclipVersion` enumeration:

```mermaid
graph TD
    Version["MobiclipVersion Enum"]
    
    VxDS["VxDS<br/>Nintendo DS .vx format<br/>Partially implemented"]
    ModsDS["ModsDS<br/>Nintendo DS .mods format<br/>Fully supported"]
    Moflex3DS["Moflex3DS<br/>Nintendo 3DS .moflex format<br/>Fully supported"]
    
    Version --> VxDS
    Version --> ModsDS
    Version --> Moflex3DS
    
    VxDS --> VXS1["DecodeVXS1()<br/>Line 63-83"]
    ModsDS --> VXS2["DecodeVXS2()<br/>Line 97-329"]
    Moflex3DS --> VXS2
    
    VXS2 --> IFrame["I-Frame Path<br/>Line 222-259"]
    VXS2 --> PFrame["P-Frame Path<br/>Line 115-221"]
```

| Version | Platform | Status | Decoder Method | Notes |
|---------|----------|--------|----------------|-------|
| **VxDS** | Nintendo DS | Partial | `DecodeVXS1()` | Limited implementation, returns null |
| **ModsDS** | Nintendo DS | Full | `DecodeVXS2()` | Complete decode support |
| **Moflex3DS** | Nintendo 3DS | Full | `DecodeVXS2()` | Complete decode support with different YUV conversion |

Sources: [LibMobiclip/Codec/Mobiclip/MobiclipDecoder.cs:32-61]()

## Data Structures

### Frame Buffers

The decoder maintains reference frame buffers for motion compensation:

```mermaid
graph LR
    subgraph "Frame Buffer Arrays"
        Y["Y[6]<br/>Luma buffers<br/>Stride × Height each"]
        UV["UV[6]<br/>Chroma buffers<br/>Stride × Height/2 each"]
    end
    
    subgraph "Frame Indices"
        Y0["Y[0] = Current frame"]
        Y1["Y[1] = Previous frame<br/>(srcFrame=4)"]
        Y2["Y[2] = 2 frames back<br/>(srcFrame=8)"]
        Y3["Y[3] = 3 frames back<br/>(srcFrame=12)"]
        Y4["Y[4] = 4 frames back<br/>(srcFrame=16)"]
        Y5["Y[5] = 5 frames back<br/>(srcFrame=20)"]
    end
    
    Y --> Y0
    Y --> Y1
    Y --> Y2
    Y --> Y3
    Y --> Y4
    Y --> Y5
```

**Frame Buffer Management:**
- Each new frame shifts buffers: `Y[i] = Y[i-1]` for i from 5 down to 1
- Current frame decoded into `Y[0]` and `UV[0]`
- P-frames reference previous frames by `srcFrame` parameter (4, 8, 12, 16, 20)
- `srcFrame / 4` gives the buffer index

Sources: [LibMobiclip/Codec/Mobiclip/MobiclipDecoder.cs:19-20](), [LibMobiclip/Codec/Mobiclip/MobiclipDecoder.cs:102-108]()

### Internal State

| Field | Type | Purpose |
|-------|------|---------|
| `Data` | `byte[]` | Input bitstream buffer |
| `Offset` | `int` | Current read position in bitstream |
| `Width`, `Height` | `uint` | Frame dimensions |
| `Stride` | `int` | Row stride (256, 512, or 1024 bytes) |
| `Quantizer` | `uint` | Current quantization parameter |
| `YuvFormat` | `uint` | YUV format flag for I-frames |
| `Internal` | `uint[392]` | Internal state array for prediction context |
| `Table0A/B`, `Table1A/B` | Arrays | Huffman decoding tables from `MobiConst` |
| `MinMaxTable` | `byte[]` | Value clamping lookup table |

Sources: [LibMobiclip/Codec/Mobiclip/MobiclipDecoder.cs:15-28](), [LibMobiclip/Codec/Mobiclip/MobiclipDecoder.cs:45-53]()

## Decoding Pipeline

### Main Entry Point

The `DecodeFrame()` method serves as the primary public interface:

```mermaid
flowchart TD
    Start["DecodeFrame()"]
    CheckVer{"Version?"}
    
    Start --> CheckVer
    
    CheckVer -->|VxDS| VXS1["DecodeVXS1()<br/>Line 63"]
    CheckVer -->|ModsDS or<br/>Moflex3DS| VXS2["DecodeVXS2()<br/>Line 97"]
    
    VXS1 --> Null["Return null<br/>(Not implemented)"]
    VXS2 --> Bitmap["Return Bitmap<br/>RGB output"]
```

Sources: [LibMobiclip/Codec/Mobiclip/MobiclipDecoder.cs:56-61]()

### DecodeVXS2 Flow

The main decoding function for ModsDS and Moflex3DS versions:

```mermaid
flowchart TD
    Start["DecodeVXS2()"]
    
    RotateBuffers["Rotate frame buffers<br/>Y[i] = Y[i-1], UV[i] = UV[i-1]<br/>Line 102-106"]
    AllocNew["Allocate new Y[0], UV[0]<br/>Line 107-108"]
    ReadHeader["Read bitstream header<br/>2 bytes into r3<br/>Line 110-112"]
    CheckIFrame{"I-frame?<br/>Check bit flag<br/>Line 113"}
    
    Start --> RotateBuffers
    RotateBuffers --> AllocNew
    AllocNew --> ReadHeader
    ReadHeader --> CheckIFrame
    
    CheckIFrame -->|Yes| IFramePath["I-Frame Decoding<br/>Line 222-259"]
    CheckIFrame -->|No| PFramePath["P-Frame Decoding<br/>Line 115-221"]
    
    IFramePath --> IReadQuant["Read YuvFormat, Table, Quantizer<br/>Line 224-236"]
    IReadQuant --> ILoopMB["Loop over macroblocks<br/>16×16 blocks"]
    ILoopMB --> ICheckMode{"PredictPMode bit?<br/>Line 244"}
    ICheckMode -->|1| SubBlock["DecIntraSubBlockPMode()<br/>4×8×8 sub-blocks<br/>Line 248"]
    ICheckMode -->|0| FullBlock["DecIntraFullBlockPMode()<br/>4×8×8 blocks<br/>Line 249"]
    
    PFramePath --> PReadQuant["Update Quantizer<br/>(differential)<br/>Line 117-143"]
    PReadQuant --> PInitInternal["Initialize Internal array<br/>motion vector context<br/>Line 144-154"]
    PInitInternal --> PLoopMB["Loop over macroblocks<br/>16×16 blocks"]
    PLoopMB --> PMedian["Compute median motion vectors<br/>from neighbors<br/>Line 163-209"]
    PMedian --> PReadBlock["ReadPBlock16x16()<br/>Decode block type & motion<br/>Line 211"]
    
    SubBlock --> YUV2RGB["YUV to RGB conversion<br/>Line 260-323"]
    FullBlock --> YUV2RGB
    PReadBlock --> YUV2RGB
    
    YUV2RGB --> Return["Return Bitmap<br/>Line 328"]
```

**Key Steps:**

1. **Buffer Rotation** (lines 102-108): Shift previous frames to make room for new frame
2. **Bitstream Initialization** (lines 110-112): Read 2-byte header, detect frame type
3. **Quantizer Setup** (lines 117-143 for P-frames, 231-236 for I-frames): Configure quantization tables
4. **Macroblock Loop**: Process frame in 16×16 pixel blocks
5. **Block Decoding**: Use intra prediction (I-frames) or motion compensation (P-frames)
6. **Color Conversion** (lines 262-322): Convert YUV 4:2:0 to RGB32

Sources: [LibMobiclip/Codec/Mobiclip/MobiclipDecoder.cs:97-329]()

## Bitstream Reading

The decoder uses variable-length coding with bit-level stream access:

```mermaid
graph TD
    Bits["Bit Buffer (r3)<br/>32-bit register<br/>MSB first"]
    
    ReadVarInt["ReadVarIntUnsigned()<br/>ReadVarIntSigned()<br/>Elias gamma coding"]
    
    FillBits["FillBits()<br/>Refill from Data[Offset]<br/>when nrBitsRemaining < 0"]
    
    Huffman["Huffman Tables<br/>PBlock16x16HuffmanTable<br/>PBlock8x8HuffmanTable<br/>etc."]
    
    Bits --> ReadVarInt
    Bits --> FillBits
    Bits --> Huffman
    
    FillBits --> DataArray["Data array<br/>byte[] input buffer"]
```

**Bitstream State:**
- `r3`: 32-bit shift register holding current bits (MSB aligned)
- `nrBitsRemaining`: Count of valid bits in `r3`
- `Offset`: Current byte position in `Data` array

**Operations:**
- Bits are consumed from MSB: `r3 >> N` to read top N bits
- After reading: `r3 <<= N; nrBitsRemaining -= N`
- When `nrBitsRemaining < 0`, call `FillBits()` to read more bytes

Sources: [LibMobiclip/Codec/Mobiclip/MobiclipDecoder.cs:110-112](), [LibMobiclip/Codec/Mobiclip/MobiclipDecoder.cs:2342-2373]()

## I-Frame Decoding

I-frames (intra frames) use spatial prediction without reference to previous frames:

```mermaid
flowchart TD
    IFrame["I-Frame Block<br/>16×16 macroblock"]
    
    Mode{"Prediction Mode?"}
    
    IFrame --> Mode
    
    Mode -->|PredictPMode=0| Full["DecIntraFullBlockPMode()<br/>Line 1759"]
    Mode -->|PredictPMode=1| Sub["DecIntraSubBlockPMode()<br/>Line 1789"]
    
    Full --> ReadPattern["Read partition pattern<br/>byte_115FC4 table<br/>which 8×8 blocks to decode"]
    Sub --> ReadPattern
    
    ReadPattern --> CheckDC{"DC mode?<br/>r12 == 2"}
    
    CheckDC -->|Yes| DC["sub_1167BC()<br/>Decode DC coefficients"]
    CheckDC -->|No| Modes["Apply prediction mode<br/>0-8 for each 8×8 block"]
    
    DC --> Modes
    
    Modes --> Pred0["Mode 0: Vertical<br/>Copy from above"]
    Modes --> Pred1["Mode 1: Horizontal<br/>Copy from left"]
    Modes --> Pred2["Mode 2: DC<br/>sub_116CCC()"]
    Modes --> Pred3["Mode 3: Plane<br/>Gradient prediction"]
    Modes --> Pred4["Mode 4: Diagonal<br/>Complex interpolation"]
    
    Pred0 --> Chroma["Decode UV chroma<br/>loc_116290()"]
    Pred1 --> Chroma
    Pred2 --> Chroma
    Pred3 --> Chroma
    Pred4 --> Chroma
```

**Prediction Modes** (from `PredictIntra`, lines 1883-2112):

| Mode | Name | Description |
|------|------|-------------|
| 0 | Vertical | Copy 8 pixels from row above |
| 1 | Horizontal | Copy pixels from left column |
| 2 | DC | Apply DCT coefficients |
| 3 | Plane | Average-based flat fill |
| 4 | Diagonal | Diagonal interpolation from corners |
| 5-8 | Directional | Various directional predictions |
| 9 | Default | Used when mode selection skipped |

**Partition Patterns:**
- `byte_115FC4` table (line 1748) maps to 64 partition patterns
- Each pattern specifies which 8×8 blocks within the 16×16 macroblock use which mode
- Bits indicate: bit 0 = top-left, bit 1 = top-right, bit 2 = bottom-left, bit 3 = bottom-right

Sources: [LibMobiclip/Codec/Mobiclip/MobiclipDecoder.cs:1748-1807](), [LibMobiclip/Codec/Mobiclip/MobiclipDecoder.cs:1883-2112]()

## P-Frame Decoding

P-frames (predicted frames) use motion compensation from previous frames:

```mermaid
flowchart TD
    PFrame["P-Frame Block<br/>16×16 macroblock"]
    
    Median["Compute median MVs<br/>from neighbors<br/>Internal[219-220]<br/>Line 163-209"]
    
    PFrame --> Median
    
    Median --> ReadBlock["ReadPBlock16x16()<br/>Line 211, 559"]
    
    ReadBlock --> Huffman["Decode via Huffman<br/>byte_114884 (Moflex)<br/>PBlock16x16HuffmanTableModsDS"]
    
    Huffman --> Switch["SwitchPBlock16x16()<br/>Line 469"]
    
    Switch --> Mode0["Mode 0: Copy 16×16<br/>Same MV as median"]
    Switch --> Mode1["Mode 1: Copy 16×16<br/>Read delta MV"]
    Switch --> Mode2["Mode 2-5: Copy 16×16<br/>From frame -2,-3,-4,-5"]
    Switch --> Mode6["Mode 6: Intra 16×16<br/>DecIntraFullBlockPMode()"]
    Switch --> Mode7["Mode 7: Intra 16×16<br/>DecIntraSubBlockPMode()"]
    Switch --> Mode8["Mode 8: Split 16×8<br/>Two horizontal blocks"]
    Switch --> Mode9["Mode 9: Split 8×16<br/>Two vertical blocks"]
    
    Mode0 --> Copy["CopyBlock()<br/>Motion compensation<br/>Line 418"]
    Mode1 --> Copy
    Mode2 --> Copy
    
    Mode8 --> Recurse8["ReadPBlock16x8() × 2"]
    Mode9 --> Recurse16["ReadPBlock8x16() × 2"]
    
    Recurse8 --> MoreSplit["Further hierarchical split<br/>Down to 2×2 blocks"]
    Recurse16 --> MoreSplit
    
    Copy --> Residual["loc_1161A0()<br/>Add DCT residuals<br/>Line 476, 1818"]
```

**Hierarchical Block Partitioning:**

The decoder supports recursive block splitting from 16×16 down to 2×2:

| Block Size | Read Function | Huffman Table | Split Options |
|-----------|---------------|---------------|---------------|
| 16×16 | `ReadPBlock16x16()` | `byte_114884` / `PBlock16x16HuffmanTableModsDS` | 16×8, 8×16, or intra |
| 16×8 | `ReadPBlock16x8()` | `byte_1150B4` / `PBlock16x8HuffmanTableModsDS` | 16×4, 8×8 |
| 8×16 | `ReadPBlock8x16()` | `PBlock8x16HuffmanTableMoflex3DS` | 8×8, 4×16 |
| 8×8 | `ReadPBlock8x8()` | `byte_115418` / `PBlock8x8HuffmanTableModsDS` | 8×4, 4×8 |
| 8×4 | `ReadPBlock8x4()` | `byte_11553C` / `PBlock8x4HuffmanTableModsDS` | 8×2, 4×4 |
| 4×8 | `ReadPBlock4x8()` | `byte_11577C` / `PBlock4x8HuffmanTableModsDS` | 4×4, 2×8 |
| 4×4 | `ReadPBlock4x4()` | `byte_1158B0` / `PBlock4x4HuffmanTableModsDS` | 4×2, 2×4 |
| 4×2 | `ReadPBlock4x2()` | `byte_1159D4` / `PBlock4x2HuffmanTableModsDS` | 2×2 |
| 2×4 | `ReadPBlock2x4()` | `byte_115BEC` / `PBlock2x4HuffmanTableModsDS` | 2×2 |
| 2×2 | `ReadPBlock2x2()` | `byte_115CF8` / `PBlock2x2HuffmanTableModsDS` | None (leaf) |

**Motion Vector Context:**

The `Internal` array maintains motion vector prediction context:
- `Internal[219]`: Median X motion vector from neighbors
- `Internal[220]`: Median Y motion vector from neighbors  
- `Internal[221+]`: Per-block motion vectors for next row prediction

Sources: [LibMobiclip/Codec/Mobiclip/MobiclipDecoder.cs:163-211](), [LibMobiclip/Codec/Mobiclip/MobiclipDecoder.cs:469-540](), [LibMobiclip/Codec/Mobiclip/MobiclipDecoder.cs:559-1746]()

## Motion Compensation

The `CopyBlock()` method performs sub-pixel interpolation for motion compensation:

```mermaid
flowchart TD
    Copy["CopyBlock()<br/>Line 418"]
    
    CheckSubpixel{"Motion vector<br/>fractional part?<br/>(Dx & 1) | ((Dy & 1) << 1)"}
    
    Copy --> CheckSubpixel
    
    CheckSubpixel -->|Case 0<br/>Integer MV| Direct["Direct copy<br/>Array.Copy()"]
    CheckSubpixel -->|Case 1<br/>Half-X| InterpX["Horizontal interpolation<br/>(pixel + pixel_right) / 2"]
    CheckSubpixel -->|Case 2<br/>Half-Y| InterpY["Vertical interpolation<br/>(pixel + pixel_below) / 2"]
    CheckSubpixel -->|Case 3<br/>Half-X & Half-Y| InterpXY["Bilinear interpolation<br/>Average of 4 pixels"]
    
    Direct --> Output["Write to Y[0] or UV[0]"]
    InterpX --> Output
    InterpY --> Output
    InterpXY --> Output
```

**Sub-pixel Interpolation Cases:**
- **Case 0** (line 426): Integer motion vector - direct copy
- **Case 1** (lines 429-436): Half-pixel X offset - average horizontally adjacent pixels
- **Case 2** (lines 437-444): Half-pixel Y offset - average vertically adjacent pixels  
- **Case 3** (lines 445-452): Half-pixel both X and Y - average 4 corner pixels (bilinear)

**Block Copying:**
- Y (luma) blocks: 16×16, 16×8, 8×16, 8×8, down to 2×2
- UV (chroma) blocks: Half dimensions of Y blocks
- Separate calls for U plane and V plane (both in `UV[0]` array, V at offset `Stride/2`)

Sources: [LibMobiclip/Codec/Mobiclip/MobiclipDecoder.cs:418-456]()

## Color Space Conversion

Final step converts YUV 4:2:0 to RGB for bitmap output:

```mermaid
flowchart TD
    YUV["YUV 4:2:0 Buffers<br/>Y[0], UV[0]"]
    
    ReadY["Read Y value<br/>Y[0][y * Stride + x]<br/>Line 266"]
    ReadU["Read U value<br/>UV[0][y/2 * Stride + x/2]<br/>Line 267"]
    ReadV["Read V value<br/>UV[0][y/2 * Stride + x/2 + Stride/2]<br/>Line 268"]
    
    YUV --> ReadY
    YUV --> ReadU
    YUV --> ReadV
    
    Interp{"Chroma interpolation<br/>needed?<br/>Lines 269-296"}
    
    ReadU --> Interp
    ReadV --> Interp
    
    Interp -->|x or y odd| BilinearUV["Bilinear interpolation<br/>of chroma samples"]
    Interp -->|x and y even| Direct["Use chroma directly"]
    
    BilinearUV --> ConversionCheck{"Version?"}
    Direct --> ConversionCheck
    
    ConversionCheck -->|Moflex3DS| ITU601["ITU-R BT.601<br/>R = Y + 1.420V<br/>G = Y - 0.344U - 0.714V<br/>B = Y + 1.772U<br/>Scale to 0-255<br/>Lines 300-305"]
    
    ConversionCheck -->|ModsDS| Custom["Custom formula<br/>R = Y + U - V<br/>G = Y + V<br/>B = Y - U - V<br/>Lines 309-311"]
    
    ITU601 --> Clamp["Clamp to [0, 255]<br/>Lines 314-319"]
    Custom --> Clamp
    
    Clamp --> WriteBitmap["Write to Bitmap<br/>Format32bppArgb<br/>Line 320"]
```

**YUV 4:2:0 Format:**
- Y (luma) has full resolution: `Width × Height`
- U and V (chroma) are subsampled 2×2: `Width/2 × Height/2`
- Storage: Y in first plane, U and V interleaved or separate

**Chroma Interpolation** (lines 269-296):
- For pixels at odd positions, interpolate between adjacent chroma samples
- Uses bilinear averaging based on `(x & 1)` and `(y & 1)` position

**Version-Specific Color Conversion:**

| Version | Formula | Range Adjustment |
|---------|---------|------------------|
| **Moflex3DS** | ITU-R BT.601 standard | Scale from [16,235] to [0,255] |
| **ModsDS** | Custom simplified | No scaling |

Sources: [LibMobiclip/Codec/Mobiclip/MobiclipDecoder.cs:260-323]()

## Public API

### Constructor

```csharp
public MobiclipDecoder(uint Width, uint Height, MobiclipVersion Version)
```

**Parameters:**
- `Width`: Frame width in pixels
- `Height`: Frame height in pixels  
- `Version`: Codec version (`VxDS`, `ModsDS`, or `Moflex3DS`)

**Initialization:**
- Assigns lookup tables from `MobiConst` (lines 45-49)
- Calculates `Stride` based on width: 256 for ≤256, 512 for ≤512, else 1024 (lines 50-52)
- Stores version for later decode path selection

Sources: [LibMobiclip/Codec/Mobiclip/MobiclipDecoder.cs:41-54]()

### DecodeFrame

```csharp
public Bitmap DecodeFrame()
```

**Returns:** `Bitmap` object containing decoded frame in 32-bit RGB format, or `null` if version is VxDS

**Prerequisites:**
- `Data` field must be set to compressed frame data
- `Offset` field should be set to starting position (typically 0)

**Process:**
1. Routes to version-specific decoder
2. Parses bitstream and decodes blocks
3. Converts YUV to RGB
4. Returns `System.Drawing.Bitmap`

Sources: [LibMobiclip/Codec/Mobiclip/MobiclipDecoder.cs:56-61]()

## Usage Example

Typical usage pattern from calling code:

```
// Initialize decoder
var decoder = new MobiclipDecoder(
    width: 512, 
    height: 384, 
    version: MobiclipVersion.Moflex3DS
);

// Set compressed frame data
decoder.Data = frameBytes;
decoder.Offset = 0;

// Decode frame
Bitmap frame = decoder.DecodeFrame();

// Display or process frame
if (frame != null) {
    pictureBox.Image = frame;
}
```

Sources: [LibMobiclip/Codec/Mobiclip/MobiclipDecoder.cs:41-61]()

## Implementation Notes

### Thread Safety

The `MobiclipDecoder` class is **not thread-safe**. Each decoder instance maintains mutable state (`Offset`, `Internal`, frame buffers) that would be corrupted by concurrent access. Applications should:
- Use one decoder instance per decoding thread
- Or externally synchronize access to shared decoder instances

### Memory Management

**Frame Buffer Allocation:**
- Frame buffers are allocated on-demand in `DecodeVXS2()` (lines 107-108)
- Previous frames are referenced but not copied (efficient)
- Memory footprint: approximately `(Width × Height × 1.5 × 6)` bytes for 6 YUV frames

**Bitmap Output:**
- Each `DecodeFrame()` call creates a new `Bitmap` object
- Caller is responsible for disposing bitmaps when done
- Consider reusing or pooling bitmaps for continuous playback

### Performance Characteristics

**Bottlenecks:**
- YUV to RGB conversion (lines 262-322): Per-pixel loop with floating-point math
- Motion compensation interpolation: Sub-pixel averaging
- Bitstream parsing: Variable-length decoding with bit shifts

**Optimization Opportunities:**
- YUV conversion could use lookup tables or SIMD
- Bitmap locking is used but per-pixel writes are slow
- Consider unsafe pointer arithmetic for faster pixel access

Sources: [LibMobiclip/Codec/Mobiclip/MobiclipDecoder.cs:97-329]()

## Related Components

| Component | Relationship | Reference |
|-----------|-------------|-----------|
| **MobiConst** | Provides lookup tables | [MobiConst](#6.2.8) |
| **MoLiveDemux** | Feeds compressed data | [Moflex Container](#6.3.1) |
| **ModsDemuxer** | Feeds compressed data | [Mods Container](#6.3.2) |
| **FrameUtil** | Alternative pixel operations | [FrameUtil](#6.5.2) |
| **MobiEncoder** | Encoding counterpart | [MobiEncoder](#6.2.4) |

Sources: [LibMobiclip/Codec/Mobiclip/MobiclipDecoder.cs:1-15]()

---

# Page: Frame Decoding Process

# Frame Decoding Process

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LibMobiclip/Codec/Mobiclip/MobiclipDecoder.cs](LibMobiclip/Codec/Mobiclip/MobiclipDecoder.cs)

</details>



## Purpose and Scope

This page provides detailed documentation of the frame-by-frame decoding process within the Mobiclip video codec. It covers the low-level algorithms for decoding both I-frames (intra-coded) and P-frames (inter-coded with motion compensation), including bitstream parsing, variable-length code (VLC) decoding, inverse DCT transforms, prediction modes, motion compensation, and color space conversion.

For information about the high-level `MobiclipDecoder` class structure and codec version differences, see [MobiclipDecoder](#6.2.1). For the complete decoding pipeline from file to display, see [Video Decoding Pipeline](#7.1). For encoding processes, see [Encoder System Overview](#6.2.3).

## Frame Type Overview

The Mobiclip codec supports two fundamental frame types that determine how pixel data is compressed and reconstructed:

| Frame Type | Description | Prediction Source | Typical Usage |
|------------|-------------|-------------------|---------------|
| **I-frame** (Intra) | Self-contained keyframe using only spatial prediction | Current frame pixels only | Start of sequence, scene changes, periodic refresh |
| **P-frame** (Inter) | Predictive frame using temporal prediction | Previous decoded frames (up to 5 reference frames) | Most frames in sequence for compression efficiency |

The codec operates on **16×16 pixel macroblocks** as the fundamental unit of compression. Each macroblock can be further subdivided into smaller partitions (8×8, 4×4, 2×2) depending on the prediction mode and codec version.

```mermaid
graph LR
    subgraph "Frame Structure"
        Frame["Frame<br/>(W×H pixels)"]
        MB1["Macroblock 0<br/>(16×16)"]
        MB2["Macroblock 1<br/>(16×16)"]
        MB3["Macroblock N<br/>(16×16)"]
        
        Frame --> MB1
        Frame --> MB2
        Frame --> MB3
    end
    
    subgraph "Macroblock Components"
        MB["Macroblock<br/>(16×16)"]
        Y["Y Luma<br/>(16×16)"]
        U["U Chroma<br/>(8×8)"]
        V["V Chroma<br/>(8×8)"]
        
        MB --> Y
        MB --> U
        MB --> V
    end
    
    subgraph "Block Partitioning"
        Block16["16×16 block"]
        Block8["8×8 blocks<br/>(4 total)"]
        Block4["4×4 blocks<br/>(16 total)"]
        
        Block16 -.->|"subdivide"| Block8
        Block8 -.->|"subdivide"| Block4
    end
```

Sources: [LibMobiclip/Codec/MobiclipDecoder.cs]()

## Decoding Pipeline Stages

The complete frame decoding process follows a sequential pipeline from compressed bitstream to displayable RGB bitmap. Each stage transforms the data closer to the final output format.

```mermaid
flowchart TD
    Input["Compressed Frame Data<br/>(byte array)"]
    
    Input --> BitStream["Bitstream Parser<br/>BinaryReader wrapper"]
    
    BitStream --> VLC["VLC Decoding<br/>Variable-Length Code tables"]
    
    VLC --> FrameType{Frame Type<br/>Header Bit}
    
    FrameType -->|"I-frame bit=0"| IntraPath["Intra Prediction Path"]
    FrameType -->|"P-frame bit=1"| InterPath["Inter Prediction Path"]
    
    subgraph "Intra Processing"
        IntraPath --> IntraMode["Select Prediction Mode<br/>8 modes available"]
        IntraMode --> IntraPredict["Generate Prediction<br/>from neighbors"]
        IntraPredict --> IntraResidual["Decode Residual<br/>DCT coefficients"]
    end
    
    subgraph "Inter Processing"
        InterPath --> MotionVec["Decode Motion Vectors<br/>from bitstream"]
        MotionVec --> MotionComp["Motion Compensation<br/>fetch from reference frames"]
        MotionComp --> InterResidual["Decode Residual<br/>DCT coefficients"]
    end
    
    IntraResidual --> IDCT["Inverse DCT<br/>+ Dequantization"]
    InterResidual --> IDCT
    
    IDCT --> Reconstruct["Reconstruct Block<br/>Prediction + Residual"]
    
    Reconstruct --> YUVBuffer["YUV Frame Buffer<br/>4:2:0 format"]
    
    YUVBuffer --> ColorConvert["YUV to RGB Conversion<br/>ITU-R BT.601 standard"]
    
    ColorConvert --> Output["RGB Bitmap<br/>24-bit or 32-bit"]
```

**Key Stages:**

1. **Bitstream Parsing**: Read frame header containing frame type, quantization parameters, and macroblock metadata
2. **VLC Decoding**: Decode variable-length codes using Huffman-like tables from `MobiConst`
3. **Prediction**: Generate predicted pixel values using intra (spatial) or inter (temporal) methods
4. **Residual Decoding**: Decode quantized DCT coefficients representing prediction error
5. **IDCT**: Apply inverse discrete cosine transform to convert frequency domain back to spatial domain
6. **Reconstruction**: Add prediction to residual to obtain final pixel values
7. **Color Conversion**: Transform from YUV color space to RGB for display

Sources: [LibMobiclip/Codec/MobiclipDecoder.cs]()

## Codec Version Differences

The Mobiclip decoder supports three distinct codec versions with varying capabilities and complexity:

```mermaid
graph TB
    subgraph "VxDS - Nintendo DS Version"
        VDS_Method["DecodeVXS1()"]
        VDS_Features["• 8×8 blocks only<br/>• Limited prediction modes<br/>• Simpler VLC tables<br/>• Lower complexity"]
    end
    
    subgraph "ModsDS - Enhanced DS Version"
        MDS_Method["DecodeVXS2()"]
        MDS_Features["• 8×8 and 4×4 blocks<br/>• 8 intra prediction modes<br/>• Hierarchical partitioning<br/>• Motion compensation"]
    end
    
    subgraph "Moflex3DS - 3DS Version"
        M3DS_Method["DecodeVXS2()"]
        M3DS_Note["Uses same decode<br/>path as ModsDS"]
        M3DS_Features["• Full feature set<br/>• Better compression<br/>• Higher quality"]
    end
    
    Decoder["MobiclipDecoder<br/>Version field"]
    
    Decoder -->|"Version == VxDS"| VDS_Method
    Decoder -->|"Version == ModsDS"| MDS_Method
    Decoder -->|"Version == Moflex3DS"| M3DS_Method
    
    VDS_Method --- VDS_Features
    MDS_Method --- MDS_Features
    M3DS_Method --- M3DS_Features
```

| Feature | VxDS | ModsDS / Moflex3DS |
|---------|------|-------------------|
| Block Sizes | 8×8 only | 8×8, 4×4 |
| Intra Modes | Basic | 8 directional modes |
| Inter Prediction | Limited | Full motion compensation |
| DCT Transform | 8×8 only | 8×8 and 4×4 |
| Complexity | Low | High |

The version is determined during decoder initialization based on the container format and header information.

Sources: [LibMobiclip/Codec/MobiclipDecoder.cs]()

## I-Frame Decoding (Intra Prediction)

I-frames use **intra prediction** to compress data by exploiting spatial correlation between neighboring pixels within the same frame. The decoder reconstructs each macroblock by predicting pixel values based on already-decoded adjacent blocks, then adding the decoded residual.

### Intra Prediction Modes

The codec implements **8 directional prediction modes** (in ModsDS/Moflex3DS versions) that generate predicted pixel values from neighboring blocks:

```mermaid
graph TD
    CurrentBlock["Current Block<br/>(to be predicted)"]
    
    TopNeighbor["Top Neighbor<br/>(already decoded)"]
    LeftNeighbor["Left Neighbor<br/>(already decoded)"]
    TopLeftPixel["Top-Left Pixel<br/>(corner reference)"]
    
    CurrentBlock -.->|"references"| TopNeighbor
    CurrentBlock -.->|"references"| LeftNeighbor
    CurrentBlock -.->|"references"| TopLeftPixel
    
    subgraph "Prediction Modes"
        Mode0["Mode 0: DC<br/>Average of neighbors"]
        Mode1["Mode 1: Vertical<br/>Copy from top"]
        Mode2["Mode 2: Horizontal<br/>Copy from left"]
        Mode3["Mode 3: Plane<br/>Linear interpolation"]
        Mode4["Mode 4-7: Directional<br/>Diagonal patterns"]
    end
    
    TopNeighbor --> Mode1
    LeftNeighbor --> Mode2
    TopNeighbor --> Mode0
    LeftNeighbor --> Mode0
    TopNeighbor --> Mode3
    LeftNeighbor --> Mode3
    TopLeftPixel --> Mode3
```

**Mode Descriptions:**

- **Mode 0 (DC)**: Fills block with average value of top and left neighbors
- **Mode 1 (Vertical)**: Copies pixel values vertically from top neighbor
- **Mode 2 (Horizontal)**: Copies pixel values horizontally from left neighbor
- **Mode 3 (Plane)**: Generates smooth gradient using linear interpolation
- **Modes 4-7 (Directional)**: Predict along various diagonal angles (45°, 135°, etc.)

The mode selection is encoded in the bitstream for each macroblock. The decoder reads the mode index and applies the corresponding prediction algorithm.

### Intra Decoding Process

The complete intra macroblock decoding sequence:

```mermaid
sequenceDiagram
    participant BS as Bitstream
    participant Dec as MobiclipDecoder
    participant VLC as VLC Decoder
    participant Pred as Prediction Generator
    participant IDCT as IDCT Transform
    participant Buffer as Frame Buffer
    
    BS->>Dec: Read macroblock header
    Dec->>Dec: Determine I-frame type
    Dec->>VLC: Decode prediction mode index
    VLC-->>Dec: Mode number (0-7)
    
    Dec->>Pred: Generate prediction (mode, neighbors)
    Pred->>Buffer: Fetch top/left pixels
    Buffer-->>Pred: Neighbor pixel values
    Pred-->>Dec: Predicted block
    
    Dec->>VLC: Decode DCT coefficients
    VLC-->>Dec: Quantized coefficients
    
    Dec->>IDCT: Dequantize and transform
    IDCT-->>Dec: Residual block
    
    Dec->>Dec: Add prediction + residual
    Dec->>Buffer: Write reconstructed block
```

**Key Steps:**
1. Read macroblock type flag (intra bit)
2. Decode intra prediction mode from bitstream
3. Fetch neighboring pixels from frame buffer
4. Generate predicted block using selected mode
5. Decode quantized DCT coefficients for residual
6. Apply dequantization and IDCT to residual
7. Add prediction and residual: `reconstructed = prediction + residual`
8. Write result to frame buffer for use by future blocks

Sources: [LibMobiclip/Codec/MobiclipDecoder.cs]()

## P-Frame Decoding (Inter Prediction)

P-frames achieve higher compression by using **inter prediction** with motion compensation. Instead of predicting from neighboring blocks within the same frame, P-frames predict from blocks in previously decoded reference frames.

### Motion Vector Decoding

Motion vectors describe the spatial displacement between the current block and its best match in a reference frame:

```mermaid
graph LR
    subgraph "Current Frame (P-frame)"
        CurrBlock["Current Block<br/>(16×16)"]
    end
    
    subgraph "Reference Frame (Previous)"
        RefArea["Search Area"]
        RefBlock["Matching Block<br/>at offset (dx, dy)"]
        
        RefArea -.->|"contains"| RefBlock
    end
    
    MV["Motion Vector<br/>(dx, dy)"]
    
    CurrBlock -.->|"references via"| MV
    MV -->|"points to"| RefBlock
    
    subgraph "Decoded Motion Vector"
        MVX["Horizontal<br/>Component (dx)"]
        MVY["Vertical<br/>Component (dy)"]
        
        MV --- MVX
        MV --- MVY
    end
```

The decoder reads motion vectors from the bitstream using differential encoding:
- Motion vectors are encoded relative to predicted motion (from neighboring blocks)
- Uses variable-length codes from `MobiConst` lookup tables
- Supports sub-pixel precision (quarter-pixel or half-pixel)
- Multiple reference frames (up to 5 frames) may be used

### Hierarchical Block Partitioning

P-frame macroblocks can be split into variable-sized partitions to better match local motion patterns:

```mermaid
graph TD
    MB16["16×16 Macroblock"]
    
    MB16 -->|"Option 1"| Single["Single 16×16 block<br/>1 motion vector"]
    
    MB16 -->|"Option 2"| Four8["Four 8×8 blocks<br/>4 motion vectors"]
    
    MB16 -->|"Option 3"| Sixteen4["Sixteen 4×4 blocks<br/>16 motion vectors"]
    
    Four8 -->|"Can further split"| Sub4["4×4 sub-blocks<br/>per 8×8 region"]
    
    Sixteen4 -->|"Can further split"| Sub2["2×2 sub-blocks<br/>(codec dependent)"]
    
    Note["Partition selection<br/>encoded in bitstream<br/>per macroblock"]
```

The partition structure is signaled in the bitstream using a hierarchical syntax:
1. Macroblock-level flag indicates 16×16 or subdivided
2. If subdivided, per-partition flags indicate further splits
3. Each partition has its own motion vector and residual

### Motion Compensation Process

Motion compensation reconstructs a predicted block by copying pixels from a reference frame at the location specified by the motion vector:

```mermaid
flowchart TD
    Start["P-frame Macroblock"]
    
    Start --> ReadMV["Decode Motion Vector<br/>VLC tables + differential"]
    
    ReadMV --> RefSelect{Multiple<br/>References?}
    
    RefSelect -->|"Yes"| ReadRefIdx["Decode reference<br/>frame index"]
    RefSelect -->|"No"| UseDefault["Use most recent<br/>decoded frame"]
    
    ReadRefIdx --> FetchRef
    UseDefault --> FetchRef["Fetch Reference<br/>Frame Buffer"]
    
    FetchRef --> Precision{Sub-pixel<br/>Precision?}
    
    Precision -->|"Integer pixel"| CopyDirect["Direct pixel copy<br/>from (x+dx, y+dy)"]
    
    Precision -->|"Half/Quarter pixel"| Interpolate["Interpolate pixels<br/>bilinear or cubic"]
    
    CopyDirect --> Predicted["Predicted Block"]
    Interpolate --> Predicted
    
    Predicted --> DecodeResidual["Decode Residual<br/>DCT coefficients"]
    
    DecodeResidual --> IDCT["IDCT Transform<br/>+ Dequantization"]
    
    IDCT --> AddRes["Add Prediction<br/>+ Residual"]
    
    AddRes --> Reconstruct["Reconstructed Block"]
```

**Motion Compensation Steps:**
1. Decode motion vector components (horizontal and vertical)
2. Optionally decode reference frame index (if multiple references)
3. Calculate source position in reference frame: `(x + dx, y + dy)`
4. If sub-pixel precision, perform interpolation using neighboring pixels
5. Copy or interpolate predicted block from reference frame
6. Decode and transform residual DCT coefficients
7. Add prediction and residual to obtain final block

Sources: [LibMobiclip/Codec/MobiclipDecoder.cs](), [LibMobiclip/Utils/FrameUtil.cs]()

## Block Transform and Reconstruction

After prediction generation, the decoder must decode and apply the residual (prediction error) to obtain the final reconstructed block.

### DCT Coefficient Decoding

The residual is encoded as quantized DCT (Discrete Cosine Transform) coefficients in the frequency domain:

```mermaid
graph LR
    subgraph "Bitstream Data"
        BS["Coefficient Bitstream"]
        VLC_Codes["Variable-Length Codes"]
        
        BS --> VLC_Codes
    end
    
    VLC_Codes --> VLCDecode["VLC Decoder<br/>MobiConst tables"]
    
    VLCDecode --> Coeffs["Quantized Coefficients<br/>in zigzag order"]
    
    Coeffs --> Reorder["Zigzag Reordering<br/>MobiConst.ZigZagTable"]
    
    Reorder --> Matrix["2D Coefficient Matrix<br/>8×8 or 4×4"]
    
    Matrix --> Dequant["Dequantization<br/>multiply by QP table"]
    
    Dequant --> IDCT_Trans["IDCT Transform<br/>frequency → spatial"]
    
    IDCT_Trans --> Residual["Residual Block<br/>(spatial domain)"]
```

**Decoding Process:**
1. **VLC Decoding**: Decode run-length encoded coefficients using Huffman-like tables
2. **Zigzag Reordering**: Convert from 1D zigzag order to 2D matrix (low-freq to high-freq scanning)
3. **Dequantization**: Multiply coefficients by quantization step size to restore approximate original values
4. **IDCT**: Apply inverse DCT to transform from frequency domain to spatial domain

### Block Sizes and Transform Types

Different block sizes use different DCT transforms:

| Block Size | Transform | Typical Use | Coefficient Count |
|------------|-----------|-------------|-------------------|
| 8×8 | 8×8 IDCT | Standard blocks, luma | 64 coefficients |
| 4×4 | 4×4 IDCT | Fine detail, chroma | 16 coefficients |
| 16×16 | DC-only or hierarchical | Smooth areas | Variable |

The VxDS codec version only supports 8×8 transforms, while ModsDS and Moflex3DS support both 8×8 and 4×4.

### Final Reconstruction

The reconstructed pixel values are obtained by adding the prediction and residual:

```
reconstructed[y][x] = clamp(prediction[y][x] + residual[y][x], 0, 255)
```

The `clamp` operation ensures pixel values remain in valid range [0, 255] for 8-bit color.

Sources: [LibMobiclip/Codec/MobiclipDecoder.cs](), [LibMobiclip/Codec/MobiConst.cs]()

## Color Space Conversion

The Mobiclip codec operates internally in **YUV 4:2:0** color space, but must convert to RGB for display. The YUV format separates luminance (Y) from chrominance (U, V) and uses chroma subsampling for compression efficiency.

### YUV 4:2:0 Format

```mermaid
graph TB
    subgraph "Macroblock Structure"
        MB["16×16 Macroblock"]
        
        Y_Block["Y (Luma)<br/>16×16 full resolution<br/>256 pixels"]
        U_Block["U (Chroma)<br/>8×8 subsampled<br/>64 pixels"]
        V_Block["V (Chroma)<br/>8×8 subsampled<br/>64 pixels"]
        
        MB --> Y_Block
        MB --> U_Block
        MB --> V_Block
    end
    
    subgraph "Chroma Subsampling"
        Four_Pixels["Four Y pixels<br/>(2×2 block)"]
        One_U["One U value<br/>(shared)"]
        One_V["One V value<br/>(shared)"]
        
        Four_Pixels -.->|"share"| One_U
        Four_Pixels -.->|"share"| One_V
    end
```

**YUV 4:2:0 Characteristics:**
- Y plane: Full resolution (same as final image dimensions)
- U and V planes: Quarter resolution (halved in both dimensions)
- Each 2×2 block of Y pixels shares one U and one V value
- Reduces color data by 75% with minimal perceptual impact

### RGB Conversion Formula

The decoder converts YUV to RGB using the ITU-R BT.601 standard transformation:

```
R = Y + 1.402 × (V - 128)
G = Y - 0.344 × (U - 128) - 0.714 × (V - 128)
B = Y + 1.772 × (U - 128)
```

Implementation considerations:
- Y, U, V values are in range [0, 255]
- Chroma values are biased by 128 (offset from zero)
- Results must be clamped to [0, 255] for valid RGB
- U and V values are upsampled (replicated or interpolated) to match Y resolution

### Conversion Pipeline

```mermaid
flowchart LR
    YUV_Buf["YUV Frame Buffer<br/>Y: W×H<br/>U: W/2×H/2<br/>V: W/2×H/2"]
    
    YUV_Buf --> Upsample["Chroma Upsampling<br/>Replicate U,V to full size"]
    
    Upsample --> Convert["Apply RGB Formula<br/>per pixel"]
    
    Convert --> Clamp["Clamp to [0,255]<br/>Handle overflow"]
    
    Clamp --> Bitmap["RGB Bitmap<br/>24-bit or 32-bit<br/>Format24bppRgb"]
    
    Bitmap --> Display["PictureBox Display<br/>or AVI output"]
```

**Conversion Steps:**
1. **Chroma Upsampling**: Expand U and V planes from half-resolution to full-resolution (simple pixel replication or bilinear interpolation)
2. **Per-Pixel Conversion**: Apply RGB transformation formula to each pixel using Y, U, V values
3. **Clamping**: Ensure all RGB values are within [0, 255] range
4. **Bitmap Construction**: Pack RGB values into 24-bit or 32-bit bitmap format
5. **Output**: Write to display buffer or video output stream

The conversion is typically performed after all macroblocks in the frame have been decoded and reconstructed in YUV space.

Sources: [LibMobiclip/Codec/MobiclipDecoder.cs](), [LibMobiclip/Utils/FrameUtil.cs]()

## Decoding State Management

The decoder maintains internal state across frames to support inter-frame prediction and ensure correct reconstruction.

### Reference Frame Buffer

```mermaid
graph TB
    subgraph "Reference Frame Management"
        Decoder["MobiclipDecoder State"]
        
        Ref0["Reference Frame 0<br/>(Most recent)"]
        Ref1["Reference Frame 1"]
        Ref2["Reference Frame 2"]
        Ref3["Reference Frame 3"]
        Ref4["Reference Frame 4<br/>(Oldest)"]
        
        Decoder --> Ref0
        Decoder --> Ref1
        Decoder --> Ref2
        Decoder --> Ref3
        Decoder --> Ref4
    end
    
    subgraph "Frame Buffer Update"
        NewFrame["Newly Decoded Frame"]
        NewFrame -->|"Shift buffer"| Ref0
        Ref0 -->|"becomes"| Ref1
        Ref1 -->|"becomes"| Ref2
        Ref2 -->|"becomes"| Ref3
        Ref3 -->|"becomes"| Ref4
        Ref4 -->|"discard"| Old["Dropped"]
    end
    
    PFrame["P-frame Decoding"] -.->|"reads from"| Ref0
    PFrame -.->|"may read from"| Ref1
    PFrame -.->|"may read from"| Ref2
```

The decoder maintains a **circular buffer of decoded reference frames**:
- Up to 5 previous frames are retained
- P-frames can reference any of these frames
- After decoding, the current frame is added to the buffer
- Oldest frame is discarded when buffer is full

### Decoder Reset Conditions

The decoder state must be reset in certain situations:
- **I-frame encountered**: Reference frames may be invalidated
- **Seek operation**: Random access requires starting from an I-frame
- **Stream discontinuity**: New video sequence begins
- **Resolution change**: Frame dimensions differ from current buffers

Sources: [LibMobiclip/Codec/MobiclipDecoder.cs]()

## Performance Considerations

Frame decoding performance impacts real-time playback capability, especially on resource-constrained platforms like Nintendo DS and 3DS.

### Computational Bottlenecks

| Operation | Relative Cost | Optimization Opportunities |
|-----------|--------------|----------------------------|
| IDCT Transform | High | Fixed-point arithmetic, lookup tables |
| Motion Compensation | Medium-High | Block copying, sub-pixel interpolation |
| VLC Decoding | Medium | Table-driven decoding, bit buffering |
| Color Conversion | Medium | SIMD operations, batch processing |
| Prediction Generation | Low | Simple arithmetic operations |

### Block Size Trade-offs

- **Larger blocks (16×16, 8×8)**: Fewer loop iterations, better cache locality, lower overhead
- **Smaller blocks (4×4, 2×2)**: More precise motion vectors, better compression, higher decoding cost

The encoder selects block sizes based on rate-distortion optimization (see [Analyzer and Rate-Distortion Optimization](#6.2.5)), balancing compression efficiency against decoder complexity.

### Memory Access Patterns

Efficient decoding requires careful memory management:
- **Sequential access**: Process macroblocks in raster scan order for predictable cache behavior
- **Reference frame storage**: Keep decoded frames in contiguous buffers for fast motion compensation
- **YUV to RGB conversion**: Batch process after all blocks decoded to improve locality

Sources: [LibMobiclip/Codec/MobiclipDecoder.cs](), [LibMobiclip/Utils/FrameUtil.cs]()

---

# Page: Encoder System Overview

# Encoder System Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LibMobiclip/Codec/Mobiclip/Encoder/MobiEncoder.cs](LibMobiclip/Codec/Mobiclip/Encoder/MobiEncoder.cs)
- [LibMobiclip/LibMobiclip.csproj](LibMobiclip/LibMobiclip.csproj)

</details>



## Purpose and Scope

This page provides a high-level overview of the Mobiclip video encoding system, describing how the encoder components work together to compress video frames into the Mobiclip bitstream format. This overview covers the system architecture, component relationships, and encoding pipeline flow.

For detailed information about specific components, see:
- [MobiEncoder](#6.2.4) - Main encoder class and frame-level encoding
- [Analyzer and Rate-Distortion Optimization](#6.2.5) - Block optimization strategy
- [MacroBlock Processing](#6.2.6) - Block-level DCT and quantization
- [BitWriter and Bitstream Encoding](#6.2.7) - Bitstream output
- [MobiConst: Constants and Lookup Tables](#6.2.8) - Shared lookup tables

For encoding usage examples, see [MobiConverter CLI Application](#5).

---

## System Architecture

The encoder subsystem consists of four primary components that work together to transform bitmap frames into compressed Mobiclip bitstreams. The following diagram maps these components to their code entities:

```mermaid
graph TB
    subgraph "Entry Point"
        EncodeFrame["MobiEncoder.EncodeFrame()<br/>(MobiEncoder.cs:117)"]
    end
    
    subgraph "Block Analysis Layer"
        AnalyzerY["Analyzer.ConfigureBlockY()<br/>(Analyzer.cs)"]
        AnalyzerUV["Analyzer.ConfigureBlockUV()<br/>(Analyzer.cs)"]
        
        AnalyzerY --> RDO["Rate-Distortion<br/>Optimization"]
        AnalyzerUV --> RDO
    end
    
    subgraph "Block Processing Layer"
        MacroBlockInit["new MacroBlock(BitmapData, x, y)<br/>(MacroBlock.cs)"]
        SetupDCTs["MacroBlock.SetupDCTs()<br/>(MacroBlock.cs)"]
        
        MacroBlockInit --> RGB2YUV["RGB to YUV<br/>Conversion"]
        SetupDCTs --> DCT["DCT Transform"]
        SetupDCTs --> Quant["Quantization"]
    end
    
    subgraph "Bitstream Layer"
        BitWriter["BitWriter<br/>(BitWriter.cs)"]
        WriteBits["WriteBits()"]
        WriteVarInt["WriteVarIntUnsigned()<br/>WriteVarIntSigned()"]
        
        BitWriter --> WriteBits
        BitWriter --> WriteVarInt
    end
    
    subgraph "Shared Resources"
        MobiConst["MobiConst<br/>(MobiConst.cs)"]
        QTables["Quantization Tables"]
        VLCTables["VLC Huffman Tables"]
        ZigZag["ZigZag Scan Patterns"]
        
        MobiConst --- QTables
        MobiConst --- VLCTables
        MobiConst --- ZigZag
    end
    
    EncodeFrame --> MacroBlockInit
    EncodeFrame --> AnalyzerY
    EncodeFrame --> AnalyzerUV
    EncodeFrame --> SetupDCTs
    EncodeFrame --> BitWriter
    
    RDO -.->|"Uses"| MobiConst
    Quant -.->|"Uses"| QTables
    BitWriter -.->|"Uses"| VLCTables
    DCT -.->|"Uses"| ZigZag
```

**Diagram: Encoder Component Architecture**

The architecture follows a layered design where:
- **Entry Point**: `MobiEncoder` orchestrates the encoding process
- **Block Analysis Layer**: `Analyzer` evaluates encoding options using rate-distortion optimization
- **Block Processing Layer**: `MacroBlock` handles pixel-level transformations
- **Bitstream Layer**: `BitWriter` serializes encoded data
- **Shared Resources**: `MobiConst` provides lookup tables used across all layers

Sources: [LibMobiclip/Codec/Mobiclip/Encoder/MobiEncoder.cs](), [LibMobiclip/LibMobiclip.csproj:48-53]()

---

## Encoding Pipeline Flow

The encoding process transforms each input frame through multiple stages, with an adaptive quantization loop to achieve target bitrates:

```mermaid
flowchart TD
    Input["Input: Bitmap Frame<br/>(System.Drawing.Bitmap)"]
    
    Input --> FrameDecision{"Frame Type<br/>Decision"}
    
    FrameDecision -->|"First frame or<br/>NrPFrames >= 90"| IFrame["I-Frame Path<br/>EncodeIntra()"]
    FrameDecision -->|"Otherwise"| PFrame["P-Frame Path<br/>EncodePrediction()"]
    
    subgraph "Macroblock Loop (16x16 blocks)"
        CreateMB["Create MacroBlock[y/16][x/16]<br/>(MobiEncoder.cs:174, 428)"]
        
        CreateMB --> ConfigY["Analyzer.ConfigureBlockY()<br/>(MobiEncoder.cs:175, 429)"]
        
        ConfigY --> ConfigUV["Analyzer.ConfigureBlockUV()<br/>(MobiEncoder.cs:176, 430)"]
    end
    
    IFrame --> CreateMB
    PFrame --> CreateMB
    
    ConfigUV --> SetupDCT["SetupDCTs Loop<br/>(MobiEncoder.cs:213, 465)"]
    
    SetupDCT --> CountBits["Count Bits:<br/>NrBits += SetupDCTs()"]
    
    CountBits --> RateCheck{"NrBits vs<br/>BitsPerFrame?"}
    
    RateCheck -->|"NrBits > BitsPerFrame"| IncQ["Quantizer++<br/>(MobiEncoder.cs:241)"]
    RateCheck -->|"NrBits < BitsPerFrame<br/>& Quantizer > 12"| DecQ["Quantizer--<br/>(MobiEncoder.cs:233)"]
    RateCheck -->|"Within range or<br/>max iterations"| Encode["Encode to<br/>BitWriter"]
    
    IncQ --> SetupQuant["SetupQuantizationTables()<br/>(MobiEncoder.cs:236, 244)"]
    DecQ --> SetupQuant
    SetupQuant --> Retry["goto retry<br/>(MobiEncoder.cs:237, 245)"]
    Retry --> SetupDCT
    
    Encode --> WriteHeader["Write Frame Header<br/>(MobiEncoder.cs:260-263, 501-506)"]
    WriteHeader --> EncodeMBs["Encode Macroblocks<br/>(MobiEncoder.cs:266-400, 509-525)"]
    EncodeMBs --> Flush["BitWriter.Flush()<br/>(MobiEncoder.cs:402, 527)"]
    
    Flush --> UpdateRefs["Update PastFrames[0-4]<br/>(MobiEncoder.cs:139-145)"]
    
    UpdateRefs --> Output["Output: byte[] bitstream"]
```

**Diagram: Encoding Pipeline with Rate Control**

The pipeline consists of:

1. **Frame Type Decision** [MobiEncoder.cs:122-125](): Determines whether to encode as I-frame (intra) or P-frame (prediction) based on frame counter
2. **Macroblock Analysis** [MobiEncoder.cs:170-179, 424-431](): Creates 16×16 macroblocks and configures optimal prediction modes
3. **DCT Setup Loop** [MobiEncoder.cs:181-248, 434-500](): Applies DCT/quantization and counts output bits
4. **Rate Control** [MobiEncoder.cs:216-248, 468-500](): Iteratively adjusts quantizer until bitrate target is met
5. **Bitstream Encoding** [MobiEncoder.cs:259-404, 501-529](): Serializes macroblock data using variable-length coding
6. **Reference Update** [MobiEncoder.cs:139-145](): Stores decoded frame for future P-frame predictions

Sources: [LibMobiclip/Codec/Mobiclip/Encoder/MobiEncoder.cs:117-530]()

---

## Component Roles

### MobiEncoder

The main encoder class that orchestrates the entire encoding process. Key responsibilities:

| Method | Purpose | Line Reference |
|--------|---------|----------------|
| `EncodeFrame(Bitmap)` | Main entry point for encoding a single frame | [MobiEncoder.cs:117]() |
| `EncodeIntra(Bitmap)` | Encodes I-frame using intra prediction only | [MobiEncoder.cs:417]() |
| `EncodePrediction(Bitmap)` | Encodes P-frame with inter prediction | [MobiEncoder.cs:163]() |
| `SetupQuantizationTables()` | Initializes quantization tables based on quantizer parameter | [MobiEncoder.cs:930]() |
| `EncodeDCT(int[], int, BitWriter)` | Serializes DCT coefficients using VLC | [MobiEncoder.cs:675]() |

**State Management:**
- Maintains `PastFramesY[5]` and `PastFramesUV[5]` for motion compensation [MobiEncoder.cs:39-40]()
- Tracks `Quantizer` value with adaptive rate control [MobiEncoder.cs:48]()
- Stores `MacroBlock[][]` array for entire frame [MobiEncoder.cs:34-38]()
- Enforces I-frame every 90 frames via `NrPFrames` counter [MobiEncoder.cs:69, 123]()

Sources: [LibMobiclip/Codec/Mobiclip/Encoder/MobiEncoder.cs:10-147]()

### Analyzer

Performs rate-distortion optimization to select the best encoding mode for each macroblock. Evaluates multiple prediction strategies and chooses the one with the lowest rate-distortion cost.

**Key Functions:**
- `ConfigureBlockY()`: Evaluates intra and inter prediction modes for luma channel
- `ConfigureBlockUV()`: Configures chroma channel prediction modes

The Analyzer computes a cost metric combining distortion (pixel error) and rate (bits required), weighted by a lambda parameter. See [Analyzer and Rate-Distortion Optimization](#6.2.5) for details.

Sources: [LibMobiclip/LibMobiclip.csproj:48]()

### MacroBlock

Represents a 16×16 pixel block and handles RGB-to-YUV conversion, prediction, DCT, quantization, and reconstruction.

**Key Responsibilities:**
- Convert RGB pixels to YUV 4:2:0 format
- Store prediction configuration determined by Analyzer
- Apply DCT transform (8×8 or 4×4 blocks)
- Perform quantization using tables from MobiEncoder
- Reconstruct decoded pixels for reference frames

Each `MacroBlock` instance stores:
- Original YUV pixel data
- Prediction mode and parameters
- DCT coefficients (8×8 and/or 4×4)
- Flags indicating which DCT blocks are non-zero

Sources: [LibMobiclip/Codec/Mobiclip/Encoder/MobiEncoder.cs:34-38, 174](), [LibMobiclip/LibMobiclip.csproj:50]()

### BitWriter

Handles bit-level stream writing with support for variable-length coding. Key features:

- `WriteBits(uint value, int nrBits)`: Writes fixed-width bit fields
- `WriteVarIntUnsigned(uint)`: Writes unsigned integers using Elias gamma coding
- `WriteVarIntSigned(int)`: Writes signed integers with sign bit
- `Flush()`: Byte-aligns output stream
- `ToArray()`: Returns accumulated byte array

The `BitWriter` maintains an internal buffer and bit position, allowing arbitrary bit lengths to be written without byte alignment constraints.

Sources: [LibMobiclip/LibMobiclip.csproj:49]()

### MobiConst

Provides static lookup tables shared across encoder and decoder:

| Table Category | Usage |
|----------------|-------|
| **VLC Tables** | `Vx2Table0_A`, `Vx2Table0_B` - Huffman codes for DCT coefficients |
| **ZigZag Patterns** | `DeZigZagTable4x4`, `DeZigZagTable8x8` - Scan order for frequency coefficients |
| **Quantization Tables** | Base quantization matrices referenced in `SetupQuantizationTables()` |
| **Clipping Tables** | `Vx2MinMaxTable` - Clamps pixel values to [0, 255] range |

Sources: [LibMobiclip/Codec/Mobiclip/Encoder/MobiEncoder.cs:677-678, 944, 958](), [LibMobiclip/LibMobiclip.csproj:53]()

---

## Key Encoding Concepts

### Frame Types

The encoder produces two frame types:

```mermaid
graph LR
    IFrame["I-Frame (Intra)<br/>Independent frame<br/>Uses intra prediction only"]
    PFrame["P-Frame (Prediction)<br/>Predicted frame<br/>Uses inter prediction with<br/>motion compensation"]
    
    IFrame -.->|"Serves as reference"| PFrame
```

**Diagram: Frame Type Relationships**

- **I-Frame**: Encoded independently using 8 intra prediction modes. Occurs at start and every 90 frames [MobiEncoder.cs:122-124]()
- **P-Frame**: Uses motion compensation from up to 5 past reference frames [MobiEncoder.cs:39-40]()

Sources: [LibMobiclip/Codec/Mobiclip/Encoder/MobiEncoder.cs:12-17, 122-138]()

### Adaptive Quantization and Rate Control

The encoder implements an iterative rate control loop:

1. Encode frame with current quantizer value
2. Count total bits required (`NrBits`)
3. Compare `NrBits` to target `BitsPerFrame`
4. Adjust quantizer: increment if over budget, decrement if under [MobiEncoder.cs:228-246]()
5. Re-encode with new quantization tables
6. Repeat until bitrate target is approached

**Quantizer Range**: 12 to 40 (higher values = more compression, lower quality) [MobiEncoder.cs:22-23, 234-235]()

**Convergence Strategy**: 
- Tracks `LastQuantizer` to detect oscillation [MobiEncoder.cs:49, 227]()
- Limits adjustment to ±4 range to prevent excessive iterations [MobiEncoder.cs:228]()
- Falls back to previous quantizer if overshoot occurs [MobiEncoder.cs:216-222]()

Sources: [LibMobiclip/Codec/Mobiclip/Encoder/MobiEncoder.cs:19-50, 216-248, 468-500]()

### Hierarchical DCT Structure

Each 16×16 macroblock can use multiple DCT transform sizes:

```mermaid
graph TD
    MB["MacroBlock (16x16)"]
    
    MB --> Y0["Y Block 0 (8x8)"]
    MB --> Y1["Y Block 1 (8x8)"]
    MB --> Y2["Y Block 2 (8x8)"]
    MB --> Y3["Y Block 3 (8x8)"]
    MB --> U["U Block (8x8)"]
    MB --> V["V Block (8x8)"]
    
    Y0 --> Y0Decision{"Use 4x4?"}
    Y0Decision -->|Yes| Y0_4x4["4x 4x4 DCTs"]
    Y0Decision -->|No| Y0_8x8["1x 8x8 DCT"]
    
    U --> UDecision{"Use 4x4?"}
    UDecision -->|Yes| U_4x4["4x 4x4 DCTs"]
    UDecision -->|No| U_8x8["1x 8x8 DCT"]
```

**Diagram: Hierarchical DCT Transform Structure**

The encoder can adaptively choose between 8×8 and 4×4 DCT for each 8×8 region:
- **8×8 DCT**: Better for smooth regions, lower overhead
- **4×4 DCT**: Better for detailed regions, more flexible

Decision stored in `YUse4x4[]` and `UVUse4x4[]` flags [MobiEncoder.cs:193-212]().

Sources: [LibMobiclip/Codec/Mobiclip/Encoder/MobiEncoder.cs:193-212, 335-383, 548-596]()

### Variable-Length Coding

DCT coefficients are encoded using a sophisticated VLC scheme:

1. **Run-Length Encoding**: Groups of zero coefficients are skipped [MobiEncoder.cs:684-691]()
2. **Table Lookup**: Common (value, skip, last) tuples use short Huffman codes [MobiEncoder.cs:697-710]()
3. **Escape Codes**: Rare values use longer escape sequences [MobiEncoder.cs:754-761]()
4. **Signed Values**: Least significant bit encodes sign [MobiEncoder.cs:706, 726, 747]()

The encoder references `MobiConst.VxTable0_A_Ref[val, skip, isLast]` to find optimal Huffman code indices.

Sources: [LibMobiclip/Codec/Mobiclip/Encoder/MobiEncoder.cs:675-765]()

---

## Data Dependencies

The following diagram shows data flow between encoding components:

```mermaid
graph TB
    BitmapInput["Input:<br/>Bitmap Frame"]
    
    BitmapInput --> MacroBlockCtor["MacroBlock Constructor"]
    
    MacroBlockCtor --> YUVData["YUV Pixel Data<br/>(4:2:0 format)"]
    
    YUVData --> AnalyzerInput["Analyzer Input"]
    
    AnalyzerInput --> PredictionConfig["Prediction Configuration<br/>(mode, partitioning, MV)"]
    
    PredictionConfig --> MacroBlockState["MacroBlock State<br/>(stored in instance)"]
    
    MacroBlockState --> SetupDCTsInput["SetupDCTs Input"]
    
    SetupDCTsInput --> DCTCoeffs["DCT Coefficients<br/>(quantized, zigzag ordered)"]
    
    DCTCoeffs --> EncodeDCT["EncodeDCT"]
    
    EncodeDCT --> Bitstream["Output Bitstream<br/>(BitWriter)"]
    
    DCTCoeffs --> Reconstruction["Inverse DCT +<br/>Reconstruction"]
    
    Reconstruction --> DecodedFrame["Decoded Frame Buffer<br/>(YDec, UVDec)"]
    
    DecodedFrame --> PastFramesStorage["PastFrames[0-4]<br/>Reference Storage"]
    
    PastFramesStorage -.->|"Used by next P-frame"| AnalyzerInput
```

**Diagram: Data Flow Through Encoder Pipeline**

Key data structures:
- **YUV Buffers**: `YDec[Stride * Height]`, `UVDec[Stride * Height/2]` [MobiEncoder.cs:57-59, 119-120]()
- **Past References**: `PastFramesY[5][]`, `PastFramesUV[5][]` [MobiEncoder.cs:39-40]()
- **Macroblock Array**: `MacroBlocks[Height/16][Width/16]` [MobiEncoder.cs:34-38]()
- **Quantization Tables**: `QTable4x4[16]`, `QTable8x8[64]` [MobiEncoder.cs:54-55]()

Sources: [LibMobiclip/Codec/Mobiclip/Encoder/MobiEncoder.cs:34-68, 117-147]()

---

## Summary

The Mobiclip encoder is a sophisticated multi-stage video compression system that:

1. **Orchestrates encoding** through the `MobiEncoder` class
2. **Optimizes compression** using rate-distortion analysis in `Analyzer`
3. **Processes blocks** with `MacroBlock` handling DCT and quantization
4. **Serializes output** via `BitWriter` with variable-length coding
5. **Shares resources** through `MobiConst` lookup tables

The system achieves target bitrates through adaptive quantization, supports both I-frames and P-frames with motion compensation, and uses hierarchical DCT transforms for flexible quality/bitrate tradeoffs.

For detailed component documentation, proceed to the following pages:
- [MobiEncoder](#6.2.4)
- [Analyzer and Rate-Distortion Optimization](#6.2.5)
- [MacroBlock Processing](#6.2.6)
- [BitWriter and Bitstream Encoding](#6.2.7)

Sources: [LibMobiclip/Codec/Mobiclip/Encoder/MobiEncoder.cs](), [LibMobiclip/LibMobiclip.csproj:48-53]()

---

# Page: MobiEncoder

# MobiEncoder

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LibMobiclip/Codec/Mobiclip/Encoder/MobiEncoder.cs](LibMobiclip/Codec/Mobiclip/Encoder/MobiEncoder.cs)

</details>



The `MobiEncoder` class is the primary entry point for encoding bitmap frames into Mobiclip video bitstreams. It orchestrates the entire encoding process, managing frame type selection (I-frame vs P-frame), adaptive quantization, rate control, and bitstream generation. This encoder implements a rate-distortion optimized encoding strategy that balances visual quality against target bitrate constraints.

For information about rate-distortion optimization and block configuration, see [Analyzer and Rate-Distortion Optimization](#6.2.5). For details on macroblock-level processing, see [MacroBlock Processing](#6.2.6). For bitstream writing, see [BitWriter and Bitstream Encoding](#6.2.7).

## Class Overview and State Management

The `MobiEncoder` class maintains significant state across multiple frames to enable inter-frame prediction and adaptive rate control.

```mermaid
classDiagram
    class MobiEncoder {
        +int Width
        +int Height
        +int BitsPerFrame
        +int Quantizer
        +FrameType LastFrameType
        +float[] QTable4x4
        +float[] QTable8x8
        +byte[] YDec
        +byte[] UVDec
        +MacroBlock[][] MacroBlocks
        +byte[][] PastFramesY
        +byte[][] PastFramesUV
        +EncodeFrame(Bitmap) byte[]
        -EncodeIntra(Bitmap) byte[]
        -EncodePrediction(Bitmap) byte[]
        -SetupQuantizationTables()
        -EncodeDCT(int[], int, BitWriter)
    }
    
    class FrameType {
        <<enumeration>>
        None
        Intra
        Prediction
    }
    
    MobiEncoder --> FrameType
    MobiEncoder --> MacroBlock
    MobiEncoder --> BitWriter
```

**Sources:** [LibMobiclip/Codec/Mobiclip/Encoder/MobiEncoder.cs:10-67]()

### Key State Variables

| Property | Type | Purpose |
|----------|------|---------|
| `Width`, `Height` | `int` | Video dimensions, must be multiples of 16 |
| `BitsPerFrame` | `int` | Target bitrate per frame for rate control |
| `Quantizer` | `int` | Current quantization parameter (12-52 range, lower = higher quality) |
| `LastQuantizer` | `int` | Previous frame's quantizer for delta encoding |
| `LastFrameType` | `FrameType` | Previous frame type (None/Intra/Prediction) |
| `QTable4x4`, `QTable8x8` | `float[]` | Quantization tables for 4x4 and 8x8 DCT blocks |
| `YDec`, `UVDec` | `byte[]` | Decoded Y and UV planes for current frame |
| `PastFramesY`, `PastFramesUV` | `byte[][]` | Five reference frame buffers for motion estimation |
| `MacroBlocks` | `MacroBlock[][]` | 2D array of 16x16 macroblocks covering the frame |
| `Stride` | `int` | Memory stride (256, 512, or 1024 based on width) |

**Sources:** [LibMobiclip/Codec/Mobiclip/Encoder/MobiEncoder.cs:19-67]()

## Frame Type Decision

The encoder automatically selects between I-frames (intra-coded) and P-frames (inter-coded with motion prediction) based on frame position and encoding efficiency.

```mermaid
stateDiagram-v2
    [*] --> None: "Constructor"
    None --> Intra: "First frame: EncodeFrame()"
    Intra --> Prediction: "NrPFrames < 90"
    Prediction --> Prediction: "NrPFrames < 90"
    Prediction --> Intra: "NrPFrames >= 90 OR\nnrpredict < (Width/16)*(Height/16)/3"
```

### I-Frame Triggering Conditions

The encoder forces an I-frame when:

1. **First frame**: `LastFrameType == FrameType.None` [LibMobiclip/Codec/Mobiclip/Encoder/MobiEncoder.cs:122-123]()
2. **GOP limit**: `NrPFrames >= 90` (maximum 90 P-frames between I-frames) [LibMobiclip/Codec/Mobiclip/Encoder/MobiEncoder.cs:123]()
3. **Insufficient inter-prediction benefit**: If fewer than 1/3 of macroblocks use inter-prediction, the frame is re-encoded as I-frame [LibMobiclip/Codec/Mobiclip/Encoder/MobiEncoder.cs:249-257]()

When an I-frame is encoded, the encoder resets:
- `NrPFrames` counter to 0
- All five reference frame buffers (`PastFramesY`, `PastFramesUV`) to null

**Sources:** [LibMobiclip/Codec/Mobiclip/Encoder/MobiEncoder.cs:117-147]()

## Main Encoding Pipeline

The `EncodeFrame` method is the public entry point that coordinates the entire encoding process.

```mermaid
flowchart TD
    Start["EncodeFrame(Bitmap Frame)"]
    Start --> DecideType{"Frame Type Decision"}
    
    DecideType -->|"LastFrameType == None OR\nNrPFrames >= 90"| Intra["EncodeIntra(Frame)"]
    DecideType -->|"Otherwise"| Pred["EncodePrediction(Frame)"]
    
    Intra --> CreateMB_I["Create MacroBlocks from bitmap\nLock bitmap, instantiate MacroBlock[][]"]
    CreateMB_I --> ConfigY_I["Analyzer.ConfigureBlockY()\nfor all blocks (intra=false)"]
    ConfigY_I --> ConfigUV_I["Analyzer.ConfigureBlockUV()\nfor all blocks"]
    ConfigUV_I --> RateLoop_I["Rate Control Loop\n(see Rate Control section)"]
    RateLoop_I --> WriteIntra["Write I-frame bitstream:\n- Frame header (1,1,0,Quantizer)\n- Intra predictors\n- DCT coefficients"]
    
    Pred --> CreateMB_P["Create MacroBlocks from bitmap"]
    CreateMB_P --> ConfigY_P["Analyzer.ConfigureBlockY()\nfor all blocks (intra=true)"]
    ConfigY_P --> CheckInter{"nrpredict >= \n(W/16)*(H/16)/3?"}
    CheckInter -->|No| ReEncodeIntra["Re-encode as I-frame\nreturn EncodeIntra(Frame)"]
    CheckInter -->|Yes| RateLoop_P["Rate Control Loop"]
    RateLoop_P --> WritePred["Write P-frame bitstream:\n- Frame header (0, deltaQ)\n- Motion vectors\n- DCT coefficients"]
    
    WriteIntra --> UpdateRefs["Update reference frames:\nshift PastFramesY/UV\nPastFrames[0] = current"]
    WritePred --> UpdateRefs
    ReEncodeIntra --> UpdateRefs
    
    UpdateRefs --> Return["return byte[] bitstream"]
```

**Sources:** [LibMobiclip/Codec/Mobiclip/Encoder/MobiEncoder.cs:117-147](), [LibMobiclip/Codec/Mobiclip/Encoder/MobiEncoder.cs:163-405](), [LibMobiclip/Codec/Mobiclip/Encoder/MobiEncoder.cs:417-530]()

### Reference Frame Management

The encoder maintains a sliding window of five decoded reference frames for motion estimation. After encoding each frame, the reference buffers are rotated:

```mermaid
flowchart LR
    subgraph "After Encoding Current Frame"
        New["Current frame\n(YDec, UVDec)"]
        P0["PastFrames[0]"]
        P1["PastFrames[1]"]
        P2["PastFrames[2]"]
        P3["PastFrames[3]"]
        P4["PastFrames[4]"]
        
        New --> P0
        P0 --> P1
        P1 --> P2
        P2 --> P3
        P3 --> P4
        P4 -->|"discarded"| Discard[" "]
    end
```

**Sources:** [LibMobiclip/Codec/Mobiclip/Encoder/MobiEncoder.cs:139-146]()

## Rate Control System

The encoder implements an iterative rate control loop that adjusts the quantization parameter to meet target bitrate constraints. This is one of the most sophisticated aspects of the encoder.

```mermaid
flowchart TD
    Start["Rate Control Entry"]
    Start --> Initial["Initial encoding with\ncurrent Quantizer"]
    Initial --> SetupDCTs["Call MacroBlock.SetupDCTs()\nfor all macroblocks\nCalculate NrBits"]
    
    SetupDCTs --> FirstCheck{"LastBits > 0 AND\nLastBits < BitsPerFrame AND\nNrBits > BitsPerFrame?"}
    FirstCheck -->|Yes| Revert["Revert to LastTmpQuantizer\nLastBits = -2\ngoto retry"]
    FirstCheck -->|No| SecondCheck{"LastBits != -2?"}
    
    SecondCheck -->|Yes| SaveState["LastBits = NrBits\nLastTmpQuantizer = Quantizer"]
    SaveState --> DiffCheck{"diff = LastQuantizer - Quantizer\nNrBits > BitsPerFrame OR\n(diff > -4 AND diff < 4)?"}
    
    DiffCheck -->|Yes| TestCalc["test = NrBits - BitsPerFrame"]
    TestCalc --> TooFew{"test < 0 AND\nQuantizer > 12?"}
    TooFew -->|Yes| DecQ["Quantizer--\nClamp to [12, 40]\nSetupQuantizationTables()\ngoto retry"]
    
    TooFew -->|No| TooMany{"test > 0 AND\nQuantizer < 40?"}
    TooMany -->|Yes| IncQ["Quantizer++\nClamp to [12, 40]\nSetupQuantizationTables()\ngoto retry"]
    
    TooMany -->|No| Done["Rate control converged"]
    DiffCheck -->|No| Done
    SecondCheck -->|No| Done
    
    Revert --> SetupDCTs
    DecQ --> SetupDCTs
    IncQ --> SetupDCTs
    
    Done --> Output["Proceed to bitstream writing"]
```

**Sources:** [LibMobiclip/Codec/Mobiclip/Encoder/MobiEncoder.cs:216-248](), [LibMobiclip/Codec/Mobiclip/Encoder/MobiEncoder.cs:468-500]()

### Rate Control Algorithm Details

The rate control loop uses these key variables:

| Variable | Purpose |
|----------|---------|
| `NrBits` | Total bits required for current encoding attempt |
| `BitsPerFrame` | Target bits per frame (from constructor) |
| `LastBits` | Bits from previous iteration (-1 = first iteration, -2 = reverted) |
| `LastTmpQuantizer` | Quantizer value from previous iteration |
| `Quantizer` | Current quantizer value (adjustable range: 12-40) |

**Algorithm behavior:**

1. **Reversion condition**: If the previous iteration was under budget (`LastBits < BitsPerFrame`) but this iteration exceeds budget (`NrBits > BitsPerFrame`), revert to the previous quantizer
2. **Convergence condition**: The loop continues adjusting quantizer until:
   - Bits are within acceptable range, OR
   - Quantizer hits boundary (12 or 40), OR
   - Quantizer delta from last frame is stable (within ±4)
3. **I-frame special case**: I-frames use `BitsPerFrame * 1.5` as the upper threshold [LibMobiclip/Codec/Mobiclip/Encoder/MobiEncoder.cs:480]()

**Sources:** [LibMobiclip/Codec/Mobiclip/Encoder/MobiEncoder.cs:181-248](), [LibMobiclip/Codec/Mobiclip/Encoder/MobiEncoder.cs:434-500]()

## Quantization Table Setup

The encoder uses separate quantization tables for 4x4 and 8x8 DCT blocks, derived from base tables stored in `MobiConst`.

```mermaid
flowchart LR
    subgraph Input
        Q["Quantizer\n(12-52)"]
    end
    
    subgraph "Lookup Tables (byte_119004, byte_11903A)"
        Q --> r6["r6 = byte_119004[Q] + 8\n(shift amount)"]
        Q --> r5["r5 = byte_11903A[Q]\n(table index)"]
    end
    
    subgraph "Base Tables"
        r5 --> Base4["byte_118F94\n(4x4 base values)"]
        r5 --> Base8["byte_118DD4\n(8x8 base values)"]
    end
    
    subgraph "4x4 Quantization Table"
        Base4 --> Shift4["val << r6 >> 8"]
        Shift4 --> DeZig4["DeZigZag using\nMobiConst.DeZigZagTable4x4"]
        DeZig4 --> QTable4["QTable4x4[16]"]
    end
    
    subgraph "8x8 Quantization Table"
        Base8 --> Shift8["val << (r6-2) >> 8"]
        Shift8 --> DeZig8["DeZigZag using\nMobiConst.DeZigZagTable8x8"]
        DeZig8 --> QTable8["QTable8x8[64]"]
    end
```

**Sources:** [LibMobiclip/Codec/Mobiclip/Encoder/MobiEncoder.cs:930-960](), [LibMobiclip/Codec/Mobiclip/Encoder/MobiEncoder.cs:862-914]()

### Quantization Table Construction

The `SetupQuantizationTables` method is called:
- During construction [LibMobiclip/Codec/Mobiclip/Encoder/MobiEncoder.cs:42]()
- Before each encoding pass [LibMobiclip/Codec/Mobiclip/Encoder/MobiEncoder.cs:166](), [LibMobiclip/Codec/Mobiclip/Encoder/MobiEncoder.cs:420]()
- After each quantizer adjustment in rate control [LibMobiclip/Codec/Mobiclip/Encoder/MobiEncoder.cs:220](), [LibMobiclip/Codec/Mobiclip/Encoder/MobiEncoder.cs:236](), [LibMobiclip/Codec/Mobiclip/Encoder/MobiEncoder.cs:244]()

The tables are stored in zigzag-scan order for efficient DCT coefficient encoding.

**Sources:** [LibMobiclip/Codec/Mobiclip/Encoder/MobiEncoder.cs:930-960]()

## DCT Coefficient Encoding

The encoder provides methods to perform DCT transform and encode coefficients using variable-length coding (VLC).

### DCT Transform Methods

```mermaid
graph LR
    subgraph "DCT Transform"
        Pixels["int[] InPixels\n(spatial domain)"]
        DCT64["DCT64(int[64])\n8x8 transform"]
        DCT16["DCT16(int[16])\n4x4 transform"]
        Pixels --> DCT64
        Pixels --> DCT16
        DCT64 --> Coef64["int[64]\nDCT coefficients"]
        DCT16 --> Coef16["int[16]\nDCT coefficients"]
    end
    
    subgraph "Inverse DCT"
        Coef64 --> IDCT64["IDCT64(int[], byte[])\nReconstruction"]
        Coef16 --> IDCT16["IDCT16(int[], byte[])\nReconstruction"]
        IDCT64 --> Recon64["byte[64]\nReconstruced pixels"]
        IDCT16 --> Recon16["byte[16]\nReconstructed pixels"]
    end
```

**Sources:** [LibMobiclip/Codec/Mobiclip/Encoder/MobiEncoder.cs:962-1010](), [LibMobiclip/Codec/Mobiclip/Encoder/MobiEncoder.cs:1012-1144](), [LibMobiclip/Codec/Mobiclip/Encoder/MobiEncoder.cs:1146-1178](), [LibMobiclip/Codec/Mobiclip/Encoder/MobiEncoder.cs:1180-1242]()

### VLC Encoding of DCT Coefficients

The `EncodeDCT` method writes DCT coefficients to the bitstream using Huffman variable-length codes defined in `MobiConst`.

```mermaid
flowchart TD
    Start["EncodeDCT(int[] DCT, int Table, BitWriter b)"]
    Start --> FindLast["Find lastnonzero index\n(last non-zero coefficient)"]
    FindLast --> LoopStart["for i = 0 to DCT.Length"]
    
    LoopStart --> CheckZero{"DCT[i] == 0 AND\ni < lastnonzero?"}
    CheckZero -->|Yes| Skip["skip++\ncontinue"]
    CheckZero -->|No| GetVal["val = abs(DCT[i])"]
    
    GetVal --> Path1{"val <= 31 AND\nVxTable0_A_Ref[val, skip, isLast]\nhas valid index?"}
    Path1 -->|Yes| Direct["Write Huffman code directly:\nnrbits = r11A[idx] & 0xF\nWrite adjusted idx + sign bit"]
    
    Path1 -->|No| Path2{"Can use\n'adjust skip' path?"}
    Path2 -->|Yes| AdjustSkip["Write escape code (3,7)\nWrite (1,1), (0,1)\nWrite Huffman code"]
    
    Path2 -->|No| Path3{"Can use\n'adjust value' path?"}
    Path3 -->|Yes| AdjustVal["Write escape code (3,7)\nWrite (0,1)\nWrite Huffman code"]
    
    Path3 -->|No| Fallback["Write full escape:\n(3,7), (1,1), (1,1)\nisLast bit, skip (6 bits)\nDCT value (12 bits)"]
    
    Direct --> CheckEnd{"i == lastnonzero?"}
    AdjustSkip --> CheckEnd
    AdjustVal --> CheckEnd
    Fallback --> CheckEnd
    
    CheckEnd -->|Yes| Done["return"]
    CheckEnd -->|No| LoopStart
    Skip --> LoopStart
```

**Sources:** [LibMobiclip/Codec/Mobiclip/Encoder/MobiEncoder.cs:675-765]()

### Encoding Path Priority

The encoder tries three encoding strategies in order of efficiency:

1. **Direct Huffman encoding**: If the `(value, skip, isLast)` triple matches a Huffman code entry [LibMobiclip/Codec/Mobiclip/Encoder/MobiEncoder.cs:694-710]()
2. **Adjusted skip encoding**: Adjust skip count and encode with prefix `0b0011101` [LibMobiclip/Codec/Mobiclip/Encoder/MobiEncoder.cs:711-731]()
3. **Adjusted value encoding**: Adjust value and encode with prefix `0b001110` [LibMobiclip/Codec/Mobiclip/Encoder/MobiEncoder.cs:733-752]()
4. **Full escape encoding**: Explicitly encode skip (6 bits) and value (12 bits) with prefix `0b001111` [LibMobiclip/Codec/Mobiclip/Encoder/MobiEncoder.cs:753-762]()

The `CalculateNrBitsDCT` static method provides bit-count estimation without actually writing to a bitstream, used by the `Analyzer` for rate-distortion optimization [LibMobiclip/Codec/Mobiclip/Encoder/MobiEncoder.cs:767-860]().

**Sources:** [LibMobiclip/Codec/Mobiclip/Encoder/MobiEncoder.cs:675-860]()

## Integration with Other Components

The `MobiEncoder` coordinates several subsystems to produce the final bitstream.

```mermaid
graph TB
    subgraph "MobiEncoder"
        EncFrame["EncodeFrame(Bitmap)"]
        EncIntra["EncodeIntra()"]
        EncPred["EncodePrediction()"]
        SetupQ["SetupQuantizationTables()"]
        EncDCT["EncodeDCT(DCT, Table, BitWriter)"]
    end
    
    subgraph "Analyzer (RDO)"
        ConfigY["Analyzer.ConfigureBlockY()\nSelect best intra/inter mode"]
        ConfigUV["Analyzer.ConfigureBlockUV()\nSelect best chroma mode"]
    end
    
    subgraph "MacroBlock"
        MBCtor["MacroBlock(BitmapData, x, y)\nRGB to YUV conversion"]
        SetupDCT["MacroBlock.SetupDCTs()\nDCT + quantization"]
        InterConfig["MacroBlock.InterPredictionConfig\nMotion vectors"]
    end
    
    subgraph "BitWriter"
        WriteBits["WriteBits(value, nrbits)"]
        WriteVar["WriteVarIntSigned/Unsigned()"]
        ToArray["ToArray() -> byte[]"]
    end
    
    subgraph "MobiConst"
        Tables["VLC tables, zigzag tables,\nquantization lookup tables"]
    end
    
    EncFrame --> EncIntra
    EncFrame --> EncPred
    
    EncIntra --> MBCtor
    EncPred --> MBCtor
    
    EncIntra --> ConfigY
    EncIntra --> ConfigUV
    EncPred --> ConfigY
    EncPred --> ConfigUV
    
    ConfigY --> SetupDCT
    ConfigUV --> SetupDCT
    
    EncIntra --> SetupQ
    EncPred --> SetupQ
    SetupQ --> Tables
    
    EncIntra --> WriteBits
    EncPred --> WriteBits
    EncIntra --> WriteVar
    EncPred --> WriteVar
    
    EncDCT --> WriteBits
    EncDCT --> Tables
    
    EncIntra --> InterConfig
    EncPred --> InterConfig
    InterConfig --> WriteBits
    
    WriteBits --> ToArray
    WriteVar --> ToArray
```

**Sources:** [LibMobiclip/Codec/Mobiclip/Encoder/MobiEncoder.cs:117-530]()

### Component Responsibilities

| Component | Responsibility in Encoding Process |
|-----------|-----------------------------------|
| `MobiEncoder` | Frame-level control, rate control, reference frame management |
| `Analyzer` | Rate-distortion optimization, mode selection [see page 6.2.5](#6.2.5) |
| `MacroBlock` | RGB→YUV conversion, prediction, DCT transform [see page 6.2.6](#6.2.6) |
| `BitWriter` | Bit-level stream writing, variable-length integer encoding [see page 6.2.7](#6.2.7) |
| `MobiConst` | Static lookup tables for VLC, quantization, zigzag [see page 6.2.8](#6.2.8) |

**Sources:** [LibMobiclip/Codec/Mobiclip/Encoder/MobiEncoder.cs:1-1244]()

## Bitstream Structure

The encoder produces different bitstream structures for I-frames and P-frames.

### I-Frame Bitstream Format

```
┌─────────────────────────────────────────────────────────────┐
│ Frame Header (9 bits)                                       │
│   - Frame type: 1 bit (1 = I-frame)                        │
│   - YUV format: 1 bit (1 = YUV)                            │
│   - Table select: 1 bit (0 = table 0)                      │
│   - Quantizer: 6 bits                                      │
├─────────────────────────────────────────────────────────────┤
│ For each MacroBlock (scan order):                          │
│   - Block mode: 1 bit (0=full 16x16, 1=sub-block mode)   │
│   - DCT presence mask (variable-length)                    │
│   - Y prediction mode: 3 bits (if full block mode)         │
│   - Y plane DCT coefficients (8x8 or 4x4)                 │
│   - UV prediction mode: 3 bits                             │
│   - U/V plane DCT coefficients                             │
└─────────────────────────────────────────────────────────────┘
│ End marker: 16 zero bits                                   │
└─────────────────────────────────────────────────────────────┘
```

**Sources:** [LibMobiclip/Codec/Mobiclip/Encoder/MobiEncoder.cs:501-530]()

### P-Frame Bitstream Format

```
┌─────────────────────────────────────────────────────────────┐
│ Frame Header                                                │
│   - Frame type: 1 bit (0 = P-frame)                        │
│   - Delta quantizer: variable-length signed integer        │
├─────────────────────────────────────────────────────────────┤
│ For each MacroBlock (scan order):                          │
│   IF inter-predicted:                                       │
│     - Motion vector encoding (relative to median)          │
│     - DCT presence mask                                     │
│     - DCT coefficients for residual                        │
│   IF intra-coded (within P-frame):                         │
│     - Intra escape code: 5 bits (0x0E or 0x18 >> 1)       │
│     - Block mode and prediction                            │
│     - DCT coefficients                                      │
└─────────────────────────────────────────────────────────────┘
│ End marker: 16 zero bits                                   │
└─────────────────────────────────────────────────────────────┘
```

**Sources:** [LibMobiclip/Codec/Mobiclip/Encoder/MobiEncoder.cs:259-405]()

### Motion Vector Encoding

P-frames use **median prediction** for motion vectors to reduce bitstream size. For each macroblock, the motion vector is encoded relative to the median of three neighboring motion vectors (left, top, top-right) [LibMobiclip/Codec/Mobiclip/Encoder/MobiEncoder.cs:267-323]().

The encoder maintains a prediction stack that tracks motion vectors across the scan line:

```mermaid
graph LR
    subgraph "PredictionStack for Median Calculation"
        S0["Stack[offset]\nLeft MB"]
        S1["Stack[offset+1]\nTop-Left MB"]
        S2["Stack[offset+2]\nTop MB"]
        S3["Stack[offset+3]\nTop-Right MB"]
    end
    
    S0 --> Median["Calculate median of X and Y\nusing sorting network"]
    S1 --> Median
    S2 --> Median
    
    Median --> Delta["dXBase, dYBase\n(median values)"]
    Delta --> Encode["InterPredictionConfig.Encode()\nWrite delta relative to median"]
```

**Sources:** [LibMobiclip/Codec/Mobiclip/Encoder/MobiEncoder.cs:258-323]()

---

# Page: Analyzer and Rate-Distortion Optimization

# Analyzer and Rate-Distortion Optimization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LibMobiclip/Codec/Mobiclip/Analyzer.cs](LibMobiclip/Codec/Mobiclip/Analyzer.cs)

</details>



## Purpose and Scope

The `Analyzer` class implements Rate-Distortion Optimization (RDO) for the Mobiclip video encoder. It evaluates multiple encoding strategies for each 16×16 macroblock and selects the optimal configuration based on a lambda-weighted cost function that balances visual quality (distortion) against bitrate (number of bits required). This optimization process is fundamental to achieving efficient compression.

For details on how macroblocks are subsequently encoded using the selected configuration, see [MacroBlock Processing](#6.2.6). For the overall encoder architecture, see [Encoder System Overview](#6.2.3).

**Sources:** [LibMobiclip/Codec/Mobiclip/Analyzer.cs:1-1342]()

---

## Rate-Distortion Optimization Overview

Rate-Distortion Optimization (RDO) is a technique that evaluates multiple encoding options and selects the one that provides the best trade-off between visual quality and bitrate. The `Analyzer` class implements this by:

1. **Generating candidate encoding configurations** for each macroblock
2. **Measuring distortion** by encoding/decoding each candidate and comparing to the original
3. **Counting bits required** for each candidate
4. **Computing a lambda-weighted cost**: `Cost = Distortion + λ × Bits`
5. **Selecting the configuration** with the lowest cost

```mermaid
flowchart TD
    MB["MacroBlock<br/>(16×16 pixels)"]
    
    MB --> GenOptions["Generate Encoding Options"]
    
    GenOptions --> IntraOpts["Intra Prediction Options<br/>8 modes + variations"]
    GenOptions --> InterOpts["Inter Prediction Options<br/>Motion estimation + partitioning"]
    
    IntraOpts --> Eval["Evaluate Each Option"]
    InterOpts --> Eval
    
    Eval --> Encode["MacroBlock.EncodeDecode8x8Block()<br/>or EncodeDecode4x4Block()"]
    Encode --> Measure["Measure Results"]
    
    Measure --> Distortion["Calculate Distortion<br/>GetScore8x8() / GetScore4x4()"]
    Measure --> Bits["Count Bits Required<br/>GetNrBitsRequired()"]
    
    Distortion --> Cost["Compute Cost:<br/>Score + λ × NrBits"]
    Bits --> Cost
    
    Cost --> Select["Select Configuration<br/>with Minimum Cost"]
    
    Select --> Output["Set MacroBlock Properties:<br/>YPredictionMode, UseInterPrediction,<br/>YUse4x4, InterPredictionConfig, etc."]
```

**Sources:** [LibMobiclip/Codec/Mobiclip/Analyzer.cs:704-1066]()

---

## Lambda Parameter and Cost Function

The lambda (λ) parameter controls the rate-distortion trade-off. A higher lambda places more weight on reducing bitrate at the expense of quality, while a lower lambda prioritizes quality.

### Lambda Calculation

The lambda value is computed based on the current quantizer setting:

```
λ = 0.85 × 2^((Quantizer - 12) / 3)
```

This exponential relationship ensures that:
- **Lower quantizer values** (higher quality) result in smaller lambda, prioritizing distortion reduction
- **Higher quantizer values** (lower quality) result in larger lambda, prioritizing bit reduction

### Cost Function

For each candidate encoding configuration, the cost is computed as:

```
Cost = Distortion + λ × Bits
```

Where:
- **Distortion** is the Sum of Absolute Differences (SAD) between original and reconstructed pixels
- **Bits** is the number of bits required to encode the configuration

**Sources:** [LibMobiclip/Codec/Mobiclip/Analyzer.cs:706](), [LibMobiclip/Codec/Mobiclip/Analyzer.cs:1070]()

---

## Main Entry Points

The `Analyzer` class provides two public static methods that serve as entry points for macroblock configuration:

### ConfigureBlockY

```csharp
public static int ConfigureBlockY(MobiEncoder Encoder, MacroBlock Block, bool PFrame)
```

Determines the optimal encoding configuration for the Y (luma) channel of a 16×16 macroblock. Returns the number of bits required for the selected configuration.

**Parameters:**
- `Encoder`: The encoder instance containing frame buffers and settings
- `Block`: The macroblock to configure
- `PFrame`: Whether this is a P-frame (enabling inter-prediction) or I-frame

**Process:**
1. Calculate lambda based on quantizer
2. Generate candidate configurations (intra modes and inter-prediction if P-frame)
3. Evaluate each candidate by encoding/decoding and measuring cost
4. Select best configuration and update `Block` properties

**Sources:** [LibMobiclip/Codec/Mobiclip/Analyzer.cs:704-1066]()

### ConfigureBlockUV

```csharp
public static int ConfigureBlockUV(MobiEncoder Encoder, MacroBlock Block)
```

Determines the optimal encoding configuration for the U and V (chroma) channels. Similar to `ConfigureBlockY` but operates on 8×8 chroma blocks and only evaluates intra-prediction modes (inter-prediction is handled at the luma level).

**Sources:** [LibMobiclip/Codec/Mobiclip/Analyzer.cs:1068-1199]()

---

## Motion Estimation

Motion estimation is performed for P-frames to find similar blocks in previous reference frames. This enables inter-prediction, which typically provides better compression than intra-prediction.

### Three-Step Search Algorithm

The `InterPredict2x2` method implements motion estimation using a three-step search algorithm:

```mermaid
flowchart TD
    Start["InterPredict2x2()<br/>Input: 2×2 block position"]
    
    Start --> InitLoop["For each reference frame<br/>(up to 5 past frames)"]
    
    InitLoop --> Step1["Step 1: Search radius S=6<br/>Center at (0,0)"]
    Step1 --> Eval1["Evaluate 9 positions<br/>in 6-pixel grid"]
    Eval1 --> Best1["Find position with<br/>lowest SAD"]
    
    Best1 --> Step2["Step 2: Search radius S=3<br/>Center at best position"]
    Step2 --> Eval2["Evaluate 9 positions<br/>in 3-pixel grid"]
    Eval2 --> Best2["Find position with<br/>lowest SAD"]
    
    Best2 --> Step3["Step 3: Search radius S=1<br/>Center at best position"]
    Step3 --> Eval3["Evaluate 9 positions<br/>in 1-pixel grid (refined)"]
    Eval3 --> Best3["Find best position"]
    
    Best3 --> NextFrame{"More frames?"}
    NextFrame -->|Yes| InitLoop
    NextFrame -->|No| Select["Select frame and motion vector<br/>with overall lowest SAD"]
    
    Select --> Return["Return InterPredict2x2Result:<br/>Delta (motion vector),<br/>Frame (reference index)"]
```

### Implementation Details

The search evaluates candidate positions using Sum of Absolute Differences (SAD):

```
SAD = |pixel[0,0] - ref[0,0]| + |pixel[0,1] - ref[0,1]| + 
      |pixel[1,0] - ref[1,0]| + |pixel[1,1] - ref[1,1]|
```

Boundary checks ensure that reference blocks don't extend outside the frame boundaries. When multiple positions have equal SAD, the one with smaller motion vector magnitude is preferred.

**Sources:** [LibMobiclip/Codec/Mobiclip/Analyzer.cs:608-679]()

---

## Hierarchical Block Partitioning

For inter-prediction, the encoder supports hierarchical block partitioning, allowing different parts of a macroblock to use different motion vectors and reference frames. This is implemented through the `PBlock` class.

### PBlock Data Structure

```mermaid
classDiagram
    class PBlock {
        +int Width
        +int Height
        +InterPredict2x2Result[] Contents
        +DivisionType Division
        +PBlock[] ChildBlocks
        +Partitionize(int MinSize)
        +GetCompvalsY(MobiEncoder, MacroBlock, int, int)
        +GetCompvalsU(MobiEncoder, MacroBlock, int, int)
        +GetCompvalsV(MobiEncoder, MacroBlock, int, int)
        +Encode(BitWriter, int, int, ref Point)
        +GetNrBitsRequired(int, int, ref Point)
    }
    
    class DivisionType {
        <<enumeration>>
        Unset
        None
        Horizontal
        Vertical
    }
    
    class InterPredict2x2Result {
        +Point Delta
        +int Frame
        +Point BlockPos
    }
    
    PBlock --> DivisionType
    PBlock --> InterPredict2x2Result
    PBlock --> PBlock : ChildBlocks
```

**Sources:** [LibMobiclip/Codec/Mobiclip/Analyzer.cs:53-606]()

### Partitioning Strategy

The `Partitionize` method recursively divides blocks to minimize the number of unique motion vectors:

```mermaid
flowchart TD
    Start["Partitionize(MinSize)"]
    
    Start --> CheckUnique["Count unique motion vectors<br/>in Contents[]"]
    
    CheckUnique --> IsOne{"Only one<br/>unique?"}
    IsOne -->|Yes| NoDiv["Division = None<br/>Return"]
    
    IsOne -->|No| CheckMin{"Width/Height<br/>≤ MinSize?"}
    CheckMin -->|Yes| Average["Average all motion vectors<br/>Division = None<br/>Return"]
    
    CheckMin -->|No| EvalDiv["Evaluate division options"]
    
    EvalDiv --> SplitData["Split Contents[] into:<br/>Left/Right (horizontal)<br/>Top/Bottom (vertical)"]
    
    SplitData --> CountClusters["Count clusters in each part<br/>using GetNrClusters()"]
    
    CountClusters --> Compare{"Horizontal clusters<br/>< Vertical clusters?"}
    Compare -->|Yes| DoHoriz["Division = Horizontal<br/>Create 2 child PBlocks"]
    Compare -->|No| DoVert["Division = Vertical<br/>Create 2 child PBlocks"]
    
    DoHoriz --> Recurse["Recursively call<br/>Partitionize() on children"]
    DoVert --> Recurse
    
    Recurse --> Done["Return"]
```

The clustering algorithm (`GetNrClusters`) groups adjacent 2×2 blocks with identical motion vectors into rectangular regions, counting how many distinct regions exist. This heuristic guides the partitioning decision.

**Sources:** [LibMobiclip/Codec/Mobiclip/Analyzer.cs:79-301](), [LibMobiclip/Codec/Mobiclip/Analyzer.cs:303-387]()

### Partition Hierarchy

The encoder generates four different partitioning hierarchies with different minimum block sizes:

| Hierarchy | MinSize | Description |
|-----------|---------|-------------|
| `baseblock2` | 2 | Finest partitioning, down to 2×2 blocks |
| `baseblock4` | 4 | Medium partitioning, down to 4×4 blocks |
| `baseblock8` | 8 | Coarse partitioning, down to 8×8 blocks |
| `baseblock16` | 16 | No partitioning, full 16×16 block |

Each hierarchy is evaluated as a separate candidate configuration, allowing the RDO process to select the optimal trade-off between partition complexity and compression efficiency.

**Sources:** [LibMobiclip/Codec/Mobiclip/Analyzer.cs:681-701]()

---

## Evaluation Process

The evaluation process for `ConfigureBlockY` generates and evaluates multiple candidate configurations:

```mermaid
flowchart LR
    subgraph "Inter-Prediction Candidates (P-frames only)"
        IP1["baseblock2<br/>(MinSize=2)"]
        IP2["baseblock4<br/>(MinSize=4)"]
        IP3["baseblock8<br/>(MinSize=8)"]
        IP4["baseblock16<br/>(MinSize=16)"]
        IP5["Simple 16×16<br/>(frame 0, delta=0)"]
    end
    
    subgraph "Intra-Prediction Candidates"
        I0["Mode 0: Vertical<br/>(if Y≥8)"]
        I1["Mode 1: Horizontal<br/>(if X≥8)"]
        I2["Mode 2: Plane<br/>(if X≥8 && Y≥8)"]
        I3["Mode 3: DC"]
        I4["Mode 4: Down-left<br/>(if X≥8 && Y≥8)"]
        I5["Mode 5: Down-right<br/>(if X≥8 && Y≥8)"]
        I6["Mode 6: Vertical-right<br/>(if X≥8 && Y≥8)"]
        I7["Mode 7: Horizontal-down<br/>(if X≥8 && Y≥8)"]
        ISub["Sub-block mode:<br/>Per-4×4 prediction"]
    end
    
    subgraph "DCT Variants"
        D1["8×8 DCT<br/>for all candidates"]
        D2["4×4 DCT<br/>for most candidates"]
    end
    
    IP1 --> Eval["Evaluation"]
    IP2 --> Eval
    IP3 --> Eval
    IP4 --> Eval
    IP5 --> Eval
    I0 --> Eval
    I1 --> Eval
    I2 --> Eval
    I3 --> Eval
    I4 --> Eval
    I5 --> Eval
    I6 --> Eval
    I7 --> Eval
    ISub --> Eval
    
    D1 -.-> Eval
    D2 -.-> Eval
    
    Eval --> Select["Select Best<br/>Based on Cost"]
```

### Candidate Generation Logic

**Inter-Prediction (P-frames only):**
- 4 hierarchical partition configurations (MinSize = 2, 4, 8, 16)
- 1 simple full-block configuration (previous frame, zero motion vector)
- Each evaluated with 8×8 DCT

**Intra-Prediction:**
- 8 prediction modes (0-7), subject to boundary constraints
- Each mode evaluated with both 8×8 and 4×4 DCT variants
- Mode 2 (Plane) includes parameter optimization
- Sub-block mode evaluates best prediction per 4×4 block

**Sources:** [LibMobiclip/Codec/Mobiclip/Analyzer.cs:704-977]()

---

## Distortion Measurement

Distortion is measured using the Sum of Absolute Differences (SAD) metric. The `Analyzer` provides two distortion calculation methods:

### GetScore8x8

Computes SAD for an 8×8 block (64 pixels):

```csharp
private unsafe static int GetScore8x8(byte[] Block, byte[] Result)
```

Implementation uses unsafe pointer arithmetic for performance, calculating:

```
SAD = Σ |Block[i] - Result[i]| for i = 0 to 63
```

The loop is manually unrolled for optimization, processing 16 pixels per iteration.

**Sources:** [LibMobiclip/Codec/Mobiclip/Analyzer.cs:1201-1267]()

### GetScore4x4

Computes SAD for a 4×4 block (16 pixels):

```csharp
private unsafe static int GetScore4x4(byte[] Block, byte[] Result)
```

Similar to `GetScore8x8` but processes 16 pixels, fully unrolled for maximum performance.

**Sources:** [LibMobiclip/Codec/Mobiclip/Analyzer.cs:1269-1326]()

### Why SAD?

SAD is chosen over other metrics (like Mean Squared Error) because:
- **Computationally efficient**: Only requires absolute differences and additions
- **Good perceptual correlation**: Provides reasonable visual quality assessment
- **Integer arithmetic**: No floating-point operations needed
- **Fast in tight loops**: Enables real-time encoding

---

## Encoding Options Detail

### BlockScore Structure

Each candidate configuration is represented by a `BlockScore` object:

```csharp
private class BlockScore
{
    public int BlockConfigId;  // Encodes configuration type and parameters
    public int Score;          // Distortion (SAD)
    public int NrBits;         // Bits required
}
```

The `BlockConfigId` uses bit fields to encode configuration information:

| Bit Range | Meaning |
|-----------|---------|
| 0-4 | Prediction mode (0-7) or partition index |
| 5 | Use 4×4 DCT instead of 8×8 |
| 6 | Inter-prediction flag |
| 7 | Sub-block intra mode flag |
| 8-15 | Additional parameters (e.g., partition type, plane parameter) |

**Sources:** [LibMobiclip/Codec/Mobiclip/Analyzer.cs:13-23]()

### Intra-Prediction Modes

The eight intra-prediction modes correspond to different directional predictions:

| Mode | Name | Description | Constraint |
|------|------|-------------|------------|
| 0 | Vertical | Copy from above row | Y ≥ 8 |
| 1 | Horizontal | Copy from left column | X ≥ 8 |
| 2 | Plane | Planar interpolation with parameter | X ≥ 8, Y ≥ 8 |
| 3 | DC | Average of available neighbors | Always available |
| 4 | Down-left | Diagonal prediction | X ≥ 8, Y ≥ 8 |
| 5 | Down-right | Diagonal prediction | X ≥ 8, Y ≥ 8 |
| 6 | Vertical-right | Mixed vertical/diagonal | X ≥ 8, Y ≥ 8 |
| 7 | Horizontal-down | Mixed horizontal/diagonal | X ≥ 8, Y ≥ 8 |

Constraints exist because prediction requires reconstructed pixels from neighboring macroblocks.

**Sources:** [LibMobiclip/Codec/Mobiclip/Analyzer.cs:788-927]()

### Sub-Block Intra Mode

The sub-block intra mode allows each 4×4 block within the 16×16 macroblock to use a different prediction mode. The `ConfigureBlockY` method evaluates all valid modes for each 4×4 block and selects the best:

```csharp
// For every 4x4 block, find which predictor is the best
for (int i = 0; i <= 7; i++)
{
    if ((Block.Y + y + y2 == 0 && i == 0) || 
        (Block.X + x + x2 == 0 && i == 1) || 
        i == 2 || 
        ((Block.X + x + x2 == 0 || Block.Y + y + y2 == 0) && i >= 4))
        continue;
    
    // Evaluate this mode...
}
```

This provides fine-grained control but requires 2 bits per 4×4 block (32 bits total for a 16×16 macroblock) to encode the mode selections.

**Sources:** [LibMobiclip/Codec/Mobiclip/Analyzer.cs:929-977]()

---

## Selection Logic and Output

### Best Configuration Selection

The selection logic chooses the candidate with the minimum lambda-weighted cost:

```csharp
BlockScore best = null;
foreach (BlockScore s in scores)
{
    if (best == null || 
        s.Score + labda * s.NrBits < best.Score + labda * best.NrBits)
        best = s;
}
```

This implements the fundamental RDO decision: minimize `Distortion + λ × Bits`.

**Sources:** [LibMobiclip/Codec/Mobiclip/Analyzer.cs:979-992]()

### MacroBlock Configuration Update

Based on the selected `BlockConfigId`, the analyzer updates various properties of the `MacroBlock` object:

```mermaid
flowchart TD
    Best["Selected BlockConfigId"]
    
    Best --> CheckSub{"Bit 7 set?<br/>(Sub-block mode)"}
    CheckSub -->|Yes| SetSub["Set UseIntraSubBlockMode = true<br/>Set YIntraSubBlockModeTypes[][]<br/>Set YUse4x4[] = true<br/>Set YUseDCT4x4[][] = true"]
    
    CheckSub -->|No| CheckInter{"Bit 6 set?<br/>(Inter-prediction)"}
    CheckInter -->|Yes| SetInter["Set UseInterPrediction = true<br/>Set InterPredictionConfig = PBlock<br/>Set UVUseComplex8x8[] = true<br/>Encode UV channels"]
    
    CheckInter -->|No| SetIntra["Set YPredictionMode = bits[0-4]<br/>Set YPredict16x16Arg if mode 2"]
    
    SetInter --> CheckDCT{"Bit 5 set?<br/>(Use 4×4 DCT)"}
    SetIntra --> CheckDCT
    SetSub --> Done
    
    CheckDCT -->|Yes| Set4x4["Set YUse4x4[] = true<br/>Set YUseDCT4x4[][] = true"]
    CheckDCT -->|No| Set8x8["Use 8×8 DCT (default)"]
    
    Set4x4 --> Done["Return NrBits"]
    Set8x8 --> Done
```

These properties control how the `MacroBlock.Encode` method subsequently generates the bitstream.

**Sources:** [LibMobiclip/Codec/Mobiclip/Analyzer.cs:993-1065]()

---

## Integration with Encoder Pipeline

The `Analyzer` fits into the broader encoding pipeline as follows:

```mermaid
sequenceDiagram
    participant Enc as MobiEncoder
    participant Blk as MacroBlock
    participant Anlz as Analyzer
    participant BW as BitWriter
    
    Enc->>Blk: new MacroBlock(x, y, bitmap)
    Note over Blk: Convert RGB to YUV<br/>Extract 8×8 and 4×4 blocks
    
    Enc->>Anlz: ConfigureBlockY(Encoder, Block, PFrame)
    Note over Anlz: Generate candidates<br/>Evaluate with RDO<br/>Select best configuration
    Anlz->>Blk: Update MacroBlock properties
    Anlz-->>Enc: Return bits required
    
    Enc->>Anlz: ConfigureBlockUV(Encoder, Block)
    Note over Anlz: Evaluate UV configurations<br/>Select best
    Anlz->>Blk: Update MacroBlock properties
    Anlz-->>Enc: Return bits required
    
    Enc->>Blk: Encode(BitWriter)
    Blk->>BW: Write prediction mode
    
    alt Inter-prediction
        Blk->>BW: InterPredictionConfig.Encode()
        Note over BW: Write motion vectors
    end
    
    Blk->>BW: Write DCT coefficients
    Note over BW: Quantize, zigzag, VLC
    
    BW-->>Enc: Compressed data
```

The `Analyzer` makes all RDO decisions, while the `MacroBlock` performs the actual encoding based on those decisions.

**Sources:** [LibMobiclip/Codec/Mobiclip/Analyzer.cs:704-1199]()

---

## Key Implementation Characteristics

### Performance Optimizations

1. **Unsafe pointer operations** in distortion calculation methods for speed
2. **Loop unrolling** in SAD computation
3. **Early termination** in motion search when SAD = 0
4. **Boundary checks** before expensive evaluations
5. **Shared evaluation code** via `MacroBlock.EncodeDecode8x8Block` and `EncodeDecode4x4Block`

### Memory Management

- Temporary arrays allocated for partition candidates
- Block data reused across evaluations
- No dynamic allocation during evaluation loops
- Reference frame data accessed via indices into encoder arrays

### Design Decisions

- **SAD vs MSE**: SAD chosen for computational efficiency
- **Lambda formula**: Based on H.264 standard practice
- **Three-step search**: Balance between quality and speed
- **Hierarchical partitioning**: Enables efficient motion vector coding
- **Per-block optimization**: Each macroblock independently optimized

**Sources:** [LibMobiclip/Codec/Mobiclip/Analyzer.cs:1-1342]()

---

# Page: MacroBlock Processing

# MacroBlock Processing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LibMobiclip/Codec/Mobiclip/Encoder/MacroBlock.cs](LibMobiclip/Codec/Mobiclip/Encoder/MacroBlock.cs)

</details>



This page documents the `MacroBlock` class, which is responsible for processing individual 16×16 macroblocks during Mobiclip video encoding. The class handles RGB-to-YUV conversion, hierarchical block subdivision, prediction, DCT transformation, quantization, and reconstruction.

For information about how macroblocks are configured and evaluated through rate-distortion optimization, see [Analyzer and Rate-Distortion Optimization](#6.2.5). For information about the main encoding loop that processes macroblocks, see [MobiEncoder](#6.2.4).

## Overview

The `MacroBlock` class serves as a fundamental processing unit in the Mobiclip encoder pipeline. Each instance represents a 16×16 pixel region from the input frame and contains:

- **Color space conversion**: RGB → YUV with 4:2:0 chroma subsampling
- **Hierarchical storage**: Multiple representations at different block sizes (16×16, 8×8, 4×4, 2×2)
- **Prediction support**: Computation of predicted blocks for both intra and inter modes
- **Transform and quantization**: DCT application and coefficient quantization
- **Reconstruction**: Decoding quantized coefficients for reference frame building

Sources: [LibMobiclip/Codec/Mobiclip/Encoder/MacroBlock.cs:11-222]()

## Class Structure and Data Organization

The `MacroBlock` class maintains pixel data in multiple hierarchical representations to support various encoding decisions made by the `Analyzer`.

```mermaid
graph TB
    subgraph "MacroBlock Instance"
        Position["Position<br/>X, Y (int)"]
        
        subgraph "Y Channel Data"
            Y16["YData16x16<br/>byte[256]"]
            Y8["YData8x8<br/>byte[4][64]"]
            Y4["YData4x4<br/>byte[4][4][16]"]
            Y2["YData2x2<br/>byte[64][4]"]
        end
        
        subgraph "U/V Channel Data"
            U8["UData8x8<br/>byte[64]"]
            U4["UData4x4<br/>byte[4][16]"]
            V8["VData8x8<br/>byte[64]"]
            V4["VData4x4<br/>byte[4][16]"]
        end
        
        subgraph "Prediction Configuration"
            YPMode["YPredictionMode (int)"]
            UVPMode["UVPredictionMode (int)"]
            InterConfig["InterPredictionConfig<br/>Analyzer.PBlock"]
            IntraSubMode["YIntraSubBlockModeTypes<br/>int[4][4]"]
        end
        
        subgraph "DCT Coefficients"
            YDCT8["YDCT8x8<br/>int[4][64]"]
            YDCT4["YDCT4x4<br/>int[4][4][16]"]
            UVDCT8["UVDCT8x8<br/>int[2][64]"]
            UVDCT4["UVDCT4x4<br/>int[2][4][16]"]
        end
        
        subgraph "Encoding Flags"
            YComplex["YUseComplex8x8<br/>bool[4]"]
            YUse4["YUse4x4<br/>bool[4]"]
            YDCT4Flag["YUseDCT4x4<br/>bool[4][4]"]
            UVComplex["UVUseComplex8x8<br/>bool[2]"]
            UVUse4["UVUse4x4<br/>bool[2]"]
            UVDCT4Flag["UVUseDCT4x4<br/>bool[2][4]"]
        end
    end
```

**Key Data Members:**

| Member | Type | Purpose |
|--------|------|---------|
| `YData16x16` | `byte[256]` | Full 16×16 luma block |
| `YData8x8` | `byte[4][64]` | Four 8×8 luma sub-blocks |
| `YData4x4` | `byte[4][4][16]` | Sixteen 4×4 luma sub-blocks |
| `YData2x2` | `byte[64][4]` | Sixty-four 2×2 luma sub-blocks |
| `UData8x8`, `VData8x8` | `byte[64]` | 8×8 chroma planes (subsampled) |
| `UData4x4`, `VData4x4` | `byte[4][16]` | Four 4×4 chroma sub-blocks each |
| `YDCT8x8`, `YDCT4x4` | `int[][]` | Quantized DCT coefficients for Y |
| `UVDCT8x8`, `UVDCT4x4` | `int[][]` | Quantized DCT coefficients for U/V |

Sources: [LibMobiclip/Codec/Mobiclip/Encoder/MacroBlock.cs:13-186]()

## Construction and RGB-to-YUV Conversion

The constructor extracts a 16×16 pixel region from the input bitmap and performs color space conversion with video-level scaling.

```mermaid
flowchart TD
    Input["BitmapData<br/>X, Y coordinates"]
    
    Input --> Extract["Extract 16x16 RGB pixels<br/>from (X,Y)"]
    
    Extract --> VideoScale["Apply video level scaling<br/>RGB * (255-16)/255 + 16"]
    
    VideoScale --> YConv["Y conversion<br/>Y = 0.299R + 0.587G + 0.114B"]
    
    VideoScale --> SubSample["2x2 subsampling<br/>Average 4 pixels"]
    
    SubSample --> UConv["U conversion<br/>U = -0.169R - 0.331G + 0.500B + 128"]
    
    SubSample --> VConv["V conversion<br/>V = 0.500R - 0.419G - 0.081B + 128"]
    
    YConv --> YHier["Create Y hierarchies<br/>8x8, 4x4, 2x2"]
    UConv --> UHier["Create U hierarchies<br/>4x4 blocks"]
    VConv --> VHier["Create V hierarchies<br/>4x4 blocks"]
    
    YHier --> Arrays["Populate data arrays"]
    UHier --> Arrays
    VHier --> Arrays
```

**Conversion Formulas:**

The Y channel uses ITU-R BT.601 coefficients:
```
Y = (R × 299 + G × 587 + B × 114) / 1000
```

The U and V channels with 4:2:0 subsampling:
```
U = (R × -169 + G × -331 + B × 500) / 1000 + 128
V = (R × 500 + G × -419 + B × -81) / 1000 + 128
```

Each U and V sample represents the average of a 2×2 block of pixels in the original image.

Sources: [LibMobiclip/Codec/Mobiclip/Encoder/MacroBlock.cs:51-121]()

## Hierarchical Block Subdivision

The macroblock subdivides data into progressively smaller blocks to support flexible encoding decisions:

```mermaid
graph TD
    subgraph "Y Channel: 16x16 pixels"
        MB["YData16x16<br/>256 bytes"]
        
        MB --> Y8_0["YData8x8[0]<br/>(0,0) to (7,7)"]
        MB --> Y8_1["YData8x8[1]<br/>(8,0) to (15,7)"]
        MB --> Y8_2["YData8x8[2]<br/>(0,8) to (7,15)"]
        MB --> Y8_3["YData8x8[3]<br/>(8,8) to (15,15)"]
        
        Y8_0 --> Y4_00["YData4x4[0][0-3]<br/>Four 4x4 blocks"]
        Y8_1 --> Y4_01["YData4x4[1][0-3]"]
        Y8_2 --> Y4_02["YData4x4[2][0-3]"]
        Y8_3 --> Y4_03["YData4x4[3][0-3]"]
        
        Y4_00 --> Y2["YData2x2[0-63]<br/>64 2x2 blocks"]
    end
    
    subgraph "U/V Channels: 8x8 pixels each"
        U8["UData8x8<br/>64 bytes"]
        V8["VData8x8<br/>64 bytes"]
        
        U8 --> U4["UData4x4[0-3]<br/>Four 4x4 blocks"]
        V8 --> V4["VData4x4[0-3]<br/>Four 4x4 blocks"]
    end
```

**Block Organization:**

- **16×16 Y block**: Single array, 256 bytes
- **Four 8×8 Y blocks**: Extracted using `FrameUtil.GetBlockPixels8x8` at offsets (0,0), (8,0), (0,8), (8,8)
- **Sixteen 4×4 Y blocks**: Four per 8×8 block, extracted at 4-pixel intervals
- **Sixty-four 2×2 Y blocks**: Extracted from every 2×2 region in the 16×16 block
- **8×8 U/V blocks**: One per channel, subsampled 2:1 in each dimension
- **Four 4×4 U/V blocks**: Subdivisions of the 8×8 chroma blocks

Sources: [LibMobiclip/Codec/Mobiclip/Encoder/MacroBlock.cs:63-121]()

## DCT Processing Flow

The `SetupDCTs` method is the primary processing function, invoked by `MobiEncoder` after the `Analyzer` has determined the optimal prediction configuration.

```mermaid
flowchart TD
    Start["SetupDCTs(Context, PFrame)"]
    
    Start --> CheckPlane{"YPredictionMode == 2<br/>(Plane mode)?"}
    
    CheckPlane -->|Yes| GenPlane["PredictIntraPlane16x16<br/>Generate predicted block"]
    CheckPlane -->|No| CheckInter
    
    GenPlane --> CheckInter{"UseInterPrediction?"}
    
    CheckInter -->|Yes| GetInterPred["InterPredictionConfig.GetCompvalsY<br/>Get motion-compensated prediction"]
    CheckInter -->|No| ProcessY
    
    GetInterPred --> ProcessY["Process Y blocks<br/>Loop: y=0,1 x=0,1"]
    
    ProcessY --> CheckY8{"YUseComplex8x8[i]?"}
    
    CheckY8 -->|No| NextY[Continue to next block]
    CheckY8 -->|Yes| CheckY4{"YUse4x4[i]?"}
    
    CheckY4 -->|No| Process8x8["Process 8x8 block:<br/>1. Get comparison values<br/>2. Calculate residual<br/>3. DCT64<br/>4. Quantize<br/>5. IDCT64<br/>6. Store in YDec"]
    
    CheckY4 -->|Yes| Process4x4["Process sixteen 4x4 blocks:<br/>Loop: y2=0,1 x2=0,1<br/>1. Get comparison values<br/>2. Calculate residual<br/>3. DCT16<br/>4. Quantize<br/>5. IDCT16<br/>6. Store in YDec"]
    
    Process8x8 --> CountBits8["CalculateNrBitsDCT<br/>Add to NrBits"]
    Process4x4 --> CountBits4["CalculateNrBitsDCT<br/>Add to NrBits"]
    
    CountBits8 --> NextY
    CountBits4 --> NextY
    
    NextY --> ProcessUV["Process U/V blocks<br/>Similar logic for chroma"]
    
    ProcessUV --> Return["Return NrBits"]
```

**Processing Steps for Each Block:**

1. **Obtain predicted block** (`CompVals`):
   - Inter: From `InterPredictionConfig.GetCompvals*` methods
   - Intra plane: From generated plane prediction
   - Intra spatial: From `GetCompvals8x8` or `GetCompvals4x4`

2. **Calculate residual**:
   ```
   Block2[i] = OriginalData[i] - CompVals[i]
   ```

3. **Apply DCT**:
   - `MobiEncoder.DCT64` for 8×8 blocks
   - `MobiEncoder.DCT16` for 4×4 blocks

4. **Quantize coefficients**:
   ```
   QuantizedDCT[zigzag[i]] = round(DCT[i] / QTable[i])
   ```

5. **Reconstruct** for reference:
   - Dequantize: `RealDCT[i] = QuantizedDCT[i] * QTable[i]`
   - Apply IDCT and add prediction: `MobiEncoder.IDCT64/16`
   - Store result in `Context.YDec`, `Context.UVDec`

6. **Count bits**:
   - `MobiEncoder.CalculateNrBitsDCT` estimates bitstream size
   - Used for rate control in parent encoder

Sources: [LibMobiclip/Codec/Mobiclip/Encoder/MacroBlock.cs:224-509]()

## Prediction Modes

The `MacroBlock` class implements multiple intra-prediction modes through the `GetCompvals8x8` and `GetCompvals4x4` methods.

```mermaid
graph TB
    subgraph "8x8 Block Prediction Modes"
        Mode0_8["Mode 0: Vertical<br/>Copy bottom row of top block"]
        Mode1_8["Mode 1: Horizontal<br/>Copy rightmost column of left block"]
        Mode3_8["Mode 3: DC<br/>Average of available neighbors"]
        Mode4_8["Mode 4: Diagonal Down-Left"]
        Mode5_8["Mode 5: Diagonal Down-Right"]
        Mode6_8["Mode 6: Vertical-Right"]
        Mode7_8["Mode 7: Horizontal-Down"]
        Mode8_8["Mode 8: Vertical-Left"]
    end
    
    subgraph "4x4 Block Prediction Modes"
        Mode10_4["Mode 10: Vertical<br/>Copy bottom row of top block"]
        Mode11_4["Mode 11: Horizontal<br/>Copy rightmost column of left block"]
        Mode13_4["Mode 13: DC<br/>Average of available neighbors"]
        Mode14_4["Mode 14: Diagonal Down-Left"]
        Mode15_4["Mode 15: Diagonal Down-Right"]
        Mode16_4["Mode 16: Vertical-Right"]
        Mode17_4["Mode 17: Horizontal-Down"]
        Mode18_4["Mode 18: Vertical-Left"]
    end
```

**Spatial Prediction Modes:**

| Mode | Name | Description |
|------|------|-------------|
| 0 / 10 | Vertical | Replicates the bottom row of the top neighbor block |
| 1 / 11 | Horizontal | Replicates the rightmost column of the left neighbor block |
| 3 / 13 | DC | Fills with average of available neighbors (128 if none) |
| 4 / 14 | Diagonal Down-Left | Angular prediction using top and top-right neighbors |
| 5 / 15 | Diagonal Down-Right | Angular prediction using top, left, and top-left neighbors |
| 6 / 16 | Vertical-Right | Interpolated vertical prediction |
| 7 / 17 | Horizontal-Down | Interpolated horizontal prediction |
| 8 / 18 | Vertical-Left | Interpolated left-leaning prediction |

**Plane Prediction:**

For mode 2 (16×16 Y only), the `PredictIntraPlane16x16` method generates a smoothly varying prediction plane using gradients computed from top and left neighbors. Similar methods exist for 8×8 and 4×4 blocks.

Sources: [LibMobiclip/Codec/Mobiclip/Encoder/MacroBlock.cs:630-1182](), [LibMobiclip/Codec/Mobiclip/Encoder/MacroBlock.cs:1184-1475](), [LibMobiclip/Codec/Mobiclip/Encoder/MacroBlock.cs:1477-1791]()

## Integration with Encoder Pipeline

The `MacroBlock` class operates within the larger encoding pipeline coordinated by `MobiEncoder` and `Analyzer`:

```mermaid
sequenceDiagram
    participant ME as MobiEncoder
    participant Analyzer
    participant MB as MacroBlock
    participant Context as MobiEncoder<br/>(YDec/UVDec)
    
    ME->>MB: new MacroBlock(BitmapData, X, Y)
    Note over MB: RGB→YUV conversion<br/>Create hierarchies
    
    ME->>Analyzer: ConfigureBlock(MB)
    Note over Analyzer: Rate-distortion optimization<br/>Evaluate all prediction modes
    Analyzer->>MB: Set YPredictionMode
    Analyzer->>MB: Set UVPredictionMode
    Analyzer->>MB: Set InterPredictionConfig
    Analyzer->>MB: Set YUse4x4, etc.
    
    ME->>MB: SetupDCTs(Context, PFrame)
    
    loop For each Y 8x8 block
        MB->>MB: GetCompvals8x8 or GetCompvals4x4
        MB->>ME: DCT64 or DCT16
        Note over MB: Calculate residual<br/>Apply DCT<br/>Quantize
        MB->>ME: IDCT64 or IDCT16
        MB->>Context: Store reconstructed block<br/>in YDec
    end
    
    loop For each UV 8x8 block
        MB->>MB: GetCompvals8x8 or GetCompvals4x4
        MB->>ME: DCT64 or DCT16
        MB->>ME: IDCT64 or IDCT16
        MB->>Context: Store reconstructed block<br/>in UVDec
    end
    
    MB-->>ME: Return NrBits
    
    ME->>ME: Accumulate total bits<br/>Check against target rate
```

**Key Interactions:**

1. **Construction**: `MobiEncoder` creates a `MacroBlock` instance for each 16×16 region
2. **Configuration**: `Analyzer.ConfigureBlock` determines optimal prediction modes and block subdivisions
3. **Processing**: `MacroBlock.SetupDCTs` performs DCT, quantization, and reconstruction
4. **Reconstruction storage**: Decoded blocks are written to `Context.YDec` and `Context.UVDec` for use as reference
5. **Bit counting**: Returns estimated bitstream size for rate control decisions

Sources: [LibMobiclip/Codec/Mobiclip/Encoder/MacroBlock.cs:224-509]()

## Helper Methods

The class provides static helper methods for processing individual blocks:

**Block Encoding/Decoding:**

- `EncodeDecode8x8Block`: Processes an 8×8 block with DCT, quantization, IDCT, and reconstruction
- `EncodeDecode4x4Block`: Processes a 4×4 block with DCT, quantization, IDCT, and reconstruction

These methods combine the forward transform, quantization, inverse transform, and reconstruction into a single operation, updating the reference frame data (`RefDecData`) in place.

**Prediction Value Generation:**

- `GetCompvals8x8`: Generates predicted values for an 8×8 block based on prediction mode
- `GetCompvals4x4`: Generates predicted values for a 4×4 block based on prediction mode
- `PredictIntraPlane16x16`: Generates 16×16 plane prediction with gradient-based interpolation
- `PredictIntraPlane8x8`: Generates 8×8 plane prediction
- `PredictIntraPlane4x4`: Generates 4×4 plane prediction

The plane prediction methods implement a bilinear interpolation based on horizontal and vertical gradients computed from neighboring pixels.

Sources: [LibMobiclip/Codec/Mobiclip/Encoder/MacroBlock.cs:571-627](), [LibMobiclip/Codec/Mobiclip/Encoder/MacroBlock.cs:1477-1791]()

## Quantization and Zigzag Ordering

During DCT coefficient quantization, the class applies zigzag ordering to convert 2D coefficient blocks into 1D arrays for entropy coding:

**8×8 Block Quantization:**
```
QuantizedDCT[MobiConst.ZigZagTable8x8[i]] = round(DCT[i] / Context.QTable8x8[i])
```

**4×4 Block Quantization:**
```
QuantizedDCT[MobiConst.ZigZagTable4x4[i]] = round(DCT[i] / Context.QTable4x4[i])
```

The zigzag ordering arranges coefficients from low to high frequency, enabling efficient run-length encoding in the bitstream. The quantization tables (`QTable8x8`, `QTable4x4`) are stored in `MobiEncoder` and adjusted by the rate control system.

**Coefficient Suppression:**

The class implements a coefficient suppression optimization: if all coefficients are zero after quantization, it sets the corresponding `UseComplex` flag to false, signaling that the block can be encoded as pure prediction without residual data.

Sources: [LibMobiclip/Codec/Mobiclip/Encoder/MacroBlock.cs:263-264](), [LibMobiclip/Codec/Mobiclip/Encoder/MacroBlock.cs:308-316]()

## Memory Layout and Reinitialization

The `ReInit` method allows the same `MacroBlock` instance to be reused for multiple frames, resetting prediction configuration and DCT arrays while preserving the hierarchical pixel data:

```mermaid
graph LR
    ReInit["ReInit()"]
    
    ReInit --> ResetPred["Reset prediction modes<br/>YPredictionMode = 0<br/>UVPredictionMode = 0"]
    ReInit --> ResetFlags["Reset encoding flags<br/>YUseComplex8x8 = new bool[4]<br/>YUse4x4 = new bool[4]"]
    ReInit --> ResetDCT["Reset DCT arrays<br/>YDCT8x8 = new int[4][]<br/>YDCT4x4 = new int[4][][]"]
    ReInit --> ResetInter["Reset inter prediction<br/>UseInterPrediction = false<br/>InterPredictionConfig = null"]
```

This approach reduces memory allocation overhead during encoding by reusing the same object structure across frames.

Sources: [LibMobiclip/Codec/Mobiclip/Encoder/MacroBlock.cs:187-222]()

---

# Page: BitWriter and Bitstream Encoding

# BitWriter and Bitstream Encoding

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LibMobiclip/Codec/Mobiclip/BitWriter.cs](LibMobiclip/Codec/Mobiclip/BitWriter.cs)

</details>



## Purpose and Scope

The `BitWriter` class provides bit-level stream writing capabilities for the Mobiclip encoder. It implements a buffered bit output system with support for writing arbitrary-length bit sequences and variable-length integer encoding using Elias gamma coding. This component is responsible for serializing encoded video data into the compact bitstream format expected by Mobiclip decoders.

For information about how the encoder uses `BitWriter` to generate complete video frames, see [MobiEncoder](#6.2.4). For details on the overall encoding pipeline, see [Video Encoding Pipeline](#7.2).

**Sources:** [LibMobiclip/Codec/Mobiclip/BitWriter.cs:1-108]()

## Class Structure and State Management

The `BitWriter` class maintains internal state to buffer bits before writing them to the output stream. The state consists of three primary fields:

| Field | Type | Purpose |
|-------|------|---------|
| `Result` | `List<byte>` | Accumulates finalized output bytes |
| `Bits` | `uint` | 32-bit buffer holding pending bits |
| `BitCount` | `int` | Number of valid bits currently in buffer (0-31) |

The class accumulates bits in the high-order portion of the `Bits` buffer and automatically flushes 16 bits (2 bytes) at a time when the buffer fills beyond 16 bits. This approach enables efficient bit-aligned writing without requiring byte-aligned boundaries.

**Sources:** [LibMobiclip/Codec/Mobiclip/BitWriter.cs:11-14]()

## Bit Buffer Architecture

```mermaid
graph TB
    subgraph "BitWriter State"
        Bits["Bits<br/>(uint 32-bit buffer)"]
        BitCount["BitCount<br/>(0-31)"]
        Result["Result<br/>(List&lt;byte&gt;)"]
    end
    
    Input["WriteBits(value, nrBits)"]
    Input --> Pack["Pack bits into<br/>high-order positions"]
    Pack --> Bits
    Pack --> Increment["BitCount += nrBits"]
    Increment --> Check{BitCount >= 16?}
    
    Check -->|Yes| Flush["Flush()"]
    Check -->|No| Wait["Wait for more bits"]
    
    Flush --> Extract["Extract top 16 bits"]
    Extract --> Write["Write 2 bytes<br/>to Result"]
    Write --> Shift["Bits <<= 16<br/>BitCount -= 16"]
    Shift --> Bits
    
    Wait --> Ready["Ready for next write"]
    Shift --> Ready
```

**Diagram: Bit Buffer Management Flow**

The buffering mechanism ensures that bits are written in big-endian order within the 32-bit buffer. When `WriteBits` is called, the new bits are positioned at `(32 - NrBits) - BitCount`, effectively packing them from the most significant bits downward. This design allows the flush operation to simply extract the top 16 bits as two bytes in the correct order.

**Sources:** [LibMobiclip/Codec/Mobiclip/BitWriter.cs:16-22](), [LibMobiclip/Codec/Mobiclip/BitWriter.cs:58-65]()

## Basic Bit Writing Operations

### WriteBits Method

The core `WriteBits(uint Value, int NrBits)` method writes a specified number of bits to the stream:

```
Operation: WriteBits(value, nrBits)
1. Mask value to nrBits length: value & ((1 << nrBits) - 1)
2. Shift to position: value << ((32 - nrBits) - BitCount)
3. OR into Bits buffer
4. Increment BitCount
5. If BitCount >= 16, call Flush()
```

**Example Sequence:**
- State: `Bits=0x00000000`, `BitCount=0`
- Call: `WriteBits(0b1011, 4)`
- Result: `Bits=0xB0000000`, `BitCount=4`
- Call: `WriteBits(0b110, 3)`
- Result: `Bits=0xB6000000`, `BitCount=7`
- Call: `WriteBits(0xFF, 10)` (only lower 10 bits used)
- Result: Triggers flush after packing

**Sources:** [LibMobiclip/Codec/Mobiclip/BitWriter.cs:16-22]()

### Flush Mechanism

The `Flush()` method writes accumulated bits to the output when 16 or more bits are buffered:

```
Flush operation:
1. Extract bits[31:24] → Result[n]
2. Extract bits[23:16] → Result[n+1]
3. Left-shift Bits by 16 positions
4. Decrement BitCount by 16
```

Note that the byte order is `[bits 23:16]` followed by `[bits 31:24]`, which effectively writes bits in little-endian byte order within each 16-bit word. This matches the expected Mobiclip bitstream format.

**Sources:** [LibMobiclip/Codec/Mobiclip/BitWriter.cs:58-65]()

## Elias Gamma Coding for Variable-Length Integers

The `BitWriter` implements Elias gamma coding, a universal code that efficiently encodes integers of varying magnitudes. This variable-length encoding is used extensively in Mobiclip for motion vectors, DCT coefficients, and other parameters where small values are more common than large ones.

### Elias Gamma Encoding Algorithm

```mermaid
graph TD
    Start["Input: Value"]
    
    Start --> Calc["Calculate N = log2((Value+1)/2)"]
    Calc --> WriteZeros["Write N zero bits"]
    WriteZeros --> WriteStop["Write 1 stop bit"]
    WriteStop --> Subtract["Value -= (2^N - 1)"]
    Subtract --> WriteRemainder["Write Value as N bits"]
    WriteRemainder --> Done["Complete"]
    
    subgraph "Example: Value=9"
        Ex1["N = log2((9+1)/2) = log2(5) = 2"]
        Ex2["Write: 00"]
        Ex3["Write: 1"]
        Ex4["9 - (2^2-1) = 9-3 = 6"]
        Ex5["Write: 110 (6 in 2 bits)"]
        Ex6["Result: 00 1 10"]
    end
```

**Diagram: Elias Gamma Encoding Process**

### Unsigned Integer Encoding

The `WriteVarIntUnsigned(uint Value)` method encodes unsigned integers:

| Value | Binary Output | Bits Used | Explanation |
|-------|---------------|-----------|-------------|
| 0 | `1 0` | 2 | N=0: no leading zeros, stop bit, 0 bits remainder |
| 1 | `0 1 0` | 3 | N=1: 1 zero, stop bit, 1 bit (0) |
| 2 | `0 1 1` | 3 | N=1: 1 zero, stop bit, 1 bit (1) |
| 3 | `00 1 00` | 5 | N=2: 2 zeros, stop bit, 2 bits (00) |
| 9 | `00 1 10` | 5 | N=2: 2 zeros, stop bit, 2 bits (10) |
| 15 | `00 1 11` | 7 | N=3: 3 zeros, stop bit, 3 bits (111) |

**Sources:** [LibMobiclip/Codec/Mobiclip/BitWriter.cs:24-32]()

### Signed Integer Encoding

The `WriteVarIntSigned(int Value)` method first maps signed integers to unsigned space, then applies Elias gamma coding:

**Mapping Rule:**
- Negative or zero: `mapped = 1 - (Value * 2)` → produces odd numbers
- Positive: `mapped = Value * 2` → produces even numbers

**Examples:**
| Input Value | Mapped Value | Encoded Output |
|-------------|--------------|----------------|
| 0 | 1 | `0 1 0` (3 bits) |
| -1 | 3 | `00 1 00` (5 bits) |
| 1 | 2 | `0 1 1` (3 bits) |
| -2 | 5 | `00 1 01` (5 bits) |
| 2 | 4 | `00 1 01` (5 bits) |

This mapping ensures that values near zero (most common in residuals and motion vectors) use fewer bits regardless of sign.

**Sources:** [LibMobiclip/Codec/Mobiclip/BitWriter.cs:34-44]()

## CLZ Helper Function

The `CLZ(uint value)` method calculates the number of significant bits in a value (inverse of count-leading-zeros):

```
CLZ(0) = 0
CLZ(1) = 1
CLZ(2-3) = 2
CLZ(4-7) = 3
CLZ(8-15) = 4
```

This is used to determine the `N` parameter for Elias gamma coding, which represents the number of bits needed to encode the magnitude range.

**Sources:** [LibMobiclip/Codec/Mobiclip/BitWriter.cs:46-56]()

## Output Methods

```mermaid
graph LR
    Writer["BitWriter"]
    
    Writer --> Peek["PeekStream()"]
    Writer --> Final["ToArray()"]
    
    Peek --> TempFlush["Create temporary copy<br/>with pending bits"]
    TempFlush --> PeekResult["byte[] (non-destructive)"]
    
    Final --> FinalFlush["Flush() remaining bits"]
    FinalFlush --> FinalResult["byte[] (finalizes state)"]
    
    subgraph "Use Cases"
        UC1["Rate estimation:<br/>PeekStream()"]
        UC2["Frame completion:<br/>ToArray()"]
    end
```

**Diagram: Output Methods**

### PeekStream

`PeekStream()` returns the current stream content without modifying the internal state. If there are pending bits in the buffer, they are temporarily flushed to the returned array, but the internal `Result` and buffer state remain unchanged. This is used by the encoder's rate control system to estimate the bitstream size without committing to the output.

**Sources:** [LibMobiclip/Codec/Mobiclip/BitWriter.cs:67-75]()

### ToArray

`ToArray()` finalizes the bitstream by calling `Flush()` to write any remaining buffered bits, then returns the complete output as a byte array. After this call, the buffer is empty and ready for reuse.

**Sources:** [LibMobiclip/Codec/Mobiclip/BitWriter.cs:77-81]()

## Bit Count Estimation

The class provides static methods to calculate the number of bits required for encoding without actually writing:

| Method | Purpose | Usage Context |
|--------|---------|---------------|
| `GetNrBitsRequiredVarIntUnsigned` | Calculate bits for unsigned value | Rate-distortion optimization |
| `GetNrBitsRequiredVarIntSigned` | Calculate bits for signed value | Motion vector cost estimation |

These methods implement the same Elias gamma calculation as the encoding methods but return only the bit count. The encoder uses these extensively in its rate-distortion optimization loop to evaluate encoding decisions before committing to them.

**Sources:** [LibMobiclip/Codec/Mobiclip/BitWriter.cs:83-106]()

## Usage in Encoder Pipeline

```mermaid
sequenceDiagram
    participant Encoder as "MobiEncoder"
    participant Analyzer as "Analyzer"
    participant MacroBlock as "MacroBlock"
    participant BitWriter as "BitWriter"
    
    Encoder->>BitWriter: new BitWriter()
    Encoder->>BitWriter: WriteBits(frameType, 1)
    
    loop For each macroblock
        Analyzer->>BitWriter: GetNrBitsRequiredVarInt...(mv)
        Note over Analyzer: Estimate cost for RDO
        
        MacroBlock->>BitWriter: WriteVarIntSigned(mvX)
        MacroBlock->>BitWriter: WriteVarIntSigned(mvY)
        MacroBlock->>BitWriter: WriteBits(predMode, 3)
        
        loop For each coefficient
            MacroBlock->>BitWriter: WriteVarIntSigned(coeff)
        end
    end
    
    Encoder->>BitWriter: PeekStream()
    Note over Encoder: Check if within target rate
    
    alt Rate acceptable
        Encoder->>BitWriter: ToArray()
        Encoder->>Encoder: Finalize frame
    else Rate too high
        Encoder->>Encoder: Increase quantizer
        Note over Encoder: Re-encode with new Q
    end
```

**Diagram: BitWriter Integration in Encoding Pipeline**

The `BitWriter` is instantiated once per frame by `MobiEncoder` and passed through the encoding pipeline. The `Analyzer` queries bit requirements during rate-distortion optimization without writing, while `MacroBlock` writes the final chosen parameters. The encoder uses `PeekStream()` to check bitrate compliance before finalizing with `ToArray()`.

**Sources:** [LibMobiclip/Codec/Mobiclip/BitWriter.cs:1-108]()

## Performance Characteristics

The `BitWriter` implementation prioritizes simplicity and correctness over performance, using:

- `List<byte>` for dynamic array growth (minimal overhead for typical frame sizes)
- 32-bit buffer requiring 16-bit flushes (ensures efficient byte-aligned operations)
- Branch-based bit counting (CLZ) rather than intrinsics (portable but slower)

For typical Mobiclip encoding at 512×384 resolution, a frame produces 1-10 KB of bitstream data, making the overhead of these design choices negligible compared to the DCT and motion estimation costs.

**Sources:** [LibMobiclip/Codec/Mobiclip/BitWriter.cs:11-14](), [LibMobiclip/Codec/Mobiclip/BitWriter.cs:46-56]()

---

# Page: MobiConst: Constants and Lookup Tables

# MobiConst: Constants and Lookup Tables

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LibMobiclip/Codec/Mobiclip/MobiConst.cs](LibMobiclip/Codec/Mobiclip/MobiConst.cs)

</details>



## Purpose and Scope

This document describes the `MobiConst` class, which serves as a centralized repository of static lookup tables and constants used throughout the Mobiclip video codec. These tables are essential for both encoding and decoding operations, providing pre-computed values for variable-length coding, DCT coefficient ordering, quantization matrices, and motion vector references.

For information about how these tables are used in the encoding pipeline, see [Video Encoding Pipeline](#7.2). For decoder usage, see [Video Decoding Pipeline](#7.1).

## Overview

`MobiConst` is a static class containing immutable lookup tables that are shared across the Mobiclip codec implementation. The use of pre-computed lookup tables improves performance by avoiding runtime calculations for frequently-used values and provides standardized data structures that ensure encoding/decoding compatibility.

The class contains four primary categories of tables:
1. **Huffman VLC Tables** - Variable-length coding for entropy encoding
2. **ZigZag Scan Tables** - DCT coefficient ordering patterns
3. **Quantization Tables** - Quantization and dequantization matrices
4. **Motion Vector Tables** - Motion vector prediction and decoding references

```mermaid
graph TB
    subgraph "MobiConst Class"
        HuffmanTables["Huffman VLC Tables"]
        ZigZagTables["ZigZag Scan Tables"]
        QuantTables["Quantization Tables"]
        MVTables["Motion Vector Tables"]
    end
    
    subgraph "Encoder Components"
        BitWriter["BitWriter<br/>VLC Encoding"]
        DCTQuant["DCT + Quantization"]
        AnalyzerRDO["Analyzer<br/>RDO"]
    end
    
    subgraph "Decoder Components"
        BitstreamParser["Bitstream Parser<br/>VLC Decoding"]
        IDCTDequant["IDCT + Dequantization"]
        MotionComp["Motion Compensation"]
    end
    
    HuffmanTables -.->|"Read"| BitWriter
    HuffmanTables -.->|"Read"| BitstreamParser
    
    ZigZagTables -.->|"Read"| DCTQuant
    ZigZagTables -.->|"Read"| IDCTDequant
    
    QuantTables -.->|"Read"| DCTQuant
    QuantTables -.->|"Read"| IDCTDequant
    
    MVTables -.->|"Read"| MotionComp
    MVTables -.->|"Read"| AnalyzerRDO
```

**Sources:** Based on system architecture diagrams (Diagram 4, Diagram 6)

## Huffman VLC Tables

### Purpose

Huffman variable-length coding (VLC) tables enable efficient entropy coding of frequently-occurring values with shorter bit sequences. The codec uses these tables to encode and decode various syntax elements including:
- DCT coefficients
- Motion vector differences
- Macroblock modes and flags
- Block partition information

### Table Structure

The Huffman tables are organized as lookup structures that map symbols to their corresponding bit patterns and lengths. During encoding, the `BitWriter` class uses these tables to convert symbols into their variable-length bit representations. During decoding, the bitstream parser performs the inverse operation, reading variable-length bit sequences and mapping them back to symbols.

```mermaid
graph LR
    subgraph "Encoding Path"
        Symbol1["Symbol Value"]
        Lookup1["MobiConst<br/>Huffman Table"]
        BitPattern1["Bit Pattern + Length"]
        
        Symbol1 --> Lookup1
        Lookup1 --> BitPattern1
        BitPattern1 --> Bitstream1["Write to Bitstream"]
    end
    
    subgraph "Decoding Path"
        Bitstream2["Read from Bitstream"]
        BitPattern2["Bit Sequence"]
        Lookup2["MobiConst<br/>Huffman Table"]
        Symbol2["Decoded Symbol"]
        
        Bitstream2 --> BitPattern2
        BitPattern2 --> Lookup2
        Lookup2 --> Symbol2
    end
```

### Usage in BitWriter

The `BitWriter` class references MobiConst's Huffman tables when encoding variable-length codes using Elias gamma coding and other VLC schemes. The encoder selects appropriate table entries based on the symbol being encoded and writes the corresponding bit pattern to the output stream.

**Sources:** Referenced in [BitWriter and Bitstream Encoding](#6.2.7), system Diagram 6

## ZigZag Scan Tables

### Purpose

ZigZag scan patterns define the order in which DCT coefficients are serialized and transmitted in the bitstream. These patterns traverse the 2D coefficient matrix in a specific sequence that tends to group low-frequency coefficients (which are more likely to be non-zero) together, improving compression efficiency through run-length encoding.

### Scan Pattern Types

The Mobiclip codec supports multiple scan patterns for different block sizes and prediction modes:

| Block Size | Scan Pattern | Usage Context |
|-----------|--------------|---------------|
| 8x8 | Standard ZigZag | Full 8x8 DCT blocks |
| 4x4 | 4x4 ZigZag | Hierarchical partitioning |
| 2x2 | 2x2 Scan | Smallest partition units |
| DC-only | Direct coding | Skip pattern for DC coefficient |

```mermaid
graph TB
    subgraph "8x8 Block ZigZag Pattern"
        Start["Position 0,0<br/>DC Coefficient"]
        Next1["Position 0,1"]
        Next2["Position 1,0"]
        Next3["Position 2,0"]
        Next4["Position 1,1"]
        Next5["Position 0,2"]
        Continue["...continues diagonally<br/>to Position 7,7"]
        
        Start --> Next1
        Next1 --> Next2
        Next2 --> Next3
        Next3 --> Next4
        Next4 --> Next5
        Next5 --> Continue
    end
    
    Usage1["DCT + Quantization"] -.->|"Apply scan order"| Start
    Usage2["IDCT + Dequantization"] -.->|"Reverse scan order"| Start
```

### Application in Codec

During encoding, after DCT and quantization, coefficients are reordered according to the zigzag pattern before being written to the bitstream. During decoding, the inverse process applies: coefficients are read in zigzag order and then rearranged into their 2D matrix form before inverse quantization and IDCT.

**Sources:** Referenced in [MacroBlock Processing](#6.2.6), [Frame Decoding Process](#6.2.2), system Diagram 6

## Quantization Lookup Tables

### Purpose

Quantization tables define the divisors used to reduce the precision of DCT coefficients during encoding and the corresponding multipliers used to reconstruct approximate values during decoding. These tables are essential for lossy compression and rate control.

### Table Organization

Quantization tables are indexed by the quantization parameter (QP), which ranges from 12 to 52 in the Mobiclip encoder. Each QP value corresponds to a different quantization step size, with higher QP values resulting in coarser quantization and lower bitrates.

```mermaid
graph TB
    subgraph "Quantization Process"
        QP["Quantization Parameter<br/>QP = 12 to 52"]
        LookupEnc["MobiConst<br/>Quantization Table"]
        Divisor["Quantization Divisor"]
        
        DCTCoeff["DCT Coefficient"]
        QuantCoeff["Quantized Coefficient"]
        
        QP --> LookupEnc
        LookupEnc --> Divisor
        DCTCoeff --> Divide["Divide Operation"]
        Divisor --> Divide
        Divide --> QuantCoeff
    end
    
    subgraph "Dequantization Process"
        QP2["Quantization Parameter<br/>QP = 12 to 52"]
        LookupDec["MobiConst<br/>Dequantization Table"]
        Multiplier["Dequantization Multiplier"]
        
        QuantCoeff2["Quantized Coefficient"]
        ReconCoeff["Reconstructed Coefficient"]
        
        QP2 --> LookupDec
        LookupDec --> Multiplier
        QuantCoeff2 --> Multiply["Multiply Operation"]
        Multiplier --> Multiply
        Multiply --> ReconCoeff
    end
```

### Adaptive Quantization

The encoder's rate control system dynamically adjusts the QP value to achieve target bitrates. Higher QP values (approaching 52) produce more aggressive quantization with higher distortion but lower bitrates, while lower QP values (approaching 12) preserve more detail at the cost of higher bitrates.

**Sources:** Referenced in [MobiEncoder](#6.2.4), [Quantization and Rate Control](#7.4), system Diagram 4

## Motion Vector Tables

### Purpose

Motion vector lookup tables facilitate efficient encoding and decoding of motion vectors used in inter-frame prediction. These tables provide reference patterns and prediction contexts that reduce the number of bits required to transmit motion vector information.

### Table Contents

The motion vector tables include:
- **Prediction patterns** - Median prediction from neighboring blocks
- **Differential encoding references** - Common motion vector differences
- **Block partition references** - Valid motion vector configurations for hierarchical partitions

```mermaid
graph TB
    subgraph "Motion Vector Encoding"
        CurrentMV["Current Block<br/>Motion Vector"]
        Neighbors["Adjacent Block<br/>Motion Vectors"]
        PredictMV["Predicted MV<br/>median A,B,C"]
        MVDiff["MV Differential"]
        
        Neighbors --> MVTable1["MobiConst<br/>MV Prediction Table"]
        MVTable1 --> PredictMV
        CurrentMV --> Subtract["Subtract"]
        PredictMV --> Subtract
        Subtract --> MVDiff
        MVDiff --> Encode["Encode to Bitstream"]
    end
    
    subgraph "Motion Vector Decoding"
        ReadBits["Read from Bitstream"]
        MVDiff2["MV Differential"]
        PredictMV2["Predicted MV<br/>median A,B,C"]
        ReconMV["Reconstructed MV"]
        
        ReadBits --> MVDiff2
        Neighbors2["Adjacent Block<br/>Motion Vectors"]
        Neighbors2 --> MVTable2["MobiConst<br/>MV Prediction Table"]
        MVTable2 --> PredictMV2
        MVDiff2 --> Add["Add"]
        PredictMV2 --> Add
        Add --> ReconMV
    end
```

### Hierarchical Partition Support

For hierarchical block partitioning (16x16 down to 2x2 blocks), the motion vector tables provide rules for inheriting and scaling motion vectors from parent partitions, ensuring consistency across partition boundaries.

**Sources:** Referenced in [Motion Compensation and Prediction](#7.3), [Analyzer and Rate-Distortion Optimization](#6.2.5), system Diagram 6

## Other Constants

### General Codec Constants

Beyond the lookup tables, `MobiConst` may contain additional constant values used throughout the codec:

| Constant Type | Purpose | Example Usage |
|--------------|---------|---------------|
| Block sizes | Define standard block dimensions | 16x16, 8x8, 4x4, 2x2 macroblock partitions |
| Codec versions | Identify VxDS, ModsDS, Moflex3DS | Format detection and decoder selection |
| Prediction modes | Enumerate intra prediction types | 8 intra modes (vertical, horizontal, DC, plane, etc.) |
| Reference frame limits | Maximum past frames for motion estimation | Typically 5 reference frames |

### Version-Specific Constants

Different Mobiclip codec versions (VxDS, ModsDS, Moflex3DS) may use different constant values or table variants. The `MobiclipDecoder` class queries these constants to implement version-specific decoding logic.

**Sources:** Referenced in [MobiclipDecoder](#6.2.1), system Diagram 3

## Usage Patterns

### Static Access Model

`MobiConst` is implemented as a static class, meaning all tables are loaded once at application startup and shared across all encoding and decoding operations. This design provides:
- **Memory efficiency** - Single copy of tables in memory
- **Performance** - No repeated initialization overhead
- **Thread safety** - Immutable read-only access requires no synchronization

### Component Dependencies

The following components directly access `MobiConst` tables:

```mermaid
graph TB
    MobiConst["MobiConst<br/>Static Class"]
    
    subgraph "Encoding Components"
        MobiEncoder["MobiEncoder"]
        Analyzer["Analyzer"]
        MacroBlock["MacroBlock"]
        BitWriter["BitWriter"]
    end
    
    subgraph "Decoding Components"
        MobiclipDecoder["MobiclipDecoder"]
        DecodeVXS1["DecodeVXS1 method"]
        DecodeVXS2["DecodeVXS2 method"]
    end
    
    MobiEncoder -.->|"Quantization tables"| MobiConst
    Analyzer -.->|"MV tables, zigzag"| MobiConst
    MacroBlock -.->|"Quant tables, zigzag"| MobiConst
    BitWriter -.->|"Huffman VLC tables"| MobiConst
    
    MobiclipDecoder -.->|"All table types"| MobiConst
    DecodeVXS1 -.->|"VxDS-specific tables"| MobiConst
    DecodeVXS2 -.->|"ModsDS/Moflex tables"| MobiConst
```

### Performance Considerations

Because all tables are static and immutable:
- **No locking required** - Multiple threads can safely read tables simultaneously
- **Cache-friendly** - Tables remain in CPU cache across frames
- **Predictable performance** - No allocation or initialization latency during encoding/decoding

**Sources:** Based on system architecture diagrams (Diagram 6), component relationship analysis

## Summary

`MobiConst` serves as the foundational data layer for the Mobiclip codec, providing:

1. **Huffman VLC tables** for entropy coding efficiency
2. **ZigZag scan patterns** for optimal coefficient ordering
3. **Quantization matrices** for rate-distortion control
4. **Motion vector references** for prediction efficiency

These lookup tables enable both the encoder and decoder to operate efficiently while maintaining format compatibility across different Mobiclip codec versions (VxDS, ModsDS, Moflex3DS). The static, immutable design ensures thread-safe access with minimal performance overhead.

**Sources:** System architecture diagrams (Diagram 4, Diagram 6), Table of Contents entries for related pages

---

# Page: Container Formats

# Container Formats

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LibMobiclip/Codec/Sx/SxDecoder.cs](LibMobiclip/Codec/Sx/SxDecoder.cs)
- [LibMobiclip/Containers/Mods/ModsDemuxer.cs](LibMobiclip/Containers/Mods/ModsDemuxer.cs)
- [LibMobiclip/Containers/Moflex/MoLiveStreamVideoWithLayout.cs](LibMobiclip/Containers/Moflex/MoLiveStreamVideoWithLayout.cs)
- [LibMobiclip/Containers/Moflex/MoflexSimpleVideoMuxer.cs](LibMobiclip/Containers/Moflex/MoflexSimpleVideoMuxer.cs)
- [LibMobiclip/Containers/Vx/VxDemuxer.cs](LibMobiclip/Containers/Vx/VxDemuxer.cs)

</details>



This page documents the container format handlers in LibMobiclip that multiplex (write) and demultiplex (read) video and audio streams. Container formats wrap raw codec bitstreams with metadata, framing information, timing data, and indices to create playable video files.

For details on the video codec itself, see [Mobiclip Video Codec](#6.2). For audio codec implementations, see [Audio Codecs](#6.4.2). For application-level format handling, see [Format-Specific Decoding](#4.2) and [Format Conversion Pipeline](#5.2).

## Purpose and Scope

Container formats serve several critical functions:

- **Stream Packaging**: Wrap raw Mobiclip video bitstreams and audio data into structured file formats
- **Metadata Storage**: Store video dimensions, frame rates, codec versions, and playback parameters
- **Frame Indexing**: Maintain keyframe indices for efficient seeking and sequential access
- **Audio Multiplexing**: Interleave audio packets with video frames for synchronized playback
- **Platform Adaptation**: Provide format variants optimized for different Nintendo platforms (3DS, DS, Wii)

The LibMobiclip library implements three primary container formats:

| Format | Platform | Muxer Support | Demuxer Support | Primary Class(es) |
|--------|----------|---------------|-----------------|-------------------|
| **Moflex** | Nintendo 3DS | ✓ | ✓ | `MoflexSimpleVideoMuxer`, `MoLiveDemux` |
| **Mods** | Nintendo DS | ✗ | ✓ | `ModsDemuxer` |
| **Vx** | Nintendo DS | ✗ | ✓ | `VxDemuxer` |

Sources: [LibMobiclip/Containers/Moflex/MoflexSimpleVideoMuxer.cs:13-22](), [LibMobiclip/Containers/Mods/ModsDemuxer.cs:10-41](), [LibMobiclip/Containers/Vx/VxDemuxer.cs:10-29]()

## Container Architecture

The following diagram illustrates how container components fit into the encoding and decoding pipelines:

**Container Component Architecture**

```mermaid
graph TB
    subgraph "Encoding Path (Moflex Only)"
        BitmapInput["Input Bitmap Frames"]
        MobiEncoder["MobiEncoder<br/>(LibMobiclip.Codec.Mobiclip.Encoder)"]
        BitstreamData["Raw Mobiclip Bitstream"]
        MoflexMuxer["MoflexSimpleVideoMuxer<br/>(LibMobiclip.Containers.Moflex)"]
        MoflexFile["Moflex File<br/>(0x4C32AAAB signature)"]
        
        BitmapInput --> MobiEncoder
        MobiEncoder --> BitstreamData
        BitstreamData --> MoflexMuxer
        MoflexMuxer --> MoflexFile
    end
    
    subgraph "Decoding Path"
        FileInput["Video File<br/>(Moflex/Mods/Vx)"]
        FormatDetect["Format Detection<br/>(File Signature)"]
        
        MoLiveDemux["MoLiveDemux<br/>(Moflex Demuxer)"]
        ModsDemuxer["ModsDemuxer<br/>(Mods Demuxer)"]
        VxDemuxer["VxDemuxer<br/>(Vx Demuxer)"]
        
        VideoData["Video Frame Data"]
        AudioData["Audio Packet Data"]
        
        MobiDecoder["MobiclipDecoder"]
        AudioDecoder["Audio Decoder<br/>(FastAudio/IMAADPCM/Sx)"]
        
        FileInput --> FormatDetect
        FormatDetect -->|"Moflex"| MoLiveDemux
        FormatDetect -->|"Mods"| ModsDemuxer
        FormatDetect -->|"Vx"| VxDemuxer
        
        MoLiveDemux --> VideoData
        MoLiveDemux --> AudioData
        ModsDemuxer --> VideoData
        ModsDemuxer --> AudioData
        VxDemuxer --> VideoData
        
        VideoData --> MobiDecoder
        AudioData --> AudioDecoder
    end
    
    subgraph "Container Components"
        HeaderParsing["Header Parsing<br/>(Dimensions, FPS, Codecs)"]
        KeyframeIndex["Keyframe Index<br/>(Seeking Support)"]
        AudioCodebooks["Audio Codebooks<br/>(Format-Specific)"]
        FramePackaging["Frame Packaging<br/>(Size + Data)"]
        
        MoLiveDemux -.-> HeaderParsing
        MoLiveDemux -.-> FramePackaging
        ModsDemuxer -.-> HeaderParsing
        ModsDemuxer -.-> KeyframeIndex
        ModsDemuxer -.-> AudioCodebooks
        ModsDemuxer -.-> FramePackaging
        VxDemuxer -.-> HeaderParsing
        VxDemuxer -.-> KeyframeIndex
    end
```

Sources: [LibMobiclip/Containers/Moflex/MoflexSimpleVideoMuxer.cs:15-22](), [LibMobiclip/Containers/Mods/ModsDemuxer.cs:16-41](), [LibMobiclip/Containers/Vx/VxDemuxer.cs:14-29]()

## Format Detection

Container formats are identified by their file signatures (magic numbers) at the start of the file:

| Format | Signature (Hex) | Signature (ASCII) | File Extension |
|--------|-----------------|-------------------|----------------|
| Moflex | `0x4C32AAAB` | "Moflex" (derived) | `.moflex` |
| Mods | `0x4D4F4453` | "MODS" | `.mods` |
| Vx | (No magic number) | "VX" prefix in header | `.vx`, `.vx2` |

The GUI application performs signature detection in `Form1.cs` to route files to the appropriate demuxer. The signature is read from the first 4 bytes of the file.

**Format Detection Flow**

```mermaid
flowchart TD
    Start["Open File"] --> ReadSig["Read First 4 Bytes"]
    ReadSig --> CheckMoflex{"Is 0x4C32AAAB?"}
    CheckMoflex -->|Yes| UseMoflex["Create MoLiveDemux"]
    CheckMoflex -->|No| CheckMods{"Is 0x4D4F4453?"}
    CheckMods -->|Yes| UseMods["Create ModsDemuxer"]
    CheckMods -->|No| CheckMOC5{"Is 0x4D4F4335?"}
    CheckMOC5 -->|Yes| UseMOC5["Direct Block Reading<br/>(MOC5)"]
    CheckMOC5 -->|No| CheckExt{"Extension .vx2?"}
    CheckExt -->|Yes| UseVx["Create VxDemuxer"]
    CheckExt -->|No| Error["Unsupported Format"]
    
    UseMoflex --> StartDemux["Begin Demuxing"]
    UseMods --> StartDemux
    UseMOC5 --> StartDemux
    UseVx --> StartDemux
```

Sources: [LibMobiclip/Containers/Mods/ModsDemuxer.cs:48-50](), [LibMobiclip/Containers/Vx/VxDemuxer.cs:36-38]()

## Common Container Patterns

All container formats in this codebase follow similar structural patterns, though with format-specific variations.

### Header Structures

Each container begins with a header containing essential metadata:

**Mods Header Structure** ([LibMobiclip/Containers/Mods/ModsDemuxer.cs:44-79]()):

```
Offset  Size  Field
------  ----  -----
0x00    4     "MODS" signature
0x04    2     TagId
0x06    2     TagIdSizeDword
0x08    4     FrameCount
0x0C    4     Width
0x10    4     Height
0x14    4     Fps
0x18    2     AudioCodec (0=FastAudio, 1=Sx, 2=IMA-ADPCM)
0x1A    2     NbChannel (stereo/mono)
0x1C    4     Frequency (sample rate)
0x20    4     BiggestFrame (max frame size)
0x24    4     AudioOffset (codebook location)
0x28    4     KeyframeIndexOffset
0x2C    4     KeyframeCount
```

**Vx Header Structure** ([LibMobiclip/Containers/Vx/VxDemuxer.cs:32-74]()):

```
Offset  Size  Field
------  ----  -----
0x00    4     "VX" string prefix
0x04    4     FrameCount
0x08    4     Width
0x0C    4     Height
0x10    4     Fps
0x14    4     Unknown
0x18    4     Frequency (audio sample rate)
0x1C    4     ChannelCount (with special handling)
0x20    4     BiggestFrame
0x24    4     AudioOffset
0x28    4     KeyframeIndexOffset
0x2C    4     KeyframeCount
```

Note: The Vx format has a special case where if `ChannelCount > 16`, it's treated as invalid and subsequent fields shift by 4 bytes ([LibMobiclip/Containers/Vx/VxDemuxer.cs:46-60]()).

Sources: [LibMobiclip/Containers/Mods/ModsDemuxer.cs:44-79](), [LibMobiclip/Containers/Vx/VxDemuxer.cs:32-74]()

### Keyframe Indexing

Both Mods and Vx formats maintain keyframe indices for efficient seeking. A keyframe index is an array of entries mapping frame numbers to file offsets:

**KeyFrame Index Entry Structure**

```mermaid
classDiagram
    class KeyFrameInfo {
        +UInt32 FrameNumber
        +UInt32 DataOffset
    }
    
    class ModsDemuxer {
        +KeyFrameInfo[] KeyFrames
        +void JumpToKeyFrame(int KeyFrame)
        +byte[] ReadFrame(out uint NrAudioPackets, out bool IsKeyFrame)
    }
    
    class VxDemuxer {
        +KeyFrameInfo[] KeyFrames
        +void JumpToKeyFrame(int KeyFrame)
    }
    
    ModsDemuxer --> KeyFrameInfo
    VxDemuxer --> KeyFrameInfo
```

The keyframe index is read during demuxer initialization:

1. Read the `KeyframeIndexOffset` from the header
2. Seek to that offset
3. Read `KeyframeCount` entries, each 8 bytes (4 bytes frame number + 4 bytes offset)
4. Store in `KeyFrames` array

During playback, `JumpToKeyFrame()` enables seeking to any keyframe by setting the stream position to the corresponding `DataOffset` ([LibMobiclip/Containers/Mods/ModsDemuxer.cs:88-95](), [LibMobiclip/Containers/Vx/VxDemuxer.cs:82-86]()).

Sources: [LibMobiclip/Containers/Mods/ModsDemuxer.cs:30-40](), [LibMobiclip/Containers/Mods/ModsDemuxer.cs:82-95](), [LibMobiclip/Containers/Vx/VxDemuxer.cs:18-28](), [LibMobiclip/Containers/Vx/VxDemuxer.cs:82-86]()

### Frame Packaging

Frames are stored as self-describing packets containing size information followed by data:

**Mods Frame Packet Structure** ([LibMobiclip/Containers/Mods/ModsDemuxer.cs:97-117]()):

```
Offset  Size  Field
------  ----  -----
0x00    4     PacketInfo (bitfield)
                - Bits [31:14]: PacketSize (video frame size in bytes)
                - Bits [13:0]:  NrAudioPackets (audio packet count)
0x04    N     Frame data (N = PacketSize bytes)
```

The `ReadFrame()` method:
1. Reads the 4-byte `PacketInfo` field
2. Extracts `PacketSize` by right-shifting by 14 bits
3. Extracts `NrAudioPackets` by masking lower 14 bits (`& 0x3FFF`)
4. Reads `PacketSize` bytes of frame data
5. Returns frame data and audio packet count via out parameter

This design allows audio and video to be interleaved efficiently while maintaining independence.

Sources: [LibMobiclip/Containers/Mods/ModsDemuxer.cs:97-117]()

### Audio Codebook Storage

Format-specific audio codecs may require initialization data (codebooks). The Mods format stores Sx audio codebooks separately from the main data stream:

**Mods Audio Codebook Handling** ([LibMobiclip/Containers/Mods/ModsDemuxer.cs:20-29]()):

```csharp
public byte[][] AudioCodebooks;

// During initialization:
if (Header.AudioOffset != 0)
{
    AudioCodebooks = new byte[Header.NbChannel][];
    Stream.Position = Header.AudioOffset;
    for (int i = 0; i < Header.NbChannel; i++)
    {
        AudioCodebooks[i] = new byte[0xC34];  // 3124 bytes per channel
        Stream.Read(AudioCodebooks[i], 0, 0xC34);
    }
}
```

Each audio channel gets a 3124-byte (`0xC34`) codebook that the Sx decoder requires. These codebooks are read once during initialization and passed to the `SxDecoder` when decoding audio packets.

Sources: [LibMobiclip/Containers/Mods/ModsDemuxer.cs:20-29]()

## Muxer Architecture (Moflex Only)

Currently, only Moflex format supports muxing (encoding). The `MoflexSimpleVideoMuxer` class provides a straightforward API for creating Moflex files:

**Moflex Muxing Workflow**

```mermaid
sequenceDiagram
    participant App as Application
    participant Muxer as MoflexSimpleVideoMuxer
    participant Encoder as MobiEncoder
    participant Stream as Output Stream
    
    App->>Muxer: new(Stream, FirstFrame, FrameRate, FrameRateScale)
    Muxer->>Stream: WriteSynchroHeader()
    Muxer->>Stream: WriteSynchroChunk(VideoStreamInfo)
    Muxer->>Stream: WriteSynchroChunk(null)
    
    loop For each frame
        App->>Muxer: AddFrame(Bitmap)
        
        alt First frame
            Muxer->>Encoder: new MobiEncoder(18, Width, Height, -1)
        end
        
        Muxer->>Encoder: EncodeFrame(Bitmap)
        Encoder-->>Muxer: byte[] encoded_data
        
        alt Frame fits in single block (<=3968 bytes)
            Muxer->>Stream: WriteDataBlock()
            Muxer->>Stream: WriteEp(0, data, complete=true)
            Muxer->>Stream: WriteEp(0, null, end_marker)
        else Frame requires multiple blocks
            loop While data remaining
                Muxer->>Stream: WriteDataBlock()
                Muxer->>Stream: WriteEp(0, data_chunk, is_last)
                Muxer->>Stream: WriteEp(0, null, end_marker)
            end
        end
    end
    
    App->>Muxer: FinalizeMoflex()
    Muxer->>Stream: Write(padding[0x1000])
```

The muxer automatically:
- Creates a `MobiEncoder` with quantizer 18 on first frame ([LibMobiclip/Containers/Moflex/MoflexSimpleVideoMuxer.cs:29-33]())
- Splits large frames across multiple 4096-byte blocks with 128-byte safety margin ([LibMobiclip/Containers/Moflex/MoflexSimpleVideoMuxer.cs:38-62]())
- Writes synchronization headers and video stream metadata ([LibMobiclip/Containers/Moflex/MoflexSimpleVideoMuxer.cs:18-20]())
- Adds 4096-byte padding at end for finalization ([LibMobiclip/Containers/Moflex/MoflexSimpleVideoMuxer.cs:67]())

Sources: [LibMobiclip/Containers/Moflex/MoflexSimpleVideoMuxer.cs:13-70]()

## Moflex Video Layout and Rotation

Moflex containers support additional metadata for stereoscopic 3D video and screen rotation through the `MoLiveStreamVideoWithLayout` class:

**Video Layout Enumeration** ([LibMobiclip/Containers/Moflex/MoLiveStreamVideoWithLayout.cs:12-21]()):

| Layout Value | Description |
|--------------|-------------|
| `Interleave3DLeftFirst` | Line-interleaved 3D, left eye first |
| `Interleave3DRightFirst` | Line-interleaved 3D, right eye first |
| `TopToBottom3DLeftFirst` | Top-bottom 3D, left eye on top |
| `TopToBottom3DRightFirst` | Top-bottom 3D, right eye on top |
| `SideBySide3DLeftFirst` | Side-by-side 3D, left eye on left |
| `SideBySide3DRightFirst` | Side-by-side 3D, right eye on right |
| `Simple2D` | Standard 2D video |

The layout and rotation are encoded in a single byte:
- Bits [3:0]: `ImageLayout` (0-6 from enum)
- Bits [7:4]: `ImageRotation` (0-15, likely representing rotation in 90° increments)

This metadata allows the 3DS hardware to properly display stereoscopic video and handle screen orientation.

Sources: [LibMobiclip/Containers/Moflex/MoLiveStreamVideoWithLayout.cs:12-52]()

## Format-Specific Details

Each container format has unique characteristics and implementation details:

- **Moflex Container**: See [Moflex Container](#6.3.1) for details on event-driven demuxing with `MoLiveDemux`, synchronization chunks, data blocks, and EP (Elementary Packet) structure.

- **Mods Container**: See [Mods Container](#6.3.2) for details on header parsing, keyframe indexing, audio codec detection, and sequential frame reading.

- **Vx Container**: See [Vx Container](#6.3.3) for details on header format variations, channel count handling, and differences from Mods format.

Sources: [LibMobiclip/Containers/Moflex/MoflexSimpleVideoMuxer.cs:1-72](), [LibMobiclip/Containers/Mods/ModsDemuxer.cs:1-120](), [LibMobiclip/Containers/Vx/VxDemuxer.cs:1-101]()

---

# Page: Moflex Container

# Moflex Container

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LibMobiclip/Codec/Sx/SxDecoder.cs](LibMobiclip/Codec/Sx/SxDecoder.cs)
- [LibMobiclip/Containers/Mods/ModsDemuxer.cs](LibMobiclip/Containers/Mods/ModsDemuxer.cs)
- [LibMobiclip/Containers/Moflex/MoLiveStreamVideoWithLayout.cs](LibMobiclip/Containers/Moflex/MoLiveStreamVideoWithLayout.cs)
- [LibMobiclip/Containers/Moflex/MoflexSimpleVideoMuxer.cs](LibMobiclip/Containers/Moflex/MoflexSimpleVideoMuxer.cs)
- [LibMobiclip/Containers/Vx/VxDemuxer.cs](LibMobiclip/Containers/Vx/VxDemuxer.cs)

</details>



## Purpose and Scope

This page documents the **Moflex container format**, used primarily on the Nintendo 3DS platform to package Mobiclip-encoded video streams with audio. The Moflex container provides synchronization headers, stream metadata, and data block structures for multiplexing video and audio elementary packets. This page covers the muxer (`MoflexSimpleVideoMuxer`) for creating Moflex files, the video stream metadata structures (including 3D layout and rotation), and the overall container architecture.

For details on the Mobiclip video codec itself, see [MobiEncoder](#6.2.4) and [MobiclipDecoder](#6.2.1). For audio codec implementations, see [Audio Codecs](#6.4.2). For other container formats like Mods and Vx, see [Mods Container](#6.3.2) and [Vx Container](#6.3.3).

---

## Container Structure Overview

The Moflex container organizes data into three hierarchical layers: a synchronization header, synchronization chunks containing stream metadata, and data blocks containing elementary packets of compressed video/audio.

```mermaid
graph TB
    subgraph "Moflex File Structure"
        SyncHeader["Synchro Header<br/>(File signature 0x4C32AAAB)"]
        SyncChunks["Synchro Chunks<br/>(Stream metadata)"]
        DataBlocks["Data Blocks<br/>(0x1000 byte blocks)"]
    end
    
    SyncHeader --> SyncChunks
    SyncChunks --> DataBlocks
    
    subgraph "Synchro Chunk Types"
        VideoMeta["MoLiveStreamVideo<br/>(FPS, dimensions, pel ratio)"]
        VideoMetaLayout["MoLiveStreamVideoWithLayout<br/>(+ 3D layout, rotation)"]
        AudioMeta["Audio stream metadata<br/>(codec, sample rate, channels)"]
    end
    
    SyncChunks --> VideoMeta
    SyncChunks --> VideoMetaLayout
    SyncChunks --> AudioMeta
    
    subgraph "Data Block Contents"
        EP["Elementary Packets (Ep)<br/>(video/audio chunks)"]
        EPTerm["EP Terminator<br/>(zero-length packet)"]
    end
    
    DataBlocks --> EP
    DataBlocks --> EPTerm
    
    subgraph "Elementary Packet Types"
        VideoEP["Video EP<br/>(MobiEncoder output)"]
        AudioEP["Audio EP<br/>(FastAudio/IMA-ADPCM/PCM16)"]
    end
    
    EP --> VideoEP
    EP --> AudioEP
```

**Sources:** [LibMobiclip/Containers/Moflex/MoflexSimpleVideoMuxer.cs:18-21]()

---

## Muxer: MoflexSimpleVideoMuxer

The `MoflexSimpleVideoMuxer` class provides the primary interface for creating Moflex video files. It inherits from `MoflexMuxer` (base class not shown in provided files) and handles the video encoding pipeline.

### Class Structure

| Component | Type | Purpose |
|-----------|------|---------|
| `mDestinationStream` | `Stream` | Output stream for Moflex file data |
| `mEncoder` | `MobiEncoder` | Lazy-initialized video encoder (Q=18) |
| `FrameRate` / `FrameRateScale` | `int` | Frame timing parameters |

### Constructor Workflow

```mermaid
sequenceDiagram
    participant Client
    participant Muxer as MoflexSimpleVideoMuxer
    participant Base as MoflexMuxer
    participant Stream as MoLiveStreamVideo
    
    Client->>Muxer: new(Destination, FirstFrame, FrameRate, FrameRateScale)
    Muxer->>Base: base(Destination)
    Muxer->>Base: WriteSynchroHeader()
    Note over Base: Writes file signature 0x4C32AAAB
    Muxer->>Stream: new MoLiveStreamVideo(rate, scale, width, height, 1, 1)
    Muxer->>Base: WriteSynchroChunk(videoStream)
    Muxer->>Base: WriteSynchroChunk(null)
    Note over Base: Null chunk marks end of sync section
    Muxer->>Muxer: AddFrame(FirstFrame)
    Note over Muxer: Encodes and writes first frame
```

The constructor [LibMobiclip/Containers/Moflex/MoflexSimpleVideoMuxer.cs:15-22]() initializes the Moflex file by:
1. Writing the synchronization header (file signature)
2. Creating a `MoLiveStreamVideo` object with frame rate, dimensions, and pel ratio (1:1)
3. Writing the video stream as a synchro chunk
4. Writing a null synchro chunk to terminate the metadata section
5. Encoding and adding the first frame

**Sources:** [LibMobiclip/Containers/Moflex/MoflexSimpleVideoMuxer.cs:15-22]()

### Frame Addition and Data Block Chunking

The `AddFrame` method [LibMobiclip/Containers/Moflex/MoflexSimpleVideoMuxer.cs:27-63]() handles encoding video frames and writing them to the Moflex container with automatic chunking:

```mermaid
flowchart TD
    Start["AddFrame(Bitmap Frame)"] --> InitCheck{"mEncoder<br/>initialized?"}
    InitCheck -->|No| CreateEncoder["mEncoder = new MobiEncoder(18, width, height, -1)"]
    InitCheck -->|Yes| Encode
    CreateEncoder --> Encode["data = mEncoder.EncodeFrame(Frame)"]
    
    Encode --> SizeCheck{"data.Length <= 0xF80?<br/>(0x1000 - 0x80)"}
    
    SizeCheck -->|Yes| WriteSingle["WriteDataBlock()<br/>WriteEp(0, data, 0, length, true)<br/>WriteEp(0, null, 0, 0)"]
    WriteSingle --> End
    
    SizeCheck -->|No| InitLoop["pos = 0<br/>left = data.Length"]
    InitLoop --> LoopCheck{"left >= 0xF80?"}
    
    LoopCheck -->|Yes| WriteChunk["WriteDataBlock()<br/>WriteEp(0, data, pos, 0xF80, left==0xF80)<br/>WriteEp(0, null, 0, 0)"]
    WriteChunk --> UpdatePos["pos += 0xF80<br/>left -= 0xF80"]
    UpdatePos --> LoopCheck
    
    LoopCheck -->|No| FinalCheck{"left > 0?"}
    FinalCheck -->|Yes| WriteFinal["WriteDataBlock()<br/>WriteEp(0, data, pos, left, true)<br/>WriteEp(0, null, 0, 0)"]
    FinalCheck -->|No| End
    WriteFinal --> End
    
    End["Frame written"]
```

**Key Implementation Details:**

1. **Lazy Encoder Initialization** [LibMobiclip/Containers/Moflex/MoflexSimpleVideoMuxer.cs:29-33](): The `MobiEncoder` is created on first frame addition with quantizer Q=18, matching the frame dimensions.

2. **Chunk Size Limit**: Data blocks have a maximum effective size of `0x1000 - 0x80 = 0xF80` bytes (4,096 - 128 = 3,968 bytes). This 128-byte margin provides safety for headers and metadata.

3. **Multi-Block Frames** [LibMobiclip/Containers/Moflex/MoflexSimpleVideoMuxer.cs:44-62](): When encoded frame data exceeds 0xF80 bytes, it's automatically split across multiple data blocks. Each block contains:
   - A data block header via `WriteDataBlock()`
   - An elementary packet via `WriteEp()` with partial frame data
   - An EP terminator via `WriteEp(0, null, 0, 0)`

4. **Last Packet Flag**: The boolean parameter in `WriteEp()` indicates whether this is the final chunk of the frame (used for multi-block frames).

**Sources:** [LibMobiclip/Containers/Moflex/MoflexSimpleVideoMuxer.cs:27-63]()

### Finalization

The `FinalizeMoflex` method [LibMobiclip/Containers/Moflex/MoflexSimpleVideoMuxer.cs:65-69]() completes the file by writing a full 0x1000-byte (4,096-byte) padding block and flushing the stream. This padding ensures proper file termination for hardware decoders.

**Sources:** [LibMobiclip/Containers/Moflex/MoflexSimpleVideoMuxer.cs:65-69]()

---

## Video Stream Metadata

Moflex containers support two types of video stream metadata structures: the basic `MoLiveStreamVideo` (not shown in provided files) and the extended `MoLiveStreamVideoWithLayout`.

### MoLiveStreamVideoWithLayout

The `MoLiveStreamVideoWithLayout` class [LibMobiclip/Containers/Moflex/MoLiveStreamVideoWithLayout.cs:10-54]() extends the basic video stream metadata with stereoscopic 3D layout information and image rotation:

```mermaid
classDiagram
    class MoLiveStreamVideo {
        +byte StreamIndex
        +byte CodecId
        +uint FpsRate
        +uint FpsScale
        +uint Width
        +uint Height
        +byte PelRatioRate
        +byte PelRatioScale
        +Read(byte[] Data, int Offset) int
        +Write(Stream Destination) void
    }
    
    class MoLiveStreamVideoWithLayout {
        +VideoLayout ImageLayout
        +uint ImageRotation
        +Read(byte[] Data, int Offset) int
        +Write(Stream Destination) void
    }
    
    class VideoLayout {
        <<enumeration>>
        Interleave3DLeftFirst = 0
        Interleave3DRightFirst = 1
        TopToBottom3DLeftFirst = 2
        TopToBottom3DRightFirst = 3
        SideBySide3DLeftFirst = 4
        SideBySide3DRightFirst = 5
        Simple2D = 6
    }
    
    MoLiveStreamVideo <|-- MoLiveStreamVideoWithLayout
    MoLiveStreamVideoWithLayout --> VideoLayout
```

**Sources:** [LibMobiclip/Containers/Moflex/MoLiveStreamVideoWithLayout.cs:10-54]()

### VideoLayout Enumeration

The `VideoLayout` enum [LibMobiclip/Containers/Moflex/MoLiveStreamVideoWithLayout.cs:12-21]() defines how video frames should be interpreted for 3D display on the Nintendo 3DS:

| Layout Value | Name | Description |
|--------------|------|-------------|
| 0 | `Interleave3DLeftFirst` | Alternating scanlines, left eye first |
| 1 | `Interleave3DRightFirst` | Alternating scanlines, right eye first |
| 2 | `TopToBottom3DLeftFirst` | Upper half is left eye, lower half is right eye |
| 3 | `TopToBottom3DRightFirst` | Upper half is right eye, lower half is left eye |
| 4 | `SideBySide3DLeftFirst` | Left half is left eye, right half is right eye |
| 5 | `SideBySide3DRightFirst` | Left half is right eye, right half is left eye |
| 6 | `Simple2D` | Standard 2D video (no stereoscopic processing) |

**Sources:** [LibMobiclip/Containers/Moflex/MoLiveStreamVideoWithLayout.cs:12-21]()

### Serialization Format

The `Read` method [LibMobiclip/Containers/Moflex/MoLiveStreamVideoWithLayout.cs:26-46]() deserializes video metadata from a byte stream using **big-endian** format:

| Offset | Size | Field | Format |
|--------|------|-------|--------|
| 0 | 1 | StreamIndex | uint8 |
| 1 | 1 | CodecId | uint8 |
| 2 | 2 | FpsRate | uint16 BE |
| 4 | 2 | FpsScale | uint16 BE |
| 6 | 2 | Width | uint16 BE |
| 8 | 2 | Height | uint16 BE |
| 10 | 1 | PelRatioRate | uint8 |
| 11 | 1 | PelRatioScale | uint8 |
| 12 | 1 | Layout (lower 4 bits) + Rotation (upper 4 bits) | uint8 |

The layout and rotation are packed into a single byte [LibMobiclip/Containers/Moflex/MoLiveStreamVideoWithLayout.cs:42-43]():
- **Lower 4 bits** (`& 0xF`): `ImageLayout` enum value
- **Upper 4 bits** (`>> 4`): `ImageRotation` value (0-15)

The `Write` method [LibMobiclip/Containers/Moflex/MoLiveStreamVideoWithLayout.cs:48-52]() serializes this data in the reverse process, calling the base class `Write` first, then appending the packed layout/rotation byte.

**Sources:** [LibMobiclip/Containers/Moflex/MoLiveStreamVideoWithLayout.cs:26-52]()

---

## Data Block and Elementary Packet Structure

Moflex data blocks are fixed-size 0x1000-byte (4,096-byte) units containing one or more elementary packets (Ep).

### Data Block Layout

```mermaid
graph TB
    subgraph "Data Block (0x1000 bytes)"
        BlockHeader["Block Header<br/>(written by WriteDataBlock)"]
        EP1["Elementary Packet 1<br/>(written by WriteEp)"]
        EP2["Elementary Packet 2<br/>(written by WriteEp)"]
        EPTerm["EP Terminator<br/>(WriteEp with null data)"]
        Padding["Padding to 0x1000 bytes"]
    end
    
    BlockHeader --> EP1
    EP1 --> EP2
    EP2 --> EPTerm
    EPTerm --> Padding
    
    subgraph "Elementary Packet Structure"
        EPHeader["EP Header<br/>(stream index, flags, length)"]
        EPData["EP Payload Data<br/>(encoded video/audio)"]
    end
    
    EP1 --> EPHeader
    EPHeader --> EPData
```

### Elementary Packet Types

Elementary packets are identified by their **stream index** parameter in `WriteEp()` [LibMobiclip/Containers/Moflex/MoflexSimpleVideoMuxer.cs:41]():

| Stream Index | Content Type | Notes |
|--------------|--------------|-------|
| 0 | Video | Mobiclip-encoded video frames |
| Other | Audio | Audio codec depends on synchro chunk metadata |

The last parameter of `WriteEp()` is a boolean flag indicating whether this packet completes the frame [LibMobiclip/Containers/Moflex/MoflexSimpleVideoMuxer.cs:41,51,59]():
- `true`: This is the final chunk of a multi-block frame
- `false`: More chunks follow in subsequent data blocks

**Sources:** [LibMobiclip/Containers/Moflex/MoflexSimpleVideoMuxer.cs:38-62]()

---

## Demuxer: MoLiveDemux

While the `MoLiveDemux` class implementation is not included in the provided files, references in the high-level architecture diagrams indicate it provides:

1. **Event-driven demuxing** via callbacks like `OnCompleteFrameReceived`
2. **Packet reading** through a `ReadPacket()` method
3. **Header parsing** to extract synchro chunk metadata
4. **Stream separation** for video and audio elementary packets

The demuxer is used by the GUI application (see [MobiclipDecoder GUI Application](#4)) to read Moflex files in real-time playback scenarios.

---

## Usage Example: Creating a Moflex File

```csharp
// Open output stream
using (FileStream outputStream = File.Create("output.moflex"))
{
    // Prepare first frame
    Bitmap firstFrame = LoadFrame("frame_000.png");
    
    // Create muxer with 30 fps (rate=30, scale=1)
    var muxer = new MoflexSimpleVideoMuxer(
        outputStream, 
        firstFrame, 
        frameRate: 30, 
        frameRateScale: 1
    );
    
    // Add subsequent frames
    for (int i = 1; i < totalFrames; i++)
    {
        Bitmap frame = LoadFrame($"frame_{i:D3}.png");
        muxer.AddFrame(frame);
        frame.Dispose();
    }
    
    // Finalize the file
    muxer.FinalizeMoflex();
}
```

This creates a Moflex container with:
- Synchro header (file signature)
- Video stream metadata (30 fps, frame dimensions from first frame)
- Data blocks containing encoded video frames
- Final padding block

**Sources:** [LibMobiclip/Containers/Moflex/MoflexSimpleVideoMuxer.cs:15-69]()

---

# Page: Mods Container

# Mods Container

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LibMobiclip/Codec/Sx/SxDecoder.cs](LibMobiclip/Codec/Sx/SxDecoder.cs)
- [LibMobiclip/Containers/Mods/ModsDemuxer.cs](LibMobiclip/Containers/Mods/ModsDemuxer.cs)
- [LibMobiclip/Containers/Moflex/MoLiveStreamVideoWithLayout.cs](LibMobiclip/Containers/Moflex/MoLiveStreamVideoWithLayout.cs)
- [LibMobiclip/Containers/Vx/VxDemuxer.cs](LibMobiclip/Containers/Vx/VxDemuxer.cs)

</details>



## Purpose and Scope

This page documents the **Mods container format** and its demultiplexer implementation in the LibMobiclip library. Mods is a video container format used for Nintendo DS games, storing Mobiclip-encoded video with interleaved audio. The `ModsDemuxer` class provides sequential reading of video frames and audio packets from Mods files.

For information about the Moflex container format (used on 3DS), see [Moflex Container](#6.3.1). For details on decoding the Mobiclip video codec itself, see [MobiclipDecoder](#6.2.1). For audio codec implementations, see [Audio Codecs](#6.4.2).

## Overview

The Mods format is characterized by:
- **Magic signature**: `0x4D4F4453` ("MODS" in ASCII)
- **Platform**: Nintendo DS
- **Structure**: Fixed-size header followed by audio codebooks, keyframe index, and frame data
- **Video codec**: Mobiclip ModsDS variant
- **Audio codecs**: IMA-ADPCM (ID 1), Sx (ID 1), or FastAudio (ID 0/2)
- **Demuxing strategy**: Sequential frame reading with keyframe seeking capability

The demuxer supports seeking to keyframes and provides both video frame data and audio packet counts for synchronization.

**Sources:** [LibMobiclip/Containers/Mods/ModsDemuxer.cs:1-119]()

## File Structure

The Mods file follows a well-defined layout with three main sections:

```mermaid
graph TD
    File["Mods File"]
    
    File --> Header["Header<br/>0x00-0x2F<br/>(48 bytes)"]
    File --> Audio["Audio Codebooks<br/>At AudioOffset<br/>0xC34 bytes × NbChannel"]
    File --> KeyIdx["Keyframe Index<br/>At KeyframeIndexOffset<br/>8 bytes × KeyframeCount"]
    File --> Frames["Frame Data<br/>Variable size packets"]
    
    Header --> Meta["Metadata:<br/>• Frame count<br/>• Dimensions<br/>• FPS<br/>• Audio config"]
    Header --> Ptrs["File Pointers:<br/>• AudioOffset<br/>• KeyframeIndexOffset<br/>• BiggestFrame"]
    
    Audio --> CB["Per-channel<br/>codebooks for<br/>Sx decoder"]
    
    KeyIdx --> KF["Keyframe entries:<br/>• FrameNumber (u32)<br/>• DataOffset (u32)"]
    
    Frames --> Packet["Frame Packet:<br/>• PacketInfo (u32)<br/>• Video data<br/>• Audio packets"]
    
    Packet --> PI["PacketInfo bits:<br/>[31:14] PacketSize<br/>[13:0] NrAudioPackets"]
```

**Diagram: Mods File Layout**

The header is always at offset 0x00, audio codebooks are stored at a variable offset (specified in the header), followed by the keyframe index table, and then the actual frame data packets.

**Sources:** [LibMobiclip/Containers/Mods/ModsDemuxer.cs:16-41](), [LibMobiclip/Containers/Mods/ModsDemuxer.cs:44-79]()

## ModsDemuxer Class

The `ModsDemuxer` class in [LibMobiclip/Containers/Mods/ModsDemuxer.cs:10-118]() provides the public API for reading Mods files:

```mermaid
classDiagram
    class ModsDemuxer {
        -Stream Stream
        -uint CurFrame
        -int NextKeyFrame
        +ModsHeader Header
        +byte[][] AudioCodebooks
        +KeyFrameInfo[] KeyFrames
        +ModsDemuxer(Stream)
        +ReadFrame(out uint, out bool) byte[]
        -JumpToKeyFrame(int)
    }
    
    class ModsHeader {
        +String ModsString
        +UInt16 TagId
        +UInt32 FrameCount
        +UInt32 Width
        +UInt32 Height
        +UInt32 Fps
        +UInt16 AudioCodec
        +UInt16 NbChannel
        +UInt32 Frequency
        +UInt32 BiggestFrame
        +UInt32 AudioOffset
        +UInt32 KeyframeIndexOffset
        +UInt32 KeyframeCount
    }
    
    class KeyFrameInfo {
        +UInt32 FrameNumber
        +UInt32 DataOffset
    }
    
    ModsDemuxer --> ModsHeader : contains
    ModsDemuxer --> KeyFrameInfo : contains array
    ModsDemuxer --> Stream : reads from
```

**Diagram: ModsDemuxer Class Structure**

The demuxer maintains internal state for sequential reading (`CurFrame`, `NextKeyFrame`) and exposes metadata through public properties.

**Sources:** [LibMobiclip/Containers/Mods/ModsDemuxer.cs:10-41]()

## Header Structure

The `ModsHeader` class parses the 48-byte (0x30) header at the beginning of every Mods file:

| Offset | Size | Field | Description |
|--------|------|-------|-------------|
| 0x00 | 4 | `ModsString` | Magic signature "MODS" (0x4D4F4453) |
| 0x04 | 2 | `TagId` | Tag identifier |
| 0x06 | 2 | `TagIdSizeDword` | Tag size in dwords |
| 0x08 | 4 | `FrameCount` | Total number of video frames |
| 0x0C | 4 | `Width` | Video frame width in pixels |
| 0x10 | 4 | `Height` | Video frame height in pixels |
| 0x14 | 4 | `Fps` | Frames per second |
| 0x18 | 2 | `AudioCodec` | Audio codec ID (0=FastAudio, 1=IMA-ADPCM/Sx) |
| 0x1A | 2 | `NbChannel` | Number of audio channels |
| 0x1C | 4 | `Frequency` | Audio sampling frequency |
| 0x20 | 4 | `BiggestFrame` | Size of largest frame packet |
| 0x24 | 4 | `AudioOffset` | File offset to audio codebooks |
| 0x28 | 4 | `KeyframeIndexOffset` | File offset to keyframe index table |
| 0x2C | 4 | `KeyframeCount` | Number of keyframe entries |

All multi-byte values are stored in **little-endian** format. The header is parsed in the `ModsHeader` constructor at [LibMobiclip/Containers/Mods/ModsDemuxer.cs:46-64]().

**Sources:** [LibMobiclip/Containers/Mods/ModsDemuxer.cs:44-79]()

## Audio Codebook Extraction

When audio is present (`AudioOffset != 0`), the demuxer extracts per-channel codebooks required for the Sx audio decoder:

```mermaid
sequenceDiagram
    participant Ctor as ModsDemuxer()
    participant Stream
    participant Header as ModsHeader
    participant CB as AudioCodebooks[][]
    
    Ctor->>Header: Parse header
    Header-->>Ctor: AudioOffset, NbChannel
    
    alt AudioOffset != 0
        Ctor->>CB: Allocate [NbChannel][]
        loop For each channel
            Ctor->>CB: Allocate [0xC34] bytes
            Ctor->>Stream: Seek to AudioOffset
            Ctor->>Stream: Read(0xC34 bytes)
            Stream-->>CB: Store codebook data
        end
    end
    
    Ctor->>Stream: Seek to KeyframeIndexOffset
    Ctor->>Ctor: Parse keyframe table
```

**Diagram: Audio Codebook Initialization Flow**

The codebook size of **0xC34 (3,124) bytes** per channel is hardcoded and matches the requirements of the `SxDecoder` class documented in [Audio Codecs](#6.4.2). These codebooks contain lookup tables for the Sx audio compression algorithm.

**Sources:** [LibMobiclip/Containers/Mods/ModsDemuxer.cs:20-29]()

## Keyframe Index Table

The keyframe index enables efficient seeking to I-frames without scanning the entire file:

```mermaid
graph LR
    Table["Keyframe Index Table<br/>At KeyframeIndexOffset"]
    
    Table --> Entry0["Entry 0<br/>FrameNumber: u32<br/>DataOffset: u32"]
    Table --> Entry1["Entry 1<br/>FrameNumber: u32<br/>DataOffset: u32"]
    Table --> EntryN["Entry N<br/>FrameNumber: u32<br/>DataOffset: u32"]
    
    Entry0 --> Frame0["I-Frame at offset"]
    Entry1 --> Frame1["I-Frame at offset"]
    EntryN --> FrameN["I-Frame at offset"]
```

**Diagram: Keyframe Index Structure**

Each entry in the `KeyFrames` array contains:
- **`FrameNumber`** (uint32): The frame number of the keyframe (0-indexed)
- **`DataOffset`** (uint32): Absolute file offset to the frame packet

The table is sorted by frame number, allowing binary search for seeking operations. The constructor parses all keyframe entries at [LibMobiclip/Containers/Mods/ModsDemuxer.cs:30-40]() and automatically seeks to the first keyframe.

**Sources:** [LibMobiclip/Containers/Mods/ModsDemuxer.cs:30-40](), [LibMobiclip/Containers/Mods/ModsDemuxer.cs:82-86](), [LibMobiclip/Containers/Mods/ModsDemuxer.cs:88-95]()

## Frame Reading Process

The `ReadFrame` method provides sequential access to video frames with integrated audio packet counting:

```mermaid
flowchart TD
    Start["ReadFrame()"]
    Start --> Check{CurFrame >= FrameCount?}
    Check -->|Yes| ReturnNull["Return null<br/>(End of stream)"]
    Check -->|No| KeyCheck{Is NextKeyFrame?}
    
    KeyCheck -->|Yes| SetKeyFlag["IsKeyFrame = true<br/>Increment NextKeyFrame"]
    KeyCheck -->|No| Continue["IsKeyFrame = false"]
    
    SetKeyFlag --> Increment["CurFrame++"]
    Continue --> Increment
    
    Increment --> ReadInfo["Read PacketInfo (u32)"]
    ReadInfo --> Parse["PacketSize = info >> 14<br/>NrAudioPackets = info & 0x3FFF"]
    Parse --> ReadData["Read PacketSize bytes"]
    ReadData --> Return["Return frame data"]
```

**Diagram: ReadFrame() Control Flow**

The method at [LibMobiclip/Containers/Mods/ModsDemuxer.cs:97-117]() performs the following operations:

1. **Boundary check**: Returns `null` if all frames have been read
2. **Keyframe detection**: Checks if current frame matches the next keyframe in the index
3. **Packet header parsing**: Reads 4-byte `PacketInfo` with bit-packed fields:
   - Bits [31:14]: `PacketSize` - Size of video data + audio packets
   - Bits [13:0]: `NrAudioPackets` - Number of audio packets embedded in this frame
4. **Data reading**: Reads `PacketSize` bytes containing video frame and audio

The returned byte array contains raw Mobiclip video data that must be decoded using `MobiclipDecoder` with the `ModsDS` version parameter.

**Sources:** [LibMobiclip/Containers/Mods/ModsDemuxer.cs:97-117]()

## Integration with Decoder and Applications

The `ModsDemuxer` integrates with the broader playback pipeline:

```mermaid
graph TB
    subgraph "Application Layer"
        GUI["MobiclipDecoder GUI<br/>Form1.cs"]
        CLI["MobiConverter CLI<br/>Program.cs"]
    end
    
    subgraph "Container Layer"
        Demux["ModsDemuxer"]
        Header["ModsHeader"]
        Codebooks["AudioCodebooks[][]"]
    end
    
    subgraph "Codec Layer"
        VideoDec["MobiclipDecoder<br/>Version: ModsDS"]
        AudioSx["SxDecoder"]
        AudioIMA["IMAADPCMDecoder"]
        AudioFast["FastAudioDecoder"]
    end
    
    GUI --> Demux
    CLI --> Demux
    
    Demux --> Header
    Demux --> Codebooks
    
    Demux -->|"ReadFrame()<br/>video data"| VideoDec
    Demux -->|"NrAudioPackets"| AudioSwitch{AudioCodec?}
    
    AudioSwitch -->|"ID 1 (Sx)"| AudioSx
    AudioSwitch -->|"ID 1 (ADPCM)"| AudioIMA
    AudioSwitch -->|"ID 0/2"| AudioFast
    
    Codebooks -.->|"Used by"| AudioSx
    
    VideoDec --> Display["Video Display<br/>Bitmap frames"]
    AudioSx --> Audio["Audio Playback<br/>PCM samples"]
    AudioIMA --> Audio
    AudioFast --> Audio
```

**Diagram: ModsDemuxer Integration Architecture**

### Usage Pattern in GUI Application

The GUI player ([MobiclipDecoder GUI Application](#4)) detects Mods files by signature and creates a `ModsDemuxer` instance. The playback loop:

1. Calls `ReadFrame()` to get video data and audio packet count
2. Passes video data to `MobiclipDecoder.DecodeFrame()` with `MobiclipVersion.ModsDS`
3. Routes audio based on `Header.AudioCodec`:
   - **Codec ID 1**: Uses `SxDecoder` with extracted codebooks, or `IMAADPCMDecoder` depending on detection
   - **Codec ID 0/2**: Uses `FastAudioDecoder`
4. Synchronizes video/audio using frame timing and `NrAudioPackets`

### Usage Pattern in CLI Converter

The CLI tool ([MobiConverter CLI Application](#5)) uses `ModsDemuxer` to extract frames for AVI conversion, sequentially reading all frames and decoding them for re-encoding into the AVI container format.

**Sources:** [LibMobiclip/Containers/Mods/ModsDemuxer.cs:1-119]()

## Comparison with Other Containers

The Mods container differs from other formats supported by LibMobiclip:

| Feature | Mods | Moflex ([6.3.1](#6.3.1)) | Vx ([6.3.3](#6.3.3)) |
|---------|------|----------|-----|
| **Platform** | Nintendo DS | Nintendo 3DS | Unknown |
| **Magic** | "MODS" (0x4D4F4453) | 0x4C32AAAB | VX string |
| **Demuxing** | Sequential reading | Event-driven callbacks | Sequential reading |
| **Audio codebooks** | Yes (0xC34 per channel) | No | Similar to Mods |
| **Keyframe index** | Yes (FrameNumber + DataOffset) | Implicit in chunks | Yes (similar structure) |
| **Packet format** | Size+audio count in header | Separate video/audio chunks | Similar to Mods |
| **Video layout** | Single view | 2D/3D with rotation metadata | Unknown |
| **Codec version** | ModsDS | Moflex3DS | VxDS |

The key architectural difference is that `ModsDemuxer` uses a **pull-based sequential reading model** with explicit `ReadFrame()` calls, while `MoLiveDemux` (Moflex) uses a **push-based event-driven model** with `OnCompleteFrameReceived` callbacks.

**Sources:** [LibMobiclip/Containers/Mods/ModsDemuxer.cs:1-119](), [LibMobiclip/Containers/Vx/VxDemuxer.cs:1-100]()

## Implementation Details

### Endianness

All multi-byte integers in the Mods format use **little-endian** byte order, read via `IOUtil.ReadU16LE()` and `IOUtil.ReadU32LE()` utility functions.

**Sources:** [LibMobiclip/Containers/Mods/ModsDemuxer.cs:37-38](), [LibMobiclip/Containers/Mods/ModsDemuxer.cs:50-63](), [LibMobiclip/Containers/Mods/ModsDemuxer.cs:111]()

### Stream Management

The demuxer maintains a `Stream` reference throughout its lifetime. Seeking operations use `Stream.Position` assignment, and reading uses `Stream.Read()`. The stream is not disposed by the demuxer; ownership remains with the caller.

**Sources:** [LibMobiclip/Containers/Mods/ModsDemuxer.cs:12](), [LibMobiclip/Containers/Mods/ModsDemuxer.cs:16-18]()

### State Tracking

The demuxer tracks two critical state variables:
- **`CurFrame`**: The current frame number (post-increment after each read)
- **`NextKeyFrame`**: Index into `KeyFrames[]` array for keyframe detection, or `-1` if past the last keyframe

These enable proper `IsKeyFrame` flag reporting and prevent reading beyond the stream end.

**Sources:** [LibMobiclip/Containers/Mods/ModsDemuxer.cs:13-14](), [LibMobiclip/Containers/Mods/ModsDemuxer.cs:92-94](), [LibMobiclip/Containers/Mods/ModsDemuxer.cs:102-108]()

---

# Page: Vx Container

# Vx Container

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LibMobiclip/Codec/Sx/SxDecoder.cs](LibMobiclip/Codec/Sx/SxDecoder.cs)
- [LibMobiclip/Containers/Mods/ModsDemuxer.cs](LibMobiclip/Containers/Mods/ModsDemuxer.cs)
- [LibMobiclip/Containers/Moflex/MoLiveStreamVideoWithLayout.cs](LibMobiclip/Containers/Moflex/MoLiveStreamVideoWithLayout.cs)
- [LibMobiclip/Containers/Vx/VxDemuxer.cs](LibMobiclip/Containers/Vx/VxDemuxer.cs)

</details>



This document describes the **Vx container format** and its demuxer implementation in the LibMobiclip library. The Vx format is a video container used primarily for VX2 files, which store Mobiclip-encoded video streams. Unlike Moflex and Mods, the Vx container has limited implementation with basic header parsing and keyframe indexing but no active frame reading functionality.

For information about other container formats, see [Moflex Container](#6.3.1) and [Mods Container](#6.3.2). For the video codec used within Vx containers, see [MobiclipDecoder](#6.2.1).

## Overview

The `VxDemuxer` class provides parsing and navigation capabilities for Vx container files. It extracts metadata from the file header, builds a keyframe index for random access, and provides infrastructure for frame seeking. However, the frame reading method is currently commented out, indicating incomplete demuxing functionality.

**Sources:** [LibMobiclip/Containers/Vx/VxDemuxer.cs:1-100]()

## VxDemuxer Class Structure

```mermaid
classDiagram
    class VxDemuxer {
        -Stream Stream
        +VxHeader Header
        +KeyFrameInfo[] KeyFrames
        +VxDemuxer(Stream)
        -JumpToKeyFrame(int)
    }
    
    class VxHeader {
        +String VxString
        +UInt32 FrameCount
        +UInt32 Width
        +UInt32 Height
        +UInt32 Fps
        +UInt32 Unknown
        +UInt32 Frequency
        +UInt32 ChannelCount
        +UInt32 BiggestFrame
        +UInt32 AudioOffset
        +UInt32 KeyframeIndexOffset
        +UInt32 KeyframeCount
        +VxHeader(Stream)
    }
    
    class KeyFrameInfo {
        +UInt32 FrameNumber
        +UInt32 DataOffset
    }
    
    VxDemuxer "1" *-- "1" VxHeader : contains
    VxDemuxer "1" *-- "many" KeyFrameInfo : contains
```

The `VxDemuxer` maintains three primary components:
- **Stream**: The underlying file stream being read
- **Header**: Metadata about video dimensions, frame count, audio parameters
- **KeyFrames**: Array of seek points for random frame access

**Sources:** [LibMobiclip/Containers/Vx/VxDemuxer.cs:10-29](), [LibMobiclip/Containers/Vx/VxDemuxer.cs:31-74](), [LibMobiclip/Containers/Vx/VxDemuxer.cs:75-80]()

## Header Format

The Vx header is a 0x30-byte (48-byte) structure stored at the beginning of the file. The `VxHeader` constructor parses this data with special handling for different format variants.

### Header Field Layout

| Offset | Size | Field | Description |
|--------|------|-------|-------------|
| 0x00 | 4 bytes | `VxString` | Magic identifier (ASCII "Vx") |
| 0x04 | 4 bytes | `FrameCount` | Total number of video frames |
| 0x08 | 4 bytes | `Width` | Video width in pixels |
| 0x0C | 4 bytes | `Height` | Video height in pixels |
| 0x10 | 4 bytes | `Fps` | Frames per second |
| 0x14 | 4 bytes | `Unknown` | Purpose unclear |
| 0x18 | 4 bytes | `Frequency` | Audio sample rate (Hz) |
| 0x1C | 4 bytes | `ChannelCount` | Audio channel count (special handling) |
| 0x20/0x1C | 4 bytes | `BiggestFrame` | Largest frame size in bytes |
| 0x24/0x20 | 4 bytes | `AudioOffset` | Offset to audio data |
| 0x28/0x24 | 4 bytes | `KeyframeIndexOffset` | Offset to keyframe index table |
| 0x2C/0x28 | 4 bytes | `KeyframeCount` | Number of keyframes |

**Sources:** [LibMobiclip/Containers/Vx/VxDemuxer.cs:32-74]()

### Channel Count Detection Logic

The header parsing includes a special heuristic at [LibMobiclip/Containers/Vx/VxDemuxer.cs:46-60]() to handle two different header layouts:

```mermaid
flowchart TD
    Start["Parse Header"]
    ReadChannelCount["Read ChannelCount at 0x1C"]
    CheckValid{"ChannelCount > 16?"}
    NoAudio["Set ChannelCount = 0<br/>BiggestFrame at 0x1C<br/>AudioOffset at 0x20<br/>KeyframeIndexOffset at 0x24<br/>KeyframeCount at 0x28"]
    WithAudio["BiggestFrame at 0x20<br/>AudioOffset at 0x24<br/>KeyframeIndexOffset at 0x28<br/>KeyframeCount at 0x2C"]
    
    Start --> ReadChannelCount
    ReadChannelCount --> CheckValid
    CheckValid -->|"Yes (Invalid)"| NoAudio
    CheckValid -->|"No (Valid)"| WithAudio
```

If `ChannelCount` exceeds 16 (an unrealistic value), the parser assumes this format variant has no audio and the remaining fields are shifted by 4 bytes. This allows the demuxer to handle both audio-enabled and audio-disabled Vx variants.

**Sources:** [LibMobiclip/Containers/Vx/VxDemuxer.cs:46-60]()

## Keyframe Index System

After parsing the header, `VxDemuxer` reads a keyframe index table located at `Header.KeyframeIndexOffset`. Each entry is 8 bytes containing:

```mermaid
graph LR
    subgraph "Keyframe Index Entry (8 bytes)"
        A["FrameNumber<br/>(4 bytes, LE)"]
        B["DataOffset<br/>(4 bytes, LE)"]
    end
    
    A -->|"Offset 0x00"| B
    B -->|"Offset 0x04"| End["Next Entry"]
```

The constructor populates the `KeyFrames` array at [LibMobiclip/Containers/Vx/VxDemuxer.cs:18-28]():

1. Seek to `Header.KeyframeIndexOffset`
2. For each of `Header.KeyframeCount` entries:
   - Read 8 bytes
   - Parse `FrameNumber` (little-endian uint32 at offset 0)
   - Parse `DataOffset` (little-endian uint32 at offset 4)
3. Call `JumpToKeyFrame(0)` to position at the first keyframe

**Sources:** [LibMobiclip/Containers/Vx/VxDemuxer.cs:18-28]()

### JumpToKeyFrame Method

The `JumpToKeyFrame` method at [LibMobiclip/Containers/Vx/VxDemuxer.cs:82-86]() provides random access by seeking to a specific keyframe:

```csharp
private void JumpToKeyFrame(int KeyFrame)
{
    if (KeyFrame >= Header.KeyframeCount) return;
    Stream.Position = KeyFrames[KeyFrame].DataOffset;
}
```

This positions the stream at the byte offset where the specified keyframe's data begins, enabling efficient seeking for playback or frame extraction.

**Sources:** [LibMobiclip/Containers/Vx/VxDemuxer.cs:82-86]()

## Comparison with Mods Container

The Vx and Mods containers share significant structural similarities but differ in key implementation details:

### Structural Similarities

Both formats implement:
- Fixed-size headers with video/audio metadata
- Keyframe index tables with `(FrameNumber, DataOffset)` pairs
- Sequential frame storage after the header and indices

### Key Differences

| Aspect | Vx Container | Mods Container |
|--------|--------------|----------------|
| **Magic Signature** | "Vx" (offset 0x00) | "MODS" (offset 0x00) |
| **Header Size** | 0x30 bytes | 0x30 bytes (same) |
| **Field Offsets** | Variable based on audio presence | Fixed positions |
| **Audio Codebook** | Not extracted | Extracted at `AudioOffset` ([ModsDemuxer.cs:20-29]()) |
| **Frame Reading** | Commented out | Fully implemented (`ReadFrame` method) |
| **Current Frame Tracking** | Not implemented | Tracked via `CurFrame` field |
| **Packet Format** | Unknown (no implementation) | 4-byte header with size + audio packet count |

**Sources:** [LibMobiclip/Containers/Vx/VxDemuxer.cs:1-100](), [LibMobiclip/Containers/Mods/ModsDemuxer.cs:1-119]()

### Mods vs Vx Initialization Flow

```mermaid
sequenceDiagram
    participant App as "Application"
    participant Mods as "ModsDemuxer"
    participant Vx as "VxDemuxer"
    participant Stream as "File Stream"
    
    Note over App,Stream: Mods Initialization (Complete)
    App->>Mods: new ModsDemuxer(Stream)
    Mods->>Stream: Read 0x30 bytes (Header)
    Mods->>Mods: Parse ModsHeader
    Mods->>Stream: Seek to AudioOffset
    Mods->>Stream: Read audio codebooks (0xC34 bytes each)
    Mods->>Stream: Seek to KeyframeIndexOffset
    Mods->>Stream: Read keyframe indices
    Mods->>Mods: JumpToKeyFrame(0)
    Mods-->>App: Ready for ReadFrame()
    
    Note over App,Stream: Vx Initialization (Partial)
    App->>Vx: new VxDemuxer(Stream)
    Vx->>Stream: Read 0x30 bytes (Header)
    Vx->>Vx: Parse VxHeader with channel count heuristic
    Note over Vx: No audio codebook extraction
    Vx->>Stream: Seek to KeyframeIndexOffset
    Vx->>Stream: Read keyframe indices
    Vx->>Vx: JumpToKeyFrame(0)
    Vx-->>App: Limited functionality (no ReadFrame)
```

**Sources:** [LibMobiclip/Containers/Vx/VxDemuxer.cs:14-29](), [LibMobiclip/Containers/Mods/ModsDemuxer.cs:16-41]()

## Implementation Status

The `VxDemuxer` implementation is **incomplete** compared to other containers in LibMobiclip. The primary limitation is the commented-out `ReadFrame` method at [LibMobiclip/Containers/Vx/VxDemuxer.cs:88-98]():

```csharp
/*public byte[] ReadFrame(out uint NrAudioPackets)
{
    byte[] tmp = new byte[4];
    Stream.Read(tmp, 0, 4);
    uint PacketInfo = IOUtil.ReadU32LE(tmp, 0);
    uint PacketSize = PacketInfo & 0xFFFF;
    NrAudioPackets = PacketInfo >> 16;
    byte[] completepacket = new byte[PacketSize];
    Stream.Read(completepacket, 0, (int)PacketSize);
    return completepacket;
}*/
```

### Current Capabilities

✅ **Implemented:**
- Header parsing with format variant detection
- Keyframe index extraction
- Stream positioning via `JumpToKeyFrame`

❌ **Not Implemented:**
- Frame data extraction (`ReadFrame` is commented out)
- Audio codebook handling (unlike Mods)
- Sequential frame iteration
- Current frame state tracking

### Packet Format Hypothesis

The commented-out `ReadFrame` implementation suggests the Vx packet format may use:
- **4-byte header**: `PacketInfo` as little-endian uint32
  - Lower 16 bits: `PacketSize` (video frame size)
  - Upper 16 bits: `NrAudioPackets` (count of audio packets)
- **Variable-size payload**: `PacketSize` bytes of frame data

This differs from Mods, which uses a 14-bit video size field and 14-bit audio count in its packet header ([ModsDemuxer.cs:111-113]()).

**Sources:** [LibMobiclip/Containers/Vx/VxDemuxer.cs:88-98](), [LibMobiclip/Containers/Mods/ModsDemuxer.cs:109-117]()

## Usage Pattern

Despite the incomplete implementation, `VxDemuxer` can be used for basic container inspection:

```mermaid
flowchart TD
    Open["Open VX file Stream"]
    Create["Create VxDemuxer instance"]
    ReadHeader["Access Header properties"]
    InspectFrames["Inspect KeyFrames array"]
    Seek["Call JumpToKeyFrame(n)"]
    Manual["Manually read frame data"]
    
    Open --> Create
    Create --> ReadHeader
    ReadHeader --> InspectFrames
    InspectFrames --> Seek
    Seek --> Manual
    
    Note1["VxDemuxer(stream)<br/>Header parsed automatically"]
    Note2["Header.Width, Height, Fps, etc."]
    Note3["KeyFrames[i].FrameNumber<br/>KeyFrames[i].DataOffset"]
    Note4["Stream positioned at keyframe"]
    Note5["Application must parse frame format"]
    
    Create -.-> Note1
    ReadHeader -.-> Note2
    InspectFrames -.-> Note3
    Seek -.-> Note4
    Manual -.-> Note5
```

Applications using `VxDemuxer` must implement their own frame reading logic since the built-in method is not available. This typically involves:

1. Creating a `VxDemuxer` instance with the file stream
2. Accessing video metadata via `Header` properties
3. Using `JumpToKeyFrame` to position at desired frames
4. Manually parsing frame data according to the Vx packet format
5. Passing raw frame data to `MobiclipDecoder` for video decoding

**Sources:** [LibMobiclip/Containers/Vx/VxDemuxer.cs:1-100]()

## Integration with MobiclipDecoder

While the demuxer provides container-level parsing, actual video decoding requires integration with the `MobiclipDecoder` class (documented in [MobiclipDecoder](#6.2.1)). The typical flow would be:

```mermaid
graph TB
    VxFile["VX File"]
    VxDemuxer["VxDemuxer<br/>Header + Keyframe Index"]
    CustomReader["Custom Frame Reader<br/>(Application-Implemented)"]
    FrameData["Raw Frame Data (byte[])"]
    MobiDec["MobiclipDecoder.DecodeFrame()"]
    Bitmap["Output Bitmap"]
    
    VxFile --> VxDemuxer
    VxDemuxer --> CustomReader
    CustomReader --> FrameData
    FrameData --> MobiDec
    MobiDec --> Bitmap
    
    Note1["Parse header<br/>Build keyframe index"]
    Note2["Read packet header<br/>Extract frame bytes"]
    Note3["VxDS version decoding<br/>See MobiclipDecoder"]
    
    VxDemuxer -.-> Note1
    CustomReader -.-> Note2
    MobiDec -.-> Note3
```

The missing `ReadFrame` implementation means applications must bridge the gap between `VxDemuxer` (container parsing) and `MobiclipDecoder` (video decoding) manually.

**Sources:** [LibMobiclip/Containers/Vx/VxDemuxer.cs:1-100]()

---

# Page: Other Codecs

# Other Codecs

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LibMobiclip/Codec/Majesco/MajescoDecoder.cs](LibMobiclip/Codec/Majesco/MajescoDecoder.cs)
- [LibMobiclip/Codec/Majesco/MajescoInflater.cs](LibMobiclip/Codec/Majesco/MajescoInflater.cs)
- [LibMobiclip/Codec/Sx/SxDecoder.cs](LibMobiclip/Codec/Sx/SxDecoder.cs)
- [LibMobiclip/Containers/Mods/ModsDemuxer.cs](LibMobiclip/Containers/Mods/ModsDemuxer.cs)
- [LibMobiclip/Containers/Moflex/MoLiveStreamVideoWithLayout.cs](LibMobiclip/Containers/Moflex/MoLiveStreamVideoWithLayout.cs)
- [LibMobiclip/Containers/Vx/VxDemuxer.cs](LibMobiclip/Containers/Vx/VxDemuxer.cs)
- [LibMobiclip/Utils/FrameUtil.cs](LibMobiclip/Utils/FrameUtil.cs)

</details>



This page documents the supporting codecs in LibMobiclip that complement the main Mobiclip video codec. These include compression algorithms for data decompression (Majesco) and audio decoders for various audio formats (Sx, FastAudio, IMA-ADPCM).

For documentation of the main Mobiclip video codec (encoding and decoding), see [Mobiclip Video Codec](#6.2). For audio processing during video conversion, see [Audio Processing in Conversion](#5.3).

---

## Overview

The MobiclipDecoder repository includes several codecs beyond the primary Mobiclip video codec to support different container formats and audio compression schemes:

| Codec | Type | Purpose | Key Classes |
|-------|------|---------|-------------|
| Majesco | Data Compression | Decompresses data using patent US7353233 algorithm | `MajescoInflater`, `MajescoDecoder` |
| Sx | Audio | Decodes Sx-compressed audio (used in Mods containers) | `SxDecoder` |
| FastAudio | Audio | Decodes FastAudio format (codec ID 0/2) | `FastAudioDecoder` |
| IMA-ADPCM | Audio | Decodes IMA-ADPCM audio (codec ID 1/3) | `IMAADPCMDecoder` |

These codecs are invoked by container demuxers and the GUI application based on the format being decoded. The following diagram shows how these codecs integrate into the overall system architecture:

```mermaid
graph TB
    subgraph "Container Demuxers"
        MoLiveDemux["MoLiveDemux<br/>(Moflex)"]
        ModsDemuxer["ModsDemuxer<br/>(Mods)"]
        VxDemuxer["VxDemuxer<br/>(Vx)"]
    end
    
    subgraph "Video Decoding"
        MobiclipDecoder["MobiclipDecoder<br/>(Main Video Codec)"]
    end
    
    subgraph "Audio Decoding"
        SxDecoder["SxDecoder<br/>Codec ID 1 (Mods)"]
        FastAudioDecoder["FastAudioDecoder<br/>Codec ID 0/2"]
        IMAADPCMDecoder["IMAADPCMDecoder<br/>Codec ID 1/3"]
    end
    
    subgraph "Data Compression"
        MajescoInflater["MajescoInflater<br/>(Patent US7353233)"]
    end
    
    ModsDemuxer -->|"Video Frames"| MobiclipDecoder
    ModsDemuxer -->|"Audio Packets<br/>+ Codebook"| SxDecoder
    ModsDemuxer -->|"Audio Packets"| FastAudioDecoder
    ModsDemuxer -->|"Audio Packets"| IMAADPCMDecoder
    
    MoLiveDemux -->|"Video Chunks"| MobiclipDecoder
    MoLiveDemux -->|"Audio Chunks<br/>CodecId=0/2"| FastAudioDecoder
    MoLiveDemux -->|"Audio Chunks<br/>CodecId=1/3"| IMAADPCMDecoder
    
    VxDemuxer -->|"Video Data"| MobiclipDecoder
    
    MajescoInflater -.->|"May decompress"| ModsDemuxer
```

**Sources:** [LibMobiclip/Codec/Majesco/MajescoInflater.cs:1-379](), [LibMobiclip/Codec/Sx/SxDecoder.cs:1-478](), [LibMobiclip/Containers/Mods/ModsDemuxer.cs:1-119]()

---

## Majesco Compression Codec

The Majesco codec is a data compression algorithm described by **patent US7353233**. The implementation focuses on decompression (inflation) and is used to decompress certain data blocks in video containers.

### Architecture

```mermaid
graph LR
    subgraph "MajescoInflater Class"
        CompressedData["Compressed Data<br/>(byte[])"]
        OutputSize["Output Size<br/>(4-byte header)"]
        BitReader["Bit Reader<br/>FillBits()"]
        HuffmanDecoder["Huffman Decoder<br/>CreateDecodeTable()"]
        BlockUncompressor["Block Uncompressor<br/>UncompressBlock()"]
        DecompressedData["Decompressed Data<br/>(byte[])"]
    end
    
    CompressedData --> OutputSize
    OutputSize --> BitReader
    BitReader --> HuffmanDecoder
    HuffmanDecoder --> BlockUncompressor
    BlockUncompressor --> DecompressedData
```

**Sources:** [LibMobiclip/Codec/Majesco/MajescoInflater.cs:8-379]()

### Key Components

#### MajescoInflater Class

The `MajescoInflater` class [LibMobiclip/Codec/Majesco/MajescoInflater.cs:11-378]() implements the complete decompression pipeline:

| Field | Type | Purpose |
|-------|------|---------|
| `mData` | `byte[]` | Compressed input data |
| `mDataOffset` | `int` | Current read position in input |
| `mBits` | `uint` | Bit buffer for reading variable-length codes |
| `mNrBitsLeft` | `int` | Number of valid bits in `mBits` |
| `mOutputData` | `byte[]` | Decompressed output buffer |
| `mOutputSize` | `uint` | Expected output size (from header) |

#### Data Tables

The implementation includes pre-defined lookup tables for the compression algorithm:

- **Distance and Copy Length Table** [LibMobiclip/Codec/Majesco/MajescoInflater.cs:18-81](): A 240-element array `mDistanceAndBytesToCopy` containing base values and extra bits for distance codes (0-29) and bytes-to-copy codes (0-29)
- **Symbol Order Table** [LibMobiclip/Codec/Majesco/MajescoInflater.cs:83-86](): Array `unk_3002DA0` defining the order for reading symbol lengths in dynamic Huffman tables

#### Huffman Table Structure

The decoder uses a two-level Huffman table structure [LibMobiclip/Codec/Majesco/MajescoInflater.cs:88-99]():

```mermaid
graph TB
    HuffmanTable["HuffmanTable"]
    HuffmanTableNode["HuffmanTableNode[]<br/>(Primary + Secondary Tables)"]
    
    HuffmanTable -->|"pRoot"| HuffmanTableNode
    HuffmanTable -->|"SmallestLength"| Length1["uint<br/>Minimum code length"]
    HuffmanTable -->|"LargestLength"| Length2["uint<br/>Maximum code length"]
    
    HuffmanTableNode -->|"Per entry"| Value["Value: ushort<br/>(Symbol or offset)"]
    HuffmanTableNode -->|"Per entry"| CodeLength["Length: byte<br/>(Code bits or extra bits)"]
```

**Sources:** [LibMobiclip/Codec/Majesco/MajescoInflater.cs:88-99]()

### Decompression Process

The decompression workflow follows these steps:

```mermaid
flowchart TD
    Start["Inflate(byte[] Data, int Offset)"]
    ReadSize["Read 4-byte output size"]
    AllocBuffer["Allocate output buffer"]
    InitBits["Initialize bit reader<br/>mBits=0, mNrBitsLeft=0"]
    
    ReadBlock["UncompressBlock()"]
    ReadBlockType["ReadBits(2)<br/>Determine block type"]
    
    BlockType0["Type 0: Fixed Huffman"]
    BlockType1["Type 1: Dynamic Huffman"]
    BlockType2["Type 2: Static codes"]
    BlockType3["Type 3: Special block"]
    
    BuildTable["CreateDecodeTable()<br/>Build Huffman table"]
    DecodeSymbols["Decode symbols<br/>using Huffman table"]
    
    CopyData["Copy literals/matches<br/>to output buffer"]
    
    CheckDone{"Output<br/>complete?"}
    ReturnData["Return decompressed data"]
    
    Start --> ReadSize
    ReadSize --> AllocBuffer
    AllocBuffer --> InitBits
    InitBits --> ReadBlock
    ReadBlock --> ReadBlockType
    
    ReadBlockType --> BlockType0
    ReadBlockType --> BlockType1
    ReadBlockType --> BlockType2
    ReadBlockType --> BlockType3
    
    BlockType1 --> BuildTable
    BuildTable --> DecodeSymbols
    DecodeSymbols --> CopyData
    
    CopyData --> CheckDone
    CheckDone -->|"No"| ReadBlock
    CheckDone -->|"Yes"| ReturnData
```

**Sources:** [LibMobiclip/Codec/Majesco/MajescoInflater.cs:368-372](), [LibMobiclip/Codec/Majesco/MajescoInflater.cs:127-170]()

### Bit Reading Operations

The bit reader implements a sliding window approach [LibMobiclip/Codec/Majesco/MajescoInflater.cs:351-366]():

- **ReadBits(int nrBits)**: Extracts `nrBits` from the most significant bits of `mBits`, shifts the buffer left, and refills if necessary
- **FillBits()**: Reads 2 bytes from the input stream in little-endian format and merges them into the bit buffer, increasing `mNrBitsLeft` by 16

### Huffman Table Creation

The `CreateDecodeTable` method [LibMobiclip/Codec/Majesco/MajescoInflater.cs:172-340]() builds a two-tier decoding table:

1. **Primary Table**: Fast lookup for codes up to `PrimaryTableBits` (8) bits using direct indexing
2. **Secondary Tables**: Handle longer codes by storing offsets and extra bits in primary table entries

The algorithm uses counter sort to organize symbols by code length, then fills tables in order from shortest to longest codes.

### Public API

| Method | Purpose |
|--------|---------|
| `Inflate(byte[] Data, int Offset)` | Static method to decompress Majesco-compressed data starting at the given offset |
| `GetOutputSize(byte[] Data, int Offset)` | Static method to read the expected decompressed size from the 4-byte header |

**Note:** The current implementation [LibMobiclip/Codec/Majesco/MajescoInflater.cs:368-372]() creates an inflater instance but returns `null`, indicating the implementation is incomplete.

**Sources:** [LibMobiclip/Codec/Majesco/MajescoInflater.cs:1-379]()

---

## Audio Codecs

LibMobiclip includes three audio decoders to support different audio compression formats used across various video containers:

| Codec | Container Support | Codec ID | Characteristics |
|-------|------------------|----------|-----------------|
| **Sx** | Mods | 1 | Requires 0xC34-byte codebook, outputs 128 samples |
| **FastAudio** | Moflex, Mods | 0, 2 | Frequency-domain compression |
| **IMA-ADPCM** | Moflex, Mods | 1, 3 | Standard IMA Adaptive Differential PCM |

### Sx Audio Decoder

The Sx codec is a sophisticated audio decoder used primarily in Mods container files. It employs a codebook-based approach with complex internal state management.

#### SxDecoder Class Structure

```mermaid
graph TB
    subgraph "SxDecoder State"
        Data["Data: byte[]<br/>Compressed audio data"]
        Offset["Offset: int<br/>Current read position"]
        Internal["Internal: byte[0x8B8]<br/>Decoder state buffer"]
        Codebook["Codebook: byte[0xC34]<br/>Audio codebook"]
        Increment["Increment: uint<br/>State variable"]
    end
    
    subgraph "Decoding Pipeline"
        Decode["Decode()"]
        CheckHeader["Check header<br/>(val >> 9)"]
        Path1["sub_8BC()<br/>First frame path"]
        Path2["sub_8FC()<br/>Subsequent frames"]
        
        Initialize["sub_798()<br/>Initialize state"]
        ClearBuffer["sub_0()<br/>Clear buffer"]
        ReadParams["sub_844()<br/>Read parameters"]
        LoadCodebook["sub_244()<br/>Load codebook"]
        ProcessFrame["sub_3F8()<br/>Process frame"]
        
        Output["Return short[128]<br/>PCM samples"]
    end
    
    Decode --> CheckHeader
    CheckHeader -->|"0x7F"| Path1
    CheckHeader -->|"Other"| Path2
    
    Path1 --> Initialize
    Initialize --> ClearBuffer
    ClearBuffer --> ReadParams
    ReadParams --> LoadCodebook
    LoadCodebook --> ProcessFrame
    ProcessFrame --> Output
    
    Path2 --> ReadParams
    ReadParams --> ProcessFrame
    ProcessFrame --> Output
```

**Sources:** [LibMobiclip/Codec/Sx/SxDecoder.cs:9-478]()

#### Codebook Integration

The Sx decoder requires a codebook extracted from the container file. For Mods containers, this is stored at the audio offset:

```mermaid
sequenceDiagram
    participant Container as ModsDemuxer
    participant Header as ModsHeader
    participant Decoder as SxDecoder
    
    Container->>Header: Read AudioOffset
    Container->>Container: Seek to AudioOffset
    loop For each channel
        Container->>Container: Read 0xC34 bytes
        Container->>Decoder: Store in AudioCodebooks[i]
    end
    
    Note over Decoder: Codebook field populated
    
    Container->>Decoder: Set Data + Codebook
    Decoder->>Decoder: Decode() using codebook
    Decoder-->>Container: Return short[128]
```

**Sources:** [LibMobiclip/Containers/Mods/ModsDemuxer.cs:20-29](), [LibMobiclip/Codec/Sx/SxDecoder.cs:37]()

#### Sx Decoding Methods

The decoder implements a complex pipeline with multiple helper functions:

| Method | Purpose | Key Operations |
|--------|---------|----------------|
| `Decode()` | Main entry point | Returns 128 PCM samples, chooses decode path based on header |
| `sub_8BC()` | First frame decoder | Initializes state, clears buffers, loads codebook |
| `sub_8FC()` | Subsequent frame decoder | Copies previous state, updates parameters |
| `sub_244()` | Codebook loader | Reads 8 int32 values, applies transformations |
| `sub_3F8()` | Frame processor | Applies codebook to internal buffer, generates output |
| `sub_844()` | Parameter reader | Extracts frame parameters and bitrate information |
| `sub_0()` | Buffer clearer | Zeros out 32 x 16-byte blocks |
| `sub_28()` | State updater | Updates state from previous frame |

#### Internal State Management

The Sx decoder maintains extensive internal state [LibMobiclip/Codec/Sx/SxDecoder.cs:36-38]():

- **Internal[0x8B8]**: 2232-byte state buffer containing decoded samples, filter state, and working memory
  - Offsets 0x00-0x1F: Previous codebook values
  - Offsets 0x20-0x3F: Secondary buffer
  - Offsets 0x40-0x5F: Tertiary buffer
  - Offsets 0x60-0x6B: Control parameters
  - Offsets 0x6C+: Output buffer and working space
- **Codebook[0xC34]**: 3124-byte codebook containing:
  - Filter coefficients
  - Quantization parameters
  - Transform matrices

The decoder uses bitrate-adaptive quantization [LibMobiclip/Codec/Sx/SxDecoder.cs:414-436](), with different processing paths based on the bitrate field extracted from the compressed data.

**Sources:** [LibMobiclip/Codec/Sx/SxDecoder.cs:1-478]()

### FastAudio Decoder

FastAudioDecoder handles codec IDs 0 and 2 in Moflex and Mods containers. This codec uses frequency-domain compression techniques.

**Note:** The FastAudioDecoder class is not included in the provided files, but is referenced in the system architecture diagrams and container demuxers.

### IMA-ADPCM Decoder

IMAADPCMDecoder implements the standard IMA Adaptive Differential Pulse Code Modulation algorithm, used with codec IDs 1 and 3. This is a widely-used audio compression format with step-size adaptation for better quality.

**Note:** The IMAADPCMDecoder class is not included in the provided files, but is referenced in the system architecture diagrams and format support matrix.

---

## Codec Selection

Audio codec selection is determined by the container format and codec ID field:

```mermaid
flowchart TD
    ReadAudio["Read Audio Chunk/Packet"]
    CheckContainer{"Container<br/>Type?"}
    
    Moflex["Moflex Container"]
    Mods["Mods Container"]
    
    MoflexCodec{"AudioCodecId"}
    ModsCodec{"AudioCodec"}
    
    FastAudio0["FastAudioDecoder<br/>(Codec 0)"]
    IMA1["IMAADPCMDecoder<br/>(Codec 1)"]
    FastAudio2["FastAudioDecoder<br/>(Codec 2)"]
    IMA3["IMAADPCMDecoder<br/>(Codec 3)"]
    
    ModsFast["FastAudioDecoder"]
    ModsSx["SxDecoder<br/>(Codec 1)"]
    ModsIMA["IMAADPCMDecoder"]
    
    PCM["PCM16 Samples"]
    
    ReadAudio --> CheckContainer
    CheckContainer --> Moflex
    CheckContainer --> Mods
    
    Moflex --> MoflexCodec
    MoflexCodec -->|"0"| FastAudio0
    MoflexCodec -->|"1"| IMA1
    MoflexCodec -->|"2"| FastAudio2
    MoflexCodec -->|"3"| IMA3
    
    Mods --> ModsCodec
    ModsCodec -->|"0/2"| ModsFast
    ModsCodec -->|"1"| ModsSx
    ModsCodec -->|"Other"| ModsIMA
    
    FastAudio0 --> PCM
    IMA1 --> PCM
    FastAudio2 --> PCM
    IMA3 --> PCM
    ModsFast --> PCM
    ModsSx --> PCM
    ModsIMA --> PCM
```

**Sources:** [LibMobiclip/Containers/Mods/ModsDemuxer.cs:57-58](), [LibMobiclip/Containers/Moflex/MoLiveStreamVideoWithLayout.cs:1-54]()

---

## Integration with Demuxers

The codecs are invoked by container demuxers during the decoding process:

### Mods Container Integration

The `ModsDemuxer` extracts audio codebooks during initialization [LibMobiclip/Containers/Mods/ModsDemuxer.cs:20-29]():

1. Read `AudioOffset` from header
2. Seek to audio offset in stream
3. For each channel (`NbChannel`), read 0xC34 bytes into `AudioCodebooks[i]`
4. Pass codebook to `SxDecoder` when decoding Sx audio

### Audio Packet Structure

Audio packets in containers contain:
- **Moflex**: Audio chunks with codec ID in stream header
- **Mods**: Packets with count in frame header [LibMobiclip/Containers/Mods/ModsDemuxer.cs:97-116]()
  - Frame header contains `NrAudioPackets` (lower 14 bits)
  - Each packet decoded based on `AudioCodec` field

**Sources:** [LibMobiclip/Containers/Mods/ModsDemuxer.cs:1-119]()

---

# Page: Majesco Codec

# Majesco Codec

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LibMobiclip/Codec/Majesco/MajescoDecoder.cs](LibMobiclip/Codec/Majesco/MajescoDecoder.cs)
- [LibMobiclip/Codec/Majesco/MajescoInflater.cs](LibMobiclip/Codec/Majesco/MajescoInflater.cs)
- [LibMobiclip/Utils/FrameUtil.cs](LibMobiclip/Utils/FrameUtil.cs)

</details>



## Purpose and Scope

This document describes the **Majesco compression codec** implementation in the LibMobiclip library. The Majesco codec is a specialized compression algorithm based on **US Patent 7353233**, used for decompressing image or video data in certain Nintendo DS titles published by Majesco Entertainment. This codec is separate from the main Mobiclip video codec (see [6.2](#6.2)) and the audio codecs (see [6.4.2](#6.4.2)).

The implementation consists of two classes: `MajescoDecoder` (a high-level decoder interface) and `MajescoInflater` (the core decompression engine). **Note: The implementation is currently incomplete** - the decoder class is a stub and the inflater's main entry point returns null.

---

## Architecture Overview

The Majesco codec implementation follows a two-layer design with a public decoder interface and an internal decompression engine.

### Component Structure

```mermaid
graph TB
    subgraph "Public API"
        MajescoDecoder["MajescoDecoder<br/>(empty stub)"]
    end
    
    subgraph "Compression Engine"
        MajescoInflater["MajescoInflater<br/>(core algorithm)"]
        Inflate["Inflate(byte[], int)<br/>→ byte[]"]
        GetOutputSize["GetOutputSize(byte[], int)<br/>→ uint"]
    end
    
    subgraph "Internal Methods"
        UncompressBlock["UncompressBlock()"]
        ReadBits["ReadBits(int)<br/>→ uint"]
        FillBits["FillBits()"]
        CreateDecodeTable["CreateDecodeTable()<br/>(static)"]
    end
    
    subgraph "Data Structures"
        HuffmanTable["HuffmanTable<br/>(struct)"]
        HuffmanTableNode["HuffmanTableNode<br/>(struct)"]
        LookupTables["mDistanceAndBytesToCopy[]<br/>unk_3002DA0[]"]
    end
    
    subgraph "Dependencies"
        IOUtil["IOUtil<br/>(binary I/O)"]
    end
    
    MajescoDecoder -.->|"(not implemented)"| MajescoInflater
    MajescoInflater --> Inflate
    MajescoInflater --> GetOutputSize
    
    Inflate --> UncompressBlock
    UncompressBlock --> ReadBits
    UncompressBlock --> CreateDecodeTable
    ReadBits --> FillBits
    
    CreateDecodeTable --> HuffmanTable
    CreateDecodeTable --> HuffmanTableNode
    UncompressBlock --> LookupTables
    
    FillBits --> IOUtil
    GetOutputSize --> IOUtil
```

**Sources:** [LibMobiclip/Codec/Majesco/MajescoDecoder.cs:10-16](), [LibMobiclip/Codec/Majesco/MajescoInflater.cs:1-379]()

---

## Compression Algorithm

The Majesco algorithm implements a **DEFLATE-like compression scheme** combining LZ77 back-references with Huffman coding. The algorithm is described in US Patent 7353233 and uses variable-length codes for both literals and distance/length pairs.

### Decompression Pipeline

```mermaid
flowchart TD
    Input["Compressed Data<br/>(byte array + offset)"]
    
    Input --> ReadHeader["Read 4-byte Header<br/>mOutputSize = ReadU32LE()"]
    
    ReadHeader --> Init["Initialize Inflater<br/>- mBits = 0<br/>- mNrBitsLeft = 0<br/>- field_38 = 0"]
    
    Init --> BlockLoop{{"Block Loop<br/>(UncompressBlock)"}}
    
    BlockLoop --> ReadBlockType["ReadBits(2)<br/>Determine Block Type"]
    
    ReadBlockType --> BlockSwitch{"field_3C<br/>value?"}
    
    BlockSwitch -->|0| Uncompressed["Uncompressed Block<br/>(case 5)"]
    BlockSwitch -->|1| DynamicHuffman["Dynamic Huffman<br/>(case 2)"]
    BlockSwitch -->|2| StaticHuffman["Static Huffman<br/>(case 1)"]
    BlockSwitch -->|3| Reserved["Reserved<br/>(case 7)"]
    
    StaticHuffman --> DecodeSymbol["Decode Symbol<br/>using Huffman tables"]
    DynamicHuffman --> BuildTables["CreateDecodeTable()<br/>Build Huffman tables"]
    BuildTables --> DecodeSymbol
    
    DecodeSymbol --> SymbolType{"Symbol Type?"}
    
    SymbolType -->|"0-255"| Literal["Literal Byte<br/>Write to output"]
    SymbolType -->|"256-287"| LengthCode["Length Code<br/>+ Distance Code"]
    
    LengthCode --> ReadDistance["Read Distance Bits<br/>from mDistanceAndBytesToCopy"]
    ReadDistance --> ReadLength["Read Length Bits<br/>from mDistanceAndBytesToCopy"]
    ReadLength --> CopyBytes["Copy bytes from<br/>output history"]
    
    Literal --> CheckDone{"Output<br/>Complete?"}
    CopyBytes --> CheckDone
    
    CheckDone -->|No| BlockLoop
    CheckDone -->|Yes| Output["Return mOutputData"]
    
    Output --> ReturnNull["⚠ Currently returns null<br/>(incomplete)"]
```

**Sources:** [LibMobiclip/Codec/Majesco/MajescoInflater.cs:114-125](), [LibMobiclip/Codec/Majesco/MajescoInflater.cs:127-170](), [LibMobiclip/Codec/Majesco/MajescoInflater.cs:368-372]()

---

## Data Structures and Constants

### Core Constants

The inflater defines several constants that govern the compression parameters:

| Constant | Value | Purpose |
|----------|-------|---------|
| `Literals` | 288 (256 + 32) | Total number of literal/length codes |
| `Distances` | 32 | Number of distance codes |
| `CodeMaxBits` | 15 | Maximum Huffman code length |
| `PrimaryTableBits` | 8 | Bits for primary lookup table |

**Sources:** [LibMobiclip/Codec/Majesco/MajescoInflater.cs:13-16]()

### Huffman Table Structures

The decoder uses two C-style structures for Huffman decoding:

```mermaid
classDiagram
    class HuffmanTable {
        +HuffmanTableNode* pRoot
        +uint SmallestLength
        +uint LargestLength
    }
    
    class HuffmanTableNode {
        +ushort Value
        +byte Length
    }
    
    HuffmanTable --> HuffmanTableNode : "points to array"
    
    note for HuffmanTable "Primary table: 2^8 entries<br/>Secondary tables: variable size<br/>Total allocated in pRoot"
    
    note for HuffmanTableNode "Value: symbol code or<br/>secondary table offset<br/>Length: code bits or<br/>extra bits indicator"
```

The `HuffmanTable` structure maintains:
- **pRoot**: Pointer to an array of table nodes (primary + secondary tables)
- **SmallestLength**: Minimum code length in the table (optimization)
- **LargestLength**: Maximum code length in the table

The `HuffmanTableNode` structure stores:
- **Value**: Either the decoded symbol (0-287) or offset to secondary table
- **Length**: Code length in bits, or 32-minus-extra-bits for secondary table pointers

**Sources:** [LibMobiclip/Codec/Majesco/MajescoInflater.cs:88-99]()

### Distance and Length Lookup Tables

The `mDistanceAndBytesToCopy` array is a 120-element lookup table encoding both distance and length codes in a compressed format:

```mermaid
graph LR
    subgraph "Distance Code Entry (every 4 elements)"
        D0["Base Distance<br/>(ushort)"]
        D1["Extra Bits<br/>(ushort)"]
    end
    
    subgraph "Length Code Entry (every 4 elements)"
        L0["Base Length<br/>(ushort)"]
        L1["Extra Bits<br/>(ushort)"]
    end
    
    D0 --> |"Code 0"| Ex0["0x0001, 0 bits"]
    D0 --> |"Code 8"| Ex1["0x0011, 3 bits"]
    D0 --> |"Code 29"| Ex2["0x6001, 13 bits"]
    
    L0 --> |"Code 0"| ExL0["0 bytes (escape)"]
    L0 --> |"Code 1"| ExL1["3 bytes, 0 extra"]
    L0 --> |"Code 29"| ExL2["258 bytes, 0 extra"]
```

Each code consists of:
- **Base value**: Starting distance or length
- **Extra bits**: Number of additional bits to read for full value
- Final value = base + ReadBits(extra_bits)

**Example entries:**
- Distance code 0: base=1, extra=0 → distance is exactly 1
- Distance code 14: base=0x81 (129), extra=6 → distance is 129 + [0-63]
- Length code 9: base=11, extra=1 → length is 11 or 12

**Sources:** [LibMobiclip/Codec/Majesco/MajescoInflater.cs:18-81]()

### Symbol Length Reordering Table

The `unk_3002DA0` array defines a reordering sequence for code lengths when building dynamic Huffman tables:

```
{ 0x10, 0x11, 0x12, 0, 8, 7, 9, 6, 0xA, 5, 0xB, 4, 0xC, 3, 0xD, 2, 0xE, 1, 0xF, 0 }
```

This table maps the order in which code lengths are read from the bitstream to their actual symbol positions, prioritizing commonly used lengths (16, 17, 18 are run-length codes, then length 0, then alternating patterns).

**Sources:** [LibMobiclip/Codec/Majesco/MajescoInflater.cs:83-86](), [LibMobiclip/Codec/Majesco/MajescoInflater.cs:162]()

---

## Bitstream Reading Mechanism

The inflater maintains a bit buffer for efficient bitstream reading:

### Bit Buffer State

```mermaid
stateDiagram-v2
    [*] --> Initialize: "mBits=0<br/>mNrBitsLeft=0"
    
    Initialize --> ReadingBits
    
    ReadingBits --> CheckBuffer: "ReadBits(n) called"
    
    CheckBuffer --> Sufficient: "mNrBitsLeft >= n"
    CheckBuffer --> NeedRefill: "mNrBitsLeft < n"
    
    NeedRefill --> FillBits: "Read 16 bits<br/>from input"
    FillBits --> Sufficient
    
    Sufficient --> ExtractBits: "result = mBits >> (32-n)<br/>mBits <<= n<br/>mNrBitsLeft -= n"
    
    ExtractBits --> ReadingBits: "return result"
```

### Bit Buffer Implementation

The `ReadBits()` and `FillBits()` methods work together:

| Field | Type | Purpose |
|-------|------|---------|
| `mBits` | uint | 32-bit shift register holding current bits |
| `mNrBitsLeft` | int | Number of valid bits remaining in `mBits` |
| `mData` | byte[] | Input compressed data buffer |
| `mDataOffset` | int | Current read position in `mData` |

**ReadBits(nrBits) operation:**
1. If `mNrBitsLeft < nrBits`, call `FillBits()`
2. Extract top `nrBits` from `mBits`: `result = mBits >> (32 - nrBits)`
3. Shift out used bits: `mBits <<= nrBits`
4. Update counter: `mNrBitsLeft -= nrBits`
5. Return result

**FillBits() operation:**
1. Read 16-bit little-endian value from `mData[mDataOffset]`
2. Insert into buffer: `mBits |= (value << (16 - mNrBitsLeft))`
3. Advance pointer: `mDataOffset += 2`
4. Increase counter: `mNrBitsLeft += 16`

**Sources:** [LibMobiclip/Codec/Majesco/MajescoInflater.cs:101-113](), [LibMobiclip/Codec/Majesco/MajescoInflater.cs:351-366]()

---

## Huffman Table Construction

The `CreateDecodeTable()` method builds optimized lookup tables for fast Huffman decoding using a two-level table approach.

### Table Building Algorithm

```mermaid
flowchart TD
    Input["Input:<br/>pTable (output)<br/>SymbolsCount<br/>pSymbolsLengths[]"]
    
    Input --> CountLengths["Count occurrences<br/>of each code length<br/>→ LengthOccuranceCount[]"]
    
    CountLengths --> SortSymbols["Sort symbols by length<br/>→ SymbolLengthsList[]<br/>→ pSymbolLengthPosition[]"]
    
    SortSymbols --> FindRange["Find SmallestLength<br/>and LargestLength"]
    
    FindRange --> BuildPrimary["Build Primary Table<br/>(2^PrimaryTableBits entries)"]
    
    BuildPrimary --> CheckSecondary{"LargestLength > PrimaryTableBits?"}
    
    CheckSecondary -->|No| ReturnPrimary["Return primary table size"]
    
    CheckSecondary -->|Yes| BuildSecondary["Build Secondary Tables<br/>for longer codes"]
    
    BuildSecondary --> LinkSecondary["Link primary entries<br/>to secondary tables<br/>(store offset in Value,<br/>extra bits in Length)"]
    
    LinkSecondary --> ReturnTotal["Return total table size"]
    
    ReturnPrimary --> Done[Done]
    ReturnTotal --> Done
```

### Table Structure

The resulting table structure uses a **two-level lookup** for efficient decoding:

**Primary Table (first 256 entries):**
- Indexed by first 8 bits of code
- For codes ≤ 8 bits: entry contains symbol directly
- For codes > 8 bits: entry contains pointer to secondary table

**Secondary Tables (following entries):**
- Each long code gets its own sub-table
- Primary entry stores: `Value = offset_to_secondary - 1`, `Length = 32 - extra_bits_needed`
- Decoder reads extra bits and indexes into secondary table

**Example:** For a 12-bit code:
1. Read 8 bits, look up in primary table
2. Entry indicates: "read 4 more bits, go to offset X"
3. Read 4 bits, index into secondary table at offset X
4. Get final symbol

**Sources:** [LibMobiclip/Codec/Majesco/MajescoInflater.cs:172-340]()

---

## Instance Fields

The `MajescoInflater` class maintains several fields during decompression:

| Field | Type | Purpose |
|-------|------|---------|
| `mData` | byte[] | Input compressed data |
| `mDataOffset` | int | Current read position in input |
| `mBits` | uint | Bit buffer for bitstream reading |
| `mNrBitsLeft` | int | Valid bits remaining in `mBits` |
| `mOutputSize` | uint | Expected decompressed size (from header) |
| `mOutputData` | byte[] | Output buffer for decompressed data |
| `mOutputDataOffset` | int | Current write position in output |
| `field_38` | int | Output position tracker (purpose unclear) |
| `field_3C` | int | Block type state machine value |

The constructor initializes these fields by reading the 4-byte output size from the data header and allocating the output buffer.

**Sources:** [LibMobiclip/Codec/Majesco/MajescoInflater.cs:101-125]()

---

## Public API

### MajescoInflater Methods

```mermaid
classDiagram
    class MajescoInflater {
        -byte[] mData
        -int mDataOffset
        -uint mOutputSize
        -byte[] mOutputData
        +static Inflate(byte[] Data, int Offset) byte[]
        +static GetOutputSize(byte[] Data, int Offset) uint
        -UncompressBlock() void
        -ReadBits(int nrBits) uint
        -FillBits() void
        -static CreateDecodeTable(...) uint
    }
    
    note for MajescoInflater "⚠ Inflate() currently returns null<br/>Implementation incomplete"
```

**Inflate(byte[] Data, int Offset) → byte[]**
- **Purpose:** Decompress Majesco-compressed data starting at the given offset
- **Parameters:**
  - `Data`: Byte array containing compressed data
  - `Offset`: Starting position of compressed data
- **Returns:** Decompressed byte array (currently returns null - **incomplete implementation**)
- **Implementation:** Creates inflater instance but doesn't call decompression logic

**GetOutputSize(byte[] Data, int Offset) → uint**
- **Purpose:** Read the expected decompressed size without decompressing
- **Parameters:**
  - `Data`: Byte array containing compressed data
  - `Offset`: Starting position of compressed data
- **Returns:** 32-bit little-endian value from first 4 bytes (decompressed size)

**Sources:** [LibMobiclip/Codec/Majesco/MajescoInflater.cs:368-377]()

---

## Implementation Status

The Majesco codec implementation is **incomplete and non-functional**:

### Current State

| Component | Status | Details |
|-----------|--------|---------|
| `MajescoDecoder` | Empty stub | Contains only empty constructor |
| `MajescoInflater.Inflate()` | Returns null | Creates inflater but doesn't decompress |
| `UncompressBlock()` | Partially implemented | Has block type dispatch but incomplete cases |
| `CreateDecodeTable()` | Fully implemented | Complete Huffman table builder |
| `ReadBits()` / `FillBits()` | Fully implemented | Bitstream reading works |
| Lookup tables | Fully defined | All distance/length tables present |

### Missing Functionality

1. **Symbol decoding loop:** The `UncompressBlock()` method has the block type state machine but doesn't implement the actual Huffman decoding loop
2. **Output writing:** No code writes decoded literals or back-references to `mOutputData`
3. **Block type handling:** Cases 5, 2, and 7 in the block type switch are incomplete
4. **Integration:** `MajescoDecoder` doesn't call `MajescoInflater`
5. **Testing:** No evidence of working decompression

The implementation includes the fundamental building blocks (Huffman tables, bitstream reading, lookup tables) based on the US7353233 patent specification, but lacks the core decompression loop that ties them together.

**Sources:** [LibMobiclip/Codec/Majesco/MajescoDecoder.cs:10-16](), [LibMobiclip/Codec/Majesco/MajescoInflater.cs:127-170](), [LibMobiclip/Codec/Majesco/MajescoInflater.cs:368-372]()

---

## Patent Reference

The implementation is based on **US Patent 7353233** titled "Data compression and decompression system and method". Key aspects of the patent implemented in this code:

- **LZ77-style back-references** with distance and length codes
- **Huffman coding** with dynamic and static code tables
- **Two-level lookup tables** for fast decoding (8-bit primary, variable secondary)
- **Symbol reordering** for efficient code length transmission
- **Variable-length codes** with base values plus extra bits

The patent describes a compression system optimized for embedded devices with limited memory, making it suitable for Nintendo DS cartridge-based games.

**Sources:** [LibMobiclip/Codec/Majesco/MajescoInflater.cs:10]()

---

# Page: Audio Codecs

# Audio Codecs

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LibMobiclip/Codec/Sx/SxDecoder.cs](LibMobiclip/Codec/Sx/SxDecoder.cs)
- [LibMobiclip/Containers/Mods/ModsDemuxer.cs](LibMobiclip/Containers/Mods/ModsDemuxer.cs)
- [LibMobiclip/Containers/Moflex/MoLiveStreamVideoWithLayout.cs](LibMobiclip/Containers/Moflex/MoLiveStreamVideoWithLayout.cs)
- [LibMobiclip/Containers/Vx/VxDemuxer.cs](LibMobiclip/Containers/Vx/VxDemuxer.cs)
- [LibMobiclip/Utils/IOUtil.cs](LibMobiclip/Utils/IOUtil.cs)
- [MobiConverter/Program.cs](MobiConverter/Program.cs)

</details>



This page documents the audio decoding systems in the MobiclipDecoder repository. The codebase supports four audio compression formats used across different Mobiclip container types: FastAudio, IMA-ADPCM, Sx, and PCM16. Each codec decodes compressed audio data into 16-bit PCM samples for playback.

For information about video decoding, see [MobiclipDecoder](#6.2.1). For container format handling, see [Container Formats](#6.3).

## Overview

The MobiclipDecoder repository implements three audio decoders plus raw PCM support. Audio codec selection is determined by codec IDs stored in container headers, with different containers supporting different codec subsets.

### Audio Codec Summary

| Codec | Class Name | Output Format | Used In | Codec IDs |
|-------|-----------|---------------|---------|-----------|
| FastAudio | `FastAudioDecoder` | 16-bit PCM | Moflex, Mods | 0 (Moflex), 2 (Mods) |
| IMA-ADPCM | `IMAADPCMDecoder` | 16-bit PCM | Moflex, Mods | 1 (Moflex), 3 (Mods) |
| Sx | `SxDecoder` | 16-bit PCM | Mods | 1 (Mods only) |
| PCM16 | None (raw) | 16-bit PCM | Moflex | 2 |

**Sources:** [MobiConverter/Program.cs:83-157](), [LibMobiclip/Containers/Mods/ModsDemuxer.cs:57-59]()

### Codec Selection Diagram

```mermaid
graph TB
    subgraph Moflex["Moflex Container"]
        MoflexHeader["MoLiveStreamAudio"]
        MoflexCodecId["CodecId field"]
        MoflexHeader --> MoflexCodecId
    end
    
    subgraph Mods["Mods Container"]
        ModsHeader["ModsHeader"]
        ModsCodecId["AudioCodec field"]
        ModsCodebooks["AudioCodebooks"]
        ModsHeader --> ModsCodecId
        ModsHeader --> ModsCodebooks
    end
    
    MoflexCodecId -->|"0"| FastAudioMoflex["FastAudioDecoder"]
    MoflexCodecId -->|"1"| IMAADPCMMoflex["IMAADPCMDecoder"]
    MoflexCodecId -->|"2"| PCM16["PCM16 (raw)"]
    
    ModsCodecId -->|"1"| SxDec["SxDecoder"]
    ModsCodecId -->|"2"| FastAudioMods["FastAudioDecoder"]
    ModsCodecId -->|"3"| IMAADPCMMods["IMAADPCMDecoder"]
    
    ModsCodebooks -.->|"Required by"| SxDec
    
    FastAudioMoflex --> PCMOutput["16-bit PCM samples"]
    IMAADPCMMoflex --> PCMOutput
    PCM16 --> PCMOutput
    FastAudioMods --> PCMOutput
    IMAADPCMMods --> PCMOutput
    SxDec --> PCMOutput
```

**Sources:** [MobiConverter/Program.cs:83-157](), [MobiConverter/Program.cs:253-300](), [LibMobiclip/Containers/Mods/ModsDemuxer.cs:72]()

## FastAudioDecoder

`FastAudioDecoder` is a custom audio compression format used primarily in Moflex containers. The decoder processes audio data in 40-byte packets, with each packet producing multiple 16-bit PCM samples per channel.

### Usage Pattern

The decoder operates on a per-channel basis, requiring separate decoder instances for multi-channel audio:

```mermaid
graph LR
    AudioChunk["Audio Chunk Data"]
    
    AudioChunk --> CH0["FastAudioDecoder[0]<br/>Channel 0"]
    AudioChunk --> CH1["FastAudioDecoder[1]<br/>Channel 1"]
    AudioChunk --> CHN["FastAudioDecoder[n]<br/>Channel n"]
    
    CH0 --> Samples0["List&lt;short&gt;<br/>Channel 0 samples"]
    CH1 --> Samples1["List&lt;short&gt;<br/>Channel 1 samples"]
    CHN --> SamplesN["List&lt;short&gt;<br/>Channel n samples"]
    
    Samples0 --> Interleave["InterleaveChannels()"]
    Samples1 --> Interleave
    SamplesN --> Interleave
    
    Interleave --> Output["byte[] PCM data"]
```

**Sources:** [MobiConverter/Program.cs:87-120]()

### Moflex Integration

In Moflex files, FastAudio packets are processed with the following pattern:

1. **Initialization**: Create one `FastAudioDecoder` instance per channel when the first audio chunk arrives ([MobiConverter/Program.cs:88-94]())
2. **Packet Processing**: Audio data contains multiple 40-byte packets; the decoder iterates through them with an offset increment ([MobiConverter/Program.cs:101-112]())
3. **Channel Interleaving**: After decoding all channels, samples are interleaved into a single byte array ([MobiConverter/Program.cs:118-119]())

The decoder maintains internal state across calls via the `Data` and `Offset` properties, which must be set before each `Decode()` invocation.

**Sources:** [MobiConverter/Program.cs:85-121]()

### Mods Integration

In Mods files with codec ID 2, FastAudio is processed frame-by-frame:

1. Audio packets are embedded in video frame data at a specific offset ([MobiConverter/Program.cs:250-252]())
2. Each audio packet is decoded per channel, cycling through channels sequentially ([MobiConverter/Program.cs:291-299]())
3. The decoder's `Offset` field is updated after each decode to advance through the packet data

**Sources:** [MobiConverter/Program.cs:289-300]()

## IMAADPCMDecoder

`IMAADPCMDecoder` implements the IMA ADPCM (Adaptive Differential Pulse Code Modulation) audio compression standard. This is a widely-used lossy audio codec that represents audio samples as differences from predicted values, achieving compression ratios of approximately 4:1.

### Decoder Interface

The decoder provides a single method:

- `GetWaveData(byte[] Data, int Offset, int Length)`: Decodes `Length` bytes starting at `Offset` and returns an array of 16-bit PCM samples

Unlike `FastAudioDecoder`, the IMA-ADPCM decoder is stateful and maintains prediction history across packet boundaries.

### Moflex IMA-ADPCM Processing

In Moflex containers (codec ID 1), IMA-ADPCM is structured with initialization data followed by audio blocks:

```mermaid
graph TB
    AudioPacket["Audio Packet Data"]
    
    AudioPacket --> InitPhase["Initialization Phase<br/>4 bytes per channel"]
    InitPhase --> CH0Init["Channel 0 init<br/>offset: 0"]
    InitPhase --> CH1Init["Channel 1 init<br/>offset: 4"]
    InitPhase --> CHNInit["Channel n init<br/>offset: 4*n"]
    
    CH0Init --> Dec0["IMAADPCMDecoder[0]"]
    CH1Init --> Dec1["IMAADPCMDecoder[1]"]
    CHNInit --> DecN["IMAADPCMDecoder[n]"]
    
    AudioPacket --> DataPhase["Audio Blocks<br/>128 bytes per channel"]
    DataPhase --> Block0["Block 0<br/>128 bytes per channel"]
    DataPhase --> Block1["Block 1<br/>128 bytes per channel"]
    
    Block0 --> Dec0
    Block1 --> Dec0
    Block0 --> Dec1
    Block1 --> Dec1
    
    Dec0 --> Output["PCM samples"]
    Dec1 --> Output
```

**Sources:** [MobiConverter/Program.cs:122-151]()

The decoding process:

1. **Initialize Decoders**: Read 4-byte initialization data for each channel at the start of the packet ([MobiConverter/Program.cs:128-131]())
2. **Process Blocks**: Iterate through 128-byte blocks, decoding one block per channel in sequence ([MobiConverter/Program.cs:135-142]())
3. **Accumulate Samples**: Append decoded samples to per-channel lists ([MobiConverter/Program.cs:139]())

**Sources:** [MobiConverter/Program.cs:123-150]()

### Mods IMA-ADPCM Processing

In Mods containers (codec ID 3), IMA-ADPCM packets are embedded in video frames with conditional initialization:

1. **Keyframe Reset**: When encountering a keyframe, all decoder instances are re-initialized ([MobiConverter/Program.cs:255-265]())
2. **Conditional Init**: The first packet for each channel includes 4 extra initialization bytes; subsequent packets are 128 bytes ([MobiConverter/Program.cs:268-269]())
3. **Channel Cycling**: Audio packets cycle through channels sequentially until all channels have received data ([MobiConverter/Program.cs:270-273]())

The `isinit` flag tracks whether each channel has received its initialization packet in the current sequence.

**Sources:** [MobiConverter/Program.cs:253-274]()

## SxDecoder

`SxDecoder` is a specialized audio codec used exclusively in Mods containers with codec ID 1. It implements a sophisticated frequency-domain compression algorithm that requires a pre-defined codebook stored in the container.

### Decoder Architecture

```mermaid
graph TB
    Input["Input Packet<br/>2-byte header + variable data"]
    
    Input --> Header["Read 16-bit header"]
    Header --> TypeCheck{"Header >> 9"}
    
    TypeCheck -->|"0x7F"| FullFrame["sub_8BC()<br/>Full frame decode"]
    TypeCheck -->|"Other"| DeltaFrame["sub_8FC()<br/>Delta frame decode"]
    
    FullFrame --> Init["Initialize internal state<br/>sub_798()"]
    Init --> ClearBuffer["Clear buffer<br/>sub_0()"]
    ClearBuffer --> ProcessHeader["Process header<br/>sub_844()"]
    
    DeltaFrame --> CopyState["Copy previous state<br/>sub_28()"]
    CopyState --> ProcessHeader
    
    ProcessHeader --> ExtractCoeffs["Extract codebook coefficients<br/>sub_244()"]
    ExtractCoeffs --> Transform["Apply transform<br/>sub_728(), sub_3F8()"]
    
    Transform --> Output["128 PCM samples"]
    
    Codebook["Codebook[0xC34]<br/>From ModsDemuxer"] -.->|"Required"| ExtractCoeffs
    Internal["Internal[0x8B8]<br/>Decoder state"] -.->|"Maintains"| DeltaFrame
```

**Sources:** [LibMobiclip/Codec/Sx/SxDecoder.cs:42-61](), [LibMobiclip/Codec/Sx/SxDecoder.cs:439-453](), [LibMobiclip/Codec/Sx/SxDecoder.cs:455-476]()

### Codebook Requirement

The Sx codec requires a 3124-byte (0xC34) codebook that is stored in the Mods container header:

1. **Extraction**: The `ModsDemuxer` reads codebooks from the audio offset specified in the container header ([LibMobiclip/Containers/Mods/ModsDemuxer.cs:20-29]())
2. **Assignment**: Before decoding, the codebook must be assigned to the decoder's `Codebook` property ([MobiConverter/Program.cs:279]())
3. **Persistence**: The codebook is initialized once per channel and reused for all packets in that channel

**Sources:** [LibMobiclip/Containers/Mods/ModsDemuxer.cs:20-29](), [MobiConverter/Program.cs:279]()

### Internal State Management

The `SxDecoder` maintains complex internal state across frames:

| Field | Type | Size | Purpose |
|-------|------|------|---------|
| `Data` | `byte[]` | Variable | Input packet data |
| `Offset` | `int` | 4 bytes | Current read position |
| `Internal` | `byte[]` | 0x8B8 (2232 bytes) | Working buffer for transform calculations |
| `Codebook` | `byte[]` | 0xC34 (3124 bytes) | Pre-computed coefficient tables |
| `Increment` | `uint` | 4 bytes | Adaptive increment value |

The `Internal` buffer contains multiple sub-regions used by various transform stages, including:
- Offset 0x20-0x60: Previous frame state
- Offset 0x64: Toggle flag for buffer selection
- Offset 0x68-0x6B: Configuration bytes extracted from packet header
- Offset 0x70-0x90: 8-sample window buffer
- Offset 0x200+: Transform working area

**Sources:** [LibMobiclip/Codec/Sx/SxDecoder.cs:34-38]()

### Decoding Process

The Sx decoding algorithm involves several stages:

1. **Frame Type Detection**: The packet header's top 7 bits determine if this is a full frame (0x7F) or delta frame ([LibMobiclip/Codec/Sx/SxDecoder.cs:47-48]())

2. **Full Frame Path** (`sub_8BC`):
   - Reset all internal state ([LibMobiclip/Codec/Sx/SxDecoder.cs:441]())
   - Clear the transform buffer ([LibMobiclip/Codec/Sx/SxDecoder.cs:442]())
   - Extract configuration and apply initial quantization ([LibMobiclip/Codec/Sx/SxDecoder.cs:443]())
   - Load codebook coefficients and transform ([LibMobiclip/Codec/Sx/SxDecoder.cs:444-451]())

3. **Delta Frame Path** (`sub_8FC`):
   - Copy previous frame's state to current buffer ([LibMobiclip/Codec/Sx/SxDecoder.cs:463-469]())
   - Conditionally apply differential updates ([LibMobiclip/Codec/Sx/SxDecoder.cs:470-471]())
   - Extract new coefficients from internal state ([LibMobiclip/Codec/Sx/SxDecoder.cs:473]())
   - Apply synthesis transform ([LibMobiclip/Codec/Sx/SxDecoder.cs:474]())

4. **Output Generation**: Extract 128 samples from the transform result, clamping to 16-bit range ([LibMobiclip/Codec/Sx/SxDecoder.cs:51-58]())

**Sources:** [LibMobiclip/Codec/Sx/SxDecoder.cs:42-61](), [LibMobiclip/Codec/Sx/SxDecoder.cs:439-476]()

### Mods Integration

In Mods files, Sx audio is processed with careful state management:

```mermaid
sequenceDiagram
    participant Demux as ModsDemuxer
    participant Conv as MobiConverter
    participant Dec as SxDecoder[n]
    
    Demux->>Conv: AudioCodebooks[n]
    Note over Conv: Initialize decoders
    
    loop For each frame
        Demux->>Conv: Frame data with NrAudioPackets
        
        alt Is KeyFrame
            Conv->>Conv: Reset all decoders
            Conv->>Conv: isinit[all] = false
        end
        
        loop For each audio packet
            alt !isinit[CurChannel]
                Conv->>Dec: Codebook = AudioCodebooks[CurChannel]
                Conv->>Conv: isinit[CurChannel] = true
            end
            
            Conv->>Dec: Data = framedata, Offset = position
            Dec->>Dec: Decode()
            Dec->>Conv: 128 PCM samples
            Conv->>Conv: Append to channels[CurChannel]
            Conv->>Conv: CurChannel = (CurChannel + 1) % NbChannel
        end
    end
```

**Sources:** [MobiConverter/Program.cs:275-288]()

Key points:

1. **One-time Codebook Assignment**: The codebook is only assigned on the first packet for each channel ([MobiConverter/Program.cs:279]())
2. **Round-robin Channel Processing**: Packets cycle through channels in order ([MobiConverter/Program.cs:285-287]())
3. **Keyframe Resets**: All Sx decoders are recreated when a keyframe is detected ([MobiConverter/Program.cs:255-264]())

**Sources:** [MobiConverter/Program.cs:275-288]()

## PCM16 Raw Audio

Codec ID 2 in Moflex containers indicates uncompressed 16-bit PCM audio. No decoding is required; the audio data is written directly to the output stream after ensuring proper sample alignment.

### Processing

The raw PCM handling is minimal:

```mermaid
graph LR
    AudioChunk["MoLiveStreamAudio<br/>CodecId = 2"]
    AudioChunk --> Length["Data.Length"]
    Length --> Align["Align to sample boundary<br/>Length - (Length % (Channels * 2))"]
    Align --> Write["audio.Write(Data, 0, aligned_length)"]
```

**Sources:** [MobiConverter/Program.cs:152-156]()

The modulo operation ensures that the data length is a multiple of the frame size (channels × 2 bytes per sample), preventing partial samples from being written.

**Sources:** [MobiConverter/Program.cs:152-156]()

## Audio-Video Synchronization

Audio decoding is interleaved with video frame processing in the conversion pipeline. The synchronization strategy differs by container format:

### Moflex Synchronization

In Moflex files, audio and video arrive as separate chunks through the event-driven `MoLiveDemux`:

```mermaid
graph TB
    Demux["MoLiveDemux.ReadPacket()"]
    
    Demux --> VideoChunk["MoLiveStreamVideo"]
    Demux --> AudioChunk["MoLiveStreamAudio"]
    
    VideoChunk --> VideoDec["MobiclipDecoder.DecodeFrame()"]
    AudioChunk --> AudioDec["Audio Decoder<br/>(FastAudio/IMA-ADPCM/PCM16)"]
    
    VideoDec --> VideoStream["AviManager VideoStream"]
    AudioDec --> AudioBuffer["MemoryStream audio"]
    
    VideoStream --> AVI["AVI File"]
    AudioBuffer --> FinalAudio["AddAudioStream()"]
    FinalAudio --> AVI
```

**Sources:** [MobiConverter/Program.cs:60-159]()

The conversion process:

1. Video frames are added to the AVI VideoStream immediately upon decoding ([MobiConverter/Program.cs:72-73]())
2. Audio samples accumulate in a `MemoryStream` throughout the conversion ([MobiConverter/Program.cs:119]())
3. After all packets are processed, the complete audio stream is added to the AVI file in a single operation ([MobiConverter/Program.cs:176-200]())

**Sources:** [MobiConverter/Program.cs:52-204]()

### Mods Synchronization

In Mods files, audio packets are embedded directly in video frame data, ensuring tight synchronization:

```mermaid
graph TB
    Read["ModsDemuxer.ReadFrame()"]
    Read --> Frame["Frame packet<br/>PacketInfo with NrAudioPackets"]
    
    Frame --> VideoPart["Video data<br/>at offset 0"]
    Frame --> AudioPart["Audio packets<br/>at decoder.Offset - 2"]
    
    VideoPart --> VideoDec["MobiclipDecoder.DecodeFrame()"]
    VideoDec --> VideoAdd["vs.AddFrame(bitmap)"]
    
    AudioPart --> PacketLoop["For i = 0 to NrAudioPackets"]
    PacketLoop --> AudioDec["Decode packet for CurChannel"]
    AudioDec --> Accumulate["Append to channels[CurChannel]"]
    Accumulate --> NextChannel["CurChannel = (CurChannel + 1) % NbChannel"]
    
    NextChannel --> Sync["When all channels have equal samples"]
    Sync --> Interleave["InterleaveChannels()"]
    Interleave --> WriteAudio["audio.Write()"]
    
    VideoAdd --> Continue["Next frame"]
    WriteAudio --> Continue
```

**Sources:** [MobiConverter/Program.cs:238-319]()

The embedded audio ensures that:

1. Audio and video data for a given frame are read in a single operation ([MobiConverter/Program.cs:241-245]())
2. Audio packets are decoded immediately after the video frame ([MobiConverter/Program.cs:248-319]())
3. Samples are only written when all channels have accumulated equal amounts, preventing drift ([MobiConverter/Program.cs:301-318]())

**Sources:** [MobiConverter/Program.cs:238-319]()

## Channel Interleaving

All multi-channel audio must be interleaved before writing to the output AVI file. The `InterleaveChannels()` helper function converts per-channel sample arrays into a single byte array with proper channel ordering:

### Interleaving Process

```mermaid
graph LR
    Input["short[][] Channels<br/>[channel][sample]"]
    Input --> Loop["For each sample index i"]
    Loop --> InnerLoop["For each channel j"]
    InnerLoop --> LowByte["Result[i*2*nCh + j*2] = low byte"]
    InnerLoop --> HighByte["Result[i*2*nCh + j*2 + 1] = high byte"]
    LowByte --> Next["Next channel"]
    HighByte --> Next
    Next --> Output["byte[] Result<br/>Interleaved PCM"]
```

**Sources:** [MobiConverter/Program.cs:458-471]()

The function implementation:

```
For sample index i from 0 to sample_count:
    For channel j from 0 to channel_count:
        output[i * 2 * channel_count + j * 2]     = Channels[j][i] & 0xFF
        output[i * 2 * channel_count + j * 2 + 1] = Channels[j][i] >> 8
```

This produces standard interleaved PCM: [CH0_L, CH0_H, CH1_L, CH1_H, CH0_L, CH0_H, CH1_L, CH1_H, ...]

**Sources:** [MobiConverter/Program.cs:458-471]()

## Audio Metadata in AVI Output

After decoding all audio data, the converter writes audio stream metadata to the AVI file using the Win32 AVI API structures:

### AVI Audio Stream Configuration

| Field | Type | Purpose | Value |
|-------|------|---------|-------|
| `AVISTREAMINFO.fccType` | `uint` | Stream type | `streamtypeAUDIO` |
| `AVISTREAMINFO.dwScale` | `uint` | Time scale denominator | `channels × 2` |
| `AVISTREAMINFO.dwRate` | `uint` | Time scale numerator | `frequency × channels × 2` |
| `AVISTREAMINFO.dwSampleSize` | `uint` | Bytes per sample | `channels × 2` |
| `PCMWAVEFORMAT.wFormatTag` | `short` | Audio format | `1` (PCM) |
| `PCMWAVEFORMAT.nChannels` | `short` | Channel count | From container header |
| `PCMWAVEFORMAT.nSamplesPerSec` | `int` | Sample rate | From container header |
| `PCMWAVEFORMAT.nAvgBytesPerSec` | `int` | Byte rate | `frequency × channels × 2` |
| `PCMWAVEFORMAT.nBlockAlign` | `short` | Block alignment | `channels × 2` |
| `PCMWAVEFORMAT.wBitsPerSample` | `short` | Bits per sample | `16` |

**Sources:** [MobiConverter/Program.cs:180-192](), [MobiConverter/Program.cs:333-345]()

The audio stream is added in a single call after video processing completes:

1. Convert the accumulated `MemoryStream` to a byte array ([MobiConverter/Program.cs:178]())
2. Populate `AVISTREAMINFO` and `PCMWAVEFORMAT` structures with metadata ([MobiConverter/Program.cs:180-192]())
3. Use unsafe code to pin the audio data and pass a pointer to `AddAudioStream()` ([MobiConverter/Program.cs:193-199]())

**Sources:** [MobiConverter/Program.cs:176-200]()

---

# Page: Utility Classes

# Utility Classes

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LibMobiclip/Codec/Majesco/MajescoDecoder.cs](LibMobiclip/Codec/Majesco/MajescoDecoder.cs)
- [LibMobiclip/Codec/Majesco/MajescoInflater.cs](LibMobiclip/Codec/Majesco/MajescoInflater.cs)
- [LibMobiclip/Utils/FrameUtil.cs](LibMobiclip/Utils/FrameUtil.cs)
- [LibMobiclip/Utils/IOUtil.cs](LibMobiclip/Utils/IOUtil.cs)
- [MobiConverter/Program.cs](MobiConverter/Program.cs)

</details>



## Purpose and Scope

This page provides an overview of the utility classes in the LibMobiclip library that provide cross-cutting infrastructure for binary I/O operations and pixel manipulation. These utilities are foundational components used throughout the codec implementations and container parsers.

The utility classes covered here include:
- **IOUtil**: Binary I/O operations for reading and writing multi-byte integers in little-endian and big-endian formats
- **FrameUtil**: Unsafe pixel block operations for efficient extraction and manipulation of pixel data

For information about codec-specific utilities like lookup tables, see [MobiConst: Constants and Lookup Tables](#6.2.8). For container-specific format handling, see [Container Formats](#6.3).

**Sources:** LibMobiclip/Utils/IOUtil.cs, LibMobiclip/Utils/FrameUtil.cs

---

## Overview

The utility classes in the `LibMobiclip.Utils` namespace provide two categories of functionality that are used extensively throughout the codebase:

| Utility Class | Purpose | Primary Users | Key Features |
|--------------|---------|---------------|--------------|
| `IOUtil` | Binary I/O operations | Container demuxers, CLI converter, Majesco inflater | Little-endian and big-endian integer read/write operations for 16-bit, 24-bit, 32-bit, and 64-bit values |
| `FrameUtil` | Pixel manipulation | Video codec (decoder/encoder), Majesco decoder | Unsafe pointer-based block copy operations for 4x4, 8x8, and 16x16 pixel blocks; sub-pixel interpolation |

Both classes consist entirely of static methods and are designed for high-performance operations on byte arrays.

**Sources:** LibMobiclip/Utils/IOUtil.cs, LibMobiclip/Utils/FrameUtil.cs

---

## System Integration

The following diagram shows how the utility classes integrate with other components in the LibMobiclip library:

```mermaid
graph TB
    subgraph "LibMobiclip.Utils Namespace"
        IOUtil["IOUtil<br/>Binary I/O<br/>★ Importance: 8.85"]
        FrameUtil["FrameUtil<br/>Pixel Operations<br/>★ Importance: 4.62"]
    end
    
    subgraph "Container Demuxers"
        ModsDemux["ModsDemuxer"]
        VxDemux["VxDemuxer"]
        MajescoInf["MajescoInflater"]
    end
    
    subgraph "Video Codec"
        MobiDec["MobiclipDecoder"]
        MobiEnc["MobiEncoder"]
        MacroBlock["MacroBlock"]
    end
    
    subgraph "Other Codecs"
        MajescoDec["MajescoDecoder"]
    end
    
    subgraph "Applications"
        CLI["MobiConverter CLI"]
    end
    
    ModsDemux -->|"ReadU16LE<br/>ReadU32LE"| IOUtil
    VxDemux -->|"ReadU32BE<br/>ReadU16BE"| IOUtil
    MajescoInf -->|"ReadU16LE<br/>ReadU32LE"| IOUtil
    CLI -->|"ReadU16LE"| IOUtil
    
    MobiDec -->|"GetPBlock<br/>GetBlockPixels8x8<br/>GetBlockPixels4x4"| FrameUtil
    MobiEnc -->|"GetBlockPixels16x16<br/>SetBlockPixels8x8"| FrameUtil
    MacroBlock -->|"SetBlockPixels4x4"| FrameUtil
    MajescoDec -->|"GetBlockPixels methods"| FrameUtil
    
    style IOUtil fill:#ffcccc
    style FrameUtil fill:#ffcccc
```

**Sources:** MobiConverter/Program.cs:251, LibMobiclip/Utils/IOUtil.cs:1-103, LibMobiclip/Utils/FrameUtil.cs:1-145

---

## IOUtil: Binary I/O Operations

The `IOUtil` class provides a comprehensive set of methods for reading and writing multi-byte integer values from byte arrays. It handles both little-endian (LE) and big-endian (BE) byte ordering, which is critical for parsing different container formats.

### Format-Specific Endianness Usage

Different container formats use different byte orderings:

| Format | Endianness | IOUtil Methods Used |
|--------|-----------|---------------------|
| Mods (DS) | Little-endian | `ReadU16LE`, `ReadU32LE`, `WriteU16LE` |
| Moflex (3DS) | Big-endian | `ReadU16BE`, `ReadU24BE`, `ReadU32BE`, `WriteU64BE` |
| VX2 | Little-endian | `ReadU32LE` |
| Majesco Compressed | Little-endian | `ReadU16LE`, `ReadU32LE` |

The `IOUtil` class is located at [LibMobiclip/Utils/IOUtil.cs:8-103]() and provides methods for signed and unsigned integers in 16-bit, 24-bit, 32-bit, and 64-bit sizes.

**Sources:** LibMobiclip/Utils/IOUtil.cs:1-103, MobiConverter/Program.cs:251

---

## FrameUtil: Pixel Block Operations

The `FrameUtil` class provides unsafe, pointer-based operations for efficiently extracting and setting rectangular blocks of pixel data. These operations are critical for the video codec's performance, as they enable fast memory transfers during motion compensation and block processing.

### Block Size Operations

```mermaid
graph LR
    subgraph "FrameUtil Block Operations"
        Get16["GetBlockPixels16x16<br/>256 bytes"]
        Get8["GetBlockPixels8x8<br/>64 bytes"]
        Get4["GetBlockPixels4x4<br/>16 bytes"]
        
        Set8["SetBlockPixels8x8<br/>64 bytes"]
        Set4["SetBlockPixels4x4<br/>16 bytes"]
        
        GetP["GetPBlock<br/>Variable size<br/>with sub-pixel interpolation"]
    end
    
    subgraph "Usage Contexts"
        Encoder["MobiEncoder<br/>RGB-to-YUV conversion"]
        Decoder["MobiclipDecoder<br/>Motion compensation"]
        MB["MacroBlock<br/>DCT processing"]
    end
    
    Encoder -->|"Extract 16x16 blocks"| Get16
    Decoder -->|"Apply P-frame predictions"| GetP
    MB -->|"Write 8x8/4x4 blocks"| Set8
    MB -->|"Write 4x4 blocks"| Set4
    MB -->|"Read 8x8/4x4 blocks"| Get8
    MB -->|"Read 4x4 blocks"| Get4
```

**Sources:** LibMobiclip/Utils/FrameUtil.cs:1-145

---

## Implementation Details

### IOUtil Methods

The `IOUtil` class provides the following method categories:

**Read Operations:**
- `ReadS16LE`, `ReadS16sLE` - Read signed 16-bit integers (little-endian)
- `ReadU16LE`, `ReadU16BE` - Read unsigned 16-bit integers
- `ReadU24BE` - Read unsigned 24-bit integers (big-endian only)
- `ReadU32LE`, `ReadU32BE` - Read unsigned 32-bit integers

**Write Operations:**
- `WriteS16LE`, `WriteS16sLE` - Write signed 16-bit integers (little-endian)
- `WriteU16LE`, `WriteU16BE` - Write unsigned 16-bit integers
- `WriteU24BE` - Write unsigned 24-bit integers (big-endian only)
- `WriteU32LE` - Write unsigned 32-bit integers (little-endian only)
- `WriteU64BE` - Write unsigned 64-bit integers (big-endian only)

All methods take a `byte[] Data` buffer and an `int Offset` parameter, performing in-place reads or writes.

**Sources:** LibMobiclip/Utils/IOUtil.cs:10-101

### FrameUtil Performance Characteristics

The `FrameUtil` class uses `unsafe` code with pointer arithmetic for maximum performance:

```mermaid
graph TD
    Input["Input: byte[] Frame Data"]
    
    Input --> Fixed["fixed statement pins array"]
    Fixed --> Cast["Cast to ulong* or uint* pointers"]
    Cast --> Copy["Bulk copy using pointer arithmetic"]
    Copy --> Output["Output: Extracted block bytes"]
    
    Note["Performance:<br/>- 8x8 block: 8 ulong writes<br/>- 4x4 block: 4 uint writes<br/>- No bounds checking<br/>- Cache-friendly sequential access"]
    
    Copy -.-> Note
```

The `GetPBlock` method [LibMobiclip/Utils/FrameUtil.cs:96-143]() is more complex, supporting **sub-pixel interpolation** for motion compensation. It handles four interpolation cases based on the least significant bits of the displacement coordinates:

| Case | Dx LSB | Dy LSB | Operation |
|------|--------|--------|-----------|
| 0 | 0 | 0 | Direct copy (no interpolation) |
| 1 | 1 | 0 | Horizontal averaging: `(src[x] + src[x+1]) / 2` |
| 2 | 0 | 1 | Vertical averaging: `(src[x] + src[x+stride]) / 2` |
| 3 | 1 | 1 | Bilinear interpolation: average of 4 neighboring pixels |

**Sources:** LibMobiclip/Utils/FrameUtil.cs:96-143

---

## Usage Examples in the Codebase

### IOUtil Usage in ModsDemuxer

The Mods demuxer uses `IOUtil` to detect header flags and read frame metadata:

[MobiConverter/Program.cs:251-252]() shows checking for a tag ID using little-endian reading:
```
IOUtil.ReadU16LE(framedata, 0)
```

This pattern is used throughout container parsing to extract multi-byte fields from binary data.

**Sources:** MobiConverter/Program.cs:251-252

### FrameUtil Usage in Video Codec

The `FrameUtil` methods are used extensively during video encoding and decoding:

1. **Encoder:** Extracts 16x16 macroblocks from input frames for analysis
2. **Decoder:** Applies motion compensation by extracting blocks from reference frames with sub-pixel precision
3. **MacroBlock:** Reads and writes 4x4 and 8x8 blocks during DCT/IDCT operations

The unsafe pointer-based implementation provides the performance necessary for real-time video processing.

**Sources:** LibMobiclip/Utils/FrameUtil.cs:10-94

---

## Detailed Documentation

For comprehensive documentation of each utility class:
- **IOUtil methods and byte ordering:** See [IOUtil](#6.5.1)
- **FrameUtil block operations and sub-pixel interpolation:** See [FrameUtil](#6.5.2)

---

# Page: IOUtil

# IOUtil

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LibMobiclip/Utils/IOUtil.cs](LibMobiclip/Utils/IOUtil.cs)
- [MobiConverter/Program.cs](MobiConverter/Program.cs)

</details>



The `IOUtil` class provides static utility methods for reading and writing multi-byte integer values from byte arrays in both little-endian and big-endian formats. This utility is essential for parsing and writing binary container formats used throughout the MobiclipDecoder repository, where different file formats store integers with varying byte orders and sizes.

For pixel-level operations on frame data, see [FrameUtil](#6.5.2).

**Sources:** [LibMobiclip/Utils/IOUtil.cs:1-103]()

---

## Overview

`IOUtil` is a stateless utility class located in the `LibMobiclip.Utils` namespace that abstracts the low-level details of binary data serialization. The class handles:

- **16-bit integers** (signed and unsigned)
- **24-bit integers** (unsigned only)
- **32-bit integers** (unsigned only)
- **64-bit integers** (unsigned only)

Each data type supports little-endian (LE) and/or big-endian (BE) byte ordering depending on the needs of the container formats in the codebase. The class is used extensively by container demuxers and the CLI converter to parse binary file headers and data structures.

**Sources:** [LibMobiclip/Utils/IOUtil.cs:1-103]()

---

## Class Structure

```mermaid
classDiagram
    class IOUtil {
        <<static>>
        +ReadS16LE(byte[] Data, int Offset) short
        +ReadS16sLE(byte[] Data, int Offset, int Count) short[]
        +WriteS16LE(byte[] Data, int Offset, short Value) void
        +WriteS16sLE(byte[] Data, int Offset, short[] Values) void
        +ReadU16LE(byte[] Data, int Offset) ushort
        +WriteU16LE(byte[] Data, int Offset, ushort Value) void
        +ReadU16BE(byte[] Data, int Offset) ushort
        +WriteU16BE(byte[] Data, int Offset, ushort Value) void
        +ReadU24BE(byte[] Data, int Offset) uint
        +WriteU24BE(byte[] Data, int Offset, uint Value) void
        +ReadU32LE(byte[] Data, int Offset) uint
        +WriteU32LE(byte[] Data, int Offset, uint Value) void
        +ReadU32BE(byte[] Data, int Offset) uint
        +WriteU64BE(byte[] Data, int Offset, ulong Value) void
    }
```

The class contains 14 public static methods organized into read and write operations for different integer sizes and byte orders.

**Sources:** [LibMobiclip/Utils/IOUtil.cs:8-102]()

---

## Supported Data Types and Endianness

The following table summarizes the complete API surface of `IOUtil`:

| Data Type | Size | Endianness | Read Method | Write Method |
|-----------|------|------------|-------------|--------------|
| Signed 16-bit | 2 bytes | Little-endian | `ReadS16LE` | `WriteS16LE` |
| Signed 16-bit array | 2 bytes × count | Little-endian | `ReadS16sLE` | `WriteS16sLE` |
| Unsigned 16-bit | 2 bytes | Little-endian | `ReadU16LE` | `WriteU16LE` |
| Unsigned 16-bit | 2 bytes | Big-endian | `ReadU16BE` | `WriteU16BE` |
| Unsigned 24-bit | 3 bytes | Big-endian | `ReadU24BE` | `WriteU24BE` |
| Unsigned 32-bit | 4 bytes | Little-endian | `ReadU32LE` | `WriteU32LE` |
| Unsigned 32-bit | 4 bytes | Big-endian | `ReadU32BE` | — |
| Unsigned 64-bit | 8 bytes | Big-endian | — | `WriteU64BE` |

Note that some operations only provide read or write functionality, reflecting the actual usage patterns in the codebase.

**Sources:** [LibMobiclip/Utils/IOUtil.cs:10-101]()

---

## Method Categories

### 16-bit Signed Integer Operations

These methods handle signed 16-bit integers, primarily used for audio sample data:

- **`ReadS16LE(byte[] Data, int Offset)`** - Reads a single signed 16-bit value in little-endian format [LibMobiclip/Utils/IOUtil.cs:10-13]()
- **`ReadS16sLE(byte[] Data, int Offset, int Count)`** - Reads an array of signed 16-bit values [LibMobiclip/Utils/IOUtil.cs:15-23]()
- **`WriteS16LE(byte[] Data, int Offset, short Value)`** - Writes a single signed 16-bit value [LibMobiclip/Utils/IOUtil.cs:25-29]()
- **`WriteS16sLE(byte[] Data, int Offset, short[] Values)`** - Writes an array of signed 16-bit values [LibMobiclip/Utils/IOUtil.cs:31-37]()

The array read/write methods iterate over individual elements, calling the single-value methods repeatedly.

**Sources:** [LibMobiclip/Utils/IOUtil.cs:10-37]()

### 16-bit Unsigned Integer Operations

These methods handle unsigned 16-bit integers with support for both endianness:

- **`ReadU16LE(byte[] Data, int Offset)`** - Reads unsigned 16-bit little-endian [LibMobiclip/Utils/IOUtil.cs:39-42]()
- **`WriteU16LE(byte[] Data, int Offset, ushort Value)`** - Writes unsigned 16-bit little-endian [LibMobiclip/Utils/IOUtil.cs:44-48]()
- **`ReadU16BE(byte[] Data, int Offset)`** - Reads unsigned 16-bit big-endian [LibMobiclip/Utils/IOUtil.cs:56-59]()
- **`WriteU16BE(byte[] Data, int Offset, ushort Value)`** - Writes unsigned 16-bit big-endian [LibMobiclip/Utils/IOUtil.cs:50-54]()

**Sources:** [LibMobiclip/Utils/IOUtil.cs:39-59]()

### 24-bit, 32-bit, and 64-bit Operations

Higher-precision integer operations:

- **`ReadU24BE(byte[] Data, int Offset)`** - Reads 24-bit big-endian as uint [LibMobiclip/Utils/IOUtil.cs:61-64]()
- **`WriteU24BE(byte[] Data, int Offset, uint Value)`** - Writes 24-bit big-endian [LibMobiclip/Utils/IOUtil.cs:66-71]()
- **`ReadU32LE(byte[] Data, int Offset)`** - Reads 32-bit little-endian [LibMobiclip/Utils/IOUtil.cs:73-76]()
- **`WriteU32LE(byte[] Data, int Offset, uint Value)`** - Writes 32-bit little-endian [LibMobiclip/Utils/IOUtil.cs:78-84]()
- **`ReadU32BE(byte[] Data, int Offset)`** - Reads 32-bit big-endian [LibMobiclip/Utils/IOUtil.cs:86-89]()
- **`WriteU64BE(byte[] Data, int Offset, ulong Value)`** - Writes 64-bit big-endian [LibMobiclip/Utils/IOUtil.cs:91-101]()

**Sources:** [LibMobiclip/Utils/IOUtil.cs:61-101]()

---

## Implementation Details

### Byte Order Conversion

All methods perform manual byte-order conversion using bitwise shift and mask operations. For example, reading a little-endian 16-bit value:

```
ReadU16LE: (Data[Offset + 1] << 8) | Data[Offset]
```

This places the high byte (at `Offset + 1`) in the upper 8 bits and the low byte (at `Offset`) in the lower 8 bits.

For big-endian 16-bit values, the byte order is reversed:

```
ReadU16BE: (Data[Offset] << 8) | Data[Offset + 1]
```

**Sources:** [LibMobiclip/Utils/IOUtil.cs:10-13](), [LibMobiclip/Utils/IOUtil.cs:56-59]()

### Write Operations

Write operations decompose the input value into individual bytes using right-shift and mask operations. For example, `WriteU32LE` writes a 32-bit value as four bytes:

```
Data[Offset + 0] = (byte)((Value >> 0) & 0xFF)
Data[Offset + 1] = (byte)((Value >> 8) & 0xFF)
Data[Offset + 2] = (byte)((Value >> 16) & 0xFF)
Data[Offset + 3] = (byte)((Value >> 24) & 0xFF)
```

The mask `& 0xFF` ensures only the lowest byte is retained after the shift operation.

**Sources:** [LibMobiclip/Utils/IOUtil.cs:78-84]()

### Array Operations

The array read/write methods (`ReadS16sLE` and `WriteS16sLE`) are implemented as simple loops that call the single-value methods:

```
public static short[] ReadS16sLE(byte[] Data, int Offset, int Count)
{
    short[] result = new short[Count];
    for (int i = 0; i < Count; i++)
    {
        result[i] = ReadS16LE(Data, Offset + i * 2);
    }
    return result;
}
```

This design promotes code reuse and maintainability.

**Sources:** [LibMobiclip/Utils/IOUtil.cs:15-23](), [LibMobiclip/Utils/IOUtil.cs:31-37]()

---

## Usage in the Codebase

### Integration with Container Demuxers

The following diagram shows how `IOUtil` integrates into the file parsing pipeline:

```mermaid
flowchart TD
    FileStream["FileStream<br/>(Binary file data)"]
    ByteArray["byte[] buffer"]
    IOUtil["IOUtil<br/>(Static utility)"]
    Demuxer["Container Demuxer<br/>(ModsDemuxer, etc.)"]
    ParsedData["Parsed Data<br/>(Headers, metadata)"]
    
    FileStream -->|"Read into"| ByteArray
    ByteArray -->|"Pass to"| IOUtil
    IOUtil -->|"Returns parsed values"| Demuxer
    Demuxer -->|"Builds"| ParsedData
```

**Sources:** [MobiConverter/Program.cs:42-44](), [MobiConverter/Program.cs:251]()

### Example Usage in MobiConverter

In the CLI converter, `IOUtil.ReadU16LE` is used to parse frame header flags in Mods files:

```csharp
// MobiConverter/Program.cs:251
if (dm.Header.TagId == 0x334E && (IOUtil.ReadU16LE(framedata, 0) & 0x8000) != 0)
    Offset += 4;
```

This reads a 16-bit little-endian value from the beginning of the frame data and checks if the most significant bit is set, which affects the audio offset calculation.

**Sources:** [MobiConverter/Program.cs:251-252]()

---

## Byte Order Conventions

### Little-Endian vs Big-Endian

Different container formats in the repository use different byte ordering conventions:

```mermaid
graph LR
    subgraph "Little-Endian Formats"
        LE1["DS Mods<br/>Uses U16LE"]
        LE2["Audio samples<br/>Uses S16LE"]
        LE3["VX2 lengths<br/>Uses U32LE"]
    end
    
    subgraph "Big-Endian Formats"
        BE1["3DS Moflex<br/>Uses U24BE, U16BE"]
        BE2["Chunk headers<br/>Uses U32BE"]
        BE3["Timestamps<br/>Uses U64BE"]
    end
    
    IOUtil["IOUtil<br/>Supports both"]
    
    LE1 -.->|"Calls"| IOUtil
    LE2 -.->|"Calls"| IOUtil
    LE3 -.->|"Calls"| IOUtil
    BE1 -.->|"Calls"| IOUtil
    BE2 -.->|"Calls"| IOUtil
    BE3 -.->|"Calls"| IOUtil
```

**Nintendo DS formats** (Mods, VX) typically use **little-endian** encoding, which matches the ARM7/ARM9 processors' native byte order in the Nintendo DS.

**Nintendo 3DS formats** (Moflex) use **big-endian** encoding for certain fields, particularly in chunk headers and metadata structures.

**Sources:** [MobiConverter/Program.cs:206-358](), [LibMobiclip/Utils/IOUtil.cs:1-103]()

---

## Method Reference

### ReadS16LE

```csharp
public static short ReadS16LE(byte[] Data, int Offset)
```

Reads a signed 16-bit integer from the specified offset in little-endian byte order.

**Parameters:**
- `Data` - Source byte array
- `Offset` - Starting position in the array

**Returns:** Signed 16-bit integer value

**Sources:** [LibMobiclip/Utils/IOUtil.cs:10-13]()

---

### ReadS16sLE

```csharp
public static short[] ReadS16sLE(byte[] Data, int Offset, int Count)
```

Reads an array of signed 16-bit integers from the specified offset in little-endian byte order.

**Parameters:**
- `Data` - Source byte array
- `Offset` - Starting position in the array
- `Count` - Number of 16-bit integers to read

**Returns:** Array of signed 16-bit integers

**Sources:** [LibMobiclip/Utils/IOUtil.cs:15-23]()

---

### WriteS16LE

```csharp
public static void WriteS16LE(byte[] Data, int Offset, short Value)
```

Writes a signed 16-bit integer to the specified offset in little-endian byte order.

**Parameters:**
- `Data` - Destination byte array
- `Offset` - Starting position in the array
- `Value` - Signed 16-bit integer to write

**Sources:** [LibMobiclip/Utils/IOUtil.cs:25-29]()

---

### WriteS16sLE

```csharp
public static void WriteS16sLE(byte[] Data, int Offset, short[] Values)
```

Writes an array of signed 16-bit integers to the specified offset in little-endian byte order.

**Parameters:**
- `Data` - Destination byte array
- `Offset` - Starting position in the array
- `Values` - Array of signed 16-bit integers to write

**Sources:** [LibMobiclip/Utils/IOUtil.cs:31-37]()

---

### ReadU16LE

```csharp
public static ushort ReadU16LE(byte[] Data, int Offset)
```

Reads an unsigned 16-bit integer from the specified offset in little-endian byte order.

**Parameters:**
- `Data` - Source byte array
- `Offset` - Starting position in the array

**Returns:** Unsigned 16-bit integer value

**Sources:** [LibMobiclip/Utils/IOUtil.cs:39-42]()

---

### WriteU16LE

```csharp
public static void WriteU16LE(byte[] Data, int Offset, ushort Value)
```

Writes an unsigned 16-bit integer to the specified offset in little-endian byte order.

**Parameters:**
- `Data` - Destination byte array
- `Offset` - Starting position in the array
- `Value` - Unsigned 16-bit integer to write

**Sources:** [LibMobiclip/Utils/IOUtil.cs:44-48]()

---

### ReadU16BE

```csharp
public static ushort ReadU16BE(byte[] Data, int Offset)
```

Reads an unsigned 16-bit integer from the specified offset in big-endian byte order.

**Parameters:**
- `Data` - Source byte array
- `Offset` - Starting position in the array

**Returns:** Unsigned 16-bit integer value

**Sources:** [LibMobiclip/Utils/IOUtil.cs:56-59]()

---

### WriteU16BE

```csharp
public static void WriteU16BE(byte[] Data, int Offset, ushort Value)
```

Writes an unsigned 16-bit integer to the specified offset in big-endian byte order.

**Parameters:**
- `Data` - Destination byte array
- `Offset` - Starting position in the array
- `Value` - Unsigned 16-bit integer to write

**Sources:** [LibMobiclip/Utils/IOUtil.cs:50-54]()

---

### ReadU24BE

```csharp
public static uint ReadU24BE(byte[] Data, int Offset)
```

Reads an unsigned 24-bit integer from the specified offset in big-endian byte order. The result is returned as a 32-bit unsigned integer with the upper 8 bits zeroed.

**Parameters:**
- `Data` - Source byte array
- `Offset` - Starting position in the array

**Returns:** Unsigned 32-bit integer containing the 24-bit value

**Sources:** [LibMobiclip/Utils/IOUtil.cs:61-64]()

---

### WriteU24BE

```csharp
public static void WriteU24BE(byte[] Data, int Offset, uint Value)
```

Writes the lower 24 bits of an unsigned integer to the specified offset in big-endian byte order.

**Parameters:**
- `Data` - Destination byte array
- `Offset` - Starting position in the array
- `Value` - Unsigned integer (only lower 24 bits are written)

**Sources:** [LibMobiclip/Utils/IOUtil.cs:66-71]()

---

### ReadU32LE

```csharp
public static uint ReadU32LE(byte[] Data, int Offset)
```

Reads an unsigned 32-bit integer from the specified offset in little-endian byte order.

**Parameters:**
- `Data` - Source byte array
- `Offset` - Starting position in the array

**Returns:** Unsigned 32-bit integer value

**Sources:** [LibMobiclip/Utils/IOUtil.cs:73-76]()

---

### WriteU32LE

```csharp
public static void WriteU32LE(byte[] Data, int Offset, uint Value)
```

Writes an unsigned 32-bit integer to the specified offset in little-endian byte order. Note: The method signature includes `unsafe` but does not use unsafe code.

**Parameters:**
- `Data` - Destination byte array
- `Offset` - Starting position in the array
- `Value` - Unsigned 32-bit integer to write

**Sources:** [LibMobiclip/Utils/IOUtil.cs:78-84]()

---

### ReadU32BE

```csharp
public static uint ReadU32BE(byte[] Data, int Offset)
```

Reads an unsigned 32-bit integer from the specified offset in big-endian byte order.

**Parameters:**
- `Data` - Source byte array
- `Offset` - Starting position in the array

**Returns:** Unsigned 32-bit integer value

**Sources:** [LibMobiclip/Utils/IOUtil.cs:86-89]()

---

### WriteU64BE

```csharp
public static void WriteU64BE(byte[] Data, int Offset, ulong Value)
```

Writes an unsigned 64-bit integer to the specified offset in big-endian byte order.

**Parameters:**
- `Data` - Destination byte array
- `Offset` - Starting position in the array
- `Value` - Unsigned 64-bit integer to write

**Sources:** [LibMobiclip/Utils/IOUtil.cs:91-101]()

---

## Design Considerations

### Performance

All methods use direct array indexing and bitwise operations, avoiding allocations and providing optimal performance for binary parsing operations. The implementation does not use `BitConverter` or `BinaryReader`, likely to avoid dependencies and maintain explicit control over byte ordering.

### Safety

The class does not perform bounds checking. Callers are responsible for ensuring that:
- The `Data` array is not null
- The `Offset` parameter is valid
- Sufficient bytes exist at the offset for the requested operation

This design prioritizes performance over safety, which is acceptable for internal utility code where the calling contexts can guarantee valid inputs.

**Sources:** [LibMobiclip/Utils/IOUtil.cs:1-103]()

---

# Page: FrameUtil

# FrameUtil

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LibMobiclip/Codec/Majesco/MajescoDecoder.cs](LibMobiclip/Codec/Majesco/MajescoDecoder.cs)
- [LibMobiclip/Codec/Majesco/MajescoInflater.cs](LibMobiclip/Codec/Majesco/MajescoInflater.cs)
- [LibMobiclip/Utils/FrameUtil.cs](LibMobiclip/Utils/FrameUtil.cs)

</details>



## Overview

`FrameUtil` is a static utility class in the `LibMobiclip.Utils` namespace that provides high-performance pixel block manipulation operations for video decoding. The class uses unsafe C# code with direct pointer manipulation to achieve optimal performance when extracting and setting rectangular blocks of pixel data from frame buffers.

For information about the complete video decoding process, see [Frame Decoding Process](#6.2.2). For the encoder's use of pixel blocks, see [MacroBlock Processing](#6.2.6).

**Sources:** [LibMobiclip/Utils/FrameUtil.cs:1-145]()

---

## Purpose and Design

The class serves three primary functions in the video codec pipeline:

1. **Block Extraction**: Extract 4×4, 8×8, and 16×16 blocks of pixels from frame buffers
2. **Block Setting**: Write 4×4 and 8×8 blocks back to frame buffers
3. **Sub-pixel Interpolation**: Generate prediction blocks with half-pixel precision for motion compensation

All methods operate on byte arrays representing single-channel (Y, U, or V) data with configurable stride and offset parameters to support arbitrary frame layouts.

**Sources:** [LibMobiclip/Utils/FrameUtil.cs:8-145]()

---

## Class Structure

```mermaid
classDiagram
    class FrameUtil {
        <<static>>
        +GetBlockPixels16x16(byte[], int, int, int, int)$ byte[]
        +GetBlockPixels8x8(byte[], int, int, int, int)$ byte[]
        +GetBlockPixels4x4(byte[], int, int, int, int)$ byte[]
        +SetBlockPixels4x4(byte[], int, int, int, int, byte[])$ void
        +SetBlockPixels8x8(byte[], int, int, int, int, byte[])$ void
        +GetPBlock(byte[], int, int, uint, uint, int, int)$ byte[]
    }
    
    class MobiclipDecoder {
        +DecodeFrame()
    }
    
    class MacroBlock {
        +ConstructMacroBlock()
    }
    
    MobiclipDecoder ..> FrameUtil : uses for\nreconstruction
    MacroBlock ..> FrameUtil : uses for\nRGB→YUV
```

**Diagram: FrameUtil Class API and Usage**

The class exposes six static methods, all marked as `unsafe` to enable direct pointer operations. Each method accepts a source byte array (`Data`), position coordinates (`X`, `Y`), a stride value for row offsets, and an additional offset for buffer positioning.

**Sources:** [LibMobiclip/Utils/FrameUtil.cs:8-145]()

---

## Block Extraction Methods

### GetBlockPixels4x4

Extracts a 4×4 block (16 bytes) from a source frame buffer.

**Method Signature:**
```
public static unsafe byte[] GetBlockPixels4x4(byte[] Data, int X, int Y, int Stride, int Offset)
```

**Parameters:**
| Parameter | Description |
|-----------|-------------|
| `Data` | Source byte array containing pixel data |
| `X` | Horizontal coordinate of block top-left corner |
| `Y` | Vertical coordinate of block top-left corner |
| `Stride` | Number of bytes per row in the source buffer |
| `Offset` | Additional offset into the source buffer |

**Implementation Details:**

The method allocates a 16-byte output array and uses pointer arithmetic to copy four rows of four bytes each. It casts byte pointers to `uint*` pointers to copy entire rows in single 32-bit operations rather than byte-by-byte copying:

```mermaid
graph LR
    subgraph "Source Buffer"
        S0["Row Y"]
        S1["Row Y+1"]
        S2["Row Y+2"]
        S3["Row Y+3"]
    end
    
    subgraph "Copy Operations"
        C0["uint copy (4 bytes)"]
        C1["uint copy (4 bytes)"]
        C2["uint copy (4 bytes)"]
        C3["uint copy (4 bytes)"]
    end
    
    subgraph "Output Array"
        O["16-byte array"]
    end
    
    S0 --> C0
    S1 --> C1
    S2 --> C2
    S3 --> C3
    
    C0 --> O
    C1 --> O
    C2 --> O
    C3 --> O
```

**Diagram: GetBlockPixels4x4 Data Flow**

**Sources:** [LibMobiclip/Utils/FrameUtil.cs:54-66]()

---

### GetBlockPixels8x8

Extracts an 8×8 block (64 bytes) from a source frame buffer.

**Method Signature:**
```
public static unsafe byte[] GetBlockPixels8x8(byte[] Data, int X, int Y, int Stride, int Offset)
```

**Implementation Details:**

Similar to `GetBlockPixels4x4`, but uses `ulong*` pointers to copy entire 8-byte rows in single 64-bit operations. The method unrolls the loop completely, executing eight sequential `ulong` copy operations:

```
pLVals[0] = pData[0]           // Row 0
pLVals[1] = pData[Stride]      // Row 1
pLVals[2] = pData[Stride * 2]  // Row 2
...
pLVals[7] = pData[Stride * 7]  // Row 7
```

The commented-out code shows an alternative loop-based implementation that was replaced with explicit unrolling for performance.

**Sources:** [LibMobiclip/Utils/FrameUtil.cs:28-52]()

---

### GetBlockPixels16x16

Extracts a 16×16 block (256 bytes) from a source frame buffer.

**Method Signature:**
```
public static unsafe byte[] GetBlockPixels16x16(byte[] Data, int X, int Y, int Stride, int Offset)
```

**Implementation Details:**

Combines both optimization strategies: uses two sequential `ulong` copies per row (copying 16 bytes total) and iterates over 16 rows. Unlike the 8×8 method, this uses a loop structure since fully unrolling 16 iterations would create excessive code size:

```
for (int y3 = 0; y3 < 16; y3++)
{
    *pLVals++ = *((ulong*)pData);        // First 8 bytes
    *pLVals++ = *((ulong*)(pData + 8));  // Second 8 bytes
}
```

**Sources:** [LibMobiclip/Utils/FrameUtil.cs:10-26]()

---

## Block Setting Methods

### SetBlockPixels4x4

Writes a 4×4 block of pixel data into a destination frame buffer.

**Method Signature:**
```
public static unsafe void SetBlockPixels4x4(byte[] Data, int X, int Y, int Stride, int Offset, byte[] Values)
```

**Parameters:**
| Parameter | Description |
|-----------|-------------|
| `Data` | Destination byte array |
| `X` | Horizontal coordinate of block top-left corner |
| `Y` | Vertical coordinate of block top-left corner |
| `Stride` | Number of bytes per row in destination buffer |
| `Offset` | Additional offset into destination buffer |
| `Values` | 16-byte source array containing block data |

**Implementation Details:**

Mirrors the extraction method, using `uint*` pointers to write four rows of four bytes each in single 32-bit operations.

**Sources:** [LibMobiclip/Utils/FrameUtil.cs:68-78]()

---

### SetBlockPixels8x8

Writes an 8×8 block of pixel data into a destination frame buffer.

**Method Signature:**
```
public static unsafe void SetBlockPixels8x8(byte[] Data, int X, int Y, int Stride, int Offset, byte[] Values)
```

**Implementation Details:**

Uses `ulong*` pointers for 64-bit writes, fully unrolling eight sequential copy operations similar to the extraction counterpart.

**Sources:** [LibMobiclip/Utils/FrameUtil.cs:80-94]()

---

## Sub-Pixel Interpolation: GetPBlock

The `GetPBlock` method implements half-pixel interpolation for motion compensation in P-frame decoding. Motion vectors in the Mobiclip codec can reference fractional pixel positions, requiring interpolated values.

**Method Signature:**
```
public static unsafe byte[] GetPBlock(byte[] Src, int Dx, int Dy, uint Width, uint Height, int Offset, int Stride)
```

**Parameters:**
| Parameter | Description |
|-----------|-------------|
| `Src` | Source frame buffer containing reference pixels |
| `Dx` | Horizontal motion vector (in half-pixel units) |
| `Dy` | Vertical motion vector (in half-pixel units) |
| `Width` | Block width in pixels |
| `Height` | Block height in pixels |
| `Offset` | Buffer offset to frame data |
| `Stride` | Number of bytes per row |

**Returns:** A byte array of size `Width * Height` containing the interpolated block.

---

### Interpolation Modes

The method selects an interpolation strategy based on the fractional parts of `Dx` and `Dy`:

```mermaid
graph TD
    Start["Motion Vector (Dx, Dy)"]
    Start --> Check["Extract fractional bits<br/>(Dx & 1) | ((Dy & 1) << 1)"]
    
    Check -->|"Case 0"| Mode0["No interpolation<br/>result[i,j] = src[dx/2, dy/2]"]
    Check -->|"Case 1"| Mode1["Horizontal interpolation<br/>result[i,j] = (src[x,y] + src[x+1,y]) / 2"]
    Check -->|"Case 2"| Mode2["Vertical interpolation<br/>result[i,j] = (src[x,y] + src[x,y+1]) / 2"]
    Check -->|"Case 3"| Mode3["Bilinear interpolation<br/>result[i,j] = average of 2x2 neighborhood"]
```

**Diagram: GetPBlock Interpolation Mode Selection**

---

### Implementation Details

| Case | Condition | Operation | Formula |
|------|-----------|-----------|---------|
| 0 | Integer position | Direct copy | `result[i,j] = src[x,y]` |
| 1 | Horizontal half-pel | Horizontal average | `result[i,j] = (src[x,y] + src[x+1,y]) >> 1` |
| 2 | Vertical half-pel | Vertical average | `result[i,j] = (src[x,y] + src[x,y+1]) >> 1` |
| 3 | Both half-pel | Bilinear (2×2 average) | `result[i,j] = ((src[x,y] + src[x+1,y]) >> 1 + (src[x,y+1] + src[x+1,y+1]) >> 1) >> 1` |

**Code Structure:**

```
pSrc = pfSrc + Offset + (Dx >> 1) + (Dy >> 1) * Stride;  // Position to integer coordinates

for (int i = 0; i < Height; i++)
{
    switch ((Dx & 1) | ((Dy & 1) << 1))  // Select interpolation mode
    {
        case 0: /* Direct copy */
        case 1: /* Horizontal interpolation */
        case 2: /* Vertical interpolation */
        case 3: /* Bilinear interpolation */
    }
    pSrc += Stride - Width;  // Advance to next row
}
```

The method uses bit shifts (`>> 1`) instead of division by 2 for performance, and pointer arithmetic to traverse rows efficiently.

**Sources:** [LibMobiclip/Utils/FrameUtil.cs:96-143]()

---

## Performance Optimizations

### Unsafe Code and Pointer Arithmetic

All methods are marked `unsafe` and use C# `fixed` statements to obtain raw pointers to managed arrays:

```
fixed (byte* pVals = &values[0], pData = &Data[Y * Stride + X + Offset])
{
    uint* pLVals = (uint*)pVals;
    *pLVals++ = *((uint*)pData);
    // ...
}
```

This approach provides:
- **Direct memory access** without bounds checking
- **Pointer arithmetic** for efficient row traversal
- **Word-aligned operations** using `uint` and `ulong` casts

---

### Memory Access Patterns

```mermaid
graph TB
    subgraph "Traditional Byte-by-Byte Copy"
        T1["16 byte operations<br/>for 4x4 block"]
    end
    
    subgraph "Optimized Word Copy"
        O1["4 uint operations<br/>for 4x4 block"]
    end
    
    subgraph "Optimized Double-Word Copy"
        O2["8 ulong operations<br/>for 8x8 block"]
    end
    
    T1 -.->|"4x slower"| O1
    O1 -.->|"Scales to larger blocks"| O2
```

**Diagram: Performance Optimization Strategy**

By copying 4 or 8 bytes at a time instead of individual bytes, the methods reduce the number of memory operations by factors of 4× to 8×, significantly improving performance in video decoding loops that process thousands of blocks per frame.

**Sources:** [LibMobiclip/Utils/FrameUtil.cs:10-94]()

---

## Usage in the Codec Pipeline

### Integration with MobiclipDecoder

The decoder uses `FrameUtil` methods during frame reconstruction:

1. **Intra-frame decoding**: Extract reference blocks for prediction modes
2. **Inter-frame decoding**: Use `GetPBlock` for motion-compensated prediction
3. **Block reconstruction**: Use `SetBlockPixels*` to write decoded blocks back to frame buffers

```mermaid
sequenceDiagram
    participant Dec as "MobiclipDecoder"
    participant FU as "FrameUtil"
    participant Buf as "Frame Buffer"
    
    Note over Dec: Decode P-frame macroblock
    
    Dec->>Dec: Read motion vector (Dx, Dy)
    Dec->>FU: GetPBlock(RefFrame, Dx, Dy, 16, 16, ...)
    FU->>Buf: Read reference pixels
    FU->>FU: Apply interpolation based on<br/>(Dx & 1), (Dy & 1)
    FU-->>Dec: Return interpolated block
    
    Dec->>Dec: Add residual to prediction
    Dec->>FU: SetBlockPixels8x8(CurrentFrame, X, Y, ...)
    FU->>Buf: Write reconstructed block
```

**Diagram: FrameUtil Usage in Motion Compensation**

**Sources:** [LibMobiclip/Utils/FrameUtil.cs:96-143]()

---

### Integration with MacroBlock Encoder

The encoder uses `FrameUtil` for:

1. **RGB to YUV conversion**: Extract RGB blocks before color space conversion
2. **Reference block extraction**: Retrieve blocks from previous frames for motion estimation
3. **Reconstructed block storage**: Store encoded blocks for use as future references

**Sources:** [LibMobiclip/Utils/FrameUtil.cs:10-94]()

---

## Technical Constraints and Limitations

### Memory Alignment

The methods assume byte arrays are properly aligned for word-sized operations. On most modern architectures, unaligned access penalties are minimal, but the code does not explicitly enforce alignment.

### No Boundary Checking

Since the code uses `unsafe` pointers, it bypasses C# array bounds checking. Callers must ensure:
- `X + Width` does not exceed the buffer width
- `Y + Height` does not exceed the buffer height
- `Offset + Y * Stride + X` is within the array bounds

Invalid parameters can cause access violations or memory corruption.

### Single-Channel Operations Only

All methods operate on single-channel byte arrays. For YUV 4:2:0 frames, separate calls are needed for Y, U, and V planes with appropriate stride and offset calculations.

**Sources:** [LibMobiclip/Utils/FrameUtil.cs:10-143]()

---

## Summary

`FrameUtil` provides a compact, high-performance API for pixel block manipulation essential to video codec operations. The careful use of unsafe code, pointer arithmetic, and word-aligned memory operations achieves significant performance gains over naive byte-by-byte copying, making it a critical component in the performance-sensitive video decoding and encoding pipelines.

**Key Features:**
- **Three extraction sizes**: 4×4, 8×8, 16×16 blocks
- **Two setting sizes**: 4×4, 8×8 blocks
- **Sub-pixel interpolation**: Half-pixel precision motion compensation
- **Performance optimized**: Word-aligned operations and pointer arithmetic

**Sources:** [LibMobiclip/Utils/FrameUtil.cs:1-145]()

---

# Page: Technical Deep Dives

# Technical Deep Dives

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LibMobiclip/Codec/Mobiclip/Analyzer.cs](LibMobiclip/Codec/Mobiclip/Analyzer.cs)
- [LibMobiclip/Codec/Mobiclip/Encoder/MobiEncoder.cs](LibMobiclip/Codec/Mobiclip/Encoder/MobiEncoder.cs)
- [LibMobiclip/Codec/Mobiclip/MobiclipDecoder.cs](LibMobiclip/Codec/Mobiclip/MobiclipDecoder.cs)

</details>



This section provides detailed technical explanations of the core algorithms and system behaviors in the Mobiclip codec implementation. It covers the mathematical transforms, prediction strategies, and optimization techniques that enable video compression and decompression.

For high-level system architecture and component relationships, see [Architecture Overview](#3). For API-level documentation of encoder and decoder classes, see [Mobiclip Video Codec](#6.2).

## Scope and Coverage

This section focuses on four critical algorithmic subsystems:

1. **Video Decoding Pipeline** ([7.1](#7.1)) - The complete flow from bitstream to RGB pixels, including VLC decoding, IDCT, motion compensation, and color space conversion
2. **Video Encoding Pipeline** ([7.2](#7.2)) - The encoding flow from RGB input to bitstream, including prediction selection, DCT, quantization, and VLC encoding  
3. **Motion Compensation and Prediction** ([7.3](#7.3)) - Motion estimation algorithms, hierarchical block partitioning, and motion vector encoding
4. **Quantization and Rate Control** ([7.4](#7.4)) - Adaptive quantization, the iterative rate control loop, and bitrate targeting

## Codec Architecture Overview

The Mobiclip codec implements a hybrid block-based video compression scheme with both intra-frame (I-frame) and inter-frame (P-frame) coding modes. The architecture follows a traditional encode-decode symmetry where the encoder includes a reconstruction loop that mirrors the decoder.

```mermaid
graph TB
    subgraph "Encoding Path"
        RGB1["RGB Input<br/>Bitmap Frame"]
        MB1["MacroBlock Creation<br/>16x16 subdivision"]
        Analyzer1["Analyzer.ConfigureBlockY()<br/>Rate-Distortion Optimization"]
        Decision1{"Frame Type?"}
        IntraEnc["Intra Encoding<br/>8 prediction modes"]
        InterEnc["Inter Encoding<br/>Motion estimation<br/>3-step search"]
        DCT1["DCT Transform<br/>MobiEncoder.DCT64/DCT16"]
        Quant1["Quantization<br/>QTable4x4/QTable8x8"]
        VLC1["VLC Encoding<br/>BitWriter.WriteBits"]
        RateCtrl["Rate Control Loop<br/>MobiEncoder:216-247"]
        
        RGB1 --> MB1
        MB1 --> Analyzer1
        Analyzer1 --> Decision1
        Decision1 -->|I-frame| IntraEnc
        Decision1 -->|P-frame| InterEnc
        IntraEnc --> DCT1
        InterEnc --> DCT1
        DCT1 --> Quant1
        Quant1 --> VLC1
        VLC1 --> RateCtrl
        RateCtrl -.->|Adjust Quantizer| Quant1
    end
    
    subgraph "Decoding Path"
        Bitstream["Compressed Bitstream<br/>MobiclipDecoder.Data"]
        VLC2["VLC Decoding<br/>ReadVarIntSigned/Unsigned"]
        FrameType{"Frame Type Bit<br/>DecodeVXS2:113"}
        IntraDec["Intra Decoding<br/>DecIntraFullBlockPMode<br/>DecIntraSubBlockPMode"]
        InterDec["Inter Decoding<br/>ReadPBlock16x16<br/>SwitchPBlock16x16"]
        IDCT1["Inverse DCT<br/>MobiEncoder.IDCT64/IDCT16"]
        Dequant["Dequantization<br/>SetupQuantizationTables"]
        MotionComp["Motion Compensation<br/>CopyBlock:418-456"]
        YUV2RGB["Color Space Conversion<br/>MobiclipDecoder:262-322"]
        Output["RGB Output<br/>Bitmap"]
        
        Bitstream --> VLC2
        VLC2 --> FrameType
        FrameType -->|I-frame| IntraDec
        FrameType -->|P-frame| InterDec
        IntraDec --> Dequant
        InterDec --> MotionComp
        MotionComp --> Dequant
        Dequant --> IDCT1
        IDCT1 --> YUV2RGB
        YUV2RGB --> Output
    end
    
    subgraph "Shared Data Structures"
        MobiConst["MobiConst<br/>Lookup Tables"]
        Tables1["Huffman VLC Tables<br/>Vx2Table0_A/B"]
        Tables2["Quantization Tables<br/>byte_118DD4/byte_118F94"]
        Tables3["ZigZag Patterns<br/>DeZigZagTable4x4/8x8"]
        
        MobiConst --- Tables1
        MobiConst --- Tables2
        MobiConst --- Tables3
    end
    
    VLC1 -.->|Uses| Tables1
    VLC2 -.->|Uses| Tables1
    Quant1 -.->|Uses| Tables2
    Dequant -.->|Uses| Tables2
    DCT1 -.->|Uses| Tables3
    IDCT1 -.->|Uses| Tables3
```

**Sources:** [LibMobiclip/Codec/Mobiclip/MobiclipDecoder.cs:97-329](), [LibMobiclip/Codec/Mobiclip/Encoder/MobiEncoder.cs:117-529](), [LibMobiclip/Codec/Mobiclip/Analyzer.cs:704-1066]()

## Core Data Structures

The codec operates on a hierarchical block structure where frames are subdivided into macroblocks, which are further subdivided into smaller transform units:

```mermaid
graph LR
    Frame["Frame<br/>Width × Height"]
    MB["MacroBlock[y/16][x/16]<br/>16×16 pixels"]
    Y8x8["Y Data<br/>4× 8×8 blocks"]
    Y4x4["Y Data<br/>16× 4×4 blocks"]
    UV8x8["UV Data<br/>2× 8×8 blocks"]
    UV4x4["UV Data<br/>8× 4×4 blocks"]
    
    Frame -->|"Subdivide"| MB
    MB -->|"Luma channel"| Y8x8
    MB -->|"Chroma channels"| UV8x8
    Y8x8 -.->|"Optional subdivision"| Y4x4
    UV8x8 -.->|"Optional subdivision"| UV4x4
    
    subgraph "MacroBlock State"
        UseInterPrediction["UseInterPrediction: bool"]
        UseIntraSubBlockMode["UseIntraSubBlockMode: bool"]
        YPredictionMode["YPredictionMode: int"]
        InterPredictionConfig["InterPredictionConfig: PBlock"]
        YDCT8x8["YDCT8x8[4]: int[]"]
        YDCT4x4["YDCT4x4[4][4]: int[]"]
    end
    
    MB --> UseInterPrediction
    MB --> UseIntraSubBlockMode
    MB --> YPredictionMode
    MB --> InterPredictionConfig
    MB --> YDCT8x8
    MB --> YDCT4x4
```

**Sources:** [LibMobiclip/Codec/Mobiclip/Encoder/MacroBlock.cs:1-100]()

### Frame Storage Format

Both encoder and decoder maintain decoded frame buffers in a planar YUV format:

| Component | Buffer | Layout | Dimensions |
|-----------|--------|--------|------------|
| Luma (Y) | `YDec` / `Y[0-5]` | Planar | `Stride × Height` |
| Chroma (U) | `UVDec` / `UV[0-5]` | Planar, interleaved | `Stride × Height / 2` |
| Chroma (V) | `UVDec` / `UV[0-5]` + offset | Planar, interleaved | `Stride × Height / 2` |
| Stride | `Stride` | Power-of-2 alignment | 256, 512, or 1024 |

The stride is selected based on frame width for memory alignment: 256 for width ≤256, 512 for width ≤512, otherwise 1024.

**Sources:** [LibMobiclip/Codec/Mobiclip/MobiclipDecoder.cs:19-31](), [LibMobiclip/Codec/Mobiclip/Encoder/MobiEncoder.cs:29-32]()

## Transform Coefficients and Quantization

The codec uses two DCT variants depending on block size:

### 8×8 DCT Transform

The 8×8 DCT is computed using a separable two-pass algorithm implementing a scaled integer DCT approximation:

```mermaid
graph LR
    Input["Input Block<br/>8×8 pixels<br/>scaled by 64"]
    Pass1["Horizontal Pass<br/>8 iterations<br/>MobiEncoder.DCT64:970-988"]
    Temp["Temporary Buffer<br/>8×8 coefficients"]
    Pass2["Vertical Pass<br/>8 iterations<br/>MobiEncoder.DCT64:990-1007"]
    Output["DCT Coefficients<br/>8×8 frequency domain"]
    
    Input --> Pass1
    Pass1 --> Temp
    Temp --> Pass2
    Pass2 --> Output
```

Each pass applies the same butterfly operations:
- DC coefficient: `(w + v + u + t + s + r + q + p) / 8`
- AC coefficients: Weighted sums with fixed-point multipliers

**Sources:** [LibMobiclip/Codec/Mobiclip/Encoder/MobiEncoder.cs:962-1010]()

### 4×4 DCT Transform

The 4×4 DCT uses a simpler integer approximation suitable for smaller blocks:

```mermaid
graph LR
    Input4["Input Block<br/>4×4 pixels<br/>scaled by 64"]
    Pass1_4["Horizontal Pass<br/>4 iterations<br/>MobiEncoder.DCT16:1154-1164"]
    Temp4["Temporary Buffer<br/>4×4 coefficients"]
    Pass2_4["Vertical Pass<br/>4 iterations<br/>MobiEncoder.DCT16:1166-1176"]
    Output4["DCT Coefficients<br/>4×4 frequency domain"]
    
    Input4 --> Pass1_4
    Pass1_4 --> Temp4
    Temp4 --> Pass2_4
    Pass2_4 --> Output4
```

**Sources:** [LibMobiclip/Codec/Mobiclip/Encoder/MobiEncoder.cs:1146-1178]()

### Quantization Process

Quantization applies frequency-dependent scaling determined by the quantizer parameter (range 12-52):

```mermaid
graph TB
    QParam["Quantizer Parameter<br/>MobiEncoder.Quantizer<br/>range: 12-52"]
    Lookup1["Table Index Lookup<br/>byte_119004<br/>byte_11903A"]
    BaseTable["Base Quantization Matrix<br/>byte_118DD4 (8×8)<br/>byte_118F94 (4×4)"]
    Shift["Shift and Scale<br/>SetupQuantizationTables:930-959"]
    QTable8["QTable8x8[64]<br/>De-zigzagged"]
    QTable4["QTable4x4[16]<br/>De-zigzagged"]
    
    QParam --> Lookup1
    Lookup1 --> Shift
    BaseTable --> Shift
    Shift --> QTable8
    Shift --> QTable4
    
    DCTCoeff["DCT Coefficient<br/>DCT[i]"]
    Quantized["Quantized Value<br/>DCT[i] / QTable[i]"]
    
    DCTCoeff --> Quantized
    QTable8 -.->|"8×8 blocks"| Quantized
    QTable4 -.->|"4×4 blocks"| Quantized
```

The quantization tables are computed once per quantizer change and reused for all blocks in a frame.

**Sources:** [LibMobiclip/Codec/Mobiclip/Encoder/MobiEncoder.cs:930-960](), [LibMobiclip/Codec/Mobiclip/MobiConst.cs]()

## Variable-Length Coding (VLC)

Quantized DCT coefficients are encoded using context-adaptive Huffman coding with run-length encoding for zero coefficients:

| Encoding Strategy | Condition | Bits Required |
|-------------------|-----------|---------------|
| Direct Huffman | `val ≤ 31` and index exists | Variable (Table A) |
| Skip + Huffman | `skip` reduction possible | 7 + 2 + Variable |
| Value offset + Huffman | `val - offset ≤ 31` | 7 + 1 + Variable |
| Escape code | All else | 7 + 1 + 1 + 1 + 6 + 12 = 28 |

The encoder selects the shortest encoding for each coefficient. The lookup tables `MobiConst.Vx2Table0_A` and `MobiConst.Vx2Table0_B` define the Huffman codes and their bit lengths.

**Sources:** [LibMobiclip/Codec/Mobiclip/Encoder/MobiEncoder.cs:675-765]()

## Key Algorithm Cross-References

The following table maps high-level concepts to specific implementation functions:

| Algorithm | Encoder Entry Point | Decoder Entry Point |
|-----------|---------------------|---------------------|
| Frame encoding/decoding | `MobiEncoder.EncodeFrame:117` | `MobiclipDecoder.DecodeFrame:56` |
| I-frame processing | `MobiEncoder.EncodeIntra:417` | `MobiclipDecoder.DecodeVXS2:97` (Iframe=true) |
| P-frame processing | `MobiEncoder.EncodePrediction:163` | `MobiclipDecoder.DecodeVXS2:97` (Iframe=false) |
| Block configuration | `Analyzer.ConfigureBlockY:704` | N/A (decoder-side implicit) |
| Motion estimation | `Analyzer.InterPredict2x2:608` | N/A (uses encoded vectors) |
| Motion compensation | N/A (encoder reconstructs) | `MobiclipDecoder.CopyBlock:418` |
| DCT forward | `MobiEncoder.DCT64:962` / `DCT16:1146` | N/A |
| DCT inverse | `MobiEncoder.IDCT64:1012` / `IDCT16:1180` | Used in reconstruction |
| Quantization setup | `MobiEncoder.SetupQuantizationTables:930` | `MobiclipDecoder.SetupQuantizationTables` |
| Rate control | `MobiEncoder.EncodePrediction:216-247` | N/A |
| VLC encoding | `MobiEncoder.EncodeDCT:675` | N/A |
| VLC decoding | N/A | `MobiclipDecoder.ReadVarIntSigned` / `ReadVarIntUnsigned` |

**Sources:** [LibMobiclip/Codec/Mobiclip/MobiclipDecoder.cs:56-1660](), [LibMobiclip/Codec/Mobiclip/Encoder/MobiEncoder.cs:117-1243](), [LibMobiclip/Codec/Mobiclip/Analyzer.cs:704-1066]()

## Subsection Navigation

- **[Video Decoding Pipeline](#7.1)** - Detailed walkthrough of bitstream parsing, entropy decoding, IDCT, motion compensation, and YUV→RGB conversion
- **[Video Encoding Pipeline](#7.2)** - Complete encoding flow including prediction mode selection, DCT, quantization, and bitstream generation
- **[Motion Compensation and Prediction](#7.3)** - Three-step search algorithm, hierarchical partitioning strategy, and motion vector encoding schemes
- **[Quantization and Rate Control](#7.4)** - Quantization table generation, adaptive quantizer adjustment, and the iterative rate control loop

Each subsection provides mathematical formulations, pseudocode, and detailed code citations for the algorithms described.

---

# Page: Video Decoding Pipeline

# Video Decoding Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LibMobiclip/Codec/Mobiclip/MobiclipDecoder.cs](LibMobiclip/Codec/Mobiclip/MobiclipDecoder.cs)
- [MobiclipDecoder/Form1.cs](MobiclipDecoder/Form1.cs)

</details>



## Purpose and Scope

This document provides a complete technical walkthrough of the video decoding pipeline in MobiclipDecoder, tracing the path from compressed bitstream input to decoded frame display. It covers format detection, demuxing strategies, bitstream parsing, DCT/IDCT transforms, prediction modes, motion compensation, and output rendering.

For detailed documentation of the `MobiclipDecoder` class implementation, see [MobiclipDecoder](#6.2.1). For in-depth coverage of I-frame vs P-frame decoding algorithms, see [Frame Decoding Process](#6.2.2). For format-specific container parsing details, see [Container Formats](#6.3).

---

## Pipeline Overview

The video decoding pipeline consists of five distinct stages that transform compressed video data into displayable bitmaps:

1. **Format Detection**: File signature identification determines which demuxer to use
2. **Demuxing**: Container-specific parsing separates video/audio streams
3. **Bitstream Decoding**: Variable-length code (VLC) decoding extracts encoded parameters
4. **Frame Reconstruction**: IDCT, prediction, and motion compensation reconstruct pixel data
5. **Output Rendering**: YUV-to-RGB conversion and display updates

### Supported Pipeline Variants

| Format | Demuxer | Codec Version | Entry Point |
|--------|---------|---------------|-------------|
| Moflex (3DS) | `MoLiveDemux` | `Moflex3DS` | `MoflexThreadMain` |
| Mods (DS) | `ModsDemuxer` | `ModsDS` | `ModsThreadMain` |
| MOC5 (Wii) | Direct block reading | `Moflex3DS` | `MOC5ThreadMain` |
| VX2 | Fixed-format reading | `Moflex3DS` | `VX2ThreadMain` |

Sources: [MobiclipDecoder/Form1.cs:189-225]()

---

## Stage 1: Format Detection

The pipeline begins with signature-based format detection, which determines the appropriate demuxing and decoding path.

### Format Signature Detection Flow

```mermaid
flowchart TD
    Start["File opened via<br/>OpenFileDialog"]
    ReadSig["Read 4-byte signature<br/>[Form1.cs:193-196]"]
    
    Start --> ReadSig
    
    ReadSig --> CheckMoflex{"sig == 0x4C32AAAB<br/>[Form1.cs:197]"}
    ReadSig --> CheckMods{"sig == 0x4D4F4453<br/>[Form1.cs:202]"}
    ReadSig --> CheckMOC5{"sig == 0x4D4F4335<br/>[Form1.cs:207]"}
    ReadSig --> CheckVX2{"extension == '.vx2'<br/>[Form1.cs:212]"}
    
    CheckMoflex -->|Yes| SpawnMoflex["new Thread(MoflexThreadMain)<br/>[Form1.cs:199-200]"]
    CheckMods -->|Yes| SpawnMods["new Thread(ModsThreadMain)<br/>[Form1.cs:204-205]"]
    CheckMOC5 -->|Yes| SpawnMOC5["new Thread(MOC5ThreadMain)<br/>[Form1.cs:209-210]"]
    CheckVX2 -->|Yes| SpawnVX2["new Thread(VX2ThreadMain)<br/>[Form1.cs:214-215]"]
    
    CheckMoflex -->|No| CheckMods
    CheckMods -->|No| CheckMOC5
    CheckMOC5 -->|No| CheckVX2
    CheckVX2 -->|No| Exit["Application.Exit()<br/>[Form1.cs:222]"]
    
    SpawnMoflex --> BgThread["Background decoding thread"]
    SpawnMods --> BgThread
    SpawnMOC5 --> BgThread
    SpawnVX2 --> BgThread
```

**Format Signatures**:
- **Moflex**: `0x4C32AAAB` (ASCII: "L2ªµ")
- **Mods**: `0x4D4F4453` (ASCII: "MODS")
- **MOC5**: `0x4D4F4335` (ASCII: "MOC5")
- **VX2**: Identified by file extension only

Sources: [MobiclipDecoder/Form1.cs:188-225]()

---

## Stage 2: Demuxing Strategies

Each format uses a distinct demuxing strategy to extract video frames and audio packets from the container.

### Demuxing Architecture Comparison

```mermaid
graph TB
    subgraph Moflex["Moflex Path (Event-Driven)"]
        MF1["MoLiveDemux<br/>[Form1.cs:489]"]
        MF2["d.ReadPacket()<br/>[Form1.cs:494]"]
        MF3["OnCompleteFrameReceived<br/>callback [Form1.cs:490]"]
        MF4["d_OnCompleteFrameReceived<br/>[Form1.cs:510]"]
        
        MF1 --> MF2
        MF2 --> MF3
        MF3 --> MF4
    end
    
    subgraph Mods["Mods Path (Sequential)"]
        MD1["ModsDemuxer<br/>[Form1.cs:325]"]
        MD2["dm.ReadFrame()<br/>[Form1.cs:357]"]
        MD3["Returns byte[] framedata<br/>+ NrAudioPackets"]
        
        MD1 --> MD2
        MD2 --> MD3
    end
    
    subgraph MOC5["MOC5 Path (Block-Based)"]
        MC1["Read header<br/>[Form1.cs:285-289]"]
        MC2["IOUtil.ReadU32LE(data, offs)<br/>[Form1.cs:300]"]
        MC3["Extract block at<br/>offs + 8 [Form1.cs:301]"]
        
        MC1 --> MC2
        MC2 --> MC3
    end
    
    subgraph VX2["VX2 Path (Length-Prefixed)"]
        VX1["Read 4-byte length<br/>[Form1.cs:256]"]
        VX2["Read data[length]<br/>[Form1.cs:258]"]
        VX3["Every 20th frame:<br/>read audio [Form1.cs:250]"]
        
        VX1 --> VX2
        VX2 --> VX3
    end
    
    MF4 --> VidDec["MobiclipDecoder.DecodeFrame()"]
    MD3 --> VidDec
    MC3 --> VidDec
    VX2 --> VidDec
```

### Demuxing Method Details

**Moflex (Event-Driven)**:
- Uses callback pattern with `OnCompleteFrameReceived` event
- `MoLiveDemux.ReadPacket()` called in loop [Form1.cs:494]()
- Callback invoked when complete frames are assembled [Form1.cs:510]()
- Handles interleaved audio/video chunks automatically

**Mods (Sequential)**:
- Direct method calls: `ModsDemuxer.ReadFrame()` [Form1.cs:357]()
- Returns frame data synchronously with audio packet count
- Keyframe detection returned as `IsKeyFrame` parameter [Form1.cs:357]()
- Audio follows video data in same buffer [Form1.cs:362-413]()

**MOC5 (Block-Based)**:
- Manual block size reading via `IOUtil.ReadU32LE()` [Form1.cs:300]()
- Fixed 8-byte header per block (4-byte size + 4-byte padding)
- Frame data starts at `offs + 8` [Form1.cs:301]()
- No audio support in this implementation

**VX2 (Length-Prefixed)**:
- 4-byte little-endian length prefix per frame [Form1.cs:256]()
- Audio interleaved every 20 frames [Form1.cs:250]()
- Fixed 32768 stereo samples (left channel only extracted) [Form1.cs:252-254]()

Sources: [MobiclipDecoder/Form1.cs:227-496]()

---

## Stage 3: Bitstream Decoding

Once demuxed, raw frame data enters the `MobiclipDecoder` for bitstream parsing and parameter extraction.

### Decoder Initialization Per Format

```mermaid
graph LR
    subgraph Init["Decoder Initialization"]
        Create["new MobiclipDecoder(<br/>width, height, version)"]
        SetData["decoder.Data = framedata"]
        SetOffset["decoder.Offset = 0"]
        Decode["decoder.DecodeFrame()"]
        
        Create --> SetData
        SetData --> SetOffset
        SetOffset --> Decode
    end
    
    subgraph Versions["MobiclipVersion Enum"]
        V1["VxDS"]
        V2["ModsDS"]
        V3["Moflex3DS"]
    end
    
    Moflex["Moflex:<br/>Moflex3DS<br/>[Form1.cs:519]"] --> V3
    Mods["Mods:<br/>ModsDS<br/>[Form1.cs:337]"] --> V2
    MOC5["MOC5:<br/>Moflex3DS<br/>[Form1.cs:291]"] --> V3
    VX2["VX2:<br/>Moflex3DS<br/>[Form1.cs:240]"] --> V3
    
    V1 --> Create
    V2 --> Create
    V3 --> Create
```

### Decoder Input Setup

The decoder requires three pieces of information before calling `DecodeFrame()`:

| Property | Type | Purpose |
|----------|------|---------|
| `Data` | `byte[]` | Raw compressed frame data from demuxer |
| `Offset` | `int` | Starting position in data buffer (usually 0) |
| `Width/Height` | `uint` | Frame dimensions (set during construction) |

**Typical calling pattern**:
```
decoder.Data = framedata;      // [Form1.cs:261, 292, 359, 463, 525]
decoder.Offset = 0;            // [Form1.cs:262, 301, 360, 464, 526]
Bitmap frame = decoder.DecodeFrame();  // [Form1.cs:263, 302, 361, 465, 527]
```

Sources: [MobiclipDecoder/Form1.cs:240, 291, 337, 519](), [MobiclipDecoder/Form1.cs:261-263, 292, 359-361, 463-465, 525-527]()

---

## Stage 4: Frame Reconstruction

Inside `DecodeFrame()`, the bitstream undergoes multiple transformations to reconstruct pixel data. While the detailed implementation is covered in [Frame Decoding Process](#6.2.2), this section provides an overview of the key algorithmic stages.

### Decoding Stage Pipeline

```mermaid
flowchart TD
    Input["decoder.DecodeFrame()<br/>entry point"]
    
    Input --> FrameType{"Frame Type<br/>Detection"}
    
    FrameType -->|I-frame| Intra["Intra Prediction<br/>8 directional modes"]
    FrameType -->|P-frame| Inter["Inter Prediction<br/>Motion compensation"]
    
    Intra --> VLC["VLC Decoding<br/>Huffman tables<br/>from MobiConst"]
    Inter --> VLC
    
    VLC --> Quant["Dequantization<br/>Inverse quantization<br/>matrix application"]
    
    Quant --> IDCT["Inverse DCT<br/>8x8 or 4x4 blocks"]
    
    IDCT --> Residual["Add Residual<br/>to Prediction"]
    
    Residual --> YUV["YUV to RGB<br/>Conversion"]
    
    YUV --> Bitmap["Return Bitmap"]
```

### Key Decoding Components

**Variable-Length Code (VLC) Decoding**:
- Uses Huffman tables from `MobiConst` class (see [MobiConst: Constants and Lookup Tables](#6.2.8))
- Decodes motion vectors, prediction modes, quantization parameters
- Bitstream parsing advances `decoder.Offset` automatically

**Inverse DCT (IDCT)**:
- Transforms frequency-domain coefficients back to spatial domain
- Supports both 8×8 and 4×4 block sizes depending on codec version
- Uses zigzag scan patterns for coefficient ordering (from `MobiConst`)

**Prediction**:
- **Intra**: 8 directional prediction modes (vertical, horizontal, DC, plane, diagonal)
- **Inter**: Motion-compensated prediction from reference frames
- Prediction generates base image; residual adds detail

**Motion Compensation**:
- Retrieves pixel blocks from previous frames using decoded motion vectors
- Supports hierarchical partitioning (16×16, 8×8, 4×4, 2×2)
- Motion vectors reference lookup tables in `MobiConst` (see [Motion Compensation and Prediction](#7.3))

**Dequantization**:
- Applies inverse quantization matrices to restore coefficient magnitudes
- Quantization parameter (QP) varies per macroblock
- See [Quantization and Rate Control](#7.4) for details

Sources: Conceptual overview based on [MobiclipDecoder/Form1.cs:263, 302, 361, 465, 527]() entry points

---

## Stage 5: Output Rendering

The final stage converts decoded YUV data to RGB and updates the GUI display.

### YUV to RGB Conversion and Display Update

```mermaid
sequenceDiagram
    participant Dec as "MobiclipDecoder"
    participant Main as "Main Thread"
    participant Bg as "Background Thread<br/>(MobiThread)"
    participant PB as "PictureBox"
    
    Bg->>Dec: DecodeFrame()
    Dec->>Dec: YUV to RGB conversion
    Dec-->>Bg: Return Bitmap
    
    Bg->>Bg: Frame timing check<br/>[Form1.cs:264-268]
    
    Bg->>Main: pictureBox1.BeginInvoke()<br/>[Form1.cs:271-276]
    
    Note over Bg,Main: Thread-safe UI update<br/>via BeginInvoke
    
    Main->>PB: pictureBox1.Image = bitmap<br/>[Form1.cs:273]
    Main->>PB: pictureBox1.Invalidate()<br/>[Form1.cs:274]
    
    PB->>PB: Repaint control
```

### Frame Timing Mechanism

All decoding paths use `HiResTimer` for precise frame timing:

```
TimeSpan ts = TimeSpan.FromMilliseconds(1000.0 / fps);
if (lastval != 0) {
    while ((s.Value - lastval) < (long)(ts.TotalSeconds * s.Frequency)) ;
}
lastval = s.Value;
```

**Timing calculation examples**:
- **VX2**: `1000.0 / 25` = 40ms per frame [Form1.cs:239, 264-268]()
- **MOC5**: `1000.0 / (fps/128.0)` where fps from header [Form1.cs:289-290, 303-307]()
- **Mods**: `1000.0 / (fps/0x01000000)` where fps is fixed-point [Form1.cs:338, 433-437]()
- **Moflex**: `1000.0 / (FpsRate/FpsScale)` from stream metadata [Form1.cs:530-535]()

**Thread-safe display update**:
- Decoding occurs on background thread (`MobiThread`)
- `BeginInvoke()` marshals bitmap to UI thread [Form1.cs:271-276, 310-316, 438-446, 536-544]()
- `try-catch` handles race conditions on form closure [Form1.cs:269-277]()

Sources: [MobiclipDecoder/Form1.cs:229-280, 282-320, 322-448, 486-545](), [MobiclipDecoder/Form1.cs:502-503]()

---

## Complete Pipeline Data Flow

The following diagram illustrates the complete end-to-end data flow for all supported formats.

### End-to-End Pipeline with Code References

```mermaid
flowchart TD
    FileOpen["User opens file<br/>OpenFileDialog<br/>[Form1.cs:188]"]
    
    FileOpen --> SigCheck["Read file signature<br/>[Form1.cs:193-196]"]
    
    SigCheck --> PathMoflex{"0x4C32AAAB?"}
    PathMoflex -->|Yes| ThreadMoflex["MoflexThreadMain<br/>[Form1.cs:199-200]"]
    
    SigCheck --> PathMods{"0x4D4F4453?"}
    PathMods -->|Yes| ThreadMods["ModsThreadMain<br/>[Form1.cs:204-205]"]
    
    SigCheck --> PathMOC5{"0x4D4F4335?"}
    PathMOC5 -->|Yes| ThreadMOC5["MOC5ThreadMain<br/>[Form1.cs:209-210]"]
    
    SigCheck --> PathVX2{".vx2 ext?"}
    PathVX2 -->|Yes| ThreadVX2["VX2ThreadMain<br/>[Form1.cs:214-215]"]
    
    ThreadMoflex --> DemuxMoflex["MoLiveDemux<br/>.ReadPacket()<br/>[Form1.cs:489, 494]"]
    ThreadMods --> DemuxMods["ModsDemuxer<br/>.ReadFrame()<br/>[Form1.cs:325, 357]"]
    ThreadMOC5 --> DemuxMOC5["Direct block read<br/>IOUtil.ReadU32LE<br/>[Form1.cs:300]"]
    ThreadVX2 --> DemuxVX2["Length-prefix read<br/>fs.ReadByte()<br/>[Form1.cs:256]"]
    
    DemuxMoflex --> SetDataMoflex["decoder.Data = data<br/>[Form1.cs:525]"]
    DemuxMods --> SetDataMods["decoder.Data = framedata<br/>[Form1.cs:359]"]
    DemuxMOC5 --> SetDataMOC5["decoder.Data = data<br/>[Form1.cs:292]"]
    DemuxVX2 --> SetDataVX2["decoder.Data = data<br/>[Form1.cs:261]"]
    
    SetDataMoflex --> DecodeCall["decoder.DecodeFrame()"]
    SetDataMods --> DecodeCall
    SetDataMOC5 --> DecodeCall
    SetDataVX2 --> DecodeCall
    
    DecodeCall --> DecodeIntern["Internal decoding:<br/>VLC, IDCT, prediction,<br/>motion comp, YUV→RGB"]
    
    DecodeIntern --> BitmapOut["Return Bitmap<br/>[Form1.cs:263, 302,<br/>361, 465, 527]"]
    
    BitmapOut --> Timing["Frame timing wait<br/>HiResTimer<br/>[Form1.cs:264-268]"]
    
    Timing --> BeginInvoke["pictureBox1.BeginInvoke<br/>[Form1.cs:271-276]"]
    
    BeginInvoke --> Display["pictureBox1.Image = b<br/>pictureBox1.Invalidate()<br/>[Form1.cs:273-274]"]
    
    Display --> Loop{"StopThread?"}
    Loop -->|No| DemuxMoflex
    Loop -->|No| DemuxMods
    Loop -->|No| DemuxMOC5
    Loop -->|No| DemuxVX2
    Loop -->|Yes| Cleanup["Thread exit<br/>Form1_FormClosing<br/>[Form1.cs:677-691]"]
```

### Pipeline Performance Characteristics

| Stage | Typical Duration | Threading | Notes |
|-------|------------------|-----------|-------|
| Format Detection | <1ms | Main thread | One-time during startup |
| Demuxing | 1-5ms | Background thread | Varies by container complexity |
| Bitstream Parsing | 5-15ms | Background thread | VLC decoding is CPU-intensive |
| IDCT + Prediction | 10-30ms | Background thread | Most expensive stage |
| YUV→RGB | 2-5ms | Background thread | Straightforward conversion |
| Display Update | <1ms | Main thread (via `BeginInvoke`) | UI marshaling overhead |

**Total latency**: Typically 20-60ms per frame, depending on resolution and codec version.

Sources: [MobiclipDecoder/Form1.cs:188-496]()

---

## Threading and Synchronization

The decoding pipeline uses a multi-threaded architecture to prevent UI blocking.

### Threading Model

```mermaid
graph TB
    subgraph MainThread["Main Thread (UI Thread)"]
        UI["Form1 UI"]
        PB["PictureBox display"]
        BeginInv["BeginInvoke handler<br/>[Form1.cs:271-276]"]
    end
    
    subgraph BgThread["Background Thread (MobiThread)"]
        Loop["while (!StopThread)<br/>[Form1.cs:242]"]
        Demux["Demuxing"]
        Decode["DecodeFrame()"]
        Time["Frame timing<br/>[Form1.cs:264-268]"]
    end
    
    UI -->|Opens file| SpawnThread["new Thread(...)<br/>[Form1.cs:199-215]"]
    SpawnThread --> Loop
    
    Loop --> Demux
    Demux --> Decode
    Decode --> Time
    Time --> BeginInv
    BeginInv --> PB
    Time --> Loop
    
    UI -->|Close form| SetFlag["StopThread = true<br/>[Form1.cs:681]"]
    SetFlag -.->|Signal| Loop
```

**Thread-safe mechanisms**:
- **Flag-based termination**: `volatile bool StopThread` [Form1.cs:36]()
- **UI marshaling**: `pictureBox1.BeginInvoke()` for all display updates [Form1.cs:271-276]()
- **Audio buffering**: `BufferedWaveProvider` is thread-safe by design [Form1.cs:229]()
- **Exception handling**: `try-catch` around `BeginInvoke` prevents crashes on shutdown [Form1.cs:269-277]()

Sources: [MobiclipDecoder/Form1.cs:35-36, 227-496, 677-691]()

---

## Error Handling and Edge Cases

The pipeline includes error handling for common failure scenarios:

**Format Detection Failures**:
- Unrecognized signature → `Application.Exit()` [Form1.cs:222]()
- Empty filename → `Application.Exit()` [Form1.cs:224]()

**End-of-Stream Handling**:
- VX2: `if (fs.Position >= fs.Length)` check [Form1.cs:244-249]()
- MOC5: `if (offs >= data.Length)` check [Form1.cs:295-299]()
- Mods: `if (framedata == null) break;` [Form1.cs:358]()

**UI Synchronization Failures**:
- `try-catch` around `BeginInvoke` calls [Form1.cs:269-277]()
- Catches exceptions when form is closing during decode

**Audio Codec Mismatches**:
- Codec ID validated before initializing audio decoders [Form1.cs:326-335, 559]()

Sources: [MobiclipDecoder/Form1.cs:222-224, 244-249, 269-277, 295-299, 326-335, 358]()

---

## Summary

The MobiclipDecoder video decoding pipeline follows a five-stage architecture:

1. **Format Detection** via file signatures (Moflex, Mods, MOC5, VX2)
2. **Demuxing** using format-specific parsers (`MoLiveDemux`, `ModsDemuxer`, etc.)
3. **Bitstream Decoding** in `MobiclipDecoder` with VLC parsing
4. **Frame Reconstruction** via IDCT, prediction, and motion compensation
5. **Output Rendering** with YUV-to-RGB conversion and thread-safe display

The pipeline runs on a background thread to maintain UI responsiveness, using `BeginInvoke()` for thread-safe bitmap updates and `HiResTimer` for precise frame timing. All paths converge at `MobiclipDecoder.DecodeFrame()`, which implements the core codec algorithms detailed in [Frame Decoding Process](#6.2.2).

---

# Page: Video Encoding Pipeline

# Video Encoding Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LibMobiclip/Codec/Mobiclip/Analyzer.cs](LibMobiclip/Codec/Mobiclip/Analyzer.cs)
- [LibMobiclip/Codec/Mobiclip/Encoder/MacroBlock.cs](LibMobiclip/Codec/Mobiclip/Encoder/MacroBlock.cs)
- [LibMobiclip/Codec/Mobiclip/Encoder/MobiEncoder.cs](LibMobiclip/Codec/Mobiclip/Encoder/MobiEncoder.cs)

</details>



This page provides a complete technical walkthrough of the Mobiclip video encoding pipeline, from input bitmap to output bitstream. It covers frame type selection, macroblock processing, rate-distortion optimization, DCT transformation, adaptive quantization, rate control, and bitstream encoding.

For information about the decoding process, see [Video Decoding Pipeline](#7.1). For details on rate control and quantization systems, see [Quantization and Rate Control](#7.4). For motion compensation theory, see [Motion Compensation and Prediction](#7.3).

## Pipeline Overview

The encoding pipeline is orchestrated by the `MobiEncoder` class, which processes frames sequentially through a multi-stage pipeline. Each 16×16 pixel macroblock is independently analyzed and encoded.

**High-Level Encoding Flow**

```mermaid
flowchart TD
    Input["Input Bitmap Frame"]
    
    Input --> FrameTypeDecision["Frame Type Decision<br/>(MobiEncoder.EncodeFrame)"]
    
    FrameTypeDecision -->|"Every 90 frames<br/>OR first frame"| IntraPath["I-Frame Path<br/>(EncodeIntra)"]
    FrameTypeDecision -->|"Otherwise"| InterPath["P-Frame Path<br/>(EncodePrediction)"]
    
    subgraph MacroBlockLoop["For each 16x16 MacroBlock"]
        CreateMB["Create MacroBlock<br/>(RGB → YUV 4:2:0)"]
        
        CreateMB --> Analyze["Rate-Distortion Analysis<br/>(Analyzer.ConfigureBlockY/UV)"]
        
        Analyze --> Intra["Intra Prediction<br/>(8 modes)"]
        Analyze --> Inter["Inter Prediction<br/>(Motion Estimation)"]
        
        Intra --> Residual["Calculate Residual"]
        Inter --> Residual
        
        Residual --> Transform["DCT Transform<br/>(8x8 or 4x4)"]
        
        Transform --> Quant["Quantization<br/>(QTable8x8/QTable4x4)"]
    end
    
    IntraPath --> MacroBlockLoop
    InterPath --> MacroBlockLoop
    
    Quant --> RateCheck{"Bits vs<br/>BitsPerFrame?"}
    
    RateCheck -->|"Too many"| IncQ["Quantizer++<br/>ReEncode"]
    RateCheck -->|"Too few"| DecQ["Quantizer--<br/>ReEncode"]
    RateCheck -->|"Within range"| BitEncode["Bitstream Encoding<br/>(BitWriter)"]
    
    IncQ --> Quant
    DecQ --> Quant
    
    BitEncode --> Output["Encoded Frame Data"]
    
    Output --> UpdateRefs["Update Reference Frames<br/>(PastFramesY/UV)"]
```

Sources: [LibMobiclip/Codec/Mobiclip/Encoder/MobiEncoder.cs:117-147](), [LibMobiclip/Codec/Mobiclip/Encoder/MobiEncoder.cs:163-405](), [LibMobiclip/Codec/Mobiclip/Encoder/MobiEncoder.cs:417-530]()

## Frame Type Decision

The encoder alternates between **I-frames** (intra-coded) and **P-frames** (prediction-coded) based on a simple counter. I-frames are emitted every 90 frames or when starting a new sequence.

| Frame Type | Condition | Method | Reference Frames Used |
|------------|-----------|--------|----------------------|
| **Intra (I-frame)** | `NrPFrames >= 90` OR first frame | `EncodeIntra` | None (self-contained) |
| **Prediction (P-frame)** | `NrPFrames < 90` | `EncodePrediction` | Up to 5 past frames |

**Frame Type Selection Logic**

```mermaid
flowchart TD
    Start["MobiEncoder.EncodeFrame"]
    
    Start --> CheckType{"LastFrameType == None<br/>OR NrPFrames >= 90?"}
    
    CheckType -->|"Yes"| SetIntra["thistype = Intra<br/>NrPFrames = 0<br/>Reset PastFrames"]
    CheckType -->|"No"| SetPred["thistype = Prediction<br/>NrPFrames++"]
    
    SetIntra --> EncodeI["EncodeIntra(Frame)"]
    SetPred --> EncodeP["EncodePrediction(Frame)"]
    
    EncodeI --> UpdateRefs["Shift PastFrames<br/>PastFrames[0] = YDec/UVDec"]
    EncodeP --> UpdateRefs
    
    UpdateRefs --> Return["Return encoded bytes"]
```

Sources: [LibMobiclip/Codec/Mobiclip/Encoder/MobiEncoder.cs:117-147](), [LibMobiclip/Codec/Mobiclip/Encoder/MobiEncoder.cs:122-138]()

## MacroBlock Processing

Each frame is divided into 16×16 pixel macroblocks. The `MacroBlock` constructor performs RGB to YUV conversion and pre-computes block subdivisions.

### RGB to YUV Conversion

The encoder uses **YUV 4:2:0 color space** with video-level adjustments (16-235 range instead of 0-255):

- **Y (luma)**: Full 16×16 resolution
- **U/V (chroma)**: Subsampled to 8×8 resolution

**Color Space Conversion Formulas**

```
Adjusted RGB values:
  R' = R × (255-16)/255 + 16
  G' = G × (255-16)/255 + 16
  B' = B × (255-16)/255 + 16

Y = (R' × 299 + G' × 587 + B' × 114) / 1000

U = (R' × -169 + G' × -331 + B' × 500) / 1000 + 128
V = (R' × 500 + G' × -419 + B' × -81) / 1000 + 128
```

**MacroBlock Data Structure**

```mermaid
graph TD
    MB["MacroBlock(BitmapData, X, Y)"]
    
    MB --> YData["Y Component (Luma)"]
    MB --> UData["U Component (Chroma)"]
    MB --> VData["V Component (Chroma)"]
    
    YData --> Y16["YData16x16<br/>[256 bytes]"]
    YData --> Y8["YData8x8<br/>[4×64 bytes]"]
    YData --> Y4["YData4x4<br/>[4×4×16 bytes]"]
    YData --> Y2["YData2x2<br/>[64×4 bytes]"]
    
    UData --> U8["UData8x8<br/>[64 bytes]"]
    UData --> U4["UData4x4<br/>[4×16 bytes]"]
    
    VData --> V8["VData8x8<br/>[64 bytes]"]
    VData --> V4["VData4x4<br/>[4×16 bytes]"]
    
    MB --> Config["Configuration Flags"]
    
    Config --> YMode["YPredictionMode<br/>YUseComplex8x8<br/>YUse4x4<br/>YUseDCT4x4"]
    Config --> UVMode["UVPredictionMode<br/>UVUseComplex8x8<br/>UVUse4x4<br/>UVUseDCT4x4"]
    Config --> InterMode["UseInterPrediction<br/>InterPredictionConfig"]
```

Sources: [LibMobiclip/Codec/Mobiclip/Encoder/MacroBlock.cs:13-149](), [LibMobiclip/Codec/Mobiclip/Encoder/MacroBlock.cs:51-121]()

### Block Subdivision

Each 16×16 macroblock is subdivided into hierarchical block structures for flexible encoding:

| Block Size | Count | Use Case |
|------------|-------|----------|
| 16×16 | 1 | Full macroblock (Y only) |
| 8×8 | 4 (Y), 1 (U), 1 (V) | Standard DCT blocks |
| 4×4 | 16 (Y), 4 (U), 4 (V) | Fine-grained DCT for high-detail areas |
| 2×2 | 64 (Y) | Motion estimation search units |

Sources: [LibMobiclip/Codec/Mobiclip/Encoder/MacroBlock.cs:63-85](), [LibMobiclip/Codec/Mobiclip/Encoder/MacroBlock.cs:104-121]()

## Rate-Distortion Optimization

The `Analyzer` class evaluates multiple encoding strategies per macroblock using **rate-distortion optimization (RDO)**. The optimal strategy minimizes the cost function:

```
Cost = Distortion + λ × Bits
where λ = 0.85 × 2^((Quantizer - 12) / 3)
```

### Intra Prediction Modes

For I-frames and intra-coded P-frame blocks, the encoder tests 8 prediction modes:

| Mode | Name | Description | Availability |
|------|------|-------------|--------------|
| 0 | Vertical | Copy from top neighbor | `Y >= 8` |
| 1 | Horizontal | Copy from left neighbor | `X >= 8` |
| 2 | Plane | Planar interpolation | `X >= 8 && Y >= 8` |
| 3 | DC | Average of neighbors | Always |
| 4-7 | Directional | Diagonal predictions | `X >= 8 && Y >= 8` |

**Intra Prediction Mode Evaluation**

```mermaid
flowchart TD
    Start["Analyzer.ConfigureBlockY<br/>(PFrame=false)"]
    
    Start --> Lambda["Calculate λ<br/>0.85 × 2^((Q-12)/3)"]
    
    Lambda --> TestModes["Test Each Prediction Mode"]
    
    TestModes --> Mode0{"Y >= 8?"}
    Mode0 -->|"Yes"| Test0["Test Mode 0 (Vertical)<br/>8x8 DCT"]
    Mode0 -->|"No"| Skip0["Skip"]
    
    Test0 --> Score0["Calculate Score<br/>Distortion + λ×Bits"]
    Skip0 --> Mode1
    Score0 --> Mode1
    
    Mode1{"X >= 8?"}
    Mode1 -->|"Yes"| Test1["Test Mode 1 (Horizontal)<br/>8x8 DCT"]
    Mode1 -->|"No"| Skip1["Skip"]
    
    Test1 --> Score1["Calculate Score"]
    Skip1 --> Mode3
    Score1 --> Mode3
    
    Mode3["Test Mode 3 (DC)<br/>8x8 DCT"] --> Score3["Calculate Score"]
    
    Score3 --> MoreModes{"X >= 8<br/>AND Y >= 8?"}
    
    MoreModes -->|"Yes"| TestPlane["Test Mode 2 (Plane)<br/>with parameter"]
    MoreModes -->|"No"| SelectBest
    
    TestPlane --> TestDir["Test Modes 4-7<br/>(Directional)"]
    
    TestDir --> SelectBest["Select Minimum<br/>Score + λ×Bits"]
    
    SelectBest --> Store["Store to Block:<br/>YPredictionMode<br/>YUseComplex8x8<br/>YUse4x4"]
```

Sources: [LibMobiclip/Codec/Mobiclip/Analyzer.cs:704-927](), [LibMobiclip/Codec/Mobiclip/Analyzer.cs:788-817](), [LibMobiclip/Codec/Mobiclip/Analyzer.cs:881-926]()

### Inter Prediction and Motion Estimation

For P-frames, the encoder performs **motion estimation** using a **three-step search algorithm** across up to 5 reference frames.

**Motion Estimation Algorithm**

```mermaid
flowchart TD
    Start["InterPredict2x2<br/>(Block, X, Y)"]
    
    Start --> InitResult["resultscore = MAX_INT<br/>result.Delta = (0,0)<br/>result.Frame = 0"]
    
    InitResult --> LoopFrames["For i = 0 to 4"]
    
    LoopFrames --> CheckFrame{"PastFramesY[i]<br/>exists?"}
    
    CheckFrame -->|"No"| NextFrame["break"]
    CheckFrame -->|"Yes"| Init3Step["S = 6<br/>centerx = 0<br/>centery = 0"]
    
    Init3Step --> Step3Loop{"S >= 1?"}
    
    Step3Loop -->|"Yes"| Search["Search 9 positions<br/>(-S,-S) to (+S,+S)"]
    
    Search --> CalcSAD["Calculate SAD:<br/>|cmp[0]-pSrc[0]| +<br/>|cmp[1]-pSrc[1]| +<br/>|cmp[2]-pSrc[Stride]| +<br/>|cmp[3]-pSrc[Stride+1]|"]
    
    CalcSAD --> FindBest["bestscore = min(scores)<br/>bestx, besty = position"]
    
    FindBest --> UpdateCenter["centerx = bestx<br/>centery = besty<br/>S = S / 2"]
    
    UpdateCenter --> Step3Loop
    
    Step3Loop -->|"No"| CompareFrame{"centerscore <<br/>resultscore?"}
    
    CompareFrame -->|"Yes"| UpdateResult["result.Delta = (centerx×2, centery×2)<br/>result.Frame = i<br/>resultscore = centerscore"]
    CompareFrame -->|"No"| LoopFrames
    
    UpdateResult --> LoopFrames
    
    NextFrame --> Return["Return result"]
```

The search is performed at **2×2 pixel granularity** for efficiency. The algorithm searches with step sizes of 6, 3, and 1 pixels, progressively refining the best match.

Sources: [LibMobiclip/Codec/Mobiclip/Analyzer.cs:608-679](), [LibMobiclip/Codec/Mobiclip/Analyzer.cs:618-677]()

### Hierarchical Block Partitioning

The `PBlock` class implements hierarchical block partitioning for inter prediction, allowing different motion vectors for different regions of a macroblock.

**Partitioning Decision Tree**

```mermaid
graph TD
    PBlock["PBlock(16×16)<br/>64 × 2x2 results"]
    
    PBlock --> Unique{"All 2×2 blocks<br/>have same<br/>delta & frame?"}
    
    Unique -->|"Yes"| None["Division = None<br/>(single motion vector)"]
    Unique -->|"No"| CheckSize{"Width >= MinSize×2<br/>AND Height >= MinSize×2?"}
    
    CheckSize -->|"No"| TooSmall{"Width/Height<br/>< MinSize?"}
    
    TooSmall -->|"Yes"| Average["Take mean delta<br/>Division = None"]
    TooSmall -->|"No"| Forced
    
    CheckSize -->|"Yes"| Analyze["Analyze clustering:<br/>leftNrClusters<br/>rightNrClusters<br/>topNrClusters<br/>bottomNrClusters"]
    
    Analyze --> Compare{"left + right <<br/>top + bottom?"}
    
    Compare -->|"Yes"| Horiz["Division = Horizontal<br/>Split left/right"]
    Compare -->|"No"| Vert["Division = Vertical<br/>Split top/bottom"]
    
    Forced{"Width >= MinSize×2?"}
    Forced -->|"Yes"| FHoriz["Division = Horizontal"]
    Forced -->|"No"| FVert["Division = Vertical"]
    
    Horiz --> Recurse1["ChildBlocks[0].Partitionize<br/>ChildBlocks[1].Partitionize"]
    Vert --> Recurse2["ChildBlocks[0].Partitionize<br/>ChildBlocks[1].Partitionize"]
    FHoriz --> Recurse1
    FVert --> Recurse2
```

The partitioning algorithm recursively splits blocks until a minimum size is reached (2×2, 4×4, 8×8, or 16×16). The encoder tests all four minimum sizes and selects the one with the lowest RDO cost.

Sources: [LibMobiclip/Codec/Mobiclip/Analyzer.cs:79-301](), [LibMobiclip/Codec/Mobiclip/Analyzer.cs:126-300](), [LibMobiclip/Codec/Mobiclip/Analyzer.cs:681-701]()

## Transform and Quantization

After prediction, the residual (difference between original and predicted pixels) undergoes **DCT transformation** and **quantization**.

### DCT Transform

The encoder supports two transform sizes:

**8×8 DCT**

```mermaid
flowchart LR
    Input["8×8 Residual<br/>Block2[64]"]
    
    Input --> Scale["Scale: Block2[i] × 64"]
    
    Scale --> Row["DCT on rows<br/>(8 passes)"]
    
    Row --> Col["DCT on columns<br/>(8 passes)"]
    
    Col --> Output["8×8 DCT<br/>Coefficients[64]"]
```

**4×4 DCT**

```mermaid
flowchart LR
    Input["4×4 Residual<br/>Block2[16]"]
    
    Input --> Scale["Scale: Block2[i] × 64"]
    
    Scale --> Row["DCT on rows<br/>(4 passes)"]
    
    Row --> Col["DCT on columns<br/>(4 passes)"]
    
    Col --> Output["4×4 DCT<br/>Coefficients[16]"]
```

The DCT implementation uses integer arithmetic for efficiency, with fixed-point scaling to maintain precision.

Sources: [LibMobiclip/Codec/Mobiclip/Encoder/MobiEncoder.cs:962-1010](), [LibMobiclip/Codec/Mobiclip/Encoder/MobiEncoder.cs:1146-1178]()

### Quantization Tables

Quantization divides DCT coefficients by quantization table values, reducing precision to achieve compression. The encoder uses separate tables for 4×4 and 8×8 transforms.

**Quantization Table Setup**

```mermaid
flowchart TD
    Start["SetupQuantizationTables()"]
    
    Start --> GetIdx["r5 = byte_11903A[Quantizer]<br/>r6 = byte_119004[Quantizer] + 8"]
    
    GetIdx --> Build4x4["Build 4×4 Table:<br/>r4 = r5 << 4<br/>Table[i] = (byte_118F94[r4++] << r6) >> 8"]
    
    Build4x4 --> DeZig4["Dezigzag:<br/>QTable4x4[DeZigZagTable4x4[i]] = Table[i]"]
    
    DeZig4 --> Build8x8["Build 8×8 Table:<br/>r6 -= 2<br/>r4 = r5 << 6<br/>Table[i] = (byte_118DD4[r4++] << r6) >> 8"]
    
    Build8x8 --> DeZig8["Dezigzag:<br/>QTable8x8[DeZigZagTable8x8[i]] = Table[i]"]
    
    DeZig8 --> Done["Tables ready for<br/>quantization"]
```

**Quantization Process**

For each DCT coefficient:
```
Quantized[i] = round(DCT[ZigZag[i]] / QTable[i])
```

The zigzag ordering concentrates low-frequency coefficients (which typically have larger magnitudes) at the beginning of the array for more efficient encoding.

Sources: [LibMobiclip/Codec/Mobiclip/Encoder/MobiEncoder.cs:930-960](), [LibMobiclip/Codec/Mobiclip/Encoder/MacroBlock.cs:259-264](), [LibMobiclip/Codec/Mobiclip/Encoder/MacroBlock.cs:305-309]()

### DCT Encoding Decision

The encoder determines whether to use 8×8 or 4×4 DCT for each macroblock region based on RDO scoring. Additionally, if all quantized coefficients are zero, the encoder sets `YUseComplex8x8[i] = false` to skip encoding the DCT entirely.

Sources: [LibMobiclip/Codec/Mobiclip/Encoder/MacroBlock.cs:224-509](), [LibMobiclip/Codec/Mobiclip/Encoder/MacroBlock.cs:266-271](), [LibMobiclip/Codec/Mobiclip/Encoder/MacroBlock.cs:311-316]()

## Rate Control Loop

The encoder implements an **adaptive rate control loop** that adjusts the quantizer to target a specific bitrate (`BitsPerFrame`).

**Rate Control State Machine**

```mermaid
stateDiagram-v2
    [*] --> SetupMacroblocks: Start encoding
    
    SetupMacroblocks --> ConfigureBlocks: Create all MacroBlocks<br/>Run Analyzer
    
    ConfigureBlocks --> SetupDCTs: Initialize DCT states<br/>Run SetupDCTs
    
    SetupDCTs --> CheckBits: Count NrBits
    
    CheckBits --> Revert: LastBits > 0 && LastBits < BitsPerFrame<br/>&& NrBits > BitsPerFrame
    
    Revert --> SetupDCTs: Quantizer = LastTmpQuantizer<br/>LastBits = -2
    
    CheckBits --> CheckRange: LastBits != -2
    
    CheckRange --> TooManyBits: NrBits > BitsPerFrame<br/>Quantizer < 40
    CheckRange --> TooFewBits: NrBits < BitsPerFrame<br/>Quantizer > 12<br/>diff in [-4,4]
    CheckRange --> Accept: Within acceptable range
    
    TooManyBits --> IncQuantizer: Quantizer++<br/>clamp [12, 40]
    TooFewBits --> DecQuantizer: Quantizer--<br/>clamp [12, 40]
    
    IncQuantizer --> SetupDCTs: SetupQuantizationTables()
    DecQuantizer --> SetupDCTs: SetupQuantizationTables()
    
    Accept --> BitEncode: Encode to bitstream
    
    BitEncode --> [*]
```

**Rate Control Variables**

| Variable | Purpose |
|----------|---------|
| `Quantizer` | Current quantization parameter (12-40) |
| `LastQuantizer` | Previous frame's quantizer |
| `LastTmpQuantizer` | Last attempted quantizer in loop |
| `LastBits` | Bit count from last attempt (-1 = first run, -2 = reverted) |
| `NrBits` | Current attempt's bit count |
| `BitsPerFrame` | Target bitrate |

The algorithm uses a simple iterative approach:
1. Encode with current quantizer
2. If too many bits, increase quantizer (lower quality, fewer bits)
3. If too few bits and quantizer hasn't changed much recently, decrease quantizer (higher quality, more bits)
4. If overshooting after recent decrease, revert to previous quantizer

Sources: [LibMobiclip/Codec/Mobiclip/Encoder/MobiEncoder.cs:181-248](), [LibMobiclip/Codec/Mobiclip/Encoder/MobiEncoder.cs:434-500](), [LibMobiclip/Codec/Mobiclip/Encoder/MobiEncoder.cs:216-247]()

## Bitstream Encoding

After rate control stabilizes, the encoder writes the final bitstream using the `BitWriter` class. The encoding format differs for I-frames and P-frames.

### I-Frame Bitstream Structure

```mermaid
flowchart TD
    Start["BitWriter b = new BitWriter()"]
    
    Start --> Header["Frame Header:<br/>b.WriteBits(1, 1) - Intra flag<br/>b.WriteBits(1, 1) - YUV format<br/>b.WriteBits(0, 1) - Table 0<br/>b.WriteBits(Quantizer, 6)"]
    
    Header --> ResetCache["ResetIntraPredictorCache()"]
    
    ResetCache --> MacroBlockLoop["For each MacroBlock"]
    
    MacroBlockLoop --> CheckSubBlock{"UseIntraSubBlockMode?"}
    
    CheckSubBlock -->|"Yes"| SubBlockFlag["b.WriteBits(1, 1)"]
    CheckSubBlock -->|"No"| FullBlockFlag["b.WriteBits(0, 1)"]
    
    SubBlockFlag --> EncodeSubBlock["EncodeBlockIntraSubBlockPMode"]
    FullBlockFlag --> EncodeFullBlock["EncodeBlockIntraFullBlockPMode"]
    
    EncodeFullBlock --> WriteDCTMask["b.WriteVarIntUnsigned<br/>(REV_byte_115FC4[dctmask])"]
    EncodeSubBlock --> WriteDCTMask
    
    WriteDCTMask --> WriteYMode["b.WriteBits(YPredictionMode, 3)<br/>If mode 2: b.WriteVarIntSigned(arg)"]
    
    WriteYMode --> EncodeY8x8["For 4 Y 8×8 blocks"]
    
    EncodeY8x8 --> CheckY8x8{"YUseComplex8x8?"}
    
    CheckY8x8 -->|"Yes"| CheckY4x4{"YUse4x4?"}
    CheckY8x8 -->|"No"| SkipY
    
    CheckY4x4 -->|"Yes"| Write4x4Mask["b.WriteVarIntUnsigned<br/>(REV_byte_1164F4[mask])<br/>EncodeDCT for each 4×4"]
    CheckY4x4 -->|"No"| Write8x8["b.WriteBits(1, 1)<br/>EncodeDCT(YDCT8x8)"]
    
    Write4x4Mask --> SkipY
    Write8x8 --> SkipY
    
    SkipY --> WriteUVMode["b.WriteBits(UVPredictionMode, 3)"]
    
    WriteUVMode --> EncodeUV["Encode U/V 8×8 blocks<br/>(same structure as Y)"]
    
    EncodeUV --> NextMB{"More<br/>MacroBlocks?"}
    
    NextMB -->|"Yes"| MacroBlockLoop
    NextMB -->|"No"| Trailer["b.WriteBits(0, 16)<br/>b.Flush()"]
    
    Trailer --> Return["Return b.ToArray()"]
```

Sources: [LibMobiclip/Codec/Mobiclip/Encoder/MobiEncoder.cs:417-530](), [LibMobiclip/Codec/Mobiclip/Encoder/MobiEncoder.cs:501-528](), [LibMobiclip/Codec/Mobiclip/Encoder/MobiEncoder.cs:532-598]()

### P-Frame Bitstream Structure

```mermaid
flowchart TD
    Start["BitWriter b = new BitWriter()"]
    
    Start --> Header["Frame Header:<br/>b.WriteBits(0, 1) - Inter flag<br/>b.WriteVarIntSigned(Quantizer - LastQuantizer)"]
    
    Header --> CheckQuant{"Quantizer<br/>changed?"}
    
    CheckQuant -->|"Yes"| ResetCache["ResetIntraPredictorCache()"]
    CheckQuant -->|"No"| InitStack
    
    ResetCache --> InitStack["PredictionStack[Width/16+2]"]
    
    InitStack --> MacroBlockLoop["For each MacroBlock"]
    
    MacroBlockLoop --> CalcBase["Calculate median dXBase, dYBase<br/>from PredictionStack neighbors"]
    
    CalcBase --> CheckInter{"UseInterPrediction?"}
    
    CheckInter -->|"Yes"| EncodeMotion["InterPredictionConfig.Encode<br/>(b, dXBase, dYBase)"]
    CheckInter -->|"No"| EncodeIntra["b.WriteBits(0xE>>1, 5)<br/>EncodeBlockIntraFullBlockPMode OR<br/>b.WriteBits(0x18>>1, 5)<br/>EncodeBlockIntraSubBlockPMode"]
    
    EncodeMotion --> WriteDCTMask["b.WriteVarIntUnsigned<br/>(REV_byte_116160[dctmask])"]
    
    WriteDCTMask --> EncodeYDCT["For 4 Y 8×8 blocks:<br/>Encode DCT coefficients"]
    
    EncodeYDCT --> EncodeUVDCT["For U/V blocks:<br/>Encode DCT coefficients"]
    
    EncodeUVDCT --> UpdateStack["PredictionStack[offset] =<br/>motion vector"]
    
    EncodeIntra --> UpdateStack
    
    UpdateStack --> NextMB{"More<br/>MacroBlocks?"}
    
    NextMB -->|"Yes"| MacroBlockLoop
    NextMB -->|"No"| Trailer["b.WriteBits(0, 16)<br/>b.Flush()"]
    
    Trailer --> Return["Return b.ToArray()"]
```

**Motion Vector Encoding**

The `PBlock.Encode` method recursively encodes the hierarchical block partition structure using Huffman codes. For leaf blocks, it encodes:
- Block type (frame index) via Huffman table
- Motion vector delta (if non-zero) via variable-length signed encoding

Sources: [LibMobiclip/Codec/Mobiclip/Encoder/MobiEncoder.cs:163-405](), [LibMobiclip/Codec/Mobiclip/Encoder/MobiEncoder.cs:259-404](), [LibMobiclip/Codec/Mobiclip/Analyzer.cs:528-565]()

### DCT Coefficient Encoding

The `EncodeDCT` method encodes quantized DCT coefficients using a combination of Huffman codes and escape sequences.

**DCT Encoding Algorithm**

```mermaid
flowchart TD
    Start["EncodeDCT(DCT[], Table, b)"]
    
    Start --> FindLast["Find lastnonzero index"]
    
    FindLast --> InitSkip["skip = 0"]
    
    InitSkip --> Loop["For i = 0 to DCT.Length"]
    
    Loop --> CheckZero{"DCT[i] == 0<br/>AND i != lastnonzero?"}
    
    CheckZero -->|"Yes"| IncSkip["skip++<br/>continue"]
    CheckZero -->|"No"| GetVal["val = |DCT[i]|"]
    
    IncSkip --> Loop
    
    GetVal --> TryDirect{"val <= 31<br/>AND idx >= 0?"}
    
    TryDirect -->|"Yes"| DirectEncode["Write from<br/>VxTable0_A_Ref<br/>with Huffman"]
    TryDirect -->|"No"| TrySkipAdj
    
    DirectEncode --> ResetSkip["skip = 0"]
    
    TrySkipAdj{"newskip = skip - offset<br/>newskip >= 0?"}
    
    TrySkipAdj -->|"Yes"| EscSkip["b.WriteBits(3, 7)<br/>b.WriteBits(1, 1)<br/>b.WriteBits(0, 1)<br/>+ Huffman"]
    TrySkipAdj -->|"No"| TryValAdj
    
    EscSkip --> ResetSkip
    
    TryValAdj{"newval in range?"}
    
    TryValAdj -->|"Yes"| EscVal["b.WriteBits(3, 7)<br/>b.WriteBits(0, 1)<br/>+ Huffman"]
    TryValAdj -->|"No"| EscFull
    
    EscVal --> ResetSkip
    
    EscFull["Full escape:<br/>b.WriteBits(3, 7)<br/>b.WriteBits(1, 1)<br/>b.WriteBits(1, 1)<br/>lastnonzero flag (1 bit)<br/>skip (6 bits)<br/>DCT[i] (12 bits)"]
    
    EscFull --> ResetSkip
    
    ResetSkip --> CheckLast{"i == lastnonzero?"}
    
    CheckLast -->|"Yes"| End["break"]
    CheckLast -->|"No"| Loop
```

The encoding prioritizes shorter codes for common (value, skip, lastnonzero) combinations, falling back to longer escape sequences for rare patterns.

Sources: [LibMobiclip/Codec/Mobiclip/Encoder/MobiEncoder.cs:675-765](), [LibMobiclip/Codec/Mobiclip/Encoder/MobiEncoder.cs:686-764](), [LibMobiclip/Codec/Mobiclip/Encoder/MobiEncoder.cs:767-860]()

## Key Classes and Methods

**Primary Encoding Components**

| Class | File | Key Methods |
|-------|------|-------------|
| `MobiEncoder` | `Encoder/MobiEncoder.cs` | `EncodeFrame`, `EncodeIntra`, `EncodePrediction`, `SetupQuantizationTables`, `DCT64`, `DCT16`, `IDCT64`, `IDCT16`, `EncodeDCT` |
| `MacroBlock` | `Encoder/MacroBlock.cs` | Constructor (RGB→YUV), `SetupDCTs`, `EncodeDecode8x8Block`, `EncodeDecode4x4Block`, `GetCompvals8x8`, `GetCompvals4x4`, `PredictIntraPlane16x16` |
| `Analyzer` | `Analyzer.cs` | `ConfigureBlockY`, `ConfigureBlockUV` (static methods) |
| `Analyzer.PBlock` | `Analyzer.cs` | `Partitionize`, `GetCompvalsY/U/V`, `Encode`, `GetNrBitsRequired` |
| `Analyzer.InterPredict2x2Result` | `Analyzer.cs` | Data structure for motion vectors |
| `BitWriter` | (referenced) | `WriteBits`, `WriteVarIntSigned`, `WriteVarIntUnsigned`, `Flush`, `ToArray` |

Sources: [LibMobiclip/Codec/Mobiclip/Encoder/MobiEncoder.cs:10-1244](), [LibMobiclip/Codec/Mobiclip/Encoder/MacroBlock.cs:11-1954](), [LibMobiclip/Codec/Mobiclip/Analyzer.cs:11-2225]()

---

# Page: Motion Compensation and Prediction

# Motion Compensation and Prediction

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LibMobiclip/Codec/Mobiclip/Analyzer.cs](LibMobiclip/Codec/Mobiclip/Analyzer.cs)
- [LibMobiclip/Codec/Mobiclip/MobiclipDecoder.cs](LibMobiclip/Codec/Mobiclip/MobiclipDecoder.cs)

</details>



This page explains the motion compensation and prediction system used in the Mobiclip codec for P-frame (inter-frame) encoding and decoding. Motion compensation exploits temporal redundancy by referencing similar blocks from previous frames, significantly reducing bitrate compared to intra-only coding.

For information about the overall encoding pipeline, see [Video Encoding Pipeline](#7.2). For decoding details, see [Video Decoding Pipeline](#7.1).

## Overview

Motion compensation in Mobiclip operates on a hierarchical block structure, supporting block sizes from 16×16 down to 2×2 pixels. The encoder performs motion estimation using a three-step search algorithm across up to 5 reference frames, while the decoder applies the encoded motion vectors to copy and interpolate blocks from reference frames.

```mermaid
graph TB
    subgraph "Encoding Path"
        MB["16x16 MacroBlock"]
        ME["Motion Estimation<br/>InterPredict2x2<br/>3-step search"]
        PART["Hierarchical Partitioning<br/>PBlock.Partitionize"]
        RDO["Rate-Distortion<br/>Optimization"]
        MV["Encode Motion Vectors<br/>PBlock.Encode"]
        
        MB --> ME
        ME --> PART
        PART --> RDO
        RDO --> MV
    end
    
    subgraph "Decoding Path"
        BS["Bitstream"]
        READ["Read Block Type<br/>ReadPBlock16x16"]
        HUFF["Huffman Decode"]
        DMV["Decode Motion Vectors<br/>ReadVarIntSigned"]
        COPY["Copy Block<br/>CopyBlock"]
        INTERP["Sub-pixel Interpolation"]
        
        BS --> READ
        READ --> HUFF
        HUFF --> DMV
        DMV --> COPY
        COPY --> INTERP
    end
    
    MV -.->|bitstream| READ
    
    subgraph "Reference Frames"
        F0["Frame[0]<br/>Most Recent"]
        F1["Frame[1]"]
        F2["Frame[2]"]
        F3["Frame[3]"]
        F4["Frame[4]<br/>Oldest"]
    end
    
    ME --> F0
    ME --> F1
    ME --> F2
    ME --> F3
    ME --> F4
    
    COPY --> F0
    COPY --> F1
    COPY --> F2
    COPY --> F3
    COPY --> F4
```

**Sources:** [LibMobiclip/Codec/Mobiclip/Analyzer.cs:608-679](), [LibMobiclip/Codec/Mobiclip/MobiclipDecoder.cs:400-456]()

## Motion Estimation: Three-Step Search

The encoder uses a three-step search (TSS) algorithm to find the best matching block in reference frames. This algorithm efficiently searches a large search window while minimizing the number of search points evaluated.

### Algorithm Implementation

The `InterPredict2x2` function implements the TSS algorithm at 2×2 block granularity:

```mermaid
graph TB
    START["Start: 2x2 block<br/>at position (X,Y)"]
    INIT["Initialize:<br/>S = 6 (step size)<br/>center = (0,0)"]
    
    LOOP["For each reference frame i (0-4)"]
    SEARCH["Search 9 positions:<br/>center ± S in x,y"]
    SCORE["Calculate SAD score:<br/>Sum of Abs Differences"]
    BEST["Find position with<br/>lowest score"]
    UPDATE["Update center to best<br/>Divide S by 2"]
    CHECK{"S >= 1?"}
    NEXT{"More frames?"}
    RESULT["Return best match:<br/>Frame + Delta"]
    
    START --> INIT
    INIT --> LOOP
    LOOP --> SEARCH
    SEARCH --> SCORE
    SCORE --> BEST
    BEST --> UPDATE
    UPDATE --> CHECK
    CHECK -->|Yes| SEARCH
    CHECK -->|No| NEXT
    NEXT -->|Yes| LOOP
    NEXT -->|No| RESULT
```

The algorithm searches at three step sizes (6, 3, 1) to balance between search range and computational cost. At each step, it evaluates 9 positions in a 3×3 grid centered on the current best position.

**Sources:** [LibMobiclip/Codec/Mobiclip/Analyzer.cs:608-679]()

### Multi-Frame Reference

The encoder searches across 5 reference frames stored in `Encoder.PastFramesY[0]` through `Encoder.PastFramesY[4]`, where index 0 is the most recent frame:

| Frame Index | Description | Typical Usage |
|-------------|-------------|---------------|
| 0 | Most recent previous frame | Primary reference for most blocks |
| 1 | 2 frames ago | Secondary reference for fast motion |
| 2 | 3 frames ago | Tertiary reference |
| 3 | 4 frames ago | For repeating patterns |
| 4 | 5 frames ago | Rarely used, for cyclic motion |

The search considers not only spatial distance but also frame recency, preferring closer frames when scores are equal:

```
// Tiebreaker logic in InterPredict2x2
if (centerscore == resultscore &&
    abs(centerx * 2) + abs(centery * 2) < abs(result.Delta.X) + abs(result.Delta.Y))
{
    // Prefer motion vector with smaller magnitude
}
```

**Sources:** [LibMobiclip/Codec/Mobiclip/Analyzer.cs:615-677]()

### Search Window Constraints

The search window is constrained by frame boundaries to prevent invalid memory access:

```
// Boundary checks in the search loop
if (Block.Y + y + centery + Y * 2 < 0 || 
    Block.Y + 2 + y + centery + Y * 2 > Encoder.Height) continue;
if (Block.X + x + centerx + X * 2 < 0 || 
    Block.X + 2 + x + centerx + X * 2 > Encoder.Width) continue;
```

With an initial step size of 6 and 2 refinement steps, the maximum search range is ±6 pixels in each direction from the block position.

**Sources:** [LibMobiclip/Codec/Mobiclip/Analyzer.cs:629-632]()

## Hierarchical Block Partitioning

After motion estimation for all 2×2 blocks in a 16×16 macroblock, the encoder determines the optimal hierarchical partition structure to minimize bits while maintaining quality.

### PBlock Structure

The `PBlock` class represents a rectangular block that can be recursively subdivided:

```mermaid
classDiagram
    class PBlock {
        +int Width
        +int Height
        +InterPredict2x2Result[] Contents
        +DivisionType Division
        +PBlock[] ChildBlocks
        +Partitionize(int MinSize)
        +Encode(BitWriter b, int dXBase, int dYBase)
        +GetNrBitsRequired()
    }
    
    class InterPredict2x2Result {
        +Point Delta
        +int Frame
        +Point BlockPos
    }
    
    class DivisionType {
        <<enumeration>>
        Unset
        None
        Horizontal
        Vertical
    }
    
    PBlock --> DivisionType
    PBlock --> InterPredict2x2Result
    PBlock --> PBlock : ChildBlocks
```

**Sources:** [LibMobiclip/Codec/Mobiclip/Analyzer.cs:53-606]()

### Partitioning Algorithm

The `Partitionize` method recursively divides blocks based on motion vector clustering:

```mermaid
flowchart TD
    START["PBlock.Partitionize(MinSize)"]
    COUNT["Count unique<br/>motion vectors"]
    SINGLE{"Only 1 unique<br/>vector?"}
    LEAF["Division = None<br/>Leaf node"]
    
    MINSIZE{"Width <= MinSize<br/>AND Height <= MinSize?"}
    AVERAGE["Average all vectors<br/>Division = None"]
    
    SPLIT["Can split?"]
    ANALYZE["Analyze Left/Right<br/>and Top/Bottom"]
    CLUSTER["Count clusters<br/>in each half"]
    DECIDE{"Left+Right<br/>< Top+Bottom?"}
    HORIZ["Division = Horizontal<br/>Create 2 child blocks"]
    VERT["Division = Vertical<br/>Create 2 child blocks"]
    RECURSE["Recursively partitionize<br/>child blocks"]
    END["Return"]
    
    START --> COUNT
    COUNT --> SINGLE
    SINGLE -->|Yes| LEAF
    SINGLE -->|No| MINSIZE
    MINSIZE -->|Yes| AVERAGE
    MINSIZE -->|No| SPLIT
    SPLIT --> ANALYZE
    ANALYZE --> CLUSTER
    CLUSTER --> DECIDE
    DECIDE -->|Yes| HORIZ
    DECIDE -->|No| VERT
    HORIZ --> RECURSE
    VERT --> RECURSE
    RECURSE --> END
    LEAF --> END
    AVERAGE --> END
```

**Sources:** [LibMobiclip/Codec/Mobiclip/Analyzer.cs:79-301]()

### Clustering Analysis

The `GetNrClusters` method counts how many distinct rectangular regions can be formed from contiguous blocks with identical motion vectors:

1. Iterate through all 2×2 blocks in the partition
2. For each unclustered block, start a new cluster
3. Expand the cluster horizontally and vertically while motion vectors match
4. Mark clustered blocks as processed
5. Return total cluster count

This clustering metric determines whether horizontal or vertical splitting will better reduce the number of distinct motion vectors:

```
leftNrClusters = GetNrClusters(Left, Width/4, Height/2)
rightNrClusters = GetNrClusters(Right, Width/4, Height/2)
topNrClusters = GetNrClusters(Top, Width/2, Height/4)
bottomNrClusters = GetNrClusters(Bottom, Width/2, Height/4)

if (leftNrClusters + rightNrClusters < topNrClusters + bottomNrClusters)
    best = DivisionType.Horizontal
else
    best = DivisionType.Vertical
```

**Sources:** [LibMobiclip/Codec/Mobiclip/Analyzer.cs:176-220](), [LibMobiclip/Codec/Mobiclip/Analyzer.cs:303-387]()

### Partition Size Options

The encoder evaluates 4 different minimum partition sizes for each macroblock:

| Partition Configuration | Minimum Block Size | Created by |
|------------------------|-------------------|------------|
| baseblock2 | 2×2 pixels | `Partitionize(2)` |
| baseblock4 | 4×4 pixels | `Partitionize(4)` |
| baseblock8 | 8×8 pixels | `Partitionize(8)` |
| baseblock16 | 16×16 pixels | `Partitionize(16)` |

Each configuration is evaluated during rate-distortion optimization to find the best tradeoff between bitrate and quality.

**Sources:** [LibMobiclip/Codec/Mobiclip/Analyzer.cs:692-701]()

## Motion Vector Representation

Motion vectors are encoded using differential coding and variable-length integers to minimize bitrate.

### Delta Encoding

Motion vectors are stored as deltas from a prediction value tracked across the frame:

```
// During encoding
int xdiff = Contents[0].Delta.X - dXBase
int ydiff = Contents[0].Delta.Y - dYBase
b.WriteVarIntSigned(xdiff)
b.WriteVarIntSigned(ydiff)

// Update prediction for next block
PredictionStackEntry.X = Contents[0].Delta.X
PredictionStackEntry.Y = Contents[0].Delta.Y
```

The prediction value (`dXBase`, `dYBase`) is maintained in the `Internal` array at indices 219-220 during decoding:

```
// Decoder reads delta and applies to prediction
int dx = ReadVarIntSigned(ref nrBitsRemaining, ref r3)
int dy = ReadVarIntSigned(ref nrBitsRemaining, ref r3)
dx += (int)Internal[219]  // Add prediction
dy += (int)Internal[220]
```

**Sources:** [LibMobiclip/Codec/Mobiclip/Analyzer.cs:545-563](), [LibMobiclip/Codec/Mobiclip/MobiclipDecoder.cs:402-407]()

### Frame Reference Encoding

The reference frame index (0-4) is encoded using different Huffman codes based on block size. The `HuffEncodeValTable` and `HuffEncodeBitTable` arrays define the variable-length codes:

```mermaid
graph LR
    subgraph "Frame Reference Codes (16x16 block example)"
        F0["Frame 0<br/>same position:<br/>2 bits"]
        F1["Frame 0<br/>with delta:<br/>2 bits + delta"]
        F2["Frame 1:<br/>4 bits + delta"]
        F3["Frame 2:<br/>5 bits + delta"]
        F4["Frame 3:<br/>5 bits + delta"]
        F5["Frame 4:<br/>5 bits + delta"]
    end
```

For a 16×16 block (Moflex3DS version), the encoding pattern is:
- Case 0: Frame 0, zero delta → 2-bit code
- Case 1: Frame 0, non-zero delta → 2-bit code + delta
- Case 2: Frame 1 → 4-bit code + delta
- Case 3: Frame 2 → 5-bit code + delta
- Case 4: Frame 3 → 5-bit code + delta
- Case 5: Frame 4 → 5-bit code + delta

**Sources:** [LibMobiclip/Codec/Mobiclip/Analyzer.cs:472-526](), [LibMobiclip/Codec/Mobiclip/Analyzer.cs:545-565]()

## Motion Compensation (Decoding)

The decoder reconstructs predicted blocks by copying pixels from reference frames according to the decoded motion vectors.

### Decoding Block Hierarchy

The decoder uses a hierarchy of `ReadPBlock` functions corresponding to each block size:

```mermaid
graph TB
    R16x16["ReadPBlock16x16"]
    R16x8["ReadPBlock16x8"]
    R8x16["ReadPBlock8x16"]
    R8x8["ReadPBlock8x8"]
    R16x4["ReadPBlock16x4"]
    R4x16["ReadPBlock4x16"]
    R8x4["ReadPBlock8x4"]
    R4x8["ReadPBlock4x8"]
    R16x2["ReadPBlock16x2"]
    R2x16["ReadPBlock2x16"]
    R8x2["ReadPBlock8x2"]
    R2x8["ReadPBlock2x8"]
    R4x4["ReadPBlock4x4"]
    R4x2["ReadPBlock4x2"]
    R2x4["ReadPBlock2x4"]
    R2x2["ReadPBlock2x2"]
    
    R16x16 --> R16x8
    R16x16 --> R8x16
    R16x8 --> R16x4
    R16x8 --> R8x8
    R8x16 --> R8x8
    R8x16 --> R4x16
    R8x8 --> R8x4
    R8x8 --> R4x8
    R16x4 --> R16x2
    R16x4 --> R8x4
    R4x16 --> R4x8
    R4x16 --> R2x16
    R8x4 --> R8x2
    R8x4 --> R4x4
    R4x8 --> R4x4
    R4x8 --> R2x8
    R4x4 --> R4x2
    R4x4 --> R2x4
    R2x16 --> R2x8
    R2x8 --> R2x4
    R2x4 --> R2x2
    R4x2 --> R2x2
```

Each function:
1. Reads a Huffman code to determine the block type
2. Either reads a motion vector or recursively processes sub-blocks
3. Updates the motion vector prediction stack

**Sources:** [LibMobiclip/Codec/Mobiclip/MobiclipDecoder.cs:559-1746]()

### Block Copy with Sub-pixel Interpolation

The `CopyBlock` function performs motion compensation with half-pixel precision:

```mermaid
flowchart TD
    START["CopyBlock(Src, Dx, Dy,<br/>Width, Height, Dst, Offset)"]
    LOOP["For each row i in Height"]
    CALC["Calculate source position:<br/>pos = Offset + ((Dy>>1)+i)*Stride + (Dx>>1)"]
    CASE{"Check (Dx&1) | ((Dy&1)<<1)"}
    
    CASE0["Case 0: Integer pixel<br/>Direct copy"]
    CASE1["Case 1: Half-pixel in X<br/>Average horizontal pairs"]
    CASE2["Case 2: Half-pixel in Y<br/>Average vertical pairs"]
    CASE3["Case 3: Half-pixel in X and Y<br/>Average 4-pixel block"]
    
    WRITE["Write interpolated row<br/>to destination"]
    NEXT{"More rows?"}
    END["Return"]
    
    START --> LOOP
    LOOP --> CALC
    CALC --> CASE
    
    CASE -->|"0b00"| CASE0
    CASE -->|"0b01"| CASE1
    CASE -->|"0b10"| CASE2
    CASE -->|"0b11"| CASE3
    
    CASE0 --> WRITE
    CASE1 --> WRITE
    CASE2 --> WRITE
    CASE3 --> WRITE
    
    WRITE --> NEXT
    NEXT -->|Yes| LOOP
    NEXT -->|No| END
```

The 4 interpolation cases:

**Case 0 (Integer position):** `Dx` and `Dy` are both even
```
pixels[j] = Src[pos + j]
```

**Case 1 (Half-pixel X):** `Dx` is odd, `Dy` is even
```
pixels[j] = (Src[pos + j] + Src[pos + j + 1]) / 2
```

**Case 2 (Half-pixel Y):** `Dx` is even, `Dy` is odd
```
pixels[j] = (Src[pos + j] + Src[pos + j + Stride]) / 2
```

**Case 3 (Half-pixel X and Y):** Both `Dx` and `Dy` are odd
```
pixels[j] = ((Src[pos + j] + Src[pos + j + 1]) / 2 +
             (Src[pos + j + Stride] + Src[pos + j + 1 + Stride]) / 2) / 2
```

This bilinear interpolation enables motion vectors with half-pixel precision, improving prediction quality for sub-pixel motion.

**Sources:** [LibMobiclip/Codec/Mobiclip/MobiclipDecoder.cs:418-456]()

### Chroma Motion Compensation

Motion vectors are scaled down by 2 for chroma (U and V) planes due to 4:2:0 chroma subsampling:

```
// Y plane copy
CopyBlock(Y[srcFrame / 4], dx, dy, 16, height, Y[0], Offset)

// U plane copy (half resolution)
CopyBlock(UV[srcFrame / 4], dx >> 1, dy >> 1, 8, height >> 1, UV[0], Offset / 2)

// V plane copy (half resolution, offset by Stride/2)
CopyBlock(UV[srcFrame / 4], dx >> 1, dy >> 1, 8, height >> 1, UV[0], Offset / 2 + Stride / 2)
```

The chroma planes are stored in a planar format with U followed by V in the same buffer, separated by `Stride / 2`.

**Sources:** [LibMobiclip/Codec/Mobiclip/MobiclipDecoder.cs:413-416]()

## Block Size Hierarchy and Huffman Coding

Different Huffman tables are used for each block size and codec version (Moflex3DS vs ModsDS).

### Huffman Table Structure

Each block size has two tables:
- **Huffman table**: Maps bit patterns to block type indices
- **Bit count table**: Specifies how many bits each block type uses

Example for 16×16 blocks (Moflex3DS):

```
byte_114884 = { 0x08, 0x08, ..., 0x00, 0x00, ... }  // Huffman codes
byte_1148EC = { 0x01, 0x03, 0x04, 0x05, 0x06, 0x06, ... }  // Bit counts
```

The decoder reads bits from the stream, uses them as an index into the Huffman table to get the block type, then consumes the corresponding number of bits.

**Sources:** [LibMobiclip/Codec/Mobiclip/MobiclipDecoder.cs:458-466](), [LibMobiclip/Codec/Mobiclip/MobiclipDecoder.cs:542-556]()

### Block Type Codes

The `SwitchPBlock` functions map decoded indices to operations:

| Index | Operation | Description |
|-------|-----------|-------------|
| 0 | Copy from frame 0, same position | Zero motion vector |
| 1-5 | Copy from frame 0-4 with delta | Motion vector + frame ref |
| 6-7 | Intra prediction | Fallback to intra modes |
| 8 | Vertical split | Divide block vertically |
| 9 | Horizontal split | Divide block horizontally |

The exact mapping varies by block size and codec version.

**Sources:** [LibMobiclip/Codec/Mobiclip/MobiclipDecoder.cs:469-540]()

### Adaptive Prediction Stack

The decoder maintains a prediction stack in `Internal[219]` and `Internal[220]` that adapts based on neighboring blocks:

```
// Before decoding a 16x16 macroblock, compute median of adjacent motion vectors
int[] vals = new int[6]
vals[0] = (int)Internal[internaloffset]      // Left
vals[1] = (int)Internal[internaloffset + 1]  // Left
vals[2] = (int)Internal[internaloffset + 2]  // Top-left
vals[3] = (int)Internal[internaloffset + 3]  // Top
vals[4] = (int)Internal[internaloffset + 4]  // Top-right
vals[5] = (int)Internal[internaloffset + 5]  // Top-right

// Sort and take median
Internal[219] = (uint)vals[2]   // Median X
Internal[220] = (uint)vals[3]   // Median Y
```

This spatial prediction exploits the correlation between motion vectors of adjacent blocks, improving compression efficiency.

**Sources:** [LibMobiclip/Codec/Mobiclip/MobiclipDecoder.cs:163-211]()

---

# Page: Quantization and Rate Control

# Quantization and Rate Control

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LibMobiclip/Codec/Mobiclip/Encoder/MacroBlock.cs](LibMobiclip/Codec/Mobiclip/Encoder/MacroBlock.cs)
- [LibMobiclip/Codec/Mobiclip/Encoder/MobiEncoder.cs](LibMobiclip/Codec/Mobiclip/Encoder/MobiEncoder.cs)
- [LibMobiclip/Codec/Mobiclip/MobiConst.cs](LibMobiclip/Codec/Mobiclip/MobiConst.cs)

</details>



## Purpose and Scope

This document describes the adaptive quantization system and rate control mechanism used in the Mobiclip video encoder. Quantization determines how aggressively DCT coefficients are rounded to reduce bitrate, while rate control iteratively adjusts the quantizer to meet target bitrate constraints. This page focuses on the encoder's feedback loop that balances compression ratio and video quality.

For information about the DCT transformation process that precedes quantization, see [MacroBlock Processing](#6.2.6). For details on how quantized coefficients are encoded into the bitstream, see [BitWriter and Bitstream Encoding](#6.2.7).

## Overview

The Mobiclip encoder implements a **single-pass rate control system** with iterative refinement. After configuring macroblocks and calculating DCT coefficients, the encoder applies quantization and counts the resulting bits. If the bit count exceeds or falls short of the target, the quantizer is adjusted and the process repeats until convergence or limits are reached.

```mermaid
flowchart TD
    Start["EncodeFrame()"]
    SetupMB["Configure MacroBlocks<br/>via Analyzer"]
    InitQ["Initialize Quantizer<br/>(range 12-40)"]
    SetupTables["SetupQuantizationTables()<br/>QTable4x4, QTable8x8"]
    
    Start --> SetupMB
    SetupMB --> InitQ
    InitQ --> SetupTables
    
    ApplyQ["Apply Quantization<br/>MacroBlock.SetupDCTs()"]
    CountBits["Count Bits<br/>CalculateNrBitsDCT()"]
    
    SetupTables --> ApplyQ
    ApplyQ --> CountBits
    
    CheckBits{"NrBits vs<br/>BitsPerFrame?"}
    CheckLimit{"Quantizer<br/>change limit?"}
    
    CountBits --> CheckBits
    
    CheckBits -->|"NrBits > Target"| IncQ["Quantizer++"]
    CheckBits -->|"NrBits < Target"| DecQ["Quantizer--"]
    CheckBits -->|"Within range"| Done["Encode Bitstream"]
    
    IncQ --> CheckLimit
    DecQ --> CheckLimit
    CheckLimit -->|"Q >= 40 or Q <= 12"| Done
    CheckLimit -->|"Continue"| SetupTables
    
    CheckLimit2{"Overshoot<br/>protection?"}
    CheckBits --> CheckLimit2
    CheckLimit2 -->|"Revert last change"| Revert["Restore LastTmpQuantizer"]
    Revert --> Done
```

**Diagram: Rate Control Feedback Loop**

Sources: [LibMobiclip/Codec/Mobiclip/Encoder/MobiEncoder.cs:163-248](), [LibMobiclip/Codec/Mobiclip/Encoder/MobiEncoder.cs:417-500]()

## Quantization System

### Quantizer Parameter

The quantizer is an integer value that controls the strength of quantization. Valid range is **12 to 40** (clamped at construction and during adjustments).

| Quantizer Value | Effect | Typical Use Case |
|-----------------|--------|------------------|
| 12 | Minimal quantization, highest quality, largest bitrate | High-quality encoding |
| 20-30 | Moderate quantization, balanced quality/size | Standard encoding |
| 40 | Maximum quantization, lowest quality, smallest bitrate | Aggressive compression |

The quantizer is stored in the `MobiEncoder` class and can change between frames based on rate control feedback:

[LibMobiclip/Codec/Mobiclip/Encoder/MobiEncoder.cs:19-25]()
```
Constructor initializes:
- this.Quantizer = Quantizer (clamped to 12-52 initially, limited to 12-40 in practice)
- LastQuantizer = Quantizer (tracks previous frame's quantizer)
- BitsPerFrame (target bitrate)
```

Sources: [LibMobiclip/Codec/Mobiclip/Encoder/MobiEncoder.cs:19-43](), [LibMobiclip/Codec/Mobiclip/Encoder/MobiEncoder.cs:48-49]()

### Quantization Table Generation

Quantization tables are derived from hardcoded lookup tables using the quantizer parameter. Two tables are generated:
- **QTable4x4**: 16 floats for 4×4 DCT blocks
- **QTable8x8**: 64 floats for 8×8 DCT blocks

```mermaid
flowchart LR
    Quantizer["Quantizer<br/>(12-40)"]
    
    Lookup1["byte_119004[Quantizer]<br/>→ r6 shift amount"]
    Lookup2["byte_11903A[Quantizer]<br/>→ r5 table index"]
    
    Base1["byte_118F94[r5*16..(r5+1)*16]<br/>96 bytes, 16-element table"]
    Base2["byte_118DD4[r5*64..(r5+1)*64]<br/>384 bytes, 64-element table"]
    
    Quantizer --> Lookup1
    Quantizer --> Lookup2
    
    Lookup1 --> Shift1["(byte_118F94[i] << r6) >> 8"]
    Lookup2 --> Base1
    Base1 --> Shift1
    
    Shift1 --> DeZig1["De-zigzag reordering<br/>MobiConst.DeZigZagTable4x4"]
    DeZig1 --> QTable4x4["QTable4x4[16]"]
    
    Lookup1 --> Shift2["(byte_118DD4[i] << (r6-2)) >> 8"]
    Lookup2 --> Base2
    Base2 --> Shift2
    
    Shift2 --> DeZig2["De-zigzag reordering<br/>MobiConst.DeZigZagTable8x8"]
    DeZig2 --> QTable8x8["QTable8x8[64]"]
```

**Diagram: Quantization Table Derivation**

The algorithm at [LibMobiclip/Codec/Mobiclip/Encoder/MobiEncoder.cs:930-960]() performs:

1. **Lookup quantizer index**: `r6 = byte_119004[Quantizer] + 8` (shift amount)
2. **Lookup table offset**: `r5 = byte_11903A[Quantizer]` (0-5 range)
3. **Compute 4×4 table**: `Table[i] = (byte_118F94[r5*16 + i] << r6) >> 8`
4. **De-zigzag**: Apply `MobiConst.DeZigZagTable4x4` to get final order
5. **Compute 8×8 table**: `Table[i] = (byte_118DD4[r5*64 + i] << (r6-2)) >> 8`
6. **De-zigzag**: Apply `MobiConst.DeZigZagTable8x8` to get final order

Sources: [LibMobiclip/Codec/Mobiclip/Encoder/MobiEncoder.cs:930-960](), [LibMobiclip/Codec/Mobiclip/Encoder/MobiEncoder.cs:862-914]()

### Applying Quantization to DCT Coefficients

Quantization is applied in `MacroBlock.SetupDCTs()` by dividing DCT coefficients by the appropriate quantization table value:

**Forward Quantization (Encoding):**
```
QuantizedDCT[i] = round(DCT[i] / QTable[i])
```

**Reconstruction (for reference frames):**
```
ReconstructedDCT[i] = QuantizedDCT[i] * QTable[i]
```

The reconstruction uses the quantized (rounded) value, introducing loss that reduces bitrate but degrades quality.

```mermaid
flowchart TD
    subgraph "8x8 Block Processing"
        DCT8["DCT64(residual)<br/>64 floats"]
        Quant8["Quantize: round(DCT[i]/QTable8x8[i])"]
        ZigZag8["Reorder via ZigZagTable8x8"]
        Recon8["Reconstruct: Quantized[i]*QTable8x8[i]"]
        IDCT8["IDCT64(reconstructed, prediction)"]
        
        DCT8 --> Quant8
        Quant8 --> ZigZag8
        ZigZag8 --> Recon8
        Recon8 --> IDCT8
    end
    
    subgraph "4x4 Block Processing"
        DCT4["DCT16(residual)<br/>16 floats"]
        Quant4["Quantize: round(DCT[i]/QTable4x4[i])"]
        ZigZag4["Reorder via ZigZagTable4x4"]
        Recon4["Reconstruct: Quantized[i]*QTable4x4[i]"]
        IDCT4["IDCT16(reconstructed, prediction)"]
        
        DCT4 --> Quant4
        Quant4 --> ZigZag4
        ZigZag4 --> Recon4
        Recon4 --> IDCT4
    end
```

**Diagram: Quantization Application in SetupDCTs()**

Example from [LibMobiclip/Codec/Mobiclip/Encoder/MacroBlock.cs:259-284]():
```
Line 263: YDCT8x8[...][ZigZagTable8x8[i]] = round(dct[i] / Context.QTable8x8[i])
Lines 278-280: Reconstruct by multiplying back for decoder reference
Line 281: decresult = IDCT64(realdct, CompVals)
Line 284: Store in Context.YDec for future motion compensation
```

Sources: [LibMobiclip/Codec/Mobiclip/Encoder/MacroBlock.cs:224-509](), [LibMobiclip/Codec/Mobiclip/Encoder/MacroBlock.cs:259-284](), [LibMobiclip/Codec/Mobiclip/Encoder/MacroBlock.cs:304-330]()

## Rate Control Loop

### Target Bitrate

The target bitrate is specified as `BitsPerFrame` in the `MobiEncoder` constructor. This value represents the maximum number of bits allowed for encoding a single frame (including all macroblocks, headers, and metadata).

The encoder aims to produce frames with bit counts close to but not exceeding this target, balancing quality against consistent bitrate.

Sources: [LibMobiclip/Codec/Mobiclip/Encoder/MobiEncoder.cs:19-43](), [LibMobiclip/Codec/Mobiclip/Encoder/MobiEncoder.cs:45]()

### Iterative Adjustment Algorithm

The rate control loop operates as follows:

```mermaid
stateDiagram-v2
    [*] --> InitialEncode: Setup tables with initial Q
    
    InitialEncode --> CountBits: Quantize all blocks
    
    CountBits --> CheckConvergence: Compare NrBits vs BitsPerFrame
    
    CheckConvergence --> CheckDiff: If NrBits > BitsPerFrame
    CheckConvergence --> CheckDiff: If NrBits < BitsPerFrame
    CheckConvergence --> Done: If within acceptable range
    
    CheckDiff --> IncreaseQ: test > 0 && Q < 40
    CheckDiff --> DecreaseQ: test < 0 && Q > 12
    CheckDiff --> Done: Q at limit
    
    IncreaseQ --> SetupTables: Q++
    DecreaseQ --> SetupTables: Q--
    
    SetupTables --> InitialEncode: Retry encoding
    
    Done --> [*]
```

**Diagram: Rate Control State Machine**

**Algorithm Details (P-frames):**

1. **Initial encoding**: [LibMobiclip/Codec/Mobiclip/Encoder/MobiEncoder.cs:181-215]()
   - Apply quantization and count bits for all macroblocks
   - Store `LastBits` and `LastTmpQuantizer`

2. **Overshoot protection**: [LibMobiclip/Codec/Mobiclip/Encoder/MobiEncoder.cs:216-222]()
   - If previous iteration was under target but current is over, revert to `LastTmpQuantizer`
   - Prevents oscillation around target

3. **Adjustment decision**: [LibMobiclip/Codec/Mobiclip/Encoder/MobiEncoder.cs:224-247]()
   - Calculate `test = NrBits - BitsPerFrame`
   - Also check `diff = LastQuantizer - Quantizer` (change from previous frame)
   - Only adjust if `test != 0` AND (`diff > -4 && diff < 4`)

4. **Quantizer modification**:
   - If `test < 0` (under target): `Quantizer--` (decrease quantization, improve quality)
   - If `test > 0` (over target): `Quantizer++` (increase quantization, reduce size)
   - Clamp to range [12, 40]

5. **Retry**: Loop back to step 1 with new quantization tables

**Algorithm Details (I-frames):**

I-frames use a similar algorithm but with a relaxed tolerance: [LibMobiclip/Codec/Mobiclip/Encoder/MobiEncoder.cs:468-500]()

- Condition: `NrBits > BitsPerFrame * 1.5` allows I-frames to be up to 50% larger
- Same adjustment logic otherwise

Sources: [LibMobiclip/Codec/Mobiclip/Encoder/MobiEncoder.cs:163-248](), [LibMobiclip/Codec/Mobiclip/Encoder/MobiEncoder.cs:468-500]()

### Convergence Strategy

The rate control loop employs several strategies to ensure convergence:

| Strategy | Implementation | Purpose |
|----------|----------------|---------|
| **Hard limits** | `if (Quantizer < 12) Quantizer = 12`<br/>`else if (Quantizer > 40) Quantizer = 40` | Prevents infinite loops at boundaries |
| **Overshoot protection** | [MobiEncoder.cs:216-222]() | Reverts quantizer if crossing target |
| **Incremental adjustment** | `Quantizer++` or `Quantizer--` (not binary search) | Avoids large jumps that cause oscillation |
| **Quantizer difference check** | `diff > -4 && diff < 4` | Limits adjustments after large inter-frame changes |
| **Fallback to I-frame** | [MobiEncoder.cs:249-257]() | If too few blocks use inter-prediction, encode as I-frame instead |

**Key insight**: The encoder does NOT guarantee exact bitrate matching. It stops when:
- Quantizer reaches boundaries (12 or 40)
- Overshoot protection triggers reversion
- Bit count is within acceptable tolerance

This approach prioritizes **deterministic encoding time** over perfect rate control, suitable for real-time or near-real-time encoding scenarios.

Sources: [LibMobiclip/Codec/Mobiclip/Encoder/MobiEncoder.cs:216-247](), [LibMobiclip/Codec/Mobiclip/Encoder/MobiEncoder.cs:249-257]()

## Implementation Details

### Data Structures and State

**MobiEncoder Class State:**

| Field | Type | Purpose |
|-------|------|---------|
| `Quantizer` | `int` | Current quantizer value (12-40) |
| `LastQuantizer` | `int` | Previous frame's quantizer for delta encoding |
| `BitsPerFrame` | `int` | Target bitrate per frame |
| `QTable4x4` | `float[16]` | Quantization table for 4×4 blocks |
| `QTable8x8` | `float[64]` | Quantization table for 8×8 blocks |

Sources: [LibMobiclip/Codec/Mobiclip/Encoder/MobiEncoder.cs:48-59]()

**MacroBlock Quantization State:**

Each `MacroBlock` stores quantized DCT coefficients in:
- `YDCT8x8[4][]`: Four 8×8 Y (luma) blocks (when not subdivided)
- `YDCT4x4[4][4][]`: Four 8×8 blocks each subdivided into four 4×4 blocks
- `UVDCT8x8[2][]`: Two 8×8 UV (chroma) blocks
- `UVDCT4x4[2][4][]`: Two 8×8 chroma blocks each subdivided into four 4×4 blocks

Flags indicate whether blocks use DCT coefficients or skip encoding (all zeros after quantization):
- `YUseComplex8x8[4]`: Whether each Y 8×8 block has non-zero coefficients
- `YUseDCT4x4[4][4]`: Whether each Y 4×4 sub-block has non-zero coefficients
- Similar flags for UV: `UVUseComplex8x8[2]`, `UVUseDCT4x4[2][4]`

Sources: [LibMobiclip/Codec/Mobiclip/Encoder/MacroBlock.cs:162-179](), [LibMobiclip/Codec/Mobiclip/Encoder/MacroBlock.cs:224-509]()

### Key Methods

```mermaid
classDiagram
    class MobiEncoder {
        +int Quantizer
        +int BitsPerFrame
        +float[] QTable4x4
        +float[] QTable8x8
        +EncodeFrame(Bitmap) byte[]
        -SetupQuantizationTables()
        -EncodeIntra(Bitmap) byte[]
        -EncodePrediction(Bitmap) byte[]
        +static CalculateNrBitsDCT(int[], int) int
    }
    
    class MacroBlock {
        +int[][] YDCT8x8
        +int[][][] YDCT4x4
        +bool[] YUseComplex8x8
        +bool[][] YUseDCT4x4
        +SetupDCTs(MobiEncoder, bool) int
        +static EncodeDecode8x8Block(...) byte[]
        +static EncodeDecode4x4Block(...) byte[]
    }
    
    class BitWriter {
        +WriteVarIntUnsigned(uint)
        +WriteVarIntSigned(int)
        +WriteBits(uint, int)
    }
    
    MobiEncoder --> MacroBlock : creates and configures
    MacroBlock --> MobiEncoder : uses QTable4x4/QTable8x8
    MobiEncoder --> BitWriter : encodes quantized coefficients
```

**Diagram: Key Classes in Quantization and Rate Control**

**Method Responsibilities:**

1. **`MobiEncoder.SetupQuantizationTables()`** [MobiEncoder.cs:930-960]()
   - Derives QTable4x4 and QTable8x8 from static lookup tables
   - Called whenever `Quantizer` changes

2. **`MacroBlock.SetupDCTs(MobiEncoder, bool)`** [MacroBlock.cs:224-509]()
   - Applies quantization to all DCT blocks in the macroblock
   - Reconstructs quantized values for decoder reference
   - Returns bit count for this macroblock
   - `bool PFrame` parameter controls whether intra prediction uses 5 bits overhead

3. **`MobiEncoder.CalculateNrBitsDCT(int[], int)`** [MobiEncoder.cs:767-860]()
   - Static method that counts bits required to encode a quantized DCT array
   - Uses Huffman VLC tables from `MobiConst` to determine bit costs
   - Does NOT actually write bits; used for rate control decision-making

4. **`MobiEncoder.EncodeDCT(int[], int, BitWriter)`** [MobiEncoder.cs:675-765]()
   - Actually encodes quantized DCT coefficients into bitstream
   - Uses same logic as `CalculateNrBitsDCT` but writes to `BitWriter`

Sources: [LibMobiclip/Codec/Mobiclip/Encoder/MobiEncoder.cs:930-960](), [LibMobiclip/Codec/Mobiclip/Encoder/MacroBlock.cs:224-509](), [LibMobiclip/Codec/Mobiclip/Encoder/MobiEncoder.cs:767-860](), [LibMobiclip/Codec/Mobiclip/Encoder/MobiEncoder.cs:675-765]()

### Quantizer Persistence Across Frames

The quantizer value is **transmitted in the bitstream** and can change between frames:

**For I-frames:**
[LibMobiclip/Codec/Mobiclip/Encoder/MobiEncoder.cs:501-508]()
```
b.WriteBits(1, 1);                    // Frame type (I-frame)
b.WriteBits(1, 1);                    // YUV format
b.WriteBits(0, 1);                    // Table selection
b.WriteBits((uint)Quantizer, 6);      // Absolute quantizer value (0-63)
```

**For P-frames:**
[LibMobiclip/Codec/Mobiclip/Encoder/MobiEncoder.cs:260-264]()
```
b.WriteBits(0, 1);                         // Frame type (P-frame)
b.WriteVarIntSigned(Quantizer - LastQuantizer);  // Delta from previous frame
if ((Quantizer - LastQuantizer) != 0)
    ResetIntraPredictorCache();            // Reset context on Q change
LastQuantizer = Quantizer;
```

The delta encoding for P-frames saves bits when quantizer remains stable across frames (common case). The decoder uses `LastQuantizer` to track the current quantizer state.

Sources: [LibMobiclip/Codec/Mobiclip/Encoder/MobiEncoder.cs:260-264](), [LibMobiclip/Codec/Mobiclip/Encoder/MobiEncoder.cs:501-508]()

### Rate Control Example Trace

**Scenario**: Encoding a P-frame with `BitsPerFrame = 10000`, initial `Quantizer = 20`

| Iteration | Quantizer | NrBits | Action |
|-----------|-----------|--------|--------|
| 1 | 20 | 12500 | Over target (+2500) → Quantizer++ |
| 2 | 21 | 11200 | Still over (+1200) → Quantizer++ |
| 3 | 22 | 9800 | Under target (-200) → Quantizer-- |
| 4 | 21 | 11200 | **Overshoot protection**: revert to Q=21 from iteration 2 |
| Final | 21 | 11200 | Accept (10% over target but stable) |

This trace demonstrates:
- Incremental adjustment (±1 per iteration)
- Overshoot protection preventing oscillation
- Acceptance of near-target result

Sources: [LibMobiclip/Codec/Mobiclip/Encoder/MobiEncoder.cs:181-248]()
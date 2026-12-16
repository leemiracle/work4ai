<!-- source: DeepWiki mcp.deepwiki.com · repo Gericom/MobiclipDecoder · page 2 Getting Started · fetched 2026-11-16 -->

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


<!-- source: DeepWiki mcp.deepwiki.com · repo Gericom/MobiclipDecoder · page 1 Home · fetched 2026-11-16 -->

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


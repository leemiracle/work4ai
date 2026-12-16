<!-- source: DeepWiki mcp.deepwiki.com · repo Gericom/MobiclipDecoder · page 6 LibMobiclip Library · fetched 2026-11-16 -->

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


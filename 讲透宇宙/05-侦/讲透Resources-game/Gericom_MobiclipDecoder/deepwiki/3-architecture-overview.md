<!-- source: DeepWiki mcp.deepwiki.com · repo Gericom/MobiclipDecoder · page 3 Architecture Overview · fetched 2026-11-16 -->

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


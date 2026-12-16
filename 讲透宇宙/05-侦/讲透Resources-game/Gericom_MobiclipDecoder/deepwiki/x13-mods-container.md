<!-- source: DeepWiki mcp.deepwiki.com · repo Gericom/MobiclipDecoder · extra page Mods Container · fetched 2026-11-16 -->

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


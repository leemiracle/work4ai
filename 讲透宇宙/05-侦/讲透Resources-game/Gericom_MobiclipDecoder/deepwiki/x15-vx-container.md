<!-- source: DeepWiki mcp.deepwiki.com · repo Gericom/MobiclipDecoder · extra page Vx Container · fetched 2026-11-16 -->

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


<!-- source: DeepWiki mcp.deepwiki.com · repo Gericom/MobiclipDecoder · extra page Moflex Container · fetched 2026-11-16 -->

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


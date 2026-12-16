<!-- source: DeepWiki mcp.deepwiki.com · repo Gericom/MobiclipDecoder · extra page Audio Codecs · fetched 2026-11-16 -->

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


<!-- source: DeepWiki mcp.deepwiki.com · repo Gericom/MobiclipDecoder · page 5 MobiConverter CLI Application · fetched 2026-11-16 -->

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


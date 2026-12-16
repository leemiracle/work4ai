<!-- source: DeepWiki mcp.deepwiki.com · repo Gericom/MobiclipDecoder · page 4 MobiclipDecoder GUI Application · fetched 2026-11-16 -->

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


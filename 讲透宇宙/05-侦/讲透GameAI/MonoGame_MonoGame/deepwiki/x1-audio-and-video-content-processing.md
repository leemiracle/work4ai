<!-- source: DeepWiki mcp.deepwiki.com · repo MonoGame/MonoGame · extra page Audio and Video Content Processing · fetched 2026-11-12 -->

# Audio and Video Content Processing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- MonoGame.Framework.Content.Pipeline/Audio/AudioContent.cs
- MonoGame.Framework.Content.Pipeline/Audio/AudioFormat.cs
- MonoGame.Framework.Content.Pipeline/Audio/AudioHelper.cs
- MonoGame.Framework.Content.Pipeline/Audio/ConversionFormat.cs
- MonoGame.Framework.Content.Pipeline/ExternalTool.cs
- MonoGame.Framework.Content.Pipeline/Graphics/AstcBitmapContent.cs
- MonoGame.Framework.Content.Pipeline/Graphics/DefaultTextureProfile.cs
- MonoGame.Framework.Content.Pipeline/Graphics/TextureProfile.cs
- MonoGame.Framework.Content.Pipeline/Processors/SongProcessor.cs
- MonoGame.Framework.Content.Pipeline/Processors/SoundEffectContent.cs
- MonoGame.Framework.Content.Pipeline/Processors/SoundEffectProcessor.cs
- MonoGame.Framework.Content.Pipeline/Processors/TextureProcessorOutputFormat.cs
- MonoGame.Framework.Content.Pipeline/Serialization/Compiler/SoundEffectContentWriter.cs
- MonoGame.Framework.Content.Pipeline/Utilities/BasisUHelpers.cs
- MonoGame.Framework.Content.Pipeline/Utilities/CrunchHelpers.cs
- MonoGame.Framework.Content.Pipeline/VideoContent.cs
- Tools/MonoGame.Tools.Tests/BitmapContentTests.cs

</details>



## Purpose and Scope
This page details the implementation of audio and video content processing within the MonoGame Content Pipeline. It covers intermediate representation classes such as `AudioContent` and `VideoContent`, format negotiation through `AudioFormat`, and concrete processors like `SoundEffectProcessor` and `SongProcessor` that transform source media into runtime-ready assets (`SoundEffectContent`, `SongContent`).

Sources: 
- `MonoGame.Framework.Content.Pipeline/Audio/AudioContent.cs:10-16` [MonoGame.Framework.Content.Pipeline/Audio/AudioContent.cs]()
- `MonoGame.Framework.Content.Pipeline/Processors/SoundEffectProcessor.cs:9-14` [MonoGame.Framework.Content.Pipeline/Processors/SoundEffectProcessor.cs]()
- `MonoGame.Framework.Content.Pipeline/Processors/SongProcessor.cs:10-15` [MonoGame.Framework.Content.Pipeline/Processors/SongProcessor.cs]()
- `MonoGame.Framework.Content.Pipeline/VideoContent.cs:11-15` [MonoGame.Framework.Content.Pipeline/VideoContent.cs]()

---

## 1. Audio Content Encapsulation (`AudioContent`)

The `AudioContent` class inherits from `ContentItem` and implements `IDisposable`. It serves as the primary container produced by audio importers (such as WAV, MP3, or WMA importers) and is consumed by audio processors `[MonoGame.Framework.Content.Pipeline/Audio/AudioContent.cs:10-16]`.

### Key Properties and State
- **`FileName`**: The name of the original source audio file `[MonoGame.Framework.Content.Pipeline/Audio/AudioContent.cs:25-29]`.
- **`FileType`**: The format type classification (`AudioFileType`), such as WAV, MP3, or WMA `[MonoGame.Framework.Content.Pipeline/Audio/AudioContent.cs:31-35]`.
- **`Data`**: A `ReadOnlyCollection<byte>` holding raw audio data without header information. For compressed formats like MP3 and WMA, accessing this property throws an exception to match XNA behavior `[MonoGame.Framework.Content.Pipeline/Audio/AudioContent.cs:36-51]`.
- **`Duration`**: A `TimeSpan` indicating the total playback duration `[MonoGame.Framework.Content.Pipeline/Audio/AudioContent.cs:53-56]`.
- **`Format`**: An `AudioFormat` instance describing the native layout `[MonoGame.Framework.Content.Pipeline/Audio/AudioContent.cs:58-62]`.
- **`LoopStart` & `LoopLength`**: Sample-based loop parameters used for looping sound effects `[MonoGame.Framework.Content.Pipeline/Audio/AudioContent.cs:64-74]`.

### Initialization and Probing
During construction, `AudioContent` invokes `DefaultAudioProfile.ProbeFormat` to inspect format details, sample rates, channels, and loop points `[MonoGame.Framework.Content.Pipeline/Audio/AudioContent.cs:82-93]`. For WAV files, it validates RIFF headers and extracts raw PCM bytes into memory while stripping RIFF headers for internal storage `[MonoGame.Framework.Content.Pipeline/Audio/AudioContent.cs:99-122]`.

```mermaid
graph TD
    A["AudioSourceFile"] --> B["AudioContent.ctor"]
    B --> C["DefaultAudioProfile.ProbeFormat"]
    C --> D{"FileType == Wav?"}
    D -- Yes --> E["FileStream.ReadExactly"]
    E --> F["StripRiffWaveHeader"]
    F --> G["StoreDataReadOnly"]
    D -- No --> H["StoreMetadataOnly"]

    subCode["Code Entities: AudioContent, DefaultAudioProfile"]
```
*Diagram 1: Audio Content Initialization and Probing Flow*

Sources: 
- `MonoGame.Framework.Content.Pipeline/Audio/AudioContent.cs:15-128` [MonoGame.Framework.Content.Pipeline/Audio/AudioContent.cs]()

---

## 2. Audio Conversion Formats and Profiles

Audio parameters are wrapped in `AudioFormat`, which represents native `WAVEFORMATEX` metadata structure `[MonoGame.Framework.Content.Pipeline/Audio/AudioFormat.cs:9-12]`.

### `AudioFormat` Properties
- `AverageBytesPerSecond`: Transfer rate `[MonoGame.Framework.Content.Pipeline/Audio/AudioFormat.cs:16-20]`
- `BitsPerSample`: Sample depth (e.g., 8, 16) `[MonoGame.Framework.Content.Pipeline/Audio/AudioFormat.cs:22-26]`
- `BlockAlign`: Sample block size including channels `[MonoGame.Framework.Content.Pipeline/Audio/AudioFormat.cs:28-32]`
- `ChannelCount`: Number of audio channels (mono/stereo) `[MonoGame.Framework.Content.Pipeline/Audio/AudioFormat.cs:34-38]`
- `Format`: Format tag integer `[MonoGame.Framework.Content.Pipeline/Audio/AudioFormat.cs:40-44]`
- `NativeWaveFormat`: Raw byte representation of the wave format header `[MonoGame.Framework.Content.Pipeline/Audio/AudioFormat.cs:46-51]`
- `SampleRate`: Playback frequency (e.g., 22050, 44100) `[MonoGame.Framework.Content.Pipeline/Audio/AudioFormat.cs:53-56]`

Helper utilities like `AudioHelper` map `ConversionFormat` enums to standard file extensions (`wav`, `wma`, `xma`, `m4a`, `ogg`, `mp3`) `[MonoGame.Framework.Content.Pipeline/Audio/AudioHelper.cs:10-24]`.

Sources: 
- `MonoGame.Framework.Content.Pipeline/Audio/AudioFormat.cs:12-93` [MonoGame.Framework.Content.Pipeline/Audio/AudioFormat.cs]()
- `MonoGame.Framework.Content.Pipeline/Audio/AudioHelper.cs:10-24` [MonoGame.Framework.Content.Pipeline/Audio/AudioHelper.cs]()

---

## 3. Sound Effect and Song Processors

Content processors consume `AudioContent` and transcode it based on target platform profiles.

### `SoundEffectProcessor`
`SoundEffectProcessor` inherits from `ContentProcessor<AudioContent, SoundEffectContent>` and compiles short, in-memory audio clips `[MonoGame.Framework.Content.Pipeline/Processors/SoundEffectProcessor.cs:12-14]`.
- **`Quality`**: Configures `ConversionQuality` (Default: `Best`) `[MonoGame.Framework.Content.Pipeline/Processors/SoundEffectProcessor.cs:15-20]`.
- **`Process` Method**: Retrieves the platform-specific audio profile via `AudioProfile.ForPlatform`, converts the audio buffer, and returns a `SoundEffectContent` struct populated with wave format data, raw PCM bytes, loop points, and duration `[MonoGame.Framework.Content.Pipeline/Processors/SoundEffectProcessor.cs:27-45]`.

### `SongProcessor`
`SongProcessor` inherits from `ContentProcessor<AudioContent, SongContent>` and handles streaming music assets `[MonoGame.Framework.Content.Pipeline/Processors/SongProcessor.cs:10-15]`.
- **`Quality`**: Sets streaming bitrates (Low: 96kbps, Medium: 128kbps, Best: 192kbps) `[MonoGame.Framework.Content.Pipeline/Processors/SongProcessor.cs:16-21]`.
- **`Process` Method**: Transcodes the audio file externally, writes output files to the build directory, registers output dependencies with `context.AddOutputFile`, and outputs a `SongContent` reference pointing to the external file `[MonoGame.Framework.Content.Pipeline/Processors/SongProcessor.cs:28-50]`.

```mermaid
graph TD
    AC["AudioContent"] --> SEP["SoundEffectProcessor.Process"]
    AC --> SP["SongProcessor.Process"]
    
    SEP --> AP1["AudioProfile.ForPlatform"]
    SP --> AP2["AudioProfile.ForPlatform"]

    AP1 --> SEC["SoundEffectContent"]
    AP2 --> SC["SongContent"]

    subCode["Code Entities: SoundEffectProcessor, SongProcessor, AudioContent, SoundEffectContent, SongContent"]
```
*Diagram 2: Audio Processor Execution and Transformation Pipeline*

Sources: 
- `MonoGame.Framework.Content.Pipeline/Processors/SoundEffectProcessor.cs:12-46` [MonoGame.Framework.Content.Pipeline/Processors/SoundEffectProcessor.cs]()
- `MonoGame.Framework.Content.Pipeline/Processors/SongProcessor.cs:13-51` [MonoGame.Framework.Content.Pipeline/Processors/SongProcessor.cs]()

---

## 4. Video Content Inspection (`VideoContent`)

The `VideoContent` class represents imported video files, tracking properties required for media playback `[MonoGame.Framework.Content.Pipeline/VideoContent.cs:11-15]`.

### Key Properties
- `BitsPerSecond`: Stream bit rate `[MonoGame.Framework.Content.Pipeline/VideoContent.cs:18-21]`
- `Duration`: Total playback length `[MonoGame.Framework.Content.Pipeline/VideoContent.cs:23-26]`
- `Filename`: Path to the video source file `[MonoGame.Framework.Content.Pipeline/VideoContent.cs:28-32]`
- `FramesPerSecond`: Evaluated frame rate `[MonoGame.Framework.Content.Pipeline/VideoContent.cs:34-37]`
- `Width` & `Height`: Dimensions in pixels `[MonoGame.Framework.Content.Pipeline/VideoContent.cs:39-53]`

### Metadata Extraction via `FFprobe`
During instantiation, `VideoContent` verifies file existence and executes `FFprobe.Run` with INI formatting parameters to query stream metadata (`duration`, `bit_rate`, `width`, `height`, `r_frame_rate`) `[MonoGame.Framework.Content.Pipeline/VideoContent.cs:56-106]`. External tool invocation is handled via `ExternalTool.Run` `[MonoGame.Framework.Content.Pipeline/ExternalTool.cs:17-106]`.

```mermaid
graph TD
    VC["VideoContent.ctor"] --> Check["File.Exists"]
    Check -->|Valid| RunProbe["FFprobe.Run"]
    RunProbe --> Ext["ExternalTool.Run"]
    Ext --> Parse["Parse INI Output"]
    Parse --> Prop["Assign Width, Height, Duration, FPS"]

    subCode["Code Entities: VideoContent, FFprobe, ExternalTool"]
```
*Diagram 3: Video Metadata Inspection Flow*

Sources: 
- `MonoGame.Framework.Content.Pipeline/VideoContent.cs:14-106` [MonoGame.Framework.Content.Pipeline/VideoContent.cs]()
- `MonoGame.Framework.Content.Pipeline/ExternalTool.cs:15-106` [MonoGame.Framework.Content.Pipeline/ExternalTool.cs]()

---


<!-- source: DeepWiki mcp.deepwiki.com · repo openutau/OpenUtau · page 5 Rendering & Audio Pipeline · fetched 2026-12-09 -->

# Rendering & Audio Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [OpenUtau.Core/Classic/ClassicRenderer.cs](OpenUtau.Core/Classic/ClassicRenderer.cs)
- [OpenUtau.Core/Classic/ResamplerItem.cs](OpenUtau.Core/Classic/ResamplerItem.cs)
- [OpenUtau.Core/Classic/WorldlineRenderer.cs](OpenUtau.Core/Classic/WorldlineRenderer.cs)
- [OpenUtau.Core/Commands/Notifications.cs](OpenUtau.Core/Commands/Notifications.cs)
- [OpenUtau.Core/DocManager.cs](OpenUtau.Core/DocManager.cs)
- [OpenUtau.Core/Enunu/EnunuRenderer.cs](OpenUtau.Core/Enunu/EnunuRenderer.cs)
- [OpenUtau.Core/PlaybackManager.cs](OpenUtau.Core/PlaybackManager.cs)
- [OpenUtau.Core/Render/IRenderer.cs](OpenUtau.Core/Render/IRenderer.cs)
- [OpenUtau.Core/Render/RenderEngine.cs](OpenUtau.Core/Render/RenderEngine.cs)
- [OpenUtau.Core/Render/RenderPhrase.cs](OpenUtau.Core/Render/RenderPhrase.cs)
- [OpenUtau.Core/Vogen/VogenRenderer.cs](OpenUtau.Core/Vogen/VogenRenderer.cs)
- [OpenUtau/ViewModels/PlaybackViewModel.cs](OpenUtau/ViewModels/PlaybackViewModel.cs)

</details>



The Rendering & Audio Pipeline is the subsystem responsible for converting symbolic project data (notes, phonemes, and expressions) into PCM audio. This process involves a multi-stage orchestration where the `PlaybackManager` coordinates with the `RenderEngine` to invoke specific `IRenderer` implementations, eventually pushing samples through a signal chain to the audio output hardware.

### Pipeline Architecture

The pipeline bridges the "Natural Language Space" (user intentions like "Play" or "Export") to the "Code Entity Space" (buffers, sample rates, and DSP nodes).

**Rendering & Playback Flow**
```mermaid
graph TD
    subgraph "UI Layer"
        PVM["PlaybackViewModel"]
    end

    subgraph "Management Layer"
        PM["PlaybackManager"]
        RE["RenderEngine"]
        DM["DocManager"]
    end

    subgraph "Rendering Layer (IRenderer)"
        CR["ClassicRenderer"]
        WR["WorldlineRenderer"]
        DSR["DiffSingerRenderer"]
        ER["EnunuRenderer"]
        VR["VogenRenderer"]
    end

    subgraph "Signal Chain & Output"
        WM["WaveMix (Summing)"]
        FDR["Fader (Vol/Pan)"]
        MA["MasterAdapter"]
        AO["IAudioOutput (NAudio/MiniAudio)"]
    end

    PVM -- "PlayOrPause()" --> PM
    PM -- "RenderProject()" --> RE
    RE -- "PrepareRequests()" --> DM
    RE -- "Render()" --> CR
    RE -- "Render()" --> WR
    RE -- "Render()" --> DSR
    RE -- "Render()" --> ER
    RE -- "Render()" --> VR
    CR & WR & DSR & ER & VR -- "RenderResult (float[])" --> WM
    WM --> FDR
    FDR --> MA
    MA -- "Read()" --> AO
```
**Sources:** [OpenUtau.Core/PlaybackManager.cs:169-210](), [OpenUtau.Core/Render/RenderEngine.cs:45-146](), [OpenUtau/ViewModels/PlaybackViewModel.cs:32-38]()

---

### Render Engine & Playback

The `RenderEngine` is the core orchestrator of the background rendering process. It divides the project into `RenderPartRequest` objects, which contain `RenderPhrase` data—the smallest unit of rendering (usually a continuous sequence of notes). 

*   **Asynchronous Rendering**: Rendering occurs on background threads to prevent UI freezing. The engine uses `CancellationTokenSource` to abort stale render tasks when the project changes [OpenUtau.Core/Render/RenderEngine.cs:64-70]().
*   **Caching**: Results are cached in the `Cache` directory, often identified by XXH64 hashes of the phrase parameters to avoid redundant synthesis [OpenUtau.Core/Classic/ResamplerItem.cs:39-40](), [OpenUtau.Core/Render/RenderPhrase.cs:134-162]().
*   **PlaybackManager**: Acts as a singleton that manages the `IAudioOutput` state (Playing, Paused, Stopped) and provides a `ToneGenerator` for real-time MIDI monitoring in the Piano Roll [OpenUtau.Core/PlaybackManager.cs:86-167](). The `PlaybackViewModel` interacts with the `PlaybackManager` to control playback and update UI elements [OpenUtau/ViewModels/PlaybackViewModel.cs:20-44]().

For details, see [Render Engine & Playback](#5.1).

---

### Renderer Implementations

OpenUtau supports multiple rendering technologies through the `IRenderer` interface [OpenUtau.Core/Render/IRenderer.cs:65-76]().

| Renderer | Technology | Use Case |
| :--- | :--- | :--- |
| **Classic** | External `resampler.exe` and `wavtool.exe` | Legacy UTAU voicebanks [OpenUtau.Classic/ClassicRenderer.cs:16-31]() |
| **Worldline** | Built-in C++ WORLD vocoder (V1/V2) | High-performance internal rendering [OpenUtau.Classic/WorldlineRenderer.cs:19-31]() |
| **DiffSinger** | ONNX-based Diffusion Neural Network | Modern neural singing synthesis |
| **Enunu** | NNSVS / Python integration | Research-oriented neural synthesis [OpenUtau.Core/Enunu/EnunuRenderer.cs:17-32]() |
| **Vogen** | ONNX-based F0 + Worldline synthesis | Vogen-style neural voices [OpenUtau.Core/Vogen/VogenRenderer.cs:19-40]() |
| **Voicevox** | HTTP client to Voicevox engine | External text-to-speech integration |

For details on legacy and internal DSP, see [Classic & Worldline Renderers](#5.2).  
For details on neural synthesis, see [DiffSinger Neural Renderer](#5.3) and [Other Renderers (Enunu, Vogen, Voicevox)](#5.4).

---

### Audio Output & Signal Chain

Once `IRenderer` produces a `RenderResult` (a `float[]` of samples), the data enters the signal chain.

**Signal Chain Entity Map**
```mermaid
graph LR
    subgraph "DSP Entities"
        WS["WaveSource (PCM Data)"]
        WMX["WaveMix (Mixer)"]
        FAD["Fader (Volume/Pan)"]
        MFX["MixFxSource (Effects)"]
        MST["MasterAdapter (Format Conv)"]
    end

    WS -- "ISignalSource" --> WMX
    WMX -- "ISignalSource" --> FAD
    FAD -- "ISignalSource" --> MFX
    MFX -- "ISignalSource" --> MST
    MST -- "Read()" --> AO["IAudioOutput Device"]
```
**Sources:** [OpenUtau.Core/Render/RenderEngine.cs:97-108](), [OpenUtau.Core/PlaybackManager.cs:180-186]()

*   **Mixing**: The `WaveMix` class sums multiple `ISignalSource` inputs into a single stream [OpenUtau.Core/Render/RenderEngine.cs:97-102]().
*   **Faders**: Every track has a `Fader` that applies decibel-scaled volume and stereo panning [OpenUtau.Core/Render/RenderEngine.cs:98-102]().
*   **Effects**: `MixFxSource` wraps faders to apply VST-like internal effects (EQ, Compression, Reverb) before the master bus [OpenUtau.Core/Render/RenderEngine.cs:104-107]().
*   **Hardware Abstraction**: The `IAudioOutput` interface allows OpenUtau to use different backends like `NAudio` (Windows) or `MiniAudio` (Cross-platform) [OpenUtau.Core/PlaybackManager.cs:192-200]().

For details, see [Audio Output & Signal Chain](#5.5).

**Sources:**
- [OpenUtau.Core/PlaybackManager.cs:16-210]()
- [OpenUtau.Core/Render/RenderEngine.cs:1-150]()
- [OpenUtau.Core/Render/IRenderer.cs:1-76]()
- [OpenUtau.Core/Classic/ClassicRenderer.cs:16-135]()
- [OpenUtau.Core/Classic/WorldlineRenderer.cs:19-125]()
- [OpenUtau.Core/Enunu/EnunuRenderer.cs:17-32]()
- [OpenUtau.Core/Vogen/VogenRenderer.cs:19-40]()
- [OpenUtau.Core/Classic/ResamplerItem.cs:39-40]()
- [OpenUtau.Core/Render/RenderPhrase.cs:134-162]()
- [OpenUtau/ViewModels/PlaybackViewModel.cs:9-47]()

---


<!-- source: DeepWiki mcp.deepwiki.com · repo openutau/OpenUtau · page 8 Audio Analysis & Transcription · fetched 2026-12-09 -->

# Audio Analysis & Transcription

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [OpenUtau.Core/Analysis/AudioSlicer.cs](OpenUtau.Core/Analysis/AudioSlicer.cs)
- [OpenUtau.Core/Analysis/Game.cs](OpenUtau.Core/Analysis/Game.cs)
- [OpenUtau.Core/Analysis/MidiExtractor.cs](OpenUtau.Core/Analysis/MidiExtractor.cs)
- [OpenUtau.Core/Analysis/Rmvpe.cs](OpenUtau.Core/Analysis/Rmvpe.cs)
- [OpenUtau.Core/Analysis/Some.cs](OpenUtau.Core/Analysis/Some.cs)
- [OpenUtau.Core/Analysis/TranscribedNote.cs](OpenUtau.Core/Analysis/TranscribedNote.cs)
- [OpenUtau.Core/Util/OS.cs](OpenUtau.Core/Util/OS.cs)
- [OpenUtau.Core/Util/Onnx.cs](OpenUtau.Core/Util/Onnx.cs)
- [OpenUtau/ViewModels/TranscribeViewModel.cs](OpenUtau/ViewModels/TranscribeViewModel.cs)
- [OpenUtau/Views/TranscribeDialog.axaml](OpenUtau/Views/TranscribeDialog.axaml)
- [OpenUtau/Views/TranscribeDialog.axaml.cs](OpenUtau/Views/TranscribeDialog.axaml.cs)

</details>



OpenUtau provides a comprehensive audio-to-MIDI transcription pipeline and pitch estimation system. This subsystem allows users to convert raw audio files into `UVoicePart` note data and extract high-resolution pitch curves from vocal recordings.

## Transcription Pipeline Architecture

The transcription system is built around the `MidiExtractor<TOptions>` abstract base class, which defines the workflow for converting waveforms into `TranscribedNote` objects.

### Core Components

*   **MidiExtractor**: The base class providing common logic for resampling, mono conversion, and chunk-based processing [OpenUtau.Core/Analysis/MidiExtractor.cs:10-155](). It also handles batching for models that support it [OpenUtau.Core/Analysis/MidiExtractor.cs:101-148]().
*   **AudioSlicer**: Used to split long audio files into smaller, manageable chunks based on silence detection to optimize inference performance [OpenUtau.Core/Analysis/AudioSlicer.cs](). It uses RMS (Root Mean Square) to detect silent regions [OpenUtau.Core/Analysis/AudioSlicer.cs:33-50]().
*   **TranscribedNote**: A simple data structure representing a detected note's duration (seconds), MIDI pitch, and voicing state [OpenUtau.Core/Analysis/TranscribedNote.cs:3-18]().
*   **TranscribeDialog & ViewModel**: The UI layer for selecting algorithms (SOME, GAME) and configuring inference parameters like sampling steps or thresholds [OpenUtau/ViewModels/TranscribeViewModel.cs:14-154]().

### Transcription Workflow

The following diagram illustrates the data flow from a raw `UWavePart` to a populated `UVoicePart`.

**Transcription Data Flow**
```mermaid
graph TD
    subgraph "Input Space"
        A["UWavePart (Audio)"] --> B["MidiExtractor.Transcribe"]
    end

    subgraph "Processing Space (MidiExtractor)"
        B --> C["ToMono / Resample"]
        C --> D["AudioSlicer.Slice"]
        D --> E{Algorithm?}
        E -- "SOME" --> F["Some.TranscribeWaveform"]
        E -- "GAME" --> G["Game.TranscribeWaveformBatch"]
    end

    subgraph "Inference Space (ONNX)"
        F --> H["some.onnx"]
        G --> I["encoder/segmenter/estimator.onnx"]
        H --> J["List&lt;TranscribedNote&gt;"]
        I --> J
    end

    subgraph "Output Space"
        J --> K["UVoicePart Creation"]
        K --> L["DocManager.ExecuteCmd"]
    end
```
**Sources:** [OpenUtau.Core/Analysis/MidiExtractor.cs:61-155](), [OpenUtau.Core/Analysis/Some.cs:53-87](), [OpenUtau.Core/Analysis/Game.cs:124-148]()

---

## Pitch Estimators

OpenUtau integrates several state-of-the-art pitch estimation models via ONNX Runtime. The `Onnx` utility class handles session creation and execution provider selection (CPU, DirectML, CoreML, NNAPI) based on OS and user preferences [OpenUtau.Core/Util/Onnx.cs:95-164]().

### SOME (Singing Oriented Music Extraction)
SOME is a streamlined model for note-level transcription. It outputs MIDI pitch, rest flags, and durations directly from the waveform [OpenUtau.Core/Analysis/Some.cs:53-80]().
*   **Config**: Defined in `some.yaml` [OpenUtau.Core/Analysis/Some.cs:40-48]().
*   **Implementation**: `Some : MidiExtractor<SomeOptions>` [OpenUtau.Core/Analysis/Some.cs:18](). It loads its ONNX model using `Onnx.getInferenceSession` [OpenUtau.Core/Analysis/Some.cs:49]().

### GAME
GAME is a more advanced diffusion-based (D3PM) transcriber that supports language-specific models and batching [OpenUtau.Core/Analysis/Game.cs:150-180]().
*   **Config**: Defined in `config.json` [OpenUtau.Core/Analysis/Game.cs:14-22]().
*   **Batching Strategy**: Optimized by sorting chunks by length to minimize padding overhead [OpenUtau.Core/Analysis/MidiExtractor.cs:98-135]().
*   **Parameters**: Supports `BoundaryThreshold`, `SamplingSteps`, and `ScoreThreshold` [OpenUtau.Core/Analysis/Game.cs:27-42]().
*   **Implementation**: `Game : MidiExtractor<GameOptions>` [OpenUtau.Core/Analysis/Game.cs:44](). It uses multiple ONNX sessions for encoder, segmenter, estimator, and bd2dur models [OpenUtau.Core/Analysis/Game.cs:111-114](). The core transcription logic involves a D3PM loop for segmentation [OpenUtau.Core/Analysis/Game.cs:153-173]().

### RMVPE (Robust MVPE)
RMVPE is primarily used for high-resolution pitch curve extraction rather than discrete note transcription.
*   **ApplyPitchFrom Workflow**: Used to extract a `PITD` (Pitch Deviation) curve from an audio track and apply it to an existing `UVoicePart` [OpenUtau.Core/Analysis/Rmvpe.cs:127-180](). The `RmvpeResult` class holds the estimated MIDI pitch array and provides methods to apply it to a `UVoicePart` [OpenUtau.Core/Analysis/Rmvpe.cs:14-131]().
*   **Post-processing**: Includes `MedianFilter` and `AdaptiveSmooth` to remove spikes and jitter from the raw pitch estimate [OpenUtau.Core/Analysis/Rmvpe.cs:37-64](). `FillShortGaps` is used to interpolate missing pitch points [OpenUtau.Core/Analysis/Rmvpe.cs:66-88]().

**Pitch Analysis Entities**
```mermaid
classDiagram
    class MidiExtractor {
        +Transcribe(project, wavePart)
        #TranscribeWaveform(samples)
        #TranscribeWaveformBatch(batch, options)
        +BatchingStrategy
    }
    class Some {
        -InferenceSession session
        +TranscribeWaveform()
        +IsInstalled()
    }
    class Game {
        -InferenceSession encoderSession
        -InferenceSession segmenterSession
        -InferenceSession estimatorSession
        -InferenceSession bd2durSession
        +TranscribeWaveformBatch()
        +IsInstalled()
        +LoadConfig()
    }
    class RmvpeResult {
        +double TimeStepSeconds
        +float[] MidiPitch
        +ApplyToPart(project, part)
        -MedianFilter(values)
        -AdaptiveSmooth(values)
        -FillShortGaps(points)
        -FlushPendingPoints(curve, points, totalPoints)
    }
    class Onnx {
        +getInferenceSession(modelPath)
        +getRunnerOptions()
        +getGpuInfo()
    }

    MidiExtractor <|-- Some
    MidiExtractor <|-- Game
    RmvpeResult ..> UVoicePart : applies curves to
    Some ..> Onnx : uses
    Game ..> Onnx : uses
```
**Sources:** [OpenUtau.Core/Analysis/Some.cs:18](), [OpenUtau.Core/Analysis/Game.cs:44](), [OpenUtau.Core/Analysis/Rmvpe.cs:14-131](), [OpenUtau.Core/Analysis/MidiExtractor.cs:10-155](), [OpenUtau.Core/Util/Onnx.cs:95-164]()

---

## UI Integration

The transcription feature is accessed via the Track View context menu on `UWavePart` objects.

### TranscribeDialog
The `TranscribeDialog` allows users to toggle between algorithms and configure RMVPE pitch extraction.
*   **Algorithm Toggle**: `SelectedAlgorithm` property in `TranscribeViewModel` [OpenUtau/ViewModels/TranscribeViewModel.cs:21](). The UI uses `RadioButton` controls bound to `UseSome` and `UseGame` properties [OpenUtau/Views/TranscribeDialog.axaml:37-46]().
*   **RMVPE Integration**: Users can check "Predict PITD" to run RMVPE alongside the MIDI transcription [OpenUtau/Views/TranscribeDialog.axaml.cs:31-54](). The `RmvpeCheck` checkbox and associated `TextBlock` are used for this [OpenUtau/Views/TranscribeDialog.axaml:53-70]().
*   **GAME Options**: A dedicated panel for GAME options (`GameOptionsVisible`) is shown when GAME is selected and available, allowing configuration of language, sampling steps, and thresholds [OpenUtau/Views/TranscribeDialog.axaml:75-153]().

### Command Execution
Once transcription is complete, the resulting notes are wrapped in a `UCommand` and executed via `DocManager` to support Undo/Redo [OpenUtau/Views/MainWindow.axaml.cs:83]().

| Feature | Class | Key Function |
| :--- | :--- | :--- |
| **Transcription Entry** | `MainWindow` | `PartTranscribeCommand` [OpenUtau/Views/MainWindow.axaml.cs:49]() |
| **Settings UI** | `TranscribeDialog` | `OnOkClicked` [OpenUtau/Views/TranscribeDialog.axaml.cs:17]() |
| **Model Check** | `Some` / `Game` | `IsInstalled()` [OpenUtau.Core/Analysis/Some.cs:31](), [OpenUtau.Core/Analysis/Game.cs:66]() |
| **Pitch Smoothing** | `RmvpeResult` | `FlushPendingPoints()` [OpenUtau.Core/Analysis/Rmvpe.cs:90-107]() |
| **ViewModel Logic** | `TranscribeViewModel` | `BuildGameOptions()`, `BuildBatchingStrategy()` [OpenUtau/ViewModels/TranscribeViewModel.cs:134-153]() |

**Sources:** [OpenUtau/Views/MainWindow.axaml.cs:80-86](), [OpenUtau/ViewModels/TranscribeViewModel.cs:86-131](), [OpenUtau.Core/Analysis/Rmvpe.cs:90-107](), [OpenUtau/Views/TranscribeDialog.axaml:37-153](), [OpenUtau/Views/TranscribeDialog.axaml.cs:31-54](), [OpenUtau/ViewModels/TranscribeViewModel.cs:134-153]()

---


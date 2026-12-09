<!-- source: DeepWiki mcp.deepwiki.com · repo openutau/OpenUtau · page 11 Glossary · fetched 2026-12-09 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [OpenUtau.Core/Classic/ClassicSinger.cs](OpenUtau.Core/Classic/ClassicSinger.cs)
- [OpenUtau.Core/Classic/Frq.cs](OpenUtau.Core/Classic/Frq.cs)
- [OpenUtau.Core/Classic/VoiceBank.cs](OpenUtau.Core/Classic/VoiceBank.cs)
- [OpenUtau.Core/Classic/VoicebankConfig.cs](OpenUtau.Core/Classic/VoicebankConfig.cs)
- [OpenUtau.Core/Classic/VoicebankErrorChecker.cs](OpenUtau.Core/Classic/VoicebankErrorChecker.cs)
- [OpenUtau.Core/Classic/VoicebankFiles.cs](OpenUtau.Core/Classic/VoicebankFiles.cs)
- [OpenUtau.Core/Classic/VoicebankLoader.cs](OpenUtau.Core/Classic/VoicebankLoader.cs)
- [OpenUtau.Core/Commands/ExpCommands.cs](OpenUtau.Core/Commands/ExpCommands.cs)
- [OpenUtau.Core/Commands/NoteCommands.cs](OpenUtau.Core/Commands/NoteCommands.cs)
- [OpenUtau.Core/DiffSinger/DiffSingerConfig.cs](OpenUtau.Core/DiffSinger/DiffSingerConfig.cs)
- [OpenUtau.Core/DiffSinger/DiffSingerPitch.cs](OpenUtau.Core/DiffSinger/DiffSingerPitch.cs)
- [OpenUtau.Core/DiffSinger/DiffSingerRenderer.cs](OpenUtau.Core/DiffSinger/DiffSingerRenderer.cs)
- [OpenUtau.Core/DiffSinger/DiffSingerScript.cs](OpenUtau.Core/DiffSinger/DiffSingerScript.cs)
- [OpenUtau.Core/DiffSinger/DiffSingerSinger.cs](OpenUtau.Core/DiffSinger/DiffSingerSinger.cs)
- [OpenUtau.Core/DiffSinger/DiffSingerUtils.cs](OpenUtau.Core/DiffSinger/DiffSingerUtils.cs)
- [OpenUtau.Core/DiffSinger/DiffSingerVariance.cs](OpenUtau.Core/DiffSinger/DiffSingerVariance.cs)
- [OpenUtau.Core/DiffSinger/DiffSingerVocoder.cs](OpenUtau.Core/DiffSinger/DiffSingerVocoder.cs)
- [OpenUtau.Core/Editing/NoteBatchEdits.cs](OpenUtau.Core/Editing/NoteBatchEdits.cs)
- [OpenUtau.Core/Ustx/UNote.cs](OpenUtau.Core/Ustx/UNote.cs)
- [OpenUtau.Core/Ustx/UPart.cs](OpenUtau.Core/Ustx/UPart.cs)
- [OpenUtau.Core/Ustx/UPhoneme.cs](OpenUtau.Core/Ustx/UPhoneme.cs)
- [OpenUtau.Core/Ustx/USinger.cs](OpenUtau.Core/Ustx/USinger.cs)
- [OpenUtau.Core/Util/Preferences.cs](OpenUtau.Core/Util/Preferences.cs)
- [OpenUtau.Core/Vogen/VogenSinger.cs](OpenUtau.Core/Vogen/VogenSinger.cs)
- [OpenUtau.Test/Classic/VoicebankConfigTest.cs](OpenUtau.Test/Classic/VoicebankConfigTest.cs)
- [OpenUtau/Controls/PhonemeCanvas.cs](OpenUtau/Controls/PhonemeCanvas.cs)
- [OpenUtau/Strings/Strings.axaml](OpenUtau/Strings/Strings.axaml)
- [OpenUtau/Strings/Strings.es-ES.axaml](OpenUtau/Strings/Strings.es-ES.axaml)
- [OpenUtau/Strings/Strings.es-MX.axaml](OpenUtau/Strings/Strings.es-MX.axaml)
- [OpenUtau/Strings/Strings.fi-FI.axaml](OpenUtau/Strings/Strings.fi-FI.axaml)
- [OpenUtau/Strings/Strings.fr-FR.axaml](OpenUtau/Strings/Strings.fr-FR.axaml)
- [OpenUtau/Strings/Strings.it-IT.axaml](OpenUtau/Strings/Strings.it-IT.axaml)
- [OpenUtau/Strings/Strings.ja-JP.axaml](OpenUtau/Strings/Strings.ja-JP.axaml)
- [OpenUtau/Strings/Strings.ko-KR.axaml](OpenUtau/Strings/Strings.ko-KR.axaml)
- [OpenUtau/Strings/Strings.nl-NL.axaml](OpenUtau/Strings/Strings.nl-NL.axaml)
- [OpenUtau/Strings/Strings.pl-PL.axaml](OpenUtau/Strings/Strings.pl-PL.axaml)
- [OpenUtau/Strings/Strings.pt-BR.axaml](OpenUtau/Strings/Strings.pt-BR.axaml)
- [OpenUtau/Strings/Strings.zh-CN.axaml](OpenUtau/Strings/Strings.zh-CN.axaml)
- [OpenUtau/ViewModels/MainWindowViewModel.cs](OpenUtau/ViewModels/MainWindowViewModel.cs)
- [OpenUtau/ViewModels/NotesViewModel.cs](OpenUtau/ViewModels/NotesViewModel.cs)
- [OpenUtau/ViewModels/NotesViewModelHitTest.cs](OpenUtau/ViewModels/NotesViewModelHitTest.cs)
- [OpenUtau/ViewModels/PianoRollViewModel.cs](OpenUtau/ViewModels/PianoRollViewModel.cs)
- [OpenUtau/Views/MainWindow.axaml](OpenUtau/Views/MainWindow.axaml)
- [OpenUtau/Views/MainWindow.axaml.cs](OpenUtau/Views/MainWindow.axaml.cs)
- [OpenUtau/Views/NoteEditStates.cs](OpenUtau/Views/NoteEditStates.cs)

</details>



This page provides definitions for codebase-specific terms, domain concepts, and technical jargon used within the OpenUtau project. It serves as a reference for onboarding engineers to understand the implementation details and data flow of the system.

## Domain Concepts & Data Model

### USTx
The native project format and data model for OpenUtau. It is a hierarchical structure representing musical data, serialized as YAML.
*   **UProject**: The root container for a project, managing tracks, time signatures, and global expressions. [OpenUtau.Core/Ustx/UProject.cs:22-38]()
*   **UTrack**: Represents a single voice or instrument track, containing a singer, a phonemizer, and renderer settings. [OpenUtau.Core/Ustx/UTrack.cs:11-25]()
*   **UPart**: A segment within a track. Can be a `UVoicePart` (containing notes) or a `UWavePart` (containing audio). [OpenUtau.Core/Ustx/UPart.cs:55-75]()
*   **UNote**: Represents a single musical note with pitch, duration, and lyrics. [OpenUtau.Core/Ustx/UNote.cs:17-45]()
*   **UPhoneme**: The phonetic realization of a note, calculated by a Phonemizer. [OpenUtau.Core/Ustx/UPhoneme.cs:12-30]()

### Expressions
Continuous or discrete parameters that modify the vocal output (e.g., Dynamics, Pitch, Velocity).
*   **Descriptor**: Defines the metadata for an expression (abbr, min/max, default). [OpenUtau.Core/Format/USTx.cs:15-35]()
*   **UCurve**: A collection of points representing automation data over time. [OpenUtau.Core/Ustx/UCurve.cs:10-25]()

Sources: [OpenUtau.Core/Ustx/UProject.cs](), [OpenUtau.Core/Ustx/UNote.cs](), [OpenUtau.Core/Format/USTx.cs]()

---

## Rendering Pipeline

### RenderEngine
The central coordinator for turning project data into audio. It prepares `RenderPhrase` objects and dispatches them to specific renderers.
*   **RenderPhrase**: A unit of work for the renderer, typically consisting of a sequence of notes and their associated phonemes that need to be synthesized together. [OpenUtau.Core/Render/RenderPhrase.cs:15-40]()
*   **RenderMixdown**: The process of summing multiple track outputs into a final `WaveMix`. [OpenUtau.Core/Render/RenderEngine.cs:59-70]()

### IRenderer
The interface implemented by different synthesis backends.
*   **ClassicRenderer**: Orchestrates external UTAU resamplers and wavtools. [OpenUtau.Core/Render/IRenderer.cs]()
*   **DiffSingerRenderer**: A neural renderer using ONNX models for acoustic and vocoder stages. [OpenUtau.Core/DiffSinger/DiffSingerRenderer.cs:19-40]()

### Signal Chain
The audio processing graph used for playback and export.
*   **WaveMix**: Sums multiple `ISignalSource` inputs. [OpenUtau.Core/SignalChain/WaveMix.cs]()
*   **Fader**: Handles volume scaling and panning for a track. [OpenUtau.Core/SignalChain/Fader.cs]()
*   **MasterAdapter**: Adapts the internal signal chain to the `IAudioOutput` format. [OpenUtau.Core/PlaybackManager.cs:180-186]()

#### Data Flow: Natural Language to Code Entity
The following diagram maps high-level user actions to the underlying code entities during the rendering process.

```mermaid
graph TD
    UserAction["User clicks 'Play'"] --> PlaybackMgr["PlaybackManager.Play()"]
    PlaybackMgr --> RenderEng["RenderEngine.RenderProject()"]
    RenderEng --> ReqPrep["RenderEngine.PrepareRequests()"]
    ReqPrep --> PhraseGen["RenderPhrase.FromPart()"]
    PhraseGen --> Renderer["IRenderer.Render()"]
    Renderer --> DSRenderer["DiffSingerRenderer.InvokeDiffsinger()"]
    DSRenderer --> Onnx["Microsoft.ML.OnnxRuntime.InferenceSession"]
    Onnx --> WaveResult["float[] samples"]
    WaveResult --> WaveSrc["WaveSource"]
    WaveSrc --> Fader["Fader"]
    Fader --> MasterMix["WaveMix (Master)"]
```
Sources: [OpenUtau.Core/Render/RenderEngine.cs](), [OpenUtau.Core/PlaybackManager.cs](), [OpenUtau.Core/DiffSinger/DiffSingerRenderer.cs]()

---

## Phonemization System

### Phonemizer
A plugin responsible for converting lyrics (e.g., "hello") into phonetic symbols (e.g., "h", "e", "l", "o") based on the target singer's voicebank style.
*   **SyllableBasedPhonemizer**: A base class for phonemizers that process text syllable-by-syllable, common for VCCV or CVVC styles. [OpenUtau.Plugin.Builtin/EnglishVCCVPhonemizer.cs:24-38]()
*   **G2P (Grapheme-to-Phoneme)**: The subsystem that converts written characters to phonetic sounds using dictionaries or neural models. [OpenUtau.Core/G2p/G2pDictionary.cs]()

### Voicebank / Singer
The collection of audio samples and metadata used for synthesis.
*   **USinger**: The base class for all singer types. [OpenUtau.Core/Ustx/USinger.cs:15-30]()
*   **Oto**: An entry in a Classic UTAU voicebank defining how a sample is sliced (preutterance, overlap, etc.). [OpenUtau.Classic/VoiceBank.cs]()
*   **VoicebankLoader**: Discovers and parses voicebank configuration files like `character.txt` or `dsconfig.yaml`. [OpenUtau.Core/Classic/VoicebankLoader.cs:29-45]()

#### Data Flow: Voicebank Discovery
```mermaid
graph LR
    subgraph "Filesystem"
        CTXT["character.txt"]
        DSYG["dsconfig.yaml"]
        OTO["oto.ini"]
    end

    subgraph "Code Entity Space"
        VBLoader["VoicebankLoader.SearchAll()"]
        VBConfig["VoicebankConfig.Load()"]
        SingerMgr["SingerManager"]
        ClassicSinger["ClassicSinger"]
        DSSinger["DiffSingerSinger"]
    end

    CTXT --> VBLoader
    DSYG --> VBConfig
    VBLoader --> SingerMgr
    VBConfig --> DSSinger
    OTO --> ClassicSinger
```
Sources: [OpenUtau.Core/Classic/VoicebankLoader.cs](), [OpenUtau.Core/Ustx/USinger.cs](), [OpenUtau.Classic/VoiceBank.cs]()

---

## Command & Undo System

### DocManager
The singleton that manages the project state and the undo/redo stack. It implements the `ICmdSubscriber` pattern to notify UI and internal systems of changes. [OpenUtau.Core/DocManager.cs]()

### UCommand
The base class for all actions that modify the project.
*   **NoteCommands**: Commands for adding, deleting, or moving notes. [OpenUtau.Core/Commands/NoteCommands.cs]()
*   **ExpCommands**: Commands for modifying expression curves. [OpenUtau.Core/Commands/ExpCommands.cs]()
*   **UCommandGroup**: A container used to group multiple commands into a single undoable action. [OpenUtau/Views/NoteEditStates.cs:63-73]()

Sources: [OpenUtau.Core/DocManager.cs](), [OpenUtau.Core/Commands/NoteCommands.cs](), [OpenUtau/Views/NoteEditStates.cs]()

---

## UI Components (Avalonia MVVM)

### ViewModels
*   **NotesViewModel**: Manages the state of the Piano Roll, including zoom, scroll, and tool selection. [OpenUtau/ViewModels/NotesViewModel.cs:37-65]()
*   **PlaybackViewModel**: Bridges the `PlaybackManager` to the UI for transport controls. [OpenUtau/ViewModels/PlaybackViewModel.cs]()

### View States
OpenUtau uses a state pattern for mouse interactions in the editor.
*   **NoteEditState**: Base class for piano roll interactions. [OpenUtau/Views/NoteEditStates.cs:44-62]()
*   **NoteMoveEditState**: Handles the logic for dragging selected notes. [OpenUtau/Views/NoteEditStates.cs:141-157]()
*   **NoteSelectionEditState**: Handles the rectangular selection box logic. [OpenUtau/Views/NoteEditStates.cs:91-111]()

Sources: [OpenUtau/ViewModels/NotesViewModel.cs](), [OpenUtau/Views/NoteEditStates.cs]()

---

## Localization and Theming

### Strings.axaml
Avalonia `ResourceDictionary` files used for localization. These files contain key-value pairs where keys are identifiers (e.g., `button.apply`) and values are the localized strings.
*   **`Strings.axaml`**: The default English strings. [OpenUtau/Strings/Strings.axaml:5-66]()
*   **`Strings.ja-JP.axaml`**: Japanese localized strings. [OpenUtau/Strings/Strings.ja-JP.axaml:7-27]()
*   **`Strings.zh-CN.axaml`**: Simplified Chinese localized strings. [OpenUtau/Strings/Strings.zh-CN.axaml:8-32]()
*   **`Strings.ko-KR.axaml`**: Korean localized strings. [OpenUtau/Strings/Strings.ko-KR.axaml:8-27]()

### ThemeManager
A utility class responsible for managing the application's visual theme (e.g., Light, Dark). It loads and applies styles defined in XAML resource dictionaries.

Sources: [OpenUtau/Strings/Strings.axaml](), [OpenUtau/Strings/Strings.ja-JP.axaml](), [OpenUtau/Strings/Strings.zh-CN.axaml](), [OpenUtau/Strings/Strings.ko-KR.axaml]()

---

## Configuration and Preferences

### Preferences
A static class that manages user preferences and application settings. It loads and saves settings to a JSON file.
*   **`SerializablePreferences`**: An inner class defining all configurable properties, such as window sizes, undo limit, singer search paths, and UI theme. [OpenUtau.Core/Util/Preferences.cs:142-200]()
*   **`PathManager.Inst.PrefsFilePath`**: The file path where preferences are stored. [OpenUtau.Core/Util/Preferences.cs:22-23]()

### WindowSize
A helper class used within `SerializablePreferences` to store the dimensions and state of application windows. [OpenUtau.Core/Util/Preferences.cs:143]()

#### Preferences Loading and Saving
```mermaid
graph TD
    AppStartup["Application Startup"] --> LoadPrefs["Preferences.Load()"]
    LoadPrefs --> FileExistsCheck["File.Exists(PrefsFilePath)"]
    FileExistsCheck -- Yes --> ReadFile["File.ReadAllText(PrefsFilePath)"]
    ReadFile --> Deserialize["JsonConvert.DeserializeObject<SerializablePreferences>()"]
    Deserialize -- Success --> DefaultPrefs["Preferences.Default = deserialized object"]
    Deserialize -- Failure / File Not Found --> ResetPrefs["Preferences.Reset()"]
    ResetPrefs --> DefaultObject["new SerializablePreferences()"]
    DefaultObject --> SavePrefs["Preferences.Save()"]
    UserChange["User changes setting"] --> UpdateDefault["Preferences.Default.Property = value"]
    UpdateDefault --> SavePrefs
    SavePrefs --> WriteFile["File.WriteAllText(PrefsFilePath)"]
```
Sources: [OpenUtau.Core/Util/Preferences.cs:13-47](), [OpenUtau.Core/Util/Preferences.cs:102-130](), [OpenUtau.Core/Util/Preferences.cs:142-200]()
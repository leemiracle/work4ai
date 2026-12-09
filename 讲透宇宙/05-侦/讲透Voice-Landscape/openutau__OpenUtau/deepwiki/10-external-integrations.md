<!-- source: DeepWiki mcp.deepwiki.com · repo openutau/OpenUtau · page 10 External Integrations · fetched 2026-12-09 -->

# External Integrations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [OpenUtau.Core/Classic/ExeInstaller.cs](OpenUtau.Core/Classic/ExeInstaller.cs)
- [OpenUtau.Core/Classic/ToolsManager.cs](OpenUtau.Core/Classic/ToolsManager.cs)
- [OpenUtau.Core/ThirdParty/F0Smoother.cs](OpenUtau.Core/ThirdParty/F0Smoother.cs)
- [OpenUtau.Core/Util/Base64.cs](OpenUtau.Core/Util/Base64.cs)
- [OpenUtau.Core/Util/ProcessRunner.cs](OpenUtau.Core/Util/ProcessRunner.cs)
- [OpenUtau.Core/Voicevox/Phonemizers/SimpleVoicevoxPhonemizer.cs](OpenUtau.Core/Voicevox/Phonemizers/SimpleVoicevoxPhonemizer.cs)
- [OpenUtau.Core/Voicevox/Phonemizers/VoicevoxPhonemizer.cs](OpenUtau.Core/Voicevox/Phonemizers/VoicevoxPhonemizer.cs)
- [OpenUtau.Core/Voicevox/VoicevoxClient.cs](OpenUtau.Core/Voicevox/VoicevoxClient.cs)
- [OpenUtau.Core/Voicevox/VoicevoxConfig.cs](OpenUtau.Core/Voicevox/VoicevoxConfig.cs)
- [OpenUtau.Core/Voicevox/VoicevoxRenderer.cs](OpenUtau.Core/Voicevox/VoicevoxRenderer.cs)
- [OpenUtau.Core/Voicevox/VoicevoxSinger.cs](OpenUtau.Core/Voicevox/VoicevoxSinger.cs)
- [OpenUtau.Core/Voicevox/VoicevoxUtils.cs](OpenUtau.Core/Voicevox/VoicevoxUtils.cs)
- [OpenUtau.Plugin.Builtin/SimpleVoicevoxENtoJAPhonemizer.cs](OpenUtau.Plugin.Builtin/SimpleVoicevoxENtoJAPhonemizer.cs)
- [OpenUtau.Test/Core/Util/Base64Test.cs](OpenUtau.Test/Core/Util/Base64Test.cs)
- [OpenUtau/Integrations/VLabelerClient.cs](OpenUtau/Integrations/VLabelerClient.cs)
- [OpenUtau/ViewModels/ExeSetupViewModel.cs](OpenUtau/ViewModels/ExeSetupViewModel.cs)
- [OpenUtau/Views/ExeSetupDialog.axaml](OpenUtau/Views/ExeSetupDialog.axaml)
- [OpenUtau/Views/ExeSetupDialog.axaml.cs](OpenUtau/Views/ExeSetupDialog.axaml.cs)
- [OpenUtau/Views/NoteDefaultsDialog.axaml.cs](OpenUtau/Views/NoteDefaultsDialog.axaml.cs)
- [OpenUtau/Views/PhoneticAssistant.axaml](OpenUtau/Views/PhoneticAssistant.axaml)
- [OpenUtau/Views/SliderDialog.axaml](OpenUtau/Views/SliderDialog.axaml)
- [OpenUtau/Views/TimeSignatureDialog.axaml](OpenUtau/Views/TimeSignatureDialog.axaml)

</details>



OpenUtau integrates with several external ecosystems to extend its functionality, including specialized OTO editors, Windows-legacy audio tools via compatibility layers, and modern HTTP-based synthesis engines.

## vLabeler Integration

OpenUtau provides a deep integration with **vLabeler**, a modern cross-platform trace-based labeling tool. This integration allows users to jump directly from a phoneme in OpenUtau to the corresponding entry in vLabeler for precise OTO adjustment.

### Implementation Details
The integration is managed by the `VLabelerClient` class, which implements a singleton pattern to handle communication via **NetMQ** (a C# port of ZeroMQ) [OpenUtau/Integrations/VLabelerClient.cs:16-16]().

*   **Communication Protocol**: Uses `RequestSocket` on `tcp://localhost:32342` [OpenUtau/Integrations/VLabelerClient.cs:87-88]().
*   **Process Management**: The client checks for a running instance via a `HeartbeatRequest`. If not found, it attempts to start vLabeler using the path defined in `Preferences.Default.VLabelerPath` [OpenUtau/Integrations/VLabelerClient.cs:132-133]().
*   **Data Flow**:
    1.  User triggers "Edit with vLabeler" on a singer or specific OTO.
    2.  `GotoOto` is called [OpenUtau/Integrations/VLabelerClient.cs:160-160]().
    3.  A `OpenOrCreateRequest` is sent, containing the project file path (usually `_vlabeler.lbp` within the singer folder) and `newProjectArgs` [OpenUtau/Integrations/VLabelerClient.cs:103-113]().
    4.  If a specific OTO is selected, `gotoEntryByName` is populated with the OTO set and alias [OpenUtau/Integrations/VLabelerClient.cs:114-116]().

### vLabeler Interaction Diagram

| Entity | Code Identifier | Role |
| :--- | :--- | :--- |
| **Client Manager** | `VLabelerClient` | Manages ZeroMQ socket and process lifecycle. |
| **Request Object** | `OpenOrCreateRequest` | JSON structure for project initialization/navigation. |
| **Target Entry** | `GotoEntryByName` | Identifies specific OTO via `parentFolderName` and `entryName`. |

```mermaid
graph TD
    subgraph "OpenUtau Space"
        A["DocManager"] -- "Trigger" --> B["VLabelerClient.Inst.GotoOto"]
        B -- "JSON over NetMQ" --> C["RequestSocket (Port 32342)"]
    end
    subgraph "External Process"
        C -- "TCP" --> D["vLabeler Instance"]
        D -- "Heartbeat Response" --> C
    end
    B -- "If Missing" --> E["OS.AppExists / Process.Start"]
```
Sources: [OpenUtau/Integrations/VLabelerClient.cs:16-170](), [OpenUtau.Core/Util/OS.cs:50-56]()

---

## Windows Tool Compatibility (Wine)

OpenUtau supports running legacy Windows-based resamplers and wavtools on macOS and Linux using **Wine**.

### ExeSetupDialog and Installation
When a user attempts to use an `.exe` tool on a non-Windows platform, OpenUtau utilizes `ExeSetupDialog` to facilitate installation and configuration.

*   **Platform Detection**: Uses `OS.IsMacOS()` and `OS.IsLinux()` to determine if compatibility layers are required [OpenUtau.Core/Util/OS.cs:9-10]().
*   **Wine Recommendation**: On macOS, the dialog specifically suggests installing `wine-crossover` via Homebrew [OpenUtau/Views/ExeSetupDialog.axaml:16-17]().
*   **Execution**: External tools are invoked via `ProcessRunner`. On non-Windows systems, the command is prefixed with `wine` if the target is an executable. The `ProcessRunner.Run` method handles the execution of external processes, including setting environment variables and redirecting output [OpenUtau.Core/Util/ProcessRunner.cs:10-55]().

### ExeSetupDialog Workflow
The `ExeSetupDialog` provides buttons to install an executable as either a resampler or a wavtool.

```mermaid
graph TD
    A[User Clicks "Install Exe"] --> B{OS Type?};
    B -- macOS --> C[Display Homebrew Wine-Crossover Suggestion];
    B -- Linux/Windows --> D[Proceed to File Selection];
    C --> D;
    D --> E[User Selects .exe File];
    E -- "Install as Resampler" --> F[ExeInstaller.SetResamplerPath];
    E -- "Install as Wavtool" --> G[ExeInstaller.SetWavtoolPath];
    F --> H[Update Preferences];
    G --> H;
```
Sources: [OpenUtau/Views/ExeSetupDialog.axaml:1-32](), [OpenUtau/Views/ExeSetupDialog.axaml.cs:1-30](), [OpenUtau.Core/Classic/ExeInstaller.cs:1-30](), [OpenUtau.Core/Util/OS.cs:7-12](), [OpenUtau.Core/Util/ProcessRunner.cs:10-55]()

---

## Voicevox Integration

OpenUtau integrates with the **VOICEVOX** engine via its REST API, allowing OpenUtau to act as a frontend for Voicevox's neural synthesis.

### Architecture and Data Flow
The integration consists of a custom renderer (`VoicevoxRenderer`), a singer type (`VoicevoxSinger`), and an HTTP client (`VoicevoxClient`).

1.  **Discovery**: `VoicevoxConfig.Load` queries `/engine_manifest` and `/singers` from the local Voicevox engine (defaulting to `127.0.0.1:50021`) [OpenUtau.Core/Voicevox/VoicevoxConfig.cs:36-52](), [OpenUtau.Core/Voicevox/VoicevoxClient.cs:54-54]().
2.  **Singer Representation**: `VoicevoxSinger` maps Voicevox "Styles" to OpenUtau `USubbank`s [OpenUtau.Core/Voicevox/VoicevoxSinger.cs:108-124](). It also loads phoneme lists from `VoicevoxUtils.phoneme_List` [OpenUtau.Core/Voicevox/VoicevoxSinger.cs:85-96]().
3.  **Phonemization**: `VoicevoxPhonemizer` converts lyrics into Voicevox-compatible phoneme sequences. It can query the engine for "base" synthesis to determine timing [OpenUtau.Core/Voicevox/Phonemizers/VoicevoxPhonemizer.cs:44-60](). The `SimpleVoicevoxPhonemizer` provides a simpler, direct mapping of lyrics to phonemes [OpenUtau.Core/Voicevox/Phonemizers/SimpleVoicevoxPhonemizer.cs:28-38]().
4.  **Rendering**: `VoicevoxRenderer` prepares `VoicevoxSynthParams` (including F0 and volume curves) and sends a POST request to `/frame_synthesis` [OpenUtau.Core/Voicevox/VoicevoxRenderer.cs:78-121](). It also applies F0 smoothing using `F0Smoother` [OpenUtau.Core/Voicevox/VoicevoxRenderer.cs:132-132]().

### Voicevox System Diagram

```mermaid
graph LR
    subgraph "OpenUtau Core"
        V_S["VoicevoxSinger"] -- "Load" --> V_C["VoicevoxConfig"]
        V_R["VoicevoxRenderer"] -- "POST /frame_synthesis" --> V_CLI["VoicevoxClient"]
        V_P["VoicevoxPhonemizer"] -- "Pre-query" --> V_CLI
        V_R -- "F0 Smoothing" --> F0S["F0Smoother"]
    end
    subgraph "VOICEVOX Engine (Localhost:50021)"
        V_CLI -- "HTTP/JSON" --> API["REST API"]
        API -- "WAV Data" --> V_CLI
    end
```

### Key Components

| Class | File | Responsibility |
| :--- | :--- | :--- |
| `VoicevoxClient` | [OpenUtau.Core/Voicevox/VoicevoxClient.cs:9-9]() | Wraps `HttpClient` for synchronous-like communication with the engine. Handles request URL construction and response parsing [OpenUtau.Core/Voicevox/VoicevoxClient.cs:10-48](). |
| `VoicevoxRenderer` | [OpenUtau.Core/Voicevox/VoicevoxRenderer.cs:22-22]() | Converts `RenderPhrase` curves (PITD, VOLC, SMOC, REPM, DUCM) into `VoicevoxSynthParams` [OpenUtau.Core/Voicevox/VoicevoxRenderer.cs:30-39](). |
| `VoicevoxUtils` | [OpenUtau.Core/Voicevox/VoicevoxUtils.cs:161-161]() | Contains constants like `fps` (93.75) and phonetic mapping tables (`phoneme_List`, `dic`) [OpenUtau.Core/Voicevox/VoicevoxUtils.cs:177-181](). Provides utilities for sampling curves and converting notes to Voicevox queries [OpenUtau.Core/Voicevox/VoicevoxUtils.cs:84-97](), [OpenUtau.Core/Voicevox/VoicevoxUtils.cs:190-200](). |
| `VoicevoxNote` | [OpenUtau.Core/Voicevox/VoicevoxUtils.cs:23-23]() | Intermediate data structure for note timing, duration, and tone used in Voicevox queries. |
| `VoicevoxSynthParams` | [OpenUtau.Core/Voicevox/VoicevoxUtils.cs:41-41]() | Data structure holding F0, volume, and phoneme frame lengths for Voicevox synthesis requests. |
| `F0Smoother` | [OpenUtau.Core/ThirdParty/F0Smoother.cs:20-20]() | Provides methods to repair sudden zero F0 values and smooth jaggy F0 curves, based on SimpleEnunu's implementation [OpenUtau.Core/ThirdParty/F0Smoother.cs:34-103](). |

Sources: [OpenUtau.Core/Voicevox/VoicevoxRenderer.cs:22-132](), [OpenUtau.Core/Voicevox/VoicevoxClient.cs:9-61](), [OpenUtau.Core/Voicevox/VoicevoxConfig.cs:18-110](), [OpenUtau.Core/Voicevox/VoicevoxUtils.cs:1-260](), [OpenUtau.Core/Voicevox/Phonemizers/VoicevoxPhonemizer.cs:1-108](), [OpenUtau.Core/Voicevox/Phonemizers/SimpleVoicevoxPhonemizer.cs:1-43](), [OpenUtau.Core/ThirdParty/F0Smoother.cs:1-170]()

---

## ONNX Runtime Integration

OpenUtau utilizes the **ONNX Runtime** for various neural-based tasks, including DiffSinger rendering and G2P.

### Device Selection and Optimization
The `Onnx` utility class manages hardware acceleration across different operating systems:
*   **Windows**: Supports `DirectML` for GPU acceleration [OpenUtau.Core/Util/Onnx.cs:106-113]().
*   **macOS**: Supports `CoreML`. The implementation attempts to enable subgraphs but provides a fallback to default settings if validation fails [OpenUtau.Core/Util/Onnx.cs:114-124](), [OpenUtau.Core/Util/Onnx.cs:155-160]().
*   **Android**: Supports `NNAPI` [OpenUtau.Core/Util/Onnx.cs:125-127]().

### Session Management
`InferenceSession` objects are created via `getInferenceSession`, which respects user preferences stored in `Preferences.Default.OnnxRunner` [OpenUtau.Core/Util/Onnx.cs:98-105](), [OpenUtau.Core/Util/Onnx.cs:132-164]().

Sources: [OpenUtau.Core/Util/Onnx.cs:24-165]()

---


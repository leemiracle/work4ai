<!-- source: DeepWiki mcp.deepwiki.com · repo ggml-org/Llama-Windows · page 7 Glossary · fetched 2026-11-18 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/release.yml](.github/workflows/release.yml)
- [App.xaml.cs](App.xaml.cs)
- [Assets/llama-white.ico](Assets/llama-white.ico)
- [GlobalHotkey.cs](GlobalHotkey.cs)
- [LlamaApp.HuggingFace/Catalog.cs](LlamaApp.HuggingFace/Catalog.cs)
- [LlamaApp.LlamaCpp.Tests/LlamaManagerPidFileTests.cs](LlamaApp.LlamaCpp.Tests/LlamaManagerPidFileTests.cs)
- [LlamaApp.LlamaCpp/LlamaManager.cs](LlamaApp.LlamaCpp/LlamaManager.cs)
- [LlamaApp.Tests/CatalogTests.cs](LlamaApp.Tests/CatalogTests.cs)
- [LlamaApp.Tests/DownloadProgressPresentationTests.cs](LlamaApp.Tests/DownloadProgressPresentationTests.cs)
- [LlamaApp.Tests/ModelItemStateMachineTests.cs](LlamaApp.Tests/ModelItemStateMachineTests.cs)
- [LlamaApp.csproj](LlamaApp.csproj)
- [LlamaApp.sln](LlamaApp.sln)
- [Package.appxmanifest](Package.appxmanifest)
- [README.md](README.md)
- [TrayIconManager.cs](TrayIconManager.cs)
- [Views/DownloadProgressPresentation.cs](Views/DownloadProgressPresentation.cs)
- [Views/ModelItem.cs](Views/ModelItem.cs)
- [docs/store-publishing.md](docs/store-publishing.md)

</details>



## Purpose and Scope
This wiki page provides formal technical definitions for codebase-specific terms, architectural concepts, configuration primitives, and protocol types used across `LlamaApp`, `LlamaApp.LlamaCpp`, and `LlamaApp.HuggingFace`. Each entry maps high-level product terminology to its underlying classes, methods, manifest entries, and execution flows within the repository.

---

## Runtime and Execution Terms

### PID File
A tracking file written immediately after spawn by a managed server instance to record its operating system process ID (`PID`). The codebase stores this file at `%LOCALAPPDATA%\Llama\.llama.pid` [LlamaApp.LlamaCpp/LlamaManager.cs:32-35](). 
* **Implementation & Lifecycle:** When `LlamaManager` spawns a managed `llama.exe` server, it serializes the process ID into the PID file. Upon subsequent application launches, the runtime inspects this file to determine if a pre-existing server is still running. If an app crash occurs, the next instance reads the PID file to identify, adopt, or gracefully terminate the lingering server process during teardown via `StopServer()`. Servers started outside the application framework do not produce a PID file and are left unmanaged.

### Managed vs. External Origin
Classification of the underlying `llama.exe` binary execution path. 
* **Implementation:** The application resolves the executable using a `which`-style PATH lookup (`FindOnPath`) [LlamaApp.LlamaCpp/LlamaManager.cs:18-20](). Hits resolving directly beneath the installer target path (`%LOCALAPPDATA%\Microsoft\WindowsApps`) are classified as **managed**, granting the application authority to update, supervise, or clean up associated artifacts [LlamaApp.LlamaCpp/LlamaManager.cs:20-23](). Hits resolving to any other location on the user's system PATH are categorized as **external**, signaling an independent user-maintained installation that the runtime leaves untouched [LlamaApp.LlamaCpp/LlamaManager.cs:20-23]().

### Router Mode
An operating mode for the local llama server governed by the `--models-max` launch argument. 
* **Implementation:** Configured via `Settings.MaxLoadedModels`, router mode dictates whether the server runs as a single-model daemon or a multi-model router. Setting this parameter to `0` leaves model capacity unlimited, while any positive integer caps the number of concurrent child model servers spawned simultaneously by the daemon.

### Sleeping State (Idle Unload)
A memory conservation feature that unloads inactive models from system memory after a specified duration of query inactivity.
* **Implementation:** Managed by `--sleep-idle-seconds` and tied to `Settings.IdleUnloadSeconds`. Valid timeout configurations range from immediate unloads to hours, or `-1` to disable idle unloads entirely. When a model enters this sleeping state, its metadata remains visible in the model list (`MainWindow`), and subsequent incoming REST requests trigger a transparent, automatic wake-and-reload cycle.

### SSE (Server-Sent Events)
A unidirectional transport protocol used for real-time text generation streaming and progress notification loops.
* **Implementation:** The client consumes HTTP endpoints via streaming HTTP responses [Views/DownloadProgressPresentation.cs:1-77](). In both chat streaming (via `WebView2` and the local server REST API) and model download progress tracking (`DownloadModelAsync`), chunks are parsed line-by-line as data streams, updating UI view-models incrementally without blocking the main UI dispatcher thread.

### RID (Runtime Identifier)
The target platform moniker used by the .NET build system to specify target operating systems and CPU architectures.
* **Implementation:** Declared in `LlamaApp.csproj` (`win-x86`, `win-x64`, `win-arm64`) to govern self-contained publishing behavior and native binary alignment [LlamaApp.csproj:51-73](). It ensures that WinUI 3 apphost executables match the concrete native platform capabilities of the host system [LlamaApp.csproj:74-82]().

### Trim Analysis
The process of statically analyzing managed assemblies to remove unused IL code during publishing.
* **Implementation:** Configured in project publishing profiles to strip dead code paths from third-party dependencies while preserving WinUI 3 reflection metadata required by XAML type parsers and JSON source-generation serializers.

---

### Diagram: Runtime & Server Architecture
The following diagram maps natural-language runtime concepts to their concrete classes and entry points in the codebase.

```mermaid
graph TD
    A["UserAction"] --> B["LlamaManager.Initialize"]
    B --> C["LlamaManager.Shared"]
    C --> D["FindOnPath"]
    D --> E{"Managed or External?"}
    E -->|Managed| F["WritePidFile"]
    F --> G["StoreAtLocalAppData"]
    E -->|External| H["LeaveExternalBinaryIntact"]
    C --> I["Settings.MaxLoadedModels"]
    I --> J["ApplyRouterModeArg"]
    C --> K["Settings.IdleUnloadSeconds"]
    K --> L["ApplySleepIdleArg"]

    subgraph "Code Entity Space"
        B
        C
        D
        F
        I
        K
    end
```
Sources: [LlamaApp.LlamaCpp/LlamaManager.cs:39-77]()

---

## Architecture and App Lifecycle

### Flyout
The primary application user interface shell, taking the form of a borderless, system-tray-anchored floating window.
* **Implementation:** Implemented in `Views/MainWindow.xaml.cs`. The window avoids top-level taskbar representation by applying extended Win32 window styles (`WS_EX_TOOLWINDOW`). It opens exclusively in response to left-click events from `TrayIconManager` [TrayIconManager.cs:74-105]() and auto-hides upon losing focus.

### Handoff
The mechanism for forwarding activation arguments from secondary app instances to the primary running instance.
* **Implementation:** Enforced via single-instance detection in the application bootstrap (`App.xaml.cs`) [App.xaml.cs:82-120](). When a second process launches due to a shell interaction (such as file association opening or protocol activation), it detects the primary instance using app lifecycle APIs, transfers its activation payload, and exits, allowing the primary instance to handle the request.

### Mica Backdrop
A modern Windows 11 system material providing a subtle, theme-aware desktop wallpaper tint to window backgrounds.
* **Implementation:** Declared declaratively in XAML windows via `<MicaBackdrop Kind="Base" />`. It renders high-performance translucent acrylic surfaces behind transparent navigation panes and container cards.

### Deep Link
A custom URI scheme activation pattern allowing external applications or web pages to trigger specific actions within the app.
* **Implementation:** Registered in `Package.appxmanifest` under the `windows.protocol` extension (`llama://`) [Package.appxmanifest:90-94](). Supported routes include `llama://chat?prompt=...` (which pre-fills the overlay chat composer) and `llama://model/<id>` (which validates and loads server-known models).

### Share Target
A Windows shell contract enabling users to share files, text, or bitmaps from other desktop apps directly into Llama.
* **Implementation:** Declared in `Package.appxmanifest` via the `windows.shareTarget` extension [Package.appxmanifest:72-84](). It accepts `Text`, `Bitmap`, and `StorageItems` data formats, routing shared `.gguf` files into the model import pipeline and text/images directly into the WebView2 chat interface [Package.appxmanifest:74-83]().

### MSIX Bundle
A packaging format for bundling multi-architecture app packages and resource packages into a single container.
* **Implementation:** Explicitly disabled in project files via `<AppxBundle>Never</AppxBundle>` [LlamaApp.csproj:69-70](). This prevents MakePri from splitting multi-scale branding assets into separate resource packages, ensuring that standalone `.msix` builds contain all required assets inline [LlamaApp.csproj:63-68](). Released artifacts are bundled via `MakeAppx.exe` in release pipelines [.github/workflows/release.yml:83-122]().

Sources: [Package.appxmanifest:72-94](), [LlamaApp.csproj:63-70](), [.github/workflows/release.yml:83-122](), [TrayIconManager.cs:74-105]()

---

## Model and Catalog Terms

### GGUF
The standard binary file format designed by the llama.cpp ecosystem for storing quantised tensor weights and model metadata.
* **Implementation:** Parsed via `GgufFile` and `GgufMetadata` readers. Local model imports accept `.gguf` files, validate their header structures, extract parameter counts and quantization labels, and stage them in the managed models directory [LlamaApp.LlamaCpp/LlamaManager.cs:116-130]().

### Catalog Family
A top-level grouping construct representing a distinct model architecture series within the remote model catalog.
* **Implementation:** Defined in `Catalog.cs` and `CatalogFamily` DTOs [LlamaApp.HuggingFace/Catalog.cs:48-90](). Families aggregate multi-parameter sizes (e.g., 7B, 13B) and quantization builds into a nested hierarchy that powers the "Browse more" section of the main window.

### Enrolled Folder
A user-designated local directory monitored by the application for external `.gguf` files.
* **Implementation:** Supervised by `EnrolledFolderWatcher` and `EnrolledFolderScanner`. Files discovered within enrolled directories are dynamically ingested into the local model registry without requiring a full manual import operation.

### Snapshot
A versioned representation of a downloaded model artifact inside the local Hugging Face cache structure.
* **Implementation:** Managed by `MissingSnapshotTracker` to track synchronization states between disk storage and server-reported models, managing hysteresis when files are deleted externally.

### Draft Head
A lightweight auxiliary model component used in speculative decoding configurations to accelerate token generation.
* **Implementation:** Configured via preset templates where a smaller draft model predicts token sequences that the primary model verifies in parallel.

### Spec-type
The specifier indicating the speculative decoding algorithm variant employed during runtime inference execution.
* **Implementation:** Mapped in preset configuration files (`model-context-presets.ini`) to select specific draft verification strategies supported by the llama.cpp server backend.

### Models Preset INI
A configuration file (`model-context-presets.ini`) used to supply pre-tuned context sizes, slot parameters, and speculative decoding arguments to the server.
* **Implementation:** Dynamically generated and sanitized by runtime preset builders to ensure command-line argument limits are respected when launching models with complex profiles.

### Negative Cache Entry
A caching optimization pattern used to record failed remote lookups or failed model fetches.
* **Implementation:** Prevents repeated hammering of the Hugging Face Hub API or local disk scanners when a search query or file read returns a definitive validation error or 404 response.

---

### Diagram: Model & Catalog Management Pipeline
The following diagram maps model and catalog terms to their corresponding classes and UI components.

```mermaid
graph TD
    A["Remote Catalog URL"] --> B["Catalog.FetchFamiliesAsync"]
    B --> C["CatalogFamily DTOs"]
    C --> D["Catalog.Flatten"]
    D --> E["Repository Records"]
    E --> F["ModelItem View-Model"]
    F --> G["Quant Chip & Row Display"]
    H[".gguf File on Disk"] --> I["GgufFile Parser"]
    I --> J["LocalModelImport"]
    J --> K["SharedLlamaDir Models Dir"]
    K --> L["LlamaManager GET /models"]

    subgraph "Code Entity Space"
        B
        D
        F
        I
        J
        L
    end
```
Sources: [LlamaApp.HuggingFace/Catalog.cs:25-42](), [Views/ModelItem.cs:15-103](), [LlamaApp.LlamaCpp/LlamaManager.cs:116-130]()

---

## User Interface and Presentation Terms

### Quant Chip
A compact visual badge displayed alongside a model's name to indicate its quantization format (e.g., `Q4_K_M`, `IQ4_NL`).
* **Implementation:** Implemented within `ModelItem` [Views/ModelItem.cs:72-106]() and rendered via XAML data templates in `MainWindow.xaml`. It separates quantization parameters from the core display name for cleaner multi-quant distinction.

### Context Ladder
A UI hierarchy component allowing users to step through available context window limits (e.g., 2K, 4K, 8K, 16K, 32K) for a loaded model.
* **Implementation:** Bound to model details view-models (`ModelItemDetailsViewModel`), translating context selection choices into server-side context parameter flags (`--ctx-size`).

### Hardware Fit Level
An analytical categorization determining whether a given model configuration fits within available system RAM and VRAM resources.
* **Implementation:** Computed by `HardwareFitHeuristic` and `ModelMemoryEstimator`. It evaluates system memory limits (`SystemMemory`), context size estimates (`ContextMemoryEstimate`), and device capabilities to assign a fit status, generating warning notes when models exceed hardware thresholds [Views/ModelItem.cs:141-157]().

### DPAPI Secret
A cryptographically protected credential secured using Windows Data Protection API (DPAPI).
* **Implementation:** Used in `Settings.cs` to secure sensitive values such as Hugging Face access tokens (`ProtectedHuggingFaceToken`) and server API keys (`ProtectedServerApiKey`). Secrets are bound to the specific user account and machine identity, ensuring plaintext credentials never persist unencrypted in `settings.json`.

Sources: [Views/ModelItem.cs:72-157]()
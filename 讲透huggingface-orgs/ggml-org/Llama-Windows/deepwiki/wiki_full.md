# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [App.xaml.cs](App.xaml.cs)
- [LlamaApp.HuggingFace/Catalog.cs](LlamaApp.HuggingFace/Catalog.cs)
- [LlamaApp.LlamaCpp/LlamaManager.cs](LlamaApp.LlamaCpp/LlamaManager.cs)
- [LlamaApp.Tests/CatalogTests.cs](LlamaApp.Tests/CatalogTests.cs)
- [README.md](README.md)
- [Views/MainWindow.xaml](Views/MainWindow.xaml)
- [Views/MainWindow.xaml.cs](Views/MainWindow.xaml.cs)

</details>



## Purpose and Scope
Llama for Windows is a tray-only WinUI 3 desktop application that wraps and supervises a local `llama.cpp` inference server (`llama.exe`) [README.md:3-20](). It provides zero-setup binary discovery via `LlamaManager`, model browsing and downloading from the Hugging Face Hub via `Catalog`, context-length and quantization management via GGUF headers, and a spotlight chat overlay (`Alt+Space`) backed by a WebView2 chat interface [README.md:3-20](), [LlamaApp.LlamaCpp/LlamaManager.cs:11-38](), [LlamaApp.HuggingFace/Catalog.cs:8-16](). 

This parent page summarizes the overarching architecture and points to dedicated child pages for detailed exploration of the codebase.

Sources: [README.md:3-20](), [LlamaApp.LlamaCpp/LlamaManager.cs:11-38](), [LlamaApp.HuggingFace/Catalog.cs:8-16]()

---

## System Architecture Overview

The system is split into a modular .NET 10 solution containing the main WinUI 3 shell (`MainWindow`), a protocol/runtime supervisor (`LlamaManager`), a catalog/hub client (`Catalog`), and bootstrap/lifecycle management (`App`) [README.md:5-20](), [LlamaApp.LlamaCpp/LlamaManager.cs:39-40](), [Views/MainWindow.xaml.cs:24-25](), [App.xaml.cs:6-12]().

### Diagram: System Component Architecture to Code Entities
```mermaid
graph TD
    UI["WinUI 3 Shell (Views/MainWindow.xaml.cs)"] --> Manager["Server Supervisor (LlamaApp.Llama/LlamaManager.cs)"]
    Manager --> Process["Local llama.cpp Server (llama.exe)"]
    UI --> Hub["Catalog & Hub Client (LlamaApp.HuggingFace/Catalog.cs)"]
    Hub --> HF["Hugging Face Hub API"]
    Manager --> AppBootstrap["Application Bootstrap (App.xaml.cs)"]
```
Sources: [README.md:5-20](), [LlamaApp.LlamaCpp/LlamaManager.cs:39-40](), [Views/MainWindow.xaml.cs:24-25](), [App.xaml.cs:6-12]()

---

## Application Activation & Control Flow

The entry point delegates initialization to `App.OnLaunched` in `App.xaml.cs`, handling single-instance detection, handoff payloads, and activating the tray flyout shell (`MainWindow`).

### Diagram: Activation and Bootstrap Flow
```mermaid
graph TD
    Entry["Process Launch (App.xaml.cs)"] --> SingleInstance["Single-Instance Check (AppInstance.FindOrRegisterForKey)"]
    SingleInstance -->|Secondary Instance| Handoff["Instance Handoff (InstanceHandoff.Signal)"]
    SingleInstance -->|Primary Instance| Init["Bootstrap Logging & Dispatcher (App.OnLaunched)"]
    Init --> Shell["Tray Shell Startup (MainWindow.xaml.cs)"]
    Shell --> Supervisor["Runtime Supervision (LlamaManager.EnsureLlamaOrDownloadAsync)"]
```
Sources: [App.xaml.cs:33-130](), [Views/MainWindow.xaml.cs:24-25](), [LlamaApp.LlamaCpp/LlamaManager.cs:25-30]()

---

## 1.1. Solution Layout and Getting Started

The codebase is organized into multiple projects targeting .NET 10 under a Windows-only MSIX packaging structure [README.md:44-58](). The solution relies on specific platform configurations (`x86`, `x64`, `ARM64`) rather than `Any CPU` for executable projects due to WinUI 3 and MSIX apphost requirements [README.md:46-54](). 

For full details on project responsibilities (`LlamaApp`, `LlamaApp.Common`, `LlamaApp.LlamaCpp`, `LlamaApp.HuggingFace`, and test suites), build instructions, and local development setup, see [Solution Layout and Getting Started](#1.1).

Sources: [README.md:44-89]()

---

## 1.2. Application Lifecycle and Activation

The application starts via bootstrap logic in `App.xaml.cs`, ensuring single-instance execution, managing protocol deep links (`llama://`), handling file associations (`.gguf` Open With handlers), registering global hotkeys (`Alt+Space` for the spotlight overlay), and managing startup registration and localized logging [README.md:15-24](), [App.xaml.cs:75-130]().

For detailed information on instance handoff, shell integration, and activation flows, see [Application Lifecycle and Activation](#1.2).

Sources: [README.md:15-24](), [App.xaml.cs:75-130]()

---

# Page: Solution Layout and Getting Started

# Solution Layout and Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Assets/llama-white.svg](Assets/llama-white.svg)
- [Directory.Build.targets](Directory.Build.targets)
- [LlamaApp.Common/LlamaApp.Common.csproj](LlamaApp.Common/LlamaApp.Common.csproj)
- [LlamaApp.HuggingFace/LlamaApp.HuggingFace.csproj](LlamaApp.HuggingFace/LlamaApp.HuggingFace.csproj)
- [LlamaApp.Tests/packages.lock.json](LlamaApp.Tests/packages.lock.json)
- [LlamaApp.slnx](LlamaApp.slnx)
- [global.json](global.json)
- [packages.lock.json](packages.lock.json)

</details>



## Purpose and Scope
This page details the structural layout of the `Llama-Windows` codebase, defining the solution architecture, project responsibilities, build requirements (.NET 10 SDK), dependency lock files, build targets (`Directory.Build.targets`), and instructions for local development and execution.

Sources: [global.json:1-6](), [LlamaApp.slnx:1-38]()

---

## Solution Structure and Project Layout
The codebase is organized as a multi-project solution defined in modern XML solution format (`LlamaApp.slnx`) [LlamaApp.slnx:1-38](). The solution restricts architectures to concrete Windows platforms (`x86`, `x64`, `ARM64`) rather than `Any CPU` because packaged MSIX applications with an app host executable cannot be processor-architecture neutral [LlamaApp.slnx:2-11]().

The following diagram maps natural language system components to their corresponding code projects:

```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Tray Application & WinUI 3 UI"] --> B["llama.cpp Runtime Manager"]
        B --> C["Hugging Face Hub Integration"]
        A --> D["Shared Utilities & DPAPI"]
    end

    subgraph "Code Entity Space"
        F["LlamaApp.csproj"] --> G["LlamaApp.LlamaCpp.csproj"]
        G --> H["LlamaApp.HuggingFace.csproj"]
        F --> J["LlamaApp.Common.csproj"]
    end

    A -.-> F
    B -.-> G
    C -.-> H
    D -.-> J
```
*Figure 1: Mapping system concepts to project files.*

Sources: [LlamaApp.slnx:1-38]()

### Project Summary
* **`LlamaApp`**: The primary WinUI 3 desktop application project (`LlamaApp.csproj`) [LlamaApp.slnx:20-25](). Manages the system tray icon, window chrome, spotlight overlay, WebView2 integration, and overall application lifecycle.
* **`LlamaApp.Common`**: Shared infrastructure library (`LlamaApp.Common/LlamaApp.Common.csproj`). Implements cross-cutting utilities and data protection via Windows DPAPI (`System.Security.Cryptography.ProtectedData`) [LlamaApp.Common/LlamaApp.Common.csproj:1-14]().
* **`LlamaApp.LlamaCpp`**: Runtime supervisor library (`LlamaApp.LlamaCpp/LlamaApp.LlamaCpp.csproj`) [LlamaApp.slnx:29-31](). Handles binary discovery, process lifecycle supervision for `llama.exe`, argument policies, and preset rendering.
* **`LlamaApp.HuggingFace`**: Hub client library (`LlamaApp.HuggingFace/LlamaApp.HuggingFace.csproj`) [LlamaApp.HuggingFace/LlamaApp.HuggingFace.csproj:1-13](). Handles repository file trees, searches, and remote API queries, referencing `LlamaApp.Common` [LlamaApp.HuggingFace/LlamaApp.HuggingFace.csproj:10-12]().
* **Test Projects**: 
  * `LlamaApp.LlamaCpp.Tests` (`LlamaApp.LlamaCpp.Tests/LlamaApp.LlamaCpp.Tests.csproj`) [LlamaApp.slnx:32-32](): Protocol, argument parsing, preset rendering, and PID file safety tests.
  * `LlamaApp.Tests` (`LlamaApp.Tests/LlamaApp.Tests.csproj`) [LlamaApp.slnx:33-33](): Presentation logic, helper utilities, and settings serialization tests.

Sources: [LlamaApp.slnx:1-38](), [LlamaApp.Common/LlamaApp.Common.csproj:1-14](), [LlamaApp.HuggingFace/LlamaApp.HuggingFace.csproj:1-13]()

---

## SDK, Build Environment, and `global.json`
The repository enforces the .NET 10 SDK via `global.json`, which pins the SDK version to `10.0.0` with a `latestMajor` roll-forward policy while disallowing prerelease SDKs by default [global.json:1-6](). 

```mermaid
graph TD
    A["Developer CLI / IDE"] -->|Reads global.json| B[".NET 10 SDK"]
    B -->|Targets net10.0 / net10.0-windows10.0.19041| C["MSBuild / dotnet build"]
    C --> D["LlamaApp.slnx"]
```
*Figure 2: Build environment setup and SDK binding.*

Sources: [global.json:1-6](), [LlamaApp.slnx:1-38]()

---

## Build Targets and Custom MSBuild Tasks
In `Directory.Build.targets`, custom build targets handle Windows App SDK self-contained asset packaging [Directory.Build.targets:1-86](). Specifically, the `ExtractWindowsAppRuntimeInsightsResource` Roslyn code task extracts `Microsoft.WindowsAppRuntime.Insights.Resource.dll` from the NuGet runtime MSIX package at build time [Directory.Build.targets:12-53]() so that app notifications and toasts function correctly in self-contained distributions without committing binary assets to version control [Directory.Build.targets:3-11]().

```mermaid
graph TD
    A["Microsoft.WindowsAppSDK.Runtime Package"] -->|RoslynCodeTaskFactory Extract| B["Microsoft.WindowsAppRuntime.Insights.Resource.dll"]
    B -->|Deployed App-Local via MSBuild| C["Bin / Publish / AppX Output"]
```
*Figure 3: Build-time asset extraction flow for Windows App SDK insights.*

Sources: [Directory.Build.targets:1-86]()

---

## Dependency Management and Lock Files
All projects rely on deterministic dependency restoration enforced through NuGet lock files (`packages.lock.json`). These files lock exact transitive package versions across target frameworks (`net10.0` and `net10.0-windows10.0.19041`) and runtimes (`win-x64`, `win-arm64`, `win-x86`) [packages.lock.json:1-174](), [LlamaApp.Tests/packages.lock.json:1-167]().

Key packages tracked in lock files include:
* `System.Security.Cryptography.ProtectedData` (version `10.0.12`) for DPAPI encryption [packages.lock.json:100-104](), [LlamaApp.Common/LlamaApp.Common.csproj:10-12]().
* `H.NotifyIcon` (version `2.4.1`) for system tray integration [packages.lock.json:5-13](), [LlamaApp.Tests/packages.lock.json:40-47]().
* `Microsoft.Web.WebView2` (version `1.0.4258.31`) for the chat overlay web view [packages.lock.json:14-19](), [LlamaApp.Tests/packages.lock.json:66-70]().
* Testing frameworks including `xunit` (`2.9.3`) and `Microsoft.NET.Test.Sdk` (`18.10.1`) [LlamaApp.Tests/packages.lock.json:5-25]().

Sources: [packages.lock.json:1-194](), [LlamaApp.Tests/packages.lock.json:1-167](), [LlamaApp.Common/LlamaApp.Common.csproj:1-14]()

---

## Local Build and Run Instructions
To build and run `Llama-Windows` locally from a developer command prompt:

1. **Verify Prerequisites**: Ensure the .NET 10 SDK is installed (validated via `global.json`) [global.json:1-6]() alongside the Windows App SDK workload supporting Windows 10/11 (target `net10.0-windows10.0.19041`) [packages.lock.json:4]().
2. **Restore Dependencies**:
   ```bash
   dotnet restore LlamaApp.slnx
   ```
3. **Build the Solution**:
   Select a concrete architecture matching your target environment (`x64` or `ARM64`) [LlamaApp.slnx:7-11]():
   ```bash
   dotnet build LlamaApp.slnx -c Debug -p:Platform=x64
   ```
4. **Run Tests**:
   Execute the unit test suites to verify protocol serialization, preset rendering, and presentation logic:
   ```bash
   dotnet test LlamaApp.slnx
   ```
5. **Run the Application**:
   Launch the app via Visual Studio by setting `LlamaApp` as the startup project [LlamaApp.slnx:20-25]() or by executing the compiled application binary from the output directory.

Sources: [global.json:1-6](), [LlamaApp.slnx:1-38](), [packages.lock.json:1-10]()

---

# Page: Application Lifecycle and Activation

# Application Lifecycle and Activation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [App.xaml.cs](App.xaml.cs)
- [LlamaApp.Common/DeepLink.cs](LlamaApp.Common/DeepLink.cs)
- [LlamaApp.Common/InstanceHandoff.cs](LlamaApp.Common/InstanceHandoff.cs)
- [LlamaApp.Common/Log.cs](LlamaApp.Common/Log.cs)
- [LlamaApp.LlamaCpp.Tests/DeepLinkTests.cs](LlamaApp.LlamaCpp.Tests/DeepLinkTests.cs)
- [LlamaApp.LlamaCpp.Tests/InstanceHandoffTests.cs](LlamaApp.LlamaCpp.Tests/InstanceHandoffTests.cs)
- [LlamaApp.LlamaCpp/LlamaManager.cs](LlamaApp.LlamaCpp/LlamaManager.cs)
- [LlamaApp.Tests/SelectQuantTests.cs](LlamaApp.Tests/SelectQuantTests.cs)
- [LlamaApp.Tests/StartupHelperShortcutTests.cs](LlamaApp.Tests/StartupHelperShortcutTests.cs)
- [Notifications.cs](Notifications.cs)
- [QuantSelection.cs](QuantSelection.cs)
- [StartupHelper.cs](StartupHelper.cs)
- [Views/OverlayPromptInjection.cs](Views/OverlayPromptInjection.cs)
- [Views/ViewsJsonContext.cs](Views/ViewsJsonContext.cs)

</details>



## Purpose and Scope
This document details the application bootstrap sequence, single-instance enforcement, process activation handoffs, protocol handling (`llama://`), install deep links (`llama://install`), share targets, shell startup integration, and logging infrastructure for the tray-only WinUI 3 desktop application. It outlines how `App.xaml.cs` coordinates initial state before the XAML pump starts, how second-instance activations are redirected, how external files (`.gguf`), shares, and deep links are delivered to the primary process, and how crash resilience and logging are managed.

---

## 1. Bootstrap Sequence and Error Safeguards

The execution entry point is initialized in `App.xaml.cs`, mirroring `main()` or `WinMain()` for WinUI 3 desktop applications [App.xaml.cs:30-33](). Before components are loaded, the runtime executes critical environment migrations and diagnostic setup:

1. **Legacy Folder Migration**: Moves pre-rename data folders (`%LOCALAPPDATA%\LlamaApp`) to their standardized location (`%LOCALAPPDATA%\Llama`) before settings or logging subsystems touch disk [App.xaml.cs:35-37]().
2. **Global Logging Initialization**: Configures `Common.Log` [App.xaml.cs:39-49]() to write to a daily rolling file stream (`%LOCALAPPDATA%\Llama\logs\Llama-YYYYMMDD.log`) with a 7-day retention sweep [LlamaApp.Common/Log.cs:13-25](). Debug builds initialize at `LogLevel.Debug`, while release builds target `LogLevel.Info` [App.xaml.cs:43-48]().
3. **Dispatcher Binding**: Acquires and binds the UI thread's `DispatcherQueue` [App.xaml.cs:52-53]().
4. **Unhandled Exception Interception**: Registers an `UnhandledException` event handler on the `Application` object to capture XAML-domain failures (including unhandled exceptions in async continuations) that would otherwise terminate the application pump silently [App.xaml.cs:60-63]().

```mermaid
graph TD
    subgraph "Natural Language Space"
        A["App Startup"] --> B["Legacy Path Migration"]
        B --> C["Logger Initialization"]
        C --> D["Dispatcher Pinning"]
        D --> E["Exception Trap Hook"]
        E --> F["InitializeComponent"]
    end
    subgraph "Code Entity Space"
        A --> G["App.App()"]
        G --> H["Common.AppData.MigrateLegacyFolder()"]
        H --> I["Common.Log.Initialize()"]
        I --> J["DispatcherQueue.GetForCurrentThread()"]
        J --> K["App.UnhandledException"]
        K --> L["App.InitializeComponent()"]
    end
```
*Figure 1.1: Bridging application bootstrap concepts to concrete execution functions.*

Sources: `App.xaml.cs:33-66]`, `LlamaApp.Common/Log.cs:58-80]()`

---

## 2. Single-Instance Detection and Process Handoff

To prevent port conflicts on the supervised `llama.cpp` server and duplicate tray icons, the application enforces strict single-instance behavior using Windows App Lifecycle APIs [App.xaml.cs:75-84]().

### Instance Detection Flow
When an additional process starts, it queries the app instance registration map using a fixed key (`Llama`) [App.xaml.cs:82-83](). If the current process is not the primary instance (`!instance.IsCurrent`) [App.xaml.cs:84]():
1. The secondary process extracts activation arguments from the incoming request [App.xaml.cs:98]().
2. Payloads (such as file paths, text, images, model IDs, or install requests) are serialized into a handoff file (`.open-with`) via `InstanceHandoff` [App.xaml.cs:99-117]() located at `AppData.Root` [LlamaApp.Common/InstanceHandoff.cs:81-82]().
3. A session-scoped cross-process auto-reset event (`Local\Llama.OpenWith`) is signaled [App.xaml.cs:118](), [LlamaApp.Common/InstanceHandoff.cs:84-85]().
4. Except for Windows Share Target activations (which cannot cross process boundaries due to serialized `DataPackageView` restrictions), the activation is redirected to the running instance via `RedirectActivationToAsync` [App.xaml.cs:130-150]().
5. The secondary process terminates immediately via `Environment.Exit(0)` [App.xaml.cs:155]().

```mermaid
graph TD
    subgraph "Natural Language Space"
        Start["Secondary Process Launch"] --> Check["Check App Registration"]
        Check -->|Not Primary| Extract["Extract Activation Payload"]
        Extract --> Write["Write to Handoff File"]
        Write --> Signal["Signal Named Event"]
        Signal --> Redirect{"Is Share Activation?"}
        Redirect -->|No| RunRedirect["Redirect Activation to Primary"]
        Redirect -->|Yes| Exit["Exit Secondary Process"]
        RunRedirect --> Exit
        Check -->|Is Primary| Primary["Run Primary Instance Logic"]
    end
    subgraph "Code Entity Space"
        Start --> CheckCode["AppInstance.FindOrRegisterForKey('Llama')"]
        CheckCode -->|!instance.IsCurrent| ExtractCode["instance.GetActivatedEventArgs()"]
        ExtractCode --> WriteCode["InstanceHandoff.Write*()"]
        WriteCode --> SignalCode["InstanceHandoff.Signal()"]
        SignalCode --> RedirectCode["AppInstance.RedirectActivationToAsync()"]
        RedirectCode --> ExitCode["Environment.Exit(0)"]
    end
```
*Figure 1.2: Single-instance handoff architecture mapped to underlying code entities.*

### Handoff Payload Parsing
The `InstanceHandoff` module supports six distinct `HandoffKind` operational types [LlamaApp.Common/InstanceHandoff.cs:4-26]():
* `ModelPath`: Imports and queues a `.gguf` file path for loading (`Open With`).
* `Text`: Passes shared text directly into the chat overlay composer.
* `Image`: Passes image paths (`.jpg`, `.jpeg`, `.png`) to be attached to the active chat session.
* `ModelId`: Triggers model resolution via server catalog identifier strings (`llama://model/`).
* `Install`: Triggers a Hugging Face repo download with an optional explicit quant label (`llama://install?repo=...`).
* `None`: Signals a plain second-launch request, which brings the tray flyout window to the foreground.

Sources: `App.xaml.cs:75-160]`, `LlamaApp.Common/InstanceHandoff.cs:1-142]()`

---

## 3. Activation Modes (Open With, Deep Links, Share Targets)

Primary instance activation coordinates multiple entry vectors channeled through `OnLaunched` [App.xaml.cs:75]() or post-startup consumption of `.open-with` handoffs [LlamaApp.Common/InstanceHandoff.cs:138-160]().

### Protocol Deep Links (`llama://`)
Protocol activations are parsed and validated by the `DeepLink` static class [LlamaApp.Common/DeepLink.cs:70-124](). The parser accepts absolute URIs matching the `llama` scheme and enforces strict structural limits:
* `llama://chat` or `llama://chat?prompt=<urlencoded>`: Opens the spotlight chat overlay, optionally prefilling the Svelte WebUI chat composer via script execution (`OverlayPromptInjection.Build`) [Views/OverlayPromptInjection.cs:52-70](). Prompts exceeding `MaxPromptChars` (64 KB) are dropped to prevent abuse [LlamaApp.Common/DeepLink.cs:84-85]().
* `llama://model/<id>`: Resolves a server-known model identifier (e.g., `ggml-org%2Fgemma-4-E4B-it-GGUF%3AQ4_0`), preserving unencoded slashes and colons across the path vector [LlamaApp.Common/DeepLink.cs:47-49, 112-114](). Identifiers exceeding `MaxModelIdChars` (300 chars) are rejected [LlamaApp.Common/DeepLink.cs:87-88]().
* `llama://install?repo=<urlencoded>&quant=<urlencoded>`: Downloads a Hugging Face repository model. Model-card links omit the quant and rely on `QuantSelection.SelectQuant` [QuantSelection.cs:58-60](), whereas specific file links preserve their explicit quant. Repositories must pass `IsSafeRepo` validation [LlamaApp.Common/DeepLink.cs:139-151]().

```mermaid
graph TD
    subgraph "Natural Language Space"
        InputUri["Incoming URI Activation"] --> TryParse["Validate Scheme & Host"]
        TryParse -->|'chat'| ParseChat["Extract Prompt & Length Check"]
        TryParse -->|'model'| ParseModel["Extract Model ID & Length Check"]
        TryParse -->|'install'| ParseInstall["Extract Repo & Optional Quant"]
        TryParse -->|Other| Reject["Return DeepLinkRequest.None"]
    end
    subgraph "Code Entity Space"
        InputUri --> CodeParse["DeepLink.Parse(uri)"]
        CodeParse --> CodeChat["DeepLinkRequest.ForChat()"]
        CodeParse --> CodeModel["DeepLinkRequest.ForModel()"]
        CodeParse --> CodeInstall["DeepLink.InstallFromQuery()"]
        CodeParse --> CodeReject["DeepLinkRequest.None"]
    end
```
*Figure 1.3: Deep-link parsing and validation security boundaries.*

Sources: `LlamaApp.Common/DeepLink.cs:70-151]`, `Views/OverlayPromptInjection.cs:20-128]`, `QuantSelection.cs:58-85]()`

---

## 4. Startup Registration and Task Manager Integration

To support background tray execution without MSIX packaging overhead, Llama registers for automatic start via the user's Startup folder (`%APPDATA%\Microsoft\Windows\Start Menu\Programs\Startup`) [StartupHelper.cs:7-14]().

### COM Interop Implementation
`StartupHelper` implements static COM interop utilizing raw `IShellLinkW` and `IPersistFile` interfaces [StartupHelper.cs:16-22, 170-215]() to avoid runtime reflection or dynamic code binders, ensuring compatibility with native trimming (`PublishTrimmed`) [StartupHelper.cs:17-18]().
* **Registration**: Writes a `Llama.lnk` shortcut pointing to the currently running executable path (`GetExecutablePath()`), setting the working directory, normal window show state (`SW_SHOWNORMAL`), and description [StartupHelper.cs:49-87]().
* **Task Manager Truth**: `StartupHelper.IsRegistered()` verifies actual file existence on disk rather than relying on cached settings state, accommodating users who toggle autostart directly through Task Manager [StartupHelper.cs:19-21, 44]().
* **Legacy Cleanup**: Automatically sweeps and removes pre-rename shortcut artifacts (`LlamaApp.lnk`) during registration and startup initialization [StartupHelper.cs:27-30, 52, 139-147]().

Sources: `StartupHelper.cs:1-215]`, `LlamaApp.Tests/StartupHelperShortcutTests.cs:1-38]()`

---

## 5. Logging and Diagnostic Infrastructure

The process-global logger (`Common.Log`) provides thread-safe, zero-allocation logging capabilities across all modules [LlamaApp.Common/Log.cs:12-21]().

* **Daily Rolling Storage**: Writes output streams to `%LOCALAPPDATA%\Llama\logs\Llama-YYYYMMDD.log` [LlamaApp.Common/Log.cs:13-16]().
* **Retention Enforcement**: Automatically sweeps historical log files exceeding 7 days of retention during initialization [LlamaApp.Common/Log.cs:24, 77]().
* **Console Mirroring**: When launched from a command terminal or IDE debug console (Rider, VS Code, `dotnet run`), it attaches to the parent console handle (`AttachConsole`) and mirrors formatted entries with ANSI virtual terminal colorization [LlamaApp.Common/Log.cs:16-19, 43-56, 74-75](). Silent background double-click executions skip console attachment.
* **Caller Context Tracking**: Log methods (`Trace`, `Debug`, `Info`, `Warn`, `Error`) capture calling source locations using C# compiler attributes (`[CallerMemberName]`, `[CallerFilePath]`, `[CallerLineNumber]`) [LlamaApp.Common/Log.cs:84-97]().

Sources: `LlamaApp.Common/Log.cs:1-312]()`

---

# Page: llama.cpp Runtime Integration

# llama.cpp Runtime Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [App.xaml.cs](App.xaml.cs)
- [LlamaApp.LlamaCpp/LlamaManager.cs](LlamaApp.LlamaCpp/LlamaManager.cs)

</details>



The `LlamaApp.LlamaCpp` project serves as the core runtime bridge between the WinUI 3 desktop shell and the underlying `llama.cpp` server binaries. It is responsible for autonomous binary discovery, zero-elevation installations, server lifecycle supervision, process crash safety via PID tracking, REST and SSE client communication, model-context preset generation, hardware fit analysis, and argument policy validation.

This page provides a high-level architectural overview of the runtime integration layer. For exhaustive technical implementations, refer to the child sections linked below.

```mermaid
graph TD
    sub:App["App Startup / MainWindow"] -->|Calls| LM["LlamaManager.Shared"]
    LM -->|Discovers| BIN["llama.exe via PATH lookup"]
    LM -->|Supervises| SRV["llama.cpp HTTP Server Process"]
    SRV -->|Writes PID| PID["%LOCALAPPDATA%\\.llama\\.pid"]
    SRV -->|Exposes REST/SSE| CLI["LlamaClient / HttpClient"]
```
*Diagram 1: High-level LlamaManager runtime supervision topology mapping system components to code entities.*

Sources: [LlamaApp.LlamaCpp/LlamaManager.cs:11-38]()

---

## 2.1. LlamaManager Server Supervisor

The server supervisor manages the singleton lifecycle of the local `llama` executable. Through `LlamaManager.Initialize()`, the application detects existing binaries, adopts running servers, launches background processes, or downloads binaries on demand [LlamaApp.LlamaCpp/LlamaManager.cs:39-77]. 

Managed servers write their process ID (PID) to a dedicated tracker file immediately after spawning, ensuring that orphaned instances or unexpected app crashes can be cleaned up cleanly on subsequent boots. A continuous polling loop monitors health endpoints and derives server states (such as loading, ready, or crashed).

For details, see [LlamaManager Server Supervisor](#2.1).

Sources: [LlamaApp.LlamaCpp/LlamaManager.cs:11-77]()

---

## 2.2. Server Arguments, Auth and Networking

Configuring the underlying server requires rigorous validation of command-line flags and network bindings. The argument policy enforcement engine processes custom serve arguments, filters out reserved or dangerous flags, and resolves listen addresses (restricting bindings strictly to IPv4 loopback contexts for security). 

Furthermore, this component manages `ServerAuth` API keys, handles legacy key file cleanup, applies web origin policies, and leverages Windows DPAPI for local secret protection.

For details, see [Server Arguments, Auth and Networking](#2.2).

Sources: [LlamaApp.LlamaCpp/LlamaManager.cs:59-64]()

---

## 2.3. Model Presets and Speculative Decoding

To optimize inference performance across diverse hardware tiers, the runtime constructs and sanitizes configuration files such as `model-context-presets.ini`. This handles context size merging, spec-type detection, draft head identification, and sidecar naming conventions. 

Ghost presets and corrupted profile configurations are filtered out dynamically during initialization to prevent server-side parsing errors.

For details, see [Model Presets and Speculative Decoding](#2.3).

Sources: [LlamaApp.LlamaCpp/LlamaManager.cs:114-130]()

---

## 2.4. Hardware Fit, Memory Estimation and Devices

Before instantiating weights or adjusting context windows, the integration layer estimates memory footprints via the `ModelMemoryEstimator` and `HardwareFitHeuristic`. It computes system memory availability, evaluates context memory requirements (`ContextMemoryEstimate`), and queries fit parameters. 

This enables the UI to accurately present hardware fit badges, device enumeration lists, and disk space pre-checks before executing model loads.

For details, see [Hardware Fit, Memory Estimation and Devices](#2.4).

Sources: [LlamaApp.LlamaCpp/LlamaManager.cs:114-130]()

---

## 2.5. Runtime Installation and Updates

When no valid `llama.exe` binary is present on the system path, the runtime coordinates a fileless execution of the official `install.ps1` script. Script integrity is validated through hash pinning before execution. 

The system distinguishes between managed binaries (housed within install directories) and external user installations, while the `RuntimeUpdateScheduler` handles background weekly check cycles and payload generation using JSON source-generation contexts.

For details, see [Runtime Installation and Updates](#2.5).

```mermaid
sequenceDiagram
    participant App as "LlamaManager"
    participant Script as "install.ps1"
    participant Bin as "ManagedDir/WindowsApps"
    
    App->>Script: "Verify Hash via InstallScriptIntegrity"
    Script->>Bin: "Download & Extract llama.exe"
    App->>Bin: "Resolve via FindOnPath()"
    Bin-->>App: "Return executable handle"
```
*Diagram 2: Runtime installation flow mapping script download and binary discovery paths.*

Sources: [LlamaApp.LlamaCpp/LlamaManager.cs:11-38]()

---

# Page: LlamaManager Server Supervisor

# LlamaManager Server Supervisor

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [App.xaml.cs](App.xaml.cs)
- [LlamaApp.LlamaCpp.Tests/LlamaManagerSchemaTests.cs](LlamaApp.LlamaCpp.Tests/LlamaManagerSchemaTests.cs)
- [LlamaApp.LlamaCpp.Tests/ServerLaunchTests.cs](LlamaApp.LlamaCpp.Tests/ServerLaunchTests.cs)
- [LlamaApp.LlamaCpp/LlamaManager.cs](LlamaApp.LlamaCpp/LlamaManager.cs)
- [LlamaApp.LlamaCpp/ServerLaunch.cs](LlamaApp.LlamaCpp/ServerLaunch.cs)
- [LlamaApp.Tests/ServerStatusPresentationTests.cs](LlamaApp.Tests/ServerStatusPresentationTests.cs)
- [Views/ServerStatusPresentation.cs](Views/ServerStatusPresentation.cs)

</details>



## Purpose and Scope

The `LlamaManager` component is the core runtime supervisor for the local `llama.cpp` server backend within the Llama for Windows application. It is responsible for singleton lifecycle management, binary discovery and on-demand downloading via the official `install.ps1` script, process supervision, PID file crash safety, server state derivation, and health polling.

This document details the architectural implementation of `LlamaManager`, its safety mechanisms against process PID reuse and app crashes, port conflict preflight checks via `ServerLaunch`, and how server states propagate to the presentation layer via `ServerStatusPresentation`.

Sources: `LlamaApp.LlamaCpp/LlamaManager.cs:11-38`(), `LlamaApp.LlamaCpp/ServerLaunch.cs:9-15`()

---

## Singleton Lifecycle and Initialization

`LlamaManager` follows a strict singleton pattern mirroring the macOS app architecture. It is initialized exactly once at application startup before any UI components or background workers interact with it.

*   `LlamaManager.Shared`: Throws an `InvalidOperationException` if accessed before initialization [LlamaApp.LlamaCpp/LlamaManager.cs:41-51]().
*   `LlamaManager.Initialize(int serverPort, string? listenAddress, string? apiKey)`: Binds the singleton instance to a specific port, IP address (IPv4 loopback fallback), and optional API key which is injected into environment variables (`LLAMA_API_KEY`) and request headers [LlamaApp.LlamaCpp/LlamaManager.cs:54-77]().

```mermaid
graph TD
    AppStartup["App.OnLaunched"] -->|Calls| Init["LlamaManager.Initialize"]
    Init -->|Validates Port and Address| CreateInstance["new LlamaManager"]
    CreateInstance -->|Assigns static field| SharedSingleton["LlamaManager.Shared"]
    SharedSingleton -->|Accessed By| MainWindow["MainWindow & Poller"]

    classDef default fill:#fff,stroke:#333,stroke-width:1px;
    class AppStartup,Init,CreateInstance,SharedSingleton,MainWindow default;
```
*Figure 1: Singleton Initialization Flow (`LlamaManager.Initialize`)*

Sources: `LlamaApp.LlamaCpp/LlamaManager.cs:39-77`()

---

## Binary Discovery, Managed vs. External Origin, and Download

The supervisor determines whether a `llama.exe` installation exists using a `which`-style PATH resolution mechanism (`FindOnPath`) [LlamaApp.LlamaCpp/LlamaManager.cs:19-20](). 

*   **External Installations:** If `llama.exe` is found anywhere on the system PATH outside the managed directory, it is treated as an external installation and left completely untouched [LlamaApp.LlamaCpp/LlamaManager.cs:16-23]().
*   **Managed Installations:** Hits under the managed directory (`%LOCALAPPDATA%\Microsoft\WindowsApps`) or managed scratch directories are fully controlled by the app [LlamaApp.LlamaCpp/LlamaManager.cs:16-23]().
*   **`EnsureLlamaOrDownloadAsync()`:** Invoked during startup. If no binary is discovered, it downloads and executes the official install script (`install.ps1`) silently under the user profile without requiring elevation [LlamaApp.LlamaCpp/LlamaManager.cs:11-27]().

Sources: `LlamaApp.LlamaCpp/LlamaManager.cs:11-30`(), `App.xaml.cs:1-66`()

---

## PID File Crash Safety and Process Adoption

To ensure crash safety, when `LlamaManager` spawns a managed server instance, it immediately records the process ID (PID) into a dedicated PID file (`.llama.pid`) located in the shared llama configuration directory (`%USERPROFILE%\.llama`) [LlamaApp.LlamaCpp/LlamaManager.cs:32-37]().

### PID Verification & Crash Recovery (`ReadLiveManagedPid`)
When a new instance of the application starts up after an unexpected termination or crash, it reads the `.llama.pid` file to check for a surviving managed server. The validation routine applies strict safety checks to prevent PID-reuse vulnerabilities:
1. **File Existence:** Missing files return `null`.
2. **Content Integrity:** Garbage text or non-numeric contents delete the file and return `null`.
3. **Process Liveness:** If the target PID is dead, the stale file is purged.
4. **Identity & Timestamp Validation:** The running process name must match `llama`, and its start time must precede or align with the PID file write time.

If valid, the running server is **adopted** rather than killed, ensuring seamless continuity across application restarts.

Sources: `LlamaApp.LlamaCpp/LlamaManager.cs:32-37`()

---

## Supervisor Polling Loop, Server States, and Port Conflicts

The supervisor runs a continuous polling loop that assesses server availability via REST health probes and translates raw connectivity metrics into concrete lifecycle states defined by `LlamaManager.ServerState`.

### Server States (`ServerState`)
*   `Stopped`: The server is intentionally inactive (pre-startup or post-shutdown).
*   `Starting`: The process has been spawned or adopted, but HTTP endpoints are not yet responding.
*   `Running`: The REST endpoints respond successfully to health checks.
*   `Failed`: A previously running or starting server stopped responding or crashed.

### Port Preflight and Cleanup (`ServerLaunch`)
Before spawning a managed process, `ServerLaunch.IsPortOccupied` inspects active TCP listeners to catch port conflicts early without holding a socket [LlamaApp.LlamaCpp/ServerLaunch.cs:48-73](). If bind failures occur or processes need teardown, `ServerLaunch.TerminateProcessTree` ensures descendant processes are terminated and reaped [LlamaApp.LlamaCpp/ServerLaunch.cs:89-110]().

```mermaid
graph TD
    PollLoop["Supervisor Polling Loop"] -->|Probes GET /health| HttpCheck{"HTTP Reachable?"}
    HttpCheck -->|Yes| SetRunning["ServerState.Running"]
    HttpCheck -->|No| CheckStarting{"Was Starting?"}
    CheckStarting -->|Yes| KeepStarting["ServerState.Starting"]
    CheckStarting -->|No| SetFailed["ServerState.Failed"]

    classDef default fill:#fff,stroke:#333,stroke-width:1px;
    class PollLoop,HttpCheck,SetRunning,CheckStarting,KeepStarting,SetFailed default;
```
*Figure 2: Polling Loop and State Transition Logic (`LlamaManager`)*

Sources: `LlamaApp.LlamaCpp/ServerLaunch.cs:15-110`(), `LlamaApp.LlamaCpp.Tests/ServerLaunchTests.cs:1-157`()

---

## Status Presentation Integration

The UI shell and tray components consume `ServerState` and `InstallState` through the presentation layer helper `ServerStatusPresentation.Describe(...)` [Views/ServerStatusPresentation.cs:12-83](). This component maps states into descriptive UI elements without depending on WinUI framework primitives, making it fully unit-testable:

| Server State | Install State | Dot Color | Tooltip Summary | Relaunch Button |
| :--- | :--- | :--- | :--- | :--- |
| `Running` | `Idle` | Green (`#3FB950`) | "llama server: running" | Hidden |
| `Starting` | `Idle` | Amber (`#D29922`) | "llama server: starting…" | Hidden |
| `Failed` | *Any* | Red (`#F85149`) | Error details + relaunch hint | Visible |
| `Stopped` | `Installing` | Amber (`#D29922`) | "llama server: installing llama.cpp…" | Hidden |
| `Stopped` | `Failed` | Gray (`#8B949E`) | Install failure reason | Visible |
| `Stopped` | `Idle` | Gray (`#8B949E`) | "llama server: stopped" | Hidden |

Sources: `Views/ServerStatusPresentation.cs:12-83`(), `LlamaApp.Tests/ServerStatusPresentationTests.cs:1-161`()

---

# Page: Server Arguments, Auth and Networking

# Server Arguments, Auth and Networking

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LlamaApp.Common/ListenAddresses.cs](LlamaApp.Common/ListenAddresses.cs)
- [LlamaApp.Common/SecretProtector.cs](LlamaApp.Common/SecretProtector.cs)
- [LlamaApp.Common/ServeArgumentPolicy.cs](LlamaApp.Common/ServeArgumentPolicy.cs)
- [LlamaApp.Common/ServerAuth.cs](LlamaApp.Common/ServerAuth.cs)
- [LlamaApp.Common/WebOriginPolicy.cs](LlamaApp.Common/WebOriginPolicy.cs)
- [LlamaApp.LlamaCpp.Tests/HardwareFitHeuristicTests.cs](LlamaApp.LlamaCpp.Tests/HardwareFitHeuristicTests.cs)
- [LlamaApp.LlamaCpp.Tests/LegacyApiKeyCleanupTests.cs](LlamaApp.LlamaCpp.Tests/LegacyApiKeyCleanupTests.cs)
- [LlamaApp.LlamaCpp.Tests/ListenAddressesTests.cs](LlamaApp.LlamaCpp.Tests/ListenAddressesTests.cs)
- [LlamaApp.LlamaCpp.Tests/LlamaManagerArgumentsTests.cs](LlamaApp.LlamaCpp.Tests/LlamaManagerArgumentsTests.cs)
- [LlamaApp.LlamaCpp.Tests/LlamaManagerLoadWatchTests.cs](LlamaApp.LlamaCpp.Tests/LlamaManagerLoadWatchTests.cs)
- [LlamaApp.LlamaCpp.Tests/SecretProtectorTests.cs](LlamaApp.LlamaCpp.Tests/SecretProtectorTests.cs)
- [LlamaApp.LlamaCpp.Tests/ServeArgumentPolicyTests.cs](LlamaApp.LlamaCpp.Tests/ServeArgumentPolicyTests.cs)
- [LlamaApp.LlamaCpp.Tests/ServerAuthTests.cs](LlamaApp.LlamaCpp.Tests/ServerAuthTests.cs)
- [LlamaApp.LlamaCpp.Tests/WebOriginPolicyTests.cs](LlamaApp.LlamaCpp.Tests/WebOriginPolicyTests.cs)
- [LlamaApp.LlamaCpp/HardwareFitHeuristic.cs](LlamaApp.LlamaCpp/HardwareFitHeuristic.cs)
- [LlamaApp.Tests/SettingsIdleUnloadTests.cs](LlamaApp.Tests/SettingsIdleUnloadTests.cs)
- [LlamaApp.Tests/SettingsListenAddressTests.cs](LlamaApp.Tests/SettingsListenAddressTests.cs)
- [LlamaApp.Tests/SettingsModelsMaxTests.cs](LlamaApp.Tests/SettingsModelsMaxTests.cs)
- [LlamaApp.Tests/SettingsServerApiKeyTests.cs](LlamaApp.Tests/SettingsServerApiKeyTests.cs)
- [LlamaApp.Tests/SettingsTokenProtectionTests.cs](LlamaApp.Tests/SettingsTokenProtectionTests.cs)

</details>



This page details the runtime argument construction, custom argument policies, network interface resolution, API key authentication, web origin boundaries, and Windows DPAPI secret protection mechanisms used when supervising the local llama.cpp server.

---

## 1. Server Argument Assembly & Policy Enforcement

When launching the llama.cpp server binary, `LlamaManager` constructs the command-line argument vector via `BuildServeArguments` [LlamaApp.LlamaCpp.Tests/LlamaManagerArgumentsTests.cs:8-12](). The fixed prefix (`serve --host ... --port ... --jinja`) is followed by conditional runtime flags (`--sleep-idle-seconds`, `--models-max`, `--cache-type-k`, `--cache-type-v`, `--models-preset`, and `--models-dir`) and terminated by custom user-supplied arguments [LlamaApp.LlamaCpp.Tests/LlamaManagerArgumentsTests.cs:15-167]().

Because llama.cpp honors the last occurrence of a repeated flag, user-supplied custom arguments are appended at the end of the argument array [LlamaApp.Common/ServeArgumentPolicy.cs:4-9](). To prevent security bypasses and configuration corruption, `ServeArgumentPolicy` enforces validation against a set of `ReservedFlags` [LlamaApp.Common/ServeArgumentPolicy.cs:34-47]().

### Argument Policy and Validation Flow

```mermaid
graph TD
    subgraph NaturalLanguageSpace ["Natural Language Space"]
        CFG[""User Custom Arguments Settings""]
        RES[""Reserved Flags Check""]
        BUILD[""Argument Assembly""]
        LOG[""Launch Log Redaction""]
    end

    subgraph CodeEntitySpace ["Code Entity Space"]
        VAL[""ServeArgumentPolicy.Validate(tokens)""]
        FIND[""ServeArgumentPolicy.FindReservedFlag(tokens)""]
        BIND[""LlamaManager.BuildServeArguments(...)""]
        RED[""ServeArgumentPolicy.RedactForLog(tokens)""]
    end

    CFG --> VAL
    VAL --> RES
    RES --> FIND
    BUILD --> BIND
    LOG --> RED

    classDef default stroke:#000,fill:#fff;
```
*Figure 1: Mapping custom argument policies and validation logic to code entities.*

Sources: `LlamaApp.Common/ServeArgumentPolicy.cs`, `LlamaApp.LlamaCpp.Tests/ServeArgumentPolicyTests.cs`, `LlamaApp.LlamaCpp.Tests/LlamaManagerArgumentsTests.cs`

### Reserved Flags and Security Policy
The application reserves flags that dictate network accessibility, authentication, context files, transport encryption, and credentials. Attempting to use any of the following in custom argument settings triggers a validation error [LlamaApp.Common/ServeArgumentPolicy.cs:34-47]():
- `--host`, `--port`: Dictate reachable network endpoints.
- `--api-key`, `--api-key-file`: Manage server authentication.
- `--models-preset`, `--models-dir`: Control per-model context configuration and local model directories.
- `--ssl`, `--ssl-key-file`, `--ssl-cert-file`, `--ssl-key-pass`: Alter transport security layers.
- `--hf-token`: Supplies Hugging Face credentials.

Secret-bearing flags are also restricted from command-line arguments to prevent leakage into Windows Event Logging (Event ID 4688), EDR telemetry, or crash dumps [LlamaApp.Common/ServeArgumentPolicy.cs:25-32](). Instead, secrets are delivered via secure environment variables such as `LLAMA_API_KEY` [LlamaApp.LlamaCpp.Tests/LlamaManagerArgumentsTests.cs:86-97]() or `HF_TOKEN`.

Sources: `LlamaApp.Common/ServeArgumentPolicy.cs`, `LlamaApp.LlamaCpp.Tests/ServeArgumentPolicyTests.cs`, `LlamaApp.LlamaCpp.Tests/LlamaManagerArgumentsTests.cs`

---

## 2. Listen Address Resolution and Network Binding

The application allows users to select which network interface the llama server binds to. The `ListenAddresses` utility queries OS network adapters and builds a sorted, de-duplicated list [LlamaApp.Common/ListenAddresses.cs:13-21]().

### Network Interface Resolution Flow

```mermaid
graph TD
    subgraph NaturalLanguageSpace ["Natural Language Space"]
        OS_DESC[""OS Network Adapters""]
        PSEUDO_DESC[""Pseudo-Addresses (All / Localhost)""]
        CFG_DESC[""Persisted Address Settings""]
    end

    subgraph CodeEntitySpace ["Code Entity Space"]
        OS[""NetworkInterface.GetAllNetworkInterfaces()""]
        ENUM[""ListenAddresses.List()""]
        PSEUDO[""ListenAddresses.AllInterfaces / Localhost""]
        BLD[""ListenAddresses.BuildList(interfaces)""]
        RES[""ListenAddresses.Resolve(configured, available)""]
    end

    OS_DESC --> OS
    OS --> ENUM
    PSEUDO_DESC --> PSEUDO
    PSEUDO --> BLD
    ENUM --> BLD
    CFG_DESC --> RES
    BLD --> RES

    classDef default stroke:#000,fill:#fff;
```
*Figure 2: Resolution flow from operating system network interfaces to validated bind targets.*

Sources: `LlamaApp.Common/ListenAddresses.cs`, `LlamaApp.LlamaCpp.Tests/ListenAddressesTests.cs`

### Interface Enumeration Rules
- **IPv4 Only**: IPv6 is intentionally omitted to prevent binding failures or family mismatch issues [LlamaApp.Common/ListenAddresses.cs:18-20]().
- **Pseudo-Addresses**: The list always starts with `0.0.0.0` ("All interfaces") and `127.0.0.1` ("Localhost") [LlamaApp.Common/ListenAddresses.cs:15-17]().
- **Startup Validation (`Resolve`)**: When loading persisted settings, `ListenAddresses.Resolve` checks if a specific IP literal is still assigned to an active adapter. If DHCP changes or the machine moves to a new network, unassigned addresses automatically fall back to loopback (`127.0.0.1`) to prevent external exposure or dangling bindings [LlamaApp.Common/ListenAddresses.cs:41-47]().

Sources: `LlamaApp.Common/ListenAddresses.cs`, `LlamaApp.LlamaCpp.Tests/ListenAddressesTests.cs`

---

## 3. Authentication and API Key Management

When non-loopback bindings are configured (e.g., `0.0.0.0` or a local LAN IP), the llama server requires an authentication token.

- **Delivery Mechanism**: The API key is injected directly via the `LLAMA_API_KEY` environment variable during process startup rather than via command-line arguments [LlamaApp.LlamaCpp.Tests/LlamaManagerArgumentsTests.cs:86-97]().
- **Legacy Cleanup**: Older builds persisted keys via `.llama.apikey` files on disk. On launch, `LlamaManager.RemoveLegacyApiKeyFile` performs a best-effort sweep to remove any residual plaintext files while leaving model context INI files untouched [LlamaApp.LlamaCpp.Tests/LegacyApiKeyCleanupTests.cs:6-14]().

Sources: `LlamaApp.Common/ServerAuth.cs`, `LlamaApp.LlamaCpp.Tests/LegacyApiKeyCleanupTests.cs`

---

## 4. Web Origin Policy for WebView2

The spotlight chat overlay embeds a WebView2 control without an address bar [LlamaApp.Common/WebOriginPolicy.cs:5-11](). To prevent malicious redirections or phishing inside the app's visual authority, `WebOriginPolicy` restricts document navigation [LlamaApp.Common/WebOriginPolicy.cs:6-11]().

| Function | Signature / Rule | Purpose |
| :--- | :--- | :--- |
| `IsServerOrigin` | `IsServerOrigin(Uri? uri, string host, int port)` | Validates that navigating URIs strictly match the exact scheme (`http`), host, and port of the running local llama server [LlamaApp.Common/WebOriginPolicy.cs:18-24](). |
| `IsOpenableExternal` | `IsOpenableExternal(Uri? uri)` | Restricts external browser popups (`target=_blank`) to absolute `http` or `https` schemes, dropping `file:`, `ms-appx:`, or custom protocol handlers [LlamaApp.Common/WebOriginPolicy.cs:31-35](). |

Sources: `LlamaApp.Common/WebOriginPolicy.cs`, `LlamaApp.LlamaCpp.Tests/WebOriginPolicyTests.cs`

---

## 5. Secret Protection via Windows DPAPI

Sensitive user credentials—specifically the Hugging Face access token (`HuggingFaceToken`) and the LAN server API key (`ServerApiKey`)—are protected at rest in `settings.json` using Windows Data Protection API (DPAPI) [LlamaApp.Common/SecretProtector.cs:7-17]().

- **Current User Scope**: `SecretProtector.Protect` and `SecretProtector.Unprotect` utilize `DataProtectionScope.CurrentUser`, binding encrypted blobs specifically to the current Windows user account on the local machine [LlamaApp.Common/SecretProtector.cs:11-12]() [LlamaApp.Common/SecretProtector.cs:25-46]().
- **Migration & Resilience**: When deserializing older settings files containing plaintext tokens, `Settings.RestoreSecrets` automatically migrates them into DPAPI-protected fields [LlamaApp.Tests/SettingsTokenProtectionTests.cs:33-44]() [LlamaApp.Tests/SettingsServerApiKeyTests.cs:68-78](). Any decryption failure (such as a settings file copied from another machine or user account) safely degrades to an empty/unset state rather than throwing an exception [LlamaApp.Common/SecretProtector.cs:14-16]() [LlamaApp.Common/SecretProtector.cs:39-52]().

Sources: `LlamaApp.Common/SecretProtector.cs`, `LlamaApp.Common/Settings.cs`, `LlamaApp.LlamaCpp.Tests/SecretProtectorTests.cs`, `LlamaApp.Tests/SettingsTokenProtectionTests.cs`, `LlamaApp.Tests/SettingsServerApiKeyTests.cs`

---

# Page: Model Presets and Speculative Decoding

# Model Presets and Speculative Decoding

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [DraftHeadDetection.cs](DraftHeadDetection.cs)
- [EnrolledFolderWatch.cs](EnrolledFolderWatch.cs)
- [LlamaApp.Common/DraftHeads.cs](LlamaApp.Common/DraftHeads.cs)
- [LlamaApp.Common/UpdateChecker.cs](LlamaApp.Common/UpdateChecker.cs)
- [LlamaApp.HuggingFace/Properties/AssemblyInfo.cs](LlamaApp.HuggingFace/Properties/AssemblyInfo.cs)
- [LlamaApp.LlamaCpp.Tests/DraftHeadsTests.cs](LlamaApp.LlamaCpp.Tests/DraftHeadsTests.cs)
- [LlamaApp.LlamaCpp.Tests/GhostPresetFilterTests.cs](LlamaApp.LlamaCpp.Tests/GhostPresetFilterTests.cs)
- [LlamaApp.LlamaCpp.Tests/LlamaApp.LlamaCpp.Tests.csproj](LlamaApp.LlamaCpp.Tests/LlamaApp.LlamaCpp.Tests.csproj)
- [LlamaApp.LlamaCpp.Tests/LlamaManagerSnapshotEqualityTests.cs](LlamaApp.LlamaCpp.Tests/LlamaManagerSnapshotEqualityTests.cs)
- [LlamaApp.LlamaCpp.Tests/ModelFilePathResolutionTests.cs](LlamaApp.LlamaCpp.Tests/ModelFilePathResolutionTests.cs)
- [LlamaApp.Tests/HubAvatarTests.cs](LlamaApp.Tests/HubAvatarTests.cs)
- [LlamaApp.Tests/MissingSnapshotTrackerTests.cs](LlamaApp.Tests/MissingSnapshotTrackerTests.cs)
- [LlamaApp.Tests/ModelPresenceTests.cs](LlamaApp.Tests/ModelPresenceTests.cs)
- [LlamaApp.Tests/UpdateCheckerTests.cs](LlamaApp.Tests/UpdateCheckerTests.cs)

</details>



### Purpose and Scope
This page details how the Llama for Windows application handles the generation, sanitization, and merging of the `--models-preset` INI configuration (`model-context-presets.ini`), implements speculative decoding support via automatic draft head detection and sidecar naming conventions, and filters out ghost presets or invalid sidecar configurations using robust filtering and background folder observation.

---

## 1. INI Rendering, Merging, and Sanitization

The llama.cpp server supervisor accepts custom model configurations through a pre-rendered INI file via the `--models-preset` argument. The method `Llama.LlamaManager.RenderModelsPresetIni` coordinates combining user-configured context sizes (`ctx-size`) and detected speculative decoding draft head types (`spec-type`) into unified INI sections [ModelsPresetSpecTests.cs:141-144]().

### Sanitization and Merging Rules
* **Section Header Protection**: Model IDs containing INI control characters (newlines, carriage returns) or structural brackets (`[` or `]`) are dropped entirely to prevent configuration injection [ModelsPresetSpecTests.cs:95-122]().
* **Value Integrity**: Speculative type values containing newlines or extra options are stripped of malicious or malformed injections while preserving the base context setting [ModelsPresetSpecTests.cs:124-139]().
* **Merging**: A model entry possessing both a custom context size and a speculative head configuration is merged into a single INI section rather than writing duplicate headers [ModelsPresetSpecTests.cs:36-47]().

### Diagram: INI Rendering Pipeline (Natural Language to Code Entity Space)
```mermaid
graph TD
    A["ModelPresetRendering(\"Natural Language: INI Generation\")"] --> B["RenderModelsPresetIni(\"Code: LlamaManager Method\")"]
    B --> C{{"CheckIDValidity(\"Code: ModelsPresetSpecTests\")"}}
    C -->|Invalid| D["SkipSection(\"Code: Drop Entry\")"]
    C -->|Valid| E["MergeSettings(\"Code: ctx-size & spec-type\")"]
    E --> F["RenderIniSection(\"Code: Output INI\")"]
```
*Sources: `ModelsPresetSpecTests.cs:1-145`*

---

## 2. Draft Head Detection and Sidecar Naming Conventions

To achieve up to ~2x token generation speedups without sacrificing output quality, smaller draft head models (such as `mtp-` and `dflash-` sidecars shipped by repos like `ggml-org/Qwen3.8-27B-GGUF`) must be associated with their main quant via the `--spec-type` CLI flag [DraftHeadDetection.cs:10-21]().

### Implementation: `DraftHeadDetection`
The static class `DraftHeadDetection` (`DraftHeadDetection.cs:46-47`) runs a background monitoring loop that inspects models reported by the server's models poller (`Llama.LlamaManager.Shared.ModelsChanged`) [DraftHeadDetection.cs:23-24](). 

1. **Polling & Queueing**: When a model appears in the snapshot without an existing entry in `Settings.Current.ModelSpeculativeTypes`, it is registered as unknown and queued for background detection [DraftHeadDetection.cs:87-107]().
2. **Hub Query**: The detection mechanism queries the Hugging Face Hub file listing via `DetectAsync` to check for the presence of known draft sidecar patterns [DraftHeadDetection.cs:115]().
3. **Hot Reloading**: If a draft head is discovered for a model that is already actively loaded, the app surfaces a one-click reload prompt to engage the sidecar immediately without requiring a full application restart [DraftHeadDetection.cs:38-41]().

### Diagram: Draft Head Detection Flow (Natural Language to Code Entity Space)
```mermaid
graph TD
    A["ServerModelPoller(\"Natural Language: Models Event\")"] --> B["DraftHeadDetection.OnModelsChanged(\"Code: Event Handler\")"]
    B --> C{{"CheckInFlightOrKnown(\"Code: Deduplication Gate\")"}}
    C -->|New Model| D["DraftHeadDetection.DetectAsync(\"Code: Hub Query\")"]
    D --> E["Settings.ModelSpeculativeTypes(\"Code: State Persistence\")"]
    E --> F["LlamaManager.ReloadModelPresetsAsync(\"Code: Hot Reload\")"]
```
*Sources: `DraftHeadDetection.cs:46-133`*

---

## 3. Ghost Preset Filtering, Negative Caching, and Enrolled Folders

To prevent the router from failing on non-existent or phantom models ("ghost presets"), strict filtering and negative caching rules are enforced via `LlamaManager.FilterExistingModels` [GhostPresetFilterTests.cs:7-15]():

* **Negative Caching (`""`)**: When a repository is queried and verified to ship no draft sidecars, an empty-string (`""`) entry is recorded in memory as a negative cache [DraftHeadDetection.cs:32-33](). This prevents the application from spamming Hugging Face Hub APIs on every subsequent polling tick [DraftHeadDetection.cs:32-33]().
* **Failure Backoff**: Failed queries are tracked via a timestamp dictionary (`FailedAt`) with a 10-minute backoff window (`FailureBackoff = TimeSpan.FromMinutes(10)`), ensuring temporary network outages do not trigger continuous query retries [DraftHeadDetection.cs:58-60]().
* **Download State Isolation**: Models currently in an active download state (`IsDownloading == true`) are ignored by the background watcher; persistence occurs only upon a successful download completion to prevent canceled transfers from leaving orphaned configuration stubs [DraftHeadDetection.cs:93]().
* **Enrolled Folder Watching**: The `EnrolledFolderWatch` class monitors user-enrolled local folders for `.gguf` alterations and triggers a preset reload (`ReloadModelPresetsAsync`) to reconcile the server state dynamically [EnrolledFolderWatch.cs:23-24]().

### Sources
* `DraftHeadDetection.cs:1-302`
* `ModelsPresetSpecTests.cs:1-145`
* `GhostPresetFilterTests.cs:1-80`
* `EnrolledFolderWatch.cs:1-85`

---

# Page: Hardware Fit, Memory Estimation and Devices

# Hardware Fit, Memory Estimation and Devices

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LlamaApp.Common/DiskSpace.cs](LlamaApp.Common/DiskSpace.cs)
- [LlamaApp.HuggingFace/ModelFamily.cs](LlamaApp.HuggingFace/ModelFamily.cs)
- [LlamaApp.LlamaCpp.Tests/ContextMemoryEstimateTests.cs](LlamaApp.LlamaCpp.Tests/ContextMemoryEstimateTests.cs)
- [LlamaApp.LlamaCpp.Tests/DeviceQueryTests.cs](LlamaApp.LlamaCpp.Tests/DeviceQueryTests.cs)
- [LlamaApp.LlamaCpp.Tests/FitParamsQueryTests.cs](LlamaApp.LlamaCpp.Tests/FitParamsQueryTests.cs)
- [LlamaApp.LlamaCpp.Tests/LlamaManagerModelsParsingTests.cs](LlamaApp.LlamaCpp.Tests/LlamaManagerModelsParsingTests.cs)
- [LlamaApp.LlamaCpp.Tests/MemoryFitTests.cs](LlamaApp.LlamaCpp.Tests/MemoryFitTests.cs)
- [LlamaApp.LlamaCpp.Tests/MemoryHeuristicBattleTests.cs](LlamaApp.LlamaCpp.Tests/MemoryHeuristicBattleTests.cs)
- [LlamaApp.LlamaCpp.Tests/ModelFileLocatorTests.cs](LlamaApp.LlamaCpp.Tests/ModelFileLocatorTests.cs)
- [LlamaApp.LlamaCpp.Tests/ModelIdSafetyTests.cs](LlamaApp.LlamaCpp.Tests/ModelIdSafetyTests.cs)
- [LlamaApp.LlamaCpp.Tests/ModelMemoryEstimatorTests.cs](LlamaApp.LlamaCpp.Tests/ModelMemoryEstimatorTests.cs)
- [LlamaApp.LlamaCpp/ContextMemoryEstimate.cs](LlamaApp.LlamaCpp/ContextMemoryEstimate.cs)
- [LlamaApp.LlamaCpp/Devices.cs](LlamaApp.LlamaCpp/Devices.cs)
- [LlamaApp.LlamaCpp/FitParamsQuery.cs](LlamaApp.LlamaCpp/FitParamsQuery.cs)
- [LlamaApp.LlamaCpp/MemoryFit.cs](LlamaApp.LlamaCpp/MemoryFit.cs)
- [LlamaApp.LlamaCpp/ModelFileLocator.cs](LlamaApp.LlamaCpp/ModelFileLocator.cs)
- [LlamaApp.LlamaCpp/ModelMemoryEstimator.cs](LlamaApp.LlamaCpp/ModelMemoryEstimator.cs)
- [LlamaApp.LlamaCpp/SystemMemory.cs](LlamaApp.LlamaCpp/SystemMemory.cs)
- [LlamaApp.Tests/DeviceStatusPresentationTests.cs](LlamaApp.Tests/DeviceStatusPresentationTests.cs)
- [LlamaApp.Tests/DiskSpaceTests.cs](LlamaApp.Tests/DiskSpaceTests.cs)
- [LlamaApp.Tests/LoadFailurePresentationTests.cs](LlamaApp.Tests/LoadFailurePresentationTests.cs)
- [LlamaApp.Tests/ModelItemFitPresentationTests.cs](LlamaApp.Tests/ModelItemFitPresentationTests.cs)
- [Properties/AssemblyInfo.cs](Properties/AssemblyInfo.cs)
- [Views/DeviceStatusPresentation.cs](Views/DeviceStatusPresentation.cs)
- [Views/HardwareFitPresentation.cs](Views/HardwareFitPresentation.cs)
- [Views/LoadFailurePresentation.cs](Views/LoadFailurePresentation.cs)

</details>



This page details the hardware probing, memory estimation, fit heuristics, model file location, and device status management subsystems of the `LlamaApp.LlamaCpp` and `LlamaApp` projects. These components work together to discover compute devices, evaluate memory availability, determine whether a GGUF model variant can run on the host machine, query exact memory layouts via llama.cpp diagnostic commands, safely locate files on disk, and present actionable diagnostics when hardware budgets are exceeded.

---

## 1. Device Enumeration and Status (`DeviceQuery`)

The application discovers available hardware accelerators by executing the llama.cpp runtime binary with the `--list-devices` argument [LlamaApp.LlamaCpp/Devices.cs:101]().

### Architecture and Data Flow

`DeviceQuery` [LlamaApp.LlamaCpp/Devices.cs:79]() runs a process invocation using two potential command forms (`cli --list-devices` for wrapper binaries and `--list-devices` for standalone builds) [LlamaApp.LlamaCpp/Devices.cs:128-132](). The combined stdout and stderr output is scanned for the header line `Available devices:` [LlamaApp.LlamaCpp/Devices.cs:84]() and parsed into structured `LlamaDevice` records [LlamaApp.LlamaCpp/Devices.cs:31]().

```mermaid
graph TD
    Start(["Start Device Probe"]) --> TryCli["DeviceQuery.ListDevicesAsync()"]
    TryCli --> RunProc["DeviceQuery.RunAsync()"]
    RunProc --> CheckHeader{"Output contains 'Available devices:'?"}
    CheckHeader -- Yes --> ParseDev["DeviceQuery.Parse()"]
    ParseDev --> ReturnProbe["Return DeviceProbe"]
    CheckHeader -- No --> TryFallback{"More argument variants?"}
    TryFallback -- Yes --> TryCli
    TryFallback -- No --> FailProbe["Return DeviceProbe(false, [])"]

    subgraph "Code Entity Space"
        TryCli
        RunProc
        CheckHeader
        ParseDev
        ReturnProbe
        TryFallback
        FailProbe
    end

    Sources: LlamaApp.LlamaCpp/Devices.cs:79-122
```

### Key Types and Parsers

- **`DeviceKind`**: An enum classifying the hardware backend (`Cuda`, `Vulkan`, `Metal`, `Cpu`, or `Unknown`) extracted from the device identifier prefix like `CUDA0` or `Vulkan1` [LlamaApp.LlamaCpp/Devices.cs:9-24]().
- **`LlamaDevice`**: Represents a concrete accelerator or compute unit, tracking `Id`, `Name`, `TotalBytes`, `FreeBytes`, and `Kind` [LlamaApp.LlamaCpp/Devices.cs:31-47]().
- **`DeviceProbe`**: Encapsulates a boolean `Succeeded` flag and an `IReadOnlyList<LlamaDevice>` [LlamaApp.LlamaCpp/Devices.cs:57](). Distinguishing between a failed probe (`Succeeded = false`) and a successful probe with zero devices ensures the UI never mislabels an unreadable probe as a CPU-only system.
- **`DeviceStatusPresentation`**: Maps raw probe outcomes to UI indicator glyphs (`Gpu`, `Cpu`, or `None`) and tooltips [Views/DeviceStatusPresentation.cs:12-61]().

Sources: `LlamaApp.LlamaCpp/Devices.cs:1-180`, `Views/DeviceStatusPresentation.cs:1-74`

---

## 2. System and Disk Memory Budgeting

Before loading or downloading models, the application evaluates system RAM, VRAM pools, and disk capacity to guard against runtime out-of-memory crashes and storage exhaustion.

### System RAM and VRAM Pools

- **`SystemMemory`**: Queries the operating system via Win32 APIs (such as `GlobalMemoryStatusEx`) to determine total and available physical RAM.
- **`MemoryFit`**: Calculates the aggregate memory budget available to llama.cpp [LlamaApp.LlamaCpp/MemoryFit.cs](). Because models can partially offload layers between GPUs and host RAM, the total budget combines the sum of free VRAM across all accelerators plus a usable fraction of free system RAM defined by `MemoryFit.CpuRamBudgetFraction`.

### Disk Space Checks

- **`DiskSpace`**: Verifies that the target download or import directory has sufficient free storage space before writing multi-gigabyte GGUF files [LlamaApp.Common/DiskSpace.cs](). Like device and RAM queries, disk space checks follow a fail-open philosophy: if a check errors out, the operation proceeds rather than blocking the user due to an environment query failure.

```mermaid
graph TD
    QueryStart(["Budget Computation"]) --> GetVram["MemoryFit.SumFreeVram"]
    QueryStart --> GetRam["SystemMemory.GetAvailableBytes"]
    GetRam --> ApplyFraction["Multiply by CpuRamBudgetFraction"]
    GetVram --> Combine["Total Budget = VRAM + Usable RAM"]
    ApplyFraction --> Combine
    Combine --> FitCheck["HardwareFitHeuristic.Classify"]

    subgraph "Code Entity Space"
        GetVram
        GetRam
        ApplyFraction
        Combine
        FitCheck
    end

    Sources: LlamaApp.LlamaCpp/MemoryFit.cs, LlamaApp.LlamaCpp/SystemMemory.cs, LlamaApp.Common/DiskSpace.cs
```

Sources: `LlamaApp.LlamaCpp/MemoryFit.cs`, `LlamaApp.LlamaCpp/SystemMemory.cs`, `LlamaApp.Common/DiskSpace.cs`

---

## 3. Heuristic Memory Estimation and Fit Classification

Catalog items provide metadata such as parameter counts and quantization types, but files are not always pre-downloaded. `ModelMemoryEstimator`, `ContextMemoryEstimate`, and `HardwareFitHeuristic` predict memory requirements and classify fit levels before downloading [LlamaApp.LlamaCpp/HardwareFitHeuristic.cs:51-88]().

### The Three-Level Fit Verdict

`HardwareFitLevel` defines three distinct categories [LlamaApp.LlamaCpp/HardwareFitHeuristic.cs:16-24]():
1. **`Fit` (Green)**: The required footprint is $\le 90\%$ (`ComfortFactor`) of the total memory budget [LlamaApp.LlamaCpp/HardwareFitHeuristic.cs:18, 96](). Leaves headroom for OS processes and context expansion.
2. **`Might` (Might fit / Yellow)**: The footprint falls between $90\%$ and $125\%$ (`OptimismFactor`) of the budget, or the model size is unknown [LlamaApp.LlamaCpp/HardwareFitHeuristic.cs:21, 104, 144](). Indicates a tight fit or estimation uncertainty where lowering context length or closing background apps could allow successful execution.
3. **`NoWay` (Won't fit / Red)**: The footprint exceeds $125\%$ of the budget by more than estimator error margins [LlamaApp.LlamaCpp/HardwareFitHeuristic.cs:23]().

- **`HardwareFitPresentation`**: Pure mapping from a `HardwareFitLevel` verdict to its UI skin (badges and colors) matching the Hugging Face Hub palette (`FitColor`, `MightColor`, `NoWayColor`) [Views/HardwareFitPresentation.cs:9-57]().

Sources: `LlamaApp.LlamaCpp/HardwareFitHeuristic.cs:1-217`, `LlamaApp.LlamaCpp/ModelMemoryEstimator.cs`, `LlamaApp.LlamaCpp/ContextMemoryEstimate.cs`, `Views/HardwareFitPresentation.cs:1-94`

---

## 4. Precise Fit Probing via `fit-params`

When a GGUF file is available locally, the application can run llama.cpp's diagnostic tool via `FitParamsQuery` to obtain exact memory accounting [LlamaApp.LlamaCpp/FitParamsQuery.cs:32-74]().

### Execution and Parsing

`FitParamsQuery.QueryAsync` invokes the runtime CLI command:
```bash
llama fit-params -m model.gguf -c 32768 --fit-print on
```
[LlamaApp.LlamaCpp/FitParamsQuery.cs:57-59]()

The output reports per-device and host memory usage in MiB, divided into three categories: model weights, KV cache, and compute buffers [LlamaApp.LlamaCpp/FitParamsQuery.cs:8-30]().

```mermaid
graph TD
    Start(["Start Fit-Params Query"]) --> QueryAsync["FitParamsQuery.QueryAsync"]
    QueryAsync --> RunProc["FitParamsQuery.RunAsync"]
    RunProc --> CheckHeader{"Output contains 'printing estimated memory in MiB'?"}
    CheckHeader -- Yes --> Parse["FitParamsQuery.Parse"]
    Parse --> ReturnEstimate["Return FitParamsEstimate"]
    CheckHeader -- No --> TryNextArgs{"More prefixes?"}
    TryNextArgs -- Yes --> QueryAsync
    TryNextArgs -- No --> ReturnNull["Return null"]

    subgraph "Code Entity Space"
        QueryAsync
        RunProc
        CheckHeader
        Parse
        ReturnEstimate
        TryNextArgs
        ReturnNull
    end

    Sources: LlamaApp.LlamaCpp/FitParamsQuery.cs:96-125
```

- **`DeviceMemoryUsage`**: Captures `Name`, `ModelBytes`, `ContextBytes`, and `ComputeBytes` for a specific accelerator or host row [LlamaApp.LlamaCpp/FitParamsQuery.cs:14-30]().
- **`FitParamsEstimate`**: Aggregates all device usage rows alongside the required `Host` row to compute `TotalBytes` [LlamaApp.LlamaCpp/FitParamsQuery.cs:40-51]().

If the binary execution times out or fails (e.g., with an older CLI build missing the subcommand), `QueryAsync` returns `null`, allowing callers to gracefully fall back to heuristic estimates [LlamaApp.LlamaCpp/FitParamsQuery.cs:88-125]().

Sources: `LlamaApp.LlamaCpp/FitParamsQuery.cs:1-264`

---

## 5. Model File Location and Safety (`ModelFileLocator`)

Because the server router `/models` payload may not always report an on-disk path, `ModelFileLocator` resolves a server model ID (`owner/repo:quant`) to its underlying GGUF file without server round-trips [LlamaApp.LlamaCpp/ModelFileLocator.cs:6-24]().

### Caching Layouts and Security

`ModelFileLocator.TryFind` probes two standard layouts across configured cache roots (such as `LLAMA_CACHE`, `HF_HUB_CACHE`, or platform defaults):
1. **Hugging Face Hub Cache**: `{root}/models--{owner}--{repo}/snapshots/{sha}/{file}.gguf` [LlamaApp.LlamaCpp/ModelFileLocator.cs:13-15]()
2. **Flat Llama.cpp Cache**: `{root}/{owner}_{repo}_{file}.gguf` [LlamaApp.LlamaCpp/ModelFileLocator.cs:16-17]()

To prevent path traversal and arbitrary file reads from untrusted remote model IDs, `ModelFileLocator.IsSafeModelId` validates that segments consist strictly of alphanumeric characters, dots, underscores, and hyphens (`[A-Za-z0-9._-]`), rejecting traversal sequences like `..` or backslashes before interacting with the file system [LlamaApp.LlamaCpp/ModelFileLocator.cs:83-113]().

Sources: `LlamaApp.LlamaCpp/ModelFileLocator.cs:1-272`

---

## 6. Runtime Failure Presentation and Status Handling

When model execution fails due to memory exhaustion or runtime errors, the server reports a terminated child process exit code. `LoadFailurePresentation` translates raw Windows NTSTATUS codes into actionable user advice [Views/LoadFailurePresentation.cs:3-11]().

- **GPU Out-Of-Memory (`0xC0000409` / `FailFastAbort`)**: Mapped to an explanation that the model process stopped unexpectedly because it did not fit in GPU memory [Views/LoadFailurePresentation.cs:13-16, 34]().
- **Access Violation (`0xC0000005`)**: Interpreted as a file corruption or runtime compatibility crash [Views/LoadFailurePresentation.cs:18-19, 35]().
- **Default / Unknown Codes**: Preserves both the signed decimal and two's complement hex codes (`0xXXXXXXXX`) to assist in user bug reports [Views/LoadFailurePresentation.cs:38]().

Every failure message concludes with an actionable suggestion to retry with a smaller quantization level or reduced context length [Views/LoadFailurePresentation.cs:40]().

Sources: `Views/LoadFailurePresentation.cs:1-42`, `LlamaApp.Tests/LoadFailurePresentationTests.cs:1-55`

---

# Page: Runtime Installation and Updates

# Runtime Installation and Updates

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LlamaApp.Common/CommonJsonContext.cs](LlamaApp.Common/CommonJsonContext.cs)
- [LlamaApp.Common/HttpUserAgent.cs](LlamaApp.Common/HttpUserAgent.cs)
- [LlamaApp.Common/InstallScriptIntegrity.cs](LlamaApp.Common/InstallScriptIntegrity.cs)
- [LlamaApp.LlamaCpp.Tests/InstallScriptIntegrityTests.cs](LlamaApp.LlamaCpp.Tests/InstallScriptIntegrityTests.cs)
- [LlamaApp.LlamaCpp.Tests/LlamaManagerPathResolutionTests.cs](LlamaApp.LlamaCpp.Tests/LlamaManagerPathResolutionTests.cs)
- [LlamaApp.LlamaCpp.Tests/ManagedInstallEmptyTests.cs](LlamaApp.LlamaCpp.Tests/ManagedInstallEmptyTests.cs)
- [LlamaApp.LlamaCpp.Tests/RuntimeUpdateReleaseJsonTests.cs](LlamaApp.LlamaCpp.Tests/RuntimeUpdateReleaseJsonTests.cs)
- [LlamaApp.LlamaCpp/LlamaJsonContext.cs](LlamaApp.LlamaCpp/LlamaJsonContext.cs)
- [LlamaApp.LlamaCpp/LlamaRunner.cs](LlamaApp.LlamaCpp/LlamaRunner.cs)
- [LlamaApp.LlamaCpp/RuntimeUpdateScheduler.cs](LlamaApp.LlamaCpp/RuntimeUpdateScheduler.cs)
- [LlamaApp.Tests/HttpUserAgentTests.cs](LlamaApp.Tests/HttpUserAgentTests.cs)
- [LlamaApp.Tests/RuntimeUpdateSchedulerTests.cs](LlamaApp.Tests/RuntimeUpdateSchedulerTests.cs)
- [RuntimeUpdateMessages.cs](RuntimeUpdateMessages.cs)
- [SettingsJsonContext.cs](SettingsJsonContext.cs)

</details>



This section covers the architecture, security policies, path resolution algorithms, scheduling infrastructure, and serialization mechanics for managing the `llama.cpp` binary runtime (`llama.exe`) inside the Llama for Windows application. The system handles initial installation, runtime provenance checks, path discovery across environment blocks, weekly background updates, and source-generated JSON contracts.

---

## 1. Installation Architecture and Fileless Execution (`install.ps1`)

The application bootstraps its managed runtime by downloading and executing the remote PowerShell script `install.ps1`. To protect the host environment against arbitrary code execution (ACE) from compromised endpoints, DNS tampering, or TLS interception proxies, the installer script is **never written to disk**. 

Instead, the download undergoes strict validation, is decoded into memory, and is fed directly to the system interpreter via PowerShell's `-EncodedCommand` argument.

```mermaid
graph TD
    sub5[""Download Stream""] -->|ReadBoundedAsync| sub6[""SHA-256 Validation""]
    sub6 -->|Utf8 Bytes| sub7[""EncodeCommand UTF-16LE Base64""]
    sub7 -->|"-EncodedCommand Payload"| sub8["powershell.exe Process"]
    
    sub8 --->|Extract Binary| sub9["ManagedInstallDir"]

    style sub5 fill:none,stroke:#000,stroke-width:1px
    style sub6 fill:none,stroke:#000,stroke-width:1px
    style sub7 fill:none,stroke:#000,stroke-width:1px
    style sub8 fill:none,stroke:#000,stroke-width:1px
    style sub9 fill:none,stroke:#000,stroke-width:1px
```

### Fileless Execution Pipeline
1. **Transport Fetch:** The app requests `https://llama.app/install.ps1` over HTTPS [LlamaApp.Common/InstallScriptIntegrity.cs:50].
2. **Buffer Bounding:** The stream is read into memory up to a hard cap of `1 MB` (`InstallScriptIntegrity.MaxBytes`) [LlamaApp.Common/InstallScriptIntegrity.cs:62] to prevent memory exhaustion attacks [LlamaApp.Common/InstallScriptIntegrity.cs:141-147].
3. **Command Encoding:** The script bytes are converted into a UTF-16LE byte array with BOM awareness and transformed into a Base64 string [LlamaApp.Common/InstallScriptIntegrity.cs:122-137].
4. **Invocation:** The base64 string is passed to the system PowerShell interpreter using the absolute path retrieved from `Environment.SystemDirectory` to prevent path-spoofing via current working directories [LlamaApp.LlamaCpp.Tests/LlamaManagerPathResolutionTests.cs:141-155].

Sources: `LlamaApp.Common/InstallScriptIntegrity.cs`, `LlamaApp.LlamaCpp.Tests/InstallScriptIntegrityTests.cs`, `LlamaApp.LlamaCpp.Tests/LlamaManagerPathResolutionTests.cs`

---

## 2. Provenance Policy and Hash Pinning (`InstallScriptIntegrity`)

The `InstallScriptIntegrity` static class centralizes all validation rules required before the installer script is executed. The evaluation model classifies responses via the `InstallScriptVerdict` enum [LlamaApp.Common/InstallScriptIntegrity.cs:7-23]:

| Verdict | Condition | Operational Outcome |
| :--- | :--- | :--- |
| `Ok` | Response is HTTP 200, matches pinned URI, and passes size limits. | Proceeds to execution. |
| `HttpError` | HTTP status code is outside the 200 range (e.g., 404, 500). | Aborts installation. |
| `Redirected` | HTTP status code is 3xx (`301`, `302`, `307`, `308`). | **Refused.** Redirects are never followed. |
| `WrongUri` | Response URI scheme is not HTTPS, or host/path diverge from expectations. | Aborts installation. |
| `TooLarge` | Declared `Content-Length` or read bytes exceed `MaxBytes`. | Aborts installation. |

### URI Enforcement
The script URI must strictly match the canonical endpoint evaluated by `InstallScriptIntegrity.IsExpectedUri`:
* **Scheme:** `https` only [LlamaApp.Common/InstallScriptIntegrity.cs:98-99]
* **Host:** `llama.app` (case-insensitive, default port) [LlamaApp.Common/InstallScriptIntegrity.cs:100-101]
* **Path:** `/install.ps1` (exact string match, no extra segments or query parameters) [LlamaApp.Common/InstallScriptIntegrity.cs:102-103]

Note that there is deliberately no static hash pin: `install.ps1` is revised independently of the app, and a stale pin would block runtime upgrades [LlamaApp.Common/InstallScriptIntegrity.cs:41-45]. Instead, the SHA-256 hash is computed via `InstallScriptIntegrity.Sha256Hex` for audit logging while the exact-URL, no-redirect, bounded-size policy acts as the standing gate [LlamaApp.Common/InstallScriptIntegrity.cs:44-45, 106-108].

Sources: `LlamaApp.Common/InstallScriptIntegrity.cs`, `LlamaApp.LlamaCpp.Tests/InstallScriptIntegrityTests.cs`

---

## 3. Binary Path Resolution and Origin Classification (`LlamaManager`)

When the application starts, it must locate `llama.exe` on disk. Because the initial installation script (`install.ps1`) runs out-of-process as a child task, it updates the **user/machine registry PATH**, but *cannot* inject entries directly into the running parent process's environment block [LlamaApp.LlamaCpp.Tests/LlamaManagerPathResolutionTests.cs:13-14]. 

### Path Resolution Algorithm (`FindOnPath`)
`LlamaManager.FindOnPath` scans environment blocks in a prioritized sequence:
1. **Process PATH:** Checked first for existing fast-path execution [LlamaApp.LlamaCpp.Tests/LlamaManagerPathResolutionTests.cs:35-41].
2. **User PATH:** Explicitly read from registry/environment to catch post-install paths without requiring an app restart [LlamaApp.LlamaCpp.Tests/LlamaManagerPathResolutionTests.cs:44-51].
3. **Machine PATH:** System-wide environment search fallback [LlamaApp.LlamaCpp.Tests/LlamaManagerPathResolutionTests.cs:55-61].

Malformed entries (such as paths containing `\0` characters or unquoted whitespaces) are safely filtered out or sanitized [LlamaApp.LlamaCpp.Tests/LlamaManagerPathResolutionTests.cs:96-114].

```mermaid
graph TD
    sub10[""LlamaManager.FindOnPath""] -->|Check Process PATH| sub11{"Found?"}
    sub11 -->|Yes| sub12["Return Process Path"]
    sub11 -->|No| sub13["Check User PATH (Registry)"]
    sub13 -->|Found?| sub14["Return User Path"]
    sub13 -->|Not Found| sub15["Check Machine PATH"]
    sub15 -->|Found?| sub16["Return Machine Path"]
    sub15 -->|Not Found| sub17["Return null"]

    style sub10 fill:none,stroke:#000,stroke-width:1px
    style sub11 fill:none,stroke:#000,stroke-width:1px
    style sub12 fill:none,stroke:#000,stroke-width:1px
    style sub13 fill:none,stroke:#000,stroke-width:1px
    style sub14 fill:none,stroke:#000,stroke-width:1px
    style sub15 fill:none,stroke:#000,stroke-width:1px
    style sub16 fill:none,stroke:#000,stroke-width:1px
    style sub17 fill:none,stroke:#000,stroke-width:1px
```

### Managed vs. External Origin
The application distinguishes between two runtime origins:
* **Managed Origin:** The binary resides inside `LlamaManager.ManagedInstallDir` (app-controlled path) [LlamaApp.LlamaCpp.Tests/LlamaManagerPathResolutionTests.cs:117-120]. Managed runtimes are eligible for automated weekly updates via `install.ps1`.
* **External Origin:** The binary resides elsewhere on the system PATH (user's custom build or installation). `LlamaManager.IsManagedPath()` returns `false` for these binaries [LlamaApp.LlamaCpp.Tests/LlamaManagerPathResolutionTests.cs:131-134], ensuring the app never overwrites or interferes with custom user configurations.

Sources: `LlamaApp.LlamaCpp/LlamaManager.cs`, `LlamaApp.LlamaCpp.Tests/LlamaManagerPathResolutionTests.cs`

---

## 4. Automated Updates via `RuntimeUpdateScheduler`

The `RuntimeUpdateScheduler` class maintains app-managed `llama.cpp` runtimes by checking GitHub for newer releases approximately once a week [LlamaApp.LlamaCpp/RuntimeUpdateScheduler.cs:8-14].

### Scheduling Mechanics
* **Cadence:** `RuntimeUpdateScheduler.Interval` is set to 7 days [LlamaApp.LlamaCpp/RuntimeUpdateScheduler.cs:86].
* **Persistence:** The UTC timestamp of the last confirmed check is stamped in `AppData.Root` via `LastCheckStore` (`.runtime-update-check`), allowing tracking across application restarts [LlamaApp.LlamaCpp/RuntimeUpdateScheduler.cs:16-26].
* **Startup Check & Budget:** On application launch, `StartAsync` executes a bounded check (capped with a `10s` timeout budget via `StartupCheckBudget`) so that network latency never blocks server initialization [LlamaApp.LlamaCpp/RuntimeUpdateScheduler.cs:90-94].
* **Periodic Watcher:** An hourly `PeriodicTimer` loop monitors long-running sessions for the 7-day interval elapsing [LlamaApp.LlamaCpp/RuntimeUpdateScheduler.cs:21-23, 88-89].

### Server Safety Guard
An update requires overwriting `llama.exe`, which Windows locks while the process is actively executing. Consequently, updates only occur when the server is idle or stopped, evaluated via `RuntimeUpdateScheduler.IsServerSafe`:
```csharp
public static bool IsServerSafe(LlamaManager.ServerState state) =>
    state is LlamaManager.ServerState.Stopped or LlamaManager.ServerState.Failed;
```
[LlamaApp.Tests/RuntimeUpdateSchedulerTests.cs:143-151]

If a newer version is discovered while the server is running, outcome `CheckOutcome.DeferredServerBusy` is returned, deferring the installation until the next application launch [LlamaApp.LlamaCpp/RuntimeUpdateScheduler.cs:71-72].

### Check Outcomes & UI Status Mapping
The result of an update check is translated into a user-facing string by `RuntimeUpdateMessages.Describe`:

```csharp
public static string Describe(RuntimeUpdateScheduler.CheckOutcome outcome) => outcome switch
{
    RuntimeUpdateScheduler.CheckOutcome.UpToDate => "llama.cpp is up to date.",
    RuntimeUpdateScheduler.CheckOutcome.Installed => "Updated — the new version is used the next time the server starts.",
    RuntimeUpdateScheduler.CheckOutcome.InstallFailed => "The update failed — the log has details. It will be retried next week.",
    RuntimeUpdateScheduler.CheckOutcome.DeferredServerBusy => "An update is available, but the server is running. It installs at the next launch.",
    RuntimeUpdateScheduler.CheckOutcome.FetchFailed => "Couldn't check for updates — check your connection and try again.",
    RuntimeUpdateScheduler.CheckOutcome.SkippedNotManaged => "This llama.cpp installation is your own (found on PATH) — Llama leaves it alone.",
    RuntimeUpdateScheduler.CheckOutcome.SkippedUnparsableVersion => "The installed runtime doesn't report a comparable version.",
    _ => "",
};
```
[RuntimeUpdateMessages.cs:14-31]

Sources: `LlamaApp.LlamaCpp/RuntimeUpdateScheduler.cs`, `RuntimeUpdateMessages.cs`, `LlamaApp.Tests/RuntimeUpdateSchedulerTests.cs`

---

## 5. JSON Source-Gen Contexts for Runtime and Updates

To eliminate startup reflection penalties and satisfy ahead-of-time (AOT) trimming prerequisites, serialization of payloads exchanged with GitHub releases (`releases/latest` and `releases` list) and the local server (`/models`) is handled entirely by System.Text.Json source generators [LlamaApp.LlamaCpp/LlamaJsonContext.cs:7-12].

* **`LlamaJsonContext`:** Registers serialization contexts for `LlamaManager.ModelsResponseDto`, `RuntimeUpdateScheduler.LatestReleaseDto`, and `RuntimeUpdateScheduler.LatestReleaseDto[]` [LlamaApp.LlamaCpp/LlamaJsonContext.cs:14-16].
* **Snake-case Mapping:** GitHub release payloads use snake_case keys (`tag_name`), which are explicitly mapped to avoid binding failures [LlamaApp.LlamaCpp.Tests/RuntimeUpdateReleaseJsonTests.cs:7-18].

Sources: `LlamaApp.LlamaCpp/LlamaJsonContext.cs`, `LlamaApp.LlamaCpp.Tests/RuntimeUpdateReleaseJsonTests.cs`

---

# Page: Model Management

# Model Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LlamaApp.HuggingFace/Catalog.cs](LlamaApp.HuggingFace/Catalog.cs)
- [LlamaApp.HuggingFace/HubClient.cs](LlamaApp.HuggingFace/HubClient.cs)
- [LlamaApp.HuggingFace/HubJsonContext.cs](LlamaApp.HuggingFace/HubJsonContext.cs)
- [LlamaApp.LlamaCpp.Tests/HubRepoFilesTests.cs](LlamaApp.LlamaCpp.Tests/HubRepoFilesTests.cs)
- [LlamaApp.Tests/CatalogTests.cs](LlamaApp.Tests/CatalogTests.cs)
- [README.md](README.md)
- [Views/DownloadFailurePresentation.cs](Views/DownloadFailurePresentation.cs)

</details>



This parent page provides an architectural overview of how models are discovered, downloaded, imported, and located across the remote catalog, the Hugging Face Hub, and local user directories within the Llama for Windows application. 

Model management bridges remote repositories and the local runtime via unified abstractions like `IModel` [LlamaApp.Common/IModel.cs:1-33]() and `IModelSource` [LlamaApp.HuggingFace/Catalog.cs:15](). Detailed implementations, edge cases, and granular workflows are documented in the child pages linked below.

---

## Catalog and Hugging Face Hub Client

The application discovers remote models primarily through a curated catalog parsed from `https://llama.app/v1/catalog.json` [LlamaApp.HuggingFace/Catalog.cs:18](). The `Catalog` class implements `IModelSource` [LlamaApp.HuggingFace/Catalog.cs:15]() to fetch family hierarchies, sizes, and quant builds (`FetchFamiliesAsync` [LlamaApp.HuggingFace/Catalog.cs:25](), `FetchAsync` [LlamaApp.HuggingFace/Catalog.cs:35]()), flattening them into `Repository` records [LlamaApp.HuggingFace/Catalog.cs:94-118](). JSON parsing leverages source-generated serialization contexts in `HubJsonContext` [LlamaApp.HuggingFace/HubJsonContext.cs:15-24]().

Additionally, the `HubClient` enables broader search queries against the Hugging Face Hub (`GET /api/models`), while `HubUserInfoClient` manages authenticated user context through the `/whoami-v2` endpoint with bearer token validation [LlamaApp.HuggingFace/HubClient.cs:29-142](). Repo tree and file size lookups are handled via `ListRepoFilesAsync` and `ListRepoFileSizesAsync`, with structured exceptions like `HubSearchException` surfacing HTTP rejections [LlamaApp.HuggingFace/HubClient.cs:18-27]().

For detailed information on catalog schemas, `Repository` records, `IModel`/`IModelSource` abstractions, Hub search filters, avatar handling, and failure classifications, see [Catalog and Hugging Face Hub Client](#3.1).

Sources:
- `LlamaApp.HuggingFace/Catalog.cs:1-170`
- `LlamaApp.HuggingFace/HubClient.cs:18-142`
- `LlamaApp.HuggingFace/HubJsonContext.cs:15-24`
- `LlamaApp.Common/IModel.cs:1-33`

---

## Downloads and Progress Tracking

Once a model build is selected from the catalog or Hub search results, the download subsystem orchestrates retrieval. Downloads are handled asynchronously via methods such as `DownloadModelAsync`, integrating real-time Server-Sent Events (SSE) progress reporting and state accumulation into `ModelDownloadProgress` structures. 

Failure classification is managed by `DownloadFailurePresentation`, which translates raw HTTP statuses and exception types into structured `DownloadFailure` models [Views/DownloadFailurePresentation.cs:39-53]() and formats toast notification strings [Views/DownloadFailurePresentation.cs:62-71](). The system supports interruption flows including pause, resume, and cancellation.

For details on SSE progress parsing, download match rules, and failure presentation, see [Downloads and Progress Tracking](#3.2).

Sources:
- `LlamaApp.LlamaCpp.Tests/LlamaManagerDownloadTests.cs:1-44`
- `Views/DownloadFailurePresentation.cs:17-80`
- `LlamaApp.HuggingFace/Catalog.cs:1-170`

---

## Local Models: Import, Enrolled Folders and File Location

Locally stored models are processed via `LocalModelImport`, which handles user-provided `.gguf` files and managed directory migrations. The application continuously monitors user directories using `EnrolledFolderWatcher` and `EnrolledFolderScanner`. 

Parsed metadata from files (`GgufFile` and `GgufMetadata`) feeds into `ModelFileLocator` to track model presence, missing snapshots, and local file locations, providing direct integration with Windows Explorer.

For details on local scanning logic, GGUF metadata parsing, snapshot tracking, and managed directory handling, see [Local Models: Import, Enrolled Folders and File Location](#3.3).

Sources:
- `LlamaApp.HuggingFace/Catalog.cs:138-170`

---

## Architecture Diagrams

### Diagram: Model Catalog & Hub Client Architecture (Natural Language to Code Space)
This diagram bridges natural language concepts of remote discovery to code entities, showing how `Catalog` and `HubClient` interact with remote endpoints and source-generated JSON metadata.

```mermaid
graph TD
    UserInterface["User Interface / Browse Panel"] -->|"Calls FetchFamiliesAsync"| CatalogClass["Catalog (LlamaApp.HuggingFace.Catalog)"]
    UserInterface -->|"Queries Search"| HubClientClass["HubClient (LlamaApp.HuggingFace.HubClient)"]
    CatalogClass -->|"Implements IModelSource"| IModelSourceInterface["IModelSource (LlamaApp.Common.IModelSource)"]
    CatalogClass -->|"Deserializes via HubJsonContext"| JsonContext["HubJsonContext (LlamaApp.HuggingFace.HubJsonContext)"]
    CatalogClass -->|"HTTP GET catalog.json"| HttpClientRemote["HttpClient (CatalogUrl)"]
    HubClientClass -->|"Queries api/models"| HubApi["Hugging Face API (/api/models)"]
    HubClientClass -->|"Invokes WhoAmI"| UserInfoClient["HubUserInfoClient (whoami-v2)"]
    HubClientClass -->|"Throws on error"| HubSearchEx["HubSearchException (LlamaApp.HuggingFace.HubSearchException)"]
```
Sources:
- `LlamaApp.HuggingFace/Catalog.cs:15-59`
- `LlamaApp.HuggingFace/HubClient.cs:18-142`
- `LlamaApp.HuggingFace/HubJsonContext.cs:15-24`

### Diagram: Download, Progress, and Local File Management Pipeline (Natural Language to Code Space)
This diagram maps download orchestration, failure classification, and local scanning to their corresponding classes and helper routines in the codebase.

```mermaid
graph TD
    CatalogSelection["Catalog / Hub Selection"] -->|"Initiates DownloadModelAsync"| DownloadManager["Download Manager"]
    DownloadManager -->|"Tracks Progress via SSE"| ProgressState["ModelDownloadProgress (LlamaApp.Common)"]
    ProgressState -->|"Drives Report"| FailurePresentation["DownloadFailurePresentation (Views.DownloadFailurePresentation)"]
    FailurePresentation -->|"Classifies via"| Classifier["DownloadFailureClassifier"]
    DownloadManager -->|"Saves .gguf to Disk"| LocalScan["EnrolledFolderScanner / Watcher"]
    LocalScan -->|"Parses Metadata"| GgufParser["GgufFile & GgufMetadata"]
    GgufParser -->|"Locates Files"| FileLocator["ModelFileLocator"]
```
Sources:
- `LlamaApp.LlamaCpp.Tests/LlamaManagerDownloadTests.cs:1-44`
- `Views/DownloadFailurePresentation.cs:17-80`
- `LlamaApp.HuggingFace/Catalog.cs:138-170`

---

# Page: Catalog and Hugging Face Hub Client

# Catalog and Hugging Face Hub Client

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Assets/Logos/gemma.svg](Assets/Logos/gemma.svg)
- [Assets/Logos/gpt.svg](Assets/Logos/gpt.svg)
- [Assets/Logos/mistral.svg](Assets/Logos/mistral.svg)
- [Assets/Logos/nvidia.svg](Assets/Logos/nvidia.svg)
- [Assets/Logos/qwen.svg](Assets/Logos/qwen.svg)
- [Assets/Logos/z.svg](Assets/Logos/z.svg)
- [LlamaApp.Catalog/Catalog.cs](LlamaApp.Catalog/Catalog.cs)
- [LlamaApp.Catalog/LlamaApp.Catalog.csproj](LlamaApp.Catalog/LlamaApp.Catalog.csproj)
- [LlamaApp.Common/IModel.cs](LlamaApp.Common/IModel.cs)
- [LlamaApp.Common/IModelSource.cs](LlamaApp.Common/IModelSource.cs)
- [LlamaApp.HuggingFace/Catalog.cs](LlamaApp.HuggingFace/Catalog.cs)
- [LlamaApp.HuggingFace/Hub.cs](LlamaApp.HuggingFace/Hub.cs)
- [LlamaApp.HuggingFace/HubClient.cs](LlamaApp.HuggingFace/HubClient.cs)
- [LlamaApp.HuggingFace/HubJsonContext.cs](LlamaApp.HuggingFace/HubJsonContext.cs)
- [LlamaApp.HuggingFace/Repository.cs](LlamaApp.HuggingFace/Repository.cs)
- [LlamaApp.LlamaCpp.Tests/HubRepoFilesTests.cs](LlamaApp.LlamaCpp.Tests/HubRepoFilesTests.cs)
- [LlamaApp.Tests/CatalogTests.cs](LlamaApp.Tests/CatalogTests.cs)
- [LlamaApp.Tests/HubUserInfoTests.cs](LlamaApp.Tests/HubUserInfoTests.cs)
- [LlamaApp.Tests/ProgressArcPresentationTests.cs](LlamaApp.Tests/ProgressArcPresentationTests.cs)
- [README.md](README.md)
- [Views/DownloadFailurePresentation.cs](Views/DownloadFailurePresentation.cs)
- [Views/ModelProgressRing.xaml](Views/ModelProgressRing.xaml)
- [Views/ModelProgressRing.xaml.cs](Views/ModelProgressRing.xaml.cs)
- [Views/ProgressArcPresentation.cs](Views/ProgressArcPresentation.cs)

</details>



## Purpose and Scope
This page documents the catalog architecture, remote model hierarchies, model source abstractions, Hugging Face Hub integration (`HubClient`), user authentication (`whoami-v2`), repository file tree inspection, failure classification, and local cache scanning implemented across the `LlamaApp.HuggingFace` and `LlamaApp.Common` projects. It details how remote `catalog.json` endpoints are fetched, flattened, and exposed through `IModelSource`, how repository searches and error classifications are handled, and how user identity, avatars, and repo file trees are resolved.

---

## 1. Remote Catalog and Model Hierarchies (`catalog.json`)

The remote model catalog serves as the primary index for curated, high-performance GGUF models. The `Catalog` class handles fetching and parsing this index from `https://llama.app/v1/catalog.json` [LlamaApp.HuggingFace/Catalog.cs:18-18]. 

The remote schema organizes models into a nested tree structure: **Family $\rightarrow$ Size $\rightarrow$ Build (Quant)**. 
- **Family**: Represents a model line (e.g., Gemma, Qwen, GPT-OSS) sharing metadata such as brand, description, license, and featured status [LlamaApp.HuggingFace/Catalog.cs:62-88].
- **Size**: Represents a specific parameter scale within a family (e.g., `4B`, `20B`), tracking parameter counts and vision capabilities [LlamaApp.HuggingFace/Catalog.cs:71-87].
- **Build**: Represents an individual quantization variant (e.g., `Q4_K_M`, `mxfp4`), containing exact byte sizes and Hugging Face repository identifiers (`repo`) [LlamaApp.HuggingFace/Catalog.cs:78-84].

To bridge this nested hierarchy with UI lists and flat management loops, `Catalog.Flatten(IReadOnlyList<ModelFamily>)` transforms the tree into a flat collection of `Repository` records—yielding exactly one `Repository` instance per downloadable build [LlamaApp.HuggingFace/Catalog.cs:94-118].

```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Remote Catalog JSON endpoint"] --> B["Nested Family to Size to Build Tree"]
        B --> C["Flat List of Downloadable Quants"]
    end
    subgraph "Code Entity Space"
        D["Catalog.CatalogUrl"] --> E["Catalog.FetchFamiliesAsync"]
        E --> F["Catalog.Flatten"]
        F --> G["List<Repository>"]
    end
```
*Sources: [LlamaApp.HuggingFace/Catalog.cs:18-42](), [LlamaApp.HuggingFace/Catalog.cs:94-118]() *

---

## 2. Model Source Abstractions (`IModelSource` and `Repository`)

To decouple model presentation layers from specific storage backends or remote endpoints, the codebase relies on the `IModelSource` interface and the `IModel` abstraction [LlamaApp.Common/IModelSource.cs:3-7].

- `IModel`: Defines the contract for any model representation, exposing properties such as `Name` and the computed `ServerModelId` (formatted as `<repo>:<quant>` or `<repo>` when quantization is omitted) required by the `/models/load` REST contract [LlamaApp.HuggingFace/Repository.cs:10-22].
- `IModelSource`: Defines asynchronous methods for retrieving collections of models (`GetModelsAsync<T>()`) and locally available models (`GetLocalModelsAsync<T>()`) [LlamaApp.Common/IModelSource.cs:3-7].

The `Catalog` class implements `IModelSource`, routing remote catalog queries through `FetchAsync()` and local cache scans through `FetchLocalAsync()` [LlamaApp.HuggingFace/Catalog.cs:15-149].

```mermaid
graph TD
    subgraph "Code Entity Space"
        IS["IModelSource"] -->|Implemented by| CAT["Catalog"]
        IM["IModel"] -->|Implemented by| REP["Repository"]
        CAT -->|GetModelsAsync| REP
        CAT -->|GetLocalModelsAsync| REP
    end
```
*Sources: [LlamaApp.Common/IModelSource.cs:3-7](), [LlamaApp.HuggingFace/Catalog.cs:15-149](), [LlamaApp.HuggingFace/Repository.cs:10-22]() *

---

## 3. HubClient Search, Repository File Trees, and Error Classification

The `HubClient` class manages direct queries against the Hugging Face Hub REST API (`GET /api/models`), filtering exclusively for repositories tagged with `gguf` to ensure compatibility with the `llama.cpp` server [LlamaApp.HuggingFace/HubClient.cs:29-161]. Additionally, `HubClient` supports repository file tree inspection (`GET /api/models/{repo}/tree/{revision}`) to list files and support sidecar/draft-head detection [LlamaApp.LlamaCpp.Tests/HubRepoFilesTests.cs:7-12].

### Hub Search Error Classification & Download Failures
When network or rate-limit failures occur during hub searches or model actions, standard HTTP exceptions are intercepted and re-thrown as `HubSearchException` [LlamaApp.HuggingFace/HubClient.cs:18-27]. This custom exception inherits from `HttpRequestException` to preserve compatibility with existing catch clauses while exposing the numeric HTTP `Status` property [LlamaApp.HuggingFace/HubClient.cs:14-27]. Furthermore, download failures are processed and classified via `DownloadFailurePresentation` and `DownloadFailureClassifier` to supply friendly headlines, actionable guidance, and truncated raw error details for UI toasts and logs [Views/DownloadFailurePresentation.cs:17-53].

```mermaid
graph TD
    subgraph "Natural Language Space"
        NS1["Hub API Search or Repo Request"] --> NS2["HTTP Status Rejection or Transport Failure"]
        NS2 --> NS3["Toast Notification and UI Status Banner"]
    end
    subgraph "Code Entity Space"
        CE1["HubClient.ListRepoFileSizesAsync"] -->|Non-success Status| CE2["HubSearchException"]
        CE3["DownloadFailurePresentation.ClassifyReport"] -->|ModelDownloadProgress.Failed| CE4["DownloadFailureClassifier.Classify"]
        CE4 --> CE5["DownloadFailurePresentation.ToastBody"]
    end
```
*Sources: [LlamaApp.HuggingFace/HubClient.cs:18-27](), [LlamaApp.LlamaCpp.Tests/HubRepoFilesTests.cs:150-167](), [Views/DownloadFailurePresentation.cs:29-53]() *

---

## 4. User Authentication and Avatars (`WhoAmI`)

Authenticated interactions with the Hugging Face Hub (such as lifting anonymous rate limits) are managed via `HubClient.HubUserInfoClient` [LlamaApp.HuggingFace/HubClient.cs:45-140]. 

- **Token Injection**: When an API token is present, requests attach a standard `Authorization: Bearer <token>` header [LlamaApp.HuggingFace/HubClient.cs:88-90].
- **Profile Resolution**: The `WhoAmI(CancellationToken)` method queries `GET /whoami-v2` [LlamaApp.HuggingFace/HubClient.cs:71-78]. 
- **Resilience**: A non-success response (e.g., an expired or revoked token returning `401` or `403`) is treated as an expected unauthenticated state rather than a fatal exception, returning `null` to prevent background tasks from disrupting the application [LlamaApp.HuggingFace/HubClient.cs:92-103].
- **Avatar Filtering**: The parsed `UserInfo` record extracts `Id`, `Name`, and `AvatarUrl` [LlamaApp.HuggingFace/HubClient.cs:51-61]. Avatar URLs pass through strict sanitization to verify they originate from trusted domains before rendering [LlamaApp.HuggingFace/HubClient.cs:130-132].

```mermaid
graph TD
    subgraph "Code Entity Space"
        UIC["HubUserInfoClient.WhoAmI"] -->|GET /whoami-v2 with Bearer token| REQ["HttpRequestMessage"]
        REQ -->|SendAsync| RESP["HttpResponseMessage"]
        RESP -->|Parsed DTO| UIREC["UserInfo record Id, Name, AvatarUrl"]
    end
```
*Sources: [LlamaApp.HuggingFace/HubClient.cs:45-140]() *

---

## 5. Local Cache Scanning and Enrichment

In addition to querying remote registries, `Catalog` scans local Hugging Face cache directories (`~/.cache/huggingface/hub`) to enumerate downloaded model builds [LlamaApp.HuggingFace/Catalog.cs:139-170].

The `FetchLocalAsync` method executes the following data-flow sequence:
1. Verifies the existence of the target cache directory [LlamaApp.HuggingFace/Catalog.cs:161-162].
2. Fetches remote catalog metadata to construct an in-memory repository lookup dictionary [LlamaApp.HuggingFace/Catalog.cs:164-170].
3. Scans local snapshot directories, parsing GGUF file sizes and matching them against catalog definitions [LlamaApp.HuggingFace/Catalog.cs:159-170].
4. Enriches local entries with rich metadata (display names, parameter counts, licenses, and featured flags) when a matching repository ID is found; otherwise, it falls back to basic cache-derived metadata [LlamaApp.HuggingFace/Catalog.cs:153-158].

```mermaid
graph TD
    subgraph "Code Entity Space"
        FLA["Catalog.FetchLocalAsync"] -->|Scans Directory| DIR["~/.cache/huggingface/hub"]
        DIR -->|Matches Repo ID| LUP["Remote Catalog Dictionary Lookup"]
        LUP -->|Enriches Metadata| REPO["Repository Record Instance"]
    end
```
*Sources: [LlamaApp.HuggingFace/Catalog.cs:139-170]() *

---

# Page: Downloads and Progress Tracking

# Downloads and Progress Tracking

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [Assets/huggingface.svg](Assets/huggingface.svg)
- [LlamaApp.Common/DeepLink.cs](LlamaApp.Common/DeepLink.cs)
- [LlamaApp.Common/DownloadFailureClassifier.cs](LlamaApp.Common/DownloadFailureClassifier.cs)
- [LlamaApp.Common/HubSearchFailureClassifier.cs](LlamaApp.Common/HubSearchFailureClassifier.cs)
- [LlamaApp.Common/InstanceHandoff.cs](LlamaApp.Common/InstanceHandoff.cs)
- [LlamaApp.Common/ModelDownloadProgress.cs](LlamaApp.Common/ModelDownloadProgress.cs)
- [LlamaApp.LlamaCpp.Tests/DeepLinkTests.cs](LlamaApp.LlamaCpp.Tests/DeepLinkTests.cs)
- [LlamaApp.LlamaCpp.Tests/DownloadFailureClassifierTests.cs](LlamaApp.LlamaCpp.Tests/DownloadFailureClassifierTests.cs)
- [LlamaApp.LlamaCpp.Tests/InstanceHandoffTests.cs](LlamaApp.LlamaCpp.Tests/InstanceHandoffTests.cs)
- [LlamaApp.LlamaCpp.Tests/LlamaManagerDownloadTests.cs](LlamaApp.LlamaCpp.Tests/LlamaManagerDownloadTests.cs)
- [LlamaApp.LlamaCpp.Tests/SseFailureExtractionTests.cs](LlamaApp.LlamaCpp.Tests/SseFailureExtractionTests.cs)
- [LlamaApp.Tests/DownloadFailurePresentationTests.cs](LlamaApp.Tests/DownloadFailurePresentationTests.cs)
- [LlamaApp.Tests/EmptyStatePresentationTests.cs](LlamaApp.Tests/EmptyStatePresentationTests.cs)
- [LlamaApp.Tests/ExplorerRevealTests.cs](LlamaApp.Tests/ExplorerRevealTests.cs)
- [LlamaApp.Tests/SelectQuantTests.cs](LlamaApp.Tests/SelectQuantTests.cs)
- [QuantSelection.cs](QuantSelection.cs)
- [Views/EmptyStatePresentation.cs](Views/EmptyStatePresentation.cs)
- [Views/ExplorerReveal.cs](Views/ExplorerReveal.cs)

</details>



The downloads and progress tracking subsystem is responsible for initiating GGUF model downloads through the local llama.cpp server, processing Server-Sent Events (SSE) streams for real-time byte and percentage progress via stateful accumulation, mapping raw failures to actionable user-facing categories, and rendering high-performance determinate/indeterminate progress indicators without WinUI template artifacts.

---

### 3.2.1 Core Download API and `DownloadModelAsync` Architecture

Model downloads are managed by the runtime integration layer through `LlamaManager`, communicating with the background llama.cpp server instance. Models are represented by the `IModel` interface, which distinguishes between the bare repository name used for local cache matching and the fully qualified `ServerModelId` required by the server's router endpoints (`POST /models`, `/models/load`, `/models/sse`) [LlamaApp.Common/IModel.cs:1-32]().

When a download is initiated, the caller passes the canonical repo-and-quant identifier (e.g., `ggml-org/gemma-3-270m-it-qat-GGUF:Q4_0`) to the server. This prevents the server from resolving an unintended default quantization variant [LlamaApp.Common/IModel.cs:10-20]().

```mermaid
graph TD
    UI["ModelItemViewModel"] -->|"Trigger Download"| LM["LlamaManager.DownloadModelAsync"]
    LM -->|"POST /models (Repo:Quant)"| Server["llama.cpp Server"]
    Server -->|"GET /models/sse"| SSE["SSE Stream Client"]
    SSE -->|"Yields Progress Events"| Progress["IProgress<ModelDownloadProgress>"]
    
    classDef default fill:#fff,stroke:#333,stroke-width:1px;
```
*Diagram 1: Natural Language Space to Code Entity Space for the download initiation lifecycle.*

Sources: [LlamaApp.Common/IModel.cs:1-32]()

---

### 3.2.2 Server SSE Progress Accumulation and Event Matching

As files download, the llama.cpp server broadcasts state updates over a Server-Sent Events stream (`/models/sse`). Because the server references active downloads by their bare repository identifier while downloads are initiated with explicit quantization suffixes, `LlamaManager` utilizes strict event-matching rules [LlamaApp.LlamaCpp.Tests/LlamaManagerDownloadTests.cs:1-44]().

The `LlamaManager.SameDownloadModel` helper evaluates incoming SSE notifications against active download tasks across several matching strategies:
1. **Exact Match**: Full canonical strings match case-insensitively (`ggml-org/gemma-3-4b-it-GGUF:Q4_0`) [LlamaApp.LlamaCpp.Tests/LlamaManagerDownloadTests.cs:16-24]().
2. **Bare Repo Fallback**: A server event reporting a bare repo id (`ggml-org/gemma-3-4b-it-GGUF`) matches a download matching that repository name with an active quantization suffix [LlamaApp.LlamaCpp.Tests/LlamaManagerDownloadTests.cs:25-29]().
3. **Wildcard Broadcast**: A wildcard (`*`) matches any active stream [LlamaApp.LlamaCpp.Tests/LlamaManagerDownloadTests.cs:30-34]().

Progress data is encapsulated in the `ModelDownloadProgress` record and processed through `ModelDownloadProgressAccumulator` [LlamaApp.Common/ModelDownloadProgress.cs:1-119](). Because llama.cpp may emit complete progress maps in one event and only active files in the next, the accumulator retains omitted files across SSE ticks, prevents multi-GB downloads from appearing to restart, and uses high-water marks to handle late-discovered sidecars (such as `mmproj.gguf` or `drafter.gguf`) without regressive UI jumps [LlamaApp.Common/ModelDownloadProgress.cs:46-119](), [LlamaApp.LlamaCpp.Tests/LlamaManagerDownloadTests.cs:48-106]().

```csharp
public sealed class ModelDownloadProgressAccumulator
{
    private readonly Dictionary<string, (long Done, long Total)> _files =
        new(StringComparer.Ordinal);
    private double _fraction;

    public ModelDownloadProgress Observe(string model, JsonElement data) { ... }
}
```
*[LlamaApp.Common/ModelDownloadProgress.cs:63-67]()*

When downloads encounter failures, SSE `download_failed` payloads are processed via `LlamaManager.ExtractFailureDetail`. This method safely inspects JSON structures (supporting nested error objects and top-level message properties) without throwing on malformed or empty data fields like `data:{}` [LlamaApp.LlamaCpp.Tests/SseFailureExtractionTests.cs:1-73]().

Sources: [LlamaApp.LlamaCpp.Tests/LlamaManagerDownloadTests.cs:1-130](), [LlamaApp.Common/ModelDownloadProgress.cs:1-119](), [LlamaApp.LlamaCpp.Tests/SseFailureExtractionTests.cs:1-73]()

---

### 3.2.3 UI Representation: Custom Progress Rings and Arc Geometry

Model list rows render download progress and loading states using a custom lightweight control, `ModelProgressRing`, backed by `ProgressArcPresentation` math [Views/ProgressArcPresentation.cs:1-94](), [Views/ModelProgressRing.xaml.cs:1-124]().

Standard WinUI 3 `ProgressRing` controls render an unwanted background disk behind their value arc even when styled with `Background="Transparent"`. To resolve this, `ModelProgressRing` draws a standalone path geometry representing only the progress arc [Views/ModelProgressRing.xaml.cs:1-16]().

```mermaid
graph TD
    Fraction["ModelDownloadProgress.Fraction"] --> Compute["ProgressArcPresentation.Compute"]
    Compute -->|"Returns (endX, endY, largeArc, full)"| ArcGen["ProgressArcPresentation.Arc"]
    ArcGen -->|"Outputs Geometry"| Path["Path.Data"]
    Path --> Render["ModelProgressRing UserControl"]
    
    classDef default fill:#fff,stroke:#333,stroke-width:1px;
```
*Diagram 2: Data transformation pipeline for determinate progress arc geometry.*

`ProgressArcPresentation.Compute` validates and clamps input completion fractions (0.0 to 1.0), calculating clock-sweep coordinates starting from 12 o'clock [Views/ProgressArcPresentation.cs:75-94](). When fractions approach completion ($\ge 0.999$), it returns an `EllipseGeometry` to prevent arc collapse anomalies [Views/ProgressArcPresentation.cs:83-85]().

Sources: [LlamaApp.Tests/ProgressArcPresentationTests.cs:1-96](), [Views/ProgressArcPresentation.cs:1-94](), [Views/ModelProgressRing.xaml.cs:1-124](), [Views/ModelProgressRing.xaml:1-41]()

---

### 3.2.4 Pause, Resume, and Cancellation Controls

Downloads execute asynchronously through cancellation-token-aware pipelines. Users can cancel or pause in-flight model operations. When cancellation is triggered:
- The UI invokes cancellation tokens propagated down to the HTTP transport and server supervisor layers.
- Partial file cleanup and state persistence are handled by the local file cache and model registry.
- State machines transition the `ModelItemViewModel` from downloading back to idle or error presentation.

Sources: [LlamaApp.Common/ModelDownloadProgress.cs:1-33]()

---

### 3.2.5 Download Failure Classification and Presentation

Raw download errors, transport exceptions, and HTTP status codes are processed by `DownloadFailureClassifier` to produce user-actionable diagnostics via the `DownloadFailure` record [LlamaApp.Common/DownloadFailureClassifier.cs:1-175]().

The classifier evaluates inputs in a strict precedence order:
1. **HTTP Status Codes**: Explicit `401` or `403` responses categorize as `DownloadFailureKind.Gated`; `404` categorizes as `DownloadFailureKind.NotFound` [LlamaApp.Common/DownloadFailureClassifier.cs:127-132]().
2. **Error Message Patterns**: Substrings indicating disk exhaustion (`ENOSPC`, `no space left`), connectivity drops (`connection reset`, `broken pipe`), or gated model repos are matched against known patterns [LlamaApp.Common/DownloadFailureClassifier.cs:63-108](). This correctly intercepts server-side `500` wrappers that wrap Hugging Face access errors [LlamaApp.LlamaCpp.Tests/DownloadFailureClassifierTests.cs:57-68]().
3. **Exception Types**: Transport-level exceptions such as `SocketException` or `HttpRequestException` map to `DownloadFailureKind.ConnectionLost` [LlamaApp.Common/DownloadFailureClassifier.cs:141-143]().
4. **Fallback**: Unrecognized failures default to `DownloadFailureKind.Unknown`, preserving the verbatim `RawDetail` payload for debugging [LlamaApp.Common/DownloadFailureClassifier.cs:162-164]().

```csharp
public sealed record DownloadFailure(
    DownloadFailureKind Kind,
    string Headline,
    string Guidance,
    string? RawDetail);
```
*[LlamaApp.Common/DownloadFailureClassifier.cs:40-44]()*

Sources: [LlamaApp.Common/DownloadFailureClassifier.cs:1-175](), [LlamaApp.LlamaCpp.Tests/DownloadFailureClassifierTests.cs:1-163]()

---

# Page: Local Models: Import, Enrolled Folders and File Location

# Local Models: Import, Enrolled Folders and File Location

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LlamaApp.Common/GgufFile.cs](LlamaApp.Common/GgufFile.cs)
- [LlamaApp.Common/Properties/AssemblyInfo.cs](LlamaApp.Common/Properties/AssemblyInfo.cs)
- [LlamaApp.HuggingFace/ModelFamily.cs](LlamaApp.HuggingFace/ModelFamily.cs)
- [LlamaApp.LlamaCpp.Tests/ContextMemoryEstimateTests.cs](LlamaApp.LlamaCpp.Tests/ContextMemoryEstimateTests.cs)
- [LlamaApp.LlamaCpp.Tests/EnrolledFolderScannerTests.cs](LlamaApp.LlamaCpp.Tests/EnrolledFolderScannerTests.cs)
- [LlamaApp.LlamaCpp.Tests/EnrolledFolderWatcherTests.cs](LlamaApp.LlamaCpp.Tests/EnrolledFolderWatcherTests.cs)
- [LlamaApp.LlamaCpp.Tests/GgufMetadataTests.cs](LlamaApp.LlamaCpp.Tests/GgufMetadataTests.cs)
- [LlamaApp.LlamaCpp.Tests/LocalModelImportTests.cs](LlamaApp.LlamaCpp.Tests/LocalModelImportTests.cs)
- [LlamaApp.LlamaCpp.Tests/ManagedModelsDirMigrationTests.cs](LlamaApp.LlamaCpp.Tests/ManagedModelsDirMigrationTests.cs)
- [LlamaApp.LlamaCpp.Tests/ModelFileLocatorTests.cs](LlamaApp.LlamaCpp.Tests/ModelFileLocatorTests.cs)
- [LlamaApp.LlamaCpp.Tests/ModelIdSafetyTests.cs](LlamaApp.LlamaCpp.Tests/ModelIdSafetyTests.cs)
- [LlamaApp.LlamaCpp.Tests/ZombieArtifactTests.cs](LlamaApp.LlamaCpp.Tests/ZombieArtifactTests.cs)
- [LlamaApp.LlamaCpp/ContextMemoryEstimate.cs](LlamaApp.LlamaCpp/ContextMemoryEstimate.cs)
- [LlamaApp.LlamaCpp/EnrolledFolderScanner.cs](LlamaApp.LlamaCpp/EnrolledFolderScanner.cs)
- [LlamaApp.LlamaCpp/EnrolledFolderWatcher.cs](LlamaApp.LlamaCpp/EnrolledFolderWatcher.cs)
- [LlamaApp.LlamaCpp/GgufMetadata.cs](LlamaApp.LlamaCpp/GgufMetadata.cs)
- [LlamaApp.LlamaCpp/LocalModelImport.cs](LlamaApp.LlamaCpp/LocalModelImport.cs)
- [LlamaApp.LlamaCpp/ModelFileLocator.cs](LlamaApp.LlamaCpp/ModelFileLocator.cs)
- [Views/MissingSnapshotTracker.cs](Views/MissingSnapshotTracker.cs)
- [Views/ModelPresence.cs](Views/ModelPresence.cs)

</details>



## Purpose and Scope
This page details how Llama for Windows handles local models outside the remote Hugging Face Hub catalog. This encompasses importing arbitrary `.gguf` files via the OS "Open With" mechanism, migrating managed model directories to bypass MSIX virtualization constraints, recursively scanning and watching user-enrolled folders, parsing GGUF file structures and magic bytes, locating model files on disk, tracking model presence with snapshot hysteresis, and revealing files in Windows Explorer.

---

## 1. Managed Models Directory and Migration
The application maintains a centralized managed models directory. To ensure that out-of-package server instances (which run outside MSIX container identity virtualization) can read imported models, the directory is rooted in the user profile (`%USERPROFILE%\.llama\models`) rather than `%LOCALAPPDATA%\Llama` [LlamaApp.LlamaCpp.Tests/LocalModelImportTests.cs:163-175]().

The migration mechanism (`LlamaManager.MigrateManagedModelsDir`) handles legacy layouts during early app startup. It moves existing content idempotently, resolves collisions by preserving target entries, and handles file locks gracefully without faulting initialization [LlamaApp.LlamaCpp.Tests/ManagedModelsDirMigrationTests.cs:7-15]().

Sources:
- `LlamaApp.LlamaCpp.Tests/LocalModelImportTests.cs` [LlamaApp.LlamaCpp.Tests/LocalModelImportTests.cs:163-175]()
- `LlamaApp.LlamaCpp.Tests/ManagedModelsDirMigrationTests.cs` [LlamaApp.LlamaCpp.Tests/ManagedModelsDirMigrationTests.cs:7-106]()

---

## 2. Local Model Import and "Open With" Flow
When a user opens a `.gguf` file via Windows shell integration, `LocalModelImport.Import` brings the file into the managed models directory so the llama.cpp server router can discover and load it via `POST /models/load` [LlamaApp.LlamaCpp/LocalModelImport.cs:29-58]().

### Import Mechanics and Sidecar Collection
To avoid duplicating large files (e.g., 40 GB models), the importer attempts to create a hard link using `File.CreateHardLink` on the same volume, falling back to a file copy if cross-volume constraints apply [LlamaApp.LlamaCpp/LocalModelImport.cs:54-58](). `LocalModelImport.CollectModelFiles` scans for auxiliary companion files such as `mmproj` vision projectors, speculative execution draft heads, and multi-shard file sets [LlamaApp.LlamaCpp/LocalModelImport.cs:108-110]().

Diagram: Code Entity Flow for Local Model Import
```mermaid
graph TD
    UserOpen[""Open With .gguf""] -->|Calls| ImportMethod[""LocalModelImport.Import(string sourcePath, string modelsDir)""]
    ImportMethod --> CheckVol{"\"Same Volume?\""}
    CheckVol -->|Yes| LinkFile["\"File.CreateHardLink\""]
    CheckVol -->|No| CopyFile["\"File.Copy Fallback\""]
    LinkFile --> CollectFiles["\"LocalModelImport.CollectModelFiles\""]
    CopyFile --> CollectFiles
    CollectFiles --> DeriveId["\"LocalModelImport.DeriveModelId\""]
    DeriveId --> TargetDir["\"ManagedModelsDir (.llama/models)\""]

    classDef default fill:#fff,stroke:#333,stroke-width:2px;
```
*Sources: `LlamaApp.LlamaCpp/LocalModelImport.cs` [LlamaApp.LlamaCpp/LocalModelImport.cs:79-97]*, `LlamaApp.LlamaCpp.Tests/LocalModelImportTests.cs` [LlamaApp.LlamaCpp.Tests/LocalModelImportTests.cs:60-142]()*

Sources:
- `LlamaApp.LlamaCpp/LocalModelImport.cs` [LlamaApp.LlamaCpp/LocalModelImport.cs:29-154]()
- `LlamaApp.LlamaCpp.Tests/LocalModelImportTests.cs` [LlamaApp.LlamaCpp.Tests/LocalModelImportTests.cs:60-142]()

---

## 3. Enrolled Folders: Scanning and File Watching
Users can designate arbitrary local directories for model discovery via Settings. `EnrolledFolderScanner.Scan` recursively walks these directories to find `.gguf` files while avoiding recursive junction loops and skipping excluded paths (such as the Hugging Face cache or managed models directory) [LlamaApp.LlamaCpp/EnrolledFolderScanner.cs:40-60]().

### File Watching and Debouncing
`EnrolledFolderWatcher` uses `FileSystemWatcher` to monitor enrolled directories for model additions, deletions, and renames. `EnrolledFolderWatcher.IsNoiseName` filters out OS and editor churn like `desktop.ini`, `Thumbs.db`, `.DS_Store`, and temporary files [LlamaApp.LlamaCpp/EnrolledFolderWatcher.cs:126-142](). To prevent event storms during bulk copy operations, changes are coalesced using a quiet-period debounce timer bounded by a maximum latency deadline [LlamaApp.LlamaCpp/EnrolledFolderWatcher.cs:5-16]().

Sources:
- `LlamaApp.LlamaCpp/EnrolledFolderScanner.cs` [LlamaApp.LlamaCpp/EnrolledFolderScanner.cs:40-140]()
- `LlamaApp.LlamaCpp/EnrolledFolderWatcher.cs` [LlamaApp.LlamaCpp/EnrolledFolderWatcher.cs:5-150]()
- `LlamaApp.LlamaCpp.Tests/EnrolledFolderWatcherTests.cs` [LlamaApp.LlamaCpp.Tests/EnrolledFolderWatcherTests.cs:70-143]()

---

## 4. Metadata Parsing and File Location
Model files are verified for structural integrity using `GgufFile.HasGgufMagic`, which reads the initial four magic bytes (`GGUF`) from the file stream while supporting symbolic links and reparse points [LlamaApp.Common/GgufFile.cs:23-38](). 

`GgufMetadata.ReadContextInfoAsync` parses the GGUF header to extract architecture geometry, block counts, and context length limits without reading gigabytes of tensor payload [LlamaApp.LlamaCpp/GgufMetadata.cs:54-68]().

`ModelFileLocator.TryFind` resolves model identifiers to concrete file paths on disk by probing Hugging Face hub cache structures and flat layouts, screening out stub artifacts or incomplete downloads that lack valid GGUF magic bytes [LlamaApp.LlamaCpp/ModelFileLocator.cs:35-36]().

Diagram: Code Entity Flow for Metadata and File Location
```mermaid
graph TD
    ServerId["\"Server Model ID (owner/repo:quant)\""] --> Locator["\"ModelFileLocator.TryFind\""]
    Locator --> ProbeCache{"\"Probe Hub/Flat Cache\""}
    ProbeCache --> Found["\"ModelFileLocator.LocatedModel\""]
    Found --> MetadataReader["\"GgufMetadata.ReadContextInfoAsync\""]
    MetadataReader --> StreamParser["\"GgufMetadata.ParseCore\""]
    StreamParser --> MagicCheck["\"GgufFile.HasGgufMagic\""]
    MagicCheck --> ContextInfo["\"GgufContextInfo Output\""]

    classDef default fill:#fff,stroke:#333,stroke-width:2px;
```
*Sources: `LlamaApp.LlamaCpp/ModelFileLocator.cs` [LlamaApp.LlamaCpp/ModelFileLocator.cs:35-80]*, `LlamaApp.LlamaCpp/GgufMetadata.cs` [LlamaApp.LlamaCpp/GgufMetadata.cs:54-85]*, `LlamaApp.Common/GgufFile.cs` [LlamaApp.Common/GgufFile.cs:23-38]()*

Sources:
- `LlamaApp.Common/GgufFile.cs` [LlamaApp.Common/GgufFile.cs:9-52]()
- `LlamaApp.LlamaCpp/GgufMetadata.cs` [LlamaApp.LlamaCpp/GgufMetadata.cs:36-68]()
- `LlamaApp.LlamaCpp/ModelFileLocator.cs` [LlamaApp.LlamaCpp/ModelFileLocator.cs:25-80]()

---

## 5. Model Presence, Missing Snapshots, and Explorer Reveal
To maintain a responsive UI when files are deleted outside the application, the UI layer combines presence evaluation, snapshot hysteresis, and shell integration.

```mermaid
graph TD
    A["\"Server Model State\""] --> B["\"ModelPresence.EffectivelyPresent\""]
    B --> C["\"MissingSnapshotTracker.Observe\""]
    C --> D{"\"Missed Threshold N?\""}
    D -->|"No"| E["\"Retain Row\""]
    D -->|"Yes"| F["\"Remove Missing Row\""]
    G["\"User Request: Show in Explorer\""] --> H["\"ExplorerReveal.BuildReveal\""]
    H --> I["\"explorer.exe /select,path\""]

    classDef default fill:#fff,stroke:#333,stroke-width:2px;
```
*Sources: `Views/ModelPresence.cs` [Views/ModelPresence.cs:20-35]*, `Views/MissingSnapshotTracker.cs` [Views/MissingSnapshotTracker.cs:11-64]*, `Views/ExplorerReveal.cs` [Views/ExplorerReveal.cs:11-39]()*

### Component Roles
- **`ModelPresence`**: Determines whether a server-reported model ID is effectively present by verifying active busy states or checking disk file existence [Views/ModelPresence.cs:20-35]().
- **`MissingSnapshotTracker`**: Implements hysteresis by requiring a model to be absent across multiple consecutive authoritative snapshots before its UI row is removed, preventing flicker from temporary network dropouts or rescan timing [Views/MissingSnapshotTracker.cs:11-64]().
- **`ExplorerReveal`**: Constructs command arguments for `explorer.exe` using `/select,"path"` to highlight the model file in Windows Explorer, safely validating paths against injection characters [Views/ExplorerReveal.cs:11-39]().

Sources:
- `Views/ModelPresence.cs` [Views/ModelPresence.cs:20-35]()
- `Views/MissingSnapshotTracker.cs` [Views/MissingSnapshotTracker.cs:11-64]()
- `Views/ExplorerReveal.cs` [Views/ExplorerReveal.cs:11-39]()

---

# Page: User Interface

# User Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Views/MainWindow.xaml](Views/MainWindow.xaml)
- [Views/MainWindow.xaml.cs](Views/MainWindow.xaml.cs)

</details>



## Purpose and Scope

The `LlamaApp` presentation layer is built on WinUI 3 and Windows App SDK, styled as a lightweight system tray companion that mirrors a native macOS menu-bar utility on Windows 11 `[Views/MainWindow.xaml:12-16]()`. Rather than operating as a conventional multi-window desktop application, the primary entry point is a borderless, Mica-backed flyout anchored to the system notification area, backed by a global spotlight chat overlay, a settings window, and detailed model views.

For detailed specifications, see the child pages:
- [Tray Icon and Flyout Window](#4.1) — TrayIconManager (`H.NotifyIcon`), retry loop, taskbar restart, theme-aware icons, MainWindow flyout positioning, window corners, notifications.
- [Model List and ModelItem State Machine](#4.2) — `MainWindow.xaml` templates and selectors, `ModelItem` view-model flags and reconciliation, progress ring/arc, empty state, recommended filtering, browse tail refresh, avatar cache.
- [Hub Search UI](#4.3) — Hub search section: `HubModelItemViewModel`, `HubRowPresentation`, pagination, results template selector, search failure presentation and avatar fetch gate.
- [Details Views for Models and Families](#4.4) — `ModelItemDetailsViewModel` / `ModelFamilyDetailsViewModel`, host interfaces, context ladder, quantization presentation, hardware fit badges, API request (curl) builder.
- [Spotlight Overlay and WebView2 Chat](#4.5) — `OverlayWindow` `WS_POPUP` styling, `Alt+Space` global hotkey, `WebView2` prewarm, auth header injection, prompt/image injection into the WebUI composer.
- [Settings Window and Persistence](#4.6) — Settings singleton and `settings.json`, DPAPI-protected secrets, `NavigationView` layout, folder pickers, KV cache types, idle unload, max loaded models.
- [Assets and Branding](#4.7) — `Assets/` layout: app icons, splash/store logos at multiple scales, model brand logos (light/dark variants), Fit badges SVGs, brand name mapping.

---

## High-Level UI Architecture

The presentation layer connects user intent to the underlying `LlamaManager` server supervisor and Hugging Face client libraries. The following diagram illustrates how user-facing components map to codebase entities across natural language and code spaces.

```mermaid
graph TD
    subgraph "Natural Language Space"
        Tray["System Tray Icon"] --> Flyout["Main Flyout Window"]
        GlobalHotkey["Alt+Space Hotkey"] --> Overlay["Spotlight Chat Overlay"]
        ModelRow["Model List Row"] --> Details["Model Details View"]
        SettingsNav["Settings Navigation"] --> SettingsWin["Settings Window"]
    end

    subgraph "Code Entity Space"
        Tray --> TIM["TrayIconManager.cs"]
        Flyout --> MW["Views/MainWindow.xaml"]
        GlobalHotkey --> OW["Views/OverlayWindow.cs"]
        ModelRow --> MI["Views/ModelItem.cs"]
        Details --> MVD["Views/ModelItemDetailsViewModel.cs"]
        SettingsWin --> ST["Views/SettingsWindow.xaml"]
    end
```
*Diagram 1: Natural Language to Code Entity Mapping for UI Components*

Sources: `[TrayIconManager.cs:1-62]()`, `[Views/MainWindow.xaml:12-40]()`, `[Views/ModelItem.cs:9-16]()`

---

## 4.1 Tray Icon and Flyout Window

The system tray integration is managed by `TrayIconManager`, utilizing low-level Win32 `H.NotifyIcon.Core` bindings rather than background thread wrappers `[TrayIconManager.cs:28-47]()`. It provides crash-safe tray icon creation with exponential retries during explorer restarts or early logon phases, theme-aware icon switching (`llama.ico` vs `llama-white.ico`) reacting to system color changes, and anchor positioning for `MainWindow` `[TrayIconManager.cs:52-105]()`.

For details, see [Tray Icon and Flyout Window](#4.1).

Sources: `[TrayIconManager.cs:1-140]()`, `[Views/MainWindow.xaml:1-40]()`

---

## 4.2 Model List and ModelItem State Machine

The core interface inside `MainWindow` presents downloaded models, browse catalogs, and active processing states through a single unified `ListView` utilizing custom data templates and item selectors `[Views/MainWindow.xaml:52-61]()`. The underlying view-model `ModelItem` implements `INotifyPropertyChanged` to orchestrate dynamic glyph visibility, state machines for downloading, pausing, loading, and file path reconciliation `[Views/ModelItem.cs:9-32]()`. Formatting helpers such as `DownloadProgressPresentation` compute smoothed transfer rates and ETAs `[Views/DownloadProgressPresentation.cs:9-10]()`.

For details, see [Model List and ModelItem State Machine](#4.2).

```mermaid
graph TD
    subgraph "State Machine Space"
        Idle["ModelItem (Idle)"] -->|Start Download| Downloading["ModelItem (IsDownloading = true)"]
        Downloading -->|Pause Click| Paused["ModelItem (DownloadPaused = true)"]
        Paused -->|Resume Click| Downloading
        Downloading -->|Completion| Cached["ModelItem (FilePath Set)"]
        Cached -->|Play Click| Loading["ModelItem (IsLoading = true)"]
        Loading -->|Server Ready| Loaded["ModelItem (IsLoaded = true)"]
    end

    subgraph "Code Implementation"
        Idle -.-> MI["Views/ModelItem.cs"]
        Downloading -.-> DPP["Views/DownloadProgressPresentation.cs"]
        Loading -.-> LM["Llama.LlamaManager.cs"]
    end
```
*Diagram 2: ModelItem State Machine and Download Presentation Flow*

Sources: `[Views/ModelItem.cs:15-136]()`, `[Views/DownloadProgressPresentation.cs:1-78]()`, `[Views/MainWindow.xaml:52-65]()`

---

## 4.3 Hub Search UI

The Hub search section offers live querying of Hugging Face repositories directly within the flyout. It combines `HubModelItemViewModel` with paginated row presentations, dedicated template selectors for search results, failure classification handlers, and avatar fetch throttling gates.

For details, see [Hub Search UI](#4.3).

Sources: `[Views/MainWindow.xaml:25-28]()`, `[Views/ModelItem.cs:15-42]()`

---

## 4.4 Details Views for Models and Families

When a user selects an installed model or catalog family item, `ModelItemDetailsViewModel` and `ModelFamilyDetailsViewModel` expose comprehensive deep-dive properties. These include host interface bindings, context length ladders, quantization tier breakdowns, hardware fit warning badges, and an integrated cURL API request builder.

For details, see [Details Views for Models and Families](#4.4).

Sources: `[Views/ModelItem.cs:137-166]()`, `[Views/MainWindow.xaml:85-103]()`

---

## 4.5 Spotlight Overlay and WebView2 Chat

The spotlight overlay (`OverlayWindow`) renders as a borderless `WS_POPUP` window activated globally via `Alt+Space`. It hosts a prewarmed `WebView2` instance executing the embedded WebUI, automatically injecting authentication headers, prompt payloads, and image attachments into the active chat composer.

For details, see [Spotlight Overlay and WebView2 Chat](#4.5).

Sources: `[Views/MainWindow.xaml.cs:41-52]()`

---

## 4.6 Settings Window and Persistence

Application configuration is centralized through a singleton settings manager persisting to `settings.json`. Secrets are protected via Windows DPAPI. The UI presents a fluent `NavigationView` organizing runtime parameters, custom folder pickers for model enrollment, KV cache optimizations, idle auto-unload thresholds, and concurrency limits.

For details, see [Settings Window and Persistence](#4.6).

Sources: `[Views/MainWindow.xaml:33-36]()`

---

## 4.7 Assets and Branding

The `Assets/` directory houses visual resources including application icons, multi-scale MSIX splash and store logos, light and dark variants of model brand emblems, quantization fit badge SVGs, and brand mapping dictionaries.

For details, see [Assets and Branding](#4.7).

Sources: `[Views/MainWindow.xaml:75-122]()`

---

# Page: Tray Icon and Flyout Window

# Tray Icon and Flyout Window

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/release.yml](.github/workflows/release.yml)
- [Assets/llama-white.ico](Assets/llama-white.ico)
- [GlobalHotkey.cs](GlobalHotkey.cs)
- [LlamaApp.LlamaCpp.Tests/LlamaManagerPidFileTests.cs](LlamaApp.LlamaCpp.Tests/LlamaManagerPidFileTests.cs)
- [LlamaApp.csproj](LlamaApp.csproj)
- [LlamaApp.sln](LlamaApp.sln)
- [Notifications.cs](Notifications.cs)
- [Package.appxmanifest](Package.appxmanifest)
- [TrayIconManager.cs](TrayIconManager.cs)
- [Views/MainWindow.xaml](Views/MainWindow.xaml)
- [Views/MainWindow.xaml.cs](Views/MainWindow.xaml.cs)
- [WindowCorners.cs](WindowCorners.cs)
- [docs/store-publishing.md](docs/store-publishing.md)

</details>



## Purpose and Scope
This page documents the user interface shell components of Llama for Windows, focusing on the system tray integration (`TrayIconManager`), the borderless WinUI 3 flyout shell (`MainWindow`), system-level window corner styling (`WindowCorners`), and interactive desktop notifications (`Notifications`). Llama runs primarily as a system-tray application rather than a traditional top-level desktop window, mimicking menu-bar patterns on Windows 11.

Sources: `[TrayIconManager.cs:11-62]`, `[Views/MainWindow.xaml.cs:16-24]`, `[WindowCorners.cs:7-13]`, `[Notifications.cs:17-35]()`

---

## Tray Icon Management and Shell Integration

The system tray icon is managed by `TrayIconManager` (`[TrayIconManager.cs:62-399]()`), which interfaces directly with the low-level `H.NotifyIcon.Core` API rather than XAML wrappers. This design avoids background message-loop thread exceptions during shell initialization or explorer restarts.

### Resilient Tray Creation and Retry Loop
During system startup or user logon, `explorer.exe` may not yet be running when the application launches. Calling `Shell_NotifyIcon(NIM_ADD)` prematurely throws errors that could crash unpackaged or packaged processes. `TrayIconManager` solves this by utilizing synchronous base `TrayIcon.Create()` calls wrapped in `CreateTrayIconWithRetryAsync` (`[TrayIconManager.cs:117-140]()`):
* Retries creation up to 60 times with yields, accommodating slow logons without blocking app startup.
* Catches `ObjectDisposedException` and native shell communication failures gracefully.
* Listens to the `TaskbarCreated` message via `_trayIcon.MessageWindow.SubscribeToTaskbarCreated(OnTaskbarCreated)` (`[TrayIconManager.cs:94-94]()`) to re-add the tray icon if `explorer.exe` restarts.

### Theme-Aware Dynamic Icons
Because the default tray glyph is dark, it lacks contrast against dark taskbars. `TrayIconManager` tracks system theme changes by listening to `UISettings.ColorValuesChanged` (`[TrayIconManager.cs:97-97]()`) and reading system theme preferences from `SystemUsesLightTheme`:
* **Light Taskbar:** Loads `llama.ico` (`[TrayIconManager.cs:84-84]()`), a dark-themed glyph.
* **Dark Taskbar:** Loads `llama-white.ico` (`[TrayIconManager.cs:85-85]()`), a high-visibility light glyph.

Diagram: Tray Management Architecture to Code Entities
```mermaid
graph TD
    subgraph "Natural Language Space"
        AppStartup["App Startup & Logon"]
        ExplorerCrash["Explorer Restart / Taskbar Reset"]
        ThemeFlip["OS Theme Change"]
    end

    subgraph "Code Entity Space"
        Ctor["TrayIconManager.Ctor()"]
        RetryLoop["TrayIconManager.CreateTrayIconWithRetryAsync()"]
        SubTaskbar["TrayMessageWindow.SubscribeToTaskbarCreated()"]
        SubTheme["UISettings.ColorValuesChanged"]
        CoreIcon["TrayIcon.Icon"]
    end

    AppStartup -->|Invokes| Ctor
    Ctor -->|Spawns| RetryLoop
    ExplorerCrash -->|Triggers| SubTaskbar
    SubTaskbar -->|Calls| RetryLoop
    ThemeFlip -->|Fires| SubTheme
    SubTheme -->|Updates| CoreIcon
```
Sources: `[TrayIconManager.cs:62-140]()`

---

## MainWindow Flyout Architecture and Positioning

`MainWindow` (`[Views/MainWindow.xaml.cs:16-24]()`) serves as a single-view system tray flyout rather than a standard desktop window. 

### Window Styling and Dimensions
* **Dimensions:** Fixed logical dimensions of 420 DIPs width by 560 DIPs height (`[Views/MainWindow.xaml.cs:32-33]()`), dynamically scaled by the target monitor's DPI to maintain consistent physical layouts.
* **Backdrop:** Borderless Mica backdrop mimicking native Windows 11 flyout aesthetics.
* **Extended Style:** Utilizes `WS_EX_TOOLWINDOW` (`[Views/MainWindow.xaml.cs:35-36]()`) to prevent appearing on the taskbar or Alt+Tab switcher.

### Deactivation and Click-Through Hysteresis
When the flyout loses focus (e.g., the user clicks outside its bounds), it automatically hides. To prevent a race condition where the tray icon click that *dismissed* the window immediately triggers a *re-show* (bouncing it closed), `MainWindow` implements two strict grace periods:
* `DeactivateHideGracePeriodMs` (300 ms): Ignores rapid re-activation signals immediately following a deactivation hide (`[Views/MainWindow.xaml.cs:42-42]()`).
* `ShownDeactivationGraceMs` (250 ms): Suppresses premature deactivations triggered when background processes attempt to reclaim foreground focus (`[Views/MainWindow.xaml.cs:49-49]()`).

Diagram: Flyout Lifecycle and Hysteresis Flow
```mermaid
graph TD
    subgraph "Natural Language Space"
        TrayClick["User Clicks Tray Icon"]
        FocusLost["User Clicks Outside Flyout"]
    end

    subgraph "Code Entity Space"
        Toggle["MainWindow.ShowAsFlyout()"]
        HideMethod["Window.Hide() / SW_HIDE"]
        DeactivateCheck["DeactivateHideGracePeriodMs Check"]
        ShownCheck["ShownDeactivationGraceMs Check"]
    end

    TrayClick -->|Invokes| Toggle
    Toggle -->|State Check| HideMethod
    FocusLost -->|Triggers| DeactivateCheck
    DeactivateCheck -->|Within Window| ShownCheck
    ShownCheck -->|Suppress| HideMethod
```
Sources: `[Views/MainWindow.xaml.cs:16-66]()`

---

## DWM Window Corner Styling

Windows 11 rounds top-level window corners automatically, but radii can vary depending on system policies and window styles. `WindowCorners` (`[WindowCorners.cs:7-13]()`) explicitly enforces standard 8px rounded corners across all app windows (tray flyout, settings, and chat overlay).

```csharp
// Example enforcement via DwmSetWindowAttribute
internal static class WindowCorners
{
    private const int DWMWA_WINDOW_CORNER_PREFERENCE = 33;
    private const int DWMWCP_ROUND = 2;

    public static void ApplyRound8(Window window)
    {
        var hwnd = WindowNative.GetWindowHandle(window);
        var preference = DWMWCP_ROUND;
        DwmSetWindowAttribute(hwnd, DWMWA_WINDOW_CORNER_PREFERENCE, ref preference, sizeof(int));
    }
}
```

Sources: `[WindowCorners.cs:1-32]()`

---

## Interactive System Notifications

`Notifications` (`[Notifications.cs:17-35]()`) provides a thin static wrapper around the Windows App SDK `AppNotificationManager`. It is used to surface background events (such as model downloads completing or failing) while the tray flyout remains hidden.

### Key Capabilities
* **Interactive Action Buttons:** Supports `ToastAction` records (`[Notifications.cs:15-15]`) to attach clickable buttons (e.g., "Retry" or "Cancel") to toasts, routing payload arguments directly to activation handlers.
* **Progress Toasts:** `ShowProgress` (`[Notifications.cs:94-100]`) updates progress bars in-place using a stable `tag` and `group` (`[Notifications.cs:157-158]`), preventing notification spam in the Action Center.
* **Failure Safety:** All notification exceptions are swallowed and logged (`[Notifications.cs:66-69]`), guaranteeing that notification platform unavailability never destabilizes the core application.

Sources: `[Notifications.cs:1-168]()`

---

# Page: Model List and ModelItem State Machine

# Model List and ModelItem State Machine

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [App.xaml](App.xaml)
- [LlamaApp.Common/AppData.cs](LlamaApp.Common/AppData.cs)
- [LlamaApp.Tests/AvatarBrandSlugsTests.cs](LlamaApp.Tests/AvatarBrandSlugsTests.cs)
- [LlamaApp.Tests/BrowseTailRefreshTests.cs](LlamaApp.Tests/BrowseTailRefreshTests.cs)
- [LlamaApp.Tests/DownloadProgressPresentationTests.cs](LlamaApp.Tests/DownloadProgressPresentationTests.cs)
- [LlamaApp.Tests/ModelItemDisplayNameTests.cs](LlamaApp.Tests/ModelItemDisplayNameTests.cs)
- [LlamaApp.Tests/ModelItemStateMachineTests.cs](LlamaApp.Tests/ModelItemStateMachineTests.cs)
- [LlamaApp.Tests/RecommendedFilteringTests.cs](LlamaApp.Tests/RecommendedFilteringTests.cs)
- [Views/AvatarCache.cs](Views/AvatarCache.cs)
- [Views/BrowseTailRefresh.cs](Views/BrowseTailRefresh.cs)
- [Views/DownloadProgressPresentation.cs](Views/DownloadProgressPresentation.cs)
- [Views/ModelFamilyViewModel.cs](Views/ModelFamilyViewModel.cs)
- [Views/ModelItem.cs](Views/ModelItem.cs)
- [Views/ModelListItemViewModel.cs](Views/ModelListItemViewModel.cs)
- [Views/ModelListTemplateSelector.cs](Views/ModelListTemplateSelector.cs)
- [Views/OverlayWindow.xaml](Views/OverlayWindow.xaml)
- [Views/RecommendedFiltering.cs](Views/RecommendedFiltering.cs)

</details>



This page details the presentation architecture, view-model state machines, and rendering optimizations for the model management interface inside the `LlamaApp` WinUI 3 desktop shell. It covers the `ModelItem` view-model state flags [`Views/ModelItem.cs:1-166]() and unit tests [`LlamaApp.Tests/ModelItemStateMachineTests.cs:1-196](), download progress presentation algorithms [`Views/DownloadProgressPresentation.cs:1-78`](), structural diffing policies via `BrowseTailRefresh` [`Views/BrowseTailRefresh.cs:1-41`](), recommended catalog filtering [`Views/RecommendedFiltering.cs:1-75`](), and the disk/memory `AvatarCache` pipeline [`Views/AvatarCache.cs:1-164]().

---

## 1. ModelItem View-Model and State Machine

The `ModelItem` class [`Views/ModelItem.cs:1-166]() implements `INotifyPropertyChanged` [`Views/ModelItem.cs:15-16]() and serves as the unified view-model for both local GGUF instances and Hugging Face Hub models. Its internal state machine tracks asynchronous operations including downloading, loading, pausing, and failure states.

### State Flags and Glyph Visibility
The UI binds action cells to derived boolean properties on `ModelItem` [`Views/ModelItem.cs:1-166]`, which are unit-tested in `ModelItemStateMachineTests.cs` [`LlamaApp.Tests/ModelItemStateMachineTests.cs:1-196]() :
* `PlayGlyphVisible`: True when the model is idle, downloaded, and ready to be loaded into the server.
* `ProgressRingVisible`: True when `IsDownloading` is active and the download is not paused [`LlamaApp.Tests/ModelItemStateMachineTests.cs:33-41`]().
* `LoadingRingVisible`: True when `IsLoading` is active. Download takes priority over load if both flags are set [`LlamaApp.Tests/ModelItemStateMachineTests.cs:55-63`]().
* `OpenGlyphVisible`: True when `IsLoaded` is true [`LlamaApp.Tests/ModelItemStateMachineTests.cs:66-74`]().
* `CancelDownloadVisible`: True when `IsDownloading` is active and a `CancellationTokenSource` is attached [`LlamaApp.Tests/ModelItemStateMachineTests.cs:100-114`]().
* `ResumeDownloadVisible`: True when `DownloadPaused` is set and the active download stream has unwound [`LlamaApp.Tests/ModelItemStateMachineTests.cs:160-178`]().

```mermaid
stateDiagram-v2
    direction TB
    [*] --> Idle: ["ModelItem.ModelItem()"]
    Idle --> Downloading: ["ModelItem.IsDownloading = true"]
    Downloading --> Paused: ["ModelItem.DownloadPaused = true"]
    Paused --> Downloading: ["Resume Clicked"]
    Downloading --> Idle: ["Download Complete / Cancelled"]
    Idle --> Loading: ["ModelItem.IsLoading = true"]
    Loading --> Loaded: ["ModelItem.IsLoaded = true"]
    Loaded --> Idle: ["ModelItem.IsLoaded = false"]
    Idle --> Failed: ["ModelItem.DownloadFailed = true"]
    Failed --> Downloading: ["Retry Clicked"]
```

Title: "ModelItem Lifecycle State Machine"

Sources: [`Views/ModelItem.cs:1-166](), [`LlamaApp.Tests/ModelItemStateMachineTests.cs:1-196]()

---

## 2. Download Progress and Presentation

Active downloads update view-models via Server-Sent Events (SSE) streamed from the local llama.cpp server. These raw byte counters are formatted for display by `DownloadProgressPresentation` [`Views/DownloadProgressPresentation.cs:1-78`](), which is decoupled from XAML for testability.

### Key Formatting Algorithms
* `FormatBytes(double bytes)`: Converts raw byte counts into decimal human-readable strings (e.g., `2526080992` to `2.5 GB`) aligning with catalog metadata units [`Views/DownloadProgressPresentation.cs:17-24`]().
* `FormatDetail(...)`: Generates the subtitle detail line (e.g., `45 MB/s · ~4 min left`) by calculating download speeds and estimated time of arrival (ETA) [`Views/DownloadProgressPresentation.cs:35-45`](). Stalled streams (`bytesPerSecond <= 0`) return an empty string to avoid rendering invalid metrics [`Views/DownloadProgressPresentation.cs:37`]().
* `SmoothSpeed(...)`: Employs an exponentially weighted moving average (EMA) with an $\alpha = 0.3$ smoothing factor to damp bursty chunk-download rates from the network stream [`Views/DownloadProgressPresentation.cs:73-76`]().

Sources: [`Views/DownloadProgressPresentation.cs:1-78](), [`LlamaApp.Tests/DownloadProgressPresentationTests.cs:1-129]()

---

## 3. Rebuild Optimization Policies and Recommended Filtering

To prevent the entire model list UI from thrashing when background workers update catalog families or evaluation fits, `BrowseTailRefresh` [`Views/BrowseTailRefresh.cs:1-41]() implements a pure structural diffing policy, while `RecommendedFiltering` [`Views/RecommendedFiltering.cs:1-75]() handles catalog display subsets and partition logic.

### `BrowseTailRefresh` Policy
`NeedsRebuild` compares previous and current family collections by reference identity and order [`Views/BrowseTailRefresh.cs:23-39`](). If family instances are unchanged and separator visibility remains stable, the list view retains its realized container elements [`Views/BrowseTailRefresh.cs:23-39]() [LlamaApp.Tests/BrowseTailRefreshTests.cs:22-29]().

```mermaid
flowchart TD
    Start["BrowseTailRefresh.NeedsRebuild"] --> CheckNull{"builtFrom is null?"}
    CheckNull -- Yes --> Rebuild["Return true: Rebuild Tail"]
    CheckNull -- No --> CheckSep{"builtWithSeparator != withSeparator"}
    CheckSep -- Yes --> Rebuild
    CheckSep -- No --> CheckCount{"builtFrom.Count != families.Count"}
    CheckCount -- Yes --> Rebuild
    CheckCount -- No --> CheckRef{"Iterate & ReferenceEquals check"}
    CheckRef -- Diff Found --> Rebuild
    CheckRef -- Identical --> Keep["Return false: Retain Containers"]
```

Title: "BrowseTailRefresh Decision Flow"

Sources: [`Views/BrowseTailRefresh.cs:1-41](), [`LlamaApp.Tests/BrowseTailRefreshTests.cs:1-70]()

### `RecommendedFiltering` Partitioning
* `FilterForDisplay`: Keeps only repositories where `Featured == true` [`Views/RecommendedFiltering.cs:20-21]() [LlamaApp.Tests/RecommendedFilteringTests.cs:27-38]().
* `PartitionFitFirst`: Orders items such that models fitting on the device appear first while preserving stable relative order within partitions [`Views/RecommendedFiltering.cs:40-46]() [LlamaApp.Tests/RecommendedFilteringTests.cs:83-95]().
* `ApplyOrder`: Utilizes `ObservableCollection<T>.Move` to re-order items in-place without triggering collection reset notifications [`Views/RecommendedFiltering.cs:57-73]() [LlamaApp.Tests/RecommendedFilteringTests.cs:137-152]().

Sources: [`Views/RecommendedFiltering.cs:1-75](), [`LlamaApp.Tests/RecommendedFilteringTests.cs:1-181]()

---

## 4. Avatar Cache and Brand Slug Resolution

Hugging Face author and organization avatars displayed in catalog views are managed by `AvatarCache` [`Views/AvatarCache.cs:1-164](). 

### Architecture and Fetch Pipeline
* **Storage**: Avatars are cached on disk under the application's `LocalCacheFolder/avatars/` directory with file names sanitized via `AvatarCache.PathFor` [`Views/AvatarCache.cs:140-154`]() to survive app restarts while allowing OS eviction.
* **Concurrency Gate**: An internal `AvatarFetchGate` limits concurrent network requests to the Hugging Face Hub (bound to a maximum of 2 simultaneous downloads) to prevent socket exhaustion during list population [`Views/AvatarCache.cs:24`]().
* **Brand Slug Mapping**: Brand display names (e.g., `"Liquid AI"`) are resolved to valid Hugging Face organization slugs using `AvatarCache.BrandSlugs` [`Views/AvatarCache.cs:111-123`](). This generates normalized candidates in precedence order: space-stripped (`"LiquidAI"`), hyphenated lowercase (`"liquid-ai"`), and raw trimmed input [`Views/AvatarCache.cs:115-120`]().

```mermaid
sequenceDiagram
    participant UI as "MainWindow"
    participant AC as "AvatarCache.GetOrFetchAsync"
    participant FG as "AvatarFetchGate"
    participant HC as "HubClient"
    participant FS as "LocalCacheFolder"

    UI->>AC: "GetOrFetchAsync(author)"
    AC->>AC: "Check Memory Dictionary"
    alt Memory Miss
        AC->>FS: "Check Disk File (.img)"
        alt Disk Miss
            AC->>FG: "FetchAsync(author)"
            FG->>HC: "GetUserAvatarBytesAsync(author)"
            HC-->>FG: "Raw Image Bytes"
            FG->>FS: "File.WriteAllBytesAsync"
        end
        AC->>FS: "LoadAsync(path)"
        FS-->>AC: "ImageSource"
        AC->>AC: "Update Memory Cache"
    end
    AC-->>UI: "ImageSource"
```

Title: "Avatar Resolution and Caching Flow"

Sources: [`Views/AvatarCache.cs:1-164]()

---

## 5. Model Family View-Model Integration

The `ModelFamilyViewModel` wraps a catalog `ModelFamily` instance to represent family rows in the browse tail [`Views/ModelFamilyViewModel.cs:19-39`](). It manages dynamic device-fit state [`Views/ModelFamilyViewModel.cs:127-137`](), row opacity rendering [`Views/ModelFamilyViewModel.cs:139-140`](), and inline parameter size formatting via `FormatParameterSizes` [`Views/ModelFamilyViewModel.cs:96-161`]().

Sources: [`Views/ModelFamilyViewModel.cs:1-168]()

---

# Page: Hub Search UI

# Hub Search UI

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LlamaApp.Tests/HubSearchDismissalTests.cs](LlamaApp.Tests/HubSearchDismissalTests.cs)
- [Views/AvatarFetchGate.cs](Views/AvatarFetchGate.cs)
- [Views/HubModelItemViewModel.cs](Views/HubModelItemViewModel.cs)
- [Views/HubResultsTemplateSelector.cs](Views/HubResultsTemplateSelector.cs)
- [Views/HubRowPresentation.cs](Views/HubRowPresentation.cs)
- [Views/HubSearchDismissal.cs](Views/HubSearchDismissal.cs)
- [Views/HubSearchFailurePresentation.cs](Views/HubSearchFailurePresentation.cs)
- [Views/HubSearchPagination.cs](Views/HubSearchPagination.cs)

</details>



The Hub Search UI layer manages Hugging Face Hub search integration within the Llama for Windows WinUI 3 desktop application. Located in the bottom section of the models panel, it handles asynchronous repo queries, lightweight view-models (`HubModelItemViewModel`), compact count and time formatting (`HubRowPresentation`), pagination arithmetic (`HubSearchPagination`), request dismissal and generation invalidation (`HubSearchDismissal`), data template selection (`HubResultsTemplateSelector`), search failure classification and presentation (`HubSearchFailurePresentation`), and coordinated avatar fetching with concurrency limits (`AvatarFetchGate`).

---

## 1. Hub Model View-Model (`HubModelItemViewModel`)

Each row rendered in the Hub search results corresponds to an instance of `HubModelItemViewModel`. Unlike full catalog or installed model definitions, this view-model is optimized for raw Hugging Face metadata, carrying repository identifiers, download statistics, likes, author attribution, and row-state flags for asynchronous pagination and download tracking.

```
+---------------------------------------------------------------------------------+
|                               HubModelItemViewModel                             |
+---------------------------------------------------------------------------------+
| + RepoId: string                | + DownloadStarted: bool                       |
| + DisplayName: string           | + DownloadGlyphVisible: bool                  |
| + Author: string                | + AddedGlyphVisible: bool                     |
| + Downloads: long               | + IsLoadMoreRow: bool                         |
| + Likes: long                   | + LoadMoreBusy: bool                          |
| + Logo: ImageSource             | + LoadMoreFailed: bool                        |
| + LastModified: DateTimeOffset? | + MetaText: string (computed)                 |
+---------------------------------------------------------------------------------+
```

### Key Properties and State Flags
- **Identifiers & Metadata**: `RepoId` stores the full Hugging Face path `[Views/HubModelItemViewModel.cs:21]`, `DisplayName` isolates the segment following the final slash `[Views/HubModelItemViewModel.cs:24]`, and `Author` holds the organization or user name `[Views/HubModelItemViewModel.cs:27]`.
- **Download Action State**: When a download is initiated from the row, `DownloadStarted` flips from `false` to `true`, causing `DownloadGlyphVisible` to hide the download trigger and `AddedGlyphVisible` to display a static checkmark `[Views/HubModelItemViewModel.cs:53-78]`. Live progress handling is delegated to the installed models panel above.
- **Sentinel Row State**: Synthetic "Show more" items are flagged via `IsLoadMoreRow` `[Views/HubModelItemViewModel.cs:84]`. These rows substitute model details with loading spinners or recoverable failure buttons (`LoadMoreBusy`, `LoadMoreFailed`) `[Views/HubModelItemViewModel.cs:92-124]`.

Sources: `[Views/HubModelItemViewModel.cs:15-164]()`

---

## 2. Presentation Helpers & Formatting (`HubRowPresentation`)

To ensure UI code remains free of layout logic and fully unit-testable, string representations for statistics and timestamps are isolated in `HubRowPresentation`.

Title: "HubRowPresentation Data Formatting Flow"
```mermaid
graph TD
    RawInput["Raw Hub Statistics & Timestamps"] --> FormatCount["HubRowPresentation.FormatCount"]
    RawInput --> FormatAge["HubRowPresentation.FormatAge"]
    FormatCount --> CompactNum["Compact Counter (e.g., 1.2M downloads)"]
    FormatAge --> RelativeTime["Relative Age (e.g., updated 2 months ago)"]
    CompactNum --> MetaText["HubModelItemViewModel.MetaText"]
    RelativeTime --> MetaText
```

### Formatting Functions
- **`FormatCount(long n)`**: Converts raw counts into compact scale representations `[Views/HubRowPresentation.cs:17-24]`:
  - Values $\ge 1,000,000,000$ render with a `B` suffix (e.g., `1.2B`).
  - Values $\ge 1,000,000$ render with an `M` suffix (e.g., `1.2M`).
  - Values $\ge 10,000$ render as whole thousands with a `K` suffix (e.g., `12K`).
  - Values $\ge 1,000$ render with one fractional digit and a `K` suffix (e.g., `1.2K`).
  - Lesser values output the raw number string.
- **`FormatAge(DateTimeOffset? lastModified, DateTimeOffset now)`**: Computes coarse relative intervals `[Views/HubRowPresentation.cs:35-52]` ranging from `"just now"` and minutes/hours ago to weeks, months, and years, filtering out stale mirrors or clock-skewed timestamps gracefully.

Sources: `[Views/HubRowPresentation.cs:8-56]()`

---

## 3. Pagination Arithmetic and Template Selection

Managing infinite scroll or paginated search results requires clear separation between data state arithmetic and XAML data templating.

Title: "HubSearchPagination and HubResultsTemplateSelector Data Flow"
```mermaid
graph TD
    UserAction["User Initiates Search / Scroll"] --> QueryHub["HubClient Search API"]
    QueryHub --> CheckPage["HubSearchPagination.PossiblyHasNextPage"]
    CheckPage -->|Returned Count >= Page Size| AppendSentinel["Append Sentinel Row IsLoadMoreRow: true"]
    CheckPage -->|End of Results| StopPagination["Omit Sentinel Row"]
    AppendSentinel --> TemplateSelector["HubResultsTemplateSelector.SelectTemplateCore"]
    TemplateSelector -->|IsLoadMoreRow: true| LoadMoreTpl["LoadMoreTemplate (Retry/Busy)"]
    TemplateSelector -->|Model Item| ModelTpl["ModelTemplate (HubModelItemViewModel)"]
```

### Core Components
- **`HubSearchPagination`**: Encapsulates pagination math. `PossiblyHasNextPage(int returnedCount, int pageSize)` determines if another page request is warranted `[Views/HubSearchPagination.cs:16-17]`, while `NextSkip(int shownResultCount)` calculates the zero-based offset excluding sentinel rows `[Views/HubSearchPagination.cs:24-25]`.
- **`HubResultsTemplateSelector`**: Inherits from `DataTemplateSelector` to route rows to either `ModelTemplate` or `LoadMoreTemplate` based on the `IsLoadMoreRow` flag `[Views/HubResultsTemplateSelector.cs:12-21]`, ensuring sentinel rows never render model-specific interactive buttons.

Sources: `[Views/HubSearchPagination.cs:9-26]()`, `[Views/HubResultsTemplateSelector.cs:12-21]()`

---

## 4. Search Dismissal and Generation Invalidation (`HubSearchDismissal`)

When users modify search queries or dismiss results while a full search or page request is still in flight, the application relies on `HubSearchDismissal` to cancel pending tasks and advance request generations.

```
+---------------------------------------------------------------------------------+
|                             HubSearchDismissal                                  |
+---------------------------------------------------------------------------------+
| + Invalidate(int currentSearchId, CancellationTokenSource? inFlight) : int      |
+---------------------------------------------------------------------------------+
                                         |
                                         v
+---------------------------------------------------------------------------------+
|                            Invalidation Mechanics                               |
+---------------------------------------------------------------------------------+
| - Cancels active CancellationTokenSource if present                             |
| - Increments search generation ID (unchecked(currentSearchId + 1))              |
| - Stale completed responses fail generation check before mutating UI            |
+---------------------------------------------------------------------------------+
```

### Implementation Details
- **`Invalidate`**: Accepts the current search identifier and an optional active `CancellationTokenSource` `[Views/HubSearchDismissal.cs:16]`. It triggers cancellation on the token and returns an incremented generation integer to invalidate any in-flight responses racing to complete `[Views/HubSearchDismissal.cs:18-19]`.

Sources: `[Views/HubSearchDismissal.cs:8-21]`, `[LlamaApp.Tests/HubSearchDismissalTests.cs:10-38]()`

---

## 5. Search Failure Classification and Presentation

When network requests or Hugging Face API calls fail, errors are mapped into actionable user-facing guidance.

```
+---------------------------------------------------------------------------------+
|                        HubSearchFailurePresentation                             |
+---------------------------------------------------------------------------------+
| + Classify(Exception ex, bool tokenConfigured)                                  |
| + StatusText(HubSearchFailure failure) : string                                 |
| + NoResultsCaption(string query) : string                                       |
+---------------------------------------------------------------------------------+
                                         |
                                         v
+---------------------------------------------------------------------------------+
|                          HubSearchFailureClassifier                             |
+---------------------------------------------------------------------------------+
| - Maps HTTP 429     -> RateLimited (Guidance: check settings token)             |
| - Maps HTTP 401/403 -> InvalidToken (if configured) or Unknown                  |
| - Maps Transport Ex -> Network ("Couldn't reach Hugging Face...")               |
| - Fallback          -> Unknown ("Search failed. Try again.")                    |
+---------------------------------------------------------------------------------+
```

### Classification Rules
- **Rate Limiting (HTTP 429)**: Categorized as `HubSearchFailureKind.RateLimited`, directing users to configure a Hugging Face token in Settings `[LlamaApp.Tests/HubSearchFailureClassifierTests.cs:21-30]()`.
- **Authentication Failures (HTTP 401/403)**: Classified as `InvalidToken` only if a token is explicitly configured; otherwise, falls back to generic failure text `[LlamaApp.Tests/HubSearchFailureClassifierTests.cs:37-58]()`.
- **Transport Exceptions**: `HttpRequestException`, `TaskCanceledException`, and `TimeoutException` resolve to `HubSearchFailureKind.Network` with frozen connection guidance strings `[LlamaApp.Tests/HubSearchFailureClassifierTests.cs:82-90]()`.
- **Zero Results**: `NoResultsCaption(string query)` provides formatted context `[Views/HubSearchFailurePresentation.cs:48-49]()`.

Sources: `[Views/HubSearchFailurePresentation.cs:12-51]()`, `[LlamaApp.Tests/HubSearchFailureClassifierTests.cs:1-133]()`

---

## 6. Avatar Fetch Gate (`AvatarFetchGate`)

Populating UI lists with dozens of installed models from shared organizations can trigger request storms against the Hugging Face Hub. `AvatarFetchGate` coalesces concurrent avatar requests per author and bounds global concurrency.

Title: "AvatarFetchGate Concurrency and Coalescing Pipeline"
```mermaid
graph TD
    RequestAuthor["UI Requests Author Avatar via AvatarFetchGate.FetchAsync"] --> LockCheck["Lock Sync Context"]
    LockCheck --> InFlightCheck{Is Author In Flight?}
    InFlightCheck -->|Yes| ReturnExistingTask["Return Existing Task<byte[]>"]
    InFlightCheck -->|No| CreateNewTask["Create FetchCoreAsync Task"]
    CreateNewTask --> SemaphoreWait["SemaphoreSlim.WaitAsync (Bounded Concurrency)"]
    SemaphoreWait --> InvokeDelegate["Invoke Hub Fetch Delegate _fetch"]
    InvokeDelegate --> ReleaseSemaphore["SemaphoreSlim.Release"]
    ReleaseSemaphore --> RemoveInFlight["Remove Author from _inFlight Map"]
    RemoveInFlight --> ReturnBytes["Return Avatar Image Bytes"]
```

### Implementation Details
- **Coalescing**: Duplicate requests for the same author (case-insensitive) share a single active `Task<byte[]?>` stored in `_inFlight` `[Views/AvatarFetchGate.cs:18, 39-47]()`.
- **Concurrency Cap**: A `SemaphoreSlim` restricts the maximum number of simultaneous network fetches `[Views/AvatarFetchGate.cs:19, 61]()`.
- **Fail-Soft Design**: In-flight entries are removed from the tracking dictionary upon both success and failure, allowing subsequent UI refresh cycles to retry failed fetches without permanent negative caching `[Views/AvatarFetchGate.cs:72-77]()`.

Sources: `[Views/AvatarFetchGate.cs:15-79]()`

---

# Page: Details Views for Models and Families

# Details Views for Models and Families

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LlamaApp.Tests/ApiRequestPresentationTests.cs](LlamaApp.Tests/ApiRequestPresentationTests.cs)
- [LlamaApp.Tests/ModelFamilyDetailsViewModelTests.cs](LlamaApp.Tests/ModelFamilyDetailsViewModelTests.cs)
- [LlamaApp.Tests/ModelItemDetailsViewModelTests.cs](LlamaApp.Tests/ModelItemDetailsViewModelTests.cs)
- [Views/ApiRequestPresentation.cs](Views/ApiRequestPresentation.cs)
- [Views/ContextLengthOption.cs](Views/ContextLengthOption.cs)
- [Views/ModelFamilyDetailsView.xaml](Views/ModelFamilyDetailsView.xaml)
- [Views/ModelFamilyDetailsView.xaml.cs](Views/ModelFamilyDetailsView.xaml.cs)
- [Views/ModelFamilyDetailsViewModel.cs](Views/ModelFamilyDetailsViewModel.cs)
- [Views/ModelItemDetailsView.xaml](Views/ModelItemDetailsView.xaml)
- [Views/ModelItemDetailsView.xaml.cs](Views/ModelItemDetailsView.xaml.cs)
- [Views/ModelItemDetailsViewModel.cs](Views/ModelItemDetailsViewModel.cs)
- [Views/QuantizationPresentation.cs](Views/QuantizationPresentation.cs)

</details>



This page details the technical implementation of the model and model family details views within the Llama for Windows WinUI 3 application. It covers `ModelItemDetailsViewModel` [Views/ModelItemDetailsViewModel.cs:80-673](), `ModelFamilyDetailsViewModel` [Views/ModelFamilyDetailsViewModel.cs:13-503](), their host coordination interfaces, data-driven context ladders, hardware fit badges, quantization presentation helpers, and the `ApiRequestPresentation` curl generator [Views/ApiRequestPresentation.cs:14-76]().

---

## 1. Host Interfaces and Shell Orchestration

The details view models do not manage navigation stack frames or execute direct disk/server operations. Instead, they interact with the host shell (`MainWindow`) through dedicated abstraction interfaces [Views/ModelItemDetailsViewModel.cs:27-67](), [Views/ModelFamilyDetailsViewModel.cs:20-30](). This keeps the view models pure, isolated, and fully unit-testable without requiring a live WinUI window or file system.

`IModelItemDetailsHost` defines operations for loaded or downloading individual model items:
* Exposes server properties: `ServerPort`, `ServerAddress`, and `ApiKey` [Views/ModelItemDetailsViewModel.cs:29-44]().
* Orchestrates workflows: `LoadModelAsync`, `DownloadAsync`, and `DeleteAsync` [Views/ModelItemDetailsViewModel.cs:46-57]().
* Provides utility actions: `CopyText`, `OpenUri`, and `CloseDetails` [Views/ModelItemDetailsViewModel.cs:59-66]().

`IModelFamilyDetailsHost` defines catalog family interactions:
* Evaluates variant installation status via `IsVariantInstalled` [Views/ModelFamilyDetailsViewModel.cs:22-23]().
* Triggers variant downloads via `DownloadVariant` [Views/ModelFamilyDetailsViewModel.cs:25-26]().
* Dismisses the view via `CloseDetails` [Views/ModelFamilyDetailsViewModel.cs:28-29]().

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        A["Model Details Panel"]
        B["Family Catalog Details"]
    end

    subgraph "CodeEntitySpace"
        C["ModelItemDetailsViewModel"] -->|"calls host"| D["IModelItemDetailsHost"]
        E["ModelFamilyDetailsViewModel"] -->|"calls host"| F["IModelFamilyDetailsHost"]
        D -.->|"implemented by"| G["MainWindow"]
        F -.->|"implemented by"| G
    end

    A --> C
    B --> E
```

Sources: [Views/ModelItemDetailsViewModel.cs:27-67](), [Views/ModelFamilyDetailsViewModel.cs:20-30]()

---

## 2. ModelItemDetailsViewModel and the Context Ladder

`ModelItemDetailsViewModel` binds directly to an active `ModelItem` instance while managing dynamic view states such as context selection, memory budgets, and loading states [Views/ModelItemDetailsViewModel.cs:80-151](). 

### Lazy Metadata Loading and `ModelRuntimeDetails`
Construction of the ViewModel is lightweight. Expensive operations—such as reading the GGUF file header to retrieve `max_context`, KV dimensions, and physical file size—are deferred and loaded lazily via `InitializeAsync` after the view is rendered [Views/ModelItemDetailsViewModel.cs:76-78](). This data is encapsulated in `ModelRuntimeDetails` [Views/ModelItemDetailsViewModel.cs:17-17]():

```csharp
public sealed record ModelRuntimeDetails(long ModelSizeBytes, GgufContextInfo? ContextInfo, string? FilePath = null);
```

### The Data-Driven Context Ladder
The context size selector is not hardcoded in XAML. Instead, it is dynamically generated from a standard token array `[4096, 8192, 16384, 32768, 65536, 131072, 262144]` constrained against the model's maximum supported context from GGUF metadata [Views/ModelItemDetailsViewModel.cs:88-90]().

Each option is represented by a `ContextLengthOption` instance [Views/ContextLengthOption.cs:18-147]():
* `Tokens`: The token count (e.g., `32768`) [Views/ContextLengthOption.cs:24-24]().
* `Label`: Formatted short string (e.g., `32k`) [Views/ContextLengthOption.cs:27-27]().
* `IsSupported`: Evaluated against `MaxContextTokens` [Views/ContextLengthOption.cs:57-57]().
* `EstimatedMemoryBytes`: Computed total memory (weights + KV cache) for that context length [Views/ContextLengthOption.cs:37-41]().
* `FitLevel`: Three-level hardware-fit verdict (`Fit`, `Might`, `NoWay`) [Views/ContextLengthOption.cs:73-86]().

Sources: [Views/ModelItemDetailsViewModel.cs:80-151](), [Views/ContextLengthOption.cs:18-147]()

---

## 3. ModelFamilyDetailsViewModel and Variant Selection

`ModelFamilyDetailsViewModel` handles the hierarchical navigation of remote model families from the catalog [Views/ModelFamilyDetailsViewModel.cs:13-503](). It breaks down a family into selectable parameter sizes (`ModelFamilySizeOption`) and specific quantization variants (`ModelFamilyVariantOption`) [Views/ModelFamilyDetailsViewModel.cs:47-168]().

### Hierarchy Data Structures
* `ModelFamilySizeOption`: Wraps `ModelFamilySize`, providing selection state, formatting, and `FitsOnDevice` propagation [Views/ModelFamilyDetailsViewModel.cs:47-122]().
* `ModelFamilyVariantOption`: Wraps a specific quantization build. Exposes `FriendlyName` (derived via `QuantizationPresentation`), `DetailText` (`quant · size`), and installation state [Views/ModelFamilyDetailsViewModel.cs:130-168]().
* `VariantFitVerdict`: Combines a `HardwareFitLevel` with a user-facing explanation note [Views/ModelFamilyDetailsViewModel.cs:40-44]().

Sources: [Views/ModelFamilyDetailsViewModel.cs:13-168]()

---

## 4. Hardware Fit Badges and Presentation

`HardwareFitPresentation` translates `HardwareFitLevel` verdicts into visual assets and accessibility labels [Views/ContextLengthOption.cs:90-92](), utilizing underlying heuristic definitions. 

### Palette and SVG Binding
Badges are loaded on demand from vector assets under `Assets/Fit/` (`fit.svg`, `might-fit.svg`, `no-way.svg`) and cached thread-safely [Views/ContextLengthOption.cs:90-92]().

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        A["Hardware Compatibility Badge"]
        B["Accessibility Narration"]
    end

    subgraph "CodeEntitySpace"
        C["ContextLengthOption"] -->|"BadgeSource(level)"| D["HardwareFitPresentation"]
        D --> E["Assets/Fit/*.svg"]
        C -->|"AccessibleName"| F["Short String (e.g., '32k, might fit')"]
    end

    A --> C
    B --> C
```

Sources: [Views/ContextLengthOption.cs:73-93]()

---

## 5. Quantization Presentation

`QuantizationPresentation` maps raw GGUF quantization specifiers to user-friendly quality tiers across the variant picker [Views/QuantizationPresentation.cs:14-58]().

| Raw Quant Input | Friendly Quality Tier |
| --------------- | --------------------- |
| `Q2_K`, `IQ2_XXS`, `Q3_K_M` | Compact [Views/QuantizationPresentation.cs:26-40]() |
| `Q4_0`, `Q4_K_M`, `mxfp4` | Balanced [Views/QuantizationPresentation.cs:30-42]() |
| `Q5_K_M`, `Q8_0`, `F16`, `BF16` | Higher quality [Views/QuantizationPresentation.cs:43-54]() |
| Unknown / Blank | Falls back to raw label [Views/QuantizationPresentation.cs:22,56]() |

Sources: [Views/QuantizationPresentation.cs:14-58](), [Views/ModelFamilyDetailsViewModel.cs:147]()

---

## 6. API Request and WebUI URL Builder

`ApiRequestPresentation` generates ready-to-run curl commands and WebUI launching URLs for the model details view [Views/ApiRequestPresentation.cs:14-76]().

### Security and Injection Prevention
* **JSON Serialization**: Request bodies are constructed using named DTOs (`CurlRequest`, `CurlMessage`) and serialized via source-generated serializers (`ViewsJsonContext.Default.CurlRequest`), preventing JSON injection attacks via malicious model IDs [Views/ApiRequestPresentation.cs:31-37,62-75]().
* **Shell Escaping**: Curl payloads are wrapped in POSIX single quotes (`'`), and internal single quotes are escaped (`'\''`) to prevent remote command execution when pasting commands into shells [Views/ApiRequestPresentation.cs:39-42]().
* **Authentication Header**: When a non-loopback bind requires an API key, an `Authorization: Bearer <key>` header is automatically injected [Views/ApiRequestPresentation.cs:20-21,44-51]().

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        A["Build an API Request Action"]
        B["Open WebUI Action"]
    end

    subgraph "CodeEntitySpace"
        C["ApiRequestPresentation"] -->|"BuildCurlCommand"| D["CurlRequest DTO"]
        D --> E["ViewsJsonContext"]
        C -->|"BuildWebUiUrl"| F["Uri.EscapeDataString"]
    end

    A --> C
    B --> C
```

Sources: [Views/ApiRequestPresentation.cs:14-76]()

---

# Page: Spotlight Overlay and WebView2 Chat

# Spotlight Overlay and WebView2 Chat

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [App.xaml](App.xaml)
- [LlamaApp.Common/AppData.cs](LlamaApp.Common/AppData.cs)
- [LlamaApp.LlamaCpp.Tests/SharedImageTests.cs](LlamaApp.LlamaCpp.Tests/SharedImageTests.cs)
- [LlamaApp.Tests/AvatarBrandSlugsTests.cs](LlamaApp.Tests/AvatarBrandSlugsTests.cs)
- [LlamaApp.Tests/OverlayPromptInjectionTests.cs](LlamaApp.Tests/OverlayPromptInjectionTests.cs)
- [Settings.cs](Settings.cs)
- [SettingsWindow.xaml](SettingsWindow.xaml)
- [SettingsWindow.xaml.cs](SettingsWindow.xaml.cs)
- [Views/AvatarCache.cs](Views/AvatarCache.cs)
- [Views/ModelFamilyViewModel.cs](Views/ModelFamilyViewModel.cs)
- [Views/OverlayWindow.xaml](Views/OverlayWindow.xaml)
- [Views/OverlayWindow.xaml.cs](Views/OverlayWindow.xaml.cs)

</details>



This page details the implementation of the spotlight-style prompt overlay (`OverlayWindow`), its global shortcut activation (`GlobalHotkey`), the embedded `WebView2` instance hosting the `llama.cpp` WebUI, authentication header injection for network-exposed servers, and programmatic prompt/image injection into the WebUI chat composer (`OverlayPromptInjection`).

Sources: `[Views/OverlayWindow.xaml.cs:1-147]`, `[Views/OverlayWindow.xaml:1-109]`, `[Views/OverlayPromptInjection.cs:1-130]`, `[GlobalHotkey.cs:1-153]()`

---

## 1. OverlayWindow Architecture and Window Styling

The `OverlayWindow` provides a modal, borderless spotlight interface patterned after modern system runners like macOS Spotlight or PowerToys Run. Summoning the overlay displays a centered window with a Mica backdrop that hosts the running server's WebUI.

The window is styled using Win32 window flags (`WS_POPUP`, `WS_EX_TOOLWINDOW`) and WinUI 3 properties to achieve a borderless, tool-window presentation. In `OverlayWindow.xaml.cs`, the window layout is configured dynamically alongside its XAML definition in `OverlayWindow.xaml`.

```mermaid
graph TD
    UserAltSpaceHotkey["UserAltSpaceHotkey"] -->|Triggers system-wide| GlobalHotkey_Register["GlobalHotkey.Register"]
    GlobalHotkey_Register -->|Invokes callback| OverlayWindow_Summon["OverlayWindow.Summon"]
    OverlayWindow_Summon -->|Calls| OverlayWindow_Show["OverlayWindow.Show"]
    OverlayWindow_Show -->|Sets Uri| ModelWebUi_SourceAssignment["ModelWebUi.SourceAssignment"]
    ModelWebUi_SourceAssignment -->|Renders| WebView2WebUIHosting["WebView2WebUIHosting"]

    subgraph CodeEntitySpace
        GlobalHotkey_Register
        OverlayWindow_Summon
        OverlayWindow_Show
        ModelWebUi_SourceAssignment
    end

    subgraph NaturalLanguageSpace
        UserAltSpaceHotkey
        WebView2WebUIHosting
    end

    SettingsWindow -->|Reads Port/Address| ModelWebUi_SourceAssignment
```
*Diagram 1: Natural Language Space to Code Entity Space mapping for spotlight activation and WebUI hosting.*

Sources: `[Views/OverlayWindow.xaml.cs:31-75]`, `[Views/OverlayWindow.xaml:24-26]()`, `[SettingsWindow.xaml.cs:103-142]()`

---

## 2. Global Hotkey Registration and Message Loop Integration

System-wide shortcut handling for `Alt+Space` is managed by the `GlobalHotkey` class. To avoid subclassing WinUI window procedures, `GlobalHotkey` creates a tiny message-only Win32 window (`HWND_MESSAGE`) on the UI thread.

When the registered combination (`MOD_ALT | MOD_NOREPEAT` with `VK_SPACE`) is pressed anywhere in the OS, the message-only window receives a `WM_HOTKEY` notification (`0x0312`). The static `WndProc` delegate dispatches this event to the registered `Action` callback, which triggers `OverlayWindow.Summon()`.

```mermaid
graph TD
    SystemWideAltSpace[("System-Wide Alt+Space")] -->|Intercepted by OS| Win32RegisterHotKey["RegisterHotKey API"]
    Win32RegisterHotKey --> MessageOnlyWindow["HWND_MESSAGE WindowProc"]
    MessageOnlyWindow -->|WM_HOTKEY 0x0312| GlobalHotkeyCallback["GlobalHotkey._current delegate"]
    GlobalHotkeyCallback -->|Invokes action| AppSummon["OverlayWindow.Summon"]

    subgraph CodeEntitySpace
        MessageOnlyWindow
        GlobalHotkeyCallback
        AppSummon
    end
```
*Diagram 2: Hotkey message dispatch pipeline from Win32 message-only window to UI activation.*

Sources: `[GlobalHotkey.cs:1-153]()`, `[Views/OverlayWindow.xaml.cs:31-75]()`

---

## 3. WebView2 Prewarm and Authentication Header Injection

The embedded `WebView2` control (`ModelWebUi`) loads the `llama.cpp` model WebUI URL:
`http://{ConnectAddress}:{ServerPort}?model={LoadedModelId}`. 

When the server binds to a non-loopback address (e.g., `0.0.0.0` or a local network IP), `LlamaManager` requires an API key (`LLAMA_API_KEY`). Because the `llama.cpp` WebUI expects authentication via interactive dialog rather than query parameters, the application injects credentials transparently using WebView2 web resource requested filters.

In `OverlayWindow.AttachWebUiAuthHeader()`, once `CoreWebView2Initialized` fires, a resource filter is registered for the server origin, attaching an `Authorization: Bearer <key>` header to every outgoing request made by the embedded browser engine.

```mermaid
sequenceDiagram
    participant O as OverlayWindow
    participant WV as ModelWebUi (WebView2)
    participant C2 as CoreWebView2
    participant S as llama.cpp Server

    O->>WV: Initialize Source Uri
    WV->>C2: CoreWebView2Initialized
    C2->>C2: AddWebResourceRequestedFilter (Origin/*)
    C2->>S: WebResourceRequested (Inject Authorization Header)
    S-->>C2: Authenticated Response
    C2-->>WV: Render WebUI Content
```

Sources: `[Views/OverlayWindow.xaml.cs:83-118]`, `[Views/OverlayWindow.xaml:96-100]`, `[Settings.cs:86-114]()`

---

## 4. Prompt and Image Injection into the WebUI Composer

When users share text or images from external Windows apps (such as the Windows share sheet or deep links), payloads must be delivered directly into the Svelte-backed chat composer of the embedded WebUI.

The `OverlayPromptInjection` utility constructs JavaScript execution payloads that locate the chat textarea (identifying it by its placeholder `Ask anything...` or falling back to the last textarea on the page). It bypasses framework state traps by invoking the native `HTMLTextAreaElement` prototype value setter and dispatching an `input` event so Svelte re-synchronizes its binding.

```mermaid
graph TD
    PendingShareData["PendingShare Prompt/Image"] --> OverlayRetryLoop["OverlayWindow Retry Loop"]
    OverlayRetryLoop -->|Executes Script| PromptInjection["OverlayPromptInjection.Build"]
    PromptInjection -->|Selects Textarea| QueryDOM["document.querySelectorAll('textarea')"]
    QueryDOM --> NativeSetter["HTMLTextAreaElement.prototype.value.set"]
    NativeSetter --> DispatchInput["Dispatcher.dispatchEvent(new Event('input'))"]
    DispatchInput --> SvelteStateSync["Svelte Component Syncs Model Composer"]

    subgraph CodeEntitySpace
        PromptInjection
        QueryDOM
        NativeSetter
        DispatchInput
    end
```
*Diagram 3: Script generation and DOM injection sequence for shared prompts.*

For images, `OverlayPromptInjection.BuildImagePaste(...)` converts base64 image data into a binary `Uint8Array`, constructs a JavaScript `File` object, wraps it in a `DataTransfer` instance, and dispatches a synthetic `ClipboardEvent('paste', ...)` onto the composer element.

Sources: `[Views/OverlayWindow.xaml.cs:120-147]`, `[Views/OverlayPromptInjection.cs:1-130]`, `[LlamaApp.Tests/OverlayPromptInjectionTests.cs:1-117]()`

---

# Page: Settings Window and Persistence

# Settings Window and Persistence

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LlamaApp.Common/ArgumentTokenizer.cs](LlamaApp.Common/ArgumentTokenizer.cs)
- [LlamaApp.Common/CommonJsonContext.cs](LlamaApp.Common/CommonJsonContext.cs)
- [LlamaApp.LlamaCpp.Tests/ArgumentTokenizerTests.cs](LlamaApp.LlamaCpp.Tests/ArgumentTokenizerTests.cs)
- [LlamaApp.LlamaCpp.Tests/RuntimeUpdateReleaseJsonTests.cs](LlamaApp.LlamaCpp.Tests/RuntimeUpdateReleaseJsonTests.cs)
- [LlamaApp.LlamaCpp/LlamaJsonContext.cs](LlamaApp.LlamaCpp/LlamaJsonContext.cs)
- [LlamaApp.Tests/SettingsCustomServeArgumentsTests.cs](LlamaApp.Tests/SettingsCustomServeArgumentsTests.cs)
- [LlamaApp.Tests/SettingsKvCacheTypeTests.cs](LlamaApp.Tests/SettingsKvCacheTypeTests.cs)
- [RuntimeUpdateMessages.cs](RuntimeUpdateMessages.cs)
- [Settings.cs](Settings.cs)
- [SettingsJsonContext.cs](SettingsJsonContext.cs)
- [SettingsWindow.xaml](SettingsWindow.xaml)
- [SettingsWindow.xaml.cs](SettingsWindow.xaml.cs)
- [Views/OverlayWindow.xaml.cs](Views/OverlayWindow.xaml.cs)

</details>



## Purpose and Scope
This page documents the user preference architecture in the Llama for Windows application. It covers the `Settings` singleton pattern, persistent storage via `settings.json`, DPAPI-backed secret protection for sensitive tokens, the WinUI 3 `SettingsWindow` layout, monitor-aware DPI scaling and centering, folder pickers for model directories, and specific runtime server configurations including KV cache quantization types, idle unload timeouts, and max loaded models thresholds.

---

## 1. The Settings Singleton and Persistence Layer
User preferences are managed by the `Settings` class, implemented as a thread-safe singleton loaded lazily on first access via `Settings.Current` [Settings.cs:13-27](). 

The settings file is stored persistently at `%LOCALAPPDATA%\Llama\settings.json` [Settings.cs:22-23](). Static field initialization ordering is strictly enforced: `SettingsPath` is declared before the `Current` property initializer to prevent uninitialized path evaluations during early bootstrapping [Settings.cs:15-27]().

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        AppBootstrap --> SettingsSingleton
        SettingsSingleton --> SettingsJsonFile
        UserCredential --> ProtectedTokenStorage
    end
    subgraph "CodeEntitySpace"
        AppXamlCs["App.xaml.cs"] -->|Calls| SettingsCurrent["Settings.Current"]
        SettingsCurrent -->|Invokes| SettingsLoad["Settings.Load()"]
        SettingsLoad -->|Reads| SettingsPathField["Settings.SettingsPath"]
        SettingsLoad -->|Restores| RestoreSecretsMethod["Settings.RestoreSecrets()"]
    end
    SettingsSingleton -.-> SettingsCurrent
    SettingsJsonFile -.-> SettingsPathField
    ProtectedTokenStorage -.-> RestoreSecretsMethod
```
**Title:** Settings Initialization and DPAPI Protection
**Sources:** `Settings.cs:13-27`, `App.xaml.cs:20-23`

### DPAPI-Protected Secrets
Sensitive credentials—specifically the Hugging Face access token (`HuggingFaceToken`) and the local server API key (`ServerApiKey`)—are never serialized directly in plaintext to `settings.json` [Settings.cs:36-44, 94-104](). Instead, they are exposed as standard string properties backed by `[JsonIgnore]` attributes and translated during serialization into DPAPI-protected ciphertexts (`ProtectedHuggingFaceToken` and `ProtectedServerApiKey`) [Settings.cs:43-53, 103-114](). 

Data Protection API (DPAPI) binding ensures that secrets are encrypted using keys tied specifically to the current Windows user account and machine, preventing credential leakage if the `settings.json` file is transferred or accessed outside the user context.

**Sources:** `Settings.cs:36-114`

---

## 2. Settings Window Layout and Presentation
The `SettingsWindow` (`SettingsWindow.xaml` and `SettingsWindow.xaml.cs`) provides a WinUI 3 dialog styled after the Windows 11 Settings interface [SettingsWindow.xaml.cs:8-16](). It runs as a non-top-level child dialog (`AppWindow.IsShownInSwitchers = false`) with fixed dimensions, custom titlebar integration, and a Mica backdrop [SettingsWindow.xaml.cs:53-71, SettingsWindow.xaml:29-31]().

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        SettingsWindowInstantiation --> MonitorDpiQuery
        MonitorDpiQuery --> AppWindowMove
        NavigationViewSelection --> SettingsPages
    end
    subgraph "CodeEntitySpace"
        SettingsWindowCtor["SettingsWindow.ctor()"] -->|Calls| SizeAndCenter["SettingsWindow.SizeAndCenterOnScreen()"]
        SizeAndCenter -->|Calls| GetDpiForMonitorFn["GetDpiForMonitor()"]
        SizeAndCenter -->|Calls| AppWindowResize["AppWindow.Resize() / Move()"]
        NavSelectionChanged["SettingsWindow.NavView_SelectionChanged()"] -->|Updates| NavItemTags["NavigationViewItem Tags"]
    end
    SettingsWindowInstantiation -.-> SettingsWindowCtor
    MonitorDpiQuery -.-> GetDpiForMonitorFn
    AppWindowMove -.-> AppWindowResize
    NavigationViewSelection -.-> NavSelectionChanged
```
**Title:** SettingsWindow DPI Scaling and Navigation Routing
**Sources:** `SettingsWindow.xaml.cs:16-101`, `SettingsWindow.xaml:10-31`

### Monitor-Aware DPI Scaling and Centering
Because the application operates primarily from a system tray flyout without a permanent main desktop window, `SettingsWindow` dynamically calculates its startup coordinates based on the physical monitor hosting the current mouse cursor position [SettingsWindow.xaml.cs:79-101](). 

It retrieves monitor metrics via native Win32 interop (`GetCursorPos`, `MonitorFromPoint`, `GetMonitorInfo`, and `GetDpiForMonitor`), scales design-time Device Independent Pixels (`WindowWidthDips = 960`, `WindowHeightDips = 560`) by the active monitor's effective DPI scaling factor, clamps the dimensions to 92% of the work area, and centers the window accordingly [SettingsWindow.xaml.cs:23-24, 79-101]().

**Sources:** `SettingsWindow.xaml.cs:16-101`, `SettingsWindow.xaml:10-31`

### NavigationView Architecture and Folder Pickers
The settings layout utilizes a left-aligned `NavigationView` with an always-expanded pane (`PaneDisplayMode="Left"`, `IsPaneToggleButtonVisible="False"`) and transparent chrome to allow the Mica backdrop to flow continuously [SettingsWindow.xaml:69-87]() [SettingsWindow.xaml.cs:10-16](). It hosts three primary sections managed through `NavigationViewItem` tags:
*   **General**: Startup registration state (`LaunchAtStartupBox`), model cache directories (`CacheBox`), and enrolled model folder paths (`_modelFolders`) managed via interactive folder pickers [SettingsWindow.xaml.cs:34, 103-112, 140]()
*   **Identity**: Hugging Face account authentication token (`TokenBox`) [SettingsWindow.xaml.cs:106]()
*   **Llama**: Server network configuration (`PortBox`, `ListenAddressBox`), idle unload timeouts (`IdleUnloadBox`), max loaded models (`ModelsMaxBox`), KV cache quantization types (`KvCacheKBox`, `KvCacheVBox`), and custom serve arguments (`CustomArgsBox`) [SettingsWindow.xaml.cs:113-134]()

**Sources:** `SettingsWindow.xaml:69-116`, `SettingsWindow.xaml.cs:103-142`

---

## 3. Server Configuration Domain Properties
The `Settings` class defines concrete parameters governing the supervised `llama.cpp` server lifecycle, memory optimization flags, and execution constraints:

| Property | Type | Default Value | Description |
| :--- | :--- | :--- | :--- |
| `ServerPort` | `int` | `9931` | Port binding for the local llama server instance [Settings.cs:72]() |
| `ListenAddress` | `string` | `127.0.0.1` (`ListenAddresses.Localhost`) | IPv4 bind address (`--host`), supporting loopback, all interfaces (`0.0.0.0`), or specific IPs [Settings.cs:84]() |
| `IdleUnloadSeconds` | `int` | `300` (5 min) | Inactivity timeout before model unloads from memory (`--sleep-idle-seconds`). `-1` means never [Settings.cs:131-139]() |
| `MaxLoadedModels` | `int` | `0` (`Unlimited`) | Maximum simultaneous active child servers in router mode (`--models-max`) [Settings.cs:134-142]() |
| `CacheTypeK` | `string` | `"f16"` | KV cache quantization type for key tensors (`--cache-type-k`) [Settings.cs:140]() |
| `CacheTypeV` | `string` | `"f16"` | KV cache quantization type for value tensors (`--cache-type-v`) [Settings.cs:140]() |
| `CustomServeArguments` | `string` | `""` | User-defined command line arguments tokenized and passed to the server process [Settings.cs:134]() |

**Sources:** `Settings.cs:66-140`

---

## 4. Testing and Serialization Validation
Persistence and schema resilience are validated by dedicated unit test suites ensuring proper JSON round-trip behavior and default fallback enforcement.

### KV Cache Type and Parameter Serialization Tests
Unit tests verify that key and value cache quantization types default correctly to `f16` when unassigned or when processing legacy configuration files lacking the properties [Settings.Apps.Tests/SettingsKvCacheTypeTests.cs](). Similarly, custom serve arguments and max loaded models thresholds undergo strict serialization round-trip checks to prevent regression [LlamaApp.Tests/SettingsCustomServeArgumentsTests.cs:11-48]().

**Sources:** `LlamaApp.Tests/SettingsCustomServeArgumentsTests.cs:11-48`, `LlamaApp.Tests/SettingsKvCacheTypeTests.cs`

---

# Page: Assets and Branding

# Assets and Branding

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Assets/LockScreenLogo.scale-100.png](Assets/LockScreenLogo.scale-100.png)
- [Assets/LockScreenLogo.scale-125.png](Assets/LockScreenLogo.scale-125.png)
- [Assets/LockScreenLogo.scale-150.png](Assets/LockScreenLogo.scale-150.png)
- [Assets/LockScreenLogo.scale-200.png](Assets/LockScreenLogo.scale-200.png)
- [Assets/LockScreenLogo.scale-400.png](Assets/LockScreenLogo.scale-400.png)
- [Assets/Logos/gemma.light.svg](Assets/Logos/gemma.light.svg)
- [Assets/Logos/gguf.light.svg](Assets/Logos/gguf.light.svg)
- [Assets/Logos/gguf.svg](Assets/Logos/gguf.svg)
- [Assets/Logos/gpt.light.svg](Assets/Logos/gpt.light.svg)
- [Assets/Logos/mistral.light.svg](Assets/Logos/mistral.light.svg)
- [Assets/Logos/nvidia.light.svg](Assets/Logos/nvidia.light.svg)
- [Assets/Logos/qwen.light.svg](Assets/Logos/qwen.light.svg)
- [Assets/Logos/z.light.svg](Assets/Logos/z.light.svg)
- [Assets/SplashScreen.png](Assets/SplashScreen.png)
- [Assets/SplashScreen.scale-100.png](Assets/SplashScreen.scale-100.png)
- [Assets/SplashScreen.scale-125.png](Assets/SplashScreen.scale-125.png)
- [Assets/SplashScreen.scale-150.png](Assets/SplashScreen.scale-150.png)
- [Assets/SplashScreen.scale-200.png](Assets/SplashScreen.scale-200.png)
- [Assets/SplashScreen.scale-400.png](Assets/SplashScreen.scale-400.png)
- [Assets/Square150x150Logo.png](Assets/Square150x150Logo.png)
- [Assets/Square150x150Logo.scale-200.png](Assets/Square150x150Logo.scale-200.png)
- [Assets/Square44x44Logo.scale-200.png](Assets/Square44x44Logo.scale-200.png)
- [Assets/Square44x44Logo.targetsize-24_altform-unplated.png](Assets/Square44x44Logo.targetsize-24_altform-unplated.png)
- [Assets/StoreLogo.png](Assets/StoreLogo.png)
- [Assets/Wide310x150Logo.scale-200.png](Assets/Wide310x150Logo.scale-200.png)
- [Assets/llama.ico](Assets/llama.ico)
- [Assets/llama.png](Assets/llama.png)
- [Assets/llama.svg](Assets/llama.svg)
- [Assets/llama_256.png](Assets/llama_256.png)
- [LlamaApp.Common/ModelBrandNames.cs](LlamaApp.Common/ModelBrandNames.cs)
- [LlamaApp.LlamaCpp.Tests/ModelBrandNamesTests.cs](LlamaApp.LlamaCpp.Tests/ModelBrandNamesTests.cs)

</details>



## Purpose and Scope
This section documents the visual asset architecture, packaging iconography, vector branding components, and runtime name-to-brand mapping logic utilized by the WinUI 3 presentation layer. The asset pipeline bridges raw string identifiers (such as local model filenames, imported `.gguf` stems, or Hugging Face repository IDs) to theme-aware SVG logos, MSIX manifest store assets across multiple DPI scales, and hardware fit badges.

---

## 1. Asset Layout and Package Scaling
The application groups all static imagery, MSIX package icons, splash screens, and vector brand marks under the project's root `Assets/` directory. Windows App SDK / MSIX deployment requires explicit asset variants across multiple scaling factors (`scale-100`, `scale-125`, `scale-150`, `scale-200`, `scale-400`) and target sizes to ensure crisp rendering on high-DPI desktop displays.

### Core MSIX and App Assets
- **Application Icon**: `llama.ico`, `llama.png`, and `llama_256.png` provide the primary window, taskbar, and tray icon sources.
- **Splash Screens**: `SplashScreen.png` with scale variants (`scale-100.png` through `scale-400.png`) rendered during the WinUI 3 app activation sequence.
- **Store and Tile Logos**: `StoreLogo.png`, `Square150x150Logo.scale-200.png`, `Wide310x150Logo.scale-200.png`, and `Square44x44Logo.scale-200.png` satisfy Microsoft Store submission criteria.
- **Lock Screen Logos**: `LockScreenLogo.scale-100.png` through `scale-400.png` support system integration features.

Sources: `Assets/` directory package declarations.

---

## 2. Model Brand Logos and Variant Resolution
Model tiles, search result lists, and details views render brand-specific vector icons located in `Assets/Logos/`. To support automatic light and dark mode switching within WinUI 3 controls, brand logos provide dedicated `.light.svg` variants alongside standard theme-neutral SVG assets.

```
Assets/
└── Logos/
    ├── gguf.svg
    ├── gguf.light.svg
    ├── gemma.light.svg
    ├── gpt.light.svg
    ├── mistral.light.svg
    ├── nvidia.light.svg
    ├── qwen.light.svg
    └── z.light.svg
```

### Key SVG Assets
- **GGUF Format Badge**: `gguf.svg` and `gguf.light.svg` render the universal file format indicator layout containing terminal pin rects and core block styling [Assets/Logos/gguf.svg:1-20](), [Assets/Logos/gguf.light.svg:1-20]().
- **Family Brand Marks**: Vector marks for `gemma`, `gpt`, `mistral`, `nvidia`, `qwen`, and `z` (GLM) handle family identification when catalog metadata is unavailable.

Sources: `Assets/Logos/gguf.svg`, `Assets/Logos/gguf.light.svg`, `Assets/Logos/gemma.light.svg`, `Assets/Logos/nvidia.light.svg`, `Assets/Logos/z.light.svg`, `Assets/Logos/mistral.light.svg`, `Assets/Logos/qwen.light.svg`.

---

## 3. Brand Name Mapping Architecture
When a model lacks an explicit catalog entry (such as an imported local `.gguf`, a folder-enrolled model via `EnrolledFolderScanner`, or a Hub repository outside the curated manifest), the application resolves its brand logo by analyzing the model name string.

This logic is centralized in `ModelBrandNames.BrandFromName`, implemented in `LlamaApp.Common/ModelBrandNames.cs` [LlamaApp.Common/ModelBrandNames.cs:17-48]().

```mermaid
title "Brand Name Mapping Data Flow"
graph TD
    A["ModelNameInput"] --> B["ModelBrandNames.BrandFromName"]
    B --> C{"IsNullorWhitespace"}
    C -->|Yes| D["ReturnNullFallback"]
    C -->|No| E["IteratePatternsArray"]
    E --> F{"PatternIsMatch"}
    F -->|Yes| G["ReturnBrandKey"]
    F -->|No| H["NextPattern"]
    H --> E
    E -->|Exhausted| D
```
Sources: `LlamaApp.Common/ModelBrandNames.cs:1-48`

### Regex Pattern Rules and Lookalike Guards
The mapping engine utilizes compiled, case-insensitive regular expressions anchored on word boundaries. A critical edge case handled by the engine is distinguishing the `gpt` family from `GPTQ` (a quantization format rather than an OpenAI/GPT model family) [LlamaApp.Common/ModelBrandNames.cs:24-33]().

```csharp
private static readonly (Regex Pattern, string Brand)[] Patterns =
[
    (new(@"\bqwen", RegexOptions.IgnoreCase | RegexOptions.Compiled), "qwen"),
    (new(@"\bgemma", RegexOptions.IgnoreCase | RegexOptions.Compiled), "gemma"),
    (new(@"\bopenai", RegexOptions.IgnoreCase | RegexOptions.Compiled), "gpt"),
    (new(@"\bgpt(?!q)", RegexOptions.IgnoreCase | RegexOptions.Compiled), "gpt"),
    (new(@"\bministral|\bdevstral|\bmagistral|\bmistral", RegexOptions.IgnoreCase | RegexOptions.Compiled), "mistral"),
    (new(@"\bglm", RegexOptions.IgnoreCase | RegexOptions.Compiled), "z"),
    (new(@"\bnemotron|\bnvidia", RegexOptions.IgnoreCase | RegexOptions.Compiled), "nvidia"),
];
```
Sources: `LlamaApp.Common/ModelBrandNames.cs:24-33`

- **Negative Lookahead (`(?!q)`)**: The pattern `\bgpt(?!q)` successfully matches `gpt-oss-20b`, `openai_gpt`, and `deepseek-gpt4-alternative`, but explicitly rejects `MyModel-GPTQ-4bit` and `GPTQ.gguf` [LlamaApp.LlamaCpp.Tests/ModelBrandNamesTests.cs:43-50]().
- **Unit Verification**: `LocalBrandFromNameTests` validates boundary enforcement, case-insensitivity, and quantization format isolation [LlamaApp.LlamaCpp.Tests/ModelBrandNamesTests.cs:1-62]().

Sources: `LlamaApp.Common/ModelBrandNames.cs:1-48`, `LlamaApp.LlamaCpp.Tests/ModelBrandNamesTests.cs:1-62`.

---

## 4. Natural Language Space to Code Entity Space

```mermaid
title "Natural Language to Code Entity Mapping: Brand Resolution"
graph TD
    subgraph "NaturalLanguageSpace"
        NL1["UserOpensGgufFile"]
        NL2["FolderEnrolledModel"]
        NL3["QuantizationLookalike"]
    end

    subgraph "CodeEntitySpace"
        CE1["LocalModelImport"]
        CE2["EnrolledFolderScanner"]
        CE3["ModelBrandNames.BrandFromName"]
        CE4["PatternsRegexArray"]
        CE5["LogoAssetResolver"]
    end

    NL1 --> CE1
    NL2 --> CE2
    CE1 --> CE3
    CE2 --> CE3
    NL3 --> CE3
    CE3 --> CE4
    CE4 --> CE5
```
Sources: `LlamaApp.Common/ModelBrandNames.cs:1-48`, `LlamaApp.LlamaCpp.Tests/ModelBrandNamesTests.cs:1-62`.

---

# Page: Packaging, CI/CD and Distribution

# Packaging, CI/CD and Distribution

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/release.yml](.github/workflows/release.yml)
- [Assets/llama-white.ico](Assets/llama-white.ico)
- [GlobalHotkey.cs](GlobalHotkey.cs)
- [LlamaApp.LlamaCpp.Tests/LlamaManagerPidFileTests.cs](LlamaApp.LlamaCpp.Tests/LlamaManagerPidFileTests.cs)
- [LlamaApp.csproj](LlamaApp.csproj)
- [LlamaApp.sln](LlamaApp.sln)
- [Package.appxmanifest](Package.appxmanifest)
- [TrayIconManager.cs](TrayIconManager.cs)
- [docs/store-publishing.md](docs/store-publishing.md)

</details>



## Purpose and Scope

This page provides a high-level overview of how the Llama for Windows desktop application is packaged, tested, signed, and distributed across channels like GitHub Releases, the Microsoft Store, and `winget`. The distribution pipeline relies on MSIX packaging, self-contained Windows App SDK publishing, Azure Trusted Signing, and automated GitHub Actions workflows.

As a PARENT page, this section summarizes the architecture and links to dedicated child pages for deep technical dives:
- [MSIX Packaging and Shell Integration](#5.1)
- [Release Pipeline and Signing](#5.2)
- [Microsoft Store and winget Distribution](#5.3)

Sources: [Package.appxmanifest:1-102](), [LlamaApp.csproj:1-112](), [.github/workflows/release.yml:1-162]()

---

## 5.1 MSIX Packaging and Shell Integration

The application packages its release artifacts as an MSIX deployment unit. This encapsulates the self-contained .NET 10 runtime, Windows App SDK binaries, local assets, and shell integration declarations. 

In [Package.appxmanifest](), the app declares `runFullTrust` capabilities and registers system-level extension points:
- **File Type Association:** Registers `.gguf` file associations so users can launch or set Llama as the default handler via Windows Explorer [Package.appxmanifest:54-62]().
- **Share Target:** Enables users to share text, images (`.jpg`, `.jpeg`, `.png`), or model files into Llama via the Windows share flyout [Package.appxmanifest:72-84]().
- **Protocol Activation:** Handles custom `llama://` deep links (e.g., `llama://chat?prompt=...` or model loading URIs) [Package.appxmanifest:90-94]().

Project configuration in [LlamaApp.csproj]() defines self-contained deployment (`<WindowsAppSDKSelfContained>true</WindowsAppSDKSelfContained>`), disables automatic app bundles to preserve per-architecture flat MSIX files (`<AppxBundle>Never</AppxBundle>`), and targets x64, x86, and ARM64 platforms [LlamaApp.csproj:22-70]().

For detailed analysis of manifest extensions, entry points, and publish profiles, see [MSIX Packaging and Shell Integration](#5.1).

Diagram: MSIX Configuration and Manifest Mapping (Code Entity Space)
```mermaid
graph TD
    Proj["LlamaApp.csproj"] -->|"Defines Properties"| SelfContained["<WindowsAppSDKSelfContained>true</WindowsAppSDKSelfContained>"]
    Proj -->|"Configures App Bundles"| NoBundle["<AppxBundle>Never</AppxBundle>"]
    Manifest["Package.appxmanifest"] -->|"Declares Extensions"| FTA["uap:FileTypeAssociation (.gguf)"]
    Manifest -->|"Declares Extensions"| Share["uap:ShareTarget (Text/Image/Storage)"]
    Manifest -->|"Declares Extensions"| Proto["uap:Protocol (llama://)"]
    Manifest -->|"Declares Capabilities"| Trust["rescap:Capability runFullTrust"]
```
Sources: [Package.appxmanifest:1-102](), [LlamaApp.csproj:1-112]()

---

## 5.2 Release Pipeline and Signing

Automated continuous integration and deployment are driven by GitHub Actions workflows. The pipeline decouples fast test evaluation from expensive packaging and signing jobs.

The build architecture shares a centralized reusable workflow [_build.yml]() that executes unit tests and compilation across architectures, followed by MSBuild MSIX compilation [.github/workflows/release.yml:35-42](). The [release.yml]() workflow consumes these unsigned build outputs, signs them using Azure Trusted Signing (`azure/trusted-signing-action`), bundles per-architecture outputs into an `.msixbundle` via `MakeAppx.exe`, and publishes GitHub Releases [.github/workflows/release.yml:43-145]().

Diagram: Release Pipeline and Execution Flow (Code Entity Space)
```mermaid
graph TD
    Workflow["release.yml"] -->|"Calls Reusable Workflow"| BuildWorkflow["_build.yml"]
    BuildWorkflow -->|"Compiles & Tests"| Unsigned["unsigned MSIX Artifacts"]
    Unsigned -->|"Processed by azure/trusted-signing-action"| SignJob["sign Job (Azure Trusted Signing)"]
    SignJob -->|"Bundled via MakeAppx.exe"| BundleJob["bundle Job (Create .msixbundle)"]
    BundleJob -->|"Publishes Artifacts"| Release["GitHub Release Asset"]
```
Sources: [.github/workflows/release.yml:1-162]()

For comprehensive details on reusable workflows, lock-file validation, and signing secrets, see [Release Pipeline and Signing](#5.2).

---

## 5.3 Microsoft Store and winget Distribution

In addition to GitHub Releases, Llama is distributed through the official Microsoft Store and `winget` package manager. 

The [release.yml]() workflow includes a dedicated `store_bundle` job that transforms unsigned build outputs by rewriting publisher identities to match Partner Center requirements [.github/workflows/release.yml:148-162](). Submissions are managed via the `msstore` CLI tool following procedures documented in [docs/store-publishing.md]() [docs/store-publishing.md:1-116](). Automation handles draft creation and certification pipeline triggers depending on repository variables (`STORE_NO_COMMIT`) [docs/store-publishing.md:61-70]().

Diagram: Microsoft Store Publishing Pipeline (Code Entity Space)
```mermaid
graph TD
    Unsigned["Unsigned Build Artifacts"] -->|"Repackaged via store_bundle job"| StoreBundle["release.yml (store_bundle)"]
    StoreBundle -->|"Uploaded via msstore CLI"| PartnerCenter["Microsoft Partner Center"]
    PartnerCenter -->|"Automated Certification"| MicrosoftStore["Microsoft Store"]
    MicrosoftStore -->|"Manifest Update"| Winget["winget Package Repository"]
```
Sources: [.github/workflows/release.yml:148-162](), [docs/store-publishing.md:1-116]()

For step-by-step instructions on publisher ID mapping, Partner Center authentication, and package manifest generation, see [Microsoft Store and winget Distribution](#5.3).

---

# Page: MSIX Packaging and Shell Integration

# MSIX Packaging and Shell Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/publish.yml](.github/workflows/publish.yml)
- [.github/workflows/release.yml](.github/workflows/release.yml)
- [Assets/llama-white.ico](Assets/llama-white.ico)
- [GlobalHotkey.cs](GlobalHotkey.cs)
- [LlamaApp.LlamaCpp.Tests/LlamaManagerPidFileTests.cs](LlamaApp.LlamaCpp.Tests/LlamaManagerPidFileTests.cs)
- [LlamaApp.csproj](LlamaApp.csproj)
- [LlamaApp.sln](LlamaApp.sln)
- [Package.appxmanifest](Package.appxmanifest)
- [Properties/PublishProfiles/win-arm64.pubxml](Properties/PublishProfiles/win-arm64.pubxml)
- [Properties/PublishProfiles/win-x64.pubxml](Properties/PublishProfiles/win-x64.pubxml)
- [Properties/PublishProfiles/win-x86.pubxml](Properties/PublishProfiles/win-x86.pubxml)
- [TrayIconManager.cs](TrayIconManager.cs)
- [docs/store-publishing.md](docs/store-publishing.md)

</details>



## Purpose and Scope
This section covers the MSIX packaging architecture, app manifest extensions, shell integration features, project build properties, publish profiles, and distribution pipelines for Llama for Windows. The application is packaged as a full-trust MSIX desktop app, leveraging Windows shell capabilities such as File Type Associations (for `.gguf` models), Share Targets (for text, images, and model files), Custom Protocol Handlers (`llama://` deep links), system tray integration (`TrayIconManager`), and global hotkeys (`GlobalHotkey`). It details how `Package.appxmanifest`, `LlamaApp.csproj`, publish profiles, and CI/CD workflows coordinate build output, code signing, and Microsoft Store submissions.

---

## 1. MSIX Manifest (`Package.appxmanifest`)

The application identity, execution level, capabilities, and shell integration points are declared in `Package.appxmanifest`. 

### Identity and Target Environment
The package declares its publisher identity, display names, and target device family. Because Llama for Windows supervises a local `llama.cpp` server and manages arbitrary file operations, it runs as a full-trust desktop application utilizing the `runFullTrust` restricted capability.

* **Identity**: Registered under publisher `CN=Hugging Face, O=Hugging Face, L=Brooklyn, S=New York, C=US, PostalCode=11201` with name `HuggingFaceInc.LlamaApp` [Package.appxmanifest:9-12]().
* **Target Device Family**: Constrained strictly to `Windows.Desktop` with a minimum version floor [Package.appxmanifest:27-29]().
* **Restricted Capabilities**: Declares `<rescap:Capability Name="runFullTrust" />` to bypass unpackaged sandbox restrictions [Package.appxmanifest:99-101]().

### Shell Integration Extensions
The application extends the Windows shell via three distinct extension categories within `<Application>` [Package.appxmanifest:35-96]():

1. **File Type Association (`windows.fileTypeAssociation`)**: Registers Llama as a handler for `.gguf` files, allowing users to invoke "Open With → Llama" from File Explorer [Package.appxmanifest:49-62]().
2. **Share Target (`windows.shareTarget`)**: Allows users to share selected text, images (`.jpg`, `.jpeg`, `.png`), or model files (`.gguf`) from other apps or Explorer directly into Llama [Package.appxmanifest:72-84](). Supported data formats include `Text`, `Bitmap`, and `StorageItems` [Package.appxmanifest:80-82]().
3. **Protocol Activation (`windows.protocol`)**: Registers the `llama://` URI scheme to support deep linking (e.g., `llama://chat?prompt=...` or `llama://model/<id>`) [Package.appxmanifest:85-94]().

```mermaid
graph TD
    subgraph "Natural Language Space"
        A[".gguf File Association"] -->|Open With| D["Shell Activation Event"]
        B["llama:// Protocol"] -->|Deep Link| D
        C["Share Target"] -->|Share Panel| D
    end
    
    subgraph "Code Entity Space"
        D --> E["AppInstance.GetActivatedEventArgs()"]
        E --> F["App.OnLaunched"]
        F --> G["LlamaApp.MainWindow"]
        F --> H["LlamaApp.LlamaManager"]
    end

    Sources: Package.appxmanifest:49-94
```

> **Sources**: `Package.appxmanifest:9-12`, `Package.appxmanifest:27-29`, `Package.appxmanifest:35-96`, `Package.appxmanifest:49-94`, `Package.appxmanifest:99-101`

---

## 2. Project Build and Packaging Settings (`LlamaApp.csproj`)

The main project file configures target frameworks, WinUI 3 packaging flags, self-contained Windows App SDK behaviors, and dependency pins.

### WinUI 3 and MSIX Settings
`LlamaApp.csproj` enables WinUI 3 compilation and MSIX tooling integrations [LlamaApp.csproj:8-12]():
* `<TargetFramework>net10.0-windows10.0.19041.0</TargetFramework>` [LlamaApp.csproj:4]()
* `<UseWinUI>true</UseWinUI>` [LlamaApp.csproj:9]()
* `<EnableMsixTooling>true</EnableMsixTooling>` [LlamaApp.csproj:10]()
* `<WindowsPackageType>MSIX</WindowsPackageType>` [LlamaApp.csproj:11]()

### Self-Contained Deployment
To avoid machine-level runtime dependencies and resolve initialization errors associated with unpackaged or framework-dependent Windows App SDK components, the project enables self-contained deployment [LlamaApp.csproj:13-22]():
* `<WindowsAppSDKSelfContained>true</WindowsAppSDKSelfContained>` [LlamaApp.csproj:22]()

### Bundle and Architecture Rules
* **AppxBundle**: Set to `Never` [LlamaApp.csproj:69]() to prevent per-architecture builds from automatically producing an `.msixbundle`, ensuring loose `.msix` files remain available for CI staging.
* **Platforms**: Explicitly targets `x86`, `x64`, and `ARM64` [LlamaApp.csproj:52](). Any CPU builds are coerced to `x64` to prevent ARM64 native process mismatch issues with WebView2 runtimes [LlamaApp.csproj:83]().

```mermaid
graph TD
    subgraph "Build Configuration Space"
        A["LlamaApp.csproj"] --> B["WindowsPackageType=MSIX"]
        A --> C["WindowsAppSDKSelfContained=true"]
        A --> D["AppxBundle=Never"]
    end

    subgraph "Outputs"
        B --> E["Flat .msix Package"]
        D --> F["Per-Arch Publish Artifacts"]
    end

    Sources: LlamaApp.csproj:3-88
```

> **Sources**: `LlamaApp.csproj:3-88`

---

## 3. Publish Profiles and Trim Analysis

Publish profiles control local and CI publish mechanics for different target architectures.

### Publish Profiles (`.pubxml`)
Specific publish configurations for x86, x64, and ARM64 are located under `Properties/PublishProfiles/` [Properties/PublishProfiles/win-x64.pubxml:1-22](). Each profile defines:
* `<PublishProtocol>FileSystem</PublishProtocol>` [Properties/PublishProfiles/win-x64.pubxml:7]()
* `<SelfContained>true</SelfContained>` [Properties/PublishProfiles/win-x64.pubxml:12]()
* Conditional trimming: `<PublishTrimmed>True</PublishTrimmed>` for non-Debug configurations to reduce binary size [Properties/PublishProfiles/win-x64.pubxml:19-20]().

### Trim Analysis in CI
The publish workflow (`.github/workflows/publish.yml`) enforces strict trim analysis [.github/workflows/publish.yml:91-98](). Any IL warnings outside of generated WinRT / CsWinRT interop patterns (`ABI.*`, `WinRT.*`, `IL2104`) cause the CI build step to fail [.github/workflows/publish.yml:91-98](). This ensures that dynamic code or unannotated reflection does not accidentally break runtime execution in trimmed builds [.github/workflows/publish.yml:65-98]().

```mermaid
graph TD
    subgraph "Publish Pipeline"
        A["dotnet publish"] --> B["Properties/PublishProfiles/win-*.pubxml"]
        B --> C["PublishTrimmed=True"]
        C --> D["Trim Analysis Engine"]
        D -->|IL Warnings Detected| E["Build Failure / Error Annotation"]
        D -->|Clean Analysis| F["Compressed .zip / .msix Artifact"]
    end

    Sources: Properties/PublishProfiles/win-x64.pubxml:1-22, .github/workflows/publish.yml:71-98
```

> **Sources**: `Properties/PublishProfiles/win-x64.pubxml:1-22`, `.github/workflows/publish.yml:71-98`

---

## 4. CI/CD Release Bundling and Microsoft Store Pipeline

The release workflow (`.github/workflows/release.yml`) manages code signing, `.msixbundle` assembly via Windows Kit tools, and Microsoft Store submissions [.github/workflows/release.yml:1-162]().

### Trusted Signing and Bundling
1. **Signing**: Unsigned MSIX packages per architecture (`win-x64`, `win-arm64`) are downloaded [.github/workflows/release.yml:54-58]() and signed using Azure Trusted Signing (`azure/trusted-signing-action`) with SHA256 digests [.github/workflows/release.yml:60-75]().
2. **Bundling**: `MakeAppx.exe` locates the highest-versioned Windows SDK bin tree [.github/workflows/release.yml:95-108]() and combines the signed `.msix` artifacts into a unified `.msixbundle` [.github/workflows/release.yml:110-121](). The bundle is subsequently signed via Azure Trusted Signing [.github/workflows/release.yml:123-138]().

### Microsoft Store Publishing
The `store_bundle` job interacts with the Microsoft Store Developer CLI (`msstore`) [.github/workflows/release.yml:148-162]() using credentials stored in GitHub Secrets and Environment configurations (`PARTNER_CENTER_SELLER_ID`, `PARTNER_CENTER_TENANT_ID`, `PARTNER_CENTER_CLIENT_ID`, `PARTNER_CENTER_CLIENT_SECRET`, `PARTNER_CENTER_APP_ID`) [docs/store-publishing.md:51-60](). Submissions can be held as drafts via `STORE_NO_COMMIT=true` before committing to official certification [docs/store-publishing.md:61-65]().

```mermaid
graph TD
    subgraph "Release Pipeline Space"
        A[".github/workflows/release.yml"] --> B["azure/trusted-signing-action"]
        B --> C["MakeAppx.exe Bundle Creation"]
        C --> D["GitHub Release Asset"]
        C --> E["microsoft-store-apppublisher Action"]
        E --> F["msstore publish CLI"]
        F --> G["Partner Center Submission API"]
    end

    Sources: .github/workflows/release.yml:43-144, docs/store-publishing.md:1-117
```

> **Sources**: `.github/workflows/release.yml:1-162`, `docs/store-publishing.md:1-117`

---

## 5. Shell Integration and System Services

Desktop integration relies on low-level Win32 messaging, tray icon management, and global hotkeys.

### Tray Icon Management (`TrayIconManager`)
`TrayIconManager` owns the system tray notification icon using `H.NotifyIcon.Core` [TrayIconManager.cs:12-62](). Because `Shell_NotifyIcon(NIM_ADD)` fails if the taskbar/explorer is not yet running during system startup, initialization wraps creation in a retry loop (`CreateTrayIconWithRetryAsync`) with up to 60 attempts [TrayIconManager.cs:104-116](). Theme awareness is achieved by tracking `SystemUsesLightTheme` from the registry and subscribing to `UISettings.ColorValuesChanged` to dynamically swap between light and dark tray icons [TrayIconManager.cs:54-61](). Taskbar restarts (`TaskbarCreated`) trigger automatic icon re-addition [TrayIconManager.cs:49-52]().

### Global Hotkeys (`GlobalHotkey`)
`GlobalHotkey` registers the `Alt+Space` shortcut system-wide using a message-only Win32 window and `RegisterHotKey` [GlobalHotkey.cs:6-26](). The window procedure (`WndProc`) intercepts `WM_HOTKEY` messages and dispatches them to the application callback [GlobalHotkey.cs:52-60](). Unregistration occurs deterministically upon disposal [GlobalHotkey.cs:71-90]().

```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Taskbar Creation / Theme Change"] --> B["Tray Icon Lifecycle"]
        C["System-Wide Alt+Press"] --> D["Global Hotkey Summon"]
    end

    subgraph "Code Entity Space"
        B --> E["TrayIconManager.CreateTrayIconWithRetryAsync"]
        B --> F["TrayIconManager.OnColorValuesChanged"]
        D --> G["GlobalHotkey.Register"]
        G --> H["GlobalHotkey._current WndProc"]
        H -->|WM_HOTKEY| I["OverlayWindow Activation"]
    end

    Sources: TrayIconManager.cs:74-105, GlobalHotkey.cs:46-69
```

> **Sources**: `TrayIconManager.cs:1-140`, `GlobalHotkey.cs:1-153`

---

# Page: Release Pipeline and Signing

# Release Pipeline and Signing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/_build.yml](.github/workflows/_build.yml)
- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [.github/workflows/release.yml](.github/workflows/release.yml)
- [Assets/llama-white.ico](Assets/llama-white.ico)
- [Directory.Build.props](Directory.Build.props)
- [GlobalHotkey.cs](GlobalHotkey.cs)
- [LlamaApp.Common/packages.lock.json](LlamaApp.Common/packages.lock.json)
- [LlamaApp.HuggingFace/packages.lock.json](LlamaApp.HuggingFace/packages.lock.json)
- [LlamaApp.LlamaCpp.Tests/LlamaManagerPidFileTests.cs](LlamaApp.LlamaCpp.Tests/LlamaManagerPidFileTests.cs)
- [LlamaApp.LlamaCpp.Tests/LlamaManagerStatusDerivationTests.cs](LlamaApp.LlamaCpp.Tests/LlamaManagerStatusDerivationTests.cs)
- [LlamaApp.LlamaCpp.Tests/ModelsPresetSpecTests.cs](LlamaApp.LlamaCpp.Tests/ModelsPresetSpecTests.cs)
- [LlamaApp.LlamaCpp.Tests/packages.lock.json](LlamaApp.LlamaCpp.Tests/packages.lock.json)
- [LlamaApp.LlamaCpp/packages.lock.json](LlamaApp.LlamaCpp/packages.lock.json)
- [LlamaApp.csproj](LlamaApp.csproj)
- [LlamaApp.sln](LlamaApp.sln)
- [Package.appxmanifest](Package.appxmanifest)
- [TrayIconManager.cs](TrayIconManager.cs)
- [docs/store-publishing.md](docs/store-publishing.md)

</details>



This page documents the packaging, continuous integration, and release pipeline architecture for Llama for Windows. It covers the reusable workflow definition `[.github/workflows/_build.yml]()`, the continuous integration pipeline `[.github/workflows/ci.yml]()`, the release automation pipeline `[.github/workflows/release.yml]()`, Azure Trusted Signing integration, package bundling via `makeappx.exe`, Microsoft Store submission via `[docs/store-publishing.md]()`, and transitive dependency lock-file enforcement.

---

## 1. Pipeline Architecture and Reusable Workflow (`_build.yml`)

The backbone of the repository's CI/CD automation is the reusable workflow defined in `[.github/workflows/_build.yml]()`. To prevent drift between pull request checks and production releases, both `ci.yml` and `release.yml` invoke this single source of truth `[.github/workflows/_build.yml:3-8]()`.

The job execution sequence enforces a "test-first" philosophy `[.github/workflows/_build.yml:10-14]()`. Tests run before any packaging jobs execute, ensuring compilation and logic errors fail within minutes without consuming expensive Windows runner time on MSIX packing `[.github/workflows/_build.yml:10-14]()`.

```mermaid
graph TD
    WorkflowTrigger["WorkflowTrigger\n(ci.yml / release.yml)"] --> ReusableWorkflow["ReusableWorkflow\n(_build.yml)"]
    ReusableWorkflow --> JobTest["JobTest\n(x64 & arm64 matrix)"]
    JobTest --> DotnetTestLlamaCpp["DotnetTestLlamaCpp\n(LlamaApp.LlamaCpp.Tests)"]
    JobTest --> DotnetTestApp["DotnetTestApp\n(LlamaApp.Tests)"]
    JobTest --> JobBuild["JobBuild\n(MSBuild MSIX win-x64 / win-arm64)"]
    JobBuild --> SetPackageVersionFromTag["SetPackageVersionFromTag\n([.github/workflows/_build.yml:133-140]())"]
    SetPackageVersionFromTag --> GenerateAppxPackage["GenerateAppxPackage\n([.github/workflows/_build.yml:113-116]())"]
    GenerateAppxPackage --> UploadUnsignedMsix["UploadUnsignedMsix\n(Artifact upload)"]

    sub5["Sources: .github/workflows/_build.yml"]
    style sub5 fill:none,stroke:none
```

Sources: `[.github/workflows/_build.yml:1-222]()`

### Version Tagging and Manifest Patching

When invoked with a version tag (e.g., during releases), the build job sanitizes the Git tag into a 4-part numeric MSIX version (`v1.2.3` becomes `1.2.3.0`) `[.github/workflows/_build.yml:133-150]()`. Because MSIX schemas reject prerelease tags (such as `-alpha`), any suffix is stripped before updating the `Version` attribute inside `Package.appxmanifest` `[.github/workflows/_build.yml:127-132]()`.

Sources: `[.github/workflows/_build.yml:127-150]()`

---

## 2. Continuous Integration (`ci.yml`)

Continuous integration runs automatically on every push and pull request targeting the `main` branch `[.github/workflows/ci.yml:13-16]()`. 

```mermaid
graph LR
    PushOrPr["PushOrPr\n([ci.yml:13-16]())"] --> ConcurrencyGroup["ConcurrencyGroup\n([ci.yml:24-25]())"]
    ConcurrencyGroup --> CallBuildWorkflow["CallBuildWorkflow\n([ci.yml:28-31]())"]
    CallBuildWorkflow --> UnsignedMsixArtifacts["UnsignedMsixArtifacts\n(Review & validation)"]

    sub1["Sources: .github/workflows/ci.yml"]
    style sub1 fill:none,stroke:none
```

Sources: `[.github/workflows/ci.yml:1-30]()`

Key properties of the CI pipeline:
* **Concurrency Cancellation**: Active runs on the same branch or PR automatically cancel in-progress predecessors to save runner capacity `[.github/workflows/ci.yml:24-25]()`.
* **Unsigned Outputs**: Artifacts produced are strictly unsigned. Code signing secrets are intentionally isolated from PR builds and forks to protect signing infrastructure `[.github/workflows/ci.yml:3-6]()`.

Sources: `[.github/workflows/ci.yml:3-25]()`

---

## 3. Release Orchestration and Code Signing (`release.yml`)

The release pipeline triggers upon pushing a version tag matching `v*` or via manual workflow dispatch `[.github/workflows/release.yml:21-25]()`. It handles multi-architecture signing, `.msixbundle` assembly, and Microsoft Store submission preparation.

```mermaid
graph TD
    TagPush["TagPush\n([release.yml:21-25]())"] --> JobBuildRelease["JobBuildRelease\n(_build.yml reusable workflow)\n([release.yml:35-42]())"]
    JobBuildRelease --> JobSign["JobSign\n(Azure Trusted Signing)\n([release.yml:43-82]())"]
    JobSign --> JobBundle["JobBundle\n(MakeAppx.exe & Sign Bundle)\n([release.yml:83-145]())"]
    JobBuildRelease --> JobStoreBundle["JobStoreBundle\n(Partner Center Publisher)\n([release.yml:148-162]())"]

    sub2["Sources: .github/workflows/release.yml"]
    style sub2 fill:none,stroke:none
```

Sources: `[.github/workflows/release.yml:1-162]()`

### Azure Trusted Signing Integration

Instead of managing local PFX certificate files and private keys, the release pipeline authenticates against Azure to sign binaries via cloud-based hardware security modules:
* **Action Used**: `azure/trusted-signing-action` `[.github/workflows/release.yml:61]()`
* **Parameters**: Requires Azure tenant ID, client ID, client secret, endpoint URL, account name, and certificate profile name `[.github/workflows/release.yml:62-68]()`.
* **Digest & Timestamp**: Applies `SHA256` file digests and RFC3161 timestamps via `http://timestamp.acs.microsoft.com/` `[.github/workflows/release.yml:72-74]()`.

Sources: `[.github/workflows/release.yml:60-75]()`

---

## 4. MSIX Bundling (`makeappx.exe`)

Once individual architecture payloads (`win-x64` and `win-arm64`) are signed, the `bundle` job combines them into a unified `.msixbundle` `[.github/workflows/release.yml:83-87]()`.

1. **Tool Discovery**: PowerShell locates the highest-versioned `makeappx.exe` utility across the Windows Kits SDK installation path on the runner `[.github/workflows/release.yml:95-108]()`.
2. **Staging**: Signed MSIX packages are copied into an input directory `[.github/workflows/release.yml:118-120]()`.
3. **Execution**: `makeappx.exe bundle` compiles the packages into `LlamaApp-{TAG}.msixbundle` `[.github/workflows/release.yml:121]()`.
4. **Security Isolation**: The Git tag is passed strictly through environment variables (`$env:TAG`) rather than inline string interpolation to prevent command injection from malicious tag names `[.github/workflows/release.yml:112-117]()`.

```mermaid
sequenceDiagram
    participant GH as GitHubActionsRunner
    participant SDK as WindowsKitsSdkMakeAppx
    participant TS as AzureTrustedSigning

    GH->>SDK: Locate makeappx.exe [release.yml:99-108]
    GH->>GH: Gather signed win-x64 & win-arm64 msix packages [release.yml:88-93]
    SDK->>GH: Produce LlamaApp-{TAG}.msixbundle [release.yml:121]
    GH->>TS: Sign .msixbundle file [release.yml:123-138]
    TS->>GH: Signed msixbundle artifact [release.yml:139-144]
```

Sources: `[.github/workflows/release.yml:83-145]()`

---

## 5. Microsoft Store and Partner Center Submission (`store_bundle`)

In addition to GitHub releases, `release.yml` includes a `store_bundle` job that packages unsigned MSIX outputs for Microsoft Store distribution `[.github/workflows/release.yml:148-162]()`. 

* **Publisher Override**: Repackages binaries with the Partner Center Publisher ID (`STORE_PUBLISHER`) `[.github/workflows/release.yml:154]()`.
* **CLI Tooling**: Relies on Microsoft's Store Developer CLI (`msstore`) via official GitHub action wrappers as detailed in `[docs/store-publishing.md:1-116]()`.
* **Review Gate**: Gated by a GitHub environment (`microsoft-store`) requiring mandatory human reviewers before committing submissions to certification `[docs/store-publishing.md:67-69]()`.
* **Draft Mode**: Controlled via `STORE_NO_COMMIT` repository variables to permit safe draft-only dry runs `[docs/store-publishing.md:61-65]`.

Sources: `[.github/workflows/release.yml:148-162]()`, `[docs/store-publishing.md:1-116]()`

---

## 6. Dependency Lock-File Enforcement

To guarantee repeatable builds and protect against silent supply-chain drift, the codebase enforces strict transitive dependency locking across all projects `[Directory.Build.props]()`.

* **Lock-File Declaration**: Declares `<RestorePackagesWithLockFile>true</RestorePackagesWithLockFile>` globally `[Directory.Build.props]()`.
* **RID Uniformity**: Declares a shared set of runtime identifiers across every project (`[LlamaApp.Common/packages.lock.json:1-16]`, `[LlamaApp.LlamaCpp.Tests/packages.lock.json:1-118]()`) so that dependency resolution evaluates a single consistent closure regardless of target architecture.
* **Locked Mode CI**: Workflow steps invoke `dotnet test` with `-p:RestoreLockedMode=true` to ensure builds fail if any `packages.lock.json` requires updating `[.github/workflows/_build.yml:56-65]()`.

```mermaid
graph TD
    DirectoryBuildProps["DirectoryBuildProps\n(RestorePackagesWithLockFile=true)"] --> SharedRuntimeIdentifiers["SharedRuntimeIdentifiers\n(RID uniform set)"]
    SharedRuntimeIdentifiers --> PackagesLockJson["PackagesLockJson\n(Transitive Closure)"]
    PackagesLockJson --> DotnetTestPublish["DotnetTestPublish\n(-p:RestoreLockedMode=true)\n([.github/workflows/_build.yml:56-65]())"]

    sub3["Sources: Directory.Build.props, .github/workflows/_build.yml"]
    style sub3 fill:none,stroke:none
```

Sources: `[Directory.Build.props]`, `[.github/workflows/_build.yml:56-65]()`, `[LlamaApp.LlamaCpp.Tests/packages.lock.json:1-118]()`, `[LlamaApp.Common/packages.lock.json:1-16]()`

---

# Page: Microsoft Store and winget Distribution

# Microsoft Store and winget Distribution

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/release.yml](.github/workflows/release.yml)
- [Assets/llama-white.ico](Assets/llama-white.ico)
- [GlobalHotkey.cs](GlobalHotkey.cs)
- [LlamaApp.LlamaCpp.Tests/LlamaManagerPidFileTests.cs](LlamaApp.LlamaCpp.Tests/LlamaManagerPidFileTests.cs)
- [LlamaApp.csproj](LlamaApp.csproj)
- [LlamaApp.sln](LlamaApp.sln)
- [Package.appxmanifest](Package.appxmanifest)
- [TrayIconManager.cs](TrayIconManager.cs)
- [docs/store-publishing.md](docs/store-publishing.md)
- [packaging/winget/HuggingFace.Llama.installer.yaml](packaging/winget/HuggingFace.Llama.installer.yaml)
- [packaging/winget/HuggingFace.Llama.locale.en-US.yaml](packaging/winget/HuggingFace.Llama.locale.en-US.yaml)
- [packaging/winget/HuggingFace.Llama.yaml](packaging/winget/HuggingFace.Llama.yaml)
- [packaging/winget/README.md](packaging/winget/README.md)

</details>



This section details the automated and manual publishing pipelines used to distribute Llama for Windows to the Microsoft Store via Partner Center and through the Windows Package Manager (winget). It covers identity management, non-interactive authentication workflows, secret configurations, and the structure of the winget manifest package layout.

Sources: `docs/store-publishing.md:1-17` [docs/store-publishing.md:1-17](), `packaging/winget/README.md:1-8` [packaging/winget/README.md:1-8]()

---

## 1. Microsoft Store Publishing Architecture

The release pipeline (`.github/workflows/release.yml`) executes automated submissions of signed `.msixbundle` binaries to the Microsoft Store via the official Microsoft Store Developer CLI (`msstore`) [docs/store-publishing.md:1-18](). The submission job (`store_bundle`) is triggered upon pushing a `v*` tag, passing through building, signing (`azure/trusted-signing-action`), and a human review gate backed by a GitHub environment (`microsoft-store`) containing required reviewers [docs/store-publishing.md:3-10](), [.github/workflows/release.yml:148-161]().

The underlying plumbing relies on the `microsoft-store-apppublisher` GitHub Action, which wraps the `msstore` utility [docs/store-publishing.md:12-18](). Non-interactive authentication uses an Entra (Azure AD) application linked via `msstore reconfigure` flags before executing `msstore publish` [docs/store-publishing.md:71-82]().

```mermaid
graph TD
    TagPush[TagPush_vTag] --> BuildJob[release.yml_build]
    BuildJob --> UnsignedArtifact[msix_unsigned_rid_sha]
    UnsignedArtifact --> StoreJob[release.yml_store_bundle]
    StoreJob --> EnvGate[GitHubEnvironment_microsoft-store]
    EnvGate --> ActionWrap[MicrosoftStoreAppPublisherAction]
    ActionWrap --> Reconfig[msstore_reconfigure_tenantId_clientId]
    Reconfig --> PublishCmd[msstore_publish_appId_PARTNER_CENTER_APP_ID]
    PublishCmd --> Cert[MicrosoftStoreCertification]

    sub-graph Code_Entity_Space
        TagPush
        BuildJob
        UnsignedArtifact
        StoreJob
        EnvGate
        ActionWrap
        Reconfig
        PublishCmd
        Cert
    end
```
*Figure 1: Store publishing data flow from GitHub Actions tag push to Microsoft Store certification using code workflow entities.*

Sources: `.github/workflows/release.yml:1-345` [.github/workflows/release.yml:1-344](), `docs/store-publishing.md:1-117` [docs/store-publishing.md:1-116]()

---

## 2. Partner Center Integration and Credential Management

To achieve unattended publication from the CI pipeline, the Partner Center account must be tied to an Entra ID application registration with developer privileges [docs/store-publishing.md:38-48](). 

### Configuration Parameters
The pipeline reads explicit repository secrets and variables to configure the CLI environment:

| Identifier | Configuration Type | Purpose |
|---|---|---|
| `PARTNER_CENTER_SELLER_ID` | Repository Secret | Integer seller/account ID from account settings [docs/store-publishing.md:55-55]() |
| `PARTNER_CENTER_TENANT_ID` | Repository Secret | Entra directory tenant ID [docs/store-publishing.md:56-56]() |
| `PARTNER_CENTER_CLIENT_ID` | Repository Secret | Entra application client ID [docs/store-publishing.md:57-57]() |
| `PARTNER_CENTER_CLIENT_SECRET` | Repository Secret | Entra application client secret [docs/store-publishing.md:58-58]() |
| `PARTNER_CENTER_APP_ID` | Repository Secret | Store product GUID target for submissions [docs/store-publishing.md:59-59]() |
| `STORE_NO_COMMIT` | Repository Variable | When set to `true`, halts submission at draft status in Partner Center [docs/store-publishing.md:61-66]() |

Under the hood, the `msstore reconfigure` command updates local configuration settings at `%LOCALAPPDATA%\Microsoft\MSStore.CLI\settings.json` and populates the local credential manager [docs/store-publishing.md:83-87]().

Sources: `docs/store-publishing.md:21-90` [docs/store-publishing.md:21-90]()

---

## 3. Winget Distribution Manifests

The Windows Package Manager (winget) distribution relies on three core YAML manifests located in the repository's `packaging/winget/` directory, reflecting the schema requirements of the upstream `winget-pkgs` repository [packaging/winget/README.md:9-14]().

```mermaid
graph TD
    WingetDir[packaging_winget_Directory] --> VerManifest[HuggingFace_Llama_yaml]
    WingetDir --> LocaleManifest[HuggingFace_Llama_locale_en_US_yaml]
    WingetDir --> InstallerManifest[HuggingFace_Llama_installer_yaml]

    InstallerManifest --> BundleTarget[Release_LlamaApp_msixbundle]
    InstallerManifest --> FamName[PackageFamilyName_HuggingFace_Llama]

    sub-graph Code_Entity_Space
        WingetDir
        VerManifest
        LocaleManifest
        InstallerManifest
        BundleTarget
        FamName
    end
```
*Figure 2: Structure and interdependencies of winget package manifests mapped to file entities.*

### Manifest File Layout
1. **Version Manifest** (`HuggingFace.Llama.yaml`): Declares the package identifier (`HuggingFace.Llama`) and version using manifest type version `1.6.0` [packaging/winget/HuggingFace.Llama.yaml:1-9]().
2. **Locale Manifest** (`HuggingFace.Llama.locale.en-US.yaml`): Provides default-locale metadata, including publisher name (`Hugging Face`), short descriptions, tags (`ai`, `llm`, `llama`, `llama.cpp`), and support links [packaging/winget/HuggingFace.Llama.locale.en-US.yaml:1-33]().
3. **Installer Manifest** (`HuggingFace.Llama.installer.yaml`): Maps the architecture (`x64`/ARM64 via `.msixbundle`), installer type (`msix`), scope (`user`), and the installer URL paired with its cryptographic SHA256 checksum [packaging/winget/HuggingFace.Llama.installer.yaml:1-30]().

Sources: `packaging/winget/HuggingFace.Llama.yaml:1-10` [packaging/winget/HuggingFace.Llama.yaml:1-9](), `packaging/winget/HuggingFace.Llama.locale.en-US.yaml:1-34` [packaging/winget/HuggingFace.Llama.locale.en-US.yaml:1-33](), `packaging/winget/HuggingFace.Llama.installer.yaml:1-31` [packaging/winget/HuggingFace.Llama.installer.yaml:1-30](), `packaging/winget/README.md:9-24` [packaging/winget/README.md:9-24]()

---

## 4. Release and Update Automation via wingetcreate

Releases update the winget-pkgs registry automatically or via the `wingetcreate` utility tool [packaging/winget/README.md:38-50](). 

When a new version tag is cut, the `wingetcreate update` command downloads the release `.msixbundle`, computes its SHA256 hash, updates the installer manifests, and handles PR submissions to `winget-pkgs` [packaging/winget/README.md:43-50]().

Maintainers validate local changes prior to submission using the CLI validation suite:
```powershell
winget validate --manifest .
winget show --manifest .
winget install --manifest .
```
`winget validate` enforces strict schema checks, checking that installer URLs are reachable and that cryptographic hashes match the downloaded asset before publication [packaging/winget/README.md:58-67]().

Sources: `packaging/winget/README.md:38-67` [packaging/winget/README.md:38-67]()

---

# Page: Testing

# Testing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Assets/Fit/fit.svg](Assets/Fit/fit.svg)
- [Assets/Fit/might-fit.svg](Assets/Fit/might-fit.svg)
- [Assets/Fit/no-way.svg](Assets/Fit/no-way.svg)
- [LlamaApp.Common/DraftHeads.cs](LlamaApp.Common/DraftHeads.cs)
- [LlamaApp.HuggingFace/Properties/AssemblyInfo.cs](LlamaApp.HuggingFace/Properties/AssemblyInfo.cs)
- [LlamaApp.LlamaCpp.Tests/DraftHeadsTests.cs](LlamaApp.LlamaCpp.Tests/DraftHeadsTests.cs)
- [LlamaApp.LlamaCpp.Tests/LlamaApp.LlamaCpp.Tests.csproj](LlamaApp.LlamaCpp.Tests/LlamaApp.LlamaCpp.Tests.csproj)
- [LlamaApp.Tests/HardwareFitPresentationTests.cs](LlamaApp.Tests/HardwareFitPresentationTests.cs)
- [LlamaApp.Tests/LlamaApp.Tests.csproj](LlamaApp.Tests/LlamaApp.Tests.csproj)

</details>



## Purpose and Scope

The `Llama for Windows` test suite is structured around a strict pure-function testing philosophy that decouples verifiable business logic, parsers, and presentation helpers from heavy UI frameworks and operating system hooks. By isolating platform-dependent components, the codebase enables comprehensive unit testing of core systems—such as server protocol parsing, hardware fit calculations, and speculative decoding head detection—without requiring instantiated WinUI 3 windows or active hardware accelerators. 

Testing is partitioned into two dedicated test projects:
- `LlamaApp.LlamaCpp.Tests`: Validates runtime behaviors, API schemas, server management protocols, and model metadata heuristics [LlamaApp.LlamaCpp.Tests/LlamaApp.LlamaCpp.Tests.csproj:1-25]().
- `LlamaApp.Tests`: Exercises presentation logic, view-model state machines, and formatting helpers [LlamaApp.Tests/LlamaApp.Tests.csproj:1-49]().

```mermaid
graph TD
    sub5[""Natural Language Space'']
    sub6[""Code Entity Space'']

    sub5 -->|"Runtime & Protocol Testing"| A[""LlamaApp.LlamaCpp.Tests""]
    sub5 -->|"Presentation & Logic Testing"| B[""LlamaApp.Tests""]

    A --> C[""HardwareFitHeuristicTests.cs""]
    A --> D[""DraftHeadsTests.cs""]
    A --> E[""HubRepoFilesTests.cs""]

    B --> F[""HardwareFitPresentationTests.cs""]

    style A fill:#none
    style B fill:#none
    style C fill:#none
    style D fill:#none
    style E fill:#none
    style F fill:#none
```
Sources: `LlamaApp.Tests/LlamaApp.Tests.csproj:1-49`, `LlamaApp.LlamaCpp.Tests/LlamaApp.LlamaCpp.Tests.csproj:1-25`, `LlamaApp.Tests/HardwareFitPresentationTests.cs:1-63`, `LlamaApp.LlamaCpp.Tests/DraftHeadsTests.cs:1-121`

---

## 6.1 Runtime and Protocol Tests

The runtime test assembly (`LlamaApp.LlamaCpp.Tests`) exercises background components that interact with system files, REST interfaces, and server processes. Because classes like `HubClient` and `HardwareFitHeuristic` are designed around pure functions or replaceable handlers, tests can evaluate complex edge cases—such as malformed repository trees, spec-type mappings, and hardware budget classifications—entirely in memory.

For details on schema and SSE parsing, PID file supervision, path resolution, preset INI injection, deep links, secret protection, and zombie artifact handling, see [Runtime and Protocol Tests](#6.1).

```mermaid
graph TD
    sub1[""Natural Language Space'']
    sub2[""Code Entity Space'']

    sub1 -->|"Draft Head Detection"| G[""DraftHeads.cs""]
    sub1 -->|"Repo File Parsing"| H[""HubClient.cs""]
    sub1 -->|"Hardware Fit Heuristic"| I[""HardwareFitHeuristic.cs""]

    G -->|"Tested By"| J[""DraftHeadsTests.cs""]
    H -->|"Tested By"| K[""HubRepoFilesTests.cs""]
    I -->|"Tested By"| L[""HardwareFitHeuristicTests.cs""]

    style G fill:#none
    style H fill:#none
    style I fill:#none
    style J fill:#none
    style K fill:#none
    style L fill:#none
```
Sources: `LlamaApp.Common/DraftHeads.cs:1-117`, `LlamaApp.LlamaCpp/HardwareFitHeuristic.cs:1-155`, `LlamaApp.LlamaCpp.Tests/DraftHeadsTests.cs:1-121`, `LlamaApp.LlamaCpp.Tests/HubRepoFilesTests.cs:1-99`, `LlamaApp.LlamaCpp.Tests/HardwareFitHeuristicTests.cs:1-174`

### Key Runtime Test Coverage Areas

| Sub-System | Target Code Entity | Test Coverage Focus |
| :--- | :--- | :--- |
| **Draft Head Detection** | `DraftHeads` [LlamaApp.Common/DraftHeads.cs:43-117]() | Sidecar prefix priority (`dspark` > `dflash` > `mtp`), case insensitivity, embedded MTP tag parsing [LlamaApp.LlamaCpp.Tests/DraftHeadsTests.cs:17-120](). |
| **Hub API Integration** | `HubClient` [LlamaApp.LlamaCpp.Tests/HubRepoFilesTests.cs:13-99]() | Tree listing payload resilience, malformed JSON handling, and root slash preservation in requests [LlamaApp.LlamaCpp.Tests/HubRepoFilesTests.cs:16-64](). |
| **Hardware Budgeting** | `HardwareFitHeuristic` [LlamaApp.LlamaCpp.Tests/HardwareFitHeuristicTests.cs:13-173]() | VRAM + RAM budget splitting, comfort/optimism band boundaries (`Classify`), and fail-open behaviors for unknown estimators [LlamaApp.LlamaCpp.Tests/HardwareFitHeuristicTests.cs:35-172](). |

Sources: `LlamaApp.Common/DraftHeads.cs:43-117`, `LlamaApp.LlamaCpp/HardwareFitHeuristic.cs:1-155`, `LlamaApp.LlamaCpp.Tests/DraftHeadsTests.cs:17-120`, `LlamaApp.LlamaCpp.Tests/HubRepoFilesTests.cs:13-99`, `LlamaApp.LlamaCpp.Tests/HardwareFitHeuristicTests.cs:13-174`

---

## 6.2 Presentation Logic Tests

The presentation test assembly (`LlamaApp.Tests`) verifies the correctness of UI-bound formatting logic, color derivations, and view-model state rules without spinning up XAML windows or requiring the Windows App SDK runtime [LlamaApp.Tests/LlamaApp.Tests.csproj:4-16]. The test project runs as an unpackaged .NET host with specific properties coercing platform resolution to match the MSIX-packaged app [LlamaApp.Tests/LlamaApp.Tests.csproj:22-45].

For details on presentation helpers (download progress, server/device status, hub rows, empty state), settings serialization, log sanitization, and user agent strings, see [Presentation Logic Tests](#6.2).

```mermaid
graph TD
    sub3[""Natural Language Space'']
    sub4[""Code Entity Space'']

    sub3 -->|"Fit Presentation Logic"| M[""HardwareFitPresentation.cs""]
    sub3 -->|"Test Assembly Configuration"| N[""LlamaApp.Tests.csproj""]

    M -->|"Tested By"| O[""HardwareFitPresentationTests.cs""]
    N -->|"Disables App SDK Bootstrapper"| O

    style M fill:#none
    style N fill:#none
    style O fill:#none
```
Sources: `LlamaApp.Tests/LlamaApp.Tests.csproj:1-49`, `LlamaApp.Tests/HardwareFitPresentationTests.cs:7-63`

### Presentation Test Characteristics
- **Platform Agnosticism**: XAML objects and visual trees are omitted from unit tests, allowing verification of view-model calculations on non-Windows build agents or standard CI runners [LlamaApp.Tests/LlamaApp.Tests.csproj:4-6], [LlamaApp.Tests/HardwareFitPresentationTests.cs:12-16]().
- **Color and Label Mapping**: Verifies that enum values like `HardwareFitLevel` correctly map to distinct visual states, distinct color channel distributions, and human-readable tooltips [LlamaApp.Tests/HardwareFitPresentationTests.cs:20-62]().

Sources: `LlamaApp.Tests/LlamaApp.Tests.csproj:1-49`, `LlamaApp.Tests/HardwareFitPresentationTests.cs:20-62`

---

# Page: Runtime and Protocol Tests

# Runtime and Protocol Tests

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LlamaApp.Common/DraftHeads.cs](LlamaApp.Common/DraftHeads.cs)
- [LlamaApp.Common/SharedImage.cs](LlamaApp.Common/SharedImage.cs)
- [LlamaApp.HuggingFace/Properties/AssemblyInfo.cs](LlamaApp.HuggingFace/Properties/AssemblyInfo.cs)
- [LlamaApp.LlamaCpp.Tests/DraftHeadsTests.cs](LlamaApp.LlamaCpp.Tests/DraftHeadsTests.cs)
- [LlamaApp.LlamaCpp.Tests/GgufFileTests.cs](LlamaApp.LlamaCpp.Tests/GgufFileTests.cs)
- [LlamaApp.LlamaCpp.Tests/LlamaApp.LlamaCpp.Tests.csproj](LlamaApp.LlamaCpp.Tests/LlamaApp.LlamaCpp.Tests.csproj)
- [LlamaApp.LlamaCpp.Tests/LlamaManagerLaunchSettingsTests.cs](LlamaApp.LlamaCpp.Tests/LlamaManagerLaunchSettingsTests.cs)
- [LlamaApp.LlamaCpp.Tests/LlamaManagerSchemaTests.cs](LlamaApp.LlamaCpp.Tests/LlamaManagerSchemaTests.cs)

</details>



## Purpose and Scope
This page details the testing strategy, architecture, and verification logic implemented in `LlamaApp.LlamaCpp.Tests` and related test suites (`LlamaApp.Tests`). The test harness validates critical lower-level protocols, parsing routines, process supervision mechanics, artifact hygiene, and security boundaries without requiring a full graphical desktop environment or active GPU hardware.

Sources: `[LlamaApp.LlamaCpp.Tests/LlamaApp.LlamaCpp.csproj:1-25]()`

---

## 1. Server Response Parsing and Schema Verification

The server supervisor communicates with the embedded `llama-server` instance via local HTTP endpoints. Robust protocol handling requires distinguishing between valid empty states, network errors, and fatal crash states.

### Models Endpoint Parsing and DTO Mapping
`LlamaManagerSchemaTests` verifies the mapping contract between `ServerModelDto` payloads returned by the local server's `/models` endpoint and internal `ServerModel` representations (`[LlamaApp.LlamaCpp.Tests/LlamaManagerSchemaTests.cs:14-143]()`).

Key test assertions cover:
* Valid model payload mappings including vision modalities, quantization tags, and source paths (`[LlamaApp.LlamaCpp.Tests/LlamaManagerSchemaTests.cs:18-45]()`).
* Unloading and downloading states correctly isolating flags (`IsLoading`, `IsDownloading`, `IsLoaded`) (`[LlamaApp.LlamaCpp.Tests/LlamaManagerSchemaTests.cs:47-86]()`).
* Sleeping model states (`--sleep-idle-seconds` firing) preserving active loaded status so the overlay and tray flyout do not flap (`[LlamaApp.LlamaCpp.Tests/LlamaManagerSchemaTests.cs:88-109]()`).
* Server-sent events (SSE) stream parsing for `download_finished`, `download_progress`, and chunk event aggregation (`[LlamaApp.LlamaCpp.Tests/LlamaManagerSchemaTests.cs:145-195]()`).

Title: Test-to-Code Architecture for Schema and SSE Parsers
```mermaid
graph TD
    A["LlamaManagerSchemaTests"] -->|"Feeds JSON DTO"| B["LlamaManager.Map"]
    B -->|"Produces"| C["ServerModel"]
    A -->|"Feeds SSE Payload"| D["ParseSseStream"]
    D -->|"Yields Events"| E["Event/Model/Data Tuple"]

    classDef default stroke:#000,fill:#fff;
```
Sources: `[LlamaApp.LlamaCpp.Tests/LlamaManagerSchemaTests.cs:1-195]()`

---

## 2. Launch Settings and Endpoint Differentiation

The application monitors configuration modifications to determine whether a parameter change requires a full server relaunch, a REST client re-binding, or a pure in-memory flag update.

### Launch Settings Apply and Normalization
`LlamaManagerLaunchSettingsTests` tests live settings application logic implemented in `LlamaManager` (`[LlamaApp.LlamaCpp.Tests/LlamaManagerLaunchSettingsTests.cs:7-181]()`).

* **Endpoint vs. Flag Differentiation:** `LlamaManager.EndpointDiffers` detects changes to core networking parameters (`ServerPort`, `ListenAddress`, `ApiKey`) requiring client re-binding, whereas `LlamaManager.LaunchDiffers` detects broader environment changes (cache directories, idle timeout, serve flags) (`[LlamaApp.LlamaCpp.Tests/LlamaManagerLaunchSettingsTests.cs:35-89]()`).
* **Address Normalization:** Invalid listen addresses or out-of-range ports are automatically normalized or rejected to prevent foreign endpoints from taking over the loopback client (`[LlamaApp.LlamaCpp.Tests/LlamaManagerLaunchSettingsTests.cs:141-163]()`).

Title: Launch Settings Evaluation Flow
```mermaid
graph TD
    A["Settings Snapshot Input"] -->|"Evaluated by"| B["LlamaManager.LaunchDiffers"]
    B -->|"True"| C["Check EndpointDiffers"]
    C -->|"True"| D["Rebind REST Client & Restart Server"]
    C -->|"False"| E["Apply In-Memory Flags Without Restart"]
    B -->|"False"| F["No-Op"]

    classDef default stroke:#000,fill:#fff;
```
Sources: `[LlamaApp.LlamaCpp.Tests/LlamaManagerLaunchSettingsTests.cs:1-181]()`

---

## 3. Speculative Decoding and Repository Tree Parsing

Speculative decoding relies on detecting companion sidecar models or embedded multi-token prediction (MTP) tags in repository file trees.

### Hub Tree Parsing and Draft Head Detection
`DraftHeadsTests` verifies that repository file lists fetched from Hugging Face are correctly parsed and filtered (`[LlamaApp.LlamaCpp.Tests/DraftHeadsTests.cs:6-121]`, `[LlamaApp.Common/DraftHeads.cs:38-117]()`).

* **Sidecar Preference Order:** `DraftHeads.DetectSidecar` ranks draft heads using the preference hierarchy: `Dspark` > `Dflash` > `Mtp`, reflecting performance characteristics measured in llama.cpp (`[LlamaApp.Common/DraftHeads.cs:67-88]()`).
* **Embedded MTP Recognition:** `DraftHeads.HasEmbeddedMtp` inspects main GGUF filename suffixes for embedded routing tags (e.g., `-mtp.gguf`) versus standalone sidecar prefixes (`mtp-`) (`[LlamaApp.Common/DraftHeads.cs:99-104]()`).
* **Model ID Parsing:** `DraftHeads.RepoFromModelId` strips quantization tags following the colon while preserving repository identifiers (`[LlamaApp.Common/DraftHeads.cs:112-116]()`).

Sources: `[LlamaApp.LlamaCpp.Tests/DraftHeadsTests.cs:1-121]`, `[LlamaApp.Common/DraftHeads.cs:1-117]()`

---

## 4. Path Resolution and File Formats

Windows file system interactions and external share activations require robust case-insensitive path validation and extension filtering.

### GGUF File Validation and "Open With" Flow
`GgufFileTests` validates path helpers used during shell file activations and drag-and-drop model imports (`[LlamaApp.LlamaCpp.Tests/GgufFileTests.cs:7-58]()`).
* **Case-Insensitive Verification:** `GgufFile.IsGguf` ensures uppercase or mixed-case extensions (e.g., `.GGUF`, `.Gguf`) are successfully recognized regardless of Windows file system casing quirks (`[LlamaApp.LlamaCpp.Tests/GgufFileTests.cs:14-24]()`).
* **Multi-File Selection:** `GgufFile.FirstGgufPath` extracts the primary `.gguf` file path from batch activations while ignoring non-model attachments (`[LlamaApp.LlamaCpp.Tests/GgufFileTests.cs:39-57]()`).
* **Image Share Recognition:** `SharedImage` helpers validate attachment extensions (`.jpg`, `.jpeg`, `.png`) and map MIME types for the WebUI composer (`[LlamaApp.Common/SharedImage.cs:9-32]()`).

Sources: `[LlamaApp.LlamaCpp.Tests/GgufFileTests.cs:1-58]`, `[LlamaApp.Common/SharedImage.cs:1-33]()`

---

## 5. Managed Installation Cleanup and Artifact Scavenging

The settings action "Remove Llama Files" targets directories that may overlap with shared system paths (such as `WindowsApps` or custom execution alias roots). `ManagedInstallEmptyTests` ensures that cleanup routines are strictly scoped `[LlamaApp.LlamaCpp.Tests/ManagedInstallEmptyTests.cs:7-13]()`.

### Isolation and Safety Boundaries
* **Strict Whitelisting:** `LlamaManager.EmptyManagedInstall` verifies that only recognized files in `LlamaManager.ManagedInstallArtifacts` (such as `llama.exe`, `-probe.exe`, and utility binaries like `unzstd.exe`) are deleted `[LlamaApp.LlamaCpp.Tests/ManagedInstallEmptyTests.cs:28-49]()`.
* **Foreign File Preservation:** Unrelated executables (e.g., `winget.exe`, `python.exe`) or external subdirectories located within the shared installation directory are guaranteed to remain untouched `[LlamaApp.LlamaCpp.Tests/ManagedInstallEmptyTests.cs:34-49]()`.
* **Scratch Directory Management:** `DeleteInstallScratch` verifies recursive removal of temporary download staging folders under `LocalApplicationData` `[LlamaApp.LlamaCpp.Tests/ManagedInstallEmptyTests.cs:76-106]()`.

Title: Managed Artifact Scavenging Data Flow
```mermaid
graph TD
    A["ManagedInstallEmptyTests"] -->|"Invokes"| B["LlamaManager.EmptyManagedInstall"]
    B -->|"Inspects files in"| C["SharedInstallRootDirectory"]
    C -->|"Matches whitelist"| D["LlamaManager.ManagedInstallArtifacts"]
    D -->|"Deletes"| E["llama.exeAndProbes"]
    C -->|"Ignores foreign files"| F["WingetAndPythonBinaries"]

    classDef default stroke:#000,fill:#fff;
```
Sources: `[LlamaApp.LlamaCpp.Tests/ManagedInstallEmptyTests.cs:1-106]()`

---

## 6. Instance Handoff and Protocol Routing

Single-instance activation and protocol activation route external events (such as shell file association opens, browser deep links via `llama://`, and Windows share targets) from secondary application instances to the primary running process.

### Payload Parsing and File Handoff
`InstanceHandoff` manages cross-process coordination via a session-scoped named auto-reset event (`Local\Llama.OpenWith`) and a pending request file (`.open-with`) `[LlamaApp.Common/InstanceHandoff.cs:66-74]()`. 
* **Kind Markers:** Payloads specify their intent via prefix markers (`model`, `text`, `image`, `modelid`) followed by the resource path or identifier `[LlamaApp.Common/InstanceHandoff.cs:99-108]()`.
* **Backward Compatibility:** Files lacking explicit markers fall back to bare model paths, ensuring in-flight handoffs from previous builds remain readable `[LlamaApp.Common/InstanceHandoff.cs:59-64]()`.

Sources: `[LlamaApp.Common/InstanceHandoff.cs:1-152]()`

---

# Page: Presentation Logic Tests

# Presentation Logic Tests

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Assets/Fit/fit.svg](Assets/Fit/fit.svg)
- [Assets/Fit/might-fit.svg](Assets/Fit/might-fit.svg)
- [Assets/Fit/no-way.svg](Assets/Fit/no-way.svg)
- [LlamaApp.Tests/HardwareFitPresentationTests.cs](LlamaApp.Tests/HardwareFitPresentationTests.cs)
- [LlamaApp.Tests/HubRowPresentationTests.cs](LlamaApp.Tests/HubRowPresentationTests.cs)
- [LlamaApp.Tests/HubSearchTests.cs](LlamaApp.Tests/HubSearchTests.cs)
- [LlamaApp.Tests/LlamaApp.Tests.csproj](LlamaApp.Tests/LlamaApp.Tests.csproj)
- [LlamaApp.Tests/LogSanitizationTests.cs](LlamaApp.Tests/LogSanitizationTests.cs)
- [LlamaApp.Tests/QuantizationPresentationTests.cs](LlamaApp.Tests/QuantizationPresentationTests.cs)
- [LlamaApp.Tests/RuntimeUpdateMessagesTests.cs](LlamaApp.Tests/RuntimeUpdateMessagesTests.cs)

</details>



This page documents the test architecture and validation suites contained within the `LlamaApp.Tests` project. The primary purpose of these tests is to verify presentation helpers, state machines, progress formatters, search result parsing, log sanitization, quantization formatting, hardware fit presentation, and settings serialization logic without requiring a fully initialized WinUI 3 runtime or graphical environment. By isolating pure managed logic from XAML visual components, the presentation layer remains fully unit-testable and verifiable in CI pipelines.

---

## 1. Test Project Configuration and Isolation Strategy

The `LlamaApp.Tests` project targets the Windows-specific .NET 10 TFM (`net10.0-windows10.0.19041.0`) to reference the WinUI 3 application assembly (`LlamaApp.csproj`). Because the test host runs unpackaged, standard Windows App SDK auto-initializers are explicitly disabled via project properties.

```xml
<ProjectReference Include="..\LlamaApp.csproj"
                  SetPlatform="Platform=$(Platform)"
                  AdditionalProperties="WindowsAppSdkBootstrapInitialize=false;WindowsAppSdkDeploymentManagerInitialize=false;WindowsAppSdkUndockedRegFreeWinRTInitialize=false;WindowsAppSdkCompatibilityInitialize=false" />
```
*Sources: `LlamaApp.Tests/LlamaApp.Tests.csproj` (43-45)*

Platform coercion guarantees that x64 test runs load x64 application binaries, while native ARM64 test hosts load ARM64 binaries under matching platform configurations.

Sources: `LlamaApp.Tests/LlamaApp.Tests.csproj` (1-49)

---

## 2. Hardware Fit Presentation and Status Mapping

Hardware fit tests validate the mapping between internal `HardwareFitLevel` verdicts and user-facing presentation tokens (spoken names and distinct chromatic values derived from SVG badge assets).

```mermaid
graph TD
    Level["HardwareFitLevel Verdict"] --> FitCheck["HardwareFitPresentation.Label"]
    Level --> ColorCheck["HardwareFitPresentation.ColorFor"]
    FitCheck --> SpokenNames["Fits / Might fit / Won't fit"]
    ColorCheck --> RGB["RGB Channels Evaluation"]
    RGB --> GreenChannel["FitColor G > R & G > B"]
    RGB --> YellowChannel["MightColor R > G > B"]
    RGB --> RedChannel["NoWayColor R > G & R > B"]

    subgraph "Code Entity Space"
        Level
        FitCheck
        ColorCheck
        SpokenNames
        RGB
    end
```
*Sources: `LlamaApp.Tests/HardwareFitPresentationTests.cs` (20-62), `Assets/Fit/fit.svg` (1-5), `Assets/Fit/might-fit.svg` (1-6), `Assets/Fit/no-way.svg` (1-5)*

| Fit Level | Spoken Name | Color Channel Characteristics | Asset Reference |
| :--- | :--- | :--- | :--- |
| `HardwareFitLevel.Fit` | `Fits` | Dominant Green channel ($G > R$ and $G > B$) | `[Assets/Fit/fit.svg:1-5]()` |
| `HardwareFitLevel.Might` | `Might fit` | Balanced Yellow/Orange hue ($R > G > B$) | `[Assets/Fit/might-fit.svg:1-6]()` |
| `HardwareFitLevel.NoWay` | `Won't fit` | Dominant Red channel ($R > G$ and $R > B$) | `[Assets/Fit/no-way.svg:1-5]()` |

Sources: `LlamaApp.Tests/HardwareFitPresentationTests.cs` (1-63), `Assets/Fit/fit.svg` (1-5), `Assets/Fit/might-fit.svg` (1-6), `Assets/Fit/no-way.svg` (1-5)

---

## 3. Hub Search and Row Presentation Helpers

The test suite validates Hugging Face Hub search parsing and UI row representation helpers (`HubRowPresentation` and `HubClient.ParseModels`).

```mermaid
graph TD
    JsonInput["Raw /api/models JSON payload"] --> ParseModels["HubClient.ParseModels"]
    ParseModels --> HubResult["List of HubSearchResult items"]
    HubResult --> RowVM["HubModelItemViewModel"]
    RowVM --> FormatCount["HubRowPresentation.FormatCount"]
    RowVM --> FormatAge["HubRowPresentation.FormatAge"]
    RowVM --> MetaTextAssembly["MetaText Property Construction"]

    subgraph "Code Entity Space"
        JsonInput
        ParseModels
        HubResult
        RowVM
        FormatCount
        FormatAge
        MetaTextAssembly
    end
```
*Sources: `LlamaApp.Tests/HubRowPresentationTests.cs` (1-118), `LlamaApp.Tests/HubSearchTests.cs` (1-183)*

### Key Presentation Rules
- **Compact Counters (`FormatCount`):** Uses decimal units ($1\text{K}$, $1\text{M}$, $1\text{B}$) with one fractional digit below $10$ and whole numbers at or above $10$ [LlamaApp.Tests/HubRowPresentationTests.cs:17-34]().
- **Relative Age Bucketing (`FormatAge`):** Converts timestamps into coarse relative buckets ("just now", "5 minutes ago", "1 hour ago", "1 day ago", "2 weeks ago", "3 months ago", etc.) and yields `null` for missing dates to cleanly omit the freshness segment [LlamaApp.Tests/HubRowPresentationTests.cs:40-74]().
- **Search Parsing & Auth:** Validates that search queries correctly apply Bearer authentication tokens when configured, request default limits (`30`), maintain filters (`filter=gguf`, `sort=downloads`, `direction=-1`), and gracefully fall back to zero or empty lists on malformed JSON structures [LlamaApp.Tests/HubSearchTests.cs:36-183]().

Sources: `LlamaApp.Tests/HubRowPresentationTests.cs` (1-118), `LlamaApp.Tests/HubSearchTests.cs` (1-183)

---

## 4. Quantization Name Presentation

The `QuantizationPresentation` tests ensure that raw GGUF quantization tiers (e.g., `Q4_K_M`, `IQ2_XXS`, `F16`) map correctly to user-friendly variant categories ("Compact", "Balanced", "Higher quality") within family details variant pickers, while preserving unlisted or raw labels as fallbacks without throwing exceptions [LlamaApp.Tests/QuantizationPresentationTests.cs:1-58]().

| Quantization Tier | Friendly Category Name | Fallback Behavior |
| :--- | :--- | :--- |
| `Q2_K`, `IQ2_XXS`, `Q3_K_M` | `Compact` | Case-insensitive prefix matching |
| `Q4_0`, `Q4_K_M`, `mxfp4` | `Balanced` | Case-insensitive prefix matching |
| `Q5_K_M`, `Q8_0`, `F16` | `Higher quality` | Case-insensitive prefix matching |
| Unknown / Blank / Custom | Raw string / Round-trip | Never throws on `null` or whitespace [LlamaApp.Tests/QuantizationPresentationTests.cs:34-51]() |

Sources: `LlamaApp.Tests/QuantizationPresentationTests.cs` (1-58)

---

## 5. Log Line Sanitization and Security

To prevent CWE-117 log injection vulnerabilities where remote-controlled data (such as SSE error payloads or HTTP bodies containing carriage returns and line feeds) could forge fresh log records, `LogSanitizationTests` validates the log line sanitizer in `Log.FormatLine` [LlamaApp.Tests/LogSanitizationTests.cs:7-15]().

```mermaid
graph TD
    RawMessage["Hostile Input with CR/LF"] --> FormatLine["Log.FormatLine"]
    FormatLine --> Sanitize["Replace hostile newlines with \\r\\n escapes"]
    FormatLine --> Preserve["Preserve structural stack trace newlines"]
    Sanitize --> Output["Sanitized Single-Record Output"]

    subgraph "Code Entity Space"
        RawMessage
        FormatLine
        Sanitize
        Preserve
        Output
    end
```
*Sources: `LlamaApp.Tests/LogSanitizationTests.cs` (16-107)*

### Key Sanitization Contracts
- **Record Boundary Protection:** Lines following the initial record timestamp prefix are checked to ensure they never begin with a fresh log-timestamp prefix pattern (`^\d{4}-\d{2}-\d{2} \d{2}:\d{2}:\d{2}\.\d{3} \[(TRACE|DEBUG|INFO|WARN|ERROR)\]`) [LlamaApp.Tests/LogSanitizationTests.cs:19-39]().
- **Exception & Stack Trace Handling:** Exception messages embed visible escape sequences (`\r\n`, `\n`) while legitimate structured exception stack traces preserve their standard line breaks for readability [LlamaApp.Tests/LogSanitizationTests.cs:61-95]().

Sources: `LlamaApp.Tests/LogSanitizationTests.cs` (1-107)

---

## 6. Runtime Update Status Messages

`RuntimeUpdateMessagesTests` verifies that every outcome returned by `RuntimeUpdateScheduler` maps to a non-empty, actionable status line for settings cards, while manual or not-due checks correctly map to silence [LlamaApp.Tests/RuntimeUpdateMessagesTests.cs:7-42]().

Sources: `LlamaApp.Tests/RuntimeUpdateMessagesTests.cs` (1-42)

---

# Page: Glossary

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
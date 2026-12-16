# Page: ReArk Overview

# ReArk Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [README.zh-CN.md](README.zh-CN.md)
- [assets/screenshots/01-overview.png](assets/screenshots/01-overview.png)
- [assets/screenshots/02-disassembly.png](assets/screenshots/02-disassembly.png)
- [assets/screenshots/03-abc-hex-view.png](assets/screenshots/03-abc-hex-view.png)
- [assets/screenshots/04-strings.png](assets/screenshots/04-strings.png)
- [assets/screenshots/05-ReArk-agent.png](assets/screenshots/05-ReArk-agent.png)
- [assets/screenshots/06-ReArk-agent-analysis.png](assets/screenshots/06-ReArk-agent-analysis.png)
- [assets/screenshots/07-device-runtime.png](assets/screenshots/07-device-runtime.png)
- [assets/screenshots/08-abc-evidance.png](assets/screenshots/08-abc-evidance.png)
- [assets/screenshots/abc-hex.png](assets/screenshots/abc-hex.png)
- [assets/screenshots/abc-strings.png](assets/screenshots/abc-strings.png)
- [assets/screenshots/agent-analysis.png](assets/screenshots/agent-analysis.png)
- [assets/screenshots/android-decompilation.png](assets/screenshots/android-decompilation.png)
- [assets/screenshots/android-mirroring.png](assets/screenshots/android-mirroring.png)
- [assets/screenshots/harmony-decompilation.png](assets/screenshots/harmony-decompilation.png)

</details>



ReArk is a professional technical suite designed for the reverse engineering, analysis, and interactive modification of **HarmonyOS NEXT** and **Android** applications [README.md:1-7](). It provides a comprehensive desktop environment for security researchers, developers, and analysts to inspect package structures, review Ark Bytecode (`.abc`) or Android DEX/Java disassembly, modify metadata, re-sign packages, and interact with connected physical or virtual devices [README.md:5-52]().

The suite bridges the gap between static code analysis and dynamic device execution by integrating a high-performance decompiler, an evidence and cross-reference extraction system, an AI-powered agent (`ReArk Agent`) [README.md:36-43](), and a device runtime manager [README.md:44-50]().

### Key Capabilities

*   **Static Analysis:** Full support for opening HarmonyOS (`.hap`, `.app`, `.abc`) and Android (`.apk`, `.aab`) packages [README.md:5](). Decompiles Ark Bytecode, extracts strings, literals, cross-references, and call argument flows [README.md:23-28]().
*   **AI-Assisted Analysis:** The **ReArk Agent** leverages Large Language Models (LLMs) to answer contextual questions, perform tool-driven code lookups, execute local Python analysis scripts, and process attached reference documents [README.md:36-43]().
*   **Device Runtime:** Real-time hardware integration via HDC (HarmonyOS) and ADB (Android). Supports package installation, UI automation, screen mirroring, input simulation, and live `hilog` monitoring [README.md:44-50]().
*   **Package Rewriting & Signing:** Automated pipeline to unpack bundles, patch ABC strings or metadata identity, re-sign binaries using `hap-sign-tool`, and redeploy modified applications [README.md:30-35]().

Sources: [README.md:1-53]()

---

### System Architecture

ReArk is architected around a robust C++ backend powered by Qt6 and an expressive QML presentation layer [src/CMakeLists.txt:1-102](). The core structure follows a controller-driven pattern managed by initialization lifecycles and a central dependency graph. 

#### Bridging Natural Language to Code Entities

The diagrams below illustrate how high-level analysis tasks map directly to underlying C++ classes and runtime entities within the ReArk codebase.

**Diagram 1: Analysis Orchestration Flow**
```mermaid
graph TD
    User["UserPromptNaturalLanguage"] --> AgentCtrl["AgentController src/controller/AgentController.h"]
    AgentCtrl --> Router["AgentRequestRouter src/controller/AgentRequestRouter.h"]
    
    subgraph "Static Analysis Subsystem"
        Router --> |"read_abc_literal"| HyleDec["HyleDecompiler src/core/HyleDecompiler.h"]
        Router --> |"find_abc_xrefs"| DecCtrl["DecompilerController src/controller/DecompilerController.h"]
    end
    
    subgraph "Presentation Models"
        HyleDec --> SourceTree["SourceTreeModel src/model/SourceTreeModel.h"]
        DecCtrl --> OpenTabs["OpenFileTabsModel src/model/OpenFileTabsModel.h"]
    end
```
Sources: [src/CMakeLists.txt:39-91](), [src/controller/AgentController.cpp:154-171]()

**Diagram 2: Device Interaction & Package Rewriting Lifecycle**
```mermaid
graph LR
    subgraph "Rewriting and Signing"
        Rewriter["HarmonyPackageRewriter src/device/HarmonyPackageRewriter.h"]
        Signer["HarmonyHapSigner src/signing/HarmonyHapSigner.h"]
    end

    subgraph "Device Communication & Automation"
        DevCtrl["DeviceRuntimeController src/controller/DeviceRuntimeController.h"]
        HdcBack["HdcDeviceBackend src/device/HdcDeviceBackend.h"]
        UiBack["UiAutomationBackend src/device/UiAutomationBackend.h"]
    end

    Rewriter --> |"rewriteAbcString"| Signer
    Signer --> |"signCommand"| DevCtrl
    DevCtrl --> |"installRequest"| HdcBack
    HdcBack --> |"shell uinput"| UiBack
```
Sources: [src/CMakeLists.txt:11-23](), [src/controller/AgentController.cpp:181-207]()

---

### Major Subsystems

| Subsystem | Primary Role | Key Classes & Files |
| :--- | :--- | :--- |
| **Static Engine** | Package parsing, disassembly, and Ark Bytecode decompilation. | `HyleDecompiler`, `DecompilerController`, `AbcEvidenceWorkspace` [src/core/HyleDecompiler.h]() |
| **ReArk Agent** | LLM orchestration, RAG knowledge retrieval, and tool execution. | `AgentController`, `AgentRequestRouter`, `AgentMessageModel` [src/controller/AgentController.h]() |
| **Device Runtime** | HDC/ADB device communication, screen mirroring, and UI inspection. | `HdcDeviceBackend`, `UiAutomationBackend`, `DeviceRuntimeController` [src/device/HdcDeviceBackend.h]() |
| **Signing & Rewriting** | Identity patching, ABC string modification, and HAP re-signing. | `HarmonyPackageRewriter`, `HarmonyHapSigner`, `SigningController` [src/signing/HarmonyHapSigner.h]() |
| **Presentation Layer** | Syntax highlighting, code editor UI, Markdown rendering, and hex view. | `CodeEditorItem`, `MarkdownRenderer`, `HexViewerItem` [src/presentation/MarkdownRenderer.h]() |

Sources: [src/CMakeLists.txt:4-102](), [README.md:15-53]()

---

### Detailed Documentation Sections

For in-depth technical specifications, explore the child pages of ReArk:

*   **[Getting Started](#1.1)** — Build instructions, CMake configuration, dependency management (Qt6, tree-sitter, etc.), and opening your first package.
*   **[Application Architecture](#1.2)** — MVC design, `AppInitializer` lifecycle, controller dependency wiring, and QML property integration.
*   **Static Analysis Engine** — Deep dive into `HyleDecompiler`, SessionContext lifecycle, and the ABC evidence system (Cross-references, Strings, Literals).
*   **AI Agent (Smart Analysis)** — Tool registration, Python session execution, RAG knowledge base integration, and LLM configuration.
*   **Device Runtime** — HDC/ADB protocol implementation, command execution pipelines, and UI automation coordinate matching.
*   **HAP Signing and Package Rewriting** — `hap-sign-tool` integration, bundle identity modification, and secure output paths.
*   **User Interface** — QML workspace layout, file tree models, code views, and navigation dialogs.
*   **Presentation Layer** — Markdown streaming renderers, syntax highlighters, and custom text/hex editors.
*   **Testing and Quality Assurance** — Unit test suites, integration mocks, and sample fixture packages.
*   **CTF Analysis Workflow** — End-to-end case study (SHCTF) covering static evidence recovery, formula analysis, and binary patching.
*   **Glossary** — Domain-specific terms and codebase abbreviations.

Sources: [README.md:5-13](), [src/CMakeLists.txt:38-42]()

---

# Page: Getting Started

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CMakeLists.txt](CMakeLists.txt)
- [VERSION](VERSION)
- [plugin/harmony-tools/lib/app_packing_tool.jar](plugin/harmony-tools/lib/app_packing_tool.jar)
- [plugin/harmony-tools/lib/hap-sign-tool.jar](plugin/harmony-tools/lib/hap-sign-tool.jar)
- [plugin/hdc/hdc.exe](plugin/hdc/hdc.exe)
- [plugin/hdc/libusb_shared.dll](plugin/hdc/libusb_shared.dll)
- [resources/icons/eye-off.svg](resources/icons/eye-off.svg)
- [resources/icons/eye.svg](resources/icons/eye.svg)
- [samples/shctf.app](samples/shctf.app)
- [src/CMakeLists.txt](src/CMakeLists.txt)
- [src/controller/AgentController.cpp](src/controller/AgentController.cpp)
- [src/controller/PythonRuntimeResolver.cpp](src/controller/PythonRuntimeResolver.cpp)
- [third_party/tree-sitter-grammars/javascript/LICENSE](third_party/tree-sitter-grammars/javascript/LICENSE)

</details>



## Purpose and Scope

This page provides technical instructions for building, installing, and launching **ReArk**, a reverse-engineering and analysis suite designed for HarmonyOS NEXT (and Android) packages. It covers CMake build configurations, mandatory and optional dependencies (`Qt6`, `hyle`, `wuwe`, `cmark-gfm`, `tree-sitter`), platform considerations (such as Windows ICU DLLs and bundled tool executables), third-party tree-sitter grammars, and the mechanics of opening and analyzing your first `.hap`, `.app`, or `.abc` file.

---

## Build and Environment Setup

ReArk is a C++20 desktop application built on top of **CMake** and the **Qt6** framework [CMakeLists.txt:1-17](). It integrates specialized parsing libraries, terminal/device automation backends, and AI agent runtimes.

### Core Dependencies

The build system requires several external packages and libraries to be available in the CMake prefix path:

*   **Qt6 (6.5+)**: Required modules include `Core`, `Gui`, `Quick`, `Qml`, `QuickControls2`, `Concurrent`, `Multimedia`, `Network`, and `LinguistTools` [CMakeLists.txt:17-17]().
*   **hyle**: The core static analysis library responsible for parsing HarmonyOS package structures, ability packages (`.hap`), application bundles (`.app`), and Ark bytecode (`.abc`) [CMakeLists.txt:38-38](), [src/CMakeLists.txt:28-31]().
*   **wuwe**: The underlying AI agent execution and reasoning engine, optional but required for smart analysis features (`REARK_ENABLE_WUWE_EXECUTION`) [CMakeLists.txt:40-54]().
*   **cmark-gfm**: GitHub Flavored Markdown renderer used by the Smart Analysis chat interface and documentation viewer [CMakeLists.txt:56-64]().
*   **tree-sitter**: Used for advanced syntax highlighting and AST analysis in code viewer components [CMakeLists.txt:66-71]().

### Build Configuration (CMake)

ReArk utilizes `vcpkg` for dependency resolution on Windows platforms, automatically detecting prefix paths from environment variables or default installation directories [CMakeLists.txt:23-32]().

| CMake Variable | Description | Default / Example Value |
| :--- | :--- | :--- |
| `VCPKG_INSTALLED_PREFIX` | Prefix path for vcpkg installed ports | `D:/tools/vcpkg/installed/x64-windows` [CMakeLists.txt:23-23]() |
| `HYLE_INSTALL_PREFIX` | Path to the installed `hyle` analysis library | `D:/MilesLi/hyle/install/hyle` [CMakeLists.txt:34-34]() |
| `WUWE_INSTALL_PREFIX` | Path to the installed `wuwe` agent framework | `D:/MilesLi/Wuwe/install` [CMakeLists.txt:40-44]() |
| `REARK_ENABLE_WUWE_EXECUTION` | Toggle for Wuwe agent execution backend | `ON` [CMakeLists.txt:45-45]() |

Sources: [CMakeLists.txt:1-93](), [src/CMakeLists.txt:1-35]()

### Bundled Plugins and Third-Party Grammars

In addition to compiled C++ libraries, ReArk bundles specialized tooling binaries and grammar definitions within its repository tree:
*   **Harmony Tools (`plugin/harmony-tools/lib/`)**: Includes `hap-sign-tool.jar` and `app_packing_tool.jar` for package signing, packing, and re-signing workflows [plugin/harmony-tools/lib/hap-sign-tool.jar:1-1](), [plugin/harmony-tools/lib/app_packing_tool.jar:1-1]().
*   **HDC Daemon (`plugin/hdc/`)**: Bundles `hdc.exe` and `libusb_shared.dll` for communicating with HarmonyOS physical devices and emulators [plugin/hdc/hdc.exe:1-1](), [plugin/hdc/libusb_shared.dll:1-1]().
*   **Tree-Sitter Grammars (`third_party/tree-sitter-grammars/`)**: Contains grammar definitions for languages like JavaScript, TypeScript, and ArkTS to support precise syntax tokenization.

Sources: [plugin/hdc/hdc.exe:1-1](), [plugin/harmony-tools/lib/hap-sign-tool.jar:1-1](), [third_party/tree-sitter-grammars/javascript/LICENSE:1-1]()

---

## Application Lifecycle and Launch

The application entry point is managed by `main.cpp`, which hands off control to the `AppInitializer` subsystem to construct controllers, register QML context properties, and load the main application window [src/CMakeLists.txt:37-40]().

### Initialization Flow

1.  **Metadata Setup**: Establishes application identity using version details retrieved from the `VERSION` file [CMakeLists.txt:3-4](), [src/core/AppInitializer.cpp:46-53]().
2.  **Controller Registration**: Instantiates core singletons and controllers (e.g., `DecompilerController`, `AgentController`, `DeviceRuntimeController`) and registers them as QML context properties [src/core/AppInitializer.cpp:59-95]().
3.  **Image and Resource Providers**: Registers `ResourcePreviewProvider` under the `rearkResources` scheme to enable QML views to render extracted application icons and media assets [src/core/AppInitializer.cpp:57-58]().

### Launch Sequence (Natural Language to Code Entity)

The diagram below maps user-facing launch actions to the underlying C++ initialization classes and methods.

**Application Boot Sequence**
```mermaid
sequenceDiagram
    participant OS as "Operating System"
    participant M as "main.cpp"
    participant AI as "AppInitializer"
    participant QC as "QQmlContext"
    participant DC as "DecompilerController"

    OS->>M: "Execute ReArk [initialFileUrl]"
    M->>AI: "initializeAll()"
    AI->>AI: "initializeApplication()"
    Note right of AI: "Configures Material Style & Version"
    AI->>AI: "initializeContext()"
    create participant DC
    AI->>DC: "new DecompilerController()"
    AI->>QC: "setContextProperty('decompilerController', ...)"
    AI->>QC: "setContextProperty('initialFileUrl', ...)"
    M->>AI: "Load main.qml via QQmlApplicationEngine"
```

Sources: [src/core/AppInitializer.cpp:25-95](), [src/core/AppInitializer.h:23-52]()

---

## Opening Your First Package

ReArk accepts command-line arguments or UI file dialog selections to open `.hap`, `.app`, and `.abc` files.

### File Ingestion Pipeline

When a file path or URL is provided, `DecompilerController` interfaces with `HyleDecompiler` to parse headers, extract metadata, populate the source file tree, and extract resource previews.

**Package Ingestion Data Flow**
```mermaid
graph LR
    subgraph "Natural Language Space"
        UserAction["User opens .hap or .app file"]
    end

    subgraph "Code Entity Space"
        DC["DecompilerController"]
        HD["HyleDecompiler"]
        RPP["ResourcePreviewProvider"]
        ST["SourceTreeModel"]
        
        DC -- "openFile(path)" --> HD
        HD -- "extractIcons" --> RPP
        HD -- "buildTree" --> ST
    end

    UserAction --> DC
```

Sources: [src/core/AppInitializer.cpp:85-86](), [src/controller/DecompilerController.cpp:1-50](), [src/core/HyleDecompiler.cpp:1-60]()

### Platform Notes and Windows ICU / HDC Integration

On Windows deployments, ReArk expects correct placement of runtime DLLs and helper binaries. The application packaging script ensures that `hdc.exe`, Java runtimes for signing tools, and ICU Unicode libraries are located in the execution directory structure.

Sources: [plugin/hdc/hdc.exe:1-1](), [plugin/hdc/libusb_shared.dll:1-1]()

---

## Python Runtime Resolution

For advanced AI script execution and python-based analysis tasks, ReArk probes the host system for a valid Python interpreter using `PythonRuntimeResolver` [src/controller/PythonRuntimeResolver.cpp:25-165](). The resolver checks candidate locations in the following sequence:

1.  **Configured Path**: User-specified path stored in application settings [src/controller/PythonRuntimeResolver.cpp:123-130]().
2.  **Bundled Python**: `python/python.exe` or `runtime/python/python.exe` relative to the application directory [src/controller/PythonRuntimeResolver.cpp:54-62]().
3.  **Environment Variable**: The `REARK_PYTHON_PATH` environment variable [src/controller/PythonRuntimeResolver.cpp:140-147]().
4.  **Installed / System Paths**: Standard user directories (`LOCALAPPDATA/Programs/Python`) and system `PATH` executables [src/controller/PythonRuntimeResolver.cpp:64-118]().

Sources: [src/controller/PythonRuntimeResolver.cpp:21-166]()

---

## Verifying the Installation and Tests

Developers can verify the build and environment integrity by executing the test suite. For example, `AgentPromptContractTest` validates static analysis contracts and AI tool invocation pipelines [src/tests/AgentPromptContractTest.cpp:29-135]().

Sources: [src/tests/AgentPromptContractTest.cpp:1-135]()

---

# Page: Application Architecture

# Application Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/core/AppInitializer.cpp](src/core/AppInitializer.cpp)
- [src/core/AppInitializer.h](src/core/AppInitializer.h)
- [src/core/ApplicationController.cpp](src/core/ApplicationController.cpp)
- [src/core/ApplicationController.h](src/core/ApplicationController.h)
- [src/core/PerformanceTrace.cpp](src/core/PerformanceTrace.cpp)
- [src/core/PerformanceTrace.h](src/core/PerformanceTrace.h)
- [src/core/WindowChrome.cpp](src/core/WindowChrome.cpp)
- [src/core/WindowChrome.h](src/core/WindowChrome.h)

</details>



This page details the Model-View-Controller (MVC) architecture of ReArk, explaining how `AppInitializer` wires C++ controllers to the Qt Quick/QML engine, the structure of the controller dependency graph, the QML context property system, cross-cutting helper utilities (`ApplicationController`, `WindowChrome`, `PerformanceTrace`), and the runtime data flow.

## System Entry Point and AppInitializer Lifecycle

The application entry point initializes the `QGuiApplication` and `QQmlApplicationEngine`. Setup and wiring logic are encapsulated within `AppInitializer` to decouple bootstrapping routines from main execution [src/core/AppInitializer.cpp:25-30]().

The `AppInitializer::initializeAll()` function executes three sequential phases [src/core/AppInitializer.cpp:32-37]():
1. **`initializeApplication`**: Configures application-wide metadata, setting the application name to `"ReArk"`, organization name, application version via `REARK_VERSION`, window icon resource (`:/images/app_icon.ico`), and the Material quick style [src/core/AppInitializer.cpp:46-53](). It also provides `autoDisableDebugOutput()` to optionally disable QML logging rules in non-debug builds [src/core/AppInitializer.cpp:39-44]().
2. **`initializeContext`**: Instantiates all major backend controllers and injects them into the QML engine root context as context properties [src/core/AppInitializer.cpp:55-95]().
3. **`initializeQmlModules`**: Adds resource import paths (`qrc:/`) to the `QQmlApplicationEngine` [src/core/AppInitializer.cpp:97-100]().

```mermaid
graph TD
    subgraph "Natural Language Space: AppInitializer Lifecycle"
        A["main.cpp Entry"] --> B["AppInitializer::initializeAll"]
        B --> C["initializeApplication()"]
        B --> D["initializeContext()"]
        B --> E["initializeQmlModules()"]
        C --> C1["QGuiApplication::setApplicationName"]
        C --> C2["QQuickStyle::setStyle(Material)"]
        D --> D1["Instantiate Controllers"]
        D --> D2["QQmlContext::setContextProperty"]
        E --> E1["engine_.addImportPath(qrc:/)"]
    end
```
Sources: [src/core/AppInitializer.cpp:25-100](), [src/core/AppInitializer.h:23-52]()

## Controller Dependency Graph

ReArk employs a hierarchical controller structure managed during initialization. Certain controllers accept dependencies via constructor injection (e.g., `AgentController` depends on `DecompilerController` and `AgentKnowledgeController`), while others communicate through Qt signals and slots (e.g., `SettingsController::agentKnowledgeSettingsChanged` triggers `AgentKnowledgeController::clearSessionReferences`) [src/core/AppInitializer.cpp:63-77]().

```mermaid
graph TD
    subgraph "Code Entity Space: Controller Dependency Graph"
        AIZ["AppInitializer::initializeContext"] --> AC["AgentController"]
        AIZ --> AKC["AgentKnowledgeController"]
        AIZ --> DC["DecompilerController"]
        AIZ --> SC["SettingsController"]
        
        DC -->|constructorArg| AC
        AKC -->|constructorArg| AC
        
        SC -.->|signal: agentKnowledgeSettingsChanged| AKC
    end
```
Sources: [src/core/AppInitializer.cpp:55-77]()

## QML Context Property System

The bridge between the C++ backend and the QML UI layer is implemented via `QQmlContext::setContextProperty`. This allows QML components to access C++ controllers and utility providers directly by identifier.

| QML Context Property Name | C++ Implementation Class | Primary Responsibilities |
| :--- | :--- | :--- |
| `decompilerController` | `DecompilerController` | Orchestrates package parsing, tree models, and ABC evidence [src/core/AppInitializer.cpp:60](), [src/core/AppInitializer.cpp:86]() |
| `rearkAgentController` | `AgentController` | Manages LLM tool execution and AI session workflows [src/core/AppInitializer.cpp:63](), [src/core/AppInitializer.cpp:88]() |
| `rearkAgentKnowledgeController` | `AgentKnowledgeController` | Manages RAG reference documents and knowledge base state [src/core/AppInitializer.cpp:62](), [src/core/AppInitializer.cpp:89]() |
| `deviceRuntimeController` | `DeviceRuntimeController` | Coordinates HDC commands, device connection, and UI automation [src/core/AppInitializer.cpp:61](), [src/core/AppInitializer.cpp:87]() |
| `rearkSigningController` | `SigningController` | Manages keystores, profiles, and signing requests [src/core/AppInitializer.cpp:68](), [src/core/AppInitializer.cpp:91]() |
| `rearkSettingsController` | `SettingsController` | Manages persistent settings and configuration stores [src/core/AppInitializer.cpp:69](), [src/core/AppInitializer.cpp:92]() |
| `applicationController` | `ApplicationController` | Handles window duplication and clipboard operations [src/core/ApplicationController.h:6-15](), [src/core/AppInitializer.cpp:81]() |
| `windowChrome` | `WindowChrome` | Provides native window maximization state and Win32 system menus [src/core/WindowChrome.h:9-17](), [src/core/AppInitializer.cpp:94]() |
| `markdownRenderer` | `MarkdownRenderer` | Renders Markdown streams for the chat interface [src/core/AppInitializer.cpp:66](), [src/core/AppInitializer.cpp:83]() |

```mermaid
graph LR
    subgraph "Natural Language Space: QML Context Mapping"
    direction LR
        QML["QML Runtime Environment"] -->|"Property Lookup"| Prop["Context Property Name"]
        Prop -->|"Resolves To"| CPP["C++ Controller Instance"]
    end
```
Sources: [src/core/AppInitializer.cpp:55-95](), [src/core/AppInitializer.h:23-52]()

## Helper Utilities: ApplicationController, WindowChrome, and PerformanceTrace

ReArk provides lightweight helper classes to support system integration, window management, and telemetry.

### ApplicationController
`ApplicationController` exposes helper operations to the QML frontend, such as spawning new application instances via `openNewWindow()`, copying text to the system clipboard via `copyTextToClipboard()`, and loading the embedded software license via `licenseText()` [src/core/ApplicationController.h:12-14](), [src/core/ApplicationController.cpp:15-37]().

### WindowChrome
`WindowChrome` manages custom window chrome behaviors, platform-specific window maximization checks (`isMaximized`), and native system menu invocation (`showSystemMenu`) on Windows platforms using Win32 API interoperability (`IsZoomed`, `GetSystemMenu`, `TrackPopupMenu`) [src/core/WindowChrome.h:15-16](), [src/core/WindowChrome.cpp:17-71]().

### PerformanceTrace
`PerformanceTrace` provides RAII-based scope execution timing. When the `REARK_PERF` environment variable is active, it starts a `QElapsedTimer` upon construction and logs the measured elapsed time using `qCInfo(rearkPerfLog)` upon destruction [src/core/PerformanceTrace.cpp:11-25](), [src/core/PerformanceTrace.h:10-20]().

Sources: [src/core/ApplicationController.h:6-15](), [src/core/ApplicationController.cpp:15-37](), [src/core/WindowChrome.h:9-17](), [src/core/WindowChrome.cpp:17-71](), [src/core/PerformanceTrace.h:10-20](), [src/core/PerformanceTrace.cpp:11-25]()

## MVC Data Flow

Data flows asynchronously through ReArk from QML views to core C++ engines and back via signals and models.

```mermaid
graph TD
    subgraph "Code Entity Space: MVC Data Flow"
        View["QML View / StartPage.qml"] -->|Invoke Q_INVOKABLE| Controller["DecompilerController::decompileFile"]
        Controller -->|Async Parse Thread| Engine["HyleDecompiler Core Engine"]
        Engine -->|Signals Completion| Controller
        Controller -->|Emit Property Changes| Models["SourceTreeModel / OpenFileTabsModel"]
        Models -->|UI Binding Update| View
    end
```
Sources: [src/core/AppInitializer.cpp:55-95](), [src/core/ApplicationController.cpp:10-37]()

---

# Page: Static Analysis Engine

# Static Analysis Engine

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/controller/DecompilerController.cpp](src/controller/DecompilerController.cpp)
- [src/controller/DecompilerController.h](src/controller/DecompilerController.h)
- [src/core/HyleDecompiler.cpp](src/core/HyleDecompiler.cpp)
- [src/core/HyleDecompiler.h](src/core/HyleDecompiler.h)
- [src/ui/qml/main.qml](src/ui/qml/main.qml)

</details>



The **Static Analysis Engine** is the core subsystem of ReArk responsible for parsing, decompiling, and extracting intelligence from HarmonyOS application packages (`.hap`, `.app`) and Ark Bytecode (`.abc`) files. It provides the foundation for both the interactive UI workspace and the automated AI agent analysis.

The engine is built around three primary components:
1.  **HyleDecompiler**: The low-level interface to the `hyle` library for heavy-duty parsing and extraction [src/core/HyleDecompiler.h:20-53]().
2.  **ABC Evidence System**: A specialized pipeline for recovering strings, cross-references, and literal arrays from bytecode [src/core/HyleDecompiler.h:152-228]().
3.  **DecompilerController**: The central orchestrator that manages the lifecycle of analysis sessions and bridges the backend to the QML presentation layer [src/controller/DecompilerController.h:22-85]().

### Analysis Pipeline Overview

The static analysis flow begins when a user opens a file via `DecompilerController::decompileFile`. The engine determines the package type, initializes a session, and builds a hierarchical view of the application's structure.

```mermaid
graph TD
    subgraph "Natural Language Space (User/UI)"
        UI["main.qml / MainWorkspace.qml"]
        UI -- "decompileFile(filePath)" --> DC["DecompilerController"]
        UI -- "requestAbcXrefs(query, kind)" --> DC
    end

    subgraph "Code Entity Space (Static Engine)"
        DC -- "openFile()" --> HD["HyleDecompiler::openFile()"]
        DC -- "findAbcXrefs()" --> HD["HyleDecompiler::findAbcXrefs()"]
        HD -- "SessionContext" --> HyleLib["hyle library (Native)"]
        
        DC -- "populates" --> STM["SourceTreeModel"]
        DC -- "populates" --> TBM["OpenFileTabsModel"]
    end

    subgraph "Evidence Space"
        HD -- "Literal Arrays" --> ABC_E["readAbcLiteralEvidence()"]
        HD -- "Strings/Xrefs" --> ABC_E["searchAbcStrings() / findAbcXrefEvidence()"]
    end

    DC -- "AgentSnapshot" --> AI["rearkAgentController"]
```
Sources: [src/ui/qml/main.qml:8-50](), [src/controller/DecompilerController.h:22-85](), [src/core/HyleDecompiler.h:125-228]()

---

### Core Components

#### HyleDecompiler: Package Parsing and Decompilation
The `HyleDecompiler` acts as a C++ wrapper for the `hyle` library. It handles the extraction of source code from `.abc` files, processes application resources (such as icons and JSON configurations), and manages the `SessionContext` which tracks temporary files and thread-safe execution states [src/core/HyleDecompiler.h:30-43]().

*   **Package Parsing**: Supports recursive parsing of `.app` bundles into individual `.hap` modules via `openFile`.
*   **Disassembly**: Provides raw Ark Bytecode disassembly for `.abc` files through `disassembleSourceFileText`.
*   **Resource Handling**: Extracts and composites layered icons for HarmonyOS NEXT applications.

For details, see [HyleDecompiler: Package Parsing and Decompilation](#2.1).

Sources: [src/core/HyleDecompiler.h:20-53](), [src/core/HyleDecompiler.cpp:87-111]()

#### ABC Evidence: Cross-References, Strings, and Literals
Beyond simple decompilation, the engine includes an "Evidence" system designed for deep forensics. This system searches the Ark Bytecode for hidden constants, literal arrays, and function call patterns that are often crucial for understanding obfuscated logic or CTF challenges [src/core/HyleDecompiler.h:152-228]().

*   **Xref Tracking**: Finding where specific methods or strings are used via `findAbcXrefs` and `findAbcXrefEvidence` [src/core/HyleDecompiler.h:203-219]().
*   **Literal Analysis**: Recovering static data structures and arrays via `readAbcLiteralEvidence` [src/core/HyleDecompiler.h:152-158]().
*   **Flow Analysis**: Mapping argument flows to specific API calls via `findAbcCallArgumentFlowEvidence` [src/core/HyleDecompiler.h:220-228]().

For details, see [ABC Evidence: Cross-References, Strings, and Literals](#2.2).

Sources: [src/core/HyleDecompiler.h:152-228](), [src/controller/DecompilerController.cpp:152-185]()

#### DecompilerController: UI Integration and Background Loading
The `DecompilerController` manages the asynchronous nature of static analysis. It ensures that large packages are loaded in the background without freezing the UI, maintains the `SourceTreeModel` for file navigation, and generates `AgentSnapshot` objects to give the AI Agent context about the current project [src/controller/DecompilerController.h:24-85]().

*   **Background Loading**: Uses a priority queue and `QFutureWatcher` to pre-load source files in batches [src/controller/DecompilerController.cpp:28-31]().
*   **Navigation**: Handles the logic for "Quick Open" and jumping between cross-references in the code via `navigateToAbcXref` [src/controller/DecompilerController.h:124-137]().
*   **State Management**: Tracks which files are open in tabs and which content mode (Text, Hex, or Disassembly) is active.

For details, see [DecompilerController: UI Integration and Background Loading](#2.3).

Sources: [src/controller/DecompilerController.h:55-139](), [src/controller/DecompilerController.cpp:28-31]()

---

### Data Models and UI Bridge

The engine exposes its findings through several specialized models that the QML layer consumes to render the workspace.

| Model Class | Role | Code Reference |
| :--- | :--- | :--- |
| `SourceTreeModel` | Hierarchical view of the HAP/APP file structure. | [src/model/SourceTreeModel.h]() |
| `OpenFileTabsModel` | Manages the list of currently open files and their states. | [src/model/OpenFileTabsModel.h]() |
| `HexDocumentModel` | Provides a memory-efficient way to view large binary files. | [src/model/HexDocumentModel.h]() |

```mermaid
classDiagram
    class DecompilerController {
        +SourceTreeModel* treeModel
        +OpenFileTabsModel* tabsModel
        +HexDocumentModel* hexModel
        +decompileFile(QString filePath)
        +requestAbcXrefs(QString query, QString kind)
        +navigateToNode(int nodeIndex)
    }
    class HyleDecompiler {
        <<namespace>>
        +openFile()
        +decompileSourceFile()
        +findAbcXrefs()
    }
    class SessionContext {
        +thread_pool_executor executor
        +stop_source stopSource
        +std::unique_ptr~QTemporaryDir~ appTempDir
    }
    DecompilerController --> HyleDecompiler : "invokes"
    HyleDecompiler --> SessionContext : "manages"
```
Sources: [src/controller/DecompilerController.h:24-30](), [src/core/HyleDecompiler.h:30-43]()

---

# Page: HyleDecompiler: Package Parsing and Decompilation

# HyleDecompiler: Package Parsing and Decompilation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/core/HyleDecompiler.cpp](src/core/HyleDecompiler.cpp)
- [src/core/HyleDecompiler.h](src/core/HyleDecompiler.h)
- [src/model/DocumentContent.h](src/model/DocumentContent.h)

</details>



The `HyleDecompiler` namespace provides the core static analysis engine for HarmonyOS NEXT packages. It serves as the primary bridge between the ReArk application and the `hyle` library, managing decompilation sessions, resource extraction, and deep inspection of Ark Bytecode (ABC) files.

## Session Lifecycle and Context

All decompilation and analysis operations are managed through a `SessionContext`. This context maintains the thread pool for asynchronous operations, manages temporary directories for extracted artifacts, and holds the active `hyle` sessions for one or more packages.

### SessionContext Structure
The `SessionContext` is shared across the application between `DecompilerController` and `HyleDecompiler` functions.

| Member | Description | Code Entity / Pointer |
| :--- | :--- | :--- |
| `executor` | A thread pool executor for background tasks | `hyle::async::thread_pool_executor` [src/core/HyleDecompiler.h:31-31]() |
| `stopSource` | Controls cancellation of long-running tasks via stop tokens | `std::stop_source` [src/core/HyleDecompiler.h:32-32]() |
| `appTempDir` | Manages temporary files extracted from HAP/APP bundles | `std::unique_ptr<QTemporaryDir>` [src/core/HyleDecompiler.h:33-33]() |
| `abcEvidenceTempDir` | Manages temporary directories for ABC evidence artifacts | `std::unique_ptr<QTemporaryDir>` [src/core/HyleDecompiler.h:34-34]() |
| `packages` | A vector of open package sessions | `std::vector<PackageSession>` [src/core/HyleDecompiler.h:37-37]() |

Sources: [src/core/HyleDecompiler.h:20-53](), [src/core/HyleDecompiler.cpp:1-50]()

## Package Parsing (`openFile`)

The `openFile` function is the entry point for analyzing HarmonyOS artifacts. It supports three primary file types:
1. **HAP (Harmony Ability Package):** Individual module packages.
2. **APP (Harmony Application Package):** Bundles containing multiple HAPs.
3. **ABC (Ark Bytecode):** Raw bytecode files containing compiled ArkTS/TS logic.

### Parsing Workflow
When a file is opened, `HyleDecompiler` performs the following sequence:
1. **Type Identification:** Determines file format (ABC, APP, or HAP) using extension checks [src/core/HyleDecompiler.cpp:87-111]().
2. **Session Initialization:** Instantiates a `hyle::hap::decompiled_package_session` [src/core/HyleDecompiler.h:22-22]().
3. **Resource Indexing:** Parses `resources.index` to map resource identifiers to file paths.
4. **Icon Extraction:** Locates and extracts application icons, handling HarmonyOS layered icon compositions.

### Diagram: Package Opening Workflow
```mermaid
graph TD
    A["User Opens File"] --> B["HyleDecompiler::openFile(filePath, context)"]
    B --> C{"Check File Type"}
    C -- ".abc" --> D["Load Raw ABC Session"]
    C -- ".hap" --> E["Load HAP Session"]
    C -- ".app" --> F["Unpack & Load Multi-HAP Session"]
    
    D & E & F --> G["hyle::hap::decompiled_package_session"]
    G --> H["Parse resources.index & Extract Icons"]
    H --> I["HyleDecompiler::OpenResult"]

    subgraph "Code Entity Space"
        B_CODE["HyleDecompiler::openFile"]
        G_CODE["hyle::hap::decompiled_package_session"]
        I_CODE["HyleDecompiler::OpenResult"]
    end

    B --- B_CODE
    G --- G_CODE
    I --- I_CODE
```
Sources: [src/core/HyleDecompiler.h:45-53](), [src/core/HyleDecompiler.h:125-127](), [src/core/HyleDecompiler.cpp:87-111]()

## Source Decompilation and Disassembly

`HyleDecompiler` provides APIs to transform binary Ark Bytecode back into high-level source text or low-level disassembly.

### Core Functions
* `decompileSourceFile`: Recovers ArkTS/JavaScript source code from the ABC file and returns a `SourceResult` [src/core/HyleDecompiler.h:128-134]().
* `decompileSourceFiles`: Handles batch processing of multiple source requests concurrently via the executor thread pool [src/core/HyleDecompiler.h:135-137]().
* `disassembleSourceFileText`: Produces assembly-like representations of Ark Bytecode instructions with offsets and mnemonic names [src/core/HyleDecompiler.h:145-151]().
* `isSourceFileCached`: Checks if a given source file or hyle ID is already cached in memory [src/core/HyleDecompiler.h:138-144]().

Sources: [src/core/HyleDecompiler.h:55-83](), [src/core/HyleDecompiler.h:128-151]()

## Resource and Metadata Extraction

Beyond code, HarmonyOS packages contain metadata and media resources.

### Resource Types
* **Images:** Extraction of `.png`, `.jpg`, and `.svg` visual assets.
* **JSON Metadata:** Parsing of `module.json` and `pack.info` configuration files.
* **Layered Icons:** Composing multiple graphic layers defined in JSON into a unified icon representation.

### Key Functions
* `readResourceContent`: Retrieves raw binary or text data for a specific resource node [src/core/HyleDecompiler.h:229-233]().
* `readAbcTreeEvidence`: Generates a structured view of the ABC file internal tree hierarchy [src/core/HyleDecompiler.h:196-202]().

Sources: [src/core/HyleDecompiler.h:229-233](), [src/core/HyleDecompiler.h:196-202]()

## ABC Evidence and Signature Inspection

The decompiler provides specialized tools for extracting security evidence, strings, and cross-references.

### String and Literal Searching
* `searchAbcStrings`: Scans bytecode for strings matching patterns and returns structured `AbcStringSearchResult` sets [src/core/HyleDecompiler.h:179-187]().
* `readAbcLiteralEvidence`: Extracts structured data from specific literal array offsets [src/core/HyleDecompiler.h:152-158]().

### Cross-References and Data Flow
* `findAbcXrefs`: Identifies usage locations of strings, methods, or literals within instructions, returning `AbcXrefSearchResult` [src/core/HyleDecompiler.h:212-219]().
* `findAbcCallArgumentFlowEvidence`: Traces data flow into function call arguments [src/core/HyleDecompiler.h:220-228]().

### Diagram: Evidence Extraction Data Flow
```mermaid
graph LR
    subgraph "Query Inputs"
        Offset["Offset / Address"]
        Pattern["Regex / Pattern"]
    end

    subgraph "HyleDecompiler Functions"
        LIT["HyleDecompiler::readAbcLiteralEvidence"]
        STR["HyleDecompiler::searchAbcStrings"]
        XREF["HyleDecompiler::findAbcXrefs"]
        FLOW["HyleDecompiler::findAbcCallArgumentFlowEvidence"]
    end

    subgraph "Structured Results"
        Row["HyleDecompiler::AbcStringRow"]
        XRow["HyleDecompiler::AbcXrefRow"]
        Evid["Markdown Evidence Text"]
    end

    Offset --> LIT
    Pattern --> STR
    Offset --> XREF
    XREF --> FLOW
    
    STR --> Row
    XREF --> XRow
    LIT & FLOW --> Evid
```
Sources: [src/core/HyleDecompiler.h:85-123](), [src/core/HyleDecompiler.h:152-228]()

---

# Page: ABC Evidence: Cross-References, Strings, and Literals

# ABC Evidence: Cross-References, Strings, and Literals

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [samples/Bridge.hap](samples/Bridge.hap)
- [samples/EasyHap-default-unsigned.app](samples/EasyHap-default-unsigned.app)
- [samples/contacts.hap](samples/contacts.hap)
- [samples/fpt-default-signed.app](samples/fpt-default-signed.app)
- [src/tests/HyleAbcEvidenceTest.cpp](src/tests/HyleAbcEvidenceTest.cpp)
- [src/ui/qml/ReArk/AbcEvidenceDrawer.qml](src/ui/qml/ReArk/AbcEvidenceDrawer.qml)
- [src/ui/qml/ReArk/AbcEvidenceWorkspace.qml](src/ui/qml/ReArk/AbcEvidenceWorkspace.qml)
- [src/ui/qml/ReArk/AbcStringsTable.qml](src/ui/qml/ReArk/AbcStringsTable.qml)
- [src/ui/qml/ReArk/MainWorkspace.qml](src/ui/qml/ReArk/MainWorkspace.qml)
- [src/ui/qml/ReArk/WindowTitleBar.qml](src/ui/qml/ReArk/WindowTitleBar.qml)
- [src/ui/qml/ReArk/WindowTitleButton.qml](src/ui/qml/ReArk/WindowTitleButton.qml)

</details>



The ABC Evidence system in ReArk provides a specialized static analysis pipeline for deep inspection of HarmonyOS Ark Bytecode (ABC) files. It allows developers to recover literal data, search for strings, analyze cross-references (Xrefs), and perform call argument flow analysis. This evidence is surfaced through both a dedicated workspace for manual analysis and as a toolset for the AI Agent.

Sources: `[src/core/HyleDecompiler.h:20-20]`, `[src/core/HyleDecompiler.h:30-43]`

## Core Evidence Pipeline

The evidence pipeline is managed by `HyleDecompiler` `[src/core/HyleDecompiler.h:20-20]`, which interacts with the underlying `hyle` library to extract low-level bytecode information. The pipeline is designed to be asynchronous and interruptible via `std::stop_token` `[src/core/HyleDecompiler.h:158-158]`.

### Data Flow Architecture

The following diagram illustrates how evidence requests flow from the UI through the `DecompilerController` to the `HyleDecompiler` backend.

**Diagram: ABC Evidence Request Flow**
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        Drawer["AbcEvidenceDrawer.qml"]
        Workspace["AbcEvidenceWorkspace.qml"]
        StringsTable["AbcStringsTable.qml"]
    end

    subgraph "CodeEntitySpace"
        DC["DecompilerController"]
        HD["HyleDecompiler"]
        Session["SessionContext"]
    end

    Drawer -- "requestAbcStringSearch" --> DC
    StringsTable -- "findXrefsRequested" --> DC
    DC -- "searchAbcStringEvidence" --> HD
    DC -- "findAbcXrefEvidence" --> HD
    HD -- "uses" --> Session
    Session -- "manages" --> TempDir["abcEvidenceTempDir"]
```
Sources: `[src/ui/qml/ReArk/AbcEvidenceDrawer.qml:43-64]`, `[src/core/HyleDecompiler.h:159-228]`, `[src/core/HyleDecompiler.h:30-43]`

## Key Evidence Functions

### Literal Evidence Recovery
`readAbcLiteralEvidence` `[src/core/HyleDecompiler.h:152-158]` is used to extract structured data from specific ABC offsets. This is critical for recovering constants, configuration objects, or encoded keys stored in the bytecode.
*   **Input:** ABC path, offset (e.g., `0x1234` or `literal@0x1234`), and character limit.
*   **Parsing:** Offsets are validated via `parseAbcOffset` `[src/core/HyleDecompiler.cpp:192-205]`.

Sources: `[src/core/HyleDecompiler.h:152-158]`, `[src/core/HyleDecompiler.cpp:192-205]`

### String Search and Filtering
ReArk supports both global string searches and targeted pattern matching within ABC files.
*   **`searchAbcStrings`**: Returns structured `AbcStringRow` objects `[src/core/HyleDecompiler.h:85-96]` containing offset, type, and value for display in `AbcStringsTable.qml`.
*   **`searchAbcStringEvidence`**: Returns a formatted string representation optimized for the AI Agent or the `AbcEvidenceDrawer` `[src/core/HyleDecompiler.h:159-168]`.
*   **Presets**: The UI provides presets for "hashes" (MD5/SHA), "Base64", and "Long Strings" `[src/ui/qml/ReArk/AbcEvidenceDrawer.qml:71-107]`.

Sources: `[src/core/HyleDecompiler.h:85-96]`, `[src/core/HyleDecompiler.h:159-168]`, `[src/ui/qml/ReArk/AbcEvidenceDrawer.qml:71-107]`

### Cross-References (Xrefs)
Xref analysis identifies where a specific string, method, or literal is used within the bytecode.
*   **`findAbcXrefs`**: Returns `AbcXrefRow` `[src/core/HyleDecompiler.h:104-117]` detailing the source file, class name, method name, and instruction offset where the target is referenced.
*   **Kinds**: Supports filtering by `string`, `method`, or `literal` `[src/core/HyleDecompiler.cpp:159-171]`.

Sources: `[src/core/HyleDecompiler.h:104-117]`, `[src/core/HyleDecompiler.cpp:159-171]`

### Call Argument Flow
`findAbcCallArgumentFlowEvidence` `[src/core/HyleDecompiler.h:220-228]` performs a localized data-flow analysis to determine what values are passed as arguments to specific function calls. This is essential for understanding API usage (e.g., what parameters are passed to a crypto library).

Sources: `[src/core/HyleDecompiler.h:220-228]`

## Caching and Session Management

Evidence operations are context-aware and utilize a `SessionContext` `[src/core/HyleDecompiler.h:30-43]` to manage resources:
1.  **Temporary Storage**: A dedicated `abcEvidenceTempDir` is created for extracting and analyzing ABC files from within HAP/APP bundles `[src/core/HyleDecompiler.h:34-34]`.
2.  **Thread Safety**: Access to evidence files is guarded by `abcEvidenceMutex` `[src/core/HyleDecompiler.h:35-35]`.
3.  **Persistence**: The `abcEvidenceFiles` map tracks extracted components to avoid redundant disk I/O `[src/core/HyleDecompiler.h:36-36]`.

Sources: `[src/core/HyleDecompiler.h:30-43]`

## UI Integration

The evidence system is surfaced through two primary QML components:

### AbcEvidenceDrawer
A collapsible side panel used within the `MainWorkspace` and `DeviceRuntimeWorkspace`. It provides input fields for offsets, patterns, and limits `[src/ui/qml/ReArk/AbcEvidenceDrawer.qml:138-165]`. It handles "Quick Scans" and allows users to "Use Literal From View" by scraping the current text selection for `literal@0x...` patterns `[src/ui/qml/ReArk/AbcEvidenceDrawer.qml:109-124]`.

### AbcEvidenceWorkspace
A full-screen view for dedicated bytecode analysis. It wraps the `AbcEvidenceDrawer` and provides navigation controls to return to the main package view `[src/ui/qml/ReArk/AbcEvidenceWorkspace.qml:6-22]`.

**Diagram: UI Entity Mapping**
```mermaid
classDiagram
    class DecompilerController {
        +String abcEvidenceContent
        +bool abcEvidenceBusy
        +requestAbcLiteralEvidence(offset, path)
        +requestAbcStringSearch(pattern, min, max, limit, path)
    }
    class AbcStringsTable {
        +Array rows
        +findXrefsRequested(query, kind, path)
        +copyRowOffset(row)
    }
    class AbcEvidenceDrawer {
        +String activePath
        +quickScan(kind)
    }
    DecompilerController --> AbcStringsTable : "provides data"
    AbcEvidenceDrawer --> DecompilerController : "triggers actions"
```
Sources: `[src/ui/qml/ReArk/AbcStringsTable.qml:7-40]`, `[src/ui/qml/ReArk/AbcEvidenceDrawer.qml:26-65]`, `[src/ui/qml/ReArk/AbcEvidenceWorkspace.qml:6-22]`

## Technical Utilities

| Function | Purpose | Location |
| :--- | :--- | :--- |
| `parseAbcOffset` | Converts hex/literal strings to `uint32_t`. | `[src/core/HyleDecompiler.cpp:192]` |
| `hexOffset` | Formats an address as a `0x` prefixed hex string. | `[src/core/HyleDecompiler.cpp:152]` |
| `sanitizedEvidenceFileName` | Ensures ABC extraction paths are safe for the OS. | `[src/core/HyleDecompiler.cpp:133]` |
| `rawHex` | Generates a hex dump for binary evidence. | `[src/core/HyleDecompiler.cpp:207]` |

Sources: `[src/core/HyleDecompiler.cpp:133-207]`

## CLI Tooling and Testing
For headless analysis or testing, ReArk includes automated test wrappers and command-line utilities that mirror the evidence pipeline `[src/tests/HyleAbcEvidenceTest.cpp:1-152]`. It validates tree parsing, string searches, literal resolution, and call argument flow analysis against sample HAPs.

Sources: `[src/tests/HyleAbcEvidenceTest.cpp:1-152]`

---

# Page: DecompilerController: UI Integration and Background Loading

# DecompilerController: UI Integration and Background Loading

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/controller/DecompilerController.cpp](src/controller/DecompilerController.cpp)
- [src/controller/DecompilerController.h](src/controller/DecompilerController.h)
- [src/model/OpenFileTabsModel.cpp](src/model/OpenFileTabsModel.cpp)
- [src/model/OpenFileTabsModel.h](src/model/OpenFileTabsModel.h)
- [src/model/RecentFilesModel.cpp](src/model/RecentFilesModel.cpp)
- [src/model/RecentFilesModel.h](src/model/RecentFilesModel.h)
- [src/model/SourceTreeModel.cpp](src/model/SourceTreeModel.cpp)
- [src/model/SourceTreeModel.h](src/model/SourceTreeModel.h)
- [src/ui/qml/main.qml](src/ui/qml/main.qml)

</details>



## Purpose and Scope

This page documents the implementation and architectural role of `DecompilerController` as the central bridge between the static analysis engine (`HyleDecompiler`) and the Qt Quick/QML user interface in ReArk. It covers the decompilation lifecycle, asynchronous request handling via request identifiers, the background preload queue, ABC cross-reference navigation heuristics, AI agent snapshots (`AgentSnapshot`), and the underlying data models (`SourceTreeModel`, `OpenFileTabsModel`, `RecentFilesModel`) that expose package structures to the UI.

---

## Core Architecture and Lifecycle

The `DecompilerController` manages a `HyleDecompiler::SessionContext` [src/controller/DecompilerController.h:84](), representing an open HAP, APP, or ABC package. The workflow begins when a file path is passed to `decompileFile(const QString& filePath)` [src/controller/DecompilerController.h:120]().

### Decompilation Data Flow

```mermaid
graph TD
    subgraph "Natural Language / UI Space"
        UI_Open["User Opens File"]
        UI_View["Workspace Active View"]
    end

    subgraph "Code Entity Space (DecompilerController)"
        DC_Decompile["decompileFile(filePath)"]
        DC_ReqId["Increment openRequestId_"]
        DC_Async["QtConcurrent parse & decompile"]
        DC_Model["SourceTreeModel::replaceFiles()"]
    end

    UI_Open --> DC_Decompile
    DC_Decompile --> DC_ReqId
    DC_ReqId --> DC_Async
    DC_Async --> DC_Model
    DC_Model --> UI_View
```
Sources: [src/controller/DecompilerController.h:120](), [src/ui/qml/main.qml:48]()

1. **Request Initiation**: `decompileFile` kicks off asynchronous processing [src/controller/DecompilerController.h:120]().
2. **Stale Request Guard**: An internal request identifier (`openRequestId_`) is incremented on every open call so that late-arriving responses from previous sessions are discarded.
3. **Model Population**: Parsed files populate the `SourceTreeModel` [src/model/SourceTreeModel.h:89]().
4. **View Switching**: The `hasPackage` property changes [src/controller/DecompilerController.h:34](), causing `main.qml` to transition `activeView` to `"workspace"` [src/ui/qml/main.qml:48]().

---

## UI Bridge and Data Models

`DecompilerController` exposes dedicated QAbstractListModel subclasses to QML:

| Model Property | Class | Role & Purpose |
| :--- | :--- | :--- |
| `treeModel` | `SourceTreeModel` | Manages hierarchical file entries, expand/collapse state, and file filtering [src/model/SourceTreeModel.h:33](). |
| `tabsModel` | `OpenFileTabsModel` | Tracks active workspace tabs, loading indicators, and active document pointers [src/model/OpenFileTabsModel.h:13](). |
| `hexModel` | `HexDocumentModel` | Provides byte-level inspection for binary files and raw resources [src/controller/DecompilerController.h:91](). |

---

## Background Loading and Preload Queue

To ensure the UI remains fluid when analyzing large packages containing thousands of ArkTS files, ReArk implements lazy loading combined with a background preload queue.

* **Lazy Loading**: Source files are initially registered in `SourceTreeModel` with `lazy = true` [src/model/SourceTreeModel.h:26](). Content is fetched and compiled on-demand when a node is activated.
* **Prioritized Preloading**: Using `prioritizedPreloadNodeIndices`, the background worker predicts which files are most relevant (e.g., adjacent or related files) and preloads them [src/model/SourceTreeModel.h:87]().
* **Resource Throttling**: Background operations are restricted by constants such as `kMaxBackgroundPreloads` (2 concurrent tasks) [src/controller/DecompilerController.cpp:28]() and `kMaxBackgroundCachedBytes` (2 MB cache threshold) [src/controller/DecompilerController.cpp:31]() to prevent memory spikes.

Sources: [src/controller/DecompilerController.cpp:28-38](), [src/model/SourceTreeModel.h:87]()

---

## ABC Evidence and Xref Navigation

When investigating bytecode cross-references (Xrefs), `DecompilerController` provides helper functions to map low-level offsets and class descriptors back to source code locations.

### navigateToAbcXref Heuristics

When `navigateToAbcXref(const QVariantMap& row)` is invoked [src/controller/DecompilerController.h:137](), it executes the following resolution sequence:
1. **Source File Match**: If `sourceFile` is populated in the Xref row, it searches the file tree for a matching path [src/controller/DecompilerController.cpp:168]().
2. **Class Name Heuristic**: If no direct file is specified, `abcClassTail` extracts the base class name from internal descriptors (e.g., stripping `L` prefixes and `;` suffixes) to locate the corresponding source module [src/controller/DecompilerController.cpp:122]().
3. **Node Activation**: Once found, it calls `navigateToNode` to reveal the file in the workspace [src/controller/DecompilerController.h:127]().

### Code Entity Mapping: Evidence Pipeline

```mermaid
graph LR
    subgraph "Natural Language / UI Space"
        UI_XrefBtn["Xref View Action"]
        UI_Search["String Pattern Input"]
    end

    subgraph "Code Entity Space (DecompilerController)"
        DC_Xrefs["requestAbcXrefs()"]
        DC_StrSearch["requestAbcStringSearch()"]
        DC_Rows["property QVariantList abcXrefRows"]
        DC_Content["property QString abcEvidenceContent"]
    end

    UI_XrefBtn --> DC_Xrefs
    UI_Search --> DC_StrSearch
    DC_Xrefs -.-> DC_Rows
    DC_StrSearch -.-> DC_Content
```
Sources: [src/controller/DecompilerController.h:129-135]()

---

## AI Agent Integration: agentSnapshot

For LLM-driven smart analysis, `DecompilerController` bundles package metadata and contents into an `AgentSnapshot` struct [src/controller/DecompilerController.h:76]().

* **Snapshot Contents**: Includes package summary, list of entry points, signature verification details, and a vector of `AgentFileSnapshot` records [src/controller/DecompilerController.h:76-85]().
* **Text Bounding**: To respect token limits and prevent context overflow, long file contents are processed through `boundedAgentText`, clamping string payloads to safe maximum lengths (defaulting to 12,000 characters, hard-capped at 60,000) [src/controller/DecompilerController.cpp:63-78]().

Sources: [src/controller/DecompilerController.h:56-86](), [src/controller/DecompilerController.cpp:63-78]()

---

# Page: AI Agent (Smart Analysis)

# AI Agent (Smart Analysis)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/CMakeLists.txt](src/CMakeLists.txt)
- [src/controller/AgentController.cpp](src/controller/AgentController.cpp)
- [src/controller/AgentController.h](src/controller/AgentController.h)
- [src/model/AgentMessageModel.cpp](src/model/AgentMessageModel.cpp)
- [src/model/AgentMessageModel.h](src/model/AgentMessageModel.h)

</details>



The ReArk Agent subsystem provides an LLM-powered orchestration layer that bridges natural language queries with technical reverse-engineering operations. By leveraging the `wuwe` agent framework, the subsystem can autonomously navigate HarmonyOS package structures, perform static analysis on ABC files, interact with physical devices via HDC, and execute custom Python scripts to solve complex reverse-engineering tasks.

### System Overview

The AI Agent acts as a central coordinator between the user and the various specialized backends of ReArk. It maintains a conversation state, manages a pipeline of specialized tools, and uses a Retrieval-Augmented Generation (RAG) system to ground its responses in local documentation or specific package context.

#### Natural Language to Code Entity Mapping

The following diagram illustrates how high-level user intents are mapped to specific internal code controllers and tools through `AgentController`.

**Agent Orchestration Flow**
```mermaid
graph TD
    User["User (Natural Language)"] -- "ask(question)" --> AC["AgentController"]
    AC -- "registerTools()" --> RTP["ReArkToolProvider"]
    
    subgraph "CodeEntitySpace"
        DC["DecompilerController"]
        DRC["DeviceRuntimeController"]
        AKC["AgentKnowledgeController"]
        HDB["HdcDeviceBackend"]
        HPR["HarmonyPackageRewriter"]
    end

    AC -- "read_source / find_abc_xrefs" --> DC
    AC -- "install_current_hap / tap_ui" --> DRC
    AC -- "query_knowledge_base" --> AKC
    AC -- "read_hilog / read_device_file" --> HDB
    AC -- "rewrite_bundle_identity" --> HPR

    AC -- "Update UI" --> AMM["AgentMessageModel"]
    AMM -- "Notify" --> QML["SmartAnalysisPage.qml"]
```
Sources: [src/controller/AgentController.h:20-47](), [src/controller/AgentController.cpp:65-66]()

---

### Core Subsystems

#### AgentController: Orchestration and Tool Pipeline
The `AgentController` is the primary C++ entry point for the AI subsystem. It manages the lifecycle of an agent "run," including thread management, watchdog monitoring, and tool invocation. It registers a wide array of tools such as `read_abc_literal`, `find_abc_xrefs`, and `run_analysis_script` which allow the LLM to interact with the static analysis engine and the device runtime.

For details, see [AgentController: Orchestration and Tool Pipeline](#3.1).

#### AgentMessageModel and Conversation State
Conversation state is maintained in the `AgentMessageModel`, a `QAbstractListModel` that tracks message roles (user, assistant, system), reasoning text, and "activities" (tool calls). It handles the complexities of streaming responses from LLMs using a buffering mechanism (`assistantDeltaTimer`) to ensure UI responsiveness.

For details, see [AgentMessageModel and Conversation State](#3.2).

#### Agent Settings and LLM Provider Configuration
ReArk supports multiple LLM providers, including OpenAI, Anthropic, Gemini, and local providers like Ollama or DeepSeek. The `AgentSettingsStore` persists configuration such as API keys (stored securely via `ProtectedSettingsSecret`), model selection, and temperature.

For details, see [Agent Settings and LLM Provider Configuration](#3.3).

#### Knowledge Base (RAG) and AgentKnowledgeController
The `AgentKnowledgeController` manages the RAG (Retrieval-Augmented Generation) pipeline. It allows users to attach reference documents (PDF, MD, DOCX) that the agent can query to understand specific protocols, APIs, or project-specific documentation.

For details, see [Knowledge Base (RAG) and AgentKnowledgeController](#3.4).

---

### Data and Execution Flow

The agent operates in a loop where it perceives the environment (via tools), reasons about the next step, and acts. This bridge between the LLM's reasoning and the binary/device state is mediated by `AgentController`'s internal execution structures.

**Execution Logic Bridge**
```mermaid
graph LR
    subgraph "NaturalLanguageSpace"
        Prompt["User Prompt"]
        Reasoning["LLM Reasoning (Thought Chain)"]
    end

    subgraph "ExecutionBridge"
        Router["AgentRequestRouter"]
        Tools["Tool Invocation Pipeline"]
    end

    subgraph "CodeEntitySpace"
        Python["PythonRuntimeResolver"]
        Hyle["HyleDecompiler::decompileSourceFile"]
        HDC["HdcDeviceBackend::executeCommand"]
    end

    Prompt --> Reasoning
    Reasoning --> Router
    Router -- "run_analysis_script" --> Python
    Router -- "read_source" --> Hyle
    Router -- "read_hilog" --> HDC
    Python -.-> |"Result"| Reasoning
    Hyle -.-> |"Code"| Reasoning
    HDC -.-> |"Logs"| Reasoning
```
Sources: [src/controller/AgentController.cpp:1-17](), [src/controller/PythonRuntimeResolver.h:1-10](), [src/core/HyleDecompiler.h:5-10]()

### Component Summary Table

| Component | File Path | Responsibility |
| :--- | :--- | :--- |
| `AgentController` | [src/controller/AgentController.h]() | Orchestrates LLM runs and tool execution. |
| `AgentMessageModel` | [src/model/AgentMessageModel.h]() | Stores chat history and streaming states. |
| `AgentSettings` | [src/controller/AgentSettings.h]() | Manages LLM provider and model configurations. |
| `AgentKnowledgeController` | [src/controller/AgentKnowledgeController.h]() | Handles document indexing and RAG retrieval. |
| `PythonRuntimeResolver` | [src/controller/PythonRuntimeResolver.h]() | Locates and prepares the local Python environment for agent scripts. |

Sources: [src/CMakeLists.txt:55-82]()

---

# Page: AgentController: Orchestration and Tool Pipeline

# AgentController: Orchestration and Tool Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/release-management.md](docs/release-management.md)
- [installer/ReArk.iss](installer/ReArk.iss)
- [src/CMakeLists.txt](src/CMakeLists.txt)
- [src/controller/AgentController.cpp](src/controller/AgentController.cpp)
- [src/controller/AgentRequestRouter.cpp](src/controller/AgentRequestRouter.cpp)
- [src/controller/AgentRequestRouter.h](src/controller/AgentRequestRouter.h)
- [src/controller/ReleaseNotesLocalizer.cpp](src/controller/ReleaseNotesLocalizer.cpp)
- [src/controller/ReleaseNotesLocalizer.h](src/controller/ReleaseNotesLocalizer.h)
- [src/tests/AgentPromptContractTest.cpp](src/tests/AgentPromptContractTest.cpp)

</details>



The `AgentController` is the central orchestrator for ReArk's Smart Analysis subsystem. It manages the lifecycle of AI agent interactions, bridging the natural language intent of the user with the technical capabilities of the static analysis engine and device runtime. It utilizes the `wuwe` agent framework to execute complex multi-step reasoning tasks through a structured tool invocation pipeline.

---

## 1. Agent Task Modes and Routing

ReArk uses a routing system to determine the appropriate level of technical context and tool access for a given user query. The `AgentRequestRouter` classifies requests into specific `AgentTaskMode` categories, which dictate the agent's behavior and constraints.

### Task Mode Definitions
| Mode | Purpose | Context/Tools Provided |
|:---|:---|:---|
| `LightweightChat` | Greetings, thanks, or generic conversation. | Minimal history, no analysis tools `[src/controller/AgentRequestRouter.h:8]()`. |
| `PackageOverview` | High-level summary of the HAP/APP. | Access to file indexing and summary tools `[src/controller/AgentRequestRouter.h:9]()`. |
| `FocusedStaticAnalysis` | Deep dives into source code, ABC evidence, or logic. | Full suite of static analysis tools (xrefs, strings, literals) `[src/controller/AgentRequestRouter.h:10]()`. |
| `StaticFastPath` | Specialized CTF/automated analysis mode. | Enforces Python execution via `run_analysis_script` `[src/controller/AgentRequestRouter.h:11]()`. |
| `DeviceRuntime` | Interaction with physical/virtual HarmonyOS devices. | HDC and UI automation tools enabled `[src/controller/AgentRequestRouter.h:12]()`. |
| `GeneralStatic` | Default fallback static analysis mode. | Standard static analysis tools and fallback prompt configurations `[src/controller/AgentRequestRouter.h:13]()`. |

### Request Routing Logic
The function `routeAgentRequest` `[src/controller/AgentRequestRouter.cpp:44-47]()` analyzes the user's question and the current application state. If no package is loaded but the user asks for analysis, it returns a local canned reply (e.g., "No application is currently loaded") without invoking the LLM `[src/controller/AgentRequestRouter.cpp:206-212]`.

Title: Natural Language Space to Code Entity Routing
```mermaid
graph TD
    UserPrompt["NaturalLanguageQuestion"] -->|routeAgentRequest| Router["AgentRequestRouter.cpp"]
    Router -->|AgentTaskMode::StaticFastPath| CtfIntent["agentHasStaticCtfIntent"]
    Router -->|AgentTaskMode::DeviceRuntime| RuntimeIntent["agentHasExplicitDeviceRuntimeIntent"]
    Router -->|AgentTaskMode::FocusedStaticAnalysis| StaticIntent["routeAgentRequest"]
```
Sources: `[src/controller/AgentRequestRouter.h:7-47]`, `[src/controller/AgentRequestRouter.cpp:1-212]`

---

## 2. Tool Registration and Invocation Pipeline

The `AgentController` registers a wide array of tools that the agent can call to inspect the codebase or the device. These tools are mapped to user-friendly display names for the UI activity log via `toolDisplayName` `[src/controller/AgentController.cpp:122-210]()`.

### Tool Categories
1.  **Static Analysis Tools**: Includes `read_source`, `read_disassembly`, `read_abc_literal`, `search_abc_strings`, and `find_abc_xrefs` `[src/controller/AgentController.cpp:148-165]()`.
2.  **Device Interaction Tools**: Includes `list_harmony_devices`, `install_current_hap`, `start_harmony_app`, `read_hilog`, and `capture_device_screenshot` `[src/controller/AgentController.cpp:178-195]()`.
3.  **UI Automation Tools**: Includes `dump_ui_layout`, `tap_ui`, and `tap_ui_text` `[src/controller/AgentController.cpp:196-209]()`.
4.  **Meta Tools**: The `run_analysis_script` tool allows the agent to execute local Python code for complex calculations or data transformations `[src/controller/AgentController.cpp:119-120]()`.

### Python Session State
The agent maintains a persistent Python session across multiple tool calls within a single conversation. Tools like `read_python_session` and `update_python_session` allow the agent to store variables, reconstructed formulas, or intermediate analysis results in a stateful environment `[src/controller/AgentController.cpp:130-135]()`.

Title: Natural Language Space to Tool Execution Pipeline
```mermaid
graph TD
    UserQuery["UserPromptSpace"] -->|AgentController::ask| AC["AgentController.cpp"]
    AC -->|wuwe::LLMAgentRunner| Runner["LLMAgentRunner"]
    Runner -->|run_analysis_script| ToolProvider["ReArkToolProvider"]
    ToolProvider -->|read_abc_literal/search_abc_strings| Engine["HyleDecompiler.cpp"]
```
Sources: `[src/controller/AgentController.cpp:117-210]`

---

## 3. Implementation and Data Flow

The `AgentController` operates on a dedicated worker thread to prevent blocking the UI during long-running LLM inference or tool execution.

### Data Flow Diagram

**Diagram: Request to Tool Execution Flow**
```mermaid
graph TD
    User["UserPrompt"] -->|ask| AC["AgentController"]
    AC -->|routeAgentRequest| Router["AgentRequestRouter"]
    Router -->|AgentTaskMode| Runner["LLMAgentRunner"]
    Runner -->|ToolCall| ATP["ReArkToolProvider"]
    ATP -->|CallCoreEngine| DC["DecompilerController"]
    DC -->|AccessABC| Hyle["HyleDecompiler"]
    Hyle -->|ReturnData| Runner
    Runner -->|StreamingDelta| AC
    AC -->|enqueueAssistantDeltaFromWorker| AMM["AgentMessageModel"]
```
Sources: `[src/controller/AgentController.h:47]`, `[src/controller/AgentRequestRouter.cpp:44]`, `[src/model/AgentMessageModel.h:8]`

---

## 4. Quality Control and CTF Verification

ReArk includes specialized logic to ensure the accuracy of the agent's findings, particularly for Capture The Flag (CTF) challenges.

### Hex-Decimal Mismatch Notice
The agent is instructed to avoid hand-converting hexadecimal constants. If the system detects potential manual conversion errors, it triggers a warning notice to inform the user that values require double-checking `[src/tests/AgentPromptContractTest.cpp:127-128]()`.

### CTF Verification Loop
For static analysis, the agent follows a strict contract:
*   **No Prose**: In `StaticFastPath` mode, the agent is directed to use `run_analysis_script` immediately rather than explaining its plan `[src/tests/AgentPromptContractTest.cpp:89-90]()`.
*   **Closed Loop**: Verification must involve a concrete candidate value that satisfies `encode(candidate) == verifier` `[src/tests/AgentPromptContractTest.cpp:78]()`.
*   **Verifier Patching**: The agent can use `install_current_hap_with_abc_string_rewrite` to patch a HAP file on the fly, replacing a secret key with a known value to force a "success" branch on the device `[src/tests/AgentPromptContractTest.cpp:122-126]()`.

Sources: `[src/tests/AgentPromptContractTest.cpp:74-135]`

---

## 5. Threading Model, Watchdog, and Run Lifecycle

### Worker Synchronization
Because the agent runs asynchronously, `AgentController` uses a delta buffering system. Assistant responses are collected in worker buffers and flushed to the `AgentMessageModel` via a `QTimer` (`assistantDeltaTimer_`) every 180ms to ensure smooth UI updates `[src/controller/AgentController.cpp:71, 122-135]()`.

### Run Watchdog
To prevent the agent from hanging indefinitely (e.g., due to network timeouts or tool loops), a watchdog mechanism is implemented:
*   `startRunWatchdog()`: Initializes monitoring when a run begins `[src/controller/AgentController.h:105]()`.
*   `noteRunActivity()`: Updates timestamps whenever the model or a tool provides feedback `[src/controller/AgentController.h:107, 138]()`.
*   `checkRunWatchdog()`: If no activity is detected within the timeout, the run is terminated `[src/controller/AgentController.h:108]()`.

**Diagram: Agent Run Lifecycle**
```mermaid
stateDiagram-v2
    [*] --> Idle
    Idle --> Running: ask(question)
    state Running {
        direction LR
        ModelPhase --> ToolPhase: ToolCall
        ToolPhase --> ModelPhase: ToolResult
    }
    Running --> Finished: finishActiveAssistantMessage()
    Running --> Interrupted: cancel()
    Running --> Error: failActiveAssistantMessage()
    Running --> Idle: resetRun()
```
Sources: `[src/controller/AgentController.h:62-110]`, `[src/controller/AgentController.cpp:71]`

---

## 6. Message State and Transcript Rebuilding

The `AgentMessageModel` tracks the state of each message (`streaming`, `done`, `error`, or `interrupted`) `[src/model/AgentMessageModel.h:16, 45]()`. 

When a conversation is edited or continued, `AgentController` performs a `rebuildTranscript()` `[src/controller/AgentController.h:101]()`. This function iterates through internal message lists to construct a clean text representation of the history, ensuring the LLM provider receives the correct context for subsequent turns.

Sources: `[src/model/AgentMessageModel.h:12-20, 41-50]`, `[src/controller/AgentController.h:101, 118]`

---

# Page: AgentMessageModel and Conversation State

# AgentMessageModel and Conversation State

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/controller/AgentController.h](src/controller/AgentController.h)
- [src/model/AgentMessageModel.cpp](src/model/AgentMessageModel.cpp)
- [src/model/AgentMessageModel.h](src/model/AgentMessageModel.h)

</details>



The ReArk Agent utilizes a structured conversation state management system to handle asynchronous LLM interactions, tool execution logging, and real-time streaming updates. This system is anchored by the `AgentMessageModel`, a `QAbstractListModel` that serves as the single source of truth for the chat interface [src/model/AgentMessageModel.h:8-8]().

## Purpose and Scope

This section details the internal architecture of `AgentMessageModel` and its integration with `AgentController`. It covers the representation of message roles, streaming and error states, internal reasoning text ("Chain of Thought"), activity logging for agent tool execution, delta buffering to prevent UI bottlenecks via `assistantDeltaTimer_`, transcript rebuilding, and the non-linear `editUserMessage` workflow.

Sources: [src/model/AgentMessageModel.h:1-51](), [src/controller/AgentController.h:20-144]()

## AgentMessageModel Implementation

The `AgentMessageModel` manages a list of internal `Message` structures, providing the data necessary for QML delegates to render user prompts, assistant responses, reasoning blocks, and tool activity logs [src/model/AgentMessageModel.h:8-22](), [src/model/AgentMessageModel.h:41-48]().

### Data Roles and Message States
Each message in the model supports several custom roles that define its content and lifecycle:

| Role | Key | Description |
| :--- | :--- | :--- |
| `MessageRoleRole` | `messageRole` | Indicates the sender: `user` or `assistant` [src/model/AgentMessageModel.h:13](). |
| `MessageTextRole` | `messageText` | The primary content (Markdown) of the message [src/model/AgentMessageModel.h:14](). |
| `MessageReasoningTextRole` | `messageReasoningText` | Internal "Chain of Thought" or reasoning provided by the LLM [src/model/AgentMessageModel.h:15](). |
| `MessageStateRole` | `messageState` | The current status: `streaming`, `done`, `error`, or `interrupted` [src/model/AgentMessageModel.h:16](). |
| `MessageTimeRole` | `messageTime` | Timestamp associated with the message creation [src/model/AgentMessageModel.h:17](). |
| `MessageActivitiesRole` | `messageActivities` | A list of tool executions or system events associated with the message [src/model/AgentMessageModel.h:18](). |

Sources: [src/model/AgentMessageModel.h:12-20](), [src/model/AgentMessageModel.cpp:42-52]()

### Model Updates
The model provides granular update methods to ensure the UI only refreshes specific components during streaming without full model resets:
*   `appendText`/`appendReasoningText`: Used during streaming to append tokens incrementally [src/model/AgentMessageModel.cpp:96-105](), [src/model/AgentMessageModel.cpp:122-131]().
*   `finishStreaming`: Transitions a message from `streaming` to `done` and clears transient reasoning text [src/model/AgentMessageModel.cpp:166-188]().
*   `failStreaming`: Marks a streaming message as `error` [src/model/AgentMessageModel.cpp:190-204]().
*   `setActivities`: Updates the list of tool actions (e.g., reading ABC files or running scripts) performed by the agent [src/model/AgentMessageModel.cpp:155-164]().

Sources: [src/model/AgentMessageModel.cpp:96-204]()

## Conversation State Flow

The `AgentController` orchestrates the conversation flow, bridging background worker threads communicating with LLM providers and the `AgentMessageModel` [src/controller/AgentController.h:20-35]().

### Delta Buffering and Throttling
To prevent UI thread saturation during high-velocity streaming from the LLM, `AgentController` employs a two-stage buffering system:

1.  **Worker Buffering**: Background threads push text chunks into `workerAssistantDelta_` protected by `workerAssistantDeltaMutex_` [src/controller/AgentController.h:122-126]().
2.  **UI Throttling**: The `assistantDeltaTimer_` (a `QTimer`) periodically drains these buffers and updates the `AgentMessageModel` at a rate sustainable for the QML rendering engine [src/controller/AgentController.h:135]().

### Reasoning and Activity Logging
The agent separates internal logic (reasoning) from final output. While the agent is processing, reasoning text is streamed to `MessageReasoningTextRole` [src/controller/AgentController.h:80-92](). Simultaneously, tool invocations are recorded as activities, which are surfaced to the UI via `setActivities` [src/model/AgentMessageModel.cpp:155-164]().

### Natural Language to Code Entity Mapping

The following diagram illustrates how UI concepts in the Smart Analysis chat map to the underlying C++ and QML implementation.

**Smart Analysis State Mapping**
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        ChatBubble["ChatBubble"]
        Thinking["ThinkingBlock"]
        ToolLog["ActivityLog"]
        StreamText["StreamingText"]
    end

    subgraph "CodeEntitySpace"
        AMModel["AgentMessageModel"]
        ACtrl["AgentController"]
        MsgStruct["MessageStruct"]
        DeltaTimer["assistantDeltaTimer_"]
    end

    ChatBubble -->|RenderedBy| AMModel
    Thinking -->|DataSource| MsgStruct
    MsgStruct -->|Field:reasoningText| AMModel
    ToolLog -->|Field:activities| MsgStruct
    StreamText -->|BufferedBy| DeltaTimer
    DeltaTimer -->|Updates| ACtrl
    ACtrl -->|CallsAppendText| AMModel
```
Sources: [src/model/AgentMessageModel.h:41-48](), [src/controller/AgentController.h:133-140]()

## Message Editing and Transcript Rebuilding

ReArk supports a non-linear conversation flow through the `editUserMessage` functionality [src/controller/AgentController.h:48]().

1.  **Edit Trigger**: The user modifies a previous message prompt in the UI.
2.  **Controller Update**: `AgentController::editUserMessage(row, text)` is invoked, which truncates the conversation history at the edited message's position [src/controller/AgentController.h:48]().
3.  **Transcript Rebuilding**: The controller invokes `rebuildTranscript()`, which iterates through the remaining `AgentMessageModel` entries to generate a clean text representation of the conversation for the LLM's context window [src/controller/AgentController.h:101]().
4.  **Resubmission**: The edited message is treated as a new prompt, and the agent run is restarted [src/controller/AgentController.h:111]().

### Conversation Lifecycle Diagram

This diagram shows the flow of data from user input through the streaming response and eventual transcript management.

**Agent Message Lifecycle**
```mermaid
sequenceDiagram
    participant UI as SmartAnalysisPage.qml
    participant Ctrl as AgentController
    participant Model as AgentMessageModel
    participant Worker as AgentWorkerThread

    UI->>Ctrl: ask(question)
    Ctrl->>Model: appendMessage("user", question)
    Ctrl->>Model: appendMessage("assistant", "", "streaming")
    Ctrl->>Worker: StartLLMRequest
    
    loop Streaming
        Worker->>Ctrl: enqueueAssistantDeltaFromWorker(text)
        Note over Ctrl: assistantDeltaTimer_ fires
        Ctrl->>Model: appendText(row, text)
        Model-->>UI: dataChanged (MessageTextRole)
    end

    Worker->>Ctrl: finishRun
    Ctrl->>Model: finishStreaming(row)
    Ctrl->>Ctrl: rebuildTranscript()
```
Sources: [src/controller/AgentController.h:47-49](), [src/model/AgentMessageModel.cpp:54-72](), [src/model/AgentMessageModel.cpp:166-188]()

## Error Handling and Watchdog

The conversation state includes robust mechanisms to handle failures during LLM interaction:
*   **Fail State**: If a request fails, `failActiveAssistantMessage()` marks the message state as `error`, which triggers an error indicator in the chat bubble [src/controller/AgentController.h:100]().
*   **Watchdog**: `runWatchdogTimer_` monitors the time elapsed since the last activity (model delta or tool output). If the agent hangs, the watchdog forces a cancellation to prevent the UI from being stuck in a running state [src/controller/AgentController.h:105-108]().
*   **Interruption**: If the user cancels the request, the message is marked as `interrupted`, and a notice is appended [src/controller/AgentController.h:99]().

Sources: [src/controller/AgentController.h:62-73](), [src/model/AgentMessageModel.cpp:190-204]()

---

# Page: Agent Settings and LLM Provider Configuration

# Agent Settings and LLM Provider Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/controller/AgentSettings.cpp](src/controller/AgentSettings.cpp)
- [src/controller/AgentSettings.h](src/controller/AgentSettings.h)
- [src/controller/ProtectedSettingsSecret.cpp](src/controller/ProtectedSettingsSecret.cpp)
- [src/controller/PythonRuntimeResolver.h](src/controller/PythonRuntimeResolver.h)
- [src/controller/SettingsController.cpp](src/controller/SettingsController.cpp)
- [src/controller/SettingsController.h](src/controller/SettingsController.h)
- [src/tests/AgentSettingsTest.cpp](src/tests/AgentSettingsTest.cpp)

</details>



This page covers the technical implementation of the ReArk AI Agent's configuration subsystem. It details the persistence of LLM provider settings via `AgentSettingsStore`, the QML interface exposed by `SettingsController`, secure API key storage using `ProtectedSettingsSecret`, the LLM provider registry, environment variable overrides, and the `PythonRuntimeResolver` for local script execution.

## Configuration Persistence and Store

The `AgentSettingsStore` class manages persistence for all agent-related configurations using `QSettings` [src/controller/AgentSettings.h:22-47](). It operates as a static utility class that loads and saves the `AgentSettings` structure, which holds properties for both the primary LLM agent and the embedding model used for RAG [src/controller/AgentSettings.h:8-20]().

### Configuration Keys

The store maps settings to specific `QSettings` keys:
| Key | Description |
| :--- | :--- |
| `Agent/Provider` | Selected provider identifier [src/controller/AgentSettings.cpp:22]() |
| `Agent/BaseUrl` | API endpoint base URL [src/controller/AgentSettings.cpp:21]() |
| `Agent/ApiKeyProtected` | Protected/encrypted API key [src/controller/AgentSettings.cpp:24]() |
| `Agent/Model` | Model name string [src/controller/AgentSettings.cpp:25]() |
| `Agent/PythonInterpreterPath` | Path to the local Python executable [src/controller/AgentSettings.cpp:27]() |
| `Agent/EmbeddingModel` | Model used for vector embeddings [src/controller/AgentSettings.cpp:32]() |

### Data Flow: Settings Persistence

```mermaid
graph TD
    subgraph "UI Layer (QML)"
        A["SettingsPage.qml"]
    end

    subgraph "Controller Layer"
        B["SettingsController"]
        C["AgentSettingsStore"]
        D["ProtectedSettingsSecret"]
    end

    subgraph "System / Disk"
        E["QSettings"]
        F["Environment Variables"]
    end

    A -- "saveAgentSettings()" --> B
    B -- "AgentSettingsStore::save()" --> C
    C -- "protect()" --> D
    D -- "CryptProtectData (Windows)" --> E
    C -- "qgetenv()" --> F
    E -- "load settings" --> C
    C -- "emit agentSettingsChanged()" --> B
    B -- "Q_PROPERTY notify" --> A
```
**Sources:** [src/controller/SettingsController.h:11-26](), [src/controller/AgentSettings.cpp:21-37](), [src/controller/ProtectedSettingsSecret.cpp:12-38]()

## LLM Provider Registry

ReArk supports multiple LLM providers. When the `wuwe` library is available at build time, providers are sourced from `wuwe::agent::llm::llm_provider_registry` [src/controller/AgentSettings.cpp:12-14](). Otherwise, a set of fallback provider configurations is utilized [src/controller/AgentSettings.cpp:78-169]().

### Supported Providers and Defaults

| Provider | Default Base URL | Default Model | API Key Environment Variable |
| :--- | :--- | :--- | :--- |
| **OpenRouter** | `https://openrouter.ai/api/v1` | `openai/gpt-4o-mini` | `OPENROUTER_API_KEY` |
| **OpenAI** | `https://api.openai.com` | `gpt-4o-mini` | `OPENAI_API_KEY` |
| **Anthropic** | `https://api.anthropic.com` | `claude-3-5-sonnet-latest` | `ANTHROPIC_API_KEY` |
| **Ollama** | `http://127.0.0.1:11434` | `qwen2.5-coder:7b` | N/A (Local) |
| **Gemini** | `https://generativelanguage.googleapis.com` | `gemini-1.5-pro` | `GEMINI_API_KEY` |

**Sources:** [src/controller/AgentSettings.cpp:128-165]()

### URL Normalization

The `AgentSettingsStore::normalizedBaseUrl` function normalizes API endpoints [src/controller/AgentSettings.cpp:98-113](). For OpenRouter, it automatically migrates legacy `/api` paths to the canonical `/api/v1` endpoint [src/controller/AgentSettings.cpp:105-112](). This behavior is validated by unit tests in `AgentSettingsTest.cpp` [src/tests/AgentSettingsTest.cpp:30-55]().

**Sources:** [src/controller/AgentSettings.cpp:98-113](), [src/tests/AgentSettingsTest.cpp:30-55]()

## Secure Secret Storage

To avoid storing plain-text credentials on disk, ReArk implements `ProtectedSettingsSecret` [src/controller/ProtectedSettingsSecret.cpp:10-146]().

1.  **Windows DPAPI**: On Windows, secrets are encrypted and decrypted using `CryptProtectData` and `CryptUnprotectData`, binding the secret data to the current user profile [src/controller/ProtectedSettingsSecret.cpp:12-62]().
2.  **Fallback Implementation**: On non-Windows platforms, Base64 encoding provides basic obfuscation [src/controller/ProtectedSettingsSecret.cpp:64-72]().
3.  **Migration**: The `load` function inspects configuration for legacy plaintext keys, transparently migrates them to encrypted storage, and purges the plaintext entry [src/controller/ProtectedSettingsSecret.cpp:75-96]().

**Sources:** [src/controller/ProtectedSettingsSecret.cpp:10-146]()

## Python Runtime Resolver

Analysis scripts generated by the agent are executed via local Python environments. The `PythonRuntimeResolver` locates and validates these runtimes [src/controller/PythonRuntimeResolver.h:31-38]().

### Runtime Probe Structure

Results are encapsulated in a `PythonRuntimeProbe` object containing status codes, paths, and version metadata [src/controller/PythonRuntimeResolver.h:9-29]().

```mermaid
classDiagram
    class PythonRuntimeResolver {
        +resolve(configuredPath) PythonRuntimeProbe
        +toVariantMap(probe) QVariantMap
        +statusLabel(probe) QString
    }
    class PythonRuntimeProbe {
        +Status status
        +QString configuredPath
        +QString resolvedPath
        +QString version
        +QString detail
    }
    class Status {
        <<enumeration>>
        Ok
        NotConfigured
        NotFound
        NotExecutable
        InvalidPython
        UnsupportedVersion
    }
    PythonRuntimeResolver ..> PythonRuntimeProbe : creates
    PythonRuntimeProbe --> Status : uses
```
**Sources:** [src/controller/PythonRuntimeResolver.h:9-38]()

## Environment Variable Overrides

The configuration pipeline checks environment variables for fallback values and feature toggles:
*   **API Keys**: Providers check environment variables specified in `apiKeyEnvNames` if no configuration is present in `QSettings` [src/controller/AgentSettings.cpp:44,136-164]().
*   **Boolean Flags**: Environment helpers parse strings like `1`, `true`, `yes`, or `on` via `envBool` [src/controller/AgentSettings.cpp:57-64]().

**Sources:** [src/controller/AgentSettings.cpp:52-64](), [src/controller/AgentSettings.cpp:136-164]()

---

# Page: Knowledge Base (RAG) and AgentKnowledgeController

# Knowledge Base (RAG) and AgentKnowledgeController

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/controller/AgentKnowledgeController.cpp](src/controller/AgentKnowledgeController.cpp)
- [src/controller/AgentKnowledgeController.h](src/controller/AgentKnowledgeController.h)
- [src/ui/qml/ReArk/SmartAnalysisPage.qml](src/ui/qml/ReArk/SmartAnalysisPage.qml)

</details>



The Knowledge Base subsystem provides Retrieval-Augmented Generation (RAG) capabilities to the ReArk AI agent. It allows users to attach external reference documents—such as HarmonyOS API documentation, security whitepapers, or specific project requirements—which the agent can then query to provide more accurate and context-aware analysis. This system is managed by the `AgentKnowledgeController`, which orchestrates document loading, embedding generation, and vector indexing via the `wuwe` library.

## AgentKnowledgeController Architecture

The `AgentKnowledgeController` acts as the bridge between the QML UI and the C++ RAG pipeline. It manages a collection of reference documents, tracks their indexing state, and provides a tool provider that the `AgentController` uses during reasoning tasks.

### Key Implementation Details
- **Wuwe Integration**: The controller relies on `wuwe::agent::knowledge::knowledge_pipeline` for the core RAG logic [src/controller/AgentKnowledgeController.cpp:101-102]().
- **Thread Safety**: Access to the document list and the underlying RAG runtime is protected by `std::mutex` to allow concurrent UI updates and background indexing [src/controller/AgentKnowledgeController.h:81-82]().
- **Async Processing**: Document ingestion is performed in background threads using `std::jthread` and managed via `std::stop_source` to allow cancellation of long-running indexing tasks [src/controller/AgentKnowledgeController.h:89-90]().

### Data Flow: Natural Language to Code Entity Space
The following diagram illustrates how user-provided files are transformed into indexed knowledge that the AI agent can consume.

**RAG Document Ingestion Pipeline**
```mermaid
graph TD
    subgraph "Natural Language Space"
        UserFile["User Document (PDF/MD/DOCX/JSON)"]
        UserURL["Documentation URL"]
    end

    subgraph "Code Entity Space (AgentKnowledgeController)"
        QML["SmartAnalysisPage.qml"] -- "addReferenceFile()" --> AKC["AgentKnowledgeController"]
        AKC -- "spawn thread" --> Worker["std::jthread Worker"]
        Worker -- "load" --> Loader["wuwe::knowledge_document_loader"]
        Loader -- "chunks" --> Pipeline["wuwe::knowledge_pipeline"]
        Pipeline -- "request" --> Embedder["openai_embedding_model"]
        Embedder -- "vector" --> VectorDB["Vector Store (Retriever)"]
    end

    UserFile -.-> QML
    UserURL -.-> QML
```
Sources: [src/controller/AgentKnowledgeController.cpp:6-10](), [src/controller/AgentKnowledgeController.cpp:168-181](), [src/controller/AgentKnowledgeController.h:89-90]()

## Reference Management

Users can add knowledge sources through several methods exposed to QML via `Q_INVOKABLE` functions [src/controller/AgentKnowledgeController.h:40-45]().

### Supported Operations & Formats
| Function | Description | Supported Formats |
| :--- | :--- | :--- |
| `addReferenceFile(QUrl)` | Adds a single local file [src/controller/AgentKnowledgeController.cpp:168-171]() | `.md`, `.pdf`, `.docx`, `.json` |
| `addReferenceFolder(QUrl)`| Recursively adds all supported files within a directory [src/controller/AgentKnowledgeController.cpp:173-176]() | Directory traversal for supported extensions |
| `addReferenceUrl(QString)` | Fetches and indexes content from a web URL [src/controller/AgentKnowledgeController.cpp:178-181]() | HTML / Plaintext via URL |
| `removeReference(id)` | Removes a document from the session and erases its vectors from the retriever [src/controller/AgentKnowledgeController.cpp:183-222]() | N/A |
| `cancel()` | Aborts the currently active indexing task [src/controller/AgentKnowledgeController.h:45]() | N/A |

### Indexing States
Each reference document transitions through several states, which are surfaced to the UI for progress tracking [src/controller/AgentKnowledgeController.cpp:60-78]():
1.  **Pending**: Queued for processing.
2.  **Loading**: Content is being extracted from the file format.
3.  **Indexing**: Text chunks are being sent to the embedding model.
4.  **Ready**: Document is successfully indexed and searchable.
5.  **Failed**: An error occurred (e.g., network timeout during embedding) [src/controller/AgentKnowledgeController.cpp:80-94]().

Sources: [src/controller/AgentKnowledgeController.cpp:60-78](), [src/controller/AgentKnowledgeController.cpp:183-222](), [src/controller/AgentKnowledgeController.h:40-45]()

## UI Integration: SmartAnalysisPage

In `SmartAnalysisPage.qml`, the knowledge base is surfaced as "attachment chips" above the message composer.

### Interaction Logic
- **Visibility**: The `referenceDocuments` property provides a list of all active references to the UI [src/ui/qml/ReArk/SmartAnalysisPage.qml:21]().
- **Busy Indicators**: The `referenceBusy` property disables the "Send" button while indexing is in progress to ensure the agent has access to all information before answering [src/ui/qml/ReArk/SmartAnalysisPage.qml:42-46]().
- **Error Reporting**: If an embedding request fails, the error is caught and displayed in the composer status area [src/ui/qml/ReArk/SmartAnalysisPage.qml:74-82]().

**Reference Surfacing Workflow**
```mermaid
graph LR
    subgraph "Code Entity Space (UI & Controller)"
        AKC["AgentKnowledgeController"] -- "references property" --> QML["SmartAnalysisPage.qml"]
        QML -- "Delegate" --> Chip["Attachment Chip (UI)"]
        Chip -- "remove icon click" --> AKC_Remove["removeReference(id)"]
    end

    subgraph "System State"
        AKC_Remove -- "update" --> VectorStore["wuwe::retriever"]
    end
```
Sources: [src/ui/qml/ReArk/SmartAnalysisPage.qml:21-27](), [src/ui/qml/ReArk/SmartAnalysisPage.qml:74-82](), [src/controller/AgentKnowledgeController.cpp:183-222]()

## Embedding and RAG Configuration

The RAG system depends on the `AgentSettings` to determine which embedding model and API endpoint to use.

- **Model Selection**: Typically configured to use OpenAI-compatible embedding models (e.g., `text-embedding-3-small`) [src/controller/AgentKnowledgeController.cpp:9]().
- **Error Handling**: The controller provides user-friendly error messages for common RAG issues, such as `OPERATION_TIMEOUT` during embedding, suggesting checks for the Base URL and API key [src/controller/AgentKnowledgeController.cpp:80-94]().
- **Session Isolation**: Every session is assigned a unique `sessionId_`, ensuring that knowledge added for one analysis does not leak into another unless explicitly persisted [src/controller/AgentKnowledgeController.cpp:116]().

Sources: [src/controller/AgentKnowledgeController.cpp:80-94](), [src/controller/AgentKnowledgeController.cpp:116](), [src/controller/AgentKnowledgeController.cpp:9]()

---

# Page: Device Runtime

# Device Runtime

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/controller/DeviceRuntimeController.cpp](src/controller/DeviceRuntimeController.cpp)
- [src/controller/DeviceRuntimeController.h](src/controller/DeviceRuntimeController.h)
- [src/core/CommandRunner.cpp](src/core/CommandRunner.cpp)
- [src/core/CommandRunner.h](src/core/CommandRunner.h)
- [src/ui/qml/ReArk/DeviceRuntimeWorkspace.qml](src/ui/qml/ReArk/DeviceRuntimeWorkspace.qml)
- [src/ui/qml/ReArk/Icon.qml](src/ui/qml/ReArk/Icon.qml)

</details>



The **Device Runtime** subsystem provides the bridge between the ReArk analysis environment and physical or emulated HarmonyOS NEXT devices. It manages the full lifecycle of device interaction, including package deployment (with automatic re-signing), UI automation, live screen monitoring, and log acquisition.

### Architecture Overview

The subsystem is organized into three distinct layers: a low-level communication backend, a UI automation service, and a high-level controller that orchestrates complex workflows like the "Rewrite-Sign-Install" pipeline.

Device Runtime System Components
```mermaid
graph TD
    subgraph "Code Entity Space"
        DRC["DeviceRuntimeController"]
        HDB["HdcDeviceBackend"]
        UAB["UiAutomationBackend"]
        CR["CommandRunner"]
        HPR["HarmonyPackageRewriter"]
        HHS["HarmonyHapSigner"]
    end

    subgraph "Natural Language Space"
        UI["Device Runtime Workspace (QML)"]
        HDC_EXE["hdc executable"]
        DEV["HarmonyOS Device"]
    end

    UI -- "invokes" --> DRC
    DRC -- "constructs requests" --> HDB
    DRC -- "constructs requests" --> UAB
    HDB -- "executes via" --> CR
    UAB -- "executes via" --> CR
    CR -- "spawns" --> HDC_EXE
    HDC_EXE -- "USB/TCP" --> DEV

    DRC -- "coordinates" --> HPR
    DRC -- "coordinates" --> HHS
```
**Sources:** [src/controller/DeviceRuntimeController.h:43-66](), [src/device/HdcDeviceBackend.h:24-95](), [src/ui/qml/ReArk/DeviceRuntimeWorkspace.qml:9-24]()

---

### HdcDeviceBackend: Device Communication
The `HdcDeviceBackend` class is responsible for generating structured `CommandRequest` objects for the `hdc` (HarmonyOS Device Connector) command-line tool. It abstracts the syntax for device listing, file transfers, and shell execution.

Key capabilities include:
*   **Target Management:** Parsing `hdc list targets` output into `HdcDeviceTarget` structures [src/device/HdcDeviceBackend.cpp:122-130]().
*   **Command Pipeline:** Generating specific argument lists for `install`, `uninstall`, `hilog`, and `aa start` commands [src/device/HdcDeviceBackend.cpp:146-202]().
*   **Failure Classification:** Heuristically analyzing command output to identify specific failure modes like `VersionDowngrade` or `SignatureRejected` [src/device/HdcDeviceBackend.h:16-22]().

For details, see [HdcDeviceBackend: Device Communication](#4.1).

**Sources:** [src/device/HdcDeviceBackend.h:24-95](), [src/tests/HdcDeviceBackendTest.cpp:25-160]()

---

### UiAutomationBackend: UI Inspection and Input
The `UiAutomationBackend` provides specialized methods for interacting with the HarmonyOS UI framework. It relies on `hdc shell` commands to dump layout hierarchies and inject input events.

Key capabilities include:
*   **Layout Inspection:** Requesting UI tree dumps and parsing them into searchable `UiAutomationNode` objects.
*   **Input Simulation:** Generating commands for `tap`, `swipe`, and `uinput` text injection [src/controller/DeviceRuntimeController.h:110-115]().
*   **Node Selection:** Matching UI elements based on properties like text, ID, or bounds.

For details, see [UiAutomationBackend: UI Inspection and Input](#4.2).

**Sources:** [src/controller/DeviceRuntimeController.h:59-62](), [src/controller/DeviceRuntimeController.h:108-115]()

---

### DeviceRuntimeController and Workspace UI
The `DeviceRuntimeController` acts as the central coordinator. It maintains the state of the currently selected device and manages the asynchronous execution of runtime operations.

#### The Installation Pipeline
One of the most complex workflows managed by the controller is the installation of third-party or modified HAPs, which often requires re-signing to match the device's UDID.

Installation Workflow Logic
```mermaid
stateDiagram-v2
    [*] --> Idle
    Idle --> Probing : "installPackage(path)"
    Probing --> DirectInstall : "Signature Valid"
    Probing --> RequestResign : "Signature Mismatch"
    RequestResign --> Rewriting : "approveResignInstall()"
    Rewriting --> Signing : "rewriteBundleIdentity()"
    Signing --> SignedInstall : "signCommand()"
    SignedInstall --> Installed
    DirectInstall --> Installed
    Installed --> [*]

    state Probing {
        direction LR
        HdcInstall --> ClassifyError
    }
```
**Sources:** [src/controller/DeviceRuntimeController.h:18-41](), [src/controller/DeviceRuntimeController.cpp:52-81](), [src/controller/DeviceRuntimeController.cpp:100-104]()

#### Runtime Monitoring
The controller supports a "Live View" mode using a high-frequency screenshot and UI layout refresh timer (`startScreenRefresh`) [src/controller/DeviceRuntimeController.h:116-117](). This allows the `DeviceRuntimeWorkspace.qml` to display a real-time representation of the device screen with interactive UI node overlays.

For details, see [DeviceRuntimeController and Workspace UI](#4.3).

**Sources:** [src/controller/DeviceRuntimeController.h:93-96](), [src/ui/qml/ReArk/DeviceRuntimeWorkspace.qml:25-30](), [src/ui/qml/ReArk/DeviceRuntimeWorkspace.qml:127-145]()

---

# Page: HdcDeviceBackend: Device Communication

# HdcDeviceBackend: Device Communication

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/core/CommandRunner.cpp](src/core/CommandRunner.cpp)
- [src/core/CommandRunner.h](src/core/CommandRunner.h)
- [src/device/HdcDeviceBackend.cpp](src/device/HdcDeviceBackend.cpp)
- [src/device/HdcDeviceBackend.h](src/device/HdcDeviceBackend.h)
- [src/tests/HdcDeviceBackendTest.cpp](src/tests/HdcDeviceBackendTest.cpp)

</details>



This page details the `HdcDeviceBackend` class, which is responsible for all communication with HarmonyOS devices via the `hdc` command-line tool. It covers the command construction pipeline, argument handling, specific request types like `listTargetsRequest`, `installRequest`, `startAbilityRequest`, `hilogRequest`, `screenshotCaptureRequest`, `receiveFileRequest`, and `forwardTcpRequest`. Additionally, it explains how `HdcDeviceBackend` classifies installation errors (`HdcInstallFailureKind`), parses mission dumps, and resolves the bundled `hdc` executable.

## Command Construction Pipeline

The `HdcDeviceBackend` class [src/device/HdcDeviceBackend.h:24-24]() provides a set of methods, each corresponding to a specific `hdc` command. These methods construct a `CommandRequest` object [src/core/CommandRunner.h:13-18]() which encapsulates the executable path, arguments, and an optional timeout. The actual execution of these commands is handled by the `CommandRunner` utility [src/core/CommandRunner.h:37-60]().

All `hdc` commands issued by `HdcDeviceBackend` use the `resolvedProgram()` method [src/device/HdcDeviceBackend.cpp:132-135]() to determine the path to the `hdc` executable. This method internally calls `bundledHdcPath()` [src/device/HdcDeviceBackend.cpp:499-502]() to locate the `hdc` executable bundled with ReArk. On Windows, this is `hdc.exe` [src/device/HdcDeviceBackend.cpp:13-14](), and on other OSes, it's `hdc` [src/device/HdcDeviceBackend.cpp:15-17]().

### Target Arguments

Many `hdc` commands require specifying a target device. The `targetArguments()` method [src/device/HdcDeviceBackend.cpp:549-553]() is a helper that constructs the `QStringList` containing `"-t"` and the `targetId` if a `targetId` is provided. This ensures that commands are directed to the correct device.

```cpp
QStringList HdcDeviceBackend::targetArguments(const QString& targetId) const
{
    if (targetId.isEmpty()) {
        return {};
    }
    return { QStringLiteral("-t"), targetId };
}
```
Sources:
* [src/device/HdcDeviceBackend.cpp:132-135]()
* [src/device/HdcDeviceBackend.cpp:549-553]()
* [src/device/HdcDeviceBackend.h:94-94]()

### Diagram: Command Construction Flow

Title: "HdcDeviceBackend Command Construction and Execution Pipeline"

```mermaid
graph TD
    UI["UserActionInUI"] -->|"- e.g., Install HAP -"| BackendCall{"HdcDeviceBackendMethodCall"}
    BackendCall -->|"- installRequest -"| InstallReq["HdcDeviceBackend::installRequest"]
    BackendCall -->|"- listTargetsRequest -"| ListReq["HdcDeviceBackend::listTargetsRequest"]
    InstallReq --> TargetArgs["HdcDeviceBackend::targetArguments"]
    ListReq --> TargetArgs
    TargetArgs -->|"- Returns target-specific args -"| BuildCmd["Construct CommandRequest"]
    BuildCmd --> ResolvedProg["HdcDeviceBackend::resolvedProgram"]
    ResolvedProg --> BundledPath["HdcDeviceBackend::bundledHdcPath"]
    BundledPath -->|"- Returns path to hdc executable -"| BuildCmd
    BuildCmd -->|"- Returns CommandRequest -"| Runner["CommandRunner::run"]
    Runner -->|"- Executes hdc command -"| Device["HarmonyOSDevice"]
```
Sources:
* [src/device/HdcDeviceBackend.cpp:132-135]()
* [src/device/HdcDeviceBackend.cpp:137-143]()
* [src/device/HdcDeviceBackend.cpp:145-160]()
* [src/device/HdcDeviceBackend.cpp:499-502]()
* [src/device/HdcDeviceBackend.cpp:549-553]()
* [src/device/HdcDeviceBackend.h:29-33]()
* [src/device/HdcDeviceBackend.h:94-94]()
* [src/core/CommandRunner.h:13-18]()
* [src/core/CommandRunner.h:46-46]()

## Specific Request Types

`HdcDeviceBackend` provides methods for various `hdc` operations. Each method constructs a `CommandRequest` with appropriate arguments and a default timeout.

### `listTargetsRequest` and `parseTargets`

The `listTargetsRequest()` method [src/device/HdcDeviceBackend.cpp:137-143]() creates a `CommandRequest` to list connected devices using `hdc list targets`.

The `parseTargets()` static method [src/device/HdcDeviceBackend.cpp:504-524]() is responsible for parsing the raw output from `hdc list targets` into a list of `HdcDeviceTarget` structs [src/device/HdcDeviceBackend.h:8-14](). It handles various output formats, including ignoring empty lines and bracketed "Empty" or "No targets" sentinels [src/device/HdcDeviceBackend.cpp:34-43]().

```cpp
// Example of parseTargets usage in tests
const QList<HdcDeviceTarget> targets = HdcDeviceBackend::parseTargets(QStringLiteral(
    "127.0.0.1:5555\tConnected\n"
    "ABCDEF123456 unauthorized\n"
    "Empty\n"));
// ... assertions ...
```
Sources:
* [src/device/HdcDeviceBackend.cpp:34-43]()
* [src/device/HdcDeviceBackend.cpp:137-143]()
* [src/device/HdcDeviceBackend.cpp:504-524]()
* [src/device/HdcDeviceBackend.h:8-14]()
* [src/device/HdcDeviceBackend.h:29-29]()
* [src/device/HdcDeviceBackend.h:82-82]()
* [src/tests/HdcDeviceBackendTest.cpp:25-43]()

### `installRequest`

The `installRequest()` method [src/device/HdcDeviceBackend.cpp:145-160]() generates a `CommandRequest` for installing a HAP package. It uses `hdc install -r <packagePath>` to replace existing packages and ensures the `packagePath` is converted to a native absolute host path [src/device/HdcDeviceBackend.cpp:54-57]().

```cpp
// Example from tests
const CommandRequest installRequest = backend.installRequest(
    QStringLiteral("D:/samples/app with space.hap"),
    QStringLiteral("target-1"));
// Expected arguments: -t target-1 install -r D:\samples\app with space.hap
```
Sources:
* [src/device/HdcDeviceBackend.cpp:54-57]()
* [src/device/HdcDeviceBackend.cpp:145-160]()
* [src/device/HdcDeviceBackend.h:30-33]()
* [src/tests/HdcDeviceBackendTest.cpp:52-64]()

### `uninstallRequest`

The `uninstallRequest()` method [src/device/HdcDeviceBackend.cpp:162-175]() creates a `CommandRequest` for uninstalling a package using `hdc uninstall <bundleName>`. It trims whitespace from the `bundleName` [src/device/HdcDeviceBackend.cpp:169]().

```cpp
// Example from tests
const CommandRequest uninstallRequest = backend.uninstallRequest(
    QStringLiteral(" com.example.app "),
    QStringLiteral("target-1"));
// Expected arguments: -t target-1 uninstall com.example.app
```
Sources:
* [src/device/HdcDeviceBackend.cpp:162-175]()
* [src/device/HdcDeviceBackend.h:34-37]()
* [src/tests/HdcDeviceBackendTest.cpp:76-85]()

### `startAbilityRequest`

The `startAbilityRequest()` method [src/device/HdcDeviceBackend.cpp:177-202]() constructs a `CommandRequest` to start an ability on the device using `hdc shell aa start`. It supports specifying the bundle name, ability name, and module name [src/device/HdcDeviceBackend.cpp:188-195](). The `-W` flag is always included [src/device/HdcDeviceBackend.cpp:196]().

```cpp
// Example from tests
const CommandRequest startRequest = backend.startAbilityRequest(
    QStringLiteral("com.example.app"),
    QStringLiteral("EntryAbility"),
    QStringLiteral("entry"),
    QStringLiteral("target-1"));
// Expected arguments: -t target-1 shell aa start -b com.example.app -a EntryAbility -m entry -W
```
Sources:
* [src/device/HdcDeviceBackend.cpp:177-202]()
* [src/device/HdcDeviceBackend.h:38-43]()
* [src/tests/HdcDeviceBackendTest.cpp:87-105]()

### `hilogRequest`

The `hilogRequest()` method [src/device/HdcDeviceBackend.cpp:222-239]() generates a `CommandRequest` to capture device logs using `hdc shell hilog`. It supports filtering by log level (e.g., "Error", "Debug") [src/device/HdcDeviceBackend.cpp:233-234](), which is normalized by `normalizedHilogLevel()` [src/device/HdcDeviceBackend.cpp:59-89](). The `-x` flag is always included [src/device/HdcDeviceBackend.cpp:232]().

```cpp
// Example from tests for error-level hilog
const CommandRequest errorHilogRequest = backend.hilogRequest(
    QStringLiteral("target-1"),
    QStringLiteral("Error"));
// Expected arguments: -t target-1 shell hilog -x -L E
```
Sources:
* [src/device/HdcDeviceBackend.cpp:59-89]()
* [src/device/HdcDeviceBackend.cpp:222-239]()
* [src/device/HdcDeviceBackend.h:50-52]()
* [src/tests/HdcDeviceBackendTest.cpp:139-151]()

### `screenshotCaptureRequest`

The `screenshotCaptureRequest()` method [src/device/HdcDeviceBackend.cpp:258-272]() creates a `CommandRequest` to capture a screenshot. It uses `hdc shell snapshot_display -f <remotePath>` to save the screenshot on the device, which is then typically pulled using `receiveFileRequest`.

Sources:
* [src/device/HdcDeviceBackend.cpp:258-272]()
* [src/device/HdcDeviceBackend.h:61-64]()

### `receiveFileRequest`

The `receiveFileRequest()` method [src/device/HdcDeviceBackend.cpp:274-289]() generates a `CommandRequest` to pull a file from the device to the host using `hdc file recv <remotePath> <localPath>`. The `localPath` is converted to a native absolute host path [src/device/HdcDeviceBackend.cpp:284]().

Sources:
* [src/device/HdcDeviceBackend.cpp:274-289]()
* [src/device/HdcDeviceBackend.h:65-69]()

### `forwardTcpRequest`

The `forwardTcpRequest()` method [src/device/HdcDeviceBackend.cpp:291-306]() creates a `CommandRequest` to set up TCP port forwarding using `hdc forward tcp:<localPort> tcp:<remotePort>`.

Sources:
* [src/device/HdcDeviceBackend.cpp:291-306]()
* [src/device/HdcDeviceBackend.h:74-78]()

## Output Heuristics for Error Classification (`HdcInstallFailureKind`)

`HdcDeviceBackend` includes static methods to analyze the `CommandResult` output and classify common installation failures. The `HdcInstallFailureKind` enum [src/device/HdcDeviceBackend.h:16-22]() defines the possible failure types.

The `classifyInstallFailure()` method [src/device/HdcDeviceBackend.cpp:469-497]() examines the standard output and error messages for specific keywords to determine the failure kind:
*   **`SignatureRejected`**: Looks for phrases like "signature verification failed", "signature check failed", "signature mismatch" [src/device/HdcDeviceBackend.cpp:476-477]().
*   **`SigningProfileUnauthorized`**: Looks for "signing profile unauthorized", "device not authorized" [src/device/HdcDeviceBackend.cpp:478-479]().
*   **`VersionDowngrade`**: Looks for "downgrade install not allowed", "version downgrade" [src/device/HdcDeviceBackend.cpp:480-481]().
*   **`Other`**: If none of the above, it's classified as `Other` [src/device/HdcDeviceBackend.cpp:483]().

The `installSucceeded()` [src/device/HdcDeviceBackend.cpp:450-454]() and `installOutputReportsFailure()` [src/device/HdcDeviceBackend.cpp:456-467]() methods provide simpler boolean checks for success or general failure.

### Diagram: Install Failure Classification

Title: "HdcDeviceBackend Install Failure Classification Pipeline"

```mermaid
graph TD
    CmdRes["CommandResultFromHdcInstall"] --> ClassifyFn["HdcDeviceBackend::classifyInstallFailure"]
    ClassifyFn --> OutputText["commandOutputText"]
    OutputText --> Folded["Folded Output Lowercase"]
    Folded --> CheckSig{"Contains Signature Error?"}
    CheckSig -->|"- Yes -"| SigKind["HdcInstallFailureKind::SignatureRejected"]
    CheckSig -->|"- No -"| CheckProf{"Contains Profile Unauthorized?"}
    CheckProf -->|"- Yes -"| ProfKind["HdcInstallFailureKind::SigningProfileUnauthorized"]
    CheckProf -->|"- No -"| CheckDowngrade{"Contains Version Downgrade?"}
    CheckDowngrade -->|"- Yes -"| DownKind["HdcInstallFailureKind::VersionDowngrade"]
    CheckDowngrade -->|"- No -"| OtherKind["HdcInstallFailureKind::Other"]
    SigKind --> ReturnKind["Return Failure Kind"]
    ProfKind --> ReturnKind
    DownKind --> ReturnKind
    OtherKind --> ReturnKind
```
Sources:
* [src/device/HdcDeviceBackend.cpp:91-95]()
* [src/device/HdcDeviceBackend.cpp:450-454]()
* [src/device/HdcDeviceBackend.cpp:456-467]()
* [src/device/HdcDeviceBackend.cpp:469-497]()
* [src/device/HdcDeviceBackend.h:16-22]()
* [src/device/HdcDeviceBackend.h:87-87]()

## Mission Dump Parsing

The `missionListRequest()` method [src/device/HdcDeviceBackend.cpp:204-215]() generates a `CommandRequest` to dump active missions using `hdc shell aa dump -l`.

The `missionDumpHasBundleRecord()` [src/device/HdcDeviceBackend.cpp:430-434]() and `missionDumpShowsVisibleBundle()` [src/device/HdcDeviceBackend.cpp:436-448]() static methods parse the output of `aa dump -l` to check for the presence and visibility of a specific bundle.
*   `missionRecordBlocks()` [src/device/HdcDeviceBackend.cpp:97-102]() splits the raw output into individual mission blocks, identified by "abilityrecord id #" [src/device/HdcDeviceBackend.cpp:99]().
*   `missionBlockContainsBundle()` [src/device/HdcDeviceBackend.cpp:104-109]() checks if a given block contains the bundle name in various formats (e.g., "bundle name [%1]", "app name [%1]") [src/device/HdcDeviceBackend.cpp:106-108]().
*   `missionDumpShowsVisibleBundle()` additionally checks for "state [active]" and "visibility [visible]" within the mission block [src/device/HdcDeviceBackend.cpp:442-443]().

Sources:
* [src/device/HdcDeviceBackend.cpp:97-102]()
* [src/device/HdcDeviceBackend.cpp:104-109]()
* [src/device/HdcDeviceBackend.cpp:204-215]()
* [src/device/HdcDeviceBackend.cpp:430-434]()
* [src/device/HdcDeviceBackend.cpp:436-448]()
* [src/device/HdcDeviceBackend.h:44-46]()
* [src/device/HdcDeviceBackend.h:85-86]()
* [src/tests/HdcDeviceBackendTest.cpp:108-117]()

## Bundled `hdc` Executable Resolution

The `HdcDeviceBackend` class is designed to use a `hdc` executable bundled directly with the ReArk application.
*   `bundledHdcPath()` [src/device/HdcDeviceBackend.cpp:499-502]() returns the absolute path to the `hdc` executable.
*   It constructs this path by looking in the `plugin/hdc` directory relative to the application's executable path [src/device/HdcDeviceBackend.cpp:500-501]().
*   The executable name is `hdc.exe` on Windows [src/device/HdcDeviceBackend.cpp:13-14]() and `hdc` on other platforms [src/device/HdcDeviceBackend.cpp:15-17]().
*   Example bundled `hdc.exe` [plugin/hdc/hdc.exe:1-5]().

This bundling ensures that ReArk always uses a compatible version of `hdc` without relying on system-wide installations or environment variables.

Sources:
* [src/device/HdcDeviceBackend.cpp:13-17]()
* [src/device/HdcDeviceBackend.cpp:499-502]()
* [src/device/HdcDeviceBackend.h:80-81]()
* [plugin/hdc/hdc.exe:1-5]()

---

# Page: UiAutomationBackend: UI Inspection and Input

# UiAutomationBackend: UI Inspection and Input

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/device/UiAutomationBackend.cpp](src/device/UiAutomationBackend.cpp)
- [src/device/UiAutomationBackend.h](src/device/UiAutomationBackend.h)
- [src/tests/UiAutomationBackendTest.cpp](src/tests/UiAutomationBackendTest.cpp)

</details>



The `UiAutomationBackend` class provides a specialized interface for interacting with the UI layer of a HarmonyOS device [src/device/UiAutomationBackend.h:49-51](). It leverages the `uitest` and `uinput` system utilities via the `HdcDeviceBackend` to inspect layout hierarchies and simulate user input events like taps, swipes, and keyboard entry.

---

### System Architecture and Data Flow

The backend operates by constructing shell commands that are executed on the target device. It also provides a robust parser for the JSON layout data returned by the device's UI testing framework.

#### Logic to Code Mapping
The following diagram illustrates how natural language UI actions map to specific backend implementation methods and their corresponding device shell commands.

**UI Action to Command Mapping**
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        A["'Show me the UI layout'"]
        B["'Tap the Login button'"]
        C["'Type password into the field'"]
        D["'Swipe up to scroll'"]
    end

    subgraph "CodeEntitySpaceUiAutomationBackend"
        A --> A1["dumpLayoutRequest()"]
        B --> B1["tapRequest()"]
        C --> C1["inputTextAtRequest() / uinputKeyboardTextRequest()"]
        D --> D1["swipeRequest()"]
        
        A1 --> A2["'uitest dumpLayout'"]
        B1 --> B2["'uitest uiInput click'"]
        C1 --> C2["'uitest uiInput inputText' / 'uinput -K'"]
        D1 --> D2["'uitest uiInput swipe'"]
    end

    subgraph "DeviceExecution"
        A2 --> A3["/data/local/tmp/layout.json"]
        B2 --> B3["InputDispatcher"]
        C2 --> B3
        D2 --> B3
    end
```
**Sources:** [src/device/UiAutomationBackend.h:53-88](), [src/tests/UiAutomationBackendTest.cpp:23-87]()

---

### Layout Inspection and Parsing

The primary mechanism for UI inspection is `dumpLayoutRequest`, which generates an HDC command to trigger `uitest dumpLayout` on the device [src/device/UiAutomationBackend.h:53-57](). The resulting JSON file is parsed into a structured representation.

#### UiAutomationNode Structure
Each UI element is represented by the `UiAutomationNode` struct, which captures identity, state, and geometry:
*   **Identity**: `id`, `key`, `text`, `type`, `bundleName` [src/device/UiAutomationBackend.h:15-22]().
*   **State**: `clickable`, `enabled`, `focused`, `visible` [src/device/UiAutomationBackend.h:25-29]().
*   **Geometry**: `bounds` (stored as `QRect`) and a calculated `center()` point [src/device/UiAutomationBackend.h:24-31]().

#### Layout Parsing Pipeline
1.  **JSON Ingestion**: `parseLayout(const QByteArray& json)` initializes the process [src/device/UiAutomationBackend.cpp:90]().
2.  **Recursive Flattening**: The `flattenNode` helper traverses the JSON tree [src/device/UiAutomationBackend.cpp:39-79]().
3.  **Filtering**: Only nodes with a "useful identity" (`!node.text.isEmpty() || !node.originalText.isEmpty() || !node.id.isEmpty() || !node.key.isEmpty() || !node.type.isEmpty() || node.clickable || node.focused || node.scrollable`) are retained to reduce noise [src/device/UiAutomationBackend.cpp:61-71]().
4.  **Coordinate Parsing**: The `parseBounds` function converts string representations matching regex `[\s*(-?\d+)\s*,\s*(-?\d+)\s*]\s*[\s*(-?\d+)\s*,\s*(-?\d+)\s*]` into `QRect` objects [src/device/UiAutomationBackend.cpp:23-37]().

**Sources:** [src/device/UiAutomationBackend.cpp:23-80](), [src/device/UiAutomationBackend.h:12-34]()

---

### UI Selection and Matching

ReArk provides two ways to find nodes within a parsed layout: string-based fuzzy queries and structured `UiNodeSelector` objects [src/device/UiAutomationBackend.h:92-99]().

| Matcher | Description | Implementation |
| :--- | :--- | :--- |
| **Fuzzy Query** | Searches across `text`, `id`, `key`, and `type` fields using case-folded contains logic via `nodeSearchText`. | `findNodes(nodes, query)` [src/device/UiAutomationBackend.cpp:86-98]() |
| **Structured Selector** | Allows precise filtering by `exactText`, `clickable` status, or specific `type`. | `findNodes(nodes, selector)` [src/device/UiAutomationBackend.cpp:136-160]() |

The `nodeMatchesSelector` function implements the logical AND logic for structured selectors, ensuring all provided constraints (like `visible == true` AND `clickable == true`) are met [src/device/UiAutomationBackend.cpp:136-160]().

**Sources:** [src/device/UiAutomationBackend.cpp:86-160](), [src/device/UiAutomationBackend.h:36-47]()

---

### Input Simulation and Argument Escaping

Input simulation involves sending coordinates or text strings to the device. A critical responsibility of the backend is **shell argument escaping** to prevent command injection or shell errors when text contains special characters [src/device/UiAutomationBackend.cpp:100-106]().

#### Input Methods
*   **`tapRequest`**: Simulates a screen click at `(x, y)` [src/device/UiAutomationBackend.h:58-62]().
*   **`inputTextAtRequest`**: Clicks a specific coordinate and then types text [src/device/UiAutomationBackend.h:63-68]().
*   **`uinputKeyboardTextRequest`**: Uses the `uinput` kernel-level interface to inject raw keyboard events, useful for system-wide input [src/device/UiAutomationBackend.h:73-76]().
*   **`swipeRequest`**: Moves from one point to another at a specified velocity [src/device/UiAutomationBackend.h:81-88]().

#### Safety and Escaping
The `quoteRemoteShellArgument` function ensures that strings containing quotes, newlines, or shell metacharacters are safely wrapped. For example, a single quote `'` is replaced with `'\''` to escape it within a single-quoted shell string [src/device/UiAutomationBackend.cpp:100-106]().

**Input Escaping Flow**
```mermaid
graph LR
    subgraph "InputProcessing"
        Raw["RawText: u}'\"xJ"]
        Escape["quoteRemoteShellArgument()"]
        Cmd["CommandConstruction"]
    end

    subgraph "HDCShellExecution"
        HDC["hdc shell uitest ..."]
    end

    Raw --> Escape
    Escape -->|"Wrapped in ''"| Cmd
    Cmd --> HDC
```
**Sources:** [src/device/UiAutomationBackend.cpp:100-111](), [src/tests/UiAutomationBackendTest.cpp:66-87]()

---

### Controller Integration

The `DeviceRuntimeController` acts as the high-level orchestrator for these backend operations, managing UI inspection and interaction workflows [src/controller/DeviceRuntimeController.h:88-92]().

*   **Async Operations**: Methods invoke the backend and handle the resulting `CommandRequest` structures [src/controller/DeviceRuntimeController.h:109-115]().
*   **Coordinate Mapping**: The UI workspace utilizes the `bounds` data from `UiAutomationNode` to render interactive bounding boxes and touch overlays over device screenshots [src/ui/qml/ReArk/DeviceRuntimeWorkspace.qml:20-30]().

**Sources:** [src/controller/DeviceRuntimeController.h:88-115](), [src/ui/qml/ReArk/DeviceRuntimeWorkspace.qml:20-30]()

---

# Page: DeviceRuntimeController and Workspace UI

# DeviceRuntimeController and Workspace UI

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [resources/icons/fontawesome/arrow-left.svg](resources/icons/fontawesome/arrow-left.svg)
- [resources/icons/runtime-arrow-left.svg](resources/icons/runtime-arrow-left.svg)
- [resources/icons/runtime-copy.svg](resources/icons/runtime-copy.svg)
- [resources/icons/runtime-terminal.svg](resources/icons/runtime-terminal.svg)
- [src/controller/DeviceRuntimeController.cpp](src/controller/DeviceRuntimeController.cpp)
- [src/controller/DeviceRuntimeController.h](src/controller/DeviceRuntimeController.h)
- [src/tests/DeviceRuntimeControllerTest.cpp](src/tests/DeviceRuntimeControllerTest.cpp)
- [src/ui/qml/ReArk/DeviceRuntimeWorkspace.qml](src/ui/qml/ReArk/DeviceRuntimeWorkspace.qml)
- [src/ui/qml/ReArk/Icon.qml](src/ui/qml/ReArk/Icon.qml)

</details>



The **DeviceRuntimeController** and **DeviceRuntimeWorkspace** subsystem manages the live interaction layer between ReArk and connected HarmonyOS NEXT (or Android) devices. It bridges static analysis insights with dynamic device operations, providing automated package installation with auto-resigning, UI inspection, input simulation, live screen monitoring, and a rich QML workspace interface.

Sources: `[src/controller/DeviceRuntimeController.h:1-43]`, `[src/ui/qml/ReArk/DeviceRuntimeWorkspace.qml:1-10]`

---

## DeviceRuntimeController Architecture

`DeviceRuntimeController` `[src/controller/DeviceRuntimeController.h:43-67]` serves as the primary C++ controller exposed to QML via properties and invokable methods. It manages device enumeration, installation workflows, runtime property inspection (memory, storage, resolution), and automation requests.

### Core Backends and State Enums
The controller coordinates two backend engines:
1. **`HdcDeviceBackend`** `[src/controller/DeviceRuntimeController.h:5]` — Constructs and executes HarmonyOS Device Connector (HDC) commands for device communication, shell execution, logcat/hilog capture, and file transfers.
2. **`UiAutomationBackend`** `[src/controller/DeviceRuntimeController.h:6]` — Handles UI layout inspection, coordinate mapping, and input simulation.

Operation states are strictly governed by `DeviceInstallStatus` and `DeviceInstallError` enums:
* **`DeviceInstallStatus`** `[src/controller/DeviceRuntimeController.h:18-26]`: Tracks installation milestones including `None`, `Installed`, `SignedInstalled`, `SignedRewrittenInstalled`, `RequiresSignatureApproval`, `RequiresAuthorizedSigningProfile`, and `RequiresDowngradeRecovery`.
* **`DeviceInstallError`** `[src/controller/DeviceRuntimeController.h:28-41]`: Classifies installation failures such as `InstallFailed`, `SignatureRejectedWithoutSigning`, `BundleRewriteFailed`, `SigningFailed`, `InstallVersionDowngrade`, and `UninstallFailed`.

Constants governing background operations include `kMinScreenRefreshIntervalMs` (500ms) and `kMaxScreenRefreshIntervalMs` (10000ms) `[src/controller/DeviceRuntimeController.cpp:35-36]`.

```mermaid
graph TD
    subgraph "C++ Code Entity Space"
        DRC["DeviceRuntimeController"]
        HDB["HdcDeviceBackend"]
        UAB["UiAutomationBackend"]
        CR["CommandRunner"]
    end

    subgraph "Device Target"
        HDC["HDC Daemon"]
        UAS["UI Automation Service"]
    end

    DRC -->|"refreshDevices() readDeviceParam()"| HDB
    HDB -->|"runBlocking()"| CR
    CR -->|"hdc shell / param get"| HDC
    DRC -->|"captureUiSnapshot() tapUiNode()"| UAB
    UAB -->|"dumpLayoutRequest()"| UAS
```
Sources: `[src/controller/DeviceRuntimeController.h:43-67]`, `[src/controller/DeviceRuntimeController.cpp:33-138]`, `[src/tests/DeviceRuntimeControllerTest.cpp:1-97]`

---

## Installation Workflow and Auto-Resign Pipeline

When a package is selected for deployment via `installPackage(packagePath)` `[src/controller/DeviceRuntimeController.h:100]`, ReArk executes a multi-stage validation and installation pipeline designed to overcome strict HarmonyOS package verification rules.

### Pipeline Execution Flow
1. **Initial Deployment Attempt**: The controller attempts a direct install using `HdcDeviceBackend::installRequest`.
2. **Signature Failure Detection**: If the device rejects the package due to signature mismatch or missing enterprise profile authorization, the operation pauses and emits `resignInstallConfirmationRequested` `[src/controller/DeviceRuntimeController.h:138]`.
3. **Approval / Rejection**: User interaction triggers either `approveResignInstall()` or `rejectResignInstall()` `[src/controller/DeviceRuntimeController.h:101-102]`.
4. **Auto-Resign Pipeline**: Upon approval, `HarmonyPackageRewriter` rewrites bundle identity metadata `[src/controller/DeviceRuntimeController.cpp:4]`, and `HarmonyHapSigner` signs the package with authorized material `[src/controller/DeviceRuntimeController.cpp:5]`.
5. **Downgrade Recovery**: If `DeviceInstallError::InstallVersionDowngrade` `[src/controller/DeviceRuntimeController.h:37]` is encountered (target package version is lower than the installed version), the controller requests downgrade recovery confirmation (`approveDowngradeRecovery()` `[src/controller/DeviceRuntimeController.h:103]`), uninstalling the conflicting package prior to re-installation.

```mermaid
graph TD
    subgraph "Installation Pipeline"
        IP["installPackage(packagePath)"] --> IC["HdcDeviceBackend::installRequest"]
        IC -->|"Succeeded"| OK["Installed successfully"]
        IC -->|"Signature Error"| RC["emit resignInstallConfirmationRequested"]
        RC --> AP["approveResignInstall()"]
        AP --> RW["HarmonyPackageRewriter::rewriteBundleIdentity"]
        RW --> SG["HarmonyHapSigner::signCommand"]
        SG --> SI["Signed Install via HdcDeviceBackend"]
        SI -->|"Downgrade Error"| DR["emit installDowngradeRecoveryConfirmationRequested"]
        DR --> AD["approveDowngradeRecovery()"]
        AD --> UN["Uninstall existing bundle"]
        UN --> SI
    end
```
Sources: `[src/controller/DeviceRuntimeController.h:18-41]`, `[src/controller/DeviceRuntimeController.h:100-104]`, `[src/controller/DeviceRuntimeController.cpp:3-6]`

---

## Device Interaction, Automation, and Screen Refresh

Once an application is running, `DeviceRuntimeController` exposes robust automation and telemetry capabilities.

### Key Invokable Methods
* **Launch & Control**: `startAbility(bundleName, abilityName)` `[src/controller/DeviceRuntimeController.h:105]` launches specific HarmonyOS application abilities.
* **Logging**: `readHilog(filter, level, maxLines)` `[src/controller/DeviceRuntimeController.h:106]` pulls real-time application and system logs.
* **UI Inspection**: `captureUiSnapshot(bundleName)` and `refreshUiLayout(bundleName)` `[src/controller/DeviceRuntimeController.h:108-109]` fetch accessibility tree hierarchies into `uiNodes` and `filteredUiNodes` `[src/controller/DeviceRuntimeController.h:59-60]`.
* **Input Simulation**: Supports `tapUi(x, y)`, `tapUiNode(nodeIndex)`, `inputUiTextAt(x, y, text)`, `inputFocusedUiText(text)`, `pressDeviceKey(key)`, and `swipeDevice(...)` `[src/controller/DeviceRuntimeController.h:110-115]`.
* **Screen Refresh Timer**: `startScreenRefresh(intervalMs)` and `stopScreenRefresh()` `[src/controller/DeviceRuntimeController.h:116-117]` manage an automated polling loop (`captureAutoRefreshFrame()` `[src/controller/DeviceRuntimeController.cpp:154]`) that retrieves screenshots at intervals bounded by `kMinScreenRefreshIntervalMs` and `kMaxScreenRefreshIntervalMs`.

```mermaid
graph TD
    subgraph "Automation & Input Pipeline"
        M1["tapUi(x, y) / tapUiNode(nodeIndex)"] --> UAB1["UiAutomationBackend::tapRequest"]
        M2["inputUiTextAt(x, y, text)"] --> UAB2["UiAutomationBackend::inputTextAtRequest"]
        M3["captureScreenshot()"] --> HDB1["HdcDeviceBackend::screenshotCaptureRequest"]
        M4["startScreenRefresh(intervalMs)"] --> QTimer["QTimer Polling Loop"]
        QTimer --> M3
    end
```
Sources: `[src/controller/DeviceRuntimeController.h:105-117]`, `[src/controller/DeviceRuntimeController.cpp:35-36]`, `[src/tests/DeviceRuntimeControllerTest.cpp:57-96]`

---

## Temporary File Management

Runtime operations generate transient artifacts such as screenshot captures, intermediate decompressed HAPs, and signed package binaries. 
* **Storage**: Managed securely inside `QTemporaryDir` instances `[src/controller/DeviceRuntimeController.cpp:23]`.
* **Cleanup Policy**: Stale temporary files exceeding `kStaleTemporaryFileMaxAgeHours` (24 hours) are systematically purged to prevent host disk exhaustion `[src/controller/DeviceRuntimeController.cpp:37]`.

Sources: `[src/controller/DeviceRuntimeController.cpp:23]`, `[src/controller/DeviceRuntimeController.cpp:37]`

---

## DeviceRuntimeWorkspace QML UI and Runtime Icon Set

The `DeviceRuntimeWorkspace.qml` `[src/ui/qml/ReArk/DeviceRuntimeWorkspace.qml:6]` presentation layer renders the connected device interface.

### Workspace Layout Features
* **Device Selector Sidebar**: Lists connected HDC targets, allowing dynamic switching and status inspection `[src/ui/qml/ReArk/DeviceRuntimeWorkspace.qml:163-165]`.
* **Runtime Stage & Coordinate Overlay**: Renders live device screenshots with an interactive coordinate overlay mapping UI node bounds (`filteredUiNodes`) for visual debugging.
* **Evidence Tabs**: Bottom panel with three inspection modes:
  1. **Commands**: Displays the raw HDC command execution log (`commandLog`) `[src/ui/qml/ReArk/DeviceRuntimeWorkspace.qml:26]`.
  2. **Hilog**: Real-time structured system logs (`hilogText`) `[src/ui/qml/ReArk/DeviceRuntimeWorkspace.qml:27]`.
  3. **UI Inspector**: Searchable tree view of layout nodes (`filteredUiNodes`) `[src/ui/qml/ReArk/DeviceRuntimeWorkspace.qml:25]`.
* **Responsive Breakpoints**: Adapts layout metrics based on window widths (`runtimeInspectorMinWidth`, `runtimeInspectorMidBreakpoint`, `runtimeInspectorWideBreakpoint`) `[src/ui/qml/ReArk/DeviceRuntimeWorkspace.qml:48-61]`.

### Runtime Icon Set
Custom runtime iconography is resolved via `Icon.qml` `[src/ui/qml/ReArk/Icon.qml:34-75]`, providing specialized vectors for runtime toolbars and actions:
* Navigation & Control: `runtime-arrow-left`, `runtime-home`, `runtime-refresh-cw`, `runtime-rotate-ccw`
* Editing & Inspection: `runtime-copy`, `runtime-scan`, `runtime-search`, `runtime-terminal`
* Package & Layout Management: `runtime-package`, `runtime-grid`, `runtime-fit`, `runtime-plus`, `runtime-minus`, `runtime-more`

Sources: `[src/ui/qml/ReArk/DeviceRuntimeWorkspace.qml:1-2755]`, `[src/ui/qml/ReArk/Icon.qml:34-75]`

---

# Page: HAP Signing and Package Rewriting

# HAPSigning and Package Rewriting

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/device/HarmonyPackageRewriter.cpp](src/device/HarmonyPackageRewriter.cpp)
- [src/device/HarmonyPackageRewriter.h](src/device/HarmonyPackageRewriter.h)
- [src/signing/HarmonyHapSigner.cpp](src/signing/HarmonyHapSigner.cpp)
- [src/signing/HarmonyHapSigner.h](src/signing/HarmonyHapSigner.h)
- [src/tests/HarmonyHapSignerTest.cpp](src/tests/HarmonyHapSignerTest.cpp)
- [src/tests/HarmonyPackageRewriterTest.cpp](src/tests/HarmonyPackageRewriterTest.cpp)
- [src/tests/InstallSamplesSmokeTest.cpp](src/tests/InstallSamplesSmokeTest.cpp)
- [src/tests/RunInstallSamplesSmoke.ps1](src/tests/RunInstallSamplesSmoke.ps1)

</details>



The signing and package modification subsystem provides the core infrastructure for altering HarmonyOS application identities and binary strings. This capability is essential for bypassing signature verification, enabling debugging on unauthorized devices, and performing "verifier patching" during security analysis.

## Overview of the Rewriting Pipeline

ReArk implements a comprehensive **Unpack → Patch → Repack → Sign** lifecycle. This allows a user to take a production HAP/APP, modify its `bundleName` or internal ABC strings, and produce a new package that can be installed on a development device using a personal or debug certificate.

### System Interaction Diagram

The following diagram illustrates how the different entities interact during a typical package modification workflow.

"Package Modification Workflow"
```mermaid
sequenceDiagram
    participant UI as "SigningController / QML"
    participant RW as "HarmonyPackageRewriter"
    participant SG as "HarmonyHapSigner"
    participant CR as "CommandRunner (External Tools)"

    UI->>RW: rewriteBundleIdentity(request)
    activate RW
    Note over RW: Unpack HAP to Temp Dir
    RW->>RW: Patch module.json & pack.info
    RW->>RW: Patch ABC Identity Strings
    RW->>SG: packCommand(packingRequest)
    SG-->>RW: Return CommandRequest (app_packing_tool.jar)
    RW->>CR: Execute Packing
    CR-->>RW: CommandResult (Repacked HAP)
    deactivate RW
    RW-->>UI: HarmonyBundleRewriteResult

    UI->>SG: signCommand(signingRequest)
    activate SG
    SG-->>UI: Return CommandRequest (hap-sign-tool.jar)
    deactivate SG
    UI->>CR: Execute Signing
    CR-->>UI: CommandResult (Signed HAP)
```

**Sources:**
- `HarmonyPackageRewriter::rewriteBundleIdentity` [src/device/HarmonyPackageRewriter.cpp:62-63]()
- `HarmonyHapSigner::packCommand` [src/signing/HarmonyHapSigner.cpp:136-178]()
- `HarmonyHapSigner::signCommand` [src/signing/HarmonyHapSigner.cpp:91-134]()

---

## HarmonyHapSigner: Signing and Packing

The `HarmonyHapSigner` class serves as a command factory for the official HarmonyOS SDK tools. It abstracts the complexities of Java runtime resolution and command-line argument construction for `hap-sign-tool.jar` and `app_packing_tool.jar`.

Key responsibilities include:
*   **Java Resolution:** Locating a suitable Java runtime via bundled plugins, `JAVA_HOME`, or the system `PATH` [src/signing/HarmonyHapSigner.cpp:201-202]().
*   **Security:** Redacting sensitive passwords (`-keystorePwd`, `-keyPwd`) from logs and result summaries to prevent accidental exposure [src/signing/HarmonyHapSigner.cpp:56-78]().
*   **Command Construction:** Building `HarmonyHapSigningRequest` and `HarmonyHapPackingRequest` objects into executable `CommandRequest` structures [src/signing/HarmonyHapSigner.h:8-30]().

For details on tool resolution and command flags, see [HarmonyHapSigner: Signing and Packing](#5.1).

**Sources:**
- `HarmonyHapSigner` Class [src/signing/HarmonyHapSigner.h:32-43]()
- `HarmonyHapSigningRequest` Struct [src/signing/HarmonyHapSigner.h:8-22]()
- `redactedArguments` Function [src/signing/HarmonyHapSigner.cpp:56-67]()

---

## HarmonyPackageRewriter: Bundle Identity and ABC String Patching

`HarmonyPackageRewriter` handles the structural modification of HarmonyOS packages. It performs deep patching of both metadata and binary files to ensure consistency after an identity change.

*   **Bundle Identity Patching:** Modifies `module.json`, `pack.info`, and `pkgcontextinfo.json` while simultaneously updating the bundle name stored within `.abc` files to prevent runtime mismatches [src/device/HarmonyPackageRewriter.cpp:42-48]().
*   **ABC String Rewriting:** Supports `rewriteAbcString`, which allows for in-place replacement of strings within the Ark Bytecode (ABC) files. This is often used to change API endpoints, encryption keys, or logic flags [src/device/HarmonyPackageRewriter.h:64-65]().
*   **Safety:** Implements `safeOutputPath` to prevent directory traversal attacks during the unpacking phase [src/device/HarmonyPackageRewriter.cpp:92-108]().

For details on the ABC patching logic and JSON metadata updates, see [HarmonyPackageRewriter: Bundle Identity and ABC String Patching](#5.2).

**Sources:**
- `HarmonyPackageRewriter` Class [src/device/HarmonyPackageRewriter.h:60-66]()
- `HarmonyBundleRewriteRequest` Struct [src/device/HarmonyPackageRewriter.h:10-23]()
- `patchKindName` Mapping [src/device/HarmonyPackageRewriter.cpp:66-80]()

---

## SigningController and Signing Settings

The `SigningController` acts as the bridge between the UI and the underlying signing/rewriting logic. It manages the user's signing materials and provides feedback on the validity of the configuration.

*   **Material Inspection:** Uses `SigningMaterialInspector` to validate `.p12` keystores, `.p7b` profiles, and `.cer` certificates, ensuring they are not expired and are authorized for the target device's UDID [src/tests/HarmonyHapSignerTest.cpp:138-160]().
*   **Persistence:** Manages `SigningSettings` to store paths and aliases across application sessions.
*   **UI Feedback:** Provides status summaries to the `SettingsPage`, indicating whether the current configuration is "Ready" or "Incomplete".

For details on material validation and the QML interface, see [SigningController and Signing Settings](#5.3).

**Sources:**
- `SigningSettings` Integration [src/tests/InstallSamplesSmokeTest.cpp:2]()
- `SigningMaterialInspector` Usage [src/tests/HarmonyHapSignerTest.cpp:2]()

---

## Testing and Verification

The subsystem includes a robust suite of tests to ensure that repacked and resigned HAPs remain valid and installable.

| Test Component | Purpose |
| :--- | :--- |
| `HarmonyHapSignerTest` | Validates command-line generation and password redaction [src/tests/HarmonyHapSignerTest.cpp:1-137](). |
| `HarmonyPackageRewriterTest` | Tests ABC string patching and bundle identity modification using sample HAPs [src/tests/HarmonyPackageRewriterTest.cpp:1-92](). |
| `InstallSamplesSmokeTest` | An end-to-end integration test that rewrites, signs, and installs packages on a physical device [src/tests/InstallSamplesSmokeTest.cpp:1-105](). |
| `RunInstallSamplesSmoke.ps1` | A PowerShell driver for running large-scale installation smoke tests [src/tests/RunInstallSamplesSmoke.ps1:1-18](). |

**Sources:**
- `reark_harmony_package_rewriter_test` Entry [src/tests/HarmonyPackageRewriterTest.cpp:48-55]()
- `InstallSamplesSmokeTest` Logic [src/tests/InstallSamplesSmokeTest.cpp:87-105]()

---

# Page: HarmonyHapSigner: Signing and Packing

# HarmonyHapSigner: Signing and Packing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [plugin/harmony-tools/lib/app_packing_tool.jar](plugin/harmony-tools/lib/app_packing_tool.jar)
- [plugin/harmony-tools/lib/hap-sign-tool.jar](plugin/harmony-tools/lib/hap-sign-tool.jar)
- [plugin/hdc/hdc.exe](plugin/hdc/hdc.exe)
- [plugin/hdc/libusb_shared.dll](plugin/hdc/libusb_shared.dll)
- [resources/icons/eye-off.svg](resources/icons/eye-off.svg)
- [resources/icons/eye.svg](resources/icons/eye.svg)
- [samples/shctf.app](samples/shctf.app)
- [src/signing/HarmonyHapSigner.cpp](src/signing/HarmonyHapSigner.cpp)
- [src/signing/HarmonyHapSigner.h](src/signing/HarmonyHapSigner.h)
- [src/tests/HarmonyHapSignerTest.cpp](src/tests/HarmonyHapSignerTest.cpp)
- [src/tests/InstallSamplesSmokeTest.cpp](src/tests/InstallSamplesSmokeTest.cpp)
- [src/tests/RunInstallSamplesSmoke.ps1](src/tests/RunInstallSamplesSmoke.ps1)

</details>



The `HarmonyHapSigner` class provides the core logic for interacting with official HarmonyOS SDK tools to repack and resign HAP (Harmony Ability Package) files. It serves as a command factory that constructs execution requests for `hap-sign-tool.jar` and `app_packing_tool.jar`, ensuring correct argument formatting, Java runtime resolution, and security through log redaction.

## System Architecture and Data Flow

The signing and packing process bridges ReArk's internal request structures to external Java-based CLI tools.

### Natural Language to Code Entity Space

| System Concept | Code Entity | File Reference |
|:---|:---|:---|
| **Signing Request** | `HarmonyHapSigningRequest` | [src/signing/HarmonyHapSigner.h:8-22]() |
| **Packing Request** | `HarmonyHapPackingRequest` | [src/signing/HarmonyHapSigner.h:24-30]() |
| **Sign Tool** | `hap-sign-tool.jar` | [src/signing/HarmonyHapSigner.cpp:188-188]() |
| **Packing Tool** | `app_packing_tool.jar` | [src/signing/HarmonyHapSigner.cpp:199-199]() |
| **Java Resolver** | `resolvedJavaProgram()` | [src/signing/HarmonyHapSigner.cpp:40-40]() |
| **Command Runner** | `CommandRequest` | [src/core/CommandRunner.h]() |

### Command Construction Flow

The following diagram illustrates how a signing request is transformed into an executable command.

```mermaid
graph TD
    subgraph "Input Space"
        Request["HarmonyHapSigningRequest"]
    end

    subgraph "HarmonyHapSigner Logic"
        SignCmd["signCommand"]
        ResolveJava["resolvedJavaProgram"]
        CleanPath["cleanFilePath"]
        Redact["redactedArguments"]
    end

    subgraph "Execution Space"
        CmdReq["CommandRequest"]
        HapSignTool["hap-sign-tool.jar"]
    end

    Request --> SignCmd
    SignCmd --> ResolveJava
    SignCmd --> CleanPath
    SignCmd --> CmdReq
    CmdReq -- "executes" --> HapSignTool
    CmdReq -- "logged via" --> Redact
```
Sources: [src/signing/HarmonyHapSigner.cpp:91-134](), [src/signing/HarmonyHapSigner.h:32-43]()

## Request Structures (`HarmonyHapSigningRequest` and `HarmonyHapPackingRequest`)

Inputs for signing and packing operations are defined via plain data structures encapsulating parameters needed by the respective Java JAR utilities.

### `HarmonyHapSigningRequest`
Configures local app signing parameters:
* `javaProgram`: Custom Java executable override [src/signing/HarmonyHapSigner.h:9]()
* `signToolPath`: Absolute or relative path to `hap-sign-tool.jar` [src/signing/HarmonyHapSigner.h:10]()
* `keystorePath`, `keystorePassword`, `keyAlias`, `keyPassword`: Keystore credentials [src/signing/HarmonyHapSigner.h:11-14]()
* `profilePath`, `certificatePath`: Provisioning profile (`.p7b`) and app certificate (`.cer`) [src/signing/HarmonyHapSigner.h:15-16]()
* `inputHapPath`, `outputHapPath`: Source unsigned HAP and destination signed HAP [src/signing/HarmonyHapSigner.h:17-18]()
* `signAlgorithm`: Defaults to `SHA256withECDSA` [src/signing/HarmonyHapSigner.h:19]()
* `compatibleVersion`: Target HarmonyOS API compatibility version [src/signing/HarmonyHapSigner.h:20]()
* `timeoutMs`: Process execution timeout in milliseconds (default `120000`) [src/signing/HarmonyHapSigner.h:21]()

### `HarmonyHapPackingRequest`
Configures application packing parameters:
* `javaProgram`: Custom Java executable override [src/signing/HarmonyHapSigner.h:25]()
* `packingToolPath`: Path to `app_packing_tool.jar` [src/signing/HarmonyHapSigner.h:26]()
* `unpackedDirectory`: Root directory of unpacked HAP contents [src/signing/HarmonyHapSigner.h:27]()
* `outputHapPath`: Destination packaged HAP file [src/signing/HarmonyHapSigner.h:28]()
* `timeoutMs`: Process execution timeout (default `120000`) [src/signing/HarmonyHapSigner.h:29]()

Sources: [src/signing/HarmonyHapSigner.h:8-30]()

## Key Functions and Implementation

### Signing Command Construction
The `signCommand` function translates a `HarmonyHapSigningRequest` into a `CommandRequest` for `hap-sign-tool.jar` [src/signing/HarmonyHapSigner.cpp:91-134](). It defaults the signing algorithm to `SHA256withECDSA` if not specified [src/signing/HarmonyHapSigner.cpp:93-95](). 

Key arguments handled include:
* `-mode localSign`: Enforces local signing instead of remote [src/signing/HarmonyHapSigner.cpp:102-102]().
* `-keystoreFile` / `-keystorePwd`: Credentials for the `.p12` keystore [src/signing/HarmonyHapSigner.cpp:103-106]().
* `-profileFile`: Path to the `.p7b` provisioning profile [src/signing/HarmonyHapSigner.cpp:115-116]().
* `-appCertFile`: Path to the `.cer` certificate [src/signing/HarmonyHapSigner.cpp:117-118]().

### Packing Command Construction
The `packCommand` function targets `app_packing_tool.jar` to assemble an unpacked directory back into a HAP file [src/signing/HarmonyHapSigner.cpp:136-178](). It automatically resolves standard HarmonyOS project structure paths relative to the `unpackedDirectory`:
* `module.json` [src/signing/HarmonyHapSigner.cpp:145-145]()
* `ets` source directory [src/signing/HarmonyHapSigner.cpp:147-147]()
* `resources.index` [src/signing/HarmonyHapSigner.cpp:155-155]()

It also checks for optional components like `pkgContextInfo.json` and `hnp` (Native Package) directories before adding them to the command [src/signing/HarmonyHapSigner.cpp:162-169]().

Sources: [src/signing/HarmonyHapSigner.cpp:91-178]()

## Java Runtime and Tool Resolution

ReArk resolves required external tooling and runtimes with built-in fallbacks:
1. **Bundled Tools**: Tool paths are resolved relative to the application directory under `plugin/harmony-tools/lib/hap-sign-tool.jar` and `app_packing_tool.jar` [src/signing/HarmonyHapSigner.cpp:180-200]().
2. **Java Program Resolution**: `resolvedJavaProgram()` resolves the Java runtime binary (`java.exe` on Windows, `java` on POSIX systems) by checking environment configurations (`JAVA_HOME`) and system `PATH` [src/signing/HarmonyHapSigner.cpp:11-18, 127-130, 171-174]().
3. **Path Cleaning**: All paths are normalized via `cleanFilePath()` to maintain OS-agnostic separators [src/signing/HarmonyHapSigner.cpp:20-23]().

Sources: [src/signing/HarmonyHapSigner.cpp:11-37](), [src/signing/HarmonyHapSigner.cpp:180-202]()

## Security and Logging

To prevent sensitive credentials from leaking into application logs or terminal history, `HarmonyHapSigner` implements mandatory log redaction.

### Password Redaction
The `redactedArguments` helper scans the argument list for `-keystorePwd` and `-keyPwd` flags. When found, the subsequent value is replaced with `<redacted>` [src/signing/HarmonyHapSigner.cpp:56-67](). `resultSummary()` formats process results while ensuring redacted arguments remain hidden [src/tests/HarmonyHapSignerTest.cpp:127-136]().

Sources: [src/signing/HarmonyHapSigner.cpp:56-78](), [src/tests/HarmonyHapSignerTest.cpp:127-136]()

## Testing Suite

The signing subsystem is validated via unit tests and end-to-end integration smoke tests.

### Unit Tests (`HarmonyHapSignerTest`)
Verifies argument serialization, path resolutions, and credential redaction:
* **Command Verification**: Asserts that `signCommand` and `packCommand` produce correct `-jar` paths and flags [src/tests/HarmonyHapSignerTest.cpp:57-118]().
* **Redaction Test**: Ensures `resultSummary` replaces sensitive password fields with `<redacted>` [src/tests/HarmonyHapSignerTest.cpp:127-136]().

### Smoke Tests (`InstallSamplesSmokeTest` & `RunInstallSamplesSmoke.ps1`)
A full-loop integration test script (`RunInstallSamplesSmoke.ps1`) invoking `reark_install_samples_smoke_test.exe` to perform end-to-end device deployment [src/tests/RunInstallSamplesSmoke.ps1:39-43]():
1. Reads sample HAP/APP bundles [src/tests/InstallSamplesSmokeTest.cpp:28-45]().
2. Rewrites identity and packs via `HarmonyPackageRewriter` [src/tests/InstallSamplesSmokeTest.cpp:3]().
3. Signs packages using `HarmonyHapSigner` [src/tests/InstallSamplesSmokeTest.cpp:5]().
4. Installs and tests deployment status via `HdcDeviceBackend` [src/tests/InstallSamplesSmokeTest.cpp:4]().

Sources: [src/tests/HarmonyHapSignerTest.cpp:29-136](), [src/tests/InstallSamplesSmokeTest.cpp:1-45](), [src/tests/RunInstallSamplesSmoke.ps1:39-164]()

---

# Page: HarmonyPackageRewriter: Bundle Identity and ABC String Patching

# HarmonyPackageRewriter: Bundle Identity and ABC String Patching

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/device/HarmonyPackageRewriter.cpp](src/device/HarmonyPackageRewriter.cpp)
- [src/device/HarmonyPackageRewriter.h](src/device/HarmonyPackageRewriter.h)
- [src/device/InstallablePackageResolver.cpp](src/device/InstallablePackageResolver.cpp)
- [src/device/InstallablePackageResolver.h](src/device/InstallablePackageResolver.h)
- [src/tests/HarmonyPackageRewriterTest.cpp](src/tests/HarmonyPackageRewriterTest.cpp)

</details>



The `HarmonyPackageRewriter` class provides a high-level API for modifying HarmonyOS Ability Packages (HAP) at the binary and metadata levels [src/device/HarmonyPackageRewriter.h:60-66](). It enables two primary workflows: rewriting the bundle identity (for resign-and-install bypasses) and patching string literals within Ark Bytecode (ABC) files [src/device/HarmonyPackageRewriter.cpp:62-65](). These operations are essential for bypass techniques, such as modifying a package's `bundleName` to match a developer-provisioned profile or altering runtime logic by patching hardcoded strings.

### Package Rewriting Pipeline

The rewriting process follows a structured pipeline: unpacking the source HAP, applying modifications to specific files, and repacking the modified contents into a new HAP using the official HarmonyOS packing tools [src/device/HarmonyPackageRewriter.cpp:62-65]().

#### Bundle Identity Rewriting
The `rewriteBundleIdentity` function manages the modification of package metadata [src/device/HarmonyPackageRewriter.cpp:62-63](). This is typically used to change the `bundleName`, adjust API versions, or strip permissions [src/device/HarmonyPackageRewriter.h:13-18]().

| Step | Action | Description | Code Reference |
| :--- | :--- | :--- | :--- |
| **1. Unpack** | `hyle::hap::unpack` | The HAP is extracted into a temporary directory. | `src/device/HarmonyPackageRewriter.cpp` |
| **2. Metadata Patching** | JSON modification | Files like `module.json`, `pack.info`, and `pkgcontextinfo.json` are parsed and updated with the new `bundleName` or API levels. | [src/device/HarmonyPackageRewriter.cpp:42-48]() |
| **3. ABC Identity Patching** | `abc_patch_report` | If the `bundleName` is changed, all `.abc` files are scanned to update internal references to the bundle identity. | [src/device/HarmonyPackageRewriter.cpp:37-40]() |
| **4. Repack** | `app_packing_tool.jar` | The modified directory is repacked into a new HAP using the provided Java packing tool. | [src/device/HarmonyPackageRewriter.h:20-22]() |

#### ABC String Patching
The `rewriteAbcString` function allows for targeted modification of strings within the Ark Bytecode [src/device/HarmonyPackageRewriter.cpp:64-65](). This supports two modes:
1.  **In-place Modification**: Replaces a string with a new value of the same or shorter length.
2.  **Structural Modification**: Rebuilds parts of the ABC file to accommodate longer strings, updating the necessary offsets and checksums via `hyle::hap::abc_checksum` [src/device/HarmonyPackageRewriter.cpp:5-6]().

Sources: [src/device/HarmonyPackageRewriter.h:10-66](), [src/device/HarmonyPackageRewriter.cpp:37-65]()

### Data Flow: Identity Rewriting

The following diagram illustrates the data flow from a `HarmonyBundleRewriteRequest` through the various patching stages to the final `HarmonyBundleRewriteResult` using code-level identifiers.

**Identity Rewriting Data Flow**
```mermaid
graph TD
    subgraph "InputSpace"
        Request["HarmonyBundleRewriteRequest"]
    end

    subgraph "HarmonyPackageRewriter"
        Unpack["hyle::hap::unpack()"]
        FindMeta["isBundleMetadataResource()"]
        PatchJSON["Update module.json / pack.info"]
        FindABC["hasAbcSuffix()"]
        PatchABC["hyle::hap::patch_abc_identity()"]
        Repack["CommandRunner: app_packing_tool.jar"]
    end

    subgraph "OutputSpace"
        Result["HarmonyBundleRewriteResult"]
    end

    Request --> Unpack
    Unpack --> FindMeta
    Unpack --> FindABC
    FindMeta --> PatchJSON
    FindABC --> PatchABC
    PatchJSON --> Repack
    PatchABC --> Repack
    Repack --> Result
```
Sources: [src/device/HarmonyPackageRewriter.h:10-33](), [src/device/HarmonyPackageRewriter.cpp:37-48](), [src/device/HarmonyPackageRewriter.cpp:62-63]()

### Safety and Validation

The rewriter implements several protection mechanisms to ensure the integrity of the output package and the security of the host system:

*   **Path Traversal Protection**: The `safeOutputPath` function prevents directory traversal attacks by validating that all resource paths remain within the temporary extraction root [src/device/HarmonyPackageRewriter.cpp:92-108](). It explicitly rejects paths containing `..` or absolute drive identifiers [src/device/HarmonyPackageRewriter.cpp:95-98]().
*   **Cancellation Support**: Both rewrite functions accept a `std::stop_token` [src/device/HarmonyPackageRewriter.h:21,42](), allowing long-running repack operations to be safely interrupted by the user or the `CommandRunner` [src/device/Core/CommandRunner.h]() (via [src/device/HarmonyPackageRewriter.h:4]()).
*   **API Version Encoding**: The rewriter can force specific `forcedCompatibleApi` and `forcedTargetApi` values [src/device/HarmonyPackageRewriter.h:17-18](), which is useful for installing modern packages on older HarmonyOS versions (downgrade simulation).

Sources: [src/device/HarmonyPackageRewriter.h:21-42](), [src/device/HarmonyPackageRewriter.cpp:92-108]()

### InstallablePackageResolver

When dealing with HarmonyOS `.app` bundles (which contain multiple `.hap` modules), the `InstallablePackageResolver` is used to select the correct HAP for rewriting and installation [src/device/InstallablePackageResolver.h:20-29]().

**Package Selection Logic**
```mermaid
graph TD
    subgraph "SelectionLogic"
        Input["InstallablePackageCandidate List"]
        Selector["moduleSelector (String)"]
        Score["selectorScore()"]
        Match["InstallablePackageResolver::select()"]
    end

    subgraph "CodeEntities"
        Candidate["InstallablePackageCandidate"]
        Selection["InstallablePackageSelection"]
    end

    Input --> Match
    Selector --> Score
    Score --> Match
    Match --> Selection
    Selection --> Candidate
```
Sources: [src/device/InstallablePackageResolver.h:7-29](), [src/device/InstallablePackageResolver.cpp:44-67](), [src/device/InstallablePackageResolver.cpp:85-154]()

The resolver uses a scoring system to match a `moduleSelector` against available HAPs [src/device/InstallablePackageResolver.cpp:44-67]():
*   **Score 100**: Exact match of the filename or display name [src/device/InstallablePackageResolver.cpp:54-58]().
*   **Score 60**: Display name or filename contains the selector [src/device/InstallablePackageResolver.cpp:59-62]().
*   **Score 40**: Full path contains the selector [src/device/InstallablePackageResolver.cpp:63-65]().

If multiple modules match with the same score, the selection is marked as ambiguous [src/device/InstallablePackageResolver.cpp:115-120](), requiring the user to provide a more specific selector.

Sources: [src/device/InstallablePackageResolver.cpp:44-154](), [src/device/InstallablePackageResolver.h:7-29]()

### Patch Reporting
Upon completion, the rewriter provides a detailed report via `HarmonyAbcStringRewriteResult::report` [src/device/HarmonyPackageRewriter.h:53](). This report, formatted by `formatPatchReport` [src/device/HarmonyPackageRewriter.cpp:131-163](), includes:
*   Total bytes processed and written.
*   Number of replaced strings and class names [src/device/HarmonyPackageRewriter.cpp:141-142]().
*   Count of updated string, literal, and method references [src/device/HarmonyPackageRewriter.cpp:143-145]().
*   A truncated list of specific patch items showing old and new offsets [src/device/HarmonyPackageRewriter.cpp:149-158]().

Sources: [src/device/HarmonyPackageRewriter.h:53](), [src/device/HarmonyPackageRewriter.cpp:131-163]()

---

# Page: SigningController and Signing Settings

# SigningController and Signing Settings

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/controller/SigningController.cpp](src/controller/SigningController.cpp)
- [src/controller/SigningSettings.cpp](src/controller/SigningSettings.cpp)
- [src/signing/SigningMaterialInspector.cpp](src/signing/SigningMaterialInspector.cpp)
- [src/ui/qml/ReArk/ReArkTextField.qml](src/ui/qml/ReArk/ReArkTextField.qml)
- [src/ui/qml/ReArk/SettingsPage.qml](src/ui/qml/ReArk/SettingsPage.qml)

</details>



## Purpose and Scope

This page covers the signing configuration and credential management subsystem of ReArk, specifically focusing on `SigningController`, `SigningSettingsStore`, `SigningMaterialInspector`, and their integration with the QML UI via `SettingsPage.qml`. This subsystem handles the validation, persistence, and material inspection for HarmonyOS package signing (`.p12` keystores, `.p7b` provisioning profiles, `.cer` certificates) required for package rewriting and device deployment.

---

### System Architecture and Entity Mapping

The signing architecture links QML user interface elements to C++ backend controllers, persistence layers, and security utilities.

#### Natural Language Space to Code Entity Space

The following diagram maps high-level signing components to their concrete classes and methods in the codebase.

```mermaid
graph TD
    UI["SettingsPage.qml UI Layer"] -->|binds properties| SC["SigningController class\nsrc/controller/SigningController.h"]
    SC -->|persists settings| SSS["SigningSettingsStore class\nsrc/controller/SigningSettings.cpp"]
    SSS -->|protects secrets| PSS["ProtectedSettingsSecret class\nsrc/controller/ProtectedSettingsSecret.h"]
    SC -->|inspects files| SMI["SigningMaterialInspector class\nsrc/signing/SigningMaterialInspector.cpp"]
    
    subgraph "Code Entity Space"
      SC
      SSS
      PSS
      SMI
    end
```
Sources: [src/controller/SigningController.h](), [src/controller/SigningSettings.cpp:28-64](), [src/signing/SigningMaterialInspector.cpp:161-171]()

#### Data Flow and Inspection Flow

```mermaid
graph TD
    subgraph "UI Layer (QML)"
        A["SettingsPage.qml"]
    end

    subgraph "Controller Layer"
        B["SigningController"]
    end

    subgraph "Persistence & Logic"
        C["SigningSettingsStore"]
        D["SigningMaterialInspector"]
        E["ProtectedSettingsSecret"]
        F["QSettings"]
    end

    A -- "inspectHarmonySigningSettings()" --> B
    B -- "inspectHarmony()" --> D
    D -- "Returns Status/Tone" --> B
    B -- "Returns QVariantMap" --> A

    A -- "saveHarmonySigningSettings()" --> B
    B -- "harmonyValidationMessage()" --> C
    B -- "saveHarmony()" --> C
    C -- "Encrypted Save" --> E
    E -- "Write" --> F
```
Sources: [src/controller/SigningController.cpp:118-193](), [src/controller/SigningSettings.cpp:47-64]()

---

### SigningController Implementation

`SigningController` is a `QObject`-derived class exposed to the QML engine [src/controller/SigningController.h](). It exposes properties for all HarmonyOS signing parameters and manages interaction with validation and storage layers.

#### Key Functions
- **`saveHarmonySigningSettings`**: Validates the provided paths and passwords using `SigningSettingsStore::harmonyValidationMessage` [src/controller/SigningSettings.cpp:80-116](). If checks pass, it encrypts and persists them via `SigningSettingsStore::saveHarmony` [src/controller/SigningController.cpp:118-148]().
- **`inspectHarmonySigningSettings`**: Invokes `SigningMaterialInspector::inspectHarmony` to parse `.p12`, `.p7b`, and `.cer` artifacts. It returns a `QVariantMap` containing expiration timestamps (`profileNotAfter`, `certificateNotAfter`, `effectiveNotAfter`), bundle names (`profileBundleName`), and evaluation tone (`tone`, `summary`) [src/controller/SigningController.cpp:157-193]().
- **`reload`**: Refreshes internal settings from disk and triggers change notifications if values have drifted [src/controller/SigningController.cpp:104-116]().

Sources: [src/controller/SigningController.h](), [src/controller/SigningController.cpp:5-193]()

---

### SigningSettings Persistence and Validation Rules

Persistence is implemented by `SigningSettingsStore` using `QSettings`. Sensitive credentials (keystore and key passwords) are secured via `ProtectedSettingsSecret` [src/controller/SigningSettings.cpp:33-41]().

#### Configuration Keys
- `Signing/Harmony/KeystorePath`: File path to the `.p12` keystore [src/controller/SigningSettings.cpp:12]()
- `Signing/Harmony/KeystorePasswordProtected`: Encrypted keystore password blob [src/controller/SigningSettings.cpp:14]()
- `Signing/Harmony/KeyAlias`: Key alias within the keystore [src/controller/SigningSettings.cpp:15]()
- `Signing/Harmony/ProfilePath`: File path to the `.p7b` provisioning profile [src/controller/SigningSettings.cpp:18]()
- `Signing/Harmony/CertificatePath`: File path to the `.cer` digital certificate [src/controller/SigningSettings.cpp:19]()

#### Validation Rules
`SigningSettingsStore::harmonyValidationMessage` enforces strict requirements:
1. **File Existence**: Keystore, profile, and certificate paths must resolve to existing files on disk [src/controller/SigningSettings.cpp:85-110]().
2. **File Extensions**: Keystore must end with `.p12`, profile with `.p7b`, and certificate with `.cer` [src/controller/SigningSettings.cpp:88-113]().
3. **Mandatory Fields**: Keystore password and key alias must be non-empty [src/controller/SigningSettings.cpp:91-95]().

Sources: [src/controller/SigningSettings.h](), [src/controller/SigningSettings.cpp:28-116]()

---

### SigningMaterialInspector Validation

`SigningMaterialInspector` inspects cryptographic materials and provisioning profiles without requiring the full signing toolchain execution [src/signing/SigningMaterialInspector.cpp:161-171]().

- **Profile Parsing**: Extracts JSON objects embedded within `.p7b` signature structures to read `validity` fields (`not-before`, `not-after`) and `bundle-info` (`bundle-name`) [src/signing/SigningMaterialInspector.cpp:95-123]().
- **Certificate Parsing**: Loads PEM or DER formatted certificates via `QSslCertificate::fromPath` to evaluate trust validity and expiration dates [src/signing/SigningMaterialInspector.cpp:34-41]().
- **Status Reporting**: Computes an aggregate `SigningMaterialStatus` containing diagnostic text (`summary`), severity classification (`tone`), and expiration limits [src/controller/SigningController.cpp:173-192]().

Sources: [src/signing/SigningMaterialInspector.h](), [src/signing/SigningMaterialInspector.cpp:34-217]()

---

### UI Integration and SettingsPage Configuration

The signing configuration section within `SettingsPage.qml` binds directly to `SigningController` properties and validation signals [src/ui/qml/ReArk/SettingsPage.qml:49-51]().

#### UI Feedback Sequence

```mermaid
sequenceDiagram
    participant UI as SettingsPage.qml
    participant C as SigningController
    participant I as SigningMaterialInspector

    UI->>C: inspectHarmonySigningSettings(paths, passwords)
    C->>I: inspectHarmony(material)
    I-->>C: SigningMaterialStatus (Expiry, BundleID, Tone)
    C-->>UI: QVariantMap
    Note over UI: Update signingMaterialStatusText<br/>Update signingMaterialStatusTone
```
Sources: [src/ui/qml/ReArk/SettingsPage.qml:37-39](), [src/controller/SigningController.cpp:173-192]()

#### Security and Usability Features
- **Password Masking & Visibility Toggle**: Keystore and key passwords utilize text input fields with toggleable visibility states managed by `showHarmonyKeystorePassword` and `showHarmonyKeyPassword` [src/ui/qml/ReArk/SettingsPage.qml:33-34]().
- **Real-Time Validation Binding**: Validation errors returned by `SigningController::harmonySigningValidationMessage` are dynamically bound to the UI to block invalid saves [src/ui/qml/ReArk/SettingsPage.qml:49-51]().

Sources: [src/ui/qml/ReArk/SettingsPage.qml:10-51](), [src/ui/qml/ReArk/ReArkTextField.qml]()

---

# Page: User Interface

# User Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/ui/qml/ReArk/AbcEvidenceDrawer.qml](src/ui/qml/ReArk/AbcEvidenceDrawer.qml)
- [src/ui/qml/ReArk/AbcEvidenceWorkspace.qml](src/ui/qml/ReArk/AbcEvidenceWorkspace.qml)
- [src/ui/qml/ReArk/CompactMenuSeparator.qml](src/ui/qml/ReArk/CompactMenuSeparator.qml)
- [src/ui/qml/ReArk/ImageView.qml](src/ui/qml/ReArk/ImageView.qml)
- [src/ui/qml/ReArk/InfoPanel.qml](src/ui/qml/ReArk/InfoPanel.qml)
- [src/ui/qml/ReArk/MainWorkspace.qml](src/ui/qml/ReArk/MainWorkspace.qml)
- [src/ui/qml/ReArk/MediaIconButton.qml](src/ui/qml/ReArk/MediaIconButton.qml)
- [src/ui/qml/ReArk/MediaView.qml](src/ui/qml/ReArk/MediaView.qml)
- [src/ui/qml/ReArk/MenuBarButton.qml](src/ui/qml/ReArk/MenuBarButton.qml)
- [src/ui/qml/ReArk/RoundIconButton.qml](src/ui/qml/ReArk/RoundIconButton.qml)
- [src/ui/qml/ReArk/WindowTitleBar.qml](src/ui/qml/ReArk/WindowTitleBar.qml)
- [src/ui/qml/ReArk/WindowTitleButton.qml](src/ui/qml/ReArk/WindowTitleButton.qml)

</details>



The User Interface layer of ReArk is implemented using **Qt Quick and QML**, providing a responsive, hardware-accelerated desktop experience designed for complex reverse-engineering workflows. This page serves as a high-level overview of the UI architecture, navigation state machine, workspace views, and shared component library. Detailed technical deep dives for each major UI subsystem are maintained in their respective child pages.

### UI Architecture Overview

The application revolves around a central `ApplicationWindow` host that manages view switching via an `activeView` property [src/ui/qml/ReArk/WindowTitleBar.qml:7-39](). User actions and workspace interactions communicate directly with the C++ backend controller layer (`DecompilerController`, `AgentController`, and `DeviceRuntimeController`) through QML context properties and signal-slot connections.

#### Navigation State Machine
The core view container dynamically toggles between dedicated workspaces based on state:

| View State | Primary Component | Purpose & Description |
| :--- | :--- | :--- |
| `start` | `StartPage.qml` | Landing zone for recent file selection, drop areas, and package initialisation. |
| `workspace` | `MainWorkspace.qml` | Primary static analysis workspace featuring `SourceTreeModel`, tabs, and code/hex views [src/ui/qml/ReArk/MainWorkspace.qml:6-63](). |
| `smartAnalysis` | `SmartAnalysisPage.qml` | AI-assisted agent interface with streaming chat delegates and RAG attachment chips. |
| `deviceRuntime` | `DeviceRuntimeWorkspace.qml` | Live device interaction, layout inspection, and test runner interface. |
| `abcEvidence` | `AbcEvidenceWorkspace.qml` | Dedicated Ark Bytecode (ABC) inspection drawer and evidence exploration [src/ui/qml/ReArk/AbcEvidenceWorkspace.qml:6-23](). |

Sources: [src/ui/qml/ReArk/MainWorkspace.qml:6-63](), [src/ui/qml/ReArk/WindowTitleBar.qml:7-39](), [src/ui/qml/ReArk/AbcEvidenceWorkspace.qml:6-23]()

### Code Entity Mapping: UI Subsystems to Controllers

The following diagram associates ReArk's user interface areas with their corresponding QML files and C++ controllers.

**UI-to-Controller Code Entity Map**
```mermaid
graph TD
    subgraph "Natural_Language_Space"
    MW["MainWorkspace.qml"]
    SA["SmartAnalysisPage.qml"]
    DW["DeviceRuntimeWorkspace.qml"]
    AE["AbcEvidenceDrawer.qml"]
    end

    subgraph "Code_Entity_Space"
    DC["DecompilerController"]
    AC["AgentController"]
    DRC["DeviceRuntimeController"]
    end

    MW -- "requests compilation / tabs" --> DC
    SA -- "prompts & streaming" --> AC
    DW -- "hdc commands & snapshots" --> DRC
    AE -- "requestAbcLiteralEvidence()" --> DC
```
Sources: [src/ui/qml/ReArk/MainWorkspace.qml:24-48](), [src/ui/qml/ReArk/AbcEvidenceDrawer.qml:39-65]()

---

### Main Window and Navigation

The top-level window chrome is custom-built to provide a native look across platforms while preserving full control over window state, menu bars, and custom title buttons. `WindowTitleBar.qml` integrates the custom `AppMenuBar`, system window controls via `WindowTitleButton.qml`, and quick-access triggers for AI analysis `[src/ui/qml/ReArk/WindowTitleBar.qml:130-172]()`. 

For details, see [Main Window and Navigation](#6.1).

Sources: [src/ui/qml/ReArk/WindowTitleBar.qml:7-39](), [src/ui/qml/ReArk/WindowTitleButton.qml:5-32]()

---

### Main Workspace: File Tree, Tabs, and Code Views

`MainWorkspace.qml` houses the package hierarchy (`SourceTreeModel`), open tab management (`OpenFileTabsModel`), and content rendering views. Depending on the active file format, it routes content through specialized viewers including `CodeView`, `HexView`, `ImageView.qml`, `MediaView.qml`, and the `AbcStringsTable` `[src/ui/qml/ReArk/MainWorkspace.qml:24-40]`, `[src/ui/qml/ReArk/ImageView.qml:6-16]`, `[src/ui/qml/ReArk/MediaView.qml:7-22]()`.

For details, see [Main Workspace: File Tree, Tabs, and Code Views](#6.2).

Sources: [src/ui/qml/ReArk/MainWorkspace.qml:6-63](), [src/ui/qml/ReArk/ImageView.qml:6-16](), [src/ui/qml/ReArk/MediaView.qml:7-22]()

---

### Smart Analysis Page UI

The AI agent interface provides a real-time conversational workspace capable of rendering Markdown, tool call execution logs, reasoning blocks, and RAG document reference chips. It connects directly to `AgentController` to stream chat tokens and manage asynchronous prompt lifecycles.

For details, see [Smart Analysis Page UI](#6.3).

Sources: [src/ui/qml/ReArk/MainWorkspace.qml:15-30]()

---

### ABC Evidence System and Shared Components

ReArk includes specialized auxiliary UI components for bytecode evidence collection. `AbcEvidenceDrawer.qml` and `AbcEvidenceWorkspace.qml` provide form controls and query triggers to inspect literal pools, string searches, xrefs, and call flow graphs `[src/ui/qml/ReArk/AbcEvidenceDrawer.qml:35-65]`, `[src/ui/qml/ReArk/AbcEvidenceWorkspace.qml:6-23]()`.

**ABC Evidence Request Sequence**
```mermaid
sequenceDiagram
    participant User as User (AbcEvidenceDrawer.qml)
    participant Ctrl as DecompilerController
    participant Core as HyleDecompiler

    User->>Ctrl: requestAbcLiteralEvidence(literal, path)
    Ctrl->>Core: readAbcLiteralEvidence(...)
    Core-->>Ctrl: Raw Evidence Payload
    Ctrl-->>User: abcEvidenceContent Property Notify
    User->>User: Render Formatted Output
```
Sources: [src/ui/qml/ReArk/AbcEvidenceDrawer.qml:39-65](), [src/ui/qml/ReArk/AbcEvidenceWorkspace.qml:6-23]()

Additionally, a shared component library (`RoundIconButton.qml`, `CompactMenu`, `InfoPanel.qml`) standardizes the design language across all dialogs and panels `[src/ui/qml/ReArk/RoundIconButton.qml:5-25]`, `[src/ui/qml/ReArk/InfoPanel.qml:6-15]()`.

Sources: [src/ui/qml/ReArk/AbcEvidenceDrawer.qml:35-65](), [src/ui/qml/ReArk/AbcEvidenceWorkspace.qml:6-23](), [src/ui/qml/ReArk/RoundIconButton.qml:5-25](), [src/ui/qml/ReArk/InfoPanel.qml:6-15]()

---

### Settings, About, and Update Windows

Application-wide configurations, LLM provider secrets, and signing keystores are managed through `SettingsPage.qml`. Auxiliary dialog windows cover update checking, licensing information, and about metadata.

For details, see [Settings, About, and Update Windows](#6.4).

Sources: [src/ui/qml/ReArk/WindowTitleBar.qml:18-26]()

---

# Page: Main Window and Navigation

# Main Window and Navigation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [resources/icons/email.svg](resources/icons/email.svg)
- [resources/icons/github.svg](resources/icons/github.svg)
- [resources/translations/reark_zh_CN.ts](resources/translations/reark_zh_CN.ts)
- [src/controller/DecompilerController.cpp](src/controller/DecompilerController.cpp)
- [src/controller/DecompilerController.h](src/controller/DecompilerController.h)
- [src/ui/qml/ReArk/AboutWindow.qml](src/ui/qml/ReArk/AboutWindow.qml)
- [src/ui/qml/ReArk/AppMenuBar.qml](src/ui/qml/ReArk/AppMenuBar.qml)
- [src/ui/qml/ReArk/CompactMenu.qml](src/ui/qml/ReArk/CompactMenu.qml)
- [src/ui/qml/ReArk/QuickOpenDialog.qml](src/ui/qml/ReArk/QuickOpenDialog.qml)
- [src/ui/qml/ReArk/SearchDialog.qml](src/ui/qml/ReArk/SearchDialog.qml)
- [src/ui/qml/ReArk/WindowResizeHandle.qml](src/ui/qml/ReArk/WindowResizeHandle.qml)
- [src/ui/qml/main.qml](src/ui/qml/main.qml)

</details>



The ReArk main window serves as the primary container for the reverse-engineering workspace, orchestrating transitions between static analysis, AI-assisted investigation, and device runtime interaction. The navigation system is built around a central state machine in `main.qml` that manages the visibility of functional modules based on the application's current context and user actions.

## Application Window and View States

The `ApplicationWindow` in `main.qml` implements a frameless window with custom chrome and a state-driven view architecture `[src/ui/qml/main.qml:8-25]()`. The `activeView` property acts as a state machine controller, determining which top-level component is visible.

### View State Machine
The application transitions between these primary states:

| State | Component | Purpose |
| :--- | :--- | :--- |
| `start` | `RK.StartPage` | Initial landing zone for file selection and drag-and-drop `[src/ui/qml/main.qml:86-94]()`. |
| `workspace` | `RK.MainWorkspace` | The primary static analysis environment showing file trees and code `[src/ui/qml/main.qml:96-108]()`. |
| `smartAnalysis` | `RK.SmartAnalysisPage` | Interface for the LLM-powered AI agent `[src/ui/qml/main.qml:110-115]()`. |
| `deviceRuntime` | `RK.DeviceRuntimeWorkspace` | Real-time device interaction and HAP installation `[src/ui/qml/main.qml:117-125]()`. |
| `abcEvidence` | `RK.AbcEvidenceWorkspace` | Deep-dive evidence extraction (strings, xrefs, literals) `[src/ui/qml/main.qml:127-138]()`. |

The state is automatically managed when packages are loaded or closed. For instance, if a package is closed while in `abcEvidence` view, the system resets to the `start` state `[src/ui/qml/main.qml:40-50]()`.

### Natural Language to Code Entity Mapping: Navigation
The following diagram maps high-level navigation concepts to their underlying QML and C++ implementations, bridging natural language descriptions to explicit code symbols.

Title: Navigation and State Management Mapping
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Main Window"]
        B["Active View State"]
        C["Package Status"]
    end

    subgraph "Code Entity Space"
        A --- D["ApplicationWindow (main.qml)"]
        B --- E["property string activeView"]
        C --- F["decompilerController.hasPackage"]
    end

    E -- "workspace" --> G["MainWorkspace.qml"]
    E -- "smartAnalysis" --> H["SmartAnalysisPage.qml"]
    E -- "deviceRuntime" --> I["DeviceRuntimeWorkspace.qml"]
    E -- "abcEvidence" --> J["AbcEvidenceWorkspace.qml"]
    
    F -- "true" --> E
    F -- "false" --> E
```
Sources: `[src/ui/qml/main.qml:25-50]`, `[src/ui/qml/main.qml:96-138]()`.

## Custom Window Chrome and Title Bar

ReArk utilizes a custom `WindowTitleBar` to provide a unified aesthetic across platforms while maintaining native window controls.

### WindowTitleBar
The `WindowTitleBar.qml` component handles window dragging, maximizing, and system menu invocation `[src/ui/qml/ReArk/WindowTitleBar.qml:58-75]()`.
*   **System Menu:** Triggered via `windowChrome.showSystemMenu` for native OS window operations `[src/ui/qml/main.qml:77-79]()`.
*   **Window Controls:** Custom window buttons for minimize, maximize/restore, and close.
*   **AI Integration:** A specialized button in the title bar toggles the `smartAnalysis` view.

### Resizing and Framing
Because the window uses `Qt.FramelessWindowHint`, resizing is handled by `WindowResizeHandle` components positioned at the edges and corners of the window `[src/ui/qml/main.qml:142-167]`, which invoke `targetWindow.startSystemResize(edges)` upon mouse interaction `[src/ui/qml/ReArk/WindowResizeHandle.qml:4-22]()`.

Sources: `[src/ui/qml/main.qml:15-20]`, `[src/ui/qml/main.qml:142-167]`, `[src/ui/qml/ReArk/WindowResizeHandle.qml:4-22]()`.

## AppMenuBar and Menu Structure

The `AppMenuBar` provides the primary command interface. It is styled using `CompactMenu` to ensure a consistent look and feel `[src/ui/qml/ReArk/AppMenuBar.qml:173-219]()`.

### Menu Categories
*   **File:** Opening packages, accessing recent files, and revealing the current package in the system file explorer.
*   **View:** Theme switching (Dark/Light/System) and syntax highlighting theme selection.
*   **Navigation:** Access to the Search and Quick Open dialogs, and entry point candidates provided by `decompilerController.entryPointCandidates()` `[src/ui/qml/ReArk/AppMenuBar.qml:57-59]()`.
*   **Device:** Direct navigation to the Device Runtime environment.
*   **Help:** Links to tutorials, issue reporting, and "About/License" windows.

Sources: `[src/ui/qml/ReArk/AppMenuBar.qml:7-67]` (`[src/ui/qml/ReArk/AppMenuBar.qml:173-219]`).

## CompactMenu Styling and Shortcut Handling

The `CompactMenu.qml` serves as the delegate for all application menus. It handles layout compactness, theme awareness, and shortcut text extraction.

### Shortcut Extraction
The `shortcutText(action)` function inspects QML `Action` objects, parsing `nativeText` or `portableText` properties to render keyboard shortcuts alongside menu items `[src/ui/qml/ReArk/CompactMenu.qml:14-29]()`.

### Styling
*   **Delegate:** Uses an item delegate with custom padding, font sizing, and row layouts containing an elided text label and a shortcut label `[src/ui/qml/ReArk/CompactMenu.qml:31-67]()`.
*   **Background:** Dynamically switches background colors based on `Material.theme` (Dark vs Light) and hover states `[src/ui/qml/ReArk/CompactMenu.qml:69-82]()`.

Sources: `[src/ui/qml/ReArk/CompactMenu.qml:5-83]()`.

## Window Management and Dialogs

ReArk manages secondary windows (Settings, About, License, Update) using an "owned window" pattern anchored in `AppMenuBar.qml`, along with modal popups for file and symbol searching.

### Owned Window Lifecycle Functions
*   **`createOwnedWindow(url, properties, onClosing)`**: Dynamically creates a window component from a QML URL, injects properties, attaches close callbacks, and tracks its lifecycle `[src/ui/qml/ReArk/AppMenuBar.qml:99-115]()`.
*   **`showOwnedWindow(window, properties)`**: Focuses an existing window or updates its properties if it is already open `[src/ui/qml/ReArk/AppMenuBar.qml:88-97]()`.
*   **`activateOwnedWindow(window)`**: Ensures the window is visible, raised, and active using `show()`, `raise()`, and `requestActivate()` `[src/ui/qml/ReArk/AppMenuBar.qml:77-86]()`.
*   **Cleanup**: When an owned window (such as `AboutWindow.qml`) closes, it triggers its `closeCallback` and schedules destruction `[src/ui/qml/ReArk/AboutWindow.qml:41-48]()`.

### Navigation Dialogs
*   **SearchDialog**: Provides a fuzzy search interface for symbols and text within the loaded package, calling `decompilerController.searchCandidates(query)` and navigating via `navigateToNode` `[src/ui/qml/ReArk/SearchDialog.qml:165-176]()`.
*   **QuickOpenDialog**: A lightweight version of the search dialog specialized for rapid file switching by calling `decompilerController.quickOpenCandidates(query)` `[src/ui/qml/ReArk/QuickOpenDialog.qml:152-163]()`.

### Natural to Code Mapping: Window & Dialog Management

Title: Window Management and Dialog Architecture
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["App Menu Bar"]
        B["Owned Window Manager"]
        C["Quick Search / Open"]
    end

    subgraph "Code Entity Space"
        A --- D["AppMenuBar.qml"]
        B --- E["createOwnedWindow / showOwnedWindow"]
        C --- F["QuickOpenDialog.qml & SearchDialog.qml"]
    end

    E --> G["AboutWindow.qml"]
    E --> H["LicenseWindow.qml"]
    E --> I["UpdateWindow.qml"]
    
    F --> J["DecompilerController.quickOpenCandidates"]
    F --> K["DecompilerController.searchCandidates"]
```
Sources: `[src/ui/qml/ReArk/AppMenuBar.qml:77-163]`, `[src/ui/qml/ReArk/AboutWindow.qml:41-48]`, `[src/ui/qml/ReArk/QuickOpenDialog.qml:147-164]`, `[src/ui/qml/ReArk/SearchDialog.qml:160-176]()`.

## ABC Evidence Workspace Integration

The `AbcEvidenceWorkspace` is a specialized view for deep analysis of HarmonyOS `.abc` files. It wraps the evidence extraction backend exposed by `DecompilerController`.

### Data Flow: Evidence Extraction
The UI interacts with `DecompilerController` to trigger asynchronous analysis tasks, updating properties bound directly to the workspace view.

Title: ABC Evidence Extraction Data Flow
```mermaid
sequenceDiagram
    participant UI as AbcEvidenceWorkspace.qml
    participant DC as DecompilerController (C++)
    participant HD as HyleDecompiler (C++)

    UI->>DC: requestAbcLiteralEvidence(offset, path)
    DC->>HD: readAbcLiteralEvidence(...)
    HD-->>DC: returns HyleDecompiler results
    DC-->>UI: updates abcEvidenceContent property
    UI->>UI: Renders via CodeView / Table
```
Sources: `[src/ui/qml/main.qml:127-138]`, `[src/controller/DecompilerController.h:129-134]()`.

---

# Page: Main Workspace: File Tree, Tabs, and Code Views

# Main Workspace: File Tree, Tabs, and Code Views

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/presentation/CodeEditorItem.cpp](src/presentation/CodeEditorItem.cpp)
- [src/presentation/CodeEditorItem.h](src/presentation/CodeEditorItem.h)
- [src/ui/qml/ReArk/AbcEvidenceDrawer.qml](src/ui/qml/ReArk/AbcEvidenceDrawer.qml)
- [src/ui/qml/ReArk/AbcEvidenceWorkspace.qml](src/ui/qml/ReArk/AbcEvidenceWorkspace.qml)
- [src/ui/qml/ReArk/AbcStringsTable.qml](src/ui/qml/ReArk/AbcStringsTable.qml)
- [src/ui/qml/ReArk/CodeView.qml](src/ui/qml/ReArk/CodeView.qml)
- [src/ui/qml/ReArk/FileTreeIcon.qml](src/ui/qml/ReArk/FileTreeIcon.qml)
- [src/ui/qml/ReArk/HexView.qml](src/ui/qml/ReArk/HexView.qml)
- [src/ui/qml/ReArk/MainWorkspace.qml](src/ui/qml/ReArk/MainWorkspace.qml)
- [src/ui/qml/ReArk/PackageFileIcon.qml](src/ui/qml/ReArk/PackageFileIcon.qml)
- [src/ui/qml/ReArk/StatusBar.qml](src/ui/qml/ReArk/StatusBar.qml)
- [src/ui/qml/ReArk/WindowTitleBar.qml](src/ui/qml/ReArk/WindowTitleBar.qml)
- [src/ui/qml/ReArk/WindowTitleButton.qml](src/ui/qml/ReArk/WindowTitleButton.qml)

</details>



The **Main Workspace** is the primary interface for static analysis within ReArk. It orchestrates the visualization of HarmonyOS package contents, providing specialized views for source code, binary data, resources, and ABC (Ark Bytecode) evidence. The workspace is implemented primarily in `MainWorkspace.qml`, which coordinates between the `DecompilerController` and various presentation components.

## Workspace Architecture and Data Flow

The workspace follows a master-detail pattern where the `SourceTreeModel` (accessed via `decompilerController`) drives a file tree on the left, and the `OpenFileTabsModel` manages a multi-tabbed viewing area on the right.

### Component Relationship Diagram

This diagram illustrates how the QML UI entities map to the underlying C++ controllers and models.

```mermaid
graph TD
    subgraph "Natural Language Space"
        FileTree["File Explorer Tree"]
        TabArea["Editor Tab Bar"]
        ContentView["Active File Content"]
        EvidencePanel["ABC Evidence Panel"]
    end

    subgraph "Code Entity Space"
        MainWorkspace["MainWorkspace.qml"]
        SourceTree["SourceTreeModel (ListView)"]
        TabModel["OpenFileTabsModel"]
        DecompilerCtrl["DecompilerController"]
        CodeView["CodeView.qml"]
        HexView["HexView.qml"]
        AbcStrings["AbcStringsTable.qml"]
    end

    MainWorkspace --> SourceTree
    MainWorkspace --> TabModel
    MainWorkspace --> DecompilerCtrl
    
    SourceTree -- "selection" --> DecompilerCtrl
    DecompilerCtrl -- "onSelectedContentChanged()" --> MainWorkspace
    TabModel -- "activeContentMode" --> MainWorkspace
    
    MainWorkspace -- "switches to" --> CodeView
    MainWorkspace -- "switches to" --> HexView
    MainWorkspace -- "switches to" --> AbcStrings
```
**Sources:** [src/ui/qml/ReArk/MainWorkspace.qml:109-121](), [src/ui/qml/ReArk/MainWorkspace.qml:77-80]()

## File Tree and Navigation

The sidebar contains the package hierarchy. It utilizes `SourceTreeModel` to populate a `ListView` of file and directory nodes.

- **File Kind Detection**: The workspace uses `packageFileKind(filePath)` to identify if the root package is a `.hap`, `.app`, or `.abc` file [src/ui/qml/ReArk/MainWorkspace.qml:49-61]().
- **Icons**: Node icons are rendered by `FileTreeIcon.qml`, which applies specific colors based on file extensions (e.g., `.ets`/`.ts` in blue, `.js` in yellow, `.json` in green) [src/ui/qml/ReArk/FileTreeIcon.qml:18-44]().
- **Context Menus**: Right-clicking the package header or tree nodes triggers a `CompactMenu` for actions like "Reveal in File Explorer" [src/ui/qml/ReArk/MainWorkspace.qml:171-176]().

**Sources:** [src/ui/qml/ReArk/MainWorkspace.qml:49-61](), [src/ui/qml/ReArk/FileTreeIcon.qml:18-44]()

## Multi-Mode Content Viewing

The central area of `MainWorkspace.qml` dynamically switches views based on the `activeContentMode` property of the `OpenFileTabsModel` [src/ui/qml/ReArk/MainWorkspace.qml:24-33]().

| Content Mode | Component | Description |
| :--- | :--- | :--- |
| `text` | `CodeView.qml` | Syntax-highlighted source (ArkTS, TS, JS) or Disassembly. |
| `hex` | `HexView.qml` | Binary view for raw file data. |
| `image` | `ImageView.qml` | Rendering of extracted `.png`, `.jpg`, or layered icons. |
| `media` | `MediaView.qml` | Playback for audio/video resources. |
| `abc_strings` | `AbcStringsTable.qml` | Tabular view of strings extracted from ABC files. |

### Disassembly and JSON Formatting
For text content, the workspace supports toggling between "raw" and "formatted" modes:
- **JSON Formatting**: When `activeIsJson` is true, the workspace can trigger `refreshFormattedJson()` [src/ui/qml/ReArk/MainWorkspace.qml:30-78]().
- **Disassembly Pipeline**: If the file is an ABC file, `activeSupportsDisassembly` enables a mode to view Ark Bytecode instructions instead of decompiled source [src/ui/qml/ReArk/MainWorkspace.qml:34-36]().

**Sources:** [src/ui/qml/ReArk/MainWorkspace.qml:24-39](), [src/ui/qml/ReArk/MainWorkspace.qml:70-78]()

## CodeView and Syntax Highlighting

`CodeView.qml` wraps the C++ `CodeEditorItem`, providing a high-performance text rendering surface with search capabilities.

- **Search System**: Implements `revealSearchText` and `revealSearchTexts` to locate and scroll to specific queries within the document [src/ui/qml/ReArk/CodeView.qml:35-57](). It uses a `findDebounce` timer (120ms) to prevent UI lag during typing [src/ui/qml/ReArk/CodeView.qml:137-142]().
- **Tree-sitter Integration**: The `CodeEditorItem.cpp` backend integrates `tree-sitter` for precise syntax highlighting of ArkTS (`.ets`) and TypeScript (`.ts`) files [src/presentation/CodeEditorItem.cpp:26-31]().
- **Performance Constraints**: To maintain responsiveness, highlighting is limited to the first 1.5 million characters or 30,000 lines [src/presentation/CodeEditorItem.cpp:43-44]().

**Sources:** [src/ui/qml/ReArk/CodeView.qml:208-217](), [src/presentation/CodeEditorItem.h:17-35](), [src/presentation/CodeEditorItem.cpp:26-44]()

## HexView Implementation

The `HexView.qml` provides a traditional 16-column hex dump. It utilizes a `HexViewerItem` (C++) for the data grid and QML for the headers and flickable containers.

- **Address Gutter**: Displays the offset in hexadecimal [src/ui/qml/ReArk/HexView.qml:104-112]().
- **ASCII Column**: Provides a side-by-side text representation of the bytes [src/ui/qml/ReArk/HexView.qml:129-137]().
- **Virtual Scrolling**: The `HexViewerItem` handles large binary files efficiently by only rendering visible rows [src/ui/qml/ReArk/HexView.qml:150-158]().

**Sources:** [src/ui/qml/ReArk/HexView.qml:104-137](), [src/ui/qml/ReArk/HexView.qml:150-158]()

## ABC Evidence and Strings Table

The `AbcStringsTable.qml` and `AbcEvidenceDrawer.qml` components facilitate deep analysis of Ark Bytecode literals and cross-references (Xrefs).

### ABC Evidence Flow

```mermaid
sequenceDiagram
    participant UI as AbcEvidenceDrawer.qml
    participant Ctrl as DecompilerController
    participant Model as AbcStringsTable.qml

    UI->>Ctrl: requestAbcStringSearch(pattern, minLen, ...)
    Ctrl-->>UI: update abcEvidenceContent (Markdown/Text)
    
    Note over Model: User clicks "Find Xrefs" in Table
    Model->>Ctrl: findXrefsRequested(query, kind, abcPath)
    Ctrl->>Model: update xrefRows
```
**Sources:** [src/ui/qml/ReArk/AbcEvidenceDrawer.qml:39-65](), [src/ui/qml/ReArk/AbcStringsTable.qml:153-156]()

- **Filtering**: `AbcStringsTable` includes preset filters for `hash` (MD5/SHA), `base64`, and `long` strings to quickly identify interesting constants [src/ui/qml/ReArk/AbcStringsTable.qml:55-63]().
- **Navigation Pattern**: The workspace implements a "Pending Navigation" pattern. When a user requests to see a specific string or Xref, the controller emits `onCodeNavigationSearchRequested`. The workspace then switches to the relevant file and uses `revealPendingNavigationSearch()` to highlight the target [src/ui/qml/ReArk/MainWorkspace.qml:82-95]().

**Sources:** [src/ui/qml/ReArk/AbcStringsTable.qml:45-78](), [src/ui/qml/ReArk/MainWorkspace.qml:82-95]()

## Window Chrome and Status

- **WindowTitleBar.qml**: A custom title bar that hosts the `AppMenuBar` and specialized buttons for "Smart Analysis" (AI) and "Device Runtime" [src/ui/qml/ReArk/WindowTitleBar.qml:110-144]().
- **StatusBar.qml**: Displays the current file path and application version [src/ui/qml/ReArk/StatusBar.qml:28-41]().

**Sources:** [src/ui/qml/ReArk/WindowTitleBar.qml:7-31](), [src/ui/qml/ReArk/StatusBar.qml:6-8]()

---

# Page: Smart Analysis Page UI



<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [THIRD_PARTY_NOTICES.md](THIRD_PARTY_NOTICES.md)
- [resources/icons/fontawesome/arrow-up.svg](resources/icons/fontawesome/arrow-up.svg)
- [resources/icons/fontawesome/check.svg](resources/icons/fontawesome/check.svg)
- [resources/icons/fontawesome/copy.svg](resources/icons/fontawesome/copy.svg)
- [resources/icons/fontawesome/gem.svg](resources/icons/fontawesome/gem.svg)
- [resources/icons/fontawesome/paperclip.svg](resources/icons/fontawesome/paperclip.svg)
- [resources/icons/fontawesome/square-plus.svg](resources/icons/fontawesome/square-plus.svg)
- [src/ui/qml/ReArk/SmartAnalysisPage.qml](src/ui/qml/ReArk/SmartAnalysisPage.qml)

</details>

The Smart Analysis Page provides a rich, interactive chat interface for communicating with the ReArk AI agent. It handles complex message rendering, including asynchronous Markdown processing, code syntax highlighting, and table layouts, while managing the lifecycle of agent interactions and local knowledge base references.

## Core UI Structure and Layout

The `SmartAnalysisPage.qml` component is organized into three primary vertical areas: a header with conversation controls, a central scrollable message list, and a bottom-docked composer area.

### Visual Architecture

| Component | Role | Code Entity |
| :--- | :--- | :--- |
| **Message List** | Displays the conversation history using specialized delegates for user, assistant, and streaming roles. | `ListView` [src/ui/qml/ReArk/SmartAnalysisPage.qml:104-109]() |
| **Composer Area** | Input field for new prompts, supporting multi-line text, attachment chips, and state transitions based on agent availability. | `Rectangle { id: composer }` [src/ui/qml/ReArk/SmartAnalysisPage.qml:51-53]() |
| **Reference Chips** | Displays files currently attached to the agent's context from the knowledge base (`agentKnowledgeController`). | `referenceDocuments` [src/ui/qml/ReArk/SmartAnalysisPage.qml:21-21]() |

### Layout Heuristics
The page implements responsive gutters based on window width to maintain readability.
*   **Small (<720px):** 18px gutter.
*   **Medium (<1080px):** 72px gutter.
*   **Large:** 132px gutter.
*   **Content Width:** Clamped between 280px and 930px [src/ui/qml/ReArk/SmartAnalysisPage.qml:71-72]().

Sources: [src/ui/qml/ReArk/SmartAnalysisPage.qml:8-72]()

## Message Rendering Pipeline

ReArk uses a sophisticated Markdown rendering system to transform raw agent output into rich UI components. This is handled by the `MarkdownMessage.qml` component, which interfaces with the `MarkdownRenderer` C++ class. It also manages reasoning text displays and animated activity indicators (`pulseDot`).

### Rendering Data Flow

The following diagram illustrates how raw text from the `AgentController` is transformed into a structured UI tree.

```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Agent Raw Text (Markdown)"]
    end

    subgraph "Code Entity Space"
        B["AgentController"]
        C["MarkdownRenderer::renderBlocksAsync"]
        D["MarkdownMessage.qml"]
        E["htmlBlockComponent"]
        F["codeBlockComponent"]
        G["tableBlockComponent"]
    end

    A --> B
    B -- "signals: messageUpdated" --> D
    D -- "calls" --> C
    C -- "signals: blocksReady" --> D
    D -- "Loader selects" --> E
    D -- "Loader selects" --> F
    D -- "Loader selects" --> G
```

### Markdown Processing Logic
1.  **Buffering:** During streaming, `MarkdownMessage` uses a `renderTimer` (75ms interval) to throttle updates and prevent UI flicker [src/ui/qml/ReArk/MarkdownMessage.qml:38-96]().
2.  **Block Segmentation:** The `MarkdownRenderer` splits text into blocks: `text`, `code`, and `table` [src/presentation/MarkdownRenderer.cpp:27-81]().
3.  **Language Normalization:** Code blocks are identified by fence markers. Languages like `arkts` or `typescript` are normalized to `ts` for the highlighter [src/presentation/MarkdownRenderer.cpp:27-81]().
4.  **Async Execution:** Heavy parsing (especially tables and syntax highlighting) is offloaded via `QtConcurrent` to avoid blocking the UI thread [src/presentation/MarkdownRenderer.cpp:12-26]().

Sources: [src/ui/qml/ReArk/MarkdownMessage.qml:38-96](), [src/presentation/MarkdownRenderer.cpp:27-81](), [src/presentation/MarkdownRenderer.h:9-27]()

## Specialized Block Components

### Code Blocks (`MarkdownCodeBlock.qml`)
Displays source code with a terminal-like header (traffic light buttons) and a copy-to-clipboard function.
*   **Syntax Highlighting:** Integrates `CodeEditorItem` to provide syntax coloring for JS, TS, C++, Python, and Shell [src/ui/qml/ReArk/MarkdownCodeBlock.qml:163-178]().
*   **Adaptive Height:** The viewport height is calculated based on `documentHeight`, clamped between 74px and 430px [src/ui/qml/ReArk/MarkdownCodeBlock.qml:21-23]().

### Table Blocks (`MarkdownTableBlock.qml`)
Renders GFM-style tables using a `Flickable` container to handle horizontal overflow.
*   **Column Weighting:** Calculates column widths based on content density and "natural" width to ensure readability [src/ui/qml/ReArk/MarkdownTableBlock.qml:58-81]().
*   **Styling:** Supports alternating row backgrounds and header accents [src/ui/qml/ReArk/MarkdownTableBlock.qml:126-140]().

Sources: [src/ui/qml/ReArk/MarkdownCodeBlock.qml:5-55](), [src/ui/qml/ReArk/MarkdownTableBlock.qml:4-81]()

## Composer and Input State Machine

The input area transitions through various states depending on the `AgentController` and `AgentKnowledgeController` status.

### canSendPrompt Composite State
The prompt button is only enabled if all the following conditions are met [src/ui/qml/ReArk/SmartAnalysisPage.qml:42-46]():
1.  `agentAvailable`: The LLM provider is configured and reachable.
2.  `!agentRunning`: The agent is not currently processing a task.
3.  `!referenceBusy`: The knowledge base is not indexing files.
4.  `editingMessageIndex < 0`: The user is not currently editing a previous message.
5.  `draftText.trim().length > 0`: There is non-whitespace content in the input field.

### Interaction States

```mermaid
stateDiagram-v2
    [*] --> Idle
    Idle --> Sending : "Enter / Click Send"
    Sending --> Streaming : "Agent Start"
    Streaming --> Idle : "Agent Done"
    Idle --> Editing : "Click Edit on User Message"
    Editing --> Idle : "Save / Cancel"
    
    note right of Sending
        canSendPrompt = false
    end note
    
    note right of Streaming
        followTailTimer active
    end note
```

### Viewport Control
To ensure the user sees the latest agent output, the page implements a "follow-tail" mechanism. When the agent is streaming, `scheduleChatFollowTail()` triggers a timer that scrolls the `ListView` to the bottom [src/ui/qml/ReArk/SmartAnalysisPage.qml:104-109]().

Sources: [src/ui/qml/ReArk/SmartAnalysisPage.qml:19-47](), [src/ui/qml/ReArk/SmartAnalysisPage.qml:104-109]()

## Message Lifecycle and Editing

Users can modify previous prompts, which triggers a conversation fork in the backend.

1.  **Initiation:** `beginEditMessage(index, text)` populates the editing buffer and sets the `editingMessageIndex` [src/ui/qml/ReArk/SmartAnalysisPage.qml:111-117]().
2.  **Persistence:** `saveEditedMessage()` calls `AgentController::editUserMessage(row, text)`. This typically causes the agent to truncate the conversation at that point and generate a new response [src/ui/qml/ReArk/SmartAnalysisPage.qml:124-136]().
3.  **UI Feedback:** During editing, the standard composer is disabled, and the specific message bubble transforms into an input field [src/ui/qml/ReArk/SmartAnalysisPage.qml:45-45]().

Sources: [src/ui/qml/ReArk/SmartAnalysisPage.qml:111-136]()

---

# Page: Settings, About, and Update Windows

# Settings, About, and Update Windows

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/shctf-analysis-path.md](docs/shctf-analysis-path.md)
- [resources/translations/reark_zh_CN.ts](resources/translations/reark_zh_CN.ts)
- [src/controller/UpdateController.cpp](src/controller/UpdateController.cpp)
- [src/controller/UpdateController.h](src/controller/UpdateController.h)
- [src/ui/qml/ReArk/AboutWindow.qml](src/ui/qml/ReArk/AboutWindow.qml)
- [src/ui/qml/ReArk/AppMenuBar.qml](src/ui/qml/ReArk/AppMenuBar.qml)
- [src/ui/qml/ReArk/CompactMenu.qml](src/ui/qml/ReArk/CompactMenu.qml)
- [src/ui/qml/ReArk/LicenseWindow.qml](src/ui/qml/ReArk/LicenseWindow.qml)
- [src/ui/qml/ReArk/ReArkTextField.qml](src/ui/qml/ReArk/ReArkTextField.qml)
- [src/ui/qml/ReArk/SettingsPage.qml](src/ui/qml/ReArk/SettingsPage.qml)
- [src/ui/qml/ReArk/SettingsWindow.qml](src/ui/qml/ReArk/SettingsWindow.qml)
- [src/ui/qml/ReArk/StartPage.qml](src/ui/qml/ReArk/StartPage.qml)
- [src/ui/qml/ReArk/UpdateWindow.qml](src/ui/qml/ReArk/UpdateWindow.qml)

</details>



This section covers the auxiliary management windows in ReArk, including the multi-tab settings system, build metadata visualization, and the automated update pipeline via GitHub.

## Settings and Configuration

The settings infrastructure is centered around `SettingsWindow.qml` [src/ui/qml/ReArk/SettingsWindow.qml:6-42](), which acts as a modal container for `SettingsPage.qml` [src/ui/qml/ReArk/SettingsPage.qml:7-60]().

### SettingsPage Implementation
The `SettingsPage` provides a unified interface for three primary configuration domains:
1.  **Agent Settings**: LLM provider configuration, API keys, and model selection.
2.  **Knowledge Base**: RAG (Retrieval-Augmented Generation) indexing and reference file management.
3.  **Signing Settings**: HarmonyOS signing material management (Keystores, Profiles, Certificates).

#### Key Components
*   **ReArkTextField**: A custom text input component [src/ui/qml/ReArk/ReArkTextField.qml:3-63]() used throughout the settings to ensure visual consistency and fix issues with floating placeholders and border overlaps [src/controller/UpdateController.cpp:165-165]().
*   **SettingRow**: A layout utility for pairing labels with input controls (e.g., toggles for API key visibility).
*   **Provider Draft Management**: The UI maintains `providerDrafts` [src/ui/qml/ReArk/SettingsPage.qml:41-41]() to allow users to modify LLM provider settings without immediate persistence until validated.

### Signing Status Inspection
The page integrates with the `SigningController` to display the real-time status of signing materials. It surfaces `signingMaterialStatusText` and `signingMaterialStatusTone` [src/ui/qml/ReArk/SettingsPage.qml:38-39]() to provide visual feedback (e.g., "error" or "success") regarding keystore validity or profile expiration.

Sources: [src/ui/qml/ReArk/SettingsWindow.qml:6-42](), [src/ui/qml/ReArk/SettingsPage.qml:7-167](), [src/ui/qml/ReArk/ReArkTextField.qml:3-63]().

## Update System

The update system automates the check for new ReArk releases by communicating with the GitHub Releases API.

### UpdateController
`UpdateController` manages the lifecycle of update checks, including throttling and version comparison.

*   **API Endpoint**: It queries `https://api.github.com/repos/lkimuk/ReArk/releases/latest` [src/controller/UpdateController.cpp:23-23]().
*   **Throttled Checks**: The `checkForUpdatesIfDue()` function [src/controller/UpdateController.cpp:115-122]() uses a 24-hour interval (`kAutomaticCheckIntervalSeconds`) [src/controller/UpdateController.cpp:28-28]() stored in `QSettings` under `lastAutomaticCheckUtc` [src/controller/UpdateController.cpp:27-27]().
*   **Version Logic**: It normalizes version strings (removing 'v' prefixes and build suffixes) [src/controller/UpdateController.cpp:43-52]() to perform a semantic comparison between the local `QCoreApplication::applicationVersion()` and the GitHub `tag_name` [src/controller/UpdateController.cpp:49-49]().

### Update Window UI
`UpdateWindow.qml` [src/ui/qml/ReArk/UpdateWindow.qml:7-50]() renders the localized changelog using the `MarkdownMessage` component [src/ui/qml/ReArk/UpdateWindow.qml:105-116](). It provides a direct link to the release page via `openReleasePage()` [src/controller/UpdateController.cpp:177-181]().

Sources: [src/controller/UpdateController.cpp:1-193](), [src/controller/UpdateController.h:12-58](), [src/ui/qml/ReArk/UpdateWindow.qml:7-181]().

## About and License Windows

### AboutWindow.qml
Displays high-level application metadata and legal warnings:
*   **Build Metadata**: Shows the version number and `buildInfo.buildTimestamp` [src/ui/qml/ReArk/AboutWindow.qml:115-128]().
*   **Safety Warning**: Explicitly states that the software is for authorized security research and warns against sharing sensitive data with AI providers [src/ui/qml/ReArk/AboutWindow.qml:181-186]().

### LicenseWindow.qml
A dedicated window for displaying the Apache License 2.0 text.
*   **Implementation**: Loads text via `applicationController.licenseText()` [src/ui/qml/ReArk/LicenseWindow.qml:172-172]().
*   **Functionality**: Includes a "Copy" button that uses `applicationController.copyTextToClipboard()` [src/ui/qml/ReArk/LicenseWindow.qml:119-124]().

Sources: [src/ui/qml/ReArk/AboutWindow.qml:7-186](), [src/ui/qml/ReArk/LicenseWindow.qml:7-183]().

## System Entity Map

The following diagrams bridge the natural language concepts to the specific code entities implementing the settings and update flows.

### Update Check Logic Flow
Title: "Update Check Logic Flow"
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        UserCheck["User clicks 'Check for Updates'"]
        AutoCheck["App launches (Auto-check)"]
    end

    subgraph "CodeEntitySpace"
        UC["UpdateController"]
        GH["GitHub API (releases/latest)"]
        UW["UpdateWindow.qml"]

        UserCheck -->|checkForUpdates| UC
        AutoCheck -->|checkForUpdatesIfDue| UC
        UC -->|GET request| GH
        GH -->|JSON Body| UC
        UC -->|Signal: updateAvailable| UW
    end
```
Sources: [src/controller/UpdateController.cpp:98-122]().

### Settings Data Architecture
Title: "Settings Data Architecture"
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        UISettings["UI Settings View"]
        Persistence["Permanent Storage"]
    end

    subgraph "CodeEntitySpace"
        SP["SettingsPage.qml"]
        SC["SettingsController"]
        SigC["SigningController"]

        SP -->|Draft Changes| SC
        SP -->|Validation Req| SigC
        SC -->|save| SC
        SigC -->|save| SigC
        SC -.->|QSettings| Persistence
        SigC -.->|QSettings| Persistence
    end
```
Sources: [src/ui/qml/ReArk/SettingsPage.qml:10-51](), [src/ui/qml/ReArk/SettingsWindow.qml:6-42]().

---

# Page: Presentation Layer

# Presentation Layer

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/presentation/CodeEditorItem.cpp](src/presentation/CodeEditorItem.cpp)
- [src/presentation/CodeEditorItem.h](src/presentation/CodeEditorItem.h)
- [src/presentation/MarkdownRenderer.cpp](src/presentation/MarkdownRenderer.cpp)
- [src/presentation/MarkdownRenderer.h](src/presentation/MarkdownRenderer.h)
- [src/ui/qml/ReArk/CodeView.qml](src/ui/qml/ReArk/CodeView.qml)
- [src/ui/qml/ReArk/FileTreeIcon.qml](src/ui/qml/ReArk/FileTreeIcon.qml)
- [src/ui/qml/ReArk/HexView.qml](src/ui/qml/ReArk/HexView.qml)
- [src/ui/qml/ReArk/MarkdownMessage.qml](src/ui/qml/ReArk/MarkdownMessage.qml)
- [src/ui/qml/ReArk/StatusBar.qml](src/ui/qml/ReArk/StatusBar.qml)

</details>



The Presentation Layer in ReArk provides a suite of high-performance UI components and utilities for visualizing complex data types encountered during HarmonyOS reverse engineering. This layer bridges the gap between raw data (Markdown, source code, binary buffers) and the user interface through custom C++ `QQuickItem` implementations and specialized QML wrappers.

### System Overview

The presentation subsystem is divided into three primary functional areas:
1.  **Markdown Rendering**: An asynchronous pipeline for transforming LLM responses and documentation into rich QML layouts.
2.  **Code Visualization**: A syntax-highlighted editor supporting large files and Tree-sitter integration for ArkTS/TypeScript.
3.  **Binary Inspection**: A specialized hex viewer for analyzing raw HAP/ABC content.

#### Code Entity to UI Mapping
The following diagram illustrates how specific C++ classes and QML components collaborate to render different content types, bridging the natural language/presentation space to concrete code entities.

**Content Presentation Mapping**
```mermaid
graph TD
    subgraph "Presentation Layer"
        MarkdownRenderer["MarkdownRenderer"] -->|"renderBlocksAsync"| MarkdownMessage["MarkdownMessage.qml"]
        CodeEditorItem["CodeEditorItem"] -->|"QQuickPaintedItem"| CodeView["CodeView.qml"]
        HexViewerItem["HexViewerItem"] -->|"QQuickPaintedItem"| HexView["HexView.qml"]
    end

    subgraph "Code Entities"
        MarkdownMessage -->|"Loader"| MarkdownCodeBlock["MarkdownCodeBlock.qml"]
        MarkdownMessage -->|"Loader"| MarkdownTableBlock["MarkdownTableBlock.qml"]
        CodeEditorItem -->|"uses"| CodeLineHighlighter["CodeLineHighlighter"]
        CodeEditorItem -->|"uses"| SyntaxThemeProvider["SyntaxThemeProvider"]
    end

    subgraph "External Integration"
        MarkdownRenderer -.->|"Optional"| CmarkGfm["cmark-gfm"]
        CodeEditorItem -.->|"Optional"| TreeSitter["tree-sitter"]
    end
```
Sources: [src/presentation/MarkdownRenderer.h:9-27](), [src/ui/qml/ReArk/MarkdownMessage.qml:126-137](), [src/ui/qml/ReArk/CodeView.qml:208-217](), [src/ui/qml/ReArk/HexView.qml:150-158]()

---

### Markdown Rendering System

The Markdown system is primarily used by the [AI Agent (Smart Analysis)](#3) to display streaming chat responses. It utilizes `MarkdownRenderer` to parse text into a structured `QVariantList` of blocks (HTML, code, or tables) to avoid the performance bottlenecks of rendering massive single-block `RichText` documents.

*   **Asynchronous Processing**: Uses `renderBlocksAsync` to perform parsing in background threads via `QtConcurrent`, preventing UI freezes during long LLM streams [src/presentation/MarkdownRenderer.cpp:12-16]().
*   **Block-Based Rendering**: `MarkdownMessage.qml` uses a `Repeater` to load specialized delegates for each block type, such as `MarkdownCodeBlock` and `MarkdownTableBlock` [src/ui/qml/ReArk/MarkdownMessage.qml:123-137]().
*   **Performance Optimization**: Implements an LRU cache (`kMaxCacheEntries = 96`) to store rendered block structures for frequently accessed content [src/presentation/MarkdownRenderer.cpp:166-168]().

For details, see [Markdown Rendering System](#7.1).

Sources: [src/presentation/MarkdownRenderer.h:15-27](), [src/ui/qml/ReArk/MarkdownMessage.qml:38-48]()

---

### Code Editor and Syntax Highlighting

ReArk features a custom `CodeEditorItem` (derived from `QQuickPaintedItem`) designed for the high-performance display of decompiled ArkTS and JavaScript source code. Unlike standard QML `TextEdit`, it is optimized for files exceeding 30,000 lines [src/presentation/CodeEditorItem.cpp:43-44]().

*   **Syntax Engines**: Supports basic regex-based highlighting and advanced `tree-sitter` integration for JavaScript and TypeScript/ArkTS [src/presentation/CodeEditorItem.cpp:26-31]().
*   **Search and Navigation**: Provides integrated search with support for Case Sensitivity, Whole Word, and Regular Expressions, managed via `updateSearch` and `moveSearchResult` [src/ui/qml/ReArk/CodeView.qml:74-95]().
*   **Theme Integration**: The `SyntaxThemeProvider` provides color schemes (e.g., "GitHub Dark") that adapt to the application's global theme state [src/ui/qml/ReArk/CodeView.qml:12-24]().

For details, see [Code Editor and Syntax Highlighting](#7.2).

Sources: [src/presentation/CodeEditorItem.h:17-36](), [src/ui/qml/ReArk/CodeView.qml:208-217]()

---

### Hex Viewer

For binary analysis of HAP resources and ABC files, ReArk provides a `HexView.qml` component powered by the `HexViewerItem` C++ backend.

*   **Layout**: Displays data in a standard three-column format: Offset/Address, Hexadecimal bytes (16 per row), and ASCII representation [src/ui/qml/ReArk/HexView.qml:104-138]().
*   **Data Handling**: Efficiently handles large binary buffers by only rendering the visible region of the file [src/ui/qml/ReArk/HexView.qml:150-158]().
*   **Metadata**: Displays file path, data kind, and total byte size in a dedicated header panel [src/ui/qml/ReArk/HexView.qml:44-68]().

**Hex View UI Components**
| Component | Responsibility |
| :--- | :--- |
| `HexView.qml` | Main container, header, and scroll management [src/ui/qml/ReArk/HexView.qml:7-9]() |
| `HexViewerItem` | C++ item responsible for painting the hex/ASCII grid [src/ui/qml/ReArk/HexView.qml:150-151]() |
| `hexModel` | Provides the raw byte data and metadata (size, path) [src/ui/qml/ReArk/HexView.qml:10]() |

Sources: [src/ui/qml/ReArk/HexView.qml:1-171]()

---

### Shared Presentation Utilities

The layer also includes minor UI utilities used across various workspaces:
*   **FileTreeIcon**: A logic-heavy QML component that determines icons and colors based on file extensions (e.g., `.ets`, `.abc`, `.json`) and specific HarmonyOS package nodes like "Package signature" [src/ui/qml/ReArk/FileTreeIcon.qml:12-44]().
*   **StatusBar**: Provides global context including the currently active file path and application version [src/ui/qml/ReArk/StatusBar.qml:28-40]().

Sources: [src/ui/qml/ReArk/FileTreeIcon.qml:1-108](), [src/ui/qml/ReArk/StatusBar.qml:1-42]()

---

# Page: Markdown Rendering System

# Markdown Rendering System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/presentation/MarkdownRenderer.cpp](src/presentation/MarkdownRenderer.cpp)
- [src/presentation/MarkdownRenderer.h](src/presentation/MarkdownRenderer.h)
- [src/ui/qml/ReArk/MarkdownCodeBlock.qml](src/ui/qml/ReArk/MarkdownCodeBlock.qml)
- [src/ui/qml/ReArk/MarkdownMessage.qml](src/ui/qml/ReArk/MarkdownMessage.qml)
- [src/ui/qml/ReArk/MarkdownTableBlock.qml](src/ui/qml/ReArk/MarkdownTableBlock.qml)

</details>



The Markdown Rendering System in ReArk is responsible for transforming raw Markdown text—typically received from the AI Agent or documentation files—into high-fidelity UI components. Unlike standard text browsers, ReArk employs a hybrid approach that separates Markdown into distinct block types (text, code, and tables) to provide specialized interactive experiences for each.

## Architecture Overview

The system is centered around `MarkdownRenderer` (`[src/presentation/MarkdownRenderer.h:9-27]()`), a C++ component that parses Markdown strings into a structured list of blocks. These blocks are then consumed by `MarkdownMessage.qml` (`[src/ui/qml/ReArk/MarkdownMessage.qml:1-198]()`), which uses a `Repeater` (`[src/ui/qml/ReArk/MarkdownMessage.qml:123-137]()`) to instantiate specific QML delegates for each content type.

### Data Flow: Markdown to UI

```mermaid
graph TD
    subgraph "Logic Space (C++)"
        Input["Raw Markdown String"] --> MR["MarkdownRenderer::renderBlocksAsync"]
        MR --> Parser{"cmark-gfm (or fallback)"}
        Parser --> Tokenizer["Block Tokenizer"]
        Tokenizer --> Cache["LRU Block Cache"]
    end

    subgraph "UI Space (QML)"
        Cache --> MMQ["MarkdownMessage.qml"]
        MMQ -->|Repeater| DelegateLoader["Loader"]
        DelegateLoader -->|type: html| HTML["htmlBlockComponent"]
        DelegateLoader -->|type: code| CODE["MarkdownCodeBlock.qml"]
        DelegateLoader -->|type: table| TABLE["MarkdownTableBlock.qml"]
    end

    CODE --> CEI["CodeEditorItem (Syntax Highlighting)"]
```
**Sources:** [src/presentation/MarkdownRenderer.h:9-27](), [src/ui/qml/ReArk/MarkdownMessage.qml:123-138]()

## MarkdownRenderer Engine

The `MarkdownRenderer` class provides both synchronous (`[src/presentation/MarkdownRenderer.h:15]()`) and asynchronous (`[src/presentation/MarkdownRenderer.h:16]()`) rendering methods. It utilizes the GitHub Flavored Markdown (`cmark-gfm`) library when available (`[src/presentation/MarkdownRenderer.cpp:14-18]()`), falling back to a `QTextDocument` based approach if the library is missing (`[src/presentation/MarkdownRenderer.cpp:8-10]()`).

### Block Types and Processing
The renderer decomposes the document into a `QVariantList` containing maps of three primary types:
1.  **html**: Standard text, headers, and lists, rendered as RichText.
2.  **code**: Fenced code blocks that require syntax highlighting.
3.  **table**: GFM-style tables requiring structured layout.

### Inline Code Protection
To prevent Markdown parsers from mangling complex code snippets within text blocks, the renderer uses a UUID-based tokenization strategy. Inline code is extracted and replaced with unique tokens before primary parsing, then re-injected as styled HTML spans (`[src/presentation/MarkdownRenderer.cpp:22-25]()`, `[src/presentation/MarkdownRenderer.cpp:170-176]()`).

### LRU Caching
To ensure smooth UI performance, especially during AI streaming, the renderer maintains an LRU (Least Recently Used) cache of rendered blocks (`[src/presentation/MarkdownRenderer.h:24-25]()`).
*   **Capacity**: Limited to 96 entries (`[src/presentation/MarkdownRenderer.cpp:166]()`).
*   **Keying**: Cache keys are generated based on the markdown content and the active theme (dark/light) (`[src/presentation/MarkdownRenderer.cpp:168]()`).
*   **Management**: Managed via `blockCache_` and `blockCacheOrder_` (`[src/presentation/MarkdownRenderer.h:24-25]()`).

**Sources:** [src/presentation/MarkdownRenderer.cpp:8-193](), [src/presentation/MarkdownRenderer.h:9-27]()

## Specialized Block Rendering

### Code Blocks (`MarkdownCodeBlock.qml`)
Code blocks are not rendered as static text. Instead, they embed a `CodeEditorItem` (`[src/ui/qml/ReArk/MarkdownCodeBlock.qml:163-178]()`) to provide features like:
*   **Language Normalization**: Maps various identifiers (e.g., `arkts`, `typescript`, `javascript`) to standard syntax names like `ts` (`[src/presentation/MarkdownRenderer.cpp:51-81]()`).
*   **Interactive Header**: Displays the language label and a "Copy" button that interacts with the `clipboardController` (`[src/ui/qml/ReArk/MarkdownCodeBlock.qml:104-139]()`).
*   **Syntax Highlighting**: Integrates with the `SyntaxThemeProvider` to match the global ReArk theme (`[src/ui/qml/ReArk/MarkdownCodeBlock.qml:171-173]()`).

### Table Blocks (`MarkdownTableBlock.qml`)
Tables undergo a "natural weight" calculation to ensure they are readable regardless of column content length.
*   **Column Weight Calculation**: Calculates weights based on content density, constrained between 8 and 120 (`[src/ui/qml/ReArk/MarkdownTableBlock.qml:58-61]()`).
*   **Dynamic Widths**: Uses `averageCharacterWidth` (derived from `textPixelSize`) to determine natural widths, then distributes extra space based on weights (`[src/ui/qml/ReArk/MarkdownTableBlock.qml:69-81]()`).
*   **Layout**: Uses a `Flickable` to support horizontal scrolling for wide tables without breaking the chat layout (`[src/ui/qml/ReArk/MarkdownTableBlock.qml:83-93]()`).

**Sources:** [src/presentation/MarkdownRenderer.cpp:51-81](), [src/ui/qml/ReArk/MarkdownCodeBlock.qml:32-178](), [src/ui/qml/ReArk/MarkdownTableBlock.qml:58-93]()

## The Streaming State Machine

In `MarkdownMessage.qml`, the system handles real-time updates from the AI Agent using a "dirty" state machine to prevent UI flickering and excessive re-renders during high-frequency streaming (`[src/ui/qml/ReArk/MarkdownMessage.qml:38-60]()`).

```mermaid
stateDiagram-v2
    [*] --> Idle
    Idle --> Rendering : "renderNow()"
    Rendering --> Dirty : "markdownChanged"
    Dirty --> Rendering : "onBlocksReady(dirty)"
    Rendering --> Idle : "onBlocksReady(!dirty)"
    
    note right of Rendering
        "renderRequestId = markdownRenderer.renderBlocksAsync()"
    end
```

| Property | Description |
| :--- | :--- |
| `renderInFlight` | Set to `true` when a request is sent to C++; prevents concurrent overlapping renders (`[src/ui/qml/ReArk/MarkdownMessage.qml:31]()`). |
| `renderDirty` | Set to `true` if the input text changes while a render is already in progress (`[src/ui/qml/ReArk/MarkdownMessage.qml:32]()`). |
| `streaming` | Adjusts the `renderTimer` interval (75ms for streaming vs 45ms for static) to balance responsiveness and CPU load (`[src/ui/qml/ReArk/MarkdownMessage.qml:78]()`). |
| `rawMarkdownSuppressed` | A safety flag that hides the raw text fallback once the rich blocks are ready or if suppression is requested (`[src/ui/qml/ReArk/MarkdownMessage.qml:23-27]()`). |

**Sources:** [src/ui/qml/ReArk/MarkdownMessage.qml:23-95]()

## Styling and Themes

The system dynamically generates CSS stylesheets to ensure Markdown content matches the application's dark or light themes.

*   **Style Generation**: `markdownStyleSheet(bool darkTheme)` generates a CSS block for headers, links, and lists (`[src/presentation/MarkdownRenderer.cpp:174]()`).
*   **Inline Styling**: `htmlInlineCode` creates hardcoded CSS spans for inline backticks (e.g., `` `code` ``), specifying font families like "Cascadia Mono" and "Consolas" (`[src/presentation/MarkdownRenderer.cpp:149-164]()`).
*   **Theme Colors**: `MarkdownMessage.qml` passes the `darkTheme` boolean and `accentColor` down to all delegates to maintain visual consistency (`[src/ui/qml/ReArk/MarkdownMessage.qml:9-12]()`, `[src/ui/qml/ReArk/MarkdownMessage.qml:180-196]()`).

**Sources:** [src/presentation/MarkdownRenderer.cpp:149-176](), [src/ui/qml/ReArk/MarkdownMessage.qml:9-12]()

---

# Page: Code Editor and Syntax Highlighting

# Code Editor and Syntax Highlighting

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/presentation/CodeEditorItem.cpp](src/presentation/CodeEditorItem.cpp)
- [src/presentation/CodeEditorItem.h](src/presentation/CodeEditorItem.h)
- [src/presentation/CodeTheme.cpp](src/presentation/CodeTheme.cpp)
- [src/presentation/SyntaxThemeProvider.cpp](src/presentation/SyntaxThemeProvider.cpp)
- [src/ui/qml/ReArk/CodeView.qml](src/ui/qml/ReArk/CodeView.qml)
- [src/ui/qml/ReArk/FileTreeIcon.qml](src/ui/qml/ReArk/FileTreeIcon.qml)
- [src/ui/qml/ReArk/HexView.qml](src/ui/qml/ReArk/HexView.qml)
- [src/ui/qml/ReArk/StatusBar.qml](src/ui/qml/ReArk/StatusBar.qml)
- [third_party/tree-sitter-grammars/typescript/typescript/src/parser.c](third_party/tree-sitter-grammars/typescript/typescript/src/parser.c)

</details>



## Purpose and Scope

This page covers the presentation layer components responsible for text editing, syntax highlighting, and binary inspection within ReArk. This includes the C++ `CodeEditorItem` (`QQuickPaintedItem`), tree-sitter integration for JavaScript, TypeScript, and ArkTS, theme mapping via `CodeTheme` and `SyntaxThemeProvider`, the binary `HexViewerItem`/`HexView.qml`, and the QML `CodeView.qml` wrapper providing search and reveal capabilities.

Sources: `[src/presentation/CodeEditorItem.h:1-195]()`, `[src/ui/qml/ReArk/CodeView.qml:1-217]()`, `[src/ui/qml/ReArk/HexView.qml:1-171]()`

---

## CodeEditorItem: The Core Display Engine

The `CodeEditorItem` class is a high-performance custom text editor component derived from `QQuickPaintedItem` `[src/presentation/CodeEditorItem.h:17-17]()`. It handles rendering, text layout, selection, and keyboard/mouse navigation for documents up to 1.5 million characters `[src/presentation/CodeEditorItem.cpp:43-48]()`.

### Implementation Details
- **Rendering**: Implements `QPainter`-based rendering of lines, gutters, text, and selection ranges `[src/presentation/CodeEditorItem.cpp:77-77]()`. It tracks metrics such as `lineHeight_`, `characterWidth_`, and `longestLineColumns_` `[src/presentation/CodeEditorItem.h:160-163]()`.
- **Line Indexing**: Maintains a `lineStarts_` vector storing character offsets for each line, facilitating fast coordinate lookups `[src/presentation/CodeEditorItem.h:154-154]()`.
- **Tab Expansion & Wide Characters**: Expands tabs to configurable column widths (`kTabColumns = 4`) `[src/presentation/CodeEditorItem.cpp:42-42]`, `[src/presentation/CodeEditorItem.cpp:65-68]()` and measures wide Unicode codepoints (CJK, Emojis) to ensure correct grid alignment `[src/presentation/CodeEditorItem.cpp:70-94]()`.
- **Event Handling**: Manages mouse press, move, release, double-click (word selection), and triple-click (line selection), alongside text editing shortcuts (`copySelection`, `selectAll`, etc.) `[src/presentation/CodeEditorItem.h:66-85]()`.

Sources: `[src/presentation/CodeEditorItem.h:1-195]()`, `[src/presentation/CodeEditorItem.cpp:1-197]()`

---

## Syntax Highlighting and Tree-sitter Integration

ReArk combines lightweight built-in regex/keyword heuristics with robust AST-based syntax highlighting via tree-sitter.

### Tree-sitter Grammars
When `REARK_HAS_TREE_SITTER_GRAMMARS` is enabled, `CodeEditorItem` integrates grammars for JavaScript and TypeScript (`tree_sitter_javascript`, `tree_sitter_typescript`) `[src/presentation/CodeEditorItem.cpp:26-31]()`.

| Feature | Threshold / Limit |
| :--- | :--- |
| Max Characters for Highlighting | 1,500,000 `[src/presentation/CodeEditorItem.cpp:43-43]()` |
| Max Lines for Highlighting | 30,000 `[src/presentation/CodeEditorItem.cpp:44-44]()` |
| Tree-sitter Character Limit | 300,000 `[src/presentation/CodeEditorItem.cpp:45-45]()` |
| Tree-sitter Line Limit | 8,000 `[src/presentation/CodeEditorItem.cpp:46-46]()` |

The helper function `isTreeSitterTypeScriptSyntax` identifies files with extensions like `.ets`, `.ts`, or syntax specifiers such as `ArkTS` or `TypeScript` `[src/presentation/CodeEditorItem.cpp:185-193]()`.

### Theme Management
`SyntaxThemeProvider` exposes available theme names (e.g., `GitHub Dark`, `GitHub Light`, `Monokai`, `Dracula`) `[src/presentation/SyntaxThemeProvider.cpp:3-12]()`. `CodeTheme.cpp` maps these identifiers to concrete `QColor` definitions for keywords, types, strings, comments, and numbers `[src/presentation/CodeTheme.cpp:3-90]()`.

Sources: `[src/presentation/CodeEditorItem.cpp:26-197]`, `[src/presentation/SyntaxThemeProvider.cpp:1-17]`, `[src/presentation/CodeTheme.cpp:1-90]()`

---

## CodeView.qml: The UI Wrapper

`CodeView.qml` wraps `CodeEditorItem` inside a `Flickable` view, adding search bars, status feedback, find-in-file shortcuts, and theme properties `[src/ui/qml/ReArk/CodeView.qml:8-217]()`.

### Search and Reveal Functionality
- **`updateSearch`**: Triggers search matching across the document respecting case sensitivity, whole word matching, and regex options `[src/ui/qml/ReArk/CodeView.qml:78-82]()`.
- **`revealSearchText`**: Automatically scrolls and centers view bounds around matching search tokens `[src/ui/qml/ReArk/CodeView.qml:35-44]()`, `[src/ui/qml/ReArk/CodeView.qml:97-112]()`.
- **Keyboard Shortcuts**: Maps `StandardKey.Find` (`Ctrl+F`), `F3` (Next), and `Shift+F3` (Previous) to navigate search results `[src/ui/qml/ReArk/CodeView.qml:144-162]()`.

Sources: `[src/ui/qml/ReArk/CodeView.qml:1-217]()`

---

## HexViewerItem and Binary Display

For raw or binary assets (such as `.abc` bytecode files or shared libraries), `HexView.qml` coordinates with `HexViewerItem` to render a structured hexadecimal dump `[src/ui/qml/ReArk/HexView.qml:7-171]()`.

### Layout Structure
1. **Address Column**: Displays file offset indices `[src/ui/qml/ReArk/HexView.qml:104-112]()`.
2. **Byte Repeater**: Renders 16 hexadecimal byte cells per row `[src/ui/qml/ReArk/HexView.qml:114-127]()`.
3. **ASCII Column**: Displays printable character equivalents `[src/ui/qml/ReArk/HexView.qml:129-137]()`.

Sources: `[src/ui/qml/ReArk/HexView.qml:1-171]()`

---

## Visual Styling and File Icons

The `FileTreeIcon.qml` utility maps file extensions and node types to theme-aware icon colors `[src/ui/qml/ReArk/FileTreeIcon.qml:1-108]()`:

| File Type / Node | Dark Theme Color | Source |
| :--- | :--- | :--- |
| Folder | `#3f8fd2` | `[src/ui/qml/ReArk/FileTreeIcon.qml:17-17]()` |
| `.ets` / `.ts` | `#3f8fd2` | `[src/ui/qml/ReArk/FileTreeIcon.qml:31-33]()` |
| `.js` | `#c8b64d` | `[src/ui/qml/ReArk/FileTreeIcon.qml:34-36]()` |
| `.json` | `#7cc47f` | `[src/ui/qml/ReArk/FileTreeIcon.qml:37-39]()` |
| `ABC_STRINGS` | `#64c0a7` | `[src/ui/qml/ReArk/FileTreeIcon.qml:28-30]()` |
| Signatures | `#d6b35d` | `[src/ui/qml/ReArk/FileTreeIcon.qml:22-24]()` |

Sources: `[src/ui/qml/ReArk/FileTreeIcon.qml:1-108]()`

---

## Architecture Diagrams

### Diagram 1: Syntax Highlighting & Tree-sitter Flow
```mermaid
graph TD
    UserAction["User selects '.ets' file"] --> CodeViewQml["CodeView.qml"]
    ThemeSelection["User selects theme 'Dracula'"] --> SyntaxThemeProv["SyntaxThemeProvider"]
    SyntaxThemeProv --> CodeViewQml
    CodeViewQml -->|"setSyntax('.ets')"| EditorItem["CodeEditorItem"]
    CodeViewQml -->|"setHighlightTheme('Dracula')"| EditorItem
    EditorItem -->|"isTreeSitterTypeScriptSyntax()"| TreeSitterParser["tree_sitter_typescript()"]
    EditorItem -->|"codeThemeForId()"| CodeThemeCpp["CodeTheme.cpp"]
    TreeSitterParser --> EditorItem
    CodeThemeCpp --> EditorItem
```
Sources: `[src/ui/qml/ReArk/CodeView.qml:11-13]()`, `[src/presentation/CodeEditorItem.cpp:185-193]`, `[src/presentation/CodeTheme.cpp:62-79]()`

### Diagram 2: Search, Reveal, and Navigation Flow
```mermaid
graph LR
    UserQuery["User types search query"] --> RunFind["CodeView.qml: runFind()"]
    RunFind --> UpdateSearch["CodeEditorItem: updateSearch()"]
    UpdateSearch --> RevealBounds["CodeView.qml: revealBounds()"]
    RevealBounds --> FlickableCoord["Flickable: contentY / contentX"]
    FlickableCoord --> EditorScroll["Editor scrolls to match"]

    ShortcutF3["Key F3 pressed"] --> FindNext["CodeView.qml: findNext()"]
    FindNext --> MoveResult["CodeEditorItem: moveSearchResult()"]
    MoveResult --> RevealBounds
```
Sources: `[src/ui/qml/ReArk/CodeView.qml:74-83]`, `[src/ui/qml/ReArk/CodeView.qml:97-112]`, `[src/ui/qml/ReArk/CodeView.qml:150-155]()`

---

# Page: Testing and Quality Assurance

# Testing and Quality Assurance

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [samples/Bridge.hap](samples/Bridge.hap)
- [samples/EasyHap-default-unsigned.app](samples/EasyHap-default-unsigned.app)
- [samples/contacts.hap](samples/contacts.hap)
- [samples/fpt-default-signed.app](samples/fpt-default-signed.app)
- [src/CMakeLists.txt](src/CMakeLists.txt)
- [src/controller/AgentController.cpp](src/controller/AgentController.cpp)
- [src/tests/HyleAbcEvidenceTest.cpp](src/tests/HyleAbcEvidenceTest.cpp)

</details>



ReArk employs a comprehensive testing strategy to ensure the reliability, correctness, and quality of its various subsystems. This page provides a high-level overview of the test suite structure and the philosophy behind our testing approach, covering unit tests, integration tests, and smoke tests. Detailed information for each test category is provided in dedicated child pages.

Our testing framework is built primarily using Qt's testing capabilities and custom C++ test executables, supplemented by PowerShell scripts for end-to-end smoke tests. This multi-layered approach allows for granular verification of individual components as well as validation of complex interactions between subsystems and external tools.

Sources:
- [src/tests/HdcDeviceBackendTest.cpp:1-392]()
- [src/tests/InstallSamplesSmokeTest.cpp:1-608]()

## Test Suite Structure

The ReArk test suite is organized to reflect the application's architecture, with tests categorized by the scope of the components they cover.

### Backend Unit Tests

Unit tests focus on individual classes and functions, verifying their behavior in isolation. These tests are crucial for ensuring the correctness of core logic, command construction, output parsing, and data manipulation within the backend components. They are designed to be fast and deterministic, providing immediate feedback on code changes.

For details, see [Backend Unit Tests](#8.1).

Sources:
- [src/tests/HdcDeviceBackendTest.cpp:1-392]()
- [src/tests/HarmonyHapSignerTest.cpp:1-222]()

### Integration and Smoke Tests

Integration tests verify the interactions between multiple components or subsystems, ensuring they work together as expected. Smoke tests provide a high-level, end-to-end validation of critical workflows, often involving external dependencies like physical devices or third-party signing tools. These tests are vital for catching issues that arise from component interactions and for validating the overall stability of the application.

For details, see [Integration and Smoke Tests](#8.2).

Sources:
- [src/tests/InstallSamplesSmokeTest.cpp:1-608]()
- [src/tests/RunInstallSamplesSmoke.ps1:1-164]()

## Testing Philosophy

The testing philosophy in ReArk emphasizes:

*   **Early Detection:** Catching bugs as early as possible in the development cycle through comprehensive unit tests.
*   **Real-world Validation:** Using integration and smoke tests to simulate real-world scenarios, including interactions with HarmonyOS devices and signing tools.
*   **Maintainability:** Designing tests to be clear, concise, and easy to maintain, reflecting changes in the codebase.
*   **Automation:** Automating as many tests as possible to enable continuous integration and rapid feedback.

Sources:
- [src/tests/HdcDeviceBackendTest.cpp:1-392]()
- [src/tests/InstallSamplesSmokeTest.cpp:1-608]()

## Test Components Overview

The following diagram illustrates the relationship between different test types and the ReArk components they target.

```mermaid
graph TD
    subgraph "ReArkTestSuite"
        A["BackendUnitTests"] --> B[HdcDeviceBackend]
        A --> C[UiAutomationBackend]
        A --> D[HarmonyPackageRewriter]
        A --> E[HarmonyHapSigner]
        A --> F[CommandRunner]
        A --> G[AgentSettings]

        H["IntegrationAndSmokeTests"] --> I[HyleAbcEvidenceTest]
        H --> J[AgentPromptContractTest]
        H --> K[DeviceRuntimeControllerTest]
        H --> L[InstallSamplesSmokeTest]
        H --> M[AbcEvidenceDump]
        H --> N[SampleFiles]
    end

    subgraph "ReArkCoreComponents"
        B -. "tests command parsing" .-> O[HdcDeviceBackend.cpp]
        C -. "tests layout parsing" .-> P[UiAutomationBackend.cpp]
        D -. "tests bundle rewrite" .-> Q[HarmonyPackageRewriter.cpp]
        E -. "tests signing commands" .-> R[HarmonyHapSigner.cpp]
        F -. "tests async lifecycle" .-> S[CommandRunner.cpp]
        G -. "tests request routing" .-> T[AgentSettings.cpp]

        L -. "full rewrite-sign-install loop" .-> O
        L -. "full rewrite-sign-install loop" .-> Q
        L -. "full rewrite-sign-install loop" .-> R
    end

    style A fill:#fff,stroke:#333,stroke-width:2px
    style H fill:#fff,stroke:#333,stroke-width:2px
    style O fill:#fff,stroke:#333,stroke-width:2px
    style Q fill:#fff,stroke:#333,stroke-width:2px
    style R fill:#fff,stroke:#333,stroke-width:2px
```
Title: "ReArk Test Suite Overview"

Sources:
- [src/tests/HdcDeviceBackendTest.cpp:1-392]()
- [src/device/HdcDeviceBackend.cpp:1-554]()
- [src/device/HdcDeviceBackend.h:1-97]()
- [src/tests/HarmonyHapSignerTest.cpp:1-222]()
- [src/signing/HarmonyHapSigner.cpp:1-243]()
- [src/tests/InstallSamplesSmokeTest.cpp:1-608]()
- [src/tests/RunInstallSamplesSmoke.ps1:1-164]()

### Backend Unit Tests Summary

Unit test executables like `HdcDeviceBackendTest` rigorously check backend classes for correct command argument construction and output parsing. Similarly, `HarmonyHapSignerTest` validates signing and packing workflows while ensuring sensitive information is properly redacted.

For details, see [Backend Unit Tests](#8.1).

Sources:
- [src/tests/HdcDeviceBackendTest.cpp:1-392]()
- [src/tests/HarmonyHapSignerTest.cpp:1-222]()

### Integration and Smoke Tests Summary

Integration tests such as `HyleAbcEvidenceTest` verify package parsing against sample HAPs, while `InstallSamplesSmokeTest` performs a full rewrite-sign-install loop using PowerShell orchestration scripts.

For details, see [Integration and Smoke Tests](#8.2).

The following diagram illustrates the workflow of the `InstallSamplesSmokeTest`:

```mermaid
graph TD
    A["RunInstallSamplesSmoke.ps1"] --> B["ReadConfiguration"]
    B --> C["GetSecrets"]
    C --> D["InstallSamplesSmokeTest.exe"]
    D -- "Iterate HAP samples" --> E["SummarizeDecompiledPackage"]
    E --> F["RewritePackage"]
    F --> G["SignPackage"]
    G --> H["InstallOnDevice"]
    H -- "Report status" --> I["GenerateJsonReport"]
    I --> J["OutputReportFile"]

    style A fill:#fff,stroke:#333,stroke-width:2px
    style D fill:#fff,stroke:#333,stroke-width:2px
    style J fill:#fff,stroke:#333,stroke-width:2px
```
Title: "InstallSamplesSmokeTest Workflow"

Sources:
- [src/tests/InstallSamplesSmokeTest.cpp:1-608]()
- [src/tests/RunInstallSamplesSmoke.ps1:1-164]()
- [src/device/HdcDeviceBackend.h:1-97]()
- [src/signing/HarmonyHapSigner.h:1-45]()

---

# Page: Backend Unit Tests

# Backend Unit Tests

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/device/HdcDeviceBackend.cpp](src/device/HdcDeviceBackend.cpp)
- [src/device/HdcDeviceBackend.h](src/device/HdcDeviceBackend.h)
- [src/tests/AgentRequestRouterTest.cpp](src/tests/AgentRequestRouterTest.cpp)
- [src/tests/AgentSettingsTest.cpp](src/tests/AgentSettingsTest.cpp)
- [src/tests/CommandRunnerTest.cpp](src/tests/CommandRunnerTest.cpp)
- [src/tests/HdcDeviceBackendTest.cpp](src/tests/HdcDeviceBackendTest.cpp)
- [src/tests/ReleaseNotesLocalizerTest.cpp](src/tests/ReleaseNotesLocalizerTest.cpp)

</details>



The ReArk backend test suite ensures the reliability of core communication, package manipulation, AI orchestration logic, and auxiliary services. These tests are primarily C++ unit tests that validate command construction for external tools (HDC, Java, Harmony tools), output parsing, URL normalization, locale-based release notes selection, and internal state routing.

---

## HdcDeviceBackend Testing

`HdcDeviceBackend` tests focus on the correct generation of HDC command-line arguments and the robust parsing of device-side output.

### Command Construction
The test suite validates that `HdcDeviceBackend` correctly handles target identifiers, file paths with spaces, and shell-specific argument formatting [src/tests/HdcDeviceBackendTest.cpp:52-64]().

| Operation | Expected Argument Pattern | Logic Source |
| :--- | :--- | :--- |
| **Install** | `-t <target> install -r <native_path>` | [src/device/HdcDeviceBackend.cpp:146-160]() |
| **Uninstall** | `-t <target> uninstall <bundle_name>` | [src/device/HdcDeviceBackend.cpp:162-175]() |
| **Start Ability** | `shell aa start -b <bundle> -a <ability> -m <module> -W` | [src/device/HdcDeviceBackend.cpp:177-202]() |
| **Hilog** | `shell hilog -x -L <level_char>` | [src/device/HdcDeviceBackend.cpp:59-89]() |

### Output Parsing and Classification
Tests verify the `parseTargets` logic, ensuring that sentinel values like `[Empty]` or `unauthorized` states are correctly identified [src/tests/HdcDeviceBackendTest.cpp:25-43](). It also validates the `HdcInstallFailureKind` classification system, which maps device error strings to actionable failure types such as `SignatureRejected` or `VersionDowngrade` [src/device/HdcDeviceBackend.h:16-22]().

Sources: [src/tests/HdcDeviceBackendTest.cpp:21-167](), [src/device/HdcDeviceBackend.cpp:1-220](), [src/device/HdcDeviceBackend.h:8-95]()

---

## UiAutomationBackend Testing

The `UiAutomationBackend` tests cover the interaction between the host and the HarmonyOS `uitest` utility, as well as the client-side node selection logic.

### Shell Escaping and Input
A critical part of the test suite ensures that text input requests properly escape shell-special characters (e.g., `$`, `'`, `"`) to prevent command injection or malformed input when passing strings to `hdc shell`.

### Layout Parsing and Node Selection
The `parseLayout` test validates the transformation of JSON output from `dumpLayout` into a list of `UiAutomationNode` objects [src/tests/UiAutomationBackendTest.cpp:89-127]().

**Diagram: Node Selection Mapping**
```mermaid
graph TD
    subgraph "Code Entity Space"
        A["UiAutomationBackend::parseLayout(json)"] --> B["QList<UiAutomationNode>"]
        B --> C["UiAutomationBackend::findNodes(nodes, selector)"]
        
        subgraph "UiNodeSelector Fields"
            D["selector.text"]
            E["selector.type"]
            F["selector.clickable"]
        end
        
        C -- "matches" --> G["Filtered QList<UiAutomationNode>"]
    end
    
    subgraph "Natural Language Space"
        H["'Find the login button'"] -- "Mapped to" --> D
        I["'Must be a Button'"] -- "Mapped to" --> E
    end
```
Sources: [src/tests/UiAutomationBackendTest.cpp:16-181](), [src/device/UiAutomationBackend.cpp:39-79](), [src/device/UiAutomationBackend.h:12-108]()

---

## HarmonyHapSigner and Packing Testing

Tests for `HarmonyHapSigner` ensure that ReArk can correctly invoke the official HarmonyOS signing and packing tools via Java.

### Command Integrity
The suite validates the `signCommand` and `packCommand` functions, ensuring that all necessary flags (e.g., `-keystoreFile`, `-profileFile`, `--json-path`) are present and that paths are cleaned for the target OS [src/tests/HarmonyHapSignerTest.cpp:45-118]().

### Security and Redaction
A dedicated test ensures that `resultSummary` redacts sensitive information. Passwords passed via `-keystorePwd` or `-keyPwd` must be replaced with `<redacted>` before being logged or displayed in the UI [src/tests/HarmonyHapSignerTest.cpp:127-136]().

### Material Inspection
The `SigningMaterialInspector` validates the validity of `.p12` keystores and `.p7b` profiles, checking expiration dates and UDID authorizations [src/tests/HarmonyHapSignerTest.cpp:143-160]().

Sources: [src/signing/HarmonyHapSigner.cpp:91-178](), [src/signing/HarmonyHapSigner.h:8-43](), [src/tests/HarmonyHapSignerTest.cpp:29-160]()

---

## Agent Routing and Settings Testing

### AgentRequestRouter
The `AgentRequestRouterTest` validates the heuristic engine that decides how to handle a user prompt [src/tests/AgentRequestRouterTest.cpp:30-168](). It checks:
1. **Local Replies:** Prompts requiring a package when none is loaded should return `AgentLocalReplyKind::NoLoadedApplication` [src/tests/AgentRequestRouterTest.cpp:34-45]().
2. **Task Modes:** Generic analysis requests are routed to `AgentTaskMode::PackageOverview`, while simple greetings use `AgentTaskMode::LightweightChat` [src/tests/AgentRequestRouterTest.cpp:67-116]().
3. **Context Management:** Ensures that lightweight tasks do not unnecessarily attach large package summaries or file lists to the LLM prompt [src/tests/AgentRequestRouterTest.cpp:163-167]().

**Diagram: Agent Routing Logic**
```mermaid
graph LR
    subgraph "Code Entity Space"
        Prompt["QString userPrompt"] --> Route["routeAgentRequest()"]
        Route --> Mode{"AgentTaskMode"}
        Mode -- "Analyze code" --> Static["FocusedStaticAnalysis"]
        Mode -- "Hi/Thanks" --> Chat["LightweightChat"]
        Mode -- "Overview" --> Pkg["PackageOverview"]
    end
    
    subgraph "Natural Language Space"
        NL1["'Analyze this function'"] -- "Routes to" --> Static
        NL2["'Hello / Thanks'"] -- "Routes to" --> Chat
        NL3["'App overview'"] -- "Routes to" --> Pkg
    end
```

### AgentSettingsStore
The `AgentSettingsTest` suite verifies URL normalization logic, specifically ensuring that legacy OpenRouter API endpoints automatically migrate to the canonical `/api/v1` path while custom OpenAI-compatible endpoints remain unmodified [src/tests/AgentSettingsTest.cpp:30-64](). It also verifies provider default configurations [src/tests/AgentSettingsTest.cpp:66-69]().

Sources: [src/tests/AgentRequestRouterTest.cpp:30-168](), [src/tests/AgentSettingsTest.cpp:26-73]()

---

## Core Utilities and Localization Testing

### CommandRunner
The `CommandRunnerTest` validates process execution behavior, ensuring that normal child processes (tested via self-invocation with `--child-delay`) execute successfully without inheriting transient wait timeouts [src/tests/CommandRunnerTest.cpp:17-42]().

### ReleaseNotesLocalizer
The `ReleaseNotesLocalizerTest` verifies that raw release notes containing language-specific HTML comment blocks (`<!-- reark:lang=... -->`) are correctly parsed and filtered based on the target system locale (e.g., `zh_CN`, `en-US`), with robust fallbacks to English or the first available block [src/tests/ReleaseNotesLocalizerTest.cpp:27-83]().

Sources: [src/tests/CommandRunnerTest.cpp:17-42](), [src/tests/ReleaseNotesLocalizerTest.cpp:27-83]()

---

## Integration Smoke Tests

While not strictly unit tests, the `InstallSamplesSmokeTest` and its accompanying PowerShell script `RunInstallSamplesSmoke.ps1` provide an automated pipeline to verify the full backend stack on physical hardware:
1. **Re-bundling:** Uses `HarmonyPackageRewriter` to modify a sample HAP.
2. **Repacking:** Invokes `HarmonyHapSigner::packCommand`.
3. **Signing:** Invokes `HarmonyHapSigner::signCommand`.
4. **Deployment:** Uses `HdcDeviceBackend::installRequest` to push to a device.
5. **Verification:** Checks `hdc` output for success or specific failure codes [src/tests/InstallSamplesSmokeTest.cpp:125-140]().

Sources: [src/tests/InstallSamplesSmokeTest.cpp:87-153](), [src/tests/RunInstallSamplesSmoke.ps1:119-157]()

---

# Page: Integration and Smoke Tests

# Integration and Smoke Tests

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/release-management.md](docs/release-management.md)
- [installer/ReArk.iss](installer/ReArk.iss)
- [resources/icons/fontawesome/arrow-left.svg](resources/icons/fontawesome/arrow-left.svg)
- [samples/Bridge.hap](samples/Bridge.hap)
- [samples/EasyHap-default-unsigned.app](samples/EasyHap-default-unsigned.app)
- [samples/contacts.hap](samples/contacts.hap)
- [samples/fpt-default-signed.app](samples/fpt-default-signed.app)
- [samples/shctf.zip](samples/shctf.zip)
- [src/tests/AbcEvidenceDump.cpp](src/tests/AbcEvidenceDump.cpp)
- [src/tests/AgentPromptContractTest.cpp](src/tests/AgentPromptContractTest.cpp)
- [src/tests/DeviceRuntimeControllerTest.cpp](src/tests/DeviceRuntimeControllerTest.cpp)
- [src/tests/HyleAbcEvidenceTest.cpp](src/tests/HyleAbcEvidenceTest.cpp)

</details>



This page covers the integration and smoke tests within the ReArk codebase. These tests verify component interactions and end-to-end functionality, covering ABC parsing, LLM prompt contract validation, device runtime control, command-line evidence dumping utilities, and the full rewrite-sign-install loop on physical devices.

## HyleAbcEvidenceTest

The `HyleAbcEvidenceTest` is an integration test validating `HyleDecompiler`'s ability to extract ABC (Ark Bytecode) evidence from HarmonyOS packages. It ensures that core static analysis features—such as tree traversal, string searching, literal extraction, and cross-reference analysis—operate correctly against sample HAP files.

The test operates by:
1. Loading a sample HAP file, specified via command-line argument or defaulting to `REARK_ABC_EVIDENCE_SAMPLE` [src/tests/HyleAbcEvidenceTest.cpp:61-64]().
2. Opening the HAP file using `HyleDecompiler::openFile` [src/tests/HyleAbcEvidenceTest.cpp:69](), which initializes a `HyleDecompiler::SessionContext` [src/tests/HyleAbcEvidenceTest.cpp:68]().
3. Performing evidence extraction checks:
   - `readAbcTreeEvidence`: Retrieves the ABC tree structure [src/tests/HyleAbcEvidenceTest.cpp:79-81]() and verifies an `"ok"` status and `# literals:` presence.
   - `searchAbcStringEvidence`: Searches all strings [src/tests/HyleAbcEvidenceTest.cpp:85-87]() verifying the `"all_strings"` scope and source availability.
   - `searchAllAbcStrings`: Comprehensive search ensuring rows return valid `abcPath` fields [src/tests/HyleAbcEvidenceTest.cpp:93-105]().
   - `searchAbcLiteralStringEvidence`: Focuses on literal strings [src/tests/HyleAbcEvidenceTest.cpp:107-109]().
   - `readAbcLiteralEvidence`: Reads specific literals via offsets [src/tests/HyleAbcEvidenceTest.cpp:123-124]().
   - `findAbcXrefEvidence`: Finds cross-references to a literal offset [src/tests/HyleAbcEvidenceTest.cpp:130-131]().
   - `findAbcCallArgumentFlowEvidence`: Analyzes call argument flows [src/tests/HyleAbcEvidenceTest.cpp:143-145]().

Failures are routed through the `fail` helper function [src/tests/HyleAbcEvidenceTest.cpp:14-22]().

### `AbcEvidenceDump` Utility

The `AbcEvidenceDump` utility (`reark_abc_evidence_dump`) is a command-line tool leveraging `HyleDecompiler` to dump ABC evidence for debugging. It supports commands:
- `tree [limit]`: Dumps the ABC tree [src/tests/AbcEvidenceDump.cpp:71-74]().
- `strings <pattern> [limit]`: Searches matching strings [src/tests/AbcEvidenceDump.cpp:77-87]().
- `literal-strings <pattern> [limit]`: Searches matching literal strings [src/tests/AbcEvidenceDump.cpp:90-100]().
- `literal <offset>`: Dumps literal content [src/tests/AbcEvidenceDump.cpp:103-109]().
- `xrefs <query> <kind> [limit]`: Finds bytecode cross-references [src/tests/AbcEvidenceDump.cpp:112-124]().
- `flows <query> <kind> [limit]`: Analyzes argument flows [src/tests/AbcEvidenceDump.cpp:127-139]().
- `sources <pattern>`: Dumps source files [src/tests/AbcEvidenceDump.cpp:142-174]().
- `disasm <pattern>`: Dumps disassembly [src/tests/AbcEvidenceDump.cpp:176-201]().

```mermaid
graph TD
    A["HyleAbcEvidenceTest / AbcEvidenceDump"] --> B["HAP/ABC File Path"]
    B --> C["HyleDecompiler::openFile(packagePath)"]
    C --> D["HyleDecompiler::SessionContext"]
    D --> E["HyleDecompiler::readAbcTreeEvidence"]
    D --> F["HyleDecompiler::searchAbcStringEvidence"]
    D --> G["HyleDecompiler::searchAllAbcStrings"]
    D --> H["HyleDecompiler::searchAbcLiteralStringEvidence"]
    D --> I["HyleDecompiler::readAbcLiteralEvidence"]
    D --> J["HyleDecompiler::findAbcXrefEvidence"]
    D --> K["HyleDecompiler::findAbcCallArgumentFlowEvidence"]
    D --> L["HyleDecompiler::decompileSourceFile"]
    D --> M["HyleDecompiler::disassembleSourceFileText"]
    E --> N["Validate Tree Output"]
    F --> O["Validate String Search Output"]
    G --> P["Validate All Strings Output"]
    H --> Q["Validate Literal String Search Output"]
    I --> R["Validate Literal Output"]
    J --> S["Validate Xref Output"]
    K --> T["Validate Flow Output"]
    L --> U["Output Source Code"]
    M --> V["Output Disassembly"]
    N & O & P & Q & R & S & T & U & V --> W["Test Pass/Fail or Dump Output"]
```
Sources:
* [src/tests/HyleAbcEvidenceTest.cpp:1-151]()
* [src/tests/AbcEvidenceDump.cpp:1-204]()

## AgentPromptContractTest

`AgentPromptContractTest` validates consistency of LLM agent prompt contracts by verifying that specific system instruction phrases and quality control strings exist across source files.

The test reads `AgentController.cpp`, `AgentRequestRouter.cpp`, `CMakeLists.txt`, `AgentSettings.cpp`, `PythonRuntimeResolver.cpp`, `SmartAnalysisPage.qml`, and `MarkdownMessage.qml` [src/tests/AgentPromptContractTest.cpp:33-71](), checks a `requiredContract` list of strict instructions/constraints [src/tests/AgentPromptContractTest.cpp:74-135](), and asserts their presence using `containsAll` [src/tests/AgentPromptContractTest.cpp:14-25]().

```mermaid
graph TD
    A["AgentPromptContractTest"] --> B["Load AgentController.cpp"]
    A --> C["Load AgentRequestRouter.cpp"]
    A --> D["Load CMakeLists.txt"]
    A --> E["Load AgentSettings.cpp"]
    A --> F["Load PythonRuntimeResolver.cpp"]
    A --> G["Load SmartAnalysisPage.qml"]
    A --> H["Load MarkdownMessage.qml"]
    B & C & D & E & F & G & H --> I["Concatenate All Source Code"]
    J["Define requiredContract List"] --> K["Check if each item in requiredContract is present in concatenated source"]
    K -- "YES" --> L["Test Passed"]
    K -- "NO" --> M["Test Failed: Missing Contract Item"]
```
Sources:
* [src/tests/AgentPromptContractTest.cpp:1-140]()

## DeviceRuntimeControllerTest

`DeviceRuntimeControllerTest` tests `DeviceRuntimeController` package handling and metadata refresh workflows.

Steps performed:
1. Initializes `QCoreApplication` [src/tests/DeviceRuntimeControllerTest.cpp:103-106]().
2. Invokes `verifyScreenResolutionParser()` test hook under `REARK_DEVICE_RUNTIME_TESTING` to validate `hdc` display parsing [src/tests/DeviceRuntimeControllerTest.cpp:57-96]().
3. Reads the original bundle name from a sample HAP [src/tests/DeviceRuntimeControllerTest.cpp:125]().
4. Instantiates `DeviceRuntimeController` [src/tests/DeviceRuntimeControllerTest.cpp:130](), refreshes launch metadata, and verifies bundle identity match [src/tests/DeviceRuntimeControllerTest.cpp:131-137]().
5. Rewrites the package identity using `HarmonyPackageRewriter::rewriteBundleIdentity` into a temporary directory [src/tests/DeviceRuntimeControllerTest.cpp:139-156]().
6. Refreshes launch metadata for the rewritten package and asserts the new bundle identifier [src/tests/DeviceRuntimeControllerTest.cpp:162-168]().

```mermaid
graph TD
    A["main(argc, argv)"] --> B["Initialize QCoreApplication"]
    B --> C["Verify Screen Resolution Parser"]
    C -- "FAIL" --> F["Exit 1"]
    C -- "PASS" --> D["Validate Command Line Arguments: sample.hap, app_packing_tool.jar"]
    D -- "FAIL" --> F
    D -- "PASS" --> E["Get Original Bundle Name from sample.hap"]
    E -- "FAIL" --> F
    E -- "PASS" --> G["Instantiate DeviceRuntimeController"]
    G --> H["Refresh Launch Metadata for Original HAP"]
    H -- "Timeout/Mismatch" --> F
    H -- "Success" --> I["Create Temporary Directory"]
    I --> J["Rewrite Bundle Identity of HAP using HarmonyPackageRewriter"]
    J -- "FAIL" --> F
    J -- "PASS" --> K["Refresh Launch Metadata for Rewritten HAP"]
    K -- "Timeout/Mismatch" --> F
    K -- "Success" --> L["Test Passed"]
```
Sources:
* [src/tests/DeviceRuntimeControllerTest.cpp:1-177]()

## InstallSamplesSmokeTest (PowerShell)

The `InstallSamplesSmokeTest` validates the rewrite-sign-install pipeline across physical devices via PowerShell orchestration.

The pipeline comprises:
1. **Target Validation**: Ensuring an `hdc`-connected HarmonyOS device in debug mode.
2. **Sample Selection**: Iterating over sample packages (`Bridge.hap`, `contacts.hap`, `fpt-default-signed.app`, `EasyHap-default-unsigned.app`) [samples/Bridge.hap:1](), [samples/contacts.hap:1](), [samples/fpt-default-signed.app:1](), [samples/EasyHap-default-unsigned.app:1]().
3. **Rewrite**: Altering bundle identifiers via `HarmonyPackageRewriter`.
4. **Sign**: Re-signing packages via `HarmonyHapSigner`.
5. **Install & Cleanup**: Deploying packages via `HdcDeviceBackend::installRequest`, optionally executing them, and uninstalling afterwards.

```mermaid
graph TD
    A["Start PowerShell Script"] --> B["Ensure HarmonyOS Device Connected & Debug Mode"]
    B --> C["Select Sample HAP (e.g., Bridge.hap)"]
    C --> D["HarmonyPackageRewriter::rewriteBundleIdentity"]
    D --> E["HarmonyHapSigner::signCommand"]
    E --> F["HdcDeviceBackend::installRequest"]
    F --> G["Installation Successful?"]
    G -- "YES" --> H["Launch Application (Optional)"]
    H --> I["HdcDeviceBackend::uninstallRequest"]
    I --> J["Test Passed"]
    G -- "NO" --> K["Test Failed: Installation Error"]
    K --> L["Report Error"]
    J --> M["Repeat for other sample HAPs"]
    M --> N["End PowerShell Script"]
```
Sources:
* [installer/ReArk.iss:48-49]()
* [samples/Bridge.hap:1]()
* [samples/contacts.hap:1]()
* [samples/fpt-default-signed.app:1]()
* [samples/EasyHap-default-unsigned.app:1]()

## Sample Files for Testing

ReArk bundles various fixtures under `samples/` to support testing and analysis:
- `samples/shctf.zip`: Zipped APP archive used for CTF-oriented analysis case studies [samples/shctf.zip:1]().
- `samples/Bridge.hap`: Standard entry HAP containing `EntryAbility` definitions [samples/Bridge.hap:1](), [samples/Bridge.hap:2]().
- `samples/contacts.hap`: Sample application package containing `ets/modules.abc` [samples/contacts.hap:1](), [samples/contacts.hap:2]().
- `samples/fpt-default-signed.app`: Pre-signed application bundle (`com.koishi.fpt`) [samples/fpt-default-signed.app:1](), [samples/fpt-default-signed.app:7]().
- `samples/EasyHap-default-unsigned.app`: Unsigned application bundle (`com.zjuctf2024.easyhap`) used to exercise signing workflows [samples/EasyHap-default-unsigned.app:1](), [samples/EasyHap-default-unsigned.app:3]().

Sources:
* [samples/shctf.zip:1]()
* [samples/Bridge.hap:1]()
* [samples/contacts.hap:1]()
* [samples/fpt-default-signed.app:1]()
* [samples/EasyHap-default-unsigned.app:1]()

---

# Page: Localization and Release Management

# Localization and Release Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/release-management.md](docs/release-management.md)
- [installer/ReArk.iss](installer/ReArk.iss)
- [src/controller/AgentRequestRouter.cpp](src/controller/AgentRequestRouter.cpp)
- [src/controller/AgentRequestRouter.h](src/controller/AgentRequestRouter.h)
- [src/controller/LanguageController.cpp](src/controller/LanguageController.cpp)
- [src/controller/LanguageController.h](src/controller/LanguageController.h)
- [src/controller/ReleaseNotesLocalizer.cpp](src/controller/ReleaseNotesLocalizer.cpp)
- [src/controller/ReleaseNotesLocalizer.h](src/controller/ReleaseNotesLocalizer.h)
- [src/core/Translator.cpp](src/core/Translator.cpp)
- [src/tests/AgentPromptContractTest.cpp](src/tests/AgentPromptContractTest.cpp)

</details>



The ReArk localization and release management systems ensure the application remains accessible to international users and provides a seamless update and packaging experience. This infrastructure bridges the gap between the C++ backend (which handles update logic, translation loading, and packaging dependencies) and the QML frontend (which displays translated strings and release notes).

### System Overview

ReArk utilizes a multi-layered approach to handle language, lifecycle management, and distribution:
1.  **Internationalization (i18n)**: Built on Qt's translation framework, utilizing `.ts` and `.qm` files to localize the UI at runtime [resources/translations/reark_zh_CN.ts:1-3]().
2.  **Release Management**: A specialized pipeline for fetching GitHub releases, comparing semantic versions, and parsing multi-language release notes using a custom Markdown tagging system [src/controller/ReleaseNotesLocalizer.cpp:43-60]().
3.  **Language Control**: A centralized controller that manages the current locale and persists user preferences via `QSettings` [src/controller/LanguageController.cpp:21-28]().
4.  **Packaging and Installers**: Deployment scripts and bundling configurations (including Inno Setup scripts and runtime ICU dependency handling) for Windows distribution [installer/ReArk.iss:1-25](), [docs/release-management.md:104-112]().

### Entity Space Mapping

The following diagram maps natural language concepts to their corresponding code entities within the localization, update, and release subsystems.

**Entity Association Diagram**
```mermaid
graph TD
    subgraph "Natural_Language_Space"
        A["UITranslation"]
        B["LanguageSwitching"]
        C["UpdateCheck"]
        D["ReleaseNotes"]
        E["InstallerScript"]
    end

    subgraph "Code_Entity_Space"
        A1["reark_zh_CN.ts"]
        A2["Translator.cpp"]
        B1["LanguageController"]
        C1["UpdateController"]
        D1["ReleaseNotesLocalizer"]
        D2["UpdateWindow.qml"]
        E1["ReArk.iss"]
    end

    A --- A1
    A --- A2
    B --- B1
    C --- C1
    D --- D1
    D --- D2
    E --- E1

    B1 -- "notifies" --> C1
    C1 -- "uses" --> D1
```
**Sources:** [src/controller/LanguageController.h:1-10](), [src/controller/ReleaseNotesLocalizer.h:7-12](), [installer/ReArk.iss:1-10]().

---

## Internationalization (i18n) System

The i18n system is responsible for providing a localized experience, primarily targeting English and Chinese (Simplified). The core logic resides in the `LanguageController` [src/controller/LanguageController.h:10-36](), which manages the application's locale state and interacts with the `Translator` class [src/core/Translator.h:1-27]() to load binary `.qm` files at runtime.

### Key Aspects
*   **Language Override & Persistence**: Users can switch languages dynamically via the UI, storing preferences in `QSettings` under the `Language` group with the `Locale` key [src/controller/LanguageController.cpp:11-15]().
*   **Runtime Locale Detection**: If no user override is present, `LanguageController` evaluates system UI languages to default to a supported locale (English or Chinese Simplified) [src/controller/LanguageController.cpp:112-127]().
*   **QML Integration**: Context mapping leverages Qt's translation pipeline, allowing QML components to dynamically retranslate when `languageChanged` is emitted [src/controller/LanguageController.h:26-26]().

For detailed coverage of translation file structures, QML context mappings, and menu integration, see **[Internationalization (i18n) System](#9.1)**.

**Sources:** [src/controller/LanguageController.cpp:1-127](), [src/controller/LanguageController.h:1-38]().

---

## Update System and Release Notes

The update system provides automated version checking against GitHub Releases, coupled with a localized release notes parser and Windows packaging scripts.

### Update Workflow and Localization
The `UpdateController` queries the GitHub Releases API (`https://api.github.com/repos/lkimuk/ReArk/releases/latest`) [docs/release-management.md:54-58]() and compares tag names against the running version [docs/release-management.md:67-67](). When update notes contain multi-language blocks using `<!-- reark:lang=<locale> -->` tags, the `ReleaseNotesLocalizer` parses and extracts the appropriate section for the active user locale [src/controller/ReleaseNotesLocalizer.cpp:43-60]().

**Update Check Flow**
```mermaid
sequenceDiagram
    participant UI as UpdateWindow.qml
    participant UC as UpdateController
    participant RNL as ReleaseNotesLocalizer
    participant GH as GitHub API

    UC->>GH: GET /releases/latest
    GH-->>UC: JSON (version, body, url)
    UC->>UC: isNewerVersion(candidate, current)
    UC->>RNL: selectForLocales(body, userLocales)
    RNL-->>UC: Localized Markdown
    UC->>UI: updateAvailable(version, changelog, ...)
    UI->>UI: Render MarkdownMessage
```
**Sources:** [src/controller/ReleaseNotesLocalizer.cpp:66-75](), [docs/release-management.md:54-68]().

### Packaging and Windows Dependencies
ReArk bundles installation scripts via Inno Setup (`installer/ReArk.iss`) [installer/ReArk.iss:1-55]() which package build outputs, configure desktop shortcuts, and support multi-language installer prompts. Additionally, Windows runtime builds explicitly manage direct ICU dependencies (`icuuc.dll`, `icuin.dll`, `icu.dll`) required by Qt 6 to prevent loader termination on systems lacking global ICU libraries [docs/release-management.md:102-113]().

For full details on semantic version comparison, changelog formatting rules, Inno Setup configurations, and release management guidelines, see **[Update System and Release Notes](#9.2)**.

**Sources:** [src/controller/ReleaseNotesLocalizer.cpp:1-95](), [installer/ReArk.iss:1-55](), [docs/release-management.md:1-125]().

---

### Component Summary Table

| Component | Responsibility | Primary Files |
| :--- | :--- | :--- |
| **LanguageController** | Manages locale state, user preferences, and system fallback. | `LanguageController.cpp` [src/controller/LanguageController.cpp:1-127]() |
| **Translator** | Handles Qt translation object installation and engine retranslation. | `Translator.cpp` [src/core/Translator.cpp:1-42]() |
| **UpdateController** | Interfaces with GitHub Releases API and throttles checks. | `UpdateController.cpp` |
| **ReleaseNotesLocalizer** | Parses and filters Markdown release bodies via `reark:lang` blocks. | `ReleaseNotesLocalizer.cpp` [src/controller/ReleaseNotesLocalizer.cpp:1-95]() |
| **Installer Script** | Inno Setup packaging script for Windows distribution. | `ReArk.iss` [installer/ReArk.iss:1-55]() |

**Sources:** [src/controller/LanguageController.h:1-38](), [src/controller/ReleaseNotesLocalizer.h:1-14](), [installer/ReArk.iss:1-55]().

---

# Page: Internationalization (i18n) System

# Internationalization (i18n) System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [README.zh-CN.md](README.zh-CN.md)
- [resources/translations/reark_zh_CN.ts](resources/translations/reark_zh_CN.ts)
- [src/controller/LanguageController.cpp](src/controller/LanguageController.cpp)
- [src/controller/LanguageController.h](src/controller/LanguageController.h)
- [src/core/Translator.cpp](src/core/Translator.cpp)
- [src/ui/qml/ReArk/AboutWindow.qml](src/ui/qml/ReArk/AboutWindow.qml)
- [src/ui/qml/ReArk/AppMenuBar.qml](src/ui/qml/ReArk/AppMenuBar.qml)
- [src/ui/qml/ReArk/CompactMenu.qml](src/ui/qml/ReArk/CompactMenu.qml)

</details>



## Purpose and Scope

This page covers the internationalization (i18n) and localization architecture of ReArk. The system provides robust multi-language support—primarily targeting English (`en_US`) and Simplified Chinese (`zh_CN`)—allowing dynamic runtime language switching without requiring an application restart. Key topics include `LanguageController` state management, `Translator` Qt `.ts`/`.qm` loading, translation file structures, QML context mapping, runtime locale detection, bilingual README documentation, and menu-bar integration.

Sources: [src/controller/LanguageController.h:10-36](), [src/core/Translator.cpp:7-42](), [resources/translations/reark_zh_CN.ts:1-3]()

---

## Architecture Overview and Data Flow

The i18n system bridges natural language specifications with compiled Qt binaries and QML runtime contexts. 

### Translation Flow: From Natural Language to Binary Resource

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        CN["SimplifiedChinese"]
        EN["English"]
    end

    subgraph "CodeEntitySpace"
        TS["reark_zh_CN.ts"]
        QM["reark_zh_CN.qm"]
        LC["LanguageController"]
        TR["Translator"]
        QML["QQmlEngine"]
    end

    CN --> TS
    TS -- "lrelease" --> QM
    LC -- "switchLanguage()" --> TR
    TR -- "load()" --> QM
    TR -- "installTranslator()" --> QML
    QML -- "retranslate()" --> EN
```

Sources: [src/controller/LanguageController.cpp:40-57](), [src/core/Translator.cpp:13-33](), [resources/translations/reark_zh_CN.ts:1-3]()

---

## LanguageController and Translator Implementation

### LanguageController
`LanguageController` acts as the central authority for application locale state [src/controller/LanguageController.h:10-36](). It persists user choices via `QSettings` under the `Language` group and coordinates translation application [src/controller/LanguageController.cpp:17-57]().

*   `switchLanguage(const QString& locale)`: Normalizes the input locale, applies it via the translator, saves the setting, and emits `languageChanged()` if the user language state changes [src/controller/LanguageController.cpp:40-57]().
*   `clearLanguageOverride()`: Removes the saved locale override from `QSettings` and falls back to the system locale [src/controller/LanguageController.cpp:64-77]().
*   `resetLanguage()`: Alias for clearing the override [src/controller/LanguageController.cpp:59-63]().

### Translator
`Translator` encapsulates `QTranslator` and manages the lifecycle of binary `.qm` translation files [src/core/Translator.cpp:7-42]().

*   `switchLanguage(const QString& locale)`: Removes existing translators, loads `:/i18n/reark_%1.qm` from the Qt resource system, installs the new translator into `QCoreApplication`, and invokes `QQmlEngine::retranslate()` to instantly update all active QML bindings [src/core/Translator.cpp:13-33]().
*   `resetLanguage()`: Removes active custom translators and triggers retranslation back to application defaults [src/core/Translator.cpp:35-42]().

Sources: [src/controller/LanguageController.cpp:17-77](), [src/controller/LanguageController.h:10-36](), [src/core/Translator.cpp:7-42]()

---

## Translation File Structure (`.ts`) and QML Contexts

ReArk organizes translations using standard Qt XML Translation Source (`.ts`) files (e.g., `resources/translations/reark_zh_CN.ts`) [resources/translations/reark_zh_CN.ts:1-3](). Messages are scoped by QML context names corresponding to UI component file names or object contexts.

| Context | Source String | Translation (`zh_CN`) |
| :--- | :--- | :--- |
| `AbcEvidenceDrawer` | `ABC Evidence` | `ABC迹索` |
| `AbcEvidenceDrawer` | `Literal` | `字面量` |
| `AbcEvidenceDrawer` | `XRefs` | `交叉引用` |
| `AppMenuBar` | `File` | `文件` |

Sources: [resources/translations/reark_zh_CN.ts:4-36](), [src/ui/qml/ReArk/AppMenuBar.qml:176-176]()

---

## Runtime Locale Detection and Persistence

When the application launches without a pre-existing user preference in `QSettings`, `LanguageController` performs automated runtime locale detection:

1.  It queries `QLocale::system().uiLanguages()` to retrieve the operating system's preferred language list [src/controller/LanguageController.cpp:112-115]().
2.  It iterates through the list, normalizing and matching against supported locales (`zh_CN` or `en_US`) using `normalizedSupportedLocale()` [src/controller/LanguageController.cpp:103-110](), [src/controller/LanguageController.cpp:116-127]().
3.  User overrides are stored persistently in `QSettings` under the key `Language/Locale` [src/controller/LanguageController.cpp:21-28](), [src/controller/LanguageController.cpp:47-50]().

Sources: [src/controller/LanguageController.cpp:21-28](), [src/controller/LanguageController.cpp:47-50](), [src/controller/LanguageController.cpp:103-127]()

---

## Bilingual READMEs and Documentation Localization

To support international users and developers, ReArk maintains bilingual project documentation at the repository root:
*   `README.md`: Primary English landing documentation introducing ReArk's purpose, installation steps, features, and platform requirements [README.md:1-83]().
*   `README.zh-CN.md`: Simplified Chinese translation of the primary README, cross-linked at the header level [README.zh-CN.md:1-83]().

Sources: [README.md:1-3](), [README.zh-CN.md:1-3]()

---

## UI Integration and AppMenuBar

Language switching is exposed directly to the user through the application menu bar (`AppMenuBar.qml`), which connects user menu choices to backend controller methods [src/ui/qml/ReArk/AppMenuBar.qml:173-219]().

### Language Switching Interaction Flow

```mermaid
sequenceDiagram
    participant User as User
    participant Menu as AppMenuBar.qml
    participant Controller as LanguageController
    participant Trans as Translator
    participant Engine as QQmlEngine

    User->>Menu: SelectLanguageOption
    Menu->>Controller: switchLanguage("zh_CN")
    Controller->>Controller: SaveToQSettings
    Controller->>Trans: switchLanguage("zh_CN")
    Trans->>Trans: load("reark_zh_CN.qm")
    Trans->>Engine: retranslate()
    Engine-->>Menu: UpdateUIText
```

Sources: [src/ui/qml/ReArk/AppMenuBar.qml:173-219](), [src/controller/LanguageController.cpp:40-57](), [src/core/Translator.cpp:28-31]()

---

# Page: Update System and Release Notes

# Update System and Release Notes

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CMakeLists.txt](CMakeLists.txt)
- [VERSION](VERSION)
- [app_icon.rc.in](app_icon.rc.in)
- [docs/release-management.md](docs/release-management.md)
- [docs/shctf-analysis-path.md](docs/shctf-analysis-path.md)
- [installer/ReArk.iss](installer/ReArk.iss)
- [src/controller/AgentRequestRouter.cpp](src/controller/AgentRequestRouter.cpp)
- [src/controller/AgentRequestRouter.h](src/controller/AgentRequestRouter.h)
- [src/controller/PythonRuntimeResolver.cpp](src/controller/PythonRuntimeResolver.cpp)
- [src/controller/ReleaseNotesLocalizer.cpp](src/controller/ReleaseNotesLocalizer.cpp)
- [src/controller/ReleaseNotesLocalizer.h](src/controller/ReleaseNotesLocalizer.h)
- [src/controller/UpdateController.cpp](src/controller/UpdateController.cpp)
- [src/controller/UpdateController.h](src/controller/UpdateController.h)
- [src/tests/AgentPromptContractTest.cpp](src/tests/AgentPromptContractTest.cpp)
- [src/ui/qml/ReArk/SettingsWindow.qml](src/ui/qml/ReArk/SettingsWindow.qml)
- [src/ui/qml/ReArk/StartPage.qml](src/ui/qml/ReArk/StartPage.qml)
- [src/ui/qml/ReArk/UpdateWindow.qml](src/ui/qml/ReArk/UpdateWindow.qml)

</details>



The Update System in ReArk provides a robust mechanism for notifying users of new versions, fetching release metadata from GitHub, parsing localized changelogs, packaging distributions via Inno Setup, and managing build versions. It ensures that updates are checked periodically without manual intervention while respecting user bandwidth through intelligent throttling.

## UpdateController: The Update Lifecycle

`UpdateController` is the central C++ component responsible for orchestrating the update check process. It communicates with the GitHub Releases API to retrieve the latest version information and compares it against the current application version.

### Key Implementation Details

- **API Endpoint**: The system queries the GitHub "latest" release endpoint: `https://api.github.com/repos/lkimuk/ReArk/releases/latest` [src/controller/UpdateController.cpp:23-23]().
- **Throttling**: To avoid excessive API calls, automatic checks are throttled using `kAutomaticCheckIntervalSeconds` (set to 24 hours) [src/controller/UpdateController.cpp:28-28]().
- **Persistence**: The timestamp of the last successful check is stored in `QSettings` under the key `lastAutomaticCheckUtc` [src/controller/UpdateController.cpp:26-27]().
- **Version Comparison**: The `isNewerVersion` function splits version strings into integer parts (Major.Minor.Patch) to perform a semantic comparison, ensuring that "v0.2.0" is correctly identified as older than "0.2.1" [src/controller/UpdateController.cpp:54-67]().

### Data Flow for Update Checks

The following diagram illustrates the sequence from the initial check request to the UI notification.

**Update Check Sequence**
```mermaid
sequenceDiagram
    participant UI as "UpdateWindow.qml"
    participant UC as "UpdateController"
    participant NAM as "QNetworkAccessManager"
    participant GH as "GitHub API"

    UI->>UC: "checkForUpdates(silent=false)"
    UC->>UC: "setChecking(true)"
    UC->>NAM: "get(QNetworkRequest)"
    NAM->>GH: "GET /releases/latest"
    GH-->>NAM: "JSON Response (200 OK)"
    NAM-->>UC: "handleLatestReleaseReply()"
    UC->>UC: "isNewerVersion(tag_name, currentVersion)"
    alt "New Version Found"
        UC->>UI: "updateAvailable(version, changelog, url, date)"
    else "No Update"
        UC->>UI: "noUpdateAvailable()"
    end
    UC->>UC: "setChecking(false)"
```
**Sources:** [src/controller/UpdateController.h:27-40](), [src/controller/UpdateController.cpp:98-122](), [src/controller/UpdateController.cpp:192-193]()

---

## ReleaseNotesLocalizer: Multi-language Support

ReArk supports localized release notes within a single GitHub Release body. The `ReleaseNotesLocalizer` class parses the Markdown content to extract blocks specific to the user's current locale.

### Language Block Syntax
As defined in the release management guide, contributors should use specific HTML comments to wrap localized content [docs/release-management.md:11-25]():

```markdown
<!-- reark:lang=en -->
English content here...
<!-- /reark:lang -->

<!-- reark:lang=zh-CN -->
中文更新内容...
<!-- /reark:lang -->
```

### Selection Logic
The selection logic follows a strict fallback hierarchy [docs/release-management.md:29-36]():
1.  **Exact Match**: Matches the current UI locale (e.g., `zh-CN`).
2.  **Language Match**: Matches the primary language (e.g., `en` if `en-US` is requested).
3.  **English Fallback**: Defaults to the `en` block if the specific locale is missing.
4.  **First Block Fallback**: If no English block exists, it selects the first available `reark:lang` block.
5.  **Legacy Fallback**: If no blocks are found, the entire raw body is displayed.

**Sources:** [docs/release-management.md:7-38]()

---

## UpdateWindow UI Implementation

The `UpdateWindow.qml` provides a modal dialog that presents the new version's highlights to the user.

### UI Components
- **Markdown Rendering**: The changelog is rendered using `MarkdownMessage.qml`, allowing for rich text formatting (bolding, lists, tables) directly from the GitHub release body [src/ui/qml/ReArk/UpdateWindow.qml:105-116]().
- **Release Summary**: A formatted string displaying the version number and release date at the top of the window [src/ui/qml/ReArk/UpdateWindow.qml:70-78]().
- **Persistence & Navigation**: Users can click "Open Release Page" to visit the GitHub URL via `QDesktopServices` or "Later" to dismiss the prompt [src/ui/qml/ReArk/UpdateWindow.qml:159-172]().

### Debugging & Previews
Developers can preview the update UI without a real GitHub release by setting the environment variable `REARK_UPDATE_PREVIEW=1` in debug builds [docs/release-management.md:73-78](). This enables the `previewUpdateAvailable()` function in `UpdateController`, which injects mock data into the UI [src/controller/UpdateController.cpp:124-175]().

**Sources:** [src/ui/qml/ReArk/UpdateWindow.qml:7-50](), [src/controller/UpdateController.cpp:30-41](), [docs/release-management.md:86-100]()

---

## Packaging, Installer, and Version Generation

ReArk's version is centrally defined and propagated to CMake builds and Inno Setup installer scripts.

### Version Source and Build Integration
- **`VERSION` File**: The single source of truth for the project version (e.g., `0.2.0`) [VERSION:1-1]().
- **CMake Integration**: `CMakeLists.txt` reads the `VERSION` file at configure time, strips whitespace, and initializes the CMake project version (`project(ReArk VERSION ${PROJECT_VERSION} LANGUAGES C CXX)`) [CMakeLists.txt:3-5]().

### Inno Setup Installer Script (`ReArk.iss`)
The `installer/ReArk.iss` script bundles the deployment output into an installable executable package (`-setup`) [installer/ReArk.iss:20-20]():
- **App Metadata**: Configures `MyAppName` ("ReArk"), `MyAppVersion`, and `MyAppPublisher` ("Miles Li") [installer/ReArk.iss:1-3]().
- **Compression & Privileges**: Employs `lzma2` compression with `SolidCompression=yes` and runs with lowest user privileges (`PrivilegesRequired=lowest`) [installer/ReArk.iss:23-28]().
- **Files & Uninstall Cleanup**: Copies staging files from `..\deploy\{#MyPackageName}\*` to `{app}` and cleans up auxiliary artifacts like unsigned device agents on uninstall [installer/ReArk.iss:45-48]().

**Sources:** [CMakeLists.txt:1-5](), [installer/ReArk.iss:1-55](), [VERSION:1-1]()

---

## Release Management Guide

The `release-management.md` document serves as the authoring guide for maintainers to ensure updates are processed correctly by the application.

### Pre-release Checklist
Maintainers must verify several technical requirements before pushing a new tag [docs/release-management.md:114-125]():
- **Dependency Closure**: Ensure `icu.dll`, `icuin.dll`, and `icuuc.dll` are bundled for Windows, as they are direct dependencies of `Qt6Core.dll` [docs/release-management.md:104-113]().
- **I18n Sync**: Confirm that any new UI strings in the update window have been added to `reark_zh_CN.ts`.
- **Block Validation**: Run release notes localization tests to ensure the GitHub body Markdown blocks are valid and parseable [docs/release-management.md:123-123]().

### Entity Mapping & Architecture

The following diagrams map high-level update and release concepts to their specific code implementation entities.

**Update System Entity Map**
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        A["UpdateCheckThrottling"]
        B["LocalizedChangelogParsing"]
        C["SemanticVersionComparison"]
        D["UpdateWindowUI"]
    end

    subgraph "CodeEntitySpace"
        A --> UC_Const["UpdateController::kAutomaticCheckIntervalSeconds"]
        B --> RNL["ReleaseNotesLocalizer"]
        C --> UC_Func["UpdateController::isNewerVersion"]
        D --> UW["UpdateWindow.qml"]
        D --> MM["MarkdownMessage.qml"]
    end
```
**Sources:** [src/controller/UpdateController.cpp:28-28](), [src/controller/UpdateController.cpp:49-49](), [src/controller/ReleaseNotesLocalizer.h:1-10](), [src/ui/qml/ReArk/UpdateWindow.qml:105-105]()

**Installer and Versioning Entity Map**
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        E["CentralVersionSource"]
        F["CMakeProjectVersioning"]
        G["InnoSetupPackaging"]
    end

    subgraph "CodeEntitySpace"
        E --> V_File["VERSION"]
        F --> CM_Build["CMakeLists.txt"]
        G --> ISS_Script["ReArk.iss"]
    end
```
**Sources:** [CMakeLists.txt:3-5](), [installer/ReArk.iss:1-20](), [VERSION:1-1]()

---

# Page: CTF Analysis Workflow (SHCTF Case Study)

# CTF Analysis Workflow (SHCTF Case Study)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/shctf-analysis-path.md](docs/shctf-analysis-path.md)
- [samples/shctf.zip](samples/shctf.zip)
- [src/controller/UpdateController.cpp](src/controller/UpdateController.cpp)
- [src/controller/UpdateController.h](src/controller/UpdateController.h)
- [src/ui/qml/ReArk/SettingsWindow.qml](src/ui/qml/ReArk/SettingsWindow.qml)
- [src/ui/qml/ReArk/StartPage.qml](src/ui/qml/ReArk/StartPage.qml)
- [src/ui/qml/ReArk/UpdateWindow.qml](src/ui/qml/ReArk/UpdateWindow.qml)

</details>



This page documents the end-to-end methodology for analyzing HarmonyOS CTF (Capture The Flag) challenges using ReArk. It specifically focuses on the **SHCTF sample case study** [`samples/shctf.zip:1-1](), demonstrating how ReArk's static evidence extraction, AI-assisted script generation, and device runtime verification bridge the gap between binary analysis and flag recovery.

As a parent page, this section provides a high-level overview of the workflow. For detailed step-by-step guidance, refer to the child pages: **[Static Analysis Phase](#10.1)** and **[Dynamic Verification and Verifier Patching](#10.2)**.

Sources: [`docs/shctf-analysis-path.md:1-251](), [`samples/shctf.zip:1-1]()

---

## Overview of the Workflow

The analysis follows a structured pipeline designed to handle the unique constraints of the ArkTS (HarmonyOS) runtime, where source code may be obfuscated or unavailable, and logic is primarily contained within ABC (Ark Bytecode) files.

1. **Static Evidence Extraction**: Locating entry points and extracting cryptographic constants from ABC literals.
2. **Formula Reconstruction**: Mapping bytecode instructions to mathematical operations.
3. **Scripted Decoding**: Using Python to solve for the input without manual calculation errors.
4. **Device-Side Verification**: Installing the application and verifying the solution via `hilog` or file artifacts.
5. **Verifier Patching**: Modifying the binary to bypass complex input constraints for branch verification.

For high-level orchestration of these steps, see the `AgentController` which manages the tool pipeline `[src/controller/AgentController.cpp:65-68]()`.

Sources: [`docs/shctf-analysis-path.md:5-15](), [`src/controller/AgentController.cpp:65-68]()

---

## 1. Static Analysis Phase

The initial phase focuses on identifying the verification logic within the HAP package. In the SHCTF sample, the entry point is typically `Index.ets`, which handles UI events and triggers the encoding logic found in `encode.ets` `[docs/shctf-analysis-path.md:18-21]()`.

### Key Static Evidence Tools
ReArk provides specialized tools within the `AgentController` to extract evidence from the ABC file:
* `read_abc_literal`: Extracts hardcoded keys like the `secretKey` `[src/controller/AgentController.cpp:154-156]()`.
* `search_abc_strings`: Locates success/failure indicators (e.g., "口令正确！") `[src/controller/AgentController.cpp:157-159]()`.
* `analyze_abc_reference_flow`: Traces how user input flows from the UI into the `encode` function `[src/controller/AgentController.cpp:169-171]()`.

For a step-by-step guide on locating entry points, extracting constants, and reconstructing encoding formulas, see **[Static Analysis Phase](#10.1)**.

Sources: [`docs/shctf-analysis-path.md:18-35](), [`src/controller/AgentController.cpp:154-171]()

---

## 2. Dynamic Verification and Patching

Once a candidate password is recovered, it must be verified on a HarmonyOS device. This involves using the `DeviceRuntimeController` to install the HAP and simulate user interaction `[src/controller/DeviceRuntimeController.cpp:69-70]()`.

### Verification Methods
| Method | Description | Code Entity |
| :--- | :--- | :--- |
| **UI Automation** | Inputting the flag into the `Password` field and tapping "Check". | `UiAutomationBackend` `[src/device/UiAutomationBackend.h:17-18]()` |
| **Artifact Inspection** | Checking for files generated upon success (e.g., the `What` file). | `HdcDeviceBackend` `[src/device/HdcDeviceBackend.h:11-12]()` |
| **Log Monitoring** | Capturing `hilog` output for success signals. | `read_hilog` tool `[src/controller/AgentController.cpp:187-189]()` |

### The Verifier Patch Technique
If the flag is too long (e.g., 177 characters in SHCTF) to input reliably via shell, the `HarmonyPackageRewriter` can be used to patch the `secretKey` in the ABC file with a known value `[src/device/HarmonyPackageRewriter.h:13-14]()`. This allows researchers to verify that the "success" branch is reachable.

For details on device installation via HDC, UI automation input, and verifier patching, see **[Dynamic Verification and Verifier Patching](#10.2)**.

Sources: [`docs/shctf-analysis-path.md:132-175](), [`src/device/UiAutomationBackend.h:17-18](), [`src/device/HdcDeviceBackend.h:11-12](), [`src/device/HarmonyPackageRewriter.h:13-14]()

---

## System Mapping: Analysis to Code Entities

The following diagrams illustrate how analysis concepts map to specific classes and functions within the ReArk codebase.

### Diagram 1: Static Evidence Pipeline
This diagram bridges the natural language goal of "Extracting Constants" to the internal ABC evidence entities.

```mermaid
graph TD
    subgraph "Natural_Language_Space"
        A["Identify Secret Key"]
        B["Extract Math Constants"]
        C["Trace Input Flow"]
    end

    subgraph "Code_Entity_Space"
        A --> E1["read_abc_literal"]
        B --> E2["search_abc_strings"]
        C --> E3["analyze_abc_reference_flow"]
        
        E1 --> DC["DecompilerController"]
        E2 --> DC
        E3 --> DC
        
        DC --> HD["HyleDecompiler"]
    end
    
    style DC stroke-width:2px
    style HD stroke-width:2px
```
**Title:** Static Evidence Extraction Pipeline
Sources: [`src/controller/AgentController.cpp:154-171](), [`src/controller/DecompilerController.h:53-54](), [`src/core/HyleDecompiler.h:5-6]()

### Diagram 2: Device Verification Lifecycle
This diagram maps the "Verification" workflow to the runtime backends and package manipulation logic.

```mermaid
graph LR
    subgraph "Natural_Language_Space"
        Input["Input Password"]
        Check["Check Result"]
        Patch["Bypass Logic"]
    end

    subgraph "Code_Entity_Space"
        Input --> UI["UiAutomationBackend::tapRequest"]
        Check --> HDC["HdcDeviceBackend::hilogRequest"]
        Patch --> PR["HarmonyPackageRewriter::rewriteAbcString"]
        
        UI --> DRC["DeviceRuntimeController"]
        HDC --> DRC
        PR --> DRC
    end
```
**Title:** Device Runtime Verification and Patching Flow
Sources: [`src/device/UiAutomationBackend.cpp:17-18](), [`src/device/HdcDeviceBackend.cpp:11-12](), [`src/device/HarmonyPackageRewriter.cpp:13-14](), [`src/controller/DeviceRuntimeController.cpp:69-70]()

---

## SHCTF Case Study Summary

The SHCTF sample utilizes a custom modular encoding formula:
`encoded = ((39 * (c - 32) + 50) % 95) + 32` `[docs/shctf-analysis-path.md:80]()`.

A critical failure point in manual analysis is the conversion of hex constants like `0x1d4b42` (decimal `1919810`) `[docs/shctf-analysis-path.md:65]`. ReArk avoids this by using the `run_analysis_script` tool to execute Python-based decoding directly against extracted ABC evidence `[docs/shctf-analysis-path.md:102-115]()`.

### Analysis Checklist
1. **Locate** `encode(passwd) == secretKey` in the decompiled ABC `[docs/shctf-analysis-path.md:39]()`.
2. **Extract** `secretKey` (177 chars) using `read_abc_literal` `[docs/shctf-analysis-path.md:52]()`.
3. **Calculate** inverse modular elements via Python script `[docs/shctf-analysis-path.md:102-115]()`.
4. **Verify** via `DeviceRuntimeController` using either direct input or a patched HAP `[docs/shctf-analysis-path.md:165-174]()`.

Sources: [`docs/shctf-analysis-path.md:39-174](), [`src/controller/AgentController.cpp:117-120]()

---

# Page: Static Analysis Phase

# Static Analysis Phase

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/shctf-analysis-path.md](docs/shctf-analysis-path.md)
- [samples/Bridge.hap](samples/Bridge.hap)
- [samples/EasyHap-default-unsigned.app](samples/EasyHap-default-unsigned.app)
- [samples/contacts.hap](samples/contacts.hap)
- [samples/fpt-default-signed.app](samples/fpt-default-signed.app)
- [src/CMakeLists.txt](src/CMakeLists.txt)
- [src/controller/AgentController.cpp](src/controller/AgentController.cpp)
- [src/controller/UpdateController.cpp](src/controller/UpdateController.cpp)
- [src/controller/UpdateController.h](src/controller/UpdateController.h)
- [src/tests/HyleAbcEvidenceTest.cpp](src/tests/HyleAbcEvidenceTest.cpp)
- [src/ui/qml/ReArk/SettingsWindow.qml](src/ui/qml/ReArk/SettingsWindow.qml)
- [src/ui/qml/ReArk/StartPage.qml](src/ui/qml/ReArk/StartPage.qml)
- [src/ui/qml/ReArk/UpdateWindow.qml](src/ui/qml/ReArk/UpdateWindow.qml)

</details>



## Purpose and Scope
The static analysis phase in ReArk provides a systematic, step-by-step methodology to recover application logic, cryptographic parameters, and encoding formulas from HarmonyOS package files (`.hap`, `.app`) and Ark Bytecode (`.abc`) files without executing them. Utilizing tools in `HyleDecompiler` and `HyleAbcEvidenceTest`, this phase focuses on locating entry points, extracting literals and cross-references, recovering constants, and reconstructing mathematical formulas as outlined in the SHCTF case study [docs/shctf-analysis-path.md:5-25](), [src/tests/HyleAbcEvidenceTest.cpp:68-118]().

Sources: [docs/shctf-analysis-path.md:5-25](), [src/tests/HyleAbcEvidenceTest.cpp:68-118]()

## Entry Point Identification
Locating the core application logic requires scanning package structures for specific entry points. ReArk's decompilation pipeline processes these source and bytecode files through `HyleDecompiler::openFile` and `HyleDecompiler::readAbcTreeEvidence` [src/tests/HyleAbcEvidenceTest.cpp:68-83]().

| Entry Point | Target Module / File | Purpose & Role |
| :--- | :--- | :--- |
| UI Entry | `Index.ets` | Handles view layouts, user inputs, validation callbacks, and success/failure UI triggers [docs/shctf-analysis-path.md:20-20]() |
| Logic Module | `encode.ets` | Contains transformation functions, character encoding algorithms, and constant multipliers [docs/shctf-analysis-path.md:21-21]() |
| Bytecode Truth | `modules.abc` | Ark Bytecode archive housing literal arrays, method definitions, and executable instruction flows [docs/shctf-analysis-path.md:23-23](), [src/tests/HyleAbcEvidenceTest.cpp:77-83]() |

### Entry Point Discovery Flow
```mermaid
graph TD
    UserGoal["LocateLogicEntryPoint"] --> PackageScan["IdentifyCoreModules"]
    PackageScan --> MW["MainWorkspace.qml"]
    MW --> DC["DecompilerController"]
    DC --> HD["HyleDecompiler::openFile"]
    HD --> Index["Index.ets"]
    HD --> Encode["encode.ets"]
    HD --> ABC["modules.abc"]
```
Sources: [src/tests/HyleAbcEvidenceTest.cpp:68-83](), [docs/shctf-analysis-path.md:16-25]()

## ABC Evidence Extraction Pipeline
When high-level source files are obfuscated or stripped, the ABC evidence system extracts structured data directly from Ark Bytecode. Functions defined in `HyleDecompiler` allow querying literal arrays, searching strings, finding cross-references, and analyzing argument flows [src/tests/HyleAbcEvidenceTest.cpp:77-147]().

### Core ABC Evidence Functions
*   `readAbcLiteralEvidence`: Extracts raw literal data from container offsets (e.g., `literal@0x...`), essential for recovering long `secretKey` strings [src/tests/HyleAbcEvidenceTest.cpp:123-127]().
*   `searchAbcStringEvidence` / `searchAllAbcStrings`: Scans ABC scopes for literal patterns or matching strings [src/tests/HyleAbcEvidenceTest.cpp:85-105]().
*   `findAbcXrefEvidence`: Traces bytecode cross-references pointing to specific literals or methods [src/tests/HyleAbcEvidenceTest.cpp:130-138]().
*   `findAbcCallArgumentFlowEvidence`: Traces how arguments flow into function calls to verify parameter propagation [src/tests/HyleAbcEvidenceTest.cpp:143-147]().

### Data Flow: Evidence Request Sequence
```mermaid
sequenceDiagram
    participant Test as HyleAbcEvidenceTest.cpp
    participant HD as HyleDecompiler
    participant ABC as modules.abc

    Test->>HD: readAbcTreeEvidence(context, path, pathQuery, ...)
    HD->>ABC: Parse ABC File Structure
    ABC-->>HD: Literal Tree Structure
    HD-->>Test: Formatted Tree Evidence (# status: ok)
    Test->>HD: readAbcLiteralEvidence(context, path, pathQuery, offset, ...)
    HD->>ABC: Read Literal Container
    ABC-->>HD: Raw Literal Bytes
    HD-->>Test: Formatted Literal Evidence
```
Sources: [src/tests/HyleAbcEvidenceTest.cpp:77-127]()

## Constant Recovery and Formula Reconstruction
Static analysis of cryptographic and validation routines requires precise extraction of numeric constants. Manual calculations often fail due to base conversion errors (e.g., misinterpreting hexadecimal constants like `0x1d4b42` as `1917762` instead of the correct decimal `1919810`) [docs/shctf-analysis-path.md:60-65]().

### SHCTF Encoding Parameters Table
| Parameter | Hex Constant | Decimal Value | Role in Formula |
| :--- | :--- | :--- | :--- |
| `secretKey` | Literal Array | 177-char String | Expected comparison target for encoded input [docs/shctf-analysis-path.md:49-53]() |
| `v1` | `0x5f` | `95` | ASCII printable range size [docs/shctf-analysis-path.md:59-59]() |
| `v2` | `0x1d4b42` | `1919810` | Modular arithmetic addition constant [docs/shctf-analysis-path.md:60-60]() |
| `v3` | `0x1bf52` | `114514` | Modular arithmetic multiplication constant [docs/shctf-analysis-path.md:61-61]() |
| `v4` | `0x20` | `32` | Printable ASCII range start offset [docs/shctf-analysis-path.md:62-62]() |

### Formula Derivation and Simplification
From the decompiled ABC semantics, the forward encoding relation is:
```text
encoded = ((114514 * (c - 32) + 1919810) % 95) + 32
```
Reducing modulo `95`:
```text
114514 % 95 = 39
1919810 % 95 = 50
encoded = ((39 * (c - 32) + 50) % 95) + 32
```
The inverse decoding formula used in verification scripts computes `c` from each encoded character `e` in the `secretKey` [docs/shctf-analysis-path.md:90-96]().

Sources: [docs/shctf-analysis-path.md:49-96]()

## Verification and Scripting
To eliminate manual calculation errors, ReArk encourages validating recovered formulas using structured Python scripts. The static verification asserts that encoding the derived password matches the extracted `secretKey` exactly [docs/shctf-analysis-path.md:98-128]().

```python
secret = "r.k)4|)k[.)cq.#kkqPPq4UJq)UJ.w4qDUDr9fP??)P9D)P#?ff)kw[#PPqwU)?wqrD#r|k4[k.?|rD[[4Jq#k)|fr49DUJ|Pf4D#Jrr9PqP|J.9qJUrfD4|UJq|[9r4UU?[#wPk#)9D#P.JDUwtP)P,f?P4fPJ)rrswqJ4r.zuq).PL9"

def decode_char(e: str) -> str:
    return chr((39 * ((ord(e) - 82) % 95) % 95) + 32)

def encode_char(c: str) -> str:
    return chr(((114514 * (ord(c) - 32) + 1919810) % 95) + 32)

password = "".join(decode_char(ch) for ch in secret)
assert len(password) == len(secret) == 177
assert "".join(encode_char(ch) for ch in password) == secret
```
This verification step ensures correctness before proceeding to device runtime testing or verifier patching [docs/shctf-analysis-path.md:112-115]().

Sources: [docs/shctf-analysis-path.md:98-128]()

---

# Page: Dynamic Verification and Verifier Patching

# Dynamic Verification and Verifier Patching

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/shctf-analysis-path.md](docs/shctf-analysis-path.md)
- [src/controller/DeviceRuntimeController.cpp](src/controller/DeviceRuntimeController.cpp)
- [src/controller/DeviceRuntimeController.h](src/controller/DeviceRuntimeController.h)
- [src/controller/UpdateController.cpp](src/controller/UpdateController.cpp)
- [src/controller/UpdateController.h](src/controller/UpdateController.h)
- [src/device/HarmonyPackageRewriter.cpp](src/device/HarmonyPackageRewriter.cpp)
- [src/device/HarmonyPackageRewriter.h](src/device/HarmonyPackageRewriter.h)
- [src/tests/HarmonyPackageRewriterTest.cpp](src/tests/HarmonyPackageRewriterTest.cpp)
- [src/ui/qml/ReArk/DeviceRuntimeWorkspace.qml](src/ui/qml/ReArk/DeviceRuntimeWorkspace.qml)
- [src/ui/qml/ReArk/Icon.qml](src/ui/qml/ReArk/Icon.qml)
- [src/ui/qml/ReArk/SettingsWindow.qml](src/ui/qml/ReArk/SettingsWindow.qml)
- [src/ui/qml/ReArk/StartPage.qml](src/ui/qml/ReArk/StartPage.qml)
- [src/ui/qml/ReArk/UpdateWindow.qml](src/ui/qml/ReArk/UpdateWindow.qml)

</details>



Dynamic verification in ReArk represents the final stage of the analysis pipeline, where static hypotheses (such as a recovered password or algorithm) are tested on a physical HarmonyOS device. This process involves automated deployment, UI manipulation, and a specialized "Verifier Patching" technique to bypass complex input requirements or prove reachability of success branches.

Sources: `[docs/shctf-analysis-path.md:1-15](), [src/controller/DeviceRuntimeController.h:43-67]()`

---

## Verification Lifecycle

The dynamic verification workflow is managed by `DeviceRuntimeController` [src/controller/DeviceRuntimeController.h:43-67](), which orchestrates interactions between the HDC backend, UI automation, and package rewriting systems.

### 1. Deployment and Installation
ReArk utilizes `HdcDeviceBackend` to manage package lifecycles. If a HAP's signature does not match the device's requirements, `DeviceRuntimeController` initiates a resign-and-install flow:
*   **Identity Patching**: `HarmonyPackageRewriter::rewriteBundleIdentity` [src/device/HarmonyPackageRewriter.cpp:62-63]() modifies `module.json` and internal ABC identifiers to match a debug-authorized bundle name.
*   **Signing**: `HarmonyHapSigner` signs the modified HAP using local `.p12` and `.p7b` materials [src/controller/DeviceRuntimeController.cpp:3-6]().
*   **HDC Installation**: The package is pushed via `hdc install` commands executed through `CommandRunner` [src/controller/DeviceRuntimeController.cpp:100]().

### 2. UI Automation and Input
Once the application is launched via `startAbility` [src/controller/DeviceRuntimeController.h:105](), ReArk uses `UiAutomationBackend` to interact with the target application:
*   **Layout Inspection**: `dumpUiLayout` [src/controller/DeviceRuntimeController.h:109]() retrieves the component tree as JSON, allowing identification of password input fields and verification buttons.
*   **Input Simulation**: Password strings are sent to the device using `inputUiTextAt` [src/controller/DeviceRuntimeController.h:112]() or `uinput` shell commands.
*   **Action Execution**: `tapUi` [src/controller/DeviceRuntimeController.h:110]() simulates user clicks on verification triggers.

### 3. Signal Monitoring
Success or failure is determined by monitoring three primary channels:
*   **HiLog**: Reading system logs via `readHilog` [src/controller/DeviceRuntimeController.h:106]() to find developer-defined success markers.
*   **UI State**: Observing changes in the UI layout (e.g., appearance of a success Toast or navigation to a new page).
*   **Artifacts**: Checking for the creation of specific files (e.g., the `What` file in SHCTF challenges) in the application's data directory [docs/shctf-analysis-path.md:147-151]().

Sources: `[src/controller/DeviceRuntimeController.h:43-120](), [src/device/HarmonyPackageRewriter.cpp:62-63](), [docs/shctf-analysis-path.md:147-151]()`

---

## Verifier Patching Technique

Verifier Patching is an advanced technique used when a static solution is known (e.g., a 177-character flag) but physical input constraints (keyboard buffer limits, shell escaping issues, or password field masking) prevent reliable manual or automated entry [docs/shctf-analysis-path.md:165-174]().

### The `rewriteAbcString` Mechanism
The core of this technique is `HarmonyPackageRewriter::rewriteAbcString` [src/device/HarmonyPackageRewriter.h:64-65](). It performs in-place or structural modification of the `modules.abc` file within a HAP.

| Step | Action | Code Entity / Tool |
| :--- | :--- | :--- |
| **1** | Select a "Safe Input" (e.g., `1234`) | User / Agent |
| **2** | Calculate `encoded_val = encode("1234")` | Python Script / Agent |
| **3** | Locate `secretKey` literal in ABC | `hyle::hap` parsing engine [src/tests/HarmonyPackageRewriterTest.cpp:85-88]() |
| **4** | Replace `secretKey` with `encoded_val` | `HarmonyPackageRewriter::rewriteAbcString` [src/device/HarmonyPackageRewriter.h:64-65]() |
| **5** | Repack, Sign, and Install | `HarmonyHapSigner` and `HdcDeviceBackend` [src/controller/DeviceRuntimeController.cpp:100]() |

By replacing the expected "correct" value in the binary with the result of a known simple input, the analyst forces the application's verification branch to evaluate to `true` when the simple input is provided.

### Patch Reporting
The rewriter generates a `HarmonyAbcStringRewriteResult` [src/device/HarmonyPackageRewriter.h:47-58]() containing a detailed report of the offsets modified and the number of string references updated [src/device/HarmonyPackageRewriter.cpp:131-163]().

Sources: `[src/device/HarmonyPackageRewriter.h:35-66](), [src/device/HarmonyPackageRewriter.cpp:131-163](), [docs/shctf-analysis-path.md:165-174]()`

---

## Data Flow: Verification Pipeline

This diagram bridges natural language input space with the underlying C++ code entities responsible for package rewriting, signing, deployment, and UI automation.

Title: "Verification Pipeline Data Flow"
```mermaid
graph TD
    NaturalInput[""Password Hypothesis '1234'""] --> AgentCtrl["AgentController"]
    AgentCtrl -- "invoke" --> RuntimeCtrl["DeviceRuntimeController"]
    RuntimeCtrl -- "rewriteAbcString()" --> PkgRewriter["HarmonyPackageRewriter"]
    PkgRewriter -- "signCommand()" --> HapSigner["HarmonyHapSigner"]
    HapSigner -- "install()" --> HdcBackend["HdcDeviceBackend"]
    RuntimeCtrl -- "inputUiTextAt()" --> UiBackend["UiAutomationBackend"]
    UiBackend -- "uinput/shell" --> HdcBackend
    HdcBackend -- "readHilog()" --> RuntimeCtrl
    RuntimeCtrl -- "Status / Artifacts" --> AgentCtrl
```
Sources: `[src/controller/DeviceRuntimeController.cpp:100-115](), [src/controller/AgentController.cpp:181-207](), [src/device/HarmonyPackageRewriter.cpp:64-66]()`

---

## Implementation Detail: ABC String Patching

The `rewriteAbcString` function handles the complexity of ArkTS Bytecode (ABC) string pools. Unlike simple text replacement, it must account for string offsets and literal references.

Title: "ABC String Patching Sequence"
```mermaid
sequenceDiagram
    participant User as User / Agent
    participant Rewriter as HarmonyPackageRewriter
    participant HyleEngine as hyle::hap
    participant Signer as HarmonyHapSigner

    User->>Rewriter: rewriteAbcString(oldText, newText)
    Rewriter->>HyleEngine: open_decompiled_package(inputHap)
    Note over HyleEngine: Locates all .abc files in package
    Rewriter->>HyleEngine: findRawByteOccurrences(oldText)
    HyleEngine-->>Rewriter: List of Byte Offsets
    Rewriter->>Rewriter: Apply patchKind: string_rewrite
    Rewriter->>HyleEngine: update_string_refs() & recalculate checksum
    Rewriter->>Signer: signCommand() for hap-sign-tool
    Signer-->>User: Patched & Signed HAP ready for HDC install
```
Sources: `[src/device/HarmonyPackageRewriter.cpp:64-75](), [src/device/HarmonyPackageRewriter.cpp:177-180](), [src/signing/HarmonyHapSigner.cpp:20-25]()`

### Patch Item Kinds
The rewriter supports multiple patch strategies defined in the `hyle` parsing library:
*   `protection_flag`: Modifying security-related validation flags.
*   `string_exact`: Direct replacement of bytes where lengths match precisely.
*   `string_rewrite`: Structural replacement that updates the ABC string pool and dependent offsets [src/device/HarmonyPackageRewriter.cpp:66-79]().

Sources: `[src/device/HarmonyPackageRewriter.cpp:66-80](), [src/tests/HarmonyPackageRewriterTest.cpp:72-84]()`

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [README.zh-CN.md](README.zh-CN.md)
- [src/CMakeLists.txt](src/CMakeLists.txt)
- [src/controller/AgentController.cpp](src/controller/AgentController.cpp)
- [src/controller/DeviceRuntimeController.cpp](src/controller/DeviceRuntimeController.cpp)
- [src/controller/DeviceRuntimeController.h](src/controller/DeviceRuntimeController.h)
- [src/device/HarmonyPackageRewriter.cpp](src/device/HarmonyPackageRewriter.cpp)
- [src/device/HarmonyPackageRewriter.h](src/device/HarmonyPackageRewriter.h)
- [src/tests/HarmonyPackageRewriterTest.cpp](src/tests/HarmonyPackageRewriterTest.cpp)
- [src/ui/qml/ReArk/DeviceRuntimeWorkspace.qml](src/ui/qml/ReArk/DeviceRuntimeWorkspace.qml)
- [src/ui/qml/ReArk/Icon.qml](src/ui/qml/ReArk/Icon.qml)

</details>



This page defines codebase-specific terms, abbreviations, and domain concepts used throughout ReArk. Each entry includes code pointers to relevant files, classes, or functions, covering HarmonyOS terminology, internal architecture terms, and tool-specific jargon.

## HarmonyOS Terminology

### HAP (HarmonyOS Ability Package)
A HarmonyOS application package file, similar to an Android APK. It's a compressed file containing code, resources, and configuration files for one or more abilities. ReArk can open and analyze `.hap` files [README.md:5]().
Sources: [README.md:5]()

### APP (HarmonyOS Application Package)
A HarmonyOS application bundle that can contain multiple HAPs. ReArk supports opening and analyzing `.app` files [README.md:5]().
Sources: [README.md:5]()

### ABC (Ark Bytecode)
The bytecode format used by HarmonyOS applications, compiled from ArkTS/JS. ReArk provides extensive tools for parsing, disassembling, decompiling, and analyzing `.abc` files [README.md:5]().
Sources: [README.md:5]()

### ArkTS
The primary programming language for HarmonyOS applications, a superset of TypeScript. ABC files are compiled from ArkTS.
Sources: [README.md:27]()

### Hilog
The logging system on HarmonyOS devices, similar to Android's logcat. ReArk can read and filter Hilog output from connected devices [README.md:52]().
Sources: [README.md:52](), [src/device/HdcDeviceBackend.h:50-52]()

### HDC (HarmonyOS Device Connector)
A command-line tool used to communicate with HarmonyOS devices, similar to Android's ADB. ReArk integrates with `hdc` for device interaction [src/device/HdcDeviceBackend.h:24]().
Sources: [src/device/HdcDeviceBackend.h:24](), [src/device/HdcDeviceBackend.cpp:13-20]()

### Ability
A fundamental component of a HarmonyOS application, representing a specific function or capability. Examples include EntryAbility. ReArk can start specific abilities on a device [src/device/HdcDeviceBackend.h:38-43]().
Sources: [src/device/HdcDeviceBackend.h:38-43]()

### Bundle Name
A unique identifier for a HarmonyOS application, typically in a reverse domain name format (e.g., `com.example.app`). ReArk uses bundle names for installation, uninstallation, and identity rewriting [src/device/HdcDeviceBackend.h:35-37](), [src/device/HarmonyPackageRewriter.h:13-14]().
Sources: [src/device/HdcDeviceBackend.h:35-37](), [src/device/HarmonyPackageRewriter.h:13-14]()

## ReArk Internal Architecture Terms

### HyleDecompiler
The core static analysis engine responsible for parsing HAP/APP/ABC files, performing decompilation, disassembly, and resource extraction. It integrates the `hyle` library [src/core/HyleDecompiler.h]().
Sources: [src/core/HyleDecompiler.h](), [src/CMakeLists.txt:5-6]()

### DecompilerController
A C++ controller that acts as the bridge between the `HyleDecompiler` backend and the QML UI. It manages decompilation requests, background loading, and provides data models for the UI [src/controller/DecompilerController.h]().
Sources: [src/controller/DecompilerController.h]()

### AgentController
The central component for the ReArk Agent (AI-assisted analysis). It orchestrates LLM interactions, tool invocation, Python scripting, and manages conversation state [src/controller/AgentController.h]().
Sources: [src/controller/AgentController.h]()

### AgentMessageModel
A `QAbstractListModel` that holds the conversation history for the ReArk Agent, including user prompts, assistant responses, and tool activities [src/model/AgentMessageModel.h]().
Sources: [src/model/AgentMessageModel.h]()

### AgentKnowledgeController
Manages the RAG (Retrieval Augmented Generation) knowledge base for the ReArk Agent, allowing users to attach reference documents for contextual analysis [src/controller/AgentKnowledgeController.h]().
Sources: [src/controller/AgentKnowledgeController.h]()

### HdcDeviceBackend
A C++ class responsible for interacting with HarmonyOS devices via the `hdc` command-line tool. It constructs and parses `hdc` commands for tasks like listing devices, installing/uninstalling apps, starting abilities, and capturing screenshots [src/device/HdcDeviceBackend.h]().
Sources: [src/device/HdcDeviceBackend.h](), [src/CMakeLists.txt:11-12]()

### HarmonyPackageRewriter
A utility class for modifying HarmonyOS packages, including rewriting bundle identities (bundle name, API versions, permissions) and patching ABC strings [src/device/HarmonyPackageRewriter.h]().
Sources: [src/device/HarmonyPackageRewriter.h](), [src/CMakeLists.txt:13-14]()

### HarmonyHapSigner
Handles the signing and packing of HAP files using external Java tools (`hap-sign-tool.jar`, `app_packing_tool.jar`) [src/signing/HarmonyHapSigner.h]().
Sources: [src/signing/HarmonyHapSigner.h](), [src/CMakeLists.txt:20-21]()

### SigningMaterialInspector
Validates the integrity and correctness of signing materials (keystore, profile, certificate) used for HAP signing [src/signing/SigningMaterialInspector.h]().
Sources: [src/signing/SigningMaterialInspector.h](), [src/CMakeLists.txt:22-23]()

### CommandRunner
A generic utility for executing external command-line programs asynchronously and capturing their output [src/core/CommandRunner.h](). Used by `HdcDeviceBackend`, `HarmonyHapSigner`, and `HarmonyPackageRewriter`.
Sources: [src/core/CommandRunner.h](), [src/CMakeLists.txt:9-10]()

### AppInitializer
The entry point for the ReArk application, responsible for setting up the QML engine, wiring controllers, and initializing application-wide services [src/core/AppInitializer.h]().
Sources: [src/core/AppInitializer.h](), [src/CMakeLists.txt:39-40]()

### QML
Qt Modeling Language, a declarative language used for designing the user interface of ReArk.
Sources: [src/CMakeLists.txt:117-125]()

### `wuwe`
An internal library used by ReArk for agent-related functionalities, including LLM agent runners, LLM clients, and tool definitions [src/controller/AgentController.cpp:4-17]().
Sources: [src/controller/AgentController.cpp:4-17]()

### `hyle`
An internal library used by ReArk for HarmonyOS package parsing and analysis, including HAP and ABC file processing [src/CMakeLists.txt:31](), [src/controller/AgentController.cpp:33]().
Sources: [src/CMakeLists.txt:31](), [src/controller/AgentController.cpp:33]()

### `AbcEvidenceDrawer`
A QML component responsible for displaying and interacting with ABC evidence (literals, strings, xrefs, flows, tree) [resources/translations/reark_zh_CN.ts:5-36]().
Sources: [resources/translations/reark_zh_CN.ts:5-36]()

### `SourceTreeModel`
A `QAbstractItemModel` that represents the file and directory structure of an opened HarmonyOS package in the UI [src/model/SourceTreeModel.h]().
Sources: [src/model/SourceTreeModel.h]()

### `OpenFileTabsModel`
A `QAbstractListModel` that manages the currently open tabs in the main workspace, each representing a file or view [src/model/OpenFileTabsModel.h]().
Sources: [src/model/OpenFileTabsModel.h]()

### `CodeEditorItem`
A QML `QQuickItem`-based component for displaying code with syntax highlighting [src/presentation/CodeEditorItem.h]().
Sources: [src/presentation/CodeEditorItem.h]()

### `HexViewerItem`
A QML `QQuickItem`-based component for displaying binary data in hexadecimal format [src/presentation/HexViewerItem.h]().
Sources: [src/presentation/HexViewerItem.h]()

### `MarkdownRenderer`
A C++ class responsible for rendering Markdown text into a format suitable for display in the QML UI, supporting streaming updates and syntax highlighting [src/presentation/MarkdownRenderer.h]().
Sources: [src/presentation/MarkdownRenderer.h]()

### `SyntaxThemeProvider`
Manages the available syntax highlighting themes and applies them to code views [src/presentation/SyntaxThemeProvider.h]().
Sources: [src/presentation/SyntaxThemeProvider.h]()

### `ProtectedSettingsSecret`
A class for securely storing sensitive settings like API keys, typically encrypted or obfuscated [src/controller/ProtectedSettingsSecret.h]().
Sources: [src/controller/ProtectedSettingsSecret.h]()

### `PythonRuntimeResolver`
Resolves the Python runtime environment for executing analysis scripts, used by the Agent [src/controller/PythonRuntimeResolver.h]().
Sources: [src/controller/PythonRuntimeResolver.h]()

### `ReleaseNotesLocalizer`
Parses release notes from Markdown files, extracting localized content based on `reark:lang` blocks [src/controller/ReleaseNotesLocalizer.h]().
Sources: [src/controller/ReleaseNotesLocalizer.h]()

### `UpdateController`
Manages checking for new ReArk releases from GitHub and displaying update information [src/controller/UpdateController.h]().
Sources: [src/controller/UpdateController.h]()

### `LanguageController`
Manages the application's internationalization (i18n) settings, allowing users to switch languages at runtime [src/controller/LanguageController.h]().
Sources: [src/controller/LanguageController.h]()

## Diagrams

Diagram: ReArk Core Components and Their Relationships
```mermaid
graph TD
    subgraph "ReArk Application"
        A[main.cpp] --> B([AppInitializer])
        B --> C([ApplicationController])
        B --> D([QQmlApplicationEngine])
        D --> E([ApplicationWindow])
        C --> F([DecompilerController])
        C --> G([AgentController])
        C --> H([DeviceRuntimeController])
        C --> I([SigningController])
        C --> J([SettingsController])
        C --> K([UpdateController])
        C --> L([LanguageController])
    end

    subgraph "Static Analysis Backend"
        F --> M([HyleDecompiler])
        M --> N([hyle::hap])
        M --> O([AbcEvidenceWorkspace])
    end

    subgraph "AI Agent Backend"
        G --> P([wuwe::agent::llm::LlmAgentRunner])
        G --> Q([AgentKnowledgeController])
        G --> R([PythonRuntimeResolver])
        G --> S([AgentRequestRouter])
        G --> T([AgentMessageModel])
    end

    subgraph "Device Interaction Backend"
        H --> U([HdcDeviceBackend])
        H --> V([UiAutomationBackend])
        U --> W([hdc])
    end

    subgraph "Package Modification Backend"
        I --> X([HarmonyHapSigner])
        I --> Y([HarmonyPackageRewriter])
        I --> Z([SigningMaterialInspector])
        X --> AA([hap-sign-tool.jar])
        Y --> BB([app_packing_tool.jar])
        Y --> CC([hyle::hap])
    end

    E --> F
    E --> G
    E --> H
    E --> I
    E --> J
    E --> K
    E --> L
```
Sources: [src/CMakeLists.txt:37-101](), [src/controller/AgentController.cpp:4-31](), [src/device/HdcDeviceBackend.h](), [src/device/HarmonyPackageRewriter.h](), [src/signing/HarmonyHapSigner.h]()

Diagram: AgentController Data Flow
```mermaid
graph TD
    subgraph "QML UI"
        A[SmartAnalysisPage.qml] --> B([AgentController::ask])
        B --> C([AgentController::editUserMessage])
        B --> D([AgentController::cancel])
        B --> E([AgentController::newChat])
    end

    subgraph "AgentController C++ Layer"
        B --> F([StartNewRun])
        C --> G([ModifyMessage])
        D --> H([CancelRun])
        E --> I([ClearMessages])

        F --> J([AgentMessageModel::appendMessage])
        G --> J
        I --> J

        F --> K([LlmAgentRunner])
        K --> L([ToolInvocationPipeline])
        L --> M([ReArkToolProvider])
        M --> N([DecompilerController])
        M --> O([HdcDeviceBackend])
        M --> P([HarmonyPackageRewriter])
        M --> Q([HarmonyHapSigner])
        M --> R([AgentKnowledgeController])
        M --> S([PythonRuntimeResolver])

        K --> T([EnqueueAssistantDelta])
        K --> U([EnqueueReasoningDelta])
        K --> V([EnqueueRunUiUpdate])

        T --> W([assistantDeltaTimer])
        U --> W
        V --> X([runWatchdogTimer])

        W --> Y([FlushPendingAssistantDelta])
        X --> Z([CheckRunWatchdog])

        Y --> J
        Z --> J
    end

    subgraph "External Providers"
        K --> FF([LlmClient])
        O --> GG([HdcDeviceBackend])
        P --> HH([HarmonyPackageRewriter])
    end
```
Sources: [src/controller/AgentController.h:47-52](), [src/controller/AgentController.cpp:1-31](), [src/model/AgentMessageModel.h]()

## Tool-Specific Jargon

### `QT_RESOURCE_ALIAS`
A CMake property used with `qt_add_qml_module` to define an alias for a QML file within the Qt resource system. This allows QML files to be referenced by a simpler path (e.g., `main.qml` instead of `ui/qml/main.qml`) [src/CMakeLists.txt:113-115]().
Sources: [src/CMakeLists.txt:113-115]()

### `qt_add_qml_module`
A CMake function provided by Qt to define a QML module, which bundles QML files and C++ types for use in QML applications [src/CMakeLists.txt:117-125]().
Sources: [src/CMakeLists.txt:117-125]()

### `qt_add_translations`
A CMake function to add translation files (`.ts`) to the build, which are then compiled into `.qm` files for runtime localization [src/CMakeLists.txt:127-130]().
Sources: [src/CMakeLists.txt:127-130]()

### `CMAKE_AUTOMOC`
A CMake variable that, when set to `ON`, enables automatic processing of Qt's `moc` (Meta-Object Compiler) for C++ source files [src/CMakeLists.txt:1]().
Sources: [src/CMakeLists.txt:1]()

### `CMAKE_AUTORCC`
A CMake variable that, when set to `ON`, enables automatic processing of Qt's `rcc` (Resource Compiler) for Qt resource files (`.qrc`) [src/CMakeLists.txt:2]().
Sources: [src/CMakeLists.txt:2]()

### `REARK_HAS_WUWE`
A preprocessor macro used to conditionally compile code that depends on the `wuwe` library. It indicates whether the `wuwe` library is available in the build environment [src/controller/AgentController.cpp:4]().
Sources: [src/controller/AgentController.cpp:4]()

### `REARK_HAS_WUWE_EXECUTION`
A preprocessor macro indicating the availability of the `wuwe` agent execution components [src/controller/AgentController.cpp:9-11]().
Sources: [src/controller/AgentController.cpp:9-11]()

### `REARK_HAS_WUWE_REASONING`
A preprocessor macro indicating the availability of the `wuwe` agent reasoning components [src/controller/AgentController.cpp:13-15]().
Sources: [src/controller/AgentController.cpp:13-15]()

### `kAssistantDeltaFlushIntervalMs`
A constant defining the interval (in milliseconds) at which pending assistant message deltas are flushed to the UI [src/controller/AgentController.cpp:71]().
Sources: [src/controller/AgentController.cpp:71]()

### `kAssistantDeltaImmediateFlushChars`
A constant defining the number of characters that, if exceeded in a pending assistant message delta, trigger an immediate flush to the UI [src/controller/AgentController.cpp:72]().
Sources: [src/controller/AgentController.cpp:72]()

### `kMaxVisibleReasoningChars`
A constant defining the maximum number of characters for visible reasoning text in the UI, used to prevent performance issues with very long reasoning outputs [src/controller/AgentController.cpp:73]().
Sources: [src/controller/AgentController.cpp:73]()

### `RunWaitPhase`
An enum used by `AgentController` to track the current phase of an agent run (Idle, Model, Tool, Other), primarily for UI feedback and watchdog functionality [src/controller/AgentController.h:62-67]().
Sources: [src/controller/AgentController.h:62-67]()

### `HdcInstallFailureKind`
An enum used to classify different types of installation failures reported by `hdc`, such as `SignatureRejected` or `VersionDowngrade` [src/device/HdcDeviceBackend.h:16-22]().
Sources: [src/device/HdcDeviceBackend.h:16-22]()

### `abc_patch_item_kind`
An enum from the `hyle` library used to categorize different types of patches applied to ABC files, such as `protection_flag`, `string_exact`, or `class_name_rewrite` [src/device/HarmonyPackageRewriter.cpp:67-78]().
Sources: [src/device/HarmonyPackageRewriter.cpp:67-78]()

### `safeOutputPath`
A utility function that ensures a generated output path is safe and does not escape a specified root directory, preventing path traversal vulnerabilities [src/device/HarmonyPackageRewriter.cpp:92-108]().
Sources: [src/device/HarmonyPackageRewriter.cpp:92-108]()

### `qsTr`
A QML function used for internationalization (i18n) to mark strings for translation [src/ui/qml/ReArk/AppMenuBar.qml:176]().
Sources: [src/ui/qml/ReArk/AppMenuBar.qml:176]()
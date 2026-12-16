<!-- source: DeepWiki mcp.deepwiki.com · repo lkimuk/ReArk · page 11 Glossary · fetched 2026-11-16 -->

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
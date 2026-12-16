<!-- source: DeepWiki mcp.deepwiki.com · repo lkimuk/ReArk · page 1 ReArk Overview · fetched 2026-11-16 -->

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


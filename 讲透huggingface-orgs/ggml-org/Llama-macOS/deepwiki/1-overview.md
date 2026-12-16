<!-- source: DeepWiki mcp.deepwiki.com · repo ggml-org/Llama-macOS · page 1 Overview · fetched 2026-11-18 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [Llama/Info.plist](Llama/Info.plist)
- [Llama/LlamaApp.swift](Llama/LlamaApp.swift)
- [contributing.md](contributing.md)

</details>



Llama is a native macOS menu bar application designed to provide a 100% local, zero-configuration interface for running Large Language Models (LLMs) via `llama.cpp`. It serves as a bridge between the raw `llama-server` binary and the macOS desktop environment, offering automated model management, hardware-optimized configurations, and a standard OpenAI-compatible API at `http://localhost:8080/v1` [Llama/LlamaApp.swift:7-25]().

### Core Philosophy
The codebase follows strict engineering principles outlined in `contributing.md`: keeping implementations simple, avoiding over-engineering, and refusing to abstract prematurely until patterns are proven stable [contributing.md:19-23](). The app maintains a small memory and binary footprint, leveraging standard storage patterns by utilizing the Hugging Face cache directory to ensure interoperability with other `llama.cpp` tools.

---

### System Architecture

The application is structured around a central `AppDelegate` that coordinates independent controllers and managers during the boot sequence [Llama/LlamaApp.swift:27-176](). Communication across subsystems relies on notification-driven patterns and centralized managers.

**System Logic Flow**
```mermaid
graph TD
    User[""User / API Client""] -- "HTTP Request / UI Click" --> App[""LlamaApp""]
    
    subgraph "Application Layer"
        App -- "Event Bus" --> MC[""MenuController""]
        App -- "Lifecycle" --> AD[""AppDelegate""]
        AD -- "Initialize" --> MM[""ModelManager""]
    end

    subgraph "Process Layer"
        MM -- "Spawns / Manages" --> LS[""LlamaServer""]
        LS -- "Executes" --> CP[""llama-server Child Process""]
    end

    subgraph "Storage Layer"
        CP -- "Loads .gguf" --> HFC[""Hugging Face Cache""]
        MM -- "Scans" --> HFC
    end
    
    Sources[""Sources: [Llama/LlamaApp.swift:27-176]()""]
```

---

### Key Concepts

#### 1. Application Lifecycle & UI
Llama operates as a menu bar accessory app (`NSApplication.setActivationPolicy(.accessory)`), omitting a traditional Dock icon [Llama/LlamaApp.swift:115-116](). The entry point `LlamaApp` sets up `AppDelegate`, which handles migration tasks (`RenameMigration`), model override seeding (`UserModelOverrides`), Sentry error reporting, Sparkle updates, and network guards [Llama/LlamaApp.swift:66-158]().

For details, see [Application Lifecycle & Entry Point](#1.2).

#### 2. Model & Server Management
`ModelManager` acts as the central orchestrator for model discovery and Hugging Face interactions [Llama/LlamaApp.swift:147](). It pairs with `LlamaServer` and `LlamaInstallManager` to ensure binaries are staged and the server runs in Router Mode [Llama/LlamaApp.swift:163-164]().

#### 3. Deep Linking and Automation
Llama registers custom URL schemes via `Info.plist` and handles `llama://` events through `DeeplinkHandler` [Llama/LlamaApp.swift:33-64](), [Llama/Info.plist:9-20](). AppleScript support is also declared using `Llama.sdef` [Llama/Info.plist:5-8]().

**Entity Mapping: Intent to Code**
```mermaid
graph LR
    subgraph "Natural Language Space"
        InstallIntent["""Install this model""]
        UpdateIntent["""Check for updates""]
        SettingsIntent["""Change port""]
    end

    subgraph "Code Entity Space"
        InstallIntent --> DH[""DeeplinkHandler.shared.handle(url:)""]
        UpdateIntent --> SPU[""SPUStandardUpdaterController""]
        SettingsIntent --> US[""UserSettings""]
    end

    DH --> MM[""ModelManager""]
    SPU --> AD[""AppDelegate""]
    
    Sources[""Sources: [Llama/LlamaApp.swift:50-64](), [Llama/LlamaApp.swift:150-152](), [Llama/Info.plist:5-20]()""]
```

---

### Navigation

The wiki is organized into the following child pages and core architectural sections:

*   **[Getting Started & Configuration](#1.1)**: Instructions for building the project in Xcode, app configurations, `Info.plist` settings, and developer defaults keys [Llama/Info.plist:1-30](), [contributing.md:1-23]().
*   **[Application Lifecycle & Entry Point](#1.2)**: Detailed breakdown of `LlamaApp`, `AppDelegate` boot sequence, activation policies, Sparkle, Sentry, and `RenameMigration` [Llama/LlamaApp.swift:7-178]().
*   **[AppleScript & Automation Commands](#1.3)**: Scripting definitions (`Llama.sdef`) and command implementations [Llama/Info.plist:5-8]().
*   **Core Architecture**: Subsystems covering process management (`LlamaServer`), Hugging Face cache integration, and engine binaries.
*   **Model Data Layer**: Data structures (`Model`), memory budgeting tiers, and the catalog system.
*   **User Interface**: Menu bar controllers, SwiftUI row views, settings windows, and the request builder playground.
*   **Common Utilities**: Formatting helpers, system memory utilities, and event bus mechanisms.

**Sources:**
- [Llama/LlamaApp.swift:7-179]()
- [Llama/Info.plist:1-30]()
- [contributing.md:1-23]()

---


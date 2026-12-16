<!-- source: DeepWiki mcp.deepwiki.com · repo tisfeng/Easydict · page 1 Overview · fetched 2026-11-19 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Easydict/App/AppDelegate.h](Easydict/App/AppDelegate.h)
- [Easydict/App/AppDelegate.m](Easydict/App/AppDelegate.m)
- [Easydict/App/Easydict-Bridging-Header.h](Easydict/App/Easydict-Bridging-Header.h)
- [Easydict/App/PrefixHeader.pch](Easydict/App/PrefixHeader.pch)
- [Easydict/Swift/Utility/Extensions/String/String+Convenience.swift](Easydict/Swift/Utility/Extensions/String/String+Convenience.swift)
- [Easydict/objc/Libraries/CoolToast/EZToast.m](Easydict/objc/Libraries/CoolToast/EZToast.m)
- [MIGRATION_PROGRESS.md](MIGRATION_PROGRESS.md)
- [README.md](README.md)
- [README_ZH.md](README_ZH.md)
- [appcast.xml](appcast.xml)
- [docs/en/GUIDE.md](docs/en/GUIDE.md)
- [docs/zh/GUIDE.md](docs/zh/GUIDE.md)

</details>



Easydict is a concise and easy-to-use translation dictionary macOS application designed to allow users to easily and elegantly look up words or translate text. It supports automatic language recognition and can query multiple translation services simultaneously, providing a unified interface for system dictionaries, traditional translation APIs, and modern AI-powered language models.

For information on installing and setting up Easydict, see [Installation and Requirements](#1.2). For detailed feature explanations, see [Features and Capabilities](#1.1). For contributing guidelines and the Swift migration policy, see [Contributing](#1.3).

## System Purpose

Easydict serves as a productivity tool that bridges the gap between various translation providers and the macOS user experience. It is ready to use out of the box and supports multiple trigger modes to fit different workflows.

The application is designed to:
- Provide instant word definitions and translations via a streamlined UI.
- Support diverse input methods: manual input, mouse selection, keyboard shortcuts, and OCR.
- Integrate 20+ services including Apple Dictionary, DeepL, OpenAI, Gemini, and local models like Ollama.
- Offer high-quality Text-to-Speech (TTS) for 48 supported languages.

Sources: [README.md:21-48](), [docs/en/GUIDE.md:52-64]()

## High-Level Architecture

Easydict is currently a hybrid Objective-C and Swift application undergoing a systematic migration to a pure Swift/SwiftUI codebase. The architecture is organized around a central window management system and a polymorphic service layer.

### System Components Overview

```mermaid
graph TD
    User((User)) --> |"Interacts with"| UI["User Interface (SwiftUI/AppKit)"]
    UI --> |"Managed by"| WM["EZWindowManager"]
    UI --> |"Triggers"| EM["EventMonitor (MMEventMonitor)"]
    
    EM --> |"Captures Text"| SW["SelectionWorkflow"]
    SW --> |"Uses"| DM["DetectManager (EZDetectManager)"]
    
    WM --> |"Coordinates"| QVC["EZQueryViewController"]
    QVC --> |"Dispatches to"| QSF["QueryServiceFactory"]
    
    QSF --> |"Instantiates"| QS["QueryService (Base Class)"]
    
    subgraph "Translation Infrastructure"
        QS --> AS["AI Services (StreamService)"]
        QS --> TS["Translation Services"]
        QS --> DS["Dictionary Services (MDict/Apple)"]
    end
    
    subgraph "App Lifecycle"
        AD["AppDelegate"] --> |"Initializes"| SM["ShortcutManager"]
        AD --> |"Configures"| MC["MyConfiguration"]
    end
    
    MC -.-> |"Reactive Updates"| UI
```

Sources: [Easydict/App/AppDelegate.m:19-29](), [MIGRATION_PROGRESS.md:18-21](), [Easydict/App/Easydict-Bridging-Header.h:5-26]()

The architecture facilitates the flow from user event to translation result:
1. `AppDelegate` initializes core managers like `ShortcutManager` and `EZWindowManager` [Easydict/App/AppDelegate.m:22-24]().
2. `MMEventMonitor` and `EventTapMonitor` watch for global mouse and keyboard triggers.
3. `SelectionWorkflow` extracts text using a tiered approach (Accessibility -> AppleScript -> Clipboard).
4. `EZQueryViewController` (or its SwiftUI equivalents) manages the query lifecycle.
5. `QueryService` provides a unified interface for all providers, from `AppleDictionary` to `OpenAIService` [MIGRATION_PROGRESS.md:38-42]().

## User Input and Processing Flow

The system handles various "trigger modes" to initiate a translation.

```mermaid
sequenceDiagram
    participant U as User
    participant EM as EventMonitor
    participant DM as DetectManager
    participant WM as EZWindowManager
    participant QS as QueryService
    
    U->>EM: Select Text / Press Shortcut / OCR
    EM->>DM: detectLanguage(for: text)
    activate DM
    DM-->>EM: Detected Language
    deactivate DM
    
    EM->>WM: showWindow(type, content)
    WM->>QS: startQuery(text, from, to)
    activate QS
    QS->>QS: Parallel Service Execution
    QS-->>WM: updateResults(EZQueryResult)
    deactivate QS
    WM-->>U: Display ResultView
```

Sources: [README.md:95-103](), [docs/en/GUIDE.md:131-137](), [Easydict/App/AppDelegate.m:41-46]()

## Translation Services Hierarchy

The service layer is highly modular, allowing for easy addition of new translation providers.

| Category | Key Classes / Entities | Description |
| :--- | :--- | :--- |
| **Base** | `QueryService`, `StreamService` | Abstract bases providing common networking and error handling. |
| **AI / LLM** | `BaseOpenAIService`, `OllamaService`, `ClaudeCodeService` | Services supporting streaming results and "think" tags. |
| **Traditional** | `GoogleService`, `DeepLService`, `BaiduService` | Standard API-based translation providers. |
| **Dictionary** | `AppleDictionary`, `MDictReader` | Local system dictionaries and offline MDX/MDD files. |
| **OCR** | `AppleOCREngine`, `BaiduOCR` | Image-to-text engines for screenshot translation. |

Sources: [MIGRATION_PROGRESS.md:26-70](), [README.md:27-28]()

## Core Technical Features

### Tiered Text Selection
To ensure high compatibility, Easydict attempts to fetch text in the following order:
1. **Accessibility API**: Queries the UI element directly for selected text.
2. **AppleScript**: Falls back to browser-specific scripts (e.g., for Safari/Chrome).
3. **Forced Copy**: Simulates `Cmd+C` to move text to the clipboard as a last resort.

Sources: [docs/zh/GUIDE.md:145-150]()

### Multi-Window System
Managed by `EZWindowManager`, the app supports several window types:
- **Main Window**: For manual input and extensive lookups.
- **Mini Window**: A compact view for quick results.
- **Floating Window**: Stays on top for continuous reference.
- **Pop Button**: A small icon appearing near the cursor after selection [README.md:100]().

### Localization and Updates
- **Localization**: Managed via `Localizable.xcstrings` and `LanguageState`, supporting English, Chinese, and Slovak [Easydict/App/InfoPlist.xcstrings:1-126]().
- **Updates**: Uses the Sparkle framework with an `appcast.xml` feed to deliver updates and beta versions [appcast.xml:1-14]().

## Swift Migration Policy
The codebase is actively migrating from Objective-C to Swift. New features must be implemented in Swift/SwiftUI. Existing Objective-C files are only modified for bug fixes; any significant refactoring requires a full migration to Swift [MIGRATION_PROGRESS.md:3-16]().

Sources: [MIGRATION_PROGRESS.md:1-16]()

---


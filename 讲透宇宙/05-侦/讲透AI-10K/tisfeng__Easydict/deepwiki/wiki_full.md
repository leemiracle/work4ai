# Page: Overview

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

# Page: Features and Capabilities

# Features and Capabilities

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Easydict/App/EZConst.h](Easydict/App/EZConst.h)
- [Easydict/App/Localizable.xcstrings](Easydict/App/Localizable.xcstrings)
- [Easydict/Swift/Feature/Configuration/Defaults.Keys+Extension.swift](Easydict/Swift/Feature/Configuration/Defaults.Keys+Extension.swift)
- [Easydict/Swift/Feature/Configuration/MyConfiguration.swift](Easydict/Swift/Feature/Configuration/MyConfiguration.swift)
- [Easydict/Swift/Service/Youdao/YoudaoService.swift](Easydict/Swift/Service/Youdao/YoudaoService.swift)
- [Easydict/Swift/View/SettingView/Tabs/TabView/AdvancedTab.swift](Easydict/Swift/View/SettingView/Tabs/TabView/AdvancedTab.swift)
- [Easydict/Swift/View/SettingView/Tabs/TabView/GeneralTab.swift](Easydict/Swift/View/SettingView/Tabs/TabView/GeneralTab.swift)
- [Easydict/objc/Service/AudioPlayer/EZAudioPlayer.m](Easydict/objc/Service/AudioPlayer/EZAudioPlayer.m)
- [Easydict/objc/ViewController/Window/BaseQueryWindow/EZBaseQueryViewController.m](Easydict/objc/ViewController/Window/BaseQueryWindow/EZBaseQueryViewController.m)
- [Easydict/objc/ViewController/Window/WindowManager/EZWindowManager.m](Easydict/objc/ViewController/Window/WindowManager/EZWindowManager.m)
- [README.md](README.md)
- [README_ZH.md](README_ZH.md)
- [docs/en/GUIDE.md](docs/en/GUIDE.md)
- [docs/zh/GUIDE.md](docs/zh/GUIDE.md)

</details>



This document provides a detailed technical explanation of Easydict's features and supported translation services. Easydict is a macOS application designed for seamless dictionary lookups and text translation across the system using various trigger modes and window types.

## Core Functionality and Trigger Modes

Easydict captures text through several interaction patterns, managed primarily by the `EZWindowManager` and `EZEventMonitor`.

```mermaid
graph TD
    User(("User Interaction")) --> Trigger["Trigger Mode"]
    
    subgraph Trigger ["Trigger Modes"]
        Mouse["Mouse Select Translate"]
        Shortcut["Shortcut Select (⌥ + D)"]
        Input["Input Translate (⌥ + A)"]
        OCR["Screenshot OCR (⌥ + S)"]
        SilentOCR["Silent OCR (⌥ + ⇧ + S)"]
    end
    
    Trigger --> WM["EZWindowManager"]
    WM --> QVC["EZBaseQueryViewController"]
    
    subgraph Processing ["Text Processing & Detection"]
        Detect["EZDetectManager"]
        Lang["EZLanguageManager"]
    end
    
    QVC --> Processing
    Processing --> Services["Translation Services"]
```

### Trigger Mode Implementations

1.  **Mouse Select Translate**: The `EZEventMonitor` tracks mouse events. When text is selected, it triggers a `selectedTextBlock` [Easydict/objc/ViewController/Window/WindowManager/EZWindowManager.m:96-121](). Depending on settings, it shows a `popButtonWindow` [Easydict/objc/ViewController/Window/WindowManager/EZWindowManager.m:224-230]() or activates a floating window.
2.  **Shortcut Select Translate**: Uses global shortcuts (default `⌥ + D`) to trigger translation of the current system selection. This utilizes accessibility APIs or AppleScript to fetch text [Easydict/Swift/Feature/Configuration/MyConfiguration.swift:116-116]().
3.  **Input Translate**: Activates the `EZMainQueryWindow` with an active input field via shortcut (default `⌥ + A`).
4.  **OCR / Screenshot Translate**: Captures a screen region and processes it via the `AppleOCREngine`. Silent OCR bypasses the UI and copies text directly to the clipboard [README.md:103-103]().
5.  **URL Scheme**: Supports external triggers via `easydict://` parsed by `EZSchemeParser` [Easydict/objc/ViewController/Window/BaseQueryWindow/EZBaseQueryViewController.m:72-72]().

Sources:
- [README.md:97-103]()
- [Easydict/objc/ViewController/Window/WindowManager/EZWindowManager.m:92-154]()
- [Easydict/objc/ViewController/Window/BaseQueryWindow/EZBaseQueryViewController.m:101-110]()

## Supported Translation Services

Easydict integrates a wide array of services, ranging from traditional machine translation to modern Large Language Models (LLMs) and offline dictionaries.

### Service Hierarchy

Services are instantiated via `QueryServiceFactory` and managed within `EZBaseQueryViewController` [Easydict/objc/ViewController/Window/BaseQueryWindow/EZBaseQueryViewController.m:62-62]().

| Category | Supported Services |
| :--- | :--- |
| **System** | Apple Dictionary, Apple Translate (macOS 15+ offline support) |
| **AI / LLM** | OpenAI (GPT-4o/o1), Gemini, Claude, DeepSeek, Ollama, Groq, Zhipu AI, GitHub Models, Doubao |
| **Standard** | DeepL, Google, Youdao, Tencent, Bing, Baidu, Niutrans, Caiyun, Alibaba, Volcano |
| **Offline** | MDict (MDX/MDD), Apple System Dictionary |

### AI Service Capabilities
AI services support streaming results and specialized "Think" tags (for models like DeepSeek-R1). They are configured via `BaseOpenAIService` subclasses [README.md:27-27]().

Sources:
- [README.md:27-27]()
- [Easydict/objc/ViewController/Window/BaseQueryWindow/EZBaseQueryViewController.m:144-144]()
- [Easydict/Swift/Feature/Configuration/AdvancedTab.swift:67-76]()

## Window Types and UI Management

The `EZWindowManager` handles the lifecycle of different window types, ensuring the right UI is presented based on the trigger mode.

```mermaid
classDiagram
    class EZWindowManager {
        +shared() EZWindowManager
        +mainWindow EZMainQueryWindow
        +fixedWindow EZFixedQueryWindow
        +miniWindow EZMiniQueryWindow
        +popButtonWindow EZPopButtonWindow
        +showFloatingWindowType(type, text)
    }

    class EZWindowType {
        <<enumeration>>
        EZWindowTypeMain
        EZWindowTypeFixed
        EZWindowTypeMini
        EZWindowTypePopButton
    }

    EZWindowManager --> EZWindowType
    EZWindowManager ..> EZBaseQueryViewController : hosts
```

*   **Main Window (`EZWindowTypeMain`)**: The standard input/search interface.
*   **Fixed Window (`EZWindowTypeFixed`)**: A window that can be pinned to a specific screen position [Easydict/Swift/Feature/Configuration/Defaults.Keys+Extension.swift:91-94]().
*   **Mini Window (`EZWindowTypeMini`)**: A compact window that typically appears near the mouse cursor [Easydict/Swift/Feature/Configuration/Defaults.Keys+Extension.swift:95-98]().
*   **Pop Button (`EZPopButtonWindow`)**: A small icon that appears after text selection to trigger a query on hover or click [Easydict/objc/ViewController/Window/WindowManager/EZWindowManager.m:158-187]().

Sources:
- [Easydict/objc/ViewController/Window/WindowManager/EZWindowManager.m:200-230]()
- [Easydict/Swift/Feature/Configuration/Defaults.Keys+Extension.swift:91-106]()

## Text-to-Speech (TTS)

Easydict provides robust TTS capabilities through the `EZAudioPlayer` class.

*   **Default Service**: Users can select a default TTS provider (e.g., Youdao, Google, Baidu) [Easydict/Swift/Feature/Configuration/AdvancedTab.swift:37-49]().
*   **English Optimization**: The `preferYoudaoTTSForEnglishWord` setting forces high-quality Youdao recordings for English terms even if another service is default [Easydict/Swift/Feature/Configuration/Defaults.Keys+Extension.swift:77-80]().
*   **System Fallback**: If an online service fails, the app can fall back to the native `NSSpeechSynthesizer` [Easydict/objc/Service/AudioPlayer/EZAudioPlayer.m:61-61]().
*   **Auto-Play**: Can be configured to automatically play audio upon query completion [Easydict/Swift/Feature/Configuration/Defaults.Keys+Extension.swift:45-45]().

Sources:
- [Easydict/objc/Service/AudioPlayer/EZAudioPlayer.m:44-61]()
- [Easydict/objc/Service/AudioPlayer/EZAudioPlayer.m:123-135]()
- [Easydict/Swift/Feature/Configuration/AdvancedTab.swift:50-57]()

## Advanced Configuration and Processing

Easydict performs several pre-processing steps on text before sending it to translation services:

1.  **Code Comment Removal**: Automatically strips symbols like `//`, `/*`, `#` from selected code snippets [Easydict/Swift/Feature/Configuration/Defaults.Keys+Extension.swift:139-142]().
2.  **Newline Handling**: Can replace newlines with spaces to prevent broken sentences in PDF translations [Easydict/Swift/Feature/Configuration/Defaults.Keys+Extension.swift:143-145]().
3.  **Language Detect Optimization**: Users can prioritize specific engines (Baidu, Google) for more accurate source language identification [Easydict/Swift/Feature/Configuration/MyConfiguration.swift:16-20]().
4.  **OCR Normalization**: Post-processes OCR text to fix common recognition errors [Easydict/Swift/Feature/Configuration/Defaults.Keys+Extension.swift:160-162]().

Sources:
- [Easydict/Swift/Feature/Configuration/MyConfiguration.swift:72-80]()
- [Easydict/Swift/Feature/Configuration/Defaults.Keys+Extension.swift:66-69]()
- [Easydict/Swift/View/SettingView/Tabs/TabView/AdvancedTab.swift:16-20]()

---

# Page: Installation and Requirements

# Installation and Requirements

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [Easydict-debug.xcconfig](Easydict-debug.xcconfig)
- [Easydict.xcconfig](Easydict.xcconfig)
- [Easydict.xcodeproj/xcshareddata/xcschemes/Easydict.xcscheme](Easydict.xcodeproj/xcshareddata/xcschemes/Easydict.xcscheme)
- [Easydict/App/Easydict-debug.entitlements](Easydict/App/Easydict-debug.entitlements)
- [Easydict/App/Easydict.entitlements](Easydict/App/Easydict.entitlements)
- [Easydict/Swift/Service/Apple/AppleOCREngine/View/OCRWindow.swift](Easydict/Swift/Service/Apple/AppleOCREngine/View/OCRWindow.swift)
- [LICENSE](LICENSE)
- [Podfile](Podfile)
- [Podfile.lock](Podfile.lock)
- [Pods/Manifest.lock](Pods/Manifest.lock)
- [Pods/Pods.xcodeproj/project.pbxproj](Pods/Pods.xcodeproj/project.pbxproj)
- [Pods/Target Support Files/Pods-Easydict/Pods-Easydict-acknowledgements.markdown](Pods/Target Support Files/Pods-Easydict/Pods-Easydict-acknowledgements.markdown)
- [Pods/Target Support Files/Pods-Easydict/Pods-Easydict-acknowledgements.plist](Pods/Target Support Files/Pods-Easydict/Pods-Easydict-acknowledgements.plist)
- [README.md](README.md)
- [README_ZH.md](README_ZH.md)
- [docs/en/GUIDE.md](docs/en/GUIDE.md)
- [docs/zh/GUIDE.md](docs/zh/GUIDE.md)

</details>



This document provides detailed instructions on how to install Easydict and outlines the system requirements necessary to run the application. Easydict is a macOS dictionary and translation application that supports various input methods and translation services.

## System Requirements

### macOS Version

Easydict has different version requirements depending on the release:

| Version | Required macOS Version |
|---------|------------------------|
| 2.8.0 and newer | macOS 13.0+ |
| 2.7.2 and older | macOS 11.0+ |

If you're using an older macOS version (11.0-12.x), you should use [Easydict 2.7.2](https://github.com/tisfeng/Easydict/releases/tag/2.7.2).

Sources: [README.md:90-91](), [docs/en/GUIDE.md:70-70]()

### Permissions

Easydict requires specific system permissions to interact with other applications and the screen.

- **Accessibility**: Required for text selection functionality. The app uses this to fetch text from the UI elements of other apps.
- **Screen Recording**: Required for the OCR screenshot translation feature.
- **AppleEvents**: Required to execute AppleScript for text retrieval in applications that do not support Accessibility well (e.g., Safari, Chrome).

```mermaid
graph TD
    subgraph "Permission Flow"
        User["User Trigger"] --> Trigger{"Trigger Type"}
        Trigger -->|"Select Translate"| Access["Accessibility Permission"]
        Trigger -->|"Screenshot OCR"| Screen["Screen Recording Permission"]
        Access -->|"Failure/Browser"| AS["AppleScript / AppleEvents"]
        AS -->|"Success"| Text["Text Content"]
        Access -->|"Success"| Text
        Screen -->|"Success"| Image["Image Buffer"]
    end
```

Sources: [docs/zh/GUIDE.md:145-161](), [docs/en/GUIDE.md:145-161]()

## Installation Methods

Easydict offers three installation methods to accommodate different user preferences.

```mermaid
flowchart TD
    Start["Start Installation"] --> Method{"Choose Installation Method"}
    Method -->|"Option 1"| Manual["Manual Download"]
    Method -->|"Option 2"| Brew["Homebrew"]
    Method -->|"Option 3"| Dev["Developer Build"]
    
    Manual --> M1["Download Release from GitHub"]
    M1 --> M2["Open .zip file"]
    M2 --> M3["Drag to Applications folder"]
    M3 --> End["Installation Complete"]
    
    Brew --> B1["Run Homebrew Command"]
    B1 --> B2["brew install --cask easydict"]
    B2 --> End
    
    Dev --> D1["Clone Repository"]
    D1 --> D2["Open Easydict.xcworkspace"]
    D2 --> D3["Build with Command+R"]
    D3 --> End
```

Sources: [README.md:78-91](), [docs/en/GUIDE.md:66-86]()

### 1. Manual Download and Installation

1. Visit the [Easydict Releases page](https://github.com/tisfeng/Easydict/releases).
2. Download the latest version compatible with your macOS.
3. Extract the `.zip` file and drag `Easydict.app` to your `/Applications` folder.

Sources: [README.md:86-88](), [docs/en/GUIDE.md:72-74]()

### 2. Homebrew Installation

If you use [Homebrew](https://brew.sh), install via:

```bash
brew install --cask easydict
```

Sources: [README.md:80-84](), [docs/en/GUIDE.md:76-82]()

### 3. Developer Build (from Source)

For developers or users who want to build the latest `dev` branch:

1. Clone the repository.
2. Open `Easydict.xcworkspace` (not `.xcodeproj`).
3. Press `Command + R` to build and run.

Sources: [docs/en/GUIDE.md:84-95]()

## Build Environment and Dependencies

### Xcode Requirements
- **Xcode 15+**: Required for the latest `main`/`dev` branches because the project uses the **String Catalog** (`.xcstrings`) feature for localization.
- **Xcode 13+**: Minimum for legacy branches (e.g., `xcode-14` branch).

Sources: [docs/en/GUIDE.md:109-113]()

### CocoaPods Setup
The project relies on CocoaPods for managing several Objective-C and Swift dependencies. 

| Pod Name | Purpose |
|----------|---------|
| `Masonry` | Auto Layout DSL for Objective-C views. |
| `ReactiveObjC` | Functional Reactive Programming (FRP) support. |
| `JLRoutes` | URL scheme handling and internal routing. |

Sources: [Podfile:9-11](), [Podfile.lock:1-4]()

**Initialization:**
If building from source, ensure you have CocoaPods installed and run:
```bash
pod install
```

Sources: [docs/en/GUIDE.md:115-117]()

### Debug Configuration

For debugging permission-sensitive features (OCR, Accessibility), it is recommended to sign the app with your own Apple Development Team ID.

1. Modify `Easydict-debug.xcconfig`.
2. Set `DEVELOPMENT_TEAM = [Your Team ID]`.
3. Set `CODE_SIGN_IDENTITY = Apple Development`.

To prevent git from tracking your local signing changes, use:
```bash
git update-index --skip-worktree Easydict-debug.xcconfig
```

Sources: [Easydict-debug.xcconfig:1-3](), [docs/en/GUIDE.md:97-105]()

## Code Entity Mapping

The following diagram maps high-level installation/requirement concepts to specific code entities and configuration files.

```mermaid
classDiagram
    class "Build Configuration" {
        Easydict.xcconfig
        Easydict-debug.xcconfig
        DEVELOPMENT_TEAM
    }
    class "Dependency Management" {
        Podfile
        Podfile.lock
        Pods.xcodeproj
    }
    class "Target Requirements" {
        MACOSX_DEPLOYMENT_TARGET: 13.0
        SDK: macosx
    }
    class "Xcode Scheme" {
        Easydict.xcscheme
        LaunchAction: Debug
        Environment: IDEPreferLogStreaming
    }

    "Build Configuration" <|-- "Xcode Scheme" : "Provides Settings"
    "Dependency Management" <|-- "Build Configuration" : "Integrated via xcconfig"
    "Target Requirements" <|-- "Build Configuration" : "Defines"
```

Sources: [Easydict-debug.xcconfig:1-3](), [Podfile:2-30](), [Easydict.xcodeproj/xcshareddata/xcschemes/Easydict.xcscheme:57-83]()

## Troubleshooting

### Toolchain Path Errors
If you encounter the error: `DT_TOOLCHAIN_DIR cannot be used to evaluate LD_RUNPATH_SEARCH_PATHS`, this is a known CocoaPods issue with Xcode 15. The project's `Podfile` includes a `post_install` hook to automatically fix this by replacing it with `TOOLCHAIN_DIR`.

Sources: [Podfile:27-38](), [docs/en/GUIDE.md:117-118]()

### Security & Privacy
If the app fails to capture text:
1. Open **System Settings** > **Privacy & Security**.
2. Ensure **Easydict** is enabled under **Accessibility** and **Screen Recording**.

Sources: [docs/zh/GUIDE.md:157-161]()

---

# Page: Contributing

# Contributing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.agents/overrides/README.md](.agents/overrides/README.md)
- [.agents/overrides/agent-overrides-flow.svg](.agents/overrides/agent-overrides-flow.svg)
- [.agents/overrides/fireworks-tech-graph-layout-rules.md](.agents/overrides/fireworks-tech-graph-layout-rules.md)
- [.agents/skills/git-commit/SKILL.md](.agents/skills/git-commit/SKILL.md)
- [.agents/skills/worktree-rebase-merge/SKILL.md](.agents/skills/worktree-rebase-merge/SKILL.md)
- [.github/ISSUE_TEMPLATE/cn_bug_report_zh.yml](.github/ISSUE_TEMPLATE/cn_bug_report_zh.yml)
- [.github/ISSUE_TEMPLATE/cn_feature_request.yml](.github/ISSUE_TEMPLATE/cn_feature_request.yml)
- [.github/ISSUE_TEMPLATE/en_bug_report.yml](.github/ISSUE_TEMPLATE/en_bug_report.yml)
- [.github/ISSUE_TEMPLATE/en_feature_request.yml](.github/ISSUE_TEMPLATE/en_feature_request.yml)
- [AGENTS.md](AGENTS.md)
- [Easydict/App/AppDelegate.m](Easydict/App/AppDelegate.m)
- [Easydict/App/Easydict-Bridging-Header.h](Easydict/App/Easydict-Bridging-Header.h)
- [Easydict/App/PrefixHeader.pch](Easydict/App/PrefixHeader.pch)
- [Easydict/Swift/Utility/Extensions/String/String+Convenience.swift](Easydict/Swift/Utility/Extensions/String/String+Convenience.swift)
- [Easydict/objc/Libraries/CoolToast/EZToast.m](Easydict/objc/Libraries/CoolToast/EZToast.m)
- [MIGRATION_PROGRESS.md](MIGRATION_PROGRESS.md)

</details>



This page outlines guidelines for contributing to the Easydict project, including reporting bugs, suggesting features, the mandatory Swift migration policy, and technical workflows for AI-assisted development.

## Getting Started with Development

### Development Environment Requirements

- **macOS 13.0+**: Required for the latest version and SwiftUI components [AGENTS.md:16-17]().
- **Xcode 15+**: Required for String Catalog (`.xcstrings`) functionality [AGENTS.md:131-132]().
- **CocoaPods**: Used for managing dependencies like `Masonry`, `MJExtension`, and `ReactiveObjC` [Easydict/App/PrefixHeader.pch:9-11]().

### Building and Testing

Easydict uses a hybrid build system. While `xcodebuild` is the primary tool, specific rules apply for automated environments:

- **Build Commands**: Use `xcodebuild build -workspace Easydict.xcworkspace -scheme Easydict` [AGENTS.md:83-86]().
- **Testing**: Run specific tests using `-only-testing:EasydictTests/UtilityFunctionsTests` [AGENTS.md:89-92]().
- **DerivedData**: To avoid permission issues in CI or agent environments, use a temporary path: `-derivedDataPath ~/Library/Developer/Xcode/DerivedData/Easydict-Temporary` [AGENTS.md:73-75]().

Sources: [AGENTS.md:16-110](), [Easydict/App/PrefixHeader.pch:9-11]()

## Project Structure

The codebase is organized by language and responsibility. New logic should always reside in the `Swift/` directory.

```mermaid
graph TD
    Root["Easydict/"] --> App["App/ (Entry & Bridging)"]
    Root --> Swift["Swift/ (New Source)"]
    Root --> ObjC["objc/ (Legacy - Maintenance Only)"]
    
    Swift --> Feature["Feature/ (ActionManager, Screenshot, Shortcut)"]
    Swift --> Service["Service/ (Translation & AI Providers)"]
    Swift --> SUtil["Utility/ (EventMonitor, Extensions)"]
    
    ObjC --> OUtil["Utility/ (Legacy Categories)"]
    ObjC --> OVC["ViewController/ (Legacy UI)"]
    
    App --> Bridge["Easydict-Bridging-Header.h"]
    App --> PCH["PrefixHeader.pch"]
```

Sources: [AGENTS.md:21-54](), [Easydict/App/Easydict-Bridging-Header.h:1-26](), [Easydict/App/PrefixHeader.pch:1-27]()

## Swift Migration Policy

Easydict is undergoing a strict migration from Objective-C to Swift. All contributors must adhere to the following core principles:

1.  **Swift-First**: All new features **must** be implemented in Swift/SwiftUI [MIGRATION_PROGRESS.md:6-7]().
2.  **No New ObjC**: It is absolutely forbidden to add new `.m` or `.h` files [MIGRATION_PROGRESS.md:7]().
3.  **Refactor Before Edit**: If you need to modify existing Objective-C code, you must migrate that component to Swift first [MIGRATION_PROGRESS.md:8-9]().
4.  **Bug Fixes Only**: Objective-C code is only allowed to receive critical bug fixes; no expansions are permitted [MIGRATION_PROGRESS.md:14-15]().

### Migration Status (2025)
- **AI Services**: 100% Migrated to Swift (OpenAI, Gemini, DeepSeek, etc.) [MIGRATION_PROGRESS.md:98]().
- **Infrastructure**: 100% Migrated (DarkMode, LocalStorage, AppModel) [MIGRATION_PROGRESS.md:99]().
- **Translation Services**: ~46% Migrated (Google, Bing, DeepL, Baidu completed) [MIGRATION_PROGRESS.md:97]().

Sources: [MIGRATION_PROGRESS.md:1-101]()

## Reporting Issues

### Bug Reports
Before submitting a bug, ensure you have:
1.  Checked the [FAQ](https://github.com/tisfeng/Easydict/wiki/FAQ) and [README](https://github.com/tisfeng/Easydict#readme) [.github/ISSUE_TEMPLATE/en_bug_report.yml:12-14]().
2.  Upgraded to the latest version [.github/ISSUE_TEMPLATE/en_bug_report.yml:18]().
3.  Exported logs via **Menu Icon -> Help -> Export log** (located at `~/Library/Caches/com.izual.Easydict/MMLogs`) [.github/ISSUE_TEMPLATE/en_bug_report.yml:71]().

### Feature Requests
Clearly describe the use case and provide reference examples from other applications if applicable [.github/ISSUE_TEMPLATE/en_feature_request.yml:33-36]().

Sources: [.github/ISSUE_TEMPLATE/en_bug_report.yml:1-108](), [.github/ISSUE_TEMPLATE/en_feature_request.yml:1-55]()

## AI and Agent Workflow

Easydict provides specific tooling and rules for AI agents (like GitHub Copilot, Cursor, or custom LLM agents) to ensure high-quality contributions.

### Git Commit Standards
Commits should follow the Angular-style format: `type(scope): subject` [.agents/skills/git-commit/SKILL.md:59]().
- **Bilingual Messages**: For non-English users, provide a local-language block followed by a 70-character separator and the English block [.agents/skills/git-commit/SKILL.md:44-50]().
- **Three-Paragraph Body**: Every commit message must include three paragraphs covering: Context, Change, and Impact [.agents/skills/git-commit/SKILL.md:56-65]().

### Technical Diagramming
When creating diagrams for documentation:
- Use Mermaid code blocks.
- Ensure labels are wrapped in double quotes `""` to avoid syntax errors [.agents/overrides/fireworks-tech-graph-layout-rules.md:9-11]().
- Do not use colors to maintain readability across different themes [.agents/overrides/fireworks-tech-graph-layout-rules.md:3]().

### Data Flow: Query Initialization
The following diagram bridges the high-level application lifecycle with the code entities responsible for triggering a translation.

```mermaid
sequenceDiagram
    participant U as User
    participant AM as AppDelegate
    participant SM as ShortcutManager
    participant WM as EZWindowManager
    participant QS as QueryService

    U->>AM: applicationDidFinishLaunching
    AM->>SM: setupShortcut()
    AM->>WM: showMainWindowIfNeeded()
    
    Note over SM, WM: User triggers shortcut or selection
    
    WM->>QS: startQuery(text)
    QS-->>WM: updateUI(EZQueryResult)
```

Sources: [Easydict/App/AppDelegate.m:19-29](), [Easydict/App/Easydict-Bridging-Header.h:10-11](), [MIGRATION_PROGRESS.md:42](), [MIGRATION_PROGRESS.md:193]()

## Localization (I18n)

- **String Catalogs**: Use `Localizable.xcstrings` for all user-facing text [AGENTS.md:131]().
- **Key Format**: Use lowercase, dot-separated keys: `<scope>.<category>.<element>` (e.g., `setting.general.appearance.light_dark_appearance`) [AGENTS.md:139-141]().
- **Dynamic Text**: Never concatenate localized strings. Use full sentences with arguments (e.g., `%@ found in %d files`) [AGENTS.md:136-138]().

Sources: [AGENTS.md:127-142]()

---

# Page: Architecture

# Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Easydict.xcodeproj/project.pbxproj](Easydict.xcodeproj/project.pbxproj)
- [Easydict.xcworkspace/xcshareddata/swiftpm/Package.resolved](Easydict.xcworkspace/xcshareddata/swiftpm/Package.resolved)
- [Easydict/App/AppDelegate.m](Easydict/App/AppDelegate.m)
- [Easydict/App/Easydict-Bridging-Header.h](Easydict/App/Easydict-Bridging-Header.h)
- [Easydict/App/PrefixHeader.pch](Easydict/App/PrefixHeader.pch)
- [Easydict/Swift/Feature/HTTPServer/Vapor/TranslationRequest.swift](Easydict/Swift/Feature/HTTPServer/Vapor/TranslationRequest.swift)
- [Easydict/Swift/Feature/HTTPServer/Vapor/routes.swift](Easydict/Swift/Feature/HTTPServer/Vapor/routes.swift)
- [Easydict/Swift/Service/Model/QueryServiceFactory.swift](Easydict/Swift/Service/Model/QueryServiceFactory.swift)
- [Easydict/Swift/Utility/Extensions/String/String+Convenience.swift](Easydict/Swift/Utility/Extensions/String/String+Convenience.swift)
- [Easydict/objc/Libraries/CoolToast/EZToast.m](Easydict/objc/Libraries/CoolToast/EZToast.m)
- [Easydict/objc/Service/Model/EZEnumTypes.h](Easydict/objc/Service/Model/EZEnumTypes.h)
- [Easydict/objc/Service/Model/EZEnumTypes.m](Easydict/objc/Service/Model/EZEnumTypes.m)
- [MIGRATION_PROGRESS.md](MIGRATION_PROGRESS.md)

</details>



This document provides a technical overview of Easydict's system architecture, explaining the main components and how they interact to provide translation and dictionary lookup functionality. Easydict is currently undergoing a phased migration from Objective-C to a Swift/SwiftUI-based architecture, following a strict policy that prohibits new Objective-C code [MIGRATION_PROGRESS.md:3-16]().

## System Overview

Easydict is built using a modular architecture that separates concerns across multiple specialized subsystems. The application is a hybrid codebase, leveraging Objective-C for legacy window management and Swift for core services, AI integration, and the modern settings UI.

```mermaid
graph TD
    subgraph "User Interface Layer"
        UI["EZBaseQueryWindow"]
        Settings["SettingView (SwiftUI)"]
    end
    
    subgraph "Application Control Layer"
        WM["EZWindowManager"]
        EM["MMEventMonitor"]
        DM["DetectManager"]
    end
    
    subgraph "Service Layer"
        QSF["QueryServiceFactory"]
        QS["QueryService"]
        DS["AppleDictionary / MDictService"]
        TS["BaiduService / GoogleService"]
        AS["StreamService (AI)"]
    end
    
    subgraph "Configuration Layer"
        Config["MyConfiguration"]
        Defaults["Defaults (Swift Library)"]
    end
    
    User((User)) --> UI
    UI --> WM
    UI --> EM
    WM --> QSF
    EM --> QSF
    DM --> QS
    QSF --> QS
    QS --> DS
    QS --> TS
    QS --> AS
    Config --> QS
    Config --> WM
    Defaults --> Config
    User --> Settings
    Settings --> Config
```

Sources:
- [Easydict/App/AppDelegate.m:19-29]()
- [Easydict/Swift/Service/Model/QueryServiceFactory.swift:15-101]()
- [MIGRATION_PROGRESS.md:1-101]()

## Core Architecture Components

### Application Entry and Bootstrap

The `AppDelegate` manages the application bootstrap, initializing shortcuts, window states, and the `DarkModeManager` [Easydict/App/AppDelegate.m:19-29](). It also registers URL scheme routers via `EZURLSchemeHandler` [Easydict/App/AppDelegate.m:26]().

```mermaid
sequenceDiagram
    participant App as AppDelegate
    participant Shortcut as ShortcutManager
    participant WM as EZWindowManager
    participant DM as DarkModeManager
    participant Config as MyConfiguration
    
    App->>Shortcut: setupShortcut()
    App->>WM: showMainWindowIfNeeded()
    App->>Config: shared.appearance
    App->>DM: updateDarkMode()
```

Sources:
- [Easydict/App/AppDelegate.m:19-29]()
- [Easydict/App/Easydict-Bridging-Header.h:5-26]()

### Window Management Architecture

The window system handles multiple display modes defined in `EZWindowType`: Main, Mini, and Fixed [Easydict/objc/Service/Model/EZEnumTypes.h:16-21](). `EZWindowManager` coordinates the lifecycle of these windows, often triggered by selection events or global shortcuts [Easydict/App/AppDelegate.m:24]().

For details, see [Window Management](#2.2).

### Event Monitoring and Selection

The application uses `MMEventMonitor` and `EventTapMonitor` to capture user input. Text acquisition is complex, utilizing a multi-strategy approach: Accessibility API (`AXSwift`), AppleScript, or simulated keyboard commands (Cmd+C) [Easydict/objc/Service/Model/EZEnumTypes.h:93-98]().

For details, see [Event Monitoring](#2.3).

### Configuration System

Easydict uses the `Defaults` framework for persistent storage, bridged to both Swift and Objective-C via `MyConfiguration` [MIGRATION_PROGRESS.md:81-85](). Settings are reactive, with UI components like `GeneralTab` and `AdvancedTab` updating the shared state via SwiftUI bindings.

For details, see [Configuration System](#2.4).

### Translation Service Architecture

The service layer is built on a hierarchy starting from the `QueryService` base class. `QueryServiceFactory` acts as a registry, mapping `ServiceType` identifiers (e.g., `google`, `openai`, `mdict`) to their respective implementations [Easydict/Swift/Service/Model/QueryServiceFactory.swift:70-100]().

```mermaid
classDiagram
    class QueryService {
        +uuid: String
        +translate(request)
    }
    
    class StreamService {
        +usesStreamingTransport: Bool
        +streamTranslate(request)
    }
    
    class QueryServiceFactory {
        +shared: QueryServiceFactory
        +service(typeId): QueryService
    }
    
    QueryService <|-- AppleDictionary
    QueryService <|-- BaiduService
    QueryService <|-- StreamService
    StreamService <|-- OpenAIService
    StreamService <|-- DeepSeekService
    StreamService <|-- GeminiService
    
    QueryServiceFactory ..> QueryService : creates
```

Sources:
- [Easydict/Swift/Service/Model/QueryServiceFactory.swift:38-50]()
- [Easydict/objc/Service/Model/EZEnumTypes.h:31-60]()
- [MIGRATION_PROGRESS.md:26-70]()

## Integration and Extensibility

### Local API Server (Vapor)
Easydict includes an embedded `Vapor` HTTP server that exposes core functionalities (translation, OCR, language detection) via a local REST API [Easydict/Swift/Feature/HTTPServer/Vapor/routes.swift:14-148]().

- **POST `/translate`**: Standard translation request [Easydict/Swift/Feature/HTTPServer/Vapor/routes.swift:20-67]().
- **POST `/streamTranslate`**: SSE (Server-Sent Events) stream for AI services [Easydict/Swift/Feature/HTTPServer/Vapor/routes.swift:70-111]().
- **POST `/ocr`**: Image text recognition [Easydict/Swift/Feature/HTTPServer/Vapor/routes.swift:114-133]().
- **GET `/selectedText`**: Retrieves currently selected text from the system [Easydict/Swift/Feature/HTTPServer/Vapor/routes.swift:144-147]().

### External Dependencies
The project leverages several high-profile Swift packages for its core features:
- **Networking**: `Alamofire` [Easydict.xcworkspace/xcshareddata/swiftpm/Package.resolved:22-29]().
- **AI SDKs**: `GoogleGenerativeAI`, `OpenAI` [Easydict.xcworkspace/xcshareddata/swiftpm/Package.resolved:112-119]().
- **System Integration**: `AXSwift` for accessibility, `Magnet` for global shortcuts [Easydict.xcworkspace/xcshareddata/swiftpm/Package.resolved:58-65]().

Sources:
- [Easydict/Swift/Feature/HTTPServer/Vapor/routes.swift:1-148]()
- [Easydict.xcworkspace/xcshareddata/swiftpm/Package.resolved:1-230]()

---

# Page: Core Components

# Core Components

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.claude/CLAUDE.md](.claude/CLAUDE.md)
- [Easydict/App/AppDelegate.m](Easydict/App/AppDelegate.m)
- [Easydict/App/Easydict-Bridging-Header.h](Easydict/App/Easydict-Bridging-Header.h)
- [Easydict/App/PrefixHeader.pch](Easydict/App/PrefixHeader.pch)
- [Easydict/Swift/Feature/DefaultAPIKeys/APIKey.swift](Easydict/Swift/Feature/DefaultAPIKeys/APIKey.swift)
- [Easydict/Swift/Feature/DefaultAPIKeys/EncryptedSecretKeys.plist](Easydict/Swift/Feature/DefaultAPIKeys/EncryptedSecretKeys.plist)
- [Easydict/Swift/Model/DetectManager.swift](Easydict/Swift/Model/DetectManager.swift)
- [Easydict/Swift/Service/Baidu/BaiduService.swift](Easydict/Swift/Service/Baidu/BaiduService.swift)
- [Easydict/Swift/Service/Model/QueryService.swift](Easydict/Swift/Service/Model/QueryService.swift)
- [Easydict/Swift/Service/Model/QueryServiceFactory.swift](Easydict/Swift/Service/Model/QueryServiceFactory.swift)
- [Easydict/Swift/Utility/Extensions/String/String+Convenience.swift](Easydict/Swift/Utility/Extensions/String/String+Convenience.swift)
- [Easydict/Swift/Utility/Logging/AnalyticsService.swift](Easydict/Swift/Utility/Logging/AnalyticsService.swift)
- [Easydict/objc/Libraries/CoolToast/EZToast.m](Easydict/objc/Libraries/CoolToast/EZToast.m)
- [Easydict/objc/Service/Model/EZEnumTypes.h](Easydict/objc/Service/Model/EZEnumTypes.h)
- [Easydict/objc/Service/Model/EZEnumTypes.m](Easydict/objc/Service/Model/EZEnumTypes.m)
- [MIGRATION_PROGRESS.md](MIGRATION_PROGRESS.md)

</details>



## Purpose and Scope

This document describes the core components of Easydict and how they interact. It provides a technical overview of the application's initialization, the query service architecture, language detection, and the hybrid Swift/Objective-C interoperability layer.

## Application Initialization

The application lifecycle begins in the `AppDelegate`, which coordinates the initial setup of shortcuts, window management, and routing.

```mermaid
sequenceDiagram
    participant OS as "macOS"
    participant AD as "AppDelegate"
    participant SM as "ShortcutManager"
    participant WM as "EZWindowManager"
    participant DM as "DarkModeManager"

    OS->>AD: applicationDidFinishLaunching:
    AD->>SM: setupShortcut()
    AD->>WM: showMainWindowIfNeeded()
    AD->>AD: registerRouters()
    AD->>DM: updateDarkMode(appearance)
```

Sources:
- [Easydict/App/AppDelegate.m:19-29]()

## Swift/ObjC Interoperability Bridge

Easydict is a hybrid codebase. The interoperability is maintained via a Bridging Header for Swift to access Objective-C, and a generated header for Objective-C to access Swift.

| Direction | Mechanism | Key File |
| :--- | :--- | :--- |
| **Swift → ObjC** | Bridging Header | `Easydict-Bridging-Header.h` |
| **ObjC → Swift** | Generated Header | `Easydict-Swift.h` |

The `PrefixHeader.pch` ensures that the generated Swift header is available globally to all Objective-C files, facilitating the ongoing migration from Objective-C to Swift.

Sources:
- [Easydict/App/Easydict-Bridging-Header.h:1-26]()
- [Easydict/App/PrefixHeader.pch:25-27]()
- [MIGRATION_PROGRESS.md:1-20]()

## Query Service Architecture

The translation system is built on a provider-agnostic base class, `QueryService` (aliased as `EZQueryService` in Objective-C).

### QueryService Base Class
`QueryService` defines the lifecycle of a translation request. It handles language mapping, audio playback (via `EZAudioPlayer`), and result state management.

Key properties and methods:
- `startQuery(_:)`: The primary entry point for a translation request.
- `prehandleQueryText(...)`: Handles initial validation and language detection.
- `resetServiceResult()`: Clears previous results before a new query.
- `languages()`: Returns supported `Language` enums for the specific service.

Sources:
- [Easydict/Swift/Service/Model/QueryService.swift:42-120]()
- [Easydict/Swift/Service/Model/QueryService.swift:216-230]()

### QueryServiceFactory
The `QueryServiceFactory` acts as a registry, mapping `ServiceType` strings to concrete `QueryService` implementations.

```mermaid
graph TD
    Factory["QueryServiceFactory"] --> |"instantiates"| QS["QueryService"]
    QS <|-- Baidu["BaiduService"]
    QS <|-- Google["GoogleService"]
    QS <|-- OpenAI["OpenAIService"]
    QS <|-- AppleDict["AppleDictionary"]
    
    subgraph "Registry Mapping"
        Mapping[".baidu -> BaiduService.self"]
        Mapping2[".google -> GoogleService.self"]
        Mapping3[".openAI -> OpenAIService.self"]
    end
```

Sources:
- [Easydict/Swift/Service/Model/QueryServiceFactory.swift:15-58]()
- [Easydict/Swift/Service/Model/QueryServiceFactory.swift:70-100]()

## DetectManager

`DetectManager` coordinates language detection and OCR. It implements a fallback strategy to ensure high accuracy by combining local system capabilities with cloud services.

### Detection Logic
1. **Apple Service**: Primary detection using local NLLanguageRecognizer.
2. **Optimization**: If the detected language is not in the user's preferred list, it triggers a secondary check via **Baidu** or **Google** based on user configuration (`languageDetectOptimize`).

### OCR Workflow
The `ocrAndDetectText` method performs OCR on an image (via `AppleService` by default) and immediately feeds the result into the language detection pipeline.

Sources:
- [Easydict/Swift/Model/DetectManager.swift:19-45]()
- [Easydict/Swift/Model/DetectManager.swift:60-80]()
- [Easydict/Swift/Model/DetectManager.swift:118-151]()

## Key Data Entities

The following table bridges high-level concepts to the code entities that manage them:

| Concept | Code Entity | File |
| :--- | :--- | :--- |
| **Service Identifier** | `EZServiceType` | [Easydict/objc/Service/Model/EZEnumTypes.h:31-60]() |
| **Trigger Action** | `EZActionType` | [Easydict/objc/Service/Model/EZEnumTypes.h:79-91]() |
| **Window Definition** | `EZWindowType` | [Easydict/objc/Service/Model/EZEnumTypes.h:16-21]() |
| **API Credentials** | `SecretKeyManager` | [Easydict/Swift/Feature/DefaultAPIKeys/APIKey.swift:63-82]() |

## API Key Management

Easydict uses a tiered requirement system for API keys, defined by `ServiceAPIKeyRequirement`:
- `.none`: No key needed.
- `.builtIn`: Uses keys from `EncryptedSecretKeys.plist` (decrypted at runtime via `SecretKeyManager`).
- `.userProvided`: Requires the user to input their own key in Settings.
- `.agentCLI`: Credentials managed externally by CLI tools (e.g., Claude Code).

Sources:
- [Easydict/Swift/Service/Model/QueryService.swift:14-36]()
- [Easydict/Swift/Feature/DefaultAPIKeys/APIKey.swift:55-82]()
- [Easydict/Swift/Feature/DefaultAPIKeys/EncryptedSecretKeys.plist:1-15]()

## Window Management Interface

`EZWindowManager` is the central authority for window lifecycle. It ensures that windows are displayed correctly based on user triggers (mouse position, shortcuts, etc.).

```mermaid
graph LR
    App["AppDelegate"] --> |"reopen / launch"| WM["EZWindowManager"]
    WM --> |"creates"| MW["Main Window"]
    WM --> |"creates"| FW["Fixed Window"]
    WM --> |"creates"| MNW["Mini Window"]
    
    subgraph "Window Logic"
        WM -.-> |"showMainWindowIfNeeded"| MW
        WM -.-> |"updateFloatingWindowType"| FW
    end
```

Sources:
- [Easydict/App/AppDelegate.m:24-43]()
- [Easydict/App/Easydict-Bridging-Header.h:11-12]()
- [Easydict/objc/Service/Model/EZEnumTypes.m:89-100]()

---

# Page: Window Management

# Window Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Easydict/App/EasydictApp.swift](Easydict/App/EasydictApp.swift)
- [Easydict/App/Localizable.xcstrings](Easydict/App/Localizable.xcstrings)
- [Easydict/Swift/Feature/Configuration/Defaults.Keys+Extension.swift](Easydict/Swift/Feature/Configuration/Defaults.Keys+Extension.swift)
- [Easydict/Swift/Feature/Configuration/MyConfiguration.swift](Easydict/Swift/Feature/Configuration/MyConfiguration.swift)
- [Easydict/Swift/Service/Youdao/YoudaoService.swift](Easydict/Swift/Service/Youdao/YoudaoService.swift)
- [Easydict/Swift/View/MenuView/MainMenuCommand.swift](Easydict/Swift/View/MenuView/MainMenuCommand.swift)
- [Easydict/Swift/View/MenuView/MainMenuShortcutCommand.swift](Easydict/Swift/View/MenuView/MainMenuShortcutCommand.swift)
- [Easydict/Swift/View/SettingView/SettingView.swift](Easydict/Swift/View/SettingView/SettingView.swift)
- [Easydict/Swift/View/SettingView/Tabs/TabView/AboutTab.swift](Easydict/Swift/View/SettingView/Tabs/TabView/AboutTab.swift)
- [Easydict/Swift/View/SettingView/Tabs/TabView/AdvancedTab.swift](Easydict/Swift/View/SettingView/Tabs/TabView/AdvancedTab.swift)
- [Easydict/Swift/View/SettingView/Tabs/TabView/GeneralTab.swift](Easydict/Swift/View/SettingView/Tabs/TabView/GeneralTab.swift)
- [Easydict/Swift/View/Window/HostWindowManager.swift](Easydict/Swift/View/Window/HostWindowManager.swift)
- [Easydict/objc/Service/AudioPlayer/EZAudioPlayer.m](Easydict/objc/Service/AudioPlayer/EZAudioPlayer.m)
- [Easydict/objc/Service/WebViewTranslator/EZWebViewTranslator.m](Easydict/objc/Service/WebViewTranslator/EZWebViewTranslator.m)
- [Easydict/objc/Utility/EZCoordinateUtils/EZCoordinateUtils.h](Easydict/objc/Utility/EZCoordinateUtils/EZCoordinateUtils.h)
- [Easydict/objc/Utility/EZCoordinateUtils/EZCoordinateUtils.m](Easydict/objc/Utility/EZCoordinateUtils/EZCoordinateUtils.m)
- [Easydict/objc/ViewController/View/Titlebar/EZTitlebar.h](Easydict/objc/ViewController/View/Titlebar/EZTitlebar.h)
- [Easydict/objc/ViewController/Window/BaseQueryWindow/EZBaseQueryViewController.m](Easydict/objc/ViewController/Window/BaseQueryWindow/EZBaseQueryViewController.m)
- [Easydict/objc/ViewController/Window/BaseQueryWindow/EZBaseQueryWindow.m](Easydict/objc/ViewController/Window/BaseQueryWindow/EZBaseQueryWindow.m)
- [Easydict/objc/ViewController/Window/WindowManager/EZLayoutManager.h](Easydict/objc/ViewController/Window/WindowManager/EZLayoutManager.h)
- [Easydict/objc/ViewController/Window/WindowManager/EZLayoutManager.m](Easydict/objc/ViewController/Window/WindowManager/EZLayoutManager.m)
- [Easydict/objc/ViewController/Window/WindowManager/EZWindowManager.h](Easydict/objc/ViewController/Window/WindowManager/EZWindowManager.h)
- [Easydict/objc/ViewController/Window/WindowManager/EZWindowManager.m](Easydict/objc/ViewController/Window/WindowManager/EZWindowManager.m)

</details>



## Purpose and Scope

This document describes Easydict's window management system, which is responsible for creating, displaying, positioning, and managing the various types of windows used throughout the application. The system is centered around `EZWindowManager`, which orchestrates the lifecycle of windows from user trigger (text selection, shortcut, or OCR) to result display. It bridges Objective-C windowing logic with Swift-based configuration management.

## Window Types

Easydict utilizes a hierarchy of window classes derived from `EZBaseQueryWindow`. Each window type is optimized for a specific interaction model.

```mermaid
classDiagram
    class EZBaseQueryWindow {
        +EZWindowType windowType
        +EZBaseQueryViewController queryViewController
        +BOOL pin
        +initWithWindowType(type)
        +updateWindowLevel(pin)
    }
    
    class EZMainQueryWindow {
        +shared()$
    }
    
    class EZFixedQueryWindow {
        +shared()$
    }
    
    class EZMiniQueryWindow {
        +init()
    }
    
    class EZPopButtonWindow {
        +EZButton popButton
    }
    
    EZBaseQueryWindow <|-- EZMainQueryWindow
    EZBaseQueryWindow <|-- EZFixedQueryWindow
    EZBaseQueryWindow <|-- EZMiniQueryWindow
    NSWindow <|-- EZPopButtonWindow
```

### Window Category Definitions
The system defines windows using the `EZWindowType` enum:
- **`EZWindowTypeMain`**: The primary persistent window.
- **`EZWindowTypeFixed`**: A floating window that appears at a pre-defined screen position.
- **`EZWindowTypeMini`**: A compact window that typically follows the mouse or selection.
- **`EZWindowTypePopButton`**: A transient "lookup icon" that appears near selected text.

Sources:
- [Easydict/objc/ViewController/Window/BaseQueryWindow/EZBaseQueryWindow.m:19-45]()
- [Easydict/objc/ViewController/Window/WindowManager/EZWindowManager.m:200-222]()

## EZWindowManager Lifecycle

`EZWindowManager` is a singleton that acts as the central coordinator. It monitors application activation states and manages the transitions between different window types.

### Initialization and Setup
Upon initialization, `EZWindowManager` sets up event monitors and observes workspace notifications to track the `lastFrontmostApplication`, ensuring focus can be restored after a translation.

```mermaid
sequenceDiagram
    participant EM as EZEventMonitor
    participant WM as EZWindowManager
    participant CFG as MyConfiguration
    participant WIN as EZBaseQueryWindow

    EM->>WM: setSelectedTextBlock(text)
    WM->>CFG: get mouseSelectTranslateWindowType
    WM->>WM: getPopButtonWindowLocation()
    WM->>WIN: orderFrontRegardless (PopButton)
    
    Note over WM, WIN: User clicks PopButton
    
    WIN->>WM: popButtonWindowClicked()
    WM->>WM: showFloatingWindowType(type, text)
    WM->>WIN: makeKeyAndOrderFront (QueryWindow)
```

### Key Lifecycle Functions
- **`showFloatingWindowType:queryText:`**: The entry point for displaying a translation window. It handles window creation via lazy getters and ensures the window is ordered front [Easydict/objc/ViewController/Window/WindowManager/EZWindowManager.m:235-250]().
- **`closeFloatingWindowIfNotPinned:`**: Automatically dismisses floating windows when they lose focus, unless the "pin" (Always on Top) feature is active [Easydict/objc/ViewController/Window/WindowManager/EZWindowManager.m:141-149]().
- **`saveFrontmostApplication`**: Captures the currently active app before Easydict takes focus [Easydict/objc/ViewController/Window/WindowManager/EZWindowManager.m:81-90]().

Sources:
- [Easydict/objc/ViewController/Window/WindowManager/EZWindowManager.m:39-79]()
- [Easydict/objc/ViewController/Window/BaseQueryWindow/EZBaseQueryWindow.m:130-135]()

## EZBaseQueryViewController

The `EZBaseQueryViewController` is the content controller for all query windows (Main, Fixed, Mini). It manages the `NSTableView` that hosts the query input and service results.

### Data Flow and Layout
The controller manages a `EZQueryModel` which holds the state of the current query, including the text and detection results from `EZDetectManager`.

| Component | Class | Responsibility |
| :--- | :--- | :--- |
| **Input** | `EZQueryView` | Handles text entry and language selection [Easydict/objc/ViewController/Window/BaseQueryWindow/EZBaseQueryViewController.m:55-55](). |
| **Results** | `EZResultView` | Renders translation output from various services [Easydict/objc/ViewController/Window/BaseQueryWindow/EZBaseQueryViewController.m:26-26](). |
| **Detection** | `EZDetectManager` | Identifies source language and processes text [Easydict/objc/ViewController/Window/BaseQueryWindow/EZBaseQueryViewController.m:70-70](). |

### Window Height Management
The controller dynamically calculates window height based on the content of the `NSTableView`. It uses `EZLayoutManager` to ensure the window does not exceed the `maxWindowHeightPercentage` of the screen [Easydict/Swift/Feature/Configuration/MyConfiguration.swift:118-119]().

Sources:
- [Easydict/objc/ViewController/Window/BaseQueryWindow/EZBaseQueryViewController.m:101-110]()
- [Easydict/objc/ViewController/Window/BaseQueryWindow/EZBaseQueryViewController.m:154-181]()

## EZLayoutManager and Coordinate Utilities

Window positioning is handled by `EZLayoutManager` in conjunction with `EZCoordinateUtils`.

### Positioning Logic
Windows are positioned based on the `EZShowWindowPosition` enum, which supports nine anchor points (e.g., `topRight`, `center`) or the `mouse` position.

```mermaid
flowchart TD
    subgraph "Coordinate Space"
        Screen["NSScreen visibleFrame"]
        Mouse["NSEvent mouseLocation"]
    end

    subgraph "EZLayoutManager"
        Calc["windowFrameWithType:"]
        Update["updateWindowFrame:"]
    end

    subgraph "EZCoordinateUtils"
        Safe["getFrameSafePoint:"]
    end

    Screen --> Calc
    Mouse --> Calc
    Calc --> Safe
    Safe -->|"Returns"| FinalPoint["Screen Coordinates"]
```

### Key Utilities
- **`getFrameSafePoint:moveToPoint:inScreenVisibleFrame:`**: Ensures a window does not bleed off the edge of the screen by adjusting its origin [Easydict/objc/Utility/EZCoordinateUtils/EZCoordinateUtils.m:30-60]().
- **`windowFrameWithType:`**: Retrieves the stored frame for a specific window type from defaults or calculates a default centered frame [Easydict/objc/ViewController/Window/WindowManager/EZLayoutManager.m:50-80]().

Sources:
- [Easydict/objc/ViewController/Window/WindowManager/EZLayoutManager.m:24-45]()
- [Easydict/objc/Utility/EZCoordinateUtils/EZCoordinateUtils.m:15-28]()

## Window Configuration

Window behavior is highly configurable via the `MyConfiguration` class, which wraps `Defaults.Keys`.

| Configuration Key | Default | Description |
| :--- | :--- | :--- |
| `fixedWindowPosition` | `.right` | Screen anchor for the Fixed window [Easydict/Swift/Feature/Configuration/Defaults.Keys+Extension.swift:91-94](). |
| `miniWindowPosition` | `.mouse` | Anchor for the Mini window [Easydict/Swift/Feature/Configuration/Defaults.Keys+Extension.swift:95-98](). |
| `mouseSelectTranslateWindowType` | `.fixed` | Window type to trigger on mouse selection [Easydict/Swift/Feature/Configuration/Defaults.Keys+Extension.swift:99-102](). |
| `pinWindowWhenDisplayed` | `false` | Whether windows stay on top by default [Easydict/Swift/Feature/Configuration/Defaults.Keys+Extension.swift:107-109](). |
| `maxWindowHeightPercentage` | `80` | Limit for dynamic window height [Easydict/Swift/Feature/Configuration/MyConfiguration.swift:119-119](). |

Sources:
- [Easydict/Swift/Feature/Configuration/MyConfiguration.swift:63-71]()
- [Easydict/Swift/View/SettingView/Tabs/TabView/AdvancedTab.swift:105-156]()

---

# Page: Event Monitoring

# Event Monitoring

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Easydict/Swift/Feature/ActionManager/ActionManager.swift](Easydict/Swift/Feature/ActionManager/ActionManager.swift)
- [Easydict/Swift/Model/ForceGetSelectedTextType.swift](Easydict/Swift/Model/ForceGetSelectedTextType.swift)
- [Easydict/Swift/Utility/AppleScript/AppleScriptExecutor.swift](Easydict/Swift/Utility/AppleScript/AppleScriptExecutor.swift)
- [Easydict/Swift/Utility/AppleScript/AppleScriptProcessExecutor.swift](Easydict/Swift/Utility/AppleScript/AppleScriptProcessExecutor.swift)
- [Easydict/Swift/Utility/AppleScript/AppleScriptTask+Browser.swift](Easydict/Swift/Utility/AppleScript/AppleScriptTask+Browser.swift)
- [Easydict/Swift/Utility/AppleScript/AppleScriptTask+System.swift](Easydict/Swift/Utility/AppleScript/AppleScriptTask+System.swift)
- [Easydict/Swift/Utility/AppleScript/AppleScriptTask.swift](Easydict/Swift/Utility/AppleScript/AppleScriptTask.swift)
- [Easydict/Swift/Utility/Constants/AppBundleIDs.swift](Easydict/Swift/Utility/Constants/AppBundleIDs.swift)
- [Easydict/Swift/Utility/EventMonitor/Core/AppContextProvider.swift](Easydict/Swift/Utility/EventMonitor/Core/AppContextProvider.swift)
- [Easydict/Swift/Utility/EventMonitor/Core/EventMonitor.swift](Easydict/Swift/Utility/EventMonitor/Core/EventMonitor.swift)
- [Easydict/Swift/Utility/EventMonitor/Engine/EventMonitorEngine.swift](Easydict/Swift/Utility/EventMonitor/Engine/EventMonitorEngine.swift)
- [Easydict/Swift/Utility/EventMonitor/Engine/EventTapMonitor.swift](Easydict/Swift/Utility/EventMonitor/Engine/EventTapMonitor.swift)
- [Easydict/Swift/Utility/EventMonitor/Model/SelectedTextSnapshot.swift](Easydict/Swift/Utility/EventMonitor/Model/SelectedTextSnapshot.swift)
- [Easydict/Swift/Utility/EventMonitor/UI/PopButtonVisibilityController.swift](Easydict/Swift/Utility/EventMonitor/UI/PopButtonVisibilityController.swift)
- [Easydict/Swift/Utility/EventMonitor/Utilities/GeometryHelper.swift](Easydict/Swift/Utility/EventMonitor/Utilities/GeometryHelper.swift)
- [Easydict/Swift/Utility/EventMonitor/Utilities/RectHelper.swift](Easydict/Swift/Utility/EventMonitor/Utilities/RectHelper.swift)
- [Easydict/Swift/Utility/EventMonitor/Workflow/SelectionWorkflow.swift](Easydict/Swift/Utility/EventMonitor/Workflow/SelectionWorkflow.swift)
- [Easydict/Swift/Utility/EventMonitor/Workflow/TriggerEvaluator.swift](Easydict/Swift/Utility/EventMonitor/Workflow/TriggerEvaluator.swift)
- [Easydict/Swift/Utility/Extensions/String/String+Extension.swift](Easydict/Swift/Utility/Extensions/String/String+Extension.swift)
- [Easydict/Swift/Utility/SystemUtility/FocusedElementInfo.swift](Easydict/Swift/Utility/SystemUtility/FocusedElementInfo.swift)
- [Easydict/Swift/Utility/SystemUtility/SystemUtility+AX.swift](Easydict/Swift/Utility/SystemUtility/SystemUtility+AX.swift)
- [Easydict/Swift/Utility/SystemUtility/SystemUtility+AppleScript.swift](Easydict/Swift/Utility/SystemUtility/SystemUtility+AppleScript.swift)
- [Easydict/Swift/Utility/SystemUtility/SystemUtility+Shortcut.swift](Easydict/Swift/Utility/SystemUtility/SystemUtility+Shortcut.swift)
- [Easydict/Swift/Utility/SystemUtility/SystemUtility.swift](Easydict/Swift/Utility/SystemUtility/SystemUtility.swift)
- [Easydict/objc/ViewController/View/CustomButton/EZReplaceTextButton/EZReplaceTextButton.m](Easydict/objc/ViewController/View/CustomButton/EZReplaceTextButton/EZReplaceTextButton.m)
- [EasydictTests/Utility/AppleScript/AppleScriptExecutorTests.swift](EasydictTests/Utility/AppleScript/AppleScriptExecutorTests.swift)
- [EasydictTests/Utility/AppleScript/AppleScriptProcessExecutorTests.swift](EasydictTests/Utility/AppleScript/AppleScriptProcessExecutorTests.swift)
- [docs/select_text_flow.md](docs/select_text_flow.md)

</details>



The Event Monitoring system in Easydict is responsible for capturing user input events, such as mouse clicks, keyboard shortcuts, and text selections, to trigger translation operations. This subsystem provides a robust pipeline for detecting when users select text across different applications and activating translation features via Accessibility APIs, AppleScript, or forced clipboard operations.

## Overview and Architecture

The system provides a centralized mechanism for capturing and processing user input events across macOS. It primarily handles event detection, coordinate tracking for UI placement, and text retrieval via a multi-strategy workflow.

```mermaid
graph TD
    subgraph "Event Monitoring System"
        EventMonitor["EventMonitor (Singleton)"]
        EventMonitorEngine["EventMonitorEngine"]
        EventTapMonitor["EventTapMonitor"]
        SelectionWorkflow["SelectionWorkflow"]
        TriggerEvaluator["TriggerEvaluator"]
        PopButtonController["PopButtonVisibilityController"]
    end

    subgraph "External Interfaces"
        System["macOS System Events"]
        AX["Accessibility API"]
        AS["AppleScript (Browsers)"]
        PB["Pasteboard (Forced Copy)"]
    end

    System -->|"NSEvent"| EventMonitorEngine
    System -->|"CGEvent"| EventTapMonitor
    
    EventMonitorEngine -->|"Dispatch"| EventMonitor
    EventTapMonitor -->|"Dispatch"| EventMonitor
    
    EventMonitor -->|"Evaluate Triggers"| TriggerEvaluator
    EventMonitor -->|"Orchestrate"| SelectionWorkflow
    
    SelectionWorkflow -->|"Strategy 1"| AX
    SelectionWorkflow -->|"Strategy 2"| AS
    SelectionWorkflow -->|"Strategy 3"| PB
    
    EventMonitor -->|"Control UI"| PopButtonController
```

Sources:
- [Easydict/Swift/Utility/EventMonitor/Core/EventMonitor.swift:29-46]()
- [Easydict/Swift/Utility/EventMonitor/Workflow/SelectionWorkflow.swift:15-25]()

## Core Components

### EventMonitor Class
`EventMonitor` is the primary coordinator. It manages the lifecycle of monitoring engines and provides the public API for retrieving selected text.

*   **`EventMonitorEngine`**: Wraps `NSEvent.addLocalMonitor` and `NSEvent.addGlobalMonitor` to capture high-level mouse and keyboard events [Easydict/Swift/Utility/EventMonitor/Core/EventMonitor.swift:106-117]().
*   **`EventTapMonitor`**: Uses a low-level `CGEventTap` to monitor global key events (like the Escape key) that might not be captured by standard `NSEvent` monitors [Easydict/Swift/Utility/EventMonitor/Engine/EventTapMonitor.swift:30-40]().
*   **`SelectionWorkflow`**: Orchestrates the logic for fetching text from the system [Easydict/Swift/Utility/EventMonitor/Workflow/SelectionWorkflow.swift:15-26]().

### Selection Workflow & Strategies
Easydict employs a hierarchical strategy to retrieve selected text, ensuring compatibility across diverse macOS applications.

| Strategy | Implementation | Use Case |
| :--- | :--- | :--- |
| **Accessibility** | `AXUIElement` / `SelectedTextKit` | Standard native apps (Xcode, Finder, etc.) |
| **AppleScript** | `NSAppleScript` via `AppleScriptTask` | Browsers (Safari, Chrome, Edge) |
| **Forced Copy** | Simulated `Cmd+C` or Menu Bar Action | Apps with poor AX support (WeChat, Electron apps) |

Sources:
- [Easydict/Swift/Utility/EventMonitor/Workflow/SelectionWorkflow.swift:44-90]()
- [Easydict/Swift/Utility/AppleScript/AppleScriptTask+Browser.swift:33-39]()

## Text Selection Flow

The retrieval of text is an asynchronous process that traverses several fallback layers.

```mermaid
sequenceDiagram
    participant EM as EventMonitor
    participant SW as SelectionWorkflow
    participant AX as Accessibility API
    participant AS as AppleScript Task
    participant PB as Pasteboard Manager

    EM->>SW: getSelectedTextSnapshot()
    SW->>AX: Fetch via kAXSelectedTextAttribute
    
    alt AX Success
        AX-->>SW: Text Content
    else AX Empty/Failure & Is Browser
        SW->>AS: execute JavaScript "window.getSelection()"
        AS-->>SW: Text Content
    else All Failed & Force Enabled
        SW->>PB: backupPasteboard()
        SW->>PB: simulateCommandC()
        PB-->>SW: Clipboard Content
        SW->>PB: restorePasteboard()
    end
    
    SW-->>EM: SelectedTextSnapshot
```

Sources:
- [Easydict/Swift/Utility/EventMonitor/Workflow/SelectionWorkflow.swift:42-96]()
- [Easydict/Swift/Utility/EventMonitor/Workflow/SelectionWorkflow.swift:124-155]()
- [Easydict/Swift/Utility/EventMonitor/Workflow/SelectionWorkflow.swift:168-189]()

## Event Handling Logic

The `EventMonitor` processes various event types to determine when to show or hide the translation UI.

*   **Left Mouse Down**: Records the start point and checks for double/triple click patterns via `TriggerEvaluator` [Easydict/Swift/Utility/EventMonitor/Core/EventMonitor.swift:121-133]().
*   **Left Mouse Up**: Calculates the selection area and determines if a "drag" trigger occurred [Easydict/Swift/Utility/EventMonitor/Core/EventMonitor.swift:68-70]().
*   **Flags Changed**: Monitors modifier keys (Shift, Command, Option). Specifically handles the "Double Command" shortcut to invoke the main window [Easydict/Swift/Utility/EventMonitor/Core/EventMonitor.swift:76-78]().
*   **Key Down**: Dismisses the pop-up button if the user starts typing or hits Escape [Easydict/Swift/Utility/EventMonitor/Engine/EventTapMonitor.swift:47-62]().

Sources:
- [Easydict/Swift/Utility/EventMonitor/Core/EventMonitor.swift:120-133]()
- [Easydict/Swift/Utility/EventMonitor/Engine/EventTapMonitor.swift:47-62]()

## Text Insertion and Replacement

Beyond monitoring, the system provides `SystemUtility` to insert or replace text in the focused application. This is used for features like "Translate and Replace".

### Insertion Strategies
1.  **Accessibility**: Sets the `kAXValueAttribute` or `kAXSelectedTextAttribute` of the focused element [Easydict/Swift/Utility/SystemUtility/SystemUtility+AX.swift:81-91]().
2.  **AppleScript**: Uses `document.execCommand('insertText', ...)` for browsers [Easydict/Swift/Utility/AppleScript/AppleScriptTask+Browser.swift:122-132]().
3.  **Keyboard Emulation**: Simulates `Cmd+V` (Paste) for apps in compatibility mode [Easydict/Swift/Utility/SystemUtility/SystemUtility.swift:76-97]().

```mermaid
graph LR
    Action["ActionManager"] -->|"insertText(text)"| Utility["SystemUtility"]
    Utility -->|"Strategy: AX"| AX_API["Accessibility API"]
    Utility -->|"Strategy: AS"| AS_API["AppleScript (Browsers)"]
    Utility -->|"Strategy: Shortcut"| KB_SIM["Keyboard Simulation (Cmd+V)"]
```

Sources:
- [Easydict/Swift/Feature/ActionManager/ActionManager.swift:158-189]()
- [Easydict/Swift/Utility/SystemUtility/SystemUtility.swift:105-108]()
- [Easydict/Swift/Utility/SystemUtility/SystemUtility+AX.swift:124-145]()

## Application-Specific Logic

The `AppContextProvider` determines trigger behavior based on the frontmost application's bundle ID.

*   **Allowlists**: Certain apps (e.g., WeChat) have inconsistent AX implementations and are placed in allowlists for specific heuristics like "Paste menu item check" [Easydict/Swift/Utility/SystemUtility/SystemUtility.swift:27-31]().
*   **Trigger Configurations**: Default triggers (double-click, drag) are filtered based on the application type to avoid accidental triggers in apps where selection is frequent but translation is rarely needed [Easydict/Swift/Utility/EventMonitor/Core/AppContextProvider.swift:22-44]().

Sources:
- [Easydict/Swift/Utility/EventMonitor/Core/AppContextProvider.swift:18-44]()
- [Easydict/Swift/Utility/SystemUtility/SystemUtility.swift:27-31]()

## Volume Management

To ensure a "silent" experience during forced copy operations (which usually trigger a system beep if the clipboard is empty or the app resists), the system temporarily mutes alert volumes.

*   **`muteAlertVolume()`**: Uses AppleScript to set the system alert volume to 0 while capturing the previous value [Easydict/Swift/Utility/AppleScript/AppleScriptTask+System.swift:32-36]().
*   **`setAlertVolume()`**: Restores the original volume once the text retrieval operation completes [Easydict/Swift/Utility/AppleScript/AppleScriptTask+System.swift:24-28]().

Sources:
- [Easydict/Swift/Utility/AppleScript/AppleScriptTask+System.swift:12-21]()
- [Easydict/Swift/Utility/AppleScript/AppleScriptTask+System.swift:32-60]()

---

# Page: Configuration System

# Configuration System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Easydict/App/Info-debug.plist](Easydict/App/Info-debug.plist)
- [Easydict/App/Info.plist](Easydict/App/Info.plist)
- [Easydict/App/InfoPlist.xcstrings](Easydict/App/InfoPlist.xcstrings)
- [Easydict/App/Localizable.xcstrings](Easydict/App/Localizable.xcstrings)
- [Easydict/Swift/Feature/Configuration/Defaults.Keys+Extension.swift](Easydict/Swift/Feature/Configuration/Defaults.Keys+Extension.swift)
- [Easydict/Swift/Feature/Configuration/MyConfiguration.swift](Easydict/Swift/Feature/Configuration/MyConfiguration.swift)
- [Easydict/Swift/Feature/Localization/I18nHelper.swift](Easydict/Swift/Feature/Localization/I18nHelper.swift)
- [Easydict/Swift/Feature/Localization/LanguageState.swift](Easydict/Swift/Feature/Localization/LanguageState.swift)
- [Easydict/Swift/Service/OpenAI/ChatMessage.swift](Easydict/Swift/Service/OpenAI/ChatMessage.swift)
- [Easydict/Swift/Service/OpenAI/StreamService+Configuration.swift](Easydict/Swift/Service/OpenAI/StreamService+Configuration.swift)
- [Easydict/Swift/Service/Youdao/YoudaoService.swift](Easydict/Swift/Service/Youdao/YoudaoService.swift)
- [Easydict/Swift/View/SettingView/Tabs/TabView/AdvancedTab.swift](Easydict/Swift/View/SettingView/Tabs/TabView/AdvancedTab.swift)
- [Easydict/Swift/View/SettingView/Tabs/TabView/GeneralTab.swift](Easydict/Swift/View/SettingView/Tabs/TabView/GeneralTab.swift)
- [Easydict/objc/Service/AudioPlayer/EZAudioPlayer.m](Easydict/objc/Service/AudioPlayer/EZAudioPlayer.m)
- [Easydict/objc/ViewController/Cell/EZSelectLanguageCell.m](Easydict/objc/ViewController/Cell/EZSelectLanguageCell.m)
- [Easydict/objc/ViewController/View/CustomButton/LanguageButton/EZDetectLanguageButton.m](Easydict/objc/ViewController/View/CustomButton/LanguageButton/EZDetectLanguageButton.m)
- [Easydict/objc/ViewController/View/CustomButton/LanguageButton/EZSelectLanguageButton.m](Easydict/objc/ViewController/View/CustomButton/LanguageButton/EZSelectLanguageButton.m)
- [Easydict/objc/ViewController/View/PopUpButton/EZPopUpButton.m](Easydict/objc/ViewController/View/PopUpButton/EZPopUpButton.m)
- [Easydict/objc/ViewController/Window/BaseQueryWindow/EZBaseQueryViewController.m](Easydict/objc/ViewController/Window/BaseQueryWindow/EZBaseQueryViewController.m)
- [Easydict/objc/ViewController/Window/WindowManager/EZWindowManager.m](Easydict/objc/ViewController/Window/WindowManager/EZWindowManager.m)

</details>



The Configuration System in Easydict manages application settings, preferences, and configurable options. It provides a central repository for all settings, handles persistent storage using `UserDefaults`, and propagates changes to relevant components using Combine publishers.

## Overview

Easydict's configuration system revolves around the `MyConfiguration` class, a Swift/Objective-C bridge that serves as the central point for accessing and modifying settings. Settings are persisted using the `Defaults` library (a Swift package wrapper around `UserDefaults`) through property wrappers. 

### Architecture Diagram

```mermaid
graph TD
    User((("User"))) --> |"Adjusts settings"| SettingsUI["SwiftUI SettingView"]
    SettingsUI --> |"Updates @Default values"| DefaultsKeys["Defaults.Keys Extension"]
    DefaultsKeys <--> |"Persist data"| UserDefaults["UserDefaults Storage"]
    
    MyConfiguration["MyConfiguration (Swift/ObjC Bridge)"] --> |"Wraps"| DefaultsKeys
    MyConfiguration --> |"Publish changes"| Combine["Combine Publishers"]
    
    Combine --> |"Notify"| ObjC_Controllers["Objective-C ViewControllers"]
    ObjC_Controllers --> |"Read via shared instance"| MyConfiguration
```

Sources: [Easydict/Swift/Feature/Configuration/MyConfiguration.swift:32-49](), [Easydict/Swift/Feature/Configuration/Defaults.Keys+Extension.swift:14-17](), [Easydict/objc/ViewController/Window/BaseQueryWindow/EZBaseQueryViewController.m:138-148]()

## Core Components

### MyConfiguration Swift/ObjC Bridge

The `MyConfiguration` class is implemented as a singleton via the `shared` static property [Easydict/Swift/Feature/Configuration/MyConfiguration.swift:49](). It is marked with `@objcMembers` to allow seamless access from the legacy Objective-C parts of the codebase, such as `EZBaseQueryViewController` [Easydict/objc/ViewController/Window/BaseQueryWindow/EZBaseQueryViewController.m:89]().

Key roles of `MyConfiguration`:
- **Property Wrapping**: Uses `@DefaultsWrapper` and `@ShortcutWrapper` to map Swift properties to `Defaults.Keys` [Easydict/Swift/Feature/Configuration/MyConfiguration.swift:51-127]().
- **Reactive Updates**: Initializes Combine observers in `observeKeys()` to react to setting changes [Easydict/Swift/Feature/Configuration/MyConfiguration.swift:171-180]().
- **Derived Logic**: Provides computed properties like `fontSizeRatio` which maps an index to a specific scale factor [Easydict/Swift/Feature/Configuration/MyConfiguration.swift:135-138]().

### Defaults.Keys Extension

All persistent keys are defined in an extension to `Defaults.Keys`. This provides a type-safe way to access `UserDefaults` [Easydict/Swift/Feature/Configuration/Defaults.Keys+Extension.swift:14-20]().

| Key | Type | Default Value | Description |
| :--- | :--- | :--- | :--- |
| `queryFromLanguage` | `Language` | `.auto` | The source language for translation. |
| `autoShowQueryIcon` | `Bool` | `true` | Whether to show the pop-up button on text selection. |
| `mouseSelectTranslateWindowType` | `EZWindowType` | `.fixed` | Window type used for mouse selection triggers. |
| `defaultTTSServiceType` | `TTSServiceType` | `.youdao` | The primary service used for text-to-speech. |

Sources: [Easydict/Swift/Feature/Configuration/Defaults.Keys+Extension.swift:20-102]()

## Settings UI and Data Flow

The settings UI is built with SwiftUI and uses the `@Default` property wrapper to create two-way bindings directly to the underlying storage.

### UI to Code Entity Mapping

```mermaid
graph LR
    subgraph "SwiftUI View Space"
        GeneralTab["GeneralTab View"]
        AdvancedTab["AdvancedTab View"]
        Toggle1["Toggle (Clear Input)"]
        Picker1["Picker (Pronunciation)"]
    end

    subgraph "Code Entity Space"
        Defaults_clearInput["Defaults.Keys.clearQueryWhenInputTranslate"]
        Defaults_pronunciation["Defaults.Keys.pronunciation"]
        MyConfig_clearInput["MyConfiguration.clearInput"]
    end

    Toggle1 --> Defaults_clearInput
    Picker1 --> Defaults_pronunciation
    Defaults_clearInput -.-> MyConfig_clearInput
    GeneralTab --- AdvancedTab
```

Sources: [Easydict/Swift/View/SettingView/Tabs/TabView/GeneralTab.swift:61-86](), [Easydict/Swift/Feature/Configuration/Defaults.Keys+Extension.swift:46-114]()

### Reactive Updates via Combine

`MyConfiguration` observes changes to keys and performs side effects. For example, when the appearance setting changes, it triggers a manager update:

```swift
Defaults.publisher(.appearanceType, options: [])
    .removeDuplicates()
    .sink { [weak self] change in
        let newValue = change.newValue
        self?.didSetAppearance(newValue)
    }
    .store(in: &cancellables)
```
Sources: [Easydict/Swift/Feature/Configuration/MyConfiguration.swift:171-200]() (Note: logic inferred from typical Combine usage in this file).

## Specialized Configurations

### Service and TTS Configuration

Translation and TTS services are configured dynamically. `EZAudioPlayer` reads the `defaultTTSServiceType` from `MyConfiguration` every time a playback is requested to ensure it uses the latest user preference [Easydict/objc/Service/AudioPlayer/EZAudioPlayer.m:123-135]().

### Advanced Text Processing

The system includes fine-grained controls for how text is handled before translation, managed in `AdvancedTab`:
- **Code Comment Removal**: `automaticallyRemoveCodeCommentSymbols` [Easydict/Swift/View/SettingView/Tabs/TabView/AdvancedTab.swift:18]().
- **Word Segmentation**: `automaticWordSegmentation` [Easydict/Swift/View/SettingView/Tabs/TabView/AdvancedTab.swift:19]().
- **Newline Handling**: `replaceNewlineWithSpace` [Easydict/Swift/View/SettingView/Tabs/TabView/AdvancedTab.swift:17]().

Sources: [Easydict/Swift/View/SettingView/Tabs/TabView/AdvancedTab.swift:16-20](), [Easydict/Swift/Feature/Configuration/Defaults.Keys+Extension.swift:136-145]()

## Localization and Environment

Configuration also encompasses the application's localization state. `LanguageState` manages the `languagePreferenceLocalKey` using `@AppStorage`, which syncs the UI language across the app [Easydict/Swift/Feature/Localization/LanguageState.swift:13-43]().

The application's capabilities are further defined by the `Info.plist`, which specifies URL schemes like `easydict://` for external triggers [Easydict/App/Info.plist:27-41]().

Sources: [Easydict/Swift/Feature/Localization/LanguageState.swift:17-51](), [Easydict/App/Info.plist:36-39]()

---

# Page: Translation System

# Translation System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Easydict/App/Localizable.xcstrings](Easydict/App/Localizable.xcstrings)
- [Easydict/Swift/Feature/Configuration/Defaults.Keys+Extension.swift](Easydict/Swift/Feature/Configuration/Defaults.Keys+Extension.swift)
- [Easydict/Swift/Feature/Configuration/MyConfiguration.swift](Easydict/Swift/Feature/Configuration/MyConfiguration.swift)
- [Easydict/Swift/Feature/DefaultAPIKeys/APIKey.swift](Easydict/Swift/Feature/DefaultAPIKeys/APIKey.swift)
- [Easydict/Swift/Feature/DefaultAPIKeys/EncryptedSecretKeys.plist](Easydict/Swift/Feature/DefaultAPIKeys/EncryptedSecretKeys.plist)
- [Easydict/Swift/Service/Baidu/BaiduService.swift](Easydict/Swift/Service/Baidu/BaiduService.swift)
- [Easydict/Swift/Service/Model/QueryService.swift](Easydict/Swift/Service/Model/QueryService.swift)
- [Easydict/Swift/Service/Model/QueryServiceFactory.swift](Easydict/Swift/Service/Model/QueryServiceFactory.swift)
- [Easydict/Swift/Service/Youdao/YoudaoService.swift](Easydict/Swift/Service/Youdao/YoudaoService.swift)
- [Easydict/Swift/Utility/Logging/AnalyticsService.swift](Easydict/Swift/Utility/Logging/AnalyticsService.swift)
- [Easydict/Swift/View/SettingView/Tabs/TabView/AdvancedTab.swift](Easydict/Swift/View/SettingView/Tabs/TabView/AdvancedTab.swift)
- [Easydict/Swift/View/SettingView/Tabs/TabView/GeneralTab.swift](Easydict/Swift/View/SettingView/Tabs/TabView/GeneralTab.swift)
- [Easydict/objc/Service/AudioPlayer/EZAudioPlayer.m](Easydict/objc/Service/AudioPlayer/EZAudioPlayer.m)
- [Easydict/objc/Service/Model/EZEnumTypes.h](Easydict/objc/Service/Model/EZEnumTypes.h)
- [Easydict/objc/Service/Model/EZEnumTypes.m](Easydict/objc/Service/Model/EZEnumTypes.m)
- [Easydict/objc/ViewController/Window/BaseQueryWindow/EZBaseQueryViewController.m](Easydict/objc/ViewController/Window/BaseQueryWindow/EZBaseQueryViewController.m)
- [Easydict/objc/ViewController/Window/WindowManager/EZWindowManager.m](Easydict/objc/ViewController/Window/WindowManager/EZWindowManager.m)

</details>



This document describes the translation infrastructure in Easydict, which is responsible for handling all text translation requests and coordinating between different service providers. The translation system supports multiple translation services, language detection, dictionary lookups, and text-to-speech functionality.

For information on OCR and screenshot translation specifically, see [OCR and Screenshot Translation](#3.4).

## Overview of the Translation System

The translation system in Easydict serves as the central hub that processes text input from users and routes it to various translation services. It manages the entire translation pipeline, from language detection to result formatting.

At its core, the system is built on a service-oriented architecture with a base `QueryService` class that all specific translation services inherit from. This design allows for consistent interfaces while supporting diverse translation providers with their own unique features and requirements.

```mermaid
graph TD
    subgraph "Translation System [QueryServiceFactory]"
        QS["QueryService (Base Class)"]
        Error["QueryError"]
        
        QS --> Dict["Dictionary Services"]
        QS --> Trans["Translation Services"]
        QS --> AI["AI Services (StreamService)"]
        
        Dict --> AppleDict["AppleDictionary"]
        Dict --> MDict["MDictService"]
        
        Trans --> Apple["AppleService"]
        Trans --> Bing["BingService"]
        Trans --> Baidu["BaiduService"]
        Trans --> Google["GoogleService"]
        Trans --> DeepL["DeepLService"]
        Trans --> Youdao["YoudaoService"]
        
        AI --> OpenAI["OpenAIService"]
        AI --> Gemini["GeminiService"]
        AI --> Claude["ClaudeService"]
        AI --> DeepSeek["DeepSeekService"]
        AI --> Ollama["OllamaService"]
        
        QS --- Error
    end
```

Sources:
- [Easydict/Swift/Service/Model/QueryService.swift:40-42]()
- [Easydict/Swift/Service/Model/QueryServiceFactory.swift:15-101]()
- [Easydict/objc/Service/Model/EZEnumTypes.h:31-60]()

## Core Components

### Base QueryService Class

The `QueryService` class serves as the foundation for all translation services in Easydict. It defines common interfaces and methods that all translation services must implement, including:

- Translation methods (async/stream)
- Language mapping and detection
- Text-to-audio conversion via `EZAudioPlayer`
- Result lifecycle management

```mermaid
classDiagram
    class QueryService {
        +queryModel: QueryModel
        +result: QueryResult
        +enabled: Bool
        +enabledQuery: Bool
        +audioPlayer: EZAudioPlayer
        +uuid: String
        
        +languages() Language[]
        +languageCode(Language) String?
        +startQuery(QueryModel) QueryResult
        +startQueryStream(QueryModel) AsyncThrowingStream
        +prehandleQueryText(text, from, to) Bool
        +resetServiceResult() QueryResult
    }
    
    class ServiceType {
        <<enumeration>>
        GOOGLE
        BAIDU
        YOUDAO
        APPLE
        DEEPL
        OPENAI
        CLAUDE
        etc...
    }
    
    class QueryModel {
        +queryText: String
        +queryFromLanguage: Language
        +queryTargetLanguage: Language
        +actionType: ActionType
    }
    
    class QueryResult {
        +translatedResults: [String]?
        +wordResult: TranslateWordResult?
        +queryModel: QueryModel
        +from: Language
        +to: Language
    }
    
    QueryService --> ServiceType
    QueryService --> QueryModel
    QueryService --> QueryResult
```

Sources:
- [Easydict/Swift/Service/Model/QueryService.swift:40-216]()
- [Easydict/objc/Service/Model/EZEnumTypes.h:31-60]()

### Service Instantiation

The `QueryServiceFactory` is responsible for mapping `ServiceType` identifiers to concrete service implementations. It handles the creation of service instances, including those with unique identifiers (UUIDs) for multiple instances of the same service type (e.g., custom OpenAI endpoints).

Sources:
- [Easydict/Swift/Service/Model/QueryServiceFactory.swift:15-101]()

## Translation Process Flow

The translation process is coordinated by the `EZBaseQueryViewController` and managed by the `QueryService` lifecycle.

```mermaid
sequenceDiagram
    participant User
    participant VC as EZBaseQueryViewController
    participant DM as EZDetectManager
    participant QS as QueryService
    participant API as External API
    
    User->>VC: Input text / Trigger query
    VC->>DM: detectText(text)
    DM-->>VC: Detected Language
    
    VC->>QS: startQuery(queryModel)
    QS->>QS: prehandleQueryText()
    
    alt Prehandling (Cached/Simple)
        QS-->>VC: Immediate QueryResult
    else Network Request
        QS->>API: Translation Request
        API-->>QS: API Response
        QS->>QS: Parse Response
        QS-->>VC: Final QueryResult
    end
    
    VC->>VC: reloadTableViewData()
    VC-->>User: Display results
```

Sources:
- [Easydict/objc/ViewController/Window/BaseQueryWindow/EZBaseQueryViewController.m:138-181]()
- [Easydict/Swift/Service/Model/QueryService.swift:216-235]()

## Language Detection and Optimization

Language detection is managed by `EZDetectManager`. It utilizes a multi-stage approach:
1. **System Detection**: Primary detection using Apple's local language detection.
2. **Optimization**: If the detected language is not in the user's preferred list, it can fallback to Google or Baidu detection based on `LanguageDetectOptimize` settings.

Sources:
- [Easydict/objc/ViewController/Window/BaseQueryWindow/EZBaseQueryViewController.m:142-142]()
- [Easydict/Swift/Feature/Configuration/MyConfiguration.swift:15-20]()
- [Easydict/Swift/Feature/Configuration/Defaults.Keys+Extension.swift:66-69]()

## Audio and Text-to-Speech (TTS)

The system provides word and sentence pronunciation via `EZAudioPlayer`. Users can configure a `defaultTTSServiceType` in the Advanced settings.

- **Prefer Youdao**: A specific optimization `preferYoudaoTTSForEnglishWord` allows using Youdao's high-quality recordings for English words even if another service is set as the default.
- **Service Integration**: Each `QueryService` provides an `audioPlayer` instance that handles service-specific TTS logic.

Sources:
- [Easydict/Swift/Service/Model/QueryService.swift:109-119]()
- [Easydict/Swift/View/SettingView/Tabs/TabView/AdvancedTab.swift:37-57]()
- [Easydict/Swift/Feature/Configuration/Defaults.Keys+Extension.swift:70-80]()

## API Key and Secret Management

Easydict supports several authentication modes for services via `ServiceAPIKeyRequirement`:
- `none`: Public services (e.g., Apple).
- `builtIn`: Services where Easydict provides an encrypted default key (e.g., NiuTrans, Caiyun).
- `userProvided`: Services requiring the user's own API key (e.g., OpenAI, DeepL).
- `agentCLI`: Services managed via external CLI tools (e.g., Claude Code).

Sources:
- [Easydict/Swift/Service/Model/QueryService.swift:14-36]()
- [Easydict/Swift/Feature/DefaultAPIKeys/EncryptedSecretKeys.plist:1-17]()

## Sub-System Details

For deeper technical implementation details, refer to the following child pages:

- [Translation Services](#3.1) — Details on traditional translation services (Google, Bing, DeepL, etc.) and their API implementations.
- [AI Service Integration](#3.2) — Implementation of LLM-based translation (OpenAI, Gemini, Claude) and streaming response handling.
- [Dictionary Lookups](#3.3) — Offline and system dictionary integration (Apple Dictionary, MDict/MDX).
- [OCR and Screenshot Translation](#3.4) — Text extraction from images and silent translation workflows.

---

# Page: Translation Services

# Translation Services

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Easydict/App/Assets.xcassets/service-icon/Doubao.imageset/Contents.json](Easydict/App/Assets.xcassets/service-icon/Doubao.imageset/Contents.json)
- [Easydict/App/Assets.xcassets/service-icon/Doubao.imageset/Doubao.png](Easydict/App/Assets.xcassets/service-icon/Doubao.imageset/Doubao.png)
- [Easydict/Swift/Service/Ali/AliResponse.swift](Easydict/Swift/Service/Ali/AliResponse.swift)
- [Easydict/Swift/Service/Ali/AliService.swift](Easydict/Swift/Service/Ali/AliService.swift)
- [Easydict/Swift/Service/Bing/BingRequest.swift](Easydict/Swift/Service/Bing/BingRequest.swift)
- [Easydict/Swift/Service/Bing/BingService+Translate.swift](Easydict/Swift/Service/Bing/BingService+Translate.swift)
- [Easydict/Swift/Service/Bing/BingService.swift](Easydict/Swift/Service/Bing/BingService.swift)
- [Easydict/Swift/Service/Caiyun/CaiyunResponse.swift](Easydict/Swift/Service/Caiyun/CaiyunResponse.swift)
- [Easydict/Swift/Service/Caiyun/CaiyunService.swift](Easydict/Swift/Service/Caiyun/CaiyunService.swift)
- [Easydict/Swift/Service/Caiyun/CaiyunTranslateType.swift](Easydict/Swift/Service/Caiyun/CaiyunTranslateType.swift)
- [Easydict/Swift/Service/DeepL/DeepLService+Translate.swift](Easydict/Swift/Service/DeepL/DeepLService+Translate.swift)
- [Easydict/Swift/Service/DeepL/DeepLService.swift](Easydict/Swift/Service/DeepL/DeepLService.swift)
- [Easydict/Swift/Service/Doubao/DoubaoResponse.swift](Easydict/Swift/Service/Doubao/DoubaoResponse.swift)
- [Easydict/Swift/Service/Doubao/DoubaoService.swift](Easydict/Swift/Service/Doubao/DoubaoService.swift)
- [Easydict/Swift/Service/Doubao/DoubaoTranslateType.swift](Easydict/Swift/Service/Doubao/DoubaoTranslateType.swift)
- [Easydict/Swift/Service/Google/GoogleService+Language.swift](Easydict/Swift/Service/Google/GoogleService+Language.swift)
- [Easydict/Swift/Service/Google/GoogleService+Translate.swift](Easydict/Swift/Service/Google/GoogleService+Translate.swift)
- [Easydict/Swift/Service/Google/GoogleService.swift](Easydict/Swift/Service/Google/GoogleService.swift)
- [Easydict/Swift/Service/NiuTrans/NiuTransService.swift](Easydict/Swift/Service/NiuTrans/NiuTransService.swift)
- [Easydict/Swift/Service/Tencent/TencentService.swift](Easydict/Swift/Service/Tencent/TencentService.swift)
- [Easydict/Swift/Service/Tencent/TencentSigning.swift](Easydict/Swift/Service/Tencent/TencentSigning.swift)
- [Easydict/Swift/Service/Volcano/VolcanoResponse.swift](Easydict/Swift/Service/Volcano/VolcanoResponse.swift)
- [Easydict/Swift/Service/Volcano/VolcanoService.swift](Easydict/Swift/Service/Volcano/VolcanoService.swift)
- [Easydict/Swift/Service/Volcano/VolcanoSigning.swift](Easydict/Swift/Service/Volcano/VolcanoSigning.swift)
- [Easydict/Swift/Service/Volcano/VolcanoTranslateType.swift](Easydict/Swift/Service/Volcano/VolcanoTranslateType.swift)
- [Easydict/Swift/Service/Youdao/YoudaoService+Translate.swift](Easydict/Swift/Service/Youdao/YoudaoService+Translate.swift)
- [Easydict/Swift/Utility/Extensions/Others/Language+Extension.swift](Easydict/Swift/Utility/Extensions/Others/Language+Extension.swift)
- [Easydict/objc/Service/Language/EZLanguageModel.h](Easydict/objc/Service/Language/EZLanguageModel.h)
- [Easydict/objc/Service/Language/EZLanguageModel.m](Easydict/objc/Service/Language/EZLanguageModel.m)
- [Easydict/objc/Service/WebViewTranslator/EZURLSchemeHandler.m](Easydict/objc/Service/WebViewTranslator/EZURLSchemeHandler.m)
- [EasydictTests/Service/BingServiceTests.swift](EasydictTests/Service/BingServiceTests.swift)

</details>



This page documents the translation service architecture in Easydict, which is the core component responsible for connecting to various external translation and dictionary APIs. The translation services system provides a consistent interface for querying different translation providers while handling the unique requirements of each service.

For information about AI service integrations specifically, see [AI Service Integration](#3.2). For OCR functionality, see [OCR and Screenshot Translation](#3.4). For dictionary lookups, see [Dictionary Lookups](#3.3).

## Service Architecture Overview

The translation service architecture in Easydict follows a hierarchical design with base classes that provide common functionality and specialized subclasses for specific translation providers.

### Class Hierarchy

```mermaid
classDiagram
    class "QueryService" {
        +translate(text, from, to)
        +detectText(text)
        +textToAudio(text, fromLanguage, accent)
        +serviceType()
        +name()
        +supportLanguagesDictionary()
        +apiKeyRequirement()
    }
    
    class "StreamService" {
        +contentStreamTranslate(text, from, to)
        +cancelStream()
        #processStreamBytes(bytes, continuation)
    }
    
    class "TencentService" {
        +translate(text, from, to)
    }
    
    class "GoogleService" {
        +translate(text, from, to)
        +detectText(text)
        -webAppTranslate()
        -gtxTranslate()
    }

    class "DoubaoService" {
        +contentStreamTranslate(text, from, to)
    }
    
    QueryService <|-- StreamService
    QueryService <|-- TencentService
    QueryService <|-- GoogleService
    StreamService <|-- DoubaoService
```

Sources: [Easydict/objc/Service/Model/EZQueryService.h:256-337](), [Easydict/Swift/Service/Doubao/DoubaoService.swift:19-20](), [Easydict/Swift/Service/Google/GoogleService.swift:16-17](), [Easydict/Swift/Service/Tencent/TencentService.swift:14-15]().

### Base Service Class

The `QueryService` base class defines the common interface. It provides metadata about the service and core query capabilities.

Key methods implemented by subclasses:

| Method | Purpose |
|--------|---------|
| `serviceType()` | Returns `ServiceType` enum identifier [Easydict/Swift/Service/Tencent/TencentService.swift:18-20]() |
| `name()` | Returns localized display name [Easydict/Swift/Service/Ali/AliService.swift:27-29]() |
| `supportLanguagesDictionary()` | Returns `MMOrderedDictionary` of supported language codes [Easydict/Swift/Service/Volcano/VolcanoService.swift:43-45]() |
| `translate(text, from, to)` | Performs the primary translation query [Easydict/Swift/Service/Ali/AliService.swift:51-75]() |
| `apiKeyRequirement()` | Defines if the service uses built-in or user keys [Easydict/Swift/Service/Caiyun/CaiyunService.swift:36-38]() |

## Implemented Traditional Services

Easydict supports a wide array of traditional translation providers. Each service handles its own API signing, request formatting, and response parsing.

### Service Comparison

| Service | Class Name | Auth Method | Implementation Detail |
|---------|------------|-------------|-----------------------|
| **Google** | `GoogleService` | None | Uses `google-translate-sign.js` via `JSContext` for web API [Easydict/Swift/Service/Google/GoogleService.swift:20-35]() |
| **Bing** | `BingService` | Cookie (Optional) | Supports `isDictQueryResult` for word-specific lookups [Easydict/Swift/Service/Bing/BingService.swift:35-79]() |
| **Tencent** | `TencentService` | SecretId/Key | Implements `tencentSignHeader` for API v3 signing [Easydict/Swift/Service/Tencent/TencentService.swift:90-97]() |
| **Ali** | `AliService` | AccessKeyId/Secret | Manual `HMAC-SHA1` signature construction [Easydict/Swift/Service/Ali/AliService.swift:93-103]() |
| **Volcano** | `VolcanoService` | AccessKey/Secret | Uses `volcanoSigning` for ByteDance's signature v4 [Easydict/Swift/Service/Volcano/VolcanoService.swift:90-99]() |
| **Caiyun** | `CaiyunService` | Token | Supports multiple segments via `source` array [Easydict/Swift/Service/Caiyun/CaiyunService.swift:65-71]() |
| **Doubao** | `DoubaoService` | API Key | Specifically designed for translation tasks with SSE streaming [Easydict/Swift/Service/Doubao/DoubaoService.swift:130-182]() |

Sources: [Easydict/Swift/Service/Google/GoogleService.swift:16-114](), [Easydict/Swift/Service/Bing/BingService.swift:14-174](), [Easydict/Swift/Service/Tencent/TencentService.swift:14-160](), [Easydict/Swift/Service/Ali/AliService.swift:15-212](), [Easydict/Swift/Service/Volcano/VolcanoService.swift:14-205](), [Easydict/Swift/Service/Caiyun/CaiyunService.swift:16-131](), [Easydict/Swift/Service/Doubao/DoubaoService.swift:13-196]().

## API Signing and Security

Many Chinese providers (Tencent, Ali, Volcano) require complex request signing.

### Example: Tencent API v3 Signing
The `TencentService` calls `tencentSignHeader` to generate the `Authorization` header. This involves hashing the request payload and headers using the user's `secretKey`.

```mermaid
flowchart TD
    A["Request Parameters"] --> B["JSON Body"]
    B --> C["Canonical Request"]
    C --> D["String to Sign"]
    E["Secret Key"] --> F["Derived Signature"]
    D & F --> G["Authorization Header"]
```
Sources: [Easydict/Swift/Service/Tencent/TencentService.swift:90-110]().

### Example: Google Web Signing
`GoogleService` uses a JavaScript-based signing mechanism to interact with the web translation API without an official API key. It evaluates `google-translate-sign.js` in a `JSContext` to generate the required `tk` parameter [Easydict/Swift/Service/Google/GoogleService.swift:20-35]().

## Language Mapping

Easydict uses an internal `Language` enum, which must be mapped to service-specific strings.

- **Google**: Maps `.simplifiedChinese` to `zh-CN` and `.traditionalChinese` to `zh-TW` [Easydict/Swift/Service/Google/GoogleService+Language.swift:29-33]().
- **Bing**: Maps `.simplifiedChinese` to `zh-Hans` and `.traditionalChinese` to `zh-Hant` [Easydict/Swift/Service/Bing/BingService.swift:87-88]().
- **Doubao**: Uses `zh` for simplified and `zh-Hant` for traditional [Easydict/Swift/Service/Doubao/DoubaoTranslateType.swift:20-21]().

Sources: [Easydict/Swift/Service/Google/GoogleService+Language.swift:29-85](), [Easydict/Swift/Service/Bing/BingService.swift:84-149](), [Easydict/Swift/Service/Doubao/DoubaoTranslateType.swift:18-48]().

## Web-Based Translation and Word Links

Services provide `wordLink(_:)` to allow users to open the translation in a browser.

- **Google**: Constructs a URL with `sl` (source language), `tl` (target language), and `op=translate` [Easydict/Swift/Service/Google/GoogleService.swift:102-114]().
- **Bing**: Differentiates between dictionary search (`/dict/search`) and general translation (`/translator`) based on the query type [Easydict/Swift/Service/Bing/BingService.swift:59-79]().
- **Volcano**: Uses `source_language` and `target_language` query parameters [Easydict/Swift/Service/Volcano/VolcanoService.swift:25-37]().

Sources: [Easydict/Swift/Service/Google/GoogleService.swift:102-114](), [Easydict/Swift/Service/Bing/BingService.swift:59-79](), [Easydict/Swift/Service/Volcano/VolcanoService.swift:25-37]().

## Implementation Details: Doubao Service

`DoubaoService` is a hybrid service. It inherits from `StreamService` but targets a specialized translation model (`doubao-seed-translation-250915`) rather than a general chat model [Easydict/Swift/Service/Doubao/DoubaoService.swift:19-57]().

Key characteristics:
1. **Model**: Uses a fixed translation model identifier [Easydict/Swift/Service/Doubao/DoubaoService.swift:24]().
2. **Request Structure**: Uses a `translation_options` dictionary within the payload instead of standard chat messages [Easydict/Swift/Service/Doubao/DoubaoService.swift:162-182]().
3. **SSE Processing**: Listens for the `response.output_text.delta` event type to stream results [Easydict/Swift/Service/Doubao/DoubaoService.swift:130]().

Sources: [Easydict/Swift/Service/Doubao/DoubaoService.swift:13-182]().

## UI Configuration

Services define their own settings UI by overriding `configurationListItems()`. This usually returns a `ServiceConfigurationSecretSectionView` containing `SecureInputCell` or `InputCell` components linked to `Defaults` keys.

```swift
public override func configurationListItems() -> Any? {
    ServiceConfigurationSecretSectionView(service: self, observeKeys: [.tencentSecretId, .tencentSecretKey]) {
        SecureInputCell(textFieldTitleKey: "...", key: .tencentSecretId)
        SecureInputCell(textFieldTitleKey: "...", key: .tencentSecretKey)
    }
}
```
Sources: [Easydict/Swift/Service/Tencent/TencentService.swift:47-58](), [Easydict/Swift/Service/Ali/AliService.swift:80-91](), [Easydict/Swift/Service/Volcano/VolcanoService.swift:164-178]().

---

# Page: AI Service Integration

# AI Service Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Easydict/App/Assets.xcassets/service-icon/Zhipu.imageset/Contents.json](Easydict/App/Assets.xcassets/service-icon/Zhipu.imageset/Contents.json)
- [Easydict/App/Assets.xcassets/service-icon/Zhipu.imageset/bigmodel.cn.png](Easydict/App/Assets.xcassets/service-icon/Zhipu.imageset/bigmodel.cn.png)
- [Easydict/Swift/Feature/Configuration/ServiceConfigurationKey.swift](Easydict/Swift/Feature/Configuration/ServiceConfigurationKey.swift)
- [Easydict/Swift/Feature/HTTPServer/QueryService+Extension/QueryService+Request.swift](Easydict/Swift/Feature/HTTPServer/QueryService+Extension/QueryService+Request.swift)
- [Easydict/Swift/Feature/HTTPServer/QueryService+Extension/StreamService+Request.swift](Easydict/Swift/Feature/HTTPServer/QueryService+Extension/StreamService+Request.swift)
- [Easydict/Swift/Service/AITool/PolishingService.swift](Easydict/Swift/Service/AITool/PolishingService.swift)
- [Easydict/Swift/Service/AITool/SummaryService.swift](Easydict/Swift/Service/AITool/SummaryService.swift)
- [Easydict/Swift/Service/BuiltInAI/BuiltInAIService.swift](Easydict/Swift/Service/BuiltInAI/BuiltInAIService.swift)
- [Easydict/Swift/Service/Claude/ClaudeService.swift](Easydict/Swift/Service/Claude/ClaudeService.swift)
- [Easydict/Swift/Service/ClaudeCode/ClaudeCodeDebugWindow.swift](Easydict/Swift/Service/ClaudeCode/ClaudeCodeDebugWindow.swift)
- [Easydict/Swift/Service/ClaudeCode/ClaudeCodeError.swift](Easydict/Swift/Service/ClaudeCode/ClaudeCodeError.swift)
- [Easydict/Swift/Service/ClaudeCode/ClaudeCodeEventParser.swift](Easydict/Swift/Service/ClaudeCode/ClaudeCodeEventParser.swift)
- [Easydict/Swift/Service/ClaudeCode/ClaudeCodeLogger.swift](Easydict/Swift/Service/ClaudeCode/ClaudeCodeLogger.swift)
- [Easydict/Swift/Service/ClaudeCode/ClaudeCodeRunner.swift](Easydict/Swift/Service/ClaudeCode/ClaudeCodeRunner.swift)
- [Easydict/Swift/Service/ClaudeCode/ClaudeCodeService.swift](Easydict/Swift/Service/ClaudeCode/ClaudeCodeService.swift)
- [Easydict/Swift/Service/CodexCLI/CodexCLIEventParser.swift](Easydict/Swift/Service/CodexCLI/CodexCLIEventParser.swift)
- [Easydict/Swift/Service/CodexCLI/CodexCLIRunner.swift](Easydict/Swift/Service/CodexCLI/CodexCLIRunner.swift)
- [Easydict/Swift/Service/CodexCLI/CodexCLIService.swift](Easydict/Swift/Service/CodexCLI/CodexCLIService.swift)
- [Easydict/Swift/Service/CodexCLI/CodexReasoningEffort.swift](Easydict/Swift/Service/CodexCLI/CodexReasoningEffort.swift)
- [Easydict/Swift/Service/CodexCLI/codex-cli-architecture.svg](Easydict/Swift/Service/CodexCLI/codex-cli-architecture.svg)
- [Easydict/Swift/Service/CodexCLI/codex-cli-overview.html](Easydict/Swift/Service/CodexCLI/codex-cli-overview.html)
- [Easydict/Swift/Service/CustomOpenAI/CustomOpenAIService.swift](Easydict/Swift/Service/CustomOpenAI/CustomOpenAIService.swift)
- [Easydict/Swift/Service/DeepSeek/DeepSeekService.swift](Easydict/Swift/Service/DeepSeek/DeepSeekService.swift)
- [Easydict/Swift/Service/Gemini/GeminiService.swift](Easydict/Swift/Service/Gemini/GeminiService.swift)
- [Easydict/Swift/Service/GitHub Models/GitHubService.swift](Easydict/Swift/Service/GitHub Models/GitHubService.swift)
- [Easydict/Swift/Service/Groq/GroqService.swift](Easydict/Swift/Service/Groq/GroqService.swift)
- [Easydict/Swift/Service/Ollama/OllamaService.swift](Easydict/Swift/Service/Ollama/OllamaService.swift)
- [Easydict/Swift/Service/OpenAI/BaseOpenAIService.swift](Easydict/Swift/Service/OpenAI/BaseOpenAIService.swift)
- [Easydict/Swift/Service/OpenAI/OpenAIService.swift](Easydict/Swift/Service/OpenAI/OpenAIService.swift)
- [Easydict/Swift/Service/OpenAI/StreamService+AsyncStream.swift](Easydict/Swift/Service/OpenAI/StreamService+AsyncStream.swift)
- [Easydict/Swift/Service/OpenAI/StreamService+UpdateResult.swift](Easydict/Swift/Service/OpenAI/StreamService+UpdateResult.swift)
- [Easydict/Swift/Service/OpenAI/StreamService.swift](Easydict/Swift/Service/OpenAI/StreamService.swift)
- [Easydict/Swift/Service/Zhipu/ZhipuService.swift](Easydict/Swift/Service/Zhipu/ZhipuService.swift)
- [Easydict/Swift/View/SettingView/Tabs/ServiceConfigurationView/ClaudeCodeServiceConfigurationView.swift](Easydict/Swift/View/SettingView/Tabs/ServiceConfigurationView/ClaudeCodeServiceConfigurationView.swift)
- [Easydict/Swift/View/SettingView/Tabs/ServiceConfigurationView/CodexCLIServiceConfigurationView.swift](Easydict/Swift/View/SettingView/Tabs/ServiceConfigurationView/CodexCLIServiceConfigurationView.swift)
- [Easydict/Swift/View/SettingView/Tabs/ServiceConfigurationView/StreamConfigurationView.swift](Easydict/Swift/View/SettingView/Tabs/ServiceConfigurationView/StreamConfigurationView.swift)
- [EasydictTests/Service/ClaudeCode/ClaudeCodeCLIRunnerTests.swift](EasydictTests/Service/ClaudeCode/ClaudeCodeCLIRunnerTests.swift)
- [EasydictTests/Service/ClaudeCode/README.md](EasydictTests/Service/ClaudeCode/README.md)
- [EasydictTests/Service/CodexCLI/CodexCLIRunnerTests.swift](EasydictTests/Service/CodexCLI/CodexCLIRunnerTests.swift)
- [EasydictTests/Service/CodexCLI/CodexCLIServiceTests.swift](EasydictTests/Service/CodexCLI/CodexCLIServiceTests.swift)
- [EasydictTests/Service/CodexCLI/codex-cli-architecture.svg](EasydictTests/Service/CodexCLI/codex-cli-architecture.svg)
- [EasydictTests/Service/CodexCLI/codex-cli-overview.md](EasydictTests/Service/CodexCLI/codex-cli-overview.md)

</details>



This document explains how Easydict integrates with various AI-powered translation services, including OpenAI (ChatGPT), Google Gemini, Claude, and local language models via Ollama. It also covers advanced agent-based integrations using CLI tools like Claude Code and Codex CLI. These AI services complement traditional translation APIs by providing context-aware translations, grammatical analysis, and technical summarization.

## AI Service Architecture

Easydict implements AI service integration through a hierarchical class structure that enables code reuse while supporting different AI providers and their unique requirements.

### Service Hierarchy

```mermaid
classDiagram
    class QueryService {
        +translate(text, from, to) QueryResult
        +serviceType() ServiceType
        +name() String
    }
    
    class StreamService {
        +isStream() bool
        +translateStream(text, from, to) AsyncThrowingStream
        +contentStreamTranslate(text, from, to) AsyncThrowingStream
        +chatMessageDicts(ChatQueryParam) [ChatMessage]
        +queryType(text, from, to) EZQueryTextType
        +model String
        +endpoint String
    }
    
    class BaseOpenAIService {
        +contentStreamTranslate(text, from, to) AsyncThrowingStream
        +serviceChatMessageModels(ChatQueryParam) [Any]
        +cancelStream()
        +control StreamControl
    }
    
    class ClaudeCodeService {
        +tokenUsage CLITokenUsage
        +contentStreamTranslate(text, from, to) AsyncThrowingStream
    }

    class CodexCLIService {
        +contentStreamTranslate(text, from, to) AsyncThrowingStream
    }
    
    QueryService <|-- StreamService
    StreamService <|-- BaseOpenAIService
    StreamService <|-- GeminiService
    StreamService <|-- ClaudeService
    StreamService <|-- ClaudeCodeService
    StreamService <|-- CodexCLIService
    BaseOpenAIService <|-- OpenAIService
    BaseOpenAIService <|-- DeepSeekService
    BaseOpenAIService <|-- BuiltInAIService
    BaseOpenAIService <|-- OllamaService
```

- `StreamService`: The primary base class for all services capable of yielding incremental results. It manages the query lifecycle, including result accumulation and UI throttling. [Easydict/Swift/Service/OpenAI/StreamService.swift:20-20]()
- `BaseOpenAIService`: A specialized subclass that handles the OpenAI chat completion format and manages the `OpenAI` client library integration. [Easydict/Swift/Service/OpenAI/BaseOpenAIService.swift:18-18]()
- `ClaudeCodeService` / `CodexCLIService`: Services that delegate to local CLI tools rather than direct HTTP APIs. [Easydict/Swift/Service/ClaudeCode/ClaudeCodeService.swift:21-21](), [Easydict/Swift/Service/CodexCLI/CodexCLIService.swift:19-19]()

Sources:
- [Easydict/Swift/Service/OpenAI/StreamService.swift:16-54]()
- [Easydict/Swift/Service/OpenAI/BaseOpenAIService.swift:15-113]()
- [Easydict/Swift/Service/ClaudeCode/ClaudeCodeService.swift:14-21]()
- [Easydict/Swift/Service/CodexCLI/CodexCLIService.swift:13-19]()

## Translation Flow and Data Pipeline

The translation flow bridges the high-level user request to the specific provider implementations.

```mermaid
sequenceDiagram
    participant QM as "ActionManager / QueryService"
    participant SS as "StreamService"
    participant BOS as "BaseOpenAIService"
    participant CC as "ClaudeCodeRunner"
    participant CLI as "Local Subprocess (claude/codex)"
    
    QM->>SS: translateStream(text, from, to)
    SS->>SS: queryType(text, from, to)
    SS->>SS: chatMessageDicts(ChatQueryParam)
    
    alt Standard API (OpenAI/Gemini/DeepSeek)
        SS->>BOS: contentStreamTranslate(...)
        BOS->>BOS: chatStreamToContentStream(apiStream)
    else CLI-based (Claude Code/Codex)
        SS->>CC: run(prompt, systemPrompt)
        CC->>CLI: Spawn Process (e.g. claude -p --print)
        CLI-->>CC: Stream JSONL events
        CC-->>SS: Yield text deltas
    end
    
    loop Throttled Update
        SS->>SS: throttleUpdateResultText(interval: 0.3s)
        SS->>SS: filterThinkTagContent()
        SS-->>QM: Yield QueryResult (partial)
    end
```

### Key Logic
1. **Query Type Determination**: `StreamService` analyzes the input to decide if it's a `.dictionary`, `.sentence`, or `.translation` query. [Easydict/Swift/Service/OpenAI/StreamService.swift:303-328]()
2. **Throttling**: To avoid UI stuttering, `throttleUpdateResultText` uses an `AsyncThrowingStream` extension to batch updates every 0.3 seconds. [Easydict/Swift/Service/OpenAI/StreamService+UpdateResult.swift:30-49]()
3. **Think Tag Filtering**: If `hideThinkTagContent` is enabled, the service strips `` blocks from the stream before they reach the UI. [Easydict/Swift/Service/OpenAI/StreamService+UpdateResult.swift:119-121]()

Sources:
- [Easydict/Swift/Service/OpenAI/StreamService+UpdateResult.swift:12-158]()
- [Easydict/Swift/Service/OpenAI/StreamService.swift:117-186]()
- [Easydict/Swift/Service/ClaudeCode/ClaudeCodeRunner.swift:142-165]()

## Supported AI Providers

### Standard API Services

| Service | Class | Description |
| :--- | :--- | :--- |
| **OpenAI** | `OpenAIService` | Direct integration with OpenAI API. [Easydict/Swift/Service/OpenAI/OpenAIService.swift:15-15]() |
| **Gemini** | `GeminiService` | Google Generative AI integration using `GoogleGenerativeAI` SDK. [Easydict/Swift/Service/Gemini/GeminiService.swift:17-17]() |
| **Claude** | `ClaudeService` | Anthropic Messages API integration. [Easydict/Swift/Service/Claude/ClaudeService.swift:18-18]() |
| **DeepSeek** | `DeepSeekService` | Optimized for DeepSeek V3/V4 with reasoning effort controls. [Easydict/Swift/Service/DeepSeek/DeepSeekService.swift:20-20]() |
| **Built-in AI** | `BuiltInAIService` | Uses internal API keys for zero-config translation. [Easydict/Swift/Service/BuiltInAI/BuiltInAIService.swift:15-15]() |
| **Ollama** | `OllamaService` | Connects to local `localhost:11434` instances. [Easydict/Swift/Service/Ollama/OllamaService.swift:14-14]() |

### Agent CLI Integrations

Easydict supports "Agent CLI" services which invoke locally installed developer tools.

#### Claude Code (`ClaudeCodeService`)
Spawns a `claude -p --print` subprocess. It uses `--output-format stream-json` to receive token-by-token deltas from the CLI. [Easydict/Swift/Service/ClaudeCode/ClaudeCodeRunner.swift:142-160]()
- **Environment Injection**: Explicitly loads the user's `~/.claude/settings.json` `env` block to ensure proxies and auth are inherited without enabling CLI hooks. [Easydict/Swift/Service/ClaudeCode/ClaudeCodeRunner.swift:127-140]()
- **Token Tracking**: Captures `CLITokenUsage` from the final JSON events emitted by the CLI. [Easydict/Swift/Service/ClaudeCode/ClaudeCodeRunner.swift:27-29]()

#### Codex CLI (`CodexCLIService`)
Spawns `codex exec --json --ephemeral`. Unlike Claude Code, it typically yields the full message at once or in larger chunks. [Easydict/Swift/Service/CodexCLI/CodexCLIRunner.swift:13-19]()
- **Sandbox Security**: Forces `--sandbox read-only` and `--skip-git-repo-check` to ensure translation tasks don't modify the local filesystem. [Easydict/Swift/Service/CodexCLI/CodexCLIRunner.swift:94-96]()

Sources:
- [Easydict/Swift/Service/ClaudeCode/ClaudeCodeService.swift:69-155]()
- [Easydict/Swift/Service/CodexCLI/CodexCLIRunner.swift:85-116]()

## DeepSeek Reasoning Integration

The `DeepSeekService` implements specialized parameters for DeepSeek's reasoning models (V3/R1).

```swift
private func makeChatRequest(url: URL, messages: [ChatMessage]) throws -> URLRequest {
    let effort = reasoningEffort
    let requestBody = DeepSeekChatRequest(
        messages: messages.map(DeepSeekChatMessage.init),
        model: model,
        temperature: temperature,
        stream: true,
        thinking: .init(type: effort.thinkingType),
        reasoningEffort: effort.reasoningEffortValue
    )
    // ...
}
```
It maps the user's `reasoningEffort` setting (Off, Low, High, Max) to the `thinking.type` and `reasoning_effort` API parameters. [Easydict/Swift/Service/DeepSeek/DeepSeekService.swift:146-155]()

Sources:
- [Easydict/Swift/Service/DeepSeek/DeepSeekService.swift:72-78]()
- [Easydict/Swift/Service/DeepSeek/DeepSeekService.swift:146-163]()

## Validation and Fallback Logic

AI services implement a two-pass validation system in `BaseOpenAIService`.

1. **Streaming Check**: It first attempts a streaming request.
2. **Content-Type Mismatch Fallback**: If the endpoint returns a `contentTypeMismatch` (common with some OpenAI proxies that don't support SSE), it automatically retries with non-streaming transport. [Easydict/Swift/Service/OpenAI/BaseOpenAIService.swift:117-136]()
3. **Auto-Disable**: If the non-streaming retry succeeds, the service sets `enableStreaming = false` permanently for that service configuration to avoid future latency penalties. [Easydict/Swift/Service/OpenAI/BaseOpenAIService.swift:150-155]()

Sources:
- [Easydict/Swift/Service/OpenAI/BaseOpenAIService.swift:117-156]()

## AITool Services

Beyond standard translation, Easydict uses AI for specialized text processing via `SummaryService` and `PolishingService`.

- **SummaryService**: Uses a specialized system prompt to generate concise summaries of long text. [Easydict/Swift/Service/AITool/SummaryService.swift:13-13]()
- **PolishingService**: Focuses on refining the grammar and style of the input text rather than translating it. [Easydict/Swift/Service/AITool/PolishingService.swift:13-13]()

These services inherit from `StreamService` and leverage the same prompt-generation infrastructure.

Sources:
- [Easydict/Swift/Service/AITool/SummaryService.swift:11-20]()
- [Easydict/Swift/Service/AITool/PolishingService.swift:11-20]()

---

# Page: Dictionary Lookups

# Dictionary Lookups

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Easydict/Swift/Service/Apple/AppleDictionary/apple-dictionary-architecture.svg](Easydict/Swift/Service/Apple/AppleDictionary/apple-dictionary-architecture.svg)
- [Easydict/Swift/Service/Apple/AppleDictionary/apple-dictionary-overview.md](Easydict/Swift/Service/Apple/AppleDictionary/apple-dictionary-overview.md)
- [Easydict/Swift/Service/Dictionary/AppleDictionary/AppleDictionary.swift](Easydict/Swift/Service/Dictionary/AppleDictionary/AppleDictionary.swift)
- [Easydict/Swift/Service/Dictionary/DictionaryRendering/DictionaryHTMLRenderer.swift](Easydict/Swift/Service/Dictionary/DictionaryRendering/DictionaryHTMLRenderer.swift)
- [Easydict/Swift/Service/Dictionary/DictionaryRendering/dictionary-rendering-architecture.svg](Easydict/Swift/Service/Dictionary/DictionaryRendering/dictionary-rendering-architecture.svg)
- [Easydict/Swift/Service/Dictionary/DictionaryRendering/dictionary-result.html](Easydict/Swift/Service/Dictionary/DictionaryRendering/dictionary-result.html)
- [Easydict/Swift/Service/Dictionary/MDict/MDictDictionary.swift](Easydict/Swift/Service/Dictionary/MDict/MDictDictionary.swift)
- [Easydict/Swift/Service/Dictionary/MDict/MDictManager.swift](Easydict/Swift/Service/Dictionary/MDict/MDictManager.swift)
- [Easydict/Swift/Service/Dictionary/MDict/MDictReader/MDictBinary.swift](Easydict/Swift/Service/Dictionary/MDict/MDictReader/MDictBinary.swift)
- [Easydict/Swift/Service/Dictionary/MDict/MDictReader/MDictHeaderParser.swift](Easydict/Swift/Service/Dictionary/MDict/MDictReader/MDictHeaderParser.swift)
- [Easydict/Swift/Service/Dictionary/MDict/MDictReader/MDictKeyBlocks.swift](Easydict/Swift/Service/Dictionary/MDict/MDictReader/MDictKeyBlocks.swift)
- [Easydict/Swift/Service/Dictionary/MDict/MDictReader/MDictKeyIndex.swift](Easydict/Swift/Service/Dictionary/MDict/MDictReader/MDictKeyIndex.swift)
- [Easydict/Swift/Service/Dictionary/MDict/MDictReader/MDictMetadataCache.swift](Easydict/Swift/Service/Dictionary/MDict/MDictReader/MDictMetadataCache.swift)
- [Easydict/Swift/Service/Dictionary/MDict/MDictReader/MDictRIPEMD128.swift](Easydict/Swift/Service/Dictionary/MDict/MDictReader/MDictRIPEMD128.swift)
- [Easydict/Swift/Service/Dictionary/MDict/MDictReader/MDictReader.swift](Easydict/Swift/Service/Dictionary/MDict/MDictReader/MDictReader.swift)
- [Easydict/Swift/Service/Dictionary/MDict/MDictReader/MDictRecords.swift](Easydict/Swift/Service/Dictionary/MDict/MDictReader/MDictRecords.swift)
- [Easydict/Swift/Service/Dictionary/MDict/MDictReader/mdict-reader-architecture.svg](Easydict/Swift/Service/Dictionary/MDict/MDictReader/mdict-reader-architecture.svg)
- [Easydict/Swift/Service/Dictionary/MDict/MDictReader/mdict-reader-overview.md](Easydict/Swift/Service/Dictionary/MDict/MDictReader/mdict-reader-overview.md)
- [Easydict/Swift/Service/Dictionary/MDict/MDictSearchIndex.swift](Easydict/Swift/Service/Dictionary/MDict/MDictSearchIndex.swift)
- [Easydict/Swift/Service/Dictionary/MDict/MDictService.swift](Easydict/Swift/Service/Dictionary/MDict/MDictService.swift)
- [Easydict/Swift/Service/Dictionary/MDict/mdict-architecture.svg](Easydict/Swift/Service/Dictionary/MDict/mdict-architecture.svg)
- [Easydict/objc/ViewController/View/WordResultView/EZWebViewManager.h](Easydict/objc/ViewController/View/WordResultView/EZWebViewManager.h)
- [Easydict/objc/ViewController/View/WordResultView/EZWebViewManager.m](Easydict/objc/ViewController/View/WordResultView/EZWebViewManager.m)
- [Easydict/objc/ViewController/View/WordResultView/EZWordResultView.m](Easydict/objc/ViewController/View/WordResultView/EZWordResultView.m)
- [Easydict/objc/ViewController/View/WordResultView/word-result-view-architecture.svg](Easydict/objc/ViewController/View/WordResultView/word-result-view-architecture.svg)
- [Easydict/objc/ViewController/View/WordResultView/word-result-view-overview.md](Easydict/objc/ViewController/View/WordResultView/word-result-view-overview.md)
- [EasydictTests/Service/MDictReaderTests.swift](EasydictTests/Service/MDictReaderTests.swift)

</details>



Dictionary lookups in Easydict provide detailed definitions, usage examples, and etymological information for words and phrases. Unlike general translation services which primarily convert text between languages, dictionary lookups focus on providing comprehensive information about specific headwords. Easydict supports native macOS system dictionaries and cross-platform MDict (MDX/MDD) offline dictionaries.

## Dictionary Service Architecture

Easydict's dictionary lookup functionality is built on a modular service architecture. Dictionary services are implemented as subclasses of the base `QueryService` class.

### Core Dictionary Entities
The following diagram bridges the user-facing dictionary concepts to the internal code entities.

```mermaid
graph TD
    subgraph "Dictionary Service Layer"
        QS["QueryService (Base)"]
        AD["AppleDictionary (Swift)"]
        MD["MDictService (Swift)"]
        YD["YoudaoService (Swift)"]
    end

    subgraph "Data & Parsing Layer"
        TTT["TTTDictionary (macOS Framework)"]
        MDR["MDictReader (Binary Parser)"]
        MDD["MDictDictionary (HTML Rewriter)"]
        MDM["MDictManager (Lifecycle)"]
    end

    subgraph "Rendering Layer"
        DHR["DictionaryHTMLRenderer"]
        WVM["EZWebViewManager (ObjC)"]
        WRV["EZWordResultView (ObjC)"]
    end

    AD -- "calls" --> TTT
    MD -- "calls" --> MDM
    MDM -- "manages" --> MDD
    MDD -- "uses" --> MDR
    
    AD -- "returns" --> DHR
    MD -- "returns" --> DHR
    DHR -- "outputs HTML to" --> WRV
    WRV -- "uses" --> WVM
```
Sources: [Easydict/Swift/Service/Dictionary/MDict/MDictService.swift:18-20](), [Easydict/Swift/Service/Dictionary/MDict/MDictDictionary.swift:27-38](), [Easydict/objc/ViewController/View/WordResultView/EZWordResultView.m:91-118]()

## MDict Offline Dictionaries

Easydict supports the MDict format (`.mdx` for definitions and `.mdd` for resources). This implementation includes a custom binary parser, a metadata caching system, and an HTML rewriting engine to handle internal resource links.

### MDict Storage and Lifecycle
The `MDictManager` singleton manages the lifecycle of imported dictionaries. It persists records in `Defaults` and handles asynchronous loading to prevent UI blocking [Easydict/Swift/Service/Dictionary/MDict/MDictManager.swift:43-60]().

- **Importing**: Supports `.mdx` and `.mdd` files. It automatically discovers matching resource files (e.g., `dict.mdd` for `dict.mdx`) [Easydict/Swift/Service/Dictionary/MDict/MDictManager.swift:85-94]().
- **Persistence**: Records are stored in `Defaults.Keys.mdictDictionaries` as `MDictDictionaryRecord` structs [Easydict/Swift/Service/Dictionary/MDict/MDictManager.swift:29-34]().

### Binary Parsing (MDictReader)
The `MDictReader` handles the low-level binary format. It supports versions 1.x and 2.x, and decompression algorithms including LZO and zlib [Easydict/Swift/Service/Dictionary/MDict/MDictReader/MDictReader.swift:186-192]().

1.  **Metadata Caching**: To speed up initialization, `MDictMetadataCache` stores the header, key block ranges, and record block metadata in the Application Support directory [Easydict/Swift/Service/Dictionary/MDict/MDictReader/mdict-reader-overview.md:28-31]().
2.  **Key Lookup**: Uses binary search across `MDictKeyBlockRange` to find the candidate block, then performs a linear scan within the decompressed block for exact matches [Easydict/Swift/Service/Dictionary/MDict/MDictReader/MDictKeyIndex.swift:14-43]().
3.  **Record Retrieval**: Locates the `RecordBlockRange` containing the offset, decompresses the block (using an LRU cache), and decodes the data using the dictionary's specified encoding [Easydict/Swift/Service/Dictionary/MDict/MDictReader/MDictRecords.swift:19-20]().

### HTML Rewriting and Resource Resolution
Because MDict files often contain internal links (`sound://`, `@@@LINK=`), the `MDictDictionary` class rewrites the raw HTML before display.

- **Link Resolution**: Follows `@@@LINK=` pointers recursively (up to a depth of 8) to find the final definition [Easydict/Swift/Service/Dictionary/MDict/MDictDictionary.swift:19-27]().
- **Data URIs**: Converts local images and styles from MDD files into Base64 Data URIs to allow them to render within the application's WebView. It maintains a budget (`maxMDictResolvedDataURIBytesPerLookup`) to prevent excessive memory usage [Easydict/Swift/Service/Dictionary/MDict/MDictDictionary.swift:11-14]().

## Apple System Dictionary

Easydict integrates with the macOS system dictionaries using the `TTTDictionary` framework.

- **Implementation**: `AppleDictionary.swift` queries all active system dictionaries.
- **Data Flow**: It retrieves entries as HTML fragments, which are then processed and combined into a unified view.
- **URI Scheme**: Supports `x-dictionary:` links for navigating between related entries [Easydict/objc/ViewController/View/WordResultView/EZWordResultView.m:37-37]().

## Rendering Engine

Both Apple and MDict results are rendered using `DictionaryHTMLRenderer`.

### Layout and Styles
The renderer wraps dictionary sections in a standard layout defined in `dictionary-result.html`.

```mermaid
sequenceDiagram
    participant S as MDictService
    participant R as DictionaryHTMLRenderer
    participant W as EZWordResultView
    participant V as WKWebView

    S->>R: render(word, sections)
    R->>R: Inject CSS (entryStyle)
    R->>R: Wrap sections in iframes
    R-->>S: Return full HTML string
    S->>W: refreshWithResult(result)
    W->>V: loadHTMLString(result.htmlString)
    V->>W: JS Callback (noteToUpdateScrollHeight)
    W->>W: updateWebViewHeight()
```
Sources: [Easydict/Swift/Service/Dictionary/MDict/MDictService.swift:79-85](), [Easydict/objc/ViewController/View/WordResultView/EZWordResultView.m:110-120](), [Easydict/objc/ViewController/View/WordResultView/EZWebViewManager.m:55-70]()

### Dynamic Height Adjustment
Since dictionary content length varies significantly, `EZWebViewManager` uses a JavaScript bridge to calculate the actual content height and resize the `WKWebView` container dynamically. It listens for the `noteToUpdateScrollHeight` message from the internal `objcHandler` [Easydict/objc/ViewController/View/WordResultView/EZWebViewManager.m:46-71]().

## Configuration
Users can manage their dictionary preferences in the "Service" tab of Settings.

- **MDict Management**: `MDictConfigurationView` allows users to import files, toggle specific dictionaries, and reorder them to change lookup priority [Easydict/Swift/Service/Dictionary/MDict/MDictManager.swift:113-125]().
- **Intelligent Query**: Services can be configured to only trigger for specific text types (e.g., single words vs. sentences) via `supportedQueryType` [Easydict/Swift/Service/Dictionary/MDict/MDictService.swift:37-39]().

Sources: [Easydict/Swift/Service/Dictionary/MDict/MDictService.swift](), [Easydict/Swift/Service/Dictionary/MDict/MDictDictionary.swift](), [Easydict/Swift/Service/Dictionary/MDict/MDictReader/MDictReader.swift](), [Easydict/objc/ViewController/View/WordResultView/EZWordResultView.m](), [Easydict/objc/ViewController/View/WordResultView/EZWebViewManager.m]()

---

# Page: OCR and Screenshot Translation

# OCR and Screenshot Translation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Easydict/Swift/Feature/Screenshot/Screencapture/Screencapture.swift](Easydict/Swift/Feature/Screenshot/Screencapture/Screencapture.swift)
- [Easydict/Swift/Feature/Screenshot/Screenshot/NSScreen+Extention.swift](Easydict/Swift/Feature/Screenshot/Screenshot/NSScreen+Extention.swift)
- [Easydict/Swift/Feature/Screenshot/Screenshot/Screenshot+EventMonitor.swift](Easydict/Swift/Feature/Screenshot/Screenshot/Screenshot+EventMonitor.swift)
- [Easydict/Swift/Feature/Screenshot/Screenshot/Screenshot+UserDefaults.swift](Easydict/Swift/Feature/Screenshot/Screenshot/Screenshot+UserDefaults.swift)
- [Easydict/Swift/Feature/Screenshot/Screenshot/Screenshot.swift](Easydict/Swift/Feature/Screenshot/Screenshot/Screenshot.swift)
- [Easydict/Swift/Feature/Screenshot/Screenshot/ScreenshotOverlayView.swift](Easydict/Swift/Feature/Screenshot/Screenshot/ScreenshotOverlayView.swift)
- [Easydict/Swift/Feature/Screenshot/Screenshot/ScreenshotState.swift](Easydict/Swift/Feature/Screenshot/Screenshot/ScreenshotState.swift)
- [Easydict/Swift/Service/Apple/AppleOCREngine/AppleOCREngine.swift](Easydict/Swift/Service/Apple/AppleOCREngine/AppleOCREngine.swift)
- [Easydict/Swift/Service/Baidu/BaiduService+OCR.swift](Easydict/Swift/Service/Baidu/BaiduService+OCR.swift)
- [Easydict/Swift/Service/Youdao/YoudaoService+OCR.swift](Easydict/Swift/Service/Youdao/YoudaoService+OCR.swift)
- [Easydict/Swift/Utility/Extensions/Image/NSImage+Color.swift](Easydict/Swift/Utility/Extensions/Image/NSImage+Color.swift)
- [Easydict/Swift/Utility/Extensions/Image/NSImage+Export.swift](Easydict/Swift/Utility/Extensions/Image/NSImage+Export.swift)
- [Easydict/Swift/Utility/Extensions/Image/NSImage+Extension.swift](Easydict/Swift/Utility/Extensions/Image/NSImage+Extension.swift)
- [Easydict/Swift/Utility/Extensions/Image/NSImage+ImageFormat.swift](Easydict/Swift/Utility/Extensions/Image/NSImage+ImageFormat.swift)
- [Easydict/Swift/Utility/Extensions/Image/NSImage+RoundedCorner.swift](Easydict/Swift/Utility/Extensions/Image/NSImage+RoundedCorner.swift)
- [EasydictTests/Feature/OCR/OCRImageTests.swift](EasydictTests/Feature/OCR/OCRImageTests.swift)
- [EasydictTests/Support/Extensions/NSImage+Test.swift](EasydictTests/Support/Extensions/NSImage+Test.swift)

</details>



This document details the OCR (Optical Character Recognition) and Screenshot Translation features in Easydict. It covers the technical implementation of the screenshot subsystem, the integration of Apple's Vision framework via `AppleOCREngine`, and the supporting infrastructure for text normalization and third-party OCR integrations.

## Overview

Easydict provides a comprehensive OCR pipeline that bridges screen capture with translation services. The system supports manual area selection, reuse of previous capture areas, and silent OCR modes.

```mermaid
flowchart TD
    subgraph "Capture Layer"
        A["Screenshot.startCapture()"] --> B["ScreenshotOverlayWindow"]
        B --> C["ScreenshotOverlayView (SwiftUI)"]
        C --> D["User Drag Selection"]
    end

    subgraph "Processing Layer"
        D --> E["NSScreen.takeScreenshot(rect:)"]
        E --> F["AppleOCREngine.recognizeText(image:)"]
        F --> G["VNRecognizeTextRequest (Vision)"]
    end

    subgraph "Normalization Layer"
        G --> H["OCRTextProcessor"]
        H --> I["DetectManager (Language)"]
        I --> J["EZOCRResult"]
    end

    subgraph "Output Layer"
        J --> K["OCRWindowManager (Display UI)"]
        J --> L["Clipboard (Silent Mode)"]
        J --> M["Translation Pipeline"]
    end
```

Sources: [Easydict/Swift/Feature/Screenshot/Screenshot/Screenshot.swift:25-52](), [Easydict/Swift/Service/Apple/AppleOCREngine/AppleOCREngine.swift:44-133]()

## Screenshot Capture Subsystem

The screenshot system is built using a combination of AppKit for window management and SwiftUI for the interaction layer.

### Overlay Architecture
When a capture is initiated, `Screenshot` creates a `ScreenshotOverlayWindow` for every connected `NSScreen`. These windows are set to `.screenSaver` level to appear above all other UI elements.

- **`Screenshot`**: Singleton manager that coordinates the capture lifecycle. [Easydict/Swift/Feature/Screenshot/Screenshot/Screenshot.swift:16-20]()
- **`ScreenshotState`**: An `ObservableObject` managing the UI state (selected rect, tooltips, dark overlay visibility) for a specific screen. [Easydict/Swift/Feature/Screenshot/Screenshot/ScreenshotState.swift:13-54]()
- **`ScreenshotOverlayView`**: SwiftUI view that renders the selection rectangle and handles the `DragGesture`. [Easydict/Swift/Feature/Screenshot/Screenshot/ScreenshotOverlayView.swift:13-33]()

### Capture Logic and Coordinate Handling
Screenshots are captured using `CGDisplayCreateImage` for high performance and Retina support.

| Function | Responsibility | Source |
| :--- | :--- | :--- |
| `NSScreen.takeScreenshot(rect:)` | Captures a specific `CGRect` from a display ID, applying `backingScaleFactor`. | [Easydict/Swift/Feature/Screenshot/Screenshot/NSScreen+Extention.swift:15-49]() |
| `NSScreen.adjustedScreenshotRect(_:)` | Adjusts a saved rect from a previous session to fit the current screen bounds/arrangement. | [Easydict/Swift/Feature/Screenshot/Screenshot/NSScreen+Extention.swift:62-133]() |
| `Screencapture.takeScreenshot()` | Fallback utility using the system `/usr/sbin/screencapture` CLI. | [Easydict/Swift/Feature/Screenshot/Screencapture/Screencapture.swift:40-82]() |

### Preview and Quick Capture (D Key)
The system monitors for the `kVK_ANSI_D` keycode during capture. If pressed, `captureLastScreenshotRect()` is triggered, which:
1. Retrieves the `lastScreenshotRect` from `UserDefaults`. [Easydict/Swift/Feature/Screenshot/Screenshot/Screenshot+UserDefaults.swift:47-60]()
2. Schedules a `DispatchWorkItem` to execute the capture after a 1-second visual preview delay. [Easydict/Swift/Feature/Screenshot/Screenshot/Screenshot+EventMonitor.swift:88-108]()

Sources: [Easydict/Swift/Feature/Screenshot/Screenshot/Screenshot.swift:183-206](), [Easydict/Swift/Feature/Screenshot/Screenshot/Screenshot+EventMonitor.swift:16-43]()

## OCR Engines

### AppleOCREngine (Vision Framework)
The primary engine is `AppleOCREngine`, which wraps Apple's `VNRecognizeTextRequest`.

**Recognition Pipeline:**
1. **Conversion**: `NSImage` is converted to `CGImage` via `toCGImage()`. [Easydict/Swift/Service/Apple/AppleOCREngine/AppleOCREngine.swift:59-63]()
2. **First Pass**: Executes recognition. If language is `.auto`, it uses the results to detect the document language. [Easydict/Swift/Service/Apple/AppleOCREngine/AppleOCREngine.swift:30-32]()
3. **Smart Merging**: Decides whether to merge text blocks based on text length and language confidence. [Easydict/Swift/Service/Apple/AppleOCREngine/AppleOCREngine.swift:89-95]()
4. **Second Pass (Optional)**: If `requiresAccurateRecognition` is true and confidence is low, it runs multi-language candidate selection. [Easydict/Swift/Service/Apple/AppleOCREngine/AppleOCREngine.swift:120-132]()

### Third-Party Integrations
Easydict supports external OCR APIs for improved accuracy in specific locales:
- **Youdao OCR**: Integrated via `YoudaoService+OCR.swift`.
- **Baidu OCR**: Integrated via `BaiduService+OCR.swift`.

Sources: [Easydict/Swift/Service/Apple/AppleOCREngine/AppleOCREngine.swift:25-133](), [Easydict/Swift/Utility/Extensions/Image/NSImage+Extension.swift:17-38]()

## Data Flow: Image to Text

The following diagram maps the transformation from raw image data to structured `EZOCRResult` objects.

```mermaid
flowchart LR
    subgraph "Image Input"
        IMG["NSImage"] -- "toCGImage()" --> CGI["CGImage"]
    end

    subgraph "Vision Logic"
        CGI -- "VNRecognizeTextRequest" --> OBS["[VNRecognizedTextObservation]"]
    end

    subgraph "Normalization"
        OBS -- "simpleMergedText" --> RAW["Raw String"]
        RAW -- "LanguageDetector" --> DET["Detected Language"]
        OBS -- "OCRTextProcessor" --> BANDS["Text Bands/Layout"]
    end

    subgraph "Final Object"
        DET & BANDS --> RES["EZOCRResult"]
    end
```

Sources: [Easydict/Swift/Service/Apple/AppleOCREngine/AppleOCREngine.swift:68-103](), [Easydict/Swift/Utility/Extensions/Image/NSImage+Extension.swift:12-38]()

## Image Utilities

The OCR system relies on specialized `NSImage` extensions for preprocessing and debugging.

| Extension File | Key Entities / Functions | Purpose |
| :--- | :--- | :--- |
| `NSImage+Export.swift` | `mm_writeToFileAsPNG(_:)` | Persists captured screenshots for OCR processing or debugging. [Easydict/Swift/Utility/Extensions/Image/NSImage+Export.swift:51-54]() |
| `NSImage+Extension.swift` | `cropping(to:padding:)` | Crops a `NSImage` using Vision coordinates (0 to 1 range) into pixel-perfect sub-images. [Easydict/Swift/Utility/Extensions/Image/NSImage+Extension.swift:47-113]() |
| `NSImage+Color.swift` | `colorAt(x:y:)` | Extracts RGBA8 pixel data to determine background/text contrast or UI colors. [Easydict/Swift/Utility/Extensions/Image/NSImage+Color.swift:41-92]() |

Sources: [Easydict/Swift/Utility/Extensions/Image/NSImage+Export.swift:38-54](), [Easydict/Swift/Utility/Extensions/Image/NSImage+Extension.swift:12-113](), [Easydict/Swift/Utility/Extensions/Image/NSImage+Color.swift:12-92]()

## Testing and Performance

OCR functionality is validated through integration tests in `OCRImageTests.swift`.

- **Test Samples**: Uses a suite of images (English, Chinese, Japanese) to verify recognition accuracy. [EasydictTests/Feature/OCR/OCRImageTests.swift:22-27]()
- **Performance Benchmarking**: The `measureOCRPerformance` function tracks execution time for different languages and image complexities, ensuring average recognition time stays within expected thresholds (e.g., < 2.0s for standard papers). [EasydictTests/Feature/OCR/OCRImageTests.swift:151-209]()

Sources: [EasydictTests/Feature/OCR/OCRImageTests.swift:28-138]()

---

# Page: User Interface

# User Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Easydict/App/EasydictApp.swift](Easydict/App/EasydictApp.swift)
- [Easydict/Swift/Feature/Markdown/MarkdownLabel.swift](Easydict/Swift/Feature/Markdown/MarkdownLabel.swift)
- [Easydict/Swift/Feature/Markdown/MarkdownRenderer.swift](Easydict/Swift/Feature/Markdown/MarkdownRenderer.swift)
- [Easydict/Swift/Feature/Markdown/MarkdownToggleButton.swift](Easydict/Swift/Feature/Markdown/MarkdownToggleButton.swift)
- [Easydict/Swift/Feature/Markdown/markdown-architecture.svg](Easydict/Swift/Feature/Markdown/markdown-architecture.svg)
- [Easydict/Swift/Feature/Markdown/markdown-overview.html](Easydict/Swift/Feature/Markdown/markdown-overview.html)
- [Easydict/Swift/Service/Model/QueryResult.swift](Easydict/Swift/Service/Model/QueryResult.swift)
- [Easydict/Swift/Utility/Appearance/NSObject+DarkMode.swift](Easydict/Swift/Utility/Appearance/NSObject+DarkMode.swift)
- [Easydict/Swift/View/MenuView/MainMenuCommand.swift](Easydict/Swift/View/MenuView/MainMenuCommand.swift)
- [Easydict/Swift/View/MenuView/MainMenuShortcutCommand.swift](Easydict/Swift/View/MenuView/MainMenuShortcutCommand.swift)
- [Easydict/Swift/View/SettingView/SettingView.swift](Easydict/Swift/View/SettingView/SettingView.swift)
- [Easydict/Swift/View/SettingView/Tabs/TabView/AboutTab.swift](Easydict/Swift/View/SettingView/Tabs/TabView/AboutTab.swift)
- [Easydict/Swift/View/Window/HostWindowManager.swift](Easydict/Swift/View/Window/HostWindowManager.swift)
- [Easydict/objc/Utility/EZCategory/NSObject+DarkMode/NSObject+EZDarkMode.h](Easydict/objc/Utility/EZCategory/NSObject+DarkMode/NSObject+EZDarkMode.h)
- [Easydict/objc/Utility/EZCategory/NSObject+DarkMode/NSObject+EZDarkMode.m](Easydict/objc/Utility/EZCategory/NSObject+DarkMode/NSObject+EZDarkMode.m)
- [Easydict/objc/ViewController/View/CustomButton/EZAudioButton/EZAudioButton.m](Easydict/objc/ViewController/View/CustomButton/EZAudioButton/EZAudioButton.m)
- [Easydict/objc/ViewController/View/CustomButton/EZCopyButton/EZCopyButton.m](Easydict/objc/ViewController/View/CustomButton/EZCopyButton/EZCopyButton.m)
- [Easydict/objc/ViewController/View/CustomButton/EZHoverButton/EZHoverButton.m](Easydict/objc/ViewController/View/CustomButton/EZHoverButton/EZHoverButton.m)
- [Easydict/objc/ViewController/View/EZLabel/EZLabel.h](Easydict/objc/ViewController/View/EZLabel/EZLabel.h)
- [Easydict/objc/ViewController/View/EZLabel/EZLabel.m](Easydict/objc/ViewController/View/EZLabel/EZLabel.m)
- [Easydict/objc/ViewController/View/QueryView/EZQueryView.m](Easydict/objc/ViewController/View/QueryView/EZQueryView.m)
- [Easydict/objc/ViewController/View/ResultView/EZResultView.m](Easydict/objc/ViewController/View/ResultView/EZResultView.m)
- [Easydict/objc/ViewController/View/TextView/EZTextView.m](Easydict/objc/ViewController/View/TextView/EZTextView.m)
- [Easydict/objc/ViewController/View/Titlebar/EZTitlebar.m](Easydict/objc/ViewController/View/Titlebar/EZTitlebar.m)
- [EasydictTests/Feature/Markdown/MarkdownRendererTests.swift](EasydictTests/Feature/Markdown/MarkdownRendererTests.swift)

</details>



This document provides a detailed overview of Easydict's user interface architecture, components, and interaction patterns. It covers the window system, input/output views, and the SwiftUI settings system.

## UI Architecture Overview

Easydict's user interface is a hybrid system utilizing **AppKit (Objective-C)** for the high-performance translation windows and **SwiftUI** for the modern settings and menu bar interfaces.

```mermaid
graph TD
    subgraph "Window Management System [EZWindowManager]"
        WM["EZWindowManager"]
        MW["EZMainQueryWindow"]
        FW["EZFixedQueryWindow"]
        MiW["EZMiniQueryWindow"]
        PB["EZPopButton"]
    end

    subgraph "Content Controllers"
        QVC["EZQueryViewController"]
        CV["Content Views"]
    end

    subgraph "Input Components"
        QV["EZQueryView"]
        QTV["EZTextView"]
        LB["EZDetectLanguageButton"]
    end

    subgraph "Output Components"
        RV["EZResultView"]
        WRV["EZWordResultView"]
        ML["MarkdownLabel"]
    end

    WM --> MW
    WM --> FW
    WM --> MiW
    WM --> PB
    
    MW --> QVC
    FW --> QVC
    MiW --> QVC
    
    QVC --> CV
    
    CV --> QV
    CV --> RV
    
    QV --> QTV
    QV --> LB
    
    RV --> WRV
    RV --> ML
```

The application entry point is `EasydictApp.swift`, which defines the `MenuBarExtra` and the `Settings` scene [Easydict/App/EasydictApp.swift:41-86]().

Sources: [Easydict/App/EasydictApp.swift:41-86](), [Easydict/objc/ViewController/View/ResultView/EZResultView.m:17-29]()

## Window Types and Components

Easydict supports multiple window types to accommodate different user workflows, managed by `EZWindowManager`.

### Titlebar and Navigation
The `EZTitlebar` provides common controls across query windows, including the "pin" (always on top) toggle and quick action menus [Easydict/objc/ViewController/View/Titlebar/EZTitlebar.m:153-187](). It includes a `quickActionMenu` for text processing tasks like "Replace newline with space" or "Remove code comment symbols" [Easydict/objc/ViewController/View/Titlebar/EZTitlebar.m:200-221]().

### Query View (Input)
`EZQueryView` is the primary input area. It contains an `EZTextView` for text entry and several functional buttons:
*   **Audio Button**: Triggers TTS for the input text [Easydict/objc/ViewController/View/QueryView/EZQueryView.m:120-137]().
*   **Detect Language Button**: Displays the detected language and allows manual override [Easydict/objc/ViewController/View/QueryView/EZQueryView.m:156-174]().
*   **Clear Button**: Wipes the current input [Easydict/objc/ViewController/View/QueryView/EZQueryView.m:176-194]().

### Result View (Output)
`EZResultView` renders individual service results. Each panel includes a `topBarView` with the service icon, name, and status controls like `stopButton` (for streaming AI results) and `retryButton` [Easydict/objc/ViewController/View/ResultView/EZResultView.m:148-179]().

Sources: [Easydict/objc/ViewController/View/Titlebar/EZTitlebar.m:18-23](), [Easydict/objc/ViewController/View/QueryView/EZQueryView.m:76-85](), [Easydict/objc/ViewController/View/ResultView/EZResultView.m:17-29]()

## Markdown and AI Rendering

For AI-powered translation services, Easydict uses a custom Markdown rendering pipeline to display rich text (headings, code blocks, lists) in real-time.

*   **MarkdownRenderer**: A lightweight converter that transforms Markdown strings into `NSAttributedString`. It is "streaming-safe," meaning it can handle unterminated markers (like an open code fence ```) without crashing, rendering the partial content through to the end of the buffer [Easydict/Swift/Feature/Markdown/MarkdownRenderer.swift:19-32]().
*   **MarkdownLabel**: A specialized view that uses `MarkdownRenderer` to display LLM outputs with proper styling for dark mode and specific font scales for headings [Easydict/Swift/Feature/Markdown/MarkdownRenderer.swift:165-175]().

Sources: [Easydict/Swift/Feature/Markdown/MarkdownRenderer.swift:12-19](), [Easydict/Swift/Feature/Markdown/MarkdownRenderer.swift:32-104]()

## Settings System

The settings interface is built entirely in SwiftUI and managed by `HostWindowManager` to ensure proper AppKit window lifecycle behavior [Easydict/Swift/View/Window/HostWindowManager.swift:17-59]().

```mermaid
graph LR
    subgraph "SettingView [SwiftUI]"
        SV["SettingView"] --> GT["GeneralTab"]
        SV --> ST["ServiceTab"]
        SV --> FT["FavoritesTab"]
        SV --> DT["DisabledAppTab"]
        SV --> SHT["ShortcutTab"]
        SV --> AT["AdvancedTab"]
        SV --> ABT["AboutTab"]
    end
    
    SV -- "Managed By" --> HWM["HostWindowManager"]
    HWM -- "Wraps" --> NHV["NSHostingView"]
```

The `SettingView` uses a `TabView` to organize different configuration sections [Easydict/Swift/View/SettingView/SettingView.swift:30-62](). It dynamically resizes the window frame based on the selected tab to maintain a clean layout [Easydict/Swift/View/SettingView/SettingView.swift:74-103]().

For details on configuration options, see **[Settings and Preferences](#4.1)** and **[Service Configuration](#4.2)**.

Sources: [Easydict/Swift/View/SettingView/SettingView.swift:13-22](), [Easydict/Swift/View/Window/HostWindowManager.swift:75-89]()

## Appearance and Theming

Easydict features a robust dark mode implementation. It uses the `DarkModeCapable` protocol extension on `NSObject` to provide reactive UI updates when the system theme changes [Easydict/Swift/Utility/Appearance/NSObject+DarkMode.swift:19-35]().

Components like `EZLabel` and `EZResultView` use `executeLight:dark:` or `executeOnAppearanceChange:` to update colors and background layers dynamically [Easydict/objc/ViewController/View/EZLabel/EZLabel.m:32-35](), [Easydict/objc/ViewController/View/ResultView/EZResultView.m:41-48]().

Sources: [Easydict/Swift/Utility/Appearance/NSObject+DarkMode.swift:47-65](), [Easydict/objc/ViewController/View/EZLabel/EZLabel.m:64-84]()

---

# Page: Settings and Preferences

# Settings and Preferences

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [BuildTools/Empty.swift](BuildTools/Empty.swift)
- [BuildTools/Package.resolved](BuildTools/Package.resolved)
- [BuildTools/Package.swift](BuildTools/Package.swift)
- [Easydict/App/EasydictApp.swift](Easydict/App/EasydictApp.swift)
- [Easydict/App/Localizable.xcstrings](Easydict/App/Localizable.xcstrings)
- [Easydict/Swift/Feature/Configuration/Defaults.Keys+Extension.swift](Easydict/Swift/Feature/Configuration/Defaults.Keys+Extension.swift)
- [Easydict/Swift/Feature/Configuration/MyConfiguration.swift](Easydict/Swift/Feature/Configuration/MyConfiguration.swift)
- [Easydict/Swift/Feature/Shortcut/Model/ActionConfiguration.swift](Easydict/Swift/Feature/Shortcut/Model/ActionConfiguration.swift)
- [Easydict/Swift/Feature/Shortcut/Model/ShortcutAction.swift](Easydict/Swift/Feature/Shortcut/Model/ShortcutAction.swift)
- [Easydict/Swift/Feature/Shortcut/Model/ShortcutConfictAlertMessage.swift](Easydict/Swift/Feature/Shortcut/Model/ShortcutConfictAlertMessage.swift)
- [Easydict/Swift/Feature/Shortcut/Model/ShortcutManager+Default.swift](Easydict/Swift/Feature/Shortcut/Model/ShortcutManager+Default.swift)
- [Easydict/Swift/Feature/Shortcut/Model/ShortcutManager+Validator.swift](Easydict/Swift/Feature/Shortcut/Model/ShortcutManager+Validator.swift)
- [Easydict/Swift/Feature/Shortcut/Model/ShortcutManager.swift](Easydict/Swift/Feature/Shortcut/Model/ShortcutManager.swift)
- [Easydict/Swift/Feature/Shortcut/View/AppShortcutSettingView.swift](Easydict/Swift/Feature/Shortcut/View/AppShortcutSettingView.swift)
- [Easydict/Swift/Feature/Shortcut/View/GlobalShortcutSettingView.swift](Easydict/Swift/Feature/Shortcut/View/GlobalShortcutSettingView.swift)
- [Easydict/Swift/Feature/Shortcut/View/KeyHolderWrapper.swift](Easydict/Swift/Feature/Shortcut/View/KeyHolderWrapper.swift)
- [Easydict/Swift/Service/Apple/AppleOCREngine/View/OCRBandView.swift](Easydict/Swift/Service/Apple/AppleOCREngine/View/OCRBandView.swift)
- [Easydict/Swift/Service/Apple/AppleOCREngine/View/OCRImageView.swift](Easydict/Swift/Service/Apple/AppleOCREngine/View/OCRImageView.swift)
- [Easydict/Swift/Service/Youdao/YoudaoService.swift](Easydict/Swift/Service/Youdao/YoudaoService.swift)
- [Easydict/Swift/View/AdvancedTabItemView.swift](Easydict/Swift/View/AdvancedTabItemView.swift)
- [Easydict/Swift/View/MenuView/MainMenuCommand.swift](Easydict/Swift/View/MenuView/MainMenuCommand.swift)
- [Easydict/Swift/View/MenuView/MainMenuShortcutCommand.swift](Easydict/Swift/View/MenuView/MainMenuShortcutCommand.swift)
- [Easydict/Swift/View/SettingView/SettingView.swift](Easydict/Swift/View/SettingView/SettingView.swift)
- [Easydict/Swift/View/SettingView/Tabs/ServiceConfigurationView/SecureTextField.swift](Easydict/Swift/View/SettingView/Tabs/ServiceConfigurationView/SecureTextField.swift)
- [Easydict/Swift/View/SettingView/Tabs/TabView/AboutTab.swift](Easydict/Swift/View/SettingView/Tabs/TabView/AboutTab.swift)
- [Easydict/Swift/View/SettingView/Tabs/TabView/AdvancedTab.swift](Easydict/Swift/View/SettingView/Tabs/TabView/AdvancedTab.swift)
- [Easydict/Swift/View/SettingView/Tabs/TabView/GeneralTab.swift](Easydict/Swift/View/SettingView/Tabs/TabView/GeneralTab.swift)
- [Easydict/Swift/View/Window/HostWindowManager.swift](Easydict/Swift/View/Window/HostWindowManager.swift)
- [Easydict/objc/Service/AudioPlayer/EZAudioPlayer.m](Easydict/objc/Service/AudioPlayer/EZAudioPlayer.m)
- [Easydict/objc/ViewController/Window/BaseQueryWindow/EZBaseQueryViewController.m](Easydict/objc/ViewController/Window/BaseQueryWindow/EZBaseQueryViewController.m)
- [Easydict/objc/ViewController/Window/WindowManager/EZWindowManager.m](Easydict/objc/ViewController/Window/WindowManager/EZWindowManager.m)

</details>



This document describes the settings and preferences system in Easydict. It explains how user preferences are stored, accessed, and managed throughout the application using a hybrid Swift/Objective-C architecture centered around the `Defaults` framework.

## Overview

Easydict provides a comprehensive settings system that allows users to customize various aspects of the application's behavior. The settings UI is implemented in SwiftUI and organized into several specialized tabs.

```mermaid
graph TD
    User["User"] --> |"Interacts with"| SettingView["SettingView"]
    
    subgraph Tabs ["SwiftUI Setting Tabs"]
        SettingView --> GeneralTab["GeneralTab"]
        SettingView --> ServiceTab["ServiceTab"]
        SettingView --> FavoritesTab["FavoritesTab"]
        SettingView --> DisabledAppTab["DisabledAppTab"]
        SettingView --> ShortcutTab["ShortcutTab"]
        SettingView --> AdvancedTab["AdvancedTab"]
        SettingView --> PrivacyTab["PrivacyTab"]
        SettingView --> AboutTab["AboutTab"]
    end
    
    GeneralTab --> |"modifies"| MyConfig["MyConfiguration (Swift)"]
    AdvancedTab --> |"modifies"| MyConfig
    ShortcutTab --> |"modifies"| MyConfig
    
    MyConfig --> |"persists via"| Defaults["Defaults.Keys (UserDefaults)"]
    MyConfig --> |"bridged to"| ObjCConfig["MyConfiguration (ObjC Members)"]
    
    ObjCConfig --> |"updates"| EZBaseQueryVC["EZBaseQueryViewController"]
    ObjCConfig --> |"updates"| EZWindowManager["EZWindowManager"]
```

Sources: [Easydict/Swift/View/SettingView/SettingView.swift:26-62](), [Easydict/objc/ViewController/Window/BaseQueryWindow/EZBaseQueryViewController.m:138-148]()

## Settings Architecture

The settings system is built around the `MyConfiguration` class, which acts as a central repository for all user preferences. This class follows the singleton pattern and uses the `Defaults` library to persist settings to `UserDefaults`.

### Persistence Layer
Settings are defined as keys in an extension of `Defaults.Keys`. Each key includes a unique string identifier and a default value.
Sources: [Easydict/Swift/Feature/Configuration/Defaults.Keys+Extension.swift:14-171]()

### Reactive Updates
`MyConfiguration` uses Combine publishers to observe changes to specific keys and trigger side effects, such as logging or UI refreshes.
Sources: [Easydict/Swift/Feature/Configuration/MyConfiguration.swift:171-175]()

### Objective-C Bridging
The `MyConfiguration` class is marked with `@objcMembers`, allowing Objective-C components like `EZBaseQueryViewController` and `EZWindowManager` to access settings directly via `MyConfiguration.shared`.
Sources: [Easydict/Swift/Feature/Configuration/MyConfiguration.swift:35-49](), [Easydict/objc/ViewController/Window/WindowManager/EZWindowManager.m:162-164]()

## UI Components and Layout

The `SettingView` manages the main window for preferences. It dynamically resizes based on the selected tab to ensure optimal layout for different content types.

| Tab | Height (pts) | Purpose |
| :--- | :--- | :--- |
| `General` | 720 (0.8 * Width) | Core app behavior and display |
| `Service` | 720 (0.8 * Width) | Translation engine configuration |
| `Favorites` | 640 | Saved translation history |
| `Disabled` | 500 | App exclusion list |
| `Privacy` | 340 | Analytics and crash log toggles |
| `About` | 300 | Version and contributor info |

Sources: [Easydict/Swift/View/SettingView/SettingView.swift:81-93]()

## Key Settings Tabs

### General Tab (`GeneralTab`)
Manages the fundamental translation workflow:
- **Query Languages**: Primary and secondary language pairs via `FirstAndSecondLanguageSettingView`.
- **Auto-Query**: Toggles for querying selected text, OCR text, or clipboard content.
- **Auto-Copy**: Options to copy results automatically to the clipboard.
- **Display**: Appearance (Light/Dark), Font size, and Markdown rendering toggle.
- **Updates**: Integration with the Sparkle `updater` to check for new versions.

Sources: [Easydict/Swift/View/SettingView/Tabs/TabView/GeneralTab.swift:45-184]()

### Advanced Tab (`AdvancedTab`)
Provides granular control over text processing and window behavior:
- **Text Processing**: Toggles for `replaceNewlineWithSpace`, `automaticallyRemoveCodeCommentSymbols`, and `automaticWordSegmentation`.
- **Mouse Selection**: Configuration for the "Pop Button" (query icon), including minimum text length and excluded languages.
- **Force Selection**: Settings for `enableForceGetSelectedText` which uses Accessibility or AppleScript to retrieve text from difficult apps.
- **TTS Settings**: Default TTS service selection and the `preferYoudaoTTSForEnglishWord` override.

Sources: [Easydict/Swift/View/SettingView/Tabs/TabView/AdvancedTab.swift:22-180]()

### Shortcut Tab (`ShortcutTab`)
Uses `KeyHolderWrapper` to provide a native macOS interface for recording global and app-specific hotkeys.

```mermaid
sequenceDiagram
    participant User
    participant RecordView as KeyHolder.RecordView
    participant Coord as KeyHolderWrapper.Coordinator
    participant SM as ShortcutManager
    participant Def as Defaults

    User->>RecordView: Presses Key Combo
    RecordView->>Coord: recordView(_:didChangeKeyCombo:)
    Coord->>SM: validateShortcut(key)
    alt Is Conflict
        SM-->>Coord: Conflict Found
        Coord-->>User: Show Alert
    else Is Valid
        Coord->>Def: storeKeyCombo(key)
        Coord->>SM: bindingGlobalShortcutAction(key)
    end
```

Sources: [Easydict/Swift/Feature/Shortcut/View/KeyHolderWrapper.swift:81-109](), [Easydict/Swift/Feature/Shortcut/Model/ShortcutAction.swift:17-50]()

## Settings Data Flow

The following diagram maps the relationship between UI controls, configuration entities, and the persistence layer.

```mermaid
graph LR
    subgraph UI ["SwiftUI Layer"]
        GT["GeneralTab.swift"]
        AT["AdvancedTab.swift"]
        ST["ShortcutTab.swift"]
    end

    subgraph Logic ["Configuration Logic"]
        MC["MyConfiguration.swift"]
        SM["ShortcutManager.swift"]
    end

    subgraph Storage ["Persistence"]
        DK["Defaults.Keys+Extension.swift"]
        UD["UserDefaults"]
    end

    GT -- "Binding" --> MC
    AT -- "Binding" --> MC
    ST -- "Uses" --> SM
    MC -- "Wraps" --> DK
    SM -- "Writes to" --> DK
    DK -- "Saves to" --> UD
```

Sources: [Easydict/Swift/Feature/Configuration/MyConfiguration.swift:51-112](), [Easydict/Swift/Feature/Shortcut/View/KeyHolderWrapper.swift:128-158]()

## Localization

Settings labels and descriptions are localized using the String Catalog system (`Localizable.xcstrings`). The `LanguageState` environment object ensures that the settings UI refreshes immediately when the application language is changed in the General tab.

Sources: [Easydict/App/Localizable.xcstrings:1-103](), [Easydict/App/EasydictApp.swift:81-86]()

---

# Page: Service Configuration

# Service Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Easydict/Swift/Service/Apple/AppleTranslation/AppleTranslation.swift](Easydict/Swift/Service/Apple/AppleTranslation/AppleTranslation.swift)
- [Easydict/Swift/Service/Apple/AppleTranslation/TranslationManager.swift](Easydict/Swift/Service/Apple/AppleTranslation/TranslationManager.swift)
- [Easydict/Swift/Service/Apple/AppleTranslation/TranslationView.swift](Easydict/Swift/Service/Apple/AppleTranslation/TranslationView.swift)
- [Easydict/Swift/Service/Claude/ClaudeService.swift](Easydict/Swift/Service/Claude/ClaudeService.swift)
- [Easydict/Swift/Service/CustomOpenAI/CustomOpenAIService.swift](Easydict/Swift/Service/CustomOpenAI/CustomOpenAIService.swift)
- [Easydict/Swift/Service/Dictionary/MDict/MDictConfigurationView.swift](Easydict/Swift/Service/Dictionary/MDict/MDictConfigurationView.swift)
- [Easydict/Swift/Service/Gemini/GeminiService.swift](Easydict/Swift/Service/Gemini/GeminiService.swift)
- [Easydict/Swift/Service/Ollama/OllamaService.swift](Easydict/Swift/Service/Ollama/OllamaService.swift)
- [Easydict/Swift/Service/OpenAI/BaseOpenAIService.swift](Easydict/Swift/Service/OpenAI/BaseOpenAIService.swift)
- [Easydict/Swift/Utility/GlobalContext.swift](Easydict/Swift/Utility/GlobalContext.swift)
- [Easydict/Swift/Utility/Throttler.swift](Easydict/Swift/Utility/Throttler.swift)
- [Easydict/Swift/View/SettingView/Tabs/ServiceConfigurationView/ServiceConfigurationSecretSectionView.swift](Easydict/Swift/View/SettingView/Tabs/ServiceConfigurationView/ServiceConfigurationSecretSectionView.swift)
- [Easydict/Swift/View/SettingView/Tabs/ServiceConfigurationView/ServiceSecretConfigreValidatable.swift](Easydict/Swift/View/SettingView/Tabs/ServiceConfigurationView/ServiceSecretConfigreValidatable.swift)
- [Easydict/Swift/View/SettingView/Tabs/ServiceConfigurationView/StreamConfigurationView.swift](Easydict/Swift/View/SettingView/Tabs/ServiceConfigurationView/StreamConfigurationView.swift)
- [Easydict/Swift/View/SettingView/Tabs/TabView/DisabledAppTab.swift](Easydict/Swift/View/SettingView/Tabs/TabView/DisabledAppTab.swift)
- [Easydict/Swift/View/SettingView/Tabs/TabView/ServiceTab.swift](Easydict/Swift/View/SettingView/Tabs/TabView/ServiceTab.swift)
- [Easydict/Swift/View/SettingView/Tabs/TabView/tab-view-architecture.svg](Easydict/Swift/View/SettingView/Tabs/TabView/tab-view-architecture.svg)
- [Easydict/Swift/View/SettingView/Tabs/TabView/tab-view-overview.md](Easydict/Swift/View/SettingView/Tabs/TabView/tab-view-overview.md)

</details>



This page documents how to configure and customize translation services within the Easydict UI. It explains the service configuration interface, common settings across AI and traditional services, and specific options for CLI-based and offline dictionary services.

## Service Configuration Interface

Easydict provides a dedicated interface for configuring translation services through the Settings window. The UI is built using SwiftUI and follows a master-detail pattern where services are listed on the left and their specific configuration forms appear on the right.

### Service Tab Architecture

The `ServiceTab` is the primary container for service management. It uses an `HSplitView` to separate the service list from the detail configuration view.

```mermaid
graph TD
    subgraph "ServiceTab [ServiceTab.swift]"
        Picker["WindowTypePicker"] --> VM["ServiceTabViewModel"]
        VM --> List["List (ServiceItems)"]
        List --> Detail["ServiceDetailView"]
    end

    subgraph "Data Flow"
        LocalStorage["LocalStorage"] -- "allServices(windowType)" --> VM
        VM -- "selectedService" --> Detail
        Detail -- "AnyView" --> ConfigView["StreamConfigurationView / MDictConfigurationView"]
    end

    subgraph "Code Entities"
        ServiceTabSelection["ServiceTabSelection (Enum)"]
        ServiceItemView["ServiceItemView"]
        WindowConfigurationView["WindowConfigurationView"]
    end

    List -.-> ServiceItemView
    Detail -.-> WindowConfigurationView
```

Sources: [Easydict/Swift/View/SettingView/Tabs/TabView/ServiceTab.swift:14-52](), [Easydict/Swift/View/SettingView/Tabs/TabView/ServiceTab.swift:74-97]()

## AI Service Configuration

AI services (inheriting from `StreamService`) share a common configuration UI via `StreamConfigurationView`. This view dynamically toggles sections based on the service's capabilities.

### StreamConfigurationView

The `StreamConfigurationView` is used by services like `OpenAIService`, `GeminiService`, and `ClaudeService`. It handles API keys, endpoints, model selection, and prompt customization.

| Feature | Code Property / Class | Description |
| :--- | :--- | :--- |
| **Secret Section** | `ServiceConfigurationSecretSectionView` | Wraps inputs with a header, footer, and a **Validate** button. |
| **Model Selection** | `PickerCell` | Binds to `service.modelKey` and `service.validModelsKey`. |
| **Remote Models** | `fetchRemoteModelIDs()` | Allows fetching current available models from the provider's API. |
| **Custom Prompts** | `TextEditorCell` | Configures system and user prompts if `enableCustomPromptKey` is true. |
| **Streaming Toggle** | `showStreamingToggle` | Enables/disables real-time incremental output. |

Sources: [Easydict/Swift/View/SettingView/Tabs/ServiceConfigurationView/StreamConfigurationView.swift:16-59](), [Easydict/Swift/View/SettingView/Tabs/ServiceConfigurationView/StreamConfigurationView.swift:143-149]()

### Validation and Data Flow

When a user clicks "Validate", the `ServiceConfigurationSecretSectionView` invokes the `validate()` function on the `QueryService`.

```mermaid
sequenceDiagram
    participant UI as ServiceConfigurationSecretSectionView
    participant VM as ServiceValidationViewModel
    participant SVC as StreamService (e.g. ClaudeService)
    participant API as Provider API

    UI->>VM: validate()
    VM->>SVC: validate()
    Note over SVC: resetServiceResult()
    SVC->>SVC: translateStream("曾经沧海难为水")
    SVC->>API: HTTP Request (Streaming/Non-streaming)
    API-->>SVC: JSON / SSE Data
    SVC-->>VM: QueryResult (Success/Error)
    VM-->>UI: Update isValidating & isAlertPresented
    UI->>User: Show Success/Fail Alert
```

Sources: [Easydict/Swift/View/SettingView/Tabs/ServiceConfigurationView/ServiceConfigurationSecretSectionView.swift:100-126](), [Easydict/Swift/View/SettingView/Tabs/ServiceConfigurationView/ServiceSecretConfigreValidatable.swift:19-45]()

### Streaming & Think-Tag Configuration

For services supporting the "thinking" process (like DeepSeek or specialized LLMs), `StreamConfigurationView` provides a `showThinkTagSection`.
- **Streaming Toggle**: Some services like `CustomOpenAIService` expose `supportsStreamingToggle` as `true` [Easydict/Swift/Service/CustomOpenAI/CustomOpenAIService.swift:29-29]().
- **Validation Fallback**: If a service fails streaming validation due to a `contentTypeMismatch`, it may automatically disable streaming and retry in non-streaming mode [Easydict/Swift/Service/OpenAI/BaseOpenAIService.swift:117-156]().

## Specialized Service Views

### MDict Configuration

Unlike AI services, `MDictConfigurationView` manages local `.mdx` and `.mdd` files.

- **Importing**: Uses `fileImporter` to select files with `importableContentTypes` (`mdx`, `mdd`) [Easydict/Swift/Service/Dictionary/MDict/MDictConfigurationView.swift:52-58]().
- **Management**: Communicates with `MDictManager.shared` to reorder, enable/disable, or delete dictionary records [Easydict/Swift/Service/Dictionary/MDict/MDictConfigurationView.swift:24-32]().

### CLI Services (ClaudeCode & CodexCLI)

Services that wrap command-line tools (like `ClaudeCodeService` or `CodexCLIService`) use specialized configuration views to manage:
- **Binary Path**: Location of the CLI executable.
- **Process Environment**: Environment variables needed for the CLI to run.
- **Exit Code Mapping**: Handling specific CLI errors (e.g., auth errors) via `shouldIgnoreCompletionError`.

Sources: [Easydict/Swift/Service/Claude/ClaudeService.swift:37-39](), [Easydict/Swift/Service/Ollama/OllamaService.swift:61-66]()

## Service Management Operations

### Duplication and Deletion

Users can create multiple instances of the same service (e.g., two different OpenAI configurations with different keys).

- **Duplicate**: `QueryService.duplicate()` generates a new UUID, appends the new service type ID to `LocalStorage`, and posts a `.serviceHasUpdated` notification [Easydict/Swift/View/SettingView/Tabs/ServiceConfigurationView/ServiceSecretConfigreValidatable.swift:63-80]().
- **Delete**: `QueryService.remove()` filters the service out of the active list in `LocalStorage` for all window types [Easydict/Swift/View/SettingView/Tabs/ServiceConfigurationView/ServiceSecretConfigreValidatable.swift:82-90]().

### Service Item Interaction

In the `ServiceTab` list, `ServiceItemView` handles:
- **Toggling**: `tryEnableService()` verifies if required keys are present before enabling [Easydict/Swift/View/SettingView/Tabs/TabView/ServiceTab.swift:214-255]().
- **Reordering**: `onServiceItemMove` updates the ordered list in `LocalStorage` [Easydict/Swift/View/SettingView/Tabs/TabView/ServiceTab.swift:118-127]().

Sources: [Easydict/Swift/View/SettingView/Tabs/TabView/ServiceTab.swift:118-132](), [Easydict/Swift/View/SettingView/Tabs/ServiceConfigurationView/ServiceSecretConfigreValidatable.swift:48-91]()

---

# Page: Developer Guide

# Developer Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.agents/overrides/README.md](.agents/overrides/README.md)
- [.agents/overrides/agent-overrides-flow.svg](.agents/overrides/agent-overrides-flow.svg)
- [.agents/overrides/fireworks-tech-graph-layout-rules.md](.agents/overrides/fireworks-tech-graph-layout-rules.md)
- [.agents/skills/git-commit/SKILL.md](.agents/skills/git-commit/SKILL.md)
- [.agents/skills/worktree-rebase-merge/SKILL.md](.agents/skills/worktree-rebase-merge/SKILL.md)
- [AGENTS.md](AGENTS.md)
- [Easydict.xcodeproj/project.pbxproj](Easydict.xcodeproj/project.pbxproj)
- [Easydict.xcworkspace/xcshareddata/swiftpm/Package.resolved](Easydict.xcworkspace/xcshareddata/swiftpm/Package.resolved)
- [Easydict/App/AppDelegate.m](Easydict/App/AppDelegate.m)
- [Easydict/App/Easydict-Bridging-Header.h](Easydict/App/Easydict-Bridging-Header.h)
- [Easydict/App/PrefixHeader.pch](Easydict/App/PrefixHeader.pch)
- [Easydict/Swift/Feature/HTTPServer/Vapor/TranslationRequest.swift](Easydict/Swift/Feature/HTTPServer/Vapor/TranslationRequest.swift)
- [Easydict/Swift/Feature/HTTPServer/Vapor/routes.swift](Easydict/Swift/Feature/HTTPServer/Vapor/routes.swift)
- [Easydict/Swift/Utility/Extensions/String/String+Convenience.swift](Easydict/Swift/Utility/Extensions/String/String+Convenience.swift)
- [Easydict/objc/Libraries/CoolToast/EZToast.m](Easydict/objc/Libraries/CoolToast/EZToast.m)
- [MIGRATION_PROGRESS.md](MIGRATION_PROGRESS.md)

</details>



This guide is intended for developers interested in contributing to or extending Easydict, a macOS application for dictionary lookups and text translation. It provides a high-level overview of the project architecture, key components, and development workflows.

For details on specific subsystems, see the child pages:
- [Project Structure](#5.1) — Codebase organization and Swift migration policy.
- [Error Handling](#5.2) — The `QueryError` system and stream result processing.
- [Update System](#5.3) — Sparkle integration and release automation.
- [Localization](#5.4) — String Catalog management and language support.

## Project Architecture

Easydict follows a modular architecture that separates UI components, translation services, and utility functions. The project is a hybrid Objective-C and Swift codebase, with a strict policy of implementing all new features in Swift/SwiftUI.

### System Overview

The following diagram bridges the high-level system concepts to the specific code entities that implement them.

**System Entity Mapping**
```mermaid
graph TD
    subgraph "Input & Orchestration"
        User((User)) --> |"Shortcut/Mouse"| EM["MMEventMonitor"]
        EM --> |"Triggers"| SW["SelectionWorkflow"]
        SW --> |"Coordinates"| WM["EZWindowManager"]
    end
    
    subgraph "Window & UI Layer"
        WM --> |"Manages"| BQW["EZBaseQueryWindow"]
        BQW --> |"Hosts"| BQVC["EZBaseQueryViewController"]
        BQVC --> |"Uses"| DM["DetectManager"]
    end
    
    subgraph "Translation Core"
        BQVC --> |"Queries"| QSF["QueryServiceFactory"]
        QSF --> |"Creates"| QS["QueryService"]
        QS --> |"API Calls"| TS["Translation Services"]
    end
    
    subgraph "Persistence"
        MC["MyConfiguration"] --> |"Wraps"| D["Defaults.Keys"]
    end

    QS -.-> |"Reads"| MC
```
Sources: [Easydict/App/AppDelegate.m:19-29](), [Easydict/App/Easydict-Bridging-Header.h:11-13](), [AGENTS.md:21-54]()

## Core Development Concepts

### Translation Service Hierarchy
All translation and dictionary services inherit from a common base to ensure a consistent query lifecycle.

**Service Class Hierarchy**
```mermaid
classDiagram
    class QueryService {
        +translate(request: TranslationRequest)
        +supportedLanguages()
    }
    class StreamService {
        +streamTranslate(request: TranslationRequest)
        +usesStreamingTransport: Bool
    }
    class BaseOpenAIService {
        +model: String
        +prompt: String
    }
    class AppleDictionary {
        +appleDictionaryNames: [String]
    }

    QueryService <|-- StreamService
    QueryService <|-- AppleDictionary
    StreamService <|-- BaseOpenAIService
    BaseOpenAIService <|-- OpenAIService
    BaseOpenAIService <|-- DeepSeekService
```
Sources: [Easydict/Swift/Feature/HTTPServer/Vapor/routes.swift:24-44](), [Easydict/Swift/Feature/HTTPServer/Vapor/routes.swift:80-92](), [MIGRATION_PROGRESS.md:26-42]()

### Swift Migration Policy
The project is in a transitional state. Contributors must adhere to the following rules:
- **Mandatory Swift**: All new features and UI components must use Swift and SwiftUI [MIGRATION_PROGRESS.md:6-7]().
- **No New ObjC**: Adding new Objective-C files is strictly prohibited [MIGRATION_PROGRESS.md:7-10]().
- **Refactor on Change**: Before modifying existing Objective-C code, it should be migrated to Swift [MIGRATION_PROGRESS.md:8-9]().
- **Bug Fixes Only**: Objective-C code is restricted to maintenance and bug fixes [MIGRATION_PROGRESS.md:14-15]().

### Local API Server
Easydict includes an embedded Vapor-based HTTP server that exposes translation and OCR capabilities to other local tools.

| Endpoint | Method | Description |
|----------|--------|-------------|
| `/translate` | POST | Standard text translation [Easydict/Swift/Feature/HTTPServer/Vapor/routes.swift:20-67]() |
| `/streamTranslate` | POST | SSE-based streaming for AI services [Easydict/Swift/Feature/HTTPServer/Vapor/routes.swift:70-111]() |
| `/ocr` | POST | OCR processing for image data [Easydict/Swift/Feature/HTTPServer/Vapor/routes.swift:114-133]() |
| `/selectedText` | GET | Retrieves current system text selection [Easydict/Swift/Feature/HTTPServer/Vapor/routes.swift:144-147]() |

## Development Workflow

### Requirements
- **macOS**: 13.0+ [AGENTS.md:16-16]()
- **Xcode**: Latest stable version (required for `.xcstrings` support).
- **Dependencies**: Managed via a combination of CocoaPods and Swift Package Manager [Easydict.xcodeproj/project.pbxproj:17-19]().

### Build and Test
For substantial changes (over 100 lines), use `xcodebuild` to validate the workspace:
```bash
# Standard Build
xcodebuild build -workspace Easydict.xcworkspace -scheme Easydict

# Run Specific Tests
xcodebuild test -workspace Easydict.xcworkspace -scheme Easydict -only-testing:EasydictTests/UtilityFunctionsTests
```
Sources: [AGENTS.md:58-110]()

### Git Standards
The project uses Angular-style commit messages (`type(scope): subject`). For non-English contributors, a bilingual format is required, separated by a specific 70-character line [AGENTS.md:58-110]().
Sources: [.agents/skills/git-commit/SKILL.md:45-55]()

---

# Page: Project Structure

# Project Structure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.agents/overrides/README.md](.agents/overrides/README.md)
- [.agents/overrides/agent-overrides-flow.svg](.agents/overrides/agent-overrides-flow.svg)
- [.agents/overrides/fireworks-tech-graph-layout-rules.md](.agents/overrides/fireworks-tech-graph-layout-rules.md)
- [.agents/skills/git-commit/SKILL.md](.agents/skills/git-commit/SKILL.md)
- [.agents/skills/worktree-rebase-merge/SKILL.md](.agents/skills/worktree-rebase-merge/SKILL.md)
- [.gitignore](.gitignore)
- [AGENTS.md](AGENTS.md)
- [Easydict-debug.xcconfig](Easydict-debug.xcconfig)
- [Easydict.xcconfig](Easydict.xcconfig)
- [Easydict.xcodeproj/project.pbxproj](Easydict.xcodeproj/project.pbxproj)
- [Easydict.xcodeproj/xcshareddata/xcschemes/Easydict.xcscheme](Easydict.xcodeproj/xcshareddata/xcschemes/Easydict.xcscheme)
- [Easydict.xcworkspace/xcshareddata/swiftpm/Package.resolved](Easydict.xcworkspace/xcshareddata/swiftpm/Package.resolved)
- [Easydict/App/AppDelegate.m](Easydict/App/AppDelegate.m)
- [Easydict/App/Easydict-Bridging-Header.h](Easydict/App/Easydict-Bridging-Header.h)
- [Easydict/App/Easydict-debug.entitlements](Easydict/App/Easydict-debug.entitlements)
- [Easydict/App/Easydict.entitlements](Easydict/App/Easydict.entitlements)
- [Easydict/App/PrefixHeader.pch](Easydict/App/PrefixHeader.pch)
- [Easydict/Swift/Feature/HTTPServer/Vapor/TranslationRequest.swift](Easydict/Swift/Feature/HTTPServer/Vapor/TranslationRequest.swift)
- [Easydict/Swift/Feature/HTTPServer/Vapor/routes.swift](Easydict/Swift/Feature/HTTPServer/Vapor/routes.swift)
- [Easydict/Swift/Service/Apple/AppleOCREngine/View/OCRWindow.swift](Easydict/Swift/Service/Apple/AppleOCREngine/View/OCRWindow.swift)
- [Easydict/Swift/Utility/Extensions/String/String+Convenience.swift](Easydict/Swift/Utility/Extensions/String/String+Convenience.swift)
- [Easydict/objc/Libraries/CoolToast/EZToast.m](Easydict/objc/Libraries/CoolToast/EZToast.m)
- [LICENSE](LICENSE)
- [MIGRATION_PROGRESS.md](MIGRATION_PROGRESS.md)
- [Podfile](Podfile)
- [Podfile.lock](Podfile.lock)
- [Pods/Manifest.lock](Pods/Manifest.lock)
- [Pods/Pods.xcodeproj/project.pbxproj](Pods/Pods.xcodeproj/project.pbxproj)
- [Pods/Target Support Files/Pods-Easydict/Pods-Easydict-acknowledgements.markdown](Pods/Target Support Files/Pods-Easydict/Pods-Easydict-acknowledgements.markdown)
- [Pods/Target Support Files/Pods-Easydict/Pods-Easydict-acknowledgements.plist](Pods/Target Support Files/Pods-Easydict/Pods-Easydict-acknowledgements.plist)

</details>



This document provides a comprehensive overview of the Easydict project's codebase organization and architecture. It explains the directory structure, key components, and how they relate to each other.

## Directory Structure

Easydict is organized as an Xcode project with a hybrid Swift and Objective-C architecture. The project follows a strict directory convention to separate legacy code from modern feature development.

```mermaid
graph TD
    Root["Easydict Root"]
    Root --> AppDir["Easydict/App/"]
    Root --> SwiftDir["Easydict/Swift/"]
    Root --> ObjCDir["Easydict/objc/"]
    Root --> TestsDir["EasydictTests/"]
    Root --> PodsDir["Pods/"]
    
    AppDir --> Entry["AppDelegate.m"]
    AppDir --> Bridge["Easydict-Bridging-Header.h"]
    AppDir --> Plist["Info.plist"]
    
    SwiftDir --> Feature["Feature/"]
    SwiftDir --> Service["Service/"]
    SwiftDir --> Utility["Utility/"]
    SwiftDir --> View["View/"]
    
    Feature --> Action["ActionManager/"]
    Feature --> Screenshot["Screenshot/"]
    Feature --> Shortcut["Shortcut/"]
    
    Service --> SModel["Model/"]
    Service --> Providers["Google, OpenAI, Bing..."]
    
    Utility --> EventMon["EventMonitor/"]
    Utility --> Ext["Extensions/"]
    
    ObjCDir --> Libs["Libraries/"]
    ObjCDir --> ObjCUtil["Utility/"]
    ObjCDir --> VC["ViewController/"]

    subgraph "Natural Language to Code Entity Space"
    Entry -- "App Entry" --> AppDelegate["AppDelegate.m"]
    Action -- "Action Routing" --> ActionManager["ActionManager.swift"]
    EventMon -- "Event Triggers" --> EventMonitor["EventMonitor.swift"]
    Providers -- "Query Logic" --> QueryService["QueryService.swift"]
    end
```

### Directory Conventions

- **Easydict/App/**: Contains the application entry point, precompiled headers, bridging headers, entitlements, and assets. [Easydict/App/AppDelegate.m:1-48]()
- **Easydict/Swift/**: The primary location for new development. [AGENTS.md:26-46]()
  - **Feature/**: Product-specific modules like `ActionManager`, `Screenshot`, and `Shortcut`.
  - **Service/**: Implementation of translation and AI providers, including request/response models. [Easydict/Swift/Feature/HTTPServer/Vapor/routes.swift:24-28]()
  - **Utility/**: Shared helpers, global event monitoring (`EventMonitor`), and Swift extensions.
  - **View/**: Modern SwiftUI views and AppKit-facing components.
- **Easydict/objc/**: Legacy Objective-C code. This directory is for maintenance only. [AGENTS.md:47-51]()
  - **Libraries/**: Bundled legacy helper libraries like `CoolToast`. [Easydict/objc/Libraries/CoolToast/EZToast.m:1-10]()
  - **ViewController/**: Legacy window and query controllers.
- **EasydictTests/**: Unit tests for the application logic. [Easydict.xcodeproj/project.pbxproj:21-30]()

Sources: [AGENTS.md:19-54](), [Easydict/App/AppDelegate.m](), [Easydict/App/Easydict-Bridging-Header.h]()

## Hybrid Architecture & Migration Policy

Easydict utilizes a hybrid Objective-C/Swift layout. New UI components are mandated to use **SwiftUI**, while core logic is gradually migrating to Swift.

### Interoperability
The bridge between languages is maintained via `Easydict-Bridging-Header.h`, which exposes Objective-C classes like `EZWindowManager`, `EZLanguageManager`, and `EZToast` to Swift. [Easydict/App/Easydict-Bridging-Header.h:11-14]()

### Code Flow & Initialization
The `AppDelegate` (Objective-C) handles the initial setup sequence:
1.  Sets up keyboard shortcuts via `ShortcutManager`. [Easydict/App/AppDelegate.m:22-22]()
2.  Triggers the window manager to show the main window. [Easydict/App/AppDelegate.m:24-24]()
3.  Registers URL scheme routers. [Easydict/App/AppDelegate.m:26-26]()
4.  Updates the dark mode state based on `MyConfiguration`. [Easydict/App/AppDelegate.m:28-28]()

```mermaid
sequenceDiagram
    participant AD as AppDelegate.m
    participant SM as ShortcutManager.swift
    participant WM as EZWindowManager.h
    participant MC as MyConfiguration.swift
    participant DM as DarkModeManager.swift

    AD->>SM: setupShortcut()
    AD->>WM: showMainWindowIfNeeded()
    AD->>MC: shared.appearance
    MC-->>AD: current appearance
    AD->>DM: updateDarkMode(appearance)
```

Sources: [Easydict/App/AppDelegate.m:19-29](), [Easydict/App/Easydict-Bridging-Header.h:1-26](), [AGENTS.md:15-18]()

## Dependencies Management

Easydict manages dependencies using a dual-system approach: **CocoaPods** for legacy Objective-C libraries and **Swift Package Manager (SPM)** for modern Swift frameworks.

### CocoaPods vs SwiftPM
| Feature | CocoaPods | SwiftPM |
| :--- | :--- | :--- |
| **Primary Use** | Legacy ObjC Libraries | Modern Swift Features & AI |
| **Key Deps** | `Masonry`, `ReactiveObjC`, `JLRoutes` | `OpenAI`, `Vapor`, `Defaults`, `Alamofire` |
| **Config File** | `Podfile` | `Package.resolved` |

- **CocoaPods**: Targets `Easydict` and `EasydictTests`. It inhibits all warnings and sets the deployment target to macOS 13.0. [Podfile:1-30]()
- **SwiftPM**: Handles heavy-duty integrations like Google's `GenerativeAI`, `Firebase`, and the `Vapor` web server. [Easydict.xcworkspace/xcshareddata/swiftpm/Package.resolved:1-120]()

Sources: [Podfile:1-39](), [Easydict.xcworkspace/xcshareddata/swiftpm/Package.resolved:1-230](), [Easydict.xcodeproj/project.pbxproj:17-19]()

## Build Configuration

The project uses `.xcconfig` files to manage build settings across different environments.

- **Easydict.xcconfig**: Base configuration for the project.
- **Easydict-debug.xcconfig**: Overrides for debug builds.
- **Scheme**: The primary scheme is `Easydict`, which includes build targets for the app and unit tests. [Easydict.xcodeproj/xcshareddata/xcschemes/Easydict.xcscheme:5-38]()

### Build Commands
The project uses `xcodebuild` for CI/CD and local validation.
- **Build**: `xcodebuild build -workspace Easydict.xcworkspace -scheme Easydict` [AGENTS.md:83-86]()
- **Test**: `xcodebuild test -workspace Easydict.xcworkspace -scheme Easydict` [AGENTS.md:89-92]()

Sources: [Easydict.xcodeproj/xcshareddata/xcschemes/Easydict.xcscheme:1-128](), [AGENTS.md:56-110]()

## Internal Service Routing (Vapor)

A unique aspect of Easydict's structure is the internal **Vapor HTTP Server**, which provides local API endpoints for translation and OCR, facilitating inter-process communication or external tool integration.

The routes are defined in `routes.swift` and handle:
- `/translate`: Standard text translation via `QueryServiceFactory`. [Easydict/Swift/Feature/HTTPServer/Vapor/routes.swift:20-44]()
- `/streamTranslate`: SSE (Server-Sent Events) for AI streaming results. [Easydict/Swift/Feature/HTTPServer/Vapor/routes.swift:70-92]()
- `/ocr`: Image processing using `DetectManager`. [Easydict/Swift/Feature/HTTPServer/Vapor/routes.swift:114-127]()
- `/selectedText`: Retrieval of current system text selection. [Easydict/Swift/Feature/HTTPServer/Vapor/routes.swift:144-147]()

Sources: [Easydict/Swift/Feature/HTTPServer/Vapor/routes.swift:14-148]()

---

# Page: Error Handling

# Error Handling

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Easydict/Swift/Feature/Configuration/ServiceConfigurationKey.swift](Easydict/Swift/Feature/Configuration/ServiceConfigurationKey.swift)
- [Easydict/Swift/Feature/HTTPServer/QueryService+Extension/QueryService+Request.swift](Easydict/Swift/Feature/HTTPServer/QueryService+Extension/QueryService+Request.swift)
- [Easydict/Swift/Feature/HTTPServer/QueryService+Extension/StreamService+Request.swift](Easydict/Swift/Feature/HTTPServer/QueryService+Extension/StreamService+Request.swift)
- [Easydict/Swift/Service/ClaudeCode/ClaudeCodeDebugWindow.swift](Easydict/Swift/Service/ClaudeCode/ClaudeCodeDebugWindow.swift)
- [Easydict/Swift/Service/ClaudeCode/ClaudeCodeError.swift](Easydict/Swift/Service/ClaudeCode/ClaudeCodeError.swift)
- [Easydict/Swift/Service/ClaudeCode/ClaudeCodeEventParser.swift](Easydict/Swift/Service/ClaudeCode/ClaudeCodeEventParser.swift)
- [Easydict/Swift/Service/ClaudeCode/ClaudeCodeLogger.swift](Easydict/Swift/Service/ClaudeCode/ClaudeCodeLogger.swift)
- [Easydict/Swift/Service/ClaudeCode/ClaudeCodeRunner.swift](Easydict/Swift/Service/ClaudeCode/ClaudeCodeRunner.swift)
- [Easydict/Swift/Service/ClaudeCode/ClaudeCodeService.swift](Easydict/Swift/Service/ClaudeCode/ClaudeCodeService.swift)
- [Easydict/Swift/Service/CodexCLI/CodexCLIEventParser.swift](Easydict/Swift/Service/CodexCLI/CodexCLIEventParser.swift)
- [Easydict/Swift/Service/CodexCLI/CodexCLIRunner.swift](Easydict/Swift/Service/CodexCLI/CodexCLIRunner.swift)
- [Easydict/Swift/Service/CodexCLI/CodexCLIService.swift](Easydict/Swift/Service/CodexCLI/CodexCLIService.swift)
- [Easydict/Swift/Service/CodexCLI/CodexReasoningEffort.swift](Easydict/Swift/Service/CodexCLI/CodexReasoningEffort.swift)
- [Easydict/Swift/Service/CodexCLI/codex-cli-architecture.svg](Easydict/Swift/Service/CodexCLI/codex-cli-architecture.svg)
- [Easydict/Swift/Service/CodexCLI/codex-cli-overview.html](Easydict/Swift/Service/CodexCLI/codex-cli-overview.html)
- [Easydict/Swift/Service/DeepSeek/DeepSeekService.swift](Easydict/Swift/Service/DeepSeek/DeepSeekService.swift)
- [Easydict/Swift/Service/GitHub Models/GitHubService.swift](Easydict/Swift/Service/GitHub Models/GitHubService.swift)
- [Easydict/Swift/Service/OpenAI/StreamService+AsyncStream.swift](Easydict/Swift/Service/OpenAI/StreamService+AsyncStream.swift)
- [Easydict/Swift/Service/OpenAI/StreamService+UpdateResult.swift](Easydict/Swift/Service/OpenAI/StreamService+UpdateResult.swift)
- [Easydict/Swift/Service/OpenAI/StreamService.swift](Easydict/Swift/Service/OpenAI/StreamService.swift)
- [Easydict/Swift/View/SettingView/Tabs/ServiceConfigurationView/ClaudeCodeServiceConfigurationView.swift](Easydict/Swift/View/SettingView/Tabs/ServiceConfigurationView/ClaudeCodeServiceConfigurationView.swift)
- [Easydict/Swift/View/SettingView/Tabs/ServiceConfigurationView/CodexCLIServiceConfigurationView.swift](Easydict/Swift/View/SettingView/Tabs/ServiceConfigurationView/CodexCLIServiceConfigurationView.swift)
- [EasydictTests/Service/ClaudeCode/ClaudeCodeCLIRunnerTests.swift](EasydictTests/Service/ClaudeCode/ClaudeCodeCLIRunnerTests.swift)
- [EasydictTests/Service/ClaudeCode/README.md](EasydictTests/Service/ClaudeCode/README.md)
- [EasydictTests/Service/CodexCLI/CodexCLIRunnerTests.swift](EasydictTests/Service/CodexCLI/CodexCLIRunnerTests.swift)
- [EasydictTests/Service/CodexCLI/CodexCLIServiceTests.swift](EasydictTests/Service/CodexCLI/CodexCLIServiceTests.swift)
- [EasydictTests/Service/CodexCLI/codex-cli-architecture.svg](EasydictTests/Service/CodexCLI/codex-cli-architecture.svg)
- [EasydictTests/Service/CodexCLI/codex-cli-overview.md](EasydictTests/Service/CodexCLI/codex-cli-overview.md)

</details>



This document details the error handling system in Easydict, covering the centralized error architecture, stream-specific error suppression logic, and the integration of CLI-based agent services. The system is designed to provide granular error feedback while maintaining a smooth user experience through partial result recovery and automatic retries.

## Error Type Architecture

Easydict uses a centralized error handling approach through the `QueryError` class (exposed as `EZQueryError` in Objective-C). It encapsulates various failure modes from network timeouts to API-specific authentication issues.

### QueryError Hierarchy

The `QueryError` class inherits from `NSError` and implements `LocalizedError`. It categorizes failures into distinct types to drive UI behavior (e.g., showing a "Set API Key" button vs. a "Retry" button).

| Error Type | Description | Source |
| :--- | :--- | :--- |
| `api` | General API response error (non-200 status or error field in JSON). | [Easydict/Swift/Model/Error/QueryError.swift:51-52]() |
| `missingSecretKey` | Required API key is missing from configuration. | [Easydict/Swift/Model/Error/QueryError.swift:65-66]() |
| `noResult` | The service returned a successful response but no translated content. | [Easydict/Swift/Model/Error/QueryError.swift:68-69]() |
| `parameter` | Invalid request parameters (e.g., empty text or invalid endpoint URL). | [Easydict/Swift/Model/Error/QueryError.swift:54-55]() |
| `quotaExceeded` | API rate limits or usage balance exhausted. | [Easydict/Swift/Service/ClaudeCode/ClaudeCodeError.swift:19-19]() |

Sources: [Easydict/Swift/Model/Error/QueryError.swift:45-81](), [Easydict/Swift/Service/ClaudeCode/ClaudeCodeError.swift:13-24]()

## StreamService Error Handling

The `StreamService` base class provides sophisticated error management for AI services. It must balance reporting network failures against preserving partial streaming results already visible to the user.

### Error Suppression Logic (`shouldIgnoreCompletionError`)

When a stream terminates with an error, the system evaluates if it should "ignore" the error to keep the partial translation. This is handled by `shouldIgnoreCompletionError`.

**Criteria for ignoring an error:**
1. **Content Length:** If the already-received text is at least 8 characters long, the error is often suppressed to avoid clearing the user's view. [Easydict/Swift/Service/OpenAI/StreamService+UpdateResult.swift:171-172]()
2. **Context Matching:** Errors related to "Content-Type" mismatches or specific network noise (e.g., `text/plain` vs `application/json` during stream end) are ignored if content exists. [Easydict/Swift/Service/OpenAI/StreamService+UpdateResult.swift:184-185]()
3. **Cancellation:** If the user cancels the request, the error is suppressed to prevent an "Error" state from flashing after the user purposefully stopped the query. [Easydict/Swift/Service/OpenAI/StreamService+UpdateResult.swift:97-98]()

Sources: [Easydict/Swift/Service/OpenAI/StreamService+UpdateResult.swift:90-111](), [Easydict/Swift/Service/OpenAI/StreamService+UpdateResult.swift:160-185]()

### Atomic Result Updates

To prevent race conditions where a throttled UI update might overwrite a final error state, `StreamService` uses an `updateResultLock`.

```mermaid
sequenceDiagram
    participant S as StreamService
    participant L as updateResultLock
    participant R as QueryResult
    
    S->>L: lock()
    Note over S, L: Inside updateResultText()
    S->>S: Check targetGeneration == resultGeneration
    alt isStreamFinished == true
        S->>S: classifiedQueryError(from: error)
        S->>R: Update error property
    else 
        S->>R: Set isStreamFinished = true (if error != nil)
        S->>R: Update translatedResults
    end
    S->>L: unlock()
```

Sources: [Easydict/Swift/Service/OpenAI/StreamService+UpdateResult.swift:57-75](), [Easydict/Swift/Service/OpenAI/StreamService.swift:199-199]()

## CLI Service Error Mapping

For agent-based services like `ClaudeCode` and `CodexCLI`, errors are mapped from subprocess exit codes and stderr/stdout JSON events.

### ClaudeCode and Codex Error Classification

The system parses CLI output to differentiate between installation issues and runtime API errors.

| CLI Condition | Mapped Error | Logic Location |
| :--- | :--- | :--- |
| `which <cli>` returns nil | `notInstalled` | [Easydict/Swift/Service/ClaudeCode/ClaudeCodeRunner.swift:34-51]() |
| stderr contains "not logged in" | `notLoggedIn` | [EasydictTests/Service/ClaudeCode/ClaudeCodeCLIRunnerTests.swift:53-57]() |
| stdout JSON `type: "rate_limit_event"` | `quotaExceeded` | [EasydictTests/Service/ClaudeCode/ClaudeCodeCLIRunnerTests.swift:87-95]() |
| Exit code != 0 (Unknown) | `cliError` | [EasydictTests/Service/CodexCLI/CodexCLIRunnerTests.swift:173-178]() |

### Subprocess Lifecycle Management

`ClaudeCodeService` and `CodexCLIService` manage subprocess errors by wrapping the runner's `AsyncThrowingStream`. If a task is cancelled, the runner kills the subprocess via `currentRunner.cancel()` to prevent orphaned processes from consuming system resources.

Sources: [Easydict/Swift/Service/ClaudeCode/ClaudeCodeService.swift:127-154](), [Easydict/Swift/Service/CodexCLI/CodexCLIRunner.swift:185-185]()

## Data Flow: Error Propagation

This diagram shows how a network error is transformed from a raw `Error` into a UI-ready `QueryResult`.

```mermaid
flowchart TD
    subgraph "Natural Language Space"
        E_Msg["'API Key is invalid'"]
    end

    subgraph "Code Entity Space"
        Network["URLSession / Alamofire"]
        QE["QueryError (type: .api)"]
        SS["StreamService.translateStream"]
        QR["QueryResult.error"]
        UI["ResultView (SwiftUI)"]
    end

    Network -- "Throws Error" --> SS
    SS -- "catch error" --> QE
    QE -- "QueryError.queryError(from:)" --> QR
    QR -- "ObservedObject" --> UI
    E_Msg -. "Mapped to" .-> QE
```

Sources: [Easydict/Swift/Service/OpenAI/StreamService.swift:105-111](), [Easydict/Swift/Service/OpenAI/StreamService+UpdateResult.swift:154-157]()

## Summary of Key Error Classes

| Class | Role | File |
| :--- | :--- | :--- |
| `QueryError` | Central error model with `ErrorType` enum. | [Easydict/Swift/Model/Error/QueryError.swift]() |
| `ClaudeCodeError` | Specific types for Claude CLI (Auth, Quota, Install). | [Easydict/Swift/Service/ClaudeCode/ClaudeCodeError.swift]() |
| `CodexCLIError` | Specific types for Codex CLI. | [Easydict/Swift/Service/CodexCLI/CodexCLIError.swift]() |
| `StreamService` | Implements error classification and suppression. | [Easydict/Swift/Service/OpenAI/StreamService+UpdateResult.swift]() |

Sources: [Easydict/Swift/Model/Error/QueryError.swift:14-14](), [Easydict/Swift/Service/ClaudeCode/ClaudeCodeError.swift:13-13](), [Easydict/Swift/Service/OpenAI/StreamService+UpdateResult.swift:12-12]()

---

# Page: Update System

# Update System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/codeql.yml](.github/workflows/codeql.yml)
- [Easydict/App/AppDelegate.h](Easydict/App/AppDelegate.h)
- [appcast.xml](appcast.xml)
- [release-scripts/release-easydict.sh](release-scripts/release-easydict.sh)
- [release-scripts/release-scripts-flow.svg](release-scripts/release-scripts-flow.svg)
- [release-scripts/release-scripts-overview.html](release-scripts/release-scripts-overview.html)

</details>



This document provides a technical overview of the update mechanism in Easydict. The system is designed to deliver secure, signed application updates to users via the **Sparkle** framework, supported by an automated release pipeline.

## Overview of the Update System

Easydict implements its update system using the [Sparkle](https://sparkle-project.org/) framework. The integration handles the lifecycle of checking for updates, verifying package integrity using EdDSA signatures, and performing the installation.

```mermaid
graph TD
    subgraph "Local Code Entity Space"
        ReleaseScript["release-easydict.sh"]
        AppBundle["Easydict.app"]
        AppcastXML["appcast.xml"]
    end

    subgraph "Remote Infrastructure"
        GitHubReleases["GitHub Releases (ZIP/DMG)"]
        NotaryService["Apple Notarization Service"]
    end

    ReleaseScript -->|"1. xcodebuild"| AppBundle
    ReleaseScript -->|"2. xcrun notarytool"| NotaryService
    NotaryService -->|"3. stapler"| AppBundle
    ReleaseScript -->|"4. sign_update"| AppcastXML
    ReleaseScript -->|"5. Uploads"| GitHubReleases
    
    AppcastXML -.->|"References"| GitHubReleases
```
**Update Infrastructure Data Flow**

Sources: [release-scripts/release-easydict.sh:1-35](), [appcast.xml:1-61]()

## Appcast Structure and Beta Channel

The `appcast.xml` file is an RSS 2.0 feed with Sparkle extensions that serves as the source of truth for available versions. 

### Key Metadata Fields
Each `<item>` in the appcast represents a release:
- `sparkle:version`: The internal build number (e.g., `63`) [[appcast.xml:9-9]()].
- `sparkle:shortVersionString`: The user-facing version (e.g., `2.21.0`) [[appcast.xml:10-10]()].
- `sparkle:channel`: If set to `beta`, only users opted into the beta channel will receive the update [[appcast.xml:7-7]()].
- `sparkle:edSignature`: The EdDSA signature used to verify the update package [[appcast.xml:13-13]()].

### Beta Channel Implementation
Easydict uses a specific Sparkle channel for pre-release testing. In the release script, the default channel is set via `RELEASE_SPARKLE_CHANNEL` (defaults to `beta`) [[release-scripts/release-easydict.sh:28-28]()].

Sources: [appcast.xml:5-14](), [release-scripts/release-easydict.sh:28-28]()

## Automated Release Pipeline

The file `release-easydict.sh` automates the generation of update artifacts. It ensures that every distributed binary is properly signed and notarized by Apple.

### Pipeline Stages
1. **Pre-check**: Validates environment tools like `xcodebuild`, `sign_update`, and `create-dmg` [[release-scripts/release-easydict.sh:36-121]()].
2. **Build & Sign**: Executes `xcodebuild` with the `Release` configuration [[release-scripts/release-easydict.sh:8-8]()].
3. **Notarization**: Uses `xcrun notarytool` to submit the app to Apple's notary service [[release-scripts/release-easydict.sh:155-171]()].
4. **Stapling**: Attaches the notarization ticket to the app bundle using `stapler` [[release-scripts/release-easydict.sh:182-182]()].
5. **Sparkle Integration**: 
    - Generates a ZIP archive of the app [[release-scripts/release-easydict.sh:33-33]()].
    - Runs Sparkle's `sign_update` tool to generate the `sparkle:edSignature` [[release-scripts/release-easydict.sh:64-96]()].
    - Updates `appcast.xml` with the new version, download URL, and signature.

```mermaid
sequenceDiagram
    participant Script as release-easydict.sh
    participant Xcode as xcodebuild
    participant Apple as Apple Notary Service
    participant Sparkle as sign_update (Sparkle Bin)
    participant XML as appcast.xml

    Script->>Xcode: Build Release Target
    Xcode-->>Script: Easydict.app
    Script->>Apple: Submit for Notarization (notarytool)
    Apple-->>Script: Success Ticket
    Script->>Script: stapler staple Easydict.app
    Script->>Sparkle: Sign Easydict.zip
    Sparkle-->>Script: EdDSA Signature
    Script->>XML: Append new <item> with Signature
```
**Release Automation Sequence**

Sources: [release-scripts/release-easydict.sh:1-210](), [release-scripts/release-scripts-overview.html:178-184]()

## Security and Verification

### EdDSA Signatures
Easydict utilizes EdDSA signatures for package verification. The public key is embedded in the application's `Info.plist`, while the `release-easydict.sh` script uses the private key via the `sign_update` tool to generate the `sparkle:edSignature` attribute in the appcast [[appcast.xml:13-13]()].

### Apple Notarization
To satisfy macOS Gatekeeper requirements, the release script performs full notarization.
- **Profile**: Uses a `notarytool` profile (default: `easydict-release`) [[release-scripts/release-easydict.sh:23-23]()].
- **Keychain**: Credentials are securely stored in the login keychain [[release-scripts/release-easydict.sh:24-24]()].
- **Proxy Handling**: The script includes a `NOTARYTOOL_PROXY_MODE` (default: `clean-env`) to ensure network requests to Apple's servers bypass certain environment proxies that might interfere with the upload [[release-scripts/release-easydict.sh:25-25](), [release-scripts/release-easydict.sh:155-171]()].

### Minimum System Version
The system enforces compatibility by checking the `sparkle:minimumSystemVersion` attribute (currently `13.0` for recent versions) [[appcast.xml:12-12]()].

Sources: [appcast.xml:12-13](), [release-scripts/release-easydict.sh:23-27](), [release-scripts/release-easydict.sh:155-171]()

## CI/CD Integration

While the primary release script is intended for local execution by maintainers, the project uses GitHub Actions (`codeql.yml`) to ensure code quality and security scanning on every push to `main` and `dev` branches [[.github/workflows/codeql.yml:14-18]()]. This ensures that the code being packaged for update is analyzed for vulnerabilities.

Sources: [.github/workflows/codeql.yml:12-30]()

---

# Page: Localization

# Localization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Easydict/App/Info-debug.plist](Easydict/App/Info-debug.plist)
- [Easydict/App/Info.plist](Easydict/App/Info.plist)
- [Easydict/App/InfoPlist.xcstrings](Easydict/App/InfoPlist.xcstrings)
- [Easydict/App/Localizable.xcstrings](Easydict/App/Localizable.xcstrings)
- [Easydict/Swift/Feature/Configuration/Defaults.Keys+Extension.swift](Easydict/Swift/Feature/Configuration/Defaults.Keys+Extension.swift)
- [Easydict/Swift/Feature/Configuration/MyConfiguration.swift](Easydict/Swift/Feature/Configuration/MyConfiguration.swift)
- [Easydict/Swift/Feature/Localization/I18nHelper.swift](Easydict/Swift/Feature/Localization/I18nHelper.swift)
- [Easydict/Swift/Feature/Localization/LanguageState.swift](Easydict/Swift/Feature/Localization/LanguageState.swift)
- [Easydict/Swift/Service/Ali/AliTranslateType.swift](Easydict/Swift/Service/Ali/AliTranslateType.swift)
- [Easydict/Swift/Service/Youdao/YoudaoService.swift](Easydict/Swift/Service/Youdao/YoudaoService.swift)
- [Easydict/Swift/View/SettingView/Tabs/TabView/AdvancedTab.swift](Easydict/Swift/View/SettingView/Tabs/TabView/AdvancedTab.swift)
- [Easydict/Swift/View/SettingView/Tabs/TabView/GeneralTab.swift](Easydict/Swift/View/SettingView/Tabs/TabView/GeneralTab.swift)
- [Easydict/objc/Service/AudioPlayer/EZAudioPlayer.m](Easydict/objc/Service/AudioPlayer/EZAudioPlayer.m)
- [Easydict/objc/Service/Language/EZLanguageManager.h](Easydict/objc/Service/Language/EZLanguageManager.h)
- [Easydict/objc/Service/Language/EZLanguageManager.m](Easydict/objc/Service/Language/EZLanguageManager.m)
- [Easydict/objc/ViewController/Cell/EZSelectLanguageCell.m](Easydict/objc/ViewController/Cell/EZSelectLanguageCell.m)
- [Easydict/objc/ViewController/View/CustomButton/LanguageButton/EZDetectLanguageButton.m](Easydict/objc/ViewController/View/CustomButton/LanguageButton/EZDetectLanguageButton.m)
- [Easydict/objc/ViewController/View/CustomButton/LanguageButton/EZSelectLanguageButton.m](Easydict/objc/ViewController/View/CustomButton/LanguageButton/EZSelectLanguageButton.m)
- [Easydict/objc/ViewController/View/PopUpButton/EZPopUpButton.m](Easydict/objc/ViewController/View/PopUpButton/EZPopUpButton.m)
- [Easydict/objc/ViewController/Window/BaseQueryWindow/EZBaseQueryViewController.m](Easydict/objc/ViewController/Window/BaseQueryWindow/EZBaseQueryViewController.m)
- [Easydict/objc/ViewController/Window/WindowManager/EZWindowManager.m](Easydict/objc/ViewController/Window/WindowManager/EZWindowManager.m)

</details>



This document describes the localization system in Easydict, detailing how the application supports multiple languages and how contributors can add new translations. It covers the architecture of the localization system, language handling, and the translation contribution workflow.

## Overview

Easydict uses Xcode's String Catalog feature to manage translations, which was introduced in Xcode 15. This system provides a streamlined way to manage localized strings in the application, replacing the traditional `.strings` files approach.

Currently, Easydict supports the following languages:
- English (en)
- Simplified Chinese (zh-Hans)
- Traditional Chinese (zh-Hant)
- Slovak (sk)
- Japanese (ja)

```mermaid
graph LR
    subgraph "Languages"
        EN["English (en)"]
        ZH_HANS["Simplified Chinese (zh-Hans)"]
        ZH_HANT["Traditional Chinese (zh-Hant)"]
        SK["Slovak (sk)"]
        JA["Japanese (ja)"]
    end
    
    subgraph "Localization Files"
        LC["Localizable.xcstrings"]
        IP["InfoPlist.xcstrings"]
    end
    
    EN --> LC
    ZH_HANS --> LC
    ZH_HANT --> LC
    SK --> LC
    JA --> LC
    
    EN --> IP
    ZH_HANS --> IP
    ZH_HANT --> IP
    SK --> IP
    JA --> IP
```

Sources: [Easydict/Swift/Feature/Localization/LanguageState.swift:18-24](), [Easydict/App/Localizable.xcstrings:1-30](), [Easydict/App/InfoPlist.xcstrings:1-38]()

## Localization Architecture

The localization system in Easydict is built around the following key components:

1. **String Catalogs** - Central repositories for all user-facing text and metadata.
2. **Language State** - Manages the app's current language selection and preferences.
3. **EZLanguageManager** - Handles language detection, preferred system languages, and mappings for translation services.
4. **I18n Helper** - Facilitates text localization at runtime by managing bundles.

```mermaid
classDiagram
    class LanguageState {
        +enum LanguageType
        +AppStorage language
        +didSet notifyObservers()
    }
    
    class EZLanguageManager {
        +shared()
        +systemPreferredTwoLanguages
        +detectedLanguage(for: String)
    }
    
    class I18nHelper {
        +shared: I18nHelper
        +localizedBundle: Bundle
        +localizeCode: String
        +languageType: LanguageType
    }
    
    class StringCatalogs {
        +Localizable.xcstrings
        +InfoPlist.xcstrings
    }
    
    LanguageState --> I18nHelper: uses for initial state
    I18nHelper --> StringCatalogs: reads from
    EZLanguageManager --> LanguageState: provides defaults
```

Sources: [Easydict/Swift/Feature/Localization/LanguageState.swift:17-51](), [Easydict/Swift/Feature/Localization/I18nHelper.swift:9-26](), [Easydict/objc/Service/Language/EZLanguageManager.h:9-25]()

### String Catalogs

Easydict uses two primary String Catalog files to manage localized text:

1. **Localizable.xcstrings** - Contains general application strings, including UI labels like "Add to favorites" or "Advanced". [Easydict/App/Localizable.xcstrings:35-103]()
2. **InfoPlist.xcstrings** - Contains localized strings for the app's Info.plist, such as `CFBundleDisplayName` and privacy descriptions like `NSAppleEventsUsageDescription`. [Easydict/App/InfoPlist.xcstrings:4-111]()

Each string in these catalogs is associated with a key and translations for all supported languages. The catalogs support state tracking (e.g., "translated", "new"). [Easydict/App/Localizable.xcstrings:5-30]()

### Language Management

The `LanguageState` class manages the current language selection using `@AppStorage` for persistence. [Easydict/Swift/Feature/Localization/LanguageState.swift:43-46]()

```mermaid
flowchart TD
    A["App Start"] --> B["I18nHelper.shared.localizeCode"]
    B --> C["LanguageState init"]
    C --> D["Check AppStorage 'LanguagePreferenceLocalKey'"]
    D --> E{"Value exists?"}
    E -- "No" --> F["Default to I18nHelper code or zh-Hans"]
    E -- "Yes" --> G["Load saved LanguageType"]
    G --> H["Post .languagePreferenceChanged notification"]
    F --> H
    H --> I["GeneralTab Picker reflects selection"]
```

The `GeneralTab` settings view provides a `Picker` for users to manually switch between English, Chinese (Simplified/Traditional), Slovak, and Japanese. [Easydict/Swift/View/SettingView/Tabs/TabView/GeneralTab.swift:123-128]()

Sources: [Easydict/Swift/Feature/Localization/LanguageState.swift:43-51](), [Easydict/Swift/View/SettingView/Tabs/TabView/GeneralTab.swift:123-128]()

## Language Detection and Fallback

Easydict determines the language to use based on a hierarchy of preferences and system settings:

1. **User Preference**: Checked via `LanguageState` stored in `UserDefaults`. [Easydict/Swift/Feature/Localization/LanguageState.swift:43]()
2. **System Locale**: The `Locale.languageType` extension attempts to match the system's `languageCode`, `script`, and `region` to a supported `LanguageType`. [Easydict/Swift/Feature/Localization/LanguageState.swift:54-82]()
3. **Preferred Languages**: `EZLanguageManager` identifies the top two system-preferred languages to initialize default "First" and "Second" translation languages. [Easydict/Swift/Feature/Configuration/Defaults.Keys+Extension.swift:26-33]()

### Language Detect Optimize
Users can configure the engine used for language detection (None, Baidu, or Google) in the General settings tab. [Easydict/Swift/View/SettingView/Tabs/TabView/GeneralTab.swift:47-55]()

Sources: [Easydict/Swift/Feature/Localization/LanguageState.swift:54-82](), [Easydict/Swift/View/SettingView/Tabs/TabView/GeneralTab.swift:47-55](), [Easydict/objc/Service/Language/EZLanguageManager.m:1-50]()

## UI Integration

The localization system is integrated into the UI through several mechanisms:

*   **SwiftUI Forms**: Use localized string keys directly in `Text`, `Toggle`, and `Picker` components. [Easydict/Swift/View/SettingView/Tabs/TabView/AdvancedTab.swift:28-43]()
*   **Objective-C Controllers**: `EZBaseQueryViewController` and `EZWindowManager` interact with `MyConfiguration` and `EZLanguageManager` to handle dynamic UI updates. [Easydict/objc/ViewController/Window/BaseQueryWindow/EZBaseQueryViewController.m:138-148]()
*   **Language Buttons**: `EZSelectLanguageButton` and `EZDetectLanguageButton` display localized language names and handle user selection in the query window. [Easydict/objc/ViewController/View/CustomButton/LanguageButton/EZDetectLanguageButton.m:1-50]()

```mermaid
sequenceDiagram
    participant User
    participant Picker as GeneralTab.Picker
    participant LS as LanguageState
    participant NC as NotificationCenter
    participant UI as EZBaseQueryViewController
    
    User->>Picker: Selects "日本語"
    Picker->>LS: Set language = .japanese
    LS->>NC: post .languagePreferenceChanged
    NC->>UI: handle language change
    UI->>UI: Reload TableView/Labels
```

Sources: [Easydict/Swift/View/SettingView/Tabs/TabView/GeneralTab.swift:123-128](), [Easydict/objc/ViewController/Window/BaseQueryWindow/EZBaseQueryViewController.m:184-194]()

## Technical Implementation Details

### 1. I18nHelper Bundle Management
The `I18nHelper` provides the correct `Bundle` for localized resources by looking up the `.lproj` directory corresponding to the current language code.

```swift
var localizedBundle: Bundle {
    guard let path = Bundle.main.path(forResource: localizeCode, ofType: "lproj"),
          let bundle = Bundle(path: path) else {
        return .main
    }
    return bundle
}
```
Sources: [Easydict/Swift/Feature/Localization/I18nHelper.swift:19-26]()

### 2. Default Language Initialization
On first launch, Easydict uses `EZLanguageManager` to set the `firstLanguage` and `secondLanguage` defaults based on the user's macOS system preferences.

```swift
static let firstLanguage = Key<Language>(
    "EZConfiguration_kFirstLanguageKey",
    default: EZLanguageManager.shared().systemPreferredTwoLanguages[0]
)
```
Sources: [Easydict/Swift/Feature/Configuration/Defaults.Keys+Extension.swift:26-29]()

### 3. Audio and TTS Localization
The `EZAudioPlayer` handles localized text-to-speech. It allows prioritizing specific services (like Youdao for English words) regardless of the global TTS setting. [Easydict/objc/Service/AudioPlayer/EZAudioPlayer.m:123-135](), [Easydict/Swift/Feature/Configuration/Defaults.Keys+Extension.swift:77-80]()

Sources: [Easydict/objc/Service/AudioPlayer/EZAudioPlayer.m:199-218](), [Easydict/Swift/Feature/Configuration/MyConfiguration.swift:84-86]()

## Adding a New Language

To add a new language:
1.  **Update `LanguageState.swift`**: Add a new case to `LanguageType` enum and provide its display name. [Easydict/Swift/Feature/Localization/LanguageState.swift:18-41]()
2.  **Translate Strings**: Open `Localizable.xcstrings` and `InfoPlist.xcstrings` in Xcode and add the new language translation for all keys. [Easydict/App/Localizable.xcstrings:1-103]()
3.  **Verify Service Support**: Ensure the new language is mapped correctly in service-specific files (e.g., `AliTranslateType.swift` or `YoudaoService.swift`). [Easydict/Swift/Service/Ali/AliTranslateType.swift:1-20]()

Sources: [Easydict/Swift/Feature/Localization/LanguageState.swift:18-41](), [Easydict/App/Localizable.xcstrings:1-103]()

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Easydict/App/AppDelegate.m](Easydict/App/AppDelegate.m)
- [Easydict/App/Easydict-Bridging-Header.h](Easydict/App/Easydict-Bridging-Header.h)
- [Easydict/App/Localizable.xcstrings](Easydict/App/Localizable.xcstrings)
- [Easydict/App/PrefixHeader.pch](Easydict/App/PrefixHeader.pch)
- [Easydict/Swift/Feature/Configuration/Defaults.Keys+Extension.swift](Easydict/Swift/Feature/Configuration/Defaults.Keys+Extension.swift)
- [Easydict/Swift/Feature/Configuration/MyConfiguration.swift](Easydict/Swift/Feature/Configuration/MyConfiguration.swift)
- [Easydict/Swift/Feature/HTTPServer/QueryService+Extension/QueryService+Request.swift](Easydict/Swift/Feature/HTTPServer/QueryService+Extension/QueryService+Request.swift)
- [Easydict/Swift/Feature/HTTPServer/QueryService+Extension/StreamService+Request.swift](Easydict/Swift/Feature/HTTPServer/QueryService+Extension/StreamService+Request.swift)
- [Easydict/Swift/Service/DeepSeek/DeepSeekService.swift](Easydict/Swift/Service/DeepSeek/DeepSeekService.swift)
- [Easydict/Swift/Service/Dictionary/MDict/MDictDictionary.swift](Easydict/Swift/Service/Dictionary/MDict/MDictDictionary.swift)
- [Easydict/Swift/Service/Dictionary/MDict/MDictReader/MDictBinary.swift](Easydict/Swift/Service/Dictionary/MDict/MDictReader/MDictBinary.swift)
- [Easydict/Swift/Service/Dictionary/MDict/MDictReader/MDictHeaderParser.swift](Easydict/Swift/Service/Dictionary/MDict/MDictReader/MDictHeaderParser.swift)
- [Easydict/Swift/Service/Dictionary/MDict/MDictReader/MDictKeyBlocks.swift](Easydict/Swift/Service/Dictionary/MDict/MDictReader/MDictKeyBlocks.swift)
- [Easydict/Swift/Service/Dictionary/MDict/MDictReader/MDictKeyIndex.swift](Easydict/Swift/Service/Dictionary/MDict/MDictReader/MDictKeyIndex.swift)
- [Easydict/Swift/Service/Dictionary/MDict/MDictReader/MDictMetadataCache.swift](Easydict/Swift/Service/Dictionary/MDict/MDictReader/MDictMetadataCache.swift)
- [Easydict/Swift/Service/Dictionary/MDict/MDictReader/MDictRIPEMD128.swift](Easydict/Swift/Service/Dictionary/MDict/MDictReader/MDictRIPEMD128.swift)
- [Easydict/Swift/Service/Dictionary/MDict/MDictReader/MDictReader.swift](Easydict/Swift/Service/Dictionary/MDict/MDictReader/MDictReader.swift)
- [Easydict/Swift/Service/Dictionary/MDict/MDictReader/MDictRecords.swift](Easydict/Swift/Service/Dictionary/MDict/MDictReader/MDictRecords.swift)
- [Easydict/Swift/Service/Dictionary/MDict/MDictReader/mdict-reader-architecture.svg](Easydict/Swift/Service/Dictionary/MDict/MDictReader/mdict-reader-architecture.svg)
- [Easydict/Swift/Service/Dictionary/MDict/MDictReader/mdict-reader-overview.md](Easydict/Swift/Service/Dictionary/MDict/MDictReader/mdict-reader-overview.md)
- [Easydict/Swift/Service/Dictionary/MDict/MDictSearchIndex.swift](Easydict/Swift/Service/Dictionary/MDict/MDictSearchIndex.swift)
- [Easydict/Swift/Service/Dictionary/MDict/mdict-architecture.svg](Easydict/Swift/Service/Dictionary/MDict/mdict-architecture.svg)
- [Easydict/Swift/Service/GitHub Models/GitHubService.swift](Easydict/Swift/Service/GitHub Models/GitHubService.swift)
- [Easydict/Swift/Service/Model/QueryServiceFactory.swift](Easydict/Swift/Service/Model/QueryServiceFactory.swift)
- [Easydict/Swift/Service/OpenAI/StreamService+AsyncStream.swift](Easydict/Swift/Service/OpenAI/StreamService+AsyncStream.swift)
- [Easydict/Swift/Service/OpenAI/StreamService+UpdateResult.swift](Easydict/Swift/Service/OpenAI/StreamService+UpdateResult.swift)
- [Easydict/Swift/Service/OpenAI/StreamService.swift](Easydict/Swift/Service/OpenAI/StreamService.swift)
- [Easydict/Swift/Service/Youdao/YoudaoService.swift](Easydict/Swift/Service/Youdao/YoudaoService.swift)
- [Easydict/Swift/Utility/Extensions/String/String+Convenience.swift](Easydict/Swift/Utility/Extensions/String/String+Convenience.swift)
- [Easydict/Swift/View/SettingView/Tabs/TabView/AdvancedTab.swift](Easydict/Swift/View/SettingView/Tabs/TabView/AdvancedTab.swift)
- [Easydict/Swift/View/SettingView/Tabs/TabView/GeneralTab.swift](Easydict/Swift/View/SettingView/Tabs/TabView/GeneralTab.swift)
- [Easydict/objc/Libraries/CoolToast/EZToast.m](Easydict/objc/Libraries/CoolToast/EZToast.m)
- [Easydict/objc/Service/AudioPlayer/EZAudioPlayer.m](Easydict/objc/Service/AudioPlayer/EZAudioPlayer.m)
- [Easydict/objc/Service/Model/EZEnumTypes.h](Easydict/objc/Service/Model/EZEnumTypes.h)
- [Easydict/objc/Service/Model/EZEnumTypes.m](Easydict/objc/Service/Model/EZEnumTypes.m)
- [Easydict/objc/ViewController/Window/BaseQueryWindow/EZBaseQueryViewController.m](Easydict/objc/ViewController/Window/BaseQueryWindow/EZBaseQueryViewController.m)
- [Easydict/objc/ViewController/Window/WindowManager/EZWindowManager.m](Easydict/objc/ViewController/Window/WindowManager/EZWindowManager.m)
- [EasydictTests/Service/MDictReaderTests.swift](EasydictTests/Service/MDictReaderTests.swift)
- [MIGRATION_PROGRESS.md](MIGRATION_PROGRESS.md)
- [README.md](README.md)
- [README_ZH.md](README_ZH.md)
- [docs/en/GUIDE.md](docs/en/GUIDE.md)
- [docs/zh/GUIDE.md](docs/zh/GUIDE.md)

</details>



This page provides definitions for codebase-specific terms, jargon, and domain concepts used throughout the Easydict project. It serves as a technical reference for onboarding engineers to understand the nomenclature used in both the Objective-C and Swift layers of the application.

## Core Concepts

### Query Lifecycle
The end-to-end process of taking user input (text or image), detecting the language, routing it to multiple translation services, and rendering the results in a unified UI.

*   **QueryModel**: A central data object that holds the state of a single query, including the input text, detected source language, target language, and query results [Easydict/objc/ViewController/Window/BaseQueryWindow/EZBaseQueryViewController.m:139-143]().
*   **DetectManager**: Responsible for automatic language recognition of the input text before dispatching queries [Easydict/objc/ViewController/Window/BaseQueryWindow/EZBaseQueryViewController.m:142]().
*   **QueryService**: The base class for all translation and dictionary providers. Subclasses implement specific API logic (e.g., `GoogleService`, `DeepLService`) [Easydict/Swift/Service/OpenAI/StreamService.swift:19-20]().

### Window Types (`EZWindowType`)
Easydict utilizes a multi-window architecture managed by `EZWindowManager` [Easydict/objc/ViewController/Window/WindowManager/EZWindowManager.m:35-47]().

| Term | Description | Code Entity |
| :--- | :--- | :--- |
| **Main Window** | The standard centered window for manual input queries. | `EZMainQueryWindow` |
| **Mini Window** | A compact window usually triggered by mouse selection. | `EZMiniQueryWindow` |
| **Fixed Window** | A window that can be pinned to a specific screen location. | `EZFixedQueryWindow` |
| **Pop Button** | A small floating icon that appears near selected text to trigger a query. | `EZPopButtonWindow` |

Sources: [Easydict/objc/ViewController/Window/WindowManager/EZWindowManager.m:200-223](), [Easydict/objc/ViewController/Window/BaseQueryWindow/EZBaseQueryViewController.m:97-110]()

## Translation & AI Jargon

### Streaming (`StreamService`)
Refers to the real-time incremental delivery of translation results, primarily used by LLM-based services (OpenAI, Gemini, etc.).

*   **Stream Service**: A specialized `QueryService` that handles `AsyncThrowingStream` for UI updates [Easydict/Swift/Service/OpenAI/StreamService.swift:117-122]().
*   **Think Tag**: A specific XML-like tag (e.g., `<think>`) used by some AI models (like DeepSeek) to separate reasoning from the final answer. The system can optionally hide this content [Easydict/Swift/Service/OpenAI/StreamService.swift:205-206]().
*   **Throttling**: The mechanism used to limit UI refresh frequency during high-speed streaming to prevent main-thread lag [Easydict/Swift/Service/OpenAI/StreamService+UpdateResult.swift:30-37]().

### Service Status
*   **ServiceUsageStatus**: Indicates if a service is enabled, disabled, or requires an API key [Easydict/Swift/Service/OpenAI/StreamService.swift:84-86]().
*   **QueryError**: A unified error type used to categorize network failures, API limit reaches, or empty results across different providers [Easydict/Swift/Service/OpenAI/StreamService+UpdateResult.swift:108-110]().

## Dictionary Domain (MDict)

### MDX/MDD Files
Standard formats for offline dictionaries. 
*   **MDX**: Contains the keyword index and the text/HTML definitions [Easydict/Swift/Service/Dictionary/MDict/MDictDictionary.swift:23-27]().
*   **MDD**: Resource files containing images, audio, or stylesheets associated with an MDX [Easydict/Swift/Service/Dictionary/MDict/MDictDictionary.swift:97-98]().

### Internal MDict Components
*   **MDictReader**: The binary parser that handles decompression (Zlib, LZO) and block-based reading of dictionary files [Easydict/Swift/Service/Dictionary/MDict/MDictReader/MDictReader.swift]().
*   **Key Index**: A sorted index used for fast binary search of headwords within the MDX file [Easydict/Swift/Service/Dictionary/MDict/MDictDictionary.swift:144]().
*   **Keyword Link (`@@@LINK=`)**: A redirection mechanism where one headword points to the definition of another [Easydict/Swift/Service/Dictionary/MDict/MDictDictionary.swift:66-74]().
*   **Data URI Budget**: A memory management strategy to convert MDD binary resources into base64 Data URIs for injection into the UI's `WKWebView` without exceeding memory limits [Easydict/Swift/Service/Dictionary/MDict/MDictDictionary.swift:11-14]().

## System Architecture Diagrams

### Translation Request Flow
This diagram bridges the user trigger (Natural Language Space) to the service implementation (Code Entity Space).

```mermaid
graph TD
    subgraph "User Interface Space"
        A["User Selects Text"] -- "⌥ + D" --> B["EZEventMonitor"]
        C["User Inputs Text"] -- "Enter" --> D["EZQueryView"]
    end

    subgraph "Logic Controller (Code Entity Space)"
        B --> E["EZWindowManager"]
        D --> F["EZBaseQueryViewController"]
        E --> F
        F --> G["EZDetectManager (Language Detection)"]
        G --> H["QueryServiceFactory"]
    end

    subgraph "Service Providers"
        H --> I["EZStreamService (AI/LLM)"]
        H --> J["MDictService (Offline)"]
        H --> K["AppleTranslateService"]
    end

    I --> L["AsyncThrowingStream"]
    L --> F
    J --> M["MDictReader (Binary Parser)"]
    M --> F
```
Sources: [Easydict/objc/ViewController/Window/WindowManager/EZWindowManager.m:92-121](), [Easydict/objc/ViewController/Window/BaseQueryWindow/EZBaseQueryViewController.m:138-148](), [Easydict/Swift/Service/OpenAI/StreamService.swift:130-138]()

### MDict Resource Resolution
How raw dictionary data is transformed into renderable HTML.

```mermaid
graph LR
    subgraph "Storage"
        MDX[".mdx File"]
        MDD[".mdd File"]
    end

    subgraph "MDictDictionary (Swift Entity)"
        P["MDictReader"]
        L["lookup(word)"]
        R["lookupResource(key)"]
    end

    subgraph "Rendering Pipeline"
        HTML["Raw HTML Definition"]
        URI["Data URI Conversion"]
        Final["DictionaryHTMLRenderer"]
    end

    MDX --> P
    P --> L
    L --> HTML
    MDD --> R
    R --> URI
    HTML & URI --> Final
    Final --> WV["WKWebView (UI)"]
```
Sources: [Easydict/Swift/Service/Dictionary/MDict/MDictDictionary.swift:23-38](), [Easydict/Swift/Service/Dictionary/MDict/MDictDictionary.swift:79-95](), [Easydict/Swift/Service/Dictionary/MDict/MDictDictionary.swift:98-111]()

## Abbreviations

| Abbreviation | Full Term | Context |
| :--- | :--- | :--- |
| **TTS** | Text-to-Speech | Audio pronunciation services like Apple TTS or Youdao TTS [Easydict/Swift/View/SettingView/Tabs/TabView/AdvancedTab.swift:37-49](). |
| **OCR** | Optical Character Recognition | Extracting text from screenshots [Easydict/README.md:42](). |
| **LLM** | Large Language Model | Backend for services like OpenAI, Claude, or DeepSeek [Easydict/README.md:27](). |
| **MDX/MDD** | MDict Index / Data | Formats for offline dictionary storage [Easydict/Swift/Service/Dictionary/MDict/MDictDictionary.swift:30-33](). |
| **LZO/Zlib** | Compression Algorithms | Used within MDict files to compress data blocks [EasydictTests/Service/MDictReaderTests.swift:130-164](). |

Sources: [Easydict/Swift/View/SettingView/Tabs/TabView/AdvancedTab.swift:37-49](), [Easydict/Swift/Service/Dictionary/MDict/MDictDictionary.swift:30-33](), [EasydictTests/Service/MDictReaderTests.swift:130-164]()
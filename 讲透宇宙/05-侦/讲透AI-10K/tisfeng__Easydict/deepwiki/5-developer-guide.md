<!-- source: DeepWiki mcp.deepwiki.com · repo tisfeng/Easydict · page 5 Developer Guide · fetched 2026-11-19 -->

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


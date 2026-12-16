<!-- source: DeepWiki mcp.deepwiki.com · repo tisfeng/Easydict · page 2 Architecture · fetched 2026-11-19 -->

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


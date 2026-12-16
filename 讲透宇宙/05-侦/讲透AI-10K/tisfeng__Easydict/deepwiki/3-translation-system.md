<!-- source: DeepWiki mcp.deepwiki.com · repo tisfeng/Easydict · page 3 Translation System · fetched 2026-11-19 -->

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


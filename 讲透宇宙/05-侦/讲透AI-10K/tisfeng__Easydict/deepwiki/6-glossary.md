<!-- source: DeepWiki mcp.deepwiki.com · repo tisfeng/Easydict · page 6 Glossary · fetched 2026-11-19 -->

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
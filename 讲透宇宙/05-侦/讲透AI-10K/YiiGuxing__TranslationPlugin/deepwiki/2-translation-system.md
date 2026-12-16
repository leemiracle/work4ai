<!-- source: DeepWiki mcp.deepwiki.com · repo YiiGuxing/TranslationPlugin · page 2 Translation System · fetched 2026-11-19 -->

# Translation System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/main/kotlin/cn/yiiguxing/plugin/translate/TranslationBundle.kt](src/main/kotlin/cn/yiiguxing/plugin/translate/TranslationBundle.kt)
- [src/main/kotlin/cn/yiiguxing/plugin/translate/diagnostic/ReportException.kt](src/main/kotlin/cn/yiiguxing/plugin/translate/diagnostic/ReportException.kt)
- [src/main/kotlin/cn/yiiguxing/plugin/translate/service/TranslationUIManager.kt](src/main/kotlin/cn/yiiguxing/plugin/translate/service/TranslationUIManager.kt)
- [src/main/kotlin/cn/yiiguxing/plugin/translate/trans/AbstractTranslator.kt](src/main/kotlin/cn/yiiguxing/plugin/translate/trans/AbstractTranslator.kt)
- [src/main/kotlin/cn/yiiguxing/plugin/translate/trans/Exceptions.kt](src/main/kotlin/cn/yiiguxing/plugin/translate/trans/Exceptions.kt)
- [src/main/kotlin/cn/yiiguxing/plugin/translate/trans/Languages.kt](src/main/kotlin/cn/yiiguxing/plugin/translate/trans/Languages.kt)
- [src/main/kotlin/cn/yiiguxing/plugin/translate/trans/TranslateClient.kt](src/main/kotlin/cn/yiiguxing/plugin/translate/trans/TranslateClient.kt)
- [src/main/kotlin/cn/yiiguxing/plugin/translate/trans/TranslateService.kt](src/main/kotlin/cn/yiiguxing/plugin/translate/trans/TranslateService.kt)
- [src/main/kotlin/cn/yiiguxing/plugin/translate/trans/TranslationAttachmentFactory.kt](src/main/kotlin/cn/yiiguxing/plugin/translate/trans/TranslationAttachmentFactory.kt)
- [src/main/kotlin/cn/yiiguxing/plugin/translate/trans/Translator.kt](src/main/kotlin/cn/yiiguxing/plugin/translate/trans/Translator.kt)
- [src/main/kotlin/cn/yiiguxing/plugin/translate/ui/FixLangComponent.kt](src/main/kotlin/cn/yiiguxing/plugin/translate/ui/FixLangComponent.kt)
- [src/main/kotlin/cn/yiiguxing/plugin/translate/util/Applications.kt](src/main/kotlin/cn/yiiguxing/plugin/translate/util/Applications.kt)
- [src/main/kotlin/cn/yiiguxing/plugin/translate/util/Hex.kt](src/main/kotlin/cn/yiiguxing/plugin/translate/util/Hex.kt)
- [src/main/kotlin/cn/yiiguxing/plugin/translate/wordbook/WordBookListener.kt](src/main/kotlin/cn/yiiguxing/plugin/translate/wordbook/WordBookListener.kt)
- [src/main/kotlin/cn/yiiguxing/plugin/translate/wordbook/WordBookService.kt](src/main/kotlin/cn/yiiguxing/plugin/translate/wordbook/WordBookService.kt)
- [src/main/kotlin/cn/yiiguxing/plugin/translate/wordbook/WordBookToolWindowFactory.kt](src/main/kotlin/cn/yiiguxing/plugin/translate/wordbook/WordBookToolWindowFactory.kt)
- [src/main/kotlin/cn/yiiguxing/plugin/translate/wordbook/WordBookView.kt](src/main/kotlin/cn/yiiguxing/plugin/translate/wordbook/WordBookView.kt)
- [src/main/resources/messages/LanguageBundle.properties](src/main/resources/messages/LanguageBundle.properties)
- [src/main/resources/messages/LanguageBundle_ja.properties](src/main/resources/messages/LanguageBundle_ja.properties)
- [src/main/resources/messages/LanguageBundle_ko.properties](src/main/resources/messages/LanguageBundle_ko.properties)

</details>



The Translation System is the core component of the Translation Plugin that manages the process of translating text using various translation services. It handles translation requests, caching, error handling, and provides the backend functionality for all translation features in the plugin.

## Architecture Overview

The Translation System follows a Model-View-Presenter (MVP) pattern to separate concerns. It manages the lifecycle of translation requests from user input to display.

```mermaid
flowchart TD
    subgraph "Translation Core Space"
        TS["TranslateService (cn.yiiguxing.plugin.translate.trans)"]
        TR["Translator Interface"]
        AT["AbstractTranslator"]
        CS["CacheService"]
    end

    subgraph "UI Logic Space"
        TP["TranslationPresenter"]
        TUM["TranslationUIManager"]
    end

    subgraph "Display Space"
        TD["TranslationDialog"]
        TB["TranslationBalloon"]
    end

    TUM --> TD
    TUM --> TB
    TD --> TP
    TB --> TP
    TP --> TS
    TS --> CS
    TS --> TR
    TR <|-- AT
```

Sources:
- [src/main/kotlin/cn/yiiguxing/plugin/translate/trans/TranslateService.kt:30-31]()
- [src/main/kotlin/cn/yiiguxing/plugin/translate/trans/Translator.kt:8-31]()
- [src/main/kotlin/cn/yiiguxing/plugin/translate/trans/AbstractTranslator.kt:14-14]()
- [src/main/kotlin/cn/yiiguxing/plugin/translate/service/TranslationUIManager.kt:25-25]()

## Core Components

### TranslateService
The `TranslateService` is a project-level service that acts as the primary orchestrator for translation requests. It maintains the current active `Translator` implementation and manages a pool of listeners for concurrent requests.

- **Translator Management**: Switches between engines like Google, DeepL, or OpenAI via `setTranslator(newTranslator: TranslationEngine)` [src/main/kotlin/cn/yiiguxing/plugin/translate/trans/TranslateService.kt:50-62]().
- **Request Pipeline**: The `translate()` method checks `CacheService` before executing requests on a pooled thread [src/main/kotlin/cn/yiiguxing/plugin/translate/trans/TranslateService.kt:69-110]().
- **WordBook Integration**: Automatically checks if a translated word exists in the user's wordbook to update the `favoriteId` [src/main/kotlin/cn/yiiguxing/plugin/translate/trans/TranslateService.kt:112-121]().

### Translator Abstraction
The system uses a strict abstraction layer to support multiple engines.

- **Translator Interface**: Defines capabilities like supported languages and configuration checks [src/main/kotlin/cn/yiiguxing/plugin/translate/trans/Translator.kt:8-31]().
- **AbstractTranslator**: Implements the `translate` template method and provides standardized error handling through `checkError` [src/main/kotlin/cn/yiiguxing/plugin/translate/trans/AbstractTranslator.kt:14-58]().

For details on specific implementations, see [Translation Engines](#2.1).

## Request Pipeline and Caching

The translation pipeline ensures that duplicate requests are merged and results are cached both in memory and (optionally) on disk.

```mermaid
sequenceDiagram
    participant UI as TranslationPresenter
    participant TS as TranslateService
    participant CS as CacheService
    participant T as Translator Implementation

    UI->>TS: translate(text, src, target)
    TS->>CS: getMemoryCache(text, src, target)
    alt Cache Hit
        CS-->>TS: Translation Result
        TS-->>UI: onSuccess(translation)
    else Cache Miss
        TS->>TS: Add to listeners map
        TS->>T: doTranslate(text, src, target)
        T-->>TS: Translation Result
        TS->>CS: putMemoryCache(...)
        TS->>UI: Notify all listeners for key
    end
```

Sources:
- [src/main/kotlin/cn/yiiguxing/plugin/translate/trans/TranslateService.kt:69-110]()
- [src/main/kotlin/cn/yiiguxing/plugin/translate/trans/AbstractTranslator.kt:20-22]()

## Language Handling

The plugin uses a centralized `Lang` enum to manage over 100 supported languages and their localization keys [src/main/kotlin/cn/yiiguxing/plugin/translate/trans/Languages.kt:28-34]().

- **Localization**: Language names are resolved via `LanguageBundle.properties` [src/main/resources/messages/LanguageBundle.properties:1-135]().
- **Auto-Detection**: The `Lang.AUTO` constant is used to trigger engine-side language detection [src/main/kotlin/cn/yiiguxing/plugin/translate/trans/Languages.kt:37-37]().
- **Locale Mapping**: `AbstractTranslator` provides `defaultLangForLocale` to pick a sensible target language based on the IDE's environment [src/main/kotlin/cn/yiiguxing/plugin/translate/trans/AbstractTranslator.kt:16-18]().

## Error Handling

The system distinguishes between expected translation errors and system-level failures.

- **TranslationException**: Wraps engine-specific errors with a localized message and the translator's identity [src/main/kotlin/cn/yiiguxing/plugin/translate/trans/Exceptions.kt:5-13]().
- **Error Investigation**: If an unknown error occurs, `TranslateService.investigate()` creates a `TranslationAttachment` for diagnostic reporting [src/main/kotlin/cn/yiiguxing/plugin/translate/trans/TranslateService.kt:123-127]().
- **Common Mapping**: `AbstractTranslator.createErrorInfo()` maps standard IO and HTTP exceptions to user-friendly messages [src/main/kotlin/cn/yiiguxing/plugin/translate/trans/AbstractTranslator.kt:38-51]().

## Child Pages

- [Translation Engines](#2.1) — Details on Google, DeepL, OpenAI, and other engine implementations.
- [OpenAI Integration](#2.2) — Deep dive into LLM-based translation and custom API support.
- [Translate and Replace](#2.3) — How the system interacts with the editor to modify code.
- [Documentation Translation](#2.4) — Specialized pipeline for translating Quick Doc and inline comments.

Sources:
- [src/main/kotlin/cn/yiiguxing/plugin/translate/trans/TranslateService.kt:5-12]()
- [src/main/kotlin/cn/yiiguxing/plugin/translate/trans/Exceptions.kt:22-28]()

---


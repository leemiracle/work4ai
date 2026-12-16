# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [DESCRIPTION.md](DESCRIPTION.md)
- [FINANCIAL_CONTRIBUTORS.md](FINANCIAL_CONTRIBUTORS.md)
- [README.md](README.md)
- [gradle.properties](gradle.properties)
- [src/main/kotlin/cn/yiiguxing/plugin/translate/TranslationPlugin.kt](src/main/kotlin/cn/yiiguxing/plugin/translate/TranslationPlugin.kt)
- [src/main/kotlin/cn/yiiguxing/plugin/translate/trans/openai/OpenAiCredentials.kt](src/main/kotlin/cn/yiiguxing/plugin/translate/trans/openai/OpenAiCredentials.kt)
- [src/main/kotlin/cn/yiiguxing/plugin/translate/ui/SupportDialog.kt](src/main/kotlin/cn/yiiguxing/plugin/translate/ui/SupportDialog.kt)
- [src/main/kotlin/cn/yiiguxing/plugin/translate/util/UrlTrackingParametersProvider.kt](src/main/kotlin/cn/yiiguxing/plugin/translate/util/UrlTrackingParametersProvider.kt)
- [src/main/kotlin/cn/yiiguxing/plugin/translate/util/credential/PasswordSafeDelegate.kt](src/main/kotlin/cn/yiiguxing/plugin/translate/util/credential/PasswordSafeDelegate.kt)
- [src/main/kotlin/cn/yiiguxing/plugin/translate/util/credential/SimpleStringCredentialManager.kt](src/main/kotlin/cn/yiiguxing/plugin/translate/util/credential/SimpleStringCredentialManager.kt)
- [src/main/kotlin/cn/yiiguxing/plugin/translate/view/utils/CefStreamResourceHandler.kt](src/main/kotlin/cn/yiiguxing/plugin/translate/view/utils/CefStreamResourceHandler.kt)
- [src/main/resources/META-INF/plugin.xml](src/main/resources/META-INF/plugin.xml)
- [src/main/resources/icons/engines/ali.svg](src/main/resources/icons/engines/ali.svg)
- [src/main/resources/icons/engines/baidu.svg](src/main/resources/icons/engines/baidu.svg)
- [src/main/resources/icons/engines/baidu_dark.svg](src/main/resources/icons/engines/baidu_dark.svg)
- [src/main/resources/icons/engines/deepl.svg](src/main/resources/icons/engines/deepl.svg)
- [src/main/resources/icons/engines/deepl_dark.svg](src/main/resources/icons/engines/deepl_dark.svg)
- [src/main/resources/icons/engines/google.svg](src/main/resources/icons/engines/google.svg)
- [src/main/resources/icons/engines/microsoft.svg](src/main/resources/icons/engines/microsoft.svg)
- [src/main/resources/icons/engines/openai.svg](src/main/resources/icons/engines/openai.svg)
- [src/main/resources/icons/engines/openai_dark.svg](src/main/resources/icons/engines/openai_dark.svg)
- [src/main/resources/icons/engines/youdao.svg](src/main/resources/icons/engines/youdao.svg)

</details>



The Translation Plugin is a comprehensive tool designed for IntelliJ-based IDEs that enables real-time text translation directly within the development environment. This document provides a technical overview of the plugin's architecture, components, and interaction flow.

For installation instructions and usage details, refer to [Installation and Configuration](#1.2).

## Plugin Purpose and Features

The Translation Plugin integrates multiple translation services into JetBrains IDEs, allowing developers to translate text without switching to external applications. It supports a wide range of JetBrains products including IntelliJ IDEA, Android Studio, PyCharm, WebStorm, and others.

Key features include:

- **Multiple Translation Engines**: Google, Microsoft, DeepL, OpenAI (including compatibility with DeepSeek, Gemini, Ollama, etc.), Youdao, Baidu, and Alibaba. [DESCRIPTION.md:14-34]()
- **Text-to-Speech (TTS)**: Microsoft Edge TTS, Google TTS, and OpenAI TTS. [DESCRIPTION.md:36-41]()
- **Documentation Translation**: Supports Quick Documentation and Inline Documentation (Reader Mode). [README.md:135-140](), [CHANGELOG.md:32-32]()
- **WordBook System**: SQLite-backed system for saving and reviewing translations. [src/main/resources/META-INF/plugin.xml:33-33](), [src/main/resources/META-INF/plugin.xml:66-71]()
- **Smart Selection**: Automatic word selection, word breaks, and CamelCase/snake_case processing during "Replace with Translation". [README.md:67-69](), [README.md:126-133]()

Sources: [README.md:51-70](), [src/main/resources/META-INF/plugin.xml:1-4](), [DESCRIPTION.md:12-47]()

## Core Architecture

The Translation Plugin is built as a modular system using the IntelliJ Platform component model. The following diagram illustrates the high-level association between logical systems and their code-level entry points.

### System-to-Code Mapping
```mermaid
graph TD
    subgraph "IntelliJ Platform Layer"
        PluginXML["plugin.xml"]
    end

    subgraph "Core Services"
        Settings["cn.yiiguxing.plugin.translate.Settings"]
        States["cn.yiiguxing.plugin.translate.TranslationStates"]
        Update["cn.yiiguxing.plugin.translate.update.UpdateManager"]
    end

    subgraph "Translation System"
        TransService["DocumentationTranslationService"]
        Engines["TranslationEngine (Enum)"]
        Credentials["OpenAiCredentials / SimpleStringCredentialManager"]
    end

    subgraph "Persistence"
        WordBook["cn.yiiguxing.plugin.translate.wordbook.WordBookView"]
    end

    PluginXML --> Settings
    PluginXML --> Update
    PluginXML --> WordBook
    Settings --> Engines
    Engines --> Credentials
```
Sources: [src/main/resources/META-INF/plugin.xml:30-44](), [src/main/kotlin/cn/yiiguxing/plugin/translate/trans/openai/OpenAiCredentials.kt:11-16](), [src/main/kotlin/cn/yiiguxing/plugin/translate/util/credential/SimpleStringCredentialManager.kt:11-11]()

For more details on the component interaction, see [Plugin Architecture](#1.1).

## Translation Process Flow

The translation process follows a pipeline from UI actions to remote API requests.

```mermaid
flowchart LR
    User["User Interaction"] -->|"Triggers"| Actions["Actions (e.g., EditorTranslateAction)"]
    
    subgraph "Action Logic"
        Actions -->|"Invokes"| UI["TranslationUIManager / TranslationDialog"]
    end
    
    subgraph "Engine Pipeline"
        UI -->|"Requests"| Engine["TranslationEngine Implementation"]
        Engine -->|"Auth"| Creds["SimpleStringCredentialManager"]
        Engine -->|"Network"| Remote["Remote API (Google/OpenAI/DeepL)"]
    end
    
    Remote -->|"Result"| Engine
    Engine -->|"Update UI"| UI
    UI -->|"Optional Save"| WB["WordBookView"]
```
Sources: [src/main/resources/META-INF/plugin.xml:102-115](), [src/main/kotlin/cn/yiiguxing/plugin/translate/util/credential/SimpleStringCredentialManager.kt:17-25](), [README.md:120-124]()

## Key Components

### Translation Engines
The plugin abstracts translation providers through the `TranslationEngine` enum and underlying translator classes. It handles authentication via `SimpleStringCredentialManager` which integrates with the IDE's `PasswordSafe`. [src/main/kotlin/cn/yiiguxing/plugin/translate/util/credential/PasswordSafeDelegate.kt:12-16]().
- **OpenAI Integration**: Supports custom models (GPT-4o, etc.), custom API paths, and prompt templates. [CHANGELOG.md:72-78](), [CHANGELOG.md:108-108]()

### Documentation Translation
Integrates with the IDE's documentation pipeline by overriding `IdeDocumentationTargetProvider` and `InlineDocumentationFinder`. [src/main/resources/META-INF/plugin.xml:35-44](). It supports specific filters for languages like JavaScript and PHP. [src/main/resources/META-INF/plugin.xml:14-15]()

### WordBook System
A persistence layer for vocabulary.
- **Service**: `WordBookView` manages the lifecycle and view. [src/main/resources/META-INF/plugin.xml:33-33]()
- **UI**: Accessible via a dedicated tool window `Translation.Wordbook`. [src/main/resources/META-INF/plugin.xml:66-71]()
- **Features**: Supports "Word of the Day" startup activities and import/export functionality. [src/main/resources/META-INF/plugin.xml:77-77](), [src/main/resources/META-INF/plugin.xml:90-90]()

### Text-to-Speech (TTS)
Provides audio feedback for translations.
- **Microsoft Edge TTS**: Uses a WebSocket-based streaming approach. [CHANGELOG.md:136-136]()
- **OpenAI TTS**: Supports high-quality voices like `Verse`, `Marin`, and `Cedar`. [CHANGELOG.md:12-14]()

## Settings and Configuration
Managed via `TranslationConfigurableImpl`, providing a centralized UI in **Settings > Tools > Translation**. [src/main/resources/META-INF/plugin.xml:59-61]().
- **Credential Management**: Sensitive data (API Keys) are stored securely using `PasswordSafe`. [src/main/kotlin/cn/yiiguxing/plugin/translate/util/credential/PasswordSafeDelegate.kt:10-22]()
- **Support**: Users can contribute via Open Collective or local platforms (Alipay/WeChat) via the `SupportDialog`. [src/main/kotlin/cn/yiiguxing/plugin/translate/ui/SupportDialog.kt:89-111]()

For detailed setup, see [Installation and Configuration](#1.2).

## Compatibility and Versioning
The plugin targets the IntelliJ Platform with a minimum build requirement.
- **Current Version**: 3.8.3 [gradle.properties:9-9]()
- **Platform Compatibility**: Targets build 241+ (IDE 2024.1+). [gradle.properties:18-23]()
- **IDEs**: Compatible with IntelliJ IDEA, Android Studio, Rider, CLion, RustRover, and more. [README.md:71-91]()

Sources: [gradle.properties:4-23](), [CHANGELOG.md:5-10]()

---

# Page: Plugin Architecture

# Plugin Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [DESCRIPTION.md](DESCRIPTION.md)
- [FINANCIAL_CONTRIBUTORS.md](FINANCIAL_CONTRIBUTORS.md)
- [README.md](README.md)
- [gradle.properties](gradle.properties)
- [src/main/kotlin/cn/yiiguxing/plugin/translate/TranslationStates.kt](src/main/kotlin/cn/yiiguxing/plugin/translate/TranslationStates.kt)
- [src/main/kotlin/cn/yiiguxing/plugin/translate/service/ITPCoroutineService.kt](src/main/kotlin/cn/yiiguxing/plugin/translate/service/ITPCoroutineService.kt)
- [src/main/kotlin/cn/yiiguxing/plugin/translate/service/TranslationUIManager.kt](src/main/kotlin/cn/yiiguxing/plugin/translate/service/TranslationUIManager.kt)
- [src/main/kotlin/cn/yiiguxing/plugin/translate/trans/TranslateService.kt](src/main/kotlin/cn/yiiguxing/plugin/translate/trans/TranslateService.kt)
- [src/main/kotlin/cn/yiiguxing/plugin/translate/ui/SupportDialog.kt](src/main/kotlin/cn/yiiguxing/plugin/translate/ui/SupportDialog.kt)
- [src/main/kotlin/cn/yiiguxing/plugin/translate/util/Applications.kt](src/main/kotlin/cn/yiiguxing/plugin/translate/util/Applications.kt)
- [src/main/kotlin/cn/yiiguxing/plugin/translate/wordbook/WordBookListener.kt](src/main/kotlin/cn/yiiguxing/plugin/translate/wordbook/WordBookListener.kt)
- [src/main/kotlin/cn/yiiguxing/plugin/translate/wordbook/WordBookService.kt](src/main/kotlin/cn/yiiguxing/plugin/translate/wordbook/WordBookService.kt)
- [src/main/kotlin/cn/yiiguxing/plugin/translate/wordbook/WordBookToolWindowFactory.kt](src/main/kotlin/cn/yiiguxing/plugin/translate/wordbook/WordBookToolWindowFactory.kt)
- [src/main/kotlin/cn/yiiguxing/plugin/translate/wordbook/WordBookView.kt](src/main/kotlin/cn/yiiguxing/plugin/translate/wordbook/WordBookView.kt)
- [src/main/resources/META-INF/plugin.xml](src/main/resources/META-INF/plugin.xml)

</details>



This document provides an overview of the Translation Plugin's architecture, explaining the core components, their relationships, and how they interact to provide translation functionality within IntelliJ-based IDEs.

## Core Architecture Overview

The Translation Plugin follows a modular architecture designed to support multiple translation engines, text-to-speech capabilities, document translation, and a word storage system. The architecture enables extensibility while maintaining clear separation of concerns.

```mermaid
graph TD
    subgraph "Core System"
        Core["Core Plugin System"]
        Settings["Settings: applicationService"]
        UI["UI Components"]
        TransEngine["TranslateService: @Service"]
    end
    
    subgraph "Auxiliary Systems"
        WordBook["WordBookService: @Service"]
        DocTrans["Documentation Translation"]
        TTSSystem["Text-to-Speech System"]
        UpdateSys["UpdateManager: PostStartupActivity"]
    end
    
    Core --> Settings
    Core --> UI
    Core --> TransEngine
    Core --> WordBook
    Core --> DocTrans
    Core --> TTSSystem
    Core --> UpdateSys
    
    Settings --> TransEngine
    UI --> TransEngine
    UI --> WordBook
    UI --> TTSSystem
    
    TransEngine --> Translators["Translation Engines"]
    TTSSystem --> TTSEngines["TTS Engines"]
    
    subgraph "Translation Engines"
        GoogleTrans["GoogleTranslator"]
        MicrosoftTrans["MicrosoftTranslator"]
        YoudaoTrans["YoudaoTranslator"]
        BaiduTrans["BaiduTranslator"]
        AliTrans["AliTranslator"]
        DeepLTrans["DeeplTranslator"]
        OpenAITrans["OpenAiTranslator"]
    end
    
    subgraph "TTS Engines"
        EdgeTTS["EdgeTTSPlayer"]
        GoogleTTS["GoogleTTSPlayer"]
        OpenAITTS["OpenAiTTSPlayer"]
    end
    
    Translators --> GoogleTrans
    Translators --> MicrosoftTrans
    Translators --> YoudaoTrans
    Translators --> BaiduTrans
    Translators --> AliTrans
    Translators --> DeepLTrans
    Translators --> OpenAITrans
    
    TTSEngines --> EdgeTTS
    TTSEngines --> GoogleTTS
    TTSEngines --> OpenAITTS
```

Sources: 
- [README.md:51-70]()
- [src/main/resources/META-INF/plugin.xml:31-73]()
- [src/main/kotlin/cn/yiiguxing/plugin/translate/trans/TranslateService.kt:6-12]()

## Service Architecture

The plugin uses IntelliJ's service model for component management and dependency injection. Components interact via the `MessageBus` for decoupled communication.

```mermaid
graph TD
    subgraph "Application Services"
        Settings["Settings: Manages configuration"]
        TransStates["TranslationStates: Stores state"]
        WordBookView["WordBookView: Manages word book UI"]
        TranslateService["TranslateService: Orchestrates translations"]
    end
    
    subgraph "Project Services"
        UIManager["TranslationUIManager: Manages UI components"]
    end
    
    subgraph "Communication (MessageBus)"
        SettingsTopic["SettingsChangeListener.TOPIC"]
        WordBookTopic["WordBookListener.TOPIC"]
    end
    
    Settings -.->|Publishes| SettingsTopic
    SettingsTopic -.->|Subscribes| TranslateService
    SettingsTopic -.->|Subscribes| WordBookService
    
    WordBookService -.->|Publishes| WordBookTopic
    WordBookTopic -.->|Subscribes| TranslateService
    WordBookTopic -.->|Subscribes| WordBookView
```

Sources:
- [src/main/resources/META-INF/plugin.xml:31-44]()
- [src/main/kotlin/cn/yiiguxing/plugin/translate/trans/TranslateService.kt:41-48]()
- [src/main/kotlin/cn/yiiguxing/plugin/translate/wordbook/WordBookService.kt:54-65]()
- [src/main/kotlin/cn/yiiguxing/plugin/translate/wordbook/WordBookService.kt:92-99]()

## Translation Process Flow

The following diagram illustrates how a translation request flows from the UI through the `TranslateService` to the engine implementations.

```mermaid
sequenceDiagram
    participant User as "User"
    participant Action as "EditorTranslateAction"
    participant UIManager as "TranslationUIManager"
    participant Service as "TranslateService"
    participant Cache as "CacheService"
    participant Translator as "GoogleTranslator / OpenAiTranslator"
    participant WordBook as "WordBookService"
    
    User->>Action: Trigger Translation
    Action->>UIManager: showBalloon(editor, text, ...)
    UIManager->>Service: translate(text, src, target, listener)
    Service->>Cache: getMemoryCache(text, src, target)
    
    alt Cache Miss
        Service->>Translator: translate(text, src, target)
        Translator-->>Service: Return Translation Object
        Service->>WordBook: getWordId(original, src, target)
        WordBook-->>Service: favoriteId (if exists)
        Service->>Cache: putMemoryCache(...)
    end
    
    Service-->>UIManager: onSuccess(Translation)
    UIManager->>User: Display TranslationBalloon
```

Sources:
- [src/main/kotlin/cn/yiiguxing/plugin/translate/trans/TranslateService.kt:69-110]()
- [src/main/kotlin/cn/yiiguxing/plugin/translate/trans/TranslateService.kt:112-121]()
- [src/main/kotlin/cn/yiiguxing/plugin/translate/service/TranslationUIManager.kt:102-119]()

## WordBook System Architecture

The WordBook system utilizes a SQLite database for persistence. It manages its own lifecycle, including driver loading and database migration.

```mermaid
graph TD
    subgraph "Persistence Layer"
        SQLite["SQLite DB File"]
        QueryRunner["QueryRunner (DBUtils)"]
    end
    
    subgraph "Service Layer"
        WBService["WordBookService"]
        WBState["WordBookState (RUNNING, INITIALIZING, etc.)"]
    end
    
    subgraph "UI Layer"
        WBView["WordBookView"]
        WBWindow["WordBookWindowComponent"]
        WBFactory["WordBookToolWindowFactoryImpl"]
    end
    
    WBFactory -->|setup| WBView
    WBView -->|bindState| WBWindow
    WBWindow -->|request| WBService
    WBService --> QueryRunner
    QueryRunner --> SQLite
    WBService -.->|notify| WBState
```

Sources:
- [src/main/kotlin/cn/yiiguxing/plugin/translate/wordbook/WordBookService.kt:41-85]()
- [src/main/kotlin/cn/yiiguxing/plugin/translate/wordbook/WordBookService.kt:171-193]()
- [src/main/kotlin/cn/yiiguxing/plugin/translate/wordbook/WordBookView.kt:92-120]()
- [src/main/kotlin/cn/yiiguxing/plugin/translate/wordbook/WordBookToolWindowFactory.kt:29-41]()

## Plugin Integration Points

The plugin integrates with the IntelliJ platform through various extension points defined in `plugin.xml`.

### Actions

The plugin registers multiple actions to provide translation functionality:

| Action ID | Class | Description |
|-----------|-------|-------------|
| `Translation.ShowTranslationDialogAction` | `ShowTranslationDialogAction` | Shows the main translation dialog |
| `Translation.SwitchEngineAction` | `SwitchEngineAction` | Quickly switch translation/TTS engines |
| `Translation.EditorTranslateAction` | `EditorTranslateAction` | Primary action for translating editor selection |

### Documentation Translation

The plugin overrides standard IDE documentation providers to inject translation capabilities:

- `TranslatableIdeDocumentationTargetProvider`: Overrides `IdeDocumentationTargetProvider` [src/main/resources/META-INF/plugin.xml:37-39]()
- `TranslatableInlineDocumentationFinder`: Overrides `InlineDocumentationFinder` [src/main/resources/META-INF/plugin.xml:42-44]()

### Custom Extension Points

The plugin provides its own extension point for filtering documentation elements:

```xml
<extensionPoint name="documentation.elementFilter"
                beanClass="com.intellij.lang.LanguageExtensionPoint"
                dynamic="true">
    <with attribute="implementationClass"
          implements="cn.yiiguxing.plugin.translate.openapi.documentation.DocumentationElementFilter"/>
</extensionPoint>
```
Sources:
- [src/main/resources/META-INF/plugin.xml:21-28]()
- [src/main/resources/META-INF/plugin.xml:102-114]()

## Conclusion

The architecture is centered around `TranslateService` and `WordBookService`, which act as the core logic hubs. By leveraging the IntelliJ `MessageBus` and standard extension points, the plugin maintains a responsive UI (via `TranslationUIManager`) while performing network-intensive translation tasks on pooled threads. Persistence is handled via a dedicated SQLite-backed service with a robust state machine for initialization.

---

# Page: Installation and Configuration

# Installation and Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [DESCRIPTION.md](DESCRIPTION.md)
- [FINANCIAL_CONTRIBUTORS.md](FINANCIAL_CONTRIBUTORS.md)
- [README.md](README.md)
- [gradle.properties](gradle.properties)
- [src/main/kotlin/cn/yiiguxing/plugin/translate/Settings.kt](src/main/kotlin/cn/yiiguxing/plugin/translate/Settings.kt)
- [src/main/kotlin/cn/yiiguxing/plugin/translate/action/SwitchEngineAction.kt](src/main/kotlin/cn/yiiguxing/plugin/translate/action/SwitchEngineAction.kt)
- [src/main/kotlin/cn/yiiguxing/plugin/translate/trans/deepl/DeeplCredential.kt](src/main/kotlin/cn/yiiguxing/plugin/translate/trans/deepl/DeeplCredential.kt)
- [src/main/kotlin/cn/yiiguxing/plugin/translate/trans/deepl/DeeplSettingsDialog.kt](src/main/kotlin/cn/yiiguxing/plugin/translate/trans/deepl/DeeplSettingsDialog.kt)
- [src/main/kotlin/cn/yiiguxing/plugin/translate/trans/google/GoogleSettings.kt](src/main/kotlin/cn/yiiguxing/plugin/translate/trans/google/GoogleSettings.kt)
- [src/main/kotlin/cn/yiiguxing/plugin/translate/trans/google/GoogleSettingsDialog.kt](src/main/kotlin/cn/yiiguxing/plugin/translate/trans/google/GoogleSettingsDialog.kt)
- [src/main/kotlin/cn/yiiguxing/plugin/translate/trans/youdao/YoudaoSettingsDialog.kt](src/main/kotlin/cn/yiiguxing/plugin/translate/trans/youdao/YoudaoSettingsDialog.kt)
- [src/main/kotlin/cn/yiiguxing/plugin/translate/tts/TTSEngine.kt](src/main/kotlin/cn/yiiguxing/plugin/translate/tts/TTSEngine.kt)
- [src/main/kotlin/cn/yiiguxing/plugin/translate/ui/AppKeySettingsDialog.kt](src/main/kotlin/cn/yiiguxing/plugin/translate/ui/AppKeySettingsDialog.kt)
- [src/main/kotlin/cn/yiiguxing/plugin/translate/ui/AppKeySettingsPanel.kt](src/main/kotlin/cn/yiiguxing/plugin/translate/ui/AppKeySettingsPanel.kt)
- [src/main/kotlin/cn/yiiguxing/plugin/translate/ui/SupportDialog.kt](src/main/kotlin/cn/yiiguxing/plugin/translate/ui/SupportDialog.kt)
- [src/main/kotlin/cn/yiiguxing/plugin/translate/ui/settings/SettingsPanel.kt](src/main/kotlin/cn/yiiguxing/plugin/translate/ui/settings/SettingsPanel.kt)
- [src/main/kotlin/cn/yiiguxing/plugin/translate/ui/settings/SettingsUi.kt](src/main/kotlin/cn/yiiguxing/plugin/translate/ui/settings/SettingsUi.kt)
- [src/main/kotlin/cn/yiiguxing/plugin/translate/ui/settings/TranslationEngine.kt](src/main/kotlin/cn/yiiguxing/plugin/translate/ui/settings/TranslationEngine.kt)
- [src/main/kotlin/cn/yiiguxing/plugin/translate/ui/util/CredentialEditor.kt](src/main/kotlin/cn/yiiguxing/plugin/translate/ui/util/CredentialEditor.kt)
- [src/main/kotlin/cn/yiiguxing/plugin/translate/util/credential/StringCredentialManager.kt](src/main/kotlin/cn/yiiguxing/plugin/translate/util/credential/StringCredentialManager.kt)
- [src/main/resources/META-INF/plugin.xml](src/main/resources/META-INF/plugin.xml)
- [src/main/resources/messages/TranslationBundle.properties](src/main/resources/messages/TranslationBundle.properties)
- [src/main/resources/messages/TranslationBundle_ja.properties](src/main/resources/messages/TranslationBundle_ja.properties)
- [src/main/resources/messages/TranslationBundle_ko.properties](src/main/resources/messages/TranslationBundle_ko.properties)
- [src/main/resources/messages/TranslationBundle_zh_CN.properties](src/main/resources/messages/TranslationBundle_zh_CN.properties)

</details>



This document provides detailed technical instructions for installing the Translation Plugin for IntelliJ-based IDEs and performing initial configuration. It covers the setup of translation engines via the `TranslationEngine` abstraction, credential management, and the configuration of core services like the WordBook and TTS.

## Installation Methods

The plugin is compatible with a wide range of IntelliJ-based products, including Android Studio, CLion, PhpStorm, and Rider [README.md:71-91]().

### Installing from JetBrains Marketplace

1. Open your IntelliJ-based IDE.
2. Navigate to **Settings (Preferences)** > **Plugins** > **Marketplace**.
3. Search for **"Translation"**.
4. Click **Install**.
5. Restart the IDE to activate the plugin [README.md:98-107]().

### Installing Manually

1. Download the plugin package (`.zip`) from [GitHub Releases](https://github.com/YiiGuxing/TranslationPlugin/releases) or the [JetBrains Plugin Repository](https://plugins.jetbrains.com/plugin/8579-translation/versions) [README.md:101-103]().
2. In the IDE, go to **Settings (Preferences)** > **Plugins** > **⚙️ (Gear Icon)** > **Install plugin from disk...** [README.md:104]().
3. Select the package and restart the IDE [README.md:105-107]().

## Initial Configuration

Configuration is managed primarily through the `Settings` service [src/main/kotlin/cn/yiiguxing/plugin/translate/Settings.kt:33](), which persists state in `translation.xml` [src/main/kotlin/cn/yiiguxing/plugin/translate/Settings.kt:32]().

### Translation Engine Setup

The plugin uses a strategy pattern via the `TranslationEngine` enum to handle different translation providers [src/main/kotlin/cn/yiiguxing/plugin/translate/ui/settings/TranslationEngine.kt:30]().

#### Engine Configuration Flow

```mermaid
graph TD
    User["User Action: Select Engine"] --> UI["SettingsPanel"]
    UI --> EngineEnum["TranslationEngine Enum"]
    EngineEnum -->|check| Configured{"isConfigured()"}
    Configured -->|No| Dialog["showConfigurationDialog()"]
    Configured -->|Yes| Ready["Ready to Translate"]
    
    Dialog --> Youdao["YoudaoSettingsDialog"]
    Dialog --> Google["GoogleSettingsDialog"]
    Dialog --> AppKey["AppKeySettingsDialog (Baidu/Ali)"]
    Dialog --> OpenAI["OpenAISettingsDialog"]
    Dialog --> DeepL["DeeplSettingsDialog"]
    
    AppKey --> Creds["SimpleStringCredentialManager"]
    Creds --> PassSafe["com.intellij.ide.passwordSafe.PasswordSafe"]
```
Sources: [src/main/kotlin/cn/yiiguxing/plugin/translate/ui/settings/TranslationEngine.kt:87-133](), [src/main/kotlin/cn/yiiguxing/plugin/translate/ui/settings/SettingsPanel.kt:121-126]()

### API Key and Credential Management

Sensitive information like API keys is managed through the `SimpleStringCredentialManager` [src/main/kotlin/cn/yiiguxing/plugin/translate/Settings.kt:8](), which interfaces with the IntelliJ Platform's `PasswordSafe` [src/main/kotlin/cn/yiiguxing/plugin/translate/Settings.kt:14]().

| Engine | Configuration Class | Credentials Storage |
| :--- | :--- | :--- |
| **Microsoft** | N/A (Default) | No Key Required [src/main/kotlin/cn/yiiguxing/plugin/translate/ui/settings/TranslationEngine.kt:80]() |
| **Google** | `GoogleSettings` | Optional API Key [src/main/kotlin/cn/yiiguxing/plugin/translate/trans/google/GoogleSettingsDialog.kt]() |
| **DeepL** | `DeeplCredential` | Auth Key [src/main/kotlin/cn/yiiguxing/plugin/translate/trans/deepl/DeeplCredential.kt]() |
| **OpenAI** | `OpenAiSettings` | API Key / Custom Endpoint [src/main/kotlin/cn/yiiguxing/plugin/translate/trans/openai/OpenAiCredentials.kt]() |
| **Youdao** | `YoudaoTranslateSettings` | App ID & Key [src/main/kotlin/cn/yiiguxing/plugin/translate/Settings.kt:67]() |
| **Baidu** | `BaiduTranslateSettings` | App ID & Key [src/main/kotlin/cn/yiiguxing/plugin/translate/Settings.kt:72]() |
| **Alibaba** | `AliTranslateSettings` | App ID & Key [src/main/kotlin/cn/yiiguxing/plugin/translate/Settings.kt:77]() |

## Primary Language and General Settings

Core behavior is defined in `Settings.kt` and configured via `SettingsPanel.kt`.

### Key Configuration Entities

```mermaid
classDiagram
    class Settings {
        +TranslationEngine translator
        +TTSEngine ttsEngine
        +Lang primaryLanguage
        +SelectionMode autoSelectionMode
        +String ignoreRegex
        +Boolean translateDocumentation
        +getState()
        +loadState()
    }
    class SettingsPanel {
        -Settings settings
        +wholePanel: JComponent
        +apply()
        +reset()
        -setListeners()
    }
    SettingsPanel --> Settings : binds to
```
Sources: [src/main/kotlin/cn/yiiguxing/plugin/translate/Settings.kt:33-189](), [src/main/kotlin/cn/yiiguxing/plugin/translate/ui/settings/SettingsPanel.kt:40-43]()

### Basic Settings Configuration

1. **Main Language**: Set via `primaryLanguage` [src/main/kotlin/cn/yiiguxing/plugin/translate/Settings.kt:58](). This determines the default target for translations.
2. **Source Language Strategy**: Configurable via `sourceLanguageSelection` [src/main/kotlin/cn/yiiguxing/plugin/translate/Settings.kt:59](). Options include `MAIN_OR_ENGLISH`, `PRIMARY`, or `LAST_USED` [src/main/resources/messages/TranslationBundle.properties:73-75]().
3. **Word Selection**: Controlled by `autoSelectionMode` [src/main/kotlin/cn/yiiguxing/plugin/translate/Settings.kt:160]().
    - `INCLUSIVE`: Selects the largest range (e.g., camelCase words) [src/main/resources/messages/TranslationBundle.properties:80]().
    - `EXCLUSIVE`: Selects only the nearest single word [src/main/resources/messages/TranslationBundle.properties:81]().
4. **Content Filtering**: Use `ignoreRegex` to define text patterns that should be stripped before sending requests to translation engines [src/main/kotlin/cn/yiiguxing/plugin/translate/Settings.kt:100]().

## Service Configuration

### WordBook Storage
The WordBook uses a SQLite database. Its storage path is configurable via `wordbookStoragePath` [src/main/kotlin/cn/yiiguxing/plugin/translate/Settings.kt:178]().
- Users can move the database file to synchronized folders (e.g., iCloud, Dropbox) for multi-device sync [src/main/resources/messages/TranslationBundle.properties:48-49]().
- The `WordbookStoragePathBrowser` handles the logic for moving existing data to new locations [src/main/kotlin/cn/yiiguxing/plugin/translate/ui/settings/SettingsPanel.kt:64-68]().

### Text-to-Speech (TTS)
Configure the default `ttsEngine` (Edge, Google, or OpenAI) [src/main/kotlin/cn/yiiguxing/plugin/translate/Settings.kt:49]().
- `autoPlayTTS`: Automatically play audio after translation results are received [src/main/kotlin/cn/yiiguxing/plugin/translate/Settings.kt:123]().
- `ttsSource`: Choose whether to read the `ORIGINAL` text or the `TRANSLATION` [src/main/kotlin/cn/yiiguxing/plugin/translate/Settings.kt:125]().

### Cache Management
The `CacheService` manages disk-based caching of translation results to reduce API calls [src/main/kotlin/cn/yiiguxing/plugin/translate/ui/settings/SettingsPanel.kt:95-98]().
- The settings UI provides a "Clear" button to evict all disk caches [src/main/kotlin/cn/yiiguxing/plugin/translate/ui/settings/SettingsPanel.kt:86-104]().

Sources: [src/main/kotlin/cn/yiiguxing/plugin/translate/Settings.kt:123-182](), [src/main/kotlin/cn/yiiguxing/plugin/translate/ui/settings/SettingsPanel.kt:63-114](), [src/main/resources/messages/TranslationBundle.properties:46-57]()

---

# Page: Translation System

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

# Page: Translation Engines

# Translation Engines

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/main/kotlin/cn/yiiguxing/plugin/translate/diagnostic/ReportException.kt](src/main/kotlin/cn/yiiguxing/plugin/translate/diagnostic/ReportException.kt)
- [src/main/kotlin/cn/yiiguxing/plugin/translate/trans/AbstractTranslator.kt](src/main/kotlin/cn/yiiguxing/plugin/translate/trans/AbstractTranslator.kt)
- [src/main/kotlin/cn/yiiguxing/plugin/translate/trans/Exceptions.kt](src/main/kotlin/cn/yiiguxing/plugin/translate/trans/Exceptions.kt)
- [src/main/kotlin/cn/yiiguxing/plugin/translate/trans/LanguageAdapter.kt](src/main/kotlin/cn/yiiguxing/plugin/translate/trans/LanguageAdapter.kt)
- [src/main/kotlin/cn/yiiguxing/plugin/translate/trans/SupportedLanguages.kt](src/main/kotlin/cn/yiiguxing/plugin/translate/trans/SupportedLanguages.kt)
- [src/main/kotlin/cn/yiiguxing/plugin/translate/trans/TranslateClient.kt](src/main/kotlin/cn/yiiguxing/plugin/translate/trans/TranslateClient.kt)
- [src/main/kotlin/cn/yiiguxing/plugin/translate/trans/TranslationAttachmentFactory.kt](src/main/kotlin/cn/yiiguxing/plugin/translate/trans/TranslationAttachmentFactory.kt)
- [src/main/kotlin/cn/yiiguxing/plugin/translate/trans/Translator.kt](src/main/kotlin/cn/yiiguxing/plugin/translate/trans/Translator.kt)
- [src/main/kotlin/cn/yiiguxing/plugin/translate/trans/ali/AliLanguageAdapter.kt](src/main/kotlin/cn/yiiguxing/plugin/translate/trans/ali/AliLanguageAdapter.kt)
- [src/main/kotlin/cn/yiiguxing/plugin/translate/trans/ali/AliTranslator.kt](src/main/kotlin/cn/yiiguxing/plugin/translate/trans/ali/AliTranslator.kt)
- [src/main/kotlin/cn/yiiguxing/plugin/translate/trans/baidu/BaiduLanguageAdapter.kt](src/main/kotlin/cn/yiiguxing/plugin/translate/trans/baidu/BaiduLanguageAdapter.kt)
- [src/main/kotlin/cn/yiiguxing/plugin/translate/trans/baidu/BaiduTranslation.kt](src/main/kotlin/cn/yiiguxing/plugin/translate/trans/baidu/BaiduTranslation.kt)
- [src/main/kotlin/cn/yiiguxing/plugin/translate/trans/baidu/BaiduTranslator.kt](src/main/kotlin/cn/yiiguxing/plugin/translate/trans/baidu/BaiduTranslator.kt)
- [src/main/kotlin/cn/yiiguxing/plugin/translate/trans/deepl/DeeplService.kt](src/main/kotlin/cn/yiiguxing/plugin/translate/trans/deepl/DeeplService.kt)
- [src/main/kotlin/cn/yiiguxing/plugin/translate/trans/deepl/DeeplSupportedLanguages.kt](src/main/kotlin/cn/yiiguxing/plugin/translate/trans/deepl/DeeplSupportedLanguages.kt)
- [src/main/kotlin/cn/yiiguxing/plugin/translate/trans/deepl/DeeplTranslator.kt](src/main/kotlin/cn/yiiguxing/plugin/translate/trans/deepl/DeeplTranslator.kt)
- [src/main/kotlin/cn/yiiguxing/plugin/translate/trans/google/GoogleLanguageAdapter.kt](src/main/kotlin/cn/yiiguxing/plugin/translate/trans/google/GoogleLanguageAdapter.kt)
- [src/main/kotlin/cn/yiiguxing/plugin/translate/trans/google/GoogleTranslation.kt](src/main/kotlin/cn/yiiguxing/plugin/translate/trans/google/GoogleTranslation.kt)
- [src/main/kotlin/cn/yiiguxing/plugin/translate/trans/google/GoogleTranslator.kt](src/main/kotlin/cn/yiiguxing/plugin/translate/trans/google/GoogleTranslator.kt)
- [src/main/kotlin/cn/yiiguxing/plugin/translate/trans/microsoft/MicrosoftEdgeAuthService.kt](src/main/kotlin/cn/yiiguxing/plugin/translate/trans/microsoft/MicrosoftEdgeAuthService.kt)
- [src/main/kotlin/cn/yiiguxing/plugin/translate/trans/microsoft/MicrosoftHttp.kt](src/main/kotlin/cn/yiiguxing/plugin/translate/trans/microsoft/MicrosoftHttp.kt)
- [src/main/kotlin/cn/yiiguxing/plugin/translate/trans/microsoft/MicrosoftLanguageAdapter.kt](src/main/kotlin/cn/yiiguxing/plugin/translate/trans/microsoft/MicrosoftLanguageAdapter.kt)
- [src/main/kotlin/cn/yiiguxing/plugin/translate/trans/microsoft/MicrosoftTranslator.kt](src/main/kotlin/cn/yiiguxing/plugin/translate/trans/microsoft/MicrosoftTranslator.kt)
- [src/main/kotlin/cn/yiiguxing/plugin/translate/trans/microsoft/MicrosoftTranslatorService.kt](src/main/kotlin/cn/yiiguxing/plugin/translate/trans/microsoft/MicrosoftTranslatorService.kt)
- [src/main/kotlin/cn/yiiguxing/plugin/translate/trans/microsoft/exceptions.kt](src/main/kotlin/cn/yiiguxing/plugin/translate/trans/microsoft/exceptions.kt)
- [src/main/kotlin/cn/yiiguxing/plugin/translate/trans/openai/OpenAiHttp.kt](src/main/kotlin/cn/yiiguxing/plugin/translate/trans/openai/OpenAiHttp.kt)
- [src/main/kotlin/cn/yiiguxing/plugin/translate/trans/openai/OpenAiTranslator.kt](src/main/kotlin/cn/yiiguxing/plugin/translate/trans/openai/OpenAiTranslator.kt)
- [src/main/kotlin/cn/yiiguxing/plugin/translate/trans/text/NamedTranslationDocument.kt](src/main/kotlin/cn/yiiguxing/plugin/translate/trans/text/NamedTranslationDocument.kt)
- [src/main/kotlin/cn/yiiguxing/plugin/translate/trans/text/TranslationDocument.kt](src/main/kotlin/cn/yiiguxing/plugin/translate/trans/text/TranslationDocument.kt)
- [src/main/kotlin/cn/yiiguxing/plugin/translate/trans/youdao/YoudaoDictDocument.kt](src/main/kotlin/cn/yiiguxing/plugin/translate/trans/youdao/YoudaoDictDocument.kt)
- [src/main/kotlin/cn/yiiguxing/plugin/translate/trans/youdao/YoudaoLanguageAdapter.kt](src/main/kotlin/cn/yiiguxing/plugin/translate/trans/youdao/YoudaoLanguageAdapter.kt)
- [src/main/kotlin/cn/yiiguxing/plugin/translate/trans/youdao/YoudaoTranslation.kt](src/main/kotlin/cn/yiiguxing/plugin/translate/trans/youdao/YoudaoTranslation.kt)
- [src/main/kotlin/cn/yiiguxing/plugin/translate/trans/youdao/YoudaoTranslator.kt](src/main/kotlin/cn/yiiguxing/plugin/translate/trans/youdao/YoudaoTranslator.kt)
- [src/main/kotlin/cn/yiiguxing/plugin/translate/trans/youdao/YoudaoWebTranslationDocument.kt](src/main/kotlin/cn/yiiguxing/plugin/translate/trans/youdao/YoudaoWebTranslationDocument.kt)
- [src/main/kotlin/cn/yiiguxing/plugin/translate/ui/FixLangComponent.kt](src/main/kotlin/cn/yiiguxing/plugin/translate/ui/FixLangComponent.kt)
- [src/main/kotlin/cn/yiiguxing/plugin/translate/util/Hex.kt](src/main/kotlin/cn/yiiguxing/plugin/translate/util/Hex.kt)
- [src/main/kotlin/cn/yiiguxing/plugin/translate/util/Json.kt](src/main/kotlin/cn/yiiguxing/plugin/translate/util/Json.kt)
- [src/main/kotlin/cn/yiiguxing/plugin/translate/util/text/StyledString.kt](src/main/kotlin/cn/yiiguxing/plugin/translate/util/text/StyledString.kt)

</details>



The Translation Engines system provides the core functionality to connect the Translation Plugin with various external translation services. It establishes a uniform interface for text translation while handling the specific requirements of each service's API, language mappings, and error handling mechanisms.

## Architecture Overview

### Translation Engine Class Hierarchy

The plugin uses a hierarchical structure to manage different translation services. The `Translator` interface defines the core contract, while `AbstractTranslator` provides common logic for error handling and language defaults.

```mermaid
graph TD
    Translator["Translator Interface"]
    AbstractTranslator["AbstractTranslator"]
    
    GoogleTranslator["GoogleTranslator"]
    BaiduTranslator["BaiduTranslator"]
    YoudaoTranslator["YoudaoTranslator"]
    AliTranslator["AliTranslator"]
    DeeplTranslator["DeeplTranslator"]
    OpenAiTranslator["OpenAiTranslator"]
    MicrosoftTranslator["MicrosoftTranslator"]
    
    Translator --> AbstractTranslator
    AbstractTranslator --> GoogleTranslator
    AbstractTranslator --> BaiduTranslator
    AbstractTranslator --> YoudaoTranslator
    AbstractTranslator --> AliTranslator
    AbstractTranslator --> DeeplTranslator
    AbstractTranslator --> OpenAiTranslator
    AbstractTranslator --> MicrosoftTranslator
```

Sources:
- [src/main/kotlin/cn/yiiguxing/plugin/translate/trans/Translator.kt:8-31]()
- [src/main/kotlin/cn/yiiguxing/plugin/translate/trans/AbstractTranslator.kt:14-58]()
- [src/main/kotlin/cn/yiiguxing/plugin/translate/trans/google/GoogleTranslator.kt:20-48]()
- [src/main/kotlin/cn/yiiguxing/plugin/translate/trans/baidu/BaiduTranslator.kt:21-45]()
- [src/main/kotlin/cn/yiiguxing/plugin/translate/trans/deepl/DeeplTranslator.kt:19-37]()
- [src/main/kotlin/cn/yiiguxing/plugin/translate/trans/microsoft/MicrosoftTranslator.kt:21-33]()

### Translation Request Pipeline

The `TranslateClient` orchestrates the flow from a raw text request to a structured `Translation` object. It handles cache lookups, network requests, and response parsing.

```mermaid
sequenceDiagram
    participant UI as "UI Component"
    participant Client as "SimpleTranslateClient"
    participant Cache as "CacheService"
    participant Translator as "AbstractTranslator"
    participant API as "External API"
    
    UI->>Client: execute(text, src, target)
    Client->>Cache: getDiskCache(cacheKey)
    
    alt Cache hit
        Cache-->>Client: cached JSON
        Client-->>UI: return Translation
    else Cache miss
        Client->>Translator: doTranslate(text, src, target)
        Translator->>API: Network Request (POST/GET)
        API-->>Translator: JSON Response
        Translator-->>Client: Response String
        Client->>Client: parseTranslation()
        Client->>Cache: putDiskCache(cacheKey, result)
        Client-->>UI: return Translation
    end
```

Sources:
- [src/main/kotlin/cn/yiiguxing/plugin/translate/trans/AbstractTranslator.kt:20-22]()
- [src/main/kotlin/cn/yiiguxing/plugin/translate/trans/TranslateClient.kt:10-96]()
- [src/main/kotlin/cn/yiiguxing/plugin/translate/trans/google/GoogleTranslator.kt:51-57]()
- [src/main/kotlin/cn/yiiguxing/plugin/translate/trans/baidu/BaiduTranslator.kt:72-78]()

## Core Components

### AbstractTranslator

The `AbstractTranslator` class implements the `checkError` wrapper used by all engines to unify error handling. It transforms raw `Throwable` instances into user-friendly `ErrorInfo` objects.

| Key Function | Role |
| :--- | :--- |
| `translate(...)` | Final entry point that wraps `doTranslate` in error checking. |
| `checkError(...)` | Inline function that catches exceptions and routes them to `onError`. |
| `createErrorInfo(...)` | Maps specific exceptions (e.g., `UnsupportedLanguageException`) to localized messages. |
| `onError(...)` | Wraps the final error into a `TranslationException` containing engine metadata. |

Sources:
- [src/main/kotlin/cn/yiiguxing/plugin/translate/trans/AbstractTranslator.kt:20-56]()
- [src/main/kotlin/cn/yiiguxing/plugin/translate/trans/Exceptions.kt:5-13]()

### Language Adaptation System

Because every translation service uses different string codes for languages (e.g., Google uses `zh-CN`, while Baidu might use `zh`), the plugin uses `LanguageAdapter` implementations to map the internal `Lang` enum to API-specific codes.

| Adapter Class | Method | Code Source |
| :--- | :--- | :--- |
| `GoogleLanguageAdapter` | `googleLanguageCode` | [src/main/kotlin/cn/yiiguxing/plugin/translate/trans/google/GoogleTranslator.kt:82-83]() |
| `BaiduLanguageAdapter` | `baiduLanguageCode` | [src/main/kotlin/cn/yiiguxing/plugin/translate/trans/baidu/BaiduTranslator.kt:90-91]() |
| `AliLanguageAdapter` | `aliLanguageCode` | [src/main/kotlin/cn/yiiguxing/plugin/translate/trans/ali/AliTranslator.kt:93-93]() |
| `YoudaoLanguageAdapter` | `youdaoLanguageCode` | [src/main/kotlin/cn/yiiguxing/plugin/translate/trans/youdao/YoudaoTranslator.kt:102-103]() |

## Supported Engines Detail

### Google Translator
Uses the `translate_a/single` and `translate_a/t` endpoints. It does not require an API key and uses a `tk` (token) parameter for request validation.
- **Documentation Support**: Yes, via `translateDocumentation` using the `te_lib` client and `html` format.
- **Implementation**: [src/main/kotlin/cn/yiiguxing/plugin/translate/trans/google/GoogleTranslator.kt:20-107]()

### Microsoft Translator
Utilizes the Azure Cognitive Services API. It supports `dictionaryLookup` and `dictionaryExamples` to provide rich definitions and usage context.
- **Dictionary Support**: If the input is short enough (<= 100 chars), it calls `MicrosoftTranslatorService.dictionaryLookup`.
- **Implementation**: [src/main/kotlin/cn/yiiguxing/plugin/translate/trans/microsoft/MicrosoftTranslator.kt:21-89]()
- **Service**: [src/main/kotlin/cn/yiiguxing/plugin/translate/trans/microsoft/MicrosoftTranslatorService.kt:13-115]()

### DeepL Translator
Requires an `authKey`. It uses `DeeplService` to perform translations and supports a specific `DeeplTranslations` response model.
- **Error Handling**: Specifically handles 403 (Invalid Account) and 456 (Quota Exceeded) status codes.
- **Implementation**: [src/main/kotlin/cn/yiiguxing/plugin/translate/trans/deepl/DeeplTranslator.kt:19-116]()

### Youdao Translator
Supports domain-specific translations (e.g., computer science, medicine) via `YoudaoSettings.domain`. 
- **Documentation Support**: Does not support auto-detection for documentation; defaults to English if `Lang.AUTO` is provided.
- **Implementation**: [src/main/kotlin/cn/yiiguxing/plugin/translate/trans/youdao/YoudaoTranslator.kt:17-158]()

### Alibaba (Ali) Translator
Uses the `TranslateGeneral` action. It requires complex request signing using `ACS3-HMAC-SHA256` and `x-acs-content-sha256` headers.
- **Implementation**: [src/main/kotlin/cn/yiiguxing/plugin/translate/trans/ali/AliTranslator.kt:25-141]()
- **Signing Logic**: [src/main/kotlin/cn/yiiguxing/plugin/translate/trans/ali/AliTranslator.kt:143-181]()

### Baidu Translator
Uses MD5-based request signing involving `appid`, `salt`, and `privateKey`.
- **Implementation**: [src/main/kotlin/cn/yiiguxing/plugin/translate/trans/baidu/BaiduTranslator.kt:21-96]()

### OpenAI Translator
Unlike traditional NMT (Neural Machine Translation) engines, the `OpenAiTranslator` uses `PromptService` to render templates for translation.
- **Logic**: It generates a prompt, checks for a disk cache, and if missing, calls the OpenAI Chat Completion API.
- **Implementation**: [src/main/kotlin/cn/yiiguxing/plugin/translate/trans/openai/OpenAiTranslator.kt:19-85]()

## Documentation Translation Support

Engines that implement `DocumentationTranslator` can translate IDE Quick Doc and other HTML-based documentation. This is handled by extracting the `body` of the HTML `Document`, translating the inner HTML, and reinserting it.

```mermaid
graph LR
    Doc["JSoup Document"] --> Extractor["translateBody { bodyHTML -> ... }"]
    Extractor --> Translator["Translator.translateDocumentation(...)"]
    Translator --> API["API (HTML Format)"]
    API --> Extractor
    Extractor --> FinalDoc["Translated JSoup Document"]
```

Sources:
- [src/main/kotlin/cn/yiiguxing/plugin/translate/trans/google/GoogleTranslator.kt:59-67]()
- [src/main/kotlin/cn/yiiguxing/plugin/translate/trans/ali/AliTranslator.kt:71-89]()
- [src/main/kotlin/cn/yiiguxing/plugin/translate/trans/deepl/DeeplTranslator.kt:73-81]()
- [src/main/kotlin/cn/yiiguxing/plugin/translate/trans/openai/OpenAiTranslator.kt:51-68]()

## Error Handling & Exceptions

The plugin categorizes errors to provide specific recovery actions in the UI.

| Exception Class | Description | Source |
| :--- | :--- | :--- |
| `TranslationException` | The top-level exception caught by the UI. | [src/main/kotlin/cn/yiiguxing/plugin/translate/trans/Exceptions.kt:5-13]() |
| `UnsupportedLanguageException` | Thrown when an engine cannot handle a specific `Lang`. | [src/main/kotlin/cn/yiiguxing/plugin/translate/trans/Exceptions.kt:15-18]() |
| `TranslationResultException` | Thrown when the API returns a success code but the internal payload indicates an error (e.g., Baidu error codes). | [src/main/kotlin/cn/yiiguxing/plugin/translate/trans/Exceptions.kt:20-20]() |
| `MicrosoftStatusException` | Specific to Microsoft API HTTP errors. | [src/main/kotlin/cn/yiiguxing/plugin/translate/trans/microsoft/MicrosoftHttp.kt:98-98]() |

Sources:
- [src/main/kotlin/cn/yiiguxing/plugin/translate/trans/AbstractTranslator.kt:38-56]()
- [src/main/kotlin/cn/yiiguxing/plugin/translate/trans/baidu/BaiduTranslator.kt:112-136]()
- [src/main/kotlin/cn/yiiguxing/plugin/translate/trans/deepl/DeeplTranslator.kt:93-116]()

---

# Page: OpenAI Integration

# OpenAI Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/main/kotlin/cn/yiiguxing/plugin/translate/trans/openai/AzureServiceVersion.kt](src/main/kotlin/cn/yiiguxing/plugin/translate/trans/openai/AzureServiceVersion.kt)
- [src/main/kotlin/cn/yiiguxing/plugin/translate/trans/openai/OpenAiModel.kt](src/main/kotlin/cn/yiiguxing/plugin/translate/trans/openai/OpenAiModel.kt)
- [src/main/kotlin/cn/yiiguxing/plugin/translate/trans/openai/OpenAiService.kt](src/main/kotlin/cn/yiiguxing/plugin/translate/trans/openai/OpenAiService.kt)
- [src/main/kotlin/cn/yiiguxing/plugin/translate/trans/openai/OpenAiSettings.kt](src/main/kotlin/cn/yiiguxing/plugin/translate/trans/openai/OpenAiSettings.kt)
- [src/main/kotlin/cn/yiiguxing/plugin/translate/trans/openai/OpenAiTtsVoice.kt](src/main/kotlin/cn/yiiguxing/plugin/translate/trans/openai/OpenAiTtsVoice.kt)
- [src/main/kotlin/cn/yiiguxing/plugin/translate/trans/openai/audio/SpeechRequest.kt](src/main/kotlin/cn/yiiguxing/plugin/translate/trans/openai/audio/SpeechRequest.kt)
- [src/main/kotlin/cn/yiiguxing/plugin/translate/trans/openai/chat/ChatCompletionRequest.kt](src/main/kotlin/cn/yiiguxing/plugin/translate/trans/openai/chat/ChatCompletionRequest.kt)
- [src/main/kotlin/cn/yiiguxing/plugin/translate/trans/openai/chat/ChatMessage.kt](src/main/kotlin/cn/yiiguxing/plugin/translate/trans/openai/chat/ChatMessage.kt)
- [src/main/kotlin/cn/yiiguxing/plugin/translate/trans/openai/chat/ChatRole.kt](src/main/kotlin/cn/yiiguxing/plugin/translate/trans/openai/chat/ChatRole.kt)
- [src/main/kotlin/cn/yiiguxing/plugin/translate/trans/openai/exception/OpenAiError.kt](src/main/kotlin/cn/yiiguxing/plugin/translate/trans/openai/exception/OpenAiError.kt)
- [src/main/kotlin/cn/yiiguxing/plugin/translate/trans/openai/prompt/Prompt.kt](src/main/kotlin/cn/yiiguxing/plugin/translate/trans/openai/prompt/Prompt.kt)
- [src/main/kotlin/cn/yiiguxing/plugin/translate/trans/openai/prompt/PromptParser.kt](src/main/kotlin/cn/yiiguxing/plugin/translate/trans/openai/prompt/PromptParser.kt)
- [src/main/kotlin/cn/yiiguxing/plugin/translate/trans/openai/prompt/PromptService.kt](src/main/kotlin/cn/yiiguxing/plugin/translate/trans/openai/prompt/PromptService.kt)
- [src/main/kotlin/cn/yiiguxing/plugin/translate/trans/openai/prompt/PromptTemplate.kt](src/main/kotlin/cn/yiiguxing/plugin/translate/trans/openai/prompt/PromptTemplate.kt)
- [src/main/kotlin/cn/yiiguxing/plugin/translate/trans/openai/prompt/exceptions.kt](src/main/kotlin/cn/yiiguxing/plugin/translate/trans/openai/prompt/exceptions.kt)
- [src/main/kotlin/cn/yiiguxing/plugin/translate/trans/openai/prompt/template/LanguageEnum.kt](src/main/kotlin/cn/yiiguxing/plugin/translate/trans/openai/prompt/template/LanguageEnum.kt)
- [src/main/kotlin/cn/yiiguxing/plugin/translate/trans/openai/prompt/template/TemplateRenderException.kt](src/main/kotlin/cn/yiiguxing/plugin/translate/trans/openai/prompt/template/TemplateRenderException.kt)
- [src/main/kotlin/cn/yiiguxing/plugin/translate/trans/openai/prompt/template/TemplateVariables.kt](src/main/kotlin/cn/yiiguxing/plugin/translate/trans/openai/prompt/template/TemplateVariables.kt)
- [src/main/kotlin/cn/yiiguxing/plugin/translate/trans/openai/prompt/template/Utils.kt](src/main/kotlin/cn/yiiguxing/plugin/translate/trans/openai/prompt/template/Utils.kt)
- [src/main/kotlin/cn/yiiguxing/plugin/translate/trans/openai/ui/OpenAISettingsDialog.kt](src/main/kotlin/cn/yiiguxing/plugin/translate/trans/openai/ui/OpenAISettingsDialog.kt)
- [src/main/kotlin/cn/yiiguxing/plugin/translate/trans/openai/ui/OpenAISettingsUI.kt](src/main/kotlin/cn/yiiguxing/plugin/translate/trans/openai/ui/OpenAISettingsUI.kt)
- [src/main/kotlin/cn/yiiguxing/plugin/translate/trans/openai/ui/OpenAISettingsUiImpl.kt](src/main/kotlin/cn/yiiguxing/plugin/translate/trans/openai/ui/OpenAISettingsUiImpl.kt)

</details>



This page documents the OpenAI translation and text-to-speech (TTS) integration in the Translation Plugin. It covers the architecture, configuration, and operation of both the OpenAI-powered translation engine and the OpenAI TTS engine, including support for Azure OpenAI and custom endpoints like Ollama.

## Overview

The Translation Plugin integrates with OpenAI to provide AI-powered translation and text-to-speech capabilities. The integration supports both the OpenAI API directly and Microsoft's Azure OpenAI service. It leverages advanced language models for high-quality translations and OpenAI's TTS models for natural-sounding voice output.

```mermaid
flowchart TB
    subgraph "OpenAI Integration Space"
        OpenAITranslator["OpenAITranslator"]
        OpenAITTS["OpenAiTTSPlayer"]
        OpenAISettings["OpenAiSettings"]
        PromptService["PromptService"]
    end

    subgraph "External API Space"
        OpenAIAPI["api.openai.com"]
        AzureOpenAI["Azure OpenAI Resource"]
        CustomAPI["Custom API (Ollama/Local)"]
    end

    subgraph "Plugin Core Space"
        TranslationEngine["TranslationEngine.OPENAI"]
        TTSSystem["TTSEngine.OPENAI"]
        SettingsSystem["Settings"]
    end

    TranslationEngine -->|"uses"| OpenAITranslator
    TTSSystem -->|"uses"| OpenAITTS
    SettingsSystem -->|"configures"| OpenAISettings
    
    OpenAITranslator -->|"renders via"| PromptService
    OpenAITranslator -->|"requests via"| OpenAIService["OpenAiService"]
    OpenAITTS -->|"requests via"| OpenAIService
    
    OpenAIService -->|"REST"| OpenAIAPI
    OpenAIService -->|"REST"| AzureOpenAI
    OpenAIService -->|"REST"| CustomAPI
```

Sources: [src/main/kotlin/cn/yiiguxing/plugin/translate/trans/openai/OpenAiService.kt:22-73](), [src/main/kotlin/cn/yiiguxing/plugin/translate/trans/openai/OpenAiSettings.kt:13-15](), [src/main/kotlin/cn/yiiguxing/plugin/translate/trans/openai/prompt/PromptService.kt:52-52]()

## Service Providers

The integration supports two primary `ServiceProvider` types:

1.  **OpenAI**: Direct integration with OpenAI's API. This mode is also used for OpenAI-compatible APIs (e.g., Ollama, DeepSeek) by overriding the `endpoint` and `apiPath`.
2.  **Azure**: Integration with Microsoft's Azure OpenAI service, which uses a different URL structure and authentication mechanism.

```mermaid
classDiagram
    class ServiceProvider {
        <<enum>>
        OpenAI
        Azure
    }
    
    class OpenAiService {
        <<interface>>
        +chatCompletion(prompt: Prompt): ChatCompletion
        +speech(text: String, indicator: ProgressIndicator): ByteArray
    }
    
    class OpenAI {
        -options: OpenAIOptions
        +chatCompletion(prompt: Prompt): ChatCompletion
        +speech(text: String, indicator: ProgressIndicator): ByteArray
    }
    
    class Azure {
        -options: AzureOptions
        +chatCompletion(prompt: Prompt): ChatCompletion
        +speech(text: String, indicator: ProgressIndicator): ByteArray
    }
    
    OpenAiService <|-- OpenAI
    OpenAiService <|-- Azure
    ServiceProvider --> OpenAiService : factory
```

Sources: [src/main/kotlin/cn/yiiguxing/plugin/translate/trans/openai/OpenAiService.kt:65-73](), [src/main/kotlin/cn/yiiguxing/plugin/translate/trans/openai/OpenAiSettings.kt:18-18]()

## Prompt Architecture

The translation logic is decoupled from the API request via the `PromptService`. It uses the Apache Velocity engine to render templates into structured `Prompt` objects.

### Prompt Templates
Templates are stored in the plugin's data directory as `translator.prompt` and `document.prompt` [src/main/kotlin/cn/yiiguxing/plugin/translate/trans/openai/prompt/PromptService.kt:42-44](). If missing, default templates are used:
*   **Standard Translation**: Focuses on translating text provided in triple quotes [src/main/kotlin/cn/yiiguxing/plugin/translate/trans/openai/prompt/PromptService.kt:20-30]().
*   **Documentation Translation**: Specialized for HTML, preserving tags like `pre` and `code` [src/main/kotlin/cn/yiiguxing/plugin/translate/trans/openai/prompt/PromptService.kt:32-40]().

### Template Variables
The `PromptService` provides several variables to the Velocity context:
*   `$TEXT`: The source text [src/main/kotlin/cn/yiiguxing/plugin/translate/trans/openai/prompt/template/TemplateVariables.kt:30-30]().
*   `$SOURCE_LANGUAGE` / `$TARGET_LANGUAGE`: `Lang` objects [src/main/kotlin/cn/yiiguxing/plugin/translate/trans/openai/prompt/template/TemplateVariables.kt:35-40]().
*   `$UTILS`: Utility functions for string manipulation (trim, indent, escape) [src/main/kotlin/cn/yiiguxing/plugin/translate/trans/openai/prompt/template/TemplateVariables.kt:19-19]().

Sources: [src/main/kotlin/cn/yiiguxing/plugin/translate/trans/openai/prompt/PromptService.kt:54-61](), [src/main/kotlin/cn/yiiguxing/plugin/translate/trans/openai/prompt/template/TemplateVariables.kt:5-41]()

## Configuration System

### Settings Model
`OpenAiSettings` persists the configuration using `PersistentStateComponent` [src/main/kotlin/cn/yiiguxing/plugin/translate/trans/openai/OpenAiSettings.kt:14-15](). It maintains separate state blocks for `OpenAi` and `Azure` configurations [src/main/kotlin/cn/yiiguxing/plugin/translate/trans/openai/OpenAiSettings.kt:20-24]().

| Model Category | Key Models (OpenAiGPTModel) |
| :--- | :--- |
| **Flagship** | `GPT_4O`, `GPT_4_TURBO`, `GPT_4` |
| **Efficient** | `GPT_4O_MINI`, `GPT_3_5_TURBO` |
| **Reasoning** | `O1`, `O3`, `O3_MINI` |
| **Experimental** | `GPT_5` (Placeholder) |

Sources: [src/main/kotlin/cn/yiiguxing/plugin/translate/trans/openai/OpenAiModel.kt:16-32](), [src/main/kotlin/cn/yiiguxing/plugin/translate/trans/openai/OpenAiSettings.kt:63-99]()

### Settings Dialog
The `OpenAISettingsDialog` manages the lifecycle of configuration updates. It uses a `ConfigType` (either `TRANSLATOR` or `TTS`) to determine which fields to initialize and validate [src/main/kotlin/cn/yiiguxing/plugin/translate/trans/openai/ui/OpenAISettingsDialog.kt:25-68]().

**Key UI Logic:**
*   **Custom Models**: Users can enable `useCustomModel` to manually enter a model ID (e.g., `deepseek-chat`) instead of selecting from the predefined enum [src/main/kotlin/cn/yiiguxing/plugin/translate/trans/openai/ui/OpenAISettingsDialog.kt:144-153]().
*   **Separate TTS Settings**: OpenAI users can toggle `useSeparateTtsApiSettings` to use different endpoints/keys for Speech vs. Translation [src/main/kotlin/cn/yiiguxing/plugin/translate/trans/openai/ui/OpenAISettingsDialog.kt:163-172]().
*   **Azure Specifics**: Requires `deployment` ID and `apiVersion` (e.g., `2024-10-21`) [src/main/kotlin/cn/yiiguxing/plugin/translate/trans/openai/AzureServiceVersion.kt:5-10]().

Sources: [src/main/kotlin/cn/yiiguxing/plugin/translate/trans/openai/ui/OpenAISettingsDialog.kt:73-95](), [src/main/kotlin/cn/yiiguxing/plugin/translate/trans/openai/ui/OpenAISettingsUiImpl.kt:35-136]()

## API Request Structure

### Chat Completion
Requests are built using `ChatCompletionRequestBuilder`.
*   **OpenAI**: Sent to `{endpoint}/v1/chat/completions` with `Authorization: Bearer {apiKey}` [src/main/kotlin/cn/yiiguxing/plugin/translate/trans/openai/OpenAiService.kt:94-97]().
*   **Azure**: Sent to `{endpoint}/openai/deployments/{deploymentId}/chat/completions?api-version={version}` with `api-key` header [src/main/kotlin/cn/yiiguxing/plugin/translate/trans/openai/OpenAiService.kt:120-129]().

### Text-to-Speech (TTS)
Requests use the `SpeechRequest` data class, containing `model`, `input`, `voice`, and `speed` [src/main/kotlin/cn/yiiguxing/plugin/translate/trans/openai/audio/SpeechRequest.kt:8-13]().
*   **Models**: `tts-1`, `tts-1-hd`, and `gpt-4o-mini-tts` [src/main/kotlin/cn/yiiguxing/plugin/translate/trans/openai/OpenAiModel.kt:37-45]().
*   **Voices**: 13 voices including `Alloy`, `Echo`, `Nova`, and `Shimmer` [src/main/kotlin/cn/yiiguxing/plugin/translate/trans/openai/OpenAiTtsVoice.kt:8-21]().
*   **Speed**: Controlled via `OpenAiTTSSpeed` which maps a slider value (0-200) to the API's 0.25-4.0 range [src/main/kotlin/cn/yiiguxing/plugin/translate/trans/openai/OpenAiService.kt:107-108]().

```mermaid
sequenceDiagram
    participant Player as OpenAiTTSPlayer
    participant Service as OpenAiService
    participant HTTP as OpenAiHttp
    
    Player->>Service: speech(text, indicator)
    Service->>Service: Resolve endpoint & path
    Note over Service: OpenAI: /v1/audio/speech<br/>Azure: .../audio/speech
    Service->>HTTP: post(url, SpeechRequest)
    HTTP-->>Service: ByteArray (audio/mpeg)
    Service-->>Player: audioBytes
```

Sources: [src/main/kotlin/cn/yiiguxing/plugin/translate/trans/openai/OpenAiService.kt:100-115](), [src/main/kotlin/cn/yiiguxing/plugin/translate/trans/openai/OpenAiService.kt:132-143](), [src/main/kotlin/cn/yiiguxing/plugin/translate/trans/openai/chat/ChatCompletionRequest.kt:8-18]()

---

# Page: Translate and Replace

# Translate and Replace

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/main/kotlin/cn/yiiguxing/plugin/translate/action/AutoSelectAction.kt](src/main/kotlin/cn/yiiguxing/plugin/translate/action/AutoSelectAction.kt)
- [src/main/kotlin/cn/yiiguxing/plugin/translate/action/EditorTranslateAction.kt](src/main/kotlin/cn/yiiguxing/plugin/translate/action/EditorTranslateAction.kt)
- [src/main/kotlin/cn/yiiguxing/plugin/translate/action/ExclusiveTranslateAction.kt](src/main/kotlin/cn/yiiguxing/plugin/translate/action/ExclusiveTranslateAction.kt)
- [src/main/kotlin/cn/yiiguxing/plugin/translate/action/InclusiveTranslateAction.kt](src/main/kotlin/cn/yiiguxing/plugin/translate/action/InclusiveTranslateAction.kt)
- [src/main/kotlin/cn/yiiguxing/plugin/translate/action/ReplaceWithTranslationAction.kt](src/main/kotlin/cn/yiiguxing/plugin/translate/action/ReplaceWithTranslationAction.kt)
- [src/main/kotlin/cn/yiiguxing/plugin/translate/action/ShowTranslationDialogAction.kt](src/main/kotlin/cn/yiiguxing/plugin/translate/action/ShowTranslationDialogAction.kt)
- [src/main/kotlin/cn/yiiguxing/plugin/translate/action/ShowWordOfTheDayAction.kt](src/main/kotlin/cn/yiiguxing/plugin/translate/action/ShowWordOfTheDayAction.kt)
- [src/main/kotlin/cn/yiiguxing/plugin/translate/action/TerminalTranslationAction.kt](src/main/kotlin/cn/yiiguxing/plugin/translate/action/TerminalTranslationAction.kt)
- [src/main/kotlin/cn/yiiguxing/plugin/translate/action/TranslateAction.kt](src/main/kotlin/cn/yiiguxing/plugin/translate/action/TranslateAction.kt)
- [src/main/kotlin/cn/yiiguxing/plugin/translate/action/TranslateTextComponentAction.kt](src/main/kotlin/cn/yiiguxing/plugin/translate/action/TranslateTextComponentAction.kt)
- [src/main/kotlin/cn/yiiguxing/plugin/translate/activity/WordOfTheDayStartupActivity.kt](src/main/kotlin/cn/yiiguxing/plugin/translate/activity/WordOfTheDayStartupActivity.kt)
- [src/main/kotlin/cn/yiiguxing/plugin/translate/service/CacheService.kt](src/main/kotlin/cn/yiiguxing/plugin/translate/service/CacheService.kt)
- [src/main/kotlin/cn/yiiguxing/plugin/translate/ui/Popups.kt](src/main/kotlin/cn/yiiguxing/plugin/translate/ui/Popups.kt)
- [src/main/kotlin/cn/yiiguxing/plugin/translate/ui/StyledViewer.kt](src/main/kotlin/cn/yiiguxing/plugin/translate/ui/StyledViewer.kt)
- [src/main/kotlin/cn/yiiguxing/plugin/translate/util/CamelCaseSplitter.kt](src/main/kotlin/cn/yiiguxing/plugin/translate/util/CamelCaseSplitter.kt)
- [src/main/kotlin/cn/yiiguxing/plugin/translate/util/Strings.kt](src/main/kotlin/cn/yiiguxing/plugin/translate/util/Strings.kt)
- [src/main/kotlin/cn/yiiguxing/plugin/translate/util/Translations.kt](src/main/kotlin/cn/yiiguxing/plugin/translate/util/Translations.kt)
- [src/main/kotlin/cn/yiiguxing/plugin/translate/util/WordSelections.kt](src/main/kotlin/cn/yiiguxing/plugin/translate/util/WordSelections.kt)
- [src/main/resources/META-INF/actions/jupyter.xml](src/main/resources/META-INF/actions/jupyter.xml)
- [src/main/resources/META-INF/actions/lang.xml](src/main/resources/META-INF/actions/lang.xml)
- [src/test/kotlin/cn/yiiguxing/plugin/translate/trans/TKTest.kt](src/test/kotlin/cn/yiiguxing/plugin/translate/trans/TKTest.kt)
- [src/test/kotlin/cn/yiiguxing/plugin/translate/util/StringsTest.kt](src/test/kotlin/cn/yiiguxing/plugin/translate/util/StringsTest.kt)

</details>



This page details the translate and replace functionality within the Translation Plugin. This system allows for the modification of code and text directly within the IDE, supporting sophisticated word selection, visual feedback via highlighting, and context-aware replacement strategies.

## Action Hierarchy and Selection Logic

The translation actions are built upon a structured hierarchy that manages how text is selected from the editor and how the translation is subsequently presented.

### Class Hierarchy

The core of the selection and translation logic is defined in `AutoSelectAction` and its derivatives:

*   **`AutoSelectAction`**: An abstract base class that provides the foundation for actions requiring automatic text selection from the current caret position [src/main/kotlin/cn/yiiguxing/plugin/translate/action/AutoSelectAction.kt:15-18](). It uses `SelectWordUtil` to identify word boundaries based on a `CharCondition` [src/main/kotlin/cn/yiiguxing/plugin/translate/util/WordSelections.kt:78-92]().
*   **`TranslateAction`**: Extends `AutoSelectAction` to perform translation and display the result in a balloon or dialog [src/main/kotlin/cn/yiiguxing/plugin/translate/action/TranslateAction.kt:34-37](). It defaults to `SelectionMode.INCLUSIVE` [src/main/kotlin/cn/yiiguxing/plugin/translate/action/TranslateAction.kt:39-40]().
*   **`EditorTranslateAction`**: A specialized `TranslateAction` that prioritizes selection from the maximum range (inclusive) and is typically bound to the main editor context [src/main/kotlin/cn/yiiguxing/plugin/translate/action/EditorTranslateAction.kt:11-14]().
*   **`InclusiveTranslateAction` / `ExclusiveTranslateAction`**: Concrete implementations that force specific `SelectionMode` behaviors regardless of global settings.

### Selection Modes

The plugin supports two primary `SelectionMode` variants for identifying the text to be translated [src/main/kotlin/cn/yiiguxing/plugin/translate/util/WordSelections.kt:44-60]():

| Mode | Behavior | Implementation Detail |
| :--- | :--- | :--- |
| `EXCLUSIVE` | Selects the single nearest word at the caret. | Uses `SelectWordUtil.addWordOrLexemeSelection` with `isExclusive = true` [src/main/kotlin/cn/yiiguxing/plugin/translate/util/WordSelections.kt:85-85](). |
| `INCLUSIVE` | Expands selection to the maximum range of related words (e.g., an entire identifier). | Selects the largest range from the results of `addWordOrLexemeSelection` [src/main/kotlin/cn/yiiguxing/plugin/translate/util/WordSelections.kt:90-90](). |

### Selection Data Flow

The following diagram illustrates how a user action triggers the transition from the "Natural Language Space" (the text in the editor) to the "Code Entity Space" (the translation and replacement logic).

```mermaid
sequenceDiagram
    participant E as "Editor (com.intellij.openapi.editor.Editor)"
    participant A as "AutoSelectAction"
    participant W as "WordSelections.kt"
    participant U as "TranslationUIManager"

    E->>A: actionPerformed(AnActionEvent)
    A->>W: getSelectionFromCurrentCaret(selectionMode, condition)
    W->>W: SelectWordUtil.addWordOrLexemeSelection()
    W-->>A: TextRange
    A->>A: onActionPerformed(event, editor, selectionRange)
    A->>U: showBalloon(editor, text, tracker)
```

Sources: [src/main/kotlin/cn/yiiguxing/plugin/translate/action/AutoSelectAction.kt:53-60](), [src/main/kotlin/cn/yiiguxing/plugin/translate/util/WordSelections.kt:78-92](), [src/main/kotlin/cn/yiiguxing/plugin/translate/action/TranslateAction.kt:42-98]()

## Visual Highlighting and Feedback

When a translation action is triggered, the plugin provides immediate visual feedback by highlighting the text being processed.

### Highlighting Attributes
The plugin defines specific `TextAttributes` based on the selection scope [src/main/kotlin/cn/yiiguxing/plugin/translate/action/TranslateAction.kt:19-27]():
*   **Single-line/Block**: Uses `EffectType.LINE_UNDERSCORE` with a theme-aware orange color (`JBColor(0xFFEE6000, 0xFFCC7832)`) [src/main/kotlin/cn/yiiguxing/plugin/translate/action/TranslateAction.kt:21-22]().
*   **Multi-line**: Uses `EffectType.BOXED` to encompass larger blocks of text [src/main/kotlin/cn/yiiguxing/plugin/translate/action/TranslateAction.kt:25-26]().

### Lifecycle Management
Highlighters are managed using the `MarkupModel` of the editor. They are added before the translation request and registered with a `Disposer` linked to the translation balloon. This ensures that highlighters are removed automatically when the balloon is closed or disposed [src/main/kotlin/cn/yiiguxing/plugin/translate/action/TranslateAction.kt:79-98]().

## Terminal and Component Translation

Beyond the standard editor, the plugin extends "Translate and Replace" capabilities to other IDE components.

### Terminal Translation
The `TerminalTranslationAction` (and associated `TerminalTranslationHandler`) allows users to translate text within the integrated terminal. This is particularly useful for deciphering error messages or command outputs.

### Text Component Support
The `TranslateTextComponentAction` provides translation support for non-editor UI elements such as text fields, hint balloons, and input boxes [src/main/kotlin/cn/yiiguxing/plugin/translate/action/TranslateTextComponentAction.kt:20-24]().
*   **Implementation**: It uses a `Handler` that inherits from `EditorActionHandler` but is specifically optimized for `TextComponentEditor` instances [src/main/kotlin/cn/yiiguxing/plugin/translate/action/TranslateTextComponentAction.kt:30-32]().
*   **Focus Handling**: To prevent focus issues in popup windows (which could prevent `ESC` from closing the dialog), the action defers the display of the translation dialog using `invokeLater` [src/main/kotlin/cn/yiiguxing/plugin/translate/action/TranslateTextComponentAction.kt:48-52]().

## String Processing for Translation

Before text is sent to a translation engine, it undergoes processing to ensure clean input. This is handled by utility functions in `Strings.kt`.

### Sentence Splitting
For large blocks of text, the plugin implements a recursive splitting strategy to stay within engine limits while preserving semantic integrity:
1.  **Punctuation**: First attempts to split by common punctuation (e.g., `.` `?` `!` `。` `！`) [src/main/kotlin/cn/yiiguxing/plugin/translate/util/Strings.kt:97-97]().
2.  **Space**: If segments are still too long, it splits by whitespace [src/main/kotlin/cn/yiiguxing/plugin/translate/util/Strings.kt:98-98]().
3.  **Length**: As a last resort, it performs a hard split based on maximum character length [src/main/kotlin/cn/yiiguxing/plugin/translate/util/Strings.kt:117-121]().

### Sanitization
*   **`singleLine()`**: Replaces all line breaks (`\r\n`, `\r`, `\n`) with a single space [src/main/kotlin/cn/yiiguxing/plugin/translate/util/Strings.kt:123-123]().
*   **`compressWhitespace()`**: Reduces multiple consecutive whitespaces into one [src/main/kotlin/cn/yiiguxing/plugin/translate/util/Strings.kt:125-125]().

## System Architecture: Translation Flow

The following diagram bridges the IDE's UI actions with the underlying translation services.

```mermaid
graph TD
    subgraph "IDE UI Space"
        Action["TranslateAction/EditorTranslateAction"]
        Balloon["TranslationBalloon"]
        Dialog["TranslationDialog"]
    end

    subgraph "Core Logic Space"
        Manager["TranslationUIManager"]
        Selection["WordSelections.kt"]
        Strings["Strings.kt"]
    end

    subgraph "Service Space"
        Cache["CacheService"]
        Engine["Translation Engine (e.g., Google, OpenAI)"]
    end

    Action -->|1. Get Selection| Selection
    Action -->|2. Sanitize| Strings
    Action -->|3. Request UI| Manager
    Manager -->|4. Check Cache| Cache
    Manager -->|5. Show| Balloon
    Manager -->|5. Show| Dialog
    Balloon -->|6. Fetch| Engine
    Dialog -->|6. Fetch| Engine
```

Sources: [src/main/kotlin/cn/yiiguxing/plugin/translate/action/TranslateAction.kt:42-98](), [src/main/kotlin/cn/yiiguxing/plugin/translate/service/TranslationUIManager.kt:1-100](), [src/main/kotlin/cn/yiiguxing/plugin/translate/service/CacheService.kt:50-52]()

---

# Page: Documentation Translation

# Documentation Translation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/main/kotlin/cn/yiiguxing/plugin/translate/action/ToggleableTranslationAction.kt](src/main/kotlin/cn/yiiguxing/plugin/translate/action/ToggleableTranslationAction.kt)
- [src/main/kotlin/cn/yiiguxing/plugin/translate/documentation/Documentations.kt](src/main/kotlin/cn/yiiguxing/plugin/translate/documentation/Documentations.kt)
- [src/main/kotlin/cn/yiiguxing/plugin/translate/documentation/TranslatableDocumentationTarget.kt](src/main/kotlin/cn/yiiguxing/plugin/translate/documentation/TranslatableDocumentationTarget.kt)
- [src/main/kotlin/cn/yiiguxing/plugin/translate/documentation/TranslatableInlineDocumentation.kt](src/main/kotlin/cn/yiiguxing/plugin/translate/documentation/TranslatableInlineDocumentation.kt)
- [src/main/kotlin/cn/yiiguxing/plugin/translate/documentation/actions/FileInlineDocumentationTranslateActionProvider.kt](src/main/kotlin/cn/yiiguxing/plugin/translate/documentation/actions/FileInlineDocumentationTranslateActionProvider.kt)
- [src/main/kotlin/cn/yiiguxing/plugin/translate/documentation/actions/ShowTranslatedQuickDocInfoAction.kt](src/main/kotlin/cn/yiiguxing/plugin/translate/documentation/actions/ShowTranslatedQuickDocInfoAction.kt)
- [src/main/kotlin/cn/yiiguxing/plugin/translate/documentation/actions/ToggleQuickDocTranslationAction.kt](src/main/kotlin/cn/yiiguxing/plugin/translate/documentation/actions/ToggleQuickDocTranslationAction.kt)
- [src/main/kotlin/cn/yiiguxing/plugin/translate/documentation/actions/TranslateDocumentationActionProvider.kt](src/main/kotlin/cn/yiiguxing/plugin/translate/documentation/actions/TranslateDocumentationActionProvider.kt)
- [src/main/kotlin/cn/yiiguxing/plugin/translate/documentation/actions/TranslateRenderedDocAction.kt](src/main/kotlin/cn/yiiguxing/plugin/translate/documentation/actions/TranslateRenderedDocAction.kt)
- [src/main/kotlin/cn/yiiguxing/plugin/translate/documentation/filter/JavaScriptDocumentationElementFilter.kt](src/main/kotlin/cn/yiiguxing/plugin/translate/documentation/filter/JavaScriptDocumentationElementFilter.kt)
- [src/main/kotlin/cn/yiiguxing/plugin/translate/documentation/filter/PhpDocumentationElementFilter.kt](src/main/kotlin/cn/yiiguxing/plugin/translate/documentation/filter/PhpDocumentationElementFilter.kt)
- [src/main/kotlin/cn/yiiguxing/plugin/translate/documentation/handler/TranslatableDocumentationLinkHandler.kt](src/main/kotlin/cn/yiiguxing/plugin/translate/documentation/handler/TranslatableDocumentationLinkHandler.kt)
- [src/main/kotlin/cn/yiiguxing/plugin/translate/documentation/inlineDocumentationRendering.kt](src/main/kotlin/cn/yiiguxing/plugin/translate/documentation/inlineDocumentationRendering.kt)
- [src/main/kotlin/cn/yiiguxing/plugin/translate/documentation/inlineDocumentationTranslations.kt](src/main/kotlin/cn/yiiguxing/plugin/translate/documentation/inlineDocumentationTranslations.kt)
- [src/main/kotlin/cn/yiiguxing/plugin/translate/documentation/provider/TranslatableIdeDocumentationTargetProvider.kt](src/main/kotlin/cn/yiiguxing/plugin/translate/documentation/provider/TranslatableIdeDocumentationTargetProvider.kt)
- [src/main/kotlin/cn/yiiguxing/plugin/translate/documentation/provider/TranslatableInlineDocumentationProvider.kt](src/main/kotlin/cn/yiiguxing/plugin/translate/documentation/provider/TranslatableInlineDocumentationProvider.kt)
- [src/main/kotlin/cn/yiiguxing/plugin/translate/documentation/provider/TranslatablePsiDocumentationTargetProvider.kt](src/main/kotlin/cn/yiiguxing/plugin/translate/documentation/provider/TranslatablePsiDocumentationTargetProvider.kt)
- [src/main/kotlin/cn/yiiguxing/plugin/translate/documentation/service/TranslatableInlineDocumentationFinder.kt](src/main/kotlin/cn/yiiguxing/plugin/translate/documentation/service/TranslatableInlineDocumentationFinder.kt)
- [src/main/kotlin/cn/yiiguxing/plugin/translate/openapi/documentation/DocumentationElementFilter.kt](src/main/kotlin/cn/yiiguxing/plugin/translate/openapi/documentation/DocumentationElementFilter.kt)
- [src/main/kotlin/cn/yiiguxing/plugin/translate/openapi/documentation/DocumentationTranslationService.kt](src/main/kotlin/cn/yiiguxing/plugin/translate/openapi/documentation/DocumentationTranslationService.kt)
- [src/main/kotlin/cn/yiiguxing/plugin/translate/util/PSI.kt](src/main/kotlin/cn/yiiguxing/plugin/translate/util/PSI.kt)
- [src/main/kotlin/cn/yiiguxing/plugin/translate/view/utils/JBCefScrollbarsHelper.kt](src/main/kotlin/cn/yiiguxing/plugin/translate/view/utils/JBCefScrollbarsHelper.kt)
- [src/main/resources/META-INF/docs/javaScript-doc.xml](src/main/resources/META-INF/docs/javaScript-doc.xml)
- [src/main/resources/META-INF/docs/php-doc.xml](src/main/resources/META-INF/docs/php-doc.xml)

</details>



This document describes the Documentation Translation system in the Translation Plugin, which enables users to translate code documentation within the IDE. The system supports translating Quick Documentation popups, rendered inline documentation in the editor, and documentation links using a wrapper pattern.

## System Overview

The Documentation Translation system utilizes the IntelliJ Platform's Documentation API to intercept, parse, and translate HTML documentation content. It maintains translation states and integrates with language-specific filters to preserve technical elements (like code blocks) during translation.

```mermaid
graph TD
    subgraph "Documentation Translation Infrastructure"
        TargetProvider["TranslatableIdeDocumentationTargetProvider"]
        TargetWrapper["TranslatableDocumentationTarget"]
        DocService["DocumentationTranslationService"]
        InlineService["TranslatableInlineDocumentationProvider"]
    end

    subgraph "Translation Execution"
        DocTranslator["DocumentationTranslator (Interface)"]
        HTMLParser["Documentations (JSoup)"]
        Filters["DocumentationElementFilter (PHP/JS)"]
    end

    TargetProvider -->|"Wraps"| TargetWrapper
    TargetWrapper -->|"Calls"| DocService
    DocService -->|"Uses"| DocTranslator
    DocTranslator -->|"Parses with"| HTMLParser
    DocTranslator -->|"Filters with"| Filters
    InlineService -->|"Wraps"| TransInlineDoc["TranslatableInlineDocumentation"]
```

Sources: [src/main/kotlin/cn/yiiguxing/plugin/translate/documentation/TranslatableDocumentationTarget.kt:46-89](), [src/main/kotlin/cn/yiiguxing/plugin/translate/openapi/documentation/DocumentationTranslationService.kt:16-107](), [src/main/kotlin/cn/yiiguxing/plugin/translate/documentation/provider/TranslatableIdeDocumentationTargetProvider.kt:19-59]()

## Core Components

### TranslatableDocumentationTarget

`TranslatableDocumentationTarget` is a wrapper class that implements the `DocumentationTarget` interface. It delegates standard documentation tasks to the original target while intercepting `computeDocumentation()` to perform translation.

- **Wrapper Pattern**: It uses the `by` delegation keyword to wrap an existing `DocumentationTarget` [src/main/kotlin/cn/yiiguxing/plugin/translate/documentation/TranslatableDocumentationTarget.kt:46-49]().
- **Async Handling**: Translation is performed within `DocumentationResult.asyncDocumentation` to prevent UI blocking [src/main/kotlin/cn/yiiguxing/plugin/translate/documentation/TranslatableDocumentationTarget.kt:98-141]().
- **State Management**: It uses `TranslatableDocumentationTargetPointer` to maintain the translation state (`translate: Boolean`) across documentation updates [src/main/kotlin/cn/yiiguxing/plugin/translate/documentation/TranslatableDocumentationTarget.kt:145-180]().

### DocumentationTranslationService

The `DocumentationTranslationService` is an application-level service that provides a high-level API for documentation translation tasks.

- **Translation Check**: Provides `isTranslated()` methods to check if an HTML string or JSoup `Document` has already been processed [src/main/kotlin/cn/yiiguxing/plugin/translate/openapi/documentation/DocumentationTranslationService.kt:27-40]().
- **Entry Point**: Acts as the primary entry point for the plugin's documentation translation logic, delegating to the active `Translator` [src/main/kotlin/cn/yiiguxing/plugin/translate/openapi/documentation/DocumentationTranslationService.kt:63-89]().

### Documentations (Utility)

The `Documentations` object provides low-level HTML manipulation using the JSoup library.

- **Parsing**: Converts raw documentation strings into JSoup `Document` objects [src/main/kotlin/cn/yiiguxing/plugin/translate/documentation/Documentations.kt:78-78]().
- **Metadata**: Manages custom HTML attributes like `translated` and `translation-provider` to track translation status [src/main/kotlin/cn/yiiguxing/plugin/translate/documentation/Documentations.kt:54-73]().
- **UI Integration**: Injects "Translating..." messages and icons directly into the documentation HTML [src/main/kotlin/cn/yiiguxing/plugin/translate/documentation/Documentations.kt:166-177]().

Sources: [src/main/kotlin/cn/yiiguxing/plugin/translate/documentation/Documentations.kt:21-113](), [src/main/kotlin/cn/yiiguxing/plugin/translate/openapi/documentation/DocumentationTranslationService.kt:16-24]()

## Inline Documentation Translation

Inline documentation (rendered documentation comments directly in the editor) is handled via `TranslatableInlineDocumentationProvider`.

1. **Provider Wrapping**: The provider iterates through all registered `InlineDocumentationProvider` extensions and wraps their items in `TranslatableInlineDocumentation` [src/main/kotlin/cn/yiiguxing/plugin/translate/documentation/provider/TranslatableInlineDocumentationProvider.kt:11-38]().
2. **Translation Info**: Translation results for inline docs are stored in `InlineDocTranslationInfo` and attached to PSI elements using `TRANSLATION_INFO_KEY` [src/main/kotlin/cn/yiiguxing/plugin/translate/documentation/TranslatableInlineDocumentation.kt:10-36]().
3. **Render Interception**: `TranslatableInlineDocumentation.renderText()` checks for translated text in the attached info before falling back to the original content [src/main/kotlin/cn/yiiguxing/plugin/translate/documentation/TranslatableInlineDocumentation.kt:63-79]().

```mermaid
sequenceDiagram
    participant Editor as "DocRenderItem (Editor)"
    participant Action as "TranslateRenderedDocAction"
    participant Info as "InlineDocTranslationInfo"
    participant Service as "ITPCoroutineService"

    Action->>Info: setPsiInlineDocumentationTranslationInfo(Loading)
    Action->>Service: launch(Dispatchers.IO)
    Service->>Service: translateInlineDocumentation(renderedText)
    Service->>Info: setPsiInlineDocumentationTranslationInfo(Translated)
    Service->>Editor: updateRendering()
    Editor->>Info: getPsiInlineDocumentationTranslationInfo()
    Info-->>Editor: return translatedText
```

Sources: [src/main/kotlin/cn/yiiguxing/plugin/translate/documentation/actions/TranslateRenderedDocAction.kt:53-95](), [src/main/kotlin/cn/yiiguxing/plugin/translate/documentation/TranslatableInlineDocumentation.kt:68-79]()

## Language-Specific Filters

To prevent the translation of code snippets, keywords, and technical identifiers, the system uses `DocumentationElementFilter`.

- **PHP**: `PhpDocumentationElementFilter` handles specific PHPDoc structures [src/main/resources/META-INF/docs/php-doc.xml]().
- **JavaScript**: `JavaScriptDocumentationElementFilter` handles JSDoc specific elements [src/main/resources/META-INF/docs/javaScript-doc.xml]().
- **HTML Parsing**: During translation, elements matching the filter's criteria are excluded from the text sent to the translation engine [src/main/kotlin/cn/yiiguxing/plugin/translate/openapi/documentation/DocumentationTranslationService.kt:51-60]().

## Action System Integration

Documentation translation is exposed via several specialized actions:

| Action Class | Purpose | Implementation Detail |
| :--- | :--- | :--- |
| `ToggleQuickDocTranslationAction` | Toggles translation in the Quick Doc popup | Uses `DOCUMENTATION_BROWSER` data key [src/main/kotlin/cn/yiiguxing/plugin/translate/documentation/actions/ToggleQuickDocTranslationAction.kt:28-65]() |
| `TranslateRenderedDocAction` | Toggles translation for a specific rendered comment | Triggers a re-render of the editor inlay [src/main/kotlin/cn/yiiguxing/plugin/translate/documentation/actions/TranslateRenderedDocAction.kt:53-95]() |
| `FileInlineDocumentationTranslateAction` | Translates all rendered docs in the current file | Limits to 50 items and uses `DocRenderItemManager` [src/main/kotlin/cn/yiiguxing/plugin/translate/documentation/actions/FileInlineDocumentationTranslateActionProvider.kt:62-110]() |
| `ShowTranslatedQuickDocInfoAction` | Forces display of translated Quick Doc | Uses reflection for compatibility with `showQuickDoc` [src/main/kotlin/cn/yiiguxing/plugin/translate/documentation/actions/ShowTranslatedQuickDocInfoAction.kt:32-69]() |

## Link Handling

Documentation often contains links to other code entities. `TranslatableDocumentationLinkHandler` ensures that when a user clicks a link within a translated documentation page, the resulting page is also wrapped for translation.

- **Recursion Avoidance**: It skips itself when iterating through `DocumentationLinkHandler.EP_NAME` [src/main/kotlin/cn/yiiguxing/plugin/translate/documentation/handler/TranslatableDocumentationLinkHandler.kt:59-72]().
- **Result Wrapping**: It handles both `ResolvedTarget` and `AsyncLinkResolveResult`, wrapping the resolved `DocumentationTarget` in a `TranslatableDocumentationTarget` [src/main/kotlin/cn/yiiguxing/plugin/translate/documentation/handler/TranslatableDocumentationLinkHandler.kt:88-121]().

Sources: [src/main/kotlin/cn/yiiguxing/plugin/translate/documentation/handler/TranslatableDocumentationLinkHandler.kt:24-56](), [src/main/kotlin/cn/yiiguxing/plugin/translate/documentation/handler/TranslatableDocumentationLinkHandler.kt:74-83]()

---

# Page: User Interface

# User Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/main/kotlin/cn/yiiguxing/plugin/translate/Contract.kt](src/main/kotlin/cn/yiiguxing/plugin/translate/Contract.kt)
- [src/main/kotlin/cn/yiiguxing/plugin/translate/TranslationPresenter.kt](src/main/kotlin/cn/yiiguxing/plugin/translate/TranslationPresenter.kt)
- [src/main/kotlin/cn/yiiguxing/plugin/translate/ui/Extensions.kt](src/main/kotlin/cn/yiiguxing/plugin/translate/ui/Extensions.kt)
- [src/main/kotlin/cn/yiiguxing/plugin/translate/ui/FrameLayout.kt](src/main/kotlin/cn/yiiguxing/plugin/translate/ui/FrameLayout.kt)
- [src/main/kotlin/cn/yiiguxing/plugin/translate/ui/ProcessComponent.kt](src/main/kotlin/cn/yiiguxing/plugin/translate/ui/ProcessComponent.kt)
- [src/main/kotlin/cn/yiiguxing/plugin/translate/ui/ScrollPane.kt](src/main/kotlin/cn/yiiguxing/plugin/translate/ui/ScrollPane.kt)
- [src/main/kotlin/cn/yiiguxing/plugin/translate/ui/TranslationBalloon.kt](src/main/kotlin/cn/yiiguxing/plugin/translate/ui/TranslationBalloon.kt)
- [src/main/kotlin/cn/yiiguxing/plugin/translate/ui/TranslationDialog.kt](src/main/kotlin/cn/yiiguxing/plugin/translate/ui/TranslationDialog.kt)
- [src/main/kotlin/cn/yiiguxing/plugin/translate/ui/TransliterationLabel.kt](src/main/kotlin/cn/yiiguxing/plugin/translate/ui/TransliterationLabel.kt)
- [src/main/kotlin/cn/yiiguxing/plugin/translate/ui/UI.kt](src/main/kotlin/cn/yiiguxing/plugin/translate/ui/UI.kt)
- [src/main/kotlin/cn/yiiguxing/plugin/translate/ui/wordbook/WordDetailsDialog.kt](src/main/kotlin/cn/yiiguxing/plugin/translate/ui/wordbook/WordDetailsDialog.kt)
- [src/main/kotlin/cn/yiiguxing/plugin/translate/ui/wordbook/WordDetailsUI.kt](src/main/kotlin/cn/yiiguxing/plugin/translate/ui/wordbook/WordDetailsUI.kt)
- [src/main/kotlin/cn/yiiguxing/plugin/translate/ui/wordbook/WordOfTheDayDialog.kt](src/main/kotlin/cn/yiiguxing/plugin/translate/ui/wordbook/WordOfTheDayDialog.kt)
- [src/main/kotlin/cn/yiiguxing/plugin/translate/wordbook/WordBookItem.kt](src/main/kotlin/cn/yiiguxing/plugin/translate/wordbook/WordBookItem.kt)

</details>



This document provides a comprehensive overview of the Translation Plugin's user interface system. It covers the main UI components, their organization, and how they interact to deliver translation functionality to users within IntelliJ-based IDEs.

## UI Components Overview

The Translation Plugin provides two primary user interfaces for translation:

1.  **Translation Dialog** - A comprehensive dialog window with all translation features.
2.  **Translation Balloon** - A lightweight popup that appears near selected text in the editor.

Both interfaces follow a Model-View-Presenter (MVP) pattern, sharing a common `Presenter` implementation (`TranslationPresenter`) and `View` contract.

```mermaid
graph TD
    subgraph "UI Architecture (MVP)"
        ContractView["View (Interface)"]
        ContractPresenter["Presenter (Interface)"]
        TDialog["TranslationDialog"]
        TBalloon["TranslationBalloon"]
        TPresenter["TranslationPresenter"]
        
        TDialog -- "implements" --> ContractView
        TBalloon -- "implements" --> ContractView
        TPresenter -- "implements" --> ContractPresenter
        
        TDialog -- "uses" --> TPresenter
        TBalloon -- "uses" --> TPresenter
    end

    subgraph "Natural Language Space to Code Entity Space"
        DialogUI["Translation Dialog Window"] --- TDialog
        PopupUI["Balloon Popup"] --- TBalloon
        LogicUI["UI Logic Coordinator"] --- TPresenter
    end
```

Sources:
- [src/main/kotlin/cn/yiiguxing/plugin/translate/Contract.kt:12-94]()
- [src/main/kotlin/cn/yiiguxing/plugin/translate/TranslationPresenter.kt:13-153]()
- [src/main/kotlin/cn/yiiguxing/plugin/translate/ui/TranslationDialog.kt:58-68]()
- [src/main/kotlin/cn/yiiguxing/plugin/translate/ui/TranslationBalloon.kt:37-43]()

## Translation Dialog

The **Translation Dialog** is the primary interface for manual translation input and history management. It is implemented as a non-modal `DialogWrapper` that can be pinned to stay open.

- **MVP Architecture**: It uses `TranslationPresenter` to handle translation requests and `TranslationDialogUiImpl` to manage the complex layout.
- **State Management**: It tracks user-set target languages via `hasUserSetTargetLang` and persists window states using `TranslationStates`.
- **Interactions**: Supports language swapping, history navigation, and direct integration with the WordBook.

For details, see [Translation Dialog](#3.1).

Sources:
- [src/main/kotlin/cn/yiiguxing/plugin/translate/ui/TranslationDialog.kt:58-128]()
- [src/main/kotlin/cn/yiiguxing/plugin/translate/ui/TranslationDialog.kt:167-185]()

## Translation Balloon

The **Translation Balloon** provides a lightweight, context-sensitive translation interface. It is typically triggered by selecting text in the editor.

- **Layout States**: Uses a `FixedSizeCardLayout` to switch between `CARD_PROCESSING`, `CARD_TRANSLATION`, and `CARD_ERROR` states.
- **Promotion**: Includes a pin button (`pinButton`) that promotes the current translation from a temporary balloon to the persistent `TranslationDialog`.
- **Automatic Translation**: Triggers translation immediately upon display using the text provided during construction.

For details, see [Translation Balloon](#3.2).

Sources:
- [src/main/kotlin/cn/yiiguxing/plugin/translate/ui/TranslationBalloon.kt:37-57]()
- [src/main/kotlin/cn/yiiguxing/plugin/translate/ui/TranslationBalloon.kt:105-122]()
- [src/main/kotlin/cn/yiiguxing/plugin/translate/ui/TranslationBalloon.kt:181-194]()

## Display Formatting and Utilities

The plugin utilizes a sophisticated set of UI utilities and custom components to ensure a consistent look and feel across different IDE themes.

- **Custom Components**: Includes `TTSButton` for audio playback, `ProcessComponent` for loading states, and specialized `ScrollPane` implementations with fading edges.
- **Styling**: The `UI` object provides centralized access to scaled fonts (`JBFont`), borders, and `MigLayout` configurations.
- **Extensions**: Kotlin extensions in `Extensions.kt` provide convenience properties like `JComboBox.selected` and color alpha transformations.

For details, see [Display Formatting](#3.3).

```mermaid
graph LR
    subgraph "UI Utilities"
        UI_Obj["UI.kt (Object)"]
        Ext["Extensions.kt"]
        SPane["ScrollPane.kt"]
    end

    subgraph "Formatting Entities"
        FontPair["UI.FontPair"]
        Viewport["ScrollPane.Viewport"]
        StyledViewer["StyledViewer.kt"]
    end

    UI_Obj --> FontPair
    SPane --> Viewport
    Ext --> UI_Obj
```

Sources:
- [src/main/kotlin/cn/yiiguxing/plugin/translate/ui/UI.kt:28-127]()
- [src/main/kotlin/cn/yiiguxing/plugin/translate/ui/Extensions.kt:18-65]()
- [src/main/kotlin/cn/yiiguxing/plugin/translate/ui/ScrollPane.kt:14-68]()
- [src/main/kotlin/cn/yiiguxing/plugin/translate/ui/ProcessComponent.kt:17-41]()

## WordBook User Interfaces

Specific dialogs exist to manage saved vocabulary:
- **WordDetailsDialog**: A modal dialog for editing `WordBookItem` properties, including phonetic strings, explanations, and tags. It uses a `TagsCompletionProvider` for tag management.
- **WordOfTheDayDialog**: A non-modal dialog that cycles through a list of words, supporting a "mask" mode where explanations are hidden until requested by the user.

Sources:
- [src/main/kotlin/cn/yiiguxing/plugin/translate/ui/wordbook/WordDetailsDialog.kt:36-62]()
- [src/main/kotlin/cn/yiiguxing/plugin/translate/ui/wordbook/WordOfTheDayDialog.kt:27-54]()
- [src/main/kotlin/cn/yiiguxing/plugin/translate/ui/wordbook/WordOfTheDayDialog.kt:128-140]()

---

# Page: Translation Dialog

# Translation Dialog

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/main/kotlin/cn/yiiguxing/plugin/translate/Contract.kt](src/main/kotlin/cn/yiiguxing/plugin/translate/Contract.kt)
- [src/main/kotlin/cn/yiiguxing/plugin/translate/TranslationPresenter.kt](src/main/kotlin/cn/yiiguxing/plugin/translate/TranslationPresenter.kt)
- [src/main/kotlin/cn/yiiguxing/plugin/translate/action/FixedIconToggleAction.kt](src/main/kotlin/cn/yiiguxing/plugin/translate/action/FixedIconToggleAction.kt)
- [src/main/kotlin/cn/yiiguxing/plugin/translate/action/PinBalloonAction.kt](src/main/kotlin/cn/yiiguxing/plugin/translate/action/PinBalloonAction.kt)
- [src/main/kotlin/cn/yiiguxing/plugin/translate/action/TranslationPromoter.kt](src/main/kotlin/cn/yiiguxing/plugin/translate/action/TranslationPromoter.kt)
- [src/main/kotlin/cn/yiiguxing/plugin/translate/action/actions.kt](src/main/kotlin/cn/yiiguxing/plugin/translate/action/actions.kt)
- [src/main/kotlin/cn/yiiguxing/plugin/translate/ui/EmptyCaret.kt](src/main/kotlin/cn/yiiguxing/plugin/translate/ui/EmptyCaret.kt)
- [src/main/kotlin/cn/yiiguxing/plugin/translate/ui/LangComboBoxLink.kt](src/main/kotlin/cn/yiiguxing/plugin/translate/ui/LangComboBoxLink.kt)
- [src/main/kotlin/cn/yiiguxing/plugin/translate/ui/TranslationBalloon.kt](src/main/kotlin/cn/yiiguxing/plugin/translate/ui/TranslationBalloon.kt)
- [src/main/kotlin/cn/yiiguxing/plugin/translate/ui/TranslationDialog.kt](src/main/kotlin/cn/yiiguxing/plugin/translate/ui/TranslationDialog.kt)
- [src/main/kotlin/cn/yiiguxing/plugin/translate/ui/TranslationDialogUI.kt](src/main/kotlin/cn/yiiguxing/plugin/translate/ui/TranslationDialogUI.kt)
- [src/main/kotlin/cn/yiiguxing/plugin/translate/ui/TranslationDialogUiImpl.kt](src/main/kotlin/cn/yiiguxing/plugin/translate/ui/TranslationDialogUiImpl.kt)
- [src/main/kotlin/cn/yiiguxing/plugin/translate/ui/TranslationWidget.kt](src/main/kotlin/cn/yiiguxing/plugin/translate/ui/TranslationWidget.kt)
- [src/main/kotlin/cn/yiiguxing/plugin/translate/ui/TranslationWidgetFactory.kt](src/main/kotlin/cn/yiiguxing/plugin/translate/ui/TranslationWidgetFactory.kt)
- [src/main/kotlin/cn/yiiguxing/plugin/translate/ui/Viewer.kt](src/main/kotlin/cn/yiiguxing/plugin/translate/ui/Viewer.kt)
- [src/main/kotlin/cn/yiiguxing/plugin/translate/ui/WordFavoritesUi.kt](src/main/kotlin/cn/yiiguxing/plugin/translate/ui/WordFavoritesUi.kt)
- [src/main/kotlin/cn/yiiguxing/plugin/translate/update/UpdateListener.kt](src/main/kotlin/cn/yiiguxing/plugin/translate/update/UpdateListener.kt)

</details>



The Translation Dialog is the main user interface component of the Translation Plugin. It provides a comprehensive UI for users to input text, select source and target languages, view translations, access dictionary definitions, listen to text-to-speech pronunciations, and save translations to a wordbook.

For information about popup translation in a non-modal interface, see [Translation Balloon](#3.2).

## Dialog Overview and Architecture

The Translation Dialog follows the Model-View-Presenter (MVP) pattern and implements several interfaces:

```mermaid
classDiagram
    class DialogWrapper {
        +show()
        +close()
        +dispose()
    }
    
    class View {
        +showStartTranslate()
        +showTranslation()
        +showError()
    }
    
    class Disposable {
        +dispose()
    }
    
    class SettingsChangeListener {
        +onTranslatorChanged()
        +onTTSEngineChanged()
    }
    
    class TranslationDialogUI {
        +topPanel
        +translationPanel
        +sourceLangComboBox
        +targetLangComboBox
        +inputTextArea
        +translationTextArea
        +dictViewer
        +createMainPanel()
        +showProgress()
        +hideProgress()
    }
    
    class TranslationDialog {
        -presenter: Presenter
        -states: TranslationStates
        -lastTranslation: Translation
        -currentRequest: Request
        -alarm: Alarm
        
        +init()
        +translate(text)
        +translate(text, src, target)
        +showStartTranslate()
        +showTranslation()
        +showError()
        +updateOnTranslation()
        +copyTranslation()
        +showHistoryPopup()
        +show()
        +close()
    }
    
    DialogWrapper <|-- TranslationDialog
    View <|.. TranslationDialog
    Disposable <|.. TranslationDialog
    SettingsChangeListener <|.. TranslationDialog
    TranslationDialogUI <|-- TranslationDialog
```

Sources: [src/main/kotlin/cn/yiiguxing/plugin/translate/ui/TranslationDialog.kt:58-66](), [src/main/kotlin/cn/yiiguxing/plugin/translate/Contract.kt:73-93](), [src/main/kotlin/cn/yiiguxing/plugin/translate/ui/TranslationDialogUI.kt:9-54]()

## UI Components

The dialog's UI is split into several logical sections:

```mermaid
graph TD
    subgraph "TranslationDialogUiImpl"
        subgraph "TopPanel"
            SrcLang["sourceLangComboBox"]
            TgtLang["targetLangComboBox"]
            SwapBtn["swapButton"]
            DetectLang["detectedLanguageLabel"]
            LightningLbl["lightningLabel"]
            PinBtn["pinButton"]
            SettingsBtn["settingsButton"]
        end
        
        subgraph "MainPanel"
            subgraph "InputSection"
                InputArea["inputTextArea"]
                InputTTS["inputTTSButton"]
                SrcTranslit["srcTransliterationLabel"]
                ClearBtn["clearButton"]
                HistoryBtn["historyButton"]
            end
            
            subgraph "TranslationSection"
                TransArea["translationTextArea"]
                TransTTS["translationTTSButton"]
                TgtTranslit["targetTransliterationLabel"]
                CopyBtn["copyButton"]
                StarBtn["starButton"]
            end
        end
        
        subgraph "BottomComponents"
            SpellComp["spellComponent"]
            FixLangComp["fixLangComponent"]
            Progress["progressIcon"]
            ExpandDict["expandDictViewerButton"]
            CollapseDict["collapseDictViewerButton"]
        end
        
        subgraph "DictionaryPanel"
            DictViewer["dictViewer"]
            DictPanel["dictViewerPanel"]
        end
    end
```

Sources: [src/main/kotlin/cn/yiiguxing/plugin/translate/ui/TranslationDialogUiImpl.kt:30-101](), [src/main/kotlin/cn/yiiguxing/plugin/translate/ui/TranslationDialogUI.kt:9-39]()

### Top Panel Components

- **Language Selectors**: `sourceLangComboBox` and `targetLangComboBox` (implemented via `LangComboBoxLink`) allow users to choose source and target languages [src/main/kotlin/cn/yiiguxing/plugin/translate/ui/TranslationDialogUiImpl.kt:35-36]().
- **Swap Button**: Exchanges source and target languages [src/main/kotlin/cn/yiiguxing/plugin/translate/ui/TranslationDialogUiImpl.kt:37-39]().
- **Detected Language Label**: Shows the automatically detected language when source is set to `Lang.AUTO` [src/main/kotlin/cn/yiiguxing/plugin/translate/ui/TranslationDialogUiImpl.kt:74]().
- **Lightning Label**: Indicates automatic target language selection heuristics are active [src/main/kotlin/cn/yiiguxing/plugin/translate/ui/TranslationDialogUiImpl.kt:75-78]().
- **Pin Button**: Keeps the dialog open when switching focus, controlled via `TranslationStates.pinTranslationDialog` [src/main/kotlin/cn/yiiguxing/plugin/translate/ui/TranslationDialog.kt:147]().

Sources: [src/main/kotlin/cn/yiiguxing/plugin/translate/ui/TranslationDialogUiImpl.kt:35-84](), [src/main/kotlin/cn/yiiguxing/plugin/translate/ui/LangComboBoxLink.kt:23-47]()

### Content and Action Components

- **Input Text Area**: A `JBTextArea` where users enter text [src/main/kotlin/cn/yiiguxing/plugin/translate/ui/TranslationDialogUiImpl.kt:40]().
- **Translation Text Area**: A custom `TranslationTextArea` displaying results [src/main/kotlin/cn/yiiguxing/plugin/translate/ui/TranslationDialogUiImpl.kt:41]().
- **TTS Buttons**: `inputTTSButton` and `translationTTSButton` trigger text-to-speech for their respective sides [src/main/kotlin/cn/yiiguxing/plugin/translate/ui/TranslationDialogUiImpl.kt:60-61]().
- **Dictionary Viewer**: A `StyledViewer` for rich dictionary definitions, which can be expanded or collapsed [src/main/kotlin/cn/yiiguxing/plugin/translate/ui/TranslationDialogUiImpl.kt:85-94]().
- **Scroll Synchronizer**: Syncs the vertical scrolling between input and translation areas [src/main/kotlin/cn/yiiguxing/plugin/translate/ui/TranslationDialogUiImpl.kt:55-58]().

Sources: [src/main/kotlin/cn/yiiguxing/plugin/translate/ui/TranslationDialogUiImpl.kt:40-94](), [src/main/kotlin/cn/yiiguxing/plugin/translate/ui/TranslationDialog.kt:374-405]()

## Translation Process

The translation workflow is managed by the `TranslationPresenter` (Presenter) and the `TranslationDialog` (View).

```mermaid
sequenceDiagram
    participant User
    participant TD as TranslationDialog
    participant TP as TranslationPresenter
    participant TS as TranslateService
    
    User->>TD: Input text / Change Lang
    TD->>TD: alarm.addRequest(translateAction)
    Note over TD: Delay to debounce input
    TD->>TD: onTranslate()
    TD->>TP: translate(text, srcLang, targetLang)
    
    alt Cache Hit
        TP->>TP: getCache()
        TP-->>TD: showTranslation(request, translation, true)
    else Cache Miss
        TP->>TD: showStartTranslate()
        TP->>TS: translate(text, srcLang, targetLang, listener)
        TS-->>TP: onSuccess(translation)
        TP-->>TD: showTranslation(request, translation, false)
    end
    
    TD->>TD: updateStarButton()
    TD->>TD: updateDictViewer()
```

Sources: [src/main/kotlin/cn/yiiguxing/plugin/translate/ui/TranslationDialog.kt:533-550](), [src/main/kotlin/cn/yiiguxing/plugin/translate/TranslationPresenter.kt:97-118]()

### Language Selection Heuristics

The `TranslationPresenter` determines the initial source and target languages based on user settings (`LanguageSelection` strategies):
- **MAIN_OR_ENGLISH**: Selects the primary language if non-Latin characters are detected, otherwise English [src/main/kotlin/cn/yiiguxing/plugin/translate/TranslationPresenter.kt:61-66]().
- **PRIMARY**: Always uses the configured primary language [src/main/kotlin/cn/yiiguxing/plugin/translate/TranslationPresenter.kt:68]().
- **LAST_USED**: Uses the languages from the previous translation session [src/main/kotlin/cn/yiiguxing/plugin/translate/TranslationPresenter.kt:69]().

Sources: [src/main/kotlin/cn/yiiguxing/plugin/translate/TranslationPresenter.kt:60-91]()

## History Management

The dialog integrates with `TranslationStates` to manage translation history:
- **Persistence**: Histories are retrieved via `states.getHistories()` [src/main/kotlin/cn/yiiguxing/plugin/translate/TranslationPresenter.kt:23]().
- **Recording**: If `recordHistory` is enabled, the presenter calls `states.addHistory(text)` upon every translation request [src/main/kotlin/cn/yiiguxing/plugin/translate/TranslationPresenter.kt:107]().
- **UI Access**: Clicking the `historyButton` triggers `showHistoryPopup()`, which displays a list of recent queries [src/main/kotlin/cn/yiiguxing/plugin/translate/ui/TranslationDialog.kt:748-779]().

Sources: [src/main/kotlin/cn/yiiguxing/plugin/translate/TranslationPresenter.kt:23-108](), [src/main/kotlin/cn/yiiguxing/plugin/translate/ui/TranslationDialog.kt:748-779]()

## Window Behavior

### Resizing and Pinning
- **Undecorated**: The dialog uses a custom undecorated look (`setUndecorated(true)`) with a `PopupBorder` [src/main/kotlin/cn/yiiguxing/plugin/translate/ui/TranslationDialog.kt:109-113]().
- **Pinning**: When `states.pinTranslationDialog` is true, the dialog remains visible even when it loses focus [src/main/kotlin/cn/yiiguxing/plugin/translate/ui/TranslationDialog.kt:147]().
- **Auto-Close**: If not pinned, the dialog closes on `MOUSE_PRESSED` events occurring outside the window or when `ESC` is pressed [src/main/kotlin/cn/yiiguxing/plugin/translate/ui/TranslationDialog.kt:144-158]().

### Keyboard Shortcuts
The dialog registers several shortcuts for rapid interaction:
- `Alt + S` / `Alt + T`: Toggle source/target language popups [src/main/kotlin/cn/yiiguxing/plugin/translate/ui/TranslationDialog.kt:171-178]().
- `Alt + Shift + S`: Swap languages [src/main/kotlin/cn/yiiguxing/plugin/translate/ui/TranslationDialog.kt:179-182]().
- `Enter` (in input): Triggers translation [src/main/kotlin/cn/yiiguxing/plugin/translate/ui/TranslationDialog.kt:208-212]().

Sources: [src/main/kotlin/cn/yiiguxing/plugin/translate/ui/TranslationDialog.kt:109-214]()

## Layout Implementation (`TranslationDialogUiImpl`)

The layout is defined using MigLayout and standard Swing components. Key implementation details include:
- **Fonts**: `initFonts` applies the primary and phonetic fonts to all text components [src/main/kotlin/cn/yiiguxing/plugin/translate/ui/TranslationDialogUiImpl.kt:113-125]().
- **Dictionary Height**: The dictionary viewer is capped at 20 lines of height [src/main/kotlin/cn/yiiguxing/plugin/translate/ui/TranslationDialogUiImpl.kt:158]().
- **Transparency**: Components like `dictViewer` use alpha-blending for a modern look [src/main/kotlin/cn/yiiguxing/plugin/translate/ui/TranslationDialogUiImpl.kt:87-89]().

Sources: [src/main/kotlin/cn/yiiguxing/plugin/translate/ui/TranslationDialogUiImpl.kt:103-158]()

---

# Page: Translation Balloon

# Translation Balloon

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/main/java/cn/yiiguxing/plugin/translate/ui/balloon/BalloonImpl.java](src/main/java/cn/yiiguxing/plugin/translate/ui/balloon/BalloonImpl.java)
- [src/main/java/cn/yiiguxing/plugin/translate/ui/balloon/BalloonListener.java](src/main/java/cn/yiiguxing/plugin/translate/ui/balloon/BalloonListener.java)
- [src/main/java/cn/yiiguxing/plugin/translate/ui/balloon/BalloonPopupBuilder.java](src/main/java/cn/yiiguxing/plugin/translate/ui/balloon/BalloonPopupBuilder.java)
- [src/main/kotlin/cn/yiiguxing/plugin/translate/Contract.kt](src/main/kotlin/cn/yiiguxing/plugin/translate/Contract.kt)
- [src/main/kotlin/cn/yiiguxing/plugin/translate/TranslationPresenter.kt](src/main/kotlin/cn/yiiguxing/plugin/translate/TranslationPresenter.kt)
- [src/main/kotlin/cn/yiiguxing/plugin/translate/action/TranslationEngineAction.kt](src/main/kotlin/cn/yiiguxing/plugin/translate/action/TranslationEngineAction.kt)
- [src/main/kotlin/cn/yiiguxing/plugin/translate/action/TranslationEngineActionGroup.kt](src/main/kotlin/cn/yiiguxing/plugin/translate/action/TranslationEngineActionGroup.kt)
- [src/main/kotlin/cn/yiiguxing/plugin/translate/trans/TranslationNotifications.kt](src/main/kotlin/cn/yiiguxing/plugin/translate/trans/TranslationNotifications.kt)
- [src/main/kotlin/cn/yiiguxing/plugin/translate/ui/BalloonPositionTracker.kt](src/main/kotlin/cn/yiiguxing/plugin/translate/ui/BalloonPositionTracker.kt)
- [src/main/kotlin/cn/yiiguxing/plugin/translate/ui/TranslationBalloon.kt](src/main/kotlin/cn/yiiguxing/plugin/translate/ui/TranslationBalloon.kt)
- [src/main/kotlin/cn/yiiguxing/plugin/translate/ui/TranslationDialog.kt](src/main/kotlin/cn/yiiguxing/plugin/translate/ui/TranslationDialog.kt)
- [src/main/kotlin/cn/yiiguxing/plugin/translate/ui/TranslationFailedComponent.kt](src/main/kotlin/cn/yiiguxing/plugin/translate/ui/TranslationFailedComponent.kt)
- [src/main/kotlin/cn/yiiguxing/plugin/translate/ui/notification/banner/EditorBanner.kt](src/main/kotlin/cn/yiiguxing/plugin/translate/ui/notification/banner/EditorBanner.kt)
- [src/main/kotlin/cn/yiiguxing/plugin/translate/ui/notification/banner/EditorBannerManager.kt](src/main/kotlin/cn/yiiguxing/plugin/translate/ui/notification/banner/EditorBannerManager.kt)
- [src/main/kotlin/cn/yiiguxing/plugin/translate/ui/notification/banner/EditorBannerProvider.kt](src/main/kotlin/cn/yiiguxing/plugin/translate/ui/notification/banner/EditorBannerProvider.kt)
- [src/main/kotlin/cn/yiiguxing/plugin/translate/ui/notification/banner/dsl.kt](src/main/kotlin/cn/yiiguxing/plugin/translate/ui/notification/banner/dsl.kt)
- [src/main/kotlin/cn/yiiguxing/plugin/translate/util/LruCache.kt](src/main/kotlin/cn/yiiguxing/plugin/translate/util/LruCache.kt)
- [src/main/kotlin/cn/yiiguxing/plugin/translate/util/text/Documents.kt](src/main/kotlin/cn/yiiguxing/plugin/translate/util/text/Documents.kt)
- [src/main/kotlin/cn/yiiguxing/plugin/translate/util/text/Elements.kt](src/main/kotlin/cn/yiiguxing/plugin/translate/util/text/Elements.kt)

</details>



The Translation Balloon is a lightweight popup UI component that displays translations for selected text within the IDE editor. It provides an unobtrusive way to quickly view translations without interrupting the workflow, appearing close to the selected text.

## Overview

The Translation Balloon appears when a user triggers a translation action. It manages a multi-state UI that handles the full lifecycle of a translation request, from the initial loading state to the final result or error handling.

```mermaid
flowchart TD
    subgraph "Natural Language Selection"
        SEL["Selected Text in Editor"]
    end
    
    subgraph "Code Entity Space: UI Components"
        TB["TranslationBalloon"]
        BTP["BalloonTranslationPane"]
        BPI["BalloonImpl (Custom Java Implementation)"]
        TFC["TranslationFailedComponent"]
    end
    
    subgraph "Code Entity Space: Logic & Data"
        TP["TranslationPresenter"]
        TS["TranslateService"]
        BPT["BalloonPositionTracker"]
    end
    
    SEL -->|"Triggers"| TB
    TB -->|"Tracks via"| BPT
    TB -->|"Wraps"| BPI
    TB -->|"Delegates Logic"| TP
    TP -->|"Fetches via"| TS
    
    TB -->|"State: Processing"| PC["ProcessComponent"]
    TB -->|"State: Success"| BTP
    TB -->|"State: Error"| TFC
```
Sources: [src/main/kotlin/cn/yiiguxing/plugin/translate/ui/TranslationBalloon.kt:37-57](), [src/main/java/cn/yiiguxing/plugin/translate/ui/balloon/BalloonImpl.java:69-70](), [src/main/kotlin/cn/yiiguxing/plugin/translate/ui/BalloonPositionTracker.kt:15-19]()

## UI Implementation Details

### Custom Balloon Implementation (`BalloonImpl`)
The plugin uses a custom Java implementation of the IntelliJ `Balloon` interface, located at `cn.yiiguxing.plugin.translate.ui.balloon.BalloonImpl`. This class provides fine-grained control over the popup's appearance, including:
*   **Shadow Rendering**: Custom shadow border painting via `ShadowBorderPainter` [src/main/java/cn/yiiguxing/plugin/translate/ui/balloon/BalloonImpl.java:25]().
*   **Pointer Logic**: Advanced pointer (callout) positioning and sizing [src/main/java/cn/yiiguxing/plugin/translate/ui/balloon/BalloonImpl.java:72-81]().
*   **Animation**: Fade-out and smart-fadeout logic [src/main/java/cn/yiiguxing/plugin/translate/ui/balloon/BalloonImpl.java:84-91]().

### Card Layout States
The `TranslationBalloon` uses a `FixedSizeCardLayout` to switch between three primary states [src/main/kotlin/cn/yiiguxing/plugin/translate/ui/TranslationBalloon.kt:45-46]():

| State Constant | Component | Purpose |
| :--- | :--- | :--- |
| `CARD_PROCESSING` | `ProcessComponent` | Displays a `Spinner` during active translation [src/main/kotlin/cn/yiiguxing/plugin/translate/ui/TranslationBalloon.kt:50](). |
| `CARD_TRANSLATION` | `BalloonTranslationPane` | Displays the final translation result [src/main/kotlin/cn/yiiguxing/plugin/translate/ui/TranslationBalloon.kt:51-52](). |
| `CARD_ERROR` | `TranslationFailedComponent` | Handles errors and provides retry/engine-switch options [src/main/kotlin/cn/yiiguxing/plugin/translate/ui/TranslationBalloon.kt:47](). |

Sources: [src/main/kotlin/cn/yiiguxing/plugin/translate/ui/TranslationBalloon.kt:264-267](), [src/main/kotlin/cn/yiiguxing/plugin/translate/ui/TranslationFailedComponent.kt:29-31]()

## Key Features

### Mouse-Hover Button Visibility
To maintain a clean interface, specific buttons like "Pin" and "Star" (WordBook) are hidden by default and only shown when the mouse enters the balloon area.
*   **Implementation**: An `AWTEventListener` monitors `MOUSE_MOVED` events [src/main/kotlin/cn/yiiguxing/plugin/translate/ui/TranslationBalloon.kt:64-72]().
*   **Logic**: The `isInsideBalloon` method checks if the cursor is within the `contentPanel` or over the `pinButton` [src/main/kotlin/cn/yiiguxing/plugin/translate/ui/TranslationBalloon.kt:145-161]().

### Pin-to-Dialog Promotion
Users can promote a temporary balloon to a persistent `TranslationDialog`.
*   **Function**: `pin()` [src/main/kotlin/cn/yiiguxing/plugin/translate/ui/TranslationBalloon.kt:213-220]().
*   **Workflow**: The balloon is hidden, the `pinTranslationDialog` state is set to `true`, and `TranslationUIManager.showDialog` is called with the current text and translation result.

### Positioning and Tracking
The `BalloonPositionTracker` ensures the balloon stays anchored to the relevant code selection even if the editor scrolls.
*   **Location Calculation**: It uses `Editor.offsetToVisualPosition` to find the X/Y coordinates of the selection [src/main/kotlin/cn/yiiguxing/plugin/translate/ui/BalloonPositionTracker.kt:53-56]().
*   **Visibility Check**: If the target point falls outside the `scrollingModel.visibleArea`, the tracker returns `null` or a guessed location [src/main/kotlin/cn/yiiguxing/plugin/translate/ui/BalloonPositionTracker.kt:68-79]().

## Data Flow: Translation Request

The interaction between the Balloon (View) and the Translation System (Presenter/Service) follows a strict sequence:

```mermaid
sequenceDiagram
    participant B as TranslationBalloon
    participant P as TranslationPresenter
    participant S as TranslateService
    
    B->>P: translate(text, src, target)
    P->>P: Check Cache
    alt Cache Hit
        P-->>B: showTranslation(request, translation, fromCache=true)
    else Cache Miss
        P->>B: showStartTranslate(request, text)
        B->>B: Switch to CARD_PROCESSING
        P->>S: translate(text, src, target, listener)
        S-->>P: onSuccess(translation)
        P-->>B: showTranslation(request, translation, fromCache=false)
        B->>B: Switch to CARD_TRANSLATION
    end
```
Sources: [src/main/kotlin/cn/yiiguxing/plugin/translate/TranslationPresenter.kt:97-118](), [src/main/kotlin/cn/yiiguxing/plugin/translate/ui/TranslationBalloon.kt:196-211](), [src/main/kotlin/cn/yiiguxing/plugin/translate/Contract.kt:70-93]()

## Error Handling
When a translation fails, the `TranslationFailedComponent` is displayed. It provides:
1.  **Retry**: Re-triggers the `onTranslate()` flow [src/main/kotlin/cn/yiiguxing/plugin/translate/ui/TranslationBalloon.kt:141]().
2.  **Engine Switching**: Opens a `TranslationEngineActionGroup` popup to let users try a different provider (e.g., switching from Google to DeepL) [src/main/kotlin/cn/yiiguxing/plugin/translate/ui/TranslationFailedComponent.kt:99-140]().
3.  **Exception Details**: Extracts error info from `TranslationException` to show specific error messages [src/main/kotlin/cn/yiiguxing/plugin/translate/ui/TranslationFailedComponent.kt:148-158]().

Sources: [src/main/kotlin/cn/yiiguxing/plugin/translate/ui/TranslationFailedComponent.kt:33-42](), [src/main/kotlin/cn/yiiguxing/plugin/translate/action/TranslationEngineActionGroup.kt:17-20]()

---

# Page: Display Formatting

# Display Formatting

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/main/kotlin/cn/yiiguxing/plugin/translate/action/ReplaceWithTranslationAction.kt](src/main/kotlin/cn/yiiguxing/plugin/translate/action/ReplaceWithTranslationAction.kt)
- [src/main/kotlin/cn/yiiguxing/plugin/translate/service/CacheService.kt](src/main/kotlin/cn/yiiguxing/plugin/translate/service/CacheService.kt)
- [src/main/kotlin/cn/yiiguxing/plugin/translate/trans/Translation.kt](src/main/kotlin/cn/yiiguxing/plugin/translate/trans/Translation.kt)
- [src/main/kotlin/cn/yiiguxing/plugin/translate/trans/baidu/BaiduTranslation.kt](src/main/kotlin/cn/yiiguxing/plugin/translate/trans/baidu/BaiduTranslation.kt)
- [src/main/kotlin/cn/yiiguxing/plugin/translate/trans/google/GoogleTranslation.kt](src/main/kotlin/cn/yiiguxing/plugin/translate/trans/google/GoogleTranslation.kt)
- [src/main/kotlin/cn/yiiguxing/plugin/translate/trans/text/NamedTranslationDocument.kt](src/main/kotlin/cn/yiiguxing/plugin/translate/trans/text/NamedTranslationDocument.kt)
- [src/main/kotlin/cn/yiiguxing/plugin/translate/trans/text/TranslationDocument.kt](src/main/kotlin/cn/yiiguxing/plugin/translate/trans/text/TranslationDocument.kt)
- [src/main/kotlin/cn/yiiguxing/plugin/translate/trans/youdao/YoudaoDictDocument.kt](src/main/kotlin/cn/yiiguxing/plugin/translate/trans/youdao/YoudaoDictDocument.kt)
- [src/main/kotlin/cn/yiiguxing/plugin/translate/trans/youdao/YoudaoTranslation.kt](src/main/kotlin/cn/yiiguxing/plugin/translate/trans/youdao/YoudaoTranslation.kt)
- [src/main/kotlin/cn/yiiguxing/plugin/translate/trans/youdao/YoudaoWebTranslationDocument.kt](src/main/kotlin/cn/yiiguxing/plugin/translate/trans/youdao/YoudaoWebTranslationDocument.kt)
- [src/main/kotlin/cn/yiiguxing/plugin/translate/ui/BalloonTranslationPane.kt](src/main/kotlin/cn/yiiguxing/plugin/translate/ui/BalloonTranslationPane.kt)
- [src/main/kotlin/cn/yiiguxing/plugin/translate/ui/Components.kt](src/main/kotlin/cn/yiiguxing/plugin/translate/ui/Components.kt)
- [src/main/kotlin/cn/yiiguxing/plugin/translate/ui/Extensions.kt](src/main/kotlin/cn/yiiguxing/plugin/translate/ui/Extensions.kt)
- [src/main/kotlin/cn/yiiguxing/plugin/translate/ui/FrameLayout.kt](src/main/kotlin/cn/yiiguxing/plugin/translate/ui/FrameLayout.kt)
- [src/main/kotlin/cn/yiiguxing/plugin/translate/ui/Popups.kt](src/main/kotlin/cn/yiiguxing/plugin/translate/ui/Popups.kt)
- [src/main/kotlin/cn/yiiguxing/plugin/translate/ui/ProcessComponent.kt](src/main/kotlin/cn/yiiguxing/plugin/translate/ui/ProcessComponent.kt)
- [src/main/kotlin/cn/yiiguxing/plugin/translate/ui/ScrollPane.kt](src/main/kotlin/cn/yiiguxing/plugin/translate/ui/ScrollPane.kt)
- [src/main/kotlin/cn/yiiguxing/plugin/translate/ui/SpellComponent.kt](src/main/kotlin/cn/yiiguxing/plugin/translate/ui/SpellComponent.kt)
- [src/main/kotlin/cn/yiiguxing/plugin/translate/ui/StyledViewer.kt](src/main/kotlin/cn/yiiguxing/plugin/translate/ui/StyledViewer.kt)
- [src/main/kotlin/cn/yiiguxing/plugin/translate/ui/TranslationPane.kt](src/main/kotlin/cn/yiiguxing/plugin/translate/ui/TranslationPane.kt)
- [src/main/kotlin/cn/yiiguxing/plugin/translate/ui/TransliterationLabel.kt](src/main/kotlin/cn/yiiguxing/plugin/translate/ui/TransliterationLabel.kt)
- [src/main/kotlin/cn/yiiguxing/plugin/translate/ui/UI.kt](src/main/kotlin/cn/yiiguxing/plugin/translate/ui/UI.kt)
- [src/main/kotlin/cn/yiiguxing/plugin/translate/ui/wordbook/WordDetailsDialog.kt](src/main/kotlin/cn/yiiguxing/plugin/translate/ui/wordbook/WordDetailsDialog.kt)
- [src/main/kotlin/cn/yiiguxing/plugin/translate/ui/wordbook/WordDetailsUI.kt](src/main/kotlin/cn/yiiguxing/plugin/translate/ui/wordbook/WordDetailsUI.kt)
- [src/main/kotlin/cn/yiiguxing/plugin/translate/ui/wordbook/WordOfTheDayDialog.kt](src/main/kotlin/cn/yiiguxing/plugin/translate/ui/wordbook/WordOfTheDayDialog.kt)
- [src/main/kotlin/cn/yiiguxing/plugin/translate/util/text/StyledString.kt](src/main/kotlin/cn/yiiguxing/plugin/translate/util/text/StyledString.kt)
- [src/main/kotlin/cn/yiiguxing/plugin/translate/wordbook/WordBookItem.kt](src/main/kotlin/cn/yiiguxing/plugin/translate/wordbook/WordBookItem.kt)
- [src/main/resources/META-INF/actions/jupyter.xml](src/main/resources/META-INF/actions/jupyter.xml)
- [src/main/resources/META-INF/actions/lang.xml](src/main/resources/META-INF/actions/lang.xml)

</details>



## Purpose and Scope

This document details the display formatting system used by the Translation Plugin to render translation results in various UI components. It explains how translations are processed, styled, and displayed with interactive elements. This system is responsible for converting raw translation data into rich, formatted content with proper styling, clickable elements, and specialized displays for dictionary entries and web translations.

For information about the UI components that utilize this formatting system, see [Translation Dialog](3.1) and [Translation Balloon](3.2).

Sources: [src/main/kotlin/cn/yiiguxing/plugin/translate/trans/Translation.kt:16-34](), [src/main/kotlin/cn/yiiguxing/plugin/translate/trans/text/TranslationDocument.kt:7-14]()

## Display Formatting Architecture

The display formatting system converts raw translation data into rich, interactive text displays through a layered architecture:

```mermaid
flowchart TD
    subgraph "Natural Language Space"
        UserQuery["User Input Text"]
        RenderedText["Visual Formatted Result"]
    end

    subgraph "Code Entity Space: Data"
        Translation["Translation\n(Core Data Structure)"]
        TranslationAdapter["TranslationAdapter"]
        NamedDoc["NamedTranslationDocument"]
    end
    
    subgraph "Code Entity Space: Logic"
        TranslationDocument["TranslationDocument\n(Interface)"]
        DictDoc["DictionaryDocument"]
        YoudaoDict["YoudaoDictDocument"]
        YoudaoWeb["YoudaoWebTranslationDocument"]
    end
    
    subgraph "Code Entity Space: UI"
        TranslationPane["TranslationPane"]
        StyledViewer["StyledViewer"]
        Viewer["Viewer (JTextPane)"]
        TTSButton["TTSButton"]
        SpellComponent["SpellComponent"]
    end
    
    UserQuery --> TranslationAdapter
    TranslationAdapter --> Translation
    Translation -->|contains| NamedDoc
    Translation -->|contains| TranslationDocument
    
    TranslationDocument <|-- YoudaoDict
    TranslationDocument <|-- YoudaoWeb
    TranslationDocument <|-- DictDoc
    
    TranslationPane --> StyledViewer
    TranslationPane --> TTSButton
    TranslationPane --> SpellComponent
    
    TranslationDocument -->|applyTo| StyledViewer
    StyledViewer -->|extends| Viewer
    Viewer --> RenderedText
```

Sources: [src/main/kotlin/cn/yiiguxing/plugin/translate/trans/Translation.kt:16-34](), [src/main/kotlin/cn/yiiguxing/plugin/translate/trans/text/TranslationDocument.kt:7-14](), [src/main/kotlin/cn/yiiguxing/plugin/translate/ui/StyledViewer.kt:32-56](), [src/main/kotlin/cn/yiiguxing/plugin/translate/ui/TranslationPane.kt:46-71]()

## Core Components

### Translation Data Structure

The `Translation` class is the central data structure that holds all translation-related information. It acts as the bridge between the translation engine results and the UI display components.

| Property | Type | Description |
| :--- | :--- | :--- |
| `original` | `String` | The source text provided by the user. |
| `translation` | `String?` | The primary translated text result. |
| `srcTransliteration` | `String?` | Phonetic transcription of the source text. |
| `transliteration` | `String?` | Phonetic transcription of the target text. |
| `spell` | `String?` | Spelling suggestion for the source text. |
| `dictDocument` | `TranslationDocument?` | Structured dictionary data for rich rendering. |
| `extraDocuments` | `List<NamedTranslationDocument<*>>` | Additional content like examples or web results. |

Sources: [src/main/kotlin/cn/yiiguxing/plugin/translate/trans/Translation.kt:16-34]()

### TranslationPane

`TranslationPane` is an abstract base component that organizes the layout of a translation result. It uses a `VerticalFlowLayout` to stack various components.

- **Source Row**: Contains the `originalTTSLink` and the `sourceLangComponent`.
- **Original Text**: Displayed in an `originalViewer` (a `Viewer` instance).
- **Spell/Transliteration**: Uses `SpellComponent` and `TransliterationLabel` for phonetic info.
- **Translation Row**: Contains the `transTTSLink` and `targetLangComponent`.
- **Translation Text**: Displayed in a `translationViewer`.
- **Extra Content**: Uses `StyledViewer` to render `dictDocument` and `extraDocuments`.

Sources: [src/main/kotlin/cn/yiiguxing/plugin/translate/ui/TranslationPane.kt:46-147](), [src/main/kotlin/cn/yiiguxing/plugin/translate/ui/TranslationPane.kt:171-190]()

### StyledViewer and Viewer

`Viewer` is a custom `JTextPane` subclass. `StyledViewer` extends it to provide interactive capabilities.

```mermaid
flowchart LR
    subgraph "StyledViewer Interaction"
        direction TB
        MouseAdapter["ViewerMouseAdapter"]
        ML["MouseListener"]
        CML["ColoredMouseListener"]
        FML["FoldingMouseListener"]
    end

    StyledViewer["StyledViewer"] --> MouseAdapter
    MouseAdapter --> ML
    ML <|-- CML
    ML <|-- FML
    
    CML -->|Changes Attributes| HoverEffect["Hover Effect"]
    FML -->|Triggers| ExpandAction["Folding Expansion"]
```

The `StyledViewer` supports:
- **Clickable Text**: Via `StyleConstants.setClickable`, which attaches a `ColoredMouseListener` to text attributes [src/main/kotlin/cn/yiiguxing/plugin/translate/ui/StyledViewer.kt:101-105]().
- **Context Menus**: Right-click support via `addPopupMenuItem` [src/main/kotlin/cn/yiiguxing/plugin/translate/ui/StyledViewer.kt:58-71]().
- **Folding**: Support for collapsible sections in long dictionary entries [src/main/kotlin/cn/yiiguxing/plugin/translate/ui/StyledViewer.kt:35-36]().

Sources: [src/main/kotlin/cn/yiiguxing/plugin/translate/ui/StyledViewer.kt:32-56](), [src/main/kotlin/cn/yiiguxing/plugin/translate/ui/StyledViewer.kt:108-162]()

## UI Utility Classes

The plugin provides several utility classes to ensure consistent look and feel across the IDE.

### UI.kt and Extensions.kt
- **Font Management**: `UI.getFonts()` retrieves primary and phonetic fonts based on user settings [src/main/kotlin/cn/yiiguxing/plugin/translate/ui/UI.kt:41-47]().
- **Layout Helpers**: `migLayout()` and `migLayoutVertical()` provide standardized wrappers for `MigLayout` [src/main/kotlin/cn/yiiguxing/plugin/translate/ui/UI.kt:67-71]().
- **DPI Scaling**: `migSize()` and `scaled` extension properties ensure UI elements scale correctly on high-DPI displays [src/main/kotlin/cn/yiiguxing/plugin/translate/ui/UI.kt:77-80]().
- **Color/Borders**: Provides standard border colors and line styles (e.g., `lineAbove()`, `lineBelow()`) [src/main/kotlin/cn/yiiguxing/plugin/translate/ui/UI.kt:55-98]().

### ScrollPane.kt
A custom `JBScrollPane` that supports "fading edges". It uses a custom `Viewport` and `GradientPaint` to draw a transparency gradient at the top or bottom when content is scrollable [src/main/kotlin/cn/yiiguxing/plugin/translate/ui/ScrollPane.kt:14-108]().

Sources: [src/main/kotlin/cn/yiiguxing/plugin/translate/ui/UI.kt:28-127](), [src/main/kotlin/cn/yiiguxing/plugin/translate/ui/Extensions.kt:8-67](), [src/main/kotlin/cn/yiiguxing/plugin/translate/ui/ScrollPane.kt:14-108]()

## Specialized Rendering

### Dictionary and Web Formatting
Dictionary results are rendered via the `TranslationDocument` interface.

- **Youdao Dictionary**: `YoudaoDictDocument` formats parts of speech, word definitions, and word variants (e.g., plural forms) [src/main/kotlin/cn/yiiguxing/plugin/translate/trans/youdao/YoudaoDictDocument.kt:17-273]().
- **Web Translation**: `YoudaoWebTranslationDocument` renders key-value pairs from web-based translation results [src/main/kotlin/cn/yiiguxing/plugin/translate/trans/youdao/YoudaoWebTranslationDocument.kt:14-99]().
- **Google Examples**: `GoogleExampleDocumentFactory` creates documents for usage examples provided by Google [src/main/kotlin/cn/yiiguxing/plugin/translate/trans/google/GoogleTranslation.kt:48-50]().

### Components
- **SpellComponent**: Displays "Did you mean..." suggestions when the translation engine detects a typo [src/main/kotlin/cn/yiiguxing/plugin/translate/ui/SpellComponent.kt:14-45]().
- **TransliterationLabel**: A specialized label for displaying phonetic text (e.g., Pinyin or Romaji) [src/main/kotlin/cn/yiiguxing/plugin/translate/ui/TransliterationLabel.kt:11-35]().
- **TTSButton**: A clickable icon component that triggers text-to-speech for the associated text [src/main/kotlin/cn/yiiguxing/plugin/translate/ui/TranslationPane.kt:149-155]().

Sources: [src/main/kotlin/cn/yiiguxing/plugin/translate/trans/text/TranslationDocument.kt:7-18](), [src/main/kotlin/cn/yiiguxing/plugin/translate/ui/TranslationPane.kt:58-64](), [src/main/kotlin/cn/yiiguxing/plugin/translate/trans/google/GoogleTranslation.kt:37-64]()

---

# Page: WordBook System

# WordBook System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/main/kotlin/cn/yiiguxing/plugin/translate/service/TranslationUIManager.kt](src/main/kotlin/cn/yiiguxing/plugin/translate/service/TranslationUIManager.kt)
- [src/main/kotlin/cn/yiiguxing/plugin/translate/trans/TranslateService.kt](src/main/kotlin/cn/yiiguxing/plugin/translate/trans/TranslateService.kt)
- [src/main/kotlin/cn/yiiguxing/plugin/translate/ui/UI.kt](src/main/kotlin/cn/yiiguxing/plugin/translate/ui/UI.kt)
- [src/main/kotlin/cn/yiiguxing/plugin/translate/ui/wordbook/WordDetailsDialog.kt](src/main/kotlin/cn/yiiguxing/plugin/translate/ui/wordbook/WordDetailsDialog.kt)
- [src/main/kotlin/cn/yiiguxing/plugin/translate/ui/wordbook/WordDetailsUI.kt](src/main/kotlin/cn/yiiguxing/plugin/translate/ui/wordbook/WordDetailsUI.kt)
- [src/main/kotlin/cn/yiiguxing/plugin/translate/ui/wordbook/WordOfTheDayDialog.kt](src/main/kotlin/cn/yiiguxing/plugin/translate/ui/wordbook/WordOfTheDayDialog.kt)
- [src/main/kotlin/cn/yiiguxing/plugin/translate/util/Applications.kt](src/main/kotlin/cn/yiiguxing/plugin/translate/util/Applications.kt)
- [src/main/kotlin/cn/yiiguxing/plugin/translate/wordbook/WordBookItem.kt](src/main/kotlin/cn/yiiguxing/plugin/translate/wordbook/WordBookItem.kt)
- [src/main/kotlin/cn/yiiguxing/plugin/translate/wordbook/WordBookListener.kt](src/main/kotlin/cn/yiiguxing/plugin/translate/wordbook/WordBookListener.kt)
- [src/main/kotlin/cn/yiiguxing/plugin/translate/wordbook/WordBookService.kt](src/main/kotlin/cn/yiiguxing/plugin/translate/wordbook/WordBookService.kt)
- [src/main/kotlin/cn/yiiguxing/plugin/translate/wordbook/WordBookToolWindowFactory.kt](src/main/kotlin/cn/yiiguxing/plugin/translate/wordbook/WordBookToolWindowFactory.kt)
- [src/main/kotlin/cn/yiiguxing/plugin/translate/wordbook/WordBookView.kt](src/main/kotlin/cn/yiiguxing/plugin/translate/wordbook/WordBookView.kt)

</details>



The WordBook System provides a centralized storage and management functionality for saving, organizing, and retrieving translations within the Translation Plugin. It allows users to bookmark important translations, organize them with tags, view details, and manage their collection via a dedicated tool window.

For information about the overall translation process, see [Translation System](#2).

## System Overview

The WordBook System consists of several core components that handle data persistence, user interface, and integration with the translation engine. It relies on an SQLite-backed service for storage and a message bus for event propagation.

```mermaid
flowchart TD
    subgraph "WordBook System (Code Entities)"
        WBS["WordBookService"]
        WBV["WordBookView"]
        WBI["WordBookItem"]
        WBL["WordBookListener (Topic)"]
        WBTWF["WordBookToolWindowFactoryImpl"]
        
        WBS --> WBI
        WBV --> WBS
        WBS -- "syncPublisher" --> WBL
        WBV -- "subscribe" --> WBL
        WBTWF --> WBV
    end
    
    subgraph "External Components"
        TS["TranslateService"]
        TUM["TranslationUIManager"]
        Settings["Settings"]
    end
    
    TS -- "getWordId / canAddToWordbook" --> WBS
    TUM -- "showWordOfTheDayDialog" --> WBV
    Settings -- "wordbookStoragePath" --> WBS
```

Sources: [src/main/kotlin/cn/yiiguxing/plugin/translate/wordbook/WordBookService.kt:42-57](), [src/main/kotlin/cn/yiiguxing/plugin/translate/wordbook/WordBookView.kt:34-54](), [src/main/kotlin/cn/yiiguxing/plugin/translate/trans/TranslateService.kt:112-121](), [src/main/kotlin/cn/yiiguxing/plugin/translate/wordbook/WordBookToolWindowFactory.kt:29-33]()

## WordBook Service Architecture

The `WordBookService` is an application-level service responsible for managing the persistence and retrieval of saved translations. It manages the lifecycle of the SQLite driver and database connection.

For details, see [WordBook Service](#4.1).

### State Management
The service maintains an `observableState` to track initialization status, ensuring that database operations only occur when the service is in the `RUNNING` state.

```mermaid
stateDiagram-v2
    [*] --> UNINITIALIZED: Default
    UNINITIALIZED --> INITIALIZING: asyncInitialize()
    INITIALIZING --> RUNNING: createRunner() success
    INITIALIZING --> NO_DRIVER: findDriverClassLoader() fails
    INITIALIZING --> INITIALIZATION_ERROR: SQLException / IO Error
    NO_DRIVER --> INITIALIZING: downloadDriverAndInitService()
    INITIALIZATION_ERROR --> INITIALIZING: retry
    RUNNING --> RUNNING: onStoragePathChanged()
```
Sources: [src/main/kotlin/cn/yiiguxing/plugin/translate/wordbook/WordBookService.kt:56-82](), [src/main/kotlin/cn/yiiguxing/plugin/translate/wordbook/WordBookService.kt:148-169]()

### Persistence Layer
The service uses `QueryRunner` from Apache Commons DBUtils to interact with an SQLite database. It handles table creation, indexing, and data migration. The default storage location is managed by `TranslationStorages.DATA_DIRECTORY`, but can be customized via plugin settings.

Sources: [src/main/kotlin/cn/yiiguxing/plugin/translate/wordbook/WordBookService.kt:171-185](), [src/main/kotlin/cn/yiiguxing/plugin/translate/wordbook/WordBookService.kt:187-195]()

## WordBook UI System

The UI system provides multiple entry points for interacting with saved words, including a tool window, detail dialogs, and a "Word of the Day" feature.

For details, see [WordBook UI](#4.2).

### Components and Windows
*   **WordBookView**: A singleton that manages the tool window state and coordinates data between the service and UI components [src/main/kotlin/cn/yiiguxing/plugin/translate/wordbook/WordBookView.kt:34-54]().
*   **WordBookWindowComponent**: The main UI container for the tool window, supporting loading states and error handling [src/main/kotlin/cn/yiiguxing/plugin/translate/ui/wordbook/WordBookWindowComponent.kt]().
*   **WordDetailsDialog**: Allows editing word metadata such as phonetics, explanations, and tags [src/main/kotlin/cn/yiiguxing/plugin/translate/ui/wordbook/WordDetailsDialog.kt:36-62]().
*   **WordOfTheDayDialog**: A non-modal dialog that cycles through a list of saved words to aid memorization [src/main/kotlin/cn/yiiguxing/plugin/translate/ui/wordbook/WordOfTheDayDialog.kt:27-54]().

### UI Association Diagram

```mermaid
flowchart LR
    subgraph "Natural Language Space"
        W1["Word List"]
        W2["Word Details"]
        W3["Memorization Card"]
    end

    subgraph "Code Entity Space"
        C1["WordBookWindowComponent"]
        C2["WordDetailsDialog"]
        C3["WordOfTheDayDialog"]
        C4["WordBookView"]
    end

    W1 <--> C1
    W2 <--> C2
    W3 <--> C3
    C4 -- "setup()" --> C1
    C4 -- "openWordDetails()" --> C2
    C4 -- "showWordOfTheDay()" --> C3
```
Sources: [src/main/kotlin/cn/yiiguxing/plugin/translate/wordbook/WordBookView.kt:55-121](), [src/main/kotlin/cn/yiiguxing/plugin/translate/ui/wordbook/WordDetailsDialog.kt:147-180](), [src/main/kotlin/cn/yiiguxing/plugin/translate/ui/wordbook/WordOfTheDayDialog.kt:101-110]()

## Integration with Translation System

The WordBook system integrates deeply with `TranslateService` to provide seamless bookmarking.

*   **Favorite Status**: When a translation is performed, `TranslateService` queries `WordBookService` to check if the word already exists in the database [src/main/kotlin/cn/yiiguxing/plugin/translate/trans/TranslateService.kt:112-121]().
*   **Cache Synchronization**: `TranslateService` listens to `WordBookListener.TOPIC`. When words are added or removed, it updates the memory cache snapshot to reflect the current "favorite" status in the UI [src/main/kotlin/cn/yiiguxing/plugin/translate/trans/TranslateService.kt:180-205]().
*   **Data Conversion**: The `Translation` object can be converted to a `WordBookItem` using the `toWordBookItem()` extension, which aggregates the main translation and dictionary explanations [src/main/kotlin/cn/yiiguxing/plugin/translate/wordbook/WordBookItem.kt:41-62]().

## Import and Export

The system supports importing and exporting word collections in multiple formats (JSON, XML, TXT). This is handled by the `WordBookView` gear actions which delegate to specialized exporter implementations.

Sources: [src/main/kotlin/cn/yiiguxing/plugin/translate/wordbook/WordBookView.kt:63-69](), [src/main/kotlin/cn/yiiguxing/plugin/translate/wordbook/WordBookView.kt:132-147]()

---

# Page: WordBook Service

# WordBook Service

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/main/kotlin/cn/yiiguxing/plugin/translate/activity/IdeaVersionUpgradeNoticeActivity.kt](src/main/kotlin/cn/yiiguxing/plugin/translate/activity/IdeaVersionUpgradeNoticeActivity.kt)
- [src/main/kotlin/cn/yiiguxing/plugin/translate/service/TranslationUIManager.kt](src/main/kotlin/cn/yiiguxing/plugin/translate/service/TranslationUIManager.kt)
- [src/main/kotlin/cn/yiiguxing/plugin/translate/trans/TranslateService.kt](src/main/kotlin/cn/yiiguxing/plugin/translate/trans/TranslateService.kt)
- [src/main/kotlin/cn/yiiguxing/plugin/translate/ui/wordbook/TagsCompletionProvider.kt](src/main/kotlin/cn/yiiguxing/plugin/translate/ui/wordbook/TagsCompletionProvider.kt)
- [src/main/kotlin/cn/yiiguxing/plugin/translate/util/Applications.kt](src/main/kotlin/cn/yiiguxing/plugin/translate/util/Applications.kt)
- [src/main/kotlin/cn/yiiguxing/plugin/translate/util/IdeVersion.kt](src/main/kotlin/cn/yiiguxing/plugin/translate/util/IdeVersion.kt)
- [src/main/kotlin/cn/yiiguxing/plugin/translate/util/Notifications.kt](src/main/kotlin/cn/yiiguxing/plugin/translate/util/Notifications.kt)
- [src/main/kotlin/cn/yiiguxing/plugin/translate/wordbook/WordBookErrorCode.kt](src/main/kotlin/cn/yiiguxing/plugin/translate/wordbook/WordBookErrorCode.kt)
- [src/main/kotlin/cn/yiiguxing/plugin/translate/wordbook/WordBookException.kt](src/main/kotlin/cn/yiiguxing/plugin/translate/wordbook/WordBookException.kt)
- [src/main/kotlin/cn/yiiguxing/plugin/translate/wordbook/WordBookImportExport.kt](src/main/kotlin/cn/yiiguxing/plugin/translate/wordbook/WordBookImportExport.kt)
- [src/main/kotlin/cn/yiiguxing/plugin/translate/wordbook/WordBookListener.kt](src/main/kotlin/cn/yiiguxing/plugin/translate/wordbook/WordBookListener.kt)
- [src/main/kotlin/cn/yiiguxing/plugin/translate/wordbook/WordBookService.kt](src/main/kotlin/cn/yiiguxing/plugin/translate/wordbook/WordBookService.kt)
- [src/main/kotlin/cn/yiiguxing/plugin/translate/wordbook/WordBookToolWindowFactory.kt](src/main/kotlin/cn/yiiguxing/plugin/translate/wordbook/WordBookToolWindowFactory.kt)
- [src/main/kotlin/cn/yiiguxing/plugin/translate/wordbook/WordBookView.kt](src/main/kotlin/cn/yiiguxing/plugin/translate/wordbook/WordBookView.kt)
- [src/main/kotlin/cn/yiiguxing/plugin/translate/wordbook/WordTags.kt](src/main/kotlin/cn/yiiguxing/plugin/translate/wordbook/WordTags.kt)
- [src/main/kotlin/cn/yiiguxing/plugin/translate/wordbook/exports/AbsXmlWordBookExporter.kt](src/main/kotlin/cn/yiiguxing/plugin/translate/wordbook/exports/AbsXmlWordBookExporter.kt)
- [src/main/kotlin/cn/yiiguxing/plugin/translate/wordbook/exports/JsonWordBookExporter.kt](src/main/kotlin/cn/yiiguxing/plugin/translate/wordbook/exports/JsonWordBookExporter.kt)
- [src/main/kotlin/cn/yiiguxing/plugin/translate/wordbook/exports/TxtWordBookExporter.kt](src/main/kotlin/cn/yiiguxing/plugin/translate/wordbook/exports/TxtWordBookExporter.kt)
- [src/main/kotlin/cn/yiiguxing/plugin/translate/wordbook/exports/WordBookExporter.kt](src/main/kotlin/cn/yiiguxing/plugin/translate/wordbook/exports/WordBookExporter.kt)
- [src/main/kotlin/cn/yiiguxing/plugin/translate/wordbook/exports/XmlWordBookExporter.kt](src/main/kotlin/cn/yiiguxing/plugin/translate/wordbook/exports/XmlWordBookExporter.kt)
- [src/main/kotlin/cn/yiiguxing/plugin/translate/wordbook/exports/YoudaoXmlWordBookExporter.kt](src/main/kotlin/cn/yiiguxing/plugin/translate/wordbook/exports/YoudaoXmlWordBookExporter.kt)
- [src/main/kotlin/cn/yiiguxing/plugin/translate/wordbook/imports/JsonWordBookImporter.kt](src/main/kotlin/cn/yiiguxing/plugin/translate/wordbook/imports/JsonWordBookImporter.kt)
- [src/main/kotlin/cn/yiiguxing/plugin/translate/wordbook/imports/WordBookImporter.kt](src/main/kotlin/cn/yiiguxing/plugin/translate/wordbook/imports/WordBookImporter.kt)
- [src/main/kotlin/cn/yiiguxing/plugin/translate/wordbook/imports/XmlWordBookImporter.kt](src/main/kotlin/cn/yiiguxing/plugin/translate/wordbook/imports/XmlWordBookImporter.kt)

</details>



The WordBook Service manages the persistent storage of translations in the Translation Plugin. It enables users to save translations for later reference, organize them with tags, import/export their collection, and access a "Word of the Day" feature.

## Overview and Architecture

The WordBook Service is implemented as an IntelliJ platform service that manages a SQLite database for storing saved translations. It provides CRUD operations for saved words, publishes events when the wordbook changes, and integrates with other components of the Translation Plugin.

### System Mapping: Natural Language to Code Entities

The following diagram bridges the conceptual "WordBook System" to the specific classes and files implementing them.

```mermaid
graph TD
    subgraph "Natural Language Space"
        PersistentStorage["Persistent Storage"]
        Lifecycle["Service Lifecycle"]
        Events["Change Notifications"]
        DataExchange["Import/Export"]
    end

    subgraph "Code Entity Space"
        PersistentStorage -.-> SQLite["SQLite DB (WordBookService.kt)"]
        Lifecycle -.-> WBState["WordBookState (WordBookState.kt)"]
        Events -.-> WBListener["WordBookListener (WordBookListener.kt)"]
        DataExchange -.-> WBImpExp["WordBookImportExport.kt"]
    end

    SQLite --- WBService["WordBookService class"]
    WBService --- WBState
    WBService --- WBListener
```

Sources: [src/main/kotlin/cn/yiiguxing/plugin/translate/wordbook/WordBookService.kt:38-75](), [src/main/kotlin/cn/yiiguxing/plugin/translate/wordbook/WordBookListener.kt:8-41](), [src/main/kotlin/cn/yiiguxing/plugin/translate/wordbook/WordBookImportExport.kt:36-62]()

## Core Components

### WordBookService

The central component is the `WordBookService` class, which:
- Manages the SQLite database connection using `queryRunner` [src/main/kotlin/cn/yiiguxing/plugin/translate/wordbook/WordBookService.kt:44]().
- Provides methods for CRUD operations on saved translations.
- Handles the initialization of the SQLite database and driver [src/main/kotlin/cn/yiiguxing/plugin/translate/wordbook/WordBookService.kt:148-185]().
- Publishes events via `wordBookPublisher` [src/main/kotlin/cn/yiiguxing/plugin/translate/wordbook/WordBookService.kt:54]().
- Manages the service state using `observableState` [src/main/kotlin/cn/yiiguxing/plugin/translate/wordbook/WordBookService.kt:56-65]().

### WordBookItem Data Model

The `WordBookItem` class represents a saved translation entry. It is used as the primary data transfer object between the service, database, and UI.

| Field | Type | Description |
|-------|------|-------------|
| `id` | `Long?` | Primary key in the SQLite database |
| `word` | `String` | The original word or phrase |
| `sourceLanguage` | `Lang` | Source language of the translation |
| `targetLanguage` | `Lang` | Target language of the translation |
| `phonetic` | `String?` | Phonetic transcription |
| `explanation` | `String?` | Translation result/explanation |
| `tags` | `List<String>` | User-defined tags for categorization |
| `createdAt` | `Date` | Timestamp of entry creation |

Sources: [src/main/kotlin/cn/yiiguxing/plugin/translate/wordbook/WordBookService.kt:677-686]()

### State Management

The service lifecycle is governed by `WordBookState`. State changes are notified in the Event Dispatch Thread (EDT) via `stateBinding` [src/main/kotlin/cn/yiiguxing/plugin/translate/wordbook/WordBookService.kt:63-73]().

| State | Description |
|-------|-------------|
| `UNINITIALIZED` | Initial state before any setup begins [src/main/kotlin/cn/yiiguxing/plugin/translate/wordbook/WordBookState.kt](). |
| `INITIALIZING` | Database or driver initialization in progress [src/main/kotlin/cn/yiiguxing/plugin/translate/wordbook/WordBookState.kt](). |
| `NO_DRIVER` | SQLite JDBC driver is not found in the environment [src/main/kotlin/cn/yiiguxing/plugin/translate/wordbook/WordBookState.kt](). |
| `DOWNLOADING_DRIVER`| The service is currently fetching the driver JAR [src/main/kotlin/cn/yiiguxing/plugin/translate/wordbook/WordBookState.kt](). |
| `INITIALIZATION_ERROR`| A failure occurred during setup (e.g., `SQLException`) [src/main/kotlin/cn/yiiguxing/plugin/translate/wordbook/WordBookService.kt:133](). |
| `RUNNING` | Service is active and database is ready for queries [src/main/kotlin/cn/yiiguxing/plugin/translate/wordbook/WordBookService.kt:80](). |

Sources: [src/main/kotlin/cn/yiiguxing/plugin/translate/wordbook/WordBookService.kt:56-80](), [src/main/kotlin/cn/yiiguxing/plugin/translate/wordbook/WordBookState.kt:1-12]()

## Database Operations

### SQLite Driver and Initialization

The service uses a custom `ClassLoader` to load the SQLite driver if it's not present in the main application classpath [src/main/kotlin/cn/yiiguxing/plugin/translate/wordbook/WordBookService.kt:156-158](). It initializes the database file at a path specified in `Settings.wordbookStoragePath` or defaults to `TranslationStorages.DATA_DIRECTORY` [src/main/kotlin/cn/yiiguxing/plugin/translate/wordbook/WordBookService.kt:172-178]().

### CRUD Implementation

The service provides high-level functions that wrap `QueryRunner` executions:

1.  **Creation**: `addWord(word: WordBookItem)` inserts a new record and triggers `onWordsAdded` [src/main/kotlin/cn/yiiguxing/plugin/translate/wordbook/WordBookService.kt:338-364]().
2.  **Read**: `getWords()` retrieves all items, while `getWordId(...)` checks for existence based on word and language pair [src/main/kotlin/cn/yiiguxing/plugin/translate/wordbook/WordBookService.kt:487-523]().
3.  **Update**: `updateWord(word: WordBookItem)` modifies an entry and triggers `onWordsUpdated` [src/main/kotlin/cn/yiiguxing/plugin/translate/wordbook/WordBookService.kt:387-410]().
4.  **Delete**: `removeWord(id: Long)` or `removeWords(ids: List<Long>)` deletes records and triggers `onWordsRemoved` [src/main/kotlin/cn/yiiguxing/plugin/translate/wordbook/WordBookService.kt:434-485]().

Sources: [src/main/kotlin/cn/yiiguxing/plugin/translate/wordbook/WordBookService.kt:338-523]()

## Event System and Concurrency

### Message Bus (WordBookListener)

The service communicates changes to the rest of the plugin using the `WordBookListener.TOPIC` [src/main/kotlin/cn/yiiguxing/plugin/translate/wordbook/WordBookListener.kt:39]().

```mermaid
sequenceDiagram
    participant WBS as WordBookService
    participant Bus as MessageBus (App Level)
    participant TS as TranslateService
    participant WV as WordBookView

    WBS->>WBS: addWord(item)
    WBS->>Bus: syncPublisher(TOPIC).onWordsAdded(this, [item])
    Bus-->>TS: onWordsAdded(...)
    Bus-->>WV: onWordsAdded(...)
    TS->>TS: updateMemoryCache()
    WV->>WV: refreshUI()
```

Sources: [src/main/kotlin/cn/yiiguxing/plugin/translate/wordbook/WordBookListener.kt:8-41](), [src/main/kotlin/cn/yiiguxing/plugin/translate/trans/TranslateService.kt:180-184](), [src/main/kotlin/cn/yiiguxing/plugin/translate/wordbook/WordBookView.kt:160-166]()

### Concurrent Access and Locking

To prevent corruption during multi-instance access or sensitive operations (like database migration), the service employs file-based locking using `RandomAccessFile` and `FileLock` [src/main/kotlin/cn/yiiguxing/plugin/translate/wordbook/WordBookService.kt:636-647](). This ensures that only one process or thread can perform critical maintenance tasks on the database file at a time.

Sources: [src/main/kotlin/cn/yiiguxing/plugin/translate/wordbook/WordBookService.kt:636-647]()

## Import and Export Functionality

The plugin supports bulk data exchange through the `WordBookExporter` and `WordBookImporter` interfaces.

### Supported Formats

| Action | Formats | Implementation Classes |
|--------|---------|------------------------|
| **Export** | JSON, XML, Youdao XML, TXT | `JsonWordBookExporter`, `XmlWordBookExporter`, `YoudaoXmlWordBookExporter`, `TxtWordBookExporter` |
| **Import** | JSON, XML | `JsonWordBookImporter`, `XmlWordBookImporter` |

Sources: [src/main/kotlin/cn/yiiguxing/plugin/translate/wordbook/WordBookImportExport.kt:36-62]()

### Data Flow for Import

1.  **Selection**: User selects a file via `selectImportSource` [src/main/kotlin/cn/yiiguxing/plugin/translate/wordbook/WordBookImportExport.kt:125]().
2.  **Parsing**: The appropriate `WordBookImporter` (JSON or XML) reads the `InputStream` and converts it to a `List<WordBookItem>` [src/main/kotlin/cn/yiiguxing/plugin/translate/wordbook/imports/JsonWordBookImporter.kt:11-18]().
3.  **Persistence**: The parsed words are imported into the database via a background `Task.Backgroundable` [src/main/kotlin/cn/yiiguxing/plugin/translate/wordbook/WordBookImportExport.kt:140-143]().

Sources: [src/main/kotlin/cn/yiiguxing/plugin/translate/wordbook/WordBookImportExport.kt:124-169](), [src/main/kotlin/cn/yiiguxing/plugin/translate/wordbook/imports/JsonWordBookImporter.kt:10-19]()

## Integration with Translation Service

`TranslateService` acts as a consumer of the `WordBookService`. When a translation is performed, it checks if the word already exists in the wordbook to populate the `favoriteId` [src/main/kotlin/cn/yiiguxing/plugin/translate/trans/TranslateService.kt:112-121](). It also subscribes to `WordBookListener` to clear or update `favoriteId` in its memory cache when words are added or removed [src/main/kotlin/cn/yiiguxing/plugin/translate/trans/TranslateService.kt:180-191]().

Sources: [src/main/kotlin/cn/yiiguxing/plugin/translate/trans/TranslateService.kt:112-121](), [src/main/kotlin/cn/yiiguxing/plugin/translate/trans/TranslateService.kt:180-191]()

---

# Page: WordBook UI

# WordBook UI

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/main/kotlin/cn/yiiguxing/plugin/translate/documentation/actions/TranslateRenderedDocSelectionAction.kt](src/main/kotlin/cn/yiiguxing/plugin/translate/documentation/actions/TranslateRenderedDocSelectionAction.kt)
- [src/main/kotlin/cn/yiiguxing/plugin/translate/service/TranslationUIManager.kt](src/main/kotlin/cn/yiiguxing/plugin/translate/service/TranslationUIManager.kt)
- [src/main/kotlin/cn/yiiguxing/plugin/translate/trans/TranslateService.kt](src/main/kotlin/cn/yiiguxing/plugin/translate/trans/TranslateService.kt)
- [src/main/kotlin/cn/yiiguxing/plugin/translate/trans/openai/chat/ChatChoice.kt](src/main/kotlin/cn/yiiguxing/plugin/translate/trans/openai/chat/ChatChoice.kt)
- [src/main/kotlin/cn/yiiguxing/plugin/translate/trans/openai/chat/ChatCompletion.kt](src/main/kotlin/cn/yiiguxing/plugin/translate/trans/openai/chat/ChatCompletion.kt)
- [src/main/kotlin/cn/yiiguxing/plugin/translate/ui/UI.kt](src/main/kotlin/cn/yiiguxing/plugin/translate/ui/UI.kt)
- [src/main/kotlin/cn/yiiguxing/plugin/translate/ui/settings/LanguageSelectionComboBox.kt](src/main/kotlin/cn/yiiguxing/plugin/translate/ui/settings/LanguageSelectionComboBox.kt)
- [src/main/kotlin/cn/yiiguxing/plugin/translate/ui/wordbook/ExplainsColumnInfo.kt](src/main/kotlin/cn/yiiguxing/plugin/translate/ui/wordbook/ExplainsColumnInfo.kt)
- [src/main/kotlin/cn/yiiguxing/plugin/translate/ui/wordbook/WordBookTableView.kt](src/main/kotlin/cn/yiiguxing/plugin/translate/ui/wordbook/WordBookTableView.kt)
- [src/main/kotlin/cn/yiiguxing/plugin/translate/ui/wordbook/WordBookWindowComponent.kt](src/main/kotlin/cn/yiiguxing/plugin/translate/ui/wordbook/WordBookWindowComponent.kt)
- [src/main/kotlin/cn/yiiguxing/plugin/translate/ui/wordbook/WordColumnInfo.kt](src/main/kotlin/cn/yiiguxing/plugin/translate/ui/wordbook/WordColumnInfo.kt)
- [src/main/kotlin/cn/yiiguxing/plugin/translate/ui/wordbook/WordDetailsDialog.kt](src/main/kotlin/cn/yiiguxing/plugin/translate/ui/wordbook/WordDetailsDialog.kt)
- [src/main/kotlin/cn/yiiguxing/plugin/translate/ui/wordbook/WordDetailsUI.kt](src/main/kotlin/cn/yiiguxing/plugin/translate/ui/wordbook/WordDetailsUI.kt)
- [src/main/kotlin/cn/yiiguxing/plugin/translate/ui/wordbook/WordOfTheDayDialog.kt](src/main/kotlin/cn/yiiguxing/plugin/translate/ui/wordbook/WordOfTheDayDialog.kt)
- [src/main/kotlin/cn/yiiguxing/plugin/translate/ui/wordbook/WordsTableCellRenderer.kt](src/main/kotlin/cn/yiiguxing/plugin/translate/ui/wordbook/WordsTableCellRenderer.kt)
- [src/main/kotlin/cn/yiiguxing/plugin/translate/util/Applications.kt](src/main/kotlin/cn/yiiguxing/plugin/translate/util/Applications.kt)
- [src/main/kotlin/cn/yiiguxing/plugin/translate/wordbook/WordBookItem.kt](src/main/kotlin/cn/yiiguxing/plugin/translate/wordbook/WordBookItem.kt)
- [src/main/kotlin/cn/yiiguxing/plugin/translate/wordbook/WordBookListener.kt](src/main/kotlin/cn/yiiguxing/plugin/translate/wordbook/WordBookListener.kt)
- [src/main/kotlin/cn/yiiguxing/plugin/translate/wordbook/WordBookService.kt](src/main/kotlin/cn/yiiguxing/plugin/translate/wordbook/WordBookService.kt)
- [src/main/kotlin/cn/yiiguxing/plugin/translate/wordbook/WordBookState.kt](src/main/kotlin/cn/yiiguxing/plugin/translate/wordbook/WordBookState.kt)
- [src/main/kotlin/cn/yiiguxing/plugin/translate/wordbook/WordBookToolWindowFactory.kt](src/main/kotlin/cn/yiiguxing/plugin/translate/wordbook/WordBookToolWindowFactory.kt)
- [src/main/kotlin/cn/yiiguxing/plugin/translate/wordbook/WordBookView.kt](src/main/kotlin/cn/yiiguxing/plugin/translate/wordbook/WordBookView.kt)

</details>



This document describes the user interface components of the WordBook system in the Translation Plugin. The WordBook allows users to save translated words for future reference, review them in a dedicated tool window, and organize them using tags. For information about the WordBook service implementation, see [WordBook Service](#4.1).

## Component Overview

The WordBook UI consists of several integrated components that allow users to view, manage, and interact with saved translations:

1. The main WordBook tool window showing all saved words.
2. Tag-based categorization with dynamic tabs for each tag.
3. Word details dialog for viewing and editing word information.
4. Word of the Day dialog for reviewing saved words.
5. Integration with translation results for saving translations.

```mermaid
graph TD
    classDef mainComponent fill:#f5f5f5,stroke:#333,stroke-width:2px
    classDef subComponent fill:#eaeaea,stroke:#666,stroke-width:1px
    
    WordBookUI["WordBook UI System"]:::mainComponent
    
    WordBookUI --> ToolWindow["WordBook Tool Window"]:::mainComponent
    WordBookUI --> DetailDialog["WordDetailsDialog"]:::mainComponent
    WordBookUI --> DayDialog["WordOfTheDayDialog"]:::mainComponent
    
    ToolWindow --> WindowComp["WordBookWindowComponent"]:::subComponent
    WindowComp --> TableView["WordBookTableView"]:::subComponent
    
    DetailDialog --> TagsEditor["TagsCompletionProvider"]:::subComponent
    DetailDialog --> UIImpl["WordDetailsUI.Impl"]:::subComponent
    
    DayDialog --> Navigation["Prev/Next Actions"]:::subComponent
    DayDialog --> Mask["Explanation Mask"]:::subComponent
```

Sources:
- [src/main/kotlin/cn/yiiguxing/plugin/translate/wordbook/WordBookView.kt:34-54]()
- [src/main/kotlin/cn/yiiguxing/plugin/translate/ui/wordbook/WordDetailsDialog.kt:36-53]()
- [src/main/kotlin/cn/yiiguxing/plugin/translate/ui/wordbook/WordOfTheDayDialog.kt:27-54]()

## WordBook Tool Window

The WordBook tool window is the primary UI component for managing saved translations. It provides a tabbed interface for viewing, organizing, and interacting with saved words.

### Tool Window Factory and View

The tool window is registered with the ID `Translation.Wordbook` [src/main/kotlin/cn/yiiguxing/plugin/translate/wordbook/WordBookToolWindowFactory.kt:12](). The `WordBookToolWindowFactoryImpl` handles the creation of the tool window content by delegating to `WordBookView` [src/main/kotlin/cn/yiiguxing/plugin/translate/wordbook/WordBookToolWindowFactory.kt:29-34]().

`WordBookView` manages the high-level tool window state:
- **Project Mapping**: Maintains a map of `Project` to `ToolWindow` and `WordBookWindowComponent` [src/main/kotlin/cn/yiiguxing/plugin/translate/wordbook/WordBookView.kt:52-53]().
- **Tab Management**: Uses IntelliJ's `ContentManager` to create a main "ALL" tab and dynamic tag-specific tabs [src/main/kotlin/cn/yiiguxing/plugin/translate/wordbook/WordBookView.kt:92-104]().
- **Global Actions**: Adds "Import", "Export", "Refresh", and "Word of the Day" actions to the tool window title and gear menu [src/main/kotlin/cn/yiiguxing/plugin/translate/wordbook/WordBookView.kt:62-69]().

### WordBookWindowComponent

This component acts as the container for the word list and handles various WordBook states (Loading, Error, Empty, or Data).

| State | UI Component | Trigger |
| :--- | :--- | :--- |
| `INITIALIZING` | `LoadingDecorator` | `WordBookService` initialization [src/main/kotlin/cn/yiiguxing/plugin/translate/ui/wordbook/WordBookWindowComponent.kt:191]() |
| `NO_DRIVER` | `downloadPanel` | Missing SQLite driver [src/main/kotlin/cn/yiiguxing/plugin/translate/ui/wordbook/WordBookWindowComponent.kt:194]() |
| `INITIALIZATION_ERROR` | `errorPanel` | Database connection failure [src/main/kotlin/cn/yiiguxing/plugin/translate/ui/wordbook/WordBookWindowComponent.kt:195]() |
| `RUNNING` | `dataContentPanel` | Successful initialization [src/main/kotlin/cn/yiiguxing/plugin/translate/ui/wordbook/WordBookWindowComponent.kt:193]() |

The `WordBookTableView` [src/main/kotlin/cn/yiiguxing/plugin/translate/ui/wordbook/WordBookTableView.kt]() inside this component displays the actual words. It supports double-clicking to view details, a context menu for copying or deleting words, and keyboard shortcuts like `DELETE` [src/main/kotlin/cn/yiiguxing/plugin/translate/ui/wordbook/WordBookWindowComponent.kt:87-123]().

Sources:
- [src/main/kotlin/cn/yiiguxing/plugin/translate/wordbook/WordBookToolWindowFactory.kt:11-41]()
- [src/main/kotlin/cn/yiiguxing/plugin/translate/wordbook/WordBookView.kt:55-120]()
- [src/main/kotlin/cn/yiiguxing/plugin/translate/ui/wordbook/WordBookWindowComponent.kt:34-197]()

## Word Details Dialog

The `WordDetailsDialog` provides an interface for viewing and editing the details of a `WordBookItem`.

### Editing and Persistence

The dialog tracks modifications by comparing the current UI state (phonetic field, explanation view, and tags) with the original `WordBookItem` [src/main/kotlin/cn/yiiguxing/plugin/translate/ui/wordbook/WordDetailsDialog.kt:64-67]().

Key features include:
- **Tag Management**: Uses `TagsCompletionProvider` for auto-completing tags based on existing tags in the WordBook [src/main/kotlin/cn/yiiguxing/plugin/translate/ui/wordbook/WordDetailsDialog.kt:43-45]().
- **Asynchronous Saving**: When the user clicks "Save", it creates a copy of the `WordBookItem` and calls `WordBookService.updateWord(newWord)` on a pooled thread [src/main/kotlin/cn/yiiguxing/plugin/translate/ui/wordbook/WordDetailsDialog.kt:152-165]().
- **Error Handling**: Displays a balloon notification if the update fails (e.g., due to database constraints) [src/main/kotlin/cn/yiiguxing/plugin/translate/ui/wordbook/WordDetailsDialog.kt:188-201]().

```mermaid
flowchart LR
    subgraph "Natural Language Space"
        Input["User Edits Word/Tags"]
    end

    subgraph "Code Entity Space"
        Dialog["WordDetailsDialog"]
        UI["WordDetailsUI.Impl"]
        Item["WordBookItem"]
        Service["WordBookService"]
        
        Dialog -- "manages" --> UI
        UI -- "updates" --> Item
        Dialog -- "calls updateWord()" --> Service
    end

    Input -- "Interacts with" --> UI
```

Sources:
- [src/main/kotlin/cn/yiiguxing/plugin/translate/ui/wordbook/WordDetailsDialog.kt:36-202]()
- [src/main/kotlin/cn/yiiguxing/plugin/translate/wordbook/WordBookItem.kt:10-39]()

## Word of the Day Dialog

The `WordOfTheDayDialog` is a non-modal dialog used for reviewing saved words [src/main/kotlin/cn/yiiguxing/plugin/translate/ui/wordbook/WordOfTheDayDialog.kt:47]().

### Navigation and Review

- **Word List**: It accepts a list of `WordBookItem` and allows navigating through them using `PreviousWordAction` and `NextWordAction` [src/main/kotlin/cn/yiiguxing/plugin/translate/ui/wordbook/WordOfTheDayDialog.kt:150-162]().
- **Explanation Masking**: To aid memorization, the explanation can be hidden behind a "Show Explanation" button. This behavior is controlled by the `Settings.showExplanation` flag [src/main/kotlin/cn/yiiguxing/plugin/translate/ui/wordbook/WordOfTheDayDialog.kt:136-140]().
- **Audio Support**: Includes a `TTSButton` to play the pronunciation of the word using the configured TTS engine [src/main/kotlin/cn/yiiguxing/plugin/translate/ui/wordbook/WordOfTheDayDialog.kt:131]().

Sources:
- [src/main/kotlin/cn/yiiguxing/plugin/translate/ui/wordbook/WordOfTheDayDialog.kt:27-167]()

## Data Flow and Messaging

The UI stays in sync with the underlying data layer via the `MessageBus`.

1. **Service Initialization**: `WordBookWindowComponent` binds to the `WordBookService.stateBinding` to switch between loading/error/data views [src/main/kotlin/cn/yiiguxing/plugin/translate/ui/wordbook/WordBookWindowComponent.kt:182-187]().
2. **Word Updates**: `WordBookView` subscribes to `WordBookListener.TOPIC`. When words are added, updated, or removed, it refreshes its internal cache and notifies the tool window components [src/main/kotlin/cn/yiiguxing/plugin/translate/wordbook/WordBookView.kt:158-186]().
3. **Translation Integration**: `TranslateService` checks if a word exists in the WordBook to update the `favoriteId` of a `Translation` object, which in turn controls the "star" icon state in translation dialogs [src/main/kotlin/cn/yiiguxing/plugin/translate/trans/TranslateService.kt:112-121]().

```mermaid
sequenceDiagram
    participant S as WordBookService
    participant B as MessageBus (WordBookListener)
    participant V as WordBookView
    participant C as WordBookWindowComponent

    S->>B: onWordsAdded(words)
    B->>V: onWordsAdded(words)
    V->>V: update groupedWords
    V->>C: setWords(updatedList)
    C->>C: tableView.repaint()
```

Sources:
- [src/main/kotlin/cn/yiiguxing/plugin/translate/wordbook/WordBookService.kt:54-73]()
- [src/main/kotlin/cn/yiiguxing/plugin/translate/wordbook/WordBookListener.kt:8-41]()
- [src/main/kotlin/cn/yiiguxing/plugin/translate/wordbook/WordBookView.kt:158-186]()
- [src/main/kotlin/cn/yiiguxing/plugin/translate/trans/TranslateService.kt:180-186]()

---

# Page: Text-to-Speech

# Text-to-Speech

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/main/kotlin/cn/yiiguxing/plugin/translate/trans/google/GoogleHttp.kt](src/main/kotlin/cn/yiiguxing/plugin/translate/trans/google/GoogleHttp.kt)
- [src/main/kotlin/cn/yiiguxing/plugin/translate/trans/google/TK.kt](src/main/kotlin/cn/yiiguxing/plugin/translate/trans/google/TK.kt)
- [src/main/kotlin/cn/yiiguxing/plugin/translate/tts/GoogleTTSPlayer.kt](src/main/kotlin/cn/yiiguxing/plugin/translate/tts/GoogleTTSPlayer.kt)
- [src/main/kotlin/cn/yiiguxing/plugin/translate/tts/TextToSpeech.kt](src/main/kotlin/cn/yiiguxing/plugin/translate/tts/TextToSpeech.kt)
- [src/main/kotlin/cn/yiiguxing/plugin/translate/tts/sound/AudioPlayer.kt](src/main/kotlin/cn/yiiguxing/plugin/translate/tts/sound/AudioPlayer.kt)
- [src/main/kotlin/cn/yiiguxing/plugin/translate/tts/sound/PlaybackController.kt](src/main/kotlin/cn/yiiguxing/plugin/translate/tts/sound/PlaybackController.kt)
- [src/main/kotlin/cn/yiiguxing/plugin/translate/tts/sound/PlaybackStatus.kt](src/main/kotlin/cn/yiiguxing/plugin/translate/tts/sound/PlaybackStatus.kt)
- [src/main/kotlin/cn/yiiguxing/plugin/translate/tts/sound/conversions.kt](src/main/kotlin/cn/yiiguxing/plugin/translate/tts/sound/conversions.kt)
- [src/main/kotlin/cn/yiiguxing/plugin/translate/tts/sound/source/DefaultPlaybackSource.kt](src/main/kotlin/cn/yiiguxing/plugin/translate/tts/sound/source/DefaultPlaybackSource.kt)
- [src/main/kotlin/cn/yiiguxing/plugin/translate/tts/sound/source/FilePlaybackSource.kt](src/main/kotlin/cn/yiiguxing/plugin/translate/tts/sound/source/FilePlaybackSource.kt)
- [src/main/kotlin/cn/yiiguxing/plugin/translate/tts/sound/source/InputStreamPlaybackSource.kt](src/main/kotlin/cn/yiiguxing/plugin/translate/tts/sound/source/InputStreamPlaybackSource.kt)
- [src/main/kotlin/cn/yiiguxing/plugin/translate/tts/sound/source/PushablePlaybackSource.kt](src/main/kotlin/cn/yiiguxing/plugin/translate/tts/sound/source/PushablePlaybackSource.kt)
- [src/main/kotlin/cn/yiiguxing/plugin/translate/ui/TTSButton.kt](src/main/kotlin/cn/yiiguxing/plugin/translate/ui/TTSButton.kt)
- [src/main/kotlin/cn/yiiguxing/plugin/translate/util/Observables.kt](src/main/kotlin/cn/yiiguxing/plugin/translate/util/Observables.kt)

</details>



The Text-to-Speech (TTS) system in the Translation Plugin enables users to listen to the pronunciation of translated text. The system integrates multiple TTS engines, manages audio playback via a streaming pipeline, and provides a unified interface for TTS functionality across the plugin.

## Architecture Overview

The TTS system is built around a central service, `TextToSpeech`, which acts as an orchestrator. It manages the lifecycle of `PlaybackController` instances and selects the appropriate engine based on user settings.

### TTS System Components

```mermaid
classDiagram
    class "TextToSpeech" {
        <<Service>>
        -Settings settings
        -PlaybackController currentPlaying
        +speak(Project, String, Lang, Boolean) PlaybackController
        +isSupportLanguage(Lang) Boolean
        +stop()
    }
    
    class "TTSEngine" {
        <<enum>>
        +EDGE
        +GOOGLE
        +OPENAI
    }
    
    class "PlaybackController" {
        <<interface>>
        +statusBinding: Observable~PlaybackStatus~
        +isPlaying: Boolean
        +isCompleted: Boolean
        +start()
        +stop()
    }
    
    class "AudioPlayer" {
        -PlaybackSource playbackSource
        -PlayWorker playWorker
        +start()
        +stop()
    }
    
    class "TTSButton" {
        -PlaybackController ttsController
        -dataSource: () -> Pair~String, Lang~
        +toggle()
    }
    
    TextToSpeech --> TTSEngine : uses
    TextToSpeech --> PlaybackController : manages
    AudioPlayer ..|> PlaybackController : implements
    TTSButton --> TextToSpeech : invokes
    TTSButton --> PlaybackController : monitors
```

Sources: 
- [src/main/kotlin/cn/yiiguxing/plugin/translate/tts/TextToSpeech.kt:18-92]()
- [src/main/kotlin/cn/yiiguxing/plugin/translate/tts/sound/PlaybackController.kt:6-25]()
- [src/main/kotlin/cn/yiiguxing/plugin/translate/tts/sound/AudioPlayer.kt:20-40]()
- [src/main/kotlin/cn/yiiguxing/plugin/translate/ui/TTSButton.kt:23-40]()

## Audio Playback Infrastructure

The plugin implements a robust audio pipeline to handle various audio sources (network streams, files, memory buffers).

### Playback Pipeline

1.  **AudioPlayer**: A disposable controller that manages a `PlayWorker` thread to read from a `PlaybackSource` and write to a Java `SourceDataLine` [src/main/kotlin/cn/yiiguxing/plugin/translate/tts/sound/AudioPlayer.kt:96-141]().
2.  **PlaybackSource**: An abstraction for audio data. The `PushablePlaybackSource` allows data to be pushed into a buffer while simultaneously being read by the player [src/main/kotlin/cn/yiiguxing/plugin/translate/tts/sound/source/PushablePlaybackSource.kt:18-51]().
3.  **Decoding**: The system includes utilities to decode various streams into PCM format suitable for the Java Sound API [src/main/kotlin/cn/yiiguxing/plugin/translate/tts/sound/conversions.kt:10-35]().

### Source Types
- **DefaultPlaybackSource**: Uses a `PlaybackLoader` to fetch data in chunks [src/main/kotlin/cn/yiiguxing/plugin/translate/tts/sound/source/DefaultPlaybackSource.kt:9-11]().
- **FilePlaybackSource**: Plays audio directly from local files [src/main/kotlin/cn/yiiguxing/plugin/translate/tts/sound/source/FilePlaybackSource.kt:12-18]().

Sources:
- [src/main/kotlin/cn/yiiguxing/plugin/translate/tts/sound/AudioPlayer.kt:122-139]()
- [src/main/kotlin/cn/yiiguxing/plugin/translate/tts/sound/source/PushablePlaybackSource.kt:96-122]()

## Supported Engines

The plugin supports three primary TTS engines via the `TTSEngine` enum [src/main/kotlin/cn/yiiguxing/plugin/translate/tts/TextToSpeech.kt:59-63]():

### Google TTS
The `GoogleTTSPlayer` fetches audio from Google's translation API. It splits long text into segments of 200 characters to ensure consistent synthesis [src/main/kotlin/cn/yiiguxing/plugin/translate/tts/GoogleTTSPlayer.kt:82-86](). It requires a `tk` (token) for request authentication [src/main/kotlin/cn/yiiguxing/plugin/translate/trans/google/TK.kt:119-159]().

### Microsoft Edge TTS
A high-quality streaming engine. For implementation details involving WebSockets and voice management, see the child page.

### OpenAI TTS
Supports high-fidelity models like `tts-1` and `tts-1-hd`. It allows customization of voices (e.g., Alloy, Echo) and playback speed.

For deep technical details on these implementations, see [TTS Engines](#5.1).

## TTS Button UI Component

The `TTSButton` is a `LinkLabel` that provides the user interface for triggering speech. It manages its own state by observing the `PlaybackController` [src/main/kotlin/cn/yiiguxing/plugin/translate/ui/TTSButton.kt:75-93]().

- **States**: It switches icons between `SoundIcon.PASSIVE`, `AnimatedIcon.Default` (loading), and `SoundIcon` (playing) [src/main/kotlin/cn/yiiguxing/plugin/translate/ui/TTSButton.kt:71-91]().
- **Integration**: It uses a `dataSource` provider to dynamically fetch the text and language to be spoken at the moment of the click [src/main/kotlin/cn/yiiguxing/plugin/translate/ui/TTSButton.kt:42-44]().

## Observable Status Tracking

Playback status is managed using a custom `Observable` pattern, ensuring thread-safe UI updates on the Event Dispatch Thread (EDT).

```mermaid
flowchart LR
    subgraph "Logic Space"
        AP["AudioPlayer"]
        PV["ObservableValue<PlaybackStatus>"]
    end
    
    subgraph "UI Space"
        TB["TTSButton"]
        EOL["EDTObservableListener"]
    end
    
    AP -- "updates" --> PV
    PV -- "notifies" --> EOL
    EOL -- "triggers" --> TB
    TB -- "updates Icon" --> TB
```

Sources:
- [src/main/kotlin/cn/yiiguxing/plugin/translate/util/Observables.kt:128-142]()
- [src/main/kotlin/cn/yiiguxing/plugin/translate/util/Observables.kt:191-200]()
- [src/main/kotlin/cn/yiiguxing/plugin/translate/ui/TTSButton.kt:77-92]()

## Child Pages
- [TTS Engines](#5.1) — Detailed documentation on engine-specific synthesis (Google, Edge, OpenAI) and the low-level audio streaming pipeline.

---

# Page: TTS Engines

# TTS Engines

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/main/kotlin/cn/yiiguxing/plugin/translate/action/TTSEngineAction.kt](src/main/kotlin/cn/yiiguxing/plugin/translate/action/TTSEngineAction.kt)
- [src/main/kotlin/cn/yiiguxing/plugin/translate/action/TTSEngineActionGroup.kt](src/main/kotlin/cn/yiiguxing/plugin/translate/action/TTSEngineActionGroup.kt)
- [src/main/kotlin/cn/yiiguxing/plugin/translate/trans/google/GoogleHttp.kt](src/main/kotlin/cn/yiiguxing/plugin/translate/trans/google/GoogleHttp.kt)
- [src/main/kotlin/cn/yiiguxing/plugin/translate/trans/google/TK.kt](src/main/kotlin/cn/yiiguxing/plugin/translate/trans/google/TK.kt)
- [src/main/kotlin/cn/yiiguxing/plugin/translate/tts/GoogleTTSPlayer.kt](src/main/kotlin/cn/yiiguxing/plugin/translate/tts/GoogleTTSPlayer.kt)
- [src/main/kotlin/cn/yiiguxing/plugin/translate/tts/OpenAiTTSPlayer.kt](src/main/kotlin/cn/yiiguxing/plugin/translate/tts/OpenAiTTSPlayer.kt)
- [src/main/kotlin/cn/yiiguxing/plugin/translate/tts/TextToSpeech.kt](src/main/kotlin/cn/yiiguxing/plugin/translate/tts/TextToSpeech.kt)
- [src/main/kotlin/cn/yiiguxing/plugin/translate/tts/microsoft/EdgeTTSException.kt](src/main/kotlin/cn/yiiguxing/plugin/translate/tts/microsoft/EdgeTTSException.kt)
- [src/main/kotlin/cn/yiiguxing/plugin/translate/tts/microsoft/EdgeTTSModels.kt](src/main/kotlin/cn/yiiguxing/plugin/translate/tts/microsoft/EdgeTTSModels.kt)
- [src/main/kotlin/cn/yiiguxing/plugin/translate/tts/microsoft/EdgeTTSPlayer.kt](src/main/kotlin/cn/yiiguxing/plugin/translate/tts/microsoft/EdgeTTSPlayer.kt)
- [src/main/kotlin/cn/yiiguxing/plugin/translate/tts/microsoft/EdgeTTSSettings.kt](src/main/kotlin/cn/yiiguxing/plugin/translate/tts/microsoft/EdgeTTSSettings.kt)
- [src/main/kotlin/cn/yiiguxing/plugin/translate/tts/microsoft/EdgeTTSSettingsDialog.kt](src/main/kotlin/cn/yiiguxing/plugin/translate/tts/microsoft/EdgeTTSSettingsDialog.kt)
- [src/main/kotlin/cn/yiiguxing/plugin/translate/tts/microsoft/EdgeTTSSource.kt](src/main/kotlin/cn/yiiguxing/plugin/translate/tts/microsoft/EdgeTTSSource.kt)
- [src/main/kotlin/cn/yiiguxing/plugin/translate/tts/microsoft/EdgeTTSVoiceManager.kt](src/main/kotlin/cn/yiiguxing/plugin/translate/tts/microsoft/EdgeTTSVoiceManager.kt)
- [src/main/kotlin/cn/yiiguxing/plugin/translate/tts/microsoft/constants.kt](src/main/kotlin/cn/yiiguxing/plugin/translate/tts/microsoft/constants.kt)
- [src/main/kotlin/cn/yiiguxing/plugin/translate/tts/sound/AudioPlayer.kt](src/main/kotlin/cn/yiiguxing/plugin/translate/tts/sound/AudioPlayer.kt)
- [src/main/kotlin/cn/yiiguxing/plugin/translate/tts/sound/PlaybackController.kt](src/main/kotlin/cn/yiiguxing/plugin/translate/tts/sound/PlaybackController.kt)
- [src/main/kotlin/cn/yiiguxing/plugin/translate/tts/sound/PlaybackStatus.kt](src/main/kotlin/cn/yiiguxing/plugin/translate/tts/sound/PlaybackStatus.kt)
- [src/main/kotlin/cn/yiiguxing/plugin/translate/tts/sound/conversions.kt](src/main/kotlin/cn/yiiguxing/plugin/translate/tts/sound/conversions.kt)
- [src/main/kotlin/cn/yiiguxing/plugin/translate/tts/sound/source/DefaultPlaybackSource.kt](src/main/kotlin/cn/yiiguxing/plugin/translate/tts/sound/source/DefaultPlaybackSource.kt)
- [src/main/kotlin/cn/yiiguxing/plugin/translate/tts/sound/source/FilePlaybackSource.kt](src/main/kotlin/cn/yiiguxing/plugin/translate/tts/sound/source/FilePlaybackSource.kt)
- [src/main/kotlin/cn/yiiguxing/plugin/translate/tts/sound/source/InputStreamPlaybackSource.kt](src/main/kotlin/cn/yiiguxing/plugin/translate/tts/sound/source/InputStreamPlaybackSource.kt)
- [src/main/kotlin/cn/yiiguxing/plugin/translate/tts/sound/source/PlaybackLoader.kt](src/main/kotlin/cn/yiiguxing/plugin/translate/tts/sound/source/PlaybackLoader.kt)
- [src/main/kotlin/cn/yiiguxing/plugin/translate/tts/sound/source/PushablePlaybackSource.kt](src/main/kotlin/cn/yiiguxing/plugin/translate/tts/sound/source/PushablePlaybackSource.kt)
- [src/main/kotlin/cn/yiiguxing/plugin/translate/ui/TTSButton.kt](src/main/kotlin/cn/yiiguxing/plugin/translate/ui/TTSButton.kt)
- [src/main/kotlin/cn/yiiguxing/plugin/translate/util/IO.kt](src/main/kotlin/cn/yiiguxing/plugin/translate/util/IO.kt)
- [src/main/kotlin/cn/yiiguxing/plugin/translate/util/Observables.kt](src/main/kotlin/cn/yiiguxing/plugin/translate/util/Observables.kt)
- [src/main/resources/icons/speech.svg](src/main/resources/icons/speech.svg)
- [src/main/resources/icons/speech_dark.svg](src/main/resources/icons/speech_dark.svg)
- [src/main/resources/image/microsoft_edge_tts_logo.svg](src/main/resources/image/microsoft_edge_tts_logo.svg)
- [src/main/resources/image/microsoft_edge_tts_logo_dark.svg](src/main/resources/image/microsoft_edge_tts_logo_dark.svg)

</details>



This document details the Text-to-Speech (TTS) engines supported by the Translation Plugin, their internal implementation, data flow, and the audio playback pipeline. The TTS system converts translated text into audible speech using various cloud providers.

## Overview

The TTS system is orchestrated by the `TextToSpeech` service, which manages engine selection and playback lifecycle. It supports three primary engines:

1.  **Microsoft Edge TTS**: High-quality streaming via WebSocket.
2.  **Google TTS**: Reliable synthesis using the Google Translate API.
3.  **OpenAI TTS**: Neural speech synthesis via OpenAI's `tts-1` models.

### TTS System Architecture

The following diagram bridges the high-level components with their specific code entities.

```mermaid
flowchart TD
    subgraph "Orchestration Layer"
        TTS["TextToSpeech (Service)"]
        TCtrl["PlaybackController (Interface)"]
    end

    subgraph "Engine Implementations"
        Edge["EdgeTTSPlayer"]
        Google["GoogleTTSPlayer"]
        OpenAI["OpenAiTTSPlayer"]
    end

    subgraph "Playback Pipeline"
        AP["AudioPlayer"]
        PS["PlaybackSource (Interface)"]
        PPS["PushablePlaybackSource"]
        PL["PlaybackLoader"]
    end

    TTS -->|"creates"| Edge
    TTS -->|"creates"| Google
    TTS -->|"creates"| OpenAI

    Edge -.->|"implements"| TCtrl
    Google -.->|"implements"| TCtrl
    OpenAI -.->|"implements"| TCtrl

    Edge -->|"uses"| AP
    Google -->|"uses"| AP
    OpenAI -->|"uses"| AP

    AP -->|"consumes"| PS
    PS <|-- PPS
    PPS <|-- EdgeSource["EdgeTTSSource"]
    PS <|-- DPS["DefaultPlaybackSource"]
    DPS -->|"calls"| PL
```

**Sources:**
- [src/main/kotlin/cn/yiiguxing/plugin/translate/tts/TextToSpeech.kt:17-18]()
- [src/main/kotlin/cn/yiiguxing/plugin/translate/tts/sound/AudioPlayer.kt:20-22]()
- [src/main/kotlin/cn/yiiguxing/plugin/translate/tts/sound/source/PushablePlaybackSource.kt:18]()
- [src/main/kotlin/cn/yiiguxing/plugin/translate/tts/sound/source/DefaultPlaybackSource.kt:9-11]()

---

## Audio Playback Pipeline

The plugin uses a custom audio pipeline built on top of `javax.sound.sampled`.

### Core Components
- **`AudioPlayer`**: A disposable player that manages a `PlayWorker` thread to stream bytes from a `PlaybackSource` to a `SourceDataLine` [src/main/kotlin/cn/yiiguxing/plugin/translate/tts/sound/AudioPlayer.kt:20-26]().
- **`PlaybackSource`**: Defines where audio data comes from. The `PushablePlaybackSource` variant allows data to be pushed into a buffer while the player is concurrently reading it [src/main/kotlin/cn/yiiguxing/plugin/translate/tts/sound/source/PushablePlaybackSource.kt:18-37]().
- **`PlaybackLoader`**: Used by `DefaultPlaybackSource` to fetch data (usually via HTTP) in chunks [src/main/kotlin/cn/yiiguxing/plugin/translate/tts/sound/source/PlaybackLoader.kt:11]().

### Data Flow (Push-based)
For streaming engines like Edge TTS, data flows through a synchronized double-buffer system:

```mermaid
sequenceDiagram
    participant Engine as "EdgeTTSSource"
    participant PPS as "PushablePlaybackSource"
    participant AP as "AudioPlayer (PlayWorker)"
    participant Line as "SourceDataLine"

    Engine->>PPS: push(ByteArray)
    PPS->>PPS: Write to buffer1/buffer2
    PPS-->>AP: signal readCondition
    AP->>PPS: read() from InputStream
    PPS->>PPS: swapBuffer() if empty
    AP->>Line: write(buffer, 0, read)
```

**Sources:**
- [src/main/kotlin/cn/yiiguxing/plugin/translate/tts/sound/AudioPlayer.kt:122-139]()
- [src/main/kotlin/cn/yiiguxing/plugin/translate/tts/sound/source/PushablePlaybackSource.kt:96-122]()
- [src/main/kotlin/cn/yiiguxing/plugin/translate/tts/sound/source/PushablePlaybackSource.kt:170-210]()

---

## Google TTS Engine

The `GoogleTTSPlayer` implements synthesis by requesting audio segments from the Google Translate API.

### Implementation Details
- **Text Splitting**: Splits text into segments of maximum 200 characters [src/main/kotlin/cn/yiiguxing/plugin/translate/tts/GoogleTTSPlayer.kt:86]().
- **Token Generation (TK)**: Uses a specific algorithm to generate a `tk` token for each request to prevent unauthorized access [src/main/kotlin/cn/yiiguxing/plugin/translate/trans/google/TK.kt:119-159]().
- **Request Structure**: Requests are sent to `/translate_tts` with parameters like `client=gtx`, `tl` (language), and the `tk` token [src/main/kotlin/cn/yiiguxing/plugin/translate/tts/GoogleTTSPlayer.kt:105-118]().

**Sources:**
- [src/main/kotlin/cn/yiiguxing/plugin/translate/tts/GoogleTTSPlayer.kt:55-79]()
- [src/main/kotlin/cn/yiiguxing/plugin/translate/trans/google/GoogleHttp.kt:20-26]()

---

## Microsoft Edge TTS Engine

The Edge TTS engine provides a more "natural" sounding voice by utilizing the same WebSocket-based service used by the Microsoft Edge browser.

### WebSocket Communication
The `EdgeTTSSource` manages a `WebSocketClient` that communicates with the Microsoft service [src/main/kotlin/cn/yiiguxing/plugin/translate/tts/microsoft/EdgeTTSSource.kt:24-29]().

1.  **Handshake**: Sends headers including a `Sec-MS-GEC` token generated by `DRM.generateSecMsGecToken()` [src/main/kotlin/cn/yiiguxing/plugin/translate/tts/microsoft/EdgeTTSSource.kt:165-171]().
2.  **Configuration**: Sends a `speech.config` JSON message specifying `audio-24khz-48kbitrate-mono-mp3` [src/main/kotlin/cn/yiiguxing/plugin/translate/tts/microsoft/EdgeTTSSource.kt:149-163]().
3.  **Synthesis**: Sends SSML (Speech Synthesis Markup Language) containing the text, selected voice, and rate [src/main/kotlin/cn/yiiguxing/plugin/translate/tts/microsoft/EdgeTTSSource.kt:99-113]().
4.  **Binary Reception**: Receives binary frames, strips the header, and pushes the raw MP3 data into the `PushablePlaybackSource` [src/main/kotlin/cn/yiiguxing/plugin/translate/tts/microsoft/EdgeTTSSource.kt:72-78]().

### Voice Management
`EdgeTTSVoiceManager` maintains a mapping of `Lang` to default Edge voices (e.g., `zh-CN` to `zh-CN-XiaoxiaoNeural`) and handles fetching the available voice list from Microsoft's servers [src/main/kotlin/cn/yiiguxing/plugin/translate/tts/microsoft/EdgeTTSVoiceManager.kt:22-160]().

**Sources:**
- [src/main/kotlin/cn/yiiguxing/plugin/translate/tts/microsoft/EdgeTTSSource.kt:48-137]()
- [src/main/kotlin/cn/yiiguxing/plugin/translate/tts/microsoft/EdgeTTSSettings.kt:10-20]()

---

## OpenAI TTS Engine

The `OpenAiTTSPlayer` leverages OpenAI's `v1/audio/speech` endpoint.

### Implementation Details
- **Loader**: Uses `PlaybackLoader.MultiSource` to handle long texts by splitting them into 300-character chunks [src/main/kotlin/cn/yiiguxing/plugin/translate/tts/OpenAiTTSPlayer.kt:64-66]().
- **Service Integration**: Uses `OpenAiService.speech()` which executes an HTTP POST request with a `SpeechRequest` payload (containing model, input text, and voice) [src/main/kotlin/cn/yiiguxing/plugin/translate/tts/OpenAiTTSPlayer.kt:82]().
- **Configuration**: If the engine is not configured (missing API key), it prompts the user with the `OpenAISettingsDialog` [src/main/kotlin/cn/yiiguxing/plugin/translate/tts/OpenAiTTSPlayer.kt:72-79]().

**Sources:**
- [src/main/kotlin/cn/yiiguxing/plugin/translate/tts/OpenAiTTSPlayer.kt:26-47]()
- [src/main/kotlin/cn/yiiguxing/plugin/translate/trans/openai/OpenAiService.kt:1-153]()

---

## UI Integration: TTSButton

The `TTSButton` is the primary UI entry point for speech.

- **State Management**: It observes `PlaybackStatus` (PREPARING, PLAYING, STOPPED) to update its icon from a passive sound icon to a loading `AnimatedIcon` or a `Stop` icon [src/main/kotlin/cn/yiiguxing/plugin/translate/ui/TTSButton.kt:75-92]().
- **Interaction**: Clicking the button calls `TextToSpeech.speak()`. If audio is already playing, it calls `stop()` on the `PlaybackController` [src/main/kotlin/cn/yiiguxing/plugin/translate/ui/TTSButton.kt:55-64]().

**Sources:**
- [src/main/kotlin/cn/yiiguxing/plugin/translate/ui/TTSButton.kt:23-53]()
- [src/main/kotlin/cn/yiiguxing/plugin/translate/tts/sound/PlaybackStatus.kt:1-25]()

---

# Page: Settings System

# Settings System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/main/kotlin/cn/yiiguxing/plugin/translate/Settings.kt](src/main/kotlin/cn/yiiguxing/plugin/translate/Settings.kt)
- [src/main/kotlin/cn/yiiguxing/plugin/translate/action/SettingsAction.kt](src/main/kotlin/cn/yiiguxing/plugin/translate/action/SettingsAction.kt)
- [src/main/kotlin/cn/yiiguxing/plugin/translate/ui/DefaultHyperlinkListener.kt](src/main/kotlin/cn/yiiguxing/plugin/translate/ui/DefaultHyperlinkListener.kt)
- [src/main/kotlin/cn/yiiguxing/plugin/translate/ui/settings/ConfigurableUi.kt](src/main/kotlin/cn/yiiguxing/plugin/translate/ui/settings/ConfigurableUi.kt)
- [src/main/kotlin/cn/yiiguxing/plugin/translate/ui/settings/SettingsPanel.kt](src/main/kotlin/cn/yiiguxing/plugin/translate/ui/settings/SettingsPanel.kt)
- [src/main/kotlin/cn/yiiguxing/plugin/translate/ui/settings/SettingsUi.kt](src/main/kotlin/cn/yiiguxing/plugin/translate/ui/settings/SettingsUi.kt)
- [src/main/kotlin/cn/yiiguxing/plugin/translate/ui/settings/TranslationConfigurable.kt](src/main/kotlin/cn/yiiguxing/plugin/translate/ui/settings/TranslationConfigurable.kt)
- [src/main/kotlin/cn/yiiguxing/plugin/translate/ui/settings/TranslationEngine.kt](src/main/kotlin/cn/yiiguxing/plugin/translate/ui/settings/TranslationEngine.kt)
- [src/main/kotlin/cn/yiiguxing/plugin/translate/util/Hyperlinks.kt](src/main/kotlin/cn/yiiguxing/plugin/translate/util/Hyperlinks.kt)
- [src/main/resources/messages/TranslationBundle.properties](src/main/resources/messages/TranslationBundle.properties)
- [src/main/resources/messages/TranslationBundle_ja.properties](src/main/resources/messages/TranslationBundle_ja.properties)
- [src/main/resources/messages/TranslationBundle_ko.properties](src/main/resources/messages/TranslationBundle_ko.properties)
- [src/main/resources/messages/TranslationBundle_zh_CN.properties](src/main/resources/messages/TranslationBundle_zh_CN.properties)

</details>



The Settings System is the core configuration framework for the Translation Plugin, responsible for storing, managing, and persisting user preferences across IDE sessions. It handles all configuration data from translation engines and language preferences to UI behavior and font settings.

For information about language-specific configuration options, see [Language Settings](#6.1). For details on configuring specific translation engines, see [Translation Engine Settings](#6.2).

## Core Architecture

The Settings System is built around a central `Settings` class that implements IntelliJ's persistence framework, with supporting UI components and change notification mechanisms.

**Settings System Architecture**

```mermaid
graph TD
    subgraph "Core Components"
        Settings["Settings<br>PersistentStateComponent"]
        PersistenceFramework["IntelliJ Persistence<br>Framework"]
        MessageBus["SettingsChangeListener<br>Message Bus"]
    end
    
    subgraph "Settings Categories"
        TranslatorSettings["TranslationEngine Settings"]
        TTSSettings["TTS Engine Settings"]
        UISettings["UI Settings"]
        LanguageSettings["Language Settings"]
        WordbookSettings["WordBook Settings"]
        OtherSettings["Cache, History, etc."]
    end
    
    subgraph "UI Components"
        SettingsPanel["SettingsPanel"]
        EngineConfigDialogs["Engine Configuration<br>Dialogs"]
    end
    
    subgraph "Consumers"
        TranslationService["Translation Service"]
        TTSService["TTS Service"]
        UIComponents["UI Components"]
        WordbookService["WordBook Service"]
    end
    
    Settings --> PersistenceFramework
    Settings --> MessageBus
    
    Settings --> TranslatorSettings
    Settings --> TTSSettings
    Settings --> UISettings
    Settings --> LanguageSettings
    Settings --> WordbookSettings
    Settings --> OtherSettings
    
    SettingsPanel --> Settings
    EngineConfigDialogs --> TranslatorSettings
    
    MessageBus --> TranslationService
    MessageBus --> TTSService
    MessageBus --> UIComponents
    MessageBus --> WordbookService
```

Sources:
- [src/main/kotlin/cn/yiiguxing/plugin/translate/Settings.kt:32-33]()
- [src/main/kotlin/cn/yiiguxing/plugin/translate/ui/settings/SettingsPanel.kt:40-43]()

## Settings Storage and State Management

The `Settings` class is the backbone of the Settings System, implementing IntelliJ's `PersistentStateComponent` interface to support automatic serialization and deserialization of settings.

**Settings Class Structure**

```mermaid
classDiagram
    class Settings {
        -isInitialized: Boolean
        +translator: TranslationEngine
        +ttsEngine: TTSEngine
        +primaryLanguage: Lang
        +youdaoTranslateSettings: YoudaoTranslateSettings
        +baiduTranslateSettings: BaiduTranslateSettings
        +aliTranslateSettings: AliTranslateSettings
        +primaryFontFamily: String
        +phoneticFontFamily: String
        +ignoreRegex: String
        +separators: String
        +keepFormat: Boolean
        +autoPlayTTS: Boolean
        +ttsSource: TTSSource
        +foldOriginal: Boolean
        +translationWindowLocation: WindowLocation
        +wordbookStoragePath: String
        +getState(): Settings
        +loadState(state: Settings): void
        +initializeComponent(): void
        +static getInstance(): Settings
    }
    
    class PersistentStateComponent {
        <<interface>>
        +getState(): State
        +loadState(state: State): void
    }
    
    class AppKeySettings {
        <<abstract>>
        +appId: String
        +getAppKey(): String
        +setAppKey(value: String): void
        +isAppKeySet: Boolean
    }
    
    class SettingsChangeListener {
        <<interface>>
        +onTranslatorChanged()
        +onTTSEngineChanged()
        +onOverrideFontChanged()
        +onWordbookStoragePathChanged()
    }
    
    Settings ..|> PersistentStateComponent
    Settings --> SettingsChangeListener: "notifies"
    AppKeySettings <|-- YoudaoTranslateSettings
    AppKeySettings <|-- BaiduTranslateSettings
    AppKeySettings <|-- AliTranslateSettings
    Settings --> YoudaoTranslateSettings: has
    Settings --> BaiduTranslateSettings: has
    Settings --> AliTranslateSettings: has
```

Sources:
- [src/main/kotlin/cn/yiiguxing/plugin/translate/Settings.kt:32-188]()
- [src/main/kotlin/cn/yiiguxing/plugin/translate/Settings.kt:266-286]()

The `Settings` class uses Kotlin's property delegates with `observable` to detect changes and trigger notifications via the `SETTINGS_CHANGE_PUBLISHER`:

```kotlin
var translator: TranslationEngine
        by Delegates.observable(TranslationEngine.DEFAULT) { _, oldValue: TranslationEngine, newValue: TranslationEngine ->
            if (isInitialized && oldValue != newValue) {
                SETTINGS_CHANGE_PUBLISHER.onTranslatorChanged(this, newValue)
            }
        }
```

Sources:
- [src/main/kotlin/cn/yiiguxing/plugin/translate/Settings.kt:42-47]()

## Settings Change Notification System

When settings change, the plugin notifies interested components through IntelliJ's message bus system.

**Settings Change Notification Flow**

```mermaid
sequenceDiagram
    participant SettingsPanel
    participant Settings
    participant MessageBus["MessageBus (SETTINGS_CHANGE_PUBLISHER)"]
    participant Consumers as "Consumer Components"
    
    SettingsPanel->>Settings: apply settings
    Note over Settings: Property value changes via Delegates.observable
    Settings->>MessageBus: Publish change event (e.g. onTranslatorChanged)
    MessageBus->>Consumers: Notify via SettingsChangeListener
    Note over Consumers: Update behavior (e.g. TranslateService updates engine)
```

The `SettingsChangeListener` interface defines methods for handling different types of settings changes, such as engine swaps or font overrides.

Sources:
- [src/main/kotlin/cn/yiiguxing/plugin/translate/Settings.kt:42-53]()
- [src/main/kotlin/cn/yiiguxing/plugin/translate/Settings.kt:315-329]()

## Settings Panel UI

The `SettingsPanel` class implements the UI for configuring all plugin settings. It's organized into several sections for different types of settings.

**Settings Panel Structure**

```mermaid
graph TD
    SettingsPanel["SettingsPanel"]-->GeneralSection["General Settings"]
    SettingsPanel-->TextSelectionSection["Text Selection Settings"]
    SettingsPanel-->FontSection["Font Settings"]
    SettingsPanel-->PopupSection["Translation Popup Settings"]
    SettingsPanel-->ReplaceSection["Translate & Replace Settings"]
    SettingsPanel-->WordOfDaySection["Word of the Day Settings"]
    SettingsPanel-->WordbookSection["WordBook Settings"]
    SettingsPanel-->CacheSection["Cache & History Settings"]
    SettingsPanel-->OtherSection["Other Settings"]
    
    GeneralSection-->TranslationEngineComboBox["translationEngineComboBox"]
    GeneralSection-->TTSEngineComboBox["ttsEngineComboBox"]
    GeneralSection-->PrimaryLanguageComboBox["primaryLanguageComboBox"]
    
    FontSection-->PrimaryFontComboBox["primaryFontComboBox"]
    FontSection-->PhoneticFontComboBox["phoneticFontComboBox"]
    FontSection-->FontPreview["primaryFontPreview"]
    
    TextSelectionSection-->SeparatorsField["separatorTextField"]
    TextSelectionSection-->IgnoreRegexField["ignoreRegExp"]
    
    WordbookSection-->StoragePath["wordbookStoragePathField"]
    
    CacheSection-->CacheSize["cacheSizeLabel"]
    CacheSection-->ClearCacheButton["clearCacheButton"]
    CacheSection-->HistorySize["maxHistoriesSizeComboBox"]
```

Sources:
- [src/main/kotlin/cn/yiiguxing/plugin/translate/ui/settings/SettingsPanel.kt:40-180]()
- [src/main/kotlin/cn/yiiguxing/plugin/translate/ui/settings/SettingsUi.kt:54-200]()

The `SettingsPanel` handles:
- Displaying current settings from the `Settings` persistent component [src/main/kotlin/cn/yiiguxing/plugin/translate/ui/settings/SettingsPanel.kt:40-43]().
- Validating user input, particularly for the `ignoreRegExp` field [src/main/kotlin/cn/yiiguxing/plugin/translate/ui/settings/SettingsPanel.kt:162-179]().
- Applying changes and resetting UI resources [src/main/kotlin/cn/yiiguxing/plugin/translate/ui/settings/TranslationConfigurable.kt:44-55]().

## Translation Engine Configuration

The plugin supports multiple translation engines, each with its own configuration requirements. The `TranslationEngine` enum defines the supported engines and provides methods to check configuration status and show setup dialogs.

**Translation Engine Structure**

```mermaid
graph TD
    TranslationEngine["TranslationEngine<br>Enum"]-->MICROSOFT["MICROSOFT<br>Microsoft Translator"]
    TranslationEngine-->GOOGLE["GOOGLE<br>Google Translate"]
    TranslationEngine-->YOUDAO["YOUDAO<br>Youdao Translate"]
    TranslationEngine-->BAIDU["BAIDU<br>Baidu Translate"]
    TranslationEngine-->ALI["ALI<br>Alibaba Translate"]
    TranslationEngine-->DEEPL["DEEPL<br>DeepL Translator"]
    TranslationEngine-->OPENAI["OPEN_AI<br>OpenAI Translator"]
    
    GOOGLE-->GoogleSettings["Google Server Settings"]
    YOUDAO-->YoudaoSettings["Youdao API Keys"]
    BAIDU-->BaiduSettings["Baidu API Keys"]
    ALI-->AliSettings["Alibaba API Keys"]
    DEEPL-->DeeplSettings["DeepL Auth Key"]
    OPENAI-->OpenAISettings["OpenAI API Keys + Model Config"]
```

Sources:
- [src/main/kotlin/cn/yiiguxing/plugin/translate/ui/settings/TranslationEngine.kt:30-52]()
- [src/main/kotlin/cn/yiiguxing/plugin/translate/ui/settings/TranslationEngine.kt:103-133]()

Each translation engine has different properties and configuration requirements:

| Engine | Name | API Keys Required | Configuration Dialog |
|--------|------|-------------------|----------------------|
| Microsoft | Microsoft Translator | No | N/A |
| Google | Google Translate | No (server only) | `GoogleSettingsDialog` |
| Youdao | Youdao Translate | Yes | `YoudaoSettingsDialog` |
| Baidu | Baidu Translate | Yes | `AppKeySettingsDialog` |
| Ali | Alibaba Translate | Yes | `AppKeySettingsDialog` |
| DeepL | DeepL Translator | Yes | `DeeplSettingsDialog` |
| OpenAI | OpenAI Translator | Yes | `OpenAISettingsDialog` |

Sources:
- [src/main/kotlin/cn/yiiguxing/plugin/translate/ui/settings/TranslationEngine.kt:30-52]()
- [src/main/kotlin/cn/yiiguxing/plugin/translate/ui/settings/TranslationEngine.kt:87-99]()

## Language Settings

The plugin supports a comprehensive set of languages and strategies for source/target selection.

**Language Management**

```mermaid
graph TD
    LanguageSystem["Language System"]-->LangEnum["Lang Enum"]
    LanguageSystem-->LanguageBundle["LanguageBundle<br>(Localization)"]
    LanguageSystem-->LanguageSelection["LanguageSelection<br>Strategy Enum"]
    
    LanguageSelection-->MAIN_OR_ENGLISH["MAIN_OR_ENGLISH"]
    LanguageSelection-->PRIMARY["PRIMARY"]
    LanguageSelection-->LAST_USED["LAST_USED"]
```

Sources:
- [src/main/kotlin/cn/yiiguxing/plugin/translate/Settings.kt:58-62]()
- [src/main/kotlin/cn/yiiguxing/plugin/translate/Settings.kt:309-313]()
- [src/main/resources/messages/TranslationBundle.properties:73-75]()

For information about language configuration options, see [Language Settings](#6.1).

## WordBook Storage Settings

The Settings System manages the WordBook storage path, allowing users to sync their wordbooks across devices via cloud folders.

```mermaid
graph LR
    Settings["Settings"]-->StoragePath["wordbookStoragePath<br>property"]
    StoragePath-->ChangeListener["onWordbookStoragePathChanged<br>notification"]
    ChangeListener-->WordBookService["WordBookService"]
    
    SettingsPanel["SettingsPanel"]-->StoragePathUI["WordbookStoragePathBrowser"]
    StoragePathUI-->FilePicker["File chooser dialog"]
    FilePicker-->StoragePath
```

Sources:
- [src/main/kotlin/cn/yiiguxing/plugin/translate/Settings.kt:178-182]()
- [src/main/kotlin/cn/yiiguxing/plugin/translate/ui/settings/SettingsPanel.kt:63-68]()

## Configuration Storage

The Settings System uses IntelliJ's persistence framework to store settings in XML format within the IDE configuration directory.

```mermaid
graph LR
    Settings["@State annotation<br>on Settings class"]-->Storage["@Storage annotation"]
    Storage-->XMLFile["Translation.Settings.xml"]
    Settings-->getState["getState()"]
    Settings-->loadState["loadState()"]
    getState-->XMLSerialization["XmlSerializerUtil.copyBean"]
```

Sources:
- [src/main/kotlin/cn/yiiguxing/plugin/translate/Settings.kt:32-33]()
- [src/main/kotlin/cn/yiiguxing/plugin/translate/Settings.kt:189-193]()

## Secure Credential Storage

The plugin securely stores sensitive information like API keys using IntelliJ's credential storage system (`PasswordSafe`).

```mermaid
graph TD
    AppKeySettings["AppKeySettings<br>abstract class"]-->KeyManager["SimpleStringCredentialManager"]
    KeyManager-->CredentialStore["IntelliJ PasswordSafe"]
    AppKeySettings-->AppID["appId property"]
    AppKeySettings-->GetAppKey["getAppKey()"]
    AppKeySettings-->SetAppKey["setAppKey()"]
```

Sources:
- [src/main/kotlin/cn/yiiguxing/plugin/translate/Settings.kt:226-231]()
- [src/main/kotlin/cn/yiiguxing/plugin/translate/Settings.kt:266-286]()

## Settings Localization

The plugin supports multiple languages through resource bundles like `TranslationBundle.properties`. The `message()` function is used to retrieve localized strings for the settings UI.

Sources:
- [src/main/kotlin/cn/yiiguxing/plugin/translate/Settings.kt:173]()
- [src/main/resources/messages/TranslationBundle.properties:16-26]()
- [src/main/resources/messages/TranslationBundle_ja.properties:16-26]()
- [src/main/resources/messages/TranslationBundle_ko.properties:16-26]()

---

# Page: Language Settings

# Language Settings

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/main/kotlin/cn/yiiguxing/plugin/translate/TranslationBundle.kt](src/main/kotlin/cn/yiiguxing/plugin/translate/TranslationBundle.kt)
- [src/main/kotlin/cn/yiiguxing/plugin/translate/action/FixedIconToggleAction.kt](src/main/kotlin/cn/yiiguxing/plugin/translate/action/FixedIconToggleAction.kt)
- [src/main/kotlin/cn/yiiguxing/plugin/translate/action/PinBalloonAction.kt](src/main/kotlin/cn/yiiguxing/plugin/translate/action/PinBalloonAction.kt)
- [src/main/kotlin/cn/yiiguxing/plugin/translate/action/TranslationPromoter.kt](src/main/kotlin/cn/yiiguxing/plugin/translate/action/TranslationPromoter.kt)
- [src/main/kotlin/cn/yiiguxing/plugin/translate/action/actions.kt](src/main/kotlin/cn/yiiguxing/plugin/translate/action/actions.kt)
- [src/main/kotlin/cn/yiiguxing/plugin/translate/trans/Languages.kt](src/main/kotlin/cn/yiiguxing/plugin/translate/trans/Languages.kt)
- [src/main/kotlin/cn/yiiguxing/plugin/translate/ui/LangComboBoxLink.kt](src/main/kotlin/cn/yiiguxing/plugin/translate/ui/LangComboBoxLink.kt)
- [src/main/kotlin/cn/yiiguxing/plugin/translate/ui/LanguageSelectPopupUI.kt](src/main/kotlin/cn/yiiguxing/plugin/translate/ui/LanguageSelectPopupUI.kt)
- [src/main/kotlin/cn/yiiguxing/plugin/translate/ui/LanguageSelectPopups.kt](src/main/kotlin/cn/yiiguxing/plugin/translate/ui/LanguageSelectPopups.kt)
- [src/main/resources/messages/LanguageBundle.properties](src/main/resources/messages/LanguageBundle.properties)
- [src/main/resources/messages/LanguageBundle_ja.properties](src/main/resources/messages/LanguageBundle_ja.properties)
- [src/main/resources/messages/LanguageBundle_ko.properties](src/main/resources/messages/LanguageBundle_ko.properties)
- [src/main/resources/messages/LanguageBundle_zh_CN.properties](src/main/resources/messages/LanguageBundle_zh_CN.properties)

</details>



The Language Settings system in the Translation Plugin manages how languages are configured, localized, and selected throughout the translation process. It encompasses the core language model, localization bundles, primary language selection strategies, and specialized UI components for language selection.

## Language Model and Localization

The plugin uses a comprehensive language model represented by the `Lang` enum. This enum defines the supported languages, their ISO-like codes, and their display names.

### The Lang Enum

The `Lang` enum is the central authority for language definitions. Each entry contains:
- `languageName`: The English name of the language [src/main/kotlin/cn/yiiguxing/plugin/translate/trans/Languages.kt:30]().
- `code`: The language code used for API requests [src/main/kotlin/cn/yiiguxing/plugin/translate/trans/Languages.kt:33]().
- `localeNameKey`: A property key for the `LanguageBundle` to provide localized names [src/main/kotlin/cn/yiiguxing/plugin/translate/trans/Languages.kt:31-32]().

Special entries include `AUTO` for automatic detection [src/main/kotlin/cn/yiiguxing/plugin/translate/trans/Languages.kt:37]() and `UNKNOWN` for unrecognized inputs [src/main/kotlin/cn/yiiguxing/plugin/translate/trans/Languages.kt:40]().

### Language Localization

Localization is handled via `LanguageBundle`, which extends `TranslationDynamicBundle` [src/main/kotlin/cn/yiiguxing/plugin/translate/trans/Languages.kt:11](). The plugin provides translations for language names in several properties files:
- `LanguageBundle.properties`: Default English names [src/main/resources/messages/LanguageBundle.properties:1-136]().
- `LanguageBundle_zh_CN.properties`: Simplified Chinese names.
- `LanguageBundle_ja.properties`: Japanese names [src/main/resources/messages/LanguageBundle_ja.properties:1-136]().
- `LanguageBundle_ko.properties`: Korean names [src/main/resources/messages/LanguageBundle_ko.properties:1-136]().

### Data Structure: LanguagePair

The `LanguagePair` data class is used to persist a source-target language combination, often used in history or settings persistence [src/main/kotlin/cn/yiiguxing/plugin/translate/trans/Languages.kt:15-18]().

Sources: [src/main/kotlin/cn/yiiguxing/plugin/translate/trans/Languages.kt:1-50](), [src/main/resources/messages/LanguageBundle.properties:1-136]()

## Language Selection Strategies

The plugin supports different strategies for determining the target language of a translation, configured via the `TargetLanguageSelection` setting.

| Strategy | Description |
| :--- | :--- |
| `DEFAULT` | Uses a "Main or English" strategy. If the source is the primary language, it translates to English; otherwise, it translates to the primary language. |
| `PRIMARY_LANGUAGE` | Always targets the user-configured primary language. |
| `LAST` | Uses the last selected target language from the previous translation session. |

Sources: [src/main/kotlin/cn/yiiguxing/plugin/translate/Settings.kt:309-313]()

## Language Selection UI Components

The plugin provides specialized Swing components and popups to allow users to switch languages quickly.

### LangComboBoxLink

`LangComboBoxLink` is a custom UI component that looks like a link with a dropdown triangle [src/main/kotlin/cn/yiiguxing/plugin/translate/ui/LangComboBoxLink.kt:23](). It is used in the translation dialog and balloon to display the currently selected language.

- **Interaction**: Clicking the link triggers `doClick()`, which invokes `LangComboBoxLinkListener` [src/main/kotlin/cn/yiiguxing/plugin/translate/ui/LangComboBoxLink.kt:45,79]().
- **Popup**: It generates a `JBPopup` using `JBPopupFactory.createPopupChooserBuilder` containing the list of available languages [src/main/kotlin/cn/yiiguxing/plugin/translate/ui/LangComboBoxLink.kt:86-91]().
- **Selection**: When a language is chosen, `onItemChosen` updates the label text and notifies listeners [src/main/kotlin/cn/yiiguxing/plugin/translate/ui/LangComboBoxLink.kt:53-61]().

### LanguageSelectPopupUI

`LanguageSelectPopupUI` provides a more complex interface for selecting both source and target languages simultaneously, often used in toolbars [src/main/kotlin/cn/yiiguxing/plugin/translate/ui/LanguageSelectPopupUI.kt:25-30]().

- **Components**: Contains two `ComboBox<Lang>` instances and an `ActionButton` to confirm the selection [src/main/kotlin/cn/yiiguxing/plugin/translate/ui/LanguageSelectPopupUI.kt:31-33]().
- **Focus Management**: Implements a custom `DefaultFocusTraversalPolicy` to cycle focus between the source combo, target combo, and the action button [src/main/kotlin/cn/yiiguxing/plugin/translate/ui/LanguageSelectPopupUI.kt:75-95]().
- **Keyboard Support**: Maps the `ENTER` key to show the combo popup or transfer focus, and `LEFT`/`RIGHT` keys to navigate between components [src/main/kotlin/cn/yiiguxing/plugin/translate/ui/LanguageSelectPopupUI.kt:98-109]().

### Visual Data Flow: Language Selection

The following diagram bridges the UI components to the underlying `Lang` model.

```mermaid
graph TD
    subgraph "UI Space"
        LCL["LangComboBoxLink"]
        LSP["LanguageSelectPopupUI"]
        LML["LanguageListModel"]
    end

    subgraph "Code Entity Space"
        LE["Lang (Enum)"]
        LB["LanguageBundle (Resource)"]
        SET["Settings (Persistent)"]
    end

    LCL -- "displays" --> LE
    LSP -- "updates" --> SET
    LML -- "wraps" --> LE
    LE -- "localizes via" --> LB
    SET -- "stores" --> LE
    LCL -- "uses" --> LML
```

Sources: [src/main/kotlin/cn/yiiguxing/plugin/translate/ui/LangComboBoxLink.kt:23-114](), [src/main/kotlin/cn/yiiguxing/plugin/translate/ui/LanguageSelectPopupUI.kt:25-145](), [src/main/kotlin/cn/yiiguxing/plugin/translate/ui/LanguageSelectPopups.kt:8-19]()

## Action Promotion and Priority

In some UI contexts (like the Editor), multiple translation-related actions might compete. The `TranslationPromoter` ensures that important actions are prioritized.

- **ImportantTranslationAction**: An interface for actions that have a specific `priority` [src/main/kotlin/cn/yiiguxing/plugin/translate/action/TranslationPromoter.kt:9]().
- **PinBalloonAction**: An example of an important action with priority `1` [src/main/kotlin/cn/yiiguxing/plugin/translate/action/PinBalloonAction.kt:9-11]().
- **Promoter Logic**: `TranslationPromoter` sorts actions based on this priority, ensuring high-priority plugin actions appear first in action lists [src/main/kotlin/cn/yiiguxing/plugin/translate/action/TranslationPromoter.kt:16-18]().

### Action Priority Diagram

```mermaid
flowchart LR
    subgraph "Action System"
        AP["TranslationPromoter"]
        AA["AnAction"]
    end

    subgraph "Priority Interface"
        ITA["ImportantTranslationAction"]
        PB["PinBalloonAction (Priority 1)"]
    end

    AP -- "promote()" --> AA
    AA -- "is" --> ITA
    ITA -- "implemented by" --> PB
    AP -- "sorts by" --> ITA
```

Sources: [src/main/kotlin/cn/yiiguxing/plugin/translate/action/TranslationPromoter.kt:7-20](), [src/main/kotlin/cn/yiiguxing/plugin/translate/action/PinBalloonAction.kt:9-11]()

---

# Page: Translation Engine Settings

# Translation Engine Settings

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/main/kotlin/cn/yiiguxing/plugin/translate/Settings.kt](src/main/kotlin/cn/yiiguxing/plugin/translate/Settings.kt)
- [src/main/kotlin/cn/yiiguxing/plugin/translate/TranslationPlugin.kt](src/main/kotlin/cn/yiiguxing/plugin/translate/TranslationPlugin.kt)
- [src/main/kotlin/cn/yiiguxing/plugin/translate/action/SwitchEngineAction.kt](src/main/kotlin/cn/yiiguxing/plugin/translate/action/SwitchEngineAction.kt)
- [src/main/kotlin/cn/yiiguxing/plugin/translate/trans/deepl/DeeplCredential.kt](src/main/kotlin/cn/yiiguxing/plugin/translate/trans/deepl/DeeplCredential.kt)
- [src/main/kotlin/cn/yiiguxing/plugin/translate/trans/deepl/DeeplSettingsDialog.kt](src/main/kotlin/cn/yiiguxing/plugin/translate/trans/deepl/DeeplSettingsDialog.kt)
- [src/main/kotlin/cn/yiiguxing/plugin/translate/trans/google/GoogleSettings.kt](src/main/kotlin/cn/yiiguxing/plugin/translate/trans/google/GoogleSettings.kt)
- [src/main/kotlin/cn/yiiguxing/plugin/translate/trans/google/GoogleSettingsDialog.kt](src/main/kotlin/cn/yiiguxing/plugin/translate/trans/google/GoogleSettingsDialog.kt)
- [src/main/kotlin/cn/yiiguxing/plugin/translate/trans/openai/AzureServiceVersion.kt](src/main/kotlin/cn/yiiguxing/plugin/translate/trans/openai/AzureServiceVersion.kt)
- [src/main/kotlin/cn/yiiguxing/plugin/translate/trans/openai/OpenAiCredentials.kt](src/main/kotlin/cn/yiiguxing/plugin/translate/trans/openai/OpenAiCredentials.kt)
- [src/main/kotlin/cn/yiiguxing/plugin/translate/trans/openai/OpenAiModel.kt](src/main/kotlin/cn/yiiguxing/plugin/translate/trans/openai/OpenAiModel.kt)
- [src/main/kotlin/cn/yiiguxing/plugin/translate/trans/openai/OpenAiService.kt](src/main/kotlin/cn/yiiguxing/plugin/translate/trans/openai/OpenAiService.kt)
- [src/main/kotlin/cn/yiiguxing/plugin/translate/trans/openai/OpenAiSettings.kt](src/main/kotlin/cn/yiiguxing/plugin/translate/trans/openai/OpenAiSettings.kt)
- [src/main/kotlin/cn/yiiguxing/plugin/translate/trans/openai/OpenAiTtsVoice.kt](src/main/kotlin/cn/yiiguxing/plugin/translate/trans/openai/OpenAiTtsVoice.kt)
- [src/main/kotlin/cn/yiiguxing/plugin/translate/trans/openai/audio/SpeechRequest.kt](src/main/kotlin/cn/yiiguxing/plugin/translate/trans/openai/audio/SpeechRequest.kt)
- [src/main/kotlin/cn/yiiguxing/plugin/translate/trans/openai/ui/OpenAISettingsDialog.kt](src/main/kotlin/cn/yiiguxing/plugin/translate/trans/openai/ui/OpenAISettingsDialog.kt)
- [src/main/kotlin/cn/yiiguxing/plugin/translate/trans/openai/ui/OpenAISettingsUI.kt](src/main/kotlin/cn/yiiguxing/plugin/translate/trans/openai/ui/OpenAISettingsUI.kt)
- [src/main/kotlin/cn/yiiguxing/plugin/translate/trans/openai/ui/OpenAISettingsUiImpl.kt](src/main/kotlin/cn/yiiguxing/plugin/translate/trans/openai/ui/OpenAISettingsUiImpl.kt)
- [src/main/kotlin/cn/yiiguxing/plugin/translate/trans/youdao/YoudaoSettingsDialog.kt](src/main/kotlin/cn/yiiguxing/plugin/translate/trans/youdao/YoudaoSettingsDialog.kt)
- [src/main/kotlin/cn/yiiguxing/plugin/translate/tts/TTSEngine.kt](src/main/kotlin/cn/yiiguxing/plugin/translate/tts/TTSEngine.kt)
- [src/main/kotlin/cn/yiiguxing/plugin/translate/ui/AppKeySettingsDialog.kt](src/main/kotlin/cn/yiiguxing/plugin/translate/ui/AppKeySettingsDialog.kt)
- [src/main/kotlin/cn/yiiguxing/plugin/translate/ui/AppKeySettingsPanel.kt](src/main/kotlin/cn/yiiguxing/plugin/translate/ui/AppKeySettingsPanel.kt)
- [src/main/kotlin/cn/yiiguxing/plugin/translate/ui/settings/SettingsPanel.kt](src/main/kotlin/cn/yiiguxing/plugin/translate/ui/settings/SettingsPanel.kt)
- [src/main/kotlin/cn/yiiguxing/plugin/translate/ui/settings/SettingsUi.kt](src/main/kotlin/cn/yiiguxing/plugin/translate/ui/settings/SettingsUi.kt)
- [src/main/kotlin/cn/yiiguxing/plugin/translate/ui/settings/TranslationEngine.kt](src/main/kotlin/cn/yiiguxing/plugin/translate/ui/settings/TranslationEngine.kt)
- [src/main/kotlin/cn/yiiguxing/plugin/translate/ui/util/CredentialEditor.kt](src/main/kotlin/cn/yiiguxing/plugin/translate/ui/util/CredentialEditor.kt)
- [src/main/kotlin/cn/yiiguxing/plugin/translate/util/UrlTrackingParametersProvider.kt](src/main/kotlin/cn/yiiguxing/plugin/translate/util/UrlTrackingParametersProvider.kt)
- [src/main/kotlin/cn/yiiguxing/plugin/translate/util/credential/PasswordSafeDelegate.kt](src/main/kotlin/cn/yiiguxing/plugin/translate/util/credential/PasswordSafeDelegate.kt)
- [src/main/kotlin/cn/yiiguxing/plugin/translate/util/credential/SimpleStringCredentialManager.kt](src/main/kotlin/cn/yiiguxing/plugin/translate/util/credential/SimpleStringCredentialManager.kt)
- [src/main/kotlin/cn/yiiguxing/plugin/translate/util/credential/StringCredentialManager.kt](src/main/kotlin/cn/yiiguxing/plugin/translate/util/credential/StringCredentialManager.kt)
- [src/main/kotlin/cn/yiiguxing/plugin/translate/view/utils/CefStreamResourceHandler.kt](src/main/kotlin/cn/yiiguxing/plugin/translate/view/utils/CefStreamResourceHandler.kt)
- [src/main/resources/messages/TranslationBundle.properties](src/main/resources/messages/TranslationBundle.properties)
- [src/main/resources/messages/TranslationBundle_ja.properties](src/main/resources/messages/TranslationBundle_ja.properties)
- [src/main/resources/messages/TranslationBundle_ko.properties](src/main/resources/messages/TranslationBundle_ko.properties)
- [src/main/resources/messages/TranslationBundle_zh_CN.properties](src/main/resources/messages/TranslationBundle_zh_CN.properties)

</details>



This page documents the configuration and management of translation engines within the Translation Plugin. It explains how different translation services are integrated, configured, and utilized in the plugin's architecture. For information about language configuration, see [Language Settings](#6.1).

## Overview

The Translation Plugin supports multiple translation engines, each with its own configuration requirements. The plugin architecture allows users to select and configure their preferred translation service, manage API credentials, and customize engine-specific settings.

Title: Translation Engine Architecture
```mermaid
flowchart TD
    subgraph "TranslationEngine System"
        Settings["Settings"]
        TransEngine["TranslationEngine Enum"]
        SettingsPanel["SettingsPanel"]
        ConfigDialogs["Configuration Dialogs"]
        
        Settings --> TransEngine
        SettingsPanel --> Settings
        SettingsPanel --> ConfigDialogs
        ConfigDialogs --> Settings
    end
    
    subgraph "Translation Services"
        MS["MicrosoftTranslator"]
        Google["GoogleTranslator"]
        Youdao["YoudaoTranslator"]
        Baidu["BaiduTranslator"]
        Ali["AliTranslator"]
        DeepL["DeeplTranslator"]
        OpenAI["OpenAiTranslator"]
    end
    
    TransEngine --> MS
    TransEngine --> Google
    TransEngine --> Youdao
    TransEngine --> Baidu
    TransEngine --> Ali
    TransEngine --> DeepL
    TransEngine --> OpenAI
```

Sources:
- [src/main/kotlin/cn/yiiguxing/plugin/translate/ui/settings/TranslationEngine.kt:30-52]()
- [src/main/kotlin/cn/yiiguxing/plugin/translate/Settings.kt:33-189]()

## Supported Translation Engines

The plugin supports several engines via the `TranslationEngine` enum. Each engine has an `intervalLimit` (ms) to handle rate limiting.

| Engine | ID | Configuration Required | Rate Limit Interval |
|--------|----|-----------------------|---------------------|
| Microsoft Translator | `translate.microsoft` | No | 500ms |
| Google Translate | `translate.google` | Yes (Server URL) | 500ms |
| Youdao Translate | `ai.youdao` | Yes (App ID & Key) | 500ms |
| Baidu Translate | `fanyi.baidu` | Yes (App ID & Key) | 1000ms |
| Alibaba Translate | `translate.ali` | Yes (App ID & Key) | 500ms |
| DeepL Translator | `translate.deepl` | Yes (Auth Key) | 1000ms |
| OpenAI Translator | `translate.openai` | Yes (API Key/Endpoint) | 1000ms |

Sources:
- [src/main/kotlin/cn/yiiguxing/plugin/translate/ui/settings/TranslationEngine.kt:30-52]()

## Engine Configuration Architecture

The plugin uses a modular architecture for managing translation engine settings. Each engine implements its own configuration dialog while sharing a common settings framework.

Title: Settings Data Model
```mermaid
classDiagram
    class Settings {
        +TranslationEngine translator
        +YoudaoTranslateSettings youdaoTranslateSettings
        +BaiduTranslateSettings baiduTranslateSettings
        +AliTranslateSettings aliTranslateSettings
        +getState() Settings
        +loadState(Settings state)
    }
    
    class TranslationEngine {
        <<enumeration>>
        MICROSOFT
        GOOGLE
        YOUDAO
        BAIDU
        ALI
        DEEPL
        OPEN_AI
        +isConfigured() boolean
        +showConfigurationDialog() boolean
    }
    
    class AppKeySettings {
        <<interface>>
        +String appId
        +boolean isAppKeySet
    }
    
    class YoudaoTranslateSettings
    class BaiduTranslateSettings
    class AliTranslateSettings
    
    Settings --> "1" TranslationEngine
    Settings --> "1" YoudaoTranslateSettings
    Settings --> "1" BaiduTranslateSettings
    Settings --> "1" AliTranslateSettings
    AppKeySettings <|.. YoudaoTranslateSettings
    AppKeySettings <|.. BaiduTranslateSettings
    AppKeySettings <|.. AliTranslateSettings
```

The `Settings` class manages all configuration data via the `PersistentStateComponent` interface [src/main/kotlin/cn/yiiguxing/plugin/translate/Settings.kt:33-33](). The `TranslationEngine` enum provides the logic to check configuration status [src/main/kotlin/cn/yiiguxing/plugin/translate/ui/settings/TranslationEngine.kt:87-99]() and launch the appropriate UI [src/main/kotlin/cn/yiiguxing/plugin/translate/ui/settings/TranslationEngine.kt:103-133]().

Sources:
- [src/main/kotlin/cn/yiiguxing/plugin/translate/Settings.kt:33-79]()
- [src/main/kotlin/cn/yiiguxing/plugin/translate/ui/settings/TranslationEngine.kt:65-133]()

## Engine Selection UI

The translation engines are configured through the `SettingsPanel`. This panel manages the lifecycle of engine selection and triggers engine-specific dialogs.

Title: Settings Lifecycle
```mermaid
sequenceDiagram
    participant User as "User"
    participant SP as "SettingsPanel"
    participant S as "Settings"
    participant TE as "TranslationEngine"
    participant D as "SettingsDialog"
    
    User->>SP: Select Engine (ComboBox)
    SP->>S: set translator
    User->>SP: Click Configure Button
    SP->>TE: showConfigurationDialog()
    TE->>D: showAndGet()
    D-->>User: Input Credentials
    User->>D: OK
    D->>S: Save State
    SP->>SP: apply()
```

The `SettingsPanel` handles the `apply()` and `reset()` lifecycle required by the IntelliJ `Configurable` API [src/main/kotlin/cn/yiiguxing/plugin/translate/ui/settings/SettingsPanel.kt:40-43]().

Sources:
- [src/main/kotlin/cn/yiiguxing/plugin/translate/ui/settings/SettingsPanel.kt:154-159]()
- [src/main/kotlin/cn/yiiguxing/plugin/translate/ui/settings/TranslationEngine.kt:103-133]()

## Engine-Specific Configuration

### API Key Based Engines (Youdao, Baidu, Alibaba)
These engines utilize the `AppKeySettingsPanel` [src/main/kotlin/cn/yiiguxing/plugin/translate/ui/settings/TranslationEngine.kt:109-113](). Credentials like `appKey` are managed via `SimpleStringCredentialManager` which interacts with the IDE's `PasswordSafe` [src/main/kotlin/cn/yiiguxing/plugin/translate/util/credential/SimpleStringCredentialManager.kt:8-8]().

### OpenAI Configuration
OpenAI settings are the most complex, managed by `OpenAiSettings` [src/main/kotlin/cn/yiiguxing/plugin/translate/trans/openai/OpenAiSettings.kt:15-15]() and `OpenAISettingsDialog` [src/main/kotlin/cn/yiiguxing/plugin/translate/trans/openai/ui/OpenAISettingsDialog.kt:25-25]().

Title: OpenAI Configuration Flow
```mermaid
flowchart TD
    Dialog["OpenAISettingsDialog"]
    UI["OpenAISettingsUiImpl"]
    Provider["ServiceProvider (OpenAI/Azure)"]
    ConfigType["ConfigType (TRANSLATOR/TTS)"]
    
    Dialog --> UI
    UI --> Provider
    UI --> ConfigType
    
    subgraph "Provider Settings"
        OpenAi["OpenAiSettings.OpenAi"]
        Azure["OpenAiSettings.Azure"]
    end
    
    Provider -->|OpenAI| OpenAi
    Provider -->|Azure| Azure
    
    OpenAi --> Model["OpenAiGPTModel"]
    OpenAi --> Custom["Custom Model"]
    Azure --> Deploy["Deployment ID"]
```

Key features:
- **Service Providers**: Supports standard OpenAI and Azure OpenAI [src/main/kotlin/cn/yiiguxing/plugin/translate/trans/openai/OpenAiSettings.kt:18-18]().
- **Model Selection**: Supports `OpenAiGPTModel` (e.g., GPT-4o, GPT-3.5 Turbo) and `OpenAiTTSModel` [src/main/kotlin/cn/yiiguxing/plugin/translate/trans/openai/OpenAiModel.kt:16-45]().
- **Custom Endpoints**: Allows overriding the API endpoint and path [src/main/kotlin/cn/yiiguxing/plugin/translate/trans/openai/OpenAiSettings.kt:49-50]().
- **TTS Separation**: Can use separate API settings for TTS [src/main/kotlin/cn/yiiguxing/plugin/translate/trans/openai/OpenAiSettings.kt:82-83]().

Sources:
- [src/main/kotlin/cn/yiiguxing/plugin/translate/trans/openai/OpenAiSettings.kt:15-100]()
- [src/main/kotlin/cn/yiiguxing/plugin/translate/trans/openai/ui/OpenAISettingsDialog.kt:25-95]()
- [src/main/kotlin/cn/yiiguxing/plugin/translate/trans/openai/OpenAiModel.kt:16-45]()

### DeepL and Google
- **DeepL**: Managed via `DeeplSettingsDialog`. It requires an `AuthKey` and handles credential verification [src/main/kotlin/cn/yiiguxing/plugin/translate/ui/settings/TranslationEngine.kt:128-128]().
- **Google**: Managed via `GoogleSettingsDialog`. Configuration typically involves setting up a custom API URL if the default is blocked [src/main/kotlin/cn/yiiguxing/plugin/translate/ui/settings/TranslationEngine.kt:127-127]().

## Credential Management

The plugin uses `SimpleStringCredentialManager` to abstract secure storage.

Title: Credential Security System
```mermaid
flowchart LR
    UI["CredentialEditor / Dialog"]
    CM["SimpleStringCredentialManager"]
    PS["PasswordSafe (IntelliJ)"]
    CA["CredentialAttributes"]

    UI -->|set/get| CM
    CM -->|generateServiceName| CA
    CM -->|setPassword| PS
    PS -->|getPassword| CM
```

The system uses `generateServiceName` to create unique keys for the IDE's credential store [src/main/kotlin/cn/yiiguxing/plugin/translate/Settings.kt:13-13]().

Sources:
- [src/main/kotlin/cn/yiiguxing/plugin/translate/Settings.kt:8-14]()
- [src/main/kotlin/cn/yiiguxing/plugin/translate/util/credential/SimpleStringCredentialManager.kt:8-8]()

## Localization of Settings

All engine names and settings labels are localized via `TranslationBundle.properties`. For example:
- `translation.engine.openai.name=OpenAI Translator` [src/main/resources/messages/TranslationBundle.properties:88-88]()
- `settings.label.appId=Application ID:` [src/main/resources/messages/TranslationBundle.properties:39-39]()

Sources:
- [src/main/resources/messages/TranslationBundle.properties:16-88]()

---

# Page: Plugin Updates

# Plugin Updates

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/main/kotlin/cn/yiiguxing/plugin/translate/HelpTopic.kt](src/main/kotlin/cn/yiiguxing/plugin/translate/HelpTopic.kt)
- [src/main/kotlin/cn/yiiguxing/plugin/translate/action/GettingStartedAction.kt](src/main/kotlin/cn/yiiguxing/plugin/translate/action/GettingStartedAction.kt)
- [src/main/kotlin/cn/yiiguxing/plugin/translate/action/SupportAction.kt](src/main/kotlin/cn/yiiguxing/plugin/translate/action/SupportAction.kt)
- [src/main/kotlin/cn/yiiguxing/plugin/translate/action/WhatsNewAction.kt](src/main/kotlin/cn/yiiguxing/plugin/translate/action/WhatsNewAction.kt)
- [src/main/kotlin/cn/yiiguxing/plugin/translate/activity/BaseStartupActivity.kt](src/main/kotlin/cn/yiiguxing/plugin/translate/activity/BaseStartupActivity.kt)
- [src/main/kotlin/cn/yiiguxing/plugin/translate/activity/IdeaVersionUpgradeNoticeActivity.kt](src/main/kotlin/cn/yiiguxing/plugin/translate/activity/IdeaVersionUpgradeNoticeActivity.kt)
- [src/main/kotlin/cn/yiiguxing/plugin/translate/ui/ActionLink.kt](src/main/kotlin/cn/yiiguxing/plugin/translate/ui/ActionLink.kt)
- [src/main/kotlin/cn/yiiguxing/plugin/translate/update/UpdateManager.kt](src/main/kotlin/cn/yiiguxing/plugin/translate/update/UpdateManager.kt)
- [src/main/kotlin/cn/yiiguxing/plugin/translate/update/Version.kt](src/main/kotlin/cn/yiiguxing/plugin/translate/update/Version.kt)
- [src/main/kotlin/cn/yiiguxing/plugin/translate/update/WhatsNew.kt](src/main/kotlin/cn/yiiguxing/plugin/translate/update/WhatsNew.kt)
- [src/main/kotlin/cn/yiiguxing/plugin/translate/util/IdeVersion.kt](src/main/kotlin/cn/yiiguxing/plugin/translate/util/IdeVersion.kt)
- [src/main/kotlin/cn/yiiguxing/plugin/translate/util/Notifications.kt](src/main/kotlin/cn/yiiguxing/plugin/translate/util/Notifications.kt)
- [src/main/kotlin/cn/yiiguxing/plugin/translate/view/ITP.kt](src/main/kotlin/cn/yiiguxing/plugin/translate/view/ITP.kt)
- [src/main/kotlin/cn/yiiguxing/plugin/translate/view/WebPages.kt](src/main/kotlin/cn/yiiguxing/plugin/translate/view/WebPages.kt)
- [src/main/kotlin/cn/yiiguxing/plugin/translate/view/WebView.kt](src/main/kotlin/cn/yiiguxing/plugin/translate/view/WebView.kt)
- [src/main/kotlin/cn/yiiguxing/plugin/translate/view/WebViewProvider.kt](src/main/kotlin/cn/yiiguxing/plugin/translate/view/WebViewProvider.kt)
- [src/main/kotlin/cn/yiiguxing/plugin/translate/view/utils/CefLocalResourceRequestHandler.kt](src/main/kotlin/cn/yiiguxing/plugin/translate/view/utils/CefLocalResourceRequestHandler.kt)
- [src/main/kotlin/cn/yiiguxing/plugin/translate/view/utils/CefStylesheetHelper.kt](src/main/kotlin/cn/yiiguxing/plugin/translate/view/utils/CefStylesheetHelper.kt)
- [src/main/kotlin/cn/yiiguxing/plugin/translate/view/utils/JsQueryDispatcher.kt](src/main/kotlin/cn/yiiguxing/plugin/translate/view/utils/JsQueryDispatcher.kt)
- [src/main/kotlin/cn/yiiguxing/plugin/translate/wordbook/WordBookImportExport.kt](src/main/kotlin/cn/yiiguxing/plugin/translate/wordbook/WordBookImportExport.kt)
- [src/main/resources/web/error.html](src/main/resources/web/error.html)
- [src/main/resources/web/loading.html](src/main/resources/web/loading.html)
- [src/main/resources/web/release-notes.html](src/main/resources/web/release-notes.html)

</details>



This page documents the update management system in the Translation Plugin. It explains how the plugin detects new versions, notifies users, and provides information about updates. The system ensures users are informed about new features, improvements, and changes to the plugin.

## Overview

The Plugin Updates system automatically detects when the plugin has been updated to a new version and shows appropriate notifications to users. It provides links to documentation, release notes, and support resources to help users understand what's new in each version.

The system is particularly focused on:
- Detecting first-time installations vs. upgrades.
- Highlighting major feature updates.
- Providing access to relevant documentation and support.

```mermaid
flowchart TD
    subgraph "Update Logic Space"
        UM["UpdateManager"]
        VS["Version"]
        WN["WhatsNew"]
    end
    
    subgraph "Natural Language Space"
        UpdateCheck["Check for new version"]
        NotifyUser["Notify User of changes"]
        ShowNotes["Show Release Notes"]
    end
    
    subgraph "Code Entity Space"
        UM_Run["onRunActivity(Project)"]
        VS_IsFeature["isFeatureUpdateOf(Version)"]
        WN_Browse["WhatsNew.browse(Project, Version)"]
    end
    
    UpdateCheck --- UM_Run
    NotifyUser --- UM
    ShowNotes --- WN_Browse
    
    UM_Run --> VS_IsFeature
    VS_IsFeature --> WN_Browse
```
*Bridging Update Logic to Code Entities*

Sources: [src/main/kotlin/cn/yiiguxing/plugin/translate/update/UpdateManager.kt:65-96](), [src/main/kotlin/cn/yiiguxing/plugin/translate/update/Version.kt:64-72](), [src/main/kotlin/cn/yiiguxing/plugin/translate/update/WhatsNew.kt:13-20]()

## Version Management

The plugin uses semantic versioning via the `Version` class [src/main/kotlin/cn/yiiguxing/plugin/translate/update/Version.kt:12](). A version has the format: `major.minor.patch[-prerelease][+buildMetadata]`.

The `Version` class provides methods to:
- Parse version strings using a regex [src/main/kotlin/cn/yiiguxing/plugin/translate/update/Version.kt:158-159]().
- Compare versions via `Comparable<Version>` [src/main/kotlin/cn/yiiguxing/plugin/translate/update/Version.kt:93-107]().
- Check if a version is a feature update (Major or Minor change) [src/main/kotlin/cn/yiiguxing/plugin/translate/update/Version.kt:64-72]().
- Detect pre-releases [src/main/kotlin/cn/yiiguxing/plugin/translate/update/Version.kt:43]().

The system tracks the last known plugin version in the IDE's `PropertiesComponent` storage using the key `${TranslationPlugin.PLUGIN_ID}.version` [src/main/kotlin/cn/yiiguxing/plugin/translate/update/UpdateManager.kt:57]().

Sources: [src/main/kotlin/cn/yiiguxing/plugin/translate/update/Version.kt:12-179](), [src/main/kotlin/cn/yiiguxing/plugin/translate/update/UpdateManager.kt:72-73]()

## Update Detection Process

The update detection process is implemented as a `BaseStartupActivity` [src/main/kotlin/cn/yiiguxing/plugin/translate/update/UpdateManager.kt:52](). It runs when a project is opened.

```mermaid
flowchart TD
    Start(["UpdateManager.onRunActivity"]) --> GetCurrent["Get plugin.version"]
    GetCurrent --> GetStored["Load version from PropertiesComponent"]
    GetStored --> Compare{"Current == Stored?"}
    
    Compare -->|"Yes"| PostUpdateNo["onPostUpdate(false)"]
    Compare -->|"No"| FeatureCheck{"isFeatureUpdate?"}
    
    FeatureCheck -->|"Yes"| WebViewCheck{"WebPages.browseReleaseNotesPage?"}
    WebViewCheck -->|"Success"| PostUpdateYes["onPostUpdate(true)"]
    WebViewCheck -->|"Fail/Disabled"| Notify["showUpdateNotification"]
    
    FeatureCheck -->|"No (Patch)"| Notify
    
    Notify --> Save["Store current version in PropertiesComponent"]
    Save --> PostUpdateYes
```
*Update Detection Data Flow*

Sources: [src/main/kotlin/cn/yiiguxing/plugin/translate/update/UpdateManager.kt:65-96]()

The system distinguishes between:
- **First-time installations**: Detected when the stored version is `0.0.0` [src/main/kotlin/cn/yiiguxing/plugin/translate/update/UpdateManager.kt:86]().
- **Feature updates**: When `isFeatureUpdateOf` returns true [src/main/kotlin/cn/yiiguxing/plugin/translate/update/UpdateManager.kt:87]().
- **Regular updates**: Patch or pre-release changes.

## Update Notifications and Balloon Positioning

When an update is detected and cannot be shown via a full-page web view, the plugin shows a notification.

### Notification Content
The notification includes:
- **Milestone Links**: Generated for stable releases to point to GitHub milestones [src/main/kotlin/cn/yiiguxing/plugin/translate/update/UpdateManager.kt:111-119]().
- **Change Notes**: Extracted from the plugin descriptor [src/main/kotlin/cn/yiiguxing/plugin/translate/update/UpdateManager.kt:125]().
- **Actions**: `MyGettingStartedAction`, `SupportAction`, and optionally `WhatsNew.Action` [src/main/kotlin/cn/yiiguxing/plugin/translate/update/UpdateManager.kt:132-146]().

### Balloon Positioning Logic
The plugin attempts to show the notification as a `Balloon` using `notifyByBalloon(project)` [src/main/kotlin/cn/yiiguxing/plugin/translate/update/UpdateManager.kt:165]().
1. It finds the `IdeFrame` for the project [src/main/kotlin/cn/yiiguxing/plugin/translate/update/UpdateManager.kt:167]().
2. It calculates the `RelativePoint` for the balloon, typically targeting the bottom-right of the frame [src/main/kotlin/cn/yiiguxing/plugin/translate/update/UpdateManager.kt:182-192]().
3. It handles specific offsets for macOS and different IDE UI versions (Experimental vs Classic) [src/main/kotlin/cn/yiiguxing/plugin/translate/update/UpdateManager.kt:45-46]().

Sources: [src/main/kotlin/cn/yiiguxing/plugin/translate/update/UpdateManager.kt:98-204]()

## Release Notes and Web Views

The plugin can render release notes using JCEF (Java Chromium Embedded Framework).

```mermaid
flowchart TD
    subgraph "Web Content Space"
        RN_HTML["release-notes.html"]
        CSS["CefStylesheetHelper"]
    end
    
    subgraph "UI Space"
        WV["WebView"]
        WVP["WebViewProvider"]
    end
    
    subgraph "Code Entity Space"
        WVP_Open["WebViewProvider.open"]
        RN_Path["/web/release-notes.html"]
        CefStyle["CefStylesheetHelper.buildBaseStyle()"]
    end
    
    RN_HTML --- RN_Path
    CSS --- CefStyle
    WV --- WVP_Open
```
*Web Rendering Code Entities*

Sources: [src/main/kotlin/cn/yiiguxing/plugin/translate/view/WebPages.kt:104-130](), [src/main/kotlin/cn/yiiguxing/plugin/translate/view/WebView.kt:41](), [src/main/resources/web/release-notes.html:1](), [src/main/kotlin/cn/yiiguxing/plugin/translate/view/utils/CefStylesheetHelper.kt:16]()

- **Resource Handling**: Local resources like `release-notes.html` are served via `CefStreamResourceHandler` [src/main/kotlin/cn/yiiguxing/plugin/translate/view/WebPages.kt:120-122]().
- **Theming**: `CefStylesheetHelper` generates CSS variables (e.g., `--base-color`, `--base-background-color`) that match the current IDE theme (Darcula vs Light) [src/main/kotlin/cn/yiiguxing/plugin/translate/view/utils/CefStylesheetHelper.kt:28-40]().

## Update Listener and Message Bus

The plugin defines an `UpdateListener` topic for the IntelliJ `MessageBus` to notify other components of update events.

| Component | Role |
| :--- | :--- |
| `UpdateListener` | Topic interface defining `onPostUpdate(boolean)` [src/main/kotlin/cn/yiiguxing/plugin/translate/update/UpdateManager.kt:207](). |
| `UpdateManager` | Fires the event after update checks are complete [src/main/kotlin/cn/yiiguxing/plugin/translate/update/UpdateManager.kt:216-218](). |
| `MessageBus` | Orchestrates the delivery of the `onPostUpdate` event to all subscribers. |

Sources: [src/main/kotlin/cn/yiiguxing/plugin/translate/update/UpdateManager.kt:207-221]()

---

# Page: Developer Guide

# Developer Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/FUNDING.yml](.github/FUNDING.yml)
- [.github/ISSUE_TEMPLATE/bug_report.yml](.github/ISSUE_TEMPLATE/bug_report.yml)
- [.github/ISSUE_TEMPLATE/bug_report_zh.yml](.github/ISSUE_TEMPLATE/bug_report_zh.yml)
- [.github/ISSUE_TEMPLATE/config.yml](.github/ISSUE_TEMPLATE/config.yml)
- [.github/ISSUE_TEMPLATE/feature_request.yml](.github/ISSUE_TEMPLATE/feature_request.yml)
- [.github/ISSUE_TEMPLATE/feature_request_zh.yml](.github/ISSUE_TEMPLATE/feature_request_zh.yml)
- [.github/labels.json](.github/labels.json)
- [.github/workflows/build.yml](.github/workflows/build.yml)
- [.github/workflows/issues.yml](.github/workflows/issues.yml)
- [.github/workflows/release.yml](.github/workflows/release.yml)
- [.github/workflows/snapshot.yml](.github/workflows/snapshot.yml)
- [.run/Run Plugin.run.xml](.run/Run Plugin.run.xml)
- [build.gradle.kts](build.gradle.kts)
- [gradle/libs.versions.toml](gradle/libs.versions.toml)
- [src/main/kotlin/cn/yiiguxing/plugin/translate/util/Logs.kt](src/main/kotlin/cn/yiiguxing/plugin/translate/util/Logs.kt)

</details>



This guide provides technical guidance for developers who want to contribute to the Translation Plugin. It covers the build system, continuous integration, issue management, and general contributing guidelines.

## 1. Build System

The project uses Gradle with the Kotlin DSL for its build system. It leverages the [Gradle IntelliJ Plugin](https://github.com/JetBrains/gradle-intellij-plugin) to manage the development environment and plugin distribution.

### 1.1 Versioning Logic
The plugin follows Semantic Versioning (SemVer) with a custom logic for pre-releases and snapshots. Versions are composed of a major version, an optional pre-release part (e.g., `-alpha.1` or `-SNAPSHOT.230401`), and optional build metadata.

| Component | Source Property | File Citation |
| :--- | :--- | :--- |
| **Major Version** | `pluginMajorVersion` | [build.gradle.kts:35-35]() |
| **Pre-release** | `pluginPreReleaseVersion` | [build.gradle.kts:28-32]() |
| **Build Metadata** | `pluginBuildMetadata` | [build.gradle.kts:33-34]() |
| **Snapshot Logic** | `autoSnapshotVersion` | [build.gradle.kts:22-27]() |

### 1.2 Dependency Management
External dependencies are centralized in a version catalog. Key libraries include:
*   **HTML Parsing**: `jsoup` [gradle/libs.versions.toml:19-19]()
*   **Database**: `dbutils` [gradle/libs.versions.toml:20-20]()
*   **Communication**: `websocket` [gradle/libs.versions.toml:23-23]()
*   **Audio**: `mp3spi` [gradle/libs.versions.toml:21-21]()

For more details on tasks like `patchPluginXml`, `signPlugin`, and release channels, see the **[Build System](#8.1)** child page.

Sources: [build.gradle.kts:8-55](), [gradle/libs.versions.toml:1-30]()

## 2. Continuous Integration (CI/CD)

The project utilizes GitHub Actions to automate testing, verification, and deployment.

### 2.1 Build and Verification Pipeline
The `Build` workflow ([.github/workflows/build.yml]()) runs on every push to `master`/`next` and on all pull requests.

```mermaid
graph TD
    Trigger["Push / Pull Request"] --> Fetch["Fetch Sources"]
    Fetch --> Setup["Setup Java 17 & Gradle"]
    Setup --> BuildTask["./gradlew buildPlugin"]
    BuildTask --> TestTask["./gradlew check (Tests & Kover)"]
    TestTask --> VerifyTask["./gradlew runPluginVerifier"]
    VerifyTask --> Artifact["Upload Plugin Artifact"]
```

### 2.2 Release and Snapshot Channels
*   **Releases**: Triggered by publishing a GitHub Release. The workflow signs the plugin, patches the `CHANGELOG.md`, and publishes to the JetBrains Marketplace [ .github/workflows/release.yml:81-87]().
*   **Snapshots**: Pushes to `**/snapshot/*` branches trigger the `Snapshot` workflow, which publishes to the custom `snapshot` channel [ .github/workflows/snapshot.yml:46-51]().

For detailed workflow steps and secret management, see the **[Build System](#8.1)** child page.

Sources: [.github/workflows/build.yml:13-54](), [.github/workflows/release.yml:5-13](), [.github/workflows/snapshot.yml:4-13]()

## 3. Issue Management

Issue tracking is standardized through GitHub Issue Templates and automated triage.

### 3.1 Issue Templates
The project provides structured YAML templates for:
*   **Bug Reports**: (English/Chinese) Requires version, engine, and environment details [ .github/ISSUE_TEMPLATE/bug_report.yml:1-66]().
*   **Feature Requests**: (English/Chinese) Focuses on proposed solutions and additional context [ .github/ISSUE_TEMPLATE/feature_request_zh.yml:1-33]().

### 3.2 Automated Triage
The `Issues` workflow ([.github/workflows/issues.yml]()) automatically labels and closes issues based on patterns defined in `labels.json`.

```mermaid
graph LR
    subgraph "Code Entities"
        L_JSON[".github/labels.json"]
        I_WF[".github/workflows/issues.yml"]
    end

    subgraph "Natural Language Space"
        B_CRASH["Bug/Crash Label"]
        D_PLUG["Dynamic Plugin Issue"]
        W_FIX["Wontfix Logic"]
    end

    L_JSON -- "defines pattern for" --> B_CRASH
    L_JSON -- "defines pattern for" --> D_PLUG
    I_WF -- "triggers action for" --> W_FIX
    
    style L_JSON stroke-dasharray: 5 5
```

For label taxonomy and triage rules, see the **[Issue Management](#8.2)** child page.

Sources: [.github/workflows/issues.yml:1-68](), [.github/labels.json:1-124]()

## 4. Contributing Guidelines

### 4.1 Local Development
Developers can use the pre-configured **Run Plugin** configuration [.run/Run Plugin.run.xml]() which sets internal IDE flags and enables debug logging for `cn.yiiguxing.plugin.translate` [build.gradle.kts:107-109]().

### 4.2 Logging Utility
The plugin uses a custom `Logs.kt` utility to wrap the standard `com.intellij.openapi.diagnostic.Logger`.

| Function | IntelliJ Level | File Citation |
| :--- | :--- | :--- |
| `Logger.v(msg)` | `trace` | [src/main/kotlin/cn/yiiguxing/plugin/translate/util/Logs.kt:7-7]() |
| `Logger.d(msg)` | `debug` | [src/main/kotlin/cn/yiiguxing/plugin/translate/util/Logs.kt:8-8]() |
| `Logger.e(msg, tr)` | `error` | [src/main/kotlin/cn/yiiguxing/plugin/translate/util/Logs.kt:14-14]() |

### 4.3 Funding and Support
The project is supported via **Open Collective** [ .github/FUNDING.yml:1-1](). Financial contributors are recognized in the `SupportDialog` (see the **[Contributing](#8.3)** child page for implementation details).

For environment setup and contribution workflows, see the **[Contributing](#8.3)** child page.

Sources: [.run/Run Plugin.run.xml:1-25](), [src/main/kotlin/cn/yiiguxing/plugin/translate/util/Logs.kt:1-15](), [.github/FUNDING.yml:1-3]()

---

# Page: Build System

# Build System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/build.yml](.github/workflows/build.yml)
- [.github/workflows/issues.yml](.github/workflows/issues.yml)
- [.github/workflows/release.yml](.github/workflows/release.yml)
- [.github/workflows/snapshot.yml](.github/workflows/snapshot.yml)
- [.gitignore](.gitignore)
- [.run/Run Plugin.run.xml](.run/Run Plugin.run.xml)
- [build.gradle.kts](build.gradle.kts)
- [gradle/libs.versions.toml](gradle/libs.versions.toml)
- [gradle/wrapper/gradle-wrapper.jar](gradle/wrapper/gradle-wrapper.jar)
- [gradle/wrapper/gradle-wrapper.properties](gradle/wrapper/gradle-wrapper.properties)
- [gradlew](gradlew)
- [gradlew.bat](gradlew.bat)
- [src/main/kotlin/cn/yiiguxing/plugin/translate/activity/IdeaVersionUpgradeNoticeActivity.kt](src/main/kotlin/cn/yiiguxing/plugin/translate/activity/IdeaVersionUpgradeNoticeActivity.kt)
- [src/main/kotlin/cn/yiiguxing/plugin/translate/util/IdeVersion.kt](src/main/kotlin/cn/yiiguxing/plugin/translate/util/IdeVersion.kt)
- [src/main/kotlin/cn/yiiguxing/plugin/translate/util/Logs.kt](src/main/kotlin/cn/yiiguxing/plugin/translate/util/Logs.kt)
- [src/main/kotlin/cn/yiiguxing/plugin/translate/util/Notifications.kt](src/main/kotlin/cn/yiiguxing/plugin/translate/util/Notifications.kt)
- [src/main/kotlin/cn/yiiguxing/plugin/translate/wordbook/WordBookImportExport.kt](src/main/kotlin/cn/yiiguxing/plugin/translate/wordbook/WordBookImportExport.kt)

</details>



This page documents the build configuration and continuous integration/deployment (CI/CD) pipeline for the Translation Plugin. It covers the Gradle build system, version management, GitHub Actions workflows, and the plugin publication process.

## Gradle Build Configuration

The Translation Plugin uses Gradle with Kotlin DSL as its build system. This provides a robust and flexible way to configure the build process, manage dependencies, and automate various development tasks.

### Project Structure

The build system relies on the core `build.gradle.kts` file, which orchestrates the plugin's lifecycle by consuming properties from `gradle.properties` and dependency versions from the Version Catalog.

```mermaid
flowchart TD
    subgraph "Build_Configuration_Files"
        BGRADLE["build.gradle.kts"]
        LVERS["gradle/libs.versions.toml"]
        GPROPS["gradle.properties"]
    end
    
    subgraph "CI_CD_Workflows"
        BUILDYML[".github/workflows/build.yml"]
        RELEASEYML[".github/workflows/release.yml"] 
        SNAPSHOTYML[".github/workflows/snapshot.yml"]
    end
    
    subgraph "Development_Tools"
        RUNXML[".run/Run Plugin.run.xml"]
        WRAPPER["gradle-wrapper.properties"]
    end
    
    BGRADLE --> TASKS["Gradle Tasks"]
    LVERS --> BGRADLE
    GPROPS --> BGRADLE
    WRAPPER --> GRADLEW["gradlew"]
    
    TASKS --> BUILD["buildPlugin"]
    TASKS --> TEST["test"]
    TASKS --> VERIFY["runPluginVerifier"]
    TASKS --> PUBLISH["publishPlugin"]
    TASKS --> RUN["runIde"]
```

Sources: [build.gradle.kts:8-14](), [gradle/libs.versions.toml:1-30](), [.run/Run Plugin.run.xml:1-25](), [gradle/wrapper/gradle-wrapper.properties:1-8]()

### Dependency Management

The build system uses a Centralized Version Catalog (`libs.versions.toml`) to manage external libraries and Gradle plugins. This ensures version consistency across the project.

| Type | Library/Plugin | Version | Purpose |
| :--- | :--- | :--- | :--- |
| Library | `jsoup` | 1.22.1 | HTML parsing for documentation [gradle/libs.versions.toml:3]() |
| Library | `dbutils` | 1.8.1 | SQLite persistence for WordBook [gradle/libs.versions.toml:4]() |
| Library | `websocket` | 1.6.0 | Edge TTS streaming [gradle/libs.versions.toml:7]() |
| Library | `mp3spi` | 1.9.5.4 | Audio playback support [gradle/libs.versions.toml:5]() |
| Plugin | `kotlin` | 2.1.21 | JVM language support [gradle/libs.versions.toml:13]() |
| Plugin | `gradleIntelliJPlugin` | 1.17.4 | JetBrains SDK integration [gradle/libs.versions.toml:16]() |

Sources: [gradle/libs.versions.toml:1-30](), [build.gradle.kts:65-71]()

### Versioning Logic

The plugin implements a sophisticated versioning system based on Semantic Versioning (SemVer). The version is dynamically calculated using several components:

1.  **pluginMajorVersion**: The base version (e.g., `2.1.0`).
2.  **pluginPreReleaseVersion**: An optional label (e.g., `alpha.1`).
3.  **autoSnapshotVersion**: If enabled, appends a date-based snapshot string (e.g., `SNAPSHOT.240520`).
4.  **pluginBuildMetadata**: Optional metadata appended with a `+` sign.

```mermaid
graph TD
    subgraph "Inputs"
        MAJOR["pluginMajorVersion"]
        PRE["pluginPreReleaseVersion"]
        META["pluginBuildMetadata"]
        AUTO["AUTO_SNAPSHOT_VERSION (Env)"]
    end

    subgraph "Logic [build.gradle.kts]"
        DATE["dateValue('yyMMdd')"]
        SNAP_PART{"it ? SNAPSHOT.date : ''"}
        ZIP["zip(autoSnapshotVersionEnv)"]
    end

    MAJOR --> VERSION["pluginVersion"]
    PRE --> VERSION
    AUTO --> ZIP
    DATE --> SNAP_PART
    ZIP --> SNAP_PART
    SNAP_PART --> PRE
    
    VERSION --> FULL["fullPluginVersion"]
    META --> FULL
    
    FULL --> REGEX{"Regex Match?"}
    REGEX -- No --> ERR["GradleException"]
    REGEX -- Yes --> SET["project.version"]
```

Sources: [build.gradle.kts:17-42](), [build.gradle.kts:48-54]()

## CI/CD Pipeline

The project utilizes GitHub Actions to automate testing, verification, and deployment across three primary workflows.

### Build & Verification Workflow
Triggered on pushes to `master`/`next` or any Pull Request. It validates the environment and prepares artifacts.
- **Validation**: Checks Gradle wrapper checksums [build.yml:61-62]().
- **Testing**: Executes `./gradlew check` and generates Kover coverage reports [build.yml:147-148]().
- **Verification**: Runs the IntelliJ Plugin Verifier against a range of IDE versions to ensure compatibility [build.yml:211-213]().
- **Artifacts**: Uploads the built plugin ZIP for manual inspection [build.yml:117-121]().

Sources: [.github/workflows/build.yml:13-18](), [.github/workflows/build.yml:173-222]()

### Release Workflow
Triggered when a GitHub Release is marked as "released".
- **Signing**: Signs the plugin using `CERTIFICATE_CHAIN` and `PRIVATE_KEY` [release.yml:82-87]().
- **Publication**: Publishes the signed artifact to the JetBrains Marketplace [release.yml:87]().
- **Changelog**: Patches the `CHANGELOG.md` and creates a Pull Request to sync the repository [release.yml:73-79](), [release.yml:96-123]().

Sources: [.github/workflows/release.yml:5-9](), [.github/workflows/release.yml:81-87]()

### Snapshot Workflow
Triggered on pushes to `**/snapshot/*` branches.
- **Channel**: Automatically publishes to the `snapshot` release channel on JetBrains Marketplace [snapshot.yml:46-50]().
- **Versioning**: Forces `AUTO_SNAPSHOT_VERSION: true` to ensure unique build IDs [snapshot.yml:13]().

Sources: [.github/workflows/snapshot.yml:6-13](), [.github/workflows/snapshot.yml:46-50]()

## Logging and Debugging

The build system configures the development environment for maximum observability.

### Logs Utility
The plugin uses a `Logs` utility (and internal `LOG` instances) to handle diagnostic output.
- **Internal Mode**: The `runIde` task sets `idea.is.internal` to `true` [build.gradle.kts:107]().
- **Categories**: Trace and Debug logging are enabled for the `cn.yiiguxing.plugin.translate` package [build.gradle.kts:108-109]().

### Run Configuration
The project includes a shared run configuration in `.run/Run Plugin.run.xml` that targets the `runIde` task, allowing developers to launch a sandboxed IDE with the plugin pre-installed.

Sources: [build.gradle.kts:106-119](), [.run/Run Plugin.run.xml:1-25](), [src/main/kotlin/cn/yiiguxing/plugin/translate/wordbook/WordBookImportExport.kt:67]()

## Plugin Verification Details

The verification process ensures the plugin respects IDE version boundaries defined in `build.gradle.kts`.

| Property | Description | Source |
| :--- | :--- | :--- |
| `sinceBuild` | Minimum IDE build supported | [build.gradle.kts:126]() |
| `untilBuild` | Maximum IDE build supported | [build.gradle.kts:127]() |
| `runPluginVerifier` | Task that downloads IDEs and checks API compatibility | [build.gradle.kts:213]() |

Sources: [build.gradle.kts:124-128](), [.github/workflows/build.yml:211-213]()

---

# Page: Issue Management

# Issue Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/ISSUE_TEMPLATE/bug_report.yml](.github/ISSUE_TEMPLATE/bug_report.yml)
- [.github/ISSUE_TEMPLATE/bug_report_zh.yml](.github/ISSUE_TEMPLATE/bug_report_zh.yml)
- [.github/ISSUE_TEMPLATE/config.yml](.github/ISSUE_TEMPLATE/config.yml)
- [.github/ISSUE_TEMPLATE/feature_request.yml](.github/ISSUE_TEMPLATE/feature_request.yml)
- [.github/ISSUE_TEMPLATE/feature_request_zh.yml](.github/ISSUE_TEMPLATE/feature_request_zh.yml)
- [.github/labels.json](.github/labels.json)
- [.github/workflows/build.yml](.github/workflows/build.yml)
- [.github/workflows/issues.yml](.github/workflows/issues.yml)
- [.github/workflows/release.yml](.github/workflows/release.yml)
- [.github/workflows/snapshot.yml](.github/workflows/snapshot.yml)
- [.run/Run Plugin.run.xml](.run/Run Plugin.run.xml)
- [build.gradle.kts](build.gradle.kts)
- [gradle/libs.versions.toml](gradle/libs.versions.toml)
- [src/main/kotlin/cn/yiiguxing/plugin/translate/util/Logs.kt](src/main/kotlin/cn/yiiguxing/plugin/translate/util/Logs.kt)

</details>



This document describes how bug reports, feature requests, and other issues are managed in the Translation Plugin project. It covers the processes, tools, and workflows used to track and resolve issues efficiently from initial reporting through resolution.

For information about contributing code to address issues, see [8.3 Contributing]().

## Overview of Issue Management System

The Translation Plugin uses GitHub Issues for tracking bugs, feature requests, and other project-related tasks. The system includes standardized issue templates, automated labeling, and workflows that help streamline the issue management process.

### Natural Language to Code Entity Mapping: Issue Triage
The following diagram illustrates how natural language input from GitHub Issues is mapped to automated triage logic and label entities defined in the codebase.

```mermaid
flowchart TD
    subgraph "Natural Language Space (GitHub)"
        UserIssue["User Issue Submission"]
        Title["Issue Title Text"]
        Desc["Issue Description/Body"]
    end

    subgraph "Code Entity Space (.github/)"
        Workflow[".github/workflows/issues.yml"]
        LabelsConfig[".github/labels.json"]
        
        subgraph "Logic Entities"
            TitleMatches["type: titleMatches"]
            DescMatches["type: descriptionMatches"]
            RequiresCount["requires: N"]
        end
        
        subgraph "Action Entities"
            LabelAction["Videndum/super-labeler-action"]
            CloseAction["YiiGuxing/close-issue"]
        end
    end

    UserIssue --> Title
    UserIssue --> Desc
    Title --> TitleMatches
    Desc --> DescMatches
    
    TitleMatches --> LabelsConfig
    DescMatches --> LabelsConfig
    RequiresCount --> LabelsConfig
    
    LabelsConfig --> LabelAction
    Workflow --> LabelAction
    LabelAction --> CloseAction
```
Sources: [.github/workflows/issues.yml:1-68](), [.github/labels.json:1-124]()

## Issue Templates

The project provides standardized issue templates to ensure that users submit all necessary information when reporting bugs or requesting features. Templates are available in both English and Chinese to accommodate the international user base.

### Bug Report Templates
Bug report templates capture critical information needed to reproduce and diagnose issues. They are defined as YAML forms in the repository.

| Field | Purpose | ID in Code |
|-------|---------|------------|
| Issue Description | Detailed explanation of the problem | `description` |
| Plugin Version | Version of the Translation Plugin | `version` |
| Translation Engine(s) | Which translation engines are involved | `engines` |
| IDE and Environment | Platform details (IDE > Help > About) | `runtime_env` |
| Stacktrace | Error trace for crashes | `stacktrace` |

Sources: [.github/ISSUE_TEMPLATE/bug_report.yml:9-66](), [.github/ISSUE_TEMPLATE/bug_report_zh.yml:9-66]()

### Feature Request Templates
Feature request templates help organize new ideas and enhancements.

| Field | Purpose | ID in Code |
|-------|---------|------------|
| Feature Description | What the new feature should do | `description` |
| Proposed Solution | Suggested implementation approach | `solution` |
| Additional Information | Any other relevant context | `additional` |

Sources: [.github/ISSUE_TEMPLATE/feature_request.yml:9-32](), [.github/ISSUE_TEMPLATE/feature_request_zh.yml:9-32]()

## Automated Issue Processing

The project employs GitHub Actions workflows to automate several aspects of issue management, improving efficiency and consistency.

### Workflow: Issues GitHub Action
The `issues.yml` workflow manages the lifecycle of an issue from the moment it is opened or labeled.

- **Labeling Job**: Triggered when an issue is `opened`. It uses the `super-labeler-action` to apply labels based on the `labels.json` configuration [ .github/workflows/issues.yml:13-26 ]().
- **Closing Job**: Triggered when an issue is `labeled`. It executes conditional logic to close issues based on specific label names [ .github/workflows/issues.yml:27-68 ]().

### Automation Logic: labels.json
The `labels.json` file defines the taxonomy and the regular expression patterns used for automated triage.

```mermaid
flowchart TD
    subgraph "Pattern Matching Logic"
        direction TB
        Pattern_Auto["Pattern: ^\\[Auto Generated].+"]
        Pattern_Crash["Pattern: ## Stack Trace"]
        Pattern_Conflict["Pattern: Conflicting component name"]
    end

    subgraph "Label Mapping"
        Pattern_Auto --> AutoLabel["auto generated report 🤖"]
        Pattern_Crash --> CrashLabel["bug/crash 💥"]
        Pattern_Conflict --> ExternalLabel["not plugin's bug"]
    end

    subgraph "Action: YiiGuxing/close-issue"
        CrashLabel --> KeepOpen["Keep Open for Triage"]
        ExternalLabel --> AutoClose["Close with 'not_planned' reason"]
    end
```
Sources: [.github/labels.json:29-123](), [.github/workflows/issues.yml:43-51]()

### Automatic Issue Closing Policies
Certain labels trigger automatic issue closing with appropriate comments defined in the workflow:

| Label | Close Reason | Automated Comment |
|-------|-------------|---------|
| `fixed 🛠` | Resolved | (None) |
| `not plugin's bug` | `not_planned` | "This issue... is not an issue for this project." |
| `dynamic plugin 🔌` | `not_planned` | "This problem is caused by the dynamic loading... restart the IDE." |
| `wontfix` | `not_planned` | "This issue... closed as wontfix because nothing it's wrong here." |

Sources: [.github/workflows/issues.yml:33-68]()

## Label Categories and Purposes

The Translation Plugin uses a set of predefined labels to categorize and manage issues:

### Bug-Related Labels
- `bug 🐛`: General bug reports [ .github/ISSUE_TEMPLATE/bug_report.yml:3 ]().
- `bug/crash 💥`: Issues involving application crashes, often identified by the presence of a "## Stack Trace" [ .github/labels.json:43-59 ]().
- `auto generated report 🤖`: Automatically generated crash reports identified by specific title patterns [ .github/labels.json:30-42 ]().
- `not plugin's bug`: Issues determined to be caused by external factors like IDE conflicts or JRE issues [ .github/labels.json:60-100 ]().
- `dynamic plugin 🔌`: Issues caused by the IntelliJ dynamic loading mechanism [ .github/labels.json:101-113 ]().

### Feature and Process Labels
- `feature request ✨`: Requests for new functionality [ .github/ISSUE_TEMPLATE/feature_request.yml:3 ]().
- `wontfix`: Issues that will not be addressed [ .github/labels.json:23-27 ]().
- `fixed 🛠`: Issues resolved by a code change [ .github/workflows/issues.yml:34 ]().

## Integration with Development and Build System

Issue management is the first step in the broader development pipeline. 

1. **Version Tracking**: Issues require a plugin version, which is calculated during the build process using the `pluginMajorVersion` and `preReleaseVersion` properties in `build.gradle.kts` [ build.gradle.kts:28-36 ]().
2. **Logging**: When users provide stack traces, they often contain logs generated by the `Logs.kt` utility, which wraps the IntelliJ `Logger` [ src/main/kotlin/cn/yiiguxing/plugin/translate/util/Logs.kt:7-15 ]().
3. **Changelog Integration**: Resolved issues labeled as `fixed 🛠` are typically documented in the `CHANGELOG.md` via the `patchChangelog` task during the release workflow [ .github/workflows/release.yml:72-79 ]().
4. **Milestone Management**: The release workflow automatically closes the GitHub Milestone associated with the version tag once the release is published [ .github/workflows/release.yml:125-133 ]().

Sources: [build.gradle.kts:124-143](), [.github/workflows/release.yml:1-143](), [src/main/kotlin/cn/yiiguxing/plugin/translate/util/Logs.kt]()

---

# Page: Contributing

# Contributing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/FUNDING.yml](.github/FUNDING.yml)
- [.github/workflows/build.yml](.github/workflows/build.yml)
- [.github/workflows/issues.yml](.github/workflows/issues.yml)
- [.github/workflows/release.yml](.github/workflows/release.yml)
- [.github/workflows/snapshot.yml](.github/workflows/snapshot.yml)
- [.run/Run Plugin.run.xml](.run/Run Plugin.run.xml)
- [CHANGELOG.md](CHANGELOG.md)
- [DESCRIPTION.md](DESCRIPTION.md)
- [FINANCIAL_CONTRIBUTORS.md](FINANCIAL_CONTRIBUTORS.md)
- [README.md](README.md)
- [build.gradle.kts](build.gradle.kts)
- [gradle.properties](gradle.properties)
- [gradle/libs.versions.toml](gradle/libs.versions.toml)
- [resources/ali_translate_logo.psd](resources/ali_translate_logo.psd)
- [resources/donating_alipay.ai](resources/donating_alipay.ai)
- [resources/donating_wechat_pay.ai](resources/donating_wechat_pay.ai)
- [resources/icon-ali.ai](resources/icon-ali.ai)
- [resources/icon_star.ai](resources/icon_star.ai)
- [resources/icon_youdao.ai](resources/icon_youdao.ai)
- [resources/installation_button.ai](resources/installation_button.ai)
- [resources/screenshots.psd](resources/screenshots.psd)
- [resources/screenshots.stg](resources/screenshots.stg)
- [src/main/kotlin/cn/yiiguxing/plugin/translate/ui/SupportDialog.kt](src/main/kotlin/cn/yiiguxing/plugin/translate/ui/SupportDialog.kt)
- [src/main/kotlin/cn/yiiguxing/plugin/translate/util/Logs.kt](src/main/kotlin/cn/yiiguxing/plugin/translate/util/Logs.kt)
- [src/main/resources/META-INF/plugin.xml](src/main/resources/META-INF/plugin.xml)

</details>



This document guides developers on how to contribute to the Translation Plugin. It covers financial support through Open Collective, the implementation of the support UI, contributor recognition, and technical setup for local development.

## Financial Contributions

The project sustains its development through community funding and recognizes contributors based on their level of support.

### Open Collective Integration
The plugin uses [Open Collective](https://opencollective.com/translation-plugin) to manage transparent funding. Financial contributors are categorized into distinct tiers:

| Tier | Description | Recognition |
| :--- | :--- | :--- |
| **Donors** | Individual contributors (often via WeChat/Alipay). | Listed in `FINANCIAL_CONTRIBUTORS.md` with donation amounts [FINANCIAL_CONTRIBUTORS.md:30-157](). |
| **Backers** | Regular financial supporters via Open Collective. | Displayed via an SVG badge in the project README [README.md:9]() and `FINANCIAL_CONTRIBUTORS.md` [FINANCIAL_CONTRIBUTORS.md:5-9](). |
| **Sponsors** | Organizations or individuals providing significant support. | Recognized with logos and website links in the contributors' gallery [FINANCIAL_CONTRIBUTORS.md:11-24](). |

### SupportDialog Implementation
The `SupportDialog` class [src/main/kotlin/cn/yiiguxing/plugin/translate/ui/SupportDialog.kt:36-36]() provides the in-IDE interface for users to contribute. It is implemented as a `DialogWrapper` with a `COMPACT` style [src/main/kotlin/cn/yiiguxing/plugin/translate/ui/SupportDialog.kt:114-114]().

**Key UI Components:**
- **ActionLinks**: Direct links to GitHub stars, reviews, and the issue tracker [src/main/kotlin/cn/yiiguxing/plugin/translate/ui/SupportDialog.kt:38-42]().
- **Open Collective Button**: A specialized link using a custom SVG icon (`/image/donate_to_collective.svg`) [src/main/kotlin/cn/yiiguxing/plugin/translate/ui/SupportDialog.kt:43-47]().
- **Direct Donation Labels**: `weChatPayLabel` and `aliPayLabel` display QR code icons for direct transfers [src/main/kotlin/cn/yiiguxing/plugin/translate/ui/SupportDialog.kt:94-110]().
- **Donate Popover**: Triggered by `showDonatePop`, it provides instructions on how to be listed in the donor list by emailing the maintainer with payment details [src/main/kotlin/cn/yiiguxing/plugin/translate/ui/SupportDialog.kt:118-158]().

Sources: [src/main/kotlin/cn/yiiguxing/plugin/translate/ui/SupportDialog.kt:36-170](), [FINANCIAL_CONTRIBUTORS.md:1-157](), [README.md:46-49]()

## Development Environment Setup

### Prerequisites
- **JDK**: Version 17 is required for the build toolchain [build.gradle.kts:75-75]().
- **Gradle**: Version 8.9 is specified in the project properties [gradle.properties:30-30]().
- **IntelliJ Platform**: The project targets version 2024.1 (`IC`) [gradle.properties:22-23]().

### Local Setup and Execution
The project uses the `org.jetbrains.intellij` Gradle plugin [build.gradle.kts:13-13]() to manage the development lifecycle.

1. **Clone and Sync**: Import the project into IntelliJ IDEA. The IDE will sync using the provided `build.gradle.kts` and `libs.versions.toml` [gradle/libs.versions.toml:1-30]().
2. **Run Configuration**: Use the **"Run Plugin"** configuration defined in `.run/Run Plugin.run.xml`. This executes the `runIde` task.
3. **Internal Mode**: The `runIde` task is configured to enable `idea.is.internal` and specific log categories for debugging [build.gradle.kts:106-110]().

### Contribution Data Flow
The following diagram illustrates how a developer's contribution moves from the local environment to the production release.

**Contribution to Release Pipeline**
```mermaid
graph TD
    subgraph "Natural Language Space"
        UserIdea["Feature Idea / Bug Report"]
        FinancialSupport["Open Collective / Donation"]
    end

    subgraph "Code Entity Space"
        LocalDev["Run Plugin Configuration\n.run/Run Plugin.run.xml"]
        GradleBuild["build.gradle.kts\ncheck / buildPlugin"]
        CI_Workflow[".github/workflows/build.yml"]
        Release_Workflow[".github/workflows/release.yml"]
        PluginXML["plugin.xml\nExtension Registration"]
    end

    UserIdea --> LocalDev
    LocalDev --> PluginXML
    PluginXML --> GradleBuild
    GradleBuild --> CI_Workflow
    CI_Workflow --> Release_Workflow
    FinancialSupport --> SupportDialog["SupportDialog.kt"]
```
Sources: [build.gradle.kts:105-118](), [.github/workflows/build.yml:13-103](), [.github/workflows/release.yml:5-87](), [src/main/resources/META-INF/plugin.xml:1-100]()

## Project Structure for Contributors

Contributors should familiarize themselves with the core extension points and configuration files:

| File / Directory | Purpose |
| :--- | :--- |
| `src/main/resources/META-INF/plugin.xml` | The central manifest where all `applicationService`, `projectService`, and `actions` are registered [src/main/resources/META-INF/plugin.xml:30-115](). |
| `gradle.properties` | Contains versioning logic (`pluginMajorVersion`) and compatibility ranges (`pluginSinceBuild`) [gradle.properties:8-19](). |
| `build.gradle.kts` | Defines the build pipeline, including `patchPluginXml` for changelog generation and `signPlugin` for security [build.gradle.kts:124-149](). |
| `.github/workflows/` | Contains CI/CD logic for snapshots, builds, and releases [build.yml:1-13](), [release.yml:1-5](), [snapshot.yml:1-4](). |

### Build and Verification
Before submitting a Pull Request, contributors must ensure the following tasks pass:
- `./gradlew check`: Runs tests and code coverage [build.gradle.kts:99-100]().
- `./gradlew runPluginVerifier`: Verifies plugin compatibility against target IDE versions [build.yml:211-213]().

**Entity Relationship Diagram**
```mermaid
classDiagram
    class ProjectProperties {
        +pluginMajorVersion
        +platformVersion
        +pluginSinceBuild
    }
    class BuildTasks {
        +runIde()
        +buildPlugin()
        +verifyPlugin()
        +publishPlugin()
    }
    class Workflows {
        +build.yml
        +release.yml
        +snapshot.yml
    }
    ProjectProperties --|> BuildTasks : Configures
    BuildTasks --|> Workflows : Triggered by
```
Sources: [gradle.properties:1-30](), [build.gradle.kts:105-167](), [.github/workflows/build.yml:1-47]()

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [DESCRIPTION.md](DESCRIPTION.md)
- [FINANCIAL_CONTRIBUTORS.md](FINANCIAL_CONTRIBUTORS.md)
- [README.md](README.md)
- [gradle.properties](gradle.properties)
- [src/main/kotlin/cn/yiiguxing/plugin/translate/HelpTopic.kt](src/main/kotlin/cn/yiiguxing/plugin/translate/HelpTopic.kt)
- [src/main/kotlin/cn/yiiguxing/plugin/translate/Settings.kt](src/main/kotlin/cn/yiiguxing/plugin/translate/Settings.kt)
- [src/main/kotlin/cn/yiiguxing/plugin/translate/action/GettingStartedAction.kt](src/main/kotlin/cn/yiiguxing/plugin/translate/action/GettingStartedAction.kt)
- [src/main/kotlin/cn/yiiguxing/plugin/translate/action/SupportAction.kt](src/main/kotlin/cn/yiiguxing/plugin/translate/action/SupportAction.kt)
- [src/main/kotlin/cn/yiiguxing/plugin/translate/action/WhatsNewAction.kt](src/main/kotlin/cn/yiiguxing/plugin/translate/action/WhatsNewAction.kt)
- [src/main/kotlin/cn/yiiguxing/plugin/translate/activity/BaseStartupActivity.kt](src/main/kotlin/cn/yiiguxing/plugin/translate/activity/BaseStartupActivity.kt)
- [src/main/kotlin/cn/yiiguxing/plugin/translate/diagnostic/ReportException.kt](src/main/kotlin/cn/yiiguxing/plugin/translate/diagnostic/ReportException.kt)
- [src/main/kotlin/cn/yiiguxing/plugin/translate/documentation/Documentations.kt](src/main/kotlin/cn/yiiguxing/plugin/translate/documentation/Documentations.kt)
- [src/main/kotlin/cn/yiiguxing/plugin/translate/documentation/TranslatableDocumentationTarget.kt](src/main/kotlin/cn/yiiguxing/plugin/translate/documentation/TranslatableDocumentationTarget.kt)
- [src/main/kotlin/cn/yiiguxing/plugin/translate/openapi/documentation/DocumentationTranslationService.kt](src/main/kotlin/cn/yiiguxing/plugin/translate/openapi/documentation/DocumentationTranslationService.kt)
- [src/main/kotlin/cn/yiiguxing/plugin/translate/service/TranslationUIManager.kt](src/main/kotlin/cn/yiiguxing/plugin/translate/service/TranslationUIManager.kt)
- [src/main/kotlin/cn/yiiguxing/plugin/translate/trans/AbstractTranslator.kt](src/main/kotlin/cn/yiiguxing/plugin/translate/trans/AbstractTranslator.kt)
- [src/main/kotlin/cn/yiiguxing/plugin/translate/trans/Exceptions.kt](src/main/kotlin/cn/yiiguxing/plugin/translate/trans/Exceptions.kt)
- [src/main/kotlin/cn/yiiguxing/plugin/translate/trans/TranslateClient.kt](src/main/kotlin/cn/yiiguxing/plugin/translate/trans/TranslateClient.kt)
- [src/main/kotlin/cn/yiiguxing/plugin/translate/trans/TranslateService.kt](src/main/kotlin/cn/yiiguxing/plugin/translate/trans/TranslateService.kt)
- [src/main/kotlin/cn/yiiguxing/plugin/translate/trans/TranslationAttachmentFactory.kt](src/main/kotlin/cn/yiiguxing/plugin/translate/trans/TranslationAttachmentFactory.kt)
- [src/main/kotlin/cn/yiiguxing/plugin/translate/trans/Translator.kt](src/main/kotlin/cn/yiiguxing/plugin/translate/trans/Translator.kt)
- [src/main/kotlin/cn/yiiguxing/plugin/translate/trans/ali/AliTranslator.kt](src/main/kotlin/cn/yiiguxing/plugin/translate/trans/ali/AliTranslator.kt)
- [src/main/kotlin/cn/yiiguxing/plugin/translate/trans/baidu/BaiduTranslator.kt](src/main/kotlin/cn/yiiguxing/plugin/translate/trans/baidu/BaiduTranslator.kt)
- [src/main/kotlin/cn/yiiguxing/plugin/translate/trans/deepl/DeeplTranslator.kt](src/main/kotlin/cn/yiiguxing/plugin/translate/trans/deepl/DeeplTranslator.kt)
- [src/main/kotlin/cn/yiiguxing/plugin/translate/trans/google/GoogleHttp.kt](src/main/kotlin/cn/yiiguxing/plugin/translate/trans/google/GoogleHttp.kt)
- [src/main/kotlin/cn/yiiguxing/plugin/translate/trans/google/GoogleTranslator.kt](src/main/kotlin/cn/yiiguxing/plugin/translate/trans/google/GoogleTranslator.kt)
- [src/main/kotlin/cn/yiiguxing/plugin/translate/trans/google/TK.kt](src/main/kotlin/cn/yiiguxing/plugin/translate/trans/google/TK.kt)
- [src/main/kotlin/cn/yiiguxing/plugin/translate/trans/microsoft/MicrosoftTranslator.kt](src/main/kotlin/cn/yiiguxing/plugin/translate/trans/microsoft/MicrosoftTranslator.kt)
- [src/main/kotlin/cn/yiiguxing/plugin/translate/trans/openai/OpenAiTranslator.kt](src/main/kotlin/cn/yiiguxing/plugin/translate/trans/openai/OpenAiTranslator.kt)
- [src/main/kotlin/cn/yiiguxing/plugin/translate/trans/youdao/YoudaoTranslator.kt](src/main/kotlin/cn/yiiguxing/plugin/translate/trans/youdao/YoudaoTranslator.kt)
- [src/main/kotlin/cn/yiiguxing/plugin/translate/tts/GoogleTTSPlayer.kt](src/main/kotlin/cn/yiiguxing/plugin/translate/tts/GoogleTTSPlayer.kt)
- [src/main/kotlin/cn/yiiguxing/plugin/translate/tts/TextToSpeech.kt](src/main/kotlin/cn/yiiguxing/plugin/translate/tts/TextToSpeech.kt)
- [src/main/kotlin/cn/yiiguxing/plugin/translate/ui/ActionLink.kt](src/main/kotlin/cn/yiiguxing/plugin/translate/ui/ActionLink.kt)
- [src/main/kotlin/cn/yiiguxing/plugin/translate/ui/FixLangComponent.kt](src/main/kotlin/cn/yiiguxing/plugin/translate/ui/FixLangComponent.kt)
- [src/main/kotlin/cn/yiiguxing/plugin/translate/ui/SupportDialog.kt](src/main/kotlin/cn/yiiguxing/plugin/translate/ui/SupportDialog.kt)
- [src/main/kotlin/cn/yiiguxing/plugin/translate/ui/TTSButton.kt](src/main/kotlin/cn/yiiguxing/plugin/translate/ui/TTSButton.kt)
- [src/main/kotlin/cn/yiiguxing/plugin/translate/ui/settings/SettingsPanel.kt](src/main/kotlin/cn/yiiguxing/plugin/translate/ui/settings/SettingsPanel.kt)
- [src/main/kotlin/cn/yiiguxing/plugin/translate/ui/settings/SettingsUi.kt](src/main/kotlin/cn/yiiguxing/plugin/translate/ui/settings/SettingsUi.kt)
- [src/main/kotlin/cn/yiiguxing/plugin/translate/ui/settings/TranslationEngine.kt](src/main/kotlin/cn/yiiguxing/plugin/translate/ui/settings/TranslationEngine.kt)
- [src/main/kotlin/cn/yiiguxing/plugin/translate/update/UpdateManager.kt](src/main/kotlin/cn/yiiguxing/plugin/translate/update/UpdateManager.kt)
- [src/main/kotlin/cn/yiiguxing/plugin/translate/update/Version.kt](src/main/kotlin/cn/yiiguxing/plugin/translate/update/Version.kt)
- [src/main/kotlin/cn/yiiguxing/plugin/translate/update/WhatsNew.kt](src/main/kotlin/cn/yiiguxing/plugin/translate/update/WhatsNew.kt)
- [src/main/kotlin/cn/yiiguxing/plugin/translate/util/Applications.kt](src/main/kotlin/cn/yiiguxing/plugin/translate/util/Applications.kt)
- [src/main/kotlin/cn/yiiguxing/plugin/translate/util/Hex.kt](src/main/kotlin/cn/yiiguxing/plugin/translate/util/Hex.kt)
- [src/main/kotlin/cn/yiiguxing/plugin/translate/wordbook/WordBookListener.kt](src/main/kotlin/cn/yiiguxing/plugin/translate/wordbook/WordBookListener.kt)
- [src/main/kotlin/cn/yiiguxing/plugin/translate/wordbook/WordBookService.kt](src/main/kotlin/cn/yiiguxing/plugin/translate/wordbook/WordBookService.kt)
- [src/main/kotlin/cn/yiiguxing/plugin/translate/wordbook/WordBookToolWindowFactory.kt](src/main/kotlin/cn/yiiguxing/plugin/translate/wordbook/WordBookToolWindowFactory.kt)
- [src/main/kotlin/cn/yiiguxing/plugin/translate/wordbook/WordBookView.kt](src/main/kotlin/cn/yiiguxing/plugin/translate/wordbook/WordBookView.kt)
- [src/main/resources/META-INF/plugin.xml](src/main/resources/META-INF/plugin.xml)
- [src/main/resources/messages/TranslationBundle.properties](src/main/resources/messages/TranslationBundle.properties)
- [src/main/resources/messages/TranslationBundle_ja.properties](src/main/resources/messages/TranslationBundle_ja.properties)
- [src/main/resources/messages/TranslationBundle_ko.properties](src/main/resources/messages/TranslationBundle_ko.properties)
- [src/main/resources/messages/TranslationBundle_zh_CN.properties](src/main/resources/messages/TranslationBundle_zh_CN.properties)

</details>



This glossary defines codebase-specific terms, abbreviations, and domain concepts used within the TranslationPlugin project. It serves as a technical reference for onboarding engineers to understand the implementation details and data flow of core components.

## Core Concepts

### Translation Engine
An abstraction of a third-party translation service provider.
*   **Implementation**: Defined by the `TranslationEngine` enum [src/main/kotlin/cn/yiiguxing/plugin/translate/ui/settings/TranslationEngine.kt:1-10]().
*   **Logic**: Each engine must provide a `Translator` implementation via `AbstractTranslator` [src/main/kotlin/cn/yiiguxing/plugin/translate/trans/AbstractTranslator.kt:1-20]().
*   **Configuration**: Engines are configured via `AppKeySettingsPanel` or engine-specific dialogs like `OpenAISettingsDialog` [src/main/resources/messages/TranslationBundle.properties:77-79]().

### WordBook
A persistence system for saving words and their translations into a local SQLite database.
*   **Service**: Managed by `WordBookService`, which handles the SQLite driver lifecycle and CRUD operations [src/main/kotlin/cn/yiiguxing/plugin/translate/wordbook/WordBookService.kt:42-85]().
*   **State**: The service transitions through states: `UNINITIALIZED`, `INITIALIZING`, `RUNNING`, `NO_DRIVER`, and `INITIALIZATION_ERROR` [src/main/kotlin/cn/yiiguxing/plugin/translate/wordbook/WordBookService.kt:56-65]().
*   **Storage**: Defaults to the plugin's data directory but can be customized in settings [src/main/kotlin/cn/yiiguxing/plugin/translate/Settings.kt:178-182]().

### TTS (Text-to-Speech)
The subsystem responsible for converting translated text into audible speech.
*   **Orchestrator**: `TextToSpeech` service [src/main/kotlin/cn/yiiguxing/plugin/translate/tts/TextToSpeech.kt:1-15]().
*   **Engines**: Supported engines include `GOOGLE`, `MICROSOFT_EDGE`, and `OPENAI` [src/main/kotlin/cn/yiiguxing/plugin/translate/Settings.kt:49-53]().

---

## Technical Terms & Jargon

| Term | Definition | Code Pointer |
| :--- | :--- | :--- |
| **Primary Language** | The user's native or preferred target language for translations. | `Settings.primaryLanguage` [src/main/kotlin/cn/yiiguxing/plugin/translate/Settings.kt:58]() |
| **Inclusive Selection** | Selection mode that automatically takes the largest range of words at the caret. | `SelectionMode.INCLUSIVE` [src/main/kotlin/cn/yiiguxing/plugin/translate/Settings.kt:160]() |
| **Exclusive Selection** | Selection mode that takes only the nearest single word at the caret. | `SelectionMode.EXCLUSIVE` [src/main/kotlin/cn/yiiguxing/plugin/translate/Settings.kt:81]() |
| **TK Token** | A security token required by the Google Translate API to prevent unauthorized access. | `cn.yiiguxing.plugin.translate.trans.google.TK` [src/main/kotlin/cn/yiiguxing/plugin/translate/trans/google/TK.kt:1-10]() |
| **Translation Balloon** | The transient popup UI that appears after a "Translate" action in the editor. | `cn.yiiguxing.plugin.translate.ui.TranslationBalloon` [src/main/kotlin/cn/yiiguxing/plugin/translate/update/UpdateManager.kt:165-177]() |

**Sources:** [src/main/kotlin/cn/yiiguxing/plugin/translate/Settings.kt:58-160](), [src/main/resources/messages/TranslationBundle.properties:80-81](), [src/main/kotlin/cn/yiiguxing/plugin/translate/update/UpdateManager.kt:165-177]()

---

## Data Flow & Architecture Diagrams

### Translation Request Pipeline
The following diagram bridges the "Natural Language Space" (User Input) to the "Code Entity Space" (Internal Processing).

**Diagram: User Action to Translation Execution**
```mermaid
graph TD
    User["User: Selects Text & Right-Clicks"] -- "Triggers" --> Action["EditorTranslateAction"]
    Action -- "Calls" --> Selector["SelectionMode (INCLUSIVE/EXCLUSIVE)"]
    Selector -- "Passes Text" --> Service["TranslateService"]
    Service -- "Identifies Engine" --> Engine["TranslationEngine (Enum)"]
    Engine -- "Instantiates" --> Translator["AbstractTranslator Implementation"]
    Translator -- "Web Request" --> Client["TranslateClient"]
    Client -- "Returns JSON" --> Parser["Translator.parseResponse()"]
    Parser -- "Returns Result" --> UI["TranslationBalloon / TranslationDialog"]

    subgraph Code_Entities [Code Entity Space]
        Action
        Selector
        Service
        Engine
        Translator
        Client
    end
```
**Sources:** [src/main/kotlin/cn/yiiguxing/plugin/translate/trans/TranslateService.kt:1-20](), [src/main/kotlin/cn/yiiguxing/plugin/translate/trans/AbstractTranslator.kt:1-20](), [src/main/kotlin/cn/yiiguxing/plugin/translate/ui/settings/TranslationEngine.kt:1-10](), [src/main/kotlin/cn/yiiguxing/plugin/translate/Settings.kt:160]()

---

### WordBook Lifecycle & Persistence
This diagram illustrates how the plugin manages the local word database.

**Diagram: WordBook Initialization and Storage**
```mermaid
graph LR
    Start["IDE Startup"] -- "Triggers" --> WBService["WordBookService.asyncInitialize()"]
    WBService -- "Checks" --> State["WordBookState (UNINITIALIZED)"]
    State -- "Loads Driver" --> Driver["SQLite Driver (URLClassLoader)"]
    Driver -- "Success" --> DB["createRunner(dbFile)"]
    DB -- "Path from" --> Path["Settings.wordbookStoragePath"]
    Path -- "Default" --> DataDir["TranslationStorages.DATA_DIRECTORY"]
    DB -- "Result" --> Running["WordBookState (RUNNING)"]
    
    subgraph Storage_Entities [Persistence Space]
        Path
        DataDir
        DB
    end

    subgraph Code_Logic [Service Logic]
        WBService
        State
        Driver
    end
```
**Sources:** [src/main/kotlin/cn/yiiguxing/plugin/translate/wordbook/WordBookService.kt:42-185](), [src/main/kotlin/cn/yiiguxing/plugin/translate/Settings.kt:172-182]()

---

## Abbreviation Key

| Abbreviation | Full Name | Description |
| :--- | :--- | :--- |
| **TTS** | Text-to-Speech | Audio synthesis of translated text. |
| **IDE** | Integrated Development Environment | Refers to IntelliJ IDEA, Android Studio, etc. [README.md:12]() |
| **EP** | Extension Point | IntelliJ Platform mechanism used for `documentation.elementFilter` [src/main/resources/META-INF/plugin.xml:21-28]() |
| **MB** | MessageBus | The internal event system used by `WordBookListener` and `SettingsChangeListener` [src/main/kotlin/cn/yiiguxing/plugin/translate/wordbook/WordBookService.kt:54-99]() |
| **SemVer** | Semantic Versioning | The versioning scheme used for the plugin (e.g., 3.8.3) [gradle.properties:8-11]() |

**Sources:** [README.md:12](), [src/main/resources/META-INF/plugin.xml:21-28](), [src/main/kotlin/cn/yiiguxing/plugin/translate/wordbook/WordBookService.kt:54-99](), [gradle.properties:8-11]()
<!-- source: DeepWiki mcp.deepwiki.com · repo YiiGuxing/TranslationPlugin · page 1 Overview · fetched 2026-11-19 -->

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


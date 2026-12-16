<!-- source: DeepWiki mcp.deepwiki.com · repo YiiGuxing/TranslationPlugin · page 6 Settings System · fetched 2026-11-19 -->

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


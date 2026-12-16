<!-- source: DeepWiki mcp.deepwiki.com · repo pot-app/pot-desktop · page 7 Internationalization · fetched 2026-11-19 -->

# Internationalization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/i18n/index.jsx](src/i18n/index.jsx)
- [src/i18n/locales/ar_AE.json](src/i18n/locales/ar_AE.json)
- [src/i18n/locales/de_DE.json](src/i18n/locales/de_DE.json)
- [src/i18n/locales/en_US.json](src/i18n/locales/en_US.json)
- [src/i18n/locales/es_ES.json](src/i18n/locales/es_ES.json)
- [src/i18n/locales/fa_IR.json](src/i18n/locales/fa_IR.json)
- [src/i18n/locales/fr_FR.json](src/i18n/locales/fr_FR.json)
- [src/i18n/locales/he_IL.json](src/i18n/locales/he_IL.json)
- [src/i18n/locales/it_IT.json](src/i18n/locales/it_IT.json)
- [src/i18n/locales/ja_JP.json](src/i18n/locales/ja_JP.json)
- [src/i18n/locales/ko_KR.json](src/i18n/locales/ko_KR.json)
- [src/i18n/locales/nb_NO.json](src/i18n/locales/nb_NO.json)
- [src/i18n/locales/nn_NO.json](src/i18n/locales/nn_NO.json)
- [src/i18n/locales/pt_BR.json](src/i18n/locales/pt_BR.json)
- [src/i18n/locales/pt_PT.json](src/i18n/locales/pt_PT.json)
- [src/i18n/locales/ru_RU.json](src/i18n/locales/ru_RU.json)
- [src/i18n/locales/ta_IN.json](src/i18n/locales/ta_IN.json)
- [src/i18n/locales/tk_TM.json](src/i18n/locales/tk_TM.json)
- [src/i18n/locales/tr_TR.json](src/i18n/locales/tr_TR.json)
- [src/i18n/locales/uk_UA.json](src/i18n/locales/uk_UA.json)
- [src/i18n/locales/zh_CN.json](src/i18n/locales/zh_CN.json)
- [src/i18n/locales/zh_TW.json](src/i18n/locales/zh_TW.json)
- [src/services/translate/index.jsx](src/services/translate/index.jsx)
- [src/utils/language.ts](src/utils/language.ts)

</details>



This document describes the internationalization (i18n) system that provides multi-language support throughout the Pot Desktop application. The i18n system enables the application UI to display in 20+ languages, including Chinese (Simplified/Traditional), English, Japanese, Korean, Russian, French, German, Spanish, Portuguese, Italian, and others.

For configuration of application settings including language selection, see [Application Settings](#6.1).

## Purpose and Scope

The internationalization system provides:
- Multi-language UI support for all application windows and components.
- Translation key management organized by functional area (config, services, translate, recognize).
- Runtime language switching without application restart.
- Fallback language support for locale variants.
- Integration with system tray and all UI components.

## Architecture Overview

The i18n system is built on `i18next` and `react-i18next` libraries, with translation resources organized in JSON locale files.

### i18n Data Flow Diagram

```mermaid
graph TB
    subgraph "i18n_Core"
        i18nConfig["i18n Configuration<br/>src/i18n/index.jsx"]
        i18nInit["i18n.init()<br/>initReactI18next"]
    end
    
    subgraph "Locale_Files"
        zh_CN["zh_CN.json<br/>简体中文"]
        en_US["en_US.json<br/>English"]
        ja_JP["ja_JP.json<br/>日本語"]
        ru_RU["ru_RU.json<br/>Русский"]
        de_DE["de_DE.json<br/>Deutsch"]
        fr_FR["fr_FR.json<br/>Français"]
        es_ES["es_ES.json<br/>Español"]
        pt_BR["pt_BR.json<br/>Português BR"]
        it_IT["it_IT.json<br/>Italiano"]
        other["+ 11 more languages"]
    end
    
    subgraph "React_Integration"
        useTranslation["useTranslation() Hook"]
        tFunction["t('key.path') Function"]
        i18nChange["i18n.changeLanguage()"]
    end
    
    subgraph "UI_Components"
        General["General Settings<br/>src/window/Config/pages/General"]
        Translate["Translate Window<br/>src/window/Translate"]
        Config["Config Pages<br/>Service, Hotkey, etc."]
        Tray["System Tray<br/>invoke('update_tray')"]
    end
    
    subgraph "Storage"
        appLanguage["app_language config<br/>tauri-plugin-store"]
    end
    
    i18nConfig --> i18nInit
    zh_CN --> i18nInit
    en_US --> i18nInit
    ja_JP --> i18nInit
    ru_RU --> i18nInit
    de_DE --> i18nInit
    fr_FR --> i18nInit
    es_ES --> i18nInit
    pt_BR --> i18nInit
    it_IT --> i18nInit
    other --> i18nInit
    
    i18nInit --> useTranslation
    useTranslation --> tFunction
    useTranslation --> i18nChange
    
    tFunction --> General
    tFunction --> Translate
    tFunction --> Config
    tFunction --> Tray
    
    General --> i18nChange
    i18nChange --> appLanguage
    appLanguage --> General
    
    i18nChange --> Tray
```

**Sources**: [src/i18n/index.jsx:1-63](), [src/App.jsx:99-103](), [src/window/Config/pages/General/index.jsx:153-289]()

## Supported Languages

The application currently supports over 20 languages with varying degrees of translation completeness. Key locales include:

| Language Code | Language Name | Locale File | Completeness |
|--------------|---------------|-------------|--------------|
| `zh_cn` | 简体中文 (Simplified Chinese) | `zh_CN.json` | Complete |
| `en` | English | `en_US.json` | Complete |
| `zh_tw` | 繁體中文 (Traditional Chinese) | `zh_TW.json` | Complete |
| `ja` | 日本語 (Japanese) | `ja_JP.json` | Partial |
| `ko` | 한국어 (Korean) | `ko_KR.json` | Partial |
| `ru` | Русский (Russian) | `ru_RU.json` | Complete |
| `fr` | Français (French) | `fr_FR.json` | Complete |
| `de` | Deutsch (German) | `de_DE.json` | Complete |
| `es` | Español (Spanish) | `es_ES.json` | Complete |
| `pt_br` | Português (Brasil) | `pt_BR.json` | Complete |
| `pt_pt` | Português (Portugal) | `pt_PT.json` | Complete |
| `it` | Italiano (Italian) | `it_IT.json` | Complete |
| `tr` | Türkçe (Turkish) | `tr_TR.json` | Minimal |
| `nb_no` | Norsk Bokmål | `nb_NO.json` | Minimal |
| `nn_no` | Norsk Nynorsk | `nn_NO.json` | Minimal |
| `fa` | فارسی (Persian) | `fa_IR.json` | Partial |
| `uk` | Українська (Ukrainian) | `uk_UA.json` | Partial |
| `ar` | العربية (Arabic) | `ar_AE.json` | Partial |
| `he` | עִבְרִית (Hebrew) | `he_IL.json` | Partial |

**Sources**: [src/i18n/index.jsx:39-59](), [src/i18n/locales/](), [src/utils/language.ts:3-34]()

## i18n Configuration

The i18n system is initialized in `src/i18n/index.jsx` using a fallback chain strategy to ensure UI availability even when specific regional translations are missing.

### Fallback Logic Diagram

```mermaid
graph LR
    subgraph "Fallback_Chain"
        direction TB
        zh_tw["zh_tw → zh_cn"]
        zh_cn["zh_cn → zh_tw"]
        pt_pt["pt_pt → pt_br"]
        pt_br["pt_br → pt_pt"]
        nb_no["nb_no → nn_no"]
        nn_no["nn_no → nb_no"]
        default["other → en"]
    end
    
    subgraph "Configuration_Entity"
        fallbackLng["fallbackLng object"]
        debug["debug: false"]
        interpolation["interpolation:<br/>escapeValue: false"]
        resources["resources object<br/>20 language files"]
    end
    
    subgraph "i18next_Library"
        i18next["i18next"]
        initReactI18next["initReactI18next plugin"]
    end
    
    i18next --> initReactI18next
    initReactI18next --> fallbackLng
    initReactI18next --> debug
    initReactI18next --> interpolation
    initReactI18next --> resources
    
    fallbackLng --> zh_tw
    fallbackLng --> zh_cn
    fallbackLng --> pt_pt
    fallbackLng --> pt_br
    fallbackLng --> nb_no
    fallbackLng --> nn_no
    fallbackLng --> default
```

Key configuration features:
- **Fallback languages**: Locale variants fall back to each other (e.g., `zh_tw` → `zh_cn`), with ultimate fallback to `en` [src/i18n/index.jsx:26-34]().
- **Debug mode**: Disabled in production [src/i18n/index.jsx:35]().
- **Interpolation**: HTML escaping disabled to allow formatted text [src/i18n/index.jsx:36-38]().
- **Resources**: All 20+ locale JSON files loaded as translation resources [src/i18n/index.jsx:39-59]().

**Sources**: [src/i18n/index.jsx:25-60]()

## Translation Key Structure

Translation keys are organized hierarchically within each locale JSON file. The structure follows a consistent pattern across all languages.

### Hierarchical Key Map

```mermaid
graph TB
    root["translation root object"]
    
    common["common<br/>Common UI elements"]
    languages["languages<br/>Language names"]
    config["config<br/>Settings UI"]
    services["services<br/>Service configs"]
    translate["translate<br/>Translate window"]
    recognize["recognize<br/>Recognize window"]
    
    root --> common
    root --> languages
    root --> config
    root --> services
    root --> translate
    root --> recognize
    
    common --> common_keys["ok, cancel, save,<br/>write_clipboard,<br/>plugin, clear"]
    
    languages --> lang_keys["auto, zh_cn, zh_tw,<br/>ja, en, ko, fr, es,<br/>ru, de, it, tr, etc."]
    
    config --> general["general<br/>General settings"]
    config --> translate_cfg["translate<br/>Translation settings"]
    config --> recognize_cfg["recognize<br/>Recognition settings"]
    config --> hotkey["hotkey<br/>Hotkey settings"]
    config --> service_cfg["service<br/>Service settings"]
    config --> history["history<br/>History page"]
    config --> backup["backup<br/>Backup settings"]
    config --> about["about<br/>About page"]
    
    services --> translate_svc["translate<br/>22 translation services"]
    services --> recognize_svc["recognize<br/>OCR services"]
    
    translate --> translate_keys["delete_newline, copy"]
```

### Key Sections

| Section | Purpose | Example Keys |
|---------|---------|--------------|
| `common` | Shared UI elements | `ok`, `cancel`, `save`, `clear` [src/i18n/locales/zh_CN.json:3-11]() |
| `languages` | Localized language names | `zh_cn`, `en`, `ja`, `auto` [src/i18n/locales/zh_CN.json:12-44]() |
| `config.general` | App-wide settings | `auto_start`, `app_language`, `app_theme` [src/i18n/locales/zh_CN.json:46-93]() |
| `config.translate` | Translation logic settings | `source_language`, `target_language`, `auto_copy` [src/i18n/locales/zh_CN.json:94-137]() |
| `config.service` | Provider configuration | `add_builtin_service`, `install_plugin` [src/i18n/locales/zh_CN.json:158-174]() |
| `services.translate` | Service-specific labels | `openai.model`, `deepl.api`, `baidu.appid` [src/i18n/locales/fr_FR.json:7-137]() |

**Sources**: [src/i18n/locales/zh_CN.json:1-215](), [src/i18n/locales/en_US.json:1-215](), [src/i18n/locales/fr_FR.json:3-156]()

## Usage in Components

Components access translations using the `useTranslation()` hook from `react-i18next`.

### Basic Translation Pattern

Components retrieve the `t` function to access nested keys:

1. **Import Hook**: `import { useTranslation } from 'react-i18next';`
2. **Initialize**: `const { t, i18n } = useTranslation();`
3. **Access Key**: `t('config.general.title')`

### Dynamic Key Resolution

Dynamic keys are used for lists, such as the language selector or service lists:
- `t(\`languages.${code}\`)` [src/window/Config/pages/General/index.jsx:49-69]()
- `t(\`services.translate.${serviceName}.title\`)` [src/services/translate/index.jsx:1-43]()

### Language Switching Implementation

Language switching is managed in the General settings page:

1. User selects a language from the `app_language` dropdown.
2. The application calls `i18n.changeLanguage(key)` [src/window/Config/pages/General/index.jsx:167-170]().
3. The system tray is updated via `invoke('update_tray', { language: key, ... })` [src/window/Config/pages/General/index.jsx:169]().
4. All UI components re-render automatically due to the `react-i18next` observer.

**Sources**: [src/window/Config/pages/General/index.jsx:153-289](), [src/App.jsx:99-103]()

## Language Flags and Utils

The application provides utility functions and mappings for language handling:

- **Flag Mappings**: Defined in `src/utils/language.ts` to map language codes to country flags (e.g., `en` -> `gb`, `zh_cn` -> `cn`) [src/utils/language.ts:37-68]().
- **Language List**: A centralized list of supported language codes used for generating UI menus [src/utils/language.ts:3-34]().

**Sources**: [src/utils/language.ts:1-69]()

## Localization Workflow

### Selection to UI Update Sequence

```mermaid
sequenceDiagram
    participant User
    participant GeneralPage as "src/window/Config/pages/General"
    participant i18n as "i18next Instance"
    participant Store as "tauri-plugin-store"
    participant Tray as "System Tray (Rust)"
    participant Components as "React UI Components"
    
    User->>GeneralPage: Select "English" in Dropdown
    GeneralPage->>Store: setConfig('app_language', 'en')
    GeneralPage->>i18n: changeLanguage('en')
    i18n->>Components: Broadcast Language Change
    GeneralPage->>Tray: invoke('update_tray', { language: 'en' })
    Components-->>User: UI Re-renders in English
    Tray-->>User: Tray Menu updates to English
```

**Sources**: [src/window/Config/pages/General/index.jsx:167-170](), [src/App.jsx:99-103]()

## Adding New Languages

To add a new language to the system:

1. **Create File**: Add a new JSON file in `src/i18n/locales/` (e.g., `de_DE.json`).
2. **Translate Keys**: Copy the structure from `en_US.json` and provide translations.
3. **Register Resource**: Import the file in `src/i18n/index.jsx` and add it to the `resources` object [src/i18n/index.jsx:39-59]().
4. **Update Utils**: Add the language code to `languageList` and `LanguageFlag` enum in `src/utils/language.ts` [src/utils/language.ts:3-68]().
5. **Update UI**: Add a corresponding `DropdownItem` in the General settings page [src/window/Config/pages/General/index.jsx:172-286]().

**Sources**: [src/i18n/index.jsx:1-63](), [src/utils/language.ts:1-69](), [src/window/Config/pages/General/index.jsx:49-289]()

---


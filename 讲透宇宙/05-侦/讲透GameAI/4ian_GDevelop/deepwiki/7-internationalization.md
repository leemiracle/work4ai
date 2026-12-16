<!-- source: DeepWiki mcp.deepwiki.com · repo 4ian/GDevelop · page 7 Internationalization · fetched 2026-11-12 -->

# Internationalization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- newIDE/app/src/locales/LocalesMetadata.js
- newIDE/app/src/locales/af_ZA/messages.js
- newIDE/app/src/locales/ar_SA/messages.js
- newIDE/app/src/locales/az_AZ/messages.js
- newIDE/app/src/locales/bg_BG/messages.js
- newIDE/app/src/locales/bn_BD/messages.js
- newIDE/app/src/locales/ca_ES/messages.js
- newIDE/app/src/locales/cs_CZ/messages.js
- newIDE/app/src/locales/da_DK/messages.js
- newIDE/app/src/locales/de_DE/messages.js
- newIDE/app/src/locales/el_GR/messages.js
- newIDE/app/src/locales/es_ES/messages.js
- newIDE/app/src/locales/fa_IR/messages.js
- newIDE/app/src/locales/fi_FI/messages.js
- newIDE/app/src/locales/fil_PH/messages.js
- newIDE/app/src/locales/fr_FR/messages.js
- newIDE/app/src/locales/it_IT/messages.js
- newIDE/app/src/locales/ja_JP/messages.js
- newIDE/app/src/locales/pl_PL/messages.js
- newIDE/app/src/locales/pt_BR/messages.js
- newIDE/app/src/locales/ru_RU/messages.js
- newIDE/app/src/locales/uk_UA/messages.js
- newIDE/app/src/locales/zh_CN/messages.js

</details>



GDevelop supports 60+ languages through a message-based internationalization system. This page provides an overview of how translations are organized, managed, and delivered to the IDE interface.

For user language selection preferences, see [Preferences System](#3.6). For detailed technical implementation including message file formats and pluralization rules, see [Localization Architecture](#7.1). For information on translation coverage and adding new languages, see [Message Files and Translation Coverage](#7.2).

## System Overview

The internationalization system consists of four main components:

1. **LocalesMetadata.js** - Registry of 60+ supported languages with completion ratios
2. **Message files** - Per-language translation files at `newIDE/app/src/locales/{languageCode}/messages.js`
3. **compile-translations.js** - Build script that generates locale metadata and message files from Crowdin
4. **PreferencesContext** - Runtime component that provides selected language to UI

### Internationalization Pipeline

```mermaid
graph TB
    subgraph "Translation Source"
        SourceCode["React Components<br/>Trans/t() with English keys"]
        Crowdin["Crowdin Platform<br/>Collaborative translation"]
    end
    
    subgraph "Build Time"
        CompileScript["scripts/compile-translations.js"]
        LocalesMetadata["src/locales/LocalesMetadata.js<br/>[60+ language entries]"]
        MessageFiles["src/locales/{lang}/messages.js<br/>[translated strings]"]
    end
    
    subgraph "Runtime"
        PreferencesProvider["PreferencesProvider<br/>Language selection in localStorage"]
        I18nContext["i18n Context<br/>Message lookup + pluralization"]
        UIComponents["React Components<br/>Rendered translations"]
    end
    
    SourceCode -->|"Extracted for translation"| Crowdin
    Crowdin -->|"Downloads translations"| CompileScript
    CompileScript -->|"Generates"| LocalesMetadata
    CompileScript -->|"Generates"| MessageFiles
    
    PreferencesProvider -->|"Selected language"| I18nContext
    LocalesMetadata -->|"Available languages"| I18nContext
    MessageFiles -->|"Translation lookup"| I18nContext
    I18nContext -->|"Translated strings"| UIComponents
```

**Sources:**
- [newIDE/app/src/locales/LocalesMetadata.js:1-359]()
- [newIDE/app/src/locales/ar_SA/messages.js:1-50]()
- [newIDE/app/src/locales/de_DE/messages.js:1-50]()

## Supported Languages

GDevelop currently supports 60+ languages with varying levels of translation completeness tracked via `translationRatio` values in `LocalesMetadata.js`.

### Translation Completeness Tiers

| Tier | Ratio Range | Description | Example Languages |
|------|-------------|-------------|-------------------|
| Tier 1 | 95%+ | Production-ready | Arabic (99.4%), Russian (99.3%), Chinese Simplified (99.3%), Japanese (99.3%), Polish (99.0%) |
| Tier 2 | 90-95% | Substantially complete | Czech, German, Spanish, French, Hungarian, Italian, Korean, Lithuanian, Ukrainian |
| Tier 3 | 50-90% | Usable with gaps | Filipino (95.0%), Danish (96.5%), Finnish (97.6%) |
| Tier 4 | <50% | Early stage | Afrikaans (5.6%), Azerbaijani (4.9%), Bulgarian (10.1%) |

The `pseudo_LOCALE` language (99.7% complete) is used for development testing to identify untranslated strings and verify layout handling.

**Sources:**
- [newIDE/app/src/locales/LocalesMetadata.js:3-358]()

## File Structure

Localization files are organized as follows:

```
newIDE/app/src/locales/
├── LocalesMetadata.js          # Auto-generated language registry
├── ar_SA/
│   └── messages.js            # Arabic translations
├── de_DE/
│   └── messages.js            # German translations
├── fr_FR/
│   └── messages.js            # French translations
├── zh_CN/
│   └── messages.js            # Chinese Simplified translations
└── [60+ other language dirs]
```

Each `messages.js` file exports an object with:
- `languageData` - Pluralization rules for the language
- `messages` - Key-value pairs mapping English source strings to translated strings

Directory names follow BCP 47 format: `{language}_{REGION}` (e.g., `pt_BR` for Brazilian Portuguese, `zh_TW` for Traditional Chinese).

**Sources:**
- [newIDE/app/src/locales/LocalesMetadata.js:1]()
- [newIDE/app/src/locales/ar_SA/messages.js:1]()
- [newIDE/app/src/locales/de_DE/messages.js:1]()

## Translation Workflow

### Runtime Translation Lookup

```mermaid
graph TB
    Component["React Component<br/>uses Trans or t()"]
    MessageKey["Message Key<br/>(English string)"]
    PreferencesContext["PreferencesContext<br/>getLanguage()"]
    LocalesMetadata["LocalesMetadata.js<br/>languageCode list"]
    MessagesJS["messages.js<br/>in selected locale dir"]
    TranslatedText["Translated Text<br/>rendered in UI"]
    
    Component -->|"Extracts"| MessageKey
    Component -->|"Queries"| PreferencesContext
    PreferencesContext -->|"Returns selected"| LocalesMetadata
    LocalesMetadata -->|"Points to"| MessagesJS
    MessageKey -->|"Lookup in"| MessagesJS
    MessagesJS -->|"Returns"| TranslatedText
    TranslatedText -->|"Renders"| Component
```

Translation lookup flow:
1. Component uses `<Trans>Add a new object</Trans>` or `t('Add a new object')`
2. PreferencesContext provides selected language code (e.g., `fr_FR`)
3. System loads `newIDE/app/src/locales/fr_FR/messages.js`
4. Message key `"Add a new object"` is looked up
5. Translated value `"Ajouter un nouvel objet"` is returned
6. Translated text is rendered in the UI

**Sources:**
- [newIDE/app/src/locales/fr_FR/messages.js:1-100]()
- [newIDE/app/src/locales/LocalesMetadata.js:1-359]()

## Code-to-Translation Mapping

The system maps code entities to translations through a consistent pattern:

```mermaid
graph LR
    SourceCode["JSX Component<br/>Trans component or t() function"]
    MessageKey["Message Key<br/>(English string)"]
    MessagesFile["messages.js<br/>(per locale)"]
    RenderedText["Rendered Translation<br/>(in UI)"]
    
    SourceCode -->|"Extract key"| MessageKey
    MessageKey -->|"Lookup in"| MessagesFile
    MessagesFile -->|"Return translated"| RenderedText
    
    PreferencesContext["PreferencesContext<br/>Selected language"]
    PreferencesContext -.->|"Determines which"| MessagesFile
```

Example flow:
1. Component uses: `<Trans>Add a new object</Trans>`
2. Key extracted: `"Add a new object"`
3. Current language from PreferencesContext: `fr_FR`
4. Lookup in: `newIDE/app/src/locales/fr_FR/messages.js`
5. Find: `"Add a new object": "Ajouter un nouvel objet"`
6. Render: "Ajouter un nouvel objet"

**Sources:**
- [newIDE/app/src/locales/fr_FR/messages.js:1-100]()

## Integration Points

The i18n system integrates with several other systems:

```mermaid
graph TB
    I18nSystem["i18n System<br/>Message Files + Metadata"]
    
    PrefsSystem["PreferencesContext<br/>Language Selection"]
    CompileScript["compile-translations.js<br/>Build-time Script"]
    UIComponents["React Components<br/>Trans/t() usage"]
    CrowdinImport["Crowdin Platform<br/>Translation Management"]
    
    CrowdinImport -->|"Downloads translations"| CompileScript
    CompileScript -->|"Generates"| I18nSystem
    PrefsSystem -->|"Selects locale from"| I18nSystem
    I18nSystem -->|"Provides translations to"| UIComponents
    
    UIComponents -.->|"User changes language in"| PrefsSystem
```

Key integration points:
1. **Build time**: `compile-translations.js` generates LocalesMetadata.js and message files
2. **Runtime**: PreferencesContext stores and provides selected language
3. **UI layer**: React components consume translations via i18n provider
4. **Translation platform**: Crowdin manages collaborative translation efforts

**Sources:**
- [newIDE/app/src/locales/LocalesMetadata.js:1-2]()

---


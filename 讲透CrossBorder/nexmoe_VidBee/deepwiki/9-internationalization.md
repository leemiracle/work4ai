<!-- source: DeepWiki mcp.deepwiki.com · repo nexmoe/VidBee · page 9 Internationalization · fetched 2026-11-17 -->

# Internationalization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [.github/workflows/translator.yaml](.github/workflows/translator.yaml)
- [CONTRIBUTING.md](CONTRIBUTING.md)

</details>



This page documents VidBee's internationalization (i18n) system, which provides multi-language support across all applications. The system uses i18next as the translation framework and supports English (`en`) as the primary language and Simplified Chinese (`zh-CN`) as a secondary language.

This page covers the `packages/i18n` shared package, integration into desktop and web applications, locale file structure, and the automated GitHub translation workflow. For information about the desktop application architecture, see [Desktop Application](#2.2). For web platform architecture, see [Web Platform Architecture](#2.3).

---

## Translation System Overview

VidBee uses **i18next** as its internationalization framework, with a centralized translation package shared across all applications. The system is designed to support multiple languages while maintaining a single source of truth for translation keys.

```mermaid
graph TB
    subgraph "Shared Translation Package"
        I18N_PKG["packages/i18n"]
        
        subgraph "Locale Files"
            EN_JSON["locales/en.json<br/>Primary Language<br/>(Source of Truth)"]
            ZH_CN_JSON["locales/zh-CN.json<br/>Simplified Chinese<br/>(Maintained by Maintainers)"]
            OTHER_LOCALES["locales/*.json<br/>Future Languages"]
        end
        
        subgraph "Configuration"
            I18N_CONFIG["i18next Configuration<br/>Language Detection<br/>Fallback Rules"]
        end
    end
    
    subgraph "Desktop Application"
        DESKTOP_RENDERER["Renderer Process<br/>React Components"]
        DESKTOP_I18N["i18next Instance<br/>Desktop Context"]
        DESKTOP_STRINGS["UI Strings<br/>Menus, Dialogs, Pages"]
    end
    
    subgraph "Web Application"
        WEB_CLIENT["TanStack Start<br/>Web Client"]
        WEB_I18N["i18next Instance<br/>Web Context"]
        WEB_STRINGS["UI Strings<br/>Settings, History, Forms"]
    end
    
    subgraph "Contributors"
        CONTRIB["Contributors"]
        MAINTAINERS["Maintainers"]
    end
    
    I18N_PKG --> EN_JSON
    I18N_PKG --> ZH_CN_JSON
    I18N_PKG --> OTHER_LOCALES
    I18N_PKG --> I18N_CONFIG
    
    DESKTOP_RENDERER -->|imports| I18N_PKG
    DESKTOP_RENDERER --> DESKTOP_I18N
    DESKTOP_I18N -->|loads| EN_JSON
    DESKTOP_I18N -->|loads| ZH_CN_JSON
    DESKTOP_I18N -->|renders| DESKTOP_STRINGS
    
    WEB_CLIENT -->|imports| I18N_PKG
    WEB_CLIENT --> WEB_I18N
    WEB_I18N -->|loads| EN_JSON
    WEB_I18N -->|loads| ZH_CN_JSON
    WEB_I18N -->|renders| WEB_STRINGS
    
    CONTRIB -->|edits only| EN_JSON
    MAINTAINERS -->|updates| ZH_CN_JSON
    MAINTAINERS -->|adds| OTHER_LOCALES
```

**Sources:**
- [CONTRIBUTING.md:47-50]()
- [CONTRIBUTING.md:67]()

---

## Locale File Structure

Translation files are organized as JSON objects with nested keys representing different application sections. Each locale file mirrors the structure of the primary English locale.

### Key Organization Pattern

Translation keys follow a hierarchical structure that maps to application features:

| Key Pattern | Purpose | Example Usage |
|-------------|---------|---------------|
| `common.*` | Shared strings used across multiple views | Buttons, labels, status messages |
| `pages.*` | Page-specific translations | Home page, Settings page, Playlist page |
| `components.*` | Component-specific strings | Download cards, format selectors, dialogs |
| `errors.*` | Error messages | Download failures, validation errors |
| `settings.*` | Settings panel strings | Preferences, configuration options |

### Translation File Location

Desktop application locale files are located at:
- Primary: `apps/desktop/src/renderer/src/locales/en.json`
- Secondary: `apps/desktop/src/renderer/src/locales/zh-CN.json`

The `packages/i18n` shared package consolidates these translations for use across all applications.

**Sources:**
- [CONTRIBUTING.md:49]()
- [CONTRIBUTING.md:67]()

---

## Shared i18n Package Architecture

The `packages/i18n` package provides centralized translation resources and configuration that can be imported by any application in the monorepo.

```mermaid
graph TB
    subgraph "packages/i18n Package Exports"
        PKG_MAIN["package.json<br/>Entry Points"]
        
        subgraph "Exported Resources"
            LOCALE_EN["locales/en.json<br/>English Translations"]
            LOCALE_ZH["locales/zh-CN.json<br/>Chinese Translations"]
            I18N_SETUP["i18next Config<br/>Initialization Function"]
            TYPES["TypeScript Types<br/>Translation Keys"]
        end
    end
    
    subgraph "Application Consumers"
        DESKTOP_APP["apps/desktop<br/>workspace:*"]
        WEB_APP["apps/web<br/>workspace:*"]
        DOCS_APP["apps/docs<br/>workspace:*"]
    end
    
    PKG_MAIN --> LOCALE_EN
    PKG_MAIN --> LOCALE_ZH
    PKG_MAIN --> I18N_SETUP
    PKG_MAIN --> TYPES
    
    DESKTOP_APP -->|imports| PKG_MAIN
    WEB_APP -->|imports| PKG_MAIN
    DOCS_APP -->|imports| PKG_MAIN
    
    LOCALE_EN -->|fallback language| I18N_SETUP
    LOCALE_ZH -->|additional language| I18N_SETUP
    TYPES -->|provides type safety| DESKTOP_APP
    TYPES -->|provides type safety| WEB_APP
```

The package uses the `workspace:*` protocol in consumer applications, ensuring that all apps use the exact same translation version and that updates propagate automatically across the monorepo.

**Sources:**
- Diagram 6 from high-level architecture

---

## Desktop Application Integration

The Electron desktop application integrates i18next in the renderer process, providing language switching capabilities and persistent language preferences.

```mermaid
graph TB
    subgraph "Desktop Renderer Process"
        REACT_ROOT["React Application Root"]
        I18N_PROVIDER["I18nextProvider<br/>React Context"]
        
        subgraph "Translation Hooks"
            USE_TRANSLATION["useTranslation()<br/>Hook"]
            T_FUNCTION["t() Function<br/>Key Lookup"]
        end
        
        subgraph "Language Switching"
            LANG_SELECTOR["Language Selector<br/>Settings UI"]
            CHANGE_LANG["i18next.changeLanguage()"]
            PERSIST["electron-store<br/>Save Preference"]
        end
        
        subgraph "Component Usage"
            HOME_PAGE["pages/Home.tsx<br/>Main Interface"]
            SETTINGS_PAGE["pages/Settings.tsx<br/>Configuration"]
            DOWNLOAD_CARD["components/DownloadCard.tsx<br/>Status Display"]
        end
    end
    
    subgraph "Storage"
        ELECTRON_STORE["electron-store<br/>Persistent Settings<br/>Key: language"]
    end
    
    REACT_ROOT --> I18N_PROVIDER
    I18N_PROVIDER --> USE_TRANSLATION
    USE_TRANSLATION --> T_FUNCTION
    
    HOME_PAGE --> USE_TRANSLATION
    SETTINGS_PAGE --> USE_TRANSLATION
    DOWNLOAD_CARD --> USE_TRANSLATION
    
    LANG_SELECTOR --> CHANGE_LANG
    CHANGE_LANG --> I18N_PROVIDER
    CHANGE_LANG --> PERSIST
    PERSIST --> ELECTRON_STORE
    
    ELECTRON_STORE -.->|loads on startup| I18N_PROVIDER
```

The desktop application stores the user's language preference using `electron-store` and automatically applies it on startup. The `useTranslation()` hook provides components with access to the `t()` translation function for rendering localized strings.

**Sources:**
- [CONTRIBUTING.md:12]() (i18next in tech stack)
- Diagram 2 from high-level architecture

---

## Web Application Integration

The web client integrates i18next within the TanStack Start framework, supporting server-side rendering (SSR) with proper language detection.

```mermaid
graph TB
    subgraph "TanStack Start Web Client"
        ROOT_COMPONENT["Root Component<br/>_app.tsx"]
        
        subgraph "i18next Setup"
            I18N_INIT["i18next.init()<br/>Configuration"]
            DETECTOR["Language Detector<br/>Browser/Query/Cookie"]
            RESOURCES["Translation Resources<br/>@vidbee/i18n"]
        end
        
        subgraph "React Components"
            SETTINGS_UI["Settings Page<br/>Language Switcher"]
            HISTORY_UI["History View<br/>Status Translations"]
            FORMS["Download Forms<br/>Labels & Placeholders"]
        end
        
        subgraph "Persistence"
            LOCAL_STORAGE["localStorage<br/>i18nextLng"]
            COOKIE["Cookie<br/>Language Preference"]
        end
    end
    
    ROOT_COMPONENT --> I18N_INIT
    I18N_INIT --> DETECTOR
    I18N_INIT --> RESOURCES
    
    DETECTOR -->|checks| LOCAL_STORAGE
    DETECTOR -->|checks| COOKIE
    DETECTOR -->|fallback| RESOURCES
    
    SETTINGS_UI -->|updates| LOCAL_STORAGE
    SETTINGS_UI -->|updates| COOKIE
    
    SETTINGS_UI --> I18N_INIT
    HISTORY_UI --> I18N_INIT
    FORMS --> I18N_INIT
```

The web application uses i18next's language detector plugin to automatically determine the user's preferred language from browser settings, localStorage, or cookies. Language preference is persisted client-side for subsequent visits.

**Sources:**
- Diagram 6 from high-level architecture
- Diagram 3 from high-level architecture (web platform)

---

## Automated GitHub Translation Workflow

VidBee includes an automated workflow that translates GitHub issues and discussions to improve accessibility for non-English speakers.

```mermaid
graph TB
    subgraph "GitHub Events"
        ISSUE_OPEN["issues: opened, edited"]
        ISSUE_COMMENT["issue_comment: created, edited"]
        DISCUSSION["discussion: created, edited"]
        DISC_COMMENT["discussion_comment: created, edited"]
    end
    
    subgraph "Workflow: translator.yaml"
        TRIGGER["Workflow Trigger<br/>on: issues/discussion events"]
        CONDITION["Condition Check<br/>!github.event.issue.pull_request"]
        
        subgraph "Job: translate"
            CHECKOUT["actions/checkout@v3<br/>Clone Repository"]
            TRANSLATE_ACTION["lizheming/github-translate-action<br/>Automated Translation"]
            
            subgraph "Configuration"
                GITHUB_TOKEN["env: GITHUB_TOKEN<br/>From Secrets"]
                MODIFY_TITLE["with: IS_MODIFY_TITLE: true<br/>Translate Titles"]
            end
        end
        
        subgraph "Permissions"
            PERM_ISSUES["issues: write"]
            PERM_DISC["discussions: write"]
            PERM_PR["pull-requests: write"]
        end
    end
    
    subgraph "Result"
        TRANSLATED_ISSUE["Issue/Discussion<br/>Original + Translation<br/>in Comment"]
    end
    
    ISSUE_OPEN --> TRIGGER
    ISSUE_COMMENT --> TRIGGER
    DISCUSSION --> TRIGGER
    DISC_COMMENT --> TRIGGER
    
    TRIGGER --> CONDITION
    CONDITION -->|passes| CHECKOUT
    CHECKOUT --> TRANSLATE_ACTION
    
    TRANSLATE_ACTION --> GITHUB_TOKEN
    TRANSLATE_ACTION --> MODIFY_TITLE
    
    PERM_ISSUES --> TRANSLATE_ACTION
    PERM_DISC --> TRANSLATE_ACTION
    PERM_PR --> TRANSLATE_ACTION
    
    TRANSLATE_ACTION --> TRANSLATED_ISSUE
```

### Workflow Behavior

The translator workflow automatically runs when:
- New issues are opened or existing issues are edited
- Issue comments are created or edited
- Discussions are created or edited
- Discussion comments are created or edited

The workflow **excludes pull requests** (line 14: `if: ${{ !github.event.issue.pull_request }}`) to avoid interfering with code review processes.

### Translation Action Configuration

| Configuration | Value | Purpose |
|---------------|-------|---------|
| `IS_MODIFY_TITLE` | `true` | Enables automatic translation of issue/discussion titles |
| `GITHUB_TOKEN` | From secrets | Authenticates API calls for posting translations |

The action uses `lizheming/github-translate-action@c55aac477e98562d4faed9f77c54ab8306ae6ebf` (pinned to specific commit) to ensure stability and security.

**Sources:**
- [.github/workflows/translator.yaml:1-27]()

---

## Contributing Translation Guidelines

Contributors working on translations must follow specific guidelines to maintain consistency and prevent conflicts.

### Primary Language Updates (Contributors)

**Rule:** Contributors should **only** modify the English locale file.

```
✅ ALLOWED:
- Edit apps/desktop/src/renderer/src/locales/en.json
- Add new translation keys with English text
- Update existing English strings
- Fix typos in English translations

❌ NOT ALLOWED:
- Direct edits to zh-CN.json or other locale files
- Removing translation keys without discussion
- Restructuring key hierarchy without approval
```

When adding new features that require localized strings:

1. Add the English key and value to `en.json`
2. Use the new key in your component via `useTranslation()`
3. Mention the new translation keys in your pull request description
4. Maintainers will handle translation to other languages

**Sources:**
- [CONTRIBUTING.md:47-50]()
- [CONTRIBUTING.md:67]()

### Translation Key Best Practices

| Practice | Example | Rationale |
|----------|---------|-----------|
| Use descriptive, hierarchical keys | `pages.settings.downloadPath` | Clear organization, easy to find |
| Avoid embedding HTML in translations | Use React components for formatting | Prevents XSS, maintains structure |
| Use interpolation for dynamic values | `"Downloaded {{count}} videos"` | i18next handles pluralization |
| Keep keys stable | Don't rename without migration | Breaking changes affect all languages |
| Group related strings | All button text under `buttons.*` | Easier for translators to contextualize |

### Secondary Language Updates (Maintainers)

Maintainers handle updates to non-English locale files:
- Translate new keys added to `en.json`
- Update existing translations when English strings change
- Add support for new languages
- Review community-contributed translations

The automated GitHub translation workflow assists maintainers by providing automatic translations of user-submitted issues and discussions, making it easier to engage with the international community.

**Sources:**
- [CONTRIBUTING.md:49-50]()

---

## Runtime Language Detection

VidBee applications implement automatic language detection based on user environment and preferences.

### Detection Priority Order

Both desktop and web applications follow this detection order:

1. **Explicit User Selection**: Language chosen in Settings (highest priority)
2. **Stored Preference**: Previously saved language choice
3. **System/Browser Language**: Operating system or browser language setting
4. **Fallback**: English (`en`) if no match found

### Desktop Language Detection

The desktop application checks:
1. `electron-store` for saved preference (key: `language`)
2. `app.getLocale()` for system language
3. Falls back to `en`

### Web Language Detection

The web application checks:
1. `localStorage` for `i18nextLng` key
2. Cookie value for language preference
3. `navigator.language` for browser language
4. Falls back to `en`

**Sources:**
- Inferred from architecture diagrams and i18next standard patterns

---

## Type Safety for Translation Keys

The shared `packages/i18n` package exports TypeScript types for translation keys, enabling autocomplete and compile-time validation.

### Usage in Components

```typescript
// Type-safe translation hook
const { t } = useTranslation();

// Autocomplete suggests: 'pages.home.title', 'common.download', etc.
const title = t('pages.home.title');

// TypeScript error if key doesn't exist
const invalid = t('nonexistent.key'); // ❌ Compile error
```

This approach prevents runtime translation errors and helps developers discover available translation keys during development.

**Sources:**
- Diagram 6 from high-level architecture (TypeScript types in shared packages)

---

## Summary

VidBee's internationalization system provides:

- **Centralized Management**: Single source of truth in `packages/i18n`
- **Type Safety**: TypeScript validation for translation keys
- **Multi-Application Support**: Shared translations across desktop, web, and docs
- **Persistent Preferences**: Language choice saved and restored
- **Automated Translation**: GitHub workflow for community accessibility
- **Contributor-Friendly**: Simple workflow—edit only English, maintainers handle rest

For questions about contributing translations or adding new languages, refer to [Contributing to VidBee](#10) and [Contribution Guidelines](#10.1).

---


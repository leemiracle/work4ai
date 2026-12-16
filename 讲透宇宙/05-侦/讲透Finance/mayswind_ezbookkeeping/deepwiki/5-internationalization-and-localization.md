<!-- source: DeepWiki mcp.deepwiki.com · repo mayswind/ezbookkeeping · page 5 Internationalization and Localization · fetched 2026-11-12 -->

# Internationalization and Localization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [contributors.json](contributors.json)
- [pkg/locales/all_locales.go](pkg/locales/all_locales.go)
- [pkg/locales/el.go](pkg/locales/el.go)
- [pkg/locales/hi.go](pkg/locales/hi.go)
- [pkg/locales/pl.go](pkg/locales/pl.go)
- [src/locales/de.json](src/locales/de.json)
- [src/locales/en.json](src/locales/en.json)
- [src/locales/es.json](src/locales/es.json)
- [src/locales/hi.json](src/locales/hi.json)
- [src/locales/index.ts](src/locales/index.ts)
- [src/locales/it.json](src/locales/it.json)
- [src/locales/ja.json](src/locales/ja.json)
- [src/locales/pt_BR.json](src/locales/pt_BR.json)
- [src/locales/ru.json](src/locales/ru.json)
- [src/locales/uk.json](src/locales/uk.json)
- [src/locales/vi.json](src/locales/vi.json)
- [src/locales/zh_Hans.json](src/locales/zh_Hans.json)
- [src/locales/zh_Hant.json](src/locales/zh_Hant.json)

</details>



This page provides an overview of how ezBookkeeping handles multiple languages, regional formats, and locale-specific defaults across both the Go backend and the Vue 3 frontend. The system supports comprehensive translation, multi-calendar datetime handling, number/currency formatting for over 140 currencies, and flexible user preferences.

As a parent page, this section offers a high-level architectural overview. For deep technical details, see the child pages:
- [Translation System](#5.1) — Explain the translation file structure, `vue-i18n` integration, backend `pkg/locales`, language detection/fallback mechanisms, and the CI i18n progress script
- [DateTime and Calendar Support](#5.2) — Document the datetime formatting system supporting multiple calendar types (Gregorian, Buddhist, Chinese, Persian), fiscal years, and timezones
- [Number and Currency Formatting](#5.3) — Explain numeral system support, decimal separators, digit grouping, and currency display for 140+ currencies
- [Locale-Specific Defaults and Preferences](#5.4) — Document how each locale defines defaults for currency, date formats, first day of week, and other preferences

---

## Supported Languages

The application currently supports 22 language variants. The supported languages are defined in the frontend registry [src/locales/index.ts:42-199]() and mirrored in the backend package `pkg/locales`.

| Language Tag | English Name | Native Name | Default Currency | First Day of Week |
|---|---|---|---|---|
| `de` | German | Deutsch | EUR [src/locales/de.json:32]() | Monday [src/locales/de.json:33]() |
| `el` | Greek | Ελληνικά | — | — |
| `en` | English | English | USD [src/locales/en.json:32]() | Sunday [src/locales/en.json:33]() |
| `es` | Spanish | Español | EUR [src/locales/es.json:32]() | Monday [src/locales/es.json:33]() |
| `fr` | French | Français | EUR [src/locales/index.ts:72-76]() | Monday [src/locales/index.ts:72-76]() |
| `it` | Italian | Italiano | EUR [src/locales/it.json:32]() | Monday [src/locales/it.json:33]() |
| `ja` | Japanese | 日本語 | JPY [src/locales/ja.json:32]() | Sunday [src/locales/ja.json:33]() |
| `kn` | Kannada | ಕನ್ನಡ | — | — |
| `ko` | Korean | 한국어 | — | — |
| `nl` | Dutch | Nederlands | — | — |
| `pl` | Polish | Polski | PLN [src/locales/index.ts:113-118]() | Monday [src/locales/index.ts:113-118]() |
| `pt-BR` | Portuguese (Brazil) | Português (Brasil) | BRL [src/locales/pt_BR.json:32]() | Sunday [src/locales/pt_BR.json:33]() |
| `ro` | Romanian | Română | RON [src/locales/index.ts:127-132]() | Monday [src/locales/index.ts:127-132]() |
| `ru` | Russian | Русский | RUB [src/locales/ru.json:32]() | Monday [src/locales/ru.json:33]() |
| `sl` | Slovenian | Slovenščina | EUR [src/locales/index.ts:141-146]() | Monday [src/locales/index.ts:141-146]() |
| `ta` | Tamil | தமிழ் | INR [src/locales/index.ts:148-153]() | Sunday [src/locales/index.ts:148-153]() |
| `th` | Thai | ภาษาไทย | THB [src/locales/index.ts:155-160]() | Sunday [src/locales/index.ts:155-160]() |
| `tr` | Turkish | Türkçe | TRY [src/locales/index.ts:162-167]() | Monday [src/locales/index.ts:162-167]() |
| `uk` | Ukrainian | Українська | UAH [src/locales/uk.json:32]() | Monday [src/locales/uk.json:33]() |
| `vi` | Vietnamese | Tiếng Việt | VND [src/locales/vi.json:32]() | Monday [src/locales/vi.json:33]() |
| `zh-Hans` | Chinese (Simplified) | 中文 (简体) | CNY [src/locales/zh_Hans.json:32]() | Monday [src/locales/zh_Hans.json:33]() |
| `zh-Hant` | Chinese (Traditional) | 中文 (繁體) | TWD [src/locales/zh_Hant.json:32]() | Sunday [src/locales/zh_Hant.json:33]() |

Sources: [src/locales/index.ts:41-199](), [src/locales/en.json:7-30](), [src/locales/zh_Hans.json:7-30](), [src/locales/de.json:31-33](), [src/locales/es.json:31-33](), [src/locales/it.json:31-33](), [src/locales/ja.json:31-33](), [src/locales/pt_BR.json:31-33](), [src/locales/ru.json:31-33](), [src/locales/uk.json:31-33](), [src/locales/vi.json:31-33](), [src/locales/zh_Hant.json:31-33]()

---

## Architecture and Data Flow

The i18n architecture bridges natural language resources (JSON files and localized strings) to runtime code entities in both the TypeScript frontend and the Go backend.

### Diagram: Locale Data Flow Architecture
```mermaid
flowchart TD
    subgraph NaturalLanguageSpace["NaturalLanguageSpace"]
        LF["LocaleJSONFiles\n(en.json, zh_Hans.json, es.json)"]
        LG["GoLocaleVariables\n(pkg/locales/*.go)"]
    end

    subgraph CodeEntitySpace["CodeEntitySpace"]
        IDX["ALL_LANGUAGES Record<string, LanguageInfo>\nin src/locales/index.ts"]
        ALG["AllLanguages map[string]*LocaleInfo\nin pkg/locales/all_locales.go"]
        FE["Vue3App / vue-i18n"]
        BE["GoAPI / ServerServices"]
    end

    LF -->|"imported by"| IDX
    LG -->|"registered in"| ALG
    IDX -->|"used by"| FE
    ALG -->|"used by"| BE
```

Sources: [src/locales/index.ts:1-199](), [src/locales/en.json:1-162]()

---

## Language Registry and Structure

Frontend language definitions rely on `ALL_LANGUAGES` in [src/locales/index.ts:42-199](), where each entry implements the `LanguageInfo` interface [src/locales/index.ts:24-31](). `DEFAULT_LANGUAGE` is initialized to `'en'` [src/locales/index.ts:39]().

### Diagram: Language Registry Code Entities
```mermaid
graph LR
    subgraph NaturalLanguageSpace["NaturalLanguageSpace"]
        en["en.json"]
        zh_Hans["zh_Hans.json"]
        es["es.json"]
        de["de.json"]
        ja["ja.json"]
        ru["ru.json"]
        vi["vi.json"]
        uk["uk.json"]
        it["it.json"]
        ptBR["pt_BR.json"]
        zhHant["zh_Hant.json"]
    end

    subgraph CodeEntitySpace["CodeEntitySpace"]
        ALL_LANGUAGES["ALL_LANGUAGES\nRecord<string, LanguageInfo>"]
        DEFAULT_LANGUAGE["DEFAULT_LANGUAGE = 'en'"]
        LanguageInfo["LanguageInfo interface"]
        LanguageOption["LanguageOption interface"]
    end

    en --> ALL_LANGUAGES
    zh_Hans --> ALL_LANGUAGES
    es --> ALL_LANGUAGES
    de --> ALL_LANGUAGES
    ja --> ALL_LANGUAGES
    ru --> ALL_LANGUAGES
    vi --> ALL_LANGUAGES
    uk --> ALL_LANGUAGES
    it --> ALL_LANGUAGES
    ptBR --> ALL_LANGUAGES
    zhHant --> ALL_LANGUAGES
    ALL_LANGUAGES --> LanguageInfo
```

Sources: [src/locales/index.ts:24-199](), [src/locales/en.json:1-30](), [src/locales/zh_Hans.json:1-30]()

---

## Sub-System Overview and Child Links

Each locale file encompasses sections for UI translations, default preferences, date/time formatting templates, and parameterized messages. 

### Diagram: Sub-System Mapping to Code and Features
```mermaid
graph LR
    subgraph LocaleJSONFiles["LocaleJSONFiles"]
        TRANS["UITranslations\n(labels, errors, messages)"]
        DEFS["LocaleDefaults\n(currency, date order, numeral)"]
        FMTS["FormatStrings\n(date/time templates)"]
    end

    subgraph ChildPages["ChildPages"]
        TS["5.1 Translation System\n(ALL_LANGUAGES / vue-i18n)"]
        DT["5.2 DateTime & Calendar Support\n(Gregorian, Buddhist, Chinese, Persian)"]
        NC["5.3 Number & Currency Formatting\n(Numeral systems, decimal separators)"]
        LSP["5.4 Locale-Specific Defaults and Preferences\n(User profile settings)"]
    end

    TRANS --> TS
    DEFS --> LSP
    FMTS --> DT
    DEFS --> NC
```

Sources: [src/locales/index.ts:1-199](), [src/locales/en.json:30-162]()

---


<!-- source: DeepWiki mcp.deepwiki.com · repo vendurehq/vendure · extra page Internationalization · fetched 2026-11-17 -->

# Internationalization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/docs/guides/extending-the-admin-ui/alerts/alerts-01.webp](docs/docs/guides/extending-the-admin-ui/alerts/alerts-01.webp)
- [packages/admin-ui-plugin/src/constants.ts](packages/admin-ui-plugin/src/constants.ts)
- [packages/admin-ui/i18n-coverage.json](packages/admin-ui/i18n-coverage.json)
- [packages/admin-ui/src/lib/core/src/components/app-shell/app-shell.component.ts](packages/admin-ui/src/lib/core/src/components/app-shell/app-shell.component.ts)
- [packages/admin-ui/src/lib/core/src/components/ui-language-switcher-dialog/ui-language-switcher-dialog.component.html](packages/admin-ui/src/lib/core/src/components/ui-language-switcher-dialog/ui-language-switcher-dialog.component.html)
- [packages/admin-ui/src/lib/core/src/components/ui-language-switcher-dialog/ui-language-switcher-dialog.component.ts](packages/admin-ui/src/lib/core/src/components/ui-language-switcher-dialog/ui-language-switcher-dialog.component.ts)
- [packages/admin-ui/src/lib/core/src/core.module.ts](packages/admin-ui/src/lib/core/src/core.module.ts)
- [packages/admin-ui/src/lib/core/src/data/server-config.ts](packages/admin-ui/src/lib/core/src/data/server-config.ts)
- [packages/admin-ui/src/lib/core/src/extension/register-alert.ts](packages/admin-ui/src/lib/core/src/extension/register-alert.ts)
- [packages/admin-ui/src/lib/core/src/providers/alerts/alerts.service.ts](packages/admin-ui/src/lib/core/src/providers/alerts/alerts.service.ts)
- [packages/admin-ui/src/lib/core/src/providers/auth/auth.service.ts](packages/admin-ui/src/lib/core/src/providers/auth/auth.service.ts)
- [packages/admin-ui/src/lib/core/src/providers/channel/channel.service.ts](packages/admin-ui/src/lib/core/src/providers/channel/channel.service.ts)
- [packages/admin-ui/src/lib/core/src/providers/i18n/custom-message-format-compiler.ts](packages/admin-ui/src/lib/core/src/providers/i18n/custom-message-format-compiler.ts)
- [packages/admin-ui/src/lib/core/src/providers/i18n/i18n.service.mock.ts](packages/admin-ui/src/lib/core/src/providers/i18n/i18n.service.mock.ts)
- [packages/admin-ui/src/lib/core/src/providers/i18n/i18n.service.ts](packages/admin-ui/src/lib/core/src/providers/i18n/i18n.service.ts)
- [packages/admin-ui/src/lib/core/src/providers/permissions/permissions.service.ts](packages/admin-ui/src/lib/core/src/providers/permissions/permissions.service.ts)
- [packages/admin-ui/src/lib/static/i18n-messages/cs.json](packages/admin-ui/src/lib/static/i18n-messages/cs.json)
- [packages/admin-ui/src/lib/static/i18n-messages/de.json](packages/admin-ui/src/lib/static/i18n-messages/de.json)
- [packages/admin-ui/src/lib/static/i18n-messages/en.json](packages/admin-ui/src/lib/static/i18n-messages/en.json)
- [packages/admin-ui/src/lib/static/i18n-messages/es.json](packages/admin-ui/src/lib/static/i18n-messages/es.json)
- [packages/admin-ui/src/lib/static/i18n-messages/fr.json](packages/admin-ui/src/lib/static/i18n-messages/fr.json)
- [packages/admin-ui/src/lib/static/i18n-messages/ja.json](packages/admin-ui/src/lib/static/i18n-messages/ja.json)
- [packages/admin-ui/src/lib/static/i18n-messages/pl.json](packages/admin-ui/src/lib/static/i18n-messages/pl.json)
- [packages/admin-ui/src/lib/static/i18n-messages/pt_BR.json](packages/admin-ui/src/lib/static/i18n-messages/pt_BR.json)
- [packages/admin-ui/src/lib/static/i18n-messages/ru.json](packages/admin-ui/src/lib/static/i18n-messages/ru.json)
- [packages/admin-ui/src/lib/static/i18n-messages/sw.json](packages/admin-ui/src/lib/static/i18n-messages/sw.json)
- [packages/admin-ui/src/lib/static/i18n-messages/tr.json](packages/admin-ui/src/lib/static/i18n-messages/tr.json)
- [packages/admin-ui/src/lib/static/i18n-messages/uk.json](packages/admin-ui/src/lib/static/i18n-messages/uk.json)
- [packages/admin-ui/src/lib/static/i18n-messages/zh_Hans.json](packages/admin-ui/src/lib/static/i18n-messages/zh_Hans.json)
- [packages/admin-ui/src/lib/static/i18n-messages/zh_Hant.json](packages/admin-ui/src/lib/static/i18n-messages/zh_Hant.json)
- [packages/admin-ui/src/lib/static/vendure-ui-config.json](packages/admin-ui/src/lib/static/vendure-ui-config.json)

</details>



## Purpose and Scope

This document describes the internationalization (i18n) system used in the Legacy Admin UI (Angular 19). It covers the translation file structure, ICU MessageFormat syntax, coverage tracking, and the 25 supported languages. For information about the modern React-based Dashboard's i18n system using `@lingui`, see [Dashboard Architecture]().

---

## System Overview

The Admin UI i18n system provides localized strings for 25 languages with 797 translatable tokens per language [[packages/admin-ui/i18n-coverage.json:1-121]](). The system uses JSON-based translation files organized into semantic categories, ICU MessageFormat for complex pluralization rules, and automated coverage tracking to ensure translation completeness across all locales.

**Translation File Organization**

```mermaid
graph TB
    subgraph "Translation Storage"
        I18nMessages["packages/admin-ui/src/lib/static/i18n-messages/"]
        
        EnFile["en.json<br/>English<br/>797 tokens"]
        EsFile["es.json<br/>Spanish<br/>797 tokens"]
        DeFile["de.json<br/>German<br/>797 tokens"]
        ZhHansFile["zh_Hans.json<br/>Simplified Chinese<br/>797 tokens"]
        OtherFiles["+ 21 other language files<br/>797 tokens each"]
        
        I18nMessages --> EnFile
        I18nMessages --> EsFile
        I18nMessages --> DeFile
        I18nMessages --> ZhHansFile
        I18nMessages --> OtherFiles
    end
    
    subgraph "Coverage Tracking"
        CoverageFile["i18n-coverage.json"]
        CoverageMetadata["generatedOn<br/>lastCommit<br/>translationStatus"]
        
        CoverageFile --> CoverageMetadata
    end
    
    subgraph "Extraction Tool"
        ExtractScript["scripts/extract-translations.js<br/>ngx-translate-extract"]
    end
    
    EnFile -->|"tracks"| CoverageFile
    ExtractScript -->|"generates"| CoverageFile
    ExtractScript -->|"extracts from"| AngularComponents["Angular Components<br/>Templates"]
```

Sources:
- [packages/admin-ui/i18n-coverage.json:1-121]()
- [packages/admin-ui/src/lib/static/i18n-messages/en.json:1-141]()
- [packages/admin-ui-plugin/src/constants.ts:9-33]()

---

## Configuration and Availability

The availability of languages and locales in the Admin UI is governed by the `AdminUiPlugin` configuration and the static UI config file.

**UI Configuration Constants**
The default language for the Admin UI is English (`en`) [[packages/admin-ui-plugin/src/constants.ts:6-6]](). Supported languages include major global languages such as Arabic, Chinese (Simplified and Traditional), Japanese, and various European and Middle Eastern languages [[packages/admin-ui-plugin/src/constants.ts:9-33]]().

| Config Property | Value | Source |
|-----------------|-------|--------|
| `defaultLanguage` | `en` | [packages/admin-ui/src/lib/static/vendure-ui-config.json:8]() |
| `defaultLocale` | `US` | [packages/admin-ui/src/lib/static/vendure-ui-config.json:9]() |
| `availableLanguages` | 23+ codes | [packages/admin-ui/src/lib/static/vendure-ui-config.json:10-34]() |

Sources:
- [packages/admin-ui/src/lib/static/vendure-ui-config.json:8-34]()
- [packages/admin-ui-plugin/src/constants.ts:1-33]()

---

## Translation File Structure

Translation files are organized as nested JSON objects with semantic category keys. Each category groups related translation tokens by functional area of the admin interface [[packages/admin-ui/src/lib/static/i18n-messages/en.json:1-60]]().

**Category Hierarchy**

| Category | Purpose | Example Keys |
|----------|---------|-------------|
| `admin` | Administrator management | `create-new-administrator` |
| `asset` | Media file management | `add-asset`, `upload-assets`, `focal-point` |
| `breadcrumb` | Navigation breadcrumbs | `administrators`, `products`, `orders` |
| `catalog` | Product catalog operations | `create-new-product`, `manage-variants`, `sku` |
| `common` | Shared UI elements | `create`, `update`, `delete`, `cancel` |
| `customer` | Customer management | `create-new-customer`, `addresses`, `orders` |

**Translation Key Mapping**

```mermaid
graph LR
    subgraph "Code Entity Space"
        Comp["Angular Component Template"]
        TranslatePipe["'catalog.create-new-product' | translate"]
    end

    subgraph "Natural Language Space"
        JSON["en.json"]
        Cat["'catalog'"]
        Key["'create-new-product'"]
        Val["'New product'"]
    end

    Comp --> TranslatePipe
    TranslatePipe -.->|"resolves to"| JSON
    JSON --> Cat
    Cat --> Key
    Key --> Val
```

Sources:
- [packages/admin-ui/src/lib/static/i18n-messages/en.json:2-141]()
- [packages/admin-ui/src/lib/static/i18n-messages/es.json:2-141]()

---

## ICU MessageFormat Syntax

The i18n system uses ICU MessageFormat to handle variable interpolation and pluralization [[packages/admin-ui/src/lib/static/i18n-messages/en.json:7-12]]().

**Variable Interpolation**
Simple variable substitution uses curly braces:
- `"assign-to-named-channel": "Assign to { channelCode }"` [[packages/admin-ui/src/lib/static/i18n-messages/en.json:72]]()
- `"move-collection-to": "Move to { name }"` [[packages/admin-ui/src/lib/static/i18n-messages/en.json:121]]()

**Pluralization Patterns**
The `plural` selector handles different plural forms based on count:
- `"add-asset-with-count": "Add {count, plural, =0 {assets} one {1 asset} other {{count} assets}}"` [[packages/admin-ui/src/lib/static/i18n-messages/en.json:7]]()
- `"notify-create-assets-success": "Created {count, plural, one {new Asset} other {{count} new Assets}}"` [[packages/admin-ui/src/lib/static/i18n-messages/en.json:12]]()

**Language-Specific Plural Rules**
Different languages implement different logic for plural categories. For example, Czech (`cs`) uses `few` for counts like 2-4, while English (`en`) does not [[packages/admin-ui/src/lib/static/i18n-messages/cs.json:7-12]]().

| Language | Key: `add-asset-with-count` | Source |
|----------|-----------------------------|--------|
| **English** | `one {1 asset} other {{count} assets}` | [en.json:7]() |
| **Spanish** | `one {1 recurso} other {{count} recursos}` | [es.json:7]() |
| **Czech** | `one {médium} few {{count} média} other {{count} médií}` | [cs.json:7]() |

Sources:
- [packages/admin-ui/src/lib/static/i18n-messages/en.json:7-12]()
- [packages/admin-ui/src/lib/static/i18n-messages/es.json:7-12]()
- [packages/admin-ui/src/lib/static/i18n-messages/cs.json:7-12]()

---

## Translation Coverage Tracking

The `i18n-coverage.json` file tracks translation status for all languages, including token counts, translated counts, and completion percentages [[packages/admin-ui/i18n-coverage.json:1-4]]().

**Coverage Tracking Workflow**

```mermaid
graph TB
    subgraph "System Logic"
        I18nService["I18nService"]
        NgxTranslate["ngx-translate"]
    end

    subgraph "Data Sources"
        EnJSON["en.json (Baseline)"]
        TargetJSON["zh_Hans.json (Target)"]
        CoverageFile["i18n-coverage.json"]
    end

    EnJSON -->|"defines tokens"| I18nService
    TargetJSON -->|"provides translations"| I18nService
    EnJSON -.->|"compares against"| CoverageFile
    TargetJSON -.->|"reported in"| CoverageFile
```

**Coverage Metrics (Sample)**
The following table illustrates the high level of translation completeness across the project [[packages/admin-ui/i18n-coverage.json:5-119]]().

| Language Code | Token Count | Translated | Percentage |
|---------------|-------------|------------|------------|
| `en` (English) | 797 | 797 | 100% |
| `zh_Hans` (Simplified Chinese) | 797 | 797 | 100% |
| `pt_BR` (Portuguese Brazil) | 797 | 797 | 100% |
| `sv` (Swedish) | 797 | 793 | 99% |

Sources:
- [packages/admin-ui/i18n-coverage.json:1-121]()
- [packages/admin-ui/src/lib/static/i18n-messages/zh_Hans.json:1-201]()
- [packages/admin-ui/src/lib/static/i18n-messages/pt_BR.json:1-136]()

---

## Common Translation Patterns

The codebase follows consistent patterns for common UI operations across all translation files.

**Notification Messages**
Notification tokens follow a status-based naming pattern:
- `notify-create-assets-success` [[packages/admin-ui/src/lib/static/i18n-messages/en.json:12]]()
- `notify-bulk-delete-products-success` [[packages/admin-ui/src/lib/static/i18n-messages/en.json:132]]()
- `notify-remove-product-from-channel-error` [[packages/admin-ui/src/lib/static/i18n-messages/en.json:134]]()

**Confirmation Dialogs**
Dialogs for destructive actions consistently use the `confirm-` prefix:
- `confirm-delete-product` [[packages/admin-ui/src/lib/static/i18n-messages/en.json:88]]()
- `confirm-delete-assets` [[packages/admin-ui/src/lib/static/i18n-messages/en.json:86]]()
- `confirm-cancel` [[packages/admin-ui/src/lib/static/i18n-messages/en.json:85]]()

Sources:
- [packages/admin-ui/src/lib/static/i18n-messages/en.json:85-137]()
- [packages/admin-ui/src/lib/static/i18n-messages/fr.json:85-137]()

---


<!-- source: DeepWiki mcp.deepwiki.com · repo akaunting/akaunting · page 9 Localization and Internationalization · fetched 2026-11-17 -->

# Localization and Internationalization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [app/Http/Controllers/Settings/Categories.php](app/Http/Controllers/Settings/Categories.php)
- [app/Models/Setting/Category.php](app/Models/Setting/Category.php)
- [app/Traits/Categories.php](app/Traits/Categories.php)
- [config/language.php](config/language.php)
- [config/search-string.php](config/search-string.php)
- [config/setting.php](config/setting.php)
- [config/type.php](config/type.php)
- [resources/lang/ar-SA/bulk_actions.php](resources/lang/ar-SA/bulk_actions.php)
- [resources/lang/ar-SA/documents.php](resources/lang/ar-SA/documents.php)
- [resources/lang/ar-SA/general.php](resources/lang/ar-SA/general.php)
- [resources/lang/ar-SA/import.php](resources/lang/ar-SA/import.php)
- [resources/lang/ar-SA/install.php](resources/lang/ar-SA/install.php)
- [resources/lang/ar-SA/invoices.php](resources/lang/ar-SA/invoices.php)
- [resources/lang/ar-SA/items.php](resources/lang/ar-SA/items.php)
- [resources/lang/ar-SA/messages.php](resources/lang/ar-SA/messages.php)
- [resources/lang/ar-SA/modules.php](resources/lang/ar-SA/modules.php)
- [resources/lang/ar-SA/notifications.php](resources/lang/ar-SA/notifications.php)
- [resources/lang/ar-SA/reconciliations.php](resources/lang/ar-SA/reconciliations.php)
- [resources/lang/ar-SA/recurring.php](resources/lang/ar-SA/recurring.php)
- [resources/lang/ar-SA/reports.php](resources/lang/ar-SA/reports.php)
- [resources/lang/ar-SA/settings.php](resources/lang/ar-SA/settings.php)
- [resources/lang/ar-SA/transfers.php](resources/lang/ar-SA/transfers.php)
- [resources/lang/ar-SA/validation.php](resources/lang/ar-SA/validation.php)
- [resources/lang/ar-SA/widgets.php](resources/lang/ar-SA/widgets.php)
- [resources/lang/bn-BD/accounts.php](resources/lang/bn-BD/accounts.php)
- [resources/lang/ca-ES/accounts.php](resources/lang/ca-ES/accounts.php)
- [resources/lang/ca-ES/customers.php](resources/lang/ca-ES/customers.php)
- [resources/lang/ca-ES/general.php](resources/lang/ca-ES/general.php)
- [resources/lang/da-DK/accounts.php](resources/lang/da-DK/accounts.php)
- [resources/lang/de-DE/bulk_actions.php](resources/lang/de-DE/bulk_actions.php)
- [resources/lang/de-DE/companies.php](resources/lang/de-DE/companies.php)
- [resources/lang/de-DE/customers.php](resources/lang/de-DE/customers.php)
- [resources/lang/de-DE/documents.php](resources/lang/de-DE/documents.php)
- [resources/lang/de-DE/general.php](resources/lang/de-DE/general.php)
- [resources/lang/de-DE/header.php](resources/lang/de-DE/header.php)
- [resources/lang/de-DE/import.php](resources/lang/de-DE/import.php)
- [resources/lang/de-DE/invoices.php](resources/lang/de-DE/invoices.php)
- [resources/lang/de-DE/items.php](resources/lang/de-DE/items.php)
- [resources/lang/de-DE/messages.php](resources/lang/de-DE/messages.php)
- [resources/lang/de-DE/modules.php](resources/lang/de-DE/modules.php)
- [resources/lang/de-DE/notifications.php](resources/lang/de-DE/notifications.php)
- [resources/lang/de-DE/recurring.php](resources/lang/de-DE/recurring.php)
- [resources/lang/de-DE/reports.php](resources/lang/de-DE/reports.php)
- [resources/lang/de-DE/settings.php](resources/lang/de-DE/settings.php)
- [resources/lang/de-DE/taxes.php](resources/lang/de-DE/taxes.php)
- [resources/lang/de-DE/transactions.php](resources/lang/de-DE/transactions.php)
- [resources/lang/de-DE/validation.php](resources/lang/de-DE/validation.php)
- [resources/lang/en-GB/general.php](resources/lang/en-GB/general.php)
- [resources/lang/en-GB/reports.php](resources/lang/en-GB/reports.php)
- [resources/lang/en-US/general.php](resources/lang/en-US/general.php)
- [resources/lang/en-US/reports.php](resources/lang/en-US/reports.php)
- [resources/lang/es-CO/auth.php](resources/lang/es-CO/auth.php)
- [resources/lang/fr-FR/auth.php](resources/lang/fr-FR/auth.php)
- [resources/lang/fr-FR/bulk_actions.php](resources/lang/fr-FR/bulk_actions.php)
- [resources/lang/fr-FR/countries.php](resources/lang/fr-FR/countries.php)
- [resources/lang/fr-FR/documents.php](resources/lang/fr-FR/documents.php)
- [resources/lang/fr-FR/general.php](resources/lang/fr-FR/general.php)
- [resources/lang/fr-FR/header.php](resources/lang/fr-FR/header.php)
- [resources/lang/fr-FR/import.php](resources/lang/fr-FR/import.php)
- [resources/lang/fr-FR/install.php](resources/lang/fr-FR/install.php)
- [resources/lang/fr-FR/messages.php](resources/lang/fr-FR/messages.php)
- [resources/lang/fr-FR/modules.php](resources/lang/fr-FR/modules.php)
- [resources/lang/fr-FR/notifications.php](resources/lang/fr-FR/notifications.php)
- [resources/lang/fr-FR/passwords.php](resources/lang/fr-FR/passwords.php)
- [resources/lang/fr-FR/reports.php](resources/lang/fr-FR/reports.php)
- [resources/lang/fr-FR/settings.php](resources/lang/fr-FR/settings.php)
- [resources/lang/fr-FR/transactions.php](resources/lang/fr-FR/transactions.php)
- [resources/lang/fr-FR/updates.php](resources/lang/fr-FR/updates.php)
- [resources/lang/fr-FR/validation.php](resources/lang/fr-FR/validation.php)
- [resources/lang/hi-IN/accounts.php](resources/lang/hi-IN/accounts.php)
- [resources/lang/id-ID/currencies.php](resources/lang/id-ID/currencies.php)
- [resources/lang/ne-NP/general.php](resources/lang/ne-NP/general.php)
- [resources/lang/pt-BR/auth.php](resources/lang/pt-BR/auth.php)
- [resources/lang/pt-BR/updates.php](resources/lang/pt-BR/updates.php)
- [resources/lang/sl-SI/accounts.php](resources/lang/sl-SI/accounts.php)
- [resources/lang/sl-SI/general.php](resources/lang/sl-SI/general.php)
- [resources/lang/sv-SE/accounts.php](resources/lang/sv-SE/accounts.php)
- [resources/lang/sv-SE/general.php](resources/lang/sv-SE/general.php)
- [resources/lang/tr-TR/accounts.php](resources/lang/tr-TR/accounts.php)
- [resources/lang/tr-TR/auth.php](resources/lang/tr-TR/auth.php)
- [resources/lang/tr-TR/bills.php](resources/lang/tr-TR/bills.php)
- [resources/lang/tr-TR/documents.php](resources/lang/tr-TR/documents.php)
- [resources/lang/tr-TR/general.php](resources/lang/tr-TR/general.php)
- [resources/lang/tr-TR/header.php](resources/lang/tr-TR/header.php)
- [resources/lang/tr-TR/import.php](resources/lang/tr-TR/import.php)
- [resources/lang/tr-TR/invoices.php](resources/lang/tr-TR/invoices.php)
- [resources/lang/tr-TR/messages.php](resources/lang/tr-TR/messages.php)
- [resources/lang/tr-TR/modules.php](resources/lang/tr-TR/modules.php)
- [resources/lang/tr-TR/notifications.php](resources/lang/tr-TR/notifications.php)
- [resources/lang/tr-TR/passwords.php](resources/lang/tr-TR/passwords.php)
- [resources/lang/tr-TR/reports.php](resources/lang/tr-TR/reports.php)
- [resources/lang/tr-TR/settings.php](resources/lang/tr-TR/settings.php)
- [resources/lang/tr-TR/transactions.php](resources/lang/tr-TR/transactions.php)
- [resources/lang/tr-TR/updates.php](resources/lang/tr-TR/updates.php)
- [resources/lang/tr-TR/validation.php](resources/lang/tr-TR/validation.php)
- [resources/views/settings/categories/index.blade.php](resources/views/settings/categories/index.blade.php)
- [resources/views/settings/categories/sub_category.blade.php](resources/views/settings/categories/sub_category.blade.php)

</details>



## Purpose and Scope

This document provides a high-level overview of Akaunting's localization and internationalization (i18n/l10n) architecture. The platform supports multi-language operations, region-specific formatting, Right-to-Left (RTL) text layouts, and automated translation synchronization with Crowdin. 

For deep technical details on per-locale file layouts, specific translation keys, and formatting mechanics, see the child pages:
- [Translation File Structure and Keys](#9.1)
- [Runtime Localization Mechanics](#9.2)

---

## Translation Files and Resource Organization

Akaunting stores localization assets within Laravel's standard directory layout under `resources/lang/`, where `en-GB` serves as the primary source locale [resources/lang/en-GB/general.php:1-86](). Translation keys are grouped into functional domains such as general UI elements, financial documents, messages, and settings.

For a comprehensive breakdown of directory hierarchies, specific key structures across core modules, and conventions for adding custom translation strings, see [Translation File Structure and Keys](#9.1).

```mermaid
graph TB
    LangDir["resources/lang/"] --> EnGB["en-GB/ (Source)"]
    LangDir --> DeDE["de-DE/ (German)"]
    LangDir --> EsES["es-ES/ (Spanish)"]
    LangDir --> ArSA["ar-SA/ (Arabic - RTL)"]
    
    EnGB --> GeneralPhp["general.php"]
    EnGB --> MessagesPhp["messages.php"]
    EnGB --> InvoicesPhp["invoices.php"]

    Sources: [resources/lang/en-GB/general.php:1-86]()
```

---

## Runtime Localization Mechanics

Runtime localization manages how locales are detected, persisted, and applied to incoming HTTP requests. The process integrates `akaunting/laravel-language` middleware with user preferences, company defaults, and browser header detection.

For details on the locale detection priority stack, the `Translations` trait, date/number/money formatting middleware, and RTL layout handling, see [Runtime Localization Mechanics](#9.2).

```mermaid
graph TB
    Request["HTTP Request"] --> LangMW["Akaunting\\Language\\Middleware\\SetLocale"]
    LangMW --> SessionCheck["Check Session Locale"]
    SessionCheck -->|Found| SetApp["App::setLocale()"]
    SessionCheck -->|Not Found| UserPref["Check User/Company Setting"]
    UserPref --> SetApp
    SetApp --> Output["Rendered UI / RTL Layout"]

    Sources: [config/language.php:90-97]()
```

---

## Language Package Configuration (`config/language.php`)

The `akaunting/laravel-language` package configures allowed locales, fallback strategies, route prefixes, and flags rendering. The configuration file defines the active language list and runtime options.

[config/language.php:139-160]()
```php
    'allowed' => [
        'ar-SA',
        'de-DE',
        'en-GB',
        'es-ES',
        'fr-FR',
        'tr-TR',
        'zh-CN',
    ],
```

The configuration controls auto-detection from browser headers, session vs. referer strategies, and carbon/date library integrations [config/language.php:38-76]().

Sources: [config/language.php:38-160]()

---

## Crowdin Integration and Translation Workflows

Akaunting uses Crowdin to manage community translations. Synchronization between the GitHub repository and the Crowdin platform is handled through automated workflows.

```mermaid
graph TB
    SourceCode["resources/lang/en-GB/*.php"] -->|GitHub Action| CrowdinAPI["Crowdin Platform"]
    CrowdinAPI -->|Community Translators| CrowdinAPI
    CrowdinAPI -->|Pull Request| TargetCode["resources/lang/{locale}/*.php"]

    Sources: [.github/workflows/translations.yml]()
```

The synchronization process uploads master source files (`en-GB`), downloads completed translations for supported locales, and generates automated pull requests for review and merging into the codebase.

Sources: [.github/workflows/translations.yml]()

---


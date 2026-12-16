<!-- source: DeepWiki mcp.deepwiki.com · repo bagisto/bagisto · page 3 Localization System · fetched 2026-11-17 -->

# Localization System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/Webkul/Admin/src/Resources/lang/ar/app.php](packages/Webkul/Admin/src/Resources/lang/ar/app.php)
- [packages/Webkul/Admin/src/Resources/lang/de/app.php](packages/Webkul/Admin/src/Resources/lang/de/app.php)
- [packages/Webkul/Admin/src/Resources/lang/en/app.php](packages/Webkul/Admin/src/Resources/lang/en/app.php)
- [packages/Webkul/Admin/src/Resources/lang/es/app.php](packages/Webkul/Admin/src/Resources/lang/es/app.php)
- [packages/Webkul/Admin/src/Resources/lang/fa/app.php](packages/Webkul/Admin/src/Resources/lang/fa/app.php)
- [packages/Webkul/Admin/src/Resources/lang/fr/app.php](packages/Webkul/Admin/src/Resources/lang/fr/app.php)
- [packages/Webkul/Admin/src/Resources/lang/it/app.php](packages/Webkul/Admin/src/Resources/lang/it/app.php)
- [packages/Webkul/Admin/src/Resources/lang/nl/app.php](packages/Webkul/Admin/src/Resources/lang/nl/app.php)
- [packages/Webkul/Admin/src/Resources/lang/pl/app.php](packages/Webkul/Admin/src/Resources/lang/pl/app.php)
- [packages/Webkul/Admin/src/Resources/lang/pt_BR/app.php](packages/Webkul/Admin/src/Resources/lang/pt_BR/app.php)
- [packages/Webkul/Admin/src/Resources/lang/tr/app.php](packages/Webkul/Admin/src/Resources/lang/tr/app.php)
- [packages/Webkul/Shop/src/Resources/lang/ar/app.php](packages/Webkul/Shop/src/Resources/lang/ar/app.php)
- [packages/Webkul/Shop/src/Resources/lang/de/app.php](packages/Webkul/Shop/src/Resources/lang/de/app.php)
- [packages/Webkul/Shop/src/Resources/lang/en/app.php](packages/Webkul/Shop/src/Resources/lang/en/app.php)
- [packages/Webkul/Shop/src/Resources/lang/es/app.php](packages/Webkul/Shop/src/Resources/lang/es/app.php)
- [packages/Webkul/Shop/src/Resources/lang/fa/app.php](packages/Webkul/Shop/src/Resources/lang/fa/app.php)
- [packages/Webkul/Shop/src/Resources/lang/it/app.php](packages/Webkul/Shop/src/Resources/lang/it/app.php)
- [packages/Webkul/Shop/src/Resources/lang/ja/app.php](packages/Webkul/Shop/src/Resources/lang/ja/app.php)
- [packages/Webkul/Shop/src/Resources/lang/nl/app.php](packages/Webkul/Shop/src/Resources/lang/nl/app.php)
- [packages/Webkul/Shop/src/Resources/lang/pl/app.php](packages/Webkul/Shop/src/Resources/lang/pl/app.php)
- [packages/Webkul/Shop/src/Resources/lang/pt_BR/app.php](packages/Webkul/Shop/src/Resources/lang/pt_BR/app.php)
- [packages/Webkul/Shop/src/Resources/lang/tr/app.php](packages/Webkul/Shop/src/Resources/lang/tr/app.php)

</details>



## Overview

The Localization System provides internationalization (i18n) and localization (l10n) capabilities across Bagisto's Admin Panel and Shop Frontend. It supports 17+ languages (with 11+ providing near-complete coverage) and enables content translation, locale-specific formatting, and multi-language user experiences. The system integrates with Laravel's built-in localization features and the multi-channel architecture described in [Multi-Channel and Multi-Locale Architecture](#1.3).

For specific implementation details:
- Admin Panel translation structure: see [Admin Panel Localization](#3.1)
- Shop Frontend translation structure: see [Shop Frontend Localization](#3.2)
- Adding new languages and using translation helpers: see [Implementing Multi-Language Support](#3.3)

## Architecture Overview

The localization system operates at multiple layers, from locale resolution through the Core system to translation file loading via Laravel's translation service.

### Translation Flow: Code to Entity Space

This diagram maps the relationship between high-level localization concepts and the specific code entities that implement them.

```mermaid
graph TD
    subgraph "Natural Language Space"
        LOC_REQ["User Language Preference"]
        TRANS_STR["Translated UI Text"]
    end

    subgraph "Code Entity Space"
        CORE["Webkul\Core\Core Facade"]
        LOC_MOD["Webkul\Core\Models\Locale"]
        CHAN_MOD["Webkul\Core\Models\Channel"]
        TRANS_FAC["Illuminate\Support\Facades\Lang"]
        
        FILE_ADMIN["packages/Webkul/Admin/src/Resources/lang/{locale}/app.php"]
        FILE_SHOP["packages/Webkul/Shop/src/Resources/lang/{locale}/app.php"]
    end

    LOC_REQ --> CORE
    CORE --> CHAN_MOD
    CHAN_MOD -->|default_locale_id| LOC_MOD
    CORE -->|setLocale()| TRANS_FAC
    TRANS_FAC -->|loads| FILE_ADMIN
    TRANS_FAC -->|loads| FILE_SHOP
    FILE_ADMIN --> TRANS_STR
    FILE_SHOP --> TRANS_STR

    style CORE fill:none
    style TRANS_FAC fill:none
```

**Sources:**
- [packages/Webkul/Admin/src/Resources/lang/en/app.php:1-100]()
- [packages/Webkul/Shop/src/Resources/lang/en/app.php:1-100]()

## Supported Languages

Bagisto includes extensive translations for various locales. While English (`en`) serves as the source, other languages like Arabic (`ar`), Portuguese (`pt_BR`), and Farsi (`fa`) provide comprehensive coverage for both Admin and Shop interfaces.

| Locale Code | Language | Admin File Example | Shop File Example | Direction |
|-------------|----------|--------------------|-------------------|-----------|
| `en` | English | [Admin/lang/en/app.php]() | [Shop/lang/en/app.php]() | LTR |
| `ar` | Arabic | [Admin/lang/ar/app.php]() | [Shop/lang/ar/app.php]() | RTL |
| `pt_BR` | Portuguese (Brazil) | [Admin/lang/pt_BR/app.php]() | [Shop/lang/pt_BR/app.php]() | LTR |
| `fa` | Persian | [Admin/lang/fa/app.php]() | [Shop/lang/fa/app.php]() | RTL |
| `tr` | Turkish | [Admin/lang/tr/app.php]() | [Shop/lang/tr/app.php]() | LTR |
| `es` | Spanish | [Admin/lang/es/app.php]() | [Shop/lang/es/app.php]() | LTR |
| `de` | German | [Admin/lang/de/app.php]() | [Shop/lang/de/app.php]() | LTR |
| `fr` | French | [Admin/lang/fr/app.php]() | [Shop/lang/fr/app.php]() | LTR |
| `nl` | Dutch | [Admin/lang/nl/app.php]() | [Shop/lang/nl/app.php]() | LTR |
| `it` | Italian | [Admin/lang/it/app.php]() | [Shop/lang/it/app.php]() | LTR |
| `pl` | Polish | [Admin/lang/pl/app.php]() | [Shop/lang/pl/app.php]() | LTR |

**Sources:**
- [packages/Webkul/Admin/src/Resources/lang/en/app.php:1-10]()
- [packages/Webkul/Admin/src/Resources/lang/ar/app.php:1-10]()
- [packages/Webkul/Admin/src/Resources/lang/pt_BR/app.php:1-10]()
- [packages/Webkul/Admin/src/Resources/lang/fa/app.php:1-10]()

## Translation Key Structure

Translation keys follow a hierarchical dot notation structure. Each language file returns a nested PHP array.

### Admin Panel Key Hierarchy

The Admin panel uses a deep nesting strategy to organize strings by functional module (e.g., users, dashboard, notifications).

```mermaid
graph LR
    ROOT["admin::app"]
    
    USERS["users"]
    DASHBOARD["dashboard"]
    NOTIF["notifications"]
    ACCOUNT["account"]
    
    SESS["sessions"]
    FORGET["forget-password"]
    VERIFY["verify"]
    
    EMAIL["email"]
    PASS["password"]
    SUBMIT["submit-btn"]
    
    ROOT --> USERS
    ROOT --> DASHBOARD
    ROOT --> NOTIF
    ROOT --> ACCOUNT
    
    USERS --> SESS
    USERS --> FORGET
    USERS --> VERIFY
    
    SESS --> EMAIL
    SESS --> PASS
    SESS --> SUBMIT
```

#### Admin Key Examples

| Translation Key | Example Usage | File Location |
|----------------|---------------|---------------|
| `admin::app.users.sessions.email` | "Email Address" | [packages/Webkul/Admin/src/Resources/lang/en/app.php:6-6]() |
| `admin::app.users.verify.title` | "Verify Two-Factor Authentication" | [packages/Webkul/Admin/src/Resources/lang/en/app.php:42-42]() |
| `admin::app.dashboard.index.revenue` | "Revenue :total" | [packages/Webkul/Admin/src/Resources/lang/en/app.php:148-148]() |
| `admin::app.account.edit.update-success` | "Account updated successfully" | [packages/Webkul/Admin/src/Resources/lang/en/app.php:82-82]() |

**Sources:**
- [packages/Webkul/Admin/src/Resources/lang/en/app.php:4-168]()

### Shop Frontend Key Hierarchy

The Shop frontend organizes strings by customer actions and UI components.

| Translation Key | Example Usage | File Location |
|----------------|---------------|---------------|
| `shop::app.customers.login-form.title` | "Sign In" | [packages/Webkul/Shop/src/Resources/lang/en/app.php:45-45]() |
| `shop::app.customers.signup-form.success` | "Account created successfully." | [packages/Webkul/Shop/src/Resources/lang/en/app.php:64-64]() |
| `shop::app.customers.account.profile.index.edit` | "Edit" | [packages/Webkul/Shop/src/Resources/lang/en/app.php:83-83]() |
| `shop::app.customers.account.addresses.index.add-address` | "Add Address" | [packages/Webkul/Shop/src/Resources/lang/en/app.php:118-118]() |

**Sources:**
- [packages/Webkul/Shop/src/Resources/lang/en/app.php:4-150]()

## Parameter Replacement

Translation strings support dynamic parameter replacement using colon-prefixed placeholders. This allows for contextual data injection while maintaining localizable sentence structures.

| Pattern | Code Reference | Example Output |
|---------|----------------|----------------|
| `:bagisto` | [Admin/lang/en/app.php:9]() | "Powered by Bagisto..." |
| `:admin_name` | [Admin/lang/en/app.php:88]() | "Dear John Doe" |
| `:product_count` | [Admin/lang/en/app.php:138]() | "5+ More Images" |
| `:total` | [Admin/lang/en/app.php:148]() | "Revenue $500.00" |
| `:current_year` | [Shop/lang/en/app.php:11]() | "© Copyright 2010 - 2025" |

**Sources:**
- [packages/Webkul/Admin/src/Resources/lang/en/app.php:9-148]()
- [packages/Webkul/Shop/src/Resources/lang/en/app.php:11-11]()

## Right-to-Left (RTL) Support

Bagisto provides native support for RTL languages such as Arabic (`ar`) and Persian (`fa`). The system not only translates the text but also allows the UI to flip orientation based on the `direction` attribute of the `Locale` model.

**Arabic Admin Example:**
- `admin::app.users.sessions.title` -> "تسجيل الدخول" [packages/Webkul/Admin/src/Resources/lang/ar/app.php:11-11]()
- `admin::app.dashboard.index.title` -> "لوحة التحكم" [packages/Webkul/Admin/src/Resources/lang/ar/app.php:155-155]()

**Persian Admin Example:**
- `admin::app.users.sessions.title` -> "ورود" [packages/Webkul/Admin/src/Resources/lang/fa/app.php:11-11]()
- `admin::app.dashboard.index.title` -> "داشبورد" [packages/Webkul/Admin/src/Resources/lang/fa/app.php:156-156]()

**Sources:**
- [packages/Webkul/Admin/src/Resources/lang/ar/app.php:11-155]()
- [packages/Webkul/Admin/src/Resources/lang/fa/app.php:11-156]()

## Summary

The Localization System ensures a consistent multi-language experience by:
1. **Centralizing strings** in `Resources/lang` directories within each package.
2. **Utilizing Laravel's Translator** for high-performance string retrieval and caching.
3. **Supporting RTL** layouts for global accessibility.
4. **Providing dynamic parameters** for flexible content generation.

For further details, refer to the child pages:
- [Admin Panel Localization](#3.1)
- [Shop Frontend Localization](#3.2)
- [Implementing Multi-Language Support](#3.3)

---


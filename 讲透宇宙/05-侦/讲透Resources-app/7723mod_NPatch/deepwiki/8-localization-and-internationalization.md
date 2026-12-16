<!-- source: DeepWiki mcp.deepwiki.com · repo 7723mod/NPatch · page 8 Localization and Internationalization · fetched 2026-11-16 -->

# Localization and Internationalization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/crowdin.yml](.github/workflows/crowdin.yml)
- [crowdin.yml](crowdin.yml)
- [manager/src/main/AndroidManifest.xml](manager/src/main/AndroidManifest.xml)
- [manager/src/main/res/values-ar/strings.xml](manager/src/main/res/values-ar/strings.xml)
- [manager/src/main/res/values-bn/strings.xml](manager/src/main/res/values-bn/strings.xml)
- [manager/src/main/res/values-de/strings.xml](manager/src/main/res/values-de/strings.xml)
- [manager/src/main/res/values-fa/strings.xml](manager/src/main/res/values-fa/strings.xml)
- [manager/src/main/res/values-fr/strings.xml](manager/src/main/res/values-fr/strings.xml)
- [manager/src/main/res/values-in/strings.xml](manager/src/main/res/values-in/strings.xml)
- [manager/src/main/res/values-lt/strings.xml](manager/src/main/res/values-lt/strings.xml)
- [manager/src/main/res/values-ru/strings.xml](manager/src/main/res/values-ru/strings.xml)
- [manager/src/main/res/values-ur/strings.xml](manager/src/main/res/values-ur/strings.xml)
- [manager/src/main/res/values-zh-rHK/strings.xml](manager/src/main/res/values-zh-rHK/strings.xml)
- [manager/src/main/res/values-zh-rMO/strings.xml](manager/src/main/res/values-zh-rMO/strings.xml)
- [manager/src/main/res/values-zh-rTW/strings.xml](manager/src/main/res/values-zh-rTW/strings.xml)
- [manager/src/main/res/values-zh/strings.xml](manager/src/main/res/values-zh/strings.xml)
- [manager/src/main/res/values/strings.xml](manager/src/main/res/values/strings.xml)
- [manager/src/main/res/values/strings_untranslatable.xml](manager/src/main/res/values/strings_untranslatable.xml)

</details>



This document describes the localization and internationalization (i18n) system used in the NPatch Manager application. It covers the organization of string resources, integration with the Crowdin translation platform, automated synchronization workflows, and the extensive list of supported locales.

## Overview

NPatch utilizes Android's standard resource qualification system for internationalization. The source language is English, and translations are community-contributed through the Crowdin platform. Automated synchronization between the GitHub repository and Crowdin is handled via GitHub Actions, ensuring that new strings are uploaded for translation and completed translations are pulled back into the codebase.

**Sources**: [manager/src/main/res/values/strings.xml:1-2]()

## String Resource Organization

### Directory Structure

Localized string resources are organized in language-specific directories under `manager/src/main/res/`. The base strings are stored in `values/strings.xml`, while translated versions reside in directories qualified by ISO 639-1 language codes and optional region codes.

**Natural Language to Code Entity Space Mapping**
```mermaid
graph TB
    subgraph "Natural Language Space"
        UserLocale["User Device Locale<br/>(e.g., zh-rTW, ru, ar)"]
    end

    subgraph "Code Entity Space (Resources)"
        ValuesBase["manager/src/main/res/values/<br/>strings.xml<br/>(Default/English)"]
        ValuesTW["manager/src/main/res/values-zh-rTW/<br/>strings.xml<br/>(Traditional Chinese)"]
        ValuesRU["manager/src/main/res/values-ru/<br/>strings.xml<br/>(Russian)"]
        ValuesAR["manager/src/main/res/values-ar/<br/>strings.xml<br/>(Arabic)"]
        ValuesUntrans["manager/src/main/res/values/<br/>strings_untranslatable.xml"]
    end

    UserLocale -->|"Android Resource Loading"| ValuesBase
    UserLocale -->|"Qualifier Match"| ValuesTW
    UserLocale -->|"Qualifier Match"| ValuesRU
    UserLocale -->|"Qualifier Match"| ValuesAR
    
    ValuesBase ---|"Fallback"| ValuesUntrans
```

**Sources**: [manager/src/main/res/values/strings.xml:1-310](), [manager/src/main/res/values-zh-rTW/strings.xml:1-120](), [manager/src/main/res/values-ru/strings.xml:1-93]()

### Strings and Untranslatable Resources

NPatch distinguishes between translatable UI text and technical strings that must remain constant across all locales (e.g., package names, technical identifiers).

1.  **Translatable Strings**: Located in `strings.xml`. These are categorized by UI screen (Home, Manage, New Patch, Settings).
2.  **Untranslatable Strings**: Defined with `translatable="false"` or placed in `strings_untranslatable.xml`. These include technical terms like "Modern" or "Legacy" pipelines [manager/src/main/res/values/strings.xml:80-81]().

**Key String Categories**:
- **Home Screen**: `home_*` keys (e.g., `home_npatch_version` [manager/src/main/res/values/strings.xml:22]()).
- **Patching Engine**: `patch_*` keys (e.g., `patch_sigbypass` [manager/src/main/res/values/strings.xml:101]()).
- **Management**: `manage_*` keys (e.g., `manage_module_scope` [manager/src/main/res/values/strings.xml:62]()).
- **Settings**: `settings_*` keys (e.g., `settings_keystore` [manager/src/main/res/values/strings.xml:141]()).

**Sources**: [manager/src/main/res/values/strings.xml:80-83](), [manager/src/main/res/values/strings.xml:101-113]()

## Crowdin Integration and Automation

### Crowdin Configuration (`crowdin.yml`)

The `crowdin.yml` file in the project root defines the synchronization logic between the source files and the translation platform.

| Parameter | Configuration |
| :--- | :--- |
| **Source File** | `/manager/src/main/res/values/strings.xml` |
| **Translation Pattern** | `/manager/src/main/res/values-%android_code%/%original_file_name%` |
| **Project ID Env** | `CROWDIN_PROJECT_ID` |
| **API Token Env** | `CROWDIN_API_TOKEN` |
| **Untranslated Logic** | `skip_untranslated_strings: true` |

**Sources**: [crowdin.yml:1-25]()

### GitHub Actions Workflow

The automated sync is managed by the `.github/workflows/crowdin.yml` workflow. It triggers on pushes to the `master` branch that modify the source strings.

**Translation Data Flow**
```mermaid
sequenceDiagram
    participant Dev as "Developer"
    participant GHA as "GitHub Actions (.github/workflows/crowdin.yml)"
    participant CRD as "Crowdin Platform"

    Dev->>GHA: Push to master (strings.xml)
    GHA->>GHA: Checkout Code
    GHA->>CRD: upload_sources (manager/src/main/res/values/strings.xml)
    CRD->>CRD: Process Strings for Translators
    Note over CRD: Translators provide zh, ru, ar, etc.
    CRD-->>GHA: (Manual Dispatch) Download Translations
    GHA->>Dev: Pull Request with Updated strings.xml
```

**Sources**: [.github/workflows/crowdin.yml:1-28]()

## Supported Locales

NPatch supports a wide range of locales. The system uses the `%android_code%` mapping in Crowdin to generate the correct directory names.

### Primary Locales
- **Chinese (Simplified)**: `zh` [manager/src/main/res/values-zh/strings.xml:1]().
- **Chinese (Traditional - Taiwan)**: `zh-rTW` [manager/src/main/res/values-zh-rTW/strings.xml:1]().
- **Chinese (Traditional - Hong Kong)**: `zh-rHK` [manager/src/main/res/values-zh-rHK/strings.xml:1]().
- **Chinese (Traditional - Macau)**: `zh-rMO` [manager/src/main/res/values-zh-rMO/strings.xml:1]().
- **Russian**: `ru` [manager/src/main/res/values-ru/strings.xml:1]().
- **Arabic**: `ar` [manager/src/main/res/values-ar/strings.xml:1]().

### Extended Locales
The system is configured to support many others including:
- **South/Southeast Asian**: `in` (Indonesian) [manager/src/main/res/values-in/strings.xml:1](), `bn` (Bengali), `hi` (Hindi), `th` (Thai), `ur` (Urdu) [manager/src/main/res/values-ur/strings.xml:1]().
- **Middle Eastern**: `fa` (Persian) [manager/src/main/res/values-fa/strings.xml:1](), `iw` (Hebrew), `ku` (Kurdish).
- **European**: `fr` (French) [manager/src/main/res/values-fr/strings.xml:1](), `de` (German), `lt` (Lithuanian), `bg` (Bulgarian), `et` (Estonian), `hr` (Croatian), `sk` (Slovak).
- **Others**: `si` (Sinhala).

**Sources**: [manager/src/main/res/values-in/strings.xml:1](), [manager/src/main/res/values-fa/strings.xml:1](), [manager/src/main/res/values-ur/strings.xml:1](), [manager/src/main/res/values-fr/strings.xml:1]()

## Implementation Details

### Resource Mapping and Placeholders

Strings often contain placeholders for dynamic data injected at runtime, such as version numbers or app names.

| Key | Example (English) | Placeholder Meaning |
| :--- | :--- | :--- |
| `about_view_source_code` | `View source code at %1$s` | Repository URL [manager/src/main/res/values/strings.xml:33]() |
| `manage_module_api_version` | `API %1$d` | Xposed API Level [manager/src/main/res/values/strings.xml:83]() |
| `time_minutes_ago` | `%d minutes ago` | Relative time [manager/src/main/res/values/strings.xml:160]() |

### Signature Bypass Levels (I18n)
The UI provides localized descriptions for the complex signature bypass levels defined in the core.

| Level | Localized Key | Description (English) |
| :--- | :--- | :--- |
| **LV0** | `patch_sigbypasslv0` | None - No processing [manager/src/main/res/values/strings.xml:102-103]() |
| **LV1** | `patch_sigbypasslv1` | Basic - Java IO & Native openat redirection [manager/src/main/res/values/strings.xml:104-105]() |
| **LV2** | `patch_sigbypasslv2` | High - Restore original AppComponentFactory + PM hooks [manager/src/main/res/values/strings.xml:106-107]() |
| **LV3** | `patch_sigbypasslv3` | Extreme - Binder deserialization hooks [manager/src/main/res/values/strings.xml:108-109]() |

**Sources**: [manager/src/main/res/values/strings.xml:102-109](), [manager/src/main/res/values-zh-rTW/strings.xml:102-109]()

---


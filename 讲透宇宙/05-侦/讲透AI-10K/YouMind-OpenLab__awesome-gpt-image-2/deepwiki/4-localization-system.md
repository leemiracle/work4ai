<!-- source: DeepWiki mcp.deepwiki.com · repo YouMind-OpenLab/awesome-gpt-image-2 · page 4 Localization System · fetched 2026-11-19 -->

# Localization System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [scripts/utils/i18n.ts](scripts/utils/i18n.ts)
- [scripts/utils/markdown-generator.ts](scripts/utils/markdown-generator.ts)

</details>



The **Localization System** in `awesome-gpt-image-2` is a robust, automated architecture designed to provide a native experience for a global audience across 16 different languages. The system is driven by a central configuration of supported locales, a comprehensive translation interface, and a generation pipeline that produces localized versions of the repository's documentation.

## Architecture Overview

The localization engine operates by mapping internal locale codes to specific README filenames and external gallery URL prefixes. This ensures that users from different regions can access content in their native language both on GitHub and in the [YouMind Web Gallery](https://youmind.com/gpt-image-2-prompts).

### Key Components

| Component | Responsibility | Code Reference |
| :--- | :--- | :--- |
| **Language Configuration** | Defines the 16 supported languages and their file mappings. | [scripts/utils/markdown-generator.ts:21-38]() |
| **Translation Interface** | A TypeScript interface `Translation` defining ~90 keys for UI text. | [scripts/utils/i18n.ts:1-93]() |
| **Locale Mapping** | Logic to convert locale codes to URL prefixes (e.g., `zh` to `zh-CN`). | [scripts/utils/markdown-generator.ts:48-57]() |
| **README Generation** | The `generateMarkdown` function that assembles localized files. | [scripts/utils/markdown-generator.ts:105-123]() |

### Data Flow and Code Entity Mapping

The following diagram illustrates how the localization data flows from the configuration to the generated output, bridging the gap between natural language requirements and code implementation.

**Localization Data Flow**
```mermaid
graph TD
    subgraph "Natural Language Space"
        User["User (e.g., Japanese Speaker)"]
    end

    subgraph "Code Entity Space"
        Config["SUPPORTED_LANGUAGES (LanguageConfig[])"]
        I18n["Translation Objects (en, zh, ja-JP...)"]
        TFunc["t(key, locale) Function"]
        MDGen["generateMarkdown()"]
        FileOut["README_ja-JP.md"]
    end

    User -- "Requests ja-JP" --> Config
    Config -- "Provides 'ja-JP'" --> TFunc
    I18n -- "Supplies localized strings" --> TFunc
    TFunc -- "Returns '日本語' strings" --> MDGen
    MDGen -- "Writes to filesystem" --> FileOut
```
Sources: [scripts/utils/markdown-generator.ts:21-38](), [scripts/utils/i18n.ts:1-93](), [scripts/utils/markdown-generator.ts:105-123]()

## Language Support and URL Mapping

The system supports a specific set of 16 locales defined in the `SUPPORTED_LANGUAGES` array [scripts/utils/markdown-generator.ts:21-38](). Each entry maps a language code to its display name and target filename.

To maintain consistency with the [youmind.com](https://youmind.com) web gallery, the function `getLocalePrefix()` handles the translation of internal codes to URL segments:
*   **English (`en`)**: Returns an empty string (no prefix).
*   **Simplified Chinese (`zh`)**: Maps to `zh-CN`.
*   **Others**: Codes like `zh-TW` or `ja-JP` remain unchanged.

For details on the URL construction and locale-specific logic, see **[Translation System (i18n.ts)](#4.1)**.

Sources: [scripts/utils/markdown-generator.ts:48-57](), [scripts/utils/markdown-generator.ts:63-67]()

## Automated Content Generation

The localization system is not just about static text; it also manages visual assets and content density per language. 

**Entity Relationship: Locale to Assets**
```mermaid
erDiagram
    LOCALE ||--o{ README_FILE : "generates"
    LOCALE ||--|| COVER_IMAGE : "selects"
    LOCALE ||--o{ TRANSLATION_KEY : "defines"
    
    README_FILE {
        string name "README_{locale}.md"
        int max_prompts "120"
    }
    COVER_IMAGE {
        string path "public/images/gpt-image-2-prompts-cover-{lang}.png"
    }
```

### Localized Assets
The system intelligently selects cover images based on the locale. For instance, `zh` and `zh-TW` use the Chinese cover image, while all other 14 languages default to the English cover [scripts/utils/markdown-generator.ts:179-181]().

### Content Constraints
To prevent README files from becoming excessively large, the `MAX_REGULAR_PROMPTS_TO_DISPLAY` is capped at 120 [scripts/utils/markdown-generator.ts:40-40](). Locales with more prompts will display a "More Prompts" section with a link to the full gallery [scripts/utils/markdown-generator.ts:118-118]().

For details on how the markdown is structured and the navigation badge strip, see **[Localized README Files](#4.2)**.

Sources: [scripts/utils/markdown-generator.ts:179-181](), [scripts/utils/markdown-generator.ts:40-40](), [scripts/utils/markdown-generator.ts:118-118]()

## Child Pages

*   **[Translation System (i18n.ts)](#4.1)**: Deep dive into the `Translation` interface, the `t()` lookup function, and the specific per-locale translation objects.
*   **[Localized README Files](#4.2)**: Technical details on the `generateMarkdown` pipeline, filename conventions, and the language navigation badge system.

---


<!-- source: DeepWiki mcp.deepwiki.com · repo YouMind-OpenLab/awesome-gpt-image-2 · page 7 Glossary · fetched 2026-11-19 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/ISSUE_TEMPLATE/submit-prompt.yml](.github/ISSUE_TEMPLATE/submit-prompt.yml)
- [README.md](README.md)
- [README_ja-JP.md](README_ja-JP.md)
- [README_ko-KR.md](README_ko-KR.md)
- [docs/CONTRIBUTING.md](docs/CONTRIBUTING.md)
- [scripts/utils/cms-client.ts](scripts/utils/cms-client.ts)
- [scripts/utils/i18n.ts](scripts/utils/i18n.ts)
- [scripts/utils/markdown-generator.ts](scripts/utils/markdown-generator.ts)

</details>



This page provides technical definitions for terms, jargon, and domain concepts specific to the `awesome-gpt-image-2` repository. It maps high-level concepts to their underlying implementations in the TypeScript scripts and CMS architecture.

## Domain Terms

### GPT Image 2 (duct-tape)
The internal codename for OpenAI's next-generation image generation model. Key characteristics documented in this repository include pixel-perfect text rendering, cross-image consistency, and "True Art Style Induction" [scripts/utils/i18n.ts:137-142]().

### Featured Prompts
A curated subset of prompts that are highlighted at the top of the README. In the code, these are identified by the `featured` boolean property [scripts/utils/cms-client.ts:124](). They are fetched with a specific sort order: `-featured, sort, -sourcePublishedAt` [scripts/utils/cms-client.ts:166]().

### Raycast Friendly
A designation for prompts that support dynamic arguments using the [Raycast Snippets](https://raycast.com/help/snippets) syntax (e.g., `{argument name="quote"}`). These prompts are identified in the gallery by a specific badge [scripts/utils/i18n.ts:145-149]().

## Code & Implementation Concepts

### Prompt Schema
The data structure representing a single prompt entry. It includes metadata for both the display (title, description) and the generation (content, model, needReferenceImages) [scripts/utils/cms-client.ts:104-133]().

| Field | Type | Description |
| :--- | :--- | :--- |
| `content` | `string` | The raw prompt text used for image generation [scripts/utils/cms-client.ts:109](). |
| `translatedContent` | `string` | The localized version of the prompt content for the current locale [scripts/utils/cms-client.ts:110](). |
| `sourceMedia` | `string[]` | An array of image URLs associated with the prompt [scripts/utils/cms-client.ts:113](). |
| `needReferenceImages` | `boolean` | Flag indicating if the prompt requires a user-provided image input [scripts/utils/cms-client.ts:126](). |

### Category Taxonomy
Prompts are organized into a three-axis taxonomy: `useCases`, `styles`, and `subjects` [scripts/utils/cms-client.ts:129-131](). In the README generation, `use-cases` categories are prioritized to fetch categorized prompts [scripts/utils/cms-client.ts:260-262]().

### Locale Prefix Logic
The system maps internal locale codes (e.g., `zh`, `en`) to URL segments used on the web gallery.
- `en` maps to an empty string (default) [scripts/utils/markdown-generator.ts:49-51]().
- `zh` maps to `zh-CN` [scripts/utils/markdown-generator.ts:52-54]().
- All other codes (e.g., `ja-JP`) remain unchanged [scripts/utils/markdown-generator.ts:56]().

## System Architecture Diagrams

### Data Flow: CMS to Localized READMEs
The following diagram illustrates how the `generate-readme.ts` script (referred to via `generateMarkdown`) transforms CMS data into 16 different localized files.

**README Generation Pipeline**
```mermaid
graph TD
    subgraph "External Data"
        CMS["Payload CMS API"]
    end

    subgraph "Code Entity Space"
        S1["fetchAllPrompts()"]
        S2["generateMarkdown()"]
        S3["t() Function"]
        I18N["i18n.ts (Translation Map)"]
    end

    subgraph "Output Space"
        R1["README.md (English)"]
        R2["README_zh.md (Chinese)"]
        R3["README_ja-JP.md (Japanese)"]
    end

    CMS -- "fetch JSON" --> S1
    S1 -- "Prompt[]" --> S2
    I18N -- "Locale Strings" --> S3
    S3 -- "Interpolated Text" --> S2
    S2 -- "fs.writeFileSync" --> R1
    S2 -- "fs.writeFileSync" --> R2
    S2 -- "fs.writeFileSync" --> R3
```
**Sources:** [scripts/utils/cms-client.ts:251-254](), [scripts/utils/markdown-generator.ts:105-123](), [scripts/utils/i18n.ts:1-93]()

### Code-to-Natural-Language Mapping
This diagram bridges the technical identifiers used in the TypeScript logic with the user-facing concepts in the Markdown output.

**Entity Mapping Diagram**
```mermaid
graph LR
    subgraph "Natural Language Space"
        T1["'Featured Prompts' Section"]
        T2["'All Prompts' Section"]
        T3["Gallery URL"]
    end

    subgraph "Code Entity Space"
        C1["Prompt.featured == true"]
        C2["MAX_REGULAR_PROMPTS_TO_DISPLAY"]
        C3["buildPromptsUrl(locale)"]
        C4["generateLanguageNavigation()"]
    end

    C1 --> T1
    C2 -- "Limits" --> T2
    C3 --> T3
    C4 -- "Renders" --> B["Language Badges"]
```
**Sources:** [scripts/utils/cms-client.ts:191](), [scripts/utils/markdown-generator.ts:40](), [scripts/utils/markdown-generator.ts:63](), [scripts/utils/markdown-generator.ts:150]()

## Script Utilities

### Prompt Cleaning
The function `cleanPromptContent` is used to strip Markdown code block markers (like ` ```json ` or ` ``` `) from the raw prompt text before it is displayed in the README, ensuring a clean copy-paste experience for users [scripts/utils/markdown-generator.ts:79-103]().

### Language Configuration
The `SUPPORTED_LANGUAGES` array defines the mapping between locale codes, native display names, and target filenames [scripts/utils/markdown-generator.ts:21-38]().

| Code | Native Name | Filename |
| :--- | :--- | :--- |
| `en` | English | `README.md` |
| `zh` | 简体中文 | `README_zh.md` |
| `ko-KR` | 한국어 | `README_ko-KR.md` |

**Sources:** [scripts/utils/markdown-generator.ts:21-38](), [scripts/utils/markdown-generator.ts:79-103](), [scripts/utils/cms-client.ts:104-133](), [scripts/utils/i18n.ts:137-149]()
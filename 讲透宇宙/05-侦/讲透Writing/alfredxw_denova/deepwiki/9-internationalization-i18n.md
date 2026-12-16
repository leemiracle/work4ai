<!-- source: DeepWiki mcp.deepwiki.com · repo alfredxw/denova · page 9 Internationalization (i18n) · fetched 2026-11-12 -->

# Internationalization (i18n)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- AGENTS.md
- internal/api/handlers/handler_skills.go
- web/src/components/resource-directory/ResourceDirectory.tsx
- web/src/components/resource-directory/resource-directory.test.tsx
- web/src/components/resource-directory/types.ts
- web/src/features/agents/AgentsView.tsx
- web/src/features/interactive/components/setting-panel/ImagePresetEditor.tsx
- web/src/features/interactive/components/setting-panel/PresetSettingsPanel.tsx
- web/src/features/interactive/components/setting-panel/preset-directory-sections.tsx
- web/src/features/skills/SkillsView.test.tsx
- web/src/features/skills/SkillsView.tsx
- web/src/i18n/locales/en-US.ts
- web/src/i18n/locales/en-US/common.ts
- web/src/i18n/locales/en-US/skills.ts
- web/src/i18n/locales/zh-CN.ts
- web/src/i18n/locales/zh-CN/common.ts
- web/src/i18n/locales/zh-CN/skills.ts
- web/src/lib/api-client/skills.ts

</details>



Denova implements a comprehensive dual-language system supporting **Simplified Chinese (zh-CN)** and **English (en-US)**. The architecture ensures that while the user interface remains accessible to bilingual users, the underlying communication with Large Language Models (LLMs) remains consistent and performant by adhering to an English-only policy for model-visible content.

## System Overview

The i18n system is built upon `react-i18next` and follows a modular structure where locale strings are categorized by feature area. This allows for scalable management of UI text, error messages, and tooltips across the IDE and Interactive modes.

### Key Principles
- **Bilingual UI**: All user-facing elements (buttons, labels, dialogs, errors) must provide both Chinese and English translations [AGENTS.md:20-20]().
- **English-Only Model Space**: All prompts, tool descriptions, and schemas injected into the LLM context must be English-only to optimize token usage and maintain consistency [AGENTS.md:21-21]().
- **Product Neutrality**: Built-in content visible to models must not reference specific brands or competitor products [AGENTS.md:22-22]().

### i18n Data Flow
The following diagram illustrates how locale keys are resolved from the feature modules to the UI components.

**Natural Language to Code Entity Space: UI Localization**
```mermaid
graph TD
    subgraph "Natural Language Space (User View)"
        UI_CN["界面 (中文)"]
        UI_EN["Interface (English)"]
    end

    subgraph "Code Entity Space (Frontend)"
        useTrans["useTranslation() Hook"]
        T_Func["t('key') Function"]
        
        subgraph "Locale Aggregators"
            ZH_Index["zh-CN.ts"]
            EN_Index["en-US.ts"]
        end
        
        subgraph "Feature Modules"
            Common["common.ts"]
            Skills["skills.ts"]
            Agents["agents.ts"]
        end
    end

    useTrans --> T_Func
    T_Func --> ZH_Index
    T_Func --> EN_Index
    
    ZH_Index --> Common
    ZH_Index --> Skills
    EN_Index --> Common
    EN_Index --> Skills
    
    Common -.-> UI_CN
    Common -.-> UI_EN
```
**Sources:** [web/src/i18n/locales/zh-CN.ts:1-47](), [web/src/i18n/locales/en-US.ts:1-47](), [web/src/features/agents/AgentsView.tsx:31-31]()

## Language Policy & Validation

To maintain code quality and ensure no user-facing strings are missed during development, Denova employs strict validation rules and a specific policy regarding LLM interactions.

### Model-Visible Content Policy
As defined in the project conventions, all content that the LLM "sees" must be in English. This includes:
- System prompts and context fragments [AGENTS.md:21-21]().
- Tool definitions and parameter descriptions [AGENTS.md:21-21]().
- Feedback from tool executions [AGENTS.md:21-21]().

This policy ensures that the model's reasoning remains stable across different UI language settings and prevents "bilingual pollution" in the context window, which can degrade performance [AGENTS.md:23-23]().

### Validation Tooling
The project includes automated checks to ensure parity between `zh-CN` and `en-US` locale files.
- **`pnpm check:i18n`**: A validation script that identifies missing keys in either language or orphaned keys that are no longer used in the codebase.
- **Frontend Errors**: Error messages are managed via `message` or `error` enums to ensure they are correctly localized before being displayed to the user [AGENTS.md:45-45]().

For details on running these checks and the specific rules for model prompts, see [i18n Validation & Language Policy](#9.2).

## Locale Organization

Locales are not stored in a single monolithic file. Instead, they are broken down into feature-specific modules (e.g., `chat.ts`, `editor.ts`, `skills.ts`) and aggregated in main entry points.

### File Structure
| Path | Description |
|:---|:---|
| `web/src/i18n/locales/zh-CN.ts` | Aggregator for all Chinese translations [web/src/i18n/locales/zh-CN.ts:48-96](). |
| `web/src/i18n/locales/en-US.ts` | Aggregator for all English translations [web/src/i18n/locales/en-US.ts:48-96](). |
| `web/src/i18n/locales/[lang]/common.ts` | Shared strings like "Save", "Cancel", "Loading" [web/src/i18n/locales/en-US/common.ts:1-59](). |
| `web/src/i18n/locales/[lang]/[feature].ts` | Feature-specific strings (e.g., `skills.ts` for the Skills system) [web/src/i18n/locales/en-US/skills.ts:1-107](). |

### Key Structure Example
Keys follow a dot-notation based on their feature module:
- `common.save`: Used for generic save buttons [web/src/i18n/locales/en-US/common.ts:21-21]().
- `skills.create.title`: Used in the Skill creation dialog [web/src/i18n/locales/en-US/skills.ts:13-13]().

**Natural Language to Code Entity Space: Resource Directory Localization**
```mermaid
graph LR
    subgraph "UI Component"
        RD["ResourceDirectory.tsx"]
    end

    subgraph "i18n Keys"
        K_Empty["'common.searchNoResults'"]
        K_Expand["'common.expandAll'"]
    end

    subgraph "Locale Files"
        ZH_C["zh-CN/common.ts"]
        EN_C["en-US/common.ts"]
    end

    RD -- "t('common.searchNoResults')" --> K_Empty
    K_Empty -- "无匹配结果" --> ZH_C
    K_Empty -- "No matching results" --> EN_C
```
**Sources:** [web/src/components/resource-directory/ResourceDirectory.tsx:158-158](), [web/src/i18n/locales/zh-CN/common.ts:39-39](), [web/src/i18n/locales/en-US/common.ts:39-39]()

For details on how to add new keys or organize feature modules, see [Locale Files & Key Organization](#9.1).

## Child Pages
- [Locale Files & Key Organization](#9.1)
- [i18n Validation & Language Policy](#9.2)

**Sources:**
- [AGENTS.md:20-23]() (Language Policy)
- [AGENTS.md:45-45]() (Frontend error localization)
- [web/src/i18n/locales/zh-CN.ts:1-98]() (Chinese Aggregator)
- [web/src/i18n/locales/en-US.ts:1-98]() (English Aggregator)
- [web/src/i18n/locales/en-US/common.ts:1-61]() (Common Strings)
- [web/src/i18n/locales/en-US/skills.ts:1-109]() (Feature Strings)
- [web/src/components/resource-directory/ResourceDirectory.tsx:79-84]() (i18next usage)

---


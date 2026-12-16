<!-- source: DeepWiki mcp.deepwiki.com · repo Acly/krita-ai-diffusion · page 10 Localization System · fetched 2026-11-19 -->

# Localization System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CONTRIBUTING.md](CONTRIBUTING.md)
- [ai_diffusion/__init__.py](ai_diffusion/__init__.py)
- [ai_diffusion/backend/server.py](ai_diffusion/backend/server.py)
- [ai_diffusion/language/es-ca.json](ai_diffusion/language/es-ca.json)
- [ai_diffusion/language/es.json](ai_diffusion/language/es.json)
- [ai_diffusion/language/fr.json](ai_diffusion/language/fr.json)
- [ai_diffusion/language/id.json](ai_diffusion/language/id.json)
- [ai_diffusion/language/it.json](ai_diffusion/language/it.json)
- [ai_diffusion/language/ja.json](ai_diffusion/language/ja.json)
- [ai_diffusion/language/ko.json](ai_diffusion/language/ko.json)
- [ai_diffusion/language/new_language.json.template](ai_diffusion/language/new_language.json.template)
- [ai_diffusion/language/pt-br.json](ai_diffusion/language/pt-br.json)
- [ai_diffusion/language/ru.json](ai_diffusion/language/ru.json)
- [ai_diffusion/language/th.json](ai_diffusion/language/th.json)
- [ai_diffusion/language/tr.json](ai_diffusion/language/tr.json)
- [ai_diffusion/language/zh-cn.json](ai_diffusion/language/zh-cn.json)
- [ai_diffusion/language/zh-tw.json](ai_diffusion/language/zh-tw.json)
- [ai_diffusion/localization.py](ai_diffusion/localization.py)
- [pyproject.toml](pyproject.toml)
- [requirements.txt](requirements.txt)
- [scripts/images.py](scripts/images.py)
- [scripts/package.py](scripts/package.py)
- [scripts/translation.py](scripts/translation.py)

</details>



The localization system enables multilingual support through JSON-based translation files located in `ai_diffusion/language/`. Each supported language has a corresponding `.json` file containing key-value mappings from English source strings to translated text. The system uses English strings as lookup keys throughout the codebase, with translations resolved at runtime based on user language preference.

For information about the main UI system that consumes these translations, see [User Interface System](#5).

## Language File Structure

### Directory Layout

All translation files reside in `ai_diffusion/language/` [ai_diffusion/language/ja.json:1-4](). The plugin includes support for Japanese, Simplified Chinese, Traditional Chinese, Spanish, Russian, Portuguese (Brazil), Korean, Turkish, French, Thai, and Italian.

**Language File Organization**
```mermaid
graph TD
    ROOT["ai_diffusion/language/"]
    
    JA["ja.json<br/>(Japanese)"]
    ES["es.json<br/>(Spanish)"]
    RU["ru.json<br/>(Russian)"]
    ZH_CN["zh-cn.json<br/>(Simplified Chinese)"]
    ZH_TW["zh-tw.json<br/>(Traditional Chinese)"]
    PT_BR["pt-br.json<br/>(Portuguese Brazil)"]
    KO["ko.json<br/>(Korean)"]
    TR["tr.json<br/>(Turkish)"]
    FR["fr.json<br/>(French)"]
    TH["th.json<br/>(Thai)"]
    IT["it.json<br/>(Italian)"]
    TEMPLATE["new_language.json.template"]
    
    ROOT --> JA
    ROOT --> ES
    ROOT --> RU
    ROOT --> ZH_CN
    ROOT --> ZH_TW
    ROOT --> PT_BR
    ROOT --> KO
    ROOT --> TR
    ROOT --> FR
    ROOT --> TH
    ROOT --> IT
    ROOT --> TEMPLATE
```

**Sources:** [ai_diffusion/language/ja.json:1-4](), [ai_diffusion/language/es.json:1-4](), [ai_diffusion/language/zh-cn.json:1-4](), [ai_diffusion/language/zh-tw.json:1-4](), [ai_diffusion/language/pt-br.json:1-4](), [ai_diffusion/language/ko.json:1-4](), [ai_diffusion/language/tr.json:1-4](), [ai_diffusion/language/ru.json:1-4](), [ai_diffusion/language/it.json:1-4](), [ai_diffusion/language/new_language.json.template:1-4]()

### JSON Schema

Each language file conforms to a three-field schema defined in the template [ai_diffusion/language/new_language.json.template:1-5]():

| Field | Type | Description | Example |
|-------|------|-------------|---------|
| `id` | string | ISO 639-1 language code, optionally with region | `"ja"`, `"zh-cn"`, `"pt-br"` |
| `name` | string | Native language name for display in UI | `"日本語"`, `"简体中文"`, `"Español"` |
| `translations` | object | Map of English keys to translated strings | `{"Generate": "生成", "Apply": "適用"}` |

**Sources:** [ai_diffusion/language/ja.json:1-4](), [ai_diffusion/language/zh-cn.json:1-4](), [ai_diffusion/language/es.json:1-4](), [ai_diffusion/language/new_language.json.template:1-5]()

## Tooling and Workflow

The system includes automation scripts to manage the extraction and synchronization of translatable strings.

### String Extraction (`scripts/translation.py`)

The `scripts/translation.py` tool is responsible for maintaining the integrity of language files. It is invoked during the build process by `scripts/package.py` [scripts/package.py:75-77]().

1.  **`update_template()`**: Scans the Python source code for translatable strings (typically wrapped in `i18n()` or `translate()` calls) and updates `new_language.json.template` with new keys, setting their values to `null`.
2.  **`update_all()`**: Synchronizes all existing `.json` files in the `language/` directory with the latest template. It adds missing keys (as `null`) and removes keys that no longer exist in the source code.

### Build Integration

Localization updates are a mandatory part of the plugin packaging lifecycle. The `precheck()` function in the package script ensures that the template and all language files are up-to-date before a release is created [scripts/package.py:75-83]().

**Sources:** [scripts/package.py:16-17](), [scripts/package.py:75-83](), [scripts/package.py:128-130]()

## Translation Key Patterns and Interpolation

### Key Naming Conventions

English source strings serve as lookup keys. The system uses natural language phrases rather than symbolic identifiers to ensure the code remains readable.

**Common Patterns:**
- **Action Verbs**: `"Generate"`, `"Apply"`, `"Cancel"` [ai_diffusion/language/ja.json:29-42]().
- **UI States**: `"Connected to server at {url}"` [ai_diffusion/language/zh-cn.json:59]().
- **Hardware Info**: `"GPU high (more than 12GB)"` [ai_diffusion/language/ko.json:124]().

### Parameter Interpolation

Many translation strings support runtime parameter substitution using brace syntax `{parameter}`. The `localization.py` module handles the replacement of these tokens with dynamic values [ai_diffusion/localization.py:1-50]().

| Example Key | Example Value (Japanese) |
|-------------|-------------------------|
| `"Connected to server at {url}"` | `"{url} サーバーに接続しました"` |
| `"Could not find LoRA '{lora}'"` | `"LoRA {lora} が見つかりませんでした"` |

**Sources:** [ai_diffusion/language/ja.json:66](), [ai_diffusion/language/ja.json:83](), [ai_diffusion/localization.py:1-50]()

## Implementation and Data Flow

The localization logic is centralized in `ai_diffusion/localization.py`.

### System Architecture

The following diagram maps the logical translation process to the internal code entities.

**Localization Data Flow**
```mermaid
graph TD
    subgraph "Code Entity Space"
        TRANS_PY["scripts/translation.py"]
        PACK_PY["scripts/package.py"]
        LOC_MOD["ai_diffusion/localization.py"]
        I18N_FUNC["translate() / i18n()"]
    end

    subgraph "Natural Language Space"
        SRC_CODE["Python Source Strings"]
        JSON_FILES["ai_diffusion/language/*.json"]
        UI_DISPLAY["Rendered UI Text"]
    end

    SRC_CODE -- "Extracted by" --> TRANS_PY
    TRANS_PY -- "Updates" --> JSON_FILES
    PACK_PY -- "Calls precheck()" --> TRANS_PY
    
    JSON_FILES -- "Loaded by" --> LOC_MOD
    I18N_FUNC -- "Requests Key" --> LOC_MOD
    LOC_MOD -- "Returns Value" --> UI_DISPLAY
```

**Sources:** [scripts/package.py:75-77](), [ai_diffusion/localization.py:1-50](), [scripts/translation.py:1-20]()

### Runtime Resolution

At runtime, the plugin determines the active language (usually from Krita's settings or a plugin-specific override). The `localization.py` module loads the corresponding JSON and provides a global lookup function.

**Translation Sequence**
```mermaid
sequenceDiagram
    participant UI as QWidget
    participant LOC as ai_diffusion/localization.py
    participant JSON as ja.json

    UI->>LOC: translate("Add Region")
    Note right of LOC: Check if ja.json is cached
    alt Not Cached
        LOC->>JSON: Read file
        JSON-->>LOC: Return dict
    end
    LOC->>LOC: lookup["Add Region"]
    LOC-->>UI: "領域を追加"
```

**Sources:** [ai_diffusion/localization.py:1-50](), [ai_diffusion/language/ja.json:22]()

## Language Coverage

The plugin maintains high coverage for major languages. Below is a summary of the primary translation files.

| Language | ID | Source File |
|----------|----|-------------|
| Japanese | `ja` | [ai_diffusion/language/ja.json]() |
| Simplified Chinese | `zh-cn` | [ai_diffusion/language/zh-cn.json]() |
| Traditional Chinese | `zh-tw` | [ai_diffusion/language/zh-tw.json]() |
| Russian | `ru` | [ai_diffusion/language/ru.json]() |
| Spanish | `es` | [ai_diffusion/language/es.json]() |
| Italian | `it` | [ai_diffusion/language/it.json]() |
| Portuguese (BR) | `pt-br` | [ai_diffusion/language/pt-br.json]() |
| Korean | `ko` | [ai_diffusion/language/ko.json]() |
| Turkish | `tr` | [ai_diffusion/language/tr.json]() |

**Sources:** [ai_diffusion/language/ja.json:1-4](), [ai_diffusion/language/zh-cn.json:1-4](), [ai_diffusion/language/ru.json:1-4](), [ai_diffusion/language/es.json:1-4](), [ai_diffusion/language/it.json:1-4](), [ai_diffusion/language/pt-br.json:1-4](), [ai_diffusion/language/ko.json:1-4](), [ai_diffusion/language/tr.json:1-4]()

---


<!-- source: DeepWiki mcp.deepwiki.com · repo Huanshere/VideoLingo · page 11 Internationalization · fetched 2026-11-17 -->

# Internationalization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [core/__init__.py](core/__init__.py)
- [core/utils/__init__.py](core/utils/__init__.py)
- [translations/en.json](translations/en.json)
- [translations/es.json](translations/es.json)
- [translations/fr.json](translations/fr.json)
- [translations/ja.json](translations/ja.json)
- [translations/ru.json](translations/ru.json)
- [translations/translations.py](translations/translations.py)
- [translations/zh-CN.json](translations/zh-CN.json)
- [translations/zh-HK.json](translations/zh-HK.json)

</details>



This document details the internationalization (i18n) system in VideoLingo, which enables the application to present its user interface in multiple languages. The system handles translation loading, automatic language detection, session management, and integration with UI components.

## Supported Languages

VideoLingo currently supports the following languages:

| Display Name | Language Code | File |
|--------------|--------------|------|
| 🇬🇧 English | en | `en.json` |
| 🇨🇳 简体中文 (Simplified Chinese) | zh-CN | `zh-CN.json` |
| 🇭🇰 繁體中文 (Traditional Chinese) | zh-HK | `zh-HK.json` |
| 🇯🇵 日本語 (Japanese) | ja | `ja.json` |
| 🇪🇸 Español (Spanish) | es | `es.json` |
| 🇷🇺 Русский (Russian) | ru | `ru.json` |
| 🇫🇷 Français (French) | fr | `fr.json` |

Sources: [translations/translations.py:3-11]()

## Translation System Architecture

The internationalization system follows a key-based translation approach where UI strings serve as keys to look up translations in language-specific JSON files.

### Translation Workflow

The following diagram illustrates how text in the UI is translated based on the active language:

```mermaid
graph TB
    subgraph "Natural Language Space"
        UserText["Translated UI Text"]
    end

    subgraph "Code Entity Space"
        UICode["UI Code (st.py / sidebar_setting.py)"]
        TranslateFunc["translate(key) in translations.py"]
        GetLang["get_current_language()"]
        LoadFunc["load_translations(language)"]
        TranslationFile[("JSON Files in translations/")]
    end
    
    UICode -->|"Calls"| TranslateFunc
    TranslateFunc --> GetLang
    TranslateFunc -->|"Calls"| LoadFunc
    LoadFunc -->|"Reads"| TranslationFile
    TranslationFile -->|"Returns dict"| LoadFunc
    LoadFunc -->|"Returns string"| TranslateFunc
    TranslateFunc -->|"Returns translated text"| UICode
    UICode -->|"Renders"| UserText
```

Sources: [translations/translations.py:101-117]()

### Language Resolution Logic

The system resolves the current language using a prioritized hierarchy:
1.  **Streamlit Session State:** Checks `st.session_state["_display_language"]` [translations/translations.py:53-54]().
2.  **URL Query Parameters:** Checks `?lang=` parameter [translations/translations.py:56-61]().
3.  **Browser Headers:** Parses the `Accept-Language` header [translations/translations.py:63]().
4.  **Configuration File:** Loads the `display_language` key from `config.yaml` [translations/translations.py:40-46]().
5.  **Default:** Falls back to English (`en`) [translations/translations.py:68-69]().

```mermaid
graph TD
    subgraph "Natural Language Space"
        LangSelect["Sidebar Language Dropdown"]
        Browser["Browser Settings"]
    end

    subgraph "Code Entity Space"
        ST_Session["st.session_state['_display_language']"]
        ConfigYAML[("config.yaml: display_language")]
        TransPy["translations.py: get_current_language()"]
        ConfigUtils["config_utils.py: load_key/update_key"]
    end
    
    LangSelect -->|"update_key()"| ConfigUtils
    ConfigUtils -->|"Writes"| ConfigYAML
    Browser -->|"Accept-Language"| TransPy
    TransPy --> ST_Session
    TransPy -->|"load_key()"| ConfigUtils
    ConfigUtils -->|"Reads"| ConfigYAML
```

Sources: [translations/translations.py:40-69](), [core/utils/config_utils.py:5-5]()

## Implementation Details

### Translation Files Structure

Translation files are JSON documents stored in the `translations/` directory. The English string is typically used as the primary key.

**Example from English (`en.json`):**
[translations/en.json:1-6]()
```json
{
    "a. Download or Upload Video": "a. Download or Upload Video",
    "Delete and Reselect": "Delete and Reselect",
    "Download Video": "Download Video"
}
```

**Example from Japanese (`ja.json`):**
[translations/ja.json:1-6]()
```json
{
    "a. Download or Upload Video": "a. 動画のダウンロードまたはアップロード",
    "Delete and Reselect": "削除して再選択",
    "Download Video": "動画をダウンロード"
}
```

### Key Functions

| Function | Purpose | File:Lines |
|----------|---------|------------|
| `translate(key)` | The primary entry point for fetching a translated string. | [translations/translations.py:106-117]() |
| `load_translations(language)` | Opens and parses the specific JSON file. | [translations/translations.py:101-103]() |
| `get_current_language()` | Implements the resolution hierarchy described above. | [translations/translations.py:68-69]() |
| `set_display_language(language)` | Updates session state, URL params, and `config.yaml`. | [translations/translations.py:83-98]() |
| `normalize_language_code(language)` | Maps variants (e.g., `zh-tw`) to supported codes (`zh-HK`). | [translations/translations.py:16-29]() |

## Integration with UI Components

The `translate()` function is used throughout the codebase to ensure the UI remains localized.

*   **Streamlit UI (`st.py`):** Used for section headers and progress messages [translations/en.json:46-61]().
*   **Sidebar Settings (`sidebar_setting.py`):** Used for LLM, Subtitle, and Dubbing configuration labels [translations/en.json:10-27]().
*   **Installation Script (`install.py`):** Provides localized terminal feedback during setup [translations/en.json:83-104]().

Sources: [translations/translations.py:106-117](), [translations/en.json:45-104]()

## Adding New Languages

To add support for a new language:

1.  **Create JSON:** Add a new file in `translations/` (e.g., `de.json`).
2.  **Translate:** Copy all keys from `en.json` and provide translations.
3.  **Register:** Update `DISPLAY_LANGUAGES` in `translations/translations.py`:
    ```python
    DISPLAY_LANGUAGES = {
        "🇬🇧 English": "en",
        # ... existing languages
        "🇩🇪 Deutsch": "de",
    }
    ```
    Sources: [translations/translations.py:3-11]()

## Error Handling and Fallbacks

*   **Missing Key:** If a key is not found in the target JSON, `translate()` returns the original key and prints a warning to the console [translations/translations.py:111-114]().
*   **File Error:** If the translation file cannot be loaded, the system catches the exception and returns the original key as a fallback [translations/translations.py:115-117]().

Sources: [translations/translations.py:106-117]()

---


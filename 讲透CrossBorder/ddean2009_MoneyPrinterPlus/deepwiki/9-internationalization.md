<!-- source: DeepWiki mcp.deepwiki.com · repo ddean2009/MoneyPrinterPlus · page 9 Internationalization · fetched 2026-11-17 -->

# Internationalization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [const/video_const.py](const/video_const.py)
- [locales/zh-CN.json](locales/zh-CN.json)
- [pages/common.py](pages/common.py)
- [services/audio/__init__.py](services/audio/__init__.py)
- [services/llm/__init__.py](services/llm/__init__.py)

</details>



This document explains how MoneyPrinterPlus supports multiple languages through its internationalization (i18n) system. The system allows users to switch between different languages in the user interface, making the application accessible to a global audience.

Sources: [locales/zh-CN.json:1-158](), [pages/common.py:34-52]()

## System Architecture

The internationalization system in MoneyPrinterPlus follows a key-value translation approach where UI strings are stored in locale-specific JSON files and accessed through a translation utility function.

### Translation Flow

```mermaid
flowchart LR
    subgraph "Code"
        A["UI Components"] -->|"tr('key')"| B["tr() Function"]
    end
    subgraph "Translation System"
        B -->|"Look up key"| C["Locale Files"]
        C -->|"Return translation"| B
    end
    B -->|"Return translated string"| A
    D["User Settings"] -->|"Set locale"| B
```

Sources: [pages/common.py:34](), [pages/common.py:48-52]()

### System Components

The internationalization system consists of three main components:

| Component | Description | Implementation |
|-----------|-------------|----------------|
| Translation Utility | The central function that handles translation lookups | `tr()` function in `tools.tr_utils` module |
| Locale Files | JSON files containing translations for different languages | Files in the `locales/` directory (e.g., `zh-CN.json`) |
| UI Integration | UI components that use the translation function | All Streamlit UI elements that display text |

Sources: [locales/zh-CN.json:1-158](), [pages/common.py:34]()

## Translation Storage

Translations are stored in JSON files in the `locales/` directory, with each file named according to the language/locale code it represents. For example:

- `zh-CN.json` - Simplified Chinese translations

Each locale file contains key-value pairs where:
- Keys are English strings used as identifiers
- Values are the translated strings in the target language

Here's a sample from the Chinese locale file:

```json
{
  "Base Config": "基本配置",
  "Generate Video": "AI视频",
  "Mix Video": "混剪视频",
  "Language": "界面语言",
  "Resource Provider": "资源库"
}
```

The locale files provide translations for all UI elements including:
- Navigation items
- Form labels and buttons
- Error messages and notifications
- Configuration options and descriptions

Sources: [locales/zh-CN.json:1-158]()

## Integration with UI Components

```mermaid
flowchart TD
    subgraph "UI Layer"
        A["Streamlit UI"] -->|"Renders"| B["UI Components"]
        B -->|"Uses"| C["tr() Function"]
    end
    
    subgraph "Translation Layer"
        C -->|"Loads from"| D["Locale Files"]
        D -->|"Contains"| E["zh-CN.json"]
        D -->|"May contain"| F["Other locale files"]
    end
    
    G["User Settings"] -->|"Configures"| H["Selected Locale"]
    H -->|"Determines"| C
```

In the codebase, the `tr()` function is used to translate UI text throughout the application. The function is particularly visible in the sidebar navigation setup:

```python
# Example from pages/common.py
st.sidebar.page_link("gui.py", label=tr("Base Config"))
st.sidebar.page_link("pages/01_auto_video.py", label=tr("Generate Video"))
st.sidebar.page_link("pages/02_mix_video.py", label=tr("Mix Video"))
st.sidebar.page_link("pages/02_merge_video.py", label=tr("Merge Video"))
st.sidebar.page_link("pages/03_auto_publish.py", label=tr("Video Auto Publish"))
```

Sources: [pages/common.py:48-52]()

## Language Configuration

Users can change the interface language through the application's configuration settings:

```mermaid
flowchart LR
    A["User"] -->|"Accesses"| B["Base Config Page"]
    B -->|"Contains"| C["Language Dropdown"]
    C -->|"Sets"| D["Current Locale"]
    D -->|"Affects"| E["All UI Text"]
```

Based on the translation file, the language selection option appears as:

```
"Language": "界面语言"
```

This indicates that there is a language selection option in the configuration UI that allows users to switch between available languages.

Sources: [locales/zh-CN.json:6]()

## Translation Coverage

The internationalization system in MoneyPrinterPlus provides translations for a wide range of UI elements:

| Category | Examples | File Reference |
|----------|----------|----------------|
| Navigation | Base Config, Generate Video, Mix Video | [locales/zh-CN.json:2-4]() |
| Configuration | Language, Resource Provider, API Keys | [locales/zh-CN.json:6-16]() |
| Audio Settings | Remote/Local Audio Provider, TTS Settings | [locales/zh-CN.json:18-37]() |
| Video Generation | Subject, Content, Keywords | [locales/zh-CN.json:38-47]() |
| Video Sources | Resource selection | [locales/zh-CN.json:48-49]() |
| Video Captioning | Audio language, voice, speed | [locales/zh-CN.json:51-71]() |
| Subtitles | Font, size, position, color | [locales/zh-CN.json:72-80]() |
| Video Configuration | Layout, FPS, size, effects | [locales/zh-CN.json:82-93]() |
| Process Messages | Generation progress notifications | [locales/zh-CN.json:95-103]() |
| Publishing | Site configuration, upload settings | [locales/zh-CN.json:121-157]() |

Sources: [locales/zh-CN.json:1-158]()

## Adding New Translations

Developers can add support for new languages by following this workflow:

```mermaid
flowchart TD
    A["Create new locale file"] -->|"e.g., fr-FR.json"| B["Place in locales/ directory"]
    C["Copy structure from existing locale"] -->|"e.g., zh-CN.json"| A
    A -->|"Translate all values"| D["Complete translation file"]
    D -->|"Update"| E["Language selection UI"]
    E -->|"Makes available"| F["New language option"]
```

Steps for adding a new language:

1. Create a new JSON file in the `locales/` directory named according to the language code (e.g., `en-US.json`, `fr-FR.json`)
2. Copy the structure from the existing `zh-CN.json` file
3. Translate all values to the target language
4. Ensure the language selection UI includes the new language option

Sources: [locales/zh-CN.json:1-158]()

## Best Practices for Developers

When developing new features for MoneyPrinterPlus, follow these internationalization best practices:

1. **Always use the translation function**: Wrap all user-facing strings with the `tr()` function
   ```python
   # Correct
   st.button(tr("Generate Video"))
   
   # Incorrect
   st.button("Generate Video")
   ```

2. **Add new strings to all locale files**: When adding new UI text, update all language files with the appropriate translations

3. **Use meaningful keys**: Choose clear, descriptive keys that indicate the purpose of the text

4. **Maintain consistent formatting**: Preserve any formatting placeholders in translations

5. **Test with different languages**: Verify that UI layouts work well with different language text lengths

Sources: [pages/common.py:48-52]()

## Related Systems

For information about the user interface that incorporates these translations, see [User Interface](#5).

---


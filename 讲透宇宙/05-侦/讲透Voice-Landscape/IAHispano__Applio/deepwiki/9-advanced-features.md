<!-- source: DeepWiki mcp.deepwiki.com · repo IAHispano/Applio · page 9 Advanced Features · fetched 2026-12-09 -->

# Advanced Features

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [assets/i18n/i18n.py](assets/i18n/i18n.py)
- [assets/themes/Applio.py](assets/themes/Applio.py)
- [assets/themes/loadThemes.py](assets/themes/loadThemes.py)
- [assets/themes/theme_list.json](assets/themes/theme_list.json)
- [assets/version_checker.py](assets/version_checker.py)
- [tabs/plugins/plugins.py](tabs/plugins/plugins.py)
- [tabs/plugins/plugins_core.py](tabs/plugins/plugins_core.py)
- [tabs/settings/sections/model_author.py](tabs/settings/sections/model_author.py)
- [tabs/settings/sections/precision.py](tabs/settings/sections/precision.py)
- [tabs/settings/sections/themes.py](tabs/settings/sections/themes.py)
- [tabs/voice_blender/voice_blender.py](tabs/voice_blender/voice_blender.py)

</details>



## Purpose and Scope

This document covers Applio's advanced extensibility and customization features, including the plugin system, internationalization support, theme customization, and specialized settings management. These features allow users to extend Applio's functionality, adapt it to different languages, and customize the user interface appearance.

For details on extending the system, see [Plugin System](#9.1). For localization details, see [Internationalization](#9.2). For UI customization, see [Theme Customization](#9.3).

## Advanced Features Architecture

The advanced features system in Applio is built around three core extensibility mechanisms: plugins, internationalization, and themes. These systems work together to provide a flexible and customizable user experience.

```mermaid
graph TB
    subgraph "Configuration Layer"
        ConfigJSON["assets/config.json"]
    end
    
    subgraph "Plugin System"
        PluginsCore["tabs/plugins/plugins_core.py"]
        PluginsTab["tabs/plugins/plugins.py"]
        InstalledPlugins["tabs/plugins/installed/"]
        PluginDropbox["Plugin Installation Interface"]
    end
    
    subgraph "Internationalization System"
        I18nCore["assets/i18n/i18n.py"]
        I18nAuto["I18nAuto Class"]
        LanguageFiles["assets/i18n/languages/"]
        LocaleDetection["Locale Detection"]
    end
    
    subgraph "Theme System"
        ThemeLoader["assets/themes/loadThemes.py"]
        ThemeFiles["assets/themes/*.py"]
        ThemeList["assets/themes/theme_list.json"]
        ThemeSelector["tabs/settings/sections/themes.py"]
    end
    
    subgraph "Version Management"
        VersionChecker["assets/version_checker.py"]
        GithubAPI["GitHub API Integration"]
    end
    
    subgraph "Application Layer"
        WebUI["Web Interface"]
        Settings["Settings Tab"]
        RestartFunction["restart_applio()"]
    end
    
    ConfigJSON --> PluginsCore
    ConfigJSON --> I18nCore
    ConfigJSON --> ThemeLoader
    
    PluginsCore --> InstalledPlugins
    PluginsCore --> RestartFunction
    PluginDropbox --> PluginsCore
    PluginsTab --> PluginsCore
    
    I18nCore --> LanguageFiles
    I18nCore --> LocaleDetection
    I18nAuto --> I18nCore
    
    ThemeLoader --> ThemeFiles
    ThemeLoader --> ThemeList
    ThemeSelector --> ThemeLoader
    
    VersionChecker --> GithubAPI
    VersionChecker --> ConfigJSON
    
    PluginsTab --> WebUI
    I18nAuto --> WebUI
    ThemeLoader --> WebUI
    Settings --> ThemeSelector
```

**Advanced Features Architecture Overview**
*Relationship between plugin system, internationalization, theme management, and configuration*

Sources: [tabs/plugins/plugins_core.py:1-134](), [assets/i18n/i18n.py:1-52](), [assets/themes/loadThemes.py:1-115](), [assets/version_checker.py:1-57]()

## Plugin System

The plugin system allows users to extend Applio's functionality by installing custom plugins as ZIP files. Plugins can add new tabs and dependencies to the application.

### Plugin Lifecycle
The `save_plugin_dropbox` function handles the installation lifecycle [tabs/plugins/plugins_core.py:40-96](). When a user uploads a plugin, the system extracts it to the `installed/` directory, checks for a `requirements.txt` to install dependencies via `pip`, and updates the registry in `assets/config.json`.

| Component | Role | Code Reference |
|-----------|------|----------------|
| `plugins_core.py` | Installation logic & dependency management | [tabs/plugins/plugins_core.py:1-134]() |
| `plugins.py` | UI Tab generation and plugin discovery | [tabs/plugins/plugins.py:1-34]() |
| `installed/` | Storage for extracted plugin code | [tabs/plugins/plugins_core.py:16-18]() |

For detailed technical implementation, see [Plugin System](#9.1).

Sources: [tabs/plugins/plugins_core.py:40-134](), [tabs/plugins/plugins.py:29-34]()

## Internationalization (i18n)

Applio supports multi-language localization through the `I18nAuto` class, which manages translation lookups from JSON files located in `assets/i18n/languages/`.

```mermaid
graph LR
    subgraph "Detection Logic"
        C["config.json"] -->|lang.override| O{Override?}
        O -->|False| D["getdefaultlocale()"]
        O -->|True| S["lang.selected_lang"]
    end
    
    subgraph "Translation Mapping"
        D --> M["I18nAuto.language_map"]
        S --> M
        M -->|key lookup| R["Translated String"]
    end
    
    subgraph "Code Entities"
        I18nClass["class I18nAuto"]
        LoadMethod["_load_language_list()"]
    end
```

**Internationalization Data Flow**
*How system locales or manual overrides lead to localized UI strings*

The system defaults to `en_US` if a matching language file is not found [assets/i18n/i18n.py:30](). It uses a callable pattern `i18n("key")` for convenient translation throughout the UI [assets/i18n/i18n.py:51-52]().

For the full list of supported languages and file structure, see [Internationalization](#9.2).

Sources: [assets/i18n/i18n.py:10-52]()

## Theme Customization

The theme system allows users to change the look and feel of the Gradio interface. It supports both local Python theme classes (like the default `Applio` class) and remote themes from the Gradio theme gallery.

### Theme Management Functions
The `loadThemes.py` module handles the logic for theme discovery and selection:
- `get_theme_list()`: Combines local `.py` files in the themes folder with external IDs from `theme_list.json` [assets/themes/loadThemes.py:34-51]().
- `select_theme(name)`: Updates `assets/config.json` with the chosen theme's class and file path [assets/themes/loadThemes.py:54-79]().
- `load_theme()`: Dynamically imports the selected theme module at startup [assets/themes/loadThemes.py:81-102]().

For instructions on creating custom themes, see [Theme Customization](#9.3).

Sources: [assets/themes/loadThemes.py:1-115](), [assets/themes/Applio.py:11-42](), [tabs/settings/sections/themes.py:14-30]()

## Specialized Settings

Applio provides granular control over several advanced system parameters through the Settings tab:

### Precision Settings
Users can toggle between `fp32`, `fp16`, and `bf16` precision for training and inference [tabs/settings/sections/precision.py:41-47](). These values are persisted in `assets/config.json` via the `set_precision` function [tabs/settings/sections/precision.py:14-28]().

### Model Metadata
The system allows users to set a default `model_author` which is embedded into the metadata of exported models [tabs/settings/sections/model_author.py:14-28]().

### Version Checker
Applio includes an automated version comparison tool [assets/version_checker.py:38-57](). It fetches the latest release tag from the GitHub API and compares it against the local `version` defined in `assets/config.json` [assets/version_checker.py:12-35]().

Sources: [tabs/settings/sections/precision.py:14-60](), [tabs/settings/sections/model_author.py:14-60](), [assets/version_checker.py:1-57]()

---


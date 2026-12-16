<!-- source: DeepWiki mcp.deepwiki.com · repo JusticeRage/Gepetto · page 8 Internationalization · fetched 2026-11-16 -->

# Internationalization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [gepetto/config.py](gepetto/config.py)
- [gepetto/locales/gepetto.pot](gepetto/locales/gepetto.pot)
- [gepetto/locales/zh_CN/LC_MESSAGES/gepetto.po](gepetto/locales/zh_CN/LC_MESSAGES/gepetto.po)
- [gepetto/models/kluster.py](gepetto/models/kluster.py)

</details>



This page documents the internationalization (i18n) system implemented in Gepetto, explaining how the plugin supports multiple languages, the translation mechanism, available languages, and how to add new translations.

## Overview

Gepetto uses Python's `gettext` module to provide localization support. The system allows users to switch between different languages for the plugin's user interface by changing a configuration setting. Translatable strings in the codebase are marked with a special function, and translation files provide the corresponding text in different languages.

Sources: [gepetto/config.py:21-27](), [README.md:105-119]()

## System Architecture

The internationalization system consists of several components working together:

```mermaid
graph TD
    subgraph "Configuration"
        configINI["config.ini"]
        configPY["config.py"]
    end
    
    subgraph "Localization Files"
        POT["gepetto.pot<br/>(Template File)"]
        PO_EN["en_US/LC_MESSAGES/gepetto.po"]
        PO_ZH["zh_CN/LC_MESSAGES/gepetto.po"]
        PO_OTHER["other locales..."]
    end
    
    subgraph "Runtime Components"
        GETTEXT["gettext Module"]
        TRANSLATE["Translation Function (_)"]
        UI["Translated UI Elements"]
    end
    
    configINI -->|"LANGUAGE setting"| configPY
    configPY -->|"Initializes with locale"| GETTEXT
    POT -.->|"Base for translations"| PO_EN
    POT -.->|"Base for translations"| PO_ZH
    POT -.->|"Base for translations"| PO_OTHER
    GETTEXT -->|"Loads appropriate .po file"| TRANSLATE
    PO_EN -->|"Provides translations"| GETTEXT
    PO_ZH -->|"Provides translations"| GETTEXT
    PO_OTHER -->|"Provides translations"| GETTEXT
    TRANSLATE -->|"Translates strings"| UI
```

Sources: [gepetto/config.py:11-42](), [gepetto/locales/gepetto.pot:1-128]()

## Translation Process Flow

The following diagram illustrates how strings are translated at runtime:

```mermaid
sequenceDiagram
    participant Config as "config.py"
    participant Gettext as "gettext Module"
    participant POFile as ".po File for Selected Locale"
    participant App as "Application Code"
    participant UI as "User Interface"
    
    Config->>Gettext: "Initialize with language from config.ini"
    Gettext->>POFile: "Load translations"
    POFile-->>Gettext: "Return translation mapping"
    Gettext-->>Config: "Install _() function in namespace"
    App->>Gettext: "_('Some string to translate')"
    Gettext->>POFile: "Look up translation"
    POFile-->>Gettext: "Return translated string"
    Gettext-->>App: "Translated string"
    App->>UI: "Display translated text"
```

Sources: [gepetto/config.py:21-27]()

## Configuration

To change Gepetto's language, users need to edit the `config.ini` file and specify the desired locale in the `LANGUAGE` setting under the `[Gepetto]` section:

```ini
[Gepetto]
LANGUAGE = "fr_FR"
```

The locale specified must match one of the folder names in the `gepetto/locales` directory.

Sources: [README.md:105-113]()

## Available Languages

The following languages are currently supported by Gepetto:

| Locale | Language |
|--------|----------|
| en_US  | English (default) |
| zh_CN  | Chinese (Simplified) |
| fr_FR  | French |
| es_ES  | Spanish |
| tr_TR  | Turkish |

The default language is English, which is used as a fallback if the specified language is not available or if a particular string doesn't have a translation in the selected language.

Sources: [gepetto/config.py:21-27](), [README.md:128]()

## Translation Files Structure

Gepetto's translation files follow the standard `gettext` convention:

```mermaid
graph TD
    subgraph "locales/"
        POT["gepetto.pot<br/>(Translation Template)"]
        
        subgraph "en_US/"
            subgraph "LC_MESSAGES/"
                EN_PO["gepetto.po<br/>(English)"]
            end
        end
        
        subgraph "zh_CN/"
            subgraph "LC_MESSAGES1[LC_MESSAGES]"
                ZH_PO["gepetto.po<br/>(Simplified Chinese)"]
            end
        end
        
        subgraph "other_locale/"
            subgraph "LC_MESSAGES2[LC_MESSAGES]"
                OTHER_PO["gepetto.po<br/>(Other Language)"]
            end
        end
    end
    
    POT -.->|"Base for translation"| EN_PO
    POT -.->|"Base for translation"| ZH_PO
    POT -.->|"Base for translation"| OTHER_PO
```

- **gepetto.pot**: The template file containing all original strings that need translation
- **{locale}/LC_MESSAGES/gepetto.po**: Translation files for specific languages, containing the original strings and their translations

Sources: [gepetto/locales/gepetto.pot:1-128](), [gepetto/locales/zh_CN/LC_MESSAGES/gepetto.po:1-152]()

## Implementation Details

### Translation Setup

During Gepetto's initialization, the `load_config()` function in `config.py` sets up the translation system:

1. The language setting is read from the configuration file
2. The `gettext.translation()` function is called with the language code
3. The translation object is installed in the gepetto namespace, making the `_()` function available
4. Throughout the code, strings that need translation are wrapped in the `_()` function

Sources: [gepetto/config.py:21-27]()

### Translation Function Usage

The `_()` function (translated function) is used throughout the codebase to mark strings for translation:

```python
print(_("Attempting to load the first available model..."))
```

When this code runs, the string inside `_()` is replaced with its translation in the selected language.

Sources: [gepetto/config.py:36](), [gepetto/models/kluster.py:55-57]()

## Contributing New Translations

To add a new language to Gepetto:

1. Create a new folder under `gepetto/locales/` with the appropriate locale name (e.g., `de_DE` for German)
2. Create an `LC_MESSAGES` subfolder
3. Copy the template file `gepetto.pot` and rename it to `gepetto.po`
4. Translate all the strings in the new `.po` file (edit the lines that start with `msgstr`)
5. Submit a pull request with the new translation file

The `.po` file follows this format for each translatable string:

```
msgid "Original string"
msgstr "Translated string"
```

Sources: [README.md:114-119]()

## Best Practices for Developers

When developing new features for Gepetto:

1. Always use the `_()` function for user-facing strings
2. Keep strings in the code in English (as the source language)
3. Avoid string concatenation as it complicates translation
4. Use string formatting with parameters instead
5. Update the `gepetto.pot` template when adding new strings
6. Test translations with different languages before submitting changes

Sources: [gepetto/config.py:62-65](), [gepetto/models/kluster.py:55-57]()
<!-- source: DeepWiki mcp.deepwiki.com · repo KDE/ghostwriter · page 3 Internationalization · fetched 2026-11-12 -->

# Internationalization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- poqm/ca/ghostwriter_qt.po
- poqm/ca@valencia/ghostwriter_qt.po
- poqm/de/ghostwriter_qt.po
- poqm/es/ghostwriter_qt.po
- poqm/fr/ghostwriter_qt.po
- poqm/ja/ghostwriter_qt.po
- poqm/ka/ghostwriter_qt.po
- poqm/nl/ghostwriter_qt.po
- poqm/pt/ghostwriter_qt.po
- poqm/sk/ghostwriter_qt.po
- poqm/sl/ghostwriter_qt.po
- poqm/tr/ghostwriter_qt.po
- poqm/uk/ghostwriter_qt.po
- poqm/zh_CN/ghostwriter_qt.po
- poqm/zh_TW/ghostwriter_qt.po

</details>



## Purpose and Overview

This document provides a comprehensive overview of Ghostwriter's internationalization (i18n) system, which enables the application to be translated and used in multiple languages. The internationalization framework in Ghostwriter leverages Qt's translation mechanisms to provide a seamless multilingual experience for users.

## Translation System Architecture

The internationalization system in Ghostwriter follows the standard Qt translation workflow, with source strings being marked for translation in the code, extracted to template files, translated, and then loaded at runtime.

```mermaid
flowchart TD
    subgraph "Development Phase"
        SourceCode["Source Code\nwith tr() calls"] --> POTFile["Template (.pot) File"]
        POTFile --> |"Translation"| POFiles["Language-specific .po Files"]
    end
    
    subgraph "Build/Distribution Phase"
        POFiles --> |"Compilation"| QMFiles["Binary .qm Files"]
    end
    
    subgraph "Runtime Phase"
        QMFiles --> TranslationLoader["Translation Loader"]
        LocaleSettings["User Locale Settings"] --> TranslationLoader
        TranslationLoader --> UI["Translated User Interface"]
    end
    
    classDef phase fill:#f9f9f9,stroke:#333,stroke-width:1px;
    class "Development Phase" phase;
    class "Build/Distribution Phase" phase;
    class "Runtime Phase" phase;
```

Sources: `poqm/zh_CN/ghostwriter_qt.po`, `poqm/de/ghostwriter_qt.po`, `poqm/fr/ghostwriter_qt.po`

### Source String Marking

In the source code, strings that need translation are marked with Qt's `tr()` function or related translation methods. This makes the strings available for extraction:

```cpp
// Example of how strings are marked in the source code
setWindowTitle(tr("Set Application Language"));
```

When extracted, these strings become the source strings (`msgid`) in translation files.

Sources: `poqm/zh_CN/ghostwriter_qt.po:1018-1021`

## Translation Files Organization

### File Structure

Ghostwriter's translation files are organized in the `poqm` directory with the following structure:

```
poqm/
├── zh_CN/
│   └── ghostwriter_qt.po     # Chinese (Simplified)
├── de/
│   └── ghostwriter_qt.po     # German
├── fr/
│   └── ghostwriter_qt.po     # French
├── es/
│   └── ghostwriter_qt.po     # Spanish
└── ...                       # Other language files
```

Each `.po` file contains translations for a specific language, and all follow the standard Portable Object (PO) format used by the gettext system.

Sources: `poqm/zh_CN/ghostwriter_qt.po`, `poqm/de/ghostwriter_qt.po`, `poqm/fr/ghostwriter_qt.po`, `poqm/ca@valencia/ghostwriter_qt.po`, `poqm/ca/ghostwriter_qt.po`

### PO File Format

Each translation entry in a PO file includes:

1. Source file reference comments showing where the string appears in code
2. Message context information (typically the class name and namespace)
3. Original string (`msgid`)
4. Translated string (`msgstr`)

Example from the Chinese translation file:

```
#: src/settings/localedialog.cpp:36
msgctxt "ghostwriter::LocaleDialog|"
msgid "Set Application Language"
msgstr "设置应用程序语言"
```

Sources: `poqm/zh_CN/ghostwriter_qt.po:1018-1021`

### Message Contexts

Qt uses message contexts to disambiguate identical strings that might need different translations depending on where they appear. In Ghostwriter, these contexts typically include the class name and namespace:

```
msgctxt "ghostwriter::DocumentManager|"
msgid "Open File"
msgstr "打开文件"
```

This ensures that if the same string "Open File" appears in different places with potentially different translations, the correct translation will be used based on context.

Sources: `poqm/zh_CN/ghostwriter_qt.po:551-553`

## Supported Languages

Ghostwriter includes translations for numerous languages, including:

| Language Code | Language Name |
|---------------|---------------|
| zh_CN         | Chinese (Simplified) |
| de            | German |
| fr            | French |
| es            | Spanish |
| ca            | Catalan |
| ca@valencia   | Catalan (Valencian) |
| tr            | Turkish |
| sl            | Slovenian |
| uk            | Ukrainian |
| nl            | Dutch |
| pt            | Portuguese |
| ja            | Japanese |

Sources: All `.po` files in the `poqm` directory

## Language Selection System

Ghostwriter provides a user interface for selecting the application language through the `LocaleDialog` class.

```mermaid
sequenceDiagram
    participant User
    participant LocaleDialog as "LocaleDialog"
    participant TranslationSystem as "Translation System"
    participant QTranslator as "QTranslator"
    participant Application

    User->>LocaleDialog: Open language settings
    LocaleDialog->>TranslationSystem: Request available translations
    TranslationSystem-->>LocaleDialog: Return list of languages
    LocaleDialog-->>User: Display language options
    User->>LocaleDialog: Select language
    LocaleDialog->>QTranslator: Load selected translation
    
    alt Translation loads successfully
        QTranslator-->>LocaleDialog: Success
        LocaleDialog->>User: "Please restart the application for changes to take effect"
        LocaleDialog->>Application: Save language preference
    else Translation fails to load
        QTranslator-->>LocaleDialog: Failure
        LocaleDialog->>User: "Could not load translation"
    end
```

Sources: `poqm/zh_CN/ghostwriter_qt.po:1018-1046`

### LocaleDialog Implementation

The LocaleDialog class provides the interface for language selection. From the translation strings, we can infer the following functionality:

1. It displays a list of available translations
2. It allows the user to select a language
3. It handles error cases (e.g., no translations available, failed to load translation)
4. It instructs the user to restart the application for changes to take effect

Key message strings from the translations:

```
"Set Application Language"
"No translations are available!"
"Please reinstall this application for more language options."
"Could not load translation."
"Please restart the application for changes to take effect."
```

Sources: `poqm/zh_CN/ghostwriter_qt.po:1018-1046`

## Handling Plurals

Different languages have different rules for pluralization. Each translation file contains a header that defines the plural form rules for that language:

```
# Chinese (Simplified)
Plural-Forms: nplurals=1; plural=0;

# German
Plural-Forms: nplurals=2; plural=(n != 1);

# French
Plural-Forms: nplurals=2; plural=(n > 1);
```

Ghostwriter uses these rules to handle plurals correctly in each language. For example, in the string for reporting the number of replacements:

```
msgctxt "ghostwriter::FindReplace|"
msgid "%Ln replacement(s)"
msgid_plural "%Ln replacement(s)"
msgstr[0] "%Ln 个替换"
```

Sources: `poqm/zh_CN/ghostwriter_qt.po:841-845`, `poqm/de/ghostwriter_qt.po:13`, `poqm/fr/ghostwriter_qt.po:13`

## Runtime Translation Loading

When Ghostwriter starts, it checks the user's language preference and attempts to load the corresponding translation file. The general process is:

1. Determine the user's preferred language (from settings or system locale)
2. Attempt to load the translation file for that language
3. If successful, apply the translations to the UI
4. If loading fails, fall back to the default language (usually English)

Sources: `poqm/zh_CN/ghostwriter_qt.po:1018-1046`

## Translation Workflow for Contributors

For translators who want to contribute to Ghostwriter:

1. Start with the template file (.pot) containing all original strings
2. Create or update translations in the language-specific .po file
3. Ensure all strings are translated and properly formatted
4. Submit the translation for inclusion in Ghostwriter

The translation process typically involves using tools like Qt Linguist, Lokalize, or other PO file editors.

## Limitations and Error Handling

The translation system includes error handling for various scenarios:

1. **Missing Translations**: If no translations are available, a message informs the user
2. **Failed Loading**: If a translation cannot be loaded, an error is displayed
3. **Application Restart**: Changes to language require an application restart, and users are notified of this

Sources: `poqm/zh_CN/ghostwriter_qt.po:1018-1046`

## Relationship with Other Systems

The internationalization system interacts with several other components of Ghostwriter:

```mermaid
graph TD
    subgraph "Core Application"
        MainWindow[MainWindow]
        DocumentManager[DocumentManager]
        MarkdownEditor[MarkdownEditor]
        Settings[Settings System]
    end
    
    subgraph "Internationalization"
        TranslationSystem["Translation System"]
        LocaleDialog["LocaleDialog"]
        POFiles["Translation (.po) Files"]
        QMFiles["Compiled (.qm) Files"]
    end
    
    MainWindow --> TranslationSystem
    Settings --> LocaleDialog
    LocaleDialog --> TranslationSystem
    TranslationSystem --> POFiles
    POFiles --> QMFiles
    QMFiles --> TranslationSystem
    TranslationSystem --> MainWindow
    TranslationSystem --> DocumentManager
    TranslationSystem --> MarkdownEditor
```

Sources: `poqm/zh_CN/ghostwriter_qt.po`, `poqm/de/ghostwriter_qt.po`, `poqm/fr/ghostwriter_qt.po`

## Conclusion

Ghostwriter's internationalization system provides robust support for multiple languages through Qt's translation framework. The system is designed to be maintainable and extensible, allowing for easy addition of new languages and updates to existing translations. By separating the UI strings from the source code and providing a clear workflow for translation, Ghostwriter ensures that the application can reach users worldwide in their preferred languages.

---


<!-- source: DeepWiki mcp.deepwiki.com · repo mapeditor/tiled · page 9 Internationalization · fetched 2026-11-12 -->

# Internationalization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- translations/tiled_cs.ts
- translations/tiled_de.ts
- translations/tiled_en.ts
- translations/tiled_es.ts
- translations/tiled_fr.ts
- translations/tiled_he.ts
- translations/tiled_it.ts
- translations/tiled_ja.ts
- translations/tiled_nl.ts
- translations/tiled_pt.ts
- translations/tiled_ru.ts

</details>



Tiled supports multiple languages through its internationalization (i18n) system. This page documents how Tiled handles translations, the structure of translation files, and how to contribute new translations or improve existing ones.

## Overview of the Translation System

Tiled uses Qt's internationalization framework to provide a localized user interface. This allows the application to display text in the user's preferred language.

```mermaid
flowchart TD
    subgraph "Development Process"
        A["Source Code<br>with tr() calls"] -->|"lupdate tool"| B["Translation<br>Source Files (.ts)"]
        B -->|"Translators Edit"| C["Updated<br>Translation Files"]
        C -->|"lrelease tool"| D["Compiled<br>Translation Files (.qm)"]
    end
    subgraph "Runtime Process"
        E["User's System Locale"] -->|"Determines"| F["Selected Language"]
        F -->|"Load"| G["Appropriate .qm File"]
        G -->|"Install to"| H["QTranslator"]
        H -->|"Translates UI Text"| I["Localized Interface"]
    end
```

Sources: [translations/tiled_de.ts:1-2000](), [translations/translations.qbs:1-28]()

## Translation Files

All translation files are stored in the `translations/` directory with the naming convention `tiled_<language-code>.ts`, where `<language-code>` is a two-letter ISO language code (e.g., `de` for German).

### Currently Supported Languages

Tiled currently includes translations for the following languages:

| Language Code | Language Name |
|---------------|---------------|
| cs | Czech |
| de | German |
| en | English |
| es | Spanish |
| fr | French |
| he | Hebrew |
| it | Italian |
| ja | Japanese |
| nl | Dutch |
| pt | Portuguese |
| ru | Russian |

Some translations (Hindi, Latvian, Marathi) are disabled in the build because they're considered incomplete:

```
excludeFiles: [
    "tiled_hi.ts",
    "tiled_lv.ts",
    "tiled_mr.ts",
]
```

Sources: [translations/translations.qbs:1-28](), [.mailmap:1-22](), [AUTHORS:1-333]()

### Translation File Structure

Translation files are in XML format and follow the Qt Linguist Translation Source format. Each file contains:

1. Translation units organized by context (typically class names)
2. Original source strings in English
3. Corresponding translated strings
4. Location references to source files

Here's a simplified example from the German translation file:

```xml
<context>
    <name>AboutDialog</name>
    <message>
        <location filename="../src/tiled/aboutdialog.ui" line="+14"/>
        <source>About Tiled</source>
        <translation>Über Tiled</translation>
    </message>
</context>
```

Sources: [translations/tiled_de.ts:1-30](), [translations/tiled_fr.ts:1-30](), [translations/tiled_ru.ts:1-30]()

## How Translation Works in Code

### Marking Strings for Translation

In the Tiled source code, strings that need translation are marked using Qt's `tr()` function. For example:

```cpp
// In a class method
QString text = tr("About Tiled");

// Or in a UI file
<string>About Tiled</string>
```

The `tr()` function is a method of QObject that returns the translated version of the string if available, or the original string if no translation exists.

### Loading Translations at Runtime

```mermaid
sequenceDiagram
    participant "Application" as App
    participant "QTranslator" as Trans
    participant "QCoreApplication" as QApp
    participant "UI Components" as UI
    
    App->>Trans: "1. Create QTranslator"
    App->>Trans: "2. Load translation file based on locale"
    App->>QApp: "3. Install translator with installTranslator()"
    UI->>QApp: "4. Request translated text with tr()"
    QApp->>Trans: "5. Forward request to translator"
    Trans-->>UI: "6. Return translated text"
```

When Tiled starts, it:

1. Detects the user's system locale
2. Creates a `QTranslator` object
3. Loads the appropriate translation file
4. Installs the translator in the application

The application automatically uses the installed translator to translate all strings marked with `tr()`.

Sources: [translations/tiled_de.ts:1-145]()

## Contributing Translations

### Creating or Updating Translations

```mermaid
flowchart TD
    A["Choose a Language"] -->|"Language exists"| B["Download existing .ts file"]
    A -->|"New language"| C["Create new .ts file"]
    B --> D["Edit with Qt Linguist"]
    C --> D
    D --> E["Test translations"]
    E --> F["Submit changes"]
    F --> G["Translation included in next release"]
```

To contribute translations:

1. **Use Qt Linguist** - Qt Linguist is a specialized tool for editing translation files
2. **Follow Existing Patterns** - Maintain consistency with existing translations
3. **Preserve Placeholders** - Keep any `%1`, `%2`, etc. placeholders in the same order
4. **Respect Context** - Pay attention to the context where the string appears

Sources: [translations/tiled_de.ts:1-500](), [translations/tiled_fr.ts:1-500]()

### Translation Build Process

The translation files are built using the following process:

1. Translation source files (`.ts`) are created/updated using the `lupdate` tool
2. Translators edit these files using Qt Linguist
3. The translation files are compiled into binary `.qm` files using the `lrelease` tool
4. These `.qm` files are included in the Tiled distribution

The build configuration for translations is controlled by `translations.qbs`.

Sources: [translations/translations.qbs:1-28]()

## Special Considerations

### Right-to-Left Languages

For languages like Hebrew that use right-to-left (RTL) text, Qt provides built-in support for proper text direction. This includes:

- Automatic text direction based on language
- Mirroring of UI elements
- Proper handling of bidirectional text

### Handling Placeholders and Variables

When translating strings with placeholders like `%1`, `%2`, etc., it's important to keep these placeholders in the correct order or adjust the code accordingly. These placeholders are replaced at runtime with dynamic content.

Example:
```
<source>Failed to load project '%1'.</source>
<translation>Échec de chargement du projet '%1'.</translation>
```

Sources: [translations/tiled_fr.ts:60-65](), [translations/tiled_he.ts:60-65]()

## Localized Resources

In addition to text translations, Tiled may also use localized resources such as:

- Icons and graphics with text
- Documentation and help files
- Example files and templates

These resources may need separate localization processes outside the Qt translation system.

## Conclusion

Tiled's internationalization system makes the application accessible to users worldwide. By leveraging Qt's translation framework, Tiled provides a solid foundation for localization with minimal custom code. Contributing translations is a valuable way to improve Tiled's accessibility for users speaking different languages.

---


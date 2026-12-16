<!-- source: DeepWiki mcp.deepwiki.com · repo Bioruebe/UniExtract2 · page 4 Localization System · fetched 2026-11-16 -->

# Localization System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [English.ini](English.ini)
- [lang/Bulgarian.ini](lang/Bulgarian.ini)
- [lang/German.ini](lang/German.ini)
- [lang/Greek.ini](lang/Greek.ini)
- [lang/Hungarian.ini](lang/Hungarian.ini)
- [lang/Italian.ini](lang/Italian.ini)
- [lang/Polish.ini](lang/Polish.ini)
- [lang/Portuguese.ini](lang/Portuguese.ini)
- [lang/Spanish.ini](lang/Spanish.ini)
- [lang/Ukrainian.ini](lang/Ukrainian.ini)

</details>



The Localization System in Universal Extractor 2 manages the translation of the user interface and messages into multiple languages. This allows users worldwide to interact with the software in their preferred language.

For information about contributing translations, see [Translation Contribution](#10.1).

## System Architecture

The Localization System acts as a bridge between the Core System and the user interface, providing translated text for all UI elements and messages. It loads language-specific strings from language files stored in the `lang` directory and makes them available to other components.

```mermaid
graph TD
    A["Core System"] --> B["Localization System"]
    B --> C["Language File Loader"]
    B --> D["String Processor"]
    
    C --> E["Language Files"]
    E --> E1["English.ini"]
    E --> E2["German.ini"]
    E --> E3["Other languages"]
    
    D --> F["Variable Replacement"]
    D --> G["Special Character Processing"]
    
    H["GUI System"] --> B
    I["Extraction Engine"] --> B
    J["File Detection System"] --> B
    
    K["User Preferences"] --> L["Language Selection"]
    L --> C
```

Sources: [lang/English.ini:1-85](), [lang/German.ini:1-85]()

## Language File Structure

Language files are stored as INI files in the `lang` directory, with each file named after the corresponding language (e.g., `English.ini`, `German.ini`). These files use UTF-16/UCS-2 Little Endian encoding and follow a consistent structure.

### Header Section

Each language file begins with a header containing:
- Author information
- Translation instructions
- Special symbol explanations
- Updating guidelines

### Main Section

The main section, marked as `[UniExtract]`, contains all translatable strings organized into logical groups:

```mermaid
graph TD
    A["[UniExtract] Section"] --> B["GUI Labels and Buttons"]
    A --> C["Menu Items"]
    A --> D["Preferences Labels"]
    A --> E["Status Messages"]
    A --> F["Common Terms"]
    A --> G["Custom Prompts"]
    A --> H["Help Text"]
    
    B --> B1["OK_BUT = '&OK'"]
    B --> B2["CANCEL_BUT = '&Cancel'"]
    
    C --> C1["MENU_FILE_LABEL = '&File'"]
    C --> C2["MENU_EDIT_LABEL = '&Edit'"]
    
    D --> D1["PREFS_LANG_LABEL = '&Language:'"]
    
    E --> E1["SCANNING_FILE = 'Scanning file with %1'"]
    
    F --> F1["TERM_ARCHIVE = 'Archive'"]
    
    G --> G1["UNPACK_PROMPT = 'This file may be compressed with %1...'"]
    
    H --> H1["HELP_TITLE = '%name: Command-line Usage'"]
```

Sources: [lang/English.ini:83-543](), [lang/German.ini:83-543]()

### Key Naming Conventions

Translation keys follow a structured naming pattern that indicates their purpose:

| Prefix | Purpose | Example |
|--------|---------|---------|
| `MENU_` | Menu items | `MENU_FILE_OPEN_LABEL` |
| `PREFS_` | Preference dialog | `PREFS_LANG_LABEL` |
| `TERM_` | Common terms | `TERM_ARCHIVE` |
| `*_BUT` | Button labels | `OK_BUT` |
| `*_LABEL` | Text labels | `MAIN_FILE_LABEL` |
| `*_TOOLTIP` | Tooltip text | `PREFS_CHECK_UNICODE_TOOLTIP` |

Sources: [lang/English.ini:87-261](), [lang/German.ini:87-261]()

## Special Syntax and Variable Substitution

The localization system supports several special syntax elements and variables:

### 1. Hotkey Indicators

The ampersand character (`&`) precedes the letter that will be used as a keyboard shortcut in menus and buttons:

```
MENU_FILE_LABEL = "&File"     // Alt+F activates this menu
MENU_EDIT_LABEL = "&Edit"     // Alt+E activates this menu
```

### 2. Program Name Variable

The `%name` placeholder is automatically replaced with "Universal Extractor":

```
ABOUT_INFO_LABEL = "developed by %1%nVersion 2.0.0 by Bioruebe <%2>%n%n%3%n%nEnglish language file by Jared Breland/Bioruebe%n%nReleased under the %4"
```

### 3. Formatting Characters

Special escape sequences for formatting:
- `%n` - newline character
- `%t` - tab character

### 4. Dynamic Variables

Numbered variables (`%1`, `%2`, etc.) are placeholders for dynamic content:

```
MENU_HELP_WEB_LABEL = "%1 &Web Site"  // %1 is replaced with "Universal Extractor"
UPDATE_TERM_PROGRAM_FILES = "the %name program files"
```

The order of these variables can be changed to accommodate different language structures.

Sources: [lang/English.ini:59-75](), [lang/German.ini:59-75]()

## Language Selection and Loading

Users can select their preferred language through the Preferences dialog. The setting is stored in the application's configuration and loaded at startup.

```mermaid
sequenceDiagram
    participant User
    participant GUI as "GUI System"
    participant Prefs as "Preferences"
    participant LangSystem as "Localization System"
    participant LangFile as "Language File"
    
    User->>GUI: Open preferences
    GUI->>Prefs: Display preferences dialog
    User->>Prefs: Select language
    Prefs->>LangSystem: Request language change
    LangSystem->>LangFile: Load selected language file
    LangFile-->>LangSystem: Return translated strings
    LangSystem-->>GUI: Update UI with new language
    GUI-->>User: Display UI in selected language
```

Sources: [lang/English.ini:181-201](), [lang/German.ini:181-201]()

## Available Languages

Universal Extractor 2 includes translations for multiple languages:

| Language | File | Author(s) |
|----------|------|-----------|
| English | English.ini | Jared Breland, updated for version 2 by Bioruebe |
| German | German.ini | Arno Krumpholz, Bioruebe |
| Hungarian | Hungarian.ini | Simon László, Hevesi János |
| Polish | Polish.ini | Barnaba, dmocha, Mirosław Żylewicz |
| Greek | Greek.ini | gvp9000 |
| Ukrainian | Ukrainian.ini | Yurii Petrashko |
| Italian | Italian.ini | *Not fully visible in provided excerpts* |

Sources: [lang/English.ini:9-11](), [lang/German.ini:9-11](), [lang/Hungarian.ini:9-11](), [lang/Polish.ini:9-11](), [lang/Greek.ini:9-11](), [lang/Ukrainian.ini:9-11](), [lang/Italian.ini:9-11]()

## Adding New Translations

To create a new language translation:

1. Copy an existing language file (preferably English.ini) to a new file named after the target language
2. Update the author and contact information at the top of the file
3. Translate all strings while preserving special characters and formatting
4. Save the file in Unicode format (UTF-16/UCS-2 Little Endian)
5. Submit the translation to the developers

When updating existing translations, it's recommended to:
1. Use the current development version of Universal Extractor 2
2. Compare with the latest English language file
3. Update any outdated or missing translations

Sources: [lang/English.ini:13-55](), [lang/German.ini:13-55]()

## Considerations for Translators

Several important considerations when creating or updating translations:

### Character Encoding

All language files must be saved in Unicode format (UTF-16/UCS-2 Little Endian) to properly support international characters.

### Hotkey Uniqueness

Each hotkey (denoted by `&`) must be unique within a menu to avoid conflicts. Translators should ensure that each letter is only used once per menu section.

### Variable Order

The order of numbered variables (`%1`, `%2`, etc.) can be changed to accommodate different language structures and word orders, making it easier to create natural-sounding translations.

### Special Characters

When translating strings containing special characters like `%n`, `%t`, `%name`, and `%1`, these must be preserved in the translation to maintain functionality.

Sources: [lang/English.ini:57-75](), [lang/German.ini:57-75]()

---


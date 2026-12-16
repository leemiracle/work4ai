<!-- source: DeepWiki mcp.deepwiki.com · repo LibreTranslate/LibreTranslate · page 5 Internationalization · fetched 2026-11-19 -->

# Internationalization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [libretranslate/locales.py](libretranslate/locales.py)
- [libretranslate/locales/de/LC_MESSAGES/messages.po](libretranslate/locales/de/LC_MESSAGES/messages.po)
- [libretranslate/locales/fr/LC_MESSAGES/messages.po](libretranslate/locales/fr/LC_MESSAGES/messages.po)
- [libretranslate/locales/it/LC_MESSAGES/messages.po](libretranslate/locales/it/LC_MESSAGES/messages.po)
- [libretranslate/locales/zh/LC_MESSAGES/messages.po](libretranslate/locales/zh/LC_MESSAGES/messages.po)

</details>



This page documents the internationalization (i18n) system of LibreTranslate, explaining how the application is designed to support multiple languages in its user interface. The i18n system allows the application to display text in the user's preferred language, making it accessible to a wider audience.

## Overview

LibreTranslate uses Flask-Babel for internationalization, providing a framework for translating text in both the web interface and API responses. The system supports multiple languages through translation files organized in a hierarchical directory structure.

```mermaid
graph TD
    subgraph "I18n System Architecture"
        SourceCode["Application Source Code"] -->|"Extracts strings via"| Babel["Flask-Babel"]
        Babel -->|"Creates/Updates"| POT["messages.pot Template"]
        POT -->|"Base for"| PO["Language .po Files"]
        PO -->|"Compiled to"| MO["messages.mo Files"]
        Babel -->|"Loads"| MO
        
        GetText["gettext Functions"] -->|"Uses"| Babel
        GetText -->|"Used in"| Templates["HTML Templates"]
        GetText -->|"Used in"| Python["Python Code"]
        GetText -->|"Used in"| JavaScript["JavaScript"]
    end
```

Sources: [libretranslate/locales.py](), [libretranslate/locales/messages.pot]()

## Translation File Structure

Translations are stored in `.po` files organized by language code in the `libretranslate/locales` directory. Each supported language has its own subdirectory containing translated messages and metadata.

```mermaid
graph TD
    subgraph "Translation Files Structure"
        Locales["libretranslate/locales/"] --> POT["messages.pot (Template File)"]
        Locales --> LangFolders["Language Folders"]
        
        LangFolders --> FR["fr/"]
        LangFolders --> DE["de/"]
        LangFolders --> IT["it/"]
        LangFolders --> UK["uk/"]
        LangFolders --> OtherLangs["Other Languages..."]
        
        FR --> FRMeta["meta.json (Language Metadata)"]
        FR --> FRLC["LC_MESSAGES/"]
        FRLC --> FRPO["messages.po (French Translations)"]
        
        DE --> DEMeta["meta.json"]
        DE --> DELC["LC_MESSAGES/"]
        DELC --> DEPO["messages.po (German Translations)"]
        
        UK --> UKMeta["meta.json"]
    end
```

Sources: [libretranslate/locales/fr/LC_MESSAGES/messages.po](), [libretranslate/locales/de/LC_MESSAGES/messages.po](), [libretranslate/locales/uk/meta.json]()

### Translation Template

The `messages.pot` file serves as a template containing all translatable strings extracted from the codebase. This file is used as the basis for creating language-specific translation files.

Each entry in the template follows this format:

```
#: path/to/file.py:line_number
msgid "Original text"
msgstr ""
```

Sources: [libretranslate/locales/messages.pot]()

### Language-Specific Translation Files

Each language has its own `.po` file that follows the same structure as the template but includes translated text in the `msgstr` field:

```
#: path/to/file.py:line_number
msgid "Original text"
msgstr "Translated text"
```

For example, in the French translation file:

```
#: libretranslate/app.py:180
msgid "Auto Detect"
msgstr "Détection automatique"
```

Sources: [libretranslate/locales/fr/LC_MESSAGES/messages.po:28-30]()

### Language Metadata

Each language directory contains a `meta.json` file with metadata about the language:

```json
{
    "name": "Ukrainian",
    "reviewed": true
}
```

The `reviewed` flag indicates whether the translations have been reviewed for quality and completeness.

Sources: [libretranslate/locales/uk/meta.json]()

## Core i18n Components

The internationalization system is built around several key components that work together to provide multilingual support.

```mermaid
graph TD
    subgraph "I18n System Components"
        FB["Flask-Babel"] -->|"Provides"| GT["gettext / _"]
        FB -->|"Provides"| LGT["lazy_gettext / _lazy"]
        
        GT -->|"Used for"| ImmediateT["Immediate Translation"]
        LGT -->|"Used for"| DelayedT["Delayed Translation"]
        
        LT["libretranslate/locales.py"] -->|"Defines"| GTE["gettext_escaped / _e"]
        LT -->|"Defines"| GTH["gettext_html / _h"]
        LT -->|"Defines"| SwagEval["swag_eval()"]
        
        GTE -->|"For"| JSText["JavaScript Strings"]
        GTH -->|"For"| HTMLText["HTML Content"]
        SwagEval -->|"For"| APIDoc["API Documentation"]
        
        LT -->|"Provides"| AvailLocales["get_available_locales()"]
        LT -->|"Provides"| LocaleCodes["get_available_locale_codes()"]
        LT -->|"Provides"| AltLinks["get_alternate_locale_links()"]
    end
```

Sources: [libretranslate/locales.py:5-7](), [libretranslate/locales.py:57-75]()

### Translation Functions

The system provides several specialized translation functions:

1. **Basic translation**: Using Flask-Babel's `gettext` (aliased as `_`)
   ```python
   from flask_babel import gettext as _
   message = _("Hello world!")
   ```

2. **Lazy translation**: Using `lazy_gettext` (aliased as `_lazy`) for strings that should be translated at rendering time
   ```python
   from flask_babel import lazy_gettext as _lazy
   title = _lazy("Settings")
   ```

3. **HTML-safe translation**: Using `gettext_html` for translating text that will be rendered as HTML
   ```python
   from libretranslate.locales import gettext_html as _h
   html = _h("Visit <a href='%(url)s'>our site</a>", url="https://example.com")
   ```

4. **JavaScript-safe translation**: Using `gettext_escaped` for JavaScript strings
   ```python
   from libretranslate.locales import gettext_escaped as _e
   js_string = _e("Error: %(message)s", message="File not found")
   ```

Sources: [libretranslate/locales.py:57-75]()

### Locale Management

The `locales.py` module provides functions for working with available locales:

1. `get_available_locales()`: Returns a list of available locales with their metadata
2. `get_available_locale_codes()`: Returns just the language codes
3. `get_alternate_locale_links()`: Generates alternate links for different languages

These functions enable the system to:
- Display a language selector in the UI
- Set the correct language based on user preferences
- Generate language-specific links for SEO

Sources: [libretranslate/locales.py:10-55]()

## Translation Workflow

The diagram below illustrates the workflow for creating and updating translations:

```mermaid
sequenceDiagram
    participant Dev as "Developer"
    participant Code as "Source Code"
    participant Babel as "pybabel (CLI)"
    participant POT as "messages.pot"
    participant PO as "Language .po Files"
    participant App as "LibreTranslate App"
    participant User as "End User"
    
    Dev->>Code: Add text with gettext markers
    Dev->>Babel: Extract strings (pybabel extract)
    Babel->>POT: Update template file
    
    alt New language
        Dev->>Babel: Initialize language (pybabel init)
        Babel->>PO: Create new .po file
    else Update existing language
        Dev->>Babel: Update translations (pybabel update)
        Babel->>PO: Update existing .po files
    end
    
    Dev->>PO: Translate strings in .po files
    Dev->>Babel: Compile translations (pybabel compile)
    Babel->>App: Generate .mo files
    
    User->>App: Access with language preference
    App->>PO: Load appropriate translations
    App->>User: Display localized interface
```

Sources: [libretranslate/locales/messages.pot](), [libretranslate/locales/fr/LC_MESSAGES/messages.po]()

## Implementation in the User Interface

The internationalization system is integrated throughout the user interface, allowing users to view the application in their preferred language.

### Language Selection

The UI provides a language selector that allows users to change the interface language. This is implemented through a dropdown menu in the navigation bar.

Sources: [libretranslate/templates/index.html:75]()

### Interface Components

All user-facing text in the interface is wrapped with translation functions, including:
- Navigation menu items
- Form labels and buttons
- Error messages
- API documentation
- Tooltips and helpers

For example, the "Translate" button text is wrapped with a translation function:

```html
<button>{{ _("Translate") }}</button>
```

Sources: [libretranslate/templates/index.html:277]()

## API Response Internationalization

The API responses can also be internationalized, allowing error messages and other text to be returned in the user's preferred language.

```mermaid
graph TD
    subgraph "API Response Internationalization"
        Request["API Request"] -->|"Includes Accept-Language header"| APIServer["API Server"]
        APIServer -->|"Uses"| FlaskBabel["Flask-Babel"]
        FlaskBabel -->|"Detects"| UserLocale["User's Locale"]
        APIServer -->|"Generates"| Response["API Response"]
        LazyGettext["lazy_gettext"] -->|"Translates"| ErrorMessages["Error Messages"]
        SwagEval["swag_eval()"] -->|"Translates"| SwaggerDocs["Swagger Documentation"]
        ErrorMessages --> Response
    end
```

Sources: [libretranslate/locales.py:77-94]()

### Error Messages

Error messages returned by the API are internationalized using the translation functions:

```python
return {"error": _("Invalid API key")}, 403
```

Sources: [libretranslate/app.py:298]()

### API Documentation

The Swagger API documentation is also internationalized using the `swag_eval` function, which traverses the Swagger specification structure and translates all relevant fields:

```python
from libretranslate.locales import lazy_swag

@app.route("/swagger")
def swagger():
    swag = {...}  # Swagger specification
    return lazy_swag(swag)  # Translates the API documentation
```

Sources: [libretranslate/locales.py:77-94]()

## Adding a New Language

To add a new language to LibreTranslate, follow these steps:

1. Create a new directory under `libretranslate/locales/` with the language code (e.g., `es` for Spanish)
2. Create a `meta.json` file with the language name and review status
3. Initialize the translation file using pybabel
4. Translate the strings in the generated `.po` file
5. Compile the translations

### Language Metadata File Example

```json
{
    "name": "Spanish",
    "reviewed": false
}
```

## Technical Details

### Supported Languages

LibreTranslate's UI can be translated into any language, regardless of the languages supported by the translation engine itself. The available interface languages are determined by the presence of translation files in the `locales` directory.

### Environment Configuration

The environment variable `LT_LOCALE_LINK_TEMPLATE` can be used to specify a template for generating alternate language links, which is useful for SEO purposes.

Sources: [libretranslate/locales.py:42-55]()

## Conclusion

The internationalization system in LibreTranslate provides a comprehensive solution for supporting multiple languages in both the user interface and API responses. By using Flask-Babel and standard gettext tools, the system allows for easy addition and maintenance of translations, making the application accessible to users around the world.

---


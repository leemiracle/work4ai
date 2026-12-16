<!-- source: DeepWiki mcp.deepwiki.com · repo portfolio-performance/portfolio · page 8 Internationalization · fetched 2026-11-12 -->

# Internationalization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [name.abuchen.portfolio.ui/src/name/abuchen/portfolio/ui/Messages.java](name.abuchen.portfolio.ui/src/name/abuchen/portfolio/ui/Messages.java)
- [name.abuchen.portfolio.ui/src/name/abuchen/portfolio/ui/messages.properties](name.abuchen.portfolio.ui/src/name/abuchen/portfolio/ui/messages.properties)
- [name.abuchen.portfolio.ui/src/name/abuchen/portfolio/ui/messages_cs.properties](name.abuchen.portfolio.ui/src/name/abuchen/portfolio/ui/messages_cs.properties)
- [name.abuchen.portfolio.ui/src/name/abuchen/portfolio/ui/messages_de.properties](name.abuchen.portfolio.ui/src/name/abuchen/portfolio/ui/messages_de.properties)
- [name.abuchen.portfolio.ui/src/name/abuchen/portfolio/ui/messages_es.properties](name.abuchen.portfolio.ui/src/name/abuchen/portfolio/ui/messages_es.properties)
- [name.abuchen.portfolio.ui/src/name/abuchen/portfolio/ui/messages_fr.properties](name.abuchen.portfolio.ui/src/name/abuchen/portfolio/ui/messages_fr.properties)
- [name.abuchen.portfolio.ui/src/name/abuchen/portfolio/ui/messages_it.properties](name.abuchen.portfolio.ui/src/name/abuchen/portfolio/ui/messages_it.properties)
- [name.abuchen.portfolio.ui/src/name/abuchen/portfolio/ui/messages_nl.properties](name.abuchen.portfolio.ui/src/name/abuchen/portfolio/ui/messages_nl.properties)
- [name.abuchen.portfolio.ui/src/name/abuchen/portfolio/ui/messages_pl.properties](name.abuchen.portfolio.ui/src/name/abuchen/portfolio/ui/messages_pl.properties)
- [name.abuchen.portfolio.ui/src/name/abuchen/portfolio/ui/messages_pt.properties](name.abuchen.portfolio.ui/src/name/abuchen/portfolio/ui/messages_pt.properties)
- [name.abuchen.portfolio.ui/src/name/abuchen/portfolio/ui/messages_ru.properties](name.abuchen.portfolio.ui/src/name/abuchen/portfolio/ui/messages_ru.properties)
- [name.abuchen.portfolio.ui/src/name/abuchen/portfolio/ui/messages_sk.properties](name.abuchen.portfolio.ui/src/name/abuchen/portfolio/ui/messages_sk.properties)
- [name.abuchen.portfolio/src/name/abuchen/portfolio/Messages.java](name.abuchen.portfolio/src/name/abuchen/portfolio/Messages.java)
- [name.abuchen.portfolio/src/name/abuchen/portfolio/messages.properties](name.abuchen.portfolio/src/name/abuchen/portfolio/messages.properties)
- [name.abuchen.portfolio/src/name/abuchen/portfolio/messages_cs.properties](name.abuchen.portfolio/src/name/abuchen/portfolio/messages_cs.properties)
- [name.abuchen.portfolio/src/name/abuchen/portfolio/messages_da.properties](name.abuchen.portfolio/src/name/abuchen/portfolio/messages_da.properties)
- [name.abuchen.portfolio/src/name/abuchen/portfolio/messages_de.properties](name.abuchen.portfolio/src/name/abuchen/portfolio/messages_de.properties)
- [name.abuchen.portfolio/src/name/abuchen/portfolio/messages_es.properties](name.abuchen.portfolio/src/name/abuchen/portfolio/messages_es.properties)
- [name.abuchen.portfolio/src/name/abuchen/portfolio/messages_fr.properties](name.abuchen.portfolio/src/name/abuchen/portfolio/messages_fr.properties)
- [name.abuchen.portfolio/src/name/abuchen/portfolio/messages_it.properties](name.abuchen.portfolio/src/name/abuchen/portfolio/messages_it.properties)
- [name.abuchen.portfolio/src/name/abuchen/portfolio/messages_nl.properties](name.abuchen.portfolio/src/name/abuchen/portfolio/messages_nl.properties)
- [name.abuchen.portfolio/src/name/abuchen/portfolio/messages_pl.properties](name.abuchen.portfolio/src/name/abuchen/portfolio/messages_pl.properties)
- [name.abuchen.portfolio/src/name/abuchen/portfolio/messages_pt.properties](name.abuchen.portfolio/src/name/abuchen/portfolio/messages_pt.properties)
- [name.abuchen.portfolio/src/name/abuchen/portfolio/messages_ru.properties](name.abuchen.portfolio/src/name/abuchen/portfolio/messages_ru.properties)
- [name.abuchen.portfolio/src/name/abuchen/portfolio/messages_sk.properties](name.abuchen.portfolio/src/name/abuchen/portfolio/messages_sk.properties)
- [name.abuchen.portfolio/src/name/abuchen/portfolio/messages_zh.properties](name.abuchen.portfolio/src/name/abuchen/portfolio/messages_zh.properties)

</details>



This page documents the internationalization (i18n) implementation in Portfolio Performance, explaining how the application supports multiple languages, manages locale-specific resources, and allows for seamless localization of user interface elements.

## Overview

Portfolio Performance uses Eclipse's National Language Support (NLS) system to handle internationalization. The application automatically selects the appropriate language based on the user's system locale and includes translations for multiple languages:

- English (default)
- German (de)
- French (fr)
- Spanish (es)
- Italian (it)
- Dutch (nl)
- Portuguese (pt)
- Russian (ru)
- Czech (cs)
- Slovak (sk)
- Polish (pl)

The i18n system is organized into two main modules:
1. UI module translations - for interface elements
2. Core module translations - for business logic and model elements

## Message Bundle Structure

```mermaid
graph TD
    subgraph "User Interface Module"
        UIBundle["messages.properties (English default)"]
        UIBundle_de["messages_de.properties (German)"]
        UIBundle_fr["messages_fr.properties (French)"]
        UIBundle_es["messages_es.properties (Spanish)"]
        UIBundle_other["Other UI language bundles..."]
    end
    
    subgraph "Core Module"
        CoreBundle["messages.properties (English default)"]
        CoreBundle_de["messages_de.properties (German)"]
        CoreBundle_fr["messages_fr.properties (French)"]
        CoreBundle_es["messages_es.properties (Spanish)"]
        CoreBundle_other["Other core language bundles..."]
    end
    
    UIMessages["Messages.java (UI)"] --> UIBundle
    UIMessages --> UIBundle_de
    UIMessages --> UIBundle_fr
    UIMessages --> UIBundle_es
    UIMessages --> UIBundle_other
    
    CoreMessages["Messages.java (Core)"] --> CoreBundle
    CoreMessages --> CoreBundle_de
    CoreMessages --> CoreBundle_fr
    CoreMessages --> CoreBundle_es
    CoreMessages --> CoreBundle_other
    
    UserLocale["User's System Locale"] --> UIMessages
    UserLocale --> CoreMessages
```

Sources: [name.abuchen.portfolio.ui/src/name/abuchen/portfolio/ui/messages.properties](), [name.abuchen.portfolio.ui/src/name/abuchen/portfolio/ui/messages_de.properties](), [name.abuchen.portfolio/src/name/abuchen/portfolio/messages.properties](), [name.abuchen.portfolio/src/name/abuchen/portfolio/messages_de.properties]()

Java properties files store the translated strings with key-value pairs where:
- The **key** is a consistent identifier used across all language files
- The **value** is the translated text in the specific language

For example:
```
# English (default)
AccountFilterRetiredAccounts = Hide inactive accounts

# German
AccountFilterRetiredAccounts = Inaktive Konten ausblenden
```

## Implementation Details

### Message Loading Classes

Two primary classes handle loading of message resources:

1. `name.abuchen.portfolio.ui.Messages` - For UI strings
2. `name.abuchen.portfolio.Messages` - For core business logic strings

Both classes extend Eclipse's `NLS` class and use the `NLS.initializeMessages()` method to load the appropriate message bundle based on the user's locale.

```mermaid
classDiagram
    class NLS {
        +initializeMessages(String bundleName, Class clazz)
    }
    
    class UIMessages {
        +static final String BUNDLE_NAME
        +static String AccountFilterRetiredAccounts
        +static String AccountMenuActivate
        +static String AccountMenuAdd
        +... (many more string fields)
    }
    
    class CoreMessages {
        +static final String BUNDLE_NAME
        +static String AttributesAUMColumn
        +static String AttributesAUMName
        +static String CSVColumn_AccountName
        +... (many more string fields)
    }
    
    UIMessages --|> NLS : extends
    CoreMessages --|> NLS : extends
```

Sources: [name.abuchen.portfolio.ui/src/name/abuchen/portfolio/ui/Messages.java:1-7](), [name.abuchen.portfolio/src/name/abuchen/portfolio/Messages.java:1-7]()

### Using Translated Strings in Code

To use translated strings in code, developers reference the static fields from the appropriate `Messages` class:

```java
// Example of using a translated string in a UI component
label.setText(Messages.AccountFilterRetiredAccounts);

// Example from core code
String columnName = Messages.CSVColumn_AccountName;
```

### Parameterized Strings

Many translations contain placeholders (such as `{0}`, `{1}`, etc.) for dynamic content, which are replaced at runtime:

```
// In messages.properties
AccountMenuDeleteConfirm = Do you really want to delete account ''{0}''?

// In Java code
String message = MessageFormat.format(Messages.AccountMenuDeleteConfirm, accountName);
```

This allows for proper sentence structure in all languages while accommodating dynamic content.

Sources: [name.abuchen.portfolio.ui/src/name/abuchen/portfolio/ui/messages.properties:19]()

### Date and Number Formatting

The application supports locale-specific formatting for dates and numbers:

```
// Date format patterns in message bundles
CSVFormatDDMMMYYYY = dd-MMM-yyyy (current language)
CSVFormatDDMMYY = DD.MM.YY
CSVFormatYYYYMMDD = YYYY-MM-DD
```

These patterns are used with Java's `SimpleDateFormat` to ensure dates are presented in culturally appropriate formats.

Sources: [name.abuchen.portfolio/src/name/abuchen/portfolio/messages.properties:99-135]()

## Adding a New Language

To add support for a new language:

1. Create new message bundle files for the language:
   - `name.abuchen.portfolio.ui/src/name/abuchen/portfolio/ui/messages_<language-code>.properties`
   - `name.abuchen.portfolio/src/name/abuchen/portfolio/messages_<language-code>.properties`

2. Translate all keys from the default (English) message bundles, preserving placeholders and formatting.

3. The NLS system will automatically detect the new language files and use them when a user's locale matches.

## Locale Detection and Fallback

The NLS system uses Java's standard locale detection to identify the user's preferred language:

1. First, it looks for an exact match (e.g., `fr_CA` for Canadian French)
2. If not found, it falls back to the language-only match (e.g., `fr`)
3. If no match is found, it defaults to the base properties file (English)

## Best Practices

When developing features that require i18n:

1. **Never hardcode user-visible strings** - Always use the Messages system
2. **Add new strings** to at least the default (English) message file
3. **Use placeholders** for dynamic content rather than string concatenation
4. **Provide context** for translators through clear key names
5. **Allow for text expansion** in UI design, as translations may be longer than English
6. **Test with different locales** to ensure proper display

## Internationalization Flow

```mermaid
graph TD
    A["User Interface Code"] -->|"Messages.stringKey"| B["Messages.java (UI)"]
    C["Core Business Logic"] -->|"Messages.stringKey"| D["Messages.java (Core)"]
    
    B -->|"NLS.initializeMessages()"| E["Eclipse NLS System"]
    D -->|"NLS.initializeMessages()"| E
    
    E -->|"Loads appropriate bundle"| F["User's Locale"]
    
    F -->|"de"| G["German Properties Files"]
    F -->|"fr"| H["French Properties Files"]
    F -->|"es"| I["Spanish Properties Files"]
    F -->|"default/en"| J["English Properties Files"]
    F -->|"other locales"| K["Other Language Files..."]
    
    G --> L["Localized UI"]
    H --> L
    I --> L
    J --> L
    K --> L
```

Sources: [name.abuchen.portfolio.ui/src/name/abuchen/portfolio/ui/Messages.java](), [name.abuchen.portfolio/src/name/abuchen/portfolio/Messages.java]()

## Conclusion

Portfolio Performance's internationalization architecture follows industry best practices by separating content from code, allowing for the addition of new languages without modifying application logic. The use of Eclipse's NLS system provides a robust foundation for multi-language support that handles locale detection, fallback mechanisms, and dynamic string formatting.

---


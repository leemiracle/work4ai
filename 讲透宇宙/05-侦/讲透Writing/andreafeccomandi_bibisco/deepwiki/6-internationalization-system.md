<!-- source: DeepWiki mcp.deepwiki.com · repo andreafeccomandi/bibisco · page 6 Internationalization System · fetched 2026-11-12 -->

# Internationalization System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .gitignore
- bibisco/app/components/error/error.html
- bibisco/app/components/error/error.js
- bibisco/app/resources/locale-cs.json
- bibisco/app/resources/locale-de.json
- bibisco/app/resources/locale-en.json
- bibisco/app/resources/locale-es.json
- bibisco/app/resources/locale-fr.json
- bibisco/app/resources/locale-it.json
- bibisco/app/resources/locale-pl.json
- bibisco/app/resources/locale-pt-br.json
- bibisco/app/resources/locale-pt-pt.json
- bibisco/app/resources/locale-ru.json
- bibisco/app/resources/locale-sr.json
- bibisco/app/resources/locale-tr.json
- bibisco/app/services/LocaleService.js
- bibisco/app/services/LoggerService.js

</details>



## Purpose and Scope

The Internationalization (i18n) System in bibisco enables the application to support multiple languages, allowing users to interact with the novel writing software in their preferred language. This system handles the translation of all text displayed in the user interface, including buttons, labels, messages, and tooltips. 

This document outlines the architecture and implementation of bibisco's internationalization system, including how language resources are organized, loaded, and applied throughout the application. For information about application settings and user preferences, see the Settings Management page [7.3](#7.3).

## System Architecture

The internationalization system in bibisco is built upon Angular's translation capabilities, with additional functionality to handle dynamic locale switching and integration with Electron.

```mermaid
graph TD
    A["UI Components"] --> B["$translate Service<br>(angular-translate)"]
    B --> C["LocaleService"]
    C --> D["Translation Resources"]
    D --> D1["locale-en.json"]
    D --> D2["locale-fr.json"]
    D --> D3["locale-es.json"]
    D --> D4["locale-de.json"]
    D --> D5["locale-it.json"]
    D --> D6["locale-pt-br.json"]
    D --> D7["locale-ru.json"]
    D --> D8["Other Languages"]
    
    C --> E["BibiscoPropertiesService"]
    E --> F["User Language Preference Storage"]
    
    C --> G["tmhDynamicLocale"]
    G --> H["Angular $locale"]
    
    C --> I["Electron IPC"]
    I --> J["Main Process<br>Context Menu Translations"]
```

**System Flow:**
1. The LocaleService initializes by retrieving the user's language preference from BibiscoPropertiesService
2. The appropriate language resource file is loaded through the $translate service
3. Angular's locale settings are updated via tmhDynamicLocale
4. UI components display text using translation keys through the $translate service
5. Context menu translations are sent to the Electron main process via IPC

Sources:
- [bibisco/app/services/LocaleService.js:16-38]()
- [bibisco/app/resources/locale-en.json:1-120]()

## Supported Languages

Bibisco currently supports the following languages:

| Language Code | Language Name | Resource File |
|---------------|---------------|--------------|
| en            | English       | locale-en.json |
| cs            | Czech         | locale-cs.json |
| de            | German        | locale-de.json |
| es            | Spanish       | locale-es.json |
| fr            | French        | locale-fr.json |
| it            | Italian       | locale-it.json |
| pl            | Polish        | locale-pl.json |
| pt-br         | Portuguese (Brazil) | locale-pt-br.json |
| pt-pt         | Portuguese (Portugal) | locale-pt-pt.json |
| ru            | Russian       | locale-ru.json |
| sr            | Serbian       | locale-sr.json |
| tr            | Turkish       | locale-tr.json |

Sources:
- [bibisco/app/resources/locale-en.json]()
- [bibisco/app/resources/locale-fr.json]()
- [bibisco/app/resources/locale-ru.json]()
- [bibisco/app/resources/locale-pl.json]()
- [bibisco/app/resources/locale-it.json]()
- [bibisco/app/resources/locale-pt-br.json]()
- [bibisco/app/resources/locale-es.json]()
- [bibisco/app/resources/locale-cs.json]()
- [bibisco/app/resources/locale-de.json]()
- [bibisco/app/resources/locale-tr.json]()
- [bibisco/app/resources/locale-sr.json]()

## Translation Resource Files

Translation resources are stored in JSON files located in the `bibisco/app/resources/` directory. Each language has its own file named `locale-[language-code].json`.

### Resource File Structure

Each resource file contains key-value pairs where:
- **Key**: A dot-notation identifier for the text element (e.g., `"jsp.common.button.save"`)
- **Value**: The translated text for that element in the specific language

```json
{
  "Application.anotherBibiscoInstanceIsRunning.title": "bibisco",
  "Application.anotherBibiscoInstanceIsRunning.text": "bibisco is already running!",
  "jsp.common.button.save": "save",
  "jsp.common.button.save.tooltip": "save (ENTER)",
  "save_tooltip": "save (CTRL+S)",
  "save_tooltip_mac": "save (CMD+S)"
}
```

### Key Naming Conventions

Translation keys follow specific conventions:
- **UI component prefixes**: `jsp.`, `js.`, `tag.` identify different types of UI components
- **Common elements**: Often prefixed with `common_`
- **Platform-specific variants**: Suffixed with `_mac` for macOS-specific text (e.g., different keyboard shortcuts)
- **Validation messages**: Prefixed with `validation.`
- **Tooltips**: Often end with `.tooltip`

Sources:
- [bibisco/app/resources/locale-en.json:1-121]()

## LocaleService Implementation

The LocaleService is the central component of the internationalization system, responsible for initializing and managing the application's locale settings.

```mermaid
sequenceDiagram
    participant App as "Application Bootstrap"
    participant LS as "LocaleService"
    participant BPS as "BibiscoPropertiesService"
    participant TS as "$translate Service"
    participant DL as "tmhDynamicLocale"
    participant IPC as "Electron IPC"
    
    App->>LS: Initialize
    LS->>BPS: getProperty('locale')
    BPS-->>LS: Return stored locale
    
    alt No stored locale
        LS->>TS: preferredLanguage()
        TS-->>LS: Return browser locale
        LS->>LS: calculatePreferredLocale()
    end
    
    LS->>TS: use(currentLocale)
    LS->>DL: set(currentLocale)
    
    Note over LS,TS: On $translateChangeSuccess event
    TS->>LS: Trigger event
    LS->>IPC: Send context menu translations
```

### Locale Initialization

When the application starts, LocaleService performs the following steps:

1. Retrieves the stored locale preference from BibiscoPropertiesService
2. If no preference is found, calculates a preferred locale based on the browser's language
3. Applies the selected locale to the Angular translation service
4. Sets Angular's dynamic locale for proper formatting of dates, numbers, etc.

Sources:
- [bibisco/app/services/LocaleService.js:16-36]()

### Translation Event Handling

LocaleService subscribes to Angular's `$translateChangeSuccess` event to perform additional actions when the locale changes:

1. Updates the HTML document's `lang` attribute
2. Translates context menu items and sends them to the Electron main process

Sources:
- [bibisco/app/services/LocaleService.js:38-75]()

## Integration with UI Components

UI components access translations through Angular's translation directives:

1. **Directive-based translations**: Using the `translate` directive in HTML templates
   ```html
   <button>{{ 'jsp.common.button.save' | translate }}</button>
   ```

2. **Dynamic translations**: Using the `$translate` service in JavaScript code
   ```javascript
   $translate('js.bibisco.loading.end.success').then(function(translation) {
     // Use translation
   });
   ```

### Error Messages and Translations

Error pages in bibisco also utilize the translation system to display localized error messages to users:

```html
<h1>
  {{"js.bibisco.loading.end.error" | translate}}
</h1>
```

Sources:
- [bibisco/app/components/error/error.html:1-3]()
- [bibisco/app/components/error/error.js:41-42]()

## Language Selection and Switching

The internationalization system supports:

1. **Initial language selection**: When a user first runs bibisco, they select their preferred language
2. **Project language selection**: Each project can have its own language setting (independent of the application UI language)
3. **Language switching**: Users can change the application language from the settings

When the language is changed, the LocaleService handles:
- Loading the new language resource file
- Updating Angular's locale settings
- Re-translating all UI components
- Updating context menu translations

Sources:
- [bibisco/app/services/LocaleService.js:84-99]()

## Special Handling for Context Menus

Context menus in Electron applications operate in a separate process from the main application UI. To handle this, LocaleService:

1. Translates all context menu items when the locale changes
2. Sends these translations to the Electron main process via IPC

```mermaid
graph TD
    A["LocaleService<br>($translateChangeSuccess event)"] --> B["$translate service"]
    B --> C["Translate context menu items"]
    C --> D["IPC.send('setContextMenuStringTable', ...)"]
    D --> E["Electron Main Process"]
    E --> F["Update context menu templates<br>with new translations"]
```

Sources:
- [bibisco/app/services/LocaleService.js:46-75]()

## Adding New Languages

Adding a new language to bibisco requires:

1. Creating a new translation file (`locale-[language-code].json`)
2. Translating all keys from an existing language file (typically English)
3. Adding the language to the supported languages list

The application automatically detects available languages based on the resource files present in the `resources` directory.

## Logging and Debugging

The internationalization system includes logging to help with debugging:

```javascript
LoggerService.debug('storedLocale = [' + currentLocale + ']');
```

These logs can be useful when troubleshooting issues with translations or locale settings.

Sources:
- [bibisco/app/services/LocaleService.js:25]()
- [bibisco/app/services/LoggerService.js:21-30]()

## Key Functions and Methods

The internationalization system includes several key methods:

1. **Language calculation**: `calculatePreferredLocale()` determines the best language based on browser settings
2. **Language switching**: `changeLanguage(locale)` allows changing the application language
3. **Locale validation**: `isLocaleSupported(locale)` checks if a language is supported
4. **Resource loading**: Angular's `$translate` service handles loading and caching translation resources

Sources:
- [bibisco/app/services/LocaleService.js]()

## Conclusion

Bibisco's internationalization system provides a robust framework for supporting multiple languages throughout the application. By leveraging Angular's translation capabilities and extending them with custom handling for Electron's context menus, the system delivers a seamless multilingual experience for users worldwide.

The design allows for easy addition of new languages and maintains separation between application UI language and project-specific language settings, accommodating the diverse needs of writers around the globe.

---


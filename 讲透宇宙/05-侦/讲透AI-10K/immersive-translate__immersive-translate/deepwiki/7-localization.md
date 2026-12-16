<!-- source: DeepWiki mcp.deepwiki.com · repo immersive-translate/immersive-translate · page 7 Localization · fetched 2026-11-19 -->

# Localization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [dist/chrome/_locales/zh_TW/messages.json](dist/chrome/_locales/zh_TW/messages.json)
- [dist/chrome/locales.json](dist/chrome/locales.json)
- [dist/firefox/_locales/zh_TW/messages.json](dist/firefox/_locales/zh_TW/messages.json)
- [dist/firefox/locales.json](dist/firefox/locales.json)

</details>



The localization system in Immersive Translate enables the extension to present its user interface in multiple languages, making it accessible to users worldwide. This document describes the technical implementation of the localization system, including file structure, translation key organization, and integration with UI components.

## File Structure

The localization system is driven by a central JSON file that contains all translation strings:

```
dist/chrome/locales.json
```

This file organizes translations by language code, with each language containing key-value pairs for all UI text:

```json
{
  "zh-TW": {
    "login": "登入",
    "translate": "翻譯",
    "browser.toggleTranslatePage": "翻譯網頁/顯示原文",
    ...
  },
  "hu": {
    "login": "Bejelentkezés",
    "translate": "Fordítsd le",
    "browser.toggleTranslatePage": "Weboldal lefordítása/eredeti szöveg megjelenítése",
    ...
  },
  ...
}
```

Sources: [dist/chrome/locales.json]()

## Translation Key Organization

The localization system uses a structured key naming convention:

1. **Base keys** for common UI elements:
   ```
   "login": "登入"
   "translate": "翻譯"
   ```

2. **Namespaced keys** for component-specific text:
   ```
   "browser.toggleTranslatePage": "翻譯網頁/顯示原文"
   "floatBall.translate": "點選翻譯該頁面"
   ```

3. **Hierarchical keys** for related functionality:
   ```
   "translationTheme.none": "無"
   "translationTheme.paper": "白紙陰影效果"
   ```

This organization makes the system maintainable and allows for logical grouping of related translations.

Sources: [dist/chrome/locales.json:66-245]()

## Supported Languages

The localization system supports multiple languages including:

- Traditional Chinese (zh-TW)
- Hungarian (hu)
- Many others implied by the extensive localization file

Each language has translations for all UI elements, error messages, settings labels, and feature descriptions.

Sources: [dist/chrome/locales.json:2-1002](), [dist/chrome/locales.json:1003-1467]()

## Localization System Architecture

The localization system follows this architecture:

```mermaid
flowchart TD
    A["Language Selection"] --> B["Browser Language Setting"]
    A --> C["User Preference"]
    A --> D["Default Fallback Language"]
    
    A --> E["Localization Service"]
    E --> F["Load locales.json"]
    F --> G["Extract Language Object"]
    G --> H["Translation Function"]
    
    H --> I["UI Component Rendering"]
    I1["Popup UI"] --> I
    I2["Options Page"] --> I
    I3["Context Menu"] --> I
    I4["Content Scripts"] --> I
    I5["Floating Ball"] --> I
```

The system first determines which language to use based on browser settings or user preference, loads the appropriate language object from `locales.json`, and provides a translation function that UI components can use to retrieve localized strings.

Sources: [dist/chrome/locales.json]()

## Translation Function Implementation

The translation function follows this lookup pattern:

```mermaid
flowchart LR
    A["UI Component"] --> B["Translation Request"]
    B --> C["Get Current Language"]
    C --> D["Look Up Key in Language Object"]
    D --> E["Translation Found?"]
    
    E -->|"Yes"| F["Return Translated String"]
    E -->|"No"| G["Try Fallback Language"]
    G --> H["Found in Fallback?"]
    
    H -->|"Yes"| I["Return Fallback Translation"]
    H -->|"No"| J["Return Key as Default"]
    
    F --> K["Render in UI"]
    I --> K
    J --> K
```

This ensures a graceful fallback mechanism if a translation is missing in the selected language.

Sources: [dist/chrome/locales.json]()

## Key Categories and Coverage

The localization system covers these functional areas:

1. **General UI**:
   - User account: `login`, `logout`, `manageAccount`
   - Actions: `translate`, `confirm`, `cancel`, `delete`
   - Navigation: `options`, `advanced`, `general`

2. **Browser Extension Integration**:
   - Page translation: `browser.toggleTranslatePage`, `browser.toggleTranslateTheWholePage`
   - File translation: `browser.translateLocalPdfFile`, `browser.translateLocalHtmlFile`
   - Navigation: `browser.openOptionsPage`, `browser.openAboutPage`

3. **Translation Services**:
   - Service names: `translationServices.google`, `translationServices.deepl`
   - Service descriptions: `translationServices.google.introduction`

4. **Display Themes**:
   - Theme options: `translationTheme.none`, `translationTheme.paper`
   - Loading indicators: `loadingTheme.spinner`, `loadingTheme.text`

5. **Features**:
   - Floating ball: `floatBallOptions.enable`, `floatBallOptions.clickType`
   - Subtitles: `subtitle.bilingual`, `subtitle.preTranslation`
   - Input translation: `enableInputTranslation`, `inputTargetLanguage`

6. **Status and Errors**:
   - Status messages: `translating`, `translated`
   - Error handling: `errorReason`, `networkError`, `unknownError`

Sources: [dist/chrome/locales.json:20-245](), [dist/chrome/locales.json:350-550](), [dist/chrome/locales.json:600-800]()

## Interface Language vs. Translation Target Language

It's important to note the distinction between:

1. **Interface Language** (`interface language`): Controls the language of the extension's UI elements
2. **Target Language** (`target`): The language that web content will be translated into

This separation allows users to have the extension interface in their preferred language while translating content to a different language of interest.

Sources: [dist/chrome/locales.json:76](), [dist/chrome/locales.json:110]()

## Translation Integration with Components

```mermaid
flowchart TD
    A["locales.json"] --> B["Language Objects"]
    B --> C["Localization Service"]
    
    C --> D["Browser Extension UI"]
    D1["Popup Interface"] --> D
    D2["Options Page"] --> D
    D3["Context Menu"] --> D
    
    C --> E["Content Scripts"]
    E1["Translation UI"] --> E
    E2["Status Messages"] --> E
    
    C --> F["Interactive Components"]
    F1["Floating Ball"] --> F
    F2["PDF Controls"] --> F
    F3["Subtitle Controls"] --> F
```

Each component requests translations for its UI elements through the localization service, which retrieves the appropriate strings from the current language object.

Sources: [dist/chrome/locales.json]()

## Maintaining the Localization System

### Adding a New Language

To add support for a new language:

1. Create a new language entry in `locales.json` using the appropriate ISO language code
2. Provide translations for all required keys
3. Ensure the language appears in the language selection UI

### Adding New Translation Keys

When developing new features:

1. Add new keys to all language objects in `locales.json`
2. Follow the established naming conventions
3. Provide translations for all supported languages

### Updating Existing Translations

To update translations:

1. Locate the language section in `locales.json`
2. Find the keys that need updating
3. Replace the translated text with the updated versions

Sources: [dist/chrome/locales.json]()

## HTML Support in Translations

Some translation strings support HTML markup for rich text formatting:

```json
"aboutIntro": "希望我們都能更加容易且愉悅地取得網際網路上更多的外語資訊 ❤️ ",
```

This allows for links, formatting, and other rich text elements in localized UI components.

Sources: [dist/chrome/locales.json:239-240]()

## Special Handling for Variables

The localization system supports variable substitution in translation strings:

```json
"lastSyncedAt": "上次檢查於 {date}",
```

This enables dynamic content within localized strings, such as dates, counts, and user-specific information.

Sources: [dist/chrome/locales.json:233]()

## Conclusion

The localization system in Immersive Translate provides a comprehensive framework for delivering a multilingual user interface. By organizing translations in a structured JSON file and implementing a robust lookup mechanism, the system ensures that the extension is accessible to users across different language backgrounds.

Understanding this system is essential for developers working on the extension, particularly when implementing new features that require UI text or when expanding language support.

---


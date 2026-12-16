<!-- source: DeepWiki mcp.deepwiki.com · repo immersive-translate/immersive-translate · page 4 User Interface · fetched 2026-11-19 -->

# User Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [dist/chrome/background.js](dist/chrome/background.js)
- [dist/chrome/content_script.js](dist/chrome/content_script.js)
- [dist/chrome/manifest.json](dist/chrome/manifest.json)
- [dist/chrome/options.js](dist/chrome/options.js)
- [dist/chrome/popup.js](dist/chrome/popup.js)
- [dist/firefox/background.js](dist/firefox/background.js)
- [dist/firefox/content_script.js](dist/firefox/content_script.js)
- [dist/firefox/manifest.json](dist/firefox/manifest.json)
- [dist/firefox/options.js](dist/firefox/options.js)
- [dist/firefox/popup.js](dist/firefox/popup.js)
- [dist/userscript/immersive-translate.user.js](dist/userscript/immersive-translate.user.js)
- [docs/options/index.html](docs/options/index.html)
- [docs/options/options.js](docs/options/options.js)

</details>



This document provides a technical overview of the user interface components in Immersive Translate. It covers the popup interface, options page, injected elements like translation controls, and the styling system used to display translations. For detailed information about the extension's core architecture, see [Architecture](#2).

## UI Component Architecture

The UI in Immersive Translate consists of several interconnected components that work together to provide a seamless translation experience.

### UI Components Overview Diagram

```mermaid
graph TD
    subgraph "Browser Extension UI Components"
        extIcon["Extension Icon"]
        popupUI["Popup Interface\n(popup.html/popup.js)"]
        optionsPage["Options Page\n(options.html/options.js)"]
        contextMenu["Context Menu\n(Managed by background.js)"]
        keyShortcuts["Keyboard Shortcuts\n(Defined in manifest.json)"]
    end
    
    subgraph "Web Page Injection"
        contentScripts["Content Scripts\n(content_script.js/content_start.js)"]
        translationUI["Translation UI Controls"]
        translatedContent["Translated Content Display"]
        floatBall["Float Ball"]
        modals["Modals & Tooltips"]
    end
    
    subgraph "Background Processes"
        bgScript["Background Service\n(background.js)"]
        transService["Translation Services"]
        storageSystem["Settings Storage"]
    end
    
    extIcon --> popupUI
    popupUI --> bgScript
    optionsPage --> bgScript
    contextMenu --> bgScript
    keyShortcuts --> bgScript
    
    bgScript --> contentScripts
    bgScript --> transService
    bgScript <--> storageSystem
    
    contentScripts --> translationUI
    contentScripts --> translatedContent
    contentScripts --> floatBall
    contentScripts --> modals
```

Sources:
- [dist/chrome/manifest.json:125-164]()
- [dist/firefox/manifest.json:115-127]()
- [dist/chrome/background.js:1-563]()
- [dist/chrome/content_script.js:1-558]()

## User Interaction Flow

The following diagram illustrates the typical user interaction flows with the extension's UI components:

```mermaid
sequenceDiagram
    participant User
    participant BrowserUI as "Browser UI"
    participant PopupUI as "Popup Interface"
    participant Background as "Background Service"
    participant ContentScript as "Content Scripts"
    participant WebPage as "Web Page"
    
    User->>BrowserUI: Click extension icon
    BrowserUI->>PopupUI: Load popup.html
    
    alt Quick Translation
        User->>PopupUI: Select translation action
        PopupUI->>Background: Send translation command
        Background->>ContentScript: Forward command
        ContentScript->>WebPage: Insert translation UI
        ContentScript->>Background: Request translation
        Background->>ContentScript: Return translation
        ContentScript->>WebPage: Display translated content
    else Configure Settings
        User->>PopupUI: Click settings icon
        PopupUI->>BrowserUI: Open options page
        User->>BrowserUI: Modify settings
        BrowserUI->>Background: Save settings
        Background->>ContentScript: Update with new configuration
    else Use Keyboard Shortcut
        User->>BrowserUI: Press keyboard shortcut
        BrowserUI->>Background: Trigger command
        Background->>ContentScript: Forward command
        ContentScript->>WebPage: Execute translation action
    end
```

Sources:
- [dist/chrome/popup.js:1-500]()
- [dist/firefox/popup.js:1-500]()
- [dist/chrome/background.js:400-500]()

## Popup Interface

The popup interface is the primary point of interaction for users, appearing when clicking the extension icon in the browser toolbar.

### Popup UI Layout

```mermaid
graph TD
    subgraph "Popup Interface"
        direction TB
        header["Header Section\n(Logo & Version)"]
        
        subgraph "Action Buttons"
            translateBtn["Translate Current Page"]
            translationMode["Translation Mode Selector"]
            serviceSelector["Translation Service Selector"]
        end
        
        subgraph "Secondary Controls"
            targetLang["Target Language Selector"]
            quickSettings["Quick Settings"]
            openOptions["Open Options Page Link"]
        end
    end
    
    header --> translateBtn
    translateBtn --> translationMode
    translationMode --> serviceSelector
    serviceSelector --> targetLang
    targetLang --> quickSettings
    quickSettings --> openOptions
```

The popup UI provides quick access to the extension's main functions:

- **Translation toggling**: Activate/deactivate translation for the current page
- **Service selection**: Choose between different translation services (Google, DeepL, OpenAI, etc.)
- **Language selection**: Select the target language for translation
- **Mode selection**: Choose between different translation display modes
- **Quick settings**: Access to commonly used settings
- **Links**: Open the full options page for detailed configuration

The popup interface is implemented in `popup.html` and `popup.js` for both Chrome and Firefox versions of the extension.

Sources:
- [dist/chrome/popup.js:1-558]()
- [dist/firefox/popup.js:1-558]()

## Options Page

The options page provides comprehensive configuration capabilities for the extension. It's accessible from the popup interface or through the browser's extension management page.

### Options Page Structure

```mermaid
graph TD
    subgraph "Options Page Sections"
        direction TB
        general["General Settings"]
        appearance["Appearance & Translation Display"]
        services["Translation Services Configuration"]
        advanced["Advanced Settings"]
        rules["Translation Rules (Site-specific)"]
        shortcuts["Keyboard Shortcuts"]
        about["About & Support"]
    end
    
    general --> appearance
    appearance --> services
    services --> advanced
    advanced --> rules
    rules --> shortcuts
    shortcuts --> about
```

Key configuration areas include:

1. **General Settings**: Default translation mode, target language, auto-translation
2. **Appearance Settings**: Theme selection for translated content, font settings
3. **Translation Services**: API keys and settings for various translation providers
4. **Translation Rules**: Configure site-specific translation behaviors
5. **Advanced Settings**: Cache settings, debugging options, performance settings

The options page is implemented using HTML, CSS, and JavaScript, with state management to handle user preferences.

Sources:
- [dist/chrome/options.js:1-558]()
- [dist/firefox/options.js:1-558]()
- [docs/options/index.html:1-57]()

## Injected UI Elements

The extension injects various UI elements into web pages to provide translation functionality and display translated content.

### Injected UI Components

```mermaid
graph TD
    subgraph "Injected UI Elements"
        direction TB
        transControls["Translation Controls"]
        floatBall["Floating Control Ball"]
        translatedContent["Translated Content Display"]
        tooltips["Tooltips & Helpers"]
        modals["Modal Dialogs"]
        errorToasts["Error Messages"]
    end
    
    subgraph "Translation Display States"
        dualView["Dual View\n(Original + Translation)"]
        translationOnly["Translation Only\nView"]
        originalOnly["Original Only\nView"]
    end
    
    transControls --> floatBall
    transControls --> translatedContent
    translatedContent --> tooltips
    translatedContent --> modals
    translatedContent --> errorToasts
    
    translatedContent --> dualView
    translatedContent --> translationOnly
    translatedContent --> originalOnly
```

These UI elements are created and managed by the content scripts (`content_script.js` and `content_start.js`). The content scripts manipulate the DOM to insert translation controls, display translated content, and provide feedback to the user.

Sources:
- [dist/chrome/content_script.js:1-558]()
- [dist/firefox/content_script.js:1-558]()

## Styling System

The extension implements a comprehensive styling system for translated content through CSS variables and selectors. The CSS is injected into web pages by the content scripts.

### CSS Theming Architecture

```mermaid
graph TD
    subgraph "CSS Styling System"
        cssVariables["CSS Variables\n(--immersive-translate-theme-*)"]
        stateSelectors["State Selectors\n([imt-state='dual'], etc.)"]
        themeSelectors["Theme Selectors\n(.immersive-translate-target-translation-theme-*)"]
        positioning["Position Selectors\n([imt-trans-position='before'])"]
    end
    
    subgraph "Translation Display Themes"
        underline["Underline Theme"]
        highlight["Highlight Theme"]
        dashed["Dashed Border Theme"]
        marker["Marker Theme"]
        blockquote["Blockquote Theme"]
        paper["Paper Theme"]
        mask["Mask/Blur Theme"]
    end
    
    cssVariables --> stateSelectors
    stateSelectors --> themeSelectors
    themeSelectors --> positioning
    
    themeSelectors --> underline
    themeSelectors --> highlight
    themeSelectors --> dashed
    themeSelectors --> marker
    themeSelectors --> blockquote
    themeSelectors --> paper
    themeSelectors --> mask
```

### Theme Implementation

The styling system uses CSS variables to define theme colors and properties:

```css
:root {
  --immersive-translate-theme-underline-borderColor: #72ece9;
  --immersive-translate-theme-highlight-backgroundColor: #ffff00;
  --immersive-translate-theme-marker-backgroundColor: #fbda41;
  /* Many more theme variables... */
}
```

CSS selectors control the display of translated content based on the translation state and theme:

```css
[imt-state="dual"] .immersive-translate-target-translation-theme-underline-inner {
  border-bottom: 1px solid var(--immersive-translate-theme-underline-borderColor) !important;
}

[imt-state="dual"] .immersive-translate-target-translation-theme-highlight-inner {
  background: var(--immersive-translate-theme-highlight-backgroundColor);
  box-decoration-break: clone;
  -webkit-box-decoration-break: clone;
}
```

The CSS also defines responsive styles, animations, and interactive elements like tooltips and modals.

Sources:
- [dist/chrome/content_script.js:1-557]()
- [dist/userscript/immersive-translate.user.js:129-686]()

## Context Menu Integration

The extension adds translation options to the browser's context menu, providing easy access to translation features when right-clicking on web content.

```mermaid
graph TD
    subgraph "Context Menu Structure"
        rootMenu["Immersive Translate"]
        translatePage["Translate This Page"]
        translateSelection["Translate Selection"]
        translateWithService["Translate with Specific Service"]
        showOriginal["Show Original"]
        options["Options"]
    end
    
    subgraph "Service-Specific Options"
        google["Google Translate"]
        deepL["DeepL"]
        openAI["OpenAI"]
        gemini["Gemini"]
        bing["Bing"]
        custom["Custom Services"]
    end
    
    rootMenu --> translatePage
    rootMenu --> translateSelection
    rootMenu --> translateWithService
    rootMenu --> showOriginal
    rootMenu --> options
    
    translateWithService --> google
    translateWithService --> deepL
    translateWithService --> openAI
    translateWithService --> gemini
    translateWithService --> bing
    translateWithService --> custom
```

The context menu is created and managed by the background script (`background.js`). It creates menu items and handles their click events, forwarding the appropriate actions to the content scripts.

Sources:
- [dist/chrome/background.js:1-557]()
- [dist/chrome/manifest.json:57-123]()
- [dist/firefox/manifest.json:47-113]()

## Keyboard Shortcuts

The extension provides numerous keyboard shortcuts for quick access to translation features. These are defined in the manifest files.

| Shortcut | Default | Action |
|----------|---------|--------|
| Alt+A | ✓ | Toggle translation for the current page |
| Alt+W | ✓ | Translate the whole page |
| (Customizable) | - | Toggle translation mode (original/translation only) |
| (Customizable) | - | Translate to page end immediately |
| (Customizable) | - | Translate only the main content |
| (Customizable) | - | Toggle translation mask |
| (Customizable) | - | Service-specific translation shortcuts |
| (Customizable) | - | Translate input box |

These shortcuts are registered in the manifest files and handled by the background script, which forwards the corresponding actions to the content scripts.

Sources:
- [dist/chrome/manifest.json:57-123]()
- [dist/firefox/manifest.json:47-113]()

## Float Ball Control

A unique UI element in Immersive Translate is the floating control ball that provides quick access to translation actions.

```mermaid
graph TD
    subgraph "Float Ball Functionality"
        floatBall["Floating Control Ball"]
        dragAndDrop["Drag & Drop Positioning"]
        expandCollapse["Expand/Collapse Controls"]
        
        subgraph "Available Actions"
            toggleTrans["Toggle Translation"]
            changeMode["Change Translation Mode"]
            settings["Quick Settings"]
            pin["Pin Position"]
        end
    end
    
    floatBall --> dragAndDrop
    floatBall --> expandCollapse
    expandCollapse --> toggleTrans
    expandCollapse --> changeMode
    expandCollapse --> settings
    expandCollapse --> pin
```

The float ball is injected into web pages by the content scripts and provides a non-intrusive way to access translation controls without opening the popup interface.

Sources:
- [dist/chrome/content_script.js:500-550]()
- [dist/firefox/content_script.js:500-550]()

## UI Localization

The extension's UI is localized in multiple languages, with translations for all UI elements stored in locale-specific message files. The manifest files define the default locale and the localization structure.

```mermaid
graph TD
    subgraph "Localization System"
        defaultLocale["Default Locale (en)"]
        manifestLocales["Manifest Localized Strings"]
        messageFiles["Locale-specific Message Files"]
        uiComponents["UI Components"]
    end
    
    defaultLocale --> manifestLocales
    manifestLocales --> messageFiles
    messageFiles --> uiComponents
```

The extension uses the browser's i18n API to retrieve localized strings based on the user's browser language. UI components display the appropriate translations for labels, tooltips, and other text elements.

Sources:
- [dist/chrome/manifest.json:1-10]()
- [dist/firefox/manifest.json:1-10]()
- [dist/userscript/immersive-translate.user.js:96-127]()

## Error Handling and Feedback

The UI includes components for displaying error messages, loading indicators, and user feedback. These components help users understand the translation status and any issues that occur.

```mermaid
graph TD
    subgraph "User Feedback Components"
        loadingSpinners["Loading Spinners"]
        errorToasts["Error Toast Messages"]
        tooltips["Tooltips & Help Text"]
        modals["Modal Dialogs"]
    end
    
    subgraph "Error Handling"
        apiErrors["API/Service Errors"]
        networkIssues["Network Issues"]
        permissionErrors["Permission Problems"]
        configErrors["Configuration Errors"]
    end
    
    apiErrors --> errorToasts
    networkIssues --> errorToasts
    permissionErrors --> modals
    configErrors --> tooltips
    
    errorToasts --> tooltips
```

The CSS for these components is defined in the injected CSS and includes styles for different states (loading, error, success). The components are dynamically created and managed by the content scripts.

Sources:
- [dist/chrome/content_script.js:406-557]()
- [dist/firefox/content_script.js:406-557]()
- [dist/userscript/immersive-translate.user.js:534-557]()

## Input Box Translation

The extension provides functionality to translate text within input boxes (textareas, input fields) through a specialized UI approach.

```mermaid
graph TD
    subgraph "Input Box Translation"
        inputSelector["Input Field Detection"]
        translateBtn["Translation Button Overlay"]
        translationModal["Translation Modal"]
        translationResult["Translated Result"]
    end
    
    inputSelector --> translateBtn
    translateBtn --> translationModal
    translationModal --> translationResult
    translationResult --> inputSelector
```

This feature allows users to translate text they're writing or editing directly within form fields, which is particularly useful for composing messages in foreign languages.

Sources:
- [dist/chrome/manifest.json:109-111]()
- [dist/chrome/content_script.js:559-686]()
- [dist/firefox/content_script.js:559-686]()

---


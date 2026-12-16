<!-- source: DeepWiki mcp.deepwiki.com · repo SillyTavern/SillyTavern · page 4 User Interface · fetched 2026-11-19 -->

# User Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [public/css/animations.css](public/css/animations.css)
- [public/css/popup-safari-fix.css](public/css/popup-safari-fix.css)
- [public/css/popup.css](public/css/popup.css)
- [public/script.js](public/script.js)
- [public/scripts/bookmarks.js](public/scripts/bookmarks.js)
- [public/scripts/group-chats.js](public/scripts/group-chats.js)
- [public/scripts/instruct-mode.js](public/scripts/instruct-mode.js)
- [public/scripts/personas.js](public/scripts/personas.js)
- [public/scripts/popup.js](public/scripts/popup.js)
- [public/scripts/power-user.js](public/scripts/power-user.js)
- [public/scripts/utils.js](public/scripts/utils.js)
- [public/scripts/world-info.js](public/scripts/world-info.js)
- [public/style.css](public/style.css)

</details>



The SillyTavern UI is a single-page application (SPA) built with jQuery and vanilla JavaScript. The interface centers around `#sheld` (the main chat container), `#chat` (the message display area), and a system of drawer-based side panels for configuration, character management, and extensions.

Related pages: [Event System and Module Communication](#2.3) for UI update mechanisms, [Chat Storage and Persistence](#5.2) for message data, [Extension Framework](#8) for extension UI integration.

---

## UI Architecture Overview

The UI is organized around a fixed viewport with absolute positioning. All interactive elements are managed through event delegation and a central event bus facilitated by `eventSource` [public/script.js:11-11]().

**DOM Structure and Key Entities**

```mermaid
graph TB
    body["document.body"]
    
    body --> preloader["#preloader"]
    body --> bg1["#bg1<br/>background-image layer<br/>z-index: -1"]
    body --> topBar["#top-bar<br/>z-index: 3005"]
    body --> topSettings["#top-settings-holder<br/>drawer containers"]
    body --> sheld["#sheld<br/>main chat container"]
    
    topBar --> versionDisplay["#version_display"]
    topBar --> userControls["user control buttons"]
    
    topSettings --> leftDrawer["#ai-config-button.drawer"]
    topSettings --> rightDrawer["right menu drawers"]
    
    leftDrawer --> leftNavPanel["#left-nav-panel<br/>AI config settings"]
    rightDrawer --> rmPrintBlock["#rm_print_characters_block<br/>character cards"]
    rightDrawer --> characterPopup["#character_popup<br/>character editor"]
    rightDrawer --> rmGroupChats["#rm_group_chats_block<br/>group editor"]
    
    sheld --> chat["#chat<br/>message list<br/>overflow-y: scroll"]
    sheld --> formSheld["#form_sheld"]
    
    formSheld --> sendForm["#send_form"]
    sendForm --> sendTextarea["#send_textarea<br/>message input"]
    sendForm --> leftSendForm["#leftSendForm<br/>left buttons"]
    sendForm --> rightSendForm["#rightSendForm<br/>right buttons"]
    
    body --> worldPopup["#world_popup<br/>World Info editor<br/>z-index: 3010"]
    body --> dialogues["#dialogue_popup<br/>modal dialogs"]
    
    chat --> mesTemplate[".mes elements<br/>generated from #message_template"]
```

Sources: [public/script.js:11-11]()

---

## Layout System

### Core Layout Structure

The `#sheld` container is positioned absolutely and sized to fill the viewport minus the top bar. Layout dimensions are controlled via CSS custom properties. The `power_user` object [public/scripts/power-user.js:116-157]() stores user preferences that dynamically update these styles via `applyPowerUserSettings` [public/script.js:94-94]().

**CSS Custom Properties**

| Variable | Purpose | Source Setting |
|----------|---------|----------------|
| `--sheldWidth` | `#sheld` width | `power_user.chat_width` |
| `--mainFontSize` | Base font size | `power_user.font_scale` |
| `--SmartThemeBlurStrength` | Backdrop blur | `power_user.blur_strength` |

Sources: [public/style.css:92-101](), [public/scripts/power-user.js:116-157](), [public/script.js:94-94]()

For details, see [Main UI Components and Layout](#4.1).

### Drawer System

Drawers slide over the main chat area and are controlled by the `.drawer` class. States are managed via `.openDrawer` and `.closedDrawer` classes. Pinned drawers (e.g., `#lm_button_panel_pin` and `#rm_button_panel_pin`) stay open regardless of interaction outside the panel.

Sources: [public/script.js:14-14]()

### Responsive Breakpoints

The UI adapts for mobile/tablet devices. Mobile adaptations include full-width layout and touch-optimized spacing defined in `mobile-styles.css`. Mobile detection is handled via the `isMobile()` helper [public/script.js:14-14]() which utilizes the `Bowser` library to parse user agents.

Sources: [public/script.js:14-14]()

---

## Character and Entity Display

### Character List Rendering

The character list is rendered by applying filters and generating entity blocks. The system supports searching, tagging, and folder-like organization via the `FilterHelper` architecture [public/scripts/filters.js:223-223]().

**Rendering Pipeline**

```mermaid
flowchart TB
    Trigger["printCharacters()"]
    
    Trigger --> PrintFilters["printTagFilters()"]
    PrintFilters --> GetEntities["getEntitiesList()"]
    
    GetEntities --> ApplyFilter["applyTagsOnCharacterSelect()"]
    
    GetEntities --> LoopEntities["For each entity"]
    LoopEntities --> CheckType{"entity.type"}
    
    CheckType -->|"character"| selectCharacter["selectCharacterById()"]
    CheckType -->|"group"| openGroup["openGroupById()"]
```

Sources: [public/scripts/tags.js:210-212](), [public/scripts/group-chats.js:30-31](), [public/scripts/power-user.js:26-26](), [public/scripts/filters.js:223-223]()

For details, see [Tags, Filtering, and Organization](#4.2).

---

## Chat Display

### Message Rendering

Messages are rendered and appended to `#chat`. The message creation process involves macro substitution via `substituteParams()` [public/script.js:88-88]() and formatting. DOM purification is performed using `DOMPurify` [public/script.js:4-4]() to ensure security.

**Message Creation Flow**

```mermaid
sequenceDiagram
    participant Caller as "script.js"
    participant Add as addOneMessage()
    participant Macros as substituteParams()
    participant DOM as "#chat"
    
    Caller->>Add: addOneMessage(mes, type)
    Add->>Macros: substituteParams(mes.mes)
    Macros-->>Add: Text with {{macros}} replaced
    
    Add->>DOM: append(element)
```

Sources: [public/script.js:88-88](), [public/script.js:4-4]()

### Reasoning Display

SillyTavern extracts and displays model "thinking" or reasoning steps. This is managed by the reasoning system, which can auto-parse reasoning from providers like DeepSeek or Claude, utilizing templates like `DEFAULT_REASONING_TEMPLATE` [public/scripts/power-user.js:66-66]().

Sources: [public/scripts/power-user.js:66-66]()

---

## Personas and User Identity

The persona system manages user avatars and descriptions. Personas can be positioned relative to the AI prompt using `persona_description_positions` [public/scripts/personas.js:88-98](). The `user_avatar` variable [public/scripts/personas.js:108-108]() tracks the currently active identity.

Sources: [public/scripts/personas.js:88-98](), [public/scripts/personas.js:108-108](), [public/scripts/personas.js:154-167]()

For details, see [Personas and User Identity](#4.3).

---

## Theming and Customization

### Theme System

Themes modify CSS custom properties to change the UI appearance. The `power_user` object [public/scripts/power-user.js:116-157]() stores these values (e.g., `main_text_color`, `blur_tint_color`), which are applied to the `document.documentElement`.

Sources: [public/scripts/power-user.js:159-168](), [public/scripts/power-user.js:177-177](), [public/scripts/power-user.js:116-157]()

For details, see [Backgrounds and Theming](#4.4).

---

## Localization and Internationalization

The UI uses an `i18n` system to manage translations. Text is localized using the `t()` function [public/scripts/i18n.js:23-23]() in JavaScript and `data-i18n` attributes in HTML.

Sources: [public/scripts/i18n.js:23-23]()

For details, see [Localization and Internationalization](#4.5).

---

## Keyboard Navigation and Accessibility

Accessibility features are integrated into the core UI modules, with `a11y.js` implementing MutationObservers for focus management and keyboard navigation support.

Sources: [public/script.js:14-14]()

For details, see [Accessibility and Keyboard Navigation](#4.6).

---

## Popup System

Standardized modal dialogs are managed via the `Popup` class [public/scripts/popup.js:97-97]() and `callGenericPopup` helper [public/scripts/popup.js:20-20](). These support various interaction patterns including text displays, confirmations, and user inputs.

**Popup Types**

| Type | Constant | Behavior |
|------|----------|----------|
| TEXT | `POPUP_TYPE.TEXT` | Information display with buttons |
| CONFIRM | `POPUP_TYPE.CONFIRM` | Focus on button controls (Yes/No) |
| INPUT | `POPUP_TYPE.INPUT` | Focus on input text field |
| DISPLAY | `POPUP_TYPE.DISPLAY` | Content display without buttons |

Sources: [public/scripts/popup.js:78-78](), [public/scripts/popup.js:20-20](), [public/scripts/popup.js:97-97]()

---


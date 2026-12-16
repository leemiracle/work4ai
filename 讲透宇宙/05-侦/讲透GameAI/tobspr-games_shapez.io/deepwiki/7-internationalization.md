<!-- source: DeepWiki mcp.deepwiki.com · repo tobspr-games/shapez.io · page 7 Internationalization · fetched 2026-11-12 -->

# Internationalization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- src/css/ingame_hud/standalone_advantages.scss
- src/css/main.scss
- src/css/states/main_menu.scss
- src/js/core/config.js
- src/js/game/hud/parts/standalone_advantages.js
- src/js/game/hud/parts/watermark.js
- src/js/game/modes/levels.js
- src/js/game/modes/regular.js
- src/js/platform/browser/game_analytics.js
- src/js/states/main_menu.js
- translations/base-cz.yaml
- translations/base-de.yaml
- translations/base-en.yaml
- translations/base-es.yaml
- translations/base-fr.yaml
- translations/base-it.yaml
- translations/base-kor.yaml
- translations/base-nl.yaml
- translations/base-no.yaml
- translations/base-pl.yaml
- translations/base-pt-BR.yaml
- translations/base-pt-PT.yaml
- translations/base-ru.yaml
- translations/base-tr.yaml
- translations/base-zh-CN.yaml
- translations/base-zh-TW.yaml

</details>



This document provides an overview of the internationalization (i18n) system in shapez.io, which enables the game to support multiple languages. It covers the translation file structure, how translations are loaded and accessed by the code, and how to add new languages to the game.

## Overview

The internationalization system in shapez.io allows the game to be playable in multiple languages. The system uses YAML files to store translations, a central translation accessor to retrieve text in the current language, and a language selection UI that allows players to change their preferred language.

Currently, the game supports numerous languages including:
- English (en)
- German (de)
- French (fr)
- Dutch (nl)
- Russian (ru)
- Chinese (zh-CN and zh-TW)
- Spanish (es)
- Portuguese (pt-BR and pt-PT)
- Polish (pl)
- Korean (kor)
- Turkish (tr)
- Czech (cz)
- Norwegian (no)
- Italian (it)

Sources:
- [translations/base-en.yaml:1-1033]()
- [translations/base-de.yaml:1-100]()
- [translations/base-fr.yaml:1-100]()
- [translations/base-nl.yaml:1-100]()
- [translations/base-ru.yaml:1-100]()
- [translations/base-pt-BR.yaml:1-100]()
- [translations/base-es.yaml:1-100]()

## Translation Architecture

Translation Architecture in shapez.io:

```mermaid
graph TD
    subgraph "Translation Files"
        YAML["YAML Translation Files<br>(base-*.yaml)"] --> JSON["JSON Translations<br>(Compiled at build time)"]
    end

    subgraph "Game Code"
        JSON --> LANGUAGES["LANGUAGES Object"]
        LANGUAGES --> T["T Translation Accessor"]
        CODE["Game Code"] --> T
    end

    subgraph "User Interface"
        SETTINGS["App Settings"] --> LANG_SETTING["Language Setting"]
        LANG_SETTING --> LANG_SELECTOR["Language Selector UI"]
        LANG_SELECTOR --> SETTINGS
    end

    LANG_SETTING --> LANGUAGES
```

Sources:
- [translations/base-en.yaml:1-20]()
- [src/js/states/main_menu.js:630-664]()

## Translation File Structure

The translation files are stored in YAML format in the `translations` directory. Each supported language has its own file, named according to the pattern `base-{language-code}.yaml`. The English translation file (`base-en.yaml`) serves as the reference for all other translations.

### YAML Structure and Organization

The translation files are organized in a hierarchical structure, with sections for different parts of the game:

```mermaid
graph TD
    ROOT["Translation File<br>Root"] --> STEAMPAGE["steamPage<br>(Steam store text)"]
    ROOT --> GLOBAL["global<br>(Common UI elements)"]
    ROOT --> MAINMENU["mainMenu<br>(Main menu UI)"]
    ROOT --> DIALOGS["dialogs<br>(Dialog windows)"]
    ROOT --> INGAME["ingame<br>(In-game UI)"]
    ROOT --> SHOP["shopUpgrades<br>(Upgrade shop)"]
    ROOT --> BUILDINGS["buildings<br>(Building names/descriptions)"]
    ROOT --> STORY["storyRewards<br>(Level completion text)"]

    GLOBAL --> LOADING["loading: 'Loading'"]
    GLOBAL --> ERROR["error: 'Error'"]
    GLOBAL --> SUFFIX["suffix (k, M, B, T)"]
    GLOBAL --> TIME["time formats"]

    MAINMENU --> PLAY["play: 'Play'"]
    MAINMENU --> CONTINUE["continue: 'Continue'"]
    MAINMENU --> NEWGAME["newGame: 'New Game'"]
```

Sources:
- [translations/base-en.yaml:23-1033]()

### Translation Keys and Placeholders

The translation system supports several special syntaxes for dynamic content:

1. **Placeholders**: Text surrounded by angle brackets (e.g., `<x>`, `<key>`, `<percentage>`) will be replaced at runtime with dynamic values.

Example:
```yaml
playerCount: <playerCount> players like you are playing shapez on Steam right now
```

2. **HTML Content**: Some translation strings contain HTML markup for formatting or links.

Example:
```yaml
intro: >-
    Get the full game <strong>now</strong> to unlock:<ul>
        <li>All 26 levels + infinite Freeplay</li>
        <li>22 new buildings</li>
        <li>...</li>
    </ul>
```

3. **YAML Anchors and References**: The YAML files use anchors (`&name`) and references (`*name`) to avoid duplication of common strings.

Sources:
- [translations/base-en.yaml:9-19]()
- [translations/base-en.yaml:122-143]()

## Language Selection and Switching

The game allows players to change the language through the main menu. The language selection process works as follows:

```mermaid
sequenceDiagram
    participant User
    participant UI as "Language Selection UI"
    participant Settings as "App Settings"
    participant Translator as "Translation System"
    participant Storage as "Storage"

    User->>UI: Click language button
    UI->>Settings: Get current language
    Settings->>Storage: Read language setting
    Storage-->>Settings: Return current language
    Settings-->>UI: Return current language
    UI->>UI: Show language options dialog
    User->>UI: Select new language
    UI->>Settings: updateLanguage(value)
    Settings->>Storage: Save new language
    Settings->>Translator: Load new language translations
    Translator-->>Settings: Language loaded
    
    alt Restart Required
        Settings->>UI: Show restart required dialog
        User->>UI: Confirm restart
        UI->>UI: Restart application
    end
    
    UI->>UI: Update language icon
```

The language selector is accessible from the top-right corner of the main menu. When a new language is selected:

1. The app's language setting is updated using `app.settings.updateLanguage(value)`
2. If a restart is required to apply the change, the user is prompted
3. The language icon in the UI is updated

Sources:
- [src/js/states/main_menu.js:630-664]()
- [src/js/states/main_menu.js:119-121]()

## Using Translations in Code

Translations are accessed in the code using the `T` object, which follows the hierarchical structure of the YAML files. The `T` object is imported from the translations module:

```javascript
import { T } from "../translations";
```

Then, translations are accessed using dot notation:

```javascript
// Access a simple translation
const playButtonText = T.mainMenu.play; // "Play"

// Access a nested translation
const dialogTitle = T.dialogs.confirmSavegameDelete.title; // "Confirm deletion"
```

Example with placeholders:
```javascript
// Translation key: savegameLevel: Level <x>
const levelText = T.mainMenu.savegameLevel.replace("<x>", levelNumber);
```

Sources:
- [src/js/states/main_menu.js:106-111]()
- [src/js/states/main_menu.js:384-438]()
- [src/js/game/hud/parts/standalone_advantages.js:1-9]()
- [src/js/game/hud/parts/watermark.js:1-5]()

## Adding New Languages

According to the comments in the translation files, adding a new language to the game requires assistance from the game developer:

```yaml
#  Adding a new language:
#
#    If you want to add a new language, ask me in the Discord and I will setup
#    the basic structure so the game also detects it.
```

This suggests that adding a new language involves more than just creating a new translation file – it also requires changes to the game code to detect and load the new language.

### Translation Guidelines

When translating the game to a new language, there are several important guidelines to follow:

1. **Do not replace placeholders**: Keep placeholders like `<key>` intact, as they will be replaced at runtime with dynamic values.
2. **Maintain YAML structure**: The hierarchical structure of the YAML file must be preserved.
3. **Test thoroughly**: After translation, test the game in the new language to ensure all text displays correctly.
4. **Preserve HTML markup**: Some translations contain HTML markup for formatting, which should be preserved.

Sources:
- [translations/base-en.yaml:9-19]()

## Internationalization in Analytics

The game's analytics system also takes language into account. When tracking events, the current language is included in the data sent to the analytics server. This helps the developers understand which languages are most used and where to focus translation efforts.

Sources:
- [src/js/platform/browser/game_analytics.js:26-65]()

## Language Formatting Considerations

Different languages have different formatting conventions for numbers, dates, and times. The translation system supports these differences through specific formatting keys:

```yaml
# How big numbers are rendered, e.g. "10,000"
thousandsDivider: ","

# What symbol to use to separate the integer part from the fractional part of a number, e.g. "0.4"
decimalSeparator: "."

# The suffix for large numbers, e.g. 1.3k, 400.2M, etc.
suffix:
    thousands: k
    millions: M
    billions: B
    trillions: T
```

These formatting options are used throughout the game to ensure numbers and other formatted values are displayed according to the conventions of the current language.

Sources:
- [translations/base-en.yaml:55-69]()
- [translations/base-de.yaml:25-35]()
- [translations/base-fr.yaml:25-35]()

## Technical Implementation Details

When the game starts, it loads the translations for the current language. The language selection is stored in the app settings and persists between game sessions. 

The main menu includes a language selection button (`languageChoose`) that displays an icon based on the current language:

```javascript
// Update language icon
this.htmlElement.querySelector("button.languageChoose").setAttribute("data-languageIcon", value);
```

The language selector button is styled with CSS to display an icon representing the current language:

```css
.languageChoose {
    background-color: #222428 !important;
    background-size: contain !important;
    background-position: center center !important;
}
```

Sources:
- [src/js/states/main_menu.js:651-664]()
- [src/css/states/main_menu.scss:44-52]()

## Conclusion

The internationalization system in shapez.io is robust and flexible, allowing the game to be played in numerous languages. The system uses YAML files for translations, a central translation accessor for code usage, and a user-friendly language selection UI.

Adding new languages requires coordination with the game developer, but the process is well-documented and supported by the community.

---


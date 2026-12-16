<!-- source: DeepWiki mcp.deepwiki.com · repo ramjke/Translumo · page 7 Localization and Internationalization · fetched 2026-11-17 -->

# Localization and Internationalization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/Translumo/Resources/Localization/lang.en-US.xaml](src/Translumo/Resources/Localization/lang.en-US.xaml)
- [src/Translumo/Resources/Localization/lang.ru-RU.xaml](src/Translumo/Resources/Localization/lang.ru-RU.xaml)

</details>



This document covers Translumo's localization and internationalization system, which provides multi-language support for the user interface. The system uses WPF ResourceDictionary files to manage localized strings and integrates with the application's MVVM architecture to display translated content.

For information about language detection and translation capabilities, see [Language System](#2.2). For UI component implementation details, see [User Interface Architecture](#2.3).

## Localization Architecture

Translumo implements localization using WPF's ResourceDictionary system with XAML-based string resources. The localization infrastructure supports dynamic language switching and integrates with the application's overall language management system.

```mermaid
graph TB
    subgraph "Localization Resources"
        enUS["lang.en-US.xaml<br/>English Strings"]
        ruRU["lang.ru-RU.xaml<br/>Russian Strings"]
        other["Additional Language<br/>Resource Files"]
    end
    
    subgraph "WPF Application Layer"
        app["App.xaml.cs<br/>Application Entry Point"]
        resources["Application.Resources<br/>ResourceDictionary Collection"]
        binding["Data Binding System<br/>{DynamicResource}"]
    end
    
    subgraph "UI Components"
        settings["SettingsView<br/>Configuration Interface"]
        chat["ChatWindowView<br/>Translation Display"]
        tray["System Tray<br/>Context Menus"]
        dialogs["Dialog Windows<br/>Installation/Error Messages"]
    end
    
    subgraph "Localization Keys"
        generic["Str.Generic.*<br/>Common UI Elements"]
        navigation["Str.Navigation.*<br/>Menu Items"]
        languages["Str.Languages.*<br/>Language Names"]
        stages["Str.Stages.*<br/>Process Messages"]
    end
    
    %% Resource loading flow
    app --> resources
    enUS --> resources
    ruRU --> resources
    other --> resources
    
    %% Key organization
    resources --> generic
    resources --> navigation
    resources --> languages
    resources --> stages
    
    %% UI binding flow
    binding --> settings
    binding --> chat
    binding --> tray
    binding --> dialogs
    
    %% Resource consumption
    generic --> binding
    navigation --> binding
    languages --> binding
    stages --> binding
    
    style resources fill:#e1f5fe,stroke:#01579b,stroke-width:2px
    style binding fill:#f3e5f5,stroke:#4a148c,stroke-width:2px
```

**Sources:** [src/Translumo/Resources/Localization/lang.en-US.xaml:1-166](), [src/Translumo/Resources/Localization/lang.ru-RU.xaml:1-165]()

## Resource Dictionary Structure

The localization system uses XAML ResourceDictionary files located in `src/Translumo/Resources/Localization/`. Each language file contains `system:String` entries with standardized key names and localized values.

### File Organization

| Language | File Path | Coverage |
|----------|-----------|----------|
| English (US) | `lang.en-US.xaml` | Primary language, complete coverage |
| Russian | `lang.ru-RU.xaml` | Complete translation |
| Additional | `lang.{culture}.xaml` | Extensible for new languages |

### ResourceDictionary Structure

```mermaid
graph LR
    subgraph "XAML ResourceDictionary"
        header["ResourceDictionary Declaration<br/>xmlns definitions"]
        entries["system:String Entries<br/>x:Key + Content"]
        sections["Organized Comment Sections<br/>Logical Grouping"]
    end
    
    subgraph "Key Categories"
        generic["Generic<br/>Str.Login, Str.Password"]
        titles["Window Titles<br/>Str.Title.*"]
        tray["Tray Menu<br/>Str.Tray.*"]
        settings["Settings UI<br/>Str.*Settings.*"]
        hotkeys["Hotkey Descriptions<br/>Str.Hotkeys.*"]
        languages["Language Names<br/>Str.Languages.*"]
        stages["Installation Stages<br/>Str.Stages.*"]
    end
    
    header --> entries
    entries --> sections
    sections --> generic
    sections --> titles
    sections --> tray
    sections --> settings
    sections --> hotkeys
    sections --> languages
    sections --> stages
    
    style entries fill:#e8f5e8,stroke:#2e7d32,stroke-width:2px
    style sections fill:#fff3e0,stroke:#ef6c00,stroke-width:2px
```

**Sources:** [src/Translumo/Resources/Localization/lang.en-US.xaml:1-5](), [src/Translumo/Resources/Localization/lang.ru-RU.xaml:1-5]()

## Key Naming Conventions

The localization system uses a hierarchical naming convention for resource keys, enabling logical organization and easy maintenance.

### Key Structure Pattern

```
Str.{Section}.{Component}[.{Subsection}]
```

### Key Categories

| Category | Pattern | Example | Purpose |
|----------|---------|---------|---------|
| Generic | `Str.{Name}` | `Str.Login` | Common UI elements |
| Window Titles | `Str.Title.{Window}` | `Str.Title.SettingWindow` | Window captions |
| Tray Menu | `Str.Tray.{Action}` | `Str.Tray.ShowHideSettings` | System tray items |
| Chat Window | `Str.Chat.{State}` | `Str.Chat.WindowLocked` | Translation display |
| Language Settings | `Str.LangSettings.{Field}` | `Str.LangSettings.SourceLang` | Language configuration |
| Hotkeys | `Str.Hotkeys.{Function}` | `Str.Hotkeys.SelectArea` | Keyboard shortcuts |
| Appearance | `Str.AppearanceSettings.{Property}` | `Str.AppearanceSettings.FontColor` | UI customization |
| OCR Settings | `Str.OcrSettings.{Engine}` | `Str.OcrSettings.TesseractOcr` | Text recognition |
| Navigation | `Str.Navigation.{Section}` | `Str.Navigation.Languages` | Menu navigation |
| Languages | `Str.Languages.{Language}` | `Str.Languages.English` | Language display names |
| Installation | `Str.Stages.{Process}` | `Str.Stages.CheckPyModules` | Setup workflows |

### Special Formatting

The system supports special formatting features:

- **Line breaks**: `xml:space="preserve"` with `&#13;` for newlines
- **Bold text**: `&lt;Bold&gt;...&lt;/Bold&gt;` markup within strings  
- **Parameter placeholders**: `{0}`, `{1}` for string formatting

**Sources:** [src/Translumo/Resources/Localization/lang.en-US.xaml:6-165](), [src/Translumo/Resources/Localization/lang.ru-RU.xaml:6-164]()

## UI Integration Flow

The localization system integrates with WPF's data binding mechanism to provide dynamic string resolution throughout the user interface.

```mermaid
graph TB
    subgraph "Resource Loading"
        startup["Application Startup<br/>App.xaml.cs"]
        culture["Culture Detection<br/>System.Globalization"]
        load["ResourceDictionary Loading<br/>Dynamic Resource Resolution"]
    end
    
    subgraph "XAML Binding"
        elements["UI Elements<br/>TextBlock, Button, etc."]
        binding["DynamicResource Binding<br/>{DynamicResource Str.Key}"]
        resolver["Resource Resolver<br/>WPF Framework"]
    end
    
    subgraph "Runtime Updates"
        langswitch["Language Switch Event<br/>Settings Change"]
        dictswap["Dictionary Replacement<br/>Resource Collection Update"]
        refresh["UI Refresh<br/>Automatic Rebinding"]
    end
    
    subgraph "Localization Coverage"
        windows["Main Windows<br/>Settings, Chat, About"]
        menus["Context Menus<br/>Tray, Right-click"]
        notifications["Notifications<br/>System Messages"]
        dialogs["Dialog Boxes<br/>Installation, Errors"]
    end
    
    %% Loading flow
    startup --> culture
    culture --> load
    load --> resolver
    
    %% Binding flow
    elements --> binding
    binding --> resolver
    resolver --> windows
    resolver --> menus
    resolver --> notifications
    resolver --> dialogs
    
    %% Dynamic updates
    langswitch --> dictswap
    dictswap --> resolver
    resolver --> refresh
    refresh --> elements
    
    style resolver fill:#e1f5fe,stroke:#01579b,stroke-width:2px
    style binding fill:#f3e5f5,stroke:#4a148c,stroke-width:2px
```

**Sources:** [src/Translumo/Resources/Localization/lang.en-US.xaml:16-47](), [src/Translumo/Resources/Localization/lang.ru-RU.xaml:16-47]()

## Language Support Coverage

The localization system provides comprehensive coverage for all major UI components and user interactions.

### UI Component Coverage

| Component | Key Prefix | Coverage | Examples |
|-----------|------------|----------|----------|
| **Window Titles** | `Str.Title.*` | Complete | Settings, Browser windows |
| **System Tray** | `Str.Tray.*` | Complete | Show/Hide, Exit commands |
| **Chat Window** | `Str.Chat.*` | Complete | Lock status, instruction messages |
| **Settings Pages** | `Str.*Settings.*` | Complete | Language, Appearance, OCR, Proxy |
| **Navigation Menu** | `Str.Navigation.*` | Complete | Languages, Appearance, OCR, Hotkeys |
| **Hotkey Descriptions** | `Str.Hotkeys.*` | Complete | All keyboard shortcuts and help text |
| **Installation Dialogs** | `Str.Stages.*` | Complete | Python modules, language packs |
| **Language Names** | `Str.Languages.*` | Extensive | 33+ language display names |
| **Error Messages** | Various prefixes | Comprehensive | Installation, configuration errors |
| **About Window** | `Str.About.*` | Complete | Author credits, project links |

### Language Display Names

The system includes localized display names for all supported translation languages:

```mermaid
graph LR
    subgraph "European Languages"
        euro["English, Russian, German<br/>French, Italian, Spanish<br/>Portuguese, Polish, etc."]
    end
    
    subgraph "Asian Languages"  
        asian["Japanese, Korean<br/>Chinese (Simplified)<br/>Vietnamese, Thai"]
    end
    
    subgraph "Additional Languages"
        other["Arabic, Persian<br/>Turkish, Greek<br/>Indonesian, etc."]
    end
    
    subgraph "Resource Keys"
        keys["Str.Languages.English<br/>Str.Languages.Japanese<br/>Str.Languages.Arabic<br/>...33+ languages"]
    end
    
    euro --> keys
    asian --> keys  
    other --> keys
    
    style keys fill:#e8f5e8,stroke:#2e7d32,stroke-width:2px
```

### Installation and Configuration Messages

The localization system provides extensive coverage for installation workflows and configuration processes:

- **Python module installation**: EasyOCR, PyTorch dependency management
- **Windows language pack installation**: OCR and TTS capabilities  
- **Error handling**: Installation failures, permission issues
- **Progress indicators**: Multi-step installation processes
- **User confirmations**: Space requirements, restart notifications

**Sources:** [src/Translumo/Resources/Localization/lang.en-US.xaml:99-155](), [src/Translumo/Resources/Localization/lang.ru-RU.xaml:99-155]()
<!-- source: DeepWiki mcp.deepwiki.com · repo wong2/chatgpt-google-extension · page 4 User Configuration · fetched 2026-11-19 -->

# User Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/config.ts](src/config.ts)
- [src/options/App.tsx](src/options/App.tsx)
- [src/options/ProviderSelect.tsx](src/options/ProviderSelect.tsx)

</details>



This document provides a detailed overview of the user configuration system within the ChatGPT for Google extension. It covers how users can customize their experience through various settings, how these configurations are stored, and how they affect the extension's behavior. For information about provider-specific configurations such as API keys, see [Provider System](#3).

## Configuration Overview

The ChatGPT for Google extension provides several customization options that allow users to control when and how the AI assistant responds, along with interface preferences. These settings are managed through a dedicated options page accessible from the extension menu.

```mermaid
graph TD
    subgraph "User Configuration Components"
        UserConfig["UserConfig Interface"]
        ConfigStorage["Browser Storage"]
        OptionsUI["Options UI"]
    end

    subgraph "Configuration Options"
        TriggerMode["TriggerMode\n(Always, QuestionMark, Manually)"]
        ThemeSettings["Theme\n(Auto, Light, Dark)"]
        LanguageOptions["Language Settings\n(Auto, English, etc.)"]
        ProviderSettings["Provider Settings\n(ChatGPT, OpenAI API)"]
    end

    UserConfig -->|defines| TriggerMode
    UserConfig -->|defines| ThemeSettings
    UserConfig -->|defines| LanguageOptions
    
    OptionsUI -->|updates| UserConfig
    UserConfig <-->|stored in| ConfigStorage
    
    ProviderSettings -.->|related to| UserConfig
```

Sources: [src/config.ts:4-44](). [src/options/App.tsx:5-12]()

## Configuration Data Model

The user configuration system uses TypeScript enums and interfaces to define the available options and their possible values. This provides type safety and makes it easier to maintain the codebase.

### Core Configuration Types

```mermaid
classDiagram
    class UserConfig {
        triggerMode: TriggerMode
        theme: Theme
        language: Language
    }
    
    class TriggerMode {
        <<enumeration>>
        Always
        QuestionMark
        Manually
    }
    
    class Theme {
        <<enumeration>>
        Auto
        Light
        Dark
    }
    
    class Language {
        <<enumeration>>
        Auto
        English
        Chinese
        Spanish
        French
        Korean
        Japanese
        German
        Portuguese
    }
    
    UserConfig --> TriggerMode: uses
    UserConfig --> Theme: uses
    UserConfig --> Language: uses
```

Sources: [src/config.ts:4-47]()

### Default Configuration Values

The extension provides sensible defaults to ensure a good out-of-the-box experience:

| Configuration | Default Value | Description |
|---------------|--------------|-------------|
| `triggerMode` | `TriggerMode.Always` | ChatGPT is queried on every search |
| `theme` | `Theme.Auto` | Theme follows system preference |
| `language` | `Language.Auto` | Language is auto-detected |

Sources: [src/config.ts:40-44]()

## Configuration Storage and Retrieval

The user's configuration is persisted in the browser's local storage using the WebExtension API. Two main functions handle the storage operations:

1. `getUserConfig()`: Retrieves the current configuration from storage, applying default values for missing options
2. `updateUserConfig()`: Updates specific configuration options in storage

```mermaid
sequenceDiagram
    participant UI as Options UI
    participant Config as Config Module
    participant Browser as Browser Storage API
    
    UI->>Config: Call getUserConfig()
    Config->>Browser: browser.storage.local.get()
    Browser-->>Config: Return stored values
    Config->>Config: Apply defaults using lodash.defaults
    Config-->>UI: Return complete UserConfig
    
    UI->>Config: Call updateUserConfig(updates)
    Config->>Browser: browser.storage.local.set(updates)
    Browser-->>Config: Confirm update
    Config-->>UI: Update complete
```

Sources: [src/config.ts:48-56]()

## Configuration User Interface

The options page provides an intuitive interface for users to modify their configuration. It is implemented as a React component in `App.tsx` with the following sections:

1. Trigger Mode selection (radio buttons)
2. Theme selection (radio buttons)
3. Language selection (dropdown)
4. Provider selection (separate component)

Each section includes appropriate descriptions to help users understand the impact of their choices.

```mermaid
componentDiagram
    component "App" {
        component "OptionsPage" {
            component "TriggerModeSection" {
                [Radio.Group]
            }
            component "ThemeSection" {
                [Radio.Group]
            }
            component "LanguageSection" {
                [Select]
            }
            component "ProviderSection" {
                [ProviderSelect]
            }
        }
    }
    
    [useEffect] --> "App" : Loads initial config
    [getUserConfig] --> [useEffect] : Provides config
    [TriggerModeSection] --> [onTriggerModeChange] : Triggers update
    [ThemeSection] --> [onThemeChange] : Triggers update
    [LanguageSection] --> [onLanguageChange] : Triggers update
    [updateUserConfig] --> [Browser.storage.local] : Persists changes
```

Sources: [src/options/App.tsx:17-149]()

## Trigger Modes in Detail

The Trigger Mode setting is a key configuration that determines when the extension will query ChatGPT. Three options are available:

| Mode | Description | Implementation |
|------|-------------|---------------|
| `Always` | ChatGPT is queried automatically on every search | The content script sends a query without user intervention |
| `QuestionMark` | ChatGPT is queried when the search query ends with a question mark (?) | The content script checks if the query ends with "?" before sending |
| `Manually` | ChatGPT is queried only when the user clicks a button | The content script adds a button and only sends the query when clicked |

The UI presents these options with descriptive text to help users choose:

```typescript
export const TRIGGER_MODE_TEXT = {
  [TriggerMode.Always]: { title: 'Always', desc: 'ChatGPT is queried on every search' },
  [TriggerMode.QuestionMark]: {
    title: 'Question Mark',
    desc: 'When your query ends with a question mark (?)',
  },
  [TriggerMode.Manually]: {
    title: 'Manually',
    desc: 'ChatGPT is queried when you manually click a button',
  },
}
```

Sources: [src/config.ts:10-20]()

## Theme Configuration

The theme configuration controls the visual appearance of the extension's UI elements. It offers three options:

1. `Auto`: Automatically follows the system's color scheme
2. `Light`: Forces light mode
3. `Dark`: Forces dark mode

The theme is implemented using the Geist UI library's theming system, where the selected theme is applied to the `GeistProvider` component.

```mermaid
sequenceDiagram
    participant User
    participant OptionsUI as Options UI
    participant Storage as Browser Storage
    participant App as App Component
    participant GeistProvider
    
    User->>OptionsUI: Select theme option
    OptionsUI->>Storage: updateUserConfig({theme})
    Storage-->>OptionsUI: Confirm update
    
    Note over App: On component mount
    App->>Storage: getUserConfig()
    Storage-->>App: Return config with theme
    App->>App: Set theme state
    
    Note over App: For Theme.Auto
    App->>App: detectSystemColorScheme()
    App->>GeistProvider: Apply themeType
    GeistProvider->>User: Render with selected theme
```

Sources: [src/options/App.tsx:151-171]()

## Language Settings

The language setting allows users to specify which language ChatGPT should use in its responses. The default `Auto` option will typically result in ChatGPT responding in the same language as the query, while other options force responses in a specific language.

Supported languages include:
- Auto (default)
- English
- Chinese
- Spanish
- French
- Korean
- Japanese
- German
- Portuguese

The language setting is implemented as a dropdown select in the options UI.

Sources: [src/config.ts:28-38]() [src/options/App.tsx:116-132]()

## Provider Configuration Integration

While the provider configuration (selection between ChatGPT webapp and OpenAI API) is technically part of the user configuration system, it has a more complex UI and storage pattern due to the additional settings required for the OpenAI API (API key and model selection).

The `ProviderSelect` component handles this configuration and is integrated into the options page UI. For detailed information about the provider system, see [Provider System](#3).

Sources: [src/options/ProviderSelect.tsx:1-102]() [src/options/App.tsx:133-136]()

## Configuration Flow in the Extension

The following diagram illustrates how configuration values flow through the extension system:

```mermaid
graph TD
    subgraph "User Actions"
        UA1["Change Settings in Options UI"]
        UA2["Install Extension"]
    end
    
    subgraph "Configuration System"
        Config["config.ts Module"]
        Storage["Browser.storage.local"]
        Defaults["Default Configuration Values"]
    end
    
    subgraph "Extension Components"
        Background["Background Service"]
        ContentScript["Content Script"]
        ProviderSystem["Provider System"]
    end
    
    UA1 -->|"updateUserConfig()"| Config
    UA2 -->|First Run| Defaults
    
    Config -->|"Write"| Storage
    Storage -->|"Read via getUserConfig()"| Config
    Defaults -->|"Applied to missing values"| Config
    
    Config -->|"Provides triggerMode"| ContentScript
    Config -->|"Provides theme"| ContentScript
    Config -->|"Provides language"| Background
    Config -->|"Provides provider settings"| ProviderSystem
    
    ContentScript -->|"Determines when to query"| Background
    Background -->|"Uses configured provider"| ProviderSystem
```

Sources: [src/config.ts:1-96]() [src/options/App.tsx:1-173]()

## Impact of Configuration on User Experience

Each configuration option significantly affects the user experience:

1. **Trigger Mode**: Controls the balance between convenience and control. `Always` provides immediate results but may use more API calls, while `Manually` gives the user complete control but requires additional clicks.

2. **Theme**: Ensures visual comfort across different lighting conditions and personal preferences.

3. **Language**: Allows users to receive responses in their preferred language, improving accessibility and usability for non-English users.

4. **Provider**: Gives users flexibility to choose between the free ChatGPT service or the more reliable OpenAI API (which requires an API key and incurs costs).

These configuration options work together to create a customized experience that matches each user's specific needs and preferences.

---


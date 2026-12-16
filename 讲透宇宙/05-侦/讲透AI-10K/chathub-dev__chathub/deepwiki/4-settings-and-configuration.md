<!-- source: DeepWiki mcp.deepwiki.com · repo chathub-dev/chathub · page 4 Settings and Configuration · fetched 2026-11-19 -->

# Settings and Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/app/components/Settings/Blockquote.tsx](src/app/components/Settings/Blockquote.tsx)
- [src/app/components/Settings/ChatGPTAPISettings.tsx](src/app/components/Settings/ChatGPTAPISettings.tsx)
- [src/app/components/Settings/ChatGPTWebSettings.tsx](src/app/components/Settings/ChatGPTWebSettings.tsx)
- [src/app/components/Settings/ClaudeAPISettings.tsx](src/app/components/Settings/ClaudeAPISettings.tsx)
- [src/app/components/Settings/ClaudeWebappSettings.tsx](src/app/components/Settings/ClaudeWebappSettings.tsx)
- [src/app/components/Settings/PerplexityAPISettings.tsx](src/app/components/Settings/PerplexityAPISettings.tsx)
- [src/app/pages/SettingPage.tsx](src/app/pages/SettingPage.tsx)
- [src/services/user-config.ts](src/services/user-config.ts)

</details>



This document provides comprehensive technical documentation of the settings and configuration system in ChatHub. It covers how user settings are managed, stored, and presented in the UI, as well as the structure of bot-specific configurations.

For information about settings related to premium features, see [Premium Features](#5).

## Overview

The settings system in ChatHub allows users to configure multiple chatbot integrations, user interface preferences, and application behavior. All settings are defined in a central `UserConfig` type and stored in the browser's sync storage for persistence across sessions.

```mermaid
graph TD
    subgraph "Settings System"
        UserConfig["UserConfig Type"]
        StorageAPI["Browser.storage.sync API"]
        SettingsPage["SettingPage Component"]
        BotSettings["Bot-Specific Setting Components"]
        
        UserConfig --> StorageAPI
        StorageAPI --> SettingsPage
        SettingsPage --> BotSettings
    end
    
    subgraph "State Flow"
        getUserConfig["getUserConfig()"]
        updateUserConfig["updateUserConfig()"]
        updateConfigValue["updateConfigValue()"]
        
        getUserConfig --> SettingsPage
        SettingsPage --> updateConfigValue
        updateConfigValue --> updateUserConfig
        updateUserConfig --> StorageAPI
    end
```

**Diagram: Settings System Overview**

Sources: [src/services/user-config.ts:89-125](), [src/app/pages/SettingPage.tsx:52-90]()

## User Configuration System

The user configuration is managed through a centralized type definition and persistent storage system.

### Configuration Storage

All user settings are stored in the browser's sync storage, which synchronizes settings across devices where the user is signed in. This is handled through the browser's extension API.

The configuration schema is defined in `userConfigWithDefaultValue` object in the `user-config.ts` file, which provides default values for all settings.

```mermaid
graph LR
    subgraph "User Configuration Management"
        userConfigWithDefaultValue["userConfigWithDefaultValue Object"]
        UserConfig["UserConfig Type"]
        getBrowserStorage["Browser.storage.sync.get()"]
        setBrowserStorage["Browser.storage.sync.set()"]
        getUserConfig["getUserConfig() Function"]
        updateUserConfig["updateUserConfig() Function"]
        
        userConfigWithDefaultValue --> UserConfig
        getBrowserStorage --> getUserConfig
        getUserConfig --> UserConfig
        UserConfig --> updateUserConfig
        updateUserConfig --> setBrowserStorage
    end
```

**Diagram: User Configuration Storage System**

Sources: [src/services/user-config.ts:58-85](), [src/services/user-config.ts:89-125]()

### Configuration Schema

The `UserConfig` type defines all configurable options, including:

- API keys and endpoints for various chatbots
- Mode selections for each bot (Web, API, etc.)
- Model selections for specific bots
- UI preferences
- Feature enablement flags

Key configuration properties include:

| Configuration Category | Examples | Description |
|------------------------|-------------------------------------------------|------------------------------------------|
| API Credentials | `openaiApiKey`, `claudeApiKey`, `geminiApiKey` | API keys for different services |
| API Endpoints | `openaiApiHost` | Custom API endpoints |
| Bot Modes | `chatgptMode`, `claudeMode`, `perplexityMode` | Operating mode for each bot |
| Model Selection | `chatgptApiModel`, `claudeApiModel` | AI model selection for each bot |
| Feature Flags | `chatgptWebAccess`, `claudeWebAccess` | Enable/disable specific features |
| UI Preferences | `startupPage`, `enabledBots` | UI customization options |

Sources: [src/services/user-config.ts:58-85](), [src/services/user-config.ts:6-55]()

### Configuration Management Functions

Two primary functions manage the user configuration:

1. `getUserConfig()`: Retrieves the current configuration from browser storage, applies defaults for missing values, and handles migrations for deprecated settings.

2. `updateUserConfig()`: Stores configuration updates in browser storage.

Sources: [src/services/user-config.ts:89-125]()

## Settings UI Implementation

The settings UI is implemented through a dedicated page component and various subcomponents.

```mermaid
graph TD
    subgraph "Settings Page Component Structure"
        SettingPage["SettingPage Component"]
        ChatBotSettingPanel["ChatBotSettingPanel"]
        
        SettingPage -->|"renders"| StartupConfig["Startup Page Config"]
        SettingPage -->|"renders"| EnabledBotsSettings["EnabledBotsSettings"]
        SettingPage -->|"renders multiple"| ChatBotSettingPanel
        SettingPage -->|"renders"| ShortcutPanel["ShortcutPanel"]
        SettingPage -->|"renders"| ExportDataPanel["ExportDataPanel"]
        
        ChatBotSettingPanel -->|"conditionally renders"| ChatGPTSettings["ChatGPT Settings Components"]
        ChatBotSettingPanel -->|"conditionally renders"| ClaudeSettings["Claude Settings Components"]
        ChatBotSettingPanel -->|"conditionally renders"| BingSettings["Bing Settings"]
        ChatBotSettingPanel -->|"conditionally renders"| GeminiSettings["Gemini Settings"]
        ChatBotSettingPanel -->|"conditionally renders"| PerplexitySettings["Perplexity Settings"]
        
        ChatGPTSettings -->|"mode-based"| ChatGPTAPISettings
        ChatGPTSettings -->|"mode-based"| ChatGPTWebSettings
        ChatGPTSettings -->|"mode-based"| ChatGPTAzureSettings
        ChatGPTSettings -->|"mode-based"| ChatGPTPoeSettings
        ChatGPTSettings -->|"mode-based"| ChatGPTOpenRouterSettings
        
        ClaudeSettings -->|"mode-based"| ClaudeAPISettings
        ClaudeSettings -->|"mode-based"| ClaudeWebappSettings
        ClaudeSettings -->|"mode-based"| ClaudePoeSettings
        ClaudeSettings -->|"mode-based"| ClaudeOpenRouterSettings
    end
```

**Diagram: Settings Page Component Structure**

Sources: [src/app/pages/SettingPage.tsx:52-214](), [src/app/pages/SettingPage.tsx:43-50]()

### Settings Page Component 

The `SettingPage` component:

1. Loads the user configuration on mount via `getUserConfig()`
2. Manages a local state copy of the configuration
3. Tracks whether changes have been made ("dirty" state)
4. Provides an `updateConfigValue()` function to update the local configuration state
5. Provides a `save()` function to persist changes to browser storage
6. Renders various settings panels for different bot types and general settings

The settings UI is organized into logical sections:
- Startup page selection
- Enabled chatbots configuration
- Individual bot settings panels
- Shortcut panel
- Data export panel

Sources: [src/app/pages/SettingPage.tsx:52-96](), [src/app/pages/SettingPage.tsx:97-200]()

### Bot-Specific Settings

Each bot has a dedicated settings panel that conditionally renders different components based on the selected mode (Web, API, etc.).

#### Mode Selection Flow

```mermaid
graph TD
    subgraph "Bot Mode Selection Flow"
        SettingPage["SettingPage Component"]
        RadioGroup["RadioGroup Component"]
        ModeEnum["Mode Enum (ChatGPTMode, ClaudeMode, etc.)"]
        
        SettingPage -->|"renders"| RadioGroup
        ModeEnum -->|"provides options"| RadioGroup
        RadioGroup -->|"onChange"| updateConfigValue["updateConfigValue()"]
        updateConfigValue -->|"updates"| userConfig["Local UserConfig State"]
        userConfig -->|"determines"| SettingsComponent["Bot-Specific Settings Component"]
    end
```

**Diagram: Bot Mode Selection Flow**

Sources: [src/app/pages/SettingPage.tsx:116-132](), [src/app/pages/SettingPage.tsx:134-148]()

The mode selection pattern is consistent across bots:

1. A `RadioGroup` component displays available modes from an enum (e.g., `ChatGPTMode`, `ClaudeMode`)
2. Based on the selected mode, the appropriate settings component is conditionally rendered
3. Each settings component receives the current `userConfig` and the `updateConfigValue` function

Examples of bot-specific settings:

#### ChatGPT

ChatGPT supports multiple modes:
- Web application mode (`webapp`)
- API mode (`api`)
- Azure OpenAI mode (`azure`)
- Poe mode (`poe`)
- OpenRouter mode (`openrouter`)

Each mode has specific settings:
- Web mode: Model selection
- API mode: API key, host, model, and system message
- Azure mode: API key, instance name, and deployment name

Sources: [src/app/pages/SettingPage.tsx:116-132](), [src/app/components/Settings/ChatGPTWebSettings.tsx:12-32](), [src/app/components/Settings/ChatGPTAPISettings.tsx:14-56]()

#### Claude

Claude supports multiple modes:
- Web application mode (`webapp`)
- API mode (`api`)
- Poe mode (`poe`)
- OpenRouter mode (`openrouter`)

Each mode has specific settings:
- Web mode: Automatically uses current browser login
- API mode: API key and model selection
- Poe mode: Model selection

Sources: [src/app/pages/SettingPage.tsx:134-148](), [src/app/components/Settings/ClaudeWebappSettings.tsx:12-25](), [src/app/components/Settings/ClaudeAPISettings.tsx:13-39]()

#### Bing

Bing settings include conversation style selection (Precise, Balanced, Creative).

Sources: [src/app/pages/SettingPage.tsx:174-186]()

#### Gemini

Gemini settings include API key configuration.

Sources: [src/app/pages/SettingPage.tsx:150-173]()

#### Perplexity

Perplexity supports multiple modes:
- Web application mode (`webapp`)
- API mode (`api`)

API mode includes API key configuration.

Sources: [src/app/pages/SettingPage.tsx:187-196](), [src/app/components/Settings/PerplexityAPISettings.tsx:12-42]()

## Save and Persistence Workflow

When a user updates settings:

1. The `updateConfigValue()` function updates the local state and marks the page as "dirty"
2. A save button appears at the bottom of the page
3. When clicked, the `save()` function:
   - Processes any necessary modifications to the configuration (like normalizing API hosts)
   - Requests necessary browser permissions (for API hosts)
   - Calls `updateUserConfig()` to persist changes to browser storage
   - Reloads the page to apply changes

```mermaid
graph TD
    subgraph "Settings Save Flow"
        UserInteraction["User Changes Setting"]
        UpdateLocal["updateConfigValue()"]
        DirtyState["Set Dirty State"]
        SaveButton["Show Save Button"]
        SaveClick["User Clicks Save"]
        SaveFunction["save()"]
        ProcessConfig["Process Configuration"]
        RequestPermissions["Request Browser Permissions"]
        PersistConfig["updateUserConfig()"]
        Reload["Reload Page"]
        
        UserInteraction --> UpdateLocal
        UpdateLocal --> DirtyState
        DirtyState --> SaveButton
        SaveButton --> SaveClick
        SaveClick --> SaveFunction
        SaveFunction --> ProcessConfig
        ProcessConfig --> RequestPermissions
        RequestPermissions --> PersistConfig
        PersistConfig --> Reload
    end
```

**Diagram: Settings Save Workflow**

Sources: [src/app/pages/SettingPage.tsx:61-89](), [src/app/pages/SettingPage.tsx:201-210]()

## Web Access Configuration

Some bots support web access functionality, which allows them to browse the internet for information. This is controlled through dedicated configuration flags:

- `chatgptWebAccess`: Controls web access for ChatGPT
- `claudeWebAccess`: Controls web access for Claude

These settings are part of the `UserConfig` type and are toggled through the settings UI.

Sources: [src/services/user-config.ts:77-78]()

## Enabled Bots Configuration

Users can select which chatbots they want to enable in the interface. This is managed through the `enabledBots` property in the `UserConfig` and configured using the `EnabledBotsSettings` component.

By default, the first 8 bots defined in the `CHATBOTS` constant are enabled.

Sources: [src/services/user-config.ts:73](), [src/app/pages/SettingPage.tsx:113]()

## Configuration Migration and Backwards Compatibility

The `getUserConfig()` function includes logic to handle configuration migrations and backwards compatibility:

- Converting deprecated model names to current ones
- Setting default modes based on existing configuration
- Ensuring API model selections are valid

This ensures that when the application is updated with new configuration options, existing user settings continue to work correctly.

Sources: [src/services/user-config.ts:91-114]()

## Integration with Browser Storage

All configuration is stored in `Browser.storage.sync`, which is provided by the WebExtension API. This allows settings to sync across devices where the user is signed in with the same browser account.

The actual storage and retrieval is abstracted through the `getUserConfig()` and `updateUserConfig()` functions, which handle serialization, deserialization, and defaults management.

Sources: [src/services/user-config.ts:89-125]()

---


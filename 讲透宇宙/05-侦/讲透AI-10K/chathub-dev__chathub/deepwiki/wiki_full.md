# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [README_IN.md](README_IN.md)
- [README_JA.md](README_JA.md)
- [README_ZH-CN.md](README_ZH-CN.md)
- [README_ZH-TW.md](README_ZH-TW.md)
- [_locales/in/messages.json](_locales/in/messages.json)
- [manifest.config.ts](manifest.config.ts)
- [package.json](package.json)
- [screenshots/stream-logo.jpg](screenshots/stream-logo.jpg)
- [src/background/index.ts](src/background/index.ts)
- [yarn.lock](yarn.lock)

</details>



ChatHub is a browser extension that serves as an all-in-one client for interacting with multiple AI chatbot services. It provides a unified interface for communicating with various AI models including ChatGPT, Bing Chat, Google Bard, Claude, and numerous open-source models through a single application.

This page introduces the high-level architecture and key components of the ChatHub codebase. For detailed information about specific subsystems, please refer to their dedicated wiki pages.

Sources: [README.md:1-64](), [manifest.config.ts:1-83]()

## Key Features and Capabilities

ChatHub integrates multiple chatbot services with the following core features:

- Multi-bot interface for comparing responses from different AI models
- Support for proprietary services (ChatGPT, Bing, Claude, Bard) and open-source models
- Multiple access methods (Web APIs, browser automation, direct API)
- Conversation history management
- Prompt library for storing and reusing prompts
- Markdown and code highlighting
- Import/export functionality
- Theme customization including dark mode
- Web access for bots that support browsing

Sources: [README.md:25-37]()

## System Architecture

ChatHub is structured as a Chrome browser extension with several key architectural components:

```mermaid
flowchart TD
    subgraph "Browser Environment"
        Browser["Chrome/Edge Browser"]
        Browser --> |"Hosts"| Extension["ChatHub Extension"]
    end
    
    subgraph "Extension Components"
        Manifest["Manifest Configuration\n[manifest.config.ts]"] --> Background["Background Service\n[src/background/index.ts]"]
        Manifest --> UI["User Interface\n[React Components]"]
        
        Background --> |"Opens/Manages"| UI
        
        UI --> StateManagement["State Management\n[Jotai Atoms]"]
        UI --> BotSystem["Bot Implementation System"]
        UI --> Settings["Settings System"]
        
        StateManagement <--> BotSystem
        StateManagement <--> Settings
        
        BotSystem --> |"Communicates with"| ExternalAPIs["External Chat Services"]
    end
    
    ExternalAPIs --> ChatGPT["ChatGPT\n(Web/API/Azure)"]
    ExternalAPIs --> Bing["Bing Chat"]
    ExternalAPIs --> Claude["Claude\n(Web/API)"]
    ExternalAPIs --> Bard["Google Bard"]
    ExternalAPIs --> OpenSource["Open Source Models\n(Llama2, Vicuna, etc)"]
```

The extension consists of the following main components:

1. **Manifest Configuration**: Defines extension permissions, content scripts, and browser integration aspects.
2. **Background Service**: Manages the extension's lifecycle, handles browser events, and facilitates communication.
3. **User Interface**: React-based components for rendering the chat interface and settings.
4. **State Management**: Uses Jotai atoms to maintain application state.
5. **Bot Implementation System**: Handles communication with various AI services.
6. **Settings System**: Manages user configuration and preferences.

Sources: [manifest.config.ts:1-83](), [background/index.ts:1-50](), [package.json:1-114]()

## Extension Integration

ChatHub integrates with the browser through several mechanisms:

```mermaid
flowchart TD
    subgraph "Browser Integration"
        Extension["Chrome Extension"]
        
        Extension --> Toolbar["Browser Toolbar Button"]
        Extension --> Commands["Keyboard Commands\n(Alt+J/Command+J)"]
        Extension --> ContentScripts["Content Scripts\n(page injection)"]
        Extension --> SidePanel["Browser Side Panel"]
        
        Toolbar --> |"Triggers"| OpenApp["Open App Function"]
        Commands --> |"Triggers"| OpenApp
        
        OpenApp --> |"Creates/Activates"| AppTab["ChatHub App Tab"]
    end
    
    subgraph "Network Permission Layer"
        Extension --> |"Requests"| Permissions["Host Permissions"]
        Permissions --> |"Allows access to"| APIHosts["Chat API Hosts\n(openai.com, bing.com, etc)"]
    end
```

Key integration points:

1. **Browser Action**: A toolbar button that opens the ChatHub application
2. **Keyboard Shortcuts**: Custom keyboard commands (Alt+J/Command+J) to quickly activate the app
3. **Content Scripts**: JavaScript injected into specific web pages for enhanced functionality
4. **Side Panel**: Integration with Chrome's side panel feature
5. **Host Permissions**: Access to various AI service domains

The background service worker handles these integration points and manages the application's lifecycle.

Sources: [manifest.config.ts:16-52](), [background/index.ts:11-40]()

## Bot Implementation System

ChatHub uses a factory pattern to create different bot instances based on the selected bot type:

```mermaid
classDiagram
    class AbstractBot {
        <<abstract>>
        +sendMessage(text)
        +stopGenerating()
        +getModelName()
        +getBotId()
    }
    
    class BotFactory {
        +createBot(botId, options)
    }
    
    class ChatGPTBot {
        +sendMessage(text)
        +stopGenerating()
    }
    
    class BingBot {
        +sendMessage(text)
        +stopGenerating()
    }
    
    class ClaudeBot {
        +sendMessage(text)
        +stopGenerating()
    }
    
    class BardBot {
        +sendMessage(text)
        +stopGenerating()
    }
    
    BotFactory --> AbstractBot : creates
    AbstractBot <|-- ChatGPTBot : extends
    AbstractBot <|-- BingBot : extends
    AbstractBot <|-- ClaudeBot : extends
    AbstractBot <|-- BardBot : extends
    
    ChatGPTBot <|-- ChatGPTWebBot : extends
    ChatGPTBot <|-- ChatGPTAPIBot : extends
    ChatGPTBot <|-- ChatGPTAzureBot : extends
    
    ClaudeBot <|-- ClaudeWebBot : extends
    ClaudeBot <|-- ClaudeAPIBot : extends
```

Each bot implementation provides specific functionality for interacting with its respective AI service, while sharing common interfaces and behaviors through the abstract base class. For more detailed information on the bot system, see [Bot System](#2).

Sources: [README.md:39-53]()

## State Management

ChatHub uses Jotai, an atomic state management library, to handle application state:

```mermaid
flowchart LR
    subgraph "State Atoms"
        ChatFamily["Chat State Atom Family\n(per bot conversation)"]
        ThemeAtom["Theme Settings Atom"]
        LayoutAtom["Layout Preferences Atom"]
        LicenseAtom["License/Premium Status Atom"]
        UserConfigAtom["User Configuration Atom"]
    end
    
    subgraph "UI Components"
        ChatComponents["Chat Interface Components"]
        SettingsComponents["Settings Components"]
        LayoutComponents["Layout Components"]
        PremiumComponents["Premium Feature Components"]
    end
    
    subgraph "Storage Layer"
        BrowserStorage["Browser Storage\n(chrome.storage API)"]
    end
    
    ChatFamily <--> ChatComponents
    ThemeAtom <--> LayoutComponents
    LayoutAtom <--> LayoutComponents
    LicenseAtom <--> PremiumComponents
    UserConfigAtom <--> SettingsComponents
    
    ChatFamily <--> BrowserStorage
    ThemeAtom <--> BrowserStorage
    LayoutAtom <--> BrowserStorage
    LicenseAtom <--> BrowserStorage
    UserConfigAtom <--> BrowserStorage
```

The state management system:

1. Uses atom families to create individual state containers for each chat conversation
2. Persists state to browser storage for data retention between sessions
3. Synchronizes state across different components of the application
4. Maintains configuration settings and user preferences

For more information about the user interface and state management, see [User Interface](#3).

Sources: [package.json:74-76]()

## Build System

ChatHub uses a modern frontend build system with the following key components:

- **Vite**: Fast build tool and development server
- **TypeScript**: Type-safe JavaScript code
- **React**: UI component library
- **TailwindCSS**: Utility-first CSS framework
- **CRXJS**: Chrome extension build plugin for Vite

The build process compiles TypeScript files, processes CSS, bundles JavaScript modules, and outputs an extension package that can be loaded into Chrome or Edge browsers.

```mermaid
flowchart LR
    SourceCode["Source Code\n(TypeScript/React)"] --> Vite["Vite Build System"]
    TailwindCSS["TailwindCSS"] --> Vite
    CRXJS["CRXJS Vite Plugin"] --> Vite
    
    Vite --> |"Processes"| TypeScript["TypeScript Compilation"]
    Vite --> |"Processes"| CSS["CSS Processing"]
    Vite --> |"Generates"| Manifest["Manifest.json"]
    
    TypeScript --> Bundle["JavaScript Bundle"]
    CSS --> Bundle
    
    Bundle --> |"Packaged into"| ExtensionDist["Extension Distribution\n(dist folder)"]
    Manifest --> ExtensionDist
    
    ExtensionDist --> |"Loaded into"| Browser["Chrome/Edge Browser"]
```

For more details about the build system and development workflow, see [Build System](#1.2).

Sources: [package.json:6-9](), [manifest.config.ts:1-83]()

## Summary

ChatHub is a sophisticated browser extension that provides a unified interface for interacting with multiple AI chat services. Its architecture is designed to be modular and extensible, allowing for easy addition of new bot implementations and features. The system leverages modern web technologies like React and Jotai to create a responsive and feature-rich user experience.

The following sections of this wiki provide more detailed information about each of the subsystems mentioned in this overview:

- [Extension Architecture](#1.1): Details of the Chrome extension structure
- [Build System](#1.2): Development workflow and build process
- [Bot System](#2): In-depth look at the bot implementation system
- [User Interface](#3): UI component architecture and design
- [Settings and Configuration](#4): User configuration management
- [Premium Features](#5): Premium license features and implementation

---

# Page: Extension Architecture

# Extension Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [manifest.config.ts](manifest.config.ts)
- [screenshots/stream-logo.jpg](screenshots/stream-logo.jpg)
- [src/background/index.ts](src/background/index.ts)

</details>



This document explains the architecture of the ChatHub Chrome extension, including its manifest configuration and background service worker. It covers how the extension is structured, how it integrates with the browser, and the key components that enable its functionality within Chrome's extension framework.

For information about the build system and development workflow, see [Build System](#1.2).

## Extension Structure Overview

ChatHub is built as a Chrome extension using Manifest V3. The extension consists of several key architectural components:

```mermaid
graph TD
    Manifest["Manifest Configuration"] --> Metadata["Extension Metadata"]
    Manifest --> Permissions["Permissions"]
    Manifest --> Background["Background Service Worker"]
    Manifest --> ContentScripts["Content Scripts"]
    Manifest --> Commands["Commands/Shortcuts"]
    Manifest --> SidePanel["Side Panel"]
    Manifest --> NetRules["Network Rules"]
    
    Background -->|"Handles"| Events["Browser Events"]
    Events --> ActionClicked["Extension Icon Clicked"]
    Events --> CommandTriggered["Keyboard Shortcuts"]
    Events --> ExtensionInstalled["Extension Installed"]
    Events --> MessageReceived["Messages from Content"]
    
    ContentScripts -->|"Runs in"| ChatGPT["chat.openai.com"]
```

Sources: [manifest.config.ts:1-83](), [src/background/index.ts:1-51]()

## Manifest Configuration

The manifest configuration is defined in `manifest.config.ts` using the `defineManifest` function from `@crxjs/vite-plugin`. This configuration file generates the `manifest.json` that Chrome reads to understand the extension's capabilities and requirements.

### Key Manifest Components

```mermaid
graph TD
    ManifestFile["manifest.config.ts"] -->|"Defines"| MetadataSection["Metadata Section"]
    ManifestFile -->|"Defines"| PermissionsSection["Permissions Section"]
    ManifestFile -->|"Defines"| BackgroundSection["Background Section"]
    ManifestFile -->|"Defines"| ContentSection["Content Scripts Section"]
    ManifestFile -->|"Defines"| CommandsSection["Commands Section"]
    ManifestFile -->|"Defines"| DeclarativeNetSection["Declarative Net Request Section"]
    
    MetadataSection --> Name["App Name, Version, Icons"]
    
    PermissionsSection --> CorePerms["Core Permissions"]
    PermissionsSection --> HostPerms["Host Permissions"]
    
    CorePerms --> Storage["storage & unlimitedStorage"]
    CorePerms --> SidePanelPerm["sidePanel"]
    CorePerms --> NetRequestPerm["declarativeNetRequestWithHostAccess"]
    CorePerms --> ScriptingPerm["scripting"]
    
    HostPerms --> BingHost["*.bing.com"]
    HostPerms --> OpenAIHost["*.openai.com"]
    HostPerms --> BardHost["bard.google.com"]
    HostPerms --> OtherHosts["other AI providers"]
    
    BackgroundSection --> ServiceWorker["Service Worker: src/background/index.ts"]
    
    ContentSection --> ChatGPTProxy["ChatGPT Inpage Proxy"]
    
    CommandsSection --> OpenAppCmd["open-app shortcut"]
    
    DeclarativeNetSection --> RuleSets["Rule Sets"]
    RuleSets --> BingRules["Bing Rules"]
    RuleSets --> DDGRules["DuckDuckGo Rules"]
    RuleSets --> OtherRules["Other Services Rules"]
```

Sources: [manifest.config.ts:3-83]()

### Permissions Table

The extension requires specific permissions to function properly:

| Permission | Purpose |
|------------|---------|
| `storage` | Store user settings and conversations |
| `unlimitedStorage` | Access larger storage allowance for chat history |
| `sidePanel` | Display the extension in Chrome's side panel |
| `declarativeNetRequestWithHostAccess` | Modify network requests for API integration |
| `scripting` | Execute scripts in browser contexts |

Sources: [manifest.config.ts:32]()

### Host Permissions

The extension requires access to various domains to connect to different AI services:

| Host Permission | Service |
|-----------------|---------|
| `https://*.bing.com/` | Bing Chat |
| `https://*.openai.com/` | ChatGPT |
| `https://bard.google.com/` | Google Bard |
| `https://*.claude.ai/` | Claude |
| `https://*.anthropic.com/` | Anthropic API |
| `https://*.poe.com/` | Poe |
| `https://*.chathub.gg/` | ChatHub services |
| `https://*.duckduckgo.com/` | DuckDuckGo for search |
| Optional: `https://*/*` | Web access feature |

Sources: [manifest.config.ts:21-31]()

## Background Service Worker

The background service worker is the central nervous system of the extension, handling events and coordinating activities. It's implemented in `src/background/index.ts`.

### Responsibilities

```mermaid
flowchart TD
    Background["Background Service Worker"] -->|"Handles"| EventTypes["Event Types"]
    
    EventTypes --> ActionClick["Extension Icon Click"]
    EventTypes --> ShortcutTrigger["Keyboard Shortcut"]
    EventTypes --> InstallEvent["Extension Installation"]
    EventTypes --> MessageEvent["Message from Content"]
    
    ActionClick --> OpenApp["Open App Page"]
    ShortcutTrigger --> HandleCommand["Process Command"]
    InstallEvent --> SetupTasks["Initial Setup Tasks"]
    MessageEvent --> ProcessMessage["Process Message"]
    
    OpenApp --> CheckExisting["Check for Existing Tab"]
    CheckExisting -->|"Tab exists"| FocusTab["Focus Existing Tab"]
    CheckExisting -->|"No tab exists"| CreateNew["Create New Tab"]
    CreateNew --> GetStartupPref["Get Startup Preference"]
    GetStartupPref --> LaunchApp["Launch App with Preference"]
    
    SetupTasks --> OpenSettings["Open Settings Page"]
    SetupTasks --> TrackSource["Track Install Source"]
    
    HandleCommand -->|"open-app command"| OpenApp
```

Sources: [src/background/index.ts:11-40]()

### Opening the App

When a user clicks the extension icon or uses the keyboard shortcut, the background service worker:

1. Checks if the ChatHub app is already open in a tab
2. If it is, switches to that tab
3. If not, gets the user's configured startup page preference
4. Creates a new tab with the appropriate URL based on that preference

```javascript
// Primary function to open the app
async function openAppPage() {
  const tabs = await Browser.tabs.query({})
  const url = Browser.runtime.getURL('app.html')
  const tab = tabs.find((tab) => tab.url?.startsWith(url))
  if (tab) {
    await Browser.tabs.update(tab.id, { active: true })
    return
  }
  const { startupPage } = await getUserConfig()
  const hash = startupPage === ALL_IN_ONE_PAGE_ID ? '' : `#/chat/${startupPage}`
  await Browser.tabs.create({ url: `app.html${hash}` })
}
```

Sources: [src/background/index.ts:11-22]()

### Event Handling

The background service worker sets up listeners for various browser events:

```mermaid
sequenceDiagram
    participant User as User
    participant Browser as Browser
    participant Background as Background Service Worker
    participant AppPage as App Page
    
    User->>Browser: Clicks extension icon
    Browser->>Background: action.onClicked event
    Background->>Background: openAppPage()
    Background->>Browser: Create or focus tab
    
    User->>Browser: Uses keyboard shortcut
    Browser->>Background: commands.onCommand event
    Note over Background: Validates command
    Background->>Background: openAppPage() if "open-app"
    
    Browser->>Background: runtime.onInstalled event
    Background->>Browser: tabs.create to settings page
    Background->>Background: trackInstallSource()
    
    AppPage->>Background: runtime.sendMessage
    Background->>Background: Process message
    Background->>AppPage: Return result if needed
```

Sources: [src/background/index.ts:24-50]()

## Content Scripts

Content scripts allow the extension to interact with web pages directly. ChatHub uses a content script for ChatGPT to establish a proxy connection with the web interface:

```mermaid
graph TD
    ContentScript["ChatGPT Inpage Proxy"] -->|"Runs on"| ChatGPTSite["chat.openai.com"]
    ContentScript -->|"Creates"| Bridge["Communication Bridge"]
    Bridge -->|"Allows"| DataExchange["Data Exchange"]
    DataExchange -->|"Between"| ChatHubApp["ChatHub App"]
    DataExchange -->|"And"| ChatGPTSite
```

Sources: [manifest.config.ts:33-37]()

## Declarative Network Request Rules

The extension uses Chrome's declarative network request API to modify certain network requests, enhancing integration with various AI services:

```mermaid
graph TD
    NetRules["Declarative Net Request"] -->|"Contains"| RuleResources["Rule Resources"]
    
    RuleResources -->|"Includes"| BingRules["ruleset_bing"]
    RuleResources -->|"Includes"| DDGRules["ruleset_ddg"]
    RuleResources -->|"Includes"| QianwenRules["ruleset_qianwen"]
    RuleResources -->|"Includes"| BaichuanRules["ruleset_baichuan"]
    RuleResources -->|"Includes"| PPLXRules["ruleset_pplx"]
    
    BingRules -->|"Defined in"| BingPath["src/rules/bing.json"]
    DDGRules -->|"Defined in"| DDGPath["src/rules/ddg.json"]
    QianwenRules -->|"Defined in"| QianwenPath["src/rules/qianwen.json"]
    BaichuanRules -->|"Defined in"| BaichuanPath["src/rules/baichuan.json"]
    PPLXRules -->|"Defined in"| PPLXPath["src/rules/pplx.json"]
```

Sources: [manifest.config.ts:53-80]()

## Extension Integration

The extension architecture integrates with other components of ChatHub:

```mermaid
graph TD
    ExtensionArch["Extension Architecture"] -->|"Provides foundation for"| BotSystem["Bot Implementation System"]
    ExtensionArch -->|"Interacts with"| StateManagement["State Management"]
    ExtensionArch -->|"Renders"| UIComponents["UI Components"]
    ExtensionArch -->|"Configured by"| Settings["Settings System"]
    
    BotSystem -->|"Uses"| HostPermissions["Host Permissions"]
    BotSystem -->|"Uses"| NetRules["Network Rules"]
    
    StateManagement -->|"Uses"| Storage["Storage Permission"]
    
    UIComponents -->|"Launches via"| BackgroundSW["Background Service Worker"]
    
    Settings -->|"Accessed by"| BackgroundSW
    Settings -->|"Stored with"| Storage
```

Sources: [manifest.config.ts:1-83](), [src/background/index.ts:1-51]()

## Keyboard Shortcuts

The extension provides keyboard shortcuts for quick access:

| Command | Default Shortcut | Platform | Action |
|---------|------------------|----------|--------|
| open-app | Alt+J | Windows/Linux | Open ChatHub app |
| open-app | Command+J | Mac | Open ChatHub app |

Sources: [manifest.config.ts:39-48]()

## Side Panel Integration

ChatHub integrates with Chrome's side panel feature:

```mermaid
graph LR
    SidePanel["Chrome Side Panel"] -->|"Displays"| ChatHubPanel["ChatHub Side Panel"]
    ChatHubPanel -->|"Defined by"| DefaultPath["sidepanel.html"]
    ChatHubPanel -->|"Uses same"| Functionality["Core Functionality"]
    Functionality -->|"As"| MainApp["Main ChatHub App"]
```

Sources: [manifest.config.ts:50-52]()

## Extension Lifecycle

The extension follows a standard lifecycle managed by Chrome:

```mermaid
sequenceDiagram
    participant User as User
    participant Browser as Chrome Browser
    participant Extension as ChatHub Extension
    
    User->>Browser: Installs extension
    Browser->>Extension: runtime.onInstalled event
    Extension->>Browser: Opens settings page
    Extension->>Extension: Tracks install source
    
    User->>Browser: Clicks extension icon
    Browser->>Extension: action.onClicked event
    Extension->>Browser: Opens app page
    
    User->>Browser: Uses keyboard shortcut
    Browser->>Extension: commands.onCommand event
    Extension->>Browser: Opens app page
    
    User->>Browser: Closes all ChatHub tabs
    Note over Extension: Extension remains active
    Note over Extension: Background service worker may be suspended
    
    User->>Extension: Interacts with app
    Extension->>Browser: Makes API requests
    Extension->>Extension: Updates UI
```

Sources: [src/background/index.ts:28-40]()

## Conclusion

The ChatHub extension architecture leverages Chrome's extension APIs to create a seamless integration between the browser and multiple AI chat services. The manifest configuration provides the necessary permissions and integration points, while the background service worker coordinates the extension's behavior, enabling users to access a unified chat interface with powerful features.

Sources: [manifest.config.ts:1-83](), [src/background/index.ts:1-51]()

---

# Page: Build System

# Build System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [package.json](package.json)
- [yarn.lock](yarn.lock)

</details>



This document details the build system, development dependencies, and workflow used in the ChatHub extension. It focuses on the tooling and processes that transform the source code into a functional Chrome extension. For information about the extension architecture itself, see [Extension Architecture](#1.1).

## Overview

ChatHub uses a modern JavaScript build toolchain centered around Vite, TypeScript, and the CRXJS Vite plugin to compile, bundle, and package the source code into a Chrome extension.

```mermaid
graph TD
    SRC["src/**/*.{ts,tsx,scss}"] --> TSC["tsc (TypeScript Compiler)"]
    TSC --> VITE_BUILD["vite build"]
    VITE_BUILD --> CRXJS["@crxjs/vite-plugin"]
    CRXJS --> DIST["dist/ directory"]
    DIST --> CRX["Chrome Extension (.crx)"]
```

Sources: [package.json:7-9](), [package.json:11](), [package.json:27](), [package.json:43]()

## Development Workflow

The development workflow is managed through npm/yarn scripts defined in package.json:

```mermaid
graph TD
    DEV_SCRIPT["yarn dev"] --> VITE_DEV["vite (dev server)"]
    VITE_DEV --> HMR["Hot Module Replacement"]
    HMR --> BROWSER_EXTENSION["Chrome extension in browser"]
    
    BUILD_SCRIPT["yarn build"] --> TSC_EXEC["tsc (compilation)"]
    TSC_EXEC --> VITE_BUILD_EXEC["vite build (bundling)"]
    VITE_BUILD_EXEC --> DIST_DIR["dist/ directory"]
```

| Script | Command | Description |
|--------|---------|-------------|
| Development | `yarn dev` | Starts Vite development server with hot module replacement |
| Build | `yarn build` | Runs TypeScript compiler and then builds with Vite for production |

Sources: [package.json:7-9]()

## Dependencies Structure

The project dependencies are organized in package.json as follows:

```mermaid
graph TD
    PACKAGE_JSON["package.json"] --> DEV_DEPS["devDependencies"]
    PACKAGE_JSON --> RUNTIME_DEPS["dependencies"]
    
    DEV_DEPS --> BUILD_TOOLS["Build Tools"]
    DEV_DEPS --> TYPES["TypeScript Definitions"]
    DEV_DEPS --> CODE_QUALITY["Code Quality Tools"]
    DEV_DEPS --> STYLING["Styling Tools"]
    
    BUILD_TOOLS --> VITE_DEP["vite@4.5.1"]
    BUILD_TOOLS --> TS_DEP["typescript@5.3.3"]
    BUILD_TOOLS --> CRXJS_DEP["@crxjs/vite-plugin@2.0.0-beta.21"]
    
    CODE_QUALITY --> ESLINT_DEP["eslint@8.56.0"]
    CODE_QUALITY --> PRETTIER_DEP["prettier@3.1.1"]
    
    STYLING --> TAILWIND_DEP["tailwindcss@3.4.0"]
    STYLING --> POSTCSS_DEP["postcss@8.4.32"]
    
    RUNTIME_DEPS --> UI_FRAMEWORK["UI Framework"]
    RUNTIME_DEPS --> STATE_MGMT["State Management"]
    RUNTIME_DEPS --> NETWORKING["Networking"]
    RUNTIME_DEPS --> I18N["Internationalization"]
    
    UI_FRAMEWORK --> REACT_DEP["react@18.2.0"]
    UI_FRAMEWORK --> REACT_DOM_DEP["react-dom@18.2.0"]
    
    STATE_MGMT --> JOTAI_DEP["jotai@2.6.0"]
    STATE_MGMT --> IMMER_DEP["immer@10.0.3"]
    
    NETWORKING --> OFETCH_DEP["ofetch@1.3.3"]
    
    I18N --> I18NEXT_DEP["i18next@23.7.11"]
    I18N --> I18NEXT_BROWSER_DEP["i18next-browser-languagedetector@7.2.0"]
```

Sources: [package.json:10-45](), [package.json:46-112]()

### Core Development Dependencies

| Category | Key Dependencies | Purpose |
|----------|-----------------|---------|
| Build Tools | vite, typescript, @crxjs/vite-plugin | Bundling, compilation, and extension packaging |
| Type Definitions | @types/react, @types/webextension-polyfill, etc. | TypeScript type definitions |
| Code Quality | eslint, prettier, typescript | Linting, formatting, and type checking |
| Styling | tailwindcss, postcss, autoprefixer | CSS processing and utility-first styling |

Sources: [package.json:10-45]()

### Core Runtime Dependencies

| Category | Key Dependencies | Purpose |
|----------|-----------------|---------|
| UI Framework | react, react-dom | Component-based UI development |
| UI Components | @headlessui/react, @heroicons/react | Pre-built UI components and icons |
| State Management | jotai, immer | Atomic state management with immutable updates |
| Networking | ofetch | API requests to chat services |
| Internationalization | i18next, react-i18next | Multi-language support |
| Extension APIs | webextension-polyfill | Cross-browser extension API compatibility |

Sources: [package.json:46-112]()

## Build Configuration

The build process is configured through several configuration files:

```mermaid
graph TD
    CONFIG_FILES["Configuration Files"] --> VITE_CONFIG["vite.config.ts"]
    CONFIG_FILES --> TS_CONFIG["tsconfig.json"]
    CONFIG_FILES --> TAILWIND_CONFIG["tailwind.config.js"]
    CONFIG_FILES --> POSTCSS_CONFIG["postcss.config.js"]
    
    VITE_CONFIG --> PLUGINS_CONFIG["plugins configuration"]
    PLUGINS_CONFIG --> REACT_PLUGIN_CONFIG["@vitejs/plugin-react"]
    PLUGINS_CONFIG --> CRXJS_PLUGIN_CONFIG["@crxjs/vite-plugin"]
    PLUGINS_CONFIG --> TS_PATHS_CONFIG["vite-tsconfig-paths"]
    
    VITE_CONFIG --> BUILD_OPTIONS["build options"]
    VITE_CONFIG --> DEV_SERVER["development server config"]
    
    TS_CONFIG --> COMPILER_OPTIONS["compiler options"]
    TS_CONFIG --> INCLUDE_PATHS["include paths"]
    
    TAILWIND_CONFIG --> CONTENT_PATHS["content paths"]
    TAILWIND_CONFIG --> THEME_CONFIG["theme configuration"]
    TAILWIND_CONFIG --> PLUGINS_TW["tailwind plugins"]
```

Sources: [package.json:11](), [package.json:27](), [package.json:41-43]()

Key aspects of the build configuration:

1. **Vite Configuration**:
   - Configures the development server
   - Sets up plugins for React, Chrome extension, and TypeScript
   - Defines build output settings

2. **TypeScript Configuration**:
   - Specifies compiler options
   - Defines module resolution strategy
   - Sets include/exclude paths for compilation

3. **Tailwind Configuration**:
   - Defines content paths for scanning CSS classes
   - Configures theme customizations
   - Sets up plugins like tailwind-scrollbar

4. **PostCSS Configuration**:
   - Configures CSS processing plugins
   - Includes plugins for nesting, imports, and vendor prefixes

## Package Management

The project uses Yarn (version 4.0.1) as its package manager, as specified in the packageManager field.

Sources: [package.json:113]()

## Build Process Details

When building the extension:

1. **TypeScript Compilation**: `tsc` compiles TypeScript files to JavaScript
2. **Vite Building**: `vite build` bundles the compiled JavaScript with necessary assets
3. **CRXJS Processing**: The CRXJS Vite plugin handles Chrome extension-specific requirements including:
   - Generating the extension manifest
   - Setting up the proper file structure
   - Processing extension-specific assets

The resulting build output is placed in the `dist/` directory, ready to be loaded into Chrome as an unpacked extension or packaged as a .crx file for distribution.

Sources: [package.json:7-9](), [package.json:11]()

---

# Page: Bot System

# Bot System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/app/bots/abstract-bot.ts](src/app/bots/abstract-bot.ts)
- [src/app/bots/bing/api.ts](src/app/bots/bing/api.ts)
- [src/app/bots/bing/index.ts](src/app/bots/bing/index.ts)
- [src/app/bots/bing/types.ts](src/app/bots/bing/types.ts)
- [src/app/bots/chatgpt-webapp/client.ts](src/app/bots/chatgpt-webapp/client.ts)
- [src/app/bots/chatgpt-webapp/index.ts](src/app/bots/chatgpt-webapp/index.ts)
- [src/app/bots/chatgpt-webapp/types.ts](src/app/bots/chatgpt-webapp/types.ts)
- [src/app/bots/index.ts](src/app/bots/index.ts)
- [src/app/consts.ts](src/app/consts.ts)
- [src/app/utils/image-size.ts](src/app/utils/image-size.ts)
- [src/rules/bing.json](src/rules/bing.json)
- [src/types/chat.ts](src/types/chat.ts)
- [src/utils/stream-async-iterable.ts](src/utils/stream-async-iterable.ts)

</details>



## Purpose and Scope

The Bot System is the core architecture that handles interactions with multiple AI chat providers in ChatHub. It provides a unified abstraction layer for communicating with different AI chat services including ChatGPT, Bing, Claude, Bard, and many others. This document covers the bot architecture, implementation hierarchy, communication flow, and available bot implementations. For information about the user interface components that use these bots, see [User Interface](#3).

## Bot System Architecture

The Bot System follows a factory pattern to create and manage different bot instances. Each bot implementation inherits from a common abstract class that defines the shared interface and functionality.

### Bot Architecture Diagram

```mermaid
graph TD
    subgraph "Core Bot System"
        BF["Bot Factory<br>(createBotInstance)"] --> |"creates"| BA["Bot Instance"]
        BA --> |"extends"| AB["AbstractBot"]
    end

    subgraph "Bot Implementations"
        BA --> ChatGPT["ChatGPTBot"]
        BA --> Bing["BingWebBot"]
        BA --> Claude["ClaudeBot"]
        BA --> Bard["BardBot"] 
        BA --> LMSYS["LMSYSBot"]
        BA --> Other["Other Bots"]

        ChatGPT --> |"mode"| WebChatGPT["ChatGPTWebBot"]
        ChatGPT --> |"mode"| ApiChatGPT["ChatGPTAPIBot"]
        ChatGPT --> |"mode"| AzureChatGPT["ChatGPTAzureBot"]
    end

    AB --> |"defines"| SendMsg["doSendMessage()"]
    AB --> |"defines"| ResetConv["resetConversation()"]
    AB --> |"provides"| ImgSupport["supportsImageInput"]
    
    User["User Input"] --> BF
    BF --> |"returns"| Response["Bot Response"]
```

Sources: [src/app/bots/index.ts:1-76](), [src/app/bots/abstract-bot.ts:1-139]()

### Bot Factory Pattern

The system uses a factory pattern to instantiate the appropriate bot based on the `BotId`. The factory function `createBotInstance` takes a bot ID and returns the corresponding bot instance:

```mermaid
graph LR
    BF["createBotInstance(botId)"] --> BotId{"BotId?"}
    
    BotId -->|"chatgpt"| ChatGPT["new ChatGPTBot()"]
    BotId -->|"bing"| Bing["new BingWebBot()"]
    BotId -->|"claude"| Claude["new ClaudeBot()"]
    BotId -->|"bard"| Bard["new BardBot()"]
    BotId -->|"lmsys models"| LMSYS["new LMSYSBot(modelName)"]
    BotId -->|"other bots"| Other["new OtherBot()"]
    
    ChatGPT & Bing & Claude & Bard & LMSYS & Other --> BotInstance["BotInstance"]
```

Sources: [src/app/bots/index.ts:34-73]()

## Abstract Bot Interface

All bot implementations inherit from the `AbstractBot` class, which defines the common interface and functionality for all bots:

```mermaid
classDiagram
    class AbstractBot {
        +sendMessage(params: MessageParams)
        +doSendMessageGenerator(params: MessageParams)
        +name: string
        +supportsImageInput: boolean
        +doSendMessage(params: SendMessageParams): Promise~void~
        +resetConversation(): void
    }
    
    class AsyncAbstractBot {
        +initializeBot(): Promise~AbstractBot~
        +doSendMessage(params: SendMessageParams)
        +resetConversation()
        +name: string
        +supportsImageInput: boolean
    }
    
    AbstractBot <|-- AsyncAbstractBot
    AbstractBot <|-- ChatGPTBot
    AbstractBot <|-- BingWebBot
    AbstractBot <|-- ClaudeBot
    AbstractBot <|-- BardBot
    AbstractBot <|-- LMSYSBot
```

Sources: [src/app/bots/abstract-bot.ts:33-89](), [src/app/bots/abstract-bot.ts:103-139]()

The `AbstractBot` class provides:

1. A common interface for sending messages (`sendMessage` and `doSendMessage`)
2. Methods for managing conversations (`resetConversation`)
3. Properties for bot features (`name`, `supportsImageInput`)
4. A generator function for handling streaming responses (`doSendMessageGenerator`)

The `AsyncAbstractBot` extends this to handle bots that require asynchronous initialization.

## Bot Communication Flow

### Message Handling Diagram

```mermaid
sequenceDiagram
    participant User
    participant ChatHub as "ChatHub UI"
    participant Factory as "Bot Factory"
    participant Bot as "Bot Implementation"
    participant API as "External AI Service API"
    
    User->>ChatHub: Enter message
    ChatHub->>Factory: createBotInstance(botId)
    Factory->>Bot: Create instance
    ChatHub->>Bot: sendMessage(params)
    Bot->>Bot: doSendMessageGenerator(params)
    Bot->>API: API-specific requests
    API-->>Bot: Stream response chunks
    loop For each response chunk
        Bot-->>ChatHub: Yield response data
        ChatHub-->>User: Update UI with response
    end
    Bot-->>ChatHub: Signal DONE event
    ChatHub-->>User: Complete response
```

Sources: [src/app/bots/abstract-bot.ts:34-77](), [src/app/bots/bing/index.ts:44-262](), [src/app/bots/chatgpt-webapp/index.ts:38-172]()

### Message Processing Pipeline

The communication flow for sending messages follows this general pattern:

1. The UI calls the bot factory to create a bot instance for a specific provider
2. The message is sent to the bot via the `sendMessage` method
3. The bot processes the message using its `doSendMessage` implementation
4. The bot communicates with the external API (using fetch, WebSockets, etc.)
5. The API response is processed and streamed back to the UI
6. Error handling is implemented at each step

## Bot Implementations

### ChatGPT Implementations

The ChatGPT implementation supports multiple modes:

```mermaid
graph TD
    ChatGPTBot["ChatGPTBot"] --> Mode{"Mode?"}
    
    Mode -->|"API"| ChatGPTAPIBot["ChatGPT API Bot"]
    Mode -->|"Web"| ChatGPTWebBot["ChatGPT Web Bot"]
    Mode -->|"Azure"| ChatGPTAzureBot["ChatGPT Azure Bot"]
    
    ChatGPTWebBot --> |"uses"| Client["chatGPTClient"]
    Client --> |"makes requests"| ChatGPTAPI["ChatGPT Web API"]
    
    ChatGPTWebBot --> |"handles"| SSE["SSE Response"]
    SSE --> |"streams"| Message["Text Messages"]
    SSE --> |"streams"| Images["Image Content"]
```

Sources: [src/app/bots/chatgpt-webapp/index.ts:38-172](), [src/app/bots/chatgpt-webapp/client.ts:6-107]()

The ChatGPT Web implementation (`ChatGPTWebBot`) communicates with the ChatGPT web interface by:

1. Authenticating with an access token
2. Sending messages to the conversation API
3. Parsing Server-Sent Events (SSE) to stream responses
4. Supporting image uploads and processing
5. Managing conversation context

### Bing Implementation

The Bing implementation (`BingWebBot`) communicates with the Bing Chat service:

```mermaid
graph TD
    BingWebBot["BingWebBot"] --> |"creates"| Conversation["createConversation()"]
    Conversation --> |"returns"| ConversationInfo["ConversationInfo"]
    
    BingWebBot --> |"opens"| WebSocket["WebSocket Connection"]
    WebSocket --> |"sends"| ChatRequest["Chat Request"]
    WebSocket --> |"receives"| Events["WebSocket Events"]
    
    Events --> |"parses"| Messages["Bing Messages"]
    Messages --> |"converts"| Markdown["Markdown Text"]
    
    BingWebBot --> |"supports"| ImageUpload["Image Upload"]
    ImageUpload --> |"uploads to"| BingImage["Bing Image API"]
```

Sources: [src/app/bots/bing/index.ts:44-262](), [src/app/bots/bing/api.ts:14-54]()

The Bing implementation:
1. Creates a conversation using the Bing API
2. Establishes a WebSocket connection to Bing's ChatHub
3. Sends messages through the WebSocket
4. Processes incoming WebSocket events to extract responses
5. Handles image uploads through a separate API
6. Manages conversation context (style, ID, signature)

### Other Bot Implementations

The system also includes implementations for various other AI services:

```mermaid
graph TD
    BotFactory["Bot Factory"] --> BardBot["BardBot"]
    BotFactory --> ClaudeBot["ClaudeBot"]
    BotFactory --> PerplexityBot["PerplexityBot"]
    BotFactory --> LMSYSBot["LMSYSBot"]
    BotFactory --> PiBot["PiBot"]
    BotFactory --> GeminiBot["GeminiBot"]
    BotFactory --> GrokBot["GrokWebBot"]
    
    LMSYSBot --> |"models"| Vicuna["vicuna-33b"]
    LMSYSBot --> |"models"| Llama["llama-2-70b-chat"]
    LMSYSBot --> |"models"| ChatGLM["chatglm2-6b"]
    LMSYSBot --> |"models"| Falcon["falcon-180b-chat"]
    LMSYSBot --> |"models"| Mistral["mixtral-8x7b-instruct-v0.1"]
    LMSYSBot --> |"models"| Yi["yi-34b-chat"]
    LMSYSBot --> |"models"| WizardLM["wizardlm-13b"]
```

Sources: [src/app/bots/index.ts:1-73](), [src/app/consts.ts:21-94]()

Each bot implementation handles:
1. Authentication with its respective service
2. Message formatting and sending
3. Response processing and parsing
4. Error handling specific to the service
5. Conversation state management

## Bot Features

### Image Input Support

Some bot implementations support image inputs as part of the message:

```mermaid
graph TD
    AbstractBot["AbstractBot"] --> |"property"| SupportsImage["supportsImageInput: boolean"]
    
    SupportsImage --> |"true for"| BingWebBot["BingWebBot"]
    SupportsImage --> |"true for"| ChatGPTWebBot["ChatGPTWebBot"]
    SupportsImage --> |"false for"| OtherBots["Other Bots"]
    
    BingWebBot --> |"uses"| BingUpload["uploadImage()"]
    BingUpload --> |"calls"| BingAPI["Bing Image API"]
    
    ChatGPTWebBot --> |"uses"| ChatGPTUpload["uploadImage()"]
    ChatGPTUpload --> |"calls"| ChatGPTAPI["ChatGPT File API"]
```

Sources: [src/app/bots/abstract-bot.ts:83-85](), [src/app/bots/bing/index.ts:226-254](), [src/app/bots/chatgpt-webapp/index.ts:53-62]()

Image input support includes:
1. A property on the AbstractBot class (`supportsImageInput`)
2. Implementation-specific image upload methods
3. Size detection for images using `getImageSize`
4. Integration with the respective APIs for each service

### Conversation Management

Bots maintain conversation state to provide context-aware responses:

```mermaid
graph TD
    AbstractBot["AbstractBot"] --> |"requires"| ResetConversation["resetConversation()"]
    
    ChatGPTWebBot["ChatGPTWebBot"] --> |"manages"| ChatGPTContext["conversationContext"]
    ChatGPTContext --> |"contains"| ChatGPTID["conversationId"]
    ChatGPTContext --> |"contains"| MessageID["lastMessageId"]
    
    BingWebBot["BingWebBot"] --> |"manages"| BingContext["conversationContext"]
    BingContext --> |"contains"| BingInfo["ConversationInfo"]
    BingInfo --> |"contains"| ConvID["conversationId"]
    BingInfo --> |"contains"| ClientID["clientId"]
    BingInfo --> |"contains"| Signature["conversationSignature"]
    BingInfo --> |"contains"| Style["conversationStyle"]
```

Sources: [src/app/bots/abstract-bot.ts:88](), [src/app/bots/bing/index.ts:222-224](), [src/app/bots/chatgpt-webapp/index.ts:161-163]()

Conversation management includes:
1. Maintaining conversation IDs and other context
2. Resetting conversations when needed
3. Tracking message history
4. Managing authentication tokens and signatures
5. Handling conversation styles or modes

## Error Handling

The Bot System implements a standardized error handling approach using a `ChatError` class:

```mermaid
graph TD
    AbstractBot["AbstractBot"] --> |"catches"| Errors["Errors"]
    Errors --> |"wraps in"| ChatError["ChatError"]
    
    ChatError --> |"has"| ErrorMessage["Error Message"]
    ChatError --> |"has"| ErrorCode["Error Code Enum"]
    
    ErrorCode --> CHATGPT_AUTH["CHATGPT_AUTH"]
    ErrorCode --> BING_UNAUTHORIZED["BING_UNAUTHORIZED"]
    ErrorCode --> NETWORK_ERROR["NETWORK_ERROR"]
    ErrorCode --> CONVERSATION_LIMIT["CONVERSATION_LIMIT"]
    ErrorCode --> UNKNOWN_ERROR["UNKNOWN_ERROR"]
```

Sources: [src/app/bots/abstract-bot.ts:39-48](), [src/app/bots/bing/index.ts:156-173](), [src/app/bots/chatgpt-webapp/index.ts:148-151]()

Error handling includes:
1. Wrapping service-specific errors in a common `ChatError` format
2. Using error codes to categorize different error types
3. Capturing errors with Sentry for monitoring
4. Propagating errors to the UI for user feedback

## Summary

The Bot System provides a flexible, extensible architecture for integrating multiple AI chat services into the ChatHub extension. Its key features include:

1. A factory pattern for creating bot instances
2. An abstract base class that defines common functionality
3. Service-specific implementations for various AI providers
4. Support for streaming responses
5. Image input capabilities for supported services
6. Conversation state management
7. Standardized error handling

The system is designed to make it easy to add new bot implementations while maintaining a consistent interface for the rest of the application.

---

# Page: Bot Factory Pattern

# Bot Factory Pattern

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/app/bots/index.ts](src/app/bots/index.ts)
- [src/app/consts.ts](src/app/consts.ts)

</details>



This document explains the Bot Factory Pattern implemented in ChatHub, a design pattern used to create and manage different bot instances throughout the application. The factory pattern centralizes bot instantiation logic and provides a consistent interface for working with various AI chat services.

## Purpose

The Bot Factory Pattern serves several key purposes in ChatHub:

1. Centralizes the creation of bot instances in a single location
2. Provides a unified interface for instantiating any supported bot
3. Abstracts the complex implementation details of different bot types
4. Enables easy addition of new bot types without modifying client code

This document focuses on the factory pattern itself. For information about specific bot implementations, see [ChatGPT Implementations](#2.2), [Bing Implementation](#2.3), and [Other Bot Implementations](#2.4).

## Factory Implementation

The Bot Factory is implemented primarily in the `src/app/bots/index.ts` file, where the `createBotInstance` function serves as the main factory method. This function takes a `BotId` parameter and returns the appropriate bot instance.

### Bot Factory Flow

```mermaid
graph TD
    Client["Client Code"] -->|"calls with botId"| Factory["createBotInstance(botId)"]
    Factory -->|"creates"| BotInstance["Bot Instance"]
    
    subgraph "Bot Types"
        ChatGPTBot["new ChatGPTBot()"]
        BingWebBot["new BingWebBot()"]
        ClaudeBot["new ClaudeBot()"]
        BardBot["new BardBot()"]
        LMSYSBot["new LMSYSBot(modelName)"]
    end
    
    Factory -->|"botId === 'chatgpt'"| ChatGPTBot
    Factory -->|"botId === 'bing'"| BingWebBot
    Factory -->|"botId === 'claude'"| ClaudeBot
    Factory -->|"botId === 'bard'"| BardBot
    Factory -->|"LMSYS model ids"| LMSYSBot
```

Sources: [src/app/bots/index.ts:34-73]()

### Bot ID Type Definition

The `BotId` type defines all supported chat bot identifiers as a union of string literals:

```typescript
export type BotId =
  | 'chatgpt'
  | 'bing'
  | 'bard'
  | 'claude'
  | 'perplexity'
  | 'xunfei'
  | 'vicuna'
  | 'falcon'
  | 'mistral'
  | 'chatglm'
  | 'llama'
  | 'pi'
  | 'wizardlm'
  | 'qianwen'
  | 'baichuan'
  | 'yi'
  | 'grok'
  | 'gemini'
```

Sources: [src/app/bots/index.ts:14-32]()

## Factory Method Implementation

The core factory method `createBotInstance` uses a switch statement to instantiate the appropriate bot class based on the provided `BotId`:

```mermaid
flowchart TD
    Start["createBotInstance(botId: BotId)"] --> Switch["switch(botId)"]
    
    Switch -->|"case 'chatgpt'"| ChatGPT["return new ChatGPTBot()"]
    Switch -->|"case 'bing'"| Bing["return new BingWebBot()"]
    Switch -->|"case 'bard'"| Bard["return new BardBot()"]
    Switch -->|"case 'claude'"| Claude["return new ClaudeBot()"]
    Switch -->|"case 'vicuna'"| Vicuna["return new LMSYSBot('vicuna-33b')"]
    Switch -->|"case 'llama'"| Llama["return new LMSYSBot('llama-2-70b-chat')"]
    Switch -->|"other cases..."| Other["return other bot instances"]
```

Sources: [src/app/bots/index.ts:34-73]()

An excerpt of the factory method implementation:

```typescript
export function createBotInstance(botId: BotId) {
  switch (botId) {
    case 'chatgpt':
      return new ChatGPTBot()
    case 'bing':
      return new BingWebBot()
    case 'bard':
      return new BardBot()
    case 'claude':
      return new ClaudeBot()
    // additional cases for other bot types...
  }
}
```

The function returns a concrete bot instance based on the provided `BotId`. Note how LMSYS models like Vicuna, Llama, WizardLM, etc. all use the same `LMSYSBot` class but with different model name parameters.

### Bot Instance Type

The system defines a `BotInstance` type as the return type of the `createBotInstance` function:

```typescript
export type BotInstance = ReturnType<typeof createBotInstance>
```

Sources: [src/app/bots/index.ts:75]()

This provides type safety when working with bot instances throughout the application.

## Bot Metadata and Display Information

In addition to the factory implementation, the system includes metadata for each bot type in the `CHATBOTS` constant defined in `src/app/consts.ts`. This record maps each `BotId` to its display name and avatar image:

```mermaid
graph TD
    CHATBOTS["CHATBOTS Record<BotId, {name: string, avatar: string}>"] -->|"maps BotId to"| BotInfo["Bot Information"]
    BotInfo --> name["Display Name"]
    BotInfo --> avatar["Avatar Image"]
    
    CHATBOTS -->|"chatgpt"| ChatGPTInfo["{ name: 'ChatGPT', avatar: chatgptLogo }"]
    CHATBOTS -->|"claude"| ClaudeInfo["{ name: 'Claude', avatar: claudeLogo }"]
    CHATBOTS -->|"bing"| BingInfo["{ name: 'Bing', avatar: bingLogo }"]
    CHATBOTS -->|"other bot ids..."| OtherInfo["Other bot information entries"]
```

Sources: [src/app/consts.ts:21-94]()

## Usage Pattern

The typical usage of the Bot Factory Pattern in the ChatHub application follows this sequence:

1. Client code determines which bot to use (based on user selection or configuration)
2. Client calls `createBotInstance` with the appropriate `BotId`
3. Client uses the returned bot instance to interact with the AI service

For example:

```typescript
// Create a ChatGPT bot instance
const chatgptBot = createBotInstance('chatgpt');

// Use the bot instance
await chatgptBot.sendMessage('Hello, world!');
const response = await chatgptBot.getResponse();
```

## Key Benefits

The Bot Factory Pattern provides several important benefits to the ChatHub architecture:

| Benefit | Description |
|---------|-------------|
| **Decoupling** | Client code doesn't need to know the specific details of bot instantiation |
| **Centralization** | All bot creation logic is contained in one place, making maintenance easier |
| **Extensibility** | New bot types can be added by updating the `BotId` type and the factory method |
| **Consistency** | All bots share a common interface, ensuring consistent usage across the application |

## Summary

The Bot Factory Pattern is a core architectural component of ChatHub that enables the flexible creation and management of different chat bot instances. By centralizing bot instantiation logic, the pattern simplifies client code, promotes consistency, and facilitates the addition of new bot types as the application evolves.

Sources: [src/app/bots/index.ts](), [src/app/consts.ts:21-94]()

---

# Page: ChatGPT Implementations

# ChatGPT Implementations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/app/bots/bing/utils.ts](src/app/bots/bing/utils.ts)
- [src/app/bots/chatgpt-api/index.ts](src/app/bots/chatgpt-api/index.ts)
- [src/app/bots/chatgpt-azure/index.ts](src/app/bots/chatgpt-azure/index.ts)
- [src/app/bots/chatgpt-webapp/client.ts](src/app/bots/chatgpt-webapp/client.ts)
- [src/app/bots/chatgpt-webapp/index.ts](src/app/bots/chatgpt-webapp/index.ts)
- [src/app/bots/chatgpt-webapp/types.ts](src/app/bots/chatgpt-webapp/types.ts)
- [src/app/utils/image-size.ts](src/app/utils/image-size.ts)

</details>



## Purpose and Scope

This document details the various ChatGPT implementations in the ChatHub extension. ChatHub provides three distinct ways to interact with ChatGPT: Web Application (direct integration with chat.openai.com), API (using OpenAI's official API), and Azure (using Azure OpenAI Service). Each implementation offers different capabilities, configurations, and authentication methods.

For information about how these implementations are created and managed, see [Bot Factory Pattern](#2.1).

## Implementation Overview

ChatHub integrates with ChatGPT through a class hierarchy that provides different implementations with shared functionality while accommodating their unique requirements.

```mermaid
classDiagram
    direction TB
    
    class AbstractBot {
        <<abstract>>
        +sendMessage(params)
        +resetConversation()
        +name
        +supportsImageInput()
    }
    
    class AbstractChatGPTApiBot {
        <<abstract>>
        -conversationContext
        +buildMessages()
        +getSystemMessage()
        +doSendMessage()
        +resetConversation()
        +fetchCompletionApi()
    }
    
    class ChatGPTWebBot {
        -accessToken
        -conversationContext
        +model: ChatGPTWebModel
        +getModelName()
        +uploadImage()
        +buildMessage()
        +doSendMessage()
        +resetConversation()
        +name
        +supportsImageInput()
    }
    
    class ChatGPTApiBot {
        -config
        +getSystemMessage()
        +fetchCompletionApi()
        +getModelName()
        +name
        +supportsImageInput()
    }
    
    class ChatGPTAzureApiBot {
        -config
        +fetchCompletionApi()
        +name
    }
    
    AbstractBot <|-- ChatGPTWebBot
    AbstractBot <|-- AbstractChatGPTApiBot
    AbstractChatGPTApiBot <|-- ChatGPTApiBot
    AbstractChatGPTApiBot <|-- ChatGPTAzureApiBot
```

Sources:
- [src/app/bots/chatgpt-webapp/index.ts:38-172]()
- [src/app/bots/chatgpt-api/index.ts:16-106]()
- [src/app/bots/chatgpt-api/index.ts:108-169]()
- [src/app/bots/chatgpt-azure/index.ts:5-34]()

## ChatGPT Web Implementation (ChatGPTWebBot)

The Web implementation interacts directly with ChatGPT's web interface at chat.openai.com, allowing users to leverage their existing web accounts.

```mermaid
sequenceDiagram
    participant User
    participant ChatGPTWebBot
    participant ChatGPTClient
    participant WebServer as "chat.openai.com"
    
    User->>ChatGPTWebBot: sendMessage(params)
    
    alt First message
        ChatGPTWebBot->>ChatGPTClient: getAccessToken()
        ChatGPTClient->>WebServer: fetch("/api/auth/session")
        WebServer-->>ChatGPTClient: accessToken
        ChatGPTClient-->>ChatGPTWebBot: accessToken
    end
    
    alt Has image
        ChatGPTWebBot->>ChatGPTWebBot: uploadImage(image)
        ChatGPTWebBot->>ChatGPTClient: uploadFile(accessToken, image)
        ChatGPTClient->>WebServer: POST("/backend-api/files")
        WebServer-->>ChatGPTClient: fileId, uploadUrl
        ChatGPTClient->>WebServer: PUT(uploadUrl, image)
        ChatGPTClient->>WebServer: POST("/backend-api/files/{fileId}/uploaded")
        ChatGPTClient-->>ChatGPTWebBot: fileId
    end
    
    ChatGPTWebBot->>ChatGPTWebBot: buildMessage(prompt, image)
    ChatGPTWebBot->>ChatGPTClient: fetch("/backend-api/conversation")
    ChatGPTClient->>WebServer: POST("/backend-api/conversation")
    WebServer-->>ChatGPTClient: SSE Response Stream
    
    loop For each SSE message
        ChatGPTClient-->>ChatGPTWebBot: message chunk
        ChatGPTWebBot->>ChatGPTWebBot: parseResponseContent(content)
        ChatGPTWebBot->>User: onEvent(UPDATE_ANSWER)
    end
    
    ChatGPTWebBot->>User: onEvent(DONE)
    
    alt First message
        ChatGPTWebBot->>ChatGPTClient: generateChatTitle(...)
        ChatGPTClient->>WebServer: POST("/backend-api/conversation/gen_title/{conversationId}")
    end
```

Sources:
- [src/app/bots/chatgpt-webapp/index.ts:74-159]()
- [src/app/bots/chatgpt-webapp/client.ts:27-94]()

### Key Components

1. **Authentication**: Uses the web session access token retrieved from the ChatGPT web interface
2. **Conversation Context**: Maintains conversation state with `conversationId` and `lastMessageId`
3. **Image Support**: Supports uploading and processing images through the ChatGPT file API
4. **Model Selection**: Supports both GPT-4 and the default GPT model
5. **Response Handling**: Parses streaming response content (text, code, multimodal content)

The `ChatGPTWebBot` relies on the `chatGPTClient` which provides methods for authentication, file uploads, and communication with the ChatGPT backend API.

Sources:
- [src/app/bots/chatgpt-webapp/index.ts:38-74]()
- [src/app/bots/chatgpt-webapp/client.ts:6-105]()

## ChatGPT API Implementation

The API implementation uses OpenAI's official API to interact with ChatGPT models. It consists of an abstract class (`AbstractChatGPTApiBot`) and a concrete implementation (`ChatGPTApiBot`).

### AbstractChatGPTApiBot

This abstract class provides common functionality for API-based ChatGPT bots:

1. **Conversation Context**: Manages message history with a context size of 9 messages
2. **Message Building**: Constructs appropriate message format for the API
3. **System Messages**: Provides configurable system messages
4. **Response Handling**: Processes streaming API responses

```mermaid
flowchart TB
    subgraph "Message Flow"
        A["User Input"] --> B["Build Messages"]
        B --> C["Add System Message"]
        C --> D["Add Context Messages"]
        D --> E["Add User Message"]
        E --> F["API Request"]
        F --> G["Process Response Stream"]
        G --> H["Update Answer"]
        H --> I["Store in Context"]
    end
```

Sources:
- [src/app/bots/chatgpt-api/index.ts:16-106]()

### ChatGPTApiBot

The concrete implementation adds:

1. **Configuration**: Uses OpenAI API key, host, model, and temperature settings
2. **Model Selection**: Supports various models like GPT-4, GPT-3.5 Turbo
3. **Image Handling**: Converts images to base64 for API consumption
4. **Custom System Messages**: Allows custom system prompts

Sources:
- [src/app/bots/chatgpt-api/index.ts:108-169]()

## ChatGPT Azure API Implementation

The Azure implementation extends the abstract API bot to work with Azure OpenAI Service:

1. **Azure Configuration**: Uses Azure-specific parameters (instance name, deployment name)
2. **Endpoint Construction**: Builds the appropriate Azure OpenAI endpoint URL
3. **Authentication**: Uses Azure API key for authentication

```mermaid
flowchart TB
    A["ChatGPTAzureApiBot"] --> B["fetchCompletionApi()"]
    B --> C["Construct Azure Endpoint URL"]
    C --> D["Add API Version"]
    D --> E["Add Azure API Key"]
    E --> F["Send Request"]
```

Sources:
- [src/app/bots/chatgpt-azure/index.ts:5-34]()

## Implementation Comparison

| Feature | ChatGPTWebBot | ChatGPTApiBot | ChatGPTAzureApiBot |
|---------|---------------|---------------|-------------------|
| Authentication | Web session token | OpenAI API key | Azure API key |
| Models | GPT-4, Default | Configurable (GPT-4, GPT-3.5, etc.) | Azure deployments |
| Image Support | Yes (native upload) | Yes (base64 conversion) | Depends on deployment |
| Configuration | Minimal (model selection) | Extensive (model, temperature, system message) | Azure-specific (instance, deployment) |
| Cost | Uses existing account | Charges OpenAI API account | Charges Azure account |
| Implementation Complexity | High (web integration) | Medium | Low (extends API bot) |

Sources:
- [src/app/bots/chatgpt-webapp/index.ts:38-172]()
- [src/app/bots/chatgpt-api/index.ts:108-169]()
- [src/app/bots/chatgpt-azure/index.ts:5-34]()

## Common Patterns

All ChatGPT implementations share:

1. **Inheritance from AbstractBot**: Providing a common interface for bot interactions
2. **Conversation Context Management**: Tracking conversation state for contextual responses
3. **Streaming Response Handling**: Processing chunked responses for real-time updates
4. **Error Handling**: Specialized error handling for authentication and network issues
5. **Image Input Support**: All implementations can process image inputs in some form

Sources:
- [src/app/bots/chatgpt-webapp/index.ts:74-152]()
- [src/app/bots/chatgpt-api/index.ts:46-98]()
- [src/app/bots/chatgpt-azure/index.ts:15-28]()

---

# Page: Bing Implementation

# Bing Implementation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/app/bots/abstract-bot.ts](src/app/bots/abstract-bot.ts)
- [src/app/bots/bing/api.ts](src/app/bots/bing/api.ts)
- [src/app/bots/bing/index.ts](src/app/bots/bing/index.ts)
- [src/app/bots/bing/types.ts](src/app/bots/bing/types.ts)
- [src/rules/bing.json](src/rules/bing.json)
- [src/types/chat.ts](src/types/chat.ts)
- [src/utils/stream-async-iterable.ts](src/utils/stream-async-iterable.ts)

</details>



This document details the technical implementation of Microsoft Bing chat integration within the ChatHub extension. It explains how the BingWebBot class handles conversation management, WebSocket communication, and message processing with the Bing chat service. For information about other bot implementations, see [ChatGPT Implementations](#2.2) and [Other Bot Implementations](#2.4).

## Architecture Overview

The Bing implementation is built around the `BingWebBot` class that extends the `AbstractBot` base class. It communicates with Bing's service primarily through WebSocket connections and handles streaming responses, different conversation styles, and image upload capabilities.

```mermaid
classDiagram
    AbstractBot <|-- BingWebBot
    
    class AbstractBot {
        +sendMessage(params)
        +doSendMessageGenerator(params)
        +supportsImageInput: boolean
        +doSendMessage(params)*
        +resetConversation()*
    }
    
    class BingWebBot {
        -conversationContext: ConversationInfo
        +doSendMessage(params: SendMessageParams)
        +resetConversation()
        +supportsImageInput: true
        -buildChatRequest(conversation, message, imageUrl?)
        -uploadImage(image: File)
        -buildWssUrl(encryptedConversationSignature)
    }
```

Sources: [src/app/bots/bing/index.ts:44-262](), [src/app/bots/abstract-bot.ts:33-89]()

## Conversation Flow

The implementation handles conversations with Bing's service through a defined sequence of steps:

```mermaid
sequenceDiagram
    participant User
    participant BingWebBot
    participant BingAPI["Bing API (conversation/create)"]
    participant ImageAPI["Bing Image API (kblob)"]
    participant WSService["WebSocket Service (ChatHub)"]

    User->>BingWebBot: sendMessage(prompt, image?)
    
    alt First Message in Conversation
        BingWebBot->>BingAPI: createConversation()
        Note over BingWebBot,BingAPI: Establishes conversation context
        BingAPI-->>BingWebBot: conversationId, signature, clientId
    end
    
    opt Image Included
        BingWebBot->>ImageAPI: uploadImage(image)
        ImageAPI-->>BingWebBot: imageUrl (blobId)
    end
    
    BingWebBot->>WSService: open WebSocket connection
    BingWebBot->>WSService: send protocol handshake
    WSService-->>BingWebBot: handshake response
    BingWebBot->>WSService: buildChatRequest(conversation, prompt, imageUrl?)
    
    loop Until Completion
        WSService-->>BingWebBot: stream response events
        BingWebBot-->>User: UPDATE_ANSWER events
    end
    
    WSService-->>BingWebBot: completion event (type 3)
    BingWebBot-->>User: DONE event
    BingWebBot->>WSService: close connection
```

Sources: [src/app/bots/bing/index.ts:103-219](), [src/app/bots/bing/api.ts:14-54]()

## Conversation Context Management

The `BingWebBot` maintains conversation state through the `conversationContext` property of type `ConversationInfo`. This context includes:

- `conversationId`: Unique identifier for the conversation
- `conversationSignature`: Authentication signature
- `clientId`: Client identifier
- `invocationId`: Counter that increments with each message
- `conversationStyle`: Style setting (Balanced, Precise, or Creative)
- `encryptedConversationSignature`: Optional security token

For the first message in a conversation, the bot calls `createConversation()` to establish this context:

```typescript
if (!this.conversationContext) {
  const [conversation, { bingConversationStyle }] = await Promise.all([
    createConversation(), 
    getUserConfig()
  ]);
  this.conversationContext = {
    conversationId: conversation.conversationId,
    conversationSignature: conversation.conversationSignature,
    encryptedConversationSignature: conversation.encryptedConversationSignature,
    clientId: conversation.clientId,
    invocationId: 0,
    conversationStyle: bingConversationStyle,
  }
}
```

Sources: [src/app/bots/bing/index.ts:107-116](), [src/app/bots/bing/types.ts:26-33]()

## WebSocket Communication

The Bing implementation uses a WebSocket connection to communicate with Bing's chat service, enabling real-time streaming of responses:

```mermaid
graph TD
    WSMessage["WebSocket Message"] --> EventTypeCheck{Event Type?}
    
    EventTypeCheck -->|"Empty Object ({})"| SendHandshake["Send Acknowledgment & Chat Request"]
    EventTypeCheck -->|"Type 6 (Ping)"| SendAck["Send Acknowledgment"]
    EventTypeCheck -->|"Type 3 (Completion)"| SignalDone["Signal DONE & Close Connection"]
    EventTypeCheck -->|"Type 1 (Update)"| ProcessUpdate["Process Message & Update Answer"]
    EventTypeCheck -->|"Type 2 (Item)"| ProcessItem["Process Item"]
    
    ProcessItem --> HasMessages{Has Messages?}
    HasMessages -->|Yes| CheckLimits["Check for Turn Limiter"]
    HasMessages -->|No| CheckErrors["Process Error Response"]
    
    CheckLimits -->|"Limited"| RaiseLimitError["Raise CONVERSATION_LIMIT Error"]
    CheckLimits -->|"Not Limited"| UpdateAnswer["Update Answer with Message"]
    
    CheckErrors -->|"UnauthorizedRequest"| RaiseAuthError["Raise BING_UNAUTHORIZED Error"]
    CheckErrors -->|"CaptchaChallenge"| RaiseCaptchaError["Raise BING_CAPTCHA Error"]
    CheckErrors -->|"Other"| RaiseGenericError["Raise UNKNOWN_ERROR"]
```

Key aspects of the WebSocket handling:

1. **Connection Setup**: The bot creates a WebSocket connection to `wss://sydney.bing.com/sydney/ChatHub`
2. **Message Packing**: Uses `websocketUtils` for message formatting
3. **Event Processing**: Processes different event types (1, 2, 3, 6) to handle messages, errors, and connection control
4. **Error Handling**: Detects and reports specific error conditions like authorization issues and limits

Sources: [src/app/bots/bing/index.ts:126-219]()

## Request Construction

The `buildChatRequest` method constructs requests with specific option sets and parameters that control Bing's behavior:

```typescript
private buildChatRequest(conversation: ConversationInfo, message: string, imageUrl?: string) {
  const requestId = uuid()
  const optionsSets = [...OPTIONS_SETS]
  
  // Add conversation style options
  if (conversation.conversationStyle === BingConversationStyle.Precise) {
    optionsSets.push('h3precise')
    tone = 'Precise'
  } else if (conversation.conversationStyle === BingConversationStyle.Creative) {
    optionsSets.push('h3imaginative')
    tone = 'Creative'
  }
  
  return {
    arguments: [{
      source: 'cib',
      optionsSets,
      // Message payload and metadata
      // ...
    }],
    invocationId: conversation.invocationId.toString(),
    target: 'chat',
    type: InvocationEventType.StreamInvocation,
  }
}
```

The `OPTIONS_SETS` array includes numerous flags that configure Bing's response generation, such as `'enablemm'` for multimedia support and `'deepleo'` for deep learning optimization. The conversation style affects how responses are generated by adding style-specific options.

Sources: [src/app/bots/bing/index.ts:47-101](), [src/app/bots/bing/index.ts:12-29]()

## Image Support

The BingWebBot implements image input support through the `uploadImage` method:

```mermaid
graph TD
    UploadImage["uploadImage(image: File)"] --> ConvertToBase64["Convert image to base64"]
    ConvertToBase64 --> CreateFormData["Create FormData with image and metadata"]
    CreateFormData --> SendToKblobEndpoint["Send to /images/kblob endpoint"]
    SendToKblobEndpoint --> ReceiveBlobId["Receive blobId response"]
    ReceiveBlobId --> CreateImageUrl["Create URL with blobId"]
    CreateImageUrl --> ReturnImageUrl["Return image URL for chat request"]
```

The `supportsImageInput` property is set to `true` to indicate this capability. When a message includes an image:

1. The image file is converted to base64 format
2. The base64 data is sent to `https://www.bing.com/images/kblob` with metadata
3. The resulting blob ID is used to create an image URL
4. This URL is included in the chat request

Sources: [src/app/bots/bing/index.ts:226-254](), [src/app/bots/bing/index.ts:122-124]()

## Error Handling

The Bing implementation handles several error types:

| Error Code | Description | Cause | Handling |
|------------|-------------|-------|----------|
| `BING_UNAUTHORIZED` | Authentication failure | Invalid or expired session | Reset conversation context |
| `BING_CAPTCHA` | Captcha challenge | Security verification needed | Reset conversation context |
| `CONVERSATION_LIMIT` | Turn limit reached | Exceeded max turns in conversation | Report to user |
| `NETWORK_ERROR` | Connection issues | Failed WebSocket connection | Report to user |
| `MISSING_HOST_PERMISSION` | Permission issue | Missing `wss://*.bing.com/` permission | Report to user |

The error detection happens primarily in the WebSocket event handling logic, where different error conditions trigger specific `ChatError` instances with appropriate error codes.

Sources: [src/app/bots/bing/index.ts:156-186](), [src/app/bots/bing/api.ts:39-45](), [src/app/bots/bing/index.ts:104-106]()

## API Endpoints and Headers

The implementation communicates with several Bing endpoints:

1. **Conversation API**: `https://www.bing.com/turing/conversation/create`
   - Creates new conversation sessions
   - Returns necessary identifiers and signatures

2. **Image Upload API**: `https://www.bing.com/images/kblob`
   - Handles image uploads
   - Returns blob IDs for referencing in chat

3. **WebSocket API**: `wss://sydney.bing.com/sydney/ChatHub`
   - Handles real-time chat communication

To make these requests work correctly, the extension includes header modification rules in `src/rules/bing.json` that set the `origin` and `referer` headers to `https://www.bing.com` for all requests to Bing endpoints.

Sources: [src/app/bots/bing/api.ts:12](), [src/app/bots/bing/index.ts:245-247](), [src/app/bots/bing/index.ts:256-261](), [src/rules/bing.json:1-26]()

## Integration with AbstractBot

The `BingWebBot` integrates with ChatHub's bot framework by:

1. Extending the `AbstractBot` class
2. Implementing required methods:
   - `doSendMessage`: Core message sending logic
   - `resetConversation`: Resets conversation state
3. Setting properties:
   - `supportsImageInput`: Set to `true` to enable image input

The message sending process leverages the common framework provided by `AbstractBot`, which handles the streaming of responses through a `ReadableStream` and converts WebSocket events into a standardized format for the UI.

Sources: [src/app/bots/bing/index.ts:44-46](), [src/app/bots/abstract-bot.ts:33-89](), [src/app/bots/abstract-bot.ts:34-77]()

---

# Page: Other Bot Implementations

# Other Bot Implementations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.prettierignore](.prettierignore)
- [src/app/bots/bard/api.ts](src/app/bots/bard/api.ts)
- [src/app/bots/bard/index.ts](src/app/bots/bard/index.ts)
- [src/app/bots/chatgpt/index.ts](src/app/bots/chatgpt/index.ts)
- [src/app/bots/claude-web/api.ts](src/app/bots/claude-web/api.ts)
- [src/app/bots/claude-web/index.ts](src/app/bots/claude-web/index.ts)
- [src/app/bots/claude/index.ts](src/app/bots/claude/index.ts)
- [src/app/bots/gradio/index.ts](src/app/bots/gradio/index.ts)
- [src/app/bots/lmsys/index.ts](src/app/bots/lmsys/index.ts)
- [src/app/bots/poe/index.ts](src/app/bots/poe/index.ts)
- [src/app/components/Chat/MessageBubble.tsx](src/app/components/Chat/MessageBubble.tsx)
- [src/app/components/Markdown/index.tsx](src/app/components/Markdown/index.tsx)
- [src/app/components/Markdown/markdown.css](src/app/components/Markdown/markdown.css)
- [src/app/utils/markdown.ts](src/app/utils/markdown.ts)

</details>



This page documents the implementation details of bot integrations beyond the core ChatGPT and Bing implementations. It covers Claude, Google Bard, LMSYS, and Poe platform integrations. For information about ChatGPT implementations, see [ChatGPT Implementations](#2.2). For information about Bing implementation, see [Bing Implementation](#2.3).

## Overview of Alternative Bot Implementations

ChatHub supports multiple AI assistant implementations beyond the primary ChatGPT and Bing models. Each implementation follows the AbstractBot pattern described in [Bot Factory Pattern](#2.1) but may use different communication methods such as API calls, web interfaces, or WebSocket connections depending on the service.

```mermaid
graph TD
    subgraph "Bot Hierarchy"
        AbstractBot["AbstractBot"] --> AsyncAbstractBot["AsyncAbstractBot"]
        AbstractBot --> BardBot["BardBot"]
        AbstractBot --> ClaudeWebBot["ClaudeWebBot"]
        AbstractBot --> GradioBot["GradioBot"]
        AbstractBot --> PoeWebBot["PoeWebBot"]
        
        AsyncAbstractBot --> ClaudeBot["ClaudeBot"]
        GradioBot --> LMSYSBot["LMSYSBot"]
    end
    
    subgraph "Communication Methods"
        BardBot --> RESTRequest["REST API"]
        ClaudeWebBot --> SSE["Server-Sent Events"]
        GradioBot --> WebSocket["WebSocket"]
        PoeWebBot --> WebSocketPoe["WebSocket (Poe)"]
        ClaudeBot --> ComMode{"Communication Mode"}
        
        ComMode --> ClaudeAPI["Claude API"]
        ComMode --> ClaudeWeb["Claude Web"]
        ComMode --> PoeClaude["Poe Claude"]
        ComMode --> OpenRouter["OpenRouter Claude"]
    end
```

Sources: [src/app/bots/claude/index.ts](), [src/app/bots/bard/index.ts](), [src/app/bots/lmsys/index.ts](), [src/app/bots/poe/index.ts]()

## Claude Implementation

Claude is implemented with multiple options for connecting to the service, managed through a primary `ClaudeBot` class that serves as a factory to instantiate the appropriate implementation.

### Claude Bot Implementation Options

```mermaid
graph TD
    subgraph "Claude Bot System"
        ClaudeBot["ClaudeBot (AsyncAbstractBot)"] --> ModeSelection{"claudeMode?"}
        
        ModeSelection -->|"API"| ClaudeApiBot["ClaudeApiBot"]
        ModeSelection -->|"Webapp"| ClaudeWebBot["ClaudeWebBot"]
        ModeSelection -->|"Poe"| PoeWebBot["PoeWebBot (with Claude model)"]
        ModeSelection -->|"OpenRouter"| OpenRouterBot["OpenRouterBot (with Claude model)"]
        
        ClaudeBot --> WebAccess{"claudeWebAccess?"}
        WebAccess -->|"true"| AgentExecution["agent.execute()"]
        WebAccess -->|"false"| DirectExecution["doSendMessageGenerator()"]
    end
```

Sources: [src/app/bots/claude/index.ts:10-42]()

### Claude Web Implementation

The Claude web implementation interacts with Claude.ai's web interface through their API endpoints.

```mermaid
flowchart TD
    subgraph "Claude Web Implementation"
        WebBot["ClaudeWebBot"] --> Initialize["Initialize (Check permissions)"]
        Initialize --> FetchOrgId["fetchOrganizationId()"]
        FetchOrgId --> CreateConv["createConversation()"]
        CreateConv --> GenerateTitle["generateChatTitle() (async)"]
        GenerateTitle --> SendMessage["Send message to claude.ai API"]
        SendMessage --> ParseSSE["Parse SSE Response"]
        ParseSSE --> ReturnResult["Return result to user"]
    end
```

Sources: [src/app/bots/claude-web/index.ts:11-88](), [src/app/bots/claude-web/api.ts:1-46]()

The Claude web implementation includes:

1. Permission checks for claude.ai domain
2. Organization ID fetching for authentication
3. Conversation context management
4. Server-Sent Events (SSE) parsing for real-time responses
5. Model fallback mechanism (tries claude-2.1, falls back to claude-2.0 if needed)

## Google Bard Implementation

The Bard implementation connects to Google's Bard service using REST API calls and supports both text and image inputs.

```mermaid
flowchart TD
    subgraph "Bard Bot Implementation"
        BardBot["BardBot"] --> CheckContext{"Conversation\nContext Exists?"}
        CheckContext -->|"No"| FetchParams["fetchRequestParams()"]
        CheckContext -->|"Yes"| UseExisting["Use Existing Context"]
        
        FetchParams --> SetContext["Set conversation context"]
        UseExisting --> ImageCheck{"Image\nIncluded?"}
        SetContext --> ImageCheck
        
        ImageCheck -->|"Yes"| UploadImage["uploadImage()"]
        ImageCheck -->|"No"| PreparePayload["Prepare payload"]
        UploadImage --> PreparePayload
        
        PreparePayload --> SendRequest["Send request to Bard"]
        SendRequest --> ParseResponse["parseBardResponse()"]
        ParseResponse --> UpdateContext["Update context IDs"]
        UpdateContext --> ReturnResult["Return result"]
    end
```

Sources: [src/app/bots/bard/index.ts:1-107](), [src/app/bots/bard/api.ts:1-44]()

Key features of the Bard implementation:

1. Authentication via extracted HTML variables (`SNlM0e` and `cfb2h`)
2. Conversation context management with context IDs
3. Image upload support
4. Response parsing with image rendering support in markdown

## LMSYS Implementation

LMSYS implementation connects to chat.lmsys.org's models using a WebSocket-based approach through the Gradio framework.

```mermaid
flowchart TD
    subgraph "LMSYS Bot Implementation"
        LMSYSBot["LMSYSBot"] --> GradioBot["extends GradioBot"]
        GradioBot --> CreateSession["createSession()"]
        CreateSession --> InitSession["initializeSession()"]
        InitSession --> WSConnect1["Connect WebSocket (fn 36)"]
        InitSession --> WSConnect2["Connect WebSocket (fn 43)"]
        
        WSConnect1 --> ConnectHandshake1["WebSocket Handshake"]
        WSConnect2 --> ConnectHandshake2["WebSocket Handshake"]
        
        ConnectHandshake1 & ConnectHandshake2 --> ReadyToSend["Ready to send messages"]
    end
```

Sources: [src/app/bots/lmsys/index.ts:1-47](), [src/app/bots/gradio/index.ts:1-127]()

The LMSYS implementation:

1. Extends the generic GradioBot class
2. Uses WebSocket for communication with the LMSYS server
3. Requires two separate WebSocket connections for initialization
4. Uses function indices to distinguish message types (36 and 43)
5. Includes error handling for connection issues

## Poe Implementation

Poe implementation provides access to multiple AI models hosted on Poe's platform, including variants of ChatGPT and Claude.

```mermaid
flowchart TD
    subgraph "Poe Web Bot Implementation"
        PoeWebBot["PoeWebBot"] --> CheckPermission["Check poe.com permission"]
        CheckPermission --> ContextCheck{"Context Exists?"}
        
        ContextCheck -->|"No"| GetChatInfo["getChatInfo()"]
        ContextCheck -->|"Yes"| UseContext["Use existing context"]
        
        GetChatInfo --> ConnectWS["connectWebsocket()"]
        GetChatInfo --> Subscribe["subscribe()"]
        GetChatInfo --> SendBreak["sendChatBreak()"]
        
        ConnectWS & Subscribe & SendBreak --> SetupListeners["Setup WebSocket listeners"]
        UseContext --> SetupListeners
        
        SetupListeners --> SendMessage["sendMessageRequest()"]
        SendMessage --> ProcessResponse["Process WebSocket responses"]
        ProcessResponse --> EmitEvents["Emit events to UI"]
    end
```

Sources: [src/app/bots/poe/index.ts:1-198]()

Key aspects of the Poe implementation:

1. Permission check for poe.com domain
2. WebSocket connection and subscription to message events
3. Support for multiple models (GPT-3.5, GPT-4, Claude variants)
4. Real-time updates through WebSocket listeners
5. Chat break functionality to separate conversations

## Common Patterns and Response Handling

All bot implementations share common patterns for response processing and error handling:

| Bot Type | Communication Method | Response Format | Markdown Support |
|----------|---------------------|-----------------|------------------|
| Claude Web | Server-Sent Events | JSON in SSE | Native |
| Bard | REST API | JSON with parsed HTML | Includes image support |
| LMSYS | WebSocket (Gradio) | HTML or text | Converted with html2md |
| Poe | WebSocket | Text | Native |

Each bot implementation:

1. Extends AbstractBot or AsyncAbstractBot
2. Implements doSendMessage method
3. Maintains conversation context
4. Provides resetConversation functionality
5. Emits events for UI updates

### Response Rendering

All responses are rendered using the Markdown component, which supports:

```mermaid
flowchart TD
    subgraph "Markdown Rendering Pipeline"
        RawText["Bot Response Text"] --> ReactMarkdown["ReactMarkdown Component"]
        ReactMarkdown --> RemarkPlugins["Remark Plugins\n(Math, SuperSub, Breaks, GFM)"]
        ReactMarkdown --> RehypePlugins["Rehype Plugins\n(Highlight)"]
        RemarkPlugins & RehypePlugins --> CustomComponents["Custom Components\n(Code, Links)"]
        CustomComponents --> RenderedMarkdown["Rendered Markdown in UI"]
    end
```

Sources: [src/app/components/Markdown/index.tsx:1-80](), [src/app/components/Markdown/markdown.css:1-35]()

## Error Handling

Each bot implementation includes specific error handling for authentication issues, network problems, and service-specific errors:

| Bot | Error Types | Error Codes |
|-----|-------------|-------------|
| Bard | Authentication | BARD_UNAUTHORIZED |
| Bard | Response | BARD_EMPTY_RESPONSE |
| Claude Web | Authentication | CLAUDE_WEB_UNAUTHORIZED |
| Claude Web | Availability | CLAUDE_WEB_UNAVAILABLE |
| LMSYS | WebSocket | LMSYS_WS_ERROR |
| LMSYS | Session | LMSYS_SESSION_EXPIRED |
| Poe | Permissions | MISSING_POE_HOST_PERMISSION |
| Poe | Limits | POE_MESSAGE_LIMIT |

Each error is displayed to the user with appropriate actions for resolution.

Sources: [src/app/bots/bard/api.ts:16-18](), [src/app/bots/bard/api.ts:26-28](), [src/app/bots/claude-web/api.ts:13-14](), [src/app/bots/claude-web/api.ts:28-30](), [src/app/bots/lmsys/index.ts:32-34](), [src/app/bots/gradio/index.ts:96-98](), [src/app/bots/poe/index.ts:43-44](), [src/app/bots/poe/index.ts:138-139]()

---

# Page: User Interface

# User Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/app/components/Chat/ConversationPanel.tsx](src/app/components/Chat/ConversationPanel.tsx)
- [src/app/components/Layout.tsx](src/app/components/Layout.tsx)
- [src/app/components/Sidebar/index.tsx](src/app/components/Sidebar/index.tsx)
- [src/app/hooks/use-chat.ts](src/app/hooks/use-chat.ts)
- [src/app/pages/MultiBotChatPanel.tsx](src/app/pages/MultiBotChatPanel.tsx)
- [src/app/pages/SingleBotChatPanel.tsx](src/app/pages/SingleBotChatPanel.tsx)
- [src/app/state/index.ts](src/app/state/index.ts)

</details>



This document provides a technical overview of the ChatHub user interface system. It covers the main UI components, their relationships, and how they interact with the chat bots and state management. For information about specific bot implementations, see [Bot System](#2).

## UI Architecture Overview

The ChatHub user interface follows a component-based architecture built with React. The UI is structured hierarchically, with a main Layout component containing the Sidebar for navigation and the main content area for displaying different panels.

```mermaid
graph TD
    subgraph "Layout Structure"
        Layout["Layout Component"]
        Layout --> Sidebar["Sidebar Navigation"]
        Layout --> ContentArea["Main Content Area (Outlet)"]
    end
    
    subgraph "Content Pages"
        ContentArea --> MultiBotChat["MultiBotChatPanel"]
        ContentArea --> SingleBotChat["SingleBotChatPanel"]
        ContentArea --> SettingsPage["Settings Page"]
        ContentArea --> PremiumPage["Premium Page"]
    end
    
    subgraph "Conversation Components"
        MultiBotChat & SingleBotChat --> ConversationPanel["ConversationPanel"]
        ConversationPanel --> ChatMessageList["ChatMessageList"]
        ConversationPanel --> ChatMessageInput["ChatMessageInput"]
        ConversationPanel --> Controls["Control Components"]
    end
    
    Controls --> HistoryDialog["HistoryDialog"]
    Controls --> ShareDialog["ShareDialog"]
    Controls --> WebAccessCheckbox["WebAccessCheckbox"]
```

Sources:
- [src/app/components/Layout.tsx:9-26]()
- [src/app/components/Sidebar/index.tsx:38-134]()
- [src/app/components/Chat/ConversationPanel.tsx:34-159]()

## Layout and Navigation

The main layout of ChatHub is defined in the `Layout` component, which establishes a grid structure for the application. It contains the `Sidebar` component for navigation and the `Outlet` component from React Router for displaying the main content.

```mermaid
graph TD
    subgraph "Layout Component"
        Layout["Layout (Layout.tsx)"]
        Layout --> Sidebar["Sidebar (Sidebar/index.tsx)"]
        Layout --> Outlet["Outlet (Content Area)"]
        Layout --> ModalSystem["Modal System"]
    end
    
    subgraph "Sidebar Components"
        Sidebar --> NavLinks["Navigation Links"]
        Sidebar --> BottomActions["Bottom Actions"]
        
        NavLinks --> AllInOneLink["All-In-One Link"]
        NavLinks --> BotLinks["Individual Bot Links"]
        
        BottomActions --> PremiumEntry["PremiumEntry"]
        BottomActions --> IconButtons["Icon Buttons"]
    end
    
    subgraph "Modal Components"
        ModalSystem --> DiscountModal["DiscountModal"]
        ModalSystem --> PremiumModal["PremiumModal"]
        ModalSystem --> ReleaseNotesModal["ReleaseNotesModal"]
    end
```

The `Layout` component uses Jotai atoms (`themeColorAtom` and `followArcThemeAtom`) to manage theme colors. The `Sidebar` component contains navigation links to the All-In-One view and individual chat bots, which are generated dynamically based on the enabled bots.

Sources:
- [src/app/components/Layout.tsx:9-26]()
- [src/app/components/Sidebar/index.tsx:38-134]()
- [src/app/state/index.ts:27-34]()

## Conversation Panels

The conversation panels are the core UI components for interacting with chat bots. There are two main types:

1. **SingleBotChatPanel**: For interacting with a single chat bot
2. **MultiBotChatPanel**: For interacting with multiple chat bots simultaneously

### Single Bot Chat Panel

The `SingleBotChatPanel` component renders a single conversation panel for the specified bot. It uses the `useChat` hook to manage the chat state and interactions with the bot.

```mermaid
graph TD
    subgraph "SingleBotChatPanel"
        SingleBotPanel["SingleBotChatPanel (SingleBotChatPanel.tsx)"]
        SingleBotPanel --> UseChat["useChat hook"]
        SingleBotPanel --> Conversation["ConversationPanel"]
        
        UseChat --> ChatState["Chat State (chatFamily atom)"]
        UseChat --> BotInstance["Bot Instance"]
        
        Conversation --> SendMessage["sendMessage"]
        Conversation --> StopGenerating["stopGenerating"]
        Conversation --> ResetConversation["resetConversation"]
    end
```

The `SingleBotChatPanel` is a simple component that essentially passes through the chat state and functions from the `useChat` hook to the `ConversationPanel` component.

Sources:
- [src/app/pages/SingleBotChatPanel.tsx:10-27]()
- [src/app/hooks/use-chat.ts:12-138]()

### Multi-Bot Chat Panel

The `MultiBotChatPanel` component is more complex, supporting different layouts for displaying multiple bots side by side. It uses the `layoutAtom` to determine which layout to display:

```mermaid
graph TD
    subgraph "MultiBotChatPanel Structure"
        MultiBot["MultiBotChatPanel"]
        MultiBot --> LayoutValue["layoutAtom value"]
        
        LayoutValue --> |"2"| TwoPanel["TwoBotChatPanel"]
        LayoutValue --> |"3"| ThreePanel["ThreeBotChatPanel"]
        LayoutValue --> |"4"| FourPanel["FourBotChatPanel"]
        LayoutValue --> |"sixGrid"| SixPanel["SixBotChatPanel"]
        LayoutValue --> |"imageInput"| ImagePanel["ImageInputPanel"]
        
        TwoPanel & ThreePanel & FourPanel & SixPanel & ImagePanel --> GeneralPanel["GeneralChatPanel"]
        
        GeneralPanel --> ConversationPanels["Multiple ConversationPanel components"]
        GeneralPanel --> SharedInput["Shared ChatMessageInput"]
    end
```

Each specific panel layout (like `TwoBotChatPanel`) creates the appropriate number of chat instances using the `useChat` hook and passes them to the `GeneralChatPanel` component, which renders multiple `ConversationPanel` components in a grid layout with a shared input at the bottom.

Sources:
- [src/app/pages/MultiBotChatPanel.tsx:35-186]()
- [src/app/pages/MultiBotChatPanel.tsx:188-213]()

## The Conversation Panel Component

The `ConversationPanel` component is the most important UI component for chat interactions. It renders a complete chat interface including:

1. A header with bot information and control buttons
2. The message list
3. The message input area

```mermaid
graph TD
    subgraph "ConversationPanel Component"
        ConversationPanel["ConversationPanel (ConversationPanel.tsx)"]
        
        ConversationPanel --> Header["Header Section"]
        ConversationPanel --> MessageList["ChatMessageList"]
        ConversationPanel --> InputSection["Input Section"]
        ConversationPanel --> Dialogs["Dialogs"]
        
        Header --> BotInfo["Bot Info (avatar, name)"]
        Header --> WebAccess["WebAccessCheckbox"]
        Header --> ControlButtons["Control Buttons (share, clear, history)"]
        
        InputSection --> Divider["Divider"]
        InputSection --> MessageInput["ChatMessageInput"]
        InputSection --> ActionButton["Action Button (send/stop)"]
        
        Dialogs --> ShareDialog["ShareDialog"]
        Dialogs --> HistoryDialog["HistoryDialog"]
    end
```

The `ConversationPanel` receives props that include:
- `botId`: The ID of the bot
- `bot`: The bot instance
- `messages`: The list of messages
- `onUserSendMessage`: Function to send a message
- `generating`: Boolean indicating if the bot is generating a response
- `stopGenerating`: Function to stop generation
- `resetConversation`: Function to reset the conversation
- `mode`: Display mode ('full' or 'compact')
- `onSwitchBot`: Optional function to switch bots in multi-bot view

Sources:
- [src/app/components/Chat/ConversationPanel.tsx:22-32]()
- [src/app/components/Chat/ConversationPanel.tsx:34-159]()

## State Management

ChatHub uses Jotai for state management. The UI state is managed using atoms for chat state, theme, sidebar collapse state, and layout configuration.

```mermaid
graph LR
    subgraph "UI State Atoms"
        chatFamily["chatFamily (chat state atom family)"]
        themeAtoms["Theme Atoms (themeColorAtom, followArcThemeAtom)"]
        layoutAtom["layoutAtom (multi-panel layout)"]
        sidebarAtom["sidebarCollapsedAtom"]
        modalAtoms["Modal Atoms (showPremiumModalAtom, etc.)"]
    end
    
    subgraph "UI Components"
        ConversationComponents["Conversation Components"]
        LayoutComponents["Layout Components"]
        SidebarComponent["Sidebar Component"]
        MultiBotPanel["MultiBotChatPanel"]
    end
    
    chatFamily <--> ConversationComponents
    themeAtoms <--> LayoutComponents
    sidebarAtom <--> SidebarComponent
    layoutAtom <--> MultiBotPanel
    modalAtoms <--> LayoutComponents
```

### Chat State Management

The chat state is managed through the `chatFamily` atom family, which creates individual atoms for each bot and page combination. The `useChat` hook provides a clean interface for components to interact with this state.

The chat state includes:
- The bot instance
- The message history
- Generation state (if a message is being generated)
- The abort controller for canceling generation
- A unique conversation ID

The `useChat` hook returns an object with functions for sending messages, resetting the conversation, and stopping message generation.

Sources:
- [src/app/state/index.ts:13-25]()
- [src/app/hooks/use-chat.ts:12-138]()

### Layout and Theme State

The UI layout configuration is stored in atoms:
- `layoutAtom`: Controls the layout of the multi-bot chat panel (2, 3, 4, 6 panels, or image input mode)
- `themeColorAtom`: Stores the theme color
- `followArcThemeAtom`: Controls whether to follow the Arc browser theme
- `sidebarCollapsedAtom`: Tracks whether the sidebar is collapsed

These atoms use `atomWithStorage` from Jotai, which persists the state values in browser storage.

Sources:
- [src/app/state/index.ts:27-31]()
- [src/app/pages/MultiBotChatPanel.tsx:20]()

## Message Input and Display

The chat interface includes components for inputting messages and displaying the conversation history.

### ChatMessageInput Component

The `ChatMessageInput` component provides a text input for sending messages to bots. It supports features like:
- Text input with auto-focus
- Image input for bots that support it
- Custom action buttons (Send or Stop buttons)
- Different display modes (full or compact)

### ChatMessageList Component

The `ChatMessageList` component displays the conversation history as a scrollable list of messages. Each message is rendered using a `ChatMessageCard` component, which supports:
- Markdown rendering for bot responses
- Error display and actions
- User message display with optional image attachments

Sources:
- [src/app/components/Chat/ConversationPanel.tsx:134-150]()

## Panel Layouts

The multi-bot chat panel supports several different layouts, controlled by the `layoutAtom`:

| Layout Value | Description |
|--------------|-------------|
| 2 | Two bots side by side |
| 3 | Three bots in a grid |
| 4 | Four bots in a 2×2 grid |
| 'sixGrid' | Six bots in a 3×2 grid |
| 'imageInput' | Three specific bots with image input support |

Each layout is implemented as a separate component that creates the appropriate number of chat instances and passes them to the `GeneralChatPanel` component.

Sources:
- [src/app/pages/MultiBotChatPanel.tsx:137-186]()
- [src/app/pages/MultiBotChatPanel.tsx:188-202]()

## UI Interaction Flow

The following diagram illustrates the data flow during a typical user interaction with the chat interface:

```mermaid
sequenceDiagram
    participant User
    participant Input as "ChatMessageInput"
    participant Panel as "ConversationPanel"
    participant Hook as "useChat Hook"
    participant Bot as "Bot Instance"
    participant State as "Chat State (Jotai)"
    participant List as "ChatMessageList"
    
    User->>Input: Types message and clicks Send
    Input->>Panel: onSubmit(input, image?)
    Panel->>Hook: sendMessage(input, image?)
    Hook->>State: Add user message and empty bot message
    Hook->>Bot: sendMessage(params)
    State-->>List: Update with new messages
    Bot->>Hook: Stream response chunks
    Hook->>State: Update bot message text
    State-->>List: Update with new bot text
    List-->>User: Display updated messages
```

This flow shows how user actions propagate through the component hierarchy and state management system to create a responsive chat interface.

Sources:
- [src/app/hooks/use-chat.ts:28-84]()
- [src/app/components/Chat/ConversationPanel.tsx:48-53]()

## Conclusion

The ChatHub UI system provides a flexible framework for interacting with multiple AI chat services through a common interface. The component-based architecture with React and Jotai for state management allows for modular development and extension. The key components are the Layout, Sidebar, and ConversationPanel, which work together to create a seamless user experience.

For information about the specific bot implementations that integrate with this UI, see [Bot System](#2). For details about the settings interface, see [Settings and Configuration](#4).

---

# Page: Layout and Navigation

# Layout and Navigation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/app/components/Layout.tsx](src/app/components/Layout.tsx)
- [src/app/components/Sidebar/index.tsx](src/app/components/Sidebar/index.tsx)
- [src/app/state/index.ts](src/app/state/index.ts)

</details>



This document covers the layout structure and navigation system of the ChatHub UI. It details how the interface is organized and how users navigate between different parts of the application.

For information about specific conversation components, see [Conversation Panel](#3.2).

## Overview

The ChatHub application uses a two-column layout with a collapsible sidebar for navigation and a main content area for displaying active content. The layout system establishes the overall structure while the navigation system allows users to move between different views.

## Layout Component

The main layout component creates the application's foundational structure:

```mermaid
graph LR
    Layout["Layout Component"] --> Sidebar["Sidebar Component"]
    Layout --> ContentArea["Content Area (Outlet)"]
    ContentArea --> ActiveView["Active View (Router Outlet)"]
    Layout --> Modals["Application-Level Modals"]
    Modals --> DiscountModal["Discount Modal"]
    Modals --> PremiumModal["Premium Modal"]
    Modals --> ReleaseNotesModal["Release Notes Modal"]
```

The Layout component:
- Creates a CSS grid with a sidebar column and main content column
- Applies theme colors to the background based on user preferences
- Embeds the Sidebar component for navigation
- Contains a Router Outlet for displaying the active route
- Includes application-level modals

Sources: [src/app/components/Layout.tsx:9-26]()

### Theme Integration

The layout background color is determined by the theme settings:

```mermaid
graph TD
    ThemeSystem["Theme System"] --> ThemeColorAtom["themeColorAtom"]
    ThemeSystem --> FollowArcThemeAtom["followArcThemeAtom"]
    
    FollowArcThemeAtom --> |"Controls theme source"| ThemeSource{"Theme Source?"}
    ThemeSource -->|"If true"| ArcBrowserTheme["Arc Browser Theme"]
    ThemeSource -->|"If false"| CustomTheme["Custom Theme Color"]
    
    ThemeColorAtom --> CustomTheme
    Layout["Layout Component"] --> |"Applies"| BackgroundColor["Background Color"]
    ThemeSource --> BackgroundColor
```

The layout component applies different background colors depending on user preferences:
- If `followArcTheme` is true, it uses the Arc browser's theme color
- Otherwise, it uses the custom theme color stored in `themeColorAtom`

Sources: [src/app/components/Layout.tsx:10-15](), [src/app/state/index.ts:29-30]()

## Sidebar Navigation Component

The sidebar provides the primary navigation interface for ChatHub:

```mermaid
graph TD
    Sidebar["Sidebar Component"] --> LogoSection["Logo Section"]
    Sidebar --> NavLinks["Navigation Links"]
    Sidebar --> BottomSection["Bottom Section"]
    
    LogoSection --> AppLogo["App Logo"]
    LogoSection --> CollapseButton["Collapse Toggle Button"]
    
    NavLinks --> AllInOneLink["All-In-One Link"]
    NavLinks --> BotLinks["Individual Bot Links"]
    
    BottomSection --> PremiumEntry["Premium Entry"]
    BottomSection --> UtilityLinks["Utility Links"]
    
    UtilityLinks --> GithubLink["GitHub Link"]
    UtilityLinks --> FeedbackLink["Feedback Link"]
    UtilityLinks --> ThemeSettingLink["Theme Settings"]
    UtilityLinks --> SettingsLink["Settings Link"]
```

The sidebar presents navigation options and utility links in a structured format, with the main navigation links in the center and utility functions at the bottom.

Sources: [src/app/components/Sidebar/index.tsx:38-136]()

### Collapsible Sidebar

The sidebar can be collapsed to provide more screen space for content:

```mermaid
graph TD
    SidebarState["Sidebar State"] --> SidebarCollapsedAtom["sidebarCollapsedAtom"]
    SidebarCollapsedAtom --> |"Controls"| ViewState{"Collapsed?"}
    
    ViewState -->|"If true"| CollapsedView["Collapsed View"]
    ViewState -->|"If false"| ExpandedView["Expanded View"]
    
    CollapsedView --> IconsOnly["Icons Only"]
    CollapsedView --> NarrowWidth["Narrower Width"]
    CollapsedView --> VerticalLayout["Vertical Layout"]
    
    ExpandedView --> IconsAndText["Icons + Text"]
    ExpandedView --> FullWidth["230px Width"]
    ExpandedView --> HorizontalLayout["Horizontal Layout"]
    
    CollapseButton["Collapse Button"] --> |"Toggles"| SidebarCollapsedAtom
```

The collapse state affects:
- Width of the sidebar (230px when expanded, narrower when collapsed)
- Display of text labels (hidden when collapsed)
- Arrangement of logo and collapse button (vertical when collapsed, horizontal when expanded)

The collapsed state is persisted in browser storage via the `sidebarCollapsedAtom`.

Sources: [src/app/components/Sidebar/index.tsx:40](), [src/app/components/Sidebar/index.tsx:66-78](), [src/app/state/index.ts:28]()

### Navigation Links

The sidebar displays navigation links to different parts of the application:

| Link Type | Route | Component |
|-----------|-------|-----------|
| All-In-One | `/` | NavLink |
| Individual Bots | `/chat/$botId` | NavLink (dynamically generated for each enabled bot) |
| Settings | `/setting` | Link |

The `NavLink` component is used for the All-In-One view and individual bot pages, while a standard `Link` component is used for the Settings page.

```mermaid
graph TD
    NavLinks["Navigation Links"] --> AllInOneLink["All-In-One Link (/)" ]
    NavLinks --> DynamicBotLinks["Dynamic Bot Links (/chat/$botId)"]
    NavLinks --> SettingsLink["Settings Link (/setting)"]
    
    DynamicBotLinks --> |"Generated from"| EnabledBots["enabledBots() Hook"]
    
    NavLink["NavLink Component"] --> |"Properties"| NavProperties["Navigation Properties"]
    NavProperties --> ToProperty["to (route)"]
    NavProperties --> TextProperty["text (display text)"]
    NavProperties --> IconProperty["icon (bot avatar)"]
    NavProperties --> IconOnlyProperty["iconOnly (collapsed state)"]
```

Individual bot links are dynamically generated based on the list of enabled bots returned by the `useEnabledBots` hook.

Sources: [src/app/components/Sidebar/index.tsx:81-93](), [src/app/components/Sidebar/index.tsx:123-127]()

## State Management for Layout

The layout and navigation system uses Jotai atoms for state management:

```mermaid
graph TD
    LayoutStateAtoms["Layout-Related Atoms"] --> SidebarCollapsedAtom["sidebarCollapsedAtom"]
    LayoutStateAtoms --> ThemeColorAtom["themeColorAtom"]
    LayoutStateAtoms --> FollowArcThemeAtom["followArcThemeAtom"]
    
    SidebarCollapsedAtom --> |"Default: false"| SidebarState["Sidebar Collapsed State"]
    ThemeColorAtom --> |"Default: system theme"| ThemeColor["Theme Color"]
    FollowArcThemeAtom --> |"Default: false"| ArcThemeState["Follow Arc Theme State"]
    
    SidebarState & ThemeColor & ArcThemeState --> |"Persisted in"| BrowserStorage["Browser Storage"]
    
    SidebarComponent["Sidebar Component"] --> |"Uses"| SidebarCollapsedAtom
    LayoutComponent["Layout Component"] --> |"Uses"| ThemeColorAtom
    LayoutComponent --> |"Uses"| FollowArcThemeAtom
```

All layout-related state is persisted in browser storage using Jotai's `atomWithStorage` utility:

| Atom | Purpose | Default Value | Used By |
|------|---------|---------------|---------|
| `sidebarCollapsedAtom` | Controls sidebar collapsed state | `false` | Sidebar |
| `themeColorAtom` | Stores custom theme color | Default theme color | Layout |
| `followArcThemeAtom` | Controls Arc theme integration | `false` | Layout |

Sources: [src/app/state/index.ts:28-30]()

## Content Rendering and Routing

The Layout component works with TanStack Router to handle navigation and content rendering:

```mermaid
graph TD
    Router["TanStack Router"] --> Routes["Application Routes"]
    Routes --> AllInOneRoute["/ (All-In-One View)"]
    Routes --> SingleBotRoute["/chat/$botId (Single Bot View)"]
    Routes --> SettingsRoute["/setting (Settings View)"]
    
    Layout["Layout Component"] --> Outlet["Router Outlet Component"]
    Outlet --> |"Renders active route"| Routes
    
    SidebarLinks["Sidebar Navigation Links"] --> |"Navigate to"| Routes
```

The Layout component contains a TanStack Router `Outlet` component, which renders the content for the currently active route. The Sidebar's navigation links use TanStack Router's `Link` and `NavLink` components to navigate between different routes.

Sources: [src/app/components/Layout.tsx:1](), [src/app/components/Layout.tsx:17-19](), [src/app/components/Sidebar/index.tsx:1](), [src/app/components/Sidebar/index.tsx:82-92](), [src/app/components/Sidebar/index.tsx:124-126]()

## Additional UI Elements

The Layout system includes several additional UI elements:

### Premium Features Entry

When the sidebar is expanded, it displays a premium features entry, providing access to premium functionality.

Sources: [src/app/components/Sidebar/index.tsx:96-100]()

### Utility Links

The sidebar includes utility links to:
- GitHub repository (external link)
- Feedback page (external link)
- Theme settings modal (internal modal)
- Application settings (internal route)

These links are displayed as icon buttons in the bottom section of the sidebar.

Sources: [src/app/components/Sidebar/index.tsx:101-127]()

### Application-Level Modals

The Layout component includes several application-level modals:
- `DiscountModal`: Displays special discount offers
- `PremiumModal`: Provides information about premium features
- `ReleaseNotesModal`: Shows release notes for new versions

These modals are displayed when their corresponding state atoms are activated.

Sources: [src/app/components/Layout.tsx:21-23]()

---

# Page: Conversation Panel

# Conversation Panel

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/app/components/Chat/ConversationPanel.tsx](src/app/components/Chat/ConversationPanel.tsx)
- [src/app/hooks/use-chat.ts](src/app/hooks/use-chat.ts)
- [src/app/pages/MultiBotChatPanel.tsx](src/app/pages/MultiBotChatPanel.tsx)
- [src/app/pages/SingleBotChatPanel.tsx](src/app/pages/SingleBotChatPanel.tsx)

</details>



The Conversation Panel is a core UI component in ChatHub that manages the interaction between users and bot instances. It provides a consistent interface for displaying chat messages, sending user inputs, and controlling conversation flow with various AI chat services. This component serves as the primary interaction surface for both single-bot views and multi-bot comparison views.

For information about managing multiple conversations via the history system, see [Chat History](#3.5).

## Component Overview

The Conversation Panel encapsulates the complete chat experience for a specific bot instance. It handles:

1. Displaying conversation messages 
2. Processing user input
3. Providing utility controls (clear conversation, history, sharing)
4. Displaying bot status (generating/ready)
5. Managing web access settings

```mermaid
graph TD
    subgraph "ChatHub UI"
        Layout["Layout Component"]
        MultiBotPanel["MultiBotChatPanel"]
        SingleBotPanel["SingleBotChatPanel"]
        
        Layout --> MultiBotPanel
        Layout --> SingleBotPanel
    end
    
    subgraph "Conversation Panel"
        ConversationPanel["ConversationPanel Component"]
        Header["Header Section"]
        MessageList["ChatMessageList"]
        InputSection["Input Section"]
        
        ConversationPanel --> Header
        ConversationPanel --> MessageList
        ConversationPanel --> InputSection
        
        Header --> BotInfo["Bot Info (Avatar + Name)"]
        Header --> WebAccess["WebAccessCheckbox"]
        Header --> ActionButtons["Action Buttons (Share/Clear/History)"]
        
        InputSection --> ChatMessageInput["ChatMessageInput"]
        InputSection --> ActionButton["Action Button (Send/Stop)"]
    end
    
    MultiBotPanel --> ConversationPanel
    SingleBotPanel --> ConversationPanel
    
    ConversationPanel <--> ChatSystem["Chat System (useChat Hook)"]
```

Sources: [src/app/components/Chat/ConversationPanel.tsx:34-159](). [src/app/pages/SingleBotChatPanel.tsx:10-27](). [src/app/pages/MultiBotChatPanel.tsx:35-135]().

## Component Integration

The Conversation Panel serves as a bridge between the UI layer and the chat functionality. It is used in two main contexts:

1. **Single Bot Mode**: Used in the `SingleBotChatPanel` to provide a full-sized chat interface with one bot
2. **Multi-Bot Mode**: Used multiple times in the `MultiBotChatPanel` in compact mode to allow comparing responses from different bots

```mermaid
sequenceDiagram
    participant User
    participant ConversationPanel as "ConversationPanel"
    participant ChatSystem as "Chat System (useChat)"
    participant BotInstance as "Bot Instance"
    participant ExternalAPI as "External AI API"
    
    User->>ConversationPanel: Enter message
    ConversationPanel->>ChatSystem: Call onUserSendMessage(input)
    ChatSystem->>ChatSystem: Create message IDs
    ChatSystem->>BotInstance: sendMessage(prompt, image, signal)
    BotInstance->>ExternalAPI: API Request
    
    ExternalAPI-->>BotInstance: Stream response
    BotInstance-->>ChatSystem: Stream text chunks
    ChatSystem-->>ConversationPanel: Update message via state
    ConversationPanel-->>User: Display updated message
    
    User->>ConversationPanel: Click "Stop"
    ConversationPanel->>ChatSystem: Call stopGenerating()
    ChatSystem->>BotInstance: Abort request
```

Sources: [src/app/components/Chat/ConversationPanel.tsx:34-159](). [src/app/hooks/use-chat.ts:12-138]().

## Props and Configuration

The `ConversationPanel` component accepts the following props:

| Prop | Type | Description |
|------|------|-------------|
| `botId` | `BotId` | Identifier for the bot being used |
| `bot` | `BotInstance` | Bot instance that handles sending messages |
| `messages` | `ChatMessageModel[]` | Array of messages in the conversation |
| `onUserSendMessage` | `(input: string, image?: File) => void` | Callback when user sends a message |
| `resetConversation` | `() => void` | Function to clear the conversation |
| `generating` | `boolean` | Whether the bot is currently generating a response |
| `stopGenerating` | `() => void` | Function to stop response generation |
| `mode` | `'full' \| 'compact'` | Display mode (defaults to 'full') |
| `onSwitchBot` | `(botId: BotId) => void` | Optional callback for switching bots (compact mode) |

Sources: [src/app/components/Chat/ConversationPanel.tsx:22-32]().

## UI Structure

The Conversation Panel is organized into three main sections:

### 1. Header Section

Contains:
- Bot avatar and name
- Web access toggle checkbox
- Action buttons:
  - Share conversation
  - Clear conversation
  - View history

### 2. Message List Section

Displays the conversation history between the user and the bot. Messages are rendered using the `ChatMessageList` component which displays messages in chronological order with appropriate styling for user and bot messages.

### 3. Input Section

Contains:
- Chat message input field
- Action button (Send when idle, Stop when generating)
- Optional image upload capability (for bots that support it)

```mermaid
classDiagram
    class ConversationPanel {
        +botId: BotId
        +bot: BotInstance
        +messages: ChatMessageModel[]
        +onUserSendMessage(input, image)
        +resetConversation()
        +generating: boolean
        +stopGenerating()
        +mode: string
        +onSwitchBot(botId)
    }
    
    class ChatMessageList {
        +botId: BotId
        +messages: ChatMessageModel[]
        +className: string
    }
    
    class ChatMessageInput {
        +mode: string
        +disabled: boolean
        +placeholder: string
        +onSubmit(input, image)
        +autoFocus: boolean
        +supportImageInput: boolean
        +actionButton: ReactNode
    }
    
    class WebAccessCheckbox {
        +botId: BotId
    }
    
    class ChatbotName {
        +botId: BotId
        +name: string
        +fullName: string
        +onSwitchBot: function
    }
    
    ConversationPanel --> ChatMessageList: displays messages
    ConversationPanel --> ChatMessageInput: handles input
    ConversationPanel --> WebAccessCheckbox: toggles web access
    ConversationPanel --> ChatbotName: displays bot info
```

Sources: [src/app/components/Chat/ConversationPanel.tsx:84-157]().

## Mode Differences

The Conversation Panel supports two display modes:

### Full Mode

Used in the Single Bot Chat Panel:
- Larger size with more spacing
- Auto-focused input
- Always shows the Send button
- Includes image input support (for compatible bots)

### Compact Mode

Used in the Multi-Bot Chat Panel:
- Condensed layout with less spacing
- No auto-focus on input
- Shows bot name label above input
- Provides ability to switch bots via dropdown
- No image input support

Sources: [src/app/components/Chat/ConversationPanel.tsx:72-82](). [src/app/components/Chat/ConversationPanel.tsx:134-151]().

## Contextual Features

### ConversationContext

The component provides a React context (`ConversationContext`) that descendant components can access. This context provides:
- `reset`: Function to reset the conversation

This allows child components like error message displays to trigger conversation resets when needed.

### Dialogs

The Conversation Panel manages two modal dialogs:
1. **History Dialog**: Displays conversation history for the selected bot
2. **Share Dialog**: Provides options to share the current conversation

These dialogs are conditionally rendered based on user interaction with the header buttons.

Sources: [src/app/components/Chat/ConversationPanel.tsx:39-46](). [src/app/components/Chat/ConversationPanel.tsx:153-156]().

## Integration with Chat System

The Conversation Panel does not maintain conversation state itself. Instead, it receives state and callbacks from its parent components, which use the `useChat` hook:

1. In the **Single Bot Panel**, the hook is called directly with the bot ID
2. In the **Multi-Bot Panel**, multiple hook instances are created for each displayed bot

The `useChat` hook manages:
- Message state
- Message sending logic
- Response streaming
- Error handling
- Conversation reset functionality

This separation of concerns allows the Conversation Panel to focus on UI rendering while the chat logic is handled by the hook.

Sources: [src/app/hooks/use-chat.ts:12-138](). [src/app/pages/SingleBotChatPanel.tsx:10-27](). [src/app/pages/MultiBotChatPanel.tsx:35-135]().

## Event Tracking

The Conversation Panel includes analytics tracking for key user interactions:
- Opening history dialog
- Opening share dialog
- (Through parent components) Sending messages
- (Through parent components) Switching bots

This helps measure feature usage and inform future development priorities.

Sources: [src/app/components/Chat/ConversationPanel.tsx:61-69]().

## Accessibility and Usability

The component includes several usability features:
- Tooltips on all action buttons
- Visual feedback on hover (animation with `framer-motion`)
- Disabled state styling for controls that aren't currently available
- Automatic focus on input in full mode

Sources: [src/app/components/Chat/ConversationPanel.tsx:94-131]().

---

# Page: Chat Message Components

# Chat Message Components

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/app/components/Chat/ChatMessageCard.tsx](src/app/components/Chat/ChatMessageCard.tsx)
- [src/app/components/Chat/ChatMessageInput.tsx](src/app/components/Chat/ChatMessageInput.tsx)
- [src/app/components/Chat/ChatMessageList.tsx](src/app/components/Chat/ChatMessageList.tsx)

</details>



This page documents the components used for displaying and inputting chat messages in ChatHub. These components form the core interaction elements of the conversation interface. For information about the overall conversation panel structure, see [Conversation Panel](#3.2), and for information about prompt templates, see [Prompt Library](#3.4).

## Component Overview

The chat message components consist of three primary components that work together to create the chat experience:

1. **ChatMessageList** - Renders a scrollable list of messages
2. **ChatMessageCard** - Renders individual message bubbles with content
3. **ChatMessageInput** - Provides the interface for composing and sending messages

```mermaid
graph TD
    subgraph "Component Hierarchy"
        ConversationPanel["ConversationPanel"]
        ChatMessageList["ChatMessageList"]
        ChatMessageCard["ChatMessageCard"]
        ChatMessageInput["ChatMessageInput"]
        
        ConversationPanel --> ChatMessageList
        ConversationPanel --> ChatMessageInput
        ChatMessageList --> ChatMessageCard
    end
```

Sources: [src/app/components/Chat/ChatMessageList.tsx:1-27](), [src/app/components/Chat/ChatMessageCard.tsx:1-66](), [src/app/components/Chat/ChatMessageInput.tsx:1-220]()

## ChatMessageModel

The `ChatMessageModel` is the core data structure used to represent messages in the system.

```mermaid
classDiagram
    class "ChatMessageModel" {
        id: string
        author: "user" | other
        text?: string
        error?: Error
        image?: File
    }
```

Key properties:
- `id`: Unique identifier for the message
- `author`: Indicates whether the message is from the user or a bot
- `text`: The actual message content (optional - can be undefined during loading)
- `error`: Error information if the message failed (optional)
- `image`: Image file if the message contains an image (optional)

Sources: [src/app/components/Chat/ChatMessageCard.tsx:18-33]()

## ChatMessageList Component

The `ChatMessageList` component renders a scrollable list of chat messages.

```mermaid
graph TD
    subgraph "ChatMessageList"
        ScrollToBottom["ScrollToBottom"]
        MessageContainer["Message Container"]
        ChatMessageCards["ChatMessageCard instances"]
        
        ScrollToBottom --> MessageContainer
        MessageContainer --> ChatMessageCards
    end
```

Key features:
- Uses a `ScrollToBottom` component to keep the most recent messages visible
- Takes an array of `ChatMessageModel` objects as input
- Renders each message as a `ChatMessageCard` component
- Applies proper spacing between messages

Sources: [src/app/components/Chat/ChatMessageList.tsx:1-27]()

## ChatMessageCard Component

The `ChatMessageCard` component displays individual chat messages with appropriate styling and interactive elements.

```mermaid
graph TD
    subgraph "ChatMessageCard Structure"
        Card["ChatMessageCard"]
        MessageBubble["MessageBubble"]
        Content["Content Rendering"]
        CopyButton["Copy Button"]
        ErrorAction["ErrorAction"]
        
        Card --> MessageBubble
        Card --> CopyButton
        MessageBubble --> Content
        Card --> ErrorAction
        
        subgraph "Content Rendering Options"
            MarkdownText["Markdown"]
            ImageDisplay["Image Display"]
            LoadingIndicator["BeatLoader"]
            ErrorMessage["Error Message"]
        end
        
        Content --> MarkdownText
        Content --> ImageDisplay
        Content --> LoadingIndicator
        Content --> ErrorMessage
    end
```

Key features:
- Renders messages in different styles based on the `author` (user or bot)
- Displays message content as markdown when `text` is available
- Shows a loading animation when a message is pending (no text or error)
- Renders images when present
- Displays error messages with appropriate styling
- Provides a copy-to-clipboard function for message text
- Shows error actions for messages with errors

Sources: [src/app/components/Chat/ChatMessageCard.tsx:1-66]()

## ChatMessageInput Component

The `ChatMessageInput` component is responsible for capturing user input and sending it to the chat.

```mermaid
graph TD
    subgraph "ChatMessageInput"
        Form["Form Element"]
        PromptLibraryButton["Prompt Library Button"]
        ComboboxSystem["Prompt Combobox System"]
        ImageInputButton["Image Input Button"]
        TextInputComponent["TextInput Component"]
        ImagePreview["Image Preview"]
        SubmitButton["Submit Button"]
        
        Form --> PromptLibraryButton
        Form --> ComboboxSystem
        Form --> ImageInputButton
        Form --> TextInputComponent
        Form --> ImagePreview
        Form --> SubmitButton
    end
```

The component offers two modes:
- **Full mode**: Displays all controls including prompt library button and image input button
- **Compact mode**: Shows only the text input and submit button

Key features:
- Text input with support for multiline text (Shift+Enter for new lines)
- Integration with the prompt library system
- Auto-showing prompt combobox when user types "/"
- Image input support (both via button and paste)
- Image preview with file name and delete option
- Form submission handling

Sources: [src/app/components/Chat/ChatMessageInput.tsx:1-220]()

## Message Rendering Flow

The following diagram shows how messages flow through the rendering system:

```mermaid
sequenceDiagram
    participant CP as "ConversationPanel"
    participant ML as "ChatMessageList"
    participant MC as "ChatMessageCard"
    participant MB as "MessageBubble"
    participant MD as "Markdown"
    
    CP->>ML: Pass messages array
    ML->>ML: Iterate through messages
    loop For each message
        ML->>MC: Create ChatMessageCard
        MC->>MB: Render MessageBubble
        alt Has text
            MB->>MD: Render text with Markdown
        else Has image
            MB->>MB: Render image
        else Is loading
            MB->>MB: Show BeatLoader
        else Has error
            MB->>MB: Show error message
            MC->>MC: Show ErrorAction
        end
    end
```

Sources: [src/app/components/Chat/ChatMessageList.tsx:14-26](), [src/app/components/Chat/ChatMessageCard.tsx:40-62]()

## Input Handling Flow

The following diagram shows how user input is processed:

```mermaid
sequenceDiagram
    participant UI as "User"
    participant CMI as "ChatMessageInput"
    participant TI as "TextInput"
    participant PL as "PromptLibrary"
    participant CP as "ConversationPanel"
    
    UI->>CMI: Type text
    CMI->>TI: Update value state
    
    alt User types "/"
        CMI->>CMI: Open prompt combobox
        UI->>CMI: Select prompt
        CMI->>TI: Insert prompt text
    end
    
    alt User clicks prompt library button
        CMI->>PL: Open PromptLibraryDialog
        UI->>PL: Select prompt
        PL->>CMI: Insert prompt text at cursor
    end
    
    alt User adds image
        UI->>CMI: Click image button or paste image
        CMI->>CMI: Set image state
        CMI->>CMI: Show image preview
    end
    
    UI->>CMI: Submit form
    CMI->>CMI: Validate input
    CMI->>CP: Call onSubmit with text and image
    CMI->>CMI: Clear input and image
```

Sources: [src/app/components/Chat/ChatMessageInput.tsx:105-159]()

## Special Features

### 1. Copy to Clipboard

The `ChatMessageCard` component includes a copy-to-clipboard feature that appears when hovering over a message. This is implemented using the `react-copy-to-clipboard` library.

```
User hovers over message → Copy icon becomes visible → User clicks icon → 
Text is copied → Checkmark icon shows briefly → Returns to copy icon
```

Sources: [src/app/components/Chat/ChatMessageCard.tsx:25-38](), [src/app/components/Chat/ChatMessageCard.tsx:56-60]()

### 2. Prompt Selection System

The `ChatMessageInput` component features two methods for accessing prompts:

1. **Prompt Library Button**: Opens a dialog with the full prompt library
2. **Slash Command**: Typing "/" opens a floating combobox for quick prompt selection

This dual approach offers both comprehensive browsing and quick access options.

Sources: [src/app/components/Chat/ChatMessageInput.tsx:161-194]()

### 3. Image Support

The ChatMessageInput component optionally supports image input through:

1. **Image Button**: Opens a file selector dialog
2. **Paste Support**: Allows pasting images directly from clipboard

Once an image is selected, a preview with the filename appears above the text input.

Sources: [src/app/components/Chat/ChatMessageInput.tsx:139-159](), [src/app/components/Chat/ChatMessageInput.tsx:196-201]()

## Error Handling

When a message encounters an error, the `ChatMessageCard` component:

1. Displays the error message in red text inside the message bubble
2. Renders an `ErrorAction` component below the message bubble

The `ErrorAction` component provides contextual actions based on the error type, giving users options to resolve common issues like authentication problems.

Sources: [src/app/components/Chat/ChatMessageCard.tsx:52-54](), [src/app/components/Chat/ChatMessageCard.tsx:54]()

---

# Page: Prompt Library

# Prompt Library

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/app/components/Button.tsx](src/app/components/Button.tsx)
- [src/app/components/Chat/TextInput.tsx](src/app/components/Chat/TextInput.tsx)
- [src/app/components/Input.tsx](src/app/components/Input.tsx)
- [src/app/components/PromptLibrary/Library.tsx](src/app/components/PromptLibrary/Library.tsx)
- [src/app/components/Tabs.tsx](src/app/components/Tabs.tsx)
- [src/services/prompts.ts](src/services/prompts.ts)

</details>



## Purpose and Scope

The Prompt Library system in ChatHub is a feature that allows users to manage, store, and utilize reusable prompt templates when interacting with AI chat models. This documentation covers the implementation of the prompt library component, its integration with the chat interface, and the mechanisms for managing both user-created prompts and community-contributed prompts.

The Prompt Library serves as a productivity tool that enables users to quickly insert pre-defined prompts into their conversations with AI assistants, eliminating the need to retype commonly used instructions or queries.

Sources: [src/app/components/PromptLibrary/Library.tsx:199-241](), [src/services/prompts.ts:1-46]()

## Architecture Overview

The Prompt Library consists of two main parts: the user interface components and the data service layer. The UI components handle the presentation and interaction, while the service layer manages data persistence and retrieval from both local storage and remote API.

```mermaid
flowchart TD
    subgraph "UI Components"
        PromptLibrary["PromptLibrary Component"]
        Tabs["Tabs Component"]
        LocalPrompts["LocalPrompts Component"]
        CommunityPrompts["CommunityPrompts Component"]
        PromptItem["PromptItem Component"]
        PromptForm["PromptForm Component"]
    end

    subgraph "Service Layer"
        PromptService["Prompt Services"]
        LocalStorage["Browser.storage.local"]
        RemoteAPI["Community Prompts API"]
    end

    subgraph "Chat Interface"
        ChatInput["Chat Message Input"]
    end

    PromptLibrary --> Tabs
    Tabs --> LocalPrompts
    Tabs --> CommunityPrompts
    
    LocalPrompts --> PromptItem
    LocalPrompts --> PromptForm
    CommunityPrompts --> PromptItem
    
    LocalPrompts -- "loadLocalPrompts()" --> PromptService
    LocalPrompts -- "saveLocalPrompt()" --> PromptService
    LocalPrompts -- "removeLocalPrompt()" --> PromptService
    CommunityPrompts -- "loadRemotePrompts()" --> PromptService
    
    PromptService -- "get/set" --> LocalStorage
    PromptService -- "fetch" --> RemoteAPI
    
    PromptItem -- "insertPrompt()" --> ChatInput
```

Sources: [src/app/components/PromptLibrary/Library.tsx:13-239](), [src/services/prompts.ts:5-46]()

## Data Model

The Prompt Library uses a simple data model to represent prompt templates:

```mermaid
classDiagram
    class "Prompt" {
        id: string
        title: string
        prompt: string
    }
```

This model is used consistently across both local and community prompts, with the `id` field serving as a unique identifier, the `title` field providing a descriptive name, and the `prompt` field containing the actual template text.

Sources: [src/services/prompts.ts:5-9]()

## User Interface Components

The Prompt Library UI is built using a component hierarchy that provides a tabbed interface for managing prompts:

### PromptLibrary Component

The main component that serves as the entry point for the Prompt Library feature. It renders a tabbed interface with two tabs:
- "Your Prompts": Displays user-created prompts
- "Community Prompts": Displays community-contributed prompts

```mermaid
flowchart TD
    PromptLibrary["PromptLibrary"] --> Tabs["Tabs Component"]
    Tabs --> LocalTab["Your Prompts Tab"]
    Tabs --> CommunityTab["Community Prompts Tab"]
    
    LocalTab --> LocalPrompts["LocalPrompts Component"]
    CommunityTab --> CommunityPrompts["CommunityPrompts Component"]
    
    LocalPrompts --> PromptItems1["PromptItem Components"]
    LocalPrompts --> PromptForm["PromptForm Component"]
    CommunityPrompts --> PromptItems2["PromptItem Components"]
```

Sources: [src/app/components/PromptLibrary/Library.tsx:199-241](), [src/app/components/Tabs.tsx:1-38]()

### LocalPrompts Component

This component is responsible for displaying and managing user-created prompts. It provides functionality for:
- Viewing existing prompts
- Creating new prompts
- Editing existing prompts
- Deleting prompts
- Using prompts in the chat interface

The component uses the SWR library for data fetching and caching, which helps manage the prompt data lifecycle and UI state.

Sources: [src/app/components/PromptLibrary/Library.tsx:101-158]()

### CommunityPrompts Component

This component displays prompts contributed by the community. Users can:
- View community prompts
- Use prompts directly in the chat interface
- Save community prompts to their local collection

Community prompts are fetched from a remote API and provide a way for users to discover useful prompt templates created by others.

Sources: [src/app/components/PromptLibrary/Library.tsx:160-197]()

### Supporting Components

#### PromptItem

Displays an individual prompt with actions such as:
- View prompt title
- Use the prompt in chat
- Edit the prompt (for local prompts only)
- Remove the prompt (for local prompts only)
- Save to local collection (for community prompts only)

Sources: [src/app/components/PromptLibrary/Library.tsx:24-61]()

#### PromptForm

Provides a form interface for creating and editing prompts, with fields for:
- Prompt title
- Prompt content
- Save and Cancel buttons

Sources: [src/app/components/PromptLibrary/Library.tsx:63-99]()

## Data Management

The Prompt Library uses browser storage for local prompts and a remote API for community prompts:

### Local Prompt Storage

Local prompts are stored in the browser's local storage using the Chrome Extension Storage API. The data is persisted as an array of Prompt objects.

```mermaid
sequenceDiagram
    participant UI as "UI Components"
    participant Service as "Prompt Services"
    participant Storage as "Browser.storage.local"
    
    UI->>Service: loadLocalPrompts()
    Service->>Storage: Browser.storage.local.get('prompts')
    Storage-->>Service: {prompts: Prompt[]}
    Service-->>UI: Prompt[]
    
    UI->>Service: saveLocalPrompt(prompt)
    Service->>Storage: Browser.storage.local.get('prompts')
    Storage-->>Service: {prompts: Prompt[]}
    Service->>Service: Update or add prompt
    Service->>Storage: Browser.storage.local.set({prompts})
    Service-->>UI: boolean (existed)
    
    UI->>Service: removeLocalPrompt(id)
    Service->>Storage: Browser.storage.local.get('prompts')
    Storage-->>Service: {prompts: Prompt[]}
    Service->>Service: Filter out prompt with matching id
    Service->>Storage: Browser.storage.local.set({prompts})
```

Sources: [src/services/prompts.ts:11-37]()

### Community Prompt Retrieval

Community prompts are fetched from a remote API endpoint. The service supports localization by sending the current language information in the request.

```mermaid
sequenceDiagram
    participant UI as "UI Components"
    participant Service as "Prompt Services"
    participant API as "https://chathub.gg/api/community-prompts"
    
    UI->>Service: loadRemotePrompts()
    Service->>API: fetch(URL, {params: {language, languages}})
    API-->>Service: Prompt[]
    Service-->>UI: Prompt[]
```

Sources: [src/services/prompts.ts:39-46]()

## Integration with Chat Interface

The Prompt Library integrates with the chat interface through the `insertPrompt` function, which is passed to the PromptLibrary component from its parent. When a user selects a prompt from either the local or community collection, the `insertPrompt` function is called with the prompt text, which then inserts this text into the chat input field.

```mermaid
sequenceDiagram
    participant User
    participant PromptItem as "PromptItem Component"
    participant PromptLibrary as "PromptLibrary Component"
    participant ChatInput as "Chat Message Input"
    
    User->>PromptItem: Click "Use" button
    PromptItem->>PromptLibrary: insertPrompt(promptText)
    PromptLibrary->>PromptLibrary: trackEvent('use_prompt')
    PromptLibrary->>ChatInput: insertPrompt(promptText)
    ChatInput->>ChatInput: Update input value
```

Additionally, usage analytics are tracked when a user uses a prompt, edits a local prompt, adds a new local prompt, or removes a local prompt.

Sources: [src/app/components/PromptLibrary/Library.tsx:199-208](), [src/app/components/PromptLibrary/Library.tsx:48-50]()

## User Workflow

Here's a typical workflow for using the Prompt Library:

```mermaid
flowchart TD
    A["User Opens Chat Interface"] --> B["User Accesses Prompt Library"]
    B --> C{"Choose Prompt Source"}
    C --> D["Browse Local Prompts"]
    C --> E["Browse Community Prompts"]
    
    D --> F["Select Existing Prompt"]
    D --> G["Create New Prompt"]
    E --> H["Select Community Prompt"]
    
    F --> I["Use Prompt in Chat"]
    F --> J["Edit Prompt"]
    F --> K["Delete Prompt"]
    G --> L["Fill Form with Title & Content"]
    L --> M["Save New Prompt"]
    H --> I
    H --> N["Save to Local Prompts"]
    
    J --> O["Update Form with Changes"]
    O --> P["Save Updated Prompt"]
    
    I --> Q["Prompt Text Inserted in Chat Input"]
    M --> D
    N --> D
    P --> D
    K --> D
    
    Q --> R["User Continues Conversation"]
```

Sources: [src/app/components/PromptLibrary/Library.tsx:13-241]()

## Implementation Details

### Local Prompts Management

Local prompts are managed using a combination of React state for UI interactions and browser storage for persistence. Key aspects include:

1. **State Management**: The component uses the `useState` hook to manage form state for creating/editing prompts and `useSWR` for data fetching and caching.

2. **CRUD Operations**:
   - **Create**: New prompts are created with a unique ID using the `uuid` function.
   - **Read**: Prompts are loaded from browser storage using the `loadLocalPrompts` function.
   - **Update**: Existing prompts are updated by finding them by ID and modifying their title and prompt content.
   - **Delete**: Prompts are removed from storage using their ID.

3. **Optimistic UI Updates**: The SWR `mutate` function is used to update the UI immediately after storage operations.

Sources: [src/app/components/PromptLibrary/Library.tsx:101-158](), [src/services/prompts.ts:11-37]()

### Community Prompts Integration

Community prompts are fetched from a remote API and displayed to users. Users can:

1. View community prompt titles and content
2. Use community prompts directly in the chat
3. Save community prompts to their local collection

The component provides links to GitHub and OpenPrompt for users who want to contribute to the community prompts collection.

Sources: [src/app/components/PromptLibrary/Library.tsx:160-197](), [src/services/prompts.ts:39-46]()

## Conclusion

The Prompt Library provides a flexible and user-friendly way to manage and use prompt templates in ChatHub. It enhances user productivity by allowing quick access to frequently used prompts and facilitates knowledge sharing through community contributions. The system's modular architecture makes it easy to extend and maintain.

---

# Page: Chat History

# Chat History

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/app/components/History/ChatMessage.tsx](src/app/components/History/ChatMessage.tsx)
- [src/app/components/History/Dialog.tsx](src/app/components/History/Dialog.tsx)
- [src/app/components/Settings/EnabledBotsSettings.tsx](src/app/components/Settings/EnabledBotsSettings.tsx)
- [src/app/hooks/use-enabled-bots.ts](src/app/hooks/use-enabled-bots.ts)
- [src/app/pages/SidePanelPage.tsx](src/app/pages/SidePanelPage.tsx)

</details>



This document details the Chat History system in ChatHub, which allows users to view, search, and manage their past conversations with various AI chat models. The system provides a dialog interface for browsing conversation history, searching through past messages (premium feature), and deleting individual messages or clearing entire conversation histories.

## System Overview

The Chat History system enables users to access their past conversations with different AI chat models. It consists of a dialog interface that displays conversations organized by date, with search functionality for premium users and options to delete individual messages or clear the entire history for a specific bot.

```mermaid
graph TD
    subgraph "User Interface"
        HistoryDialog["HistoryDialog Component"]
        HistoryContent["HistoryContent Component"]
        ChatMessage["ChatMessage Component"]
        SearchInput["SearchInput Component"]
    end

    subgraph "Services"
        ChatHistoryService["Chat History Service"]
    end

    subgraph "Storage"
        BrowserStorage["Browser Storage"]
    end

    User(["User"]) --> |"Opens history"| HistoryDialog
    HistoryDialog --> |"Displays"| HistoryContent
    HistoryContent --> |"Renders"| ChatMessage
    HistoryDialog --> |"Contains"| SearchInput
    
    HistoryDialog --> |"clearHistoryMessages()"| ChatHistoryService
    ChatMessage --> |"deleteHistoryMessage()"| ChatHistoryService
    HistoryContent --> |"Fetches data"| ChatHistoryService
    ChatHistoryService <--> |"Persists/Retrieves"| BrowserStorage
```

Sources: [src/app/components/History/Dialog.tsx:1-69](), [src/app/components/History/ChatMessage.tsx:1-49]()

## User Interface Components

The Chat History UI is composed of several key components that work together to provide a comprehensive history management experience.

### History Dialog

The main component that serves as the container for the history interface. It includes:

- A title showing which bot's history is being viewed
- A search input (premium feature)
- A clear all button to remove all history for the current bot
- The main content area displaying conversations

```mermaid
classDiagram
    class HistoryDialog {
        botId: BotId
        open: boolean
        onClose: function
        clearAll(): function
    }
    
    class SearchInput {
        disabled: boolean
        value: string
        onChange: function
    }
    
    class HistoryContent {
        botId: BotId
        keyword: string
    }
    
    HistoryDialog --> SearchInput: contains
    HistoryDialog --> HistoryContent: contains
```

Sources: [src/app/components/History/Dialog.tsx:30-69]()

### Chat Message Display

Individual messages in the history view are rendered with:
- Visual distinction between user and bot messages
- Author attribution (You vs Bot name)
- Message content with Markdown support
- Delete functionality for individual messages

```mermaid
classDiagram
    class ChatMessage {
        botId: BotId
        message: ChatMessageModel
        conversationId: string
        deleteMessage(): function
    }
    
    class Markdown {
        children: string
    }
    
    ChatMessage --> Markdown: renders content using
```

Sources: [src/app/components/History/ChatMessage.tsx:11-49]()

## Data Operations

The Chat History system provides several operations to manage conversation history:

### Viewing History

When a user opens the history dialog, conversations are fetched and displayed grouped by date, with the most recent conversations at the top.

### Searching History (Premium Feature)

Premium users can search through their message history using the search input. The search functionality is disabled for non-premium users, with a tooltip indicating it's a premium feature.

```mermaid
sequenceDiagram
    participant User
    participant HistoryDialog
    participant SearchInput
    participant HistoryContent
    participant ChatHistoryService
    
    User->>HistoryDialog: Opens history dialog
    HistoryDialog->>SearchInput: Renders with premium check
    User->>SearchInput: Enters search keyword
    SearchInput->>HistoryDialog: Updates keyword state
    HistoryDialog->>HistoryContent: Passes keyword
    HistoryContent->>ChatHistoryService: Fetches filtered history
    ChatHistoryService->>HistoryContent: Returns matching messages
    HistoryContent->>HistoryDialog: Displays filtered results
```

Sources: [src/app/components/History/Dialog.tsx:14-28](), [src/app/components/History/Dialog.tsx:62]()

### Deleting Individual Messages

Users can delete specific messages from their history:

1. Hovering over a message reveals a delete icon
2. Clicking the icon removes that specific message
3. The history view is automatically updated via SWR's mutate function

```javascript
const deleteMessage = useCallback(async () => {
  await deleteHistoryMessage(botId, conversationId, message.id)
  mutate(`history:${botId}`)
}, [botId, conversationId, message.id, mutate])
```

Sources: [src/app/components/History/ChatMessage.tsx:20-23]()

### Clearing All History

Users can clear their entire history for a specific bot:

1. Clicking the clear button shows a confirmation dialog
2. Upon confirmation, all history messages for that bot are cleared

```javascript
const clearAll = useCallback(async () => {
  if (confirm(t('Are you sure you want to clear history messages?')!)) {
    await clearHistoryMessages(props.botId)
  }
}, [props.botId, t])
```

Sources: [src/app/components/History/Dialog.tsx:42-46]()

## Integration with Bot System

The Chat History system is integrated with the Bot system to properly associate conversations with specific bots.

### Bot-Specific History

Each bot (ChatGPT, Bing, Claude, etc.) has its own separate history, which is accessed by passing the `botId` to the History Dialog:

```mermaid
graph TD
    subgraph "Bot System"
        BotFactory["Bot Factory"]
        ChatGPTBot["ChatGPT Bot"]
        BingBot["Bing Bot"]
        ClaudeBot["Claude Bot"]
        OtherBots["Other Bots"]
    end
    
    subgraph "History System"
        HistoryDialog["HistoryDialog"]
        HistoryStore["History Storage"]
    end
    
    BotFactory --> ChatGPTBot
    BotFactory --> BingBot
    BotFactory --> ClaudeBot
    BotFactory --> OtherBots
    
    ChatGPTBot --> |"generates messages for"| HistoryStore
    BingBot --> |"generates messages for"| HistoryStore
    ClaudeBot --> |"generates messages for"| HistoryStore
    OtherBots --> |"generates messages for"| HistoryStore
    
    HistoryDialog --> |"retrieves by botId"| HistoryStore
```

Sources: [src/app/components/History/Dialog.tsx:30-37](), [src/app/components/History/ChatMessage.tsx:11-13]()

### Enabled Bots Consideration

The system respects the user's enabled bots configuration. Only conversations with enabled bots are accessible through the history interface.

```javascript
// Gets enabled bots for the user
export function useEnabledBots() {
  const query = useSWR('enabled-bots', async () => {
    const { enabledBots } = await getUserConfig()
    return Object.keys(CHATBOTS)
      .filter((botId) => enabledBots.includes(botId as BotId))
      .map((botId) => {
        const bid = botId as BotId
        return { botId: bid, bot: CHATBOTS[bid] }
      })
  })
  return query.data || []
}
```

Sources: [src/app/hooks/use-enabled-bots.ts:6-17]()

## Implementation Details

### Dialog Structure

The History Dialog is implemented as a modal dialog with a search bar, clear button, and content area:

```typescript
return (
  <Dialog
    title={`History conversations with ${botName}`}
    open={props.open}
    onClose={props.onClose}
    className="rounded-2xl w-[1000px] min-h-[400px]"
    borderless={true}
  >
    <div className="border-b border-solid border-primary-border pb-[10px] mx-5 flex flex-row items-center gap-4">
      <Tooltip content={t('Clear history messages')}>
        <div className="bg-secondary p-2 rounded-xl cursor-pointer" onClick={clearAll}>
          <VscClearAll size={18} className="opacity-80" />
        </div>
      </Tooltip>
      <SearchInput disabled={!premiumState.activated} value={keyword} onChange={setKeyword} />
    </div>
    <HistoryContent botId={props.botId} keyword={keyword} />
  </Dialog>
)
```

Sources: [src/app/components/History/Dialog.tsx:48-66]()

### Message Rendering

Chat messages in the history view are rendered differently depending on whether they're from the user or a bot:

```typescript
return (
  <div
    className={cx(
      'group relative py-5 flex flex-col gap-1 px-5 text-primary-text',
      message.author === 'user' ? 'bg-secondary' : 'bg-primary-background',
    )}
  >
    <div className="flex flex-row justify-between">
      <span className="text-xs text-secondary-tex">
        {message.author === 'user' ? 'You' : CHATBOTS[message.author].name}
      </span>
      {!!conversationId && (
        <FiTrash2 className="invisible group-hover:visible cursor-pointer" onClick={deleteMessage} />
      )}
    </div>
    <Markdown>{message.text}</Markdown>
  </div>
)
```

Sources: [src/app/components/History/ChatMessage.tsx:29-46]()

## Related Components

The Chat History system is related to other UI components in the application, particularly those in the Conversation Panel described in [Conversation Panel](#3.2) and [Chat Message Components](#3.3). While those components handle active conversations, the History system focuses on viewing and managing past conversations.

---

# Page: Settings and Configuration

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

# Page: User Configuration System

# User Configuration System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/app/pages/SettingPage.tsx](src/app/pages/SettingPage.tsx)
- [src/services/user-config.ts](src/services/user-config.ts)

</details>



The User Configuration System in ChatHub manages and persists user preferences, including API keys, model selections, bot-specific settings, and UI preferences. This system ensures that user settings are saved across browser sessions and provides a structured approach to configuring the different AI chat services integrated within ChatHub.

For information about bot-specific settings details, see [Bot-Specific Settings](#4.2). For web access configuration, see [Web Access Configuration](#4.3).

## Configuration Structure

The User Configuration System is built around the `UserConfig` type, which defines all available configuration options. This type is implemented in the user-config.ts file, which also provides default values and utility functions for managing configuration data.

```mermaid
graph TD
    subgraph "UserConfig"
        UserConfig["UserConfig Type"]
        
        BotSettings["Bot-Specific Settings"]
        ApiKeys["API Keys"]
        UIPrefs["UI Preferences"]
        
        UserConfig --> BotSettings
        UserConfig --> ApiKeys
        UserConfig --> UIPrefs
        
        BotSettings --> ChatGPT["ChatGPT Settings"]
        BotSettings --> Claude["Claude Settings"]
        BotSettings --> Bing["Bing Settings"]
        BotSettings --> Perplexity["Perplexity Settings"]
        BotSettings --> Gemini["Gemini Settings"]
        
        ChatGPT --> ChatGPTMode["chatgptMode: enum"]
        ChatGPT --> ChatGPTModels["chatgptApiModel: string"]
        ChatGPT --> ChatGPTSystem["chatgptApiSystemMessage: string"]
        
        Claude --> ClaudeMode["claudeMode: enum"]
        Claude --> ClaudeModels["claudeApiModel: enum"]
        
        Bing --> BingStyle["bingConversationStyle: enum"]
        
        ApiKeys --> OpenAIKey["openaiApiKey: string"]
        ApiKeys --> ClaudeKey["claudeApiKey: string"]
        ApiKeys --> AzureKey["azureOpenAIApiKey: string"]
        ApiKeys --> PerplexityKey["perplexityApiKey: string"]
        ApiKeys --> GeminiKey["geminiApiKey: string"]
        
        UIPrefs --> StartupPage["startupPage: string"]
        UIPrefs --> EnabledBots["enabledBots: BotId[]"]
    end
```

**Configuration Type Definition**

The `UserConfig` type is defined based on a default configuration object that establishes baseline values for all settings. The system includes several enums that define the possible values for various configuration options:

- `ChatGPTMode`: Defines the different modes for ChatGPT (Webapp, API, Azure, Poe, OpenRouter)
- `ClaudeMode`: Defines the different modes for Claude (Webapp, API, Poe, OpenRouter)
- `BingConversationStyle`: Defines the conversation styles for Bing (Creative, Balanced, Precise)
- `PerplexityMode`: Defines the modes for Perplexity (Webapp, API)

Sources: [src/services/user-config.ts:6-87]()

## Storage Mechanism

The User Configuration System uses the browser's sync storage API to persist configuration data across sessions and devices.

```mermaid
sequenceDiagram
    participant "User" as User
    participant "SettingPage" as UI
    participant "user-config.ts" as ConfigService
    participant "Browser.storage.sync" as BrowserStorage
    
    User->>UI: Open settings page
    UI->>ConfigService: Call getUserConfig()
    ConfigService->>BrowserStorage: Get stored config
    BrowserStorage-->>ConfigService: Return stored values
    ConfigService->>ConfigService: Merge with defaults
    Note right of ConfigService: If values are missing,<br/>defaults are applied
    ConfigService-->>UI: Return complete config
    UI->>User: Display current settings
    
    User->>UI: Modify settings
    UI->>UI: Update local state
    UI->>UI: Mark as "dirty"
    User->>UI: Click "Save changes"
    UI->>ConfigService: Call updateUserConfig(updates)
    ConfigService->>BrowserStorage: Store updates
    Note right of ConfigService: Only changed values<br/>are updated
    BrowserStorage-->>ConfigService: Confirm storage
    ConfigService-->>UI: Confirm update
    UI->>User: Show success toast
    UI->>UI: Reload page to apply changes
```

The system provides two main functions for interacting with the stored configuration:

1. `getUserConfig()`: Retrieves the current configuration from browser storage and merges it with default values to ensure all properties are defined
2. `updateUserConfig()`: Updates specific properties in the stored configuration

Sources: [src/services/user-config.ts:89-125]()

## Configuration UI

The Settings Page component provides a user interface for viewing and modifying configuration options. It uses a combination of form elements like selects, inputs, and radio groups to present different configuration options based on the current settings.

```mermaid
flowchart TD
    subgraph "Setting Page Component Flow"
        Start["User opens Settings Page"]
        LoadConfig["Load user configuration<br/>(getUserConfig)"]
        RenderUI["Render UI with current config"]
        
        Start --> LoadConfig
        LoadConfig --> RenderUI
        
        RenderUI --> InteractionPoint{{"User interaction"}}
        
        InteractionPoint -->|"Change setting"| UpdateState["Update local state<br/>(setUserConfig)"]
        UpdateState --> MarkDirty["Mark as dirty<br/>(setDirty(true))"]
        MarkDirty --> InteractionPoint
        
        InteractionPoint -->|"Click Save"| SaveChanges["Save changes<br/>(updateUserConfig)"]
        SaveChanges --> ShowToast["Show success toast"]
        ShowToast --> ReloadPage["Reload page to<br/>apply changes"]
        ReloadPage --> End["End"]
    end
```

The Settings Page component:
1. Loads the current configuration when mounted
2. Maintains a local state of the configuration
3. Tracks whether changes have been made with a "dirty" flag
4. Shows a save button when changes are detected
5. Persists changes when the save button is clicked
6. Reloads the page to apply the new configuration

Sources: [src/app/pages/SettingPage.tsx:52-214]()

## Bot-Specific Configuration Panels

The Settings Page includes dedicated panels for each supported chatbot, with configuration options specific to each bot's capabilities. These panels dynamically show different options based on the currently selected mode.

```mermaid
graph TD
    subgraph "SettingPage"
        SettingPage["Setting Page Component"]
        EnabledBots["Enabled Bots Settings"]
        ChatBotPanels["Chat Bot Setting Panels"]
        SaveButton["Save Button (when dirty)"]
        
        SettingPage --> EnabledBots
        SettingPage --> ChatBotPanels
        SettingPage --> SaveButton
        
        ChatBotPanels --> ChatGPTPanel["ChatGPT Panel"]
        ChatBotPanels --> ClaudePanel["Claude Panel"]
        ChatBotPanels --> BingPanel["Bing Panel"]
        ChatBotPanels --> GeminiPanel["Gemini Panel"]
        ChatBotPanels --> PerplexityPanel["Perplexity Panel"]
        
        ChatGPTPanel --> ChatGPTMode["Mode Selection<br/>(RadioGroup)"]
        ChatGPTMode -->|"API selected"| ChatGPTAPISettings["ChatGPT API Settings"]
        ChatGPTMode -->|"Azure selected"| ChatGPTAzureSettings["ChatGPT Azure Settings"]
        ChatGPTMode -->|"Webapp selected"| ChatGPTWebSettings["ChatGPT Web Settings"]
        ChatGPTMode -->|"Poe selected"| ChatGPTPoeSettings["ChatGPT Poe Settings"]
        
        ClaudePanel --> ClaudeMode["Mode Selection<br/>(RadioGroup)"]
        ClaudeMode -->|"API selected"| ClaudeAPISettings["Claude API Settings"]
        ClaudeMode -->|"Webapp selected"| ClaudeWebSettings["Claude Web Settings"]
        ClaudeMode -->|"Poe selected"| ClaudePoeSettings["Claude Poe Settings"]
    end
```

Each bot panel includes:
1. Mode selection (API, Web, etc.)
2. Mode-specific settings components
3. API key inputs (for API modes)
4. Model selection options

Sources: [src/app/pages/SettingPage.tsx:96-196]()

## Integration with Bot System

The User Configuration System integrates closely with the Bot System (see [Bot System](#2)) by providing the necessary configuration data for creating and configuring bot instances.

```mermaid
graph TD
    subgraph "Configuration and Bot Integration"
        UserConfig["UserConfig Object"]
        BotSystem["Bot System"]
        BotFactory["Bot Factory"]
        
        UserConfig -->|"Provides enabled bots"| BotSystem
        UserConfig -->|"Provides mode settings"| BotFactory
        UserConfig -->|"Provides API keys"| BotFactory
        UserConfig -->|"Provides model preferences"| BotFactory
        
        BotSystem -->|"Uses"| BotFactory
        BotFactory -->|"Creates"| BotInstances["Bot Instances"]
        
        BotInstances --> ChatGPTBot["ChatGPT Bot"]
        BotInstances --> ClaudeBot["Claude Bot"]
        BotInstances --> BingBot["Bing Bot"]
        BotInstances --> OtherBots["Other Bots"]
    end
```

Key integration points:
1. The `enabledBots` configuration determines which bots are available in the UI
2. Mode selections determine which implementation of each bot is used
3. API keys and other credentials are passed to the appropriate bot implementations
4. Model preferences configure the specific capabilities of each bot

Sources: [src/services/user-config.ts:58-85](), [src/app/pages/SettingPage.tsx:110-114]()

## Configuration Update Flow

When a user changes settings and clicks "Save", the following process occurs:

```mermaid
sequenceDiagram
    participant User
    participant SettingPage
    participant updateUserConfig
    participant Browser.storage.sync
    
    User->>SettingPage: Change setting values
    SettingPage->>SettingPage: Update local state
    SettingPage->>SettingPage: Mark as dirty
    User->>SettingPage: Click "Save changes"
    
    SettingPage->>updateUserConfig: Call with updated values
    updateUserConfig->>Browser.storage.sync: Store updates
    
    alt API Host Changed
        SettingPage->>Browser.permissions: Request host permission
        Browser.permissions-->>SettingPage: Permission granted
    end
    
    Browser.storage.sync-->>updateUserConfig: Confirm storage
    updateUserConfig-->>SettingPage: Confirm update
    SettingPage->>User: Show success toast
    SettingPage->>SettingPage: Reload page to apply changes
```

Special handling is implemented for the OpenAI API host to ensure proper permissions:
1. The host URL is sanitized (removing trailing slashes, adding https:// if needed)
2. Browser permissions are requested for the host to prevent CORS issues
3. The sanitized value is stored in the configuration

Sources: [src/app/pages/SettingPage.tsx:69-89]()

## Default Configuration

The User Configuration System provides default values for all settings to ensure the application works correctly even for new users. These defaults are defined in the `userConfigWithDefaultValue` object and include:

- Default-enabled bots (first 8 bots in the CHATBOTS object)
- Default ChatGPT mode (Webapp)
- Default Bing conversation style (Balanced)
- Default startup page (All-In-One)
- Empty API keys
- Default model selections

Sources: [src/services/user-config.ts:58-85]()

## Backwards Compatibility

The system includes special handling for backward compatibility with older configuration values:

1. Migrating from settings before modes existed
2. Handling deprecated model names
3. Converting between different naming conventions for the same models

This ensures that users don't lose their settings when the application is updated.

Sources: [src/services/user-config.ts:91-114]()

---

# Page: Bot-Specific Settings

# Bot-Specific Settings

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/app/components/Settings/Blockquote.tsx](src/app/components/Settings/Blockquote.tsx)
- [src/app/components/Settings/ChatGPTAPISettings.tsx](src/app/components/Settings/ChatGPTAPISettings.tsx)
- [src/app/components/Settings/ChatGPTWebSettings.tsx](src/app/components/Settings/ChatGPTWebSettings.tsx)
- [src/app/components/Settings/ClaudeAPISettings.tsx](src/app/components/Settings/ClaudeAPISettings.tsx)
- [src/app/components/Settings/ClaudeWebappSettings.tsx](src/app/components/Settings/ClaudeWebappSettings.tsx)
- [src/app/components/Settings/PerplexityAPISettings.tsx](src/app/components/Settings/PerplexityAPISettings.tsx)

</details>



This document outlines the configuration system for individual AI bot integrations within ChatHub. It covers the settings UI components and configuration options for each supported bot type and their respective modes (API, Web, Azure). For general information about the overall configuration system, see [User Configuration System](#4.1).

## Overview

ChatHub supports multiple AI assistant platforms, each with unique capabilities and configuration requirements. The bot-specific settings provide dedicated configuration interfaces for:

- ChatGPT (Web, API, and Azure modes)
- Claude (Web and API modes)
- Perplexity API
- Other integrated bots

Each bot type has dedicated settings components that expose configuration options relevant to that particular service.

```mermaid
graph TD
    subgraph "Bot-Specific Settings System"
        UserConfig["UserConfig Object"]
        SettingsComponents["Settings Components"]
        UserConfig <--> SettingsComponents
        
        subgraph "Settings Components"
            ChatGPTSettings["ChatGPT Settings"]
            ClaudeSettings["Claude Settings"]
            PerplexitySettings["Perplexity Settings"]
            OtherBotSettings["Other Bot Settings"]
        end
        
        ChatGPTSettings --> ChatGPTModes{{"Mode Selection"}}
        ChatGPTModes -->|"Web"| ChatGPTWebSettings["ChatGPTWebSettings"]
        ChatGPTModes -->|"API"| ChatGPTAPISettings["ChatGPTAPISettings"]
        ChatGPTModes -->|"Azure"| ChatGPTAzureSettings["ChatGPTAzureSettings"]
        
        ClaudeSettings --> ClaudeModes{{"Mode Selection"}}
        ClaudeModes -->|"Web"| ClaudeWebSettings["ClaudeWebappSettings"]
        ClaudeModes -->|"API"| ClaudeAPISettings["ClaudeAPISettings"]
        
        PerplexitySettings --> PerplexityAPISettings["PerplexityAPISettings"]
    end
    
    UserConfig <--> BrowserStorage["Browser Storage"]
```

Sources: 
- [src/app/components/Settings/ChatGPTWebSettings.tsx](src/app/components/Settings/ChatGPTWebSettings.tsx)
- [src/app/components/Settings/ChatGPTAPISettings.tsx](src/app/components/Settings/ChatGPTAPISettings.tsx)
- [src/app/components/Settings/ClaudeWebappSettings.tsx](src/app/components/Settings/ClaudeWebappSettings.tsx)
- [src/app/components/Settings/ClaudeAPISettings.tsx](src/app/components/Settings/ClaudeAPISettings.tsx)
- [src/app/components/Settings/PerplexityAPISettings.tsx](src/app/components/Settings/PerplexityAPISettings.tsx)

## Common Settings Structure

All bot-specific settings components follow a common pattern:

```mermaid
classDiagram
    class BotSettingsComponent {
        +UserConfig userConfig
        +Function updateConfigValue
        +render()
    }
    
    class ChatGPTWebSettings {
        +render()
    }
    
    class ChatGPTAPISettings {
        +render()
    }
    
    class ClaudeWebappSettings {
        +render()
    }
    
    class ClaudeAPISettings {
        +render()
    }
    
    class PerplexityAPISettings {
        +render()
    }
    
    BotSettingsComponent <|-- ChatGPTWebSettings
    BotSettingsComponent <|-- ChatGPTAPISettings
    BotSettingsComponent <|-- ClaudeWebappSettings
    BotSettingsComponent <|-- ClaudeAPISettings
    BotSettingsComponent <|-- PerplexityAPISettings
```

Each settings component:
1. Receives the current `userConfig` object containing all user settings
2. Receives an `updateConfigValue` function to modify the config
3. Renders appropriate UI controls for the specific bot configuration
4. Updates the configuration when users interact with controls

Sources:
- [src/app/components/Settings/ChatGPTWebSettings.tsx:7-12](src/app/components/Settings/ChatGPTWebSettings.tsx)
- [src/app/components/Settings/ChatGPTAPISettings.tsx:9-12](src/app/components/Settings/ChatGPTAPISettings.tsx)
- [src/app/components/Settings/ClaudeAPISettings.tsx:8-11](src/app/components/Settings/ClaudeAPISettings.tsx)
- [src/app/components/Settings/PerplexityAPISettings.tsx:7-10](src/app/components/Settings/PerplexityAPISettings.tsx)

## ChatGPT Settings

ChatHub supports three different modes for ChatGPT integration, each with its own settings:

### ChatGPT Web Mode

The Web mode uses the user's existing login session in the current browser to interact with the ChatGPT web interface.

Key settings:
- Model selection (including GPT-4 models for ChatGPT Plus users)

```typescript
// Configuration options
chatgptWebappModelName: string  // The selected model for web mode
```

Sources:
- [src/app/components/Settings/ChatGPTWebSettings.tsx:12-32](src/app/components/Settings/ChatGPTWebSettings.tsx)

### ChatGPT API Mode

The API mode uses the OpenAI API to interact with ChatGPT models.

Key settings:
- API Key (stored locally)
- API Host (allows for custom endpoints)
- API Model selection
- System Message customization

```typescript
// Configuration options
openaiApiKey: string        // OpenAI API key
openaiApiHost: string       // API host URL (default: https://api.openai.com)
chatgptApiModel: string     // Selected API model
chatgptApiSystemMessage: string  // Custom system message
```

Sources:
- [src/app/components/Settings/ChatGPTAPISettings.tsx:14-56](src/app/components/Settings/ChatGPTAPISettings.tsx)

## Claude Settings

ChatHub supports two modes for Claude integration:

### Claude Web Mode

The Web mode uses the user's existing Claude login session in the current browser.

Key settings:
- Model selection (currently limited to Claude 2)

Sources:
- [src/app/components/Settings/ClaudeWebappSettings.tsx:12-25](src/app/components/Settings/ClaudeWebappSettings.tsx)

### Claude API Mode

The API mode uses the Anthropic API to interact with Claude models.

Key settings:
- API Key (stored locally)
- API Model selection

```typescript
// Configuration options
claudeApiKey: string     // Claude API key
claudeApiModel: string   // Selected Claude API model
```

Sources:
- [src/app/components/Settings/ClaudeAPISettings.tsx:13-39](src/app/components/Settings/ClaudeAPISettings.tsx)

## Perplexity API Settings

Perplexity integration uses the Perplexity API.

Key settings:
- API Key (stored locally)

```typescript
// Configuration options
perplexityApiKey: string   // Perplexity API key
```

Sources:
- [src/app/components/Settings/PerplexityAPISettings.tsx:12-42](src/app/components/Settings/PerplexityAPISettings.tsx)

## Settings UI Components

The bot-specific settings use a set of common UI components to ensure consistent presentation:

```mermaid
graph TD
    BotSettingsPage["Settings Page"] --> BotSettingsComponents["Bot Settings Components"]
    
    BotSettingsComponents --> UIComponents["UI Components"]
    
    subgraph "Common UI Components"
        Input["Input Component"]
        Textarea["Textarea Component"]
        Select["Select Component"]
        Blockquote["Blockquote Component"]
    end
    
    UIComponents --> Input & Textarea & Select & Blockquote
```

Key UI components:
- `Input`: For text and password inputs (API keys, hosts)
- `Textarea`: For multi-line inputs (system messages)
- `Select`: For dropdowns (model selection)
- `Blockquote`: For informational messages

Sources:
- [src/app/components/Settings/ChatGPTAPISettings.tsx:19-50](src/app/components/Settings/ChatGPTAPISettings.tsx)
- [src/app/components/Settings/Blockquote.tsx:4-12](src/app/components/Settings/Blockquote.tsx)

## Settings Update Flow

When a user modifies a bot-specific setting, the following update flow occurs:

```mermaid
sequenceDiagram
    participant User
    participant SettingsComponent as "Bot Settings Component"
    participant UpdateConfig as "updateConfigValue()"
    participant UserConfig as "UserConfig Object"
    participant Storage as "Browser Storage"
    
    User->>SettingsComponent: Change setting
    SettingsComponent->>UpdateConfig: Call with partial update
    UpdateConfig->>UserConfig: Update specific property
    UserConfig->>Storage: Persist changes
    Storage-->>UserConfig: Confirm storage
    UserConfig-->>SettingsComponent: Reflect updated state
    SettingsComponent-->>User: Display updated UI
```

The update process:
1. User interacts with a settings control (input, select, etc.)
2. The settings component calls `updateConfigValue()` with a partial update
3. The config value is updated in the `UserConfig` object
4. Changes are persisted to browser storage
5. UI is updated to reflect the change

Sources:
- [src/app/components/Settings/ChatGPTWebSettings.tsx:22](src/app/components/Settings/ChatGPTWebSettings.tsx)
- [src/app/components/Settings/ChatGPTAPISettings.tsx:23-24](src/app/components/Settings/ChatGPTAPISettings.tsx)
- [src/app/components/Settings/ClaudeAPISettings.tsx:22-23](src/app/components/Settings/ClaudeAPISettings.tsx)

## Security Considerations

As bot settings often include sensitive information such as API keys, ChatHub implements security measures:

1. API keys are displayed as password inputs to prevent shoulder surfing
2. Keys are stored locally in the browser storage
3. Informational messages clearly state that keys are stored locally

```typescript
// Example of password input for API keys
<Input
  placeholder="sk-xxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxx"
  value={userConfig.openaiApiKey}
  onChange={(e) => updateConfigValue({ openaiApiKey: e.currentTarget.value })}
  type="password"
/>
<Blockquote className="mt-1">{t('Your keys are stored locally')}</Blockquote>
```

Sources:
- [src/app/components/Settings/ChatGPTAPISettings.tsx:20-26](src/app/components/Settings/ChatGPTAPISettings.tsx)
- [src/app/components/Settings/ClaudeAPISettings.tsx:19-25](src/app/components/Settings/ClaudeAPISettings.tsx)
- [src/app/components/Settings/PerplexityAPISettings.tsx:29-36](src/app/components/Settings/PerplexityAPISettings.tsx)

## Internationalization Support

All displayed text in the bot-specific settings components is internationalized using the `useTranslation` hook from `react-i18next`.

```typescript
const { t } = useTranslation()
// ...
<Blockquote className="mt-1">{t('Your keys are stored locally')}</Blockquote>
```

For more detailed information on the localization system, see [Localization System](#6.2).

Sources:
- [src/app/components/Settings/ChatGPTWebSettings.tsx:13](src/app/components/Settings/ChatGPTWebSettings.tsx)
- [src/app/components/Settings/ChatGPTAPISettings.tsx:15](src/app/components/Settings/ChatGPTAPISettings.tsx)
- [src/app/components/Settings/ClaudeAPISettings.tsx:14](src/app/components/Settings/ClaudeAPISettings.tsx)

---

# Page: Web Access Configuration

# Web Access Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/app/components/Chat/WebAccessCheckbox.tsx](src/app/components/Chat/WebAccessCheckbox.tsx)
- [src/app/components/GuideModal.tsx](src/app/components/GuideModal.tsx)
- [src/app/components/Premium/FeatureList.tsx](src/app/components/Premium/FeatureList.tsx)
- [src/app/components/Select.tsx](src/app/components/Select.tsx)
- [src/app/components/ThemeSettingModal/index.tsx](src/app/components/ThemeSettingModal/index.tsx)
- [src/app/components/Toggle.tsx](src/app/components/Toggle.tsx)

</details>



Web Access Configuration in ChatHub enables certain chatbots to retrieve real-time information from the internet, enhancing response accuracy with up-to-date data. This document describes how web access is implemented, configured, and managed within the ChatHub extension.

## Overview

Web Access is a premium feature that allows supported bots (currently ChatGPT and Claude) to search the internet for recent information that may not be in their training data. This feature requires specific permissions and configuration options to function properly.

```mermaid
flowchart TD
    subgraph "Web Access System"
        WebAccessCheckbox["WebAccessCheckbox Component"]
        UserConfig["User Configuration Storage"]
        PremiumCheck["Premium Status Check"]
        Permissions["Browser Permissions"]
    end
    
    WebAccessCheckbox -->|"stores setting"| UserConfig
    WebAccessCheckbox -->|"verifies status"| PremiumCheck
    WebAccessCheckbox -->|"requests"| Permissions
    
    subgraph "Chat Component System"
        ConversationPanel["Conversation Panel"]
    end
    
    ConversationPanel -->|"contains"| WebAccessCheckbox
    
    WebAccessCheckbox -->|"configures"| BotBehavior["Bot Web Access Behavior"]
```

Sources: [src/app/components/Chat/WebAccessCheckbox.tsx:1-80]()

## Supported Bots and Configuration Keys

Currently, web access functionality is available for two bots in ChatHub:

| Bot | Configuration Key | Description |
|-----|------------------|-------------|
| ChatGPT | chatgptWebAccess | Enables web access for ChatGPT responses |
| Claude | claudeWebAccess | Enables web access for Claude responses |

Each bot stores its web access configuration independently, allowing users to enable this feature selectively per bot.

```mermaid
flowchart TD
    subgraph "Bot Web Access Configuration Map"
        Config["User Configuration"]
        Config -->|"contains"| ChatGPTConfig["chatgptWebAccess: boolean"]
        Config -->|"contains"| ClaudeConfig["claudeWebAccess: boolean"]
    end
    
    subgraph "Bot Implementation System"
        BotFactory["Bot Factory"]
        ChatGPTBot["ChatGPT Bot"]
        ClaudeBot["Claude Bot"]
    end
    
    BotFactory -->|"creates"| ChatGPTBot
    BotFactory -->|"creates"| ClaudeBot
    
    ChatGPTConfig -->|"configures"| ChatGPTBot
    ClaudeConfig -->|"configures"| ClaudeBot
```

Sources: [src/app/components/Chat/WebAccessCheckbox.tsx:23-30]()

## User Interface Component

The web access feature is represented in the UI by a checkbox component that allows users to toggle web access on or off for the current bot. This component is conditionally rendered in the Conversation Panel.

```mermaid
sequenceDiagram
    participant User
    participant WebAccessCheckbox as "WebAccessCheckbox Component"
    participant PremiumCheck as "Premium Status Check"
    participant Permissions as "Browser Permissions"
    participant UserConfig as "User Configuration"
    
    User->>WebAccessCheckbox: Toggle web access
    WebAccessCheckbox->>PremiumCheck: Check premium activation
    
    alt Premium not activated
        PremiumCheck-->>WebAccessCheckbox: Not activated
        WebAccessCheckbox->>User: Show premium modal
    else Premium activated
        PremiumCheck-->>WebAccessCheckbox: Activated
        WebAccessCheckbox->>Permissions: Request host permission
        alt Permission granted
            Permissions-->>WebAccessCheckbox: Permission granted
            WebAccessCheckbox->>UserConfig: Update configuration
            UserConfig-->>WebAccessCheckbox: Configuration updated
            WebAccessCheckbox->>User: Toggle successful
        else Permission denied
            Permissions-->>WebAccessCheckbox: Permission denied
            WebAccessCheckbox->>User: Toggle failed
        end
    end
```

Sources: [src/app/components/Chat/WebAccessCheckbox.tsx:17-78](), [src/app/components/Toggle.tsx:1-30]()

### Component Behavior

The WebAccessCheckbox component handles several functions:

1. Displaying the current status of web access for the active bot
2. Verifying premium status before allowing activation
3. Requesting necessary host permissions from the browser
4. Persisting the configuration to user settings
5. Tracking usage for analytics purposes

Sources: [src/app/components/Chat/WebAccessCheckbox.tsx:32-60]()

## Premium Feature Integration

Web Access is implemented as a premium feature in ChatHub. When a non-premium user attempts to enable web access, they are redirected to the premium upgrade modal.

```mermaid
flowchart TD
    WebAccessCheckbox["WebAccessCheckbox"]
    PremiumModal["Premium Modal"]
    PremiumState["Premium State"]
    UserConfig["User Configuration"]
    
    WebAccessCheckbox -->|"reads"| PremiumState
    WebAccessCheckbox -->|"opens if not premium"| PremiumModal
    WebAccessCheckbox -->|"updates if premium"| UserConfig
    
    PremiumModal -->|"highlight feature"| WebAccessFeature["Web Access Feature"]
```

The premium modal specifically highlights web access as a premium feature to inform users about this capability.

Sources: [src/app/components/Chat/WebAccessCheckbox.tsx:44-50](), [src/app/components/Premium/FeatureList.tsx:49-54]()

## Browser Permissions

The web access feature requires specific host permissions to function correctly. Currently, it needs access to DuckDuckGo's domain:

```
https://*.duckduckgo.com/
```

This permission is requested when a user attempts to enable web access and must be granted for the feature to work.

```mermaid
sequenceDiagram
    participant User
    participant WebAccessCheckbox as "WebAccessCheckbox"
    participant BrowserAPI as "Browser Permissions API"
    
    User->>WebAccessCheckbox: Enable web access
    WebAccessCheckbox->>BrowserAPI: requestHostPermission('https://*.duckduckgo.com/')
    
    alt Permission granted
        BrowserAPI-->>WebAccessCheckbox: true
        WebAccessCheckbox->>User: Feature enabled
    else Permission denied
        BrowserAPI-->>WebAccessCheckbox: false
        WebAccessCheckbox->>User: Feature remains disabled
    end
```

Sources: [src/app/components/Chat/WebAccessCheckbox.tsx:51-53]()

## User Configuration Management

Web access settings are stored in the user's configuration through the `getUserConfig` and `updateUserConfig` methods. Each supported bot has its own configuration key.

The settings persist across sessions and are loaded when the WebAccessCheckbox component is mounted.

Sources: [src/app/components/Chat/WebAccessCheckbox.tsx:32-42](), [src/app/components/Chat/WebAccessCheckbox.tsx:54-57]()

## Implementation Notes

1. **Configuration Loading**: When a user opens ChatHub, their web access configuration is loaded from storage and applied.

2. **Premium Status Enforcement**: If a user's premium status changes (e.g., subscription expires), web access is automatically disabled.

3. **Event Tracking**: The system tracks when users toggle web access for analytics purposes using the `trackEvent` function.

4. **Conditional Rendering**: The WebAccessCheckbox component is only rendered after configuration is loaded.

Sources: [src/app/components/Chat/WebAccessCheckbox.tsx:32-42](), [src/app/components/Chat/WebAccessCheckbox.tsx:44-47](), [src/app/components/Chat/WebAccessCheckbox.tsx:62-64]()

## Related Features

Web Access is part of ChatHub's premium feature set, which also includes other capabilities such as customizable themes, additional layouts, and full-text search for chat history. For more information on premium features, see [Premium Features](#5).

Sources: [src/app/components/Premium/FeatureList.tsx:42-75]()

---

# Page: Premium Features

# Premium Features

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/app/components/Premium/Modal.tsx](src/app/components/Premium/Modal.tsx)
- [src/app/components/Premium/PriceSection.tsx](src/app/components/Premium/PriceSection.tsx)
- [src/app/components/Premium/Testimonials.tsx](src/app/components/Premium/Testimonials.tsx)
- [src/app/hooks/use-premium.ts](src/app/hooks/use-premium.ts)
- [src/app/hooks/use-purchase-info.ts](src/app/hooks/use-purchase-info.ts)
- [src/app/pages/PremiumPage.tsx](src/app/pages/PremiumPage.tsx)
- [src/app/utils/navigator.ts](src/app/utils/navigator.ts)
- [src/services/lemonsqueezy.ts](src/services/lemonsqueezy.ts)
- [src/services/premium.ts](src/services/premium.ts)

</details>



This document provides a detailed overview of the premium features system in ChatHub. It covers the architecture, license management, user interface components, and implementation details of the premium functionality. 

## Premium System Overview

ChatHub implements a premium licensing system that allows users to access enhanced features by purchasing a lifetime license. The premium system is integrated with Lemonsqueezy for license management and payment processing.

```mermaid
graph TD
    subgraph "Premium System Architecture"
        User["User"] --> PremiumUI["Premium UI"]
        PremiumUI --> PremiumPage["PremiumPage"]
        PremiumUI --> PremiumModal["Premium Modal"]
        
        PremiumPage & PremiumModal --> PremiumComponents["Premium Components"]
        PremiumComponents --> FeatureList["FeatureList"]
        PremiumComponents --> PriceSection["PriceSection"]
        PremiumComponents --> Testimonials["Testimonials"]
        
        PremiumPage & PremiumModal --> PremiumHooks["Premium Hooks"]
        PremiumHooks --> UsePremium["usePremium"]
        PremiumHooks --> UsePurchaseInfo["usePurchaseInfo"]
        
        UsePremium --> PremiumService["Premium Service"]
        UsePurchaseInfo --> ServerAPI["Server API"]
        
        PremiumService --> LemonsqueezyService["Lemonsqueezy Service"]
        PremiumService --> LocalStorage["localStorage"]
        
        LemonsqueezyService --> LemonsqueezyAPI["Lemonsqueezy API"]
    end
```

Sources:
- [src/app/pages/PremiumPage.tsx](src/app/pages/PremiumPage.tsx)
- [src/app/hooks/use-premium.ts](src/app/hooks/use-premium.ts)
- [src/app/components/Premium/Modal.tsx](src/app/components/Premium/Modal.tsx)
- [src/services/premium.ts](src/services/premium.ts)
- [src/services/lemonsqueezy.ts](src/services/lemonsqueezy.ts)

## License Management

The premium licensing system is built on top of Lemonsqueezy's API, which handles license activation, validation, and deactivation. The system identifies devices using browser and OS information to enable per-device license management.

```mermaid
sequenceDiagram
    participant User
    participant PremiumPage["PremiumPage"]
    participant PremiumService["Premium Service"]
    participant LemonsqueezyService["Lemonsqueezy Service"]
    participant LocalStorage["localStorage"]
    participant LemonsqueezyAPI["Lemonsqueezy API"]
    
    %% License Activation Flow
    User->>PremiumPage: Enter license key
    PremiumPage->>PremiumService: activatePremium(key)
    PremiumService->>LemonsqueezyService: activateLicense(key, instanceName)
    LemonsqueezyService->>LemonsqueezyAPI: POST /v1/licenses/activate
    LemonsqueezyAPI-->>LemonsqueezyService: Return instanceId
    LemonsqueezyService-->>PremiumService: Return instanceId
    PremiumService->>LocalStorage: Store premium activation data
    PremiumService-->>PremiumPage: Activation success
    PremiumPage-->>User: Reload page
    
    %% License Validation Flow
    User->>PremiumPage: Access premium feature
    PremiumPage->>PremiumService: validatePremium()
    PremiumService->>LocalStorage: Get activation data
    LocalStorage-->>PremiumService: Return activation data
    PremiumService->>LemonsqueezyService: validateLicense(key, instanceId)
    LemonsqueezyService->>LemonsqueezyAPI: POST /v1/licenses/validate
    LemonsqueezyAPI-->>LemonsqueezyService: Return validation result
    LemonsqueezyService-->>PremiumService: Return validation result
    PremiumService-->>PremiumPage: Return premium status
    
    %% License Deactivation Flow
    User->>PremiumPage: Deactivate license
    PremiumPage->>PremiumService: deactivatePremium()
    PremiumService->>LocalStorage: Get activation data
    LocalStorage-->>PremiumService: Return activation data
    PremiumService->>LemonsqueezyService: deactivateLicense(key, instanceId)
    LemonsqueezyService->>LemonsqueezyAPI: POST /v1/licenses/deactivate
    LemonsqueezyAPI-->>LemonsqueezyService: Success response
    LemonsqueezyService-->>PremiumService: Success response
    PremiumService->>LocalStorage: Remove activation data
    PremiumService-->>PremiumPage: Deactivation success
    PremiumPage-->>User: Reload page
```

Sources:
- [src/services/premium.ts:13-43](src/services/premium.ts:13-43)
- [src/services/lemonsqueezy.ts:4-35](src/services/lemonsqueezy.ts:4-35)
- [src/app/pages/PremiumPage.tsx:27-54](src/app/pages/PremiumPage.tsx:27-54)

### License Activation

The license activation process occurs when a user enters their license key in the Premium page. The activation workflow includes:

1. User enters license key into a prompt dialog
2. The `activatePremium` function is called with the key
3. The function calls the Lemonsqueezy service to activate the license
4. An instance name is generated from the user's OS and browser information
5. Upon successful activation, an instance ID is returned and stored in localStorage
6. The page reloads to apply premium features

The activation data stored in localStorage includes:
```typescript
interface PremiumActivation {
  licenseKey: string;
  instanceId: string;
}
```

Sources:
- [src/services/premium.ts:13-18](src/services/premium.ts:13-18)
- [src/app/utils/navigator.ts:3-51](src/app/utils/navigator.ts:3-51)
- [src/app/pages/PremiumPage.tsx:27-44](src/app/pages/PremiumPage.tsx:27-44)

### License Validation

License validation occurs whenever premium status needs to be checked. The validation flow:

1. The `usePremium` hook is used to get premium status
2. The hook uses SWR to fetch and cache validation results
3. The `validatePremium` function retrieves activation data from localStorage
4. If activation data exists, it validates the license with Lemonsqueezy
5. The validation result is returned to the calling component

Sources:
- [src/app/hooks/use-premium.ts:5-35](src/app/hooks/use-premium.ts:5-35)
- [src/services/premium.ts:20-26](src/services/premium.ts:20-26)

### License Deactivation

Users can deactivate their license on a device to use it elsewhere:

1. User clicks the Deactivate button in the Premium page
2. After confirmation, `deactivatePremium` is called
3. The function retrieves activation data from localStorage
4. It calls the Lemonsqueezy service to deactivate the license
5. Upon success, activation data is removed from localStorage
6. The page reloads to reflect the non-premium state

Sources:
- [src/services/premium.ts:28-35](src/services/premium.ts:28-35)
- [src/app/pages/PremiumPage.tsx:46-54](src/app/pages/PremiumPage.tsx:46-54)

## Premium User Interface Components

The premium features are presented to users through several key UI components:

### PremiumPage Component

The main interface for premium features is the `PremiumPage` component. It displays:

1. Premium status (activated or not)
2. Price information and discounts (if not activated)
3. Feature list
4. Buttons for buying, activating, or deactivating premium license
5. Link to manage orders and devices

The component uses the `usePremium` hook to determine if premium is activated and displays different UI elements accordingly.

Sources:
- [src/app/pages/PremiumPage.tsx:17-121](src/app/pages/PremiumPage.tsx:17-121)

### Premium Modal

The Premium Modal appears when users attempt to access premium features without an active license. It functions as a promotion mechanism to encourage premium purchases.

Key features:
1. Display of current pricing and discounts
2. List of premium features with the attempted feature highlighted
3. Buy button that links to the purchase page
4. Testimonials to build credibility

The modal is triggered by setting a value in the `showPremiumModalAtom` Jotai atom.

Sources:
- [src/app/components/Premium/Modal.tsx:16-66](src/app/components/Premium/Modal.tsx:16-66)

### Premium UI Components

Several specialized components make up the premium UI:

#### FeatureList

Displays the list of premium features, with optional highlighting for specific features.

#### PriceSection

Shows the current pricing information, including:
- Regular price ($49)
- Current discounted price
- Time-limited discounts with countdown timer
- Campaign banners for special promotions

The component dynamically displays pricing based on data from the `usePurchaseInfo` hook.

Sources:
- [src/app/components/Premium/PriceSection.tsx:9-89](src/app/components/Premium/PriceSection.tsx:9-89)
- [src/app/hooks/use-purchase-info.ts:5-21](src/app/hooks/use-purchase-info.ts:5-21)

#### Testimonials

Displays user testimonials to build trust in the premium offering.

Sources:
- [src/app/components/Premium/Testimonials.tsx:5-28](src/app/components/Premium/Testimonials.tsx:5-28)

## Premium Feature Implementation

The core of premium feature detection and validation is implemented through the `usePremium` hook:

```mermaid
graph TD
    subgraph "Premium Status Implementation"
        Components["Application Components"] --> UsePremium["usePremium Hook"]
        
        UsePremium --> SWR["SWR Cache"]
        UsePremium --> ValidatePremium["validatePremium()"]
        
        ValidatePremium --> GetActivation["getPremiumActivation()"]
        GetActivation --> LocalStorage["localStorage"]
        
        ValidatePremium --> LemonsqueezyValidate["LemonsqueezyService.validateLicense()"]
        LemonsqueezyValidate --> LemonsqueezyAPI["Lemonsqueezy API"]
        
        UsePremium --> PremiumState["Premium State Object"]
        PremiumState --> Activated["activated: boolean"]
        PremiumState --> IsLoading["isLoading: boolean"]
        PremiumState --> Error["error: string | undefined"]
    end
```

The `usePremium` hook:
1. Uses SWR to fetch and cache premium validation status
2. Returns an object with:
   - `activated`: boolean indicating if premium is active
   - `isLoading`: boolean for loading state
   - `error`: any error message from validation

Components can use this hook to determine if premium features should be enabled or if the premium modal should be shown.

Sources:
- [src/app/hooks/use-premium.ts:5-35](src/app/hooks/use-premium.ts:5-35)
- [src/app/pages/PremiumPage.tsx:19](src/app/pages/PremiumPage.tsx:19)
- [src/app/components/Premium/Modal.tsx:19](src/app/components/Premium/Modal.tsx:19)

## Pricing and Promotions

The premium system supports various pricing models:

1. Regular pricing ($49 lifetime license)
2. Time-limited discounts with countdown timers
3. Campaign-based discounts with special codes

Discount information is fetched using the `usePurchaseInfo` hook, which returns:
- Regular price
- Discount price (if available)
- Discount code
- Campaign information

This enables dynamic pricing display and the application of discount codes when users click the purchase button.

Sources:
- [src/app/components/Premium/PriceSection.tsx:42-89](src/app/components/Premium/PriceSection.tsx:42-89)
- [src/app/hooks/use-purchase-info.ts:5-21](src/app/hooks/use-purchase-info.ts:5-21)

## Premium Feature Integration

The premium system is designed to be easily integrated with other components in the application. When a component needs to check premium status:

1. It imports and uses the `usePremium` hook
2. It checks the `activated` property to determine if premium is active
3. If premium is not active, it can trigger the premium modal by setting the `showPremiumModalAtom`

This creates a consistent pattern for premium feature checks throughout the application.

Sources:
- [src/app/hooks/use-premium.ts:5-35](src/app/hooks/use-premium.ts:5-35)
- [src/app/components/Premium/Modal.tsx:19-20](src/app/components/Premium/Modal.tsx:19-20)

---

# Page: License Management

# License Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/app/bots/claude-api/index.ts](src/app/bots/claude-api/index.ts)
- [src/app/bots/poe/api.ts](src/app/bots/poe/api.ts)
- [src/app/components/Premium/DiscountModal.tsx](src/app/components/Premium/DiscountModal.tsx)
- [src/app/components/Settings/ClaudePoeSettings.tsx](src/app/components/Settings/ClaudePoeSettings.tsx)
- [src/app/hooks/use-premium.ts](src/app/hooks/use-premium.ts)
- [src/app/pages/PremiumPage.tsx](src/app/pages/PremiumPage.tsx)
- [src/app/utils/navigator.ts](src/app/utils/navigator.ts)
- [src/services/lemonsqueezy.ts](src/services/lemonsqueezy.ts)
- [src/services/premium.ts](src/services/premium.ts)
- [src/services/server-api.ts](src/services/server-api.ts)

</details>



## Purpose and Scope

This document details the license management system used in ChatHub for handling premium features. It covers the processes of license activation, validation, and deactivation, as well as how premium state is managed throughout the application. The license management system enables users to purchase, activate, and manage premium licenses that unlock additional functionality.

For information about the premium UI components, see [Premium UI Components](#5.2).

## License Management Architecture

The license management system in ChatHub integrates with LemonSqueezy as the licensing provider and uses a combination of client-side and server-side components to handle license operations.

```mermaid
flowchart TB
    subgraph "ChatHub Extension"
        PremiumPage["PremiumPage Component"]
        PremiumHook["usePremium Hook"]
        PremiumService["Premium Service"]
        LemonSqueezyService["LemonSqueezy Service"]
        LocalStorage["Browser Local Storage"]
    end

    subgraph "External Services"
        ServerAPI["ChatHub Server API"]
        LemonSqueezyAPI["LemonSqueezy API"]
    end
    
    PremiumPage --> PremiumHook
    PremiumPage --> PremiumService
    PremiumHook --> PremiumService
    PremiumService --> LemonSqueezyService
    PremiumService <--> LocalStorage
    LemonSqueezyService <--> ServerAPI
    ServerAPI <--> LemonSqueezyAPI
```

The license management architecture involves several key components:

1. **PremiumPage**: UI component for license activation, deactivation, and purchase
2. **usePremium Hook**: React hook that provides premium state to UI components
3. **Premium Service**: Core service handling activation, validation, and deactivation
4. **LemonSqueezy Service**: Service for interacting with the LemonSqueezy licensing API
5. **Local Storage**: Browser storage for persisting license information
6. **Server API**: ChatHub server endpoints for license operations
7. **LemonSqueezy API**: External licensing service API

Sources:
- [src/app/pages/PremiumPage.tsx:1-121]()
- [src/app/hooks/use-premium.ts:1-35]()
- [src/services/premium.ts:1-43]()
- [src/services/lemonsqueezy.ts:1-37]()
- [src/services/server-api.ts:11-26]()

## Premium License Data Model

The license data is structured to store the necessary information for validating a premium subscription.

```mermaid
classDiagram
    class PremiumActivation {
        licenseKey: string
        instanceId: string
    }
    
    class LicenseKey {
        valid: boolean
    }
    
    class ActivateResponse {
        activated: boolean
        instance: Object
        error?: string
    }
    
    PremiumActivation -- LicenseKey: validates
    PremiumActivation -- ActivateResponse: created from
```

The system stores minimal information required for license validation:
- `licenseKey`: The user's license key for authentication
- `instanceId`: Unique identifier for the current device installation

Sources:
- [src/services/premium.ts:4-7]()
- [src/services/lemonsqueezy.ts:22-24]()
- [src/services/server-api.ts:11-17]()

## License Activation Process

When a user activates a premium license, the following process occurs:

```mermaid
sequenceDiagram
    participant User
    participant PremiumPage
    participant PremiumService
    participant ServerAPI
    participant LemonSqueezyAPI
    participant LocalStorage
    
    User->>PremiumPage: Enter license key
    PremiumPage->>PremiumService: activatePremium(key)
    PremiumService->>ServerAPI: activateLicense(key, instanceName)
    ServerAPI->>LemonSqueezyAPI: Request license activation
    LemonSqueezyAPI-->>ServerAPI: Return instance ID
    ServerAPI-->>PremiumService: Return instance ID
    PremiumService->>LocalStorage: Store licenseKey and instanceId
    PremiumService-->>PremiumPage: Return activation data
    PremiumPage->>User: Show activation success
```

The activation process follows these steps:
1. User enters their license key in the Premium page
2. The application calls `activatePremium()` with the license key
3. The function gets the device's OS and browser information to create an instance name
4. The key and instance name are sent to the server for activation
5. Upon successful activation, the server returns an instance ID
6. The license key and instance ID are stored in local storage

Sources:
- [src/app/pages/PremiumPage.tsx:27-44]()
- [src/services/premium.ts:13-18]()
- [src/services/lemonsqueezy.ts:4-10]()
- [src/services/server-api.ts:19-26]()
- [src/app/utils/navigator.ts:3-51]()

## License Validation Process

The license validation process checks if a user's premium license is valid:

```mermaid
flowchart TD
    StartValidation["Start validation"]
    CheckLocalStorage["Check local storage for activation data"]
    HasActivation{"Has activation\ndata?"}
    ReturnInvalid["Return { valid: false }"]
    CallLemonSqueezy["Call LemonSqueezy API to validate license"]
    ReturnResult["Return validation result"]
    
    StartValidation --> CheckLocalStorage
    CheckLocalStorage --> HasActivation
    HasActivation -->|No| ReturnInvalid
    HasActivation -->|Yes| CallLemonSqueezy
    CallLemonSqueezy --> ReturnResult
```

The validation process follows these steps:
1. Check if there's activation data in local storage
2. If no activation data exists, return `{ valid: false }`
3. If activation data exists, call the LemonSqueezy API to validate the license
4. Return the validation result

The application uses the `usePremium` hook to validate licenses throughout the UI. This hook uses SWR for data fetching and caching.

Sources:
- [src/app/hooks/use-premium.ts:5-35]()
- [src/services/premium.ts:20-26]()
- [src/services/lemonsqueezy.ts:26-35]()

## License Deactivation Process

Users can deactivate their license on the current device:

```mermaid
sequenceDiagram
    participant User
    participant PremiumPage
    participant PremiumService
    participant LemonSqueezyAPI
    participant LocalStorage
    
    User->>PremiumPage: Click "Deactivate"
    PremiumPage->>User: Confirm deactivation
    User->>PremiumPage: Confirm
    PremiumPage->>PremiumService: deactivatePremium()
    PremiumService->>LocalStorage: Get activation data
    PremiumService->>LemonSqueezyAPI: deactivateLicense(key, instanceId)
    LemonSqueezyAPI-->>PremiumService: Confirm deactivation
    PremiumService->>LocalStorage: Remove activation data
    PremiumService-->>PremiumPage: Deactivation complete
    PremiumPage->>User: Reload page
```

The deactivation process follows these steps:
1. User clicks the "Deactivate" button on the Premium page
2. The application confirms the deactivation with the user
3. The application calls `deactivatePremium()`
4. The function retrieves the license key and instance ID from local storage
5. The function calls the LemonSqueezy API to deactivate the license
6. Upon successful deactivation, the license data is removed from local storage
7. The page is reloaded to reflect the changes

Sources:
- [src/app/pages/PremiumPage.tsx:46-54]()
- [src/services/premium.ts:28-35]()
- [src/services/lemonsqueezy.ts:12-20]()

## Premium State Management in UI

The application uses a React hook called `usePremium` to manage and access premium state throughout the UI:

```mermaid
flowchart LR
    subgraph "Premium State Management"
        usePremium["usePremium Hook"]
        SWR["SWR Data Fetching"]
        validatePremium["validatePremium Function"]
        LocalStorage["Local Storage"]
    end
    
    subgraph "UI Components"
        PremiumPage["Premium Page"]
        FeatureComponents["Premium Feature Components"]
    end
    
    usePremium <--> SWR
    SWR <--> validatePremium
    validatePremium <--> LocalStorage
    
    PremiumPage --> usePremium
    FeatureComponents --> usePremium
```

The `usePremium` hook provides a simplified interface for components to check premium status:
- `activated`: Boolean indicating if premium is activated
- `isLoading`: Boolean indicating if validation is in progress
- `error`: Error message if validation failed

This allows UI components to conditionally render premium features based on the user's license status.

Sources:
- [src/app/hooks/use-premium.ts:5-35]()
- [src/app/pages/PremiumPage.tsx:19]()

## Integration with Purchase System

ChatHub integrates with a purchase system to allow users to buy premium licenses:

```mermaid
flowchart TD
    subgraph "Purchase Flow"
        PremiumPage["Premium Page"]
        PurchaseBtnClickHandler["Purchase Button Click Handler"]
        LemonSqueezyStore["LemonSqueezy Store"]
        DiscountSystem["Discount System"]
    end
    
    PremiumPage -->|"trackEvent('click_buy_premium')"| PurchaseBtnClickHandler
    PurchaseBtnClickHandler -->|"Redirect to store URL"| LemonSqueezyStore
    DiscountSystem -->|"Apply discount code"| LemonSqueezyStore
```

The purchase system includes:
1. A "Buy premium license" button on the Premium page
2. Tracking of purchase-related events
3. Redirection to the LemonSqueezy store
4. Support for discount codes

Sources:
- [src/app/pages/PremiumPage.tsx:86-93]()
- [src/app/components/Premium/DiscountModal.tsx:1-86]()
- [src/services/server-api.ts:36-68]()

## Premium Activation UI

The Premium page provides a user interface for managing licenses:

```mermaid
flowchart TD
    PremiumPage["Premium Page"]
    
    subgraph "Not Activated State"
        BuyButton["Buy premium license button"]
        ActivateButton["Activate license button"]
        FeatureList["Premium feature list"]
        PriceSection["Price section"]
        DiscountBadge["Discount badge"]
    end
    
    subgraph "Activated State"
        ActivatedBadge["License activated badge"]
        DeactivateButton["Deactivate button"]
        ManageLink["Manage order and devices link"]
    end
    
    PremiumPage --> NotActivated{"Premium\nactivated?"}
    NotActivated -->|No| NotActivatedUI["Show not activated UI"]
    NotActivated -->|Yes| ActivatedUI["Show activated UI"]
    
    NotActivatedUI --> BuyButton
    NotActivatedUI --> ActivateButton
    NotActivatedUI --> FeatureList
    NotActivatedUI --> PriceSection
    NotActivatedUI --> DiscountBadge
    
    ActivatedUI --> ActivatedBadge
    ActivatedUI --> DeactivateButton
    ActivatedUI --> FeatureList
    ActivatedUI --> ManageLink
```

The UI adapts based on whether the user has an activated license:
- **Not activated**: Shows purchase options, feature list, and activation button
- **Activated**: Shows confirmation of activation, deactivate button, and management link

Sources:
- [src/app/pages/PremiumPage.tsx:57-116]()

## Error Handling

The license management system includes error handling for various failure scenarios:

| Error Scenario | Handling |
|----------------|----------|
| Invalid license key | Displays error message from server |
| Network error during activation | Shows "Activation failed" message |
| License validation failure | Displays error in premium page |
| Deactivation failure | Standard error handling |

The system provides clear feedback to users when errors occur during license operations.

Sources:
- [src/app/pages/PremiumPage.tsx:37-42]()
- [src/app/pages/PremiumPage.tsx:112-114]()
- [src/app/hooks/use-premium.ts:11-22]()

## Security Considerations

The license management system incorporates several security measures:

1. License keys are stored locally but validated through server APIs
2. Each license activation is tied to a specific device/instance
3. License validation occurs through secure API calls
4. Failed validation attempts are handled gracefully
5. The system uses device information to create unique instance names

The architecture balances security with usability to prevent unauthorized use of premium features while providing a smooth experience for legitimate users.

Sources:
- [src/services/premium.ts:9-11]()
- [src/services/premium.ts:20-26]()
- [src/app/utils/navigator.ts:3-51]()

---

# Page: Premium UI Components

# Premium UI Components

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/app/components/Premium/Modal.tsx](src/app/components/Premium/Modal.tsx)
- [src/app/components/Premium/PriceSection.tsx](src/app/components/Premium/PriceSection.tsx)
- [src/app/components/Premium/Testimonials.tsx](src/app/components/Premium/Testimonials.tsx)
- [src/app/hooks/use-purchase-info.ts](src/app/hooks/use-purchase-info.ts)

</details>



This document details the UI components used to present and sell premium features in the ChatHub extension. These components include modals, pricing sections, feature lists, and testimonials that encourage users to upgrade to premium. For information about license management and activation, see the [License Management](#5.1) page.

## Overview

The Premium UI Components system provides a cohesive set of React components that display information about premium features, present pricing options, and facilitate the purchase process for users interested in upgrading to premium.

```mermaid
graph TD
    subgraph "Premium UI Component System"
        PremiumModal["PremiumModal"]
        PriceSection["PriceSection"]
        FeatureList["FeatureList"]
        Testimonials["Testimonials"]
        DiscountBadge["DiscountBadge"]
    end

    subgraph "State Management"
        showPremiumModalAtom["showPremiumModalAtom"]
        purchaseInfo["usePurchaseInfo"]
        discountCode["useDiscountCode"]
    end

    subgraph "Navigation"
        navigate["navigate to /premium"]
        redirect["redirect to purchase URL"]
    end

    PremiumModal --> PriceSection
    PremiumModal --> FeatureList
    PremiumModal --> Testimonials
    PremiumModal --> DiscountBadge
    
    showPremiumModalAtom <--> PremiumModal
    purchaseInfo --> PriceSection
    discountCode --> PremiumModal
    
    PremiumModal --> navigate
    PremiumModal --> redirect
```

Sources: [src/app/components/Premium/Modal.tsx](), [src/app/components/Premium/PriceSection.tsx](), [src/app/components/Premium/Testimonials.tsx](), [src/app/hooks/use-purchase-info.ts]()

## Key Components

### Premium Modal

The Premium Modal is the main entry point for displaying premium features to users. It appears when a user attempts to access a premium feature without having a license.

```mermaid
flowchart TD
    showPremiumModalAtom["showPremiumModalAtom"] --> |"Controls visibility"| PremiumModal
    
    PremiumModal --> |"Contains"| PriceSection["PriceSection"]
    PremiumModal --> |"Contains"| FeatureList["FeatureList"]
    PremiumModal --> |"Contains"| BuyButton["Buy Button"]
    PremiumModal --> |"Contains"| Testimonials["Testimonials"]
    PremiumModal --> |"Contains"| DiscountBadge["DiscountBadge"]
    
    BuyButton --> |"Tracks event"| ClickEvent["click_buy_premium event"]
    BuyButton --> |"Redirects to"| PurchaseURL["Premium purchase URL"]
    
    PremiumModal --> |"Tracks event"| ShowEvent["show_premium_modal event"]
```

The Premium Modal component is responsible for:

1. Displaying information about premium features
2. Showing pricing details with any applicable discounts
3. Providing a button to purchase a premium license
4. Tracking user interactions for analytics

When opened, the modal can highlight a specific feature that the user attempted to access, providing context for why the premium upgrade is being suggested.

Sources: [src/app/components/Premium/Modal.tsx:16-66]()

### Price Section

The Price Section component displays pricing information, including original price, current price (with any discounts applied), and time-limited discount information when applicable.

```mermaid
flowchart TD
    PriceSection["PriceSection"] --> |"Uses"| usePurchaseInfo["usePurchaseInfo hook"]
    
    usePurchaseInfo --> |"Fetches"| PriceData["Price Data"]
    PriceData --> |"Contains"| BasePrice["Base Price"]
    PriceData --> |"May contain"| Discount["Discount Info"]
    PriceData --> |"May contain"| Campaign["Campaign Info"]
    
    PriceSection --> |"May display"| DiscountCountDown["DiscountCountDown"]
    PriceSection --> |"May display"| CampaignBanner["CampaignBanner"]
    
    DiscountCountDown --> |"Shows"| TimeRemaining["Time Remaining"]
    DiscountCountDown --> |"Shows"| OriginalPrice["Original Price"]
    
    CampaignBanner --> |"Shows"| CampaignDescription["Campaign Description"]
```

The Price Section component:

1. Displays the price of a premium license
2. Shows the original price ($49) with a strike-through to indicate savings
3. Indicates that the license is for lifetime use
4. Shows a countdown timer for time-limited discounts when applicable
5. Displays campaign banners for special promotions

Sources: [src/app/components/Premium/PriceSection.tsx:9-89]()

### Testimonials

The Testimonials component displays social proof in the form of user reviews and ratings to encourage premium purchases.

```mermaid
flowchart TD
    Testimonials["Testimonials Component"] --> Rating["5-Star Rating Display"]
    Testimonials --> UserCount["User Count: 100,000+"]
    Testimonials --> TestimonialQuote["Random Testimonial Quote"]
    
    TestimonialQuote --> |"Selects from"| QuoteCollection["Collection of User Quotes"]
```

The Testimonials component:

1. Displays a 5-star rating
2. Shows the number of users who enjoy ChatHub ("Loved by 100,000+ users")
3. Randomly selects and displays a testimonial quote from a satisfied user

Sources: [src/app/components/Premium/Testimonials.tsx:5-28]()

## State Management

The Premium UI Components use both local state and global state managed through Jotai atoms.

### Global State

```mermaid
flowchart LR
    subgraph "Global Atoms"
        showPremiumModalAtom["showPremiumModalAtom"]
    end
    
    subgraph "Hooks"
        usePurchaseInfo["usePurchaseInfo()"]
        useDiscountCode["useDiscountCode()"]
    end
    
    subgraph "API"
        fetchPurchaseInfo["fetchPurchaseInfo()"]
    end
    
    usePurchaseInfo --> fetchPurchaseInfo
    useDiscountCode --> usePurchaseInfo
    
    showPremiumModalAtom <--> PremiumModal["Premium Modal Component"]
    usePurchaseInfo --> PriceSection["Price Section Component"]
    useDiscountCode --> PremiumModal
```

The premium UI components use:

1. `showPremiumModalAtom` - Controls the visibility of the premium modal
2. `usePurchaseInfo` - Fetches pricing information, discounts, and campaign details
3. `useDiscountCode` - Extracts the applicable discount code for purchase links

Sources: [src/app/hooks/use-purchase-info.ts:1-22](), [src/app/components/Premium/Modal.tsx:19-20]()

## Interaction Flow

The following diagram illustrates how a user typically interacts with the Premium UI Components:

```mermaid
sequenceDiagram
    participant User
    participant App as ChatHub App
    participant PremiumModal
    participant API as Server API
    
    User->>App: Attempts to use premium feature
    App->>App: Check license status
    App->>PremiumModal: Open modal with feature context
    PremiumModal->>API: Fetch purchase info
    API-->>PremiumModal: Return pricing data
    PremiumModal->>PremiumModal: Track "show_premium_modal" event
    PremiumModal-->>User: Display premium options
    
    alt User decides to buy
        User->>PremiumModal: Click "Buy premium license"
        PremiumModal->>PremiumModal: Track "click_buy_premium" event
        PremiumModal->>User: Redirect to purchase page
    else User declines
        User->>PremiumModal: Close modal
        PremiumModal-->>App: Return to app
    end
```

Sources: [src/app/components/Premium/Modal.tsx:24-39]()

## Premium Feature Highlighting

When a user attempts to access a specific premium feature, the modal can highlight that feature to provide context for why the premium upgrade is being suggested.

```mermaid
flowchart TD
    AttemptFeature["User attempts premium feature"] --> OpenModal["Open Premium Modal"]
    OpenModal --> |"Set feature parameter"| FeatureHighlight["Feature Highlighting"]
    FeatureHighlight --> PremiumModal["Premium Modal"]
    PremiumModal --> |"Pass feature to"| FeatureList["Feature List Component"]
    FeatureList --> |"Highlight specific feature"| HighlightedFeature["Highlighted Feature UI"]
```

The feature highlighting process:

1. User attempts to access a premium feature
2. The premium modal is opened with the feature identifier
3. The feature list component receives the feature identifier
4. The specific feature is highlighted in the UI

Sources: [src/app/components/Premium/Modal.tsx:22-30](), [src/app/components/Premium/Modal.tsx:50]()

## Component Integration

The Premium UI Components are integrated into the broader ChatHub UI system as follows:

```mermaid
flowchart TD
    subgraph "ChatHub UI"
        Layout["Layout Component"]
        Outlet["Main Content Area"]
        PremiumPage["Premium Page"]
    end
    
    subgraph "Premium UI Components"
        PremiumModal["Premium Modal"]
        PriceSection["Price Section"]
        FeatureList["Feature List"]
        Testimonials["Testimonials"]
    end
    
    Layout --> Outlet
    Outlet --> PremiumPage
    
    PremiumModal --> |"Contains"| PriceSection
    PremiumModal --> |"Contains"| FeatureList
    PremiumModal --> |"Contains"| Testimonials
    
    PremiumPage --> |"May contain"| PriceSection
    PremiumPage --> |"May contain"| FeatureList
    
    AttemptPremiumFeature["Attempt Premium Feature"] --> |"Triggers"| PremiumModal
    ClickBuyButton["Click Buy Button in Modal"] --> |"Navigates to"| PremiumPage
```

Sources: [src/app/components/Premium/Modal.tsx:32-36]()

## Purchase Flow

The purchase flow is facilitated by the Premium UI Components as follows:

| Step | Component | Action |
|------|-----------|--------|
| 1 | Various parts of the app | User attempts to access premium feature |
| 2 | App state | `showPremiumModalAtom` is set to feature identifier |
| 3 | Premium Modal | Modal appears with highlighted feature |
| 4 | Premium Modal | Purchase information is fetched and displayed |
| 5 | Buy Button | User clicks "Buy premium license" |
| 6 | Premium Modal | "click_buy_premium" event is tracked |
| 7 | Navigation | User is redirected to purchase page with discount code (if applicable) |

Sources: [src/app/components/Premium/Modal.tsx:32-38](), [src/app/components/Premium/Modal.tsx:52-59]()

## Discount and Campaign Handling

The Premium UI Components handle time-limited discounts and special campaigns as follows:

```mermaid
flowchart TD
    purchaseInfo["usePurchaseInfo()"] --> |"Fetches"| Data["Pricing Data"]
    
    Data --> |"May contain"| Discount["Discount Information"]
    Data --> |"May contain"| Campaign["Campaign Information"]
    
    Discount --> |"Shows in"| DiscountCountDown["Discount Countdown Timer"]
    Discount --> |"Applies to"| CalculatedPrice["Calculated Price Display"]
    Discount --> |"Includes"| DiscountCode["Discount Code"]
    
    Campaign --> |"Shows in"| CampaignBanner["Campaign Banner"]
    Campaign --> |"Applies to"| CalculatedPrice
    Campaign --> |"Includes"| CampaignCode["Campaign Code"]
    
    DiscountCode --> |"Added to"| PurchaseURL["Purchase URL"]
    CampaignCode --> |"Added to"| PurchaseURL
```

The discount and campaign handling system:

1. Fetches pricing information including any active discounts or campaigns
2. Displays the appropriate pricing based on discounts or campaigns
3. Shows a countdown timer for time-limited discounts
4. Displays campaign banners for special promotions
5. Includes the discount or campaign code in the purchase URL

Sources: [src/app/components/Premium/PriceSection.tsx:9-89](), [src/app/hooks/use-purchase-info.ts:9-21](), [src/app/components/Premium/Modal.tsx:52-56]()

## Conclusion

The Premium UI Components provide a comprehensive system for displaying premium features, pricing information, and facilitating purchases. They integrate with the broader ChatHub UI system and use Jotai atoms for state management. The components are designed to highlight specific features that users attempt to access, provide pricing information with any applicable discounts, and guide users through the purchase process.

---

# Page: Internationalization

# Internationalization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [_locales/en/messages.json](_locales/en/messages.json)
- [_locales/zh_CN/messages.json](_locales/zh_CN/messages.json)
- [src/app/components/Chat/ErrorAction.tsx](src/app/components/Chat/ErrorAction.tsx)
- [src/app/components/Page.tsx](src/app/components/Page.tsx)
- [src/app/components/Premium/DiscountBadge.tsx](src/app/components/Premium/DiscountBadge.tsx)
- [src/app/i18n/locales/japanese.json](src/app/i18n/locales/japanese.json)
- [src/app/i18n/locales/simplified-chinese.json](src/app/i18n/locales/simplified-chinese.json)
- [src/utils/errors.ts](src/utils/errors.ts)

</details>



This document covers the internationalization (i18n) system in ChatHub, which enables the application to support multiple languages and provide a localized user experience. The internationalization system handles the translation of user interface elements, error messages, and Chrome extension metadata.

For information on error handling specifically, see [Error Handling System](#6.1).

## Architecture Overview

The ChatHub internationalization system is built on the react-i18next library, which provides React bindings for the i18next internationalization framework. The system consists of translation resources stored in JSON files, and components that use the `useTranslation` hook to access translations.

```mermaid
graph TD
    subgraph "Internationalization System"
        i18nConfig["i18n Configuration"]
        reactI18next["react-i18next Library"]
        useTranslationHook["useTranslation Hook"]
        
        i18nConfig --> reactI18next
        reactI18next --> useTranslationHook
    end
    
    subgraph "Translation Resources"
        localeFiles["Application UI Locale Files"]
        chromeLocales["Chrome Extension Locale Files"]
        
        localeFiles --> japaneseJSON["japanese.json"]
        localeFiles --> simplifiedChineseJSON["simplified-chinese.json"]
        localeFiles --> otherLocales["Other Language Files"]
        
        chromeLocales --> enMessages["en/messages.json"]
        chromeLocales --> zhCNMessages["zh_CN/messages.json"]
    end
    
    subgraph "UI Components"
        errorAction["ErrorAction Component"]
        discountBadge["DiscountBadge Component"]
        otherComponents["Other UI Components"]
    end
    
    useTranslationHook --> errorAction
    useTranslationHook --> discountBadge
    useTranslationHook --> otherComponents
    
    i18nConfig --> localeFiles
    i18nConfig --> chromeLocales
```

Sources: [src/app/components/Chat/ErrorAction.tsx:2](), [src/app/components/Premium/DiscountBadge.tsx:2]()

## Translation Resources

### Application UI Translations

The main translation resources for the application UI are stored as JSON files in the `src/app/i18n/locales/` directory. Each file contains key-value pairs where:
- Keys are consistent identifiers across all language files
- Values are the translated strings for the specific language

Here's a sample structure of these files:

| JSON Key | English (Default) | Japanese | Simplified Chinese |
|----------|-------------------|----------|-------------------|
| "Settings" | "Settings" | "設定" | "设置" |
| "Save" | "Save" | "保存する" | "保存" |
| "Cancel" | "Cancel" | "キャンセル" | "取消" |

Sources: [src/app/i18n/locales/japanese.json](), [src/app/i18n/locales/simplified-chinese.json]()

### Chrome Extension Localization

In addition to the application UI translations, ChatHub also uses Chrome's extension localization API for extension metadata. These translations are stored in the `_locales/` directory with subdirectories for each supported language.

Each language directory contains a `messages.json` file with the following structure:

```json
{
  "appName": {
    "message": "ChatHub - All-in-one chatbot client"
  },
  "appDesc": {
    "message": "Use ChatGPT, Bing, Bard, Claude and more chatbots simultaneously"
  }
}
```

Sources: [_locales/en/messages.json](), [_locales/zh_CN/messages.json]()

## Using Translations in Components

Components in ChatHub access translations using the `useTranslation` hook from react-i18next. This hook provides a translation function (typically named `t`) that translates strings based on the current language.

```mermaid
sequenceDiagram
    participant Component as "UI Component"
    participant Hook as "useTranslation Hook"
    participant System as "i18n System"
    participant Files as "Locale Files"
    
    Component->>Hook: Call useTranslation()
    Hook->>System: Request translation function
    System->>Files: Load current language file
    Files-->>System: Return translations
    System-->>Hook: Return translation function (t)
    Hook-->>Component: Return t function
    Component->>Component: Render with t("key")
```

Here's a simplified example of how components use the translation system:

```tsx
import { useTranslation } from 'react-i18next'

// Inside a component
const { t } = useTranslation()
return <button>{t('Save')}</button>
```

Sources: [src/app/components/Premium/DiscountBadge.tsx:4-9]()

## Error Message Translation

The error handling system in ChatHub uses internationalization to display error messages in the user's preferred language. The `ErrorAction` component is responsible for rendering appropriate error messages and action buttons based on error codes.

```mermaid
graph TD
    subgraph "Error Handling and Translation"
        chatError["ChatError Object"] --> errorCode["ErrorCode Enum"]
        errorCode --> errorAction["ErrorAction Component"]
        errorAction --> translationHook["useTranslation Hook"]
        translationHook --> translatedMessage["Translated Error Message/Button"]
    end
```

The `ErrorAction` component uses the error code to determine which message to display and then uses the translation function to translate that message.

For example, when handling a network error:

```tsx
if (error.code === ErrorCode.NETWORK_ERROR) {
  return (
    <div>
      <p className="ml-2 text-secondary-text text-sm">{t('Please check your network connection')}</p>
    </div>
  )
}
```

Sources: [src/app/components/Chat/ErrorAction.tsx:52-54](), [src/app/components/Chat/ErrorAction.tsx:178-187](), [src/utils/errors.ts:1-37]()

## Supported Languages

Based on the provided files, ChatHub currently supports the following languages:

1. English (default)
2. Japanese
3. Simplified Chinese

Additional languages may be supported in the actual application beyond what's shown in the provided files.

Sources: [src/app/i18n/locales/japanese.json](), [src/app/i18n/locales/simplified-chinese.json](), [_locales/en/messages.json](), [_locales/zh_CN/messages.json]()

## Common Translation Keys

The application uses a consistent set of translation keys across different components. Here are some of the most frequently used translation keys:

| Key | Purpose |
|-----|---------|
| "Settings" | Used for the settings page and menu items |
| "Save" | Used on save buttons |
| "Cancel" | Used on cancel buttons |
| "Login to X" | Used for login prompts to different services |
| "Please check your network connection" | Used for network error messages |

This consistent use of translation keys ensures that UI elements maintain the same terminology across the application.

Sources: [src/app/i18n/locales/japanese.json](), [src/app/i18n/locales/simplified-chinese.json]()

## Adding New Translations

To add a new language to ChatHub:

1. Create a new JSON file in the `src/app/i18n/locales/` directory named after the language (e.g., `french.json`)
2. Copy the key structure from an existing language file
3. Translate all values to the new language
4. For Chrome extension metadata, create a new directory in `_locales/` with the appropriate language code and add a `messages.json` file

Similarly, to add a new translatable string to the application:

1. Add the string key and default translation to all language files
2. Use the translation key in components with the `t` function

## Language Selection

While the specific UI for language selection isn't visible in the provided files, it can be presumed that users can select their preferred language in the application settings. The selected language is then stored in the application state and persists across sessions.

Sources: [src/app/i18n/locales/japanese.json:90](), [src/app/i18n/locales/simplified-chinese.json:90]()

---

# Page: Error Handling System

# Error Handling System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/app/components/Chat/ErrorAction.tsx](src/app/components/Chat/ErrorAction.tsx)
- [src/utils/errors.ts](src/utils/errors.ts)

</details>



## Purpose and Scope

The Error Handling System in ChatHub is responsible for capturing, categorizing, and presenting error states that occur during bot interactions. This system enables consistent error handling across different AI providers while providing users with appropriate action steps to resolve issues. 

The Error Handling System does not cover general application errors or crashes but focuses specifically on chat-related errors that occur when communicating with external AI services like ChatGPT, Bing, Claude, and others.

## Error Handling Architecture

The error handling system consists of two primary components:

1. **Error Definition** - Defines error types and creates error objects
2. **Error Action UI** - Displays user-friendly error messages and provides resolution actions

```mermaid
graph TD
    subgraph "Error Definition"
        ErrorEnum["ErrorCode Enum"]
        ChatError["ChatError Class"]
    end
    
    subgraph "Error Action UI"
        ErrorAction["ErrorAction Component"]
        MessageBubble["MessageBubble Component"]
        ActionButton["ActionButton Component"]
        SpecializedHandlers["Specialized Error Handlers"]
    end
    
    subgraph "Bot System"
        BotImplementations["Bot Implementations"]
        APIClients["API Clients"]
    end
    
    BotImplementations --> |"throw new ChatError()"| ChatError
    APIClients --> |"throw new ChatError()"| ChatError
    
    ChatError --> ErrorAction
    ErrorAction --> ActionButton
    ErrorAction --> MessageBubble
    ErrorAction --> SpecializedHandlers
    
    SpecializedHandlers --> ActionButton
```

Sources: [src/utils/errors.ts:1-37](), [src/app/components/Chat/ErrorAction.tsx:1-195]()

## Error Definition System

The error definition system is built around two key constructs:

1. `ErrorCode` enum - A comprehensive list of all possible error types
2. `ChatError` class - Extends JavaScript's Error with a specific error code

### ErrorCode Enum

The `ErrorCode` enum categorizes different types of errors that can occur in the system:

```mermaid
graph TD
    subgraph "Error Categories"
        A["Authentication Errors"]
        B["Service Limits"]
        C["Network Issues"]
        D["Permission Errors"]
        E["Service Availability"]
    end

    A --> A1["CHATGPT_AUTH"]
    A --> A2["BING_UNAUTHORIZED"]
    A --> A3["CLAUDE_WEB_UNAUTHORIZED"]
    A --> A4["BARD_UNAUTHORIZED"]
    A --> A5["POE_UNAUTHORIZED"]
    
    B --> B1["CONVERSATION_LIMIT"]
    B --> B2["POE_MESSAGE_LIMIT"]
    B --> B3["CHATGPT_INSUFFICIENT_QUOTA"]
    
    C --> C1["NETWORK_ERROR"]
    
    D --> D1["MISSING_HOST_PERMISSION"]
    D --> D2["MISSING_POE_HOST_PERMISSION"]
    
    E --> E1["LMSYS_SESSION_EXPIRED"]
    E --> E2["LMSYS_WS_ERROR"]
    E --> E3["CLAUDE_WEB_UNAVAILABLE"]
    E --> E4["GROK_UNAVAILABLE"]
```

Sources: [src/utils/errors.ts:1-29]()

### ChatError Class

The `ChatError` class extends the standard JavaScript Error class by adding a code property to identify the specific type of error:

```typescript
export class ChatError extends Error {
  code: ErrorCode
  constructor(message: string, code: ErrorCode) {
    super(message)
    this.code = code
  }
}
```

This allows error instances to carry both a human-readable message and a machine-readable code for programmatic handling.

Sources: [src/utils/errors.ts:31-37]()

## Error Handling Flow

When a bot encounters an error during interaction with an external service, the following flow occurs:

```mermaid
sequenceDiagram
    participant User
    participant UI as "Chat UI"
    participant Bot as "Bot Implementation"
    participant Service as "External AI Service"
    
    User->>UI: Send message
    UI->>Bot: Process message
    Bot->>Service: API request
    
    alt Successful Response
        Service->>Bot: Response
        Bot->>UI: Formatted response
        UI->>User: Display response
    else Error Occurs
        Service->>Bot: Error response
        Bot->>Bot: Create ChatError with appropriate code
        Bot->>UI: Return ChatError
        UI->>UI: Render ErrorAction component
        UI->>User: Display error with action buttons
        User->>UI: Click action button
        UI->>User: Guide to resolution
    end
```

Sources: [src/app/components/Chat/ErrorAction.tsx:52-193]()

## Error Action Component

The `ErrorAction` component is the central UI element for error handling. It receives a `ChatError` object and renders appropriate actions based on the error code.

### Component Structure

```mermaid
graph TD
    ErrorAction["ErrorAction Component"]
    ActionButton["ActionButton Component"]
    ChatGPTAuthErrorAction["ChatGPTAuthErrorAction Component"]
    
    ErrorAction -->|"error.code === ErrorCode.BING_UNAUTHORIZED"| A["Login to Bing Button"]
    ErrorAction -->|"error.code === ErrorCode.POE_UNAUTHORIZED"| B["Login to Poe Button"]
    ErrorAction -->|"error.code === ErrorCode.CHATGPT_AUTH"| C["Login to ChatGPT Button"]
    ErrorAction -->|"error.code === ErrorCode.CHATGPT_CLOUDFLARE ||<br> error.code === ErrorCode.CHATGPT_UNAUTHORIZED"| ChatGPTAuthErrorAction
    ErrorAction -->|"error.code === ErrorCode.CONVERSATION_LIMIT ||<br> error.code === ErrorCode.LMSYS_SESSION_EXPIRED"| D["Restart Button"]
    ErrorAction -->|"error.code === ErrorCode.NETWORK_ERROR"| E["Network Connection Message"]
    
    ChatGPTAuthErrorAction -->|"if fixed"| F["Fixed Message"]
    ChatGPTAuthErrorAction -->|"not fixed"| G["Login Button + Switch to API Mode"]
```

Sources: [src/app/components/Chat/ErrorAction.tsx:10-193]()

### Error Resolution Actions

The `ErrorAction` component provides specific actions for different error types:

| Error Type | Action Provided |
|------------|-----------------|
| Authentication errors (ChatGPT, Bing, Claude, etc.) | Login buttons linking to the respective services |
| Conversation limits | Restart button to reset the conversation |
| Network errors | Message to check network connection |
| Insufficient quota | Link to OpenAI billing page |
| Captcha required | Link to captcha verification page |
| Service unavailability | Service-specific guidance |

Sources: [src/app/components/Chat/ErrorAction.tsx:52-193]()

### Specialized Error Handlers

For complex error scenarios, the system uses specialized error handler components. For example, `ChatGPTAuthErrorAction` handles ChatGPT authentication errors with multiple resolution paths:

1. Attempt to fix the authentication state directly
2. Provide a login link to ChatGPT
3. Offer an option to switch to API mode

Sources: [src/app/components/Chat/ErrorAction.tsx:14-50]()

## Integration with Other Systems

The Error Handling System integrates with several other components of ChatHub:

```mermaid
graph TD
    subgraph "Error Handling System"
        ErrorDef["Error Definition<br>(errors.ts)"]
        ErrorUI["Error Action UI<br>(ErrorAction.tsx)"]
    end
    
    subgraph "Bot System"
        AbstractBot["AbstractBot"]
        BotImplementations["Bot Implementations"]
        APIClients["API Clients"]
    end
    
    subgraph "UI Components"
        ChatMessageCard["ChatMessageCard"]
        ConversationPanel["ConversationPanel"]
    end
    
    subgraph "State Management"
        ConversationContext["ConversationContext"]
    end
    
    BotImplementations -->|"Throw errors"| ErrorDef
    APIClients -->|"Throw errors"| ErrorDef
    
    ErrorDef -->|"Error objects"| ChatMessageCard
    ChatMessageCard -->|"Render"| ErrorUI
    
    ErrorUI -->|"Reset conversation"| ConversationContext
    ConversationContext -->|"Manage state"| ConversationPanel
```

Sources: [src/app/components/Chat/ErrorAction.tsx:1-6](), [src/app/components/Chat/ErrorAction.tsx:52-54]()

## User Error Experience Flow

When a user encounters an error, the system guides them through resolution:

```mermaid
sequenceDiagram
    participant User
    participant UI as "Chat UI"
    participant Bot as "Bot System"
    participant Service as "External Service"
    
    User->>UI: Send message
    UI->>Bot: Process request
    Bot->>Service: API call
    Service->>Bot: Return error
    Bot->>UI: ChatError with code
    UI->>User: Display error message with action buttons
    
    alt Authentication Error
        User->>UI: Click "Login" button
        UI->>User: Open service login page
        User->>Service: Authenticate
        User->>UI: Retry conversation
    else Conversation Limit Error
        User->>UI: Click "Restart" button
        UI->>Bot: Reset conversation
        UI->>User: Display fresh conversation
    else Network Error
        User->>UI: Check network and retry
    end
```

Sources: [src/app/components/Chat/ErrorAction.tsx:52-193]()

## Best Practices for Extending the Error System

When adding new bot implementations or error types to ChatHub, follow these guidelines:

1. Add a new error code to the `ErrorCode` enum for each distinct error case
2. Throw `ChatError` instances with the appropriate code 
3. Add error handling logic to the `ErrorAction` component for the new error code
4. For complex resolution paths, create specialized error handler components

Sources: [src/utils/errors.ts:1-37](), [src/app/components/Chat/ErrorAction.tsx:52-193]()

---

# Page: Localization System

# Localization System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [_locales/en/messages.json](_locales/en/messages.json)
- [_locales/zh_CN/messages.json](_locales/zh_CN/messages.json)
- [src/app/components/Page.tsx](src/app/components/Page.tsx)
- [src/app/components/Premium/DiscountBadge.tsx](src/app/components/Premium/DiscountBadge.tsx)
- [src/app/i18n/locales/japanese.json](src/app/i18n/locales/japanese.json)
- [src/app/i18n/locales/simplified-chinese.json](src/app/i18n/locales/simplified-chinese.json)

</details>



This document explains the localization (l10n) system used in ChatHub to support multiple languages throughout the application. It covers the structure of translation files, how translations are integrated into the UI components, and the overall workflow for managing translations.

## Overview

ChatHub implements a comprehensive localization system that enables the application to be presented in multiple languages. The system uses a combination of:

1. JSON-based translation files for the React application
2. Chrome extension localization for extension metadata
3. React components that integrate with the translation system using the i18n library

```mermaid
graph TD
    subgraph "Localization System Components"
        A["Translation Files<br/>(JSON)"] --> B["i18n Library"]
        B --> C["UI Components"]
        D["Chrome Extension<br/>Localization"] --> E["Extension Manifest"]
    end
    
    subgraph "User Flow"
        F["Language Selection"] --> G["Language Preference<br/>Storage"]
        G --> B
    end
```

Sources: 
- `src/app/i18n/locales/japanese.json`
- `src/app/i18n/locales/simplified-chinese.json`
- `_locales/en/messages.json`
- `_locales/zh_CN/messages.json`

## Translation Files Structure

The primary translation files are organized in JSON format with key-value pairs. Each language has its own file containing translations for all UI text elements.

### Application Translations

The main application translations are stored in the `src/app/i18n/locales/` directory with separate files for each supported language:

```mermaid
graph TD
    subgraph "src/app/i18n/locales/"
        A["english.json"] 
        B["japanese.json"]
        C["simplified-chinese.json"]
        D["traditional-chinese.json"]
        E["...other language files"]
    end
    
    subgraph "Translation Structure"
        F["Key-Value Pairs<br/>(e.g., 'Settings': '設定')"]
    end
    
    A --> F
    B --> F
    C --> F
    D --> F
    E --> F
```

These JSON files follow a simple structure where each key represents a text string in the application, and the value is the translated version in the target language:

```
{
  "Settings": "設定",
  "Save": "保存する",
  "Cancel": "キャンセル",
  ...
}
```

Sources:
- `src/app/i18n/locales/japanese.json`
- `src/app/i18n/locales/simplified-chinese.json`

### Chrome Extension Localization

In addition to the application translations, ChatHub also implements Chrome Extension's native localization for the extension metadata, such as the extension name and description:

```mermaid
graph TD
    subgraph "_locales/ Directory"
        A["en/messages.json"] 
        B["zh_CN/messages.json"]
        C["...other language files"]
    end
    
    subgraph "Chrome Extension Manifest"
        D["__MSG_appName__"]
        E["__MSG_appDesc__"]
    end
    
    A --> D
    A --> E
    B --> D
    B --> E
```

The extension localization files follow Chrome's format, which is slightly different from the application's format:

```json
{
  "appName": {
    "message": "ChatHub - All-in-one chatbot client"
  },
  "appDesc": {
    "message": "Use ChatGPT, Bing, Bard, Claude and more chatbots simultaneously"
  }
}
```

Sources:
- `_locales/en/messages.json`
- `_locales/zh_CN/messages.json`

## Integration with UI Components

ChatHub integrates the translation system with UI components using React's context API and the `react-i18next` library. The components access translations through a `useTranslation` hook.

### Translation Hook Usage

```mermaid
graph LR
    subgraph "Component Code"
        A["useTranslation() Hook"] --> B["t() Function"]
        B --> C["Translated Text"]
    end
    
    subgraph "Translation Flow"
        D["Key (e.g., 'Settings')"] --> E["Current Language<br/>Preference"]
        E --> F["Lookup in<br/>Translation File"]
        F --> G["Rendered Text<br/>(e.g., '設定')"]
    end
    
    B --> D
    G --> C
```

Example component using translations:

```tsx
import { FC } from 'react'
import { useTranslation } from 'react-i18next'

const DiscountBadge: FC = () => {
  const { t } = useTranslation()
  return (
    <p className="bg-[#FAE387] text-[#303030] w-fit rounded-[5px] px-2 py-[4px] text-sm font-semibold">
      {t('Buy once, use forever')}
    </p>
  )
}
```

The example above shows how a component uses the `useTranslation` hook to access the translation function `t()`. The function takes a string key and returns the translated text based on the current language settings.

Sources:
- `src/app/components/Premium/DiscountBadge.tsx`
- `src/app/components/Page.tsx`

## Translation Key Management

The translation keys in ChatHub follow a straightforward approach where the English text serves as the key. This makes the code more readable but requires careful management when modifying text to ensure all language files are updated accordingly.

### Key Organization

Translation keys are organized in a flat structure without nesting, which simplifies lookups but may lead to potential conflicts if similar phrases are used in different contexts.

Example from Japanese translation file:

```json
{
  "Settings": "設定",
  "Startup page": "スタートアップページ",
  "Chat style": "チャットスタイル",
  "Change shortcut": "ショートカットの変更",
  "Save": "保存する",
  "Saved": "保存済み"
}
```

### Templated Strings

The system supports template variables in translations using a double curly brace syntax:

```json
{
  "You have opened ChatHub {{openTimes}} times, consider unlock all features?": "哇！你已经打开ChatHub {{openTimes}}次了，是否要解锁全部功能呢？🥺"
}
```

This allows dynamic content to be inserted into translations while maintaining proper grammar and sentence structure in each language.

Sources:
- `src/app/i18n/locales/japanese.json:53-54`
- `src/app/i18n/locales/simplified-chinese.json:53-54`

## Language Selection

ChatHub allows users to select their preferred display language through the settings interface. The language preference is stored locally and used to load the appropriate translation file.

```mermaid
graph TD
    A["User Interface"] -->|"Select Language"| B["Settings System"]
    B -->|"Store Preference"| C["Browser Storage"]
    C -->|"Load on Startup"| D["i18n Library"]
    D -->|"Load Translation File"| E["Active Translation Data"]
    E -->|"Provide translations"| F["UI Components"]
```

The language selection UI appears to be part of the display settings, as indicated by the translation keys:

```json
{
  "Display": "表示します",
  "Display Settings": "表示設定",
  "Language": "言語"
}
```

Sources:
- `src/app/i18n/locales/japanese.json:87-90`
- `src/app/i18n/locales/simplified-chinese.json:87-90`

## Supported Languages

Based on the files provided, ChatHub currently supports the following languages:

| Language Code | Language Name |
|---------------|---------------|
| en            | English       |
| ja            | Japanese      |
| zh-CN         | Simplified Chinese |
| zh-TW         | Traditional Chinese |

The system is designed to easily accommodate additional languages by adding new translation files following the same structure.

Sources:
- `src/app/i18n/locales/japanese.json`
- `src/app/i18n/locales/simplified-chinese.json`
- `_locales/en/messages.json`
- `_locales/zh_CN/messages.json`

## Adding New Languages

To add support for a new language, developers need to:

1. Create a new JSON file in `src/app/i18n/locales/` containing translations for all keys
2. Add corresponding Chrome extension localization files in `_locales/[language_code]/messages.json`
3. Update the language selection UI to include the new language option

This modular approach allows for easy expansion of language support without requiring changes to the core application code.

Sources:
- Directory structure observation from provided files

## Browser Extension Localization

The browser extension metadata (name and description) is localized using Chrome's native localization system, which uses message placeholders in the manifest file:

```json
{
  "name": "__MSG_appName__",
  "description": "__MSG_appDesc__"
}
```

These placeholders are replaced with the appropriate translations from the `_locales/[language_code]/messages.json` files based on the user's browser language setting.

Sources:
- `_locales/en/messages.json`
- `_locales/zh_CN/messages.json`

## Conclusion

ChatHub's localization system provides a robust framework for supporting multiple languages throughout the application. By separating translation data from application code and using standardized patterns for accessing translations, the system enables:

1. Easy maintenance and updates to existing translations
2. Simple addition of new languages without code changes
3. Consistent user experience across different languages
4. Support for both application content and extension metadata localization

This architecture allows ChatHub to reach a global audience while maintaining a single codebase.
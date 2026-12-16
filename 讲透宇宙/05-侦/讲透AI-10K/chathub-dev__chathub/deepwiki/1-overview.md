<!-- source: DeepWiki mcp.deepwiki.com · repo chathub-dev/chathub · page 1 Overview · fetched 2026-11-19 -->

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


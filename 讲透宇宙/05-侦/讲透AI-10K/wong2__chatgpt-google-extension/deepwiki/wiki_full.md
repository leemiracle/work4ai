# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [screenshots/brave.png](screenshots/brave.png)
- [src/manifest.json](src/manifest.json)
- [src/manifest.v2.json](src/manifest.v2.json)

</details>



ChatGPT for Google is a browser extension that integrates ChatGPT responses directly into search engine results pages. When a user performs a search query, the extension sends the query to either the ChatGPT web interface or the OpenAI API and displays the response alongside the search results, enhancing the search experience with AI-generated answers.

This page provides an overview of the extension's architecture, components, and how they work together. For details about specific features, see [Features and Capabilities](#1.1).

## System Architecture

### High-Level Component Architecture

```mermaid
graph TD
    subgraph "User Interface"
        SearchPage["Search Engine Page"]
        ContentScript["content-script.js"]
        ChatGPTCard["ChatGPT Card Component"]
        Popup["popup.html/js"]
        Options["options.html/js"]
    end
    
    subgraph "Background Process"
        Background["background.js"]
        ProviderManager["Provider Manager"]
        ChatGPTProvider["ChatGPT Web Provider"]
        OpenAIProvider["OpenAI API Provider"]
    end
    
    subgraph "External Services"
        ChatGPTWeb["chat.openai.com"]
        OpenAIAPI["api.openai.com"]
    end
    
    subgraph "Configuration"
        TriggerMode["TriggerMode (Always/QuestionMark/Manual)"]
        Theme["Theme (Light/Dark/Auto)"]
        Language["Language Settings"]
        ProviderType["Provider Type (ChatGPT/GPT3)"]
    end
    
    SearchPage <--> ContentScript
    ContentScript <--> ChatGPTCard
    ContentScript <--> Background
    Popup <--> Background
    Options <--> Background
    
    Background <--> ProviderManager
    ProviderManager <--> ChatGPTProvider
    ProviderManager <--> OpenAIProvider
    
    ChatGPTProvider <--> ChatGPTWeb
    OpenAIProvider <--> OpenAIAPI
    
    TriggerMode --> ContentScript
    Theme --> ContentScript
    Language --> Background
    ProviderType --> ProviderManager
```

Sources: [src/manifest.json:15-17](), [src/manifest.json:25-237](), [README.md:15-16]()

The extension consists of several key components:

1. **Content Script (`content-script.js`)**: Injected into supported search engine pages to add the ChatGPT response UI
2. **Background Service (`background.js`)**: Handles communication with AI services and manages extension state
3. **Provider System**: Abstracts different ways of getting responses (ChatGPT web or OpenAI API)
4. **Configuration Options**: Customization settings for trigger modes, themes, language, and provider type

## User Flow

### Search Query and Response Flow

```mermaid
sequenceDiagram
    participant User
    participant SearchPage as "Search Engine Page"
    participant ContentScript as "content-script.js"
    participant Background as "background.js"
    participant Provider as "Provider Interface"
    
    User->>SearchPage: Makes search query
    ContentScript->>SearchPage: Injects ChatGPTCard
    
    alt TriggerMode.Always
        ContentScript->>Background: sendMessage({type: "SEARCH"})
    else TriggerMode.QuestionMark
        alt Query ends with "?"
            ContentScript->>Background: sendMessage({type: "SEARCH"})
        else No question mark
            ContentScript->>SearchPage: Display manual trigger
            User->>ContentScript: Clicks trigger
            ContentScript->>Background: sendMessage({type: "SEARCH"})
        end
    else TriggerMode.Manual
        ContentScript->>SearchPage: Display manual trigger
        User->>ContentScript: Clicks trigger
        ContentScript->>Background: sendMessage({type: "SEARCH"})
    end
    
    Background->>Provider: provider.generateAnswer(query)
    Provider-->>Background: Returns answer stream
    Background-->>ContentScript: Message chunks
    ContentScript-->>SearchPage: Updates ChatGPTCard
```

Sources: [src/manifest.json:25-237](), [README.md:30-41]()

When a user makes a search query:

1. The content script detects the query and injects the ChatGPT response UI
2. Depending on the trigger mode (Always, QuestionMark, or Manual), the query is either automatically sent to the background service or requires user action
3. The background service uses the selected provider to generate an answer
4. The answer is streamed back to the content script, which updates the UI in real-time

## Key Components

### Content Script System

The content script (`content-script.js`) is injected into search engine pages and is responsible for:

- Detecting search queries on supported search engines
- Adding the ChatGPT response UI to the page
- Handling user interactions based on trigger modes
- Communicating with the background service
- Rendering responses with Markdown support and code highlighting

The extension supports over 200 search engine domains, including:

| Engine Category | Examples |
|-----------------|----------|
| Google | google.com and country-specific domains (google.co.uk, google.de, etc.) |
| Bing | bing.com, cn.bing.com |
| DuckDuckGo | duckduckgo.com |
| Yahoo | search.yahoo.com, search.yahoo.co.jp |
| Brave | search.brave.com |
| Baidu | baidu.com |
| Yandex | yandex.com and regional variants |
| Others | kagi.com, searx.be, search.naver.com |

Sources: [src/manifest.json:25-237](), [src/manifest.v2.json:24-236](), [README.md:21-23]()

### Background Service

The background service (`background.js`) functions as the coordination layer between the user interface and the AI providers:

- Handles message passing between content scripts and providers
- Manages provider selection and configuration
- Processes queries and streams responses back to content scripts
- Submits user feedback when provided

Sources: [src/manifest.json:15-17](), [src/manifest.v2.json:14-16]()

### Provider System

```mermaid
graph TD
    subgraph "Provider System"
        Background["background.js"]
        ProviderInterface["Provider Interface"]
        ChatGPTWebProvider["ChatGPT Web Provider"]
        OpenAIProvider["OpenAI API Provider"]
    end
    
    subgraph "Message Handling"
        MessageHandler["Message Handler"]
        SearchMessage["SEARCH Message"]
        FeedbackMessage["FEEDBACK Message"]
    end
    
    subgraph "External APIs"
        ChatGPTEndpoint["chat.openai.com/api/auth/session"]
        OpenAIEndpoint["api.openai.com/v1/chat/completions"]
    end
    
    MessageHandler --> SearchMessage
    MessageHandler --> FeedbackMessage
    Background --> MessageHandler
    
    MessageHandler --> ProviderInterface
    ProviderInterface --> ChatGPTWebProvider
    ProviderInterface --> OpenAIProvider
    
    ChatGPTWebProvider --> ChatGPTEndpoint
    OpenAIProvider --> OpenAIEndpoint
```

Sources: [src/manifest.json:13](), [README.md:32-33]()

The provider system abstracts different ways of getting responses:

- **ChatGPT Web Provider**: Communicates with the ChatGPT web interface
- **OpenAI API Provider**: Uses the official OpenAI API with user-provided API keys

### User Interfaces

The extension provides several user interface components:

- **Popup UI (`popup.html/js`)**: Quick access to settings via the extension icon
- **Options Page (`options.html/js`)**: Detailed configuration interface for API keys, language preferences, and more
- **ChatGPT Card**: The UI component injected into search results that displays AI responses

Sources: [src/manifest.json:18-24](), [src/manifest.v2.json:17-23]()

## Cross-Browser Support

```mermaid
graph TD
    subgraph "Source Code"
        CommonCode["Common JS/CSS Code"]
    end
    
    subgraph "Manifests"
        ManifestV3["manifest.json (Chrome, V3)"]
        ManifestV2["manifest.v2.json (Firefox, V2)"]
    end
    
    subgraph "Browser Builds"
        ChromiumBuild["Chromium Build (Chrome/Edge/Brave)"]
        FirefoxBuild["Firefox Build"]
    end
    
    CommonCode --> ChromiumBuild
    CommonCode --> FirefoxBuild
    ManifestV3 --> ChromiumBuild
    ManifestV2 --> FirefoxBuild
```

Sources: [src/manifest.json:1-6](), [src/manifest.v2.json:1-6](), [README.md:17-19]()

The extension supports both Chromium-based browsers and Firefox through different manifest versions:

- Manifest V3 (`manifest.json`) for Chrome, Edge, and other Chromium-based browsers
- Manifest V2 (`manifest.v2.json`) for Firefox

This architecture enables the extension to provide a consistent experience across different browser platforms despite their different extension APIs.

## Features Overview

The extension offers several key features:

- **Multiple Search Engine Support**: Works with Google, Bing, DuckDuckGo, Brave Search, Yahoo, Baidu, Yandex, and others
- **AI Provider Options**: Use either the ChatGPT web interface or the OpenAI API
- **Markdown Rendering**: Format responses with proper Markdown display including code blocks
- **Code Highlighting**: Syntax highlighting for code examples in responses
- **Theme Options**: Light, dark, or auto-matching themes
- **Trigger Modes**: Configure when ChatGPT responses are generated (always, for questions only, or manually)
- **Language Support**: Multi-language interface
- **Feedback Mechanism**: Provide thumbs up/down feedback on responses

Sources: [README.md:30-41]()

## Related Pages

- For detailed information about features and capabilities, see [Features and Capabilities](#1.1)
- For details on the background service, see [Background Service](#2.1)
- For content script documentation, see [Content Script System](#2.2)
- For user interface components, see [User Interface Components](#2.3)
- For provider system information, see [Provider System](#3)
- For configuration options, see [User Configuration](#4)

---

# Page: Features and Capabilities

# Features and Capabilities

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [screenshots/brave.png](screenshots/brave.png)
- [src/config.ts](src/config.ts)
- [src/options/App.tsx](src/options/App.tsx)

</details>



This page provides a detailed overview of the ChatGPT for Google extension's features and capabilities. It covers supported search engines, response rendering options, user feedback mechanisms, and customization settings. For information about the underlying architecture that powers these features, see [Extension Architecture](#2).

## Supported Search Engines

The ChatGPT for Google extension works with most popular search engines, delivering a consistent experience across different platforms. When you perform a search on any of the supported search engines, the extension injects ChatGPT responses alongside the regular search results.

Currently supported search engines include:

| Search Engine | Support Status |
|---------------|----------------|
| Google        | ✓              |
| Bing          | ✓              |
| DuckDuckGo    | ✓              |
| Baidu         | ✓              |
| Brave         | ✓              |
| Yahoo         | ✓              |
| Naver         | ✓              |
| Yandex        | ✓              |
| Kagi          | ✓              |
| Searx         | ✓              |

Some search engines may require specific configuration:

- **Brave**: Requires disabling "Prevent sites from fingerprinting me based on my language preferences" in `brave://settings/shields`
- **Opera**: Requires enabling "Allow access to search page results" in the extension management page

Sources: [README.md:21-23](), [README.md:42-54]()

## Feature Architecture

The following diagram illustrates how different features are organized within the extension:

```mermaid
graph TD
    subgraph "User Interface Features"
        MD["Markdown Rendering"]
        CH["Code Highlighting"]
        DM["Dark Mode"]
        CP["Copy to Clipboard"]
        FB["Feedback Mechanism"]
    end

    subgraph "Customization Features"
        TM["Trigger Modes"]
        TH["Theme Options"]
        LG["Language Settings"]
    end

    subgraph "Provider Features"
        API["OpenAI API Support"]
        CGP["ChatGPT Plus Support"]
    end

    subgraph "Content Integration"
        SE["Search Engine Integration"]
        RR["Response Rendering"]
    end

    TM --> TM1["TriggerMode.Always"]
    TM --> TM2["TriggerMode.QuestionMark"]
    TM --> TM3["TriggerMode.Manually"]
    
    TH --> TH1["Theme.Auto"]
    TH --> TH2["Theme.Light"]
    TH --> TH3["Theme.Dark"]
    
    LG --> LG1["Language.Auto"]
    LG --> LG2["Language.English"]
    LG --> LG3["and 7 more options"]
    
    SE --> RR
    RR --> MD
    RR --> CH
    
    API --> CGP
    
    User["User"] --> TM
    User --> FB
    User --> CP
```

Sources: [README.md:29-41](), [src/config.ts:4-44]()

## Trigger Modes

The extension offers three different trigger modes that determine when ChatGPT queries are executed:

```mermaid
flowchart TD
    subgraph "Trigger Modes"
        direction LR
        TM["TriggerMode Enum"]
        TM --> TM1["TriggerMode.Always"]
        TM --> TM2["TriggerMode.QuestionMark"]
        TM --> TM3["TriggerMode.Manually"]
    end

    subgraph "User Flow"
        direction TB
        US["User Search"]
        US --> |"Always"| Q1["Query sent to ChatGPT"]
        US --> |"If ends with ?"| Q2["Query sent to ChatGPT"]
        US --> |"Manual click"| Q3["Query sent to ChatGPT"]
    end

    TM1 --> US
    TM2 -.-> |"Condition"| US
    TM3 -.-> |"User action"| US
    
    Q1 --> R["Response displayed"]
    Q2 --> R
    Q3 --> R
```

### Always Mode

In `TriggerMode.Always`, the extension automatically sends a query to ChatGPT every time you perform a search on a supported search engine. This provides immediate AI-powered insights for all your searches without any additional action required.

### Question Mark Mode

In `TriggerMode.QuestionMark`, the extension only triggers when your search query ends with a question mark (?). This is useful for users who only want AI assistance for explicit questions rather than all searches.

### Manual Mode

In `TriggerMode.Manually`, the extension only sends a query to ChatGPT when you explicitly request it by clicking a button. This gives you complete control over when to use the AI assistant.

Sources: [src/config.ts:4-20](), [src/options/App.tsx:90-102]()

## Response Rendering

The extension renders ChatGPT responses with enhanced formatting capabilities:

### Markdown Support

The extension supports Markdown rendering in ChatGPT responses, allowing for rich text formatting including:
- Headings
- Lists
- Bold and italic text
- Links
- Tables

### Code Highlighting

Code snippets in ChatGPT responses are automatically highlighted with proper syntax highlighting, making code examples more readable.

Sources: [README.md:34-35]()

## Provider System

The extension supports multiple AI providers through a flexible provider system:

```mermaid
graph TD
    subgraph "Provider Types"
        PT["ProviderType Enum"]
        PT --> PT1["ProviderType.ChatGPT"]
        PT --> PT2["ProviderType.GPT3"]
    end

    subgraph "Provider Configuration"
        PC["ProviderConfigs Interface"]
        PC --> P1["provider: ProviderType"]
        PC --> P2["configs: { ... }"]
        P2 --> GPT3Config["GPT3ProviderConfig"]
        GPT3Config --> Model["model: string"]
        GPT3Config --> APIKey["apiKey: string"]
    end

    subgraph "User Experience"
        UX1["Free ChatGPT Web Interface"]
        UX2["ChatGPT Plus Features"]
        UX3["Custom GPT Models via API"]
    end

    PT1 --> UX1
    PT1 --> UX2
    PT2 --> UX3
```

### ChatGPT Web Interface

The default provider uses the ChatGPT web interface, allowing users to access the service without an API key.

### OpenAI API Support

Users can configure the extension to use the OpenAI API directly by providing their API key. This enables access to different models and potentially faster response times.

### ChatGPT Plus Support

The extension works with ChatGPT Plus subscriptions, giving access to premium features when using the ChatGPT web interface provider.

Sources: [src/config.ts:58-95](), [src/options/App.tsx:133-136](), [README.md:32-33]()

## User Feedback Mechanism

The extension includes a feedback mechanism that allows users to provide thumbs up or thumbs down feedback on ChatGPT responses. This feedback is sent back to OpenAI to help improve the service.

Sources: [README.md:37]()

## Theme Options

The extension supports three theme options to match your preferred visual style:

```mermaid
graph LR
    subgraph "Theme Options"
        TH["Theme Enum"]
        TH --> TH1["Theme.Auto"]
        TH --> TH2["Theme.Light"]
        TH --> TH3["Theme.Dark"]
    end

    TH1 --> DS["detectSystemColorScheme()"]
    DS --> |"System prefers dark"| TH3
    DS --> |"System prefers light"| TH2
```

### Auto

Automatically detects and matches your system's color scheme preference.

### Light

Forces a light theme regardless of system settings.

### Dark

Forces a dark theme regardless of system settings.

Sources: [src/config.ts:22-26](), [src/options/App.tsx:106-114](), [README.md:36]()

## Language Settings

The extension supports multiple languages for ChatGPT responses:

| Language Option    | Description                           |
|--------------------|---------------------------------------|
| Language.Auto      | Auto-detect or use browser language   |
| Language.English   | Force English responses               |
| Language.Chinese   | Force Chinese responses               |
| Language.Spanish   | Force Spanish responses               |
| Language.French    | Force French responses                |
| Language.Korean    | Force Korean responses                |
| Language.Japanese  | Force Japanese responses              |
| Language.German    | Force German responses                |
| Language.Portuguese| Force Portuguese responses            |

The language setting affects the language used in ChatGPT responses. The "Auto" option is recommended for most users as it provides the most natural experience.

Sources: [src/config.ts:28-38](), [src/options/App.tsx:122-131](), [README.md:40]()

## Utility Features

### Copy to Clipboard

Users can easily copy ChatGPT responses to the clipboard with a single click, facilitating sharing or saving information.

### Browser Compatibility

The extension is designed to work across different browsers, with specific versions for Chromium-based browsers (Chrome, Edge, Brave, Opera) and Firefox.

## Feature Integration with Code Components

The following diagram shows how user-facing features map to the underlying code components:

```mermaid
graph TD
    subgraph "User Features"
        TM["Trigger Modes"]
        TH["Themes"]
        LG["Languages"]
        PR["Providers"]
    end

    subgraph "Configuration System"
        direction LR
        UC["UserConfig Interface"]
        UC --> triggerMode["triggerMode: TriggerMode"]
        UC --> theme["theme: Theme"]
        UC --> language["language: Language"]
        
        PC["ProviderConfigs Interface"]
        PC --> provider["provider: ProviderType"]
        PC --> configs["configs: { ... }"]
    end

    subgraph "Storage System"
        BS["Browser.storage.local"]
        GUC["getUserConfig()"]
        UUC["updateUserConfig()"]
        GPC["getProviderConfigs()"]
        SPC["saveProviderConfigs()"]
    end

    TM --> triggerMode
    TH --> theme
    LG --> language
    PR --> provider
    
    UC --> GUC
    UC --> UUC
    PC --> GPC
    PC --> SPC
    
    GUC --> BS
    UUC --> BS
    GPC --> BS
    SPC --> BS
```

This diagram illustrates how the user-facing features (Trigger Modes, Themes, Languages, and Providers) map to their corresponding configuration interfaces and storage functions in the codebase.

Sources: [src/config.ts:40-95]()

## Cross-Browser Support

The extension works on all major browsers with specific adaptations for each:

| Browser | Support Notes                                     |
|---------|--------------------------------------------------|
| Chrome  | Fully supported                                   |
| Firefox | Supported with Firefox-specific manifest          |
| Brave   | Requires specific shield settings                 |
| Opera   | Requires specific permission settings             |
| Edge    | Supported (Chromium-based)                        |

Sources: [README.md:17-19](), [README.md:42-54]()

---

# Page: Extension Architecture

# Extension Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/background/index.ts](src/background/index.ts)
- [src/manifest.json](src/manifest.json)
- [src/manifest.v2.json](src/manifest.v2.json)

</details>



This document provides a comprehensive overview of the ChatGPT for Google extension's architecture, explaining how the various components work together to integrate AI-powered responses into search engine results. This page focuses on the high-level structure and component interactions, serving as a foundation for understanding the system's organization.

For specific details about the background service implementation, see [Background Service](#2.1); for content script specifics, see [Content Script System](#2.2); and for user interface components, see [User Interface Components](#2.3).

## Core Architecture Overview

The extension follows a standard browser extension architecture with specialized components that work together to deliver AI-powered responses alongside search results.

### Extension Components Diagram

```mermaid
graph TD
    subgraph "Extension Components"
        Manifest["Manifest Files"]
        
        subgraph "Core Systems"
            Background["Background Service Worker"]
            ContentScript["Content Scripts"]
            ProviderSystem["Provider System"]
        end
        
        subgraph "User Interface"
            Popup["Popup UI"]
            Options["Options Page"]
        end
        
        subgraph "Configuration"
            UserConfig["User Configuration"]
        end
    end
    
    subgraph "External Systems"
        OpenAI["OpenAI Services"]
        SearchEngines["Search Engines"]
    end
    
    Manifest --> Background
    Manifest --> ContentScript
    Manifest --> Popup
    Manifest --> Options
    
    Background <--> ProviderSystem
    ProviderSystem <--> OpenAI
    Background <--> UserConfig
    
    ContentScript <--> SearchEngines
    ContentScript <--> Background
    
    Popup <--> Background
    Options <--> UserConfig
```

Sources: [src/manifest.json](), [src/manifest.v2.json](), [src/background/index.ts]()

## Manifest Structure

The extension uses two different manifest files to maintain cross-browser compatibility:

- **manifest.json**: Manifest V3 for Chrome and other Chromium-based browsers
- **manifest.v2.json**: Manifest V2 for Firefox compatibility

Both manifest files define the extension's core structure including:
- Basic metadata (name, description, version)
- Required permissions (`storage` and OpenAI API access)
- Background service worker/script
- Content scripts and their target pages (search engines)
- User interface components (popup and options pages)

Key differences between the two manifest versions:

| Feature | Manifest V3 (Chrome) | Manifest V2 (Firefox) |
|---------|----------------------|------------------------|
| Background | `"service_worker": "background.js"` | `"scripts": ["background.js"]` |
| Browser action | `"action"` property | `"browser_action"` property |
| Permissions | Separated permissions and host permissions | All permissions in one array |

Sources: [src/manifest.json](), [src/manifest.v2.json]()

## Component Interaction Flow

The following diagram illustrates the typical flow of data and control between components when a user performs a search:

```mermaid
sequenceDiagram
    participant User
    participant SearchPage as "Search Engine Page"
    participant ContentScript as "Content Script"
    participant Background as "Background Service"
    participant Provider as "AI Provider"
    
    User->>SearchPage: Performs search query
    SearchPage->>ContentScript: Activates injected content script
    
    alt Trigger Mode (Auto/Question/Manual)
        ContentScript->>ContentScript: Determines if query needs AI response
        ContentScript->>Background: Opens port & sends query
        Background->>Background: Initializes appropriate provider
        Background->>Provider: Sends query to AI service
        Provider-->>Background: Streams response chunks
        Background-->>ContentScript: Forwards response chunks
        ContentScript-->>SearchPage: Updates UI with response
    end
    
    opt User Feedback
        User->>ContentScript: Provides thumbs up/down
        ContentScript->>Background: Sends feedback message
        Background->>Provider: Submits feedback
    end
```

Sources: [src/background/index.ts:7-38]()

## Background Service

The background service acts as the central coordinator of the extension, managing the communication between the content scripts and the AI providers. It is implemented in `background.js` (compiled from TypeScript) and has the following responsibilities:

1. Listening for connection requests from content scripts
2. Initializing the appropriate AI provider based on user configuration
3. Handling message passing and response streaming
4. Processing user feedback and other extension operations

### Background Service Structure

```mermaid
classDiagram
    class BackgroundService {
        +onConnect(port)
        +onMessage(message)
        +onInstalled(details)
        +generateAnswers(port, question)
    }
    
    class Provider {
        <<interface>>
        +generateAnswer(options)
    }
    
    class ChatGPTProvider {
        -token: string
        +generateAnswer(options)
    }
    
    class OpenAIProvider {
        -apiKey: string
        -model: string
        +generateAnswer(options)
    }
    
    BackgroundService --> Provider: uses
    Provider <|-- ChatGPTProvider: implements
    Provider <|-- OpenAIProvider: implements
```

Sources: [src/background/index.ts]()

## Content Script System

The content script is responsible for integrating the AI responses into search engine pages. It is injected into search results pages based on the URL patterns defined in the manifest files, which include a wide range of domains for Google and other search engines.

### Content Script Responsibilities

1. Detecting when a search is performed
2. Extracting the search query
3. Determining if an AI response should be requested (based on trigger mode)
4. Establishing communication with the background service
5. Rendering AI responses alongside search results
6. Handling user interactions and feedback

The content script is injected into multiple search engines, including:
- Google (across many country-specific domains)
- Bing
- Yahoo
- DuckDuckGo
- Baidu
- Yandex
- And many others

Sources: [src/manifest.json:25-237](), [src/manifest.v2.json:24-236]()

## Cross-Browser Compatibility

The extension achieves cross-browser compatibility through several mechanisms:

```mermaid
graph TD
    subgraph "Cross-Browser Compatibility"
        WebExtPolyfill["WebExtension Polyfill"]
        ManifestV3["manifest.json (V3)"]
        ManifestV2["manifest.v2.json (V2)"]
        BuildSystem["Browser-Specific Build Process"]
    end
    
    WebExtPolyfill --> ChromiumAPI["Chromium Extension API"]
    WebExtPolyfill --> FirefoxAPI["Firefox Extension API"]
    
    ManifestV3 --> ChromiumBuild["Chromium Build"]
    ManifestV2 --> FirefoxBuild["Firefox Build"]
    
    BuildSystem --> ChromiumBuild
    BuildSystem --> FirefoxBuild
```

Sources: [src/manifest.json](), [src/manifest.v2.json](), [src/background/index.ts:1]()

Key cross-browser compatibility features:
1. Using WebExtension polyfill (`import Browser from 'webextension-polyfill'`)
2. Maintaining separate manifest files for different browser platforms
3. Using browser-specific build processes

## Configuration and State Management

The extension manages configuration through the browser's storage API, which it accesses via the `storage` permission. This allows settings to persist between browser sessions.

Key configuration categories include:
1. **Provider Settings**: Choice between ChatGPT web interface or OpenAI API
2. **Trigger Mode**: When to automatically request AI responses (Always, QuestionMark, Manual)
3. **Theme Settings**: UI appearance preferences
4. **Language Settings**: Localization options

The background service retrieves this configuration when needed to determine which provider to initialize and how to process requests.

Sources: [src/background/index.ts:8-19]()

## Summary

The ChatGPT for Google extension is built on a modular architecture with clear separation of concerns:
- The **background service** manages provider communication and coordination
- **Content scripts** handle search page integration and UI rendering
- The **provider system** abstracts different AI services
- **User interfaces** provide configuration and interaction capabilities

This architecture enables the extension to provide seamless integration of AI responses into search results while maintaining flexibility, cross-browser compatibility, and extensibility.

Sources: [src/manifest.json](), [src/manifest.v2.json](), [src/background/index.ts]()

---

# Page: Background Service

# Background Service

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/background/index.ts](src/background/index.ts)
- [src/manifest.json](src/manifest.json)

</details>



The Background Service is a critical component of the ChatGPT for Google extension that manages communication between the user interface (content scripts and popup) and AI providers (ChatGPT and OpenAI API). It runs as a service worker in the background of the browser, handling requests, coordinating responses, and managing the connection to OpenAI services.

For information about how the Content Script system interacts with the Background Service, see [Content Script System](#2.2).

## Architecture Overview

The Background Service operates as a service worker defined in the extension's manifest file and implemented in the background directory. It serves as a central coordinator between the user-facing elements and the AI provider backends.

```mermaid
graph TD
    subgraph "Extension Components"
        ContentScript["Content Script\n(search page integration)"]
        Popup["Popup UI\n(user configuration)"]
        OptionsPage["Options Page\n(extension settings)"]
    end

    subgraph "Background Service"
        ServiceWorker["Service Worker\n(background.js)"]
        MessageHandler["Message Handler\n(Browser.runtime events)"]
        ProviderManager["Provider Manager\n(provider selection)"]
    end

    subgraph "Providers"
        ChatGPTProvider["ChatGPT Provider\n(web interface)"]
        OpenAIProvider["OpenAI API Provider\n(API access)"]
    end

    ContentScript <--> ServiceWorker
    Popup <--> ServiceWorker
    OptionsPage <--> ServiceWorker

    ServiceWorker --> MessageHandler
    MessageHandler --> ProviderManager
    ProviderManager --> ChatGPTProvider
    ProviderManager --> OpenAIProvider

    ChatGPTProvider --> OpenAI["OpenAI ChatGPT\nWeb Services"]
    OpenAIProvider --> OpenAIAPI["OpenAI API\nEndpoints"]
```

**Architecture Diagram: Background Service in the Extension Ecosystem**

Sources: [src/manifest.json:15-17](), [src/background/index.ts:1-67]()

## Core Components and Functionality

The Background Service consists of several key functional components that work together to process requests and deliver AI-generated answers.

### Provider Management

The Background Service dynamically selects and initializes the appropriate AI provider based on user configuration:

```mermaid
flowchart TD
    Start["Generate Answers Request"] --> GetConfig["Get Provider Configs"]
    GetConfig --> ProviderCheck{"Which Provider?"}
    ProviderCheck -->|"ChatGPT"| GetToken["Get ChatGPT Access Token"]
    GetToken --> InitChatGPT["Initialize ChatGPT Provider"]
    ProviderCheck -->|"GPT3 (OpenAI API)"| GetAPIKey["Get API Key and Model"]
    GetAPIKey --> InitOpenAI["Initialize OpenAI Provider"]
    InitChatGPT --> Generate["Generate Answer"]
    InitOpenAI --> Generate
    Generate --> Stream["Stream Response to Requester"]
```

**Provider Selection and Answer Generation Flow**

Sources: [src/background/index.ts:7-38]()

### Message Handling System

The Background Service implements a comprehensive message handling system through browser extension APIs:

1. **Long-lived connections** (`runtime.onConnect`) for streaming answer generation
2. **One-time messages** (`runtime.onMessage`) for actions like feedback and opening pages
3. **Installation handling** to open the options page on initial installation

The service uses port-based communication to maintain streaming connections with the content script, enabling real-time updates as answers are generated.

Sources: [src/background/index.ts:40-67]()

## Communication Flow

The Background Service follows a specific communication pattern when generating answers:

```mermaid
sequenceDiagram
    participant CS as "Content Script"
    participant BS as "Background Service"
    participant P as "Provider (ChatGPT/OpenAI)"
    
    CS->>BS: Connect (creates port)
    CS->>BS: Send message with question
    BS->>BS: Select appropriate provider
    BS->>P: Request answer generation
    activate P
    P-->>BS: Stream response chunks
    BS-->>CS: Forward response chunks via port
    P-->>BS: Send completion signal
    deactivate P
    BS-->>CS: Send DONE event
    CS->>BS: Disconnect (port closes)
    BS->>BS: Clean up resources
```

**Sequential Communication Flow for Answer Generation**

Sources: [src/background/index.ts:7-38](), [src/background/index.ts:40-50]()

## Message Types and Event Handling

The Background Service handles several types of messages and events:

| Message Type | Description | Handler |
|-------------|-------------|---------|
| Question (via port) | Request to generate an answer to a question | `generateAnswers` function |
| `FEEDBACK` | User feedback (thumbs up/down) for a response | Sent to ChatGPT via `sendMessageFeedback` |
| `OPEN_OPTIONS_PAGE` | Request to open the extension options page | Opens options using browser API |
| `GET_ACCESS_TOKEN` | Request to retrieve the ChatGPT access token | Returns token from `getChatGPTAccessToken` |
| `onInstalled` | Browser event when extension is installed | Opens options page on first install |

Sources: [src/background/index.ts:40-67]()

## Error Handling

The Background Service implements error handling to ensure robustness:

1. All answer generation is wrapped in try-catch blocks
2. Errors are logged to the console and communicated back to the requesting component
3. Aborts and cleanup are handled when connections are disconnected unexpectedly

```mermaid
flowchart TD
    Start["Generate Answer Request"] --> TryCatch["Try-Catch Block"]
    TryCatch -->|"Try"| Process["Process Request"]
    Process --> Success["Return Results"]
    TryCatch -->|"Catch"| LogError["Log Error to Console"]
    LogError --> SendError["Send Error Message to Port"]
    
    subgraph "Abort Handling"
        Connect["Port Connection"] --> CreateController["Create AbortController"]
        PortDisconnect["Port Disconnection"] --> AbortRequest["Abort Request"]
        AbortRequest --> Cleanup["Run Provider Cleanup"]
    end
```

**Error and Abort Handling Flow**

Sources: [src/background/index.ts:21-25](), [src/background/index.ts:43-49]()

## Provider Interface

The Background Service interacts with AI providers through a common interface. Each provider must implement a `generateAnswer` method that accepts:

- A prompt (the user's question)
- A signal for aborting the request
- An event callback for streaming the response

The provider returns a cleanup function that is called when the connection is closed or aborted.

Sources: [src/background/index.ts:27-37]()

## Integration with Extension Components

The Background Service is defined in the extension manifest as a service worker, which gives it specific capabilities and lifecycle management:

```json
"background": {
  "service_worker": "background.js"
}
```

This allows it to:
- Run independently of any open extension UI
- Stay alive only when needed and be restarted by the browser when required
- Receive and process messages even when the extension UI is not open

Sources: [src/manifest.json:15-17]()

## Cross-Browser Compatibility

The Background Service uses the WebExtension polyfill (`webextension-polyfill`) to ensure consistent behavior across different browsers, abstracting away browser-specific implementation details for the extension APIs.

Sources: [src/background/index.ts:1]()

---

# Page: Content Script System

# Content Script System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/content-script/ChatGPTCard.tsx](src/content-script/ChatGPTCard.tsx)
- [src/content-script/ChatGPTFeedback.tsx](src/content-script/ChatGPTFeedback.tsx)
- [src/content-script/ChatGPTQuery.tsx](src/content-script/ChatGPTQuery.tsx)
- [src/content-script/styles.scss](src/content-script/styles.scss)
- [src/content-script/utils.ts](src/content-script/utils.ts)

</details>



The Content Script System is responsible for injecting ChatGPT functionality into search engine results pages. It renders the ChatGPT interface alongside search results, handles queries to the AI service through the Background Service ([Background Service](#2.1)), and presents responses to users. This document explains how the content script detects search queries, communicates with the background service, and renders ChatGPT responses.

## System Overview

The Content Script System consists of several React components that work together to provide a seamless integration of ChatGPT responses alongside search engine results.

```mermaid
graph TD
    subgraph "Content Script System Architecture"
        ContentScript["content-script.js"]
        StylesCSS["styles.scss"]
        
        subgraph "React Components"
            ChatGPTCard["ChatGPTCard"]
            ChatGPTQuery["ChatGPTQuery"]
            ChatGPTFeedback["ChatGPTFeedback"]
        end
        
        subgraph "Utilities"
            Utils["utils.ts"]
        end
    end
    
    ContentScript --> StylesCSS
    ContentScript --> ChatGPTCard
    ChatGPTCard --> ChatGPTQuery
    ChatGPTQuery --> ChatGPTFeedback
    ChatGPTCard --> Utils
    ChatGPTQuery --> Utils
```

Sources: [src/content-script/ChatGPTCard.tsx](), [src/content-script/ChatGPTQuery.tsx](), [src/content-script/ChatGPTFeedback.tsx](), [src/content-script/styles.scss]()

## Component Hierarchy and Responsibilities

### ChatGPTCard

`ChatGPTCard` is the top-level component that determines when to trigger a ChatGPT query based on the user's configured trigger mode:

- **Always Mode**: ChatGPT is queried automatically for every search
- **Question Mark Mode**: ChatGPT is only queried when the search ends with a question mark
- **Manual Mode**: ChatGPT is only queried when the user explicitly clicks a trigger button

```mermaid
graph TD
    subgraph "ChatGPTCard Component Logic"
        Check["Check TriggerMode"]
        
        Always["TriggerMode.Always"]
        QMark["TriggerMode.QuestionMark"]
        Manual["TriggerMode.Manual"]
        
        EndsWithQ["endsWithQuestionMark()"]
        ShowQuery["Render ChatGPTQuery"]
        ShowPrompt["Show prompt message"]
        ShowButton["Show trigger button"]
    end
    
    Check --> Always
    Check --> QMark
    Check --> Manual
    
    Always --> ShowQuery
    
    QMark --> EndsWithQ
    EndsWithQ -- "true" --> ShowQuery
    EndsWithQ -- "false" --> ShowPrompt
    
    Manual --> ShowButton
    ShowButton -- "User clicks" --> ShowQuery
```

Sources: [src/content-script/ChatGPTCard.tsx](), [src/content-script/utils.ts:14-21]()

### ChatGPTQuery

`ChatGPTQuery` manages the communication with the background service and handles the display of responses and errors:

1. Establishes a connection with the background service
2. Sends the query to the background service
3. Receives and displays the streaming response
4. Handles various error conditions
5. Shows a loading state while waiting for a response

```mermaid
sequenceDiagram
    participant CGPTQuery as "ChatGPTQuery"
    participant Browser as "Browser.runtime"
    participant Background as "Background Service"
    
    CGPTQuery->>Browser: Browser.runtime.connect()
    CGPTQuery->>Browser: port.postMessage({question})
    Browser->>Background: Forward question
    
    loop Streaming Response
        Background-->>Browser: msg.text (answer chunks)
        Browser-->>CGPTQuery: listener(msg)
        CGPTQuery->>CGPTQuery: setAnswer(msg), setStatus('success')
    end
    
    Background-->>Browser: msg.event='DONE'
    Browser-->>CGPTQuery: listener(msg)
    CGPTQuery->>CGPTQuery: setDone(true)
    
    alt Error conditions
        Background-->>Browser: msg.error
        Browser-->>CGPTQuery: listener(msg)
        CGPTQuery->>CGPTQuery: setError(msg.error), setStatus('error')
    end
```

Sources: [src/content-script/ChatGPTQuery.tsx:27-50]()

### ChatGPTFeedback

`ChatGPTFeedback` handles user feedback interactions and copying functionality:

1. Renders thumbs up/down buttons for feedback
2. Sends feedback data to the background service
3. Provides functionality to copy responses to the clipboard

```mermaid
graph TD
    subgraph "ChatGPTFeedback Component"
        ThumbsUp["ThumbsUp Button"]
        ThumbsDown["ThumbsDown Button"]
        Copy["Copy Button"]
        
        SendFeedback["Send FEEDBACK message"]
        CopyText["navigator.clipboard.writeText()"]
    end
    
    ThumbsUp -- "onClick" --> SendFeedback
    ThumbsDown -- "onClick" --> SendFeedback
    Copy -- "onClick" --> CopyText
    
    SendFeedback --> BrowserMessage["Browser.runtime.sendMessage()"]
    CopyText -- "Success" --> ShowCheckIcon["Show CheckIcon"]
```

Sources: [src/content-script/ChatGPTFeedback.tsx]()

## Error Handling

The content script system implements robust error handling for various scenarios:

| Error Type | Handling Approach | UI Feedback |
|------------|-------------------|-------------|
| UNAUTHORIZED | Prompt user to login at chat.openai.com | Link to ChatGPT login |
| CLOUDFLARE | Prompt user to pass Cloudflare check | Link to ChatGPT website |
| Other errors | Display the error message to the user | Show detailed error text |

For Brave browser users, special troubleshooting instructions are provided when authorization issues persist.

Sources: [src/content-script/ChatGPTQuery.tsx:113-150]()

## Styling System

The content script uses SCSS for styling the ChatGPT interface with support for both light and dark themes:

```mermaid
graph TD
    subgraph "Styling Structure"
        StylesScss["styles.scss"]
        LightScss["light.scss"]
        DarkScss["dark.scss"]
        
        Container["chat-gpt-container"]
        Card["chat-gpt-card"]
        Header["gpt-header"]
        Markdown["markdown-body gpt-markdown"]
        Feedback["gpt-feedback"]
    end
    
    StylesScss --> LightScss
    StylesScss --> DarkScss
    StylesScss --> Container
    Container --> Card
    Container --> Header
    Container --> Markdown
    Container --> Feedback
```

Key styling features:
- Responsive design that adapts to different search engines
- Markdown rendering for formatted responses
- Syntax highlighting for code blocks
- Support for RTL languages with `dir="auto"` attribute

Sources: [src/content-script/styles.scss]()

## Communication with Background Service

The content script communicates with the background service using the browser's messaging API:

1. **Query Initialization**:
   - Establishes a connection with `Browser.runtime.connect()`
   - Sends the question with `port.postMessage({ question })`

2. **Response Handling**:
   - Listens for messages with `port.onMessage.addListener()`
   - Processes different message types:
     - Answer text: `msg.text`
     - Errors: `msg.error`
     - Completion signals: `msg.event === 'DONE'`

3. **Feedback Submission**:
   - Sends feedback using `Browser.runtime.sendMessage()`
   - Includes conversation ID, message ID, and rating

Sources: [src/content-script/ChatGPTQuery.tsx:27-50](), [src/content-script/ChatGPTFeedback.tsx:16-46]()

## Internationalization Support

The content script includes support for international users:

1. **Question Mark Detection**: Recognizes question marks from various scripts:
   - ASCII (`?`)
   - Chinese/Japanese (`？`)
   - Arabic (`؟` and `⸮`)

2. **Text Direction**: Uses `dir="auto"` attribute to support right-to-left languages

Sources: [src/content-script/utils.ts:14-21](), [src/content-script/ChatGPTQuery.tsx:82]()

## User Engagement Features

The content script includes features to enhance user engagement:

1. **Rating Tip**: After showing multiple successful responses, users are prompted to rate the extension on the Chrome Web Store
2. **Retry Logic**: When authorization errors occur, the query will be retried when the window regains focus

Sources: [src/content-script/ChatGPTQuery.tsx:52-68](), [src/content-script/ChatGPTQuery.tsx:97-108](), [src/content-script/utils.ts:27-34]()

## Content Integration Flow

The complete flow of the content script system from initialization to response presentation:

```mermaid
sequenceDiagram
    participant User
    participant SearchPage as "Search Page"
    participant Card as "ChatGPTCard"
    participant Query as "ChatGPTQuery"
    participant Background as "Background Service"
    participant AI as "AI Provider"
    
    User->>SearchPage: Performs search
    SearchPage->>Card: Initialize (with query & triggerMode)
    
    alt TriggerMode.Always
        Card->>Query: Initialize with question
    else TriggerMode.QuestionMark
        Card->>Card: Check endsWithQuestionMark()
        alt Ends with question mark
            Card->>Query: Initialize with question
        else No question mark
            Card->>SearchPage: Show instruction message
        end
    else TriggerMode.Manual
        Card->>SearchPage: Show trigger button
        User->>SearchPage: Clicks trigger button
        SearchPage->>Card: Handle click event
        Card->>Query: Initialize with question
    end
    
    Query->>Background: Connect and send question
    Background->>AI: Request answer
    
    loop Streaming Response
        AI-->>Background: Stream response chunks
        Background-->>Query: Forward response chunks
        Query-->>SearchPage: Update UI with chunks
    end
    
    Background-->>Query: Signal completion (DONE)
    Query-->>SearchPage: Complete UI update
    
    opt User Provides Feedback
        User->>SearchPage: Clicks feedback button
        SearchPage->>Background: Send feedback data
    end
```

Sources: [src/content-script/ChatGPTCard.tsx](), [src/content-script/ChatGPTQuery.tsx](), [src/content-script/ChatGPTFeedback.tsx]()

## Summary

The Content Script System is a core component of the ChatGPT for Google extension that intelligently integrates AI-powered responses into search results pages. It uses a modular React component structure to handle different trigger modes, manages communication with the background service, and presents responses in a visually consistent format alongside search results. The system includes robust error handling and internationalization support to ensure a seamless user experience across different browsers and locales.

---

# Page: User Interface Components

# User Interface Components

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/base.css](src/base.css)
- [src/config.ts](src/config.ts)
- [src/global.d.ts](src/global.d.ts)
- [src/options/App.tsx](src/options/App.tsx)
- [src/options/ProviderSelect.tsx](src/options/ProviderSelect.tsx)
- [src/popup/App.tsx](src/popup/App.tsx)
- [src/popup/index.html](src/popup/index.html)
- [tailwind.config.cjs](tailwind.config.cjs)

</details>



This page documents the user interface components that allow users to interact with and configure the ChatGPT for Google extension. These components include the popup interface and the options page. For information about how the content script injects ChatGPT responses into search pages, see [Content Script System](#2.2).

## Overview

The ChatGPT for Google extension provides two primary user interfaces:

1. **Popup Interface**: A compact interface that appears when users click the extension icon in the browser toolbar
2. **Options Page**: A full-page interface for configuring extension settings

Both interfaces are built using React/Preact with Geist UI components and styled with Tailwind CSS.

```mermaid
graph TD
    subgraph "User Interface Components"
        PopupUI["Popup UI\n(popup/App.tsx)"]
        OptionsPage["Options Page\n(options/App.tsx)"]
    end
    
    subgraph "Configuration"
        UserConfig["User Configuration\n(TriggerMode, Theme, Language)"]
        ProviderConfig["Provider Configurations\n(ChatGPT, OpenAI API)"]
    end
    
    subgraph "Background Service"
        MessageHandler["Message Handler"]
    end
    
    PopupUI -- "Opens via browser icon" --> Browser["Browser Extension Icon"]
    PopupUI -- "Sends messages" --> MessageHandler
    OptionsPage -- "Reads/Updates" --> UserConfig
    OptionsPage -- "Reads/Updates" --> ProviderConfig
    Browser -- "Opens options page" --> OptionsPage
    PopupUI -- "Opens options page" --> OptionsPage
```

Sources: [src/popup/App.tsx:21-23](), [src/options/App.tsx:6-11](), [src/config.ts:48-56]()

## Popup Interface

The popup interface provides quick access to ChatGPT functionality and status information.

### Structure and Components

```mermaid
classDiagram
    class App {
        +render()
    }
    
    class AccessTokenQuery {
        +isLoading: boolean
        +data: string
    }
    
    class HideShortcutsTipQuery {
        +isLoading: boolean
        +data: boolean
    }
    
    App --> AccessTokenQuery: Uses
    App --> HideShortcutsTipQuery: Uses
    
    note for App "Main component that renders\nthe popup interface"
    note for AccessTokenQuery "SWR query to check if\nuser is logged in to ChatGPT"
    note for HideShortcutsTipQuery "SWR query to check if\nshortcuts tip should be hidden"
```

The popup interface consists of:

1. **Header**: Shows the extension logo, name, and a settings icon
2. **Shortcuts Tip** (Chrome only): Optional tip for setting up keyboard shortcuts
3. **Content Area**: Shows one of three states:
   - Loading indicator (when checking login status)
   - ChatGPT iframe (when user is logged in)
   - Login prompt (when user is not logged in)

Sources: [src/popup/App.tsx:10-73](), [src/popup/index.html:1-17]()

### Popup Dimensions and Styling

The popup has fixed dimensions defined in the HTML template:

```
Width: 400px
Height: 600px
```

When opened, the popup displays an iframe loading the ChatGPT interface if the user is already logged in, or prompts the user to log in at chat.openai.com if they are not.

Sources: [src/popup/index.html:4-9](), [src/popup/App.tsx:57-69]()

### User Interaction Flow

```mermaid
sequenceDiagram
    actor User
    participant Browser as "Browser"
    participant Popup as "Popup UI"
    participant Background as "Background Service"
    participant ChatGPT as "chat.openai.com"
    
    User->>Browser: Clicks extension icon
    Browser->>Popup: Opens popup
    Popup->>Background: Requests access token (GET_ACCESS_TOKEN)
    
    alt User is logged in
        Background-->>Popup: Returns valid access token
        Popup->>ChatGPT: Loads ChatGPT iframe
    else User is not logged in
        Background-->>Popup: Returns no access token
        Popup-->>User: Shows login prompt
        User->>ChatGPT: Navigates to chat.openai.com
    end
    
    User->>Popup: Clicks settings icon
    Popup->>Background: Sends message (OPEN_OPTIONS_PAGE)
    Background->>Browser: Opens options page
```

Sources: [src/popup/App.tsx:11-23](), [src/popup/App.tsx:49-70]()

## Options Page

The options page allows users to configure various extension settings including trigger mode, theme, language, and AI provider.

### Component Structure

```mermaid
graph TD
    subgraph "Options Page"
        App["App Component"]
        OptionsPage["OptionsPage Component"]
        ProviderSelect["ProviderSelect Component"]
        ConfigPanel["ConfigPanel Component"]
    end
    
    App -- "Manages theme state" --> OptionsPage
    OptionsPage -- "Includes" --> ProviderSelect
    ProviderSelect -- "Renders" --> ConfigPanel
    
    App -- "Reads/updates" --> UserConfig["User Configuration\n(Browser.storage.local)"]
    OptionsPage -- "Reads/updates" --> UserConfig
    ProviderSelect -- "Reads/updates" --> ProviderConfig["Provider Configuration\n(Browser.storage.local)"]
    ConfigPanel -- "Updates" --> ProviderConfig
```

Sources: [src/options/App.tsx:151-173](), [src/options/App.tsx:17-149](), [src/options/ProviderSelect.tsx:90-101]()

### Options Page Sections

The options page is organized into several sections:

1. **Navigation Bar**: Contains the extension logo, version number, and external links
2. **Trigger Mode**: Radio group for selecting when ChatGPT is queried
3. **Theme**: Radio group for selecting the UI theme (Auto, Light, Dark)
4. **Language**: Dropdown for selecting the language used in ChatGPT responses
5. **AI Provider**: Tabs for selecting and configuring the AI provider
6. **Misc**: Additional miscellaneous settings

Sources: [src/options/App.tsx:55-148]()

### User Configuration Options

| Setting | Options | Description |
|---------|---------|-------------|
| Trigger Mode | Always, Question Mark, Manually | Controls when ChatGPT is queried during searches |
| Theme | Auto, Light, Dark | Controls the UI appearance |
| Language | Auto, English, Chinese, Spanish, French, Korean, Japanese, German, Portuguese | The language used in ChatGPT responses |
| AI Provider | ChatGPT webapp, OpenAI API | The AI service to use for generating responses |

Sources: [src/config.ts:4-38](), [src/options/App.tsx:90-102](), [src/options/App.tsx:106-114](), [src/options/App.tsx:122-132]()

### Provider Configuration

The ProviderSelect component allows users to choose between different AI providers:

1. **ChatGPT webapp**: Uses the free ChatGPT service, potentially less stable
2. **OpenAI API**: Official API with more stability, requires API key and incurs usage charges

For the OpenAI API option, users must provide:
- API Key
- Model selection (from available models)

```mermaid
stateDiagram-v2
    [*] --> LoadProviderData
    LoadProviderData --> DisplayConfigPanel
    
    state DisplayConfigPanel {
        [*] --> ChatGPTTab
        ChatGPTTab --> OpenAITab: User switches tab
        OpenAITab --> ChatGPTTab: User switches tab
        
        state OpenAITab {
            [*] --> InputAPIKey
            InputAPIKey --> SelectModel
            SelectModel --> SaveConfig
        }
        
        state ChatGPTTab {
            [*] --> SaveConfig
        }
    }
    
    DisplayConfigPanel --> SaveChanges: User clicks Save
    SaveChanges --> [*]
```

Sources: [src/options/ProviderSelect.tsx:17-88](), [src/options/ProviderSelect.tsx:90-101]()

## Theme System

The extension supports three theme modes:

1. **Auto**: Automatically detects the system color scheme
2. **Light**: Forces light theme
3. **Dark**: Forces dark theme

```mermaid
flowchart TD
    subgraph "Theme System"
        ThemeConfig["Theme Configuration\n(Browser.storage.local)"]
        ThemeLogic["Theme Logic\n(App Component)"]
        DetectSystem["System Detection\n(detectSystemColorScheme)"]
        GeistProvider["GeistProvider\n(Geist UI Component)"]
    end
    
    ThemeConfig -- "Loads initial theme" --> ThemeLogic
    ThemeLogic -- "If Auto theme" --> DetectSystem
    DetectSystem -- "Returns Light/Dark" --> ThemeLogic
    ThemeLogic -- "Sets themeType prop" --> GeistProvider
    GeistProvider -- "Applies theme to" --> UI["UI Components"]
```

The theme system works by:

1. Loading the user's theme preference from browser storage
2. If set to "Auto", detecting the system color scheme
3. Applying the theme through Geist UI's `GeistProvider` component
4. Persisting theme changes to browser storage when updated

Sources: [src/options/App.tsx:151-170](), [src/config.ts:22-26]()

## UI Libraries and Styling

The extension uses several UI libraries and styling approaches:

1. **React/Preact**: For component-based UI development
2. **Geist UI**: Provides pre-styled components like Button, Input, Select, etc.
3. **Tailwind CSS**: Used for custom styling and layout
4. **SWR**: For data fetching and state management

These libraries are integrated across the UI components to provide a consistent user experience.

```mermaid
graph TD
    subgraph "UI Technology Stack"
        React["React/Preact"]
        GeistUI["Geist UI Components"]
        TailwindCSS["Tailwind CSS"]
        SWR["SWR Data Fetching"]
    end
    
    React -- "Foundation for" --> Components["UI Components"]
    GeistUI -- "Provides" --> UIElements["Pre-styled Elements"]
    TailwindCSS -- "Custom styling for" --> Components
    SWR -- "Data fetching in" --> Components
    
    UIElements --> Components
```

Sources: [src/options/App.tsx:1](), [src/popup/App.tsx:2-6](), [src/base.css:1-3](), [tailwind.config.cjs:1-11]()

## Messaging System

The UI components communicate with the background service using a message-based system:

```mermaid
sequenceDiagram
    participant Popup as "Popup UI"
    participant Options as "Options Page"
    participant Background as "Background Service"
    participant Storage as "Browser.storage.local"
    
    Popup->>Background: { type: "GET_ACCESS_TOKEN" }
    Background-->>Popup: Access token or null
    
    Popup->>Background: { type: "OPEN_OPTIONS_PAGE" }
    Background->>Browser: Opens options page
    
    Options->>Storage: getUserConfig()
    Storage-->>Options: User configuration
    
    Options->>Storage: updateUserConfig(updates)
    Storage-->>Options: Configuration saved
```

The messaging system allows the UI components to:

1. Request data from the background service
2. Trigger actions in the background service
3. Read and update configuration in browser storage

Sources: [src/popup/App.tsx:11-23](), [src/options/App.tsx:22-26](), [src/config.ts:48-56]()

---

# Page: Provider System

# Provider System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/background/index.ts](src/background/index.ts)
- [src/background/providers/chatgpt.ts](src/background/providers/chatgpt.ts)
- [src/background/providers/openai.ts](src/background/providers/openai.ts)
- [src/background/types.ts](src/background/types.ts)

</details>



The Provider System is the abstraction layer in the ChatGPT for Google extension that interfaces with different AI services. It defines a common interface for various AI providers and implements provider-specific logic for communicating with external AI services like ChatGPT web application and OpenAI API.

For information about the background service that manages these providers, see [Background Service](#2.1). For details on specific providers, see [ChatGPT Provider](#3.1) and [OpenAI API Provider](#3.2).

## Provider Interface Architecture

The provider system is built on a simple, extensible interface that standardizes how the extension communicates with different AI systems.

```mermaid
classDiagram
    class Provider {
        <<interface>>
        +generateAnswer(params: GenerateAnswerParams): Promise~{cleanup?: () => void}~
    }
    
    class GenerateAnswerParams {
        +prompt: string
        +onEvent: (event: Event) => void
        +signal?: AbortSignal
    }
    
    class Event {
        <<type>>
        +type: "answer" | "done"
        +data?: Answer
    }
    
    class ChatGPTProvider {
        -token: string
        +constructor(token: string)
        -fetchModels(): Promise~ModelInfo[]~
        -getModelName(): Promise~string~
        +generateAnswer(params: GenerateAnswerParams): Promise~{cleanup?: () => void}~
    }
    
    class OpenAIProvider {
        -token: string
        -model: string
        +constructor(token: string, model: string)
        -buildPrompt(prompt: string): string
        +generateAnswer(params: GenerateAnswerParams): Promise~{cleanup?: () => void}~
    }
    
    Provider <|.. ChatGPTProvider
    Provider <|.. OpenAIProvider
    Provider -- GenerateAnswerParams
    GenerateAnswerParams -- Event
```

**Provider Interface Diagram: Key components of the Provider System**

Sources: [src/background/types.ts:18-20](), [src/background/providers/chatgpt.ts:49-135](), [src/background/providers/openai.ts:4-62]()

## Provider Interface Definition

The Provider interface is defined in `types.ts` and specifies a single method that all provider implementations must implement:

```typescript
export interface Provider {
  generateAnswer(params: GenerateAnswerParams): Promise<{ cleanup?: () => void }>
}
```

This interface accepts a `GenerateAnswerParams` object containing:

| Parameter | Type | Description |
|-----------|------|-------------|
| prompt | string | The user's question or search query |
| onEvent | function | Callback for receiving answer chunks and completion events |
| signal | AbortSignal (optional) | Signal for canceling the request |

The interface returns a Promise that resolves to an object with an optional cleanup function that can perform any necessary post-generation cleanup.

Sources: [src/background/types.ts:12-20]()

## Provider Implementations

The extension implements two primary providers:

### ChatGPT Provider

The `ChatGPTProvider` communicates with the ChatGPT web application, handling authentication, streaming responses, and conversation management.

```mermaid
sequenceDiagram
    participant Background as "Background Service"
    participant ChatGPTProvider
    participant ChatGPTAPI as "ChatGPT Web API"
    
    Background->>ChatGPTProvider: new ChatGPTProvider(token)
    Background->>ChatGPTProvider: generateAnswer({prompt, onEvent, signal})
    
    ChatGPTProvider->>ChatGPTAPI: fetchModels()
    ChatGPTAPI-->>ChatGPTProvider: models[]
    
    ChatGPTProvider->>ChatGPTAPI: POST /backend-api/conversation
    Note right of ChatGPTProvider: Stream response using fetchSSE
    
    loop For each response chunk
        ChatGPTAPI-->>ChatGPTProvider: SSE message
        ChatGPTProvider-->>Background: onEvent({type: "answer", data})
    end
    
    ChatGPTAPI-->>ChatGPTProvider: [DONE]
    ChatGPTProvider-->>Background: onEvent({type: "done"})
    ChatGPTProvider->>ChatGPTAPI: Set conversation invisible (cleanup)
```

**ChatGPT Provider Interaction Flow**

Sources: [src/background/providers/chatgpt.ts:49-135]()

Key features of the ChatGPT Provider:
- Uses authentication token to communicate with ChatGPT's backend API
- Fetches available models dynamically
- Streams responses using Server-Sent Events (SSE)
- Handles conversation cleanup by hiding used conversations
- Provides feedback mechanism for user responses

### OpenAI Provider

The `OpenAIProvider` communicates directly with the OpenAI API, supporting various models and handling prompt formatting based on the selected model.

```mermaid
sequenceDiagram
    participant Background as "Background Service"
    participant OpenAIProvider
    participant OpenAIAPI as "OpenAI API"
    
    Background->>OpenAIProvider: new OpenAIProvider(token, model)
    Background->>OpenAIProvider: generateAnswer({prompt, onEvent, signal})
    
    OpenAIProvider->>OpenAIProvider: buildPrompt(prompt)
    Note right of OpenAIProvider: Format prompt based on model
    
    OpenAIProvider->>OpenAIAPI: POST /v1/completions
    Note right of OpenAIProvider: Stream response using fetchSSE
    
    loop For each response chunk
        OpenAIAPI-->>OpenAIProvider: SSE message
        OpenAIProvider->>OpenAIProvider: Accumulate result
        OpenAIProvider-->>Background: onEvent({type: "answer", data})
    end
    
    OpenAIAPI-->>OpenAIProvider: [DONE]
    OpenAIProvider-->>Background: onEvent({type: "done"})
```

**OpenAI Provider Interaction Flow**

Sources: [src/background/providers/openai.ts:4-62]()

Key features of the OpenAI Provider:
- Uses API key for authentication
- Supports different OpenAI models
- Formats prompts differently based on the model type
- Accumulates response chunks to provide the complete answer
- Streams responses using Server-Sent Events (SSE)

## Provider Selection and Initialization

The background service determines which provider to use based on user configuration settings.

```mermaid
flowchart TD
    A["Background Service"] --> B{"Provider Type?"}
    B -->|"ProviderType.ChatGPT"| C["Get ChatGPT Access Token"]
    B -->|"ProviderType.GPT3"| D["Get API Key and Model"]
    C --> E["new ChatGPTProvider(token)"]
    D --> F["new OpenAIProvider(apiKey, model)"]
    E --> G["provider.generateAnswer()"]
    F --> G
    G --> H["Stream Results to Port"]
```

**Provider Selection and Initialization Flow**

Sources: [src/background/index.ts:7-38]()

The provider selection code in `background/index.ts` follows this logic:

```typescript
// Pseudocode based on actual implementation
async function generateAnswers(port, question) {
  const providerConfigs = await getProviderConfigs()
  
  let provider: Provider
  if (providerConfigs.provider === ProviderType.ChatGPT) {
    const token = await getChatGPTAccessToken()
    provider = new ChatGPTProvider(token)
  } else if (providerConfigs.provider === ProviderType.GPT3) {
    const { apiKey, model } = providerConfigs.configs[ProviderType.GPT3]
    provider = new OpenAIProvider(apiKey, model)
  } else {
    throw new Error(`Unknown provider ${providerConfigs.provider}`)
  }
  
  // Use the selected provider
  const { cleanup } = await provider.generateAnswer({
    prompt: question,
    signal: controller.signal,
    onEvent(event) {
      // Handle events and send to port
    },
  })
}
```

Sources: [src/background/index.ts:7-38]()

## Message Flow and Error Handling

The provider system implements a consistent pattern for message flow and error handling:

```mermaid
sequenceDiagram
    participant CS as "Content Script"
    participant BS as "Background Service"
    participant Provider as "Provider (ChatGPT/OpenAI)"
    participant API as "External API"

    CS->>BS: Connect (Runtime.Port)
    CS->>BS: Send Message (question)
    
    BS->>BS: Select Provider
    BS->>Provider: generateAnswer(params)
    
    Provider->>API: API Request with Signal
    
    Note over BS,Provider: AbortController for cancellation
    
    loop For each response chunk
        API-->>Provider: SSE Message
        Provider-->>BS: onEvent({type: "answer", data})
        BS-->>CS: Port.postMessage(data)
    end
    
    API-->>Provider: [DONE]
    Provider-->>BS: onEvent({type: "done"})
    BS-->>CS: Port.postMessage({event: "DONE"})
    
    alt Connection closed
        CS->>BS: Port Disconnected
        BS->>Provider: controller.abort()
        Provider->>API: Cancel Request
        Provider->>Provider: cleanup()
    end
    
    alt Error occurs
        Provider-->>BS: Throw Error
        BS-->>CS: Port.postMessage({error: message})
    end
```

**Provider Message Flow and Error Handling**

Sources: [src/background/index.ts:7-50]()

Key aspects of the message flow:
- Communication happens through a `Port` connection
- An `AbortController` manages request cancellation
- Response streaming is handled via onEvent callbacks
- Errors are caught and sent back to the content script
- Cleanup functions ensure proper resource management

## Integration with Background Service

The provider system is tightly integrated with the extension's background service, which acts as the coordinator between user interfaces and AI providers.

```mermaid
flowchart TD
    subgraph "Content Script"
        CS["ChatGPTQuery Component"]
    end
    
    subgraph "Background Service"
        BS["Message Handler"]
        PC["Provider Configuration"]
        PS["Provider Selection"]
    end
    
    subgraph "Provider System"
        PI["Provider Interface"]
        CP["ChatGPTProvider"]
        OP["OpenAIProvider"]
        
        PI -.-> CP
        PI -.-> OP
    end
    
    subgraph "External Services"
        CGW["ChatGPT Web API"]
        OAI["OpenAI API"]
    end
    
    CS <--> BS
    BS --> PC
    PC --> PS
    PS --> PI
    CP <--> CGW
    OP <--> OAI
```

**Provider System Integration**

Sources: [src/background/index.ts:7-67](), [src/background/providers/chatgpt.ts:49-135](), [src/background/providers/openai.ts:4-62]()

The background service manages:
- Message handling from content scripts
- Provider configuration retrieval
- Provider selection and initialization
- Response forwarding back to content scripts
- Error handling and cleanup

## Summary

The Provider System in the ChatGPT for Google extension implements a clean abstraction layer that enables:

1. A consistent interface for different AI service providers
2. Streamlined response handling through a standardized event system
3. Proper resource management with cleanup functions
4. Effective error handling
5. Easy extensibility for adding new providers in the future

By separating the provider interface from specific implementations, the extension can support multiple AI backends while maintaining a consistent user experience.

Sources: [src/background/types.ts:18-20](), [src/background/providers/chatgpt.ts:49-135](), [src/background/providers/openai.ts:4-62](), [src/background/index.ts:7-67]()

---

# Page: ChatGPT Provider

# ChatGPT Provider

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/background/index.ts](src/background/index.ts)
- [src/background/providers/chatgpt.ts](src/background/providers/chatgpt.ts)

</details>



The ChatGPT Provider is a core component of the ChatGPT for Google extension that handles communication with the ChatGPT web service. This module is responsible for authenticating with ChatGPT, sending user queries, and streaming responses back to the extension. For information about the OpenAI API integration, see [OpenAI API Provider](#3.2).

## Overview

The ChatGPT Provider implements the generic Provider interface, enabling the extension to communicate with the ChatGPT web service. It handles:

- Authentication with the ChatGPT backend
- Fetching available language models
- Sending user queries to ChatGPT
- Streaming responses back to the extension
- Managing conversation lifecycle
- Providing feedback mechanisms

```mermaid
graph TD
    subgraph "Extension Components"
        Background["Background Service"]
        ContentScript["Content Script"]
        Popup["Popup UI"]
    end

    subgraph "ChatGPT Provider System"
        Provider["Provider Interface"]
        ChatGPTProvider["ChatGPTProvider Class"]
        AuthModule["Authentication Module"]
        RequestModule["Request Module"]
        FeedbackModule["Feedback Module"]
    end

    subgraph "External Services"
        ChatGPTBackend["ChatGPT Backend API"]
        ChatGPTAuth["ChatGPT Auth Session API"]
    end

    Background --> Provider
    Provider <|-- ChatGPTProvider
    ChatGPTProvider --> AuthModule
    ChatGPTProvider --> RequestModule
    ChatGPTProvider --> FeedbackModule

    AuthModule --> ChatGPTAuth
    RequestModule --> ChatGPTBackend
    FeedbackModule --> ChatGPTBackend
```

Sources: [src/background/providers/chatgpt.ts:49-135](), [src/background/index.ts:10-14]()

## Architecture

The ChatGPT Provider consists of several interrelated components that work together to provide a seamless interface to the ChatGPT web service.

### Core Components

```mermaid
classDiagram
    class Provider {
        <<interface>>
        generateAnswer(params: GenerateAnswerParams)
    }
    
    class ChatGPTProvider {
        -token: string
        +constructor(token: string)
        -fetchModels()
        -getModelName()
        +generateAnswer(params: GenerateAnswerParams)
    }
    
    class HelperFunctions {
        request(token, method, path, data)
        sendMessageFeedback(token, data)
        setConversationProperty(token, conversationId, propertyObject)
        getChatGPTAccessToken()
    }
    
    Provider <|-- ChatGPTProvider
    ChatGPTProvider ..> HelperFunctions
```

Sources: [src/background/providers/chatgpt.ts:6-15](), [src/background/providers/chatgpt.ts:17-19](), [src/background/providers/chatgpt.ts:21-27](), [src/background/providers/chatgpt.ts:33-47](), [src/background/providers/chatgpt.ts:49-135]()

### Key Classes and Functions

1. **ChatGPTProvider Class**:
   - Implements the Provider interface
   - Manages communication with ChatGPT's backend

2. **Helper Functions**:
   - `request()`: Generic function for making requests to ChatGPT's backend API
   - `sendMessageFeedback()`: Sends user feedback about responses
   - `setConversationProperty()`: Updates conversation properties
   - `getChatGPTAccessToken()`: Retrieves and caches the user's access token

Sources: [src/background/providers/chatgpt.ts:6-47](), [src/background/providers/chatgpt.ts:49-135]()

## Authentication Flow

The ChatGPT Provider uses a token-based authentication system to communicate with ChatGPT's backend.

```mermaid
sequenceDiagram
    participant Extension as "Extension Background"
    participant TokenCache as "Token Cache"
    participant AuthAPI as "ChatGPT Auth API"
    participant Provider as "ChatGPTProvider"

    Extension->>TokenCache: Check for cached token
    alt Token found in cache
        TokenCache-->>Extension: Return cached token
    else No valid token
        Extension->>AuthAPI: Fetch new token
        alt Authentication successful
            AuthAPI-->>Extension: Return accessToken
            Extension->>TokenCache: Cache token (10 sec expiry)
        else Authentication failed (403)
            AuthAPI-->>Extension: Cloudflare error
            Extension-->>Extension: Throw "CLOUDFLARE" error
        else Authentication failed (other)
            AuthAPI-->>Extension: No accessToken
            Extension-->>Extension: Throw "UNAUTHORIZED" error
        end
    end
    Extension->>Provider: Initialize with token
```

The `getChatGPTAccessToken()` function manages token retrieval:
- Checks for a cached token first (with a 10-second expiry)
- If no valid token exists, fetches from ChatGPT's auth API
- Handles Cloudflare protection and unauthorized states
- Caches the token for subsequent requests

Sources: [src/background/providers/chatgpt.ts:29-47](), [src/background/index.ts:10-14]()

## Request-Response Flow

The ChatGPT Provider sends queries to ChatGPT and processes the streamed responses.

```mermaid
sequenceDiagram
    participant Background as "Extension Background"
    participant Provider as "ChatGPTProvider"
    participant ModelAPI as "Models API"
    participant ConvAPI as "Conversation API"
    participant Client as "Client (Content Script)"

    Background->>Provider: generateAnswer(params)
    Provider->>ModelAPI: fetchModels()
    ModelAPI-->>Provider: Return available models
    Provider->>Provider: Select model (first available or fallback)
    
    Provider->>ConvAPI: POST conversation with query
    loop For each response chunk
        ConvAPI-->>Provider: Stream response chunk
        Provider->>Client: Forward answer event
    end
    
    ConvAPI-->>Provider: Stream [DONE] message
    Provider->>Client: Forward done event
    Provider->>ConvAPI: Mark conversation as hidden
    Provider-->>Background: Return cleanup function
```

Key steps in the process:
1. The provider fetches available models from ChatGPT
2. It selects the first available model or falls back to a default
3. It establishes a Server-Sent Events (SSE) connection to stream the response
4. As messages arrive, they are parsed and forwarded to the client
5. When complete, the conversation is marked as hidden for privacy

Sources: [src/background/providers/chatgpt.ts:54-59](), [src/background/providers/chatgpt.ts:61-69](), [src/background/providers/chatgpt.ts:71-134]()

## Implementation Details

### Model Selection

The provider automatically selects the appropriate language model:

```mermaid
flowchart TD
    A["getModelName() called"] --> B{"Try to fetch models"}
    B -->|Success| C["Return first model from API"]
    B -->|Error| D["Log error and return fallback model"]
    D --> E["Return 'text-davinci-002-render'"]
    C --> F["Return selected model"]
```

Sources: [src/background/providers/chatgpt.ts:54-69]()

### Answer Generation

The `generateAnswer` method is the core function that:
1. Retrieves the model name
2. Establishes an SSE connection to ChatGPT
3. Formats the user's query according to ChatGPT's API requirements
4. Processes the streamed response
5. Provides a cleanup function to hide the conversation after completion

The method takes a `GenerateAnswerParams` object that includes:
- `prompt`: The user's query
- `signal`: An AbortSignal for cancellation
- `onEvent`: A callback for handling response events

Sources: [src/background/providers/chatgpt.ts:71-134]()

### Response Handling

Responses are streamed from ChatGPT and processed in real-time:

```mermaid
flowchart TD
    A["SSE message received"] --> B{"Is message '[DONE]'?"}
    B -->|Yes| C["Send 'done' event and cleanup"]
    B -->|No| D["Parse JSON message"]
    D -->|Success| E{"Contains text content?"}
    D -->|Error| F["Log error and ignore message"]
    E -->|Yes| G["Extract conversationId and messageId"]
    E -->|No| H["Ignore message"]
    G --> I["Send 'answer' event with text and IDs"]
```

Sources: [src/background/providers/chatgpt.ts:105-131]()

## Integration with the Background Service

The ChatGPT Provider is instantiated in the extension's background service when needed.

```mermaid
sequenceDiagram
    participant ContentScript
    participant Background as "Background Service"
    participant Config as "Provider Config"
    participant ChatGPT as "ChatGPT Provider"
    participant OpenAI as "OpenAI Provider"

    ContentScript->>Background: Connect port and send question
    Background->>Config: getProviderConfigs()
    Config-->>Background: Return provider configuration
    
    alt Provider is ChatGPT
        Background->>Background: getChatGPTAccessToken()
        Background->>ChatGPT: new ChatGPTProvider(token)
    else Provider is GPT3
        Background->>OpenAI: new OpenAIProvider(apiKey, model)
    end
    
    Background->>ChatGPT: generateAnswer(params)
    ChatGPT-->>Background: Stream answer events
    Background->>ContentScript: Forward events via port
```

The background service:
1. Determines which provider to use based on user configuration
2. Obtains the necessary authentication for the selected provider
3. Initializes the provider with the authentication data
4. Uses the provider to generate answers
5. Forwards the responses back to the content script

Sources: [src/background/index.ts:7-38](), [src/background/index.ts:40-50]()

## Error Handling

The ChatGPT Provider implements robust error handling for various failure scenarios:

1. **Authentication Errors**:
   - `CLOUDFLARE`: When Cloudflare protection prevents access
   - `UNAUTHORIZED`: When the user is not authenticated with ChatGPT

2. **Request Errors**:
   - Model fetching failures (falls back to default model)
   - JSON parsing failures for response chunks
   - Network errors (handled via AbortController)

3. **Cleanup Logic**:
   - Ensures conversations are hidden after completion
   - Handles port disconnection by aborting ongoing requests

Sources: [src/background/providers/chatgpt.ts:33-47](), [src/background/providers/chatgpt.ts:61-69](), [src/background/providers/chatgpt.ts:74-78](), [src/background/providers/chatgpt.ts:105-131](), [src/background/index.ts:21-25]()

## Feedback Mechanism

The ChatGPT Provider includes functionality for sending user feedback on responses.

```mermaid
sequenceDiagram
    participant ContentScript
    participant Background as "Background Service"
    participant Auth as "Auth Module"
    participant Feedback as "Feedback Module"
    participant ChatGPT as "ChatGPT Backend"

    ContentScript->>Background: Send message with type "FEEDBACK"
    Background->>Auth: getChatGPTAccessToken()
    Auth-->>Background: Return token
    Background->>Feedback: sendMessageFeedback(token, data)
    Feedback->>ChatGPT: POST /backend-api/conversation/message_feedback
    ChatGPT-->>Feedback: Acknowledge feedback
```

The feedback system allows users to rate responses by:
1. Content script capturing user feedback (thumbs up/down)
2. Sending the feedback to the background service
3. Background service retrieving the authentication token
4. Sending the feedback to ChatGPT's backend API

Sources: [src/background/providers/chatgpt.ts:17-19](), [src/background/index.ts:52-56]()

## Summary

The ChatGPT Provider is a central component that enables the extension to communicate with the ChatGPT web service. It handles authentication, query processing, and response streaming, providing a seamless integration between search engines and ChatGPT's capabilities.

Key features include:
- Token-based authentication with caching
- Automatic model selection
- Real-time response streaming
- Conversation management
- User feedback handling
- Robust error handling

This provider serves as one of the two AI backends that power the ChatGPT for Google extension, with the other being the OpenAI API Provider described in [section 3.2](#3.2).

---

# Page: OpenAI API Provider

# OpenAI API Provider

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/background/providers/openai.ts](src/background/providers/openai.ts)
- [src/background/types.ts](src/background/types.ts)
- [src/options/ProviderSelect.tsx](src/options/ProviderSelect.tsx)

</details>



## Purpose and Scope

This document details the OpenAI API Provider component within the ChatGPT for Google extension. The OpenAI API Provider enables direct communication with OpenAI's official API for generating responses to user queries. Unlike the ChatGPT Provider (covered in [ChatGPT Provider](#3.1)), this provider requires an API key and involves usage-based charges, but typically offers greater stability and reliability.

## Overview

The OpenAI API Provider is an implementation of the extension's Provider interface that communicates with OpenAI's completions API. It handles authentication, request formatting, and streaming response processing to seamlessly integrate OpenAI's API services into the extension.

```mermaid
graph TD
    subgraph "Provider System"
        Provider["Provider Interface"]
        OpenAIProvider["OpenAIProvider Class"]
        ChatGPTProvider["ChatGPTProvider Class"]
        
        Provider <|-- OpenAIProvider
        Provider <|-- ChatGPTProvider
    end
    
    subgraph "OpenAI API Provider Components"
        Constructor["Constructor\n(token, model)"]
        BuildPrompt["buildPrompt()"]
        GenerateAnswer["generateAnswer()"]
        
        OpenAIProvider --> Constructor
        OpenAIProvider --> BuildPrompt
        OpenAIProvider --> GenerateAnswer
    end
    
    subgraph "External Services"
        OpenAIAPI["OpenAI Completions API"]
    end
    
    GenerateAnswer --> OpenAIAPI
    OpenAIAPI --> GenerateAnswer
```

Sources: [src/background/providers/openai.ts:1-62](). [src/background/types.ts:1-20]()

## Implementation Details

### Class Structure

The `OpenAIProvider` class implements the `Provider` interface from the extension's provider system:

```mermaid
classDiagram
    class Provider {
        <<interface>>
        +generateAnswer(params: GenerateAnswerParams): Promise<{cleanup?: () => void}>
    }
    
    class OpenAIProvider {
        -token: string
        -model: string
        +constructor(token: string, model: string)
        -buildPrompt(prompt: string): string
        +generateAnswer(params: GenerateAnswerParams): Promise<{}>
    }
    
    class GenerateAnswerParams {
        +prompt: string
        +onEvent: (event: Event) => void
        +signal?: AbortSignal
    }
    
    class Event {
        +type: "answer" | "done"
        +data?: Answer
    }
    
    Provider <|.. OpenAIProvider
    OpenAIProvider ..> GenerateAnswerParams: uses
    GenerateAnswerParams ..> Event: produces
```

Sources: [src/background/providers/openai.ts:4-62](). [src/background/types.ts:1-20]()

### Key Components

1. **Constructor**: Initializes the provider with an API key token and model name
2. **buildPrompt**: Formats the user's query appropriately for the selected model
3. **generateAnswer**: Core method that communicates with the OpenAI API

### OpenAI API Integration

The `generateAnswer` method implements communication with OpenAI's Completions API:

```mermaid
sequenceDiagram
    participant C as "Content Script"
    participant B as "Background Service"
    participant P as "OpenAIProvider"
    participant A as "OpenAI API"
    
    C->>B: Request answer for query
    B->>P: generateAnswer(params)
    
    P->>P: buildPrompt(prompt)
    P->>A: POST /v1/completions (stream=true)
    activate A
    
    loop For each chunk received
        A-->>P: SSE message
        P->>P: Parse JSON
        P->>P: Accumulate result
        P->>B: onEvent({type: "answer", data})
        B->>C: Forward answer chunk
    end
    
    A-->>P: "[DONE]" message
    deactivate A
    P->>B: onEvent({type: "done"})
    B->>C: Mark answer as complete
```

Sources: [src/background/providers/openai.ts:17-61]()

## Implementation Details

### Authentication and Request Formation

The OpenAI API Provider authenticates with the OpenAI API using a bearer token:

```typescript
// Authentication header formation
headers: {
  'Content-Type': 'application/json',
  Authorization: `Bearer ${this.token}`,
},
```

The request body is formatted according to OpenAI's API requirements:

```typescript
// Request body formation
body: JSON.stringify({
  model: this.model,
  prompt: this.buildPrompt(params.prompt),
  stream: true,
  max_tokens: 2048,
}),
```

Sources: [src/background/providers/openai.ts:22-31]()

### Prompt Formatting

Different OpenAI models require different prompt formats. The `buildPrompt` method handles this:

```typescript
private buildPrompt(prompt: string): string {
  if (this.model.startsWith('text-chat-davinci')) {
    return `Respond conversationally.<|im_end|>\n\nUser: ${prompt}<|im_sep|>\nChatGPT:`
  }
  return prompt
}
```

This special formatting is only applied to certain models like `text-chat-davinci`, which require conversation-style structuring.

Sources: [src/background/providers/openai.ts:10-15]()

### Stream Processing

The provider uses Server-Sent Events (SSE) to stream responses from the OpenAI API. As each text chunk arrives, it's processed and accumulated into the final result:

```mermaid
flowchart TD
    A["Receive SSE Message"] --> B{"Is message '[DONE]'?"}
    B -->|Yes| C["Fire 'done' event\nEnd processing"]
    B -->|No| D["Parse JSON data"]
    D --> E{"Is text a special token?"}
    E -->|Yes| A
    E -->|No| F["Append text to result"]
    F --> G["Fire 'answer' event with\nupdated result"]
    G --> A
```

The implementation handles special tokens like `<|im_end|>` and `<|im_sep|>` that should be filtered out of the final response.

Sources: [src/background/providers/openai.ts:32-58]()

## User Configuration

Users can configure the OpenAI API Provider through the extension's options page:

```mermaid
graph TD
    subgraph "ProviderSelect Component"
        PS["ProviderSelect"]
        CP["ConfigPanel"]
        LM["loadModels()"]
        
        PS --> LM
        PS --> CP
    end
    
    subgraph "Configuration Options"
        MT["Model Selection"]
        AK["API Key Input"]
        SB["Save Button"]
        
        CP --> MT
        CP --> AK
        CP --> SB
    end
    
    subgraph "Configuration Storage"
        SPC["saveProviderConfigs()"]
        
        SB --> SPC
    end
    
    subgraph "External"
        OAI["OpenAI Account Page"]
        
        AK -.-> OAI
    end
```

The configuration interface allows users to:
1. Select an OpenAI model from a dropdown of available models
2. Enter their OpenAI API key
3. Save their configuration

Sources: [src/options/ProviderSelect.tsx:17-88]()

### Available Models

The extension fetches the list of available OpenAI models from its extension configs:

```typescript
async function loadModels(): Promise<string[]> {
  const configs = await fetchExtensionConfigs()
  return configs.openai_model_names
}
```

This allows the extension to stay updated with the latest available models without requiring a code update.

Sources: [src/options/ProviderSelect.tsx:12-15]()

### Configuration Storage

When a user saves their OpenAI API configuration, it's stored for future use:

```typescript
await saveProviderConfigs(tab, {
  [ProviderType.GPT3]: {
    model,
    apiKey: apiKeyBindings.value,
  },
});
```

This configuration is then used to initialize the OpenAIProvider when needed.

Sources: [src/options/ProviderSelect.tsx:34-38]()

## Integration with Provider System

The OpenAI API Provider is one implementation of the extension's general Provider interface. The Provider interface abstracts away the specifics of different AI services, allowing the extension to work with multiple backends.

| Provider Type | Implementation | API Used | Key Features |
|---------------|----------------|----------|-------------|
| ChatGPT       | ChatGPTProvider | ChatGPT webapp API | Free, No API key required |
| GPT3          | OpenAIProvider | OpenAI completions API | More stable, Requires API key, Usage-based charges |

Sources: [src/background/providers/openai.ts:4](). [src/options/ProviderSelect.tsx:45-81]()

## Error Handling

The OpenAI API Provider includes basic error handling for API communication:

1. **JSON parsing errors**: Caught and logged to console
2. **Special token filtering**: Special tokens like `<|im_end|>` or `<|im_sep|>` are filtered out
3. **Request cancellation**: Supports abortion through the AbortSignal parameter

Future improvements to error handling could include more robust recovery mechanisms and user-friendly error messages.

Sources: [src/background/providers/openai.ts:32-58]()

## Summary

The OpenAI API Provider enables the ChatGPT for Google extension to leverage OpenAI's official API for generating responses. It handles authentication, prompt formatting, and streaming response processing. Users can configure their API key and model selection through the extension's options page.

This provider offers an alternative to the ChatGPT Provider with potentially greater stability, at the cost of requiring an API key and usage-based charges.

---

# Page: User Configuration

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

# Page: Trigger Modes

# Trigger Modes

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/content-script/ChatGPTCard.tsx](src/content-script/ChatGPTCard.tsx)

</details>



## Purpose and Overview

Trigger modes control when and how the ChatGPT for Google extension activates to process search queries. This feature allows users to customize the extension's behavior to match their preferred workflow - whether they want automatic responses, responses only for certain types of queries, or manual control over when ChatGPT is invoked.

For information about other configuration options such as theme and language settings, see [Theme and Language Settings](#4.2).

## Trigger Mode Types

The extension supports three distinct trigger modes:

| Trigger Mode | Behavior | Use Case |
|--------------|----------|----------|
| Always | Automatically sends every search query to ChatGPT | For users who want ChatGPT's perspective on all searches |
| Question Mark | Only processes queries that end with a question mark (?) | For selective use on explicit questions |
| Manual | Requires user to click a prompt to activate ChatGPT | For maximum control over when ChatGPT is invoked |

```mermaid
flowchart TD
    A["User performs search query"]
    B["TriggerMode.Always?"]
    C["TriggerMode.QuestionMark?"]
    D["Query ends with '?'?"]
    E["Display 'Ask ChatGPT for this query' button"]
    F["User clicks button?"]
    G["Send query to ChatGPT"]
    H["Display hint to add '?' for ChatGPT"]
    
    A --> B
    B -->|Yes| G
    B -->|No| C
    C -->|Yes| D
    D -->|Yes| G
    D -->|No| H
    C -->|No| E
    E --> F
    F -->|Yes| G
    F -->|No| A
```

Sources: [src/content-script/ChatGPTCard.tsx:13-37]()

## Implementation Details

The trigger mode logic is implemented in the `ChatGPTCard` component, which decides whether to render the ChatGPT query interface or display prompts based on the current trigger mode.

```mermaid
classDiagram
    class TriggerMode {
        <<enum>>
        Always
        QuestionMark
        Manual
    }
    
    class ChatGPTCard {
        +question: string
        +triggerMode: TriggerMode
        +onStatusChange?: function
        +render()
    }
    
    class ChatGPTQuery {
        +question: string
        +onStatusChange?: function
        +render()
    }
    
    TriggerMode -- ChatGPTCard: configures
    ChatGPTCard --> ChatGPTQuery: renders conditionally
```

The implementation follows a simple conditional rendering pattern:

1. For `TriggerMode.Always`, it immediately renders the `ChatGPTQuery` component
2. For `TriggerMode.QuestionMark`, it checks if the query ends with a question mark:
   - If yes, it renders the `ChatGPTQuery` component
   - If no, it shows a hint prompting the user to add a question mark
3. For `TriggerMode.Manual` (implicit), it shows a clickable prompt and only renders the `ChatGPTQuery` component after the user clicks on it

Sources: [src/content-script/ChatGPTCard.tsx:13-37]()

## Code Flow Analysis

When a user performs a search, the extension injects the `ChatGPTCard` component into the search results page. The component receives the current query and configured trigger mode, then determines the appropriate action:

```mermaid
sequenceDiagram
    participant User
    participant SearchPage as "Search Engine Page"
    participant ChatGPTCard
    participant ChatGPTQuery
    participant Background as "Background Service"
    
    User->>SearchPage: Performs search
    SearchPage->>ChatGPTCard: Creates component with query & trigger mode
    
    alt TriggerMode.Always
        ChatGPTCard->>ChatGPTQuery: Renders with query
        ChatGPTQuery->>Background: Sends query to ChatGPT
    else TriggerMode.QuestionMark
        alt Query ends with "?"
            ChatGPTCard->>ChatGPTQuery: Renders with query
            ChatGPTQuery->>Background: Sends query to ChatGPT
        else No question mark
            ChatGPTCard->>SearchPage: Shows hint about question mark
        end
    else TriggerMode.Manual
        ChatGPTCard->>SearchPage: Shows "Ask ChatGPT" button
        User->>ChatGPTCard: Clicks button
        ChatGPTCard->>ChatGPTQuery: Renders with query
        ChatGPTQuery->>Background: Sends query to ChatGPT
    end
    
    Background-->>ChatGPTQuery: Returns response
    ChatGPTQuery-->>SearchPage: Displays answer
```

Sources: [src/content-script/ChatGPTCard.tsx:13-37]()

## User Experience for Each Mode

### Always Mode

In Always mode, the extension automatically processes every search query with ChatGPT. Users will see a loading indicator followed by the ChatGPT response after performing any search, without any additional action required.

Key implementation:
```jsx
if (props.triggerMode === TriggerMode.Always) {
  return <ChatGPTQuery question={props.question} onStatusChange={props.onStatusChange} />
}
```

Sources: [src/content-script/ChatGPTCard.tsx:16-18]()

### Question Mark Mode

In Question Mark mode, the extension only processes queries that end with a question mark. For other queries, users see a hint suggesting they add a question mark to trigger ChatGPT.

Key implementation:
```jsx
if (props.triggerMode === TriggerMode.QuestionMark) {
  if (endsWithQuestionMark(props.question.trim())) {
    return <ChatGPTQuery question={props.question} onStatusChange={props.onStatusChange} />
  }
  return (
    <p className="icon-and-text">
      <LightBulbIcon size="small" /> Trigger ChatGPT by appending a question mark after your query
    </p>
  )
}
```

The `endsWithQuestionMark` utility function is imported from `./utils.js` and checks if the query string ends with a question mark.

Sources: [src/content-script/ChatGPTCard.tsx:19-28]()

### Manual Mode

In Manual mode (the default when other conditions aren't met), the extension displays a clickable prompt "Ask ChatGPT for this query". The ChatGPT query is only executed after the user clicks this prompt.

Key implementation:
```jsx
if (triggered) {
  return <ChatGPTQuery question={props.question} onStatusChange={props.onStatusChange} />
}
return (
  <p className="icon-and-text cursor-pointer" onClick={() => setTriggered(true)}>
    <SearchIcon size="small" /> Ask ChatGPT for this query
  </p>
)
```

The component uses a local state variable `triggered` (initialized to `false`) that gets set to `true` when the user clicks the prompt, which then renders the `ChatGPTQuery` component.

Sources: [src/content-script/ChatGPTCard.tsx:29-36]()

## Integration with Extension Architecture

Trigger modes are a core part of the user configuration system. They determine the initial interaction pattern between the content script and the search results page.

```mermaid
graph TD
    subgraph "User Configuration"
        Config["User Configuration"]
        TriggerMode["TriggerMode"]
    end
    
    subgraph "Content Script"
        ContentScript["Content Script"]
        ChatGPTCard["ChatGPTCard Component"]
        ChatGPTQuery["ChatGPTQuery Component"]
    end
    
    subgraph "Background Service"
        Background["Background Service"]
        ProviderManager["Provider Manager"]
    end
    
    Config --> TriggerMode
    TriggerMode --> ChatGPTCard
    ChatGPTCard --> ChatGPTQuery
    ChatGPTQuery --> Background
    Background --> ProviderManager
```

The trigger mode setting is saved as part of the user configuration and provided to the `ChatGPTCard` component when it's instantiated, affecting how and when queries are sent to the background service for processing.

Sources: [src/content-script/ChatGPTCard.tsx:7-11](), [src/content-script/ChatGPTCard.tsx:13-37]()

## Summary

Trigger modes provide flexibility in how users interact with the ChatGPT for Google extension. By offering three distinct behavior modes, the extension can accommodate different user preferences:

1. **Always mode** provides automatic integration for those who want ChatGPT's perspective on every search.
2. **Question Mark mode** offers a simple way to selectively use ChatGPT only for explicit questions.
3. **Manual mode** gives users complete control by requiring explicit action to invoke ChatGPT.

This implementation demonstrates effective use of conditional rendering based on configuration options and user interaction to provide a customizable experience.

---

# Page: Theme and Language Settings

# Theme and Language Settings

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/_locales/en/messages.json](src/_locales/en/messages.json)
- [src/_locales/es/messages.json](src/_locales/es/messages.json)
- [src/_locales/fr/messages.json](src/_locales/fr/messages.json)
- [src/_locales/ko/messages.json](src/_locales/ko/messages.json)
- [src/_locales/zh_CN/messages.json](src/_locales/zh_CN/messages.json)
- [src/config.ts](src/config.ts)
- [src/options/App.tsx](src/options/App.tsx)
- [src/utils.ts](src/utils.ts)

</details>



This document covers the theme and language configuration options in the ChatGPT for Google extension. It explains how users can customize the visual appearance of the extension and the language used in ChatGPT responses. For information about trigger modes and when ChatGPT queries are executed, see [Trigger Modes](#4.1).

## Overview

The ChatGPT for Google extension provides customization options for theme and language preferences through the extension's options page. These settings are stored in the browser's local storage and applied throughout the extension.

```mermaid
graph TD
    subgraph "User Configuration Flow"
        UserInterface["Options UI"] --> ConfigStorage["Browser Storage"]
        ConfigStorage --> ApplicationUI["Extension UI"]
    end

    subgraph "Theme System"
        ThemeOption["Theme Selection"] --> ThemeEngine["Theme Engine"]
        SystemTheme["System Color Scheme"] -.-> ThemeEngine
        ThemeEngine --> UIAppearance["UI Appearance"]
    end

    subgraph "Language System"
        LangOption["Language Selection"] --> ResponseLanguage["ChatGPT Response Language"]
    end

    UserInterface --> ThemeOption
    UserInterface --> LangOption
```

Sources: [src/options/App.tsx:16-149](). [src/config.ts:22-38](), [src/utils.ts:4-9]()

## Theme Configuration

The extension supports three theme options:

| Theme | Description |
|-------|-------------|
| Auto  | Automatically switches between light and dark based on system preferences |
| Light | Forces light theme regardless of system settings |
| Dark  | Forces dark theme regardless of system settings |

The theme setting affects the appearance of the ChatGPT response card and other UI elements provided by the extension.

```mermaid
graph TD
    subgraph "Theme System Architecture"
        ThemeEnum["Theme Enum"] --> UserConfig["User Configuration"]
        UserConfig --> AppComponent["App Component"]
        AppComponent --> ThemeDetection["System Theme Detection"]
        AppComponent --> GeistProvider["Geist UI Provider"]
        GeistProvider --> ExtensionUI["Extension UI"]

        ThemeEnum --> OptionsPage["Options Page UI"]
        OptionsPage --> ThemeRadioGroup["Theme Radio Group"]
        ThemeRadioGroup --> UpdateConfig["Update Configuration"]
        UpdateConfig --> UserConfig
    end
```

Sources: [src/config.ts:22-26](), [src/options/App.tsx:103-114](), [src/options/App.tsx:151-170](), [src/utils.ts:4-9]()

### Implementation Details

1. The theme options are defined as an enum in the configuration file:

```typescript
export enum Theme {
  Auto = 'auto',
  Light = 'light',
  Dark = 'dark',
}
```

2. When the theme is set to `Auto`, the extension detects the system color scheme using the `detectSystemColorScheme()` function:

```typescript
export function detectSystemColorScheme() {
  if (window.matchMedia && window.matchMedia('(prefers-color-scheme: dark)').matches) {
    return Theme.Dark;
  }
  return Theme.Light;
}
```

3. The theme selection UI is implemented in the options page as a radio button group:

```tsx
<Radio.Group value={props.theme} onChange={(val) => onThemeChange(val as Theme)} useRow>
  {Object.entries(Theme).map(([k, v]) => {
    return (
      <Radio key={v} value={v}>
        {k}
      </Radio>
    )
  })}
</Radio.Group>
```

4. Theme changes are processed by the `onThemeChange` callback, which updates the user configuration and applies the change immediately:

```typescript
const onThemeChange = useCallback(
  (theme: Theme) => {
    updateUserConfig({ theme })
    props.onThemeChange(theme)
    setToast({ text: 'Changes saved', type: 'success' })
  },
  [props, setToast],
)
```

Sources: [src/config.ts:22-26](), [src/options/App.tsx:38-45](), [src/options/App.tsx:106-114](), [src/utils.ts:4-9]()

## Language Configuration

The extension allows users to specify which language should be used for ChatGPT responses:

| Language | Description |
|----------|-------------|
| Auto | Default setting (no specific language enforced) |
| English | Force responses in English |
| Chinese | Force responses in Chinese |
| Spanish | Force responses in Spanish |
| French | Force responses in French |
| Korean | Force responses in Korean |
| Japanese | Force responses in Japanese |
| German | Force responses in German |
| Portuguese | Force responses in Portuguese |

```mermaid
graph TD
    subgraph "Language Configuration System"
        LanguageEnum["Language Enum"] --> UserConfig["User Configuration"]
        UserConfig --> ChatGPTProvider["ChatGPT Provider"]
        ChatGPTProvider -->|"Includes language\nin query context"| AIQuery["AI Query"]

        LanguageEnum --> OptionsPage["Options Page UI"]
        OptionsPage --> LanguageSelect["Language Select Dropdown"]
        LanguageSelect --> UpdateConfig["Update Configuration"]
        UpdateConfig --> UserConfig
    end
```

Sources: [src/config.ts:28-38](), [src/options/App.tsx:115-132]()

### Implementation Details

1. The language options are defined as an enum in the configuration file:

```typescript
export enum Language {
  Auto = 'auto',
  English = 'english',
  Chinese = 'chinese',
  Spanish = 'spanish',
  French = 'french',
  Korean = 'korean',
  Japanese = 'japanese',
  German = 'german',
  Portuguese = 'portuguese',
}
```

2. The language selection UI is implemented in the options page as a select dropdown:

```tsx
<Select
  value={language}
  placeholder="Choose one"
  onChange={(val) => onLanguageChange(val as Language)}
>
  {Object.entries(Language).map(([k, v]) => (
    <Select.Option key={k} value={v}>
      {capitalize(v)}
    </Select.Option>
  ))}
</Select>
```

3. Language changes are processed by the `onLanguageChange` callback, which updates the user configuration:

```typescript
const onLanguageChange = useCallback(
  (language: Language) => {
    updateUserConfig({ language })
    setToast({ text: 'Changes saved', type: 'success' })
  },
  [setToast],
)
```

Sources: [src/config.ts:28-38](), [src/options/App.tsx:47-53](), [src/options/App.tsx:115-132]()

## Configuration Storage

User preferences for theme and language are stored in the browser's local storage and managed through utility functions:

```mermaid
flowchart TD
    subgraph "Configuration Storage System"
        UI["User Interface"] -->|"updateUserConfig()"| StorageUpdate["Browser.storage.local.set()"]
        
        UI -->|"getUserConfig()"| StorageFetch["Browser.storage.local.get()"]
        StorageFetch --> DefaultValues["Apply Default Values"]
        DefaultValues --> ConfigObject["Complete Configuration Object"]
        
        StorageUpdate --> BrowserStorage[("Browser\nLocal Storage")]
        BrowserStorage --> StorageFetch
    end
```

Sources: [src/config.ts:40-56]()

### Default Configuration

The extension defines default values for all user configuration options:

```typescript
const userConfigWithDefaultValue = {
  triggerMode: TriggerMode.Always,
  theme: Theme.Auto,
  language: Language.Auto,
}
```

### Configuration Access Functions

Two primary functions manage the configuration:

1. `getUserConfig()` - Retrieves the current user configuration from storage and applies default values as needed:

```typescript
export async function getUserConfig(): Promise<UserConfig> {
  const result = await Browser.storage.local.get(Object.keys(userConfigWithDefaultValue))
  return defaults(result, userConfigWithDefaultValue)
}
```

2. `updateUserConfig()` - Updates specific configuration settings in the storage:

```typescript
export async function updateUserConfig(updates: Partial<UserConfig>) {
  console.debug('update configs', updates)
  return Browser.storage.local.set(updates)
}
```

Sources: [src/config.ts:40-56]()

## Extension Localization

While separate from the language setting for ChatGPT responses, the extension itself supports localization through standard web extension localization mechanisms. The extension name and description are translated into multiple languages:

| Language | Files |
|----------|-------|
| English | `src/_locales/en/messages.json` |
| Chinese | `src/_locales/zh_CN/messages.json` |
| Spanish | `src/_locales/es/messages.json` |
| French | `src/_locales/fr/messages.json` |
| Korean | `src/_locales/ko/messages.json` |

This localization only affects the extension's metadata in the browser's extension store and management UI, not the actual functionality or UI of the extension itself.

Sources: [src/_locales/en/messages.json](), [src/_locales/zh_CN/messages.json](), [src/_locales/es/messages.json](), [src/_locales/fr/messages.json](), [src/_locales/ko/messages.json]()

## Integration with Extension UI

The theme and language settings are integrated with the Geist UI component library used throughout the extension.

```mermaid
flowchart TD
    subgraph "Theme Integration"
        AppComponent["App Component"] -->|"Initializes theme"| GetUserConfig["getUserConfig()"]
        GetUserConfig --> SetThemeState["Set Theme State"]
        SetThemeState --> ThemeMemo["themeType = useMemo()"]
        ThemeMemo -->|"Auto theme?"| SystemDetection{"Detect System\nColor Scheme"}
        SystemDetection -->|"Yes"| DetectFunction["detectSystemColorScheme()"]
        SystemDetection -->|"No"| UseTheme["Use selected theme"]
        DetectFunction --> FinalTheme["Final Theme Value"]
        UseTheme --> FinalTheme
        FinalTheme --> GeistProvider["GeistProvider themeType prop"]
        GeistProvider --> AllComponents["All UI Components"]
    end
```

Sources: [src/options/App.tsx:151-170](), [src/utils.ts:4-9]()

### Theme Application Flow

1. The `App` component initializes by retrieving the user's theme preference:

```typescript
useEffect(() => {
  getUserConfig().then((config) => setTheme(config.theme))
}, [])
```

2. The actual theme type (light or dark) is computed based on the selected theme option:

```typescript
const themeType = useMemo(() => {
  if (theme === Theme.Auto) {
    return detectSystemColorScheme()
  }
  return theme
}, [theme])
```

3. The determined theme is applied to the Geist UI provider, which propagates it to all UI components:

```typescript
<GeistProvider themeType={themeType}>
  <CssBaseline />
  <OptionsPage theme={theme} onThemeChange={setTheme} />
</GeistProvider>
```

Sources: [src/options/App.tsx:151-170](), [src/utils.ts:4-9]()

---

# Page: Development Guide

# Development Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [build.mjs](build.mjs)
- [package-lock.json](package-lock.json)
- [package.json](package.json)

</details>



This guide provides information for developers who want to understand, modify, or contribute to the ChatGPT for Google extension. It covers setting up a development environment, understanding the build system, following code style guidelines, and ensuring cross-browser compatibility.

For information about the extension's architecture, see [Extension Architecture](#2), or for details about the provider system, see [Provider System](#3).

## Development Environment Setup

### Prerequisites

To develop for the ChatGPT for Google extension, you'll need the following tools:

- Node.js (v14 or higher)
- npm (v6 or higher)
- Git

### Getting Started

1. Clone the repository:
   ```bash
   git clone https://github.com/wong2/chatgpt-google-extension.git
   cd chatgpt-google-extension
   ```

2. Install dependencies:
   ```bash
   npm install
   ```

3. Create a `.env` file (optional, for custom environment variables)

4. Start developing:
   ```bash
   npm run watch
   ```

This will watch for changes and automatically rebuild the extension.

Sources: [package.json:1-64]()

## Project Structure

```mermaid
graph TD
    subgraph "Source Code Structure"
        src["src/"]
        content["content-script/"]
        background["background/"]
        options["options/"]
        popup["popup/"]
        locales["_locales/"]
        
        src --> content
        src --> background
        src --> options
        src --> popup
        src --> locales
    end
    
    subgraph "Build Outputs"
        build["build/"]
        chromium["chromium/"]
        firefox["firefox/"]
        
        build --> chromium
        build --> firefox
    end
    
    src -.-> build
```

The codebase follows a structure typical for browser extensions:

| Directory | Purpose |
|-----------|---------|
| `src/content-script/` | Code that runs on search engine pages |
| `src/background/` | Background service worker code |
| `src/options/` | Extension settings page |
| `src/popup/` | Extension popup UI |
| `src/_locales/` | Internationalization files |
| `build/` | Output directory for built files |

Sources: [build.mjs:12-16](), [build.mjs:74-86]()

## Build System

The extension uses a custom build system powered by esbuild to create optimized bundles for different browser targets.

### Build Process

```mermaid
flowchart TD
    sources["Source Files (.tsx, .ts, .css)"]
    esbuild["esbuild"]
    tailwind["TailwindCSS"]
    autopref["Autoprefixer"]
    buildDir["build/ Directory"]
    chromium["build/chromium/"]
    firefox["build/firefox/"]
    zipChr["chromium.zip"]
    zipFF["firefox.zip"]
    
    sources --> esbuild
    esbuild --> |"Processes"| buildDir
    tailwind --> |"Processes CSS"| esbuild
    autopref --> |"Processes CSS"| esbuild
    buildDir --> |"Copy Files"| chromium
    buildDir --> |"Copy Files"| firefox
    chromium --> |"Zip"| zipChr
    firefox --> |"Zip"| zipFF
```

The build process:

1. Deletes previous build outputs
2. Bundles and processes JavaScript/TypeScript using esbuild
3. Processes CSS with TailwindCSS and Autoprefixer
4. Creates separate builds for Chromium and Firefox
5. Packages each build into a zip file

### Entry Points

The main entry points that get built:

- `src/content-script/index.tsx`
- `src/background/index.ts`
- `src/options/index.tsx`
- `src/popup/index.tsx`

### Build Configuration

The build configuration optimizes the extension with:

- Tree shaking to eliminate unused code
- Minification for smaller files
- Automatic JSX transformation
- Environment variable handling
- CSS processing with TailwindCSS

### Build Commands

| Command | Purpose |
|---------|---------|
| `npm run build` | Build the extension for production |
| `npm run watch` | Watch for changes and rebuild automatically |

Sources: [build.mjs:18-49](), [build.mjs:70-107](), [package.json:4-10]()

## Code Style and Linting

The project enforces consistent code style through ESLint and Prettier.

### Linting Setup

ESLint is configured with TypeScript support and rules for React/Preact components. The project uses:

- TypeScript-specific linting (`@typescript-eslint/eslint-plugin`)
- React linting rules (`eslint-plugin-react`)
- React Hooks rules (`eslint-plugin-react-hooks`)
- Prettier integration (`eslint-config-prettier`)

### Code Style Guidelines

- The project uses Prettier for consistent formatting
- Imports are automatically organized using `prettier-plugin-organize-imports`
- Git hooks (using Husky) run linting checks before commits

### Linting Commands

| Command | Purpose |
|---------|---------|
| `npm run lint` | Check for linting issues |
| `npm run lint:fix` | Fix linting issues automatically |

Sources: [package.json:6-7](), [package.json:29-53](), [package.json:58-63]()

## Cross-Browser Compatibility

The extension supports both Chromium-based browsers and Firefox, which require different manifest versions and potentially different APIs.

```mermaid
graph TD
    subgraph "Browser Compatibility"
        code["Common Codebase"]
        polyfill["WebExtension Polyfill"]
        manifestV3["manifest.json (V3)"]
        manifestV2["manifest.v2.json (V2)"]
        chrBuild["Chromium Build"]
        ffBuild["Firefox Build"]
        
        code --> chrBuild
        code --> ffBuild
        polyfill --> |"API compatibility"| code
        manifestV3 --> chrBuild
        manifestV2 --> ffBuild
    end
```

### Manifest Versions

The extension maintains two manifest files:
- `src/manifest.json` - Manifest V3 for Chromium-based browsers
- `src/manifest.v2.json` - Manifest V2 for Firefox

The build process automatically uses the appropriate manifest for each target.

### Browser API Compatibility

The project uses the `webextension-polyfill` package to provide a consistent API across browsers. This allows the codebase to use the Promise-based WebExtension API regardless of the browser's native support.

### Building for Different Browsers

The build process creates separate directories for each target browser:

- `build/chromium/` - Contains the build for Chromium-based browsers
- `build/firefox/` - Contains the build for Firefox

Each directory includes the appropriate manifest and any browser-specific modifications.

Sources: [build.mjs:88-103](), [package.json:56]()

## Technology Stack

The extension is built using a modern JavaScript/TypeScript stack:

```mermaid
graph TD
    subgraph "Frontend Stack"
        preact["Preact/React"]
        geistUI["@geist-ui/core"]
        reactMarkdown["react-markdown"]
        tailwind["TailwindCSS"]
    end
    
    subgraph "Build Tools"
        esbuild["esbuild"]
        postcss["PostCSS"]
        typescript["TypeScript"]
    end
    
    subgraph "External Services"
        openAI["OpenAI API"]
        chatGPT["ChatGPT Web"]
    end
    
    preact --> |"UI Components"| extension
    geistUI --> |"UI Framework"| extension
    reactMarkdown --> |"Markdown Rendering"| extension
    tailwind --> |"Styling"| extension
    
    typescript --> |"Type Safety"| extension
    esbuild --> |"Build Process"| extension
    postcss --> |"CSS Processing"| extension
    
    extension["ChatGPT Extension"] --> |"Communicates with"| openAI
    extension --> |"Communicates with"| chatGPT
```

### Core Libraries

- **UI Framework**: Preact with React compatibility
- **UI Components**: Geist UI
- **Styling**: TailwindCSS
- **Content Rendering**: React Markdown with syntax highlighting

### Key Dependencies

| Dependency | Purpose |
|------------|---------|
| `preact` | Lightweight alternative to React for UI components |
| `@geist-ui/core` | UI component library |
| `eventsource-parser` | Parse server-sent events from APIs |
| `react-markdown` | Render markdown content |
| `swr` | Data fetching and caching |
| `webextension-polyfill` | Browser API compatibility layer |

Sources: [package.json:11-27]()

## Debugging Tips

### Loading an Unpacked Extension

1. Build the extension: `npm run build`
2. Open your browser's extension page:
   - Chrome: `chrome://extensions`
   - Edge: `edge://extensions`
   - Firefox: `about:debugging#/runtime/this-firefox`
3. Enable "Developer mode"
4. Load the extension:
   - For Chromium browsers: Load unpacked → select `build/chromium`
   - For Firefox: Load Temporary Add-on → select `build/firefox/manifest.json`

### Common Issues

- **Build errors**: Make sure all dependencies are installed with `npm install`
- **Manifest errors**: Check for syntax errors in the manifest files
- **Browser API issues**: Ensure compatibility differences are handled properly
- **Content script not injecting**: Check the URL patterns in the manifest

## Contributing to the Project

### Making Changes

1. Create a feature branch: `git checkout -b feature/your-feature-name`
2. Make your changes
3. Ensure linting passes: `npm run lint`
4. Build and test: `npm run build`
5. Load the extension locally and verify your changes
6. Commit your changes using conventional commit messages

### Pull Request Process

1. Push your changes to your fork of the repository
2. Create a pull request to the main repository
3. Describe your changes and their purpose
4. Wait for code review and address any feedback

The project uses Husky to run linting checks on commit, which helps maintain code quality.

Sources: [package.json:8](), [package.json:58-63]()

---

# Page: Build System

# Build System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [build.mjs](build.mjs)
- [package.json](package.json)

</details>



This document describes the build system for the ChatGPT for Google extension, focusing on how source code is transformed into browser-compatible extension packages. For information about code style and linting guidelines, see [Code Style and Linting](#5.2).

## Overview

The extension uses a modern JavaScript build system centered around ESBuild for fast and efficient bundling. The build process compiles TypeScript files, processes CSS with TailwindCSS, and packages the extension for multiple browser targets (Chromium and Firefox) with appropriate manifest versions.

Sources: [build.mjs:1-11](), [package.json:4-10]()

## Build Tools and Dependencies

The build system relies on several key tools and libraries:

| Tool | Purpose |
|------|---------|
| ESBuild | Fast JavaScript/TypeScript bundler |
| PostCSS | CSS processor |
| TailwindCSS | Utility-first CSS framework |
| Archiver | Creates ZIP archives for distribution |
| fs-extra | Enhanced file system operations |
| dotenv | Environment variable loading |

```mermaid
graph TD
    subgraph "Core Build Tools"
        ESBuild["ESBuild"]
        PostCSS["PostCSS"]
        Tailwind["TailwindCSS"]
        Archiver["Archiver"]
    end
    
    subgraph "Development Tools"
        Chokidar["Chokidar (Watch Mode)"]
        ESLint["ESLint"]
        Prettier["Prettier"]
    end
    
    subgraph "Build Scripts"
        BuildScript["build.mjs"]
        NPMScripts["npm scripts"]
    end
    
    NPMScripts --> BuildScript
    BuildScript --> ESBuild
    BuildScript --> Archiver
    ESBuild --> PostCSS
    PostCSS --> Tailwind
    NPMScripts --> Chokidar
    NPMScripts --> ESLint
    NPMScripts --> Prettier
```

Title: Build System Tool Chain

Sources: [package.json:29-56](), [build.mjs:1-9]()

## Build Process Flow

The build process follows these steps:

1. Clean the previous build directory
2. Compile and bundle JavaScript/TypeScript files using ESBuild
3. Process styles with PostCSS and TailwindCSS
4. Copy static assets to the output directory
5. Create browser-specific builds with appropriate manifest files
6. Package the builds into ZIP archives for distribution

```mermaid
flowchart TD
    Start["build()"] --> DeleteOld["deleteOldDir()"]
    DeleteOld --> RunEsbuild["runEsbuild()"]
    RunEsbuild --> CopyChromium["copyFiles() for Chromium"]
    CopyChromium --> ZipChromium["zipFolder() for Chromium"]
    ZipChromium --> CopyFirefox["copyFiles() for Firefox"]
    CopyFirefox --> ZipFirefox["zipFolder() for Firefox"]
    ZipFirefox --> End["Build Complete"]
```

Title: Build Process Function Flow

Sources: [build.mjs:14-17](), [build.mjs:18-49](), [build.mjs:51-59](), [build.mjs:61-68](), [build.mjs:70-107]()

## Build Configuration

The build configuration is defined in `build.mjs` and includes settings for bundling, processing, and packaging the extension.

### Entry Points

The build processes four main entry points:

```mermaid
graph LR
    subgraph "Entry Points"
        ContentScript["src/content-script/index.tsx"]
        Background["src/background/index.ts"]
        Options["src/options/index.tsx"]
        Popup["src/popup/index.tsx"]
    end
    
    subgraph "Output Files"
        ContentJS["content-script.js"]
        ContentCSS["content-script.css"]
        BackgroundJS["background.js"]
        OptionsJS["options.js"]
        OptionsCSS["options.css"]
        PopupJS["popup.js"]
        PopupCSS["popup.css"]
    end
    
    ContentScript --> ContentJS
    ContentScript --> ContentCSS
    Background --> BackgroundJS
    Options --> OptionsJS
    Options --> OptionsCSS
    Popup --> PopupJS
    Popup --> PopupCSS
```

Title: Build Entry Points and Outputs

Sources: [build.mjs:20-26](), [build.mjs:74-86]()

### ESBuild Configuration

ESBuild is configured with the following options:

- Bundle and minify JavaScript/TypeScript files
- Enable tree shaking to eliminate unused code
- Configure JSX handling with Preact's compatibility layer
- Define environment variables for production builds
- Process CSS using PostCSS plugin with TailwindCSS

```javascript
await esbuild.build({
  entryPoints: [
    'src/content-script/index.tsx',
    'src/background/index.ts',
    'src/options/index.tsx',
    'src/popup/index.tsx',
  ],
  bundle: true,
  outdir: outdir,
  treeShaking: true,
  minify: true,
  // ... other options
})
```

Sources: [build.mjs:18-49]()

### Static Assets

In addition to compiled JavaScript and CSS, the build copies several static assets:

| Asset Type | Description | Source |
|------------|-------------|--------|
| HTML files | Popup and options pages | src/popup/index.html, src/options/index.html |
| Images | Extension logo | src/logo.png |
| Localization | Translation files | src/_locales directory |
| Manifests | Browser-specific manifests | src/manifest.json, src/manifest.v2.json |

Sources: [build.mjs:74-86](), [build.mjs:89-102]()

## Cross-Browser Compatibility

The extension supports different browser extension platforms through distinct manifest files:

- `manifest.json` - Manifest V3 for Chromium-based browsers
- `manifest.v2.json` - Manifest V2 for Firefox

The build creates separate directories for each browser target with the appropriate manifest and common files:

```mermaid
graph TD
    subgraph "Source Files"
        CommonSrc["Common Source Files"]
        ManifestV3["src/manifest.json"]
        ManifestV2["src/manifest.v2.json"]
    end
    
    subgraph "Build Process"
        ESBuildProcess["ESBuild Process"]
        CopyProcess["Copy Static Files"]
    end
    
    subgraph "Output Directories"
        ChromiumDir["build/chromium/"]
        FirefoxDir["build/firefox/"]
    end
    
    subgraph "Distribution"
        ChromiumZip["build/chromium.zip"]
        FirefoxZip["build/firefox.zip"]
    end
    
    CommonSrc --> ESBuildProcess
    ESBuildProcess --> ChromiumDir
    ESBuildProcess --> FirefoxDir
    
    ManifestV3 --> CopyProcess
    ManifestV2 --> CopyProcess
    CopyProcess --> ChromiumDir
    CopyProcess --> FirefoxDir
    
    ChromiumDir --> ChromiumZip
    FirefoxDir --> FirefoxZip
```

Title: Cross-Browser Build Architecture

Sources: [build.mjs:89-92](), [build.mjs:97-100](), [build.mjs:94](), [build.mjs:102]()

## Environment Variables

The build system supports environment variables through dotenv:

- `NODE_ENV`: Set to "production" for production builds
- `AXIOM_TOKEN`: Token for Axiom analytics service

These variables are defined in the ESBuild configuration and made available to the application code:

```javascript
define: {
  'process.env.NODE_ENV': '"production"',
  'process.env.AXIOM_TOKEN': JSON.stringify(process.env.AXIOM_TOKEN || 'UNDEFINED'),
}
```

Sources: [build.mjs:10](), [build.mjs:31-34]()

## Development Workflow

The extension provides several npm scripts for development:

| Script | Command | Purpose |
|--------|---------|---------|
| `build` | `node build.mjs` | Build the extension for all targets |
| `watch` | `chokidar src -c 'npm run build'` | Watch for changes and rebuild automatically |
| `lint` | `eslint --ext .js,.mjs,.jsx .` | Run ESLint to check code quality |
| `lint:fix` | `eslint --ext .js,.mjs,.jsx . --fix` | Run ESLint and automatically fix issues |

The watch mode uses Chokidar to monitor the source directory and trigger rebuilds when files change, facilitating rapid development iterations.

Sources: [package.json:4-10](), [package.json:38]()

## Complete Build Pipeline

This diagram represents the complete build pipeline from source files to distribution packages:

```mermaid
graph TD
    subgraph "Source Files"
        TSX["TypeScript/TSX Files"]
        CSS["CSS/SCSS Files"]
        HTML["HTML Files"]
        Assets["Static Assets"]
        Locales["Localization Files"]
        ManifestV3["manifest.json"]
        ManifestV2["manifest.v2.json"]
    end
    
    subgraph "Build Functions"
        BuildMain["build()"]
        DeleteDir["deleteOldDir()"]
        ESBuildRun["runEsbuild()"]
        CopyFiles["copyFiles()"]
        ZipFolder["zipFolder()"]
    end
    
    subgraph "Build Tools"
        ESBuild["ESBuild"]
        PostCSSPlugin["PostCSS Plugin"]
        TailwindPlugin["Tailwind Plugin"]
        FSExtra["fs-extra"]
        ArchiverTool["Archiver"]
    end
    
    subgraph "Output Files"
        BuildDir["build/ Directory"]
        ChromiumDir["build/chromium/"]
        FirefoxDir["build/firefox/"]
        ChromiumZip["chromium.zip"]
        FirefoxZip["firefox.zip"]
    end
    
    BuildMain --> DeleteDir
    DeleteDir --> ESBuildRun
    ESBuildRun --> CopyFiles
    CopyFiles --> ZipFolder
    
    TSX --> ESBuild
    CSS --> PostCSSPlugin
    PostCSSPlugin --> TailwindPlugin
    
    ESBuild --> BuildDir
    TailwindPlugin --> BuildDir
    HTML --> CopyFiles
    Assets --> CopyFiles
    Locales --> CopyFiles
    ManifestV3 --> CopyFiles
    ManifestV2 --> CopyFiles
    
    CopyFiles --> ChromiumDir
    CopyFiles --> FirefoxDir
    
    ChromiumDir --> ArchiverTool
    FirefoxDir --> ArchiverTool
    
    ArchiverTool --> ChromiumZip
    ArchiverTool --> FirefoxZip
```

Title: Complete Build Pipeline

Sources: [build.mjs:14-107](), [package.json:4-10]()

---

# Page: Code Style and Linting

# Code Style and Linting

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.eslintrc.json](.eslintrc.json)
- [.husky/pre-commit](.husky/pre-commit)
- [.prettierignore](.prettierignore)
- [package.json](package.json)

</details>



This page documents the code style guidelines and linting configuration used in the ChatGPT for Google extension. It describes the tools, configurations, and workflows that ensure code quality and consistency across the codebase. For information about the build process, see [Build System](#5.1).

## Overview

The ChatGPT for Google extension enforces code quality and consistent formatting through a combination of ESLint, Prettier, TypeScript, and automated pre-commit hooks. This setup ensures that all code follows the same style conventions and catches potential issues before they make it into the codebase.

Sources: [package.json:4-9](), [package.json:29-56]()

## Linting Tools and Configuration

### ESLint Configuration

The project uses ESLint as the primary linting tool with the following configuration:

```mermaid
graph TD
    subgraph "ESLint Configuration"
        Parser["TypeScript ESLint Parser"]
        Env["Browser Environment"]
        
        subgraph "Plugins"
            TSPlugin["@typescript-eslint"]
        end
        
        subgraph "Extensions"
            ESRecom["eslint:recommended"]
            TSRecom["plugin:@typescript-eslint/recommended"]
            ReactRecom["plugin:react/recommended"]
            ReactHooks["plugin:react-hooks/recommended"]
            PrettierExt["prettier"]
        end
        
        subgraph "Custom Rules"
            ReactInJSX["react/react-in-jsx-scope: off"]
        end
        
        Ignores["Ignore Patterns: build/**"]
    end
```

The ESLint configuration sets up a robust linting environment specifically tailored for a React/TypeScript browser extension:

- Uses the TypeScript ESLint parser to properly analyze TypeScript code
- Sets browser environment for appropriate global variables
- Integrates TypeScript-specific rules through @typescript-eslint plugin
- Includes recommended configurations for React and React Hooks
- Disables the requirement for importing React in JSX files
- Ignores the build directory from linting

Sources: [.eslintrc.json:1-23]()

### Prettier Integration

Prettier is used for consistent code formatting and works together with ESLint:

```mermaid
graph TD
    subgraph "Prettier Configuration"
        PrettierCore["Prettier Core"]
        PrettierIgnore["Ignored Paths: build/"]
        OrganizeImports["prettier-plugin-organize-imports"]
        ESLintPrettier["eslint-config-prettier"]
    end
    
    PrettierCore --> OrganizeImports
    ESLintPrettier --> PrettierCore
```

The Prettier setup includes:

- Automatic code formatting according to predefined rules
- Import statement organization through a dedicated plugin
- Integration with ESLint to avoid rule conflicts
- Ignoring generated files in the build directory

Sources: [package.json:51-52](), [.prettierignore:1]()

## Automated Quality Enforcement

### Pre-commit Hooks

The project uses Husky and lint-staged to enforce code quality at commit time:

```mermaid
graph LR
    subgraph "Pre-commit Workflow"
        GitCommit["Git Commit Initiated"]
        Husky["Husky Pre-commit Hook"]
        LintStaged["lint-staged"]
        
        subgraph "Staged JS/TS Files"
            Prettier["prettier --write"]
            ESLint["eslint --fix"]
        end
        
        Success["Commit Proceeds"]
        Failure["Commit Blocked"]
    end
    
    GitCommit --> Husky
    Husky --> LintStaged
    LintStaged --> Prettier
    Prettier --> ESLint
    ESLint -->|Passes| Success
    ESLint -->|Fails| Failure
```

This automated workflow:

1. Intercepts commits using Husky's pre-commit hook
2. Uses lint-staged to process only the files being committed
3. First formats the code with Prettier
4. Then runs ESLint to fix any fixable issues and detect any remaining problems
5. Blocks the commit if issues remain, allowing only clean code to be committed

Sources: [package.json:8](), [package.json:47-48](), [package.json:58-63](), [.husky/pre-commit:1-4]()

## NPM Scripts for Linting

The project provides several npm scripts for linting:

| Script | Command | Purpose |
|--------|---------|---------|
| `lint` | `eslint --ext .js,.mjs,.jsx .` | Check for linting issues |
| `lint:fix` | `eslint --ext .js,.mjs,.jsx . --fix` | Fix automatic linting issues |
| `prepare` | `husky install` | Set up git hooks during development |

To run a linting check:
```
npm run lint
```

To automatically fix issues:
```
npm run lint:fix
```

Sources: [package.json:4-9]()

## Linting Rules and Standards

The codebase follows multiple standard rule sets, carefully integrated to work together:

```mermaid
graph TD
    subgraph "Linting Rule Hierarchy"
        Base["ESLint Recommended Rules"]
        TS["TypeScript ESLint Recommended"]
        React["React Recommended Rules"]
        ReactHooks["React Hooks Rules"]
        Prettier["Prettier Format Rules"]
        Custom["Custom Project Rules"]
    end
    
    Base --> TS
    TS --> React
    React --> ReactHooks
    ReactHooks --> Prettier
    Prettier --> Custom
```

The rule hierarchy ensures:

1. Basic JavaScript best practices from ESLint's recommended rules
2. TypeScript-specific enhancements for type safety
3. React-specific patterns and conventions
4. React Hooks rules to prevent common pitfalls
5. Prettier formatting standards
6. Custom overrides specific to this project

Sources: [.eslintrc.json:7-13](), [.eslintrc.json:19-21]()

## Developer Workflow Integration

The linting system is deeply integrated into the development workflow of the extension:

```mermaid
graph TD
    subgraph "Development Workflow"
        Code["Write Code"]
        Editor["Editor with ESLint/Prettier Integration"]
        ManualLint["Manual Linting: npm run lint"]
        Commit["Git Commit"]
        PreCommit["Pre-commit Hook: Husky + lint-staged"]
        Push["Push Clean Code"]
    end
    
    Code --> Editor
    Editor -->|Realtime Feedback| Code
    Code --> ManualLint
    ManualLint -->|Fix Issues| Code
    Code --> Commit
    Commit --> PreCommit
    PreCommit -->|Pass| Push
    PreCommit -->|Fail| Code
```

This workflow ensures:

1. Developers get immediate feedback in their editor
2. Manual linting can be performed during development
3. The pre-commit hook catches any remaining issues
4. Only code that passes all linting rules is committed

Sources: [package.json:4-9](), [.husky/pre-commit:1-4]()

## TypeScript Integration

The linting system is specifically configured to work with TypeScript:

| Component | Purpose |
|-----------|---------|
| `@typescript-eslint/parser` | Parses TypeScript for ESLint |
| `@typescript-eslint/eslint-plugin` | Provides TypeScript-specific rules |
| `typescript` | Core TypeScript compiler |
| `prettier-plugin-organize-imports` | Organizes imports using TypeScript's import organizer |

This integration ensures type-safe code and leverages TypeScript's advanced features while maintaining code quality.

Sources: [package.json:34-35](), [package.json:52](), [package.json:55]()

## Summary

The Code Style and Linting system in the ChatGPT for Google extension provides a robust framework for maintaining code quality. It combines industry-standard tools like ESLint and Prettier with TypeScript support and automated quality gates to ensure consistent, maintainable, and error-free code.

---

# Page: Cross-Browser Compatibility

# Cross-Browser Compatibility

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [build.mjs](build.mjs)
- [src/manifest.json](src/manifest.json)
- [src/manifest.v2.json](src/manifest.v2.json)

</details>



## Purpose and Scope

This document explains how the ChatGPT for Google extension achieves compatibility across different browsers, primarily focusing on the differences between Chromium-based browsers (Chrome, Edge, Brave) and Firefox. It covers the extension's manifest structure, build process, and the techniques used to maintain a single codebase that works across browser platforms.

For information about the overall build system, see [Build System](#5.1).

## Browser Extension Manifest Versions

The extension supports two different browser extension manifest versions:

1. **Manifest V3** - Used for Chromium-based browsers (Chrome, Edge, Brave)
2. **Manifest V2** - Used for Firefox

### Key Differences Between Manifest Versions

| Feature | Manifest V3 (Chromium) | Manifest V2 (Firefox) |
|---------|------------------------|------------------------|
| Manifest version declaration | `"manifest_version": 3` | `"manifest_version": 2` |
| Background script implementation | Service Worker (`"service_worker": "background.js"`) | Background Scripts Array (`"scripts": ["background.js"]`) |
| Browser action | `"action": { "default_popup": "popup.html" }` | `"browser_action": { "default_popup": "popup.html" }` |
| Permissions structure | Separates host permissions and general permissions | Combines all permissions in one array |

**Example from Manifest V3 (Chromium):**
```json
"host_permissions": ["https://*.openai.com/"],
"permissions": ["storage"],
"background": {
  "service_worker": "background.js"
},
"action": {
  "default_popup": "popup.html"
}
```

**Example from Manifest V2 (Firefox):**
```json
"permissions": ["storage", "https://*.openai.com/"],
"background": {
  "scripts": ["background.js"]
},
"browser_action": {
  "default_popup": "popup.html"
}
```

Sources: [src/manifest.json:6-19](), [src/manifest.v2.json:6-19]()

## Build Process for Cross-Browser Compatibility

The extension uses a dedicated build process to generate browser-specific versions from a single codebase.

### Build Process Diagram

```mermaid
flowchart TD
    subgraph "Source Code"
        direction LR
        SRC["Source Files"]
        MV3["manifest.json (V3)"]
        MV2["manifest.v2.json (V2)"]
    end

    subgraph "Build Process"
        direction TB
        ESB["ESBuild Bundling"]
        COPY["Copy Common Files"]
        
        subgraph "Chrome Build"
            direction LR
            CHROME["Add Manifest V3"]
            CZIP["Create ZIP Archive"]
        end
        
        subgraph "Firefox Build"
            direction LR
            FIREFOX["Add Manifest V2"]
            FZIP["Create ZIP Archive"]
        end
    end

    subgraph "Output"
        direction TB
        CHROMEOUT["./build/chromium.zip"]
        FFOUT["./build/firefox.zip"]
    end

    SRC --> ESB
    MV3 --> CHROME
    MV2 --> FIREFOX
    ESB --> COPY
    COPY --> CHROME
    COPY --> FIREFOX
    CHROME --> CZIP
    FIREFOX --> FZIP
    CZIP --> CHROMEOUT
    FZIP --> FFOUT
```

The build script (`build.mjs`) performs the following steps:

1. Compiles and bundles source files using ESBuild
2. Creates separate directories for Chromium and Firefox builds
3. Copies common files to both directories
4. Adds the appropriate manifest file to each directory
5. Creates ZIP archives for distribution

Key parts of the build script:

```javascript
// Common files used by both browser versions
const commonFiles = [
  { src: 'build/content-script/index.js', dst: 'content-script.js' },
  { src: 'build/content-script/index.css', dst: 'content-script.css' },
  { src: 'build/background/index.js', dst: 'background.js' },
  // ...other common files
]

// Chromium build with Manifest V3
await copyFiles(
  [...commonFiles, { src: 'src/manifest.json', dst: 'manifest.json' }],
  `./${outdir}/chromium`,
)

// Firefox build with Manifest V2
await copyFiles(
  [...commonFiles, { src: 'src/manifest.v2.json', dst: 'manifest.json' }],
  `./${outdir}/firefox`,
)
```

Sources: [build.mjs:74-102]()

## Manifest Structure and Content

Both manifest files contain the same content scripts, permissions (though structured differently), and extension metadata. The key difference is in how browser-specific features are implemented.

### Common Elements Between Manifest Versions

```mermaid
graph TD
    subgraph "Common Elements"
        NAME["Extension Name"]
        DESC["Extension Description"]
        LOCALE["Default Locale"]
        VERSION["Extension Version"]
        ICONS["Extension Icons"]
        OPTS["Options UI Config"]
        CONTENT["Content Scripts Config"]
    end

    subgraph "Browser-Specific Elements"
        subgraph "Manifest V3 (Chromium)"
            MV3_PERM["host_permissions & permissions"]
            MV3_BG["service_worker"]
            MV3_ACTION["action"]
        end
        
        subgraph "Manifest V2 (Firefox)"
            MV2_PERM["permissions (combined)"]
            MV2_BG["scripts array"]
            MV2_ACTION["browser_action"]
        end
    end

    NAME --> MV3_PERM
    NAME --> MV2_PERM
    DESC --> MV3_BG
    DESC --> MV2_BG
    LOCALE --> MV3_ACTION
    LOCALE --> MV2_ACTION
```

Sources: [src/manifest.json:1-12](), [src/manifest.v2.json:1-12]()

### Content Scripts Configuration

Both manifest versions use identical content script configurations, which include a large list of supported search engine URLs and the scripts/CSS to be injected.

The content scripts section is particularly extensive, as it includes URL patterns for Google Search across many country-specific domains (google.com, google.co.uk, etc.) as well as other search engines like Bing, Yahoo, DuckDuckGo, and more.

Sources: [src/manifest.json:25-237](), [src/manifest.v2.json:24-236]()

## Extension Component Structure

The following diagram shows how the extension components are organized and how they interact with browser APIs:

```mermaid
graph TD
    subgraph "Extension Components"
        CONTENT["Content Script\n(content-script.js)"]
        BACKGROUND["Background Service\n(background.js)"]
        POPUP["Popup UI\n(popup.html/js)"]
        OPTIONS["Options UI\n(options.html/js)"]
    end
    
    subgraph "Browser API Interaction"
        subgraph "Chromium Browsers"
            CHROME_API["chrome.* API"]
        end
        
        subgraph "Firefox Browsers"
            FF_API["browser.* API"]
        end
    end
    
    CONTENT --> CHROME_API
    CONTENT --> FF_API
    BACKGROUND --> CHROME_API
    BACKGROUND --> FF_API
    POPUP --> CHROME_API
    POPUP --> FF_API
    OPTIONS --> CHROME_API
    OPTIONS --> FF_API
```

Sources: [src/manifest.json:15-24](), [src/manifest.v2.json:14-23]()

## Browser API Compatibility

While not explicitly shown in the provided code samples, browser extensions typically need to handle API differences between browsers. The main differences are:

1. **API Namespace**: Chrome uses the `chrome.*` namespace, while Firefox uses the `browser.*` namespace
2. **Promise vs. Callback**: Firefox APIs use Promises, while Chrome traditionally uses callbacks
3. **Storage API**: Both use similar storage APIs but with slightly different implementations

### Common API Compatibility Pattern

A typical approach (which may be used in this extension) is to use a compatibility layer:

```javascript
// Example of a common pattern (not from the actual code)
const browserAPI = typeof chrome !== 'undefined' ? chrome : browser;
```

This allows the code to work in both browser environments without duplicating logic.

## Testing and Deployment Workflow

```mermaid
flowchart LR
    CODE["Source Code"] --> BUILD["Build Process"]
    BUILD --> CHROME["Chromium Build"]
    BUILD --> FF["Firefox Build"]
    CHROME --> TEST_CHROME["Test in Chrome"]
    FF --> TEST_FF["Test in Firefox"]
    TEST_CHROME --> DEPLOY_CHROME["Deploy to Chrome Web Store"]
    TEST_FF --> DEPLOY_FF["Deploy to Firefox Add-ons"]
```

The build and deployment process ensures that:

1. The same core functionality is available in both browser versions
2. Each browser version uses the appropriate manifest version and APIs
3. Both extensions can be uploaded to their respective stores

Sources: [build.mjs:70-107]()

## Summary

The ChatGPT for Google extension achieves cross-browser compatibility by:

1. Maintaining two separate manifest files (V2 and V3) for different browser platforms
2. Using a build process that creates browser-specific versions from a single codebase
3. Following browser extension standards and best practices
4. Leveraging the same content scripts, background services, and UI components across versions

This approach allows the extension to function consistently across Chrome, Firefox, and other browsers while complying with each browser's extension platform requirements.

Sources: [src/manifest.json](), [src/manifest.v2.json](), [build.mjs]()

---

# Page: Analytics and Feedback System

# Analytics and Feedback System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [src/analytics.ts](src/analytics.ts)
- [src/content-script/ChatGPTQuery.tsx](src/content-script/ChatGPTQuery.tsx)
- [src/content-script/utils.ts](src/content-script/utils.ts)

</details>



## Purpose and Scope

This document describes the analytics and feedback components in the ChatGPT for Google extension. The system provides mechanisms for tracking usage, collecting user feedback on responses, and encouraging users to rate the extension. These components work together to improve the user experience and help the developers understand how the extension is being used.

For information about user configuration options, see [User Configuration](#4).

## Analytics System

The analytics system is designed to track user interactions with the extension to provide insights into usage patterns.

### Event Capturing Architecture

The core of the analytics system is the `captureEvent` function defined in `src/analytics.ts`, which appears to be a placeholder for future implementation:

```mermaid
graph TD
    A["User Interaction"] --> B["captureEvent(event, properties)"]
    B --> C["TODO - Not yet implemented"]
    
    D["Extension Components"] -->|"Call"| B
    D -->|"Example"| E["ChatGPTQuery\nOn successful answer"]
```

Currently, this function is a stub with a TODO comment, indicating that the analytics implementation is planned but not yet completed.

Sources: [src/analytics.ts]()

### Current Implementation

Despite being incomplete, the `captureEvent` function is already used in the codebase:

- In the `ChatGPTQuery` component, when a successful answer is displayed, it captures a 'show_answer' event with contextual information:

```javascript
useEffect(() => {
  if (status === 'success') {
    captureEvent('show_answer', { host: location.host, language: navigator.language })
  }
}, [props.question, status])
```

This tracking occurs when the query status changes to 'success', indicating that an answer was successfully generated and displayed to the user.

```mermaid
graph TD
    A["ChatGPTQuery Component"] --> B["Answer Status = 'success'"]
    B --> C["captureEvent('show_answer',\n{\n  host: location.host,\n  language: navigator.language\n})"]
```

The captured event includes:
- Event name: 'show_answer'
- Properties:
  - `host`: The current website host (e.g., 'www.google.com')
  - `language`: The user's browser language setting

Sources: [src/content-script/ChatGPTQuery.tsx:70-74]()

## User Feedback System

The user feedback system allows users to provide opinions on the quality of ChatGPT responses.

### Implementation

The feedback system is implemented through the `ChatGPTFeedback` component, which is integrated into each ChatGPT response UI. This component receives three key props:

- `messageId`: Identifier for the specific message
- `conversationId`: Identifier for the conversation
- `answerText`: The text content of the answer

```mermaid
graph TD
    A["ChatGPTQuery Component"] --> B["Render ChatGPTFeedback"]
    B --> C["Props:\n- messageId\n- conversationId\n- answerText"]
    C --> D["User submits feedback"]
```

The component is rendered as part of the header for ChatGPT responses:

```jsx
<div className="gpt-header">
  <span className="font-bold">ChatGPT</span>
  <span className="cursor-pointer leading-[0]" onClick={openOptionsPage}>
    <GearIcon size={14} />
  </span>
  <ChatGPTFeedback
    messageId={answer.messageId}
    conversationId={answer.conversationId}
    answerText={answer.text}
  />
</div>
```

This UI likely provides thumbs up/down buttons or similar mechanisms for users to rate the quality of responses.

Sources: [src/content-script/ChatGPTQuery.tsx:80-93]()

## Rating Tip System

The extension includes a mechanism to encourage users to rate the extension in the Chrome Web Store after they've used it a few times.

### Implementation

The rating tip system is implemented through the `shouldShowRatingTip` function in `src/content-script/utils.ts`. This function determines whether to show a rating prompt based on how many times the user has used the extension:

```javascript
export async function shouldShowRatingTip() {
  const { ratingTipShowTimes = 0 } = await Browser.storage.local.get('ratingTipShowTimes')
  if (ratingTipShowTimes >= 5) {
    return false
  }
  await Browser.storage.local.set({ ratingTipShowTimes: ratingTipShowTimes + 1 })
  return ratingTipShowTimes >= 2
}
```

The function:
1. Retrieves the current count from local storage (`ratingTipShowTimes`)
2. If the count is 5 or more, it returns `false` (don't show the tip)
3. Increments the counter for future checks
4. Returns `true` if the counter is 2 or more (i.e., show the tip on the 3rd, 4th, and 5th uses)

```mermaid
flowchart TD
    A["ChatGPTQuery Component"] -->|"Check if rating tip should show"| B["shouldShowRatingTip()"]
    B -->|"Get counter from storage"| C["Browser.storage.local.get('ratingTipShowTimes')"]
    C -->|"Counter ≥ 5"| D["Return false (Don't show)"]
    C -->|"Counter < 5"| E["Increment counter"]
    E -->|"Counter ≥ 2"| F["Return true (Show tip)"]
    E -->|"Counter < 2"| G["Return false (Don't show)"]
```

Sources: [src/content-script/utils.ts:27-34]()

### User Experience

In the `ChatGPTQuery` component, the rating tip display logic is implemented:

```javascript
useEffect(() => {
  shouldShowRatingTip().then((show) => setShowTip(show))
}, [])
```

When `shouldShowRatingTip()` returns `true` (between the 3rd and 5th usage), and the answer has completed loading, a prompt is displayed below the ChatGPT response:

```jsx
{done && showTip && (
  <p className="italic mt-2">
    Enjoy this extension? Give us a 5-star rating at{' '}
    <a
      href="https://chatgpt4google.com/chrome?utm_source=rating_tip"
      target="_blank"
      rel="noreferrer"
    >
      Chrome Web Store
    </a>
  </p>
)}
```

This encourages satisfied users to provide positive ratings, which can improve the extension's visibility and adoption.

```mermaid
graph TD
    A["Answer finished loading (done=true)"] --> B{"showTip?"}
    B -->|"Yes (3rd-5th use)"| C["Display rating prompt"]
    B -->|"No (1st-2nd or 6th+ use)"| D["No rating prompt shown"]
    C -->|"User clicks link"| E["Navigate to Chrome Web Store\nwith UTM tracking parameter"]
```

Note that the link to the Chrome Web Store includes a UTM tracking parameter (`utm_source=rating_tip`), which allows the developers to track how many users navigate to the store from this rating prompt.

Sources: [src/content-script/ChatGPTQuery.tsx:66-68](), [src/content-script/ChatGPTQuery.tsx:97-108]()

## Data Storage

The rating tip system uses browser storage to maintain state between sessions:

```mermaid
graph TD
    A["shouldShowRatingTip()"] -->|"Read"| B["Browser.storage.local"]
    B -->|"Get"| C["ratingTipShowTimes"]
    A -->|"Write"| B
    B -->|"Set"| D["ratingTipShowTimes + 1"]
```

This ensures that the rating prompt is shown only during the specified usage count range (3rd to 5th use), even if the user closes and reopens the browser between uses.

Sources: [src/content-script/utils.ts:27-34]()

## Integration with Content Script and UI

The following diagram shows how the analytics and feedback systems are integrated with the content script and UI components:

```mermaid
graph TD
    A["User visits search page"] --> B["Content script injects"]
    B --> C["ChatGPTQuery component renders"]
    C -->|"Query succeeds"| D["Answer displayed"]
    D --> E["Analytics: captureEvent('show_answer')"]
    D --> F["ChatGPTFeedback component rendered"]
    D -->|"Answer finished loading"| G{"shouldShowRatingTip()"}
    G -->|"true"| H["Display rating prompt"]
    G -->|"false"| I["No rating prompt"]
    F -->|"User submits feedback"| J["Feedback data sent"]
```

This diagram illustrates how the analytics and feedback systems are integrated into the user experience flow, capturing events and providing feedback mechanisms at the appropriate points in the interaction.

Sources: [src/content-script/ChatGPTQuery.tsx]()

## System Relationships

The following diagram shows the relationship between the analytics, feedback, and rating components:

```mermaid
graph TD
    subgraph "Analytics and Feedback System"
        A["captureEvent()"] -->|"Tracks"| B["User interactions"]
        C["ChatGPTFeedback"] -->|"Collects"| D["User opinions on answers"]
        E["shouldShowRatingTip()"] -->|"Controls"| F["Rating prompt display"]
    end
    
    subgraph "Integration Points"
        G["ChatGPTQuery Component"] -->|"Uses"| A
        G -->|"Renders"| C
        G -->|"Calls"| E
    end
    
    subgraph "Storage"
        H["Browser.storage.local"] -->|"Stores"| I["ratingTipShowTimes"]
    end
    
    E -->|"Reads/Writes"| H
```

This diagram shows how the three main components of the analytics and feedback system work together and integrate with the rest of the extension.

Sources: [src/analytics.ts](), [src/content-script/ChatGPTQuery.tsx](), [src/content-script/utils.ts]()

---

# Page: Promotional Features

# Promotional Features

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/content-script/ChatGPTFeedback.tsx](src/content-script/ChatGPTFeedback.tsx)
- [src/content-script/Promotion.tsx](src/content-script/Promotion.tsx)
- [src/content-script/styles.scss](src/content-script/styles.scss)

</details>



This document describes the promotional features system within the ChatGPT for Google extension. The promotional features allow the extension to display targeted promotional content to users alongside ChatGPT responses in search results. This page covers the implementation, data structure, rendering, and analytics tracking of promotional content in the extension.

## Overview

The promotional features system provides a flexible framework for displaying promotional cards to users. These promotions typically appear below the ChatGPT response content and can include images, text, and clickable links. The system includes analytics tracking to monitor user engagement with promotional content.

```mermaid
graph TD
    subgraph "Promotional System Components"
        PromotionComponent["Promotion Component"]
        PromotionData["PromotionResponse Data"]
        AnalyticsModule["Analytics Module"]
        PromotionStyles["Promotion Styling"]
    end
    
    subgraph "Integration Points"
        ContentScript["Content Script"]
        ChatGPTCard["ChatGPT Card"]
    end
    
    ContentScript --> ChatGPTCard
    ChatGPTCard --> PromotionComponent
    PromotionData --> PromotionComponent
    PromotionComponent --> AnalyticsModule
    PromotionStyles --> PromotionComponent
```

Sources: [src/content-script/Promotion.tsx:1-55](), [src/content-script/styles.scss:26-33]()

## Promotion Component Architecture

The promotional feature is primarily implemented through the `Promotion` React component. This component receives promotion data and renders a styled card with the promotional content.

```mermaid
classDiagram
    class Promotion {
        +Props: data
        +capturePromotionClick()
        +render()
    }
    
    class PromotionResponse {
        +url: string
        +image?: {url: string, size?: number}
        +title?: string
        +text?: string
        +footer?: {text: string}
        +label?: {text: string, url: string}
    }
    
    Promotion --> PromotionResponse: uses
```

The `Promotion` component takes structured data and transforms it into a visual promotional card. When a user clicks on the promotion, the component captures this interaction through the analytics system.

Sources: [src/content-script/Promotion.tsx:1-55]()

## Data Structure and Visual Elements

The promotional content is determined by the `PromotionResponse` data structure, which allows for a flexible configuration of visual elements:

| Property | Type | Purpose |
|----------|------|---------|
| `url` | string | Target URL when the promotion is clicked |
| `image` | object (optional) | Promotional image with URL and size properties |
| `title` | string (optional) | Bold heading text for the promotion |
| `text` | string (optional) | Main descriptive text content |
| `footer` | object (optional) | Footer text, typically displayed with underline |
| `label` | object (optional) | Call-to-action button or label with its own URL |

The component conditionally renders each of these elements based on their presence in the data:

```mermaid
graph TD
    subgraph "Promotion Component Rendering"
        Promotion["Promotion Component"]
        PromotionLink["Outer Link Element"]
        
        subgraph "Conditional Elements"
            ImageElement["Image Element (if data.image exists)"]
            TitleElement["Title Element (if data.title exists)"]
            TextElement["Text Element (if data.text exists)"]
            FooterElement["Footer Element (if data.footer exists)"]
            LabelElement["Label Element (if data.label exists)"]
        end
        
        Promotion --> PromotionLink
        PromotionLink --> ImageElement
        PromotionLink --> TitleElement
        PromotionLink --> TextElement
        PromotionLink --> FooterElement
        PromotionLink --> LabelElement
    end
```

Sources: [src/content-script/Promotion.tsx:15-51]()

## Styling and Visual Presentation

The promotional content is styled to match the overall design of the ChatGPT card while clearly indicating its promotional nature. Key styling aspects include:

1. The entire promotion is wrapped in an anchor tag with class `gpt-promotion-link`
2. The promotion uses the `chat-gpt-card` styling for consistent visual appearance
3. The card has additional `gpt-promotion` class for promotion-specific styling
4. Images are rendered with specified dimensions
5. Title text is displayed in bold font
6. Footer text is displayed with underline and smaller text size
7. Label elements are styled as bordered buttons

The styles ensure that promotions maintain a consistent appearance with the rest of the extension's UI while being distinguishable as promotional content.

```mermaid
graph TD
    subgraph "Promotion Styling Hierarchy"
        GPTPromotionLink["gpt-promotion-link"]
        ChatGPTCard["chat-gpt-card"]
        FlexRow["flex flex-row gap-2 mt-5"]
        GPTPromotion["gpt-promotion"]
        
        GPTPromotionLink --> ChatGPTCard
        ChatGPTCard --> FlexRow
        ChatGPTCard --> GPTPromotion
        
        FlexColumn["flex flex-col justify-between"]
        FontBold["font-bold"]
        TextXS["text-xs underline"]
        
        FlexRow --> FlexColumn
        FlexColumn --> FontBold
        FlexColumn --> TextXS
    end
```

Sources: [src/content-script/styles.scss:26-33](), [src/content-script/Promotion.tsx:22-49]()

## Analytics Integration

The promotional feature includes analytics tracking to monitor user engagement. When a user clicks on a promotion, the system captures this interaction through the `captureEvent` function:

```mermaid
sequenceDiagram
    participant User
    participant Promotion as "Promotion Component"
    participant Analytics as "Analytics Module"
    
    User->>Promotion: Clicks promotion
    Promotion->>Analytics: captureEvent('click_promotion', {link: data.url})
    Note over Analytics: Tracks user interaction
```

The analytics tracking is implemented in the `capturePromotionClick` callback function, which is triggered when a user clicks on either the main promotional link or the label button.

Sources: [src/content-script/Promotion.tsx:10-12](), [src/content-script/Promotion.tsx:19](), [src/content-script/Promotion.tsx:43]()

## Rendering Flow

Here's how the promotional content gets rendered within the extension:

```mermaid
flowchart TD
    subgraph "Rendering Process"
        A["Extension receives PromotionResponse data"]
        B["Promotion component receives data as props"]
        C["Component renders conditional elements based on data"]
        D["CSS styles are applied for visual presentation"]
        E["Event handlers are attached for analytics"]
        F["Promotion displayed to user in the UI"]
    end
    
    A --> B --> C --> D --> E --> F
```

The promotional content typically appears below the ChatGPT response in the search results page, providing additional context or related services to the user.

Sources: [src/content-script/Promotion.tsx:1-55]()

## Key Implementation Details

The Promotion component is designed with several important features:

1. **Conditional Rendering**: Each element of the promotion (image, title, text, etc.) is conditionally rendered based on the data provided, allowing for flexible promotion configurations.

2. **Responsive Layout**: The component uses flexbox layout (`flex flex-row` and `flex flex-col`) to create a responsive design that adapts to different content sizes.

3. **Nested Links**: The implementation allows for both the entire promotion to be clickable (leading to `data.url`) and an optional separate label/button element (leading to `data.label.url`).

4. **Analytics on Multiple Elements**: The component attaches analytics tracking to both the main promotional link and the optional label button.

5. **Semantic Styling**: The promotion uses semantic class names (`gpt-promotion-link`, `gpt-promotion`) for clear styling targets and potential future styling changes.

Sources: [src/content-script/Promotion.tsx:15-51](), [src/content-script/styles.scss:26-33]()

## Usage in the Extension

The Promotion component fits into the broader extension architecture as an optional display element in the search results page. It's typically rendered after the ChatGPT response content, providing a way to suggest related tools, services, or content to users based on their search queries.

```mermaid
graph TD
    subgraph "Component Hierarchy"
        ContentScript["Content Script"]
        ChatGPTContainer["ChatGPT Container"]
        ChatGPTCard["ChatGPT Card"]
        ChatGPTQuery["ChatGPT Query Component"]
        ChatGPTAnswer["ChatGPT Answer"]
        PromotionComponent["Promotion Component"]
        FeedbackComponent["Feedback Component"]
        
        ContentScript --> ChatGPTContainer
        ChatGPTContainer --> ChatGPTCard
        ChatGPTCard --> ChatGPTQuery
        ChatGPTCard --> ChatGPTAnswer
        ChatGPTCard --> PromotionComponent
        ChatGPTCard --> FeedbackComponent
    end
```

The promotional system provides a non-intrusive way to display relevant content to users while maintaining the primary focus on the ChatGPT responses to search queries.

Sources: [src/content-script/Promotion.tsx:1-55](), [src/content-script/ChatGPTFeedback.tsx:1-84]()
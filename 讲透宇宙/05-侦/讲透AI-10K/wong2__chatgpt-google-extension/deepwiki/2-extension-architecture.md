<!-- source: DeepWiki mcp.deepwiki.com · repo wong2/chatgpt-google-extension · page 2 Extension Architecture · fetched 2026-11-19 -->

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


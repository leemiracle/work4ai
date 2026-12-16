<!-- source: DeepWiki mcp.deepwiki.com · repo wong2/chatgpt-google-extension · page 1 Overview · fetched 2026-11-19 -->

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


<!-- source: DeepWiki mcp.deepwiki.com · repo ChatGPTBox-dev/chatGPTBox · page 7 User Interface Components · fetched 2026-11-19 -->

# User Interface Components

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/components/ConversationCard/index.jsx](src/components/ConversationCard/index.jsx)
- [src/components/ConversationItem/index.jsx](src/components/ConversationItem/index.jsx)
- [src/components/InputBox/index.jsx](src/components/InputBox/index.jsx)
- [src/components/ReadButton/index.jsx](src/components/ReadButton/index.jsx)
- [src/components/index.mjs](src/components/index.mjs)
- [src/content-script/styles.scss](src/content-script/styles.scss)

</details>



This document covers the user interface components that make up the ChatGPTBox browser extension's visual and interactive elements. These components handle user interactions, display conversations, and provide the main interface between users and AI services.

For information about the underlying conversation logic and AI service integration, see [Conversation Interface](#4.3). For details about site-specific UI adaptations, see [Site Adaptations](#6).

## Component Architecture Overview

The ChatGPTBox UI is built using React (and Preact) components that follow a hierarchical structure. The main components handle different aspects of the user experience, from conversation display to text selection tools.

```mermaid
graph TD
    subgraph "Core UI Components"
        ConversationCard["ConversationCard<br/>Main chat interface"]
        FloatingToolbar["FloatingToolbar<br/>Selection tools & floating chat"]
        ConversationItem["ConversationItem<br/>Individual messages"]
        InputBox["InputBox<br/>Message input handling"]
        MarkdownRender["MarkdownRender<br/>Content display & rendering"]
    end
    
    subgraph "Utility Components"
        CopyButton["CopyButton<br/>Copy functionality"]
        ReadButton["ReadButton<br/>Text-to-speech"]
        DeleteButton["DeleteButton<br/>Clear conversations"]
        ConfirmButton["ConfirmButton<br/>Action confirmation"]
    end
    
    subgraph "UI State Management"
        useConfig["useConfig<br/>Configuration hook"]
        useClampWindowSize["useClampWindowSize<br/>Responsive sizing"]
    end
    
    ConversationCard --> ConversationItem
    ConversationCard --> InputBox
    ConversationCard --> DeleteButton
    ConversationItem --> MarkdownRender
    ConversationItem --> CopyButton
    ConversationItem --> ReadButton
    
    FloatingToolbar --> ConversationCard
    
    ConversationCard --> useConfig
    FloatingToolbar --> useClampWindowSize
```

**Sources:** [src/components/ConversationCard/index.jsx:1-52](), [src/components/ConversationItem/index.jsx:1-7](), [src/components/InputBox/index.jsx:1-13](), [src/components/index.mjs:1-11]()

## Sub-Topics and Details

The UI system is divided into three primary functional areas:

### [Floating Toolbar and Selection Tools](#7.1)
The `FloatingToolbar` component provides a context-sensitive interface that appears upon text selection. It handles the transition from a simple tool row to a full `ConversationCard` window. This section covers text selection listeners, the `DecisionCard` injection logic for search engines, and right-click menu integration.
*For details, see [Floating Toolbar and Selection Tools](#7.1).*

### [Input and Rendering Components](#7.2)
This section details how the extension processes and displays information. It covers the `InputBox` component with its complex resize logic [src/components/InputBox/index.jsx:108-154](), and the `MarkdownRender` system which handles syntax highlighting via `highlight.js` and mathematical notation via `KaTeX`. It also covers utility components like `CopyButton` and `ReadButton` [src/components/ReadButton/index.jsx:15-63]().
*For details, see [Input and Rendering Components](#7.2).*

### [Model Configuration Interface](#7.3)
The configuration UI allows users to manage multiple AI providers and API modes. This includes the `ApiModes.jsx` component used in the popup, model selection dropdowns in the `ConversationCard` [src/components/ConversationCard/index.jsx:97-109](), and the utilities for managing provider secrets and overrides.
*For details, see [Model Configuration Interface](#7.3).*

## ConversationCard - Main Chat Interface

The `ConversationCard` component serves as the primary conversation interface, handling the complete chat experience including message display, input, and session management. It manages a collection of `ConversationItemData` objects to represent the chat history [src/components/ConversationCard/index.jsx:57-69]().

### Core Structure and Interaction
The component establishes a connection to the background script via `Browser.runtime.connect()` to stream AI responses [src/components/ConversationCard/index.jsx:74](). It uses a `portMessageListener` to handle incoming chunks of text and update the UI state in real-time [src/components/ConversationCard/index.jsx:191-205]().

**Sources:** [src/components/ConversationCard/index.jsx:71-205]()

## ConversationItem - Message Display

The `ConversationItem` component renders individual messages within conversations, supporting three types: `question`, `answer`, and `error` [src/components/ConversationItem/index.jsx:23-91]().

### Utility Features
Each message type includes specific utility buttons:
- **Copy**: Copies message content, stripping internal HTML like `<hr/>` [src/components/ConversationItem/index.jsx:30]().
- **Read**: Text-to-speech functionality using `window.speechSynthesis` [src/components/ReadButton/index.jsx:13-15]().
- **Collapse/Expand**: Toggles message visibility to save vertical space [src/components/ConversationItem/index.jsx:32-48]().
- **Retry**: Triggers a re-generation for the last message [src/components/ConversationItem/index.jsx:60-64]().

**Sources:** [src/components/ConversationItem/index.jsx:19-126](), [src/components/ReadButton/index.jsx:1-63]()

## UI Styling and Theming

The extension uses a comprehensive SCSS-based styling system that supports `light`, `dark`, and `auto` themes [src/content-script/styles.scss:4-58]().

### Theme System
The styling system implements CSS custom properties (variables) to ensure consistent appearance across different browser environments and host websites.

```mermaid
graph LR
    subgraph "Theme Logic (styles.scss)"
        AutoTheme["[data-theme='auto']"]
        LightTheme["[data-theme='light']"]
        DarkTheme["[data-theme='dark']"]
    end
    
    subgraph "CSS Variables"
        FontColor["--font-color"]
        ThemeColor["--theme-color"]
        BorderColor["--theme-border-color"]
        CodeBg["--code-background-color"]
    end
    
    AutoTheme --> FontColor
    LightTheme --> FontColor
    DarkTheme --> FontColor
    
    FontColor --> MarkdownBody[".markdown-body"]
    ThemeColor --> GptInner[".gpt-inner"]
    BorderColor --> GptHeader[".gpt-header"]
```

**Sources:** [src/content-script/styles.scss:4-95]()

## InputBox and Resize Logic

The `InputBox` provides a specialized `textarea` for user queries. It features sophisticated resizing behavior:
- **Standard Resize**: Uses CSS `resize: vertical` for default behavior [src/components/InputBox/index.jsx:189]().
- **Controlled Resize**: Implements `handleResizePointerDown` and `handleResizePointerMove` for custom drag handles, ensuring the input does not overlap or hide the conversation history [src/components/InputBox/index.jsx:108-132]().
- **Keyboard Shortcuts**: Supports `Enter` to submit and `Shift + Enter` for new lines [src/components/InputBox/index.jsx:96-106]().

**Sources:** [src/components/InputBox/index.jsx:15-213](), [src/components/InputBox/resize.mjs:1-13]()

---


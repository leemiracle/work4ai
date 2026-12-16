<!-- source: DeepWiki mcp.deepwiki.com · repo Chanzhaoyu/chatgpt-web · page 3 Frontend · fetched 2026-11-19 -->

# Frontend

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [package.json](package.json)
- [src/App.vue](src/App.vue)
- [src/main.ts](src/main.ts)
- [src/plugins/assets.ts](src/plugins/assets.ts)
- [src/typings/global.d.ts](src/typings/global.d.ts)

</details>



This document provides a comprehensive overview of the ChatGPT Web frontend architecture, components, and implementation details. The frontend is built using Vue.js 3 with the Composition API and integrates several modern web technologies to create a responsive, feature-rich chat interface.

For information about how the frontend interacts with the backend, see [System Architecture](#2).

## Overview

The ChatGPT Web frontend is a single-page application built with Vue.js 3, using Naive UI as the component library, Pinia for state management, and Vue Router for navigation. It provides a seamless chat experience with ChatGPT, complete with advanced features like markdown rendering, code highlighting, math formula support, and theme customization.

```mermaid
graph TD
    subgraph "Frontend Architecture"
        App["App.vue"]
        Router["Vue Router"]
        Store["Pinia Stores"]
        Components["UI Components"]
        Services["API Services"]
        
        App --> Router
        App --> Store
        Router --> Views["View Components"]
        Views --> Components
        Views --> Store
        Components --> Store
        Views --> Services
        Services --> Backend["Backend API"]
    end
```

Sources: [src/main.ts](), [src/App.vue](), [package.json]()

## Core Technologies

The frontend leverages several key technologies:

| Technology | Purpose | Implementation |
|------------|---------|----------------|
| Vue.js 3 | Core framework | Uses Composition API for reactive components |
| Naive UI | UI component library | Provides themed components and utilities |
| Pinia | State management | Stores chat history, settings, and user preferences |
| Vue Router | Navigation | Manages application routes and views |
| Vue i18n | Internationalization | Supports multiple languages |
| Tailwind CSS | Utility-first CSS | Used alongside Naive UI for styling |
| markdown-it | Markdown rendering | Enhanced with plugins for code highlighting and math |
| highlight.js | Code syntax highlighting | Used to highlight code blocks in chat messages |
| KaTeX | Math formula rendering | Renders LaTeX math expressions in chat messages |

Sources: [package.json:25-37]()

## Application Bootstrap Process

The application initialization follows a specific sequence to ensure all dependencies and features are properly set up before mounting the Vue app.

```mermaid
sequenceDiagram
    participant Main as "main.ts"
    participant Assets as "Assets Setup"
    participant Store as "Pinia Store"
    participant I18n as "i18n Setup"
    participant Router as "Vue Router"
    participant App as "App.vue"
    participant DOM as "DOM"
    
    Main->>Assets: setupAssets()
    Main->>Main: setupScrollbarStyle()
    Main->>Store: setupStore(app)
    Main->>I18n: setupI18n(app)
    Main->>Router: await setupRouter(app)
    Main->>DOM: app.mount('#app')
    DOM->>App: Mount App component
    App->>App: Initialize theme & language
```

Sources: [src/main.ts:8-23]()

## Key Components and Views

The frontend consists of several key components organized into a hierarchical structure:

```mermaid
graph TD
    subgraph "Component Hierarchy"
        App["App.vue"]
        ChatLayout["ChatLayout (Main Layout)"]
        ChatView["ChatView (Chat Interface)"]
        Message["Message Component"]
        TextRenderer["Text Renderer"]
        CodeBlock["Code Block"]
        PromptStore["Prompt Store"]
        Settings["Settings Panel"]
        
        App --> ChatLayout
        ChatLayout --> ChatView
        ChatLayout --> PromptStore
        ChatLayout --> Settings
        ChatView --> Message
        Message --> TextRenderer
        TextRenderer --> CodeBlock
    end
```

Sources: [src/App.vue]()

### Chat Interface

The chat interface is the core of the application, providing the primary interaction point between users and ChatGPT. It consists of:

1. **Chat header** - Contains the session title and controls
2. **Message list** - Displays the conversation history
3. **Input area** - For entering new messages
4. **Action buttons** - For sending messages, clearing context, etc.

### Message Rendering System

One of the most sophisticated parts of the frontend is the message rendering system, which handles various types of content from plain text to complex markdown with code blocks and math formulas.

```mermaid
flowchart TD
    subgraph "Message Rendering System"
        RawMessage["Raw Message Text"]
        MarkdownParser["markdown-it Parser"]
        HTMLOutput["HTML Output"]
        CodeHighlighter["highlight.js"]
        MathRenderer["KaTeX Renderer"]
        MermaidDiagrams["Mermaid Diagrams"]
        
        RawMessage --> MarkdownParser
        MarkdownParser --> HTMLOutput
        MarkdownParser --> |"Code Blocks"| CodeHighlighter --> HTMLOutput
        MarkdownParser --> |"Math Expressions"| MathRenderer --> HTMLOutput
        MarkdownParser --> |"Diagram Syntax"| MermaidDiagrams --> HTMLOutput
    end
```

Sources: [src/plugins/assets.ts:1-4]()

## State Management

The application uses Pinia for state management, with several stores handling different aspects of the application state:

```mermaid
graph TD
    subgraph "Pinia Store Architecture"
        ChatStore["Chat Store\n(Conversations)"]
        UserStore["User Store\n(User Info)"]
        AppStore["App Store\n(Global Settings)"]
        PromptStore["Prompt Store\n(Templates)"]
        SettingStore["Setting Store\n(User Preferences)"]
        AuthStore["Auth Store\n(Authentication)"]
        
        Components["UI Components"] --> ChatStore
        Components --> UserStore
        Components --> AppStore
        Components --> PromptStore
        Components --> SettingStore
        AppStore --> AuthStore
        
        LocalStorage["Browser Local Storage"]
        
        ChatStore <--> LocalStorage
        UserStore <--> LocalStorage
        AppStore <--> LocalStorage
        PromptStore <--> LocalStorage
        SettingStore <--> LocalStorage
    end
```

Each store is responsible for a specific domain:

1. **Chat Store** - Manages chat sessions, messages, and conversation history
2. **User Store** - Handles user information and preferences
3. **App Store** - Controls global application state and settings
4. **Prompt Store** - Manages prompt templates and categories
5. **Setting Store** - Stores user-configurable settings
6. **Auth Store** - Handles authentication state and tokens

Sources: [package.json:34]()

## Theme System

The application supports light and dark themes, with automatic detection of system preferences. The theme system is implemented using Naive UI's theming capabilities.

```mermaid
flowchart TD
    subgraph "Theme System"
        ThemeHook["useTheme() Hook"]
        SystemPreference["System Color Scheme"]
        UserPreference["User Theme Setting"]
        LocalStorage["Local Storage"]
        NaiveUITheme["NaiveUI ThemeProvider"]
        
        SystemPreference --> ThemeHook
        UserPreference --> ThemeHook
        ThemeHook <--> LocalStorage
        ThemeHook --> NaiveUITheme
        NaiveUITheme --> AppStyles["Application Styling"]
    end
```

Sources: [src/App.vue:4-8]()

## Internationalization

The application supports multiple languages through Vue i18n:

```mermaid
flowchart TD
    subgraph "Internationalization System"
        I18nSetup["i18n Setup"]
        LangFiles["Language Files\n(en-US, zh-CN, etc.)"]
        UserPref["User Language Preference"]
        LocalStorage["Local Storage"]
        Components["UI Components"]
        
        I18nSetup --> LangFiles
        UserPref --> I18nSetup
        I18nSetup <--> LocalStorage
        Components --> I18nSetup
    end
```

The supported languages include:
- English (en-US)
- Simplified Chinese (zh-CN)
- Traditional Chinese (zh-TW)
- Spanish (es-ES)
- Korean (ko-KR)
- Russian (ru-RU)

Sources: [package.json:36](), [src/App.vue:5-8]()

## Feature Highlights

### Markdown and Syntax Highlighting

The application uses markdown-it with various plugins to render markdown content with support for:
- Code syntax highlighting via highlight.js
- Math formulas via KaTeX
- Automatic link detection
- GitHub-style markdown styling

Sources: [package.json:26-32](), [src/plugins/assets.ts:1-4]()

### Prompt Management

The prompt management system allows users to:
- Create and save custom prompt templates
- Organize templates into categories
- Import and export templates
- Use community-shared templates

### PWA Support

The application includes Progressive Web App (PWA) capabilities, allowing users to install it as a standalone application on supported devices.

Sources: [package.json:64]()

## Key User Interactions

```mermaid
sequenceDiagram
    participant User
    participant UI as "UI Components"
    participant Store as "Pinia Stores"
    participant API as "API Service"
    participant Backend
    
    User->>UI: Enter message
    UI->>Store: Update chat store
    UI->>API: Send chat request
    API->>Backend: HTTP request
    Backend-->>API: Stream response
    
    loop For each response chunk
        API-->>Store: Update conversation
        Store-->>UI: Update UI with new content
        UI-->>User: Display updated message
    end
```

Sources: [package.json:29]()

## Development Tools and Setup

The frontend development environment uses:
- Vite as the build tool and dev server
- TypeScript for type safety
- ESLint for code linting
- Tailwind CSS for utility-first styling
- PostCSS for CSS processing

Sources: [package.json:13-23](), [package.json:39-65]()

## Configuration

The application can be configured through environment variables:
- `VITE_GLOB_API_URL` - API endpoint URL
- `VITE_APP_API_BASE_URL` - Base URL for API requests
- `VITE_GLOB_OPEN_LONG_REPLY` - Enable/disable long reply support
- `VITE_GLOB_APP_PWA` - Enable/disable PWA features

These variables allow customization of the application behavior without code changes.

---


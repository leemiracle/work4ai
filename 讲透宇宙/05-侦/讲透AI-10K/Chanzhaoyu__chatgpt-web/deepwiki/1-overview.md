<!-- source: DeepWiki mcp.deepwiki.com · repo Chanzhaoyu/chatgpt-web · page 1 Overview · fetched 2026-11-19 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [README.md](README.md)
- [package.json](package.json)
- [service/src/chatgpt/index.ts](service/src/chatgpt/index.ts)

</details>



This document provides a technical overview of ChatGPT Web, an open-source web application that offers a responsive interface for interacting with ChatGPT. The application supports multiple models, conversation history management, message formatting, and both official and unofficial APIs for accessing ChatGPT capabilities.

For detailed deployment instructions, see [Deployment](#6). For configuration options, see [Configuration](#5).

## Purpose and Key Features

ChatGPT Web is designed to provide a user-friendly interface for interacting with OpenAI's ChatGPT models. Key features include:

- Dual API models with different capabilities and requirements
- Multi-session storage and context management
- Code and markdown formatting with syntax highlighting
- Local storage of conversations and settings
- Internationalization support for multiple languages
- Theme customization (light/dark mode)
- Prompt template management
- Access control options

Sources: [README.md:41-89]()

## System Architecture Overview

```mermaid
graph TD
    subgraph "Client"
        User["User Browser"]
    end

    subgraph "Frontend (Vue.js)"
        WebUI["Web Interface"]
        Store["Pinia Stores"]
        Components["UI Components"]
        Router["Vue Router"]
    end

    subgraph "Backend (Express.js)"
        APIEndpoints["API Endpoints"]
        ChatProcessor["Chat Processing"]
        ProxyManager["Proxy Management"]
    end

    subgraph "External Services"
        OpenAIAPI["OpenAI Official API"]
        UnofficialProxy["Unofficial Proxy API"]
    end

    User -->|"HTTP/HTTPS"| WebUI
    WebUI <--> Store
    WebUI <--> Components
    WebUI <--> Router
    
    WebUI <-->|"REST API"| APIEndpoints
    APIEndpoints --> ChatProcessor
    ChatProcessor --> ProxyManager
    
    ProxyManager -->|"API Key"| OpenAIAPI
    ProxyManager -->|"Access Token"| UnofficialProxy
```

Sources: [README.md:41-66](), [service/src/chatgpt/index.ts:1-102]()

## Dual API Model

ChatGPT Web supports two different methods for accessing ChatGPT:

| Method | Authentication | Free? | Reliability | Quality |
|--------|----------------|-------|------------|---------|
| `ChatGPTAPI` | API Key | No | Reliable | Standard |
| `ChatGPTUnofficialProxyAPI` | Access Token | Yes | Less reliable | More capabilities |

The application automatically determines which API to use based on the provided credentials:

1. If `OPENAI_API_KEY` is defined, it uses the official API (`ChatGPTAPI`)
2. If only `OPENAI_ACCESS_TOKEN` is defined, it uses the unofficial proxy API (`ChatGPTUnofficialProxyAPI`)
3. When both are defined, `OPENAI_API_KEY` takes precedence

Each API has different characteristics and configuration options:

```mermaid
flowchart TD
    start["API Selection"]
    hasApiKey{"Has API Key?"}
    hasAccessToken{"Has Access Token?"}
    useOfficialAPI["Use ChatGPTAPI\n(Official)"]
    useUnofficialAPI["Use ChatGPTUnofficialProxyAPI\n(Unofficial Proxy)"]
    errorState["Error: Missing Credentials"]
    
    start --> hasApiKey
    hasApiKey -->|"Yes"| useOfficialAPI
    hasApiKey -->|"No"| hasAccessToken
    hasAccessToken -->|"Yes"| useUnofficialAPI
    hasAccessToken -->|"No"| errorState
    
    subgraph "Official API Config"
        officialConfig["- API Key\n- Base URL\n- Model\n- Max Tokens\n- Debug Mode"]
    end
    
    subgraph "Unofficial API Config"
        unofficialConfig["- Access Token\n- Reverse Proxy URL\n- Model\n- Debug Mode"]
    end
    
    useOfficialAPI --- officialConfig
    useUnofficialAPI --- unofficialConfig
```

Sources: [README.md:41-66](), [service/src/chatgpt/index.ts:30-102]()

## Core Components

### Frontend

The frontend is built with Vue.js 3, using the following key technologies:

- **Vue Router**: For navigation between views
- **Pinia**: For state management
- **Naive UI**: For UI components
- **Markdown-it**: For message rendering with syntax highlighting
- **Vue-i18n**: For internationalization

Key frontend components include:

1. **Chat Interface**: The main interface for sending messages and viewing responses
2. **Message Renderer**: Handles formatting of messages, including code blocks, LaTeX, and markdown
3. **Prompt Store**: Manages prompt templates
4. **Settings System**: User preferences and application configuration

Sources: [package.json:25-37]()

### Backend

The backend is built with Node.js and Express, providing API endpoints for:

1. **Chat Processing**: Handles message processing through OpenAI APIs
2. **Proxy Management**: Manages connections to official and unofficial APIs
3. **Authentication**: Optional access control through API keys
4. **Rate Limiting**: Protection against excessive usage

Sources: [service/src/chatgpt/index.ts:104-202]()

## Data Flow

```mermaid
sequenceDiagram
    participant User as User
    participant Frontend as Web Frontend
    participant Backend as Backend Service
    participant API as ChatGPT API
    
    User->>Frontend: Enter message
    Frontend->>Backend: POST /chat-process
    
    alt Has API Key
        Backend->>API: Send to Official API
    else Has Access Token
        Backend->>API: Send to Unofficial Proxy
    end
    
    alt Streaming enabled
        API-->>Backend: Stream response chunks
        loop For each chunk
            Backend-->>Frontend: Send partial response
            Frontend-->>User: Update UI incrementally
        end
    else No streaming
        API-->>Backend: Complete response
        Backend-->>Frontend: Send full response
        Frontend-->>User: Update UI
    end
```

When a user sends a message:

1. The message is added to the chat store in the frontend
2. The frontend sends a request to the backend's `/chat-process` endpoint
3. The backend processes the message using the appropriate API
4. The response is streamed back to the frontend in chunks
5. The frontend updates incrementally as chunks are received
6. The complete response is stored in the chat history

Sources: [service/src/chatgpt/index.ts:105-139]()

## Configuration Options

ChatGPT Web can be configured through environment variables in the `.env` file. Key configuration options include:

### API Configuration

| Variable | Required | Purpose |
|----------|----------|---------|
| `OPENAI_API_KEY` | One required | API key for accessing the official OpenAI API |
| `OPENAI_ACCESS_TOKEN` | One required | Access token for using the unofficial API |
| `OPENAI_API_MODEL` | Optional | Specify which OpenAI model to use (default: gpt-3.5-turbo) |
| `OPENAI_API_BASE_URL` | Optional | Custom base URL for API requests |
| `API_REVERSE_PROXY` | Optional | Reverse proxy for the unofficial API |

### Security and Performance

| Variable | Required | Purpose |
|----------|----------|---------|
| `AUTH_SECRET_KEY` | Optional | Access password for the application |
| `MAX_REQUEST_PER_HOUR` | Optional | Rate limit per IP address |
| `TIMEOUT_MS` | Optional | Request timeout in milliseconds |

### Proxy Settings

| Variable | Required | Purpose |
|----------|----------|---------|
| `SOCKS_PROXY_HOST` / `SOCKS_PROXY_PORT` | Optional | SOCKS proxy configuration |
| `HTTPS_PROXY` | Optional | HTTPS proxy configuration |
| `ALL_PROXY` | Optional | Global proxy configuration |

Sources: [README.md:152-175]()

## Deployment Options

ChatGPT Web supports multiple deployment options:

1. **Docker**: Containerized deployment using provided Dockerfile
2. **Docker Compose**: Multi-container deployment with customizable environment variables
3. **Kubernetes**: Orchestrated deployment with scaling capabilities
4. **Railway**: One-click cloud deployment platform
5. **Manual Deployment**: Traditional deployment of frontend and backend separately

For each deployment option, different configuration settings can be applied to customize the application's behavior.

```mermaid
flowchart LR
    src["Source Code"]
    
    subgraph "Build Process"
        frontendBuild["Frontend Build (Vite)"]
        backendBuild["Backend Build (Node.js)"]
    end
    
    subgraph "Deployment Options"
        docker["Docker Container"]
        compose["Docker Compose"]
        k8s["Kubernetes"]
        railway["Railway"]
        manual["Manual Deployment"]
    end
    
    src --> frontendBuild
    src --> backendBuild
    
    frontendBuild --> docker
    backendBuild --> docker
    
    docker --> compose
    docker --> k8s
    docker --> railway
    
    frontendBuild --> manual
    backendBuild --> manual
```

Sources: [README.md:176-315]()

## System Requirements

- **Node.js**: Version ^16 || ^18 || ^19 (Version 14 requires fetch polyfill)
- **Package Manager**: npm or pnpm (recommended)
- **Internet Access**: Required for API calls to OpenAI services
- **HTTPS**: Recommended for production deployment

Sources: [README.md:90-98]()

## Conclusion

ChatGPT Web provides a flexible and feature-rich interface for interacting with ChatGPT models. Its dual API approach allows users to choose between the official and unofficial APIs based on their requirements and constraints. The modular architecture makes it easy to deploy and customize for different use cases.

For detailed information about specific subsystems, refer to the other pages in this documentation.

---


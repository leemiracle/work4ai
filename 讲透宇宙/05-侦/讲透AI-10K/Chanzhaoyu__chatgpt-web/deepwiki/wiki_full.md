# Page: Overview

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

# Page: System Architecture

# System Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [service/src/chatgpt/index.ts](service/src/chatgpt/index.ts)
- [service/src/index.ts](service/src/index.ts)
- [src/views/chat/index.vue](src/views/chat/index.vue)

</details>



## Purpose and Scope

This document provides a comprehensive overview of the ChatGPT Web application's system architecture. It explains the core components, their interactions, and the overall data flow. This page focuses on the high-level system design and component relationships, establishing a foundation for understanding the more detailed aspects covered in other sections of the documentation.

For specific information about the dual API model implementation, see [Dual API Model](#2.1). For detailed data flow explanations, see [Data Flow](#2.2).

## High-Level Architecture Overview

ChatGPT Web uses a client-server architecture consisting of a Vue.js frontend and an Express.js backend. The system is designed to provide a user-friendly interface for interacting with ChatGPT through either the official OpenAI API or an unofficial proxy API.

```mermaid
graph TD
    User(["User"]) -->|"Interacts with"| Frontend

    subgraph "Frontend (Vue.js)"
        ChatView["ChatView Component"]
        MessageRenderer["Message Component"]
        PromptStore["Prompt Store"]
        Settings["Settings"]
        PiniaStores["Pinia Stores"]
    end

    subgraph "Backend (Express.js)"
        APIEndpoints["API Endpoints"]
        ChatProcessor["chatReplyProcess"]
        ProxySetup["setupProxy"]
    end

    subgraph "External Services"
        OfficialAPI["OpenAI Official API"]
        UnofficialProxy["Unofficial Proxy API"]
    end

    Frontend <-->|"HTTP Requests"| Backend
    Backend -->|"API Calls"| OfficialAPI
    Backend -->|"API Calls"| UnofficialProxy
    
    %% Frontend relationships
    ChatView -->|"Uses"| MessageRenderer
    ChatView -->|"Uses"| PromptStore
    ChatView -->|"State"| PiniaStores
    Settings -->|"State"| PiniaStores

    %% Backend relationships
    APIEndpoints -->|"Calls"| ChatProcessor
    ChatProcessor -->|"Uses"| ProxySetup
```

Sources:
- [README.md:41-66]()
- [service/src/index.ts:1-89]()
- [service/src/chatgpt/index.ts:1-239]()

## Core Components

### Frontend Components

The frontend is a Vue.js application with these primary components:

1. **ChatView**: The main interface where users input messages and view responses
2. **Message Component**: Renders individual messages with support for markdown, code highlighting, and other formatting
3. **Prompt Management**: Handles storing and retrieving prompt templates
4. **Settings System**: Manages user preferences and application configuration
5. **State Management**: Uses Pinia stores to manage application state

```mermaid
graph LR
    subgraph "Frontend Vue Components"
        ChatView["ChatView"]
        Message["Message"]
        Header["HeaderComponent"]
        PromptMgmt["Prompt Management"]
    end

    subgraph "State Management"
        ChatStore["ChatStore"]
        PromptStore["PromptStore"]
        UserStore["UserStore"]
        AppStore["AppStore"]
    end

    subgraph "API Communication"
        APIClient["fetchChatAPIProcess"]
    end

    ChatView -->|"Renders"| Message
    ChatView -->|"Includes"| Header
    ChatView -->|"Uses"| PromptMgmt
    ChatView -->|"Updates/Reads"| ChatStore
    ChatView -->|"Calls"| APIClient
    PromptMgmt -->|"Updates/Reads"| PromptStore
    Header -->|"Uses"| AppStore
    
    APIClient -->|"HTTP Requests"| Backend["Backend API"]
```

Sources:
- [src/views/chat/index.vue:1-70]()
- [src/views/chat/index.vue:420-448]()
- [src/views/chat/index.vue:462-554]()

### Backend Services

The backend is an Express.js application that provides API endpoints for the frontend and communicates with either the official OpenAI API or an unofficial proxy API, depending on configuration:

1. **API Endpoints**: Express routes that handle requests from the frontend
2. **Chat Processing**: Core service that processes chat messages and sends them to the appropriate API
3. **Authentication & Rate Limiting**: Middleware for security and request throttling
4. **Proxy Configuration**: Handles setup for HTTPS or SOCKS proxies

```mermaid
graph TD
    subgraph "Express Server"
        Router["Express Router"]
        AuthMiddleware["auth Middleware"]
        RateLimiter["limiter Middleware"]
        ChatProcess["chatReplyProcess"]
        ConfigEndpoint["config Endpoint"]
        SessionEndpoint["session Endpoint"]
    end

    subgraph "ChatGPT Integration"
        ChatGPTAPI["ChatGPTAPI"]
        UnofficialAPI["ChatGPTUnofficialProxyAPI"]
        ProxySetup["setupProxy"]
    end

    Router -->|"/chat-process"| AuthMiddleware
    AuthMiddleware --> RateLimiter
    RateLimiter --> ChatProcess
    Router -->|"/config"| ConfigEndpoint
    Router -->|"/session"| SessionEndpoint
    
    ChatProcess -->|"API_KEY set"| ChatGPTAPI
    ChatProcess -->|"ACCESS_TOKEN set"| UnofficialAPI
    ChatGPTAPI -->|"Uses"| ProxySetup
    UnofficialAPI -->|"Uses"| ProxySetup
```

Sources:
- [service/src/index.ts:11-88]()
- [service/src/chatgpt/index.ts:35-102]()
- [service/src/chatgpt/index.ts:204-230]()

## Dual API Model System

One of the core architectural features is support for two different methods of accessing ChatGPT:

1. **Official API Method (ChatGPTAPI)**: Using OpenAI's official API with an API key
2. **Unofficial Proxy Method (ChatGPTUnofficialProxyAPI)**: Using an access token through a reverse proxy

The system determines which method to use based on environment variables, with the official API taking precedence if both are configured.

```mermaid
flowchart TD
    Start["Application Start"] --> CheckEnv["Check Environment Variables"]
    CheckEnv --> HasAPIKey{"OPENAI_API_KEY set?"}
    
    HasAPIKey -->|"Yes"| SetupOfficialAPI["Initialize ChatGPTAPI with:<br>- API Key<br>- Custom Base URL (optional)<br>- Model Parameters<br>- Proxy Settings"]
    HasAPIKey -->|"No"| HasAccessToken{"OPENAI_ACCESS_TOKEN set?"}
    
    HasAccessToken -->|"Yes"| SetupUnofficialAPI["Initialize ChatGPTUnofficialProxyAPI with:<br>- Access Token<br>- Reverse Proxy URL<br>- Proxy Settings"]
    HasAccessToken -->|"No"| ErrorState["Throw Error: Missing required credentials"]
    
    SetupOfficialAPI --> Ready["System Ready"]
    SetupUnofficialAPI --> Ready
```

Sources:
- [service/src/chatgpt/index.ts:31-103]()
- [README.md:41-66]()

## Data Flow for Chat Processing

The following sequence diagram illustrates the flow of data through the system during a chat interaction:

```mermaid
sequenceDiagram
    participant User
    participant ChatView as "ChatView Component"
    participant ChatStore as "Chat Store"
    participant Backend as "Express Backend"
    participant GPTService as "ChatGPT Service"
    participant OpenAI as "OpenAI API/Proxy"
    
    User->>ChatView: Enter message
    ChatView->>ChatStore: Add user message
    ChatView->>Backend: POST /chat-process
    
    Backend->>Backend: Auth & Rate limit checks
    Backend->>GPTService: chatReplyProcess()
    GPTService->>OpenAI: Send message with context
    
    loop For each response chunk
        OpenAI-->>GPTService: Stream response
        GPTService-->>Backend: Process chunk
        Backend-->>ChatView: Stream JSON response
        ChatView->>ChatStore: Update conversation
        ChatView->>User: Display response chunk
    end
    
    ChatView->>User: Show complete response
```

This sequence shows how:
1. User input is captured and sent to the backend
2. The backend processes the request through middleware
3. The chat service communicates with the appropriate API
4. Responses are streamed back to the frontend in real-time
5. The conversation is updated and displayed to the user

Sources:
- [src/views/chat/index.vue:55-204]()
- [service/src/index.ts:22-46]()
- [service/src/chatgpt/index.ts:105-139]()

## Configuration System

The application uses environment variables for configuration, with different variables affecting the frontend and backend:

```mermaid
graph TD
    subgraph "Configuration Sources"
        EnvFiles[".env Files"]
        DockerEnv["Docker Environment Variables"]
        K8sConfig["Kubernetes Config"]
    end
    
    subgraph "Backend Configuration"
        APIKey["OPENAI_API_KEY"]
        AccessToken["OPENAI_ACCESS_TOKEN"]
        APIModel["OPENAI_API_MODEL"]
        APIBaseURL["OPENAI_API_BASE_URL"]
        ReverseProxy["API_REVERSE_PROXY"]
        AuthKey["AUTH_SECRET_KEY"]
        Timeout["TIMEOUT_MS"]
        RateLimit["MAX_REQUEST_PER_HOUR"]
        ProxySettings["Proxy Settings"]
    end
    
    subgraph "Frontend Configuration"
        APIURL["VITE_GLOB_API_URL"]
        LongReply["VITE_GLOB_OPEN_LONG_REPLY"]
    end
    
    EnvFiles --> Backend Configuration
    EnvFiles --> Frontend Configuration
    DockerEnv --> Backend Configuration
    K8sConfig --> Backend Configuration
    
    APIKey --> ChatGPTAPIMode["Official API Mode"]
    AccessToken --> UnofficialProxyMode["Unofficial Proxy Mode"]
```

Sources:
- [README.md:152-176]()
- [service/src/chatgpt/index.ts:26-31]()

## Communication Between Components

The frontend and backend communicate via HTTP requests, with the backend exposing several key endpoints:

| Endpoint | Method | Purpose | Authentication Required |
|----------|--------|---------|-------------------------|
| `/chat-process` | POST | Process chat messages | Yes |
| `/config` | POST | Get system configuration | Yes |
| `/session` | POST | Check session status | No |
| `/verify` | POST | Verify authentication token | No |

The frontend makes requests to these endpoints using the `fetchChatAPIProcess` function, which handles the HTTP communication and processes the streamed responses.

Sources:
- [service/src/index.ts:22-83]()
- [src/views/chat/index.vue:109-151]()

## Error Handling

The system includes comprehensive error handling throughout the architecture:

1. **Frontend Error Handling**: Captures and displays errors from API calls to the user
2. **Backend Error Handling**: Maps error codes to human-readable messages
3. **Network Error Handling**: Manages timeouts and connection issues

Error messages are properly localized and displayed to the user in an appropriate context.

Sources:
- [src/views/chat/index.vue:156-200]()
- [service/src/chatgpt/index.ts:17-24]()
- [service/src/chatgpt/index.ts:132-138]()

## Security Considerations

The system implements several security measures:

1. **Authentication Middleware**: Verifies requests using a secret key
2. **Rate Limiting**: Prevents abuse by limiting requests per hour
3. **Proxy Support**: Allows secure communication through proxies
4. **Environment Variable Protection**: Sensitive data stored in environment variables

Sources:
- [service/src/index.ts:69-83]()
- [README.md:168-176]()

## Conclusion

ChatGPT Web's architecture provides a flexible, efficient system for interacting with ChatGPT through different API methods. The separation of frontend and backend concerns, along with the streaming response capability, creates a responsive and user-friendly experience. The configuration system allows for easy deployment in various environments with different security and connectivity requirements.

The system's modular design facilitates maintenance and extension, while its error handling and security features ensure reliability and protection of sensitive information.

---

# Page: Dual API Model

# Dual API Model

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.devcontainer/devcontainer.json](.devcontainer/devcontainer.json)
- [README.md](README.md)
- [README.zh.md](README.zh.md)
- [service/package-lock.json](service/package-lock.json)
- [service/src/chatgpt/index.ts](service/src/chatgpt/index.ts)

</details>



## Purpose and Scope

This document describes the Dual API Model system in ChatGPT Web, which provides two different methods for accessing ChatGPT. The system allows users to choose between using the official OpenAI API with an API key or an unofficial proxy method with an access token, providing flexibility based on user needs and requirements.

For information about how data flows through the system once the API connection is established, see [Data Flow](#2.2).

## Overview of the Dual API Methods

ChatGPT Web implements two distinct methods to access ChatGPT's capabilities:

| Method | Implementation | Requires | Free? | Reliability | Quality |
|--------|---------------|----------|-------|-------------|---------|
| Official API | `ChatGPTAPI` | API Key | No | Reliable | Standard model capabilities |
| Unofficial Proxy | `ChatGPTUnofficialProxyAPI` | Access Token | Yes | Less reliable | Often better responses |

The key differences:

1. **Official API**: Uses OpenAI's official API endpoint with `gpt-3.5-turbo` or other models, requires an API key obtained from OpenAI's platform, and incurs usage charges.

2. **Unofficial Proxy**: Uses a reverse proxy to access ChatGPT's backend API, bypassing Cloudflare protections. Requires an access token from ChatGPT's web session but doesn't incur direct charges.

Sources: [README.md:42-52](), [README.zh.md:42-52]()

## Architecture Overview

### Dual API Implementation Diagram

```mermaid
flowchart TD
    subgraph "Environment Configuration"
        envVars["Environment Variables"]
        apiKey["OPENAI_API_KEY"]
        accessToken["OPENAI_ACCESS_TOKEN"]
        apiModel["OPENAI_API_MODEL"]
        apiBaseUrl["OPENAI_API_BASE_URL"]
        proxyUrl["API_REVERSE_PROXY"]
    end

    subgraph "API Implementations"
        apiClass["ChatGPTAPI
        (Official API)"]
        proxyClass["ChatGPTUnofficialProxyAPI
        (Unofficial Proxy)"]
    end

    subgraph "Interface Layer"
        apiModel["apiModel variable"]
        chatReplyProcess["chatReplyProcess()
        Common interface"]
    end

    subgraph "External Services"
        openAI["OpenAI API"]
        proxyServer["Reverse Proxy Server"]
    end

    envVars --> apiKey
    envVars --> accessToken
    envVars --> apiModel
    envVars --> apiBaseUrl
    envVars --> proxyUrl

    apiKey --> apiClass
    apiBaseUrl --> apiClass
    apiModel --> apiClass
    apiClass --> openAI

    accessToken --> proxyClass
    proxyUrl --> proxyClass
    proxyClass --> proxyServer
    proxyServer --> openAI

    apiClass --> chatReplyProcess
    proxyClass --> chatReplyProcess
```

Sources: [service/src/chatgpt/index.ts:3-5](), [service/src/chatgpt/index.ts:31-103]()

The architecture follows a simple but effective pattern:

1. The system loads environment variables to determine which API method to use
2. Based on available credentials, it initializes either the official API or the unofficial proxy API
3. It exposes a common interface (`chatReplyProcess`) that handles requests consistently regardless of the underlying API implementation
4. External requests interact with this common interface without needing to know which API is being used

### API Selection Logic

```mermaid
flowchart TD
    start["Application Start"] --> checkAPIKey{"OPENAI_API_KEY
    provided?"}
    
    checkAPIKey -->|Yes| initOfficialAPI["Initialize ChatGPTAPI
    (Official API)"]
    checkAPIKey -->|No| checkAccessToken{"OPENAI_ACCESS_TOKEN
    provided?"}
    
    checkAccessToken -->|Yes| initUnofficialAPI["Initialize ChatGPTUnofficialProxyAPI
    (Unofficial Proxy API)"]
    checkAccessToken -->|No| errorState["Error:
    No credentials provided"]
    
    initOfficialAPI --> configureOptions["Configure API options:
    - Model (default: gpt-3.5-turbo)
    - Base URL
    - Token limits
    - Proxy settings"]
    
    configureOptions --> setOfficialAPI["Set apiModel = 'ChatGPTAPI'"]
    
    initUnofficialAPI --> configureProxyOptions["Configure Proxy options:
    - Access Token
    - Reverse Proxy URL
    - Proxy settings"]
    
    configureProxyOptions --> setUnofficialAPI["Set apiModel = 'ChatGPTUnofficialProxyAPI'"]
    
    setOfficialAPI --> apiReady["API Ready for Use"]
    setUnofficialAPI --> apiReady
```

Sources: [service/src/chatgpt/index.ts:37-103]()

## API Configuration Options

The system supports various configuration options through environment variables:

### Common Environment Variables

| Variable | Description | Default |
|----------|-------------|---------|
| `TIMEOUT_MS` | Timeout for API requests in milliseconds | 100000 |
| `OPENAI_API_MODEL` | Model to use for completions | `gpt-3.5-turbo` |
| `SOCKS_PROXY_HOST` and `SOCKS_PROXY_PORT` | SOCKS proxy configuration | None |
| `HTTPS_PROXY` or `ALL_PROXY` | HTTP/HTTPS proxy configuration | None |

### Official API Configuration

| Variable | Description | Required |
|----------|-------------|----------|
| `OPENAI_API_KEY` | API key from OpenAI | Yes |
| `OPENAI_API_BASE_URL` | Custom API endpoint | No |
| `OPENAI_API_DISABLE_DEBUG` | Disable debug logs when set to 'true' | No |

### Unofficial Proxy Configuration

| Variable | Description | Required |
|----------|-------------|----------|
| `OPENAI_ACCESS_TOKEN` | Access token from ChatGPT web session | Yes |
| `API_REVERSE_PROXY` | Reverse proxy URL | No, defaults to `https://ai.fakeopen.com/api/conversation` |

Sources: [README.md:154-174](), [service/src/chatgpt/index.ts:26-33](), [service/src/chatgpt/index.ts:91-94]()

## Implementation Details

### API Initialization Process

The API initialization process happens in an immediately invoked async function in the `chatgpt/index.ts` file:

1. First, it checks for the presence of either `OPENAI_API_KEY` or `OPENAI_ACCESS_TOKEN`
2. If `OPENAI_API_KEY` is present, it initializes the official API
3. Otherwise, it initializes the unofficial proxy API

```mermaid
sequenceDiagram
    participant App as "Application"
    participant Config as "Environment Config"
    participant OfficialAPI as "ChatGPTAPI"
    participant UnofficialAPI as "ChatGPTUnofficialProxyAPI"
    participant Proxy as "Proxy Configuration"
    
    App->>Config: Load environment variables
    
    alt OPENAI_API_KEY exists
        Config->>OfficialAPI: Create with API key
        App->>OfficialAPI: Configure model options
        
        alt Model includes gpt-4
            OfficialAPI->>OfficialAPI: Set higher token limits
        end
        
        App->>Proxy: setupProxy(options)
        Proxy->>OfficialAPI: Apply proxy settings
        OfficialAPI->>App: Store as "api" variable
        App->>App: Set apiModel = "ChatGPTAPI"
    else OPENAI_ACCESS_TOKEN exists
        Config->>UnofficialAPI: Create with access token
        App->>UnofficialAPI: Set reverse proxy URL
        App->>Proxy: setupProxy(options)
        Proxy->>UnofficialAPI: Apply proxy settings
        UnofficialAPI->>App: Store as "api" variable
        App->>App: Set apiModel = "ChatGPTUnofficialProxyAPI"
    end
```

Sources: [service/src/chatgpt/index.ts:37-103]()

### Chat Reply Processing

The `chatReplyProcess` function provides a unified interface for sending messages to either API:

```mermaid
flowchart TD
    start["chatReplyProcess(options)"] --> checkAPI{"Which API 
    is active?"}
    
    checkAPI -->|"ChatGPTAPI"| officialOptions["Configure options:
    - System message
    - Model parameters
    - Parent message ID"]
    
    checkAPI -->|"ChatGPTUnofficialProxyAPI"| unofficialOptions["Configure options:
    - Use context from previous message"]
    
    officialOptions --> sendMessage["api.sendMessage(message, options)"]
    unofficialOptions --> sendMessage
    
    sendMessage -->|"onProgress callback"| processResponse["Process streaming response"]
    sendMessage --> handleResponse["Return formatted response"]
    
    handleResponse -->|Success| returnSuccess["Return success response"]
    handleResponse -->|Error| formatError["Format error message"]
    formatError --> returnError["Return error response"]
```

Sources: [service/src/chatgpt/index.ts:105-139]()

## Proxy Configuration

The system provides flexible proxy options to help users access the APIs from regions where direct access might be restricted:

1. **SOCKS Proxy**: Configure using `SOCKS_PROXY_HOST` and `SOCKS_PROXY_PORT`
2. **HTTPS Proxy**: Configure using `HTTPS_PROXY` or `ALL_PROXY`

The `setupProxy` function configures these proxies for the selected API:

```mermaid
flowchart TD
    start["setupProxy(options)"] --> checkSocks{"SOCKS_PROXY_HOST and
    SOCKS_PROXY_PORT set?"}
    
    checkSocks -->|Yes| setupSocks["Create SocksProxyAgent"]
    checkSocks -->|No| checkHTTPS{"HTTPS_PROXY or 
    ALL_PROXY set?"}
    
    checkHTTPS -->|Yes| setupHTTPS["Create HttpsProxyAgent"]
    checkHTTPS -->|No| setupDirect["Use direct fetch"]
    
    setupSocks --> configureFetch["Configure custom fetch function"]
    setupHTTPS --> configureFetch
    setupDirect --> configureFetch
    
    configureFetch --> finish["Return options with configured fetch"]
```

Sources: [service/src/chatgpt/index.ts:204-230]()

## Error Handling

The system implements a standardized error handling approach:

1. Error codes from the OpenAI API are mapped to user-friendly messages
2. The `chatReplyProcess` function catches and formats errors consistently
3. Network or API errors are presented to users with clear explanation

Error code mapping:

| Error Code | Message |
|------------|---------|
| 401 | Incorrect API key provided |
| 403 | Server refused to access, please try again later |
| 502 | Bad Gateway |
| 503 | Server is busy, please try again later |
| 504 | Gateway Time-out |
| 500 | Internal Server Error |

Sources: [service/src/chatgpt/index.ts:17-24](), [service/src/chatgpt/index.ts:132-138]()

## Important Considerations

When using the Dual API Model, consider these important points:

1. **API Key Security**: Never expose your OpenAI API key publicly
2. **Proxy Security**: Using third-party proxies may expose your access token to those services
3. **Regional Access**: In regions where OpenAI is restricted, properly configured proxies are necessary
4. **Cost vs Quality**: Official API incurs charges but is more reliable; unofficial API is free but less stable
5. **Model Selection**: Different models have different capabilities and token limits

Sources: [README.md:54-59](), [README.zh.md:54-59]()

## Related Files

- `service/src/chatgpt/index.ts`: Core implementation of the Dual API Model
- `service/.env.example`: Template for environment variable configuration
- `service/src/types.ts`: Type definitions for API interfaces

---

# Page: Data Flow

# Data Flow

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [service/src/index.ts](service/src/index.ts)
- [src/components/common/UserAvatar/index.vue](src/components/common/UserAvatar/index.vue)
- [src/views/chat/index.vue](src/views/chat/index.vue)
- [src/views/chat/layout/sider/Footer.vue](src/views/chat/layout/sider/Footer.vue)

</details>



This document details how data flows through the ChatGPT Web application system, from user input to AI response display. It covers the complete lifecycle of a chat message, including frontend processing, backend handling, API communication, and response rendering.

For information about the dual API models used for accessing ChatGPT, see [Dual API Model](#2.1).

## Overview of Data Flow

The data flow in ChatGPT Web follows a complete cycle from user input to response display. The key phases include:

1. User input capture and client-side preprocessing
2. API request preparation and sending
3. Backend authentication, rate limiting, and request processing
4. ChatGPT API communication
5. Streaming response handling
6. Client-side rendering of AI responses

```mermaid
flowchart TD
    User["User"] -->|"1. Enters message"| ChatInput["Chat Input Component"]
    ChatInput -->|"2. Submit message"| onConversation["onConversation()"]
    
    subgraph "Frontend (Vue.js)"
        onConversation -->|"3. Store user message"| ChatStore["Chat Store (Pinia)"]
        onConversation -->|"4. Add thinking message"| ChatStore
        onConversation -->|"5. API request"| fetchChatAPI["fetchChatAPIProcess()"]
    end
    
    subgraph "Backend (Express)"
        fetchChatAPI -->|"6. POST request"| ChatEndpoint["/chat-process Endpoint"]
        ChatEndpoint -->|"7. Verify"| AuthMiddleware["auth Middleware"]
        AuthMiddleware -->|"8. Check limits"| RateLimiter["limiter Middleware"] 
        RateLimiter -->|"9. Process"| chatReplyProcess["chatReplyProcess()"]
    end
    
    chatReplyProcess -->|"10. Send prompt"| GPTService["ChatGPT API"]
    GPTService -->|"11. Stream response"| chatReplyProcess
    chatReplyProcess -->|"12. Format chunks"| ChatEndpoint
    ChatEndpoint -->|"13. Stream JSON"| fetchChatAPI
    
    fetchChatAPI -->|"14. Parse chunks"| onDownloadProgress["onDownloadProgress Handler"]
    onDownloadProgress -->|"15. Update message"| ChatStore
    ChatStore -->|"16. Render update"| MessageComponent["Message Component"]
    MessageComponent -->|"17. Display to"| User
```

Sources: [src/views/chat/index.vue:55-104](), [service/src/index.ts:22-46]()

## User Input Processing

The data flow begins when a user enters a message and submits it in the chat interface.

### Input Capture and Message Creation

1. When a user enters text in the input field and presses send (or Enter), the `handleSubmit()` function is triggered
2. This calls `onConversation()` which performs initial processing:
   - Creates a new `AbortController` for potential cancellation
   - Adds the user message to the chat store
   - Prepares to send the request to the API

```mermaid
sequenceDiagram
    participant User
    participant ChatView as "Chat View Component"
    participant ChatStore as "Chat Store"
    
    User->>ChatView: Enter message in prompt
    User->>ChatView: Click send button or press Enter
    ChatView->>ChatView: handleSubmit()
    ChatView->>ChatView: onConversation()
    Note over ChatView: Create new AbortController (line 68)
    ChatView->>ChatStore: addChat() with user message (lines 70-80)
    ChatView->>ChatView: Scroll to bottom
    ChatView->>ChatStore: addChat() with "thinking" placeholder (lines 92-103)
```

Sources: [src/views/chat/index.vue:55-104]()

### Context Management

The application can maintain conversation context between messages:

1. A context toggle button allows users to enable/disable conversation history
2. When context is enabled (`usingContext` is true), the system includes previous conversation data:
   ```javascript
   const lastContext = conversationList.value[conversationList.value.length - 1]?.conversationOptions
   if (lastContext && usingContext.value)
     options = { ...lastContext }
   ```
3. This context data includes the `conversationId` and `parentMessageId` from previous exchanges

Sources: [src/views/chat/index.vue:86-91]()

## API Request Handling

Once the user message is captured and processed, it's sent to the backend API.

### Client-Side Request Preparation

1. The `fetchChatAPIProcess()` function is called with:
   - The user's prompt text
   - Context options (if enabled)
   - The AbortController signal for potential cancellation
   - An `onDownloadProgress` handler for streaming responses

2. A request is prepared and sent to the `/chat-process` endpoint on the backend

```javascript
await fetchChatAPIProcess<Chat.ConversationResponse>({
  prompt: message,
  options,
  signal: controller.signal,
  onDownloadProgress: ({ event }) => {
    // Process streaming response chunks
    // ...
  }
})
```

Sources: [src/views/chat/index.vue:108-150]()

### Backend Request Processing

When the request reaches the backend, it goes through several stages:

1. **Middleware Processing**:
   - `auth` middleware verifies authentication (if enabled)
   - `limiter` middleware enforces rate limits

2. **Request Handling**:
   - The Express route handler sets the response content type to `application/octet-stream` for streaming
   - It extracts the request parameters: `prompt`, `options`, `systemMessage`, `temperature`, and `top_p`
   - It calls `chatReplyProcess()` to handle the interaction with the ChatGPT API

```mermaid
sequenceDiagram
    participant Client
    participant ExpressServer as "Express Server"
    participant Middleware as "Auth & Rate Limit Middleware"
    participant ChatProcessor as "chatReplyProcess()"
    participant ChatGPTAPI as "ChatGPT API"
    
    Client->>ExpressServer: POST /chat-process
    ExpressServer->>Middleware: Process auth & rate limits
    Middleware->>ExpressServer: Request authorized
    ExpressServer->>ExpressServer: Set streaming headers
    ExpressServer->>ChatProcessor: Process chat request
    ChatProcessor->>ChatGPTAPI: Send request to ChatGPT
    
    loop Streaming Response
        ChatGPTAPI-->>ChatProcessor: Stream content chunks
        ChatProcessor-->>ExpressServer: Process chunks
        ExpressServer-->>Client: Stream formatted JSON
        Note over ExpressServer,Client: First chunk: JSON.stringify(chat)<br>Subsequent: \n+JSON.stringify(chat)
    end
```

Sources: [service/src/index.ts:22-46]()

## Response Processing and Rendering

As the AI generates a response, it's streamed back to the client and progressively displayed to the user.

### Streaming Response Handling

The backend streams the response back to the client:

1. For the first chunk: `res.write(JSON.stringify(chat))`
2. For subsequent chunks: `res.write(\n${JSON.stringify(chat)})`

On the client-side, the response is processed in the `onDownloadProgress` event handler:

1. The event handler receives chunks of the response as they arrive
2. It processes the response text, parsing the JSON chunks:
   ```javascript
   const { responseText } = xhr
   const lastIndex = responseText.lastIndexOf('\n', responseText.length - 2)
   let chunk = responseText
   if (lastIndex !== -1)
     chunk = responseText.substring(lastIndex)
   const data = JSON.parse(chunk)
   ```
3. The parsed data is used to update the message in the chat store:
   ```javascript
   updateChat(
     +uuid,
     dataSources.value.length - 1,
     {
       dateTime: new Date().toLocaleString(),
       text: lastText + (data.text ?? ''),
       // ...other message properties
     }
   )
   ```

Sources: [src/views/chat/index.vue:108-149](), [service/src/index.ts:28-34]()

### Long Reply Handling

The system has a mechanism to handle responses that exceed length limits:

1. If a response is cut off (`data.detail.choices[0].finish_reason === 'length'`), the system initiates a follow-up request
2. The `parentMessageId` from the previous response is used to continue the conversation
3. A recursive call to `fetchChatAPIOnce()` is made to get the next chunk of the response
4. This process continues until the complete response is received

```javascript
if (openLongReply && data.detail.choices[0].finish_reason === 'length') {
  options.parentMessageId = data.id
  lastText = data.text
  message = ''
  return fetchChatAPIOnce()
}
```

Sources: [src/views/chat/index.vue:137-142]()

## Error Handling and Cancellation

The system includes robust mechanisms for handling errors and allowing cancellation of ongoing requests.

### Error Handling

1. Client-side errors are caught and displayed in the chat interface:
   ```javascript
   updateChat(
     +uuid,
     dataSources.value.length - 1,
     {
       text: errorMessage,
       error: true,
       loading: false,
       // ...other properties
     }
   )
   ```

2. Server-side errors are also formatted as JSON and streamed back to the client:
   ```javascript
   catch (error) {
     res.write(JSON.stringify(error))
   }
   ```

Sources: [src/views/chat/index.vue:156-200](), [service/src/index.ts:40-42]()

### Request Cancellation

Users can cancel ongoing requests via a "Stop Responding" button:

1. When clicked, the button triggers `handleStop()`:
   ```javascript
   function handleStop() {
     if (loading.value) {
       controller.abort()
       loading.value = false
     }
   }
   ```

2. This calls `controller.abort()` to signal cancellation to the fetch request
3. The canceled state is detected in the error handling logic:
   ```javascript
   if (error.message === 'canceled') {
     updateChatSome(
       +uuid,
       dataSources.value.length - 1,
       { loading: false }
     )
     return
   }
   ```

Sources: [src/views/chat/index.vue:400-405](), [src/views/chat/index.vue:159-169]()

## Complete Data Flow Table

| Step | Component | Action | Code Reference |
|------|-----------|--------|----------------|
| 1 | User | Enters message in chat interface | - |
| 2 | Chat View | `handleSubmit()` calls `onConversation()` | [src/views/chat/index.vue:55-57]() |
| 3 | Chat View | Creates new AbortController | [src/views/chat/index.vue:68]() |
| 4 | Chat Store | Adds user message via `addChat()` | [src/views/chat/index.vue:70-80]() |
| 5 | Chat View | Adds "thinking" placeholder message | [src/views/chat/index.vue:92-103]() |
| 6 | API Client | Calls `fetchChatAPIProcess()` | [src/views/chat/index.vue:108-109]() |
| 7 | Express Server | Receives request at POST /chat-process | [service/src/index.ts:22]() |
| 8 | Express Server | Processes auth and rate limiting | [service/src/index.ts:22]() |
| 9 | Express Server | Sets streaming response headers | [service/src/index.ts:23]() |
| 10 | Chat Processor | Calls `chatReplyProcess()` | [service/src/index.ts:28-38]() |
| 11 | ChatGPT API | Processes prompt and streams response | - |
| 12 | Express Server | Formats and streams JSON chunks | [service/src/index.ts:32-33]() |
| 13 | API Client | Processes chunks in `onDownloadProgress` | [src/views/chat/index.vue:113-148]() |
| 14 | Chat Store | Updates message with new content | [src/views/chat/index.vue:123-135]() |
| 15 | Message Component | Renders updated message | - |
| 16 | Chat View | Scrolls to keep latest content visible | [src/views/chat/index.vue:144]() |

Sources: [src/views/chat/index.vue](), [service/src/index.ts]()

This document provides a comprehensive overview of the data flow in the ChatGPT Web application. Understanding this flow is essential for maintaining and extending the codebase, as it touches on all major components of the system from frontend to backend.

---

# Page: Frontend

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

# Page: Chat Interface

# Chat Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [service/src/index.ts](service/src/index.ts)
- [src/router/index.ts](src/router/index.ts)
- [src/store/modules/chat/index.ts](src/store/modules/chat/index.ts)
- [src/styles/global.less](src/styles/global.less)
- [src/views/chat/components/Header/index.vue](src/views/chat/components/Header/index.vue)
- [src/views/chat/components/Message/index.vue](src/views/chat/components/Message/index.vue)
- [src/views/chat/index.vue](src/views/chat/index.vue)
- [src/views/chat/layout/Layout.vue](src/views/chat/layout/Layout.vue)
- [src/views/chat/layout/sider/index.vue](src/views/chat/layout/sider/index.vue)

</details>



This document describes the chat interface implementation in the ChatGPT Web application. The chat interface is the primary user-facing component where users can interact with ChatGPT, send messages, view AI responses, and manage conversations. For information about how the messages are rendered with markdown and syntax highlighting, see [Message Rendering](#3.2).

## Overview

The chat interface combines multiple Vue components to provide a cohesive user experience. It handles message submission, displays real-time streamed responses from the ChatGPT API, manages conversation context, and provides tools for conversation management.

```mermaid
graph TD
    subgraph "Chat Interface Components"
        ChatView["Chat View (index.vue)"]
        HeaderComponent["HeaderComponent"]
        MessageComponent["Message Component"]
        InputArea["Input Area with Autocomplete"]
    end
    
    subgraph "State Management"
        useChatStore["useChatStore"]
        usePromptStore["usePromptStore"]
        useUsingContext["useUsingContext"]
        useScroll["useScroll"]
    end
    
    subgraph "API Integration"
        fetchChatAPIProcess["fetchChatAPIProcess"]
        AbortController["AbortController"]
    end
    
    ChatView --> HeaderComponent
    ChatView --> MessageComponent
    ChatView --> InputArea
    
    ChatView <--> useChatStore
    ChatView <--> usePromptStore
    ChatView <--> useUsingContext
    ChatView <--> useScroll
    
    ChatView <--> fetchChatAPIProcess
    fetchChatAPIProcess <--> AbortController
```

Sources: [src/views/chat/index.vue:1-555]()

## Component Structure

The chat interface is composed of several key components:

| Component | Purpose |
|-----------|---------|
| Chat View (`index.vue`) | The main container component that orchestrates the chat experience |
| Header Component | Displays conversation title and action buttons for mobile view |
| Message Component | Renders individual messages with support for user/AI distinction |
| Input Area | Text input with auto-complete for prompt templates and action buttons |

### Layout Organization

The chat interface layout is structured into three main sections:

```mermaid
graph TD
    subgraph "ChatView"
        Header["Header (mobile only)"]
        Main["Main Content Area (scrollable)"]
        Footer["Footer with Input Controls"]
    end
    
    subgraph "Main Content Area"
        MessageContainer["Message Container"]
        Message1["Message (User)"]
        Message2["Message (AI)"]
        StopButton["Stop Response Button (when loading)"]
    end
    
    subgraph "Footer Controls"
        ClearButton["Clear Chat Button"]
        ExportButton["Export Chat Button"]
        ContextToggle["Context Toggle Button"]
        InputField["Text Input with Autocomplete"]
        SendButton["Send Button"]
    end
    
    Header --> Main
    Main --> MessageContainer
    MessageContainer --> Message1
    MessageContainer --> Message2
    MessageContainer --> StopButton
    Main --> Footer
    Footer --> ClearButton
    Footer --> ExportButton
    Footer --> ContextToggle
    Footer --> InputField
    Footer --> SendButton
```

Sources: [src/views/chat/index.vue:462-553]()

## Message Flow

The chat interface handles the flow of messages between the user, the UI, and the ChatGPT API:

```mermaid
sequenceDiagram
    participant User
    participant handleSubmit as "handleSubmit()"
    participant onConversation as "onConversation()"
    participant addChat as "addChat()"
    participant fetchChatAPIProcess as "fetchChatAPIProcess()"
    participant APILayer as "Backend API (/chat-process)"
    participant updateChat as "updateChat()"
    participant ChatStore as "Chat Store"
    
    User->>handleSubmit: Enter message and submit
    handleSubmit->>onConversation: Call onConversation()
    onConversation->>addChat: Add user message to chat
    Note over addChat: inversion: true (user message)
    addChat->>ChatStore: Store user message
    onConversation->>addChat: Add thinking message
    Note over addChat: loading: true, text: "Thinking..."
    addChat->>ChatStore: Store thinking message
    onConversation->>fetchChatAPIProcess: Send request to API
    fetchChatAPIProcess->>APILayer: POST request with prompt
    
    loop For each response chunk
        APILayer-->>fetchChatAPIProcess: Stream response chunk
        fetchChatAPIProcess-->>updateChat: Update with new text
        updateChat->>ChatStore: Update AI message
    end
    
    updateChat->>ChatStore: Set loading: false
    ChatStore-->>User: Display completed response
```

Sources: [src/views/chat/index.vue:55-204](), [service/src/index.ts:22-46]()

## Key Components

### Chat View (`index.vue`)

The main component that orchestrates the entire chat interface. It:
- Manages the conversation state
- Handles user input and message submission
- Processes API responses
- Controls message regeneration and deletion

Sources: [src/views/chat/index.vue:1-460]()

### Message Component

Renders individual messages in the conversation, handling different states (loading, error) and providing action buttons:

```mermaid
graph TD
    MessageComponent["Message Component"]
    AvatarComponent["Avatar Component"]
    TextComponent["Text Component"]
    ActionButtons["Action Buttons"]
    
    MessageComponent --> AvatarComponent
    MessageComponent --> TextComponent
    MessageComponent --> ActionButtons
    
    subgraph "Message States"
        UserMessage["User Message (inversion: true)"]
        AIMessage["AI Message (inversion: false)"]
        LoadingMessage["Loading Message (loading: true)"]
        ErrorMessage["Error Message (error: true)"]
    end
    
    TextComponent --> UserMessage
    TextComponent --> AIMessage
    TextComponent --> LoadingMessage
    TextComponent --> ErrorMessage
    
    subgraph "Message Actions"
        Regenerate["Regenerate"]
        CopyText["Copy Text"]
        ToggleRawText["Toggle Raw Text"]
        DeleteMessage["Delete Message"]
    end
    
    ActionButtons --> Regenerate
    ActionButtons --> CopyText
    ActionButtons --> ToggleRawText
    ActionButtons --> DeleteMessage
```

Sources: [src/views/chat/components/Message/index.vue:1-146]()

## Core Functionality

### Message Submission Process

When a user submits a message:

1. The `handleSubmit()` function is called, which triggers `onConversation()`
2. A new AbortController is created to handle potential cancellations
3. The user message is added to the chat store with `addChat()`
4. A temporary "thinking" message is added for the AI response
5. The message is sent to the API using `fetchChatAPIProcess()`
6. As response chunks are received, the AI message is updated in real-time
7. Once complete, the loading state is removed

Sources: [src/views/chat/index.vue:55-204]()

### Conversation Context Management

The chat interface provides a context toggle button that allows users to enable or disable the use of previous conversation context:

```javascript
const { usingContext, toggleUsingContext } = useUsingContext()

// When sending a message with context enabled
if (lastContext && usingContext.value)
  options = { ...lastContext }
```

When context is enabled (green icon), conversation options from the previous AI message are included in the new request, maintaining continuity. When disabled (red icon), each message is treated as a new conversation.

Sources: [src/views/chat/index.vue:32-90]()

### Real-time Response Streaming

The chat interface processes streamed responses from the API:

1. The backend sends the response as a stream of JSON chunks
2. The frontend processes each chunk as it arrives
3. The UI is updated in real-time to show the growing response
4. Special handling is provided for responses that exceed token limits

```javascript
await fetchChatAPIProcess<Chat.ConversationResponse>({
  prompt: message,
  options,
  signal: controller.signal,
  onDownloadProgress: ({ event }) => {
    const xhr = event.target
    const { responseText } = xhr
    // Process the response chunk and update UI
    // ...
  },
})
```

Sources: [src/views/chat/index.vue:108-150](), [service/src/index.ts:22-46]()

### Message Actions

The interface provides several actions for messages:

| Action | Function | Description |
|--------|----------|-------------|
| Regenerate | `onRegenerate()` | Regenerates an AI response using the same prompt |
| Copy Text | `handleCopy()` | Copies message text to clipboard |
| Toggle Raw Text | N/A | Switches between rendered and raw text display |
| Delete | `handleDelete()` | Removes a message from the conversation |
| Export | `handleExport()` | Exports the entire conversation as an image |
| Clear All | `handleClear()` | Clears the entire conversation |

Sources: [src/views/chat/index.vue:206-382](), [src/views/chat/components/Message/index.vue:66-92]()

## Integration with Stores

The chat interface integrates with several Pinia stores:

```mermaid
graph TD
    ChatView["Chat View"]
    
    subgraph "Pinia Stores"
        ChatStore["useChatStore"]
        PromptStore["usePromptStore"]
        AppStore["useAppStore"]
    end
    
    ChatView <--> ChatStore
    ChatView <--> PromptStore
    ChatView <--> AppStore
    
    subgraph "Chat Store Functions"
        addChat["addChat()"]
        updateChat["updateChat()"]
        updateChatSome["updateChatSome()"]
        getChatByUuidAndIndex["getChatByUuidAndIndex()"]
        deleteChatByUuid["deleteChatByUuid()"]
        clearChatByUuid["clearChatByUuid()"]
    end
    
    ChatStore --> addChat
    ChatStore --> updateChat
    ChatStore --> updateChatSome
    ChatStore --> getChatByUuidAndIndex
    ChatStore --> deleteChatByUuid
    ChatStore --> clearChatByUuid
    
    subgraph "Message Data Structure"
        text["text: string"]
        inversion["inversion: boolean"]
        error["error: boolean"]
        loading["loading: boolean"]
        dateTime["dateTime: string"]
        conversationOptions["conversationOptions: object"]
        requestOptions["requestOptions: object"]
    end
```

Sources: [src/views/chat/index.vue:27-31](), [src/store/modules/chat/index.ts:1-201]()

### Chat Store

The chat store manages chat history, active conversations, and message data. Key functions used by the chat interface include:

- `addChat()`: Adds a new message to the conversation
- `updateChat()`: Updates a message with new content
- `updateChatSome()`: Updates specific properties of a message
- `deleteChatByUuid()`: Deletes a message from a conversation
- `clearChatByUuid()`: Clears all messages from a conversation

Sources: [src/store/modules/chat/index.ts:26-184]()

### Prompt Store

The prompt store manages prompt templates that can be accessed through the autocomplete feature. When a user types a message starting with "/", the interface searches for matching templates.

Sources: [src/views/chat/index.vue:44-47](), [src/views/chat/index.vue:408-431]()

## User Interface Features

### Responsive Design

The chat interface adapts to different screen sizes:

```javascript
const { isMobile } = useBasicLayout()

// Mobile-specific classes
const footerClass = computed(() => {
  let classes = ['p-4']
  if (isMobile.value)
    classes = ['sticky', 'left-0', 'bottom-0', 'right-0', 'p-2', 'pr-3', 'overflow-hidden']
  return classes
})
```

On mobile devices, the header is shown and keyboard behavior is modified (Enter to add newline, Ctrl+Enter to submit).

Sources: [src/views/chat/index.vue:29](), [src/views/chat/index.vue:385-398](), [src/views/chat/index.vue:443-448]()

### Input Handling

The interface provides special handling for keyboard shortcuts:

- Desktop: Enter to submit, Shift+Enter for newline
- Mobile: Ctrl+Enter to submit, Enter for newline

The input area also provides autocomplete for prompt templates when typing a message starting with "/".

Sources: [src/views/chat/index.vue:385-398](), [src/views/chat/index.vue:408-431]()

### Export Functionality

The interface allows exporting conversations as images using the `html-to-image` library:

```javascript
function handleExport() {
  // Display confirmation dialog
  // Convert chat to PNG image
  // Download image file
}
```

Sources: [src/views/chat/index.vue:317-353]()

## Error Handling and Cancellation

The interface provides robust error handling for API requests:

- AbortController is used to cancel ongoing requests
- Errors are displayed in the conversation as error messages
- Special handling for cancellation vs. other error types

```javascript
function handleStop() {
  if (loading.value) {
    controller.abort()
    loading.value = false
  }
}
```

Sources: [src/views/chat/index.vue:400-405](), [src/views/chat/index.vue:156-200]()

## Conclusion

The chat interface is the central component of the ChatGPT Web application, providing a comprehensive UI for interacting with the ChatGPT API. It handles message submission, real-time streaming of responses, conversation management, and various user actions through a responsive and interactive interface.

---

# Page: Message Rendering

# Message Rendering

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pnpm-lock.yaml](pnpm-lock.yaml)
- [src/views/chat/components/Message/Text.vue](src/views/chat/components/Message/Text.vue)
- [src/views/chat/components/Message/style.less](src/views/chat/components/Message/style.less)

</details>



## Overview

This document describes the message rendering system in the ChatGPT Web application. The system is responsible for transforming raw text and markdown into formatted HTML content, with support for code syntax highlighting, LaTeX mathematical notation, and mermaid diagrams. This page focuses exclusively on the client-side rendering process; for information about the chat interface as a whole, see [Chat Interface](#3.1).

## Message Rendering Architecture

The message rendering system uses a component-based approach to transform text input into rich, interactive content.

```mermaid
flowchart TD
    subgraph "Message Rendering Flow"
        Input["Raw Input Text"] --> Parser["Markdown Parser (MarkdownIt)"]
        Parser --> Plugins["Markdown Plugins"]
        Plugins --> Rendered["Rendered HTML"]
        Rendered --> Display["Display Component"]
    end

    subgraph "Markdown Plugins"
        MarkdownIt["MarkdownIt Core"] --> MdKatex["KaTeX Plugin"]
        MarkdownIt --> MdLinkAttributes["Link Attributes Plugin"]
        MarkdownIt --> MdMermaid["Mermaid Diagrams Plugin"]
        MarkdownIt --> Highlight["Syntax Highlighting"]
    end

    subgraph "UI Components"
        Text["`Text.vue` Component"] --> MarkdownBody["Markdown Body"]
        Text --> RawText["Raw Text Display"]
        MarkdownBody --> CodeBlocks["Code Blocks"]
        MarkdownBody --> MathFormulas["Math Formulas"]
        MarkdownBody --> MermaidDiagrams["Mermaid Diagrams"]
    end
```

Sources: [src/views/chat/components/Message/Text.vue:1-136]()

## Core Components

The message rendering system is primarily implemented in the `Text.vue` component, which handles:

1. Processing raw text input
2. Applying markdown transformations
3. Rendering specialized content (code, math, diagrams)
4. Handling copy functionality for code blocks
5. Displaying loading/generation states

```mermaid
classDiagram
    class TextComponent {
        +props: TextProps
        +render()
        +addCopyEvents()
        +removeCopyEvents()
        +escapeDollarNumber()
        +escapeBrackets()
    }
    
    class TextProps {
        +inversion?: boolean
        +error?: boolean
        +text?: string
        +loading?: boolean
        +asRawText?: boolean
    }
    
    class MarkdownProcessor {
        +MarkdownIt instance
        +KaTeX plugin
        +LinkAttributes plugin
        +Mermaid plugin
        +highlight() function
    }
    
    TextComponent --> TextProps: uses
    TextComponent --> MarkdownProcessor: processes text with
```

Sources: [src/views/chat/components/Message/Text.vue:12-18](), [src/views/chat/components/Message/Text.vue:26-39]()

## Markdown Processing

The system uses `markdown-it` as its core markdown processor, with several plugins to extend functionality:

1. `@vscode/markdown-it-katex` - For LaTeX mathematical expressions
2. `markdown-it-link-attributes` - For handling links with custom attributes
3. `mermaid-it-markdown` - For rendering mermaid diagrams
4. `highlight.js` - For code syntax highlighting

The markdown processor is configured as follows:

- HTML is disabled for security
- Automatic link detection is enabled
- Code blocks are processed with syntax highlighting

Sources: [src/views/chat/components/Message/Text.vue:2-11](), [src/views/chat/components/Message/Text.vue:26-39]()

## Code Syntax Highlighting

Code blocks within messages are automatically detected and processed with highlight.js. The system:

1. Identifies the language based on the code block's language indicator
2. Applies syntax highlighting using highlight.js
3. Wraps the code in a special container with copy functionality
4. Adds a header displaying the language and a copy button

```mermaid
flowchart TD
    CodeBlock["Code Block in Markdown"] --> LanguageDetection["Language Detection"]
    LanguageDetection -- "Valid Language" --> SyntaxHighlighting["Apply Syntax Highlighting"]
    LanguageDetection -- "Unknown Language" --> AutoHighlight["Auto-detect Language"]
    SyntaxHighlighting --> WrapContainer["Wrap in Container with Header"]
    AutoHighlight --> WrapContainer
    WrapContainer --> AddCopyButton["Add Copy Button"]
```

The `highlightBlock` function creates a container with the highlighted code and copy functionality:

```
function highlightBlock(str: string, lang?: string) {
  return `<pre class="code-block-wrapper">
    <div class="code-block-header">
      <span class="code-block-header__lang">${lang}</span>
      <span class="code-block-header__copy">${t('chat.copyCode')}</span>
    </div>
    <code class="hljs code-block-body ${lang}">${str}</code>
  </pre>`
}
```

Event listeners for copying code are added when the component is mounted, updated, and removed when the component is unmounted.

Sources: [src/views/chat/components/Message/Text.vue:29-36](), [src/views/chat/components/Message/Text.vue:64-94](), [src/views/chat/components/Message/style.less:31-58]()

## Mathematical Notation Support

The system supports LaTeX mathematical notation through the KaTeX library and its markdown-it plugin. Two types of mathematical notation are supported:

1. Inline math using single dollar signs (`$...$`)
2. Block math using double dollar signs (`$$...$$`)

Additionally, the system includes special handling for:

- Dollar signs followed by numbers, which are escaped to avoid being interpreted as math delimiters
- LaTeX bracket notation, transforming `\[...\]` to `$$...$$` and `\(...\)` to `$...$`

```mermaid
flowchart TD
    Input["Input Text"] --> EscapeDollar["Escape Dollar Numbers"]
    EscapeDollar --> EscapeBrackets["Process LaTeX Brackets"]
    EscapeBrackets --> MarkdownIt["Process with MarkdownIt"]
    MarkdownIt --> KaTeX["Process Math with KaTeX"]
    KaTeX --> Output["Rendered Output"]

    subgraph "LaTeX Bracket Processing"
        BracketPatternMatching["Match LaTeX Patterns"]
        CodeBlockPreservation["Preserve Code Blocks"]
        SquareBracketConversion["Convert \\[ \\] to $$...$$"]
        RoundBracketConversion["Convert \\( \\) to $...$"]
    end
```

Sources: [src/views/chat/components/Message/Text.vue:3-4](), [src/views/chat/components/Message/Text.vue:96-123]()

## Mermaid Diagram Rendering

The system supports mermaid diagrams via the `mermaid-it-markdown` plugin. When a mermaid code block is encountered in the markdown, it's rendered as an interactive diagram.

Mermaid diagrams are contained in specially styled containers with the following features:

- Padding for better visual separation
- Border radius for rounded corners
- Horizontal scrolling for large diagrams
- Border and background styling for better visibility

Sources: [src/views/chat/components/Message/Text.vue:6](), [src/views/chat/components/Message/Text.vue:39](), [src/views/chat/components/Message/style.less:60-67]()

## Conditional Rendering and Message Types

The `Text` component supports different rendering modes based on the input props:

### Message Types

| Property | Purpose | Rendering Behavior |
|----------|---------|-------------------|
| `inversion` | Indicates if the message is from the user or AI | Changes background color and styling |
| `error` | Indicates an error state | Applies red text color |
| `loading` | Indicates the message is being generated | Adds animated cursor at the end |
| `asRawText` | Forces plain text rendering | Skips markdown processing |

Based on these properties, the component will:

1. Apply appropriate CSS classes to style the message
2. Determine whether to process the text with markdown or display it as raw text
3. Show loading indicators for messages in generation

```mermaid
flowchart TD
    MessageInput["Message Input Props"] --> IsInversion{"Is inversion?"}
    IsInversion -- "Yes" --> UserMessage["User Message (Right side)"]
    IsInversion -- "No" --> AIMessage["AI Message (Left side)"]
    
    AIMessage --> IsRawText{"asRawText?"}
    IsRawText -- "Yes" --> RawTextDisplay["Display as Raw Text"]
    IsRawText -- "No" --> MarkdownProcess["Process as Markdown"]
    
    MarkdownProcess --> IsLoading{"loading?"}
    IsLoading -- "Yes" --> AddLoadingCursor["Add Blinking Cursor"]
    IsLoading -- "No" --> NormalDisplay["Normal Display"]
    
    UserMessage --> PlainTextDisplay["Display as Plain Text"]
```

Sources: [src/views/chat/components/Message/Text.vue:41-52](), [src/views/chat/components/Message/Text.vue:137-148](), [src/views/chat/components/Message/style.less:68-96]()

## Styling and Theming

The message rendering system includes comprehensive styling with support for both light and dark themes.

### Light Theme Styling
- Background colors for user messages (`#d2f9d1`) and AI messages (`#f4f6f8`)
- Clean, readable typography
- White background for code blocks and mermaid diagrams
- Black cursor for text generation

### Dark Theme Styling
- Adapted background colors for user messages (`#a1dc95`) and AI messages (`#1e1e20`)
- Dark background (`#282c34`) for code blocks
- Green cursor (`#65a665`) for text generation
- Proper contrast for readability

Responsive styling is also implemented for small screens, particularly adjusting code block padding and spacing for mobile devices.

Sources: [src/views/chat/components/Message/style.less:1-143]()

## Loading State and Generation Animation

When a message is being generated (indicated by the `loading` prop), a special animation is applied to show the user that content is still being produced:

1. A blinking cursor is added to the end of the last element in the message
2. The cursor animation uses CSS keyframes to blink at a regular interval
3. The cursor appearance differs between light and dark themes

This provides a visual indicator that more content is coming and helps users understand the AI is still generating the response.

```
&.markdown-body-generate>p:last-child:after {
    animation: blink 1s steps(5, start) infinite;
    color: #000;
    content: '_';
    font-weight: 700;
    margin-left: 3px;
    vertical-align: baseline;
}
```

Sources: [src/views/chat/components/Message/style.less:68-96](), [src/views/chat/components/Message/style.less:102-119]()

## Component Lifecycle Handling

The `Text` component implements Vue lifecycle hooks to properly manage event listeners and DOM interactions:

1. `onMounted` - Adds copy event listeners to code blocks
2. `onUpdated` - Refreshes copy event listeners when the component updates
3. `onUnmounted` - Removes copy event listeners to prevent memory leaks

This ensures that all interactive features (like code copying) work properly throughout the component's lifecycle.

Sources: [src/views/chat/components/Message/Text.vue:125-135]()

---

# Page: Prompt Management

# Prompt Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/assets/recommend.json](src/assets/recommend.json)
- [src/components/common/PromptStore/index.vue](src/components/common/PromptStore/index.vue)
- [src/components/common/index.ts](src/components/common/index.ts)
- [src/store/modules/prompt/helper.ts](src/store/modules/prompt/helper.ts)
- [src/store/modules/prompt/index.ts](src/store/modules/prompt/index.ts)

</details>



## Purpose and Scope

This document describes the prompt management system in the ChatGPT Web application. Prompt templates allow users to store and reuse predefined messages or instructions that can be inserted into conversations with ChatGPT. This page covers how prompt templates are stored, managed, and accessed in the application, including the user interface for creating, editing, importing, and exporting prompts.

For information about how these prompts are used in actual conversations, see [Chat Interface](#3.1).

## System Overview

The prompt management system consists of several interconnected components that work together to provide a complete solution for managing prompt templates.

```mermaid
flowchart TD
    subgraph "User Interface"
        PromptStoreComponent["PromptStore Component"]
        PromptModal["Prompt Modal Dialog"]
    end
    
    subgraph "State Management"
        PromptStore["usePromptStore (Pinia)"]
    end
    
    subgraph "Storage"
        LocalStorage["Browser Local Storage (key: 'promptStore')"]
    end
    
    subgraph "External Resources"
        RecommendJSON["recommend.json"]
        OnlineTemplates["Online Template Repositories"]
    end
    
    User --> PromptStoreComponent
    PromptStoreComponent --> PromptModal
    PromptStoreComponent <--> PromptStore
    PromptStore <--> LocalStorage
    RecommendJSON --> PromptStoreComponent
    OnlineTemplates --> PromptStoreComponent
```

Sources: [src/components/common/PromptStore/index.vue](), [src/store/modules/prompt/index.ts](), [src/store/modules/prompt/helper.ts](), [src/assets/recommend.json]()

## Prompt Data Structure

Prompt templates in the application follow a simple key-value structure:

| Field | Description |
|-------|-------------|
| `key` | The title or name of the prompt template |
| `value` | The actual content of the prompt template |

Each prompt is stored as an object in an array. The application enforces uniqueness for both keys and values to prevent duplicates.

Source: [src/components/common/PromptStore/index.vue:11-16]()

## Prompt Storage and Persistence

Prompt templates are stored in the browser's local storage under the key `promptStore`.

```mermaid
flowchart TD
    subgraph "Pinia Store (usePromptStore)"
        State["state: { promptList: [] }"]
        Actions["actions: 
        - updatePromptList()
        - getPromptList()"]
    end
    
    subgraph "Storage Helper Functions"
        getLocal["getLocalPromptList()"]
        setLocal["setLocalPromptList()"]
    end
    
    subgraph "Browser Storage"
        localStorage["localStorage 
        key: 'promptStore'
        value: { promptList: [] }"]
    end
    
    State <--> Actions
    Actions --> setLocal
    getLocal --> State
    setLocal --> localStorage
    localStorage --> getLocal
```

Sources: [src/store/modules/prompt/index.ts](), [src/store/modules/prompt/helper.ts]()

The persistence is handled through the following flow:

1. When the application loads, the `usePromptStore` retrieves stored prompts from local storage using `getLocalPromptList()`
2. When changes are made to prompts, the `updatePromptList()` action is called, which:
   - Updates the Pinia store state
   - Persists the changes to local storage using `setLocalPromptList()`
3. A watcher in the PromptStore component triggers the `updatePromptList()` action whenever `promptList` changes

Sources: [src/components/common/PromptStore/index.vue:309-315](), [src/store/modules/prompt/index.ts:8-12]()

## User Interface Components

The prompt management UI is built around the `PromptStore` component, which provides a modal dialog for managing prompt templates.

### Main Interface

The PromptStore component is organized into tabs:

1. **Local Tab**: Manages locally stored prompt templates
   - Add, edit, and delete templates
   - Import and export templates
   - Search through existing templates
   
2. **Online Tab**: Downloads templates from online repositories
   - Input URL for template JSON files
   - List of recommended template repositories

Sources: [src/components/common/PromptStore/index.vue:329-446]()

```mermaid
flowchart TD
    subgraph "PromptStore Modal"
        Tabs["NTabs (Segment Type)"]
        
        subgraph "Local Tab"
            ActionButtons["Action Buttons:
            - Add
            - Import
            - Export
            - Clear"]
            SearchInput["Search Input"]
            TemplateList["Template List (Table/List)"]
        end
        
        subgraph "Online Tab"
            UrlInput["URL Input"]
            DownloadButton["Download Button"]
            RecommendList["Recommended Templates List"]
        end
        
        Tabs --> LocalTab["Local Tab"]
        Tabs --> OnlineTab["Online Tab"]
        LocalTab --> ActionButtons
        LocalTab --> SearchInput
        LocalTab --> TemplateList
        OnlineTab --> UrlInput
        OnlineTab --> DownloadButton
        OnlineTab --> RecommendList
    end
```

Sources: [src/components/common/PromptStore/index.vue:329-446]()

### Secondary Modal Interface

A secondary modal dialog appears when adding, editing, or importing prompt templates:

- **Add/Edit Mode**: Fields for prompt title and content
- **Import Mode**: Textarea for pasting JSON content

Sources: [src/components/common/PromptStore/index.vue:447-479]()

## Managing Prompt Templates

### Adding Templates

When a user adds a template:

1. The template's key (title) and value (content) are validated to ensure they don't duplicate existing entries
2. If validation passes, the new template is added to the beginning of the prompt list
3. Changes are automatically persisted to local storage

```mermaid
flowchart TD
    Start["User clicks Add button"] --> ShowModal["Show modal with empty fields"]
    ShowModal --> InputData["User inputs title and content"]
    InputData --> ClickConfirm["User clicks Confirm"]
    ClickConfirm --> CheckDuplicates["Check for duplicate titles/content"]
    
    CheckDuplicates -->|Duplicates found| ShowError["Show error message"]
    CheckDuplicates -->|No duplicates| AddToList["Add template to prompt list"]
    AddToList --> CloseModal["Close modal"]
    CloseModal --> PersistChanges["Persist changes to local storage"]
    
    ShowError --> InputData
```

Sources: [src/components/common/PromptStore/index.vue:93-107]()

### Modifying Templates

When editing an existing template:

1. The selected template's current values are loaded into the modal
2. After editing, validation is performed to check for duplicates (excluding the current template)
3. If validation passes, the template is updated and moved to the beginning of the list

Sources: [src/components/common/PromptStore/index.vue:109-136]()

### Deleting Templates

When deleting a template:

1. The application filters the prompt list to remove the template with the matching key
2. Changes are persisted to local storage

Sources: [src/components/common/PromptStore/index.vue:138-143]()

### Importing Templates

The application supports importing prompt templates from:

1. **Local JSON File**: Users can paste JSON content directly into a text area
2. **Online Sources**: Users can provide a URL to download JSON templates

When importing templates:

1. The JSON structure is parsed and validated
2. The application checks for supported JSON formats (with `key`/`value` or `act`/`prompt` fields)
3. Each template is checked against existing templates to avoid duplicates
4. Valid, non-duplicate templates are added to the beginning of the prompt list

Sources: [src/components/common/PromptStore/index.vue:150-189](), [src/components/common/PromptStore/index.vue:213-239]()

### Exporting Templates

Users can export their prompt templates to a JSON file:

1. The entire prompt list is converted to a JSON string
2. A Blob is created with the JSON content
3. A temporary download link is created and triggered
4. The exported file is named "ChatGPTPromptTemplate.json"

Sources: [src/components/common/PromptStore/index.vue:198-210]()

## Recommended Template Sources

The application includes a predefined list of recommended template sources from which users can download prompts. These recommendations are stored in `recommend.json` and include:

1. Chinese prompt templates: "awesome-chatgpt-prompts-zh"
2. Traditional Chinese prompt templates: "awesome-chatgpt-prompts-zh-TW"

Each recommendation includes:
- A key/name
- A description
- A download URL
- A link to the source repository

Sources: [src/assets/recommend.json](), [src/components/common/PromptStore/index.vue:414-441]()

## Adaptive UI for Mobile Devices

The prompt management interface adapts to different screen sizes:

1. On desktop devices, templates are displayed in a data table
2. On mobile devices, templates are displayed in a list view
3. The interface layout changes based on the device's screen size

The application uses the `useBasicLayout` hook to detect mobile devices and adjust the UI accordingly.

Sources: [src/components/common/PromptStore/index.vue:372-394](), [src/components/common/PromptStore/index.vue:255-260]()

## Integration with Chat Interface

The prompt store is made available to other components through:

1. Exporting the `PromptStore` component in the common components index
2. Exposing the `usePromptStore` Pinia store for accessing prompt data

This allows the Chat Interface to access and use the stored prompt templates during conversations.

Sources: [src/components/common/index.ts:6](), [src/store/modules/prompt/index.ts:5-17]()

## Component and Data Flow Diagram

The following diagram illustrates the complete flow of data and interactions in the prompt management system:

```mermaid
sequenceDiagram
    participant User
    participant PromptStoreUI as "PromptStore Component"
    participant PromptPinia as "usePromptStore (Pinia)"
    participant LocalStorage as "Browser Local Storage"
    participant OnlineSource as "Online Template Source"
    
    Note over User,LocalStorage: Loading Prompts
    PromptPinia->>LocalStorage: getLocalPromptList()
    LocalStorage-->>PromptPinia: Return stored prompts
    PromptPinia-->>PromptStoreUI: Initialize promptList
    
    Note over User,LocalStorage: Adding/Editing Prompts
    User->>PromptStoreUI: Open prompt modal
    User->>PromptStoreUI: Enter/edit prompt data
    User->>PromptStoreUI: Confirm
    PromptStoreUI->>PromptStoreUI: Validate (check duplicates)
    PromptStoreUI->>PromptStoreUI: Update promptList
    PromptStoreUI->>PromptPinia: updatePromptList()
    PromptPinia->>LocalStorage: setLocalPromptList()
    
    Note over User,LocalStorage: Importing Prompts
    User->>PromptStoreUI: Input JSON or URL
    alt Local Import
        PromptStoreUI->>PromptStoreUI: Parse JSON
    else Online Import
        PromptStoreUI->>OnlineSource: Fetch JSON
        OnlineSource-->>PromptStoreUI: Return JSON data
    end
    PromptStoreUI->>PromptStoreUI: Validate & check duplicates
    PromptStoreUI->>PromptStoreUI: Update promptList
    PromptStoreUI->>PromptPinia: updatePromptList()
    PromptPinia->>LocalStorage: setLocalPromptList()
    
    Note over User,LocalStorage: Exporting Prompts
    User->>PromptStoreUI: Click Export
    PromptStoreUI->>PromptStoreUI: Create JSON Blob
    PromptStoreUI-->>User: Download file
```

Sources: [src/components/common/PromptStore/index.vue](), [src/store/modules/prompt/index.ts](), [src/store/modules/prompt/helper.ts]()

---

# Page: Settings System

# Settings System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [service/src/chatgpt/types.ts](service/src/chatgpt/types.ts)
- [service/src/types.ts](service/src/types.ts)
- [src/components/common/Setting/About.vue](src/components/common/Setting/About.vue)
- [src/components/common/Setting/Advanced.vue](src/components/common/Setting/Advanced.vue)
- [src/components/common/Setting/General.vue](src/components/common/Setting/General.vue)
- [src/hooks/useLanguage.ts](src/hooks/useLanguage.ts)
- [src/locales/index.ts](src/locales/index.ts)
- [src/store/modules/app/helper.ts](src/store/modules/app/helper.ts)
- [src/store/modules/settings/helper.ts](src/store/modules/settings/helper.ts)
- [src/store/modules/settings/index.ts](src/store/modules/settings/index.ts)
- [src/store/modules/user/helper.ts](src/store/modules/user/helper.ts)

</details>



The Settings System in ChatGPT Web manages user preferences, application configuration, and AI model parameters. This document describes how settings are organized, persisted, and presented to users through the settings interface. For information about internationalization, see [Internationalization](#3.6).

## Overview

The Settings System consists of three primary categories:
1. **User Profile Settings** - Avatar, name, and description
2. **Application Settings** - Theme and language preferences
3. **AI Model Settings** - System message, temperature, and top_p parameters

These settings are accessed through a tabbed interface in the application, with different Vue components handling each settings category.

```mermaid
graph TD
    subgraph "Settings System Components"
        SettingsView["Settings View"]
        SettingsView --> General["General Settings\n(Theme, Language, User Profile)"]
        SettingsView --> Advanced["Advanced Settings\n(AI Parameters)"]
        SettingsView --> About["About\n(System Information)"]
    end

    subgraph "State Management"
        General --> AppStore["App Store\n(Theme, Language)"]
        General --> UserStore["User Store\n(Avatar, Name, Description)"]
        Advanced --> SettingStore["Setting Store\n(System Message, Temperature, top_p)"]
    end

    subgraph "Storage Layer"
        AppStore --> AppStorage["localStorage: appSetting"]
        UserStore --> UserStorage["localStorage: userStorage"]
        SettingStore --> SettingsStorage["localStorage: settingsStorage"]
    end
```

Sources: [src/components/common/Setting/General.vue](). [src/components/common/Setting/Advanced.vue](). [src/components/common/Setting/About.vue]().

## User Profile Settings

The User Profile settings allow customization of the user's avatar, name, and description, which are displayed in the chat interface.

```mermaid
classDiagram
    class UserInfo {
        avatar: string
        name: string
        description: string
    }
    
    class UserState {
        userInfo: UserInfo
    }
    
    class UserStore {
        +updateUserInfo(options: Partial~UserInfo~)
        +resetUserInfo()
    }
    
    UserStore --> UserState: manages
    UserState --> UserInfo: contains
```

The user profile settings are managed through the `userStore` and persisted in localStorage using the key `userStorage`. Default values are provided in case no saved settings exist.

In the UI, each field (avatar link, name, description) has a separate input field with its own save button, allowing users to update fields individually.

Sources: [src/components/common/Setting/General.vue:11-75](). [src/store/modules/user/helper.ts]().

## Application Settings

### Theme Settings

ChatGPT Web supports three theme options:
- **Auto**: Automatically switches based on system preferences
- **Light**: Enforces light theme
- **Dark**: Enforces dark theme

```mermaid
graph TD
    subgraph "Theme Implementation"
        ThemeSelector["Theme Selector"] --> ThemeSetting["theme: 'light' | 'dark' | 'auto'"]
        ThemeSetting --> AppStore["App Store"]
        AppStore --> LocalStorage["localStorage: appSetting"]
    end
```

Theme settings are applied through the app store and immediately change the application's appearance.

Sources: [src/components/common/Setting/General.vue:38-54](). [src/store/modules/app/helper.ts:5]().

### Language Settings

The application supports multiple languages:
- English (en-US)
- Spanish (es-ES)
- Korean (ko-KR)
- Russian (ru-RU)
- Vietnamese (vi-VN)
- Simplified Chinese (zh-CN)
- Traditional Chinese (zh-TW)

```mermaid
graph TD
    subgraph "Language System Flow"
        LanguageSelector["Language Selector"] --> AppStore["App Store\nsetLanguage(value)"]
        AppStore --> I18nSetup["i18n Setup\nsetLocale()"]
        I18nSetup --> UIRendering["Localized UI\nt() and $t()"]
        AppStore --> LocalStorage["localStorage: appSetting"]
    end
```

When a language is selected:
1. The setting is stored in the app store
2. The `setLocale` function is called to update the Vue i18n instance
3. UI components automatically update to display text in the selected language

The default language is determined based on the user's browser language when first visiting the site.

Sources: [src/components/common/Setting/General.vue:56-64](). [src/locales/index.ts](). [src/hooks/useLanguage.ts](). [src/store/modules/app/helper.ts:7-23]().

## AI Model Settings

Advanced settings control the behavior of the AI model:

1. **System Message**: Sets the initial context/instructions provided to the AI
2. **Temperature**: Controls randomness in responses (0-2, higher = more random)
3. **Top_p**: Controls nucleus sampling (0-1, lower = more focused on likely tokens)

```mermaid
graph TD
    subgraph "AI Model Settings"
        SystemMessage["System Message Input"] --> SettingStore["Setting Store"]
        Temperature["Temperature Slider\n(0-2)"] --> SettingStore
        TopP["top_p Slider\n(0-1)"] --> SettingStore
        SettingStore --> LocalStorage["localStorage: settingsStorage"]
    end
    
    subgraph "Chat Request Flow"
        ChatInput["Chat Input"] --> RequestBuilder["Chat Request Builder"]
        SettingStore --> RequestBuilder
        RequestBuilder --> ApiRequest["API Request with\nsystemMessage, temperature, top_p"]
    end
```

These settings are applied to each API request sent to the ChatGPT service, affecting how the AI responds to user prompts.

The default system message is: "You are ChatGPT, a large language model trained by OpenAI. Follow the user's instructions carefully. Respond using markdown."

Sources: [src/components/common/Setting/Advanced.vue](). [src/store/modules/settings/helper.ts](). [service/src/chatgpt/types.ts:4-11]().

## Chat History Management

The Settings System provides tools to manage chat history:

- **Export**: Downloads chat history as a JSON file
- **Import**: Loads chat history from a previously exported JSON file
- **Clear**: Deletes all stored chat history

```mermaid
sequenceDiagram
    participant User
    participant UI as Settings UI
    participant Storage as Local Storage
    participant FileSystem as File System
    
    %% Export Flow
    User->>UI: Click Export
    UI->>Storage: Get "chatStorage"
    Storage-->>UI: Return chat data
    UI->>FileSystem: Create JSON file
    UI->>User: Download file
    
    %% Import Flow
    User->>UI: Click Import
    UI->>User: File selection dialog
    User->>UI: Select JSON file
    UI->>FileSystem: Read file
    UI->>Storage: Set "chatStorage"
    UI->>UI: Reload page
    
    %% Clear Flow
    User->>UI: Click Clear
    UI->>UI: Show confirmation
    User->>UI: Confirm
    UI->>Storage: Remove "chatStorage"
    UI->>UI: Reload page
```

The export function names the file with the current date (e.g., `chat-store_2023-04-20.json`) and includes all conversation data.

Sources: [src/components/common/Setting/General.vue:77-118]().

## Settings Storage and Persistence

All settings are persisted in the browser's localStorage, organized into three separate stores:

| Store Name | localStorage Key | Contents |
|------------|------------------|----------|
| App Store | `appSetting` | Theme, language preferences |
| User Store | `userStorage` | User avatar, name, description |
| Setting Store | `settingsStorage` | AI system message, temperature, top_p |

```mermaid
graph TD
    subgraph "Storage Access Pattern"
        Component["Settings Component"] --> Store["Pinia Store"]
        Store --> StorageUtil["ss Storage Utility"]
        StorageUtil --> LocalStorage["Browser localStorage"]
    end
    
    subgraph "Settings Initialization"
        AppInit["App Initialization"] --> LoadSettings["Load Stored Settings"]
        LoadSettings --> DefaultCheck["Check for Defaults"]
        DefaultCheck --> MergeSettings["Merge Default + Saved Settings"]
        MergeSettings --> InitialState["Initial State"]
    end
```

Each store follows a similar pattern for managing settings:
1. Default settings are defined in helper files
2. When the store initializes, it tries to load settings from localStorage
3. If no settings exist, default values are used
4. When settings are updated, they are immediately saved to localStorage

Sources: [src/store/modules/app/helper.ts:31-43](). [src/store/modules/settings/helper.ts:11-30](). [src/store/modules/user/helper.ts:15-32](). [src/store/modules/settings/index.ts]().

## Configuration Information Display

The About section displays system configuration information fetched from the backend:

- API model in use (`apiModel`)
- Monthly API usage for ChatGPT API users
- Reverse proxy URL (for unofficial API)
- Timeout settings
- Proxy configurations (SOCKS/HTTPS)

This information is read-only and helps users understand the current backend configuration.

Sources: [src/components/common/Setting/About.vue](). [service/src/types.ts:25-32]().

---

# Page: State Management

# State Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/store/helper.ts](src/store/helper.ts)
- [src/store/index.ts](src/store/index.ts)
- [src/store/modules/app/index.ts](src/store/modules/app/index.ts)
- [src/store/modules/auth/index.ts](src/store/modules/auth/index.ts)

</details>



This document describes the state management system implemented in the ChatGPT-web application. The application uses Pinia, a state management library for Vue.js, to handle various aspects of application state including app settings, authentication, chat data, and user preferences. For information about the specific settings that can be configured, see [Settings System](#3.4).

## Overview

ChatGPT-web implements a centralized state management pattern using Pinia, allowing for predictable state updates and shared state across components. The application organizes its state into several domain-specific stores, each responsible for a particular aspect of the application's functionality.

```mermaid
graph TD
    subgraph "Pinia Store Architecture"
        Store["Store (Pinia)"]
        
        AppStore["AppStore"]
        AuthStore["AuthStore"]
        ChatStore["ChatStore"]
        UserStore["UserStore"]
        PromptStore["PromptStore"]
        SettingStore["SettingStore"]
        
        Store --> AppStore
        Store --> AuthStore
        Store --> ChatStore
        Store --> UserStore
        Store --> PromptStore
        Store --> SettingStore
    end

    subgraph "Vue Components"
        Components["Vue Components"]
        Components -->|"useAppStore()"| AppStore
        Components -->|"useAuthStore()"| AuthStore
        Components -->|"useChatStore()"| ChatStore
        Components -->|"useUserStore()"| UserStore
        Components -->|"usePromptStore()"| PromptStore
        Components -->|"useSettingStore()"| SettingStore
    end

    subgraph "Local Storage Persistence"
        LocalStorage["Browser Local Storage"]
        AppStore -->|"recordState()"| LocalStorage
        AuthStore -->|"setToken()"| LocalStorage
    end
```

Sources: [src/store/helper.ts](), [src/store/index.ts](), [src/store/modules/app/index.ts](), [src/store/modules/auth/index.ts]()

## Store Initialization

The Pinia store is initialized during the Vue application setup process. A central function `setupStore` is called from the application entry point to set up the store:

```mermaid
sequenceDiagram
    participant App as "main.ts"
    participant StoreSetup as "store/index.ts"
    participant PiniaCreate as "store/helper.ts"
    participant Modules as "store/modules/*.ts"
    
    App->>StoreSetup: "setupStore(app)"
    StoreSetup->>PiniaCreate: "import { store }"
    PiniaCreate->>PiniaCreate: "createPinia()"
    StoreSetup->>App: "app.use(store)"
    App->>Modules: "import from store/modules"
```

Sources: [src/store/index.ts](), [src/store/helper.ts]()

## Store Modules

### App Store

The App Store manages application-level state such as theme, language settings, and UI configurations.

```mermaid
classDiagram
    class AppState {
        +Theme theme
        +Language language
        +boolean siderCollapsed
    }
    
    class AppStore {
        +AppState state
        +setSiderCollapsed(collapsed: boolean)
        +setTheme(theme: Theme)
        +setLanguage(language: Language)
        +recordState()
    }
    
    AppStore --> AppState: "manages"
```

The App Store provides the following functionality:
- Theme management (light/dark/auto)
- Language selection
- UI configuration (sidebar collapsed state)
- Persistence of settings to local storage

Key methods:
- `setSiderCollapsed`: Updates the sidebar collapsed state
- `setTheme`: Changes the application theme
- `setLanguage`: Updates the application language
- `recordState`: Persists the current state to local storage

The store also provides a utility function `useAppStoreWithOut` that allows for accessing the store outside of Vue components.

Sources: [src/store/modules/app/index.ts:1-34]()

### Auth Store

The Auth Store handles authentication-related state, including token management and session information.

```mermaid
classDiagram
    class SessionResponse {
        +boolean auth
        +string model
    }
    
    class AuthState {
        +string token
        +SessionResponse session
    }
    
    class AuthStore {
        +AuthState state
        +boolean isChatGPTAPI (getter)
        +getSession()
        +setToken(token: string)
        +removeToken()
    }
    
    AuthStore --> AuthState: "manages"
    AuthState --> SessionResponse: "contains"
```

The Auth Store provides:
- Token management for API authentication
- Session information tracking
- Model type identification (ChatGPTAPI vs ChatGPTUnofficialProxyAPI)

Key methods:
- `getSession`: Fetches the current session information from the API
- `setToken`: Stores an authentication token
- `removeToken`: Removes the current authentication token

Like the App Store, Auth Store also provides a `useAuthStoreWithout` utility function for accessing the store outside of Vue components.

Sources: [src/store/modules/auth/index.ts:1-54]()

## Store Integration with Components

The following diagram illustrates how Vue components typically interact with the store modules in this application:

```mermaid
sequenceDiagram
    participant Component as "Vue Component"
    participant Store as "Pinia Store Module"
    participant API as "API Client"
    participant Backend as "Backend Server"
    participant LocalStorage as "Local Storage"
    
    Component->>Store: "useXxxStore()"
    Component->>Store: "Read state values"
    Component->>Store: "Call action method"
    Store->>API: "Make API request if needed"
    API->>Backend: "HTTP request"
    Backend->>API: "Response data"
    API->>Store: "Return result"
    Store->>Store: "Update state"
    Store->>LocalStorage: "Persist if needed"
    Store-->>Component: "State changes trigger UI updates"
```

A typical component will:
1. Import and use one or more store modules
2. Read state from the store for rendering
3. Call store actions to update state
4. React to state changes automatically through Vue's reactivity system

## Data Persistence

Most store modules implement some form of persistence, typically to the browser's local storage. This ensures that user preferences and application state are maintained between sessions.

```mermaid
graph TD
    subgraph "State Persistence Flow"
        UserAction["User Action"]
        StoreAction["Store Action"]
        StateUpdate["State Update"]
        PersistenceMethod["Persistence Method"]
        LocalStorage["Local Storage"]
        
        UserAction -->|"triggers"| StoreAction
        StoreAction -->|"performs"| StateUpdate
        StateUpdate -->|"calls"| PersistenceMethod
        PersistenceMethod -->|"writes to"| LocalStorage
    end
```

For example, the App Store calls `recordState()` after each state change, which uses `setLocalSetting()` to persist the current state to local storage.

Sources: [src/store/modules/app/index.ts:9-28](), [src/store/modules/auth/index.ts:40-48]()

## Store Setup and Module Exports

The store setup is centralized in the index files, which create and export the store and its modules:

```mermaid
graph LR
    subgraph "Store Module Structure"
        Main["store/index.ts"]
        Helper["store/helper.ts"]
        ModulesIndex["store/modules/index.ts"]
        AppModule["store/modules/app/index.ts"]
        AuthModule["store/modules/auth/index.ts"]
        ChatModule["store/modules/chat/index.ts"]
        OtherModules["Other Module Files"]
        
        Helper -->|"exports createPinia"| Main
        Main -->|"imports setupStore"| Helper
        Main -->|"imports modules"| ModulesIndex
        ModulesIndex -->|"re-exports"| AppModule
        ModulesIndex -->|"re-exports"| AuthModule
        ModulesIndex -->|"re-exports"| ChatModule
        ModulesIndex -->|"re-exports"| OtherModules
    end
```

This structure allows for clean imports in components and a centralized setup process.

Sources: [src/store/index.ts:1-9](), [src/store/helper.ts:1-4]()

## Best Practices

The ChatGPT-web application follows several state management best practices:

1. **Module Separation**: State is divided into domain-specific modules
2. **Typed State**: TypeScript interfaces define the shape of each store's state
3. **Persistence**: Important state is persisted to local storage
4. **Accessor Functions**: Utility functions like `useAppStoreWithOut` provide access to stores outside of components
5. **Clean Actions**: Each store defines clear action methods for state modifications

This structured approach ensures maintainable and predictable state management throughout the application.

---

# Page: Internationalization

# Internationalization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/components/common/Setting/General.vue](src/components/common/Setting/General.vue)
- [src/hooks/useLanguage.ts](src/hooks/useLanguage.ts)
- [src/locales/en-US.ts](src/locales/en-US.ts)
- [src/locales/index.ts](src/locales/index.ts)
- [src/locales/ko-KR.ts](src/locales/ko-KR.ts)
- [src/locales/ru-RU.ts](src/locales/ru-RU.ts)
- [src/locales/zh-CN.ts](src/locales/zh-CN.ts)
- [src/locales/zh-TW.ts](src/locales/zh-TW.ts)
- [src/store/modules/app/helper.ts](src/store/modules/app/helper.ts)

</details>



This document covers the internationalization (i18n) system in the ChatGPT Web application. It explains how the application supports multiple languages, the organization of translation files, and the mechanisms for language detection and switching.

## Supported Languages

The ChatGPT Web application currently supports seven languages:

| Language Code | Language Name     |
|--------------|-------------------|
| en-US        | English           |
| es-ES        | Spanish           |
| ko-KR        | Korean            |
| ru-RU        | Russian           |
| vi-VN        | Vietnamese        |
| zh-CN        | Simplified Chinese|
| zh-TW        | Traditional Chinese|

These languages are defined as a TypeScript type in the application:

```typescript
export type Language = 'en-US' | 'es-ES' | 'ko-KR' | 'ru-RU' | 'vi-VN' | 'zh-CN' | 'zh-TW'
```

Sources: [src/store/modules/app/helper.ts:7]()

## I18n System Architecture

The diagram below illustrates the internationalization system architecture:

```mermaid
graph TD
    User([User]) -->|"Changes language"| LanguageSelect["Language Selector<br>(General.vue)"]
    
    subgraph "I18n System"
        LanguageSelect -->|"appStore.setLanguage()"| AppStore["AppStore"]
        AppStore -->|"setLocale()"| I18nInstance["Vue I18n Instance"]
        I18nInstance -->|"Imports"| TranslationFiles["Language Files<br>(src/locales/*.ts)"]
        I18nInstance -->|"Exports"| TranslationFunctions["$t() / t()"]
        AppStore -->|"useLanguage()"| NaiveUILocale["Naive UI Locale"]
    end
    
    subgraph "Components"
        VueComponents["Vue Components"] -->|"Use"| TranslationFunctions
        VueComponents -->|"Use"| NaiveUILocale
    end

    TranslationFiles -->|"Contain"| Categories["Translation Categories"]

    subgraph "Translation Categories"
        Common["common"]
        Chat["chat"]
        Setting["setting"]
        Store["store"]
    end
```

Sources: [src/locales/index.ts](), [src/hooks/useLanguage.ts](), [src/components/common/Setting/General.vue]()

## Translation Files Structure

Translations are stored in dedicated TypeScript files in the `src/locales` directory. Each language has its own file (e.g., `en-US.ts`, `zh-CN.ts`), and each file exports an object with translations organized into categories.

### Translation Categories

All translation files follow the same structure with four main categories:

1. **common**: General UI elements like buttons and status messages
2. **chat**: Chat interface specific texts
3. **setting**: Settings panel texts
4. **store**: Prompt store related texts

Here's an example of the structure:

```typescript
export default {
  common: {
    add: 'Add',
    save: 'Save',
    // ... other common translations
  },
  chat: {
    newChatButton: 'New Chat',
    placeholder: 'Ask me anything...',
    // ... other chat translations
  },
  // ... other categories
}
```

Sources: [src/locales/en-US.ts](), [src/locales/zh-CN.ts](), [src/locales/zh-TW.ts](), [src/locales/ru-RU.ts](), [src/locales/ko-KR.ts]()

## Translation Lookup Process

The diagram below shows how translation keys in code are resolved to localized text:

```mermaid
graph LR
    subgraph "Vue Component"
        TemplateUsage["{{ $t('setting.language') }}"]
        ScriptUsage["t('common.success')"]
    end
    
    subgraph "I18n System"
        TranslationFunc["t() / $t()"]
        I18nInstance["i18n.global.t()"]
        CurrentLocale["Current Locale: 'en-US'"]
    end
    
    subgraph "Language Files"
        EnUS["en-US.ts: { setting: { language: 'Language' } }"]
        ZhCN["zh-CN.ts: { setting: { language: '语言' } }"]
    end
    
    TemplateUsage -->|"Calls"| TranslationFunc
    ScriptUsage -->|"Calls"| TranslationFunc
    TranslationFunc -->|"Uses"| I18nInstance
    I18nInstance -->|"Checks"| CurrentLocale
    CurrentLocale -->|"Selects"| EnUS
```

Sources: [src/locales/index.ts:32-36]()

## I18n Setup and Configuration

The internationalization system is initialized in `src/locales/index.ts`, which creates a Vue I18n instance and imports all language files.

```typescript
// Creation of the i18n instance
const i18n = createI18n({
  locale: defaultLocale,
  fallbackLocale: 'en-US',
  allowComposition: true,
  messages: {
    'en-US': enUS,
    'es-ES': esES,
    'ko-KR': koKR,
    'ru-RU': ruRU,
    'vi-VN': viVN,
    'zh-CN': zhCN,
    'zh-TW': zhTW,
  },
})
```

The module exports:
- `t`: A global translation function for use in script files
- `setLocale()`: Function to change the active language
- `setupI18n()`: Function to install the i18n plugin in the Vue app

Sources: [src/locales/index.ts:17-40]()

## Language Selection UI

Users can change the application language in the Settings panel. The language selection component is implemented in `src/components/common/Setting/General.vue`.

```mermaid
sequenceDiagram
    participant User
    participant SettingsUI as "Settings UI<br>(General.vue)"
    participant AppStore as "AppStore"
    participant Storage as "Local Storage"
    participant I18n as "I18n System"
    participant UI as "UI Components"
    
    User->>SettingsUI: Select language (e.g., 'zh-CN')
    SettingsUI->>AppStore: appStore.setLanguage('zh-CN')
    AppStore->>Storage: ss.set(LOCAL_NAME, setting)
    AppStore->>I18n: setLocale('zh-CN')
    
    Note over UI: App re-renders with new language
    
    UI->>I18n: $t('setting.language')
    I18n-->>UI: Return '语言' (for zh-CN)
```

The language options are defined as an array of objects:

```typescript
const languageOptions: { label: string; key: Language; value: Language }[] = [
  { label: 'English', key: 'en-US', value: 'en-US' },
  { label: 'Español', key: 'es-ES', value: 'es-ES' },
  { label: '한국어', key: 'ko-KR', value: 'ko-KR' },
  { label: 'Русский язык', key: 'ru-RU', value: 'ru-RU' },
  { label: 'Tiếng Việt', key: 'vi-VN', value: 'vi-VN' },
  { label: '简体中文', key: 'zh-CN', value: 'zh-CN' },
  { label: '繁體中文', key: 'zh-TW', value: 'zh-TW' },
]
```

Sources: [src/components/common/Setting/General.vue:56-64](), [src/components/common/Setting/General.vue:208-217]()

## Default Language Detection

The application attempts to detect the user's preferred language based on browser settings using the following mechanism:

1. Check if there's a stored language preference in local storage
2. If not, check the browser's `navigator.language` and map it to a supported language
3. If no mapping is found, default to a predefined language (typically 'zh-CN')

```typescript
// Language mapping function
const languageMap: { [key: string]: Language } = {
  'en': 'en-US',
  'en-US': 'en-US',
  'es': 'es-ES',
  'es-ES': 'es-ES',
  'ko': 'ko-KR',
  'ko-KR': 'ko-KR',
  'ru': 'ru-RU',
  'ru-RU': 'ru-RU',
  'vi': 'vi-VN',
  'vi-VN': 'vi-VN',
  'zh': 'zh-CN',
  'zh-CN': 'zh-CN',
  'zh-TW': 'zh-TW',
}

// Default setting function that detects browser language
export function defaultSetting(): AppState {
  const language = languageMap[navigator.language]
  return { siderCollapsed: false, theme: 'light', language }
}
```

Sources: [src/store/modules/app/helper.ts:9-23](), [src/store/modules/app/helper.ts:31-34]()

## Integration with Naive UI

The application integrates the i18n system with Naive UI components to ensure consistent localization. This is handled by the `useLanguage` hook, which maps the application language to the corresponding Naive UI locale:

```typescript
export function useLanguage() {
  const appStore = useAppStore()

  const language = computed(() => {
    setLocale(appStore.language)
    switch (appStore.language) {
      case 'en-US':
        return enUS
      case 'es-ES':
        return esAR
      case 'ko-KR':
        return koKR
      case 'vi-VN':
        return viVN
      case 'ru-RU':
        return ruRU
      case 'zh-CN':
        return zhCN
      case 'zh-TW':
        return zhTW
      default:
        return enUS
    }
  })

  return { language }
}
```

Sources: [src/hooks/useLanguage.ts:6-32]()

## Using Translations in the Application

Translations can be used in Vue components in two ways:

1. In templates, using the `$t` function:
   ```html
   <div>{{ $t('common.save') }}</div>
   ```

2. In script sections, using the imported `t` function:
   ```typescript
   import { t } from '@/locales'
   
   function showMessage() {
     ms.success(t('common.success'))
   }
   ```

Examples of this can be seen throughout the application, such as in the General Settings component:

```html
<span class="flex-shrink-0 w-[100px]">{{ $t('setting.language') }}</span>
```

Sources: [src/components/common/Setting/General.vue:209](), [src/components/common/Setting/General.vue:68]()

## Adding a New Language

To add a new language to the application, you would need to:

1. Create a new translation file in the `src/locales` directory
2. Add the language to the `Language` type in `src/store/modules/app/helper.ts`
3. Add the language to the `languageMap` object in the same file
4. Import and add the language file to the i18n instance in `src/locales/index.ts`
5. Add the language option to the `languageOptions` array in `src/components/common/Setting/General.vue`
6. Add the corresponding Naive UI locale mapping in `src/hooks/useLanguage.ts`

---

# Page: Backend Service

# Backend Service

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [service/package.json](service/package.json)
- [service/pnpm-lock.yaml](service/pnpm-lock.yaml)
- [service/src/chatgpt/index.ts](service/src/chatgpt/index.ts)

</details>



## Purpose and Scope

The Backend Service is an Express.js application that serves as the middleware between the frontend user interface and the ChatGPT APIs. It handles API communication, authentication, rate limiting, proxy configuration, and efficiently streams responses back to the client.

For information about how the backend integrates with specific ChatGPT APIs, see [ChatGPT Integration](#4.2).

## Architecture

### Backend Service Architecture Diagram

```mermaid
graph TD
    Client["Frontend Client"] <-->|"HTTP Requests/Responses"| APILayer["Express API Layer"]
    
    APILayer --> Auth["Authentication & Rate Limiting"]
    Auth --> ChatProcessor["chatReplyProcess Function"]
    
    ChatProcessor --> APISelector["API Mode Selector"]
    
    APISelector -->|"OPENAI_API_KEY"| OfficialAPI["ChatGPTAPI"]
    APISelector -->|"OPENAI_ACCESS_TOKEN"| UnofficialAPI["ChatGPTUnofficialProxyAPI"]
    
    OfficialAPI --> ProxyManager["setupProxy Function"]
    UnofficialAPI --> ProxyManager
    
    ProxyManager -->|"SOCKS_PROXY_HOST/PORT"| SOCKSProxy["SOCKS Proxy"]
    ProxyManager -->|"HTTPS_PROXY"| HTTPSProxy["HTTPS Proxy"]
    
    SOCKSProxy --> OpenAI["OpenAI API"]
    HTTPSProxy --> OpenAI
    ProxyManager -->|"Direct"| OpenAI
    
    UnofficialAPI --> ReverseProxy["API_REVERSE_PROXY"]
    ReverseProxy --> ChatGPTBackend["ChatGPT Backend"]
```

The backend service is built on Node.js and Express.js framework. It processes incoming requests from the frontend, routes them to the appropriate ChatGPT API implementation, and handles streaming responses back to the client.

Key components:
- **Express API Layer**: Handles HTTP requests and responses
- **Authentication & Rate Limiting**: Validates requests and enforces usage limits
- **Chat Processing**: Formats messages and manages API interactions
- **API Mode Selector**: Chooses between official and unofficial APIs based on configuration
- **Proxy Manager**: Configures and manages proxy connections for API requests

Sources: [service/package.json](), [service/src/chatgpt/index.ts]()

## Request Processing Flow

### Chat Request Flow Diagram

```mermaid
sequenceDiagram
    participant Client as "Frontend Client"
    participant Express as "Express API"
    participant Auth as "Authentication"
    participant Rate as "Rate Limiter"
    participant Chat as "chatReplyProcess"
    participant API as "ChatGPT API/Proxy"
    participant OpenAI as "OpenAI API"
    
    Client->>Express: POST /chat-process
    Express->>Auth: Validate AUTH_SECRET_KEY (if configured)
    Auth->>Rate: Check MAX_REQUEST_PER_HOUR (if configured)
    Rate->>Chat: Process chat request
    
    Chat->>API: api.sendMessage(message, options)
    
    alt Official API (ChatGPTAPI)
        API->>OpenAI: Request to OpenAI API endpoint
    else Unofficial API (ChatGPTUnofficialProxyAPI)
        API->>OpenAI: Request via reverse proxy
    end
    
    loop For each chunk of response
        OpenAI-->>API: Stream response chunk
        API-->>Chat: Process chunk (onProgress callback)
        Chat-->>Express: Format response
        Express-->>Client: Stream response chunk
    end
```

When the frontend sends a chat request, it goes through the following steps:
1. Request is received by the Express API
2. Authentication is verified if `AUTH_SECRET_KEY` is configured
3. Rate limiting is applied if `MAX_REQUEST_PER_HOUR` is set
4. The `chatReplyProcess` function processes the request:
   - Formats the message with appropriate options
   - Handles system messages and temperature settings
   - Maintains conversation context
5. The message is sent to the selected ChatGPT API
6. The response is streamed back to the client in chunks
7. Error handling captures and translates API errors to user-friendly messages

Sources: [service/src/chatgpt/index.ts:105-139]()

## API Integration

The backend supports two methods for accessing ChatGPT:

### Dual API Mode Diagram

```mermaid
graph TD
    Config["Environment Variables"] --> Decision{"OPENAI_API_KEY exists?"}
    
    Decision -->|"Yes"| OfficialAPI["ChatGPTAPI Mode"]
    Decision -->|"No"| UnofficialCheck{"OPENAI_ACCESS_TOKEN exists?"}
    
    UnofficialCheck -->|"Yes"| UnofficialAPI["ChatGPTUnofficialProxyAPI Mode"]
    UnofficialCheck -->|"No"| Error["Error: Missing credentials"]
    
    OfficialAPI --> OfficialConfig["Configure with:
                                  - OPENAI_API_KEY
                                  - OPENAI_API_MODEL
                                  - OPENAI_API_BASE_URL"]
    
    UnofficialAPI --> UnofficialConfig["Configure with:
                                      - OPENAI_ACCESS_TOKEN
                                      - API_REVERSE_PROXY
                                      - OPENAI_API_MODEL"]
    
    OfficialConfig --> Usage["API Usage Tracking"]
    OfficialConfig --> Models["Model Configuration"]
    UnofficialConfig --> ProxySetup["Reverse Proxy Setup"]
```

1. **Official API Mode (ChatGPTAPI)**
   - Uses OpenAI's official API with an API key
   - More reliable and officially supported
   - Requires payment based on token usage
   - Configurable model selection (default: gpt-3.5-turbo)
   - Adjustable token limits based on model type

2. **Unofficial Proxy Mode (ChatGPTUnofficialProxyAPI)**
   - Uses an unofficial proxy with an access token
   - Free to use but less reliable
   - May break with changes to ChatGPT's frontend
   - Uses a reverse proxy to bypass Cloudflare (default: https://ai.fakeopen.com/api/conversation)

The mode selection happens in [service/src/chatgpt/index.ts:37-103]() during the initialization of the service.

Sources: [service/src/chatgpt/index.ts:30-103](), [README.md:41-66]()

## Backend API Endpoints

While the complete API routes are not visible in the provided code, the backend appears to expose the following endpoints:

1. **Chat Processing Endpoint**
   - Likely at `/chat-process`
   - Handles chat message processing
   - Uses `chatReplyProcess` function to communicate with ChatGPT APIs
   - Supports streaming responses

2. **Configuration Endpoint**
   - Likely at `/config`
   - Returns backend configuration information
   - Uses `chatConfig` function to gather and return configuration data

Sources: [service/src/chatgpt/index.ts:105-139](), [service/src/chatgpt/index.ts:191-202]()

## Environment Configuration

### Configuration System Diagram

```mermaid
graph TD
    EnvFile[".env File"] --> EnvVars["Environment Variables"]
    DockerCompose["docker-compose.yml"] --> EnvVars
    CommandLine["Command Line Arguments"] --> EnvVars
    
    EnvVars --> ApiConfig["API Configuration"]
    EnvVars --> ProxyConfig["Proxy Configuration"]
    EnvVars --> SecurityConfig["Security Configuration"]
    EnvVars --> TimeoutConfig["Timeout Configuration"]
    
    ApiConfig --> OPENAI_API_KEY["OPENAI_API_KEY: API key for official API"]
    ApiConfig --> OPENAI_ACCESS_TOKEN["OPENAI_ACCESS_TOKEN: Access token for unofficial API"]
    ApiConfig --> OPENAI_API_MODEL["OPENAI_API_MODEL: Model to use (default: gpt-3.5-turbo)"]
    ApiConfig --> OPENAI_API_BASE_URL["OPENAI_API_BASE_URL: Base URL for API requests"]
    ApiConfig --> API_REVERSE_PROXY["API_REVERSE_PROXY: URL for reverse proxy"]
    ApiConfig --> OPENAI_API_DISABLE_DEBUG["OPENAI_API_DISABLE_DEBUG: Disable debug logs"]
    
    ProxyConfig --> SOCKS_PROXY_HOST["SOCKS_PROXY_HOST: SOCKS proxy hostname"]
    ProxyConfig --> SOCKS_PROXY_PORT["SOCKS_PROXY_PORT: SOCKS proxy port"]
    ProxyConfig --> SOCKS_PROXY_USERNAME["SOCKS_PROXY_USERNAME: SOCKS proxy username"]
    ProxyConfig --> SOCKS_PROXY_PASSWORD["SOCKS_PROXY_PASSWORD: SOCKS proxy password"]
    ProxyConfig --> HTTPS_PROXY["HTTPS_PROXY: HTTPS proxy URL"]
    ProxyConfig --> ALL_PROXY["ALL_PROXY: Global proxy URL"]
    
    SecurityConfig --> AUTH_SECRET_KEY["AUTH_SECRET_KEY: Access permission key"]
    SecurityConfig --> MAX_REQUEST_PER_HOUR["MAX_REQUEST_PER_HOUR: Rate limiting"]
    
    TimeoutConfig --> TIMEOUT_MS["TIMEOUT_MS: Request timeout in milliseconds"]
```

The backend service is highly configurable through environment variables, which can be set in the `.env` file, docker-compose.yml, or via command line.

### Key Configuration Options

| Environment Variable | Purpose | Default |
|---------------------|---------|---------|
| `OPENAI_API_KEY` | API key for official OpenAI API | None |
| `OPENAI_ACCESS_TOKEN` | Access token for unofficial proxy API | None |
| `OPENAI_API_MODEL` | Model to use for requests | gpt-3.5-turbo |
| `OPENAI_API_BASE_URL` | Base URL for API requests | https://api.openai.com |
| `API_REVERSE_PROXY` | URL for reverse proxy | https://ai.fakeopen.com/api/conversation |
| `AUTH_SECRET_KEY` | Secret key for access control | None (no auth) |
| `MAX_REQUEST_PER_HOUR` | Maximum requests per hour | 0 (unlimited) |
| `TIMEOUT_MS` | Request timeout in milliseconds | 100000 (100s) |
| `SOCKS_PROXY_HOST` | SOCKS proxy hostname | None |
| `SOCKS_PROXY_PORT` | SOCKS proxy port | None |
| `HTTPS_PROXY` | HTTPS proxy URL | None |
| `ALL_PROXY` | Global proxy URL | None |

Sources: [README.md:152-175](), [service/src/chatgpt/index.ts:15-34]()

## Proxy Support

### Proxy Configuration Diagram

```mermaid
graph TD
    SetupProxy["setupProxy Function"] --> CheckSOCKS{"SOCKS Proxy Configured?"}
    
    CheckSOCKS -->|"Yes"| ConfigureSOCKS["Configure SocksProxyAgent with:
                                        - hostname
                                        - port
                                        - username (if provided)
                                        - password (if provided)"]
    
    CheckSOCKS -->|"No"| CheckHTTPS{"HTTPS or ALL_PROXY Configured?"}
    
    CheckHTTPS -->|"Yes"| ConfigureHTTPS["Configure HttpsProxyAgent with proxy URL"]
    
    CheckHTTPS -->|"No"| DirectFetch["Use direct fetch without proxy"]
    
    ConfigureSOCKS --> CustomFetch["Use custom fetch with proxy agent"]
    ConfigureHTTPS --> CustomFetch
    DirectFetch --> StandardFetch["Use standard fetch"]
    
    CustomFetch --> APIRequests["API Requests"]
    StandardFetch --> APIRequests
```

The backend supports multiple proxy configurations for making requests to the ChatGPT APIs:

1. **SOCKS Proxy**
   - Configured with `SOCKS_PROXY_HOST` and `SOCKS_PROXY_PORT`
   - Optional authentication with `SOCKS_PROXY_USERNAME` and `SOCKS_PROXY_PASSWORD`
   - Uses `socks-proxy-agent` package

2. **HTTPS Proxy**
   - Configured with `HTTPS_PROXY` or `ALL_PROXY`
   - Uses `https-proxy-agent` package
   - Supports http, https, and socks5 protocols

3. **Direct Connection**
   - Used when no proxy is configured

The proxy setup is managed by the `setupProxy` function in [service/src/chatgpt/index.ts:204-230]().

Sources: [service/src/chatgpt/index.ts:204-230](), [service/package.json:26-36]()

## Error Handling

The backend provides standardized error handling for common API errors:

### Error Codes and Messages

| Error Code | Error Message |
|------------|---------------|
| 401 | [OpenAI] 提供错误的API密钥 \| Incorrect API key provided |
| 403 | [OpenAI] 服务器拒绝访问，请稍后再试 \| Server refused to access, please try again later |
| 502 | [OpenAI] 错误的网关 \| Bad Gateway |
| 503 | [OpenAI] 服务器繁忙，请稍后再试 \| Server is busy, please try again later |
| 504 | [OpenAI] 网关超时 \| Gateway Time-out |
| 500 | [OpenAI] 服务器繁忙，请稍后再试 \| Internal Server Error |

When an error occurs during API communication, the error code is mapped to a user-friendly message and returned to the client.

Sources: [service/src/chatgpt/index.ts:17-24](), [service/src/chatgpt/index.ts:132-138]()

## Usage Tracking

The backend includes functionality to track API usage for the official OpenAI API:

### Usage Tracking Flow

```mermaid
sequenceDiagram
    participant Config as "chatConfig Function"
    participant Usage as "fetchUsage Function"
    participant FormatDate as "formatDate Function"
    participant OpenAI as "OpenAI Billing API"
    
    Config->>Usage: Request current usage
    
    Usage->>FormatDate: Get start and end dates (current month)
    FormatDate-->>Usage: Return formatted dates
    
    Usage->>OpenAI: Request usage data
    OpenAI-->>Usage: Return usage data
    
    Usage->>Usage: Calculate and format usage amount
    Usage-->>Config: Return formatted usage string
    
    Config->>Client: Return configuration with usage
```

The backend fetches API usage information from the OpenAI billing API for the current month and returns it as part of the configuration response. This allows users to monitor their API costs.

Sources: [service/src/chatgpt/index.ts:141-179](), [service/src/chatgpt/index.ts:181-189](), [service/src/chatgpt/index.ts:191-202]()

## Deployment Options

The backend service can be deployed in various ways:

1. **Docker Deployment**
   - Using the provided Dockerfile
   - Configure with environment variables
   - Example:
     ```bash
     docker run --name chatgpt-web -d -p 127.0.0.1:3002:3002 --env OPENAI_API_KEY=your_api_key chatgpt-web
     ```

2. **Railway Deployment**
   - One-click deployment with the Railway button
   - Configure environment variables in the Railway dashboard

3. **Kubernetes (Sealos) Deployment**
   - One-click deployment with the Sealos button
   - Configure environment variables in the Sealos dashboard

4. **Manual Deployment**
   - Copy the `service` folder to a server with Node.js
   - Install dependencies with `pnpm install`
   - Build with `pnpm build`
   - Run with `pnpm prod`

For more detailed deployment instructions, see [Deployment](#6).

Sources: [README.md:176-304]()

## Node.js Requirements

The backend service requires:
- Node.js version `^16 || ^18 || ^20`
- PNPM for package management

Run the following commands to start the backend in development mode:

```bash
cd service
pnpm install
pnpm start
```

For production deployment, build the service first:

```bash
cd service
pnpm install
pnpm build
pnpm prod
```

Sources: [README.md:90-104](), [service/package.json:14-24]()

---

# Page: API Endpoints

# API Endpoints

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/api/index.ts](src/api/index.ts)
- [src/components/common/Setting/index.vue](src/components/common/Setting/index.vue)

</details>



## Purpose and Scope
This document outlines the backend API endpoints in the ChatGPT Web application. These endpoints form the communication interface between the frontend Vue.js components and the backend Express server, enabling chat functionality, configuration management, session handling, and authentication verification.

For information about how these endpoints are integrated with the ChatGPT API, see [ChatGPT Integration](#4.2). For details about security features implemented in these endpoints, see [Security and Rate Limiting](#4.3).

## API Endpoints Overview
The ChatGPT Web application exposes several RESTful API endpoints, all using the POST method. Each endpoint serves a specific function:

| Endpoint | Method | Description | Key Parameters |
|----------|--------|-------------|---------------|
| `/chat` | POST | Non-streaming chat endpoint | prompt, options |
| `/chat-process` | POST | Streaming chat endpoint | prompt, options, systemMessage*, temperature*, top_p* |
| `/config` | POST | Retrieves application configuration | None |
| `/session` | POST | Manages user sessions | None |
| `/verify` | POST | Verifies authentication tokens | token |

*Parameters only included when using ChatGPT API mode

## API Client and Backend Architecture

The following diagram illustrates the relationship between frontend API client functions and backend API endpoints:

```mermaid
graph TD
    Frontend["Frontend"] --> APIClient["API Client Layer"]
    
    subgraph "Frontend API Client Functions"
        fetchChatAPI["fetchChatAPI"]
        fetchChatAPIProcess["fetchChatAPIProcess"]
        fetchChatConfig["fetchChatConfig"]
        fetchSession["fetchSession"]
        fetchVerify["fetchVerify"]
    end
    
    subgraph "Backend API Endpoints"
        ChatEndpoint["/chat"]
        ChatProcessEndpoint["/chat-process"]
        ConfigEndpoint["/config"]
        SessionEndpoint["/session"]
        VerifyEndpoint["/verify"]
    end
    
    APIClient --> fetchChatAPI
    APIClient --> fetchChatAPIProcess
    APIClient --> fetchChatConfig
    APIClient --> fetchSession
    APIClient --> fetchVerify
    
    fetchChatAPI --> ChatEndpoint
    fetchChatAPIProcess --> ChatProcessEndpoint
    fetchChatConfig --> ConfigEndpoint
    fetchSession --> SessionEndpoint
    fetchVerify --> VerifyEndpoint
    
    subgraph "Backend API Handlers"
        ChatHandler["Chat Handler"]
        ConfigHandler["Config Handler"]
        SessionHandler["Session Handler"]
        VerifyHandler["Verify Handler"]
    end
    
    ChatEndpoint --> ChatHandler
    ChatProcessEndpoint --> ChatHandler
    ConfigEndpoint --> ConfigHandler
    SessionEndpoint --> SessionHandler
    VerifyEndpoint --> VerifyHandler
    
    ChatHandler --> ChatGPT["ChatGPT API/Proxy"]
```

Sources: [src/api/index.ts](). 

## Detailed API Endpoint Descriptions

### /chat

This endpoint handles chat requests in a non-streaming manner, returning complete responses rather than streaming partial responses.

**Request Parameters:**
- `prompt` (string): The user message to send to ChatGPT
- `options` (object, optional): Additional conversation options
  - `conversationId` (string, optional): ID of the ongoing conversation
  - `parentMessageId` (string, optional): ID of the parent message

**Response:**
- A complete chat response from the ChatGPT API

**Client Implementation:**
This endpoint is accessed through the `fetchChatAPI` function in the frontend:

```typescript
export function fetchChatAPI<T = any>(
  prompt: string,
  options?: { conversationId?: string; parentMessageId?: string },
  signal?: GenericAbortSignal,
) {
  return post<T>({
    url: '/chat',
    data: { prompt, options },
    signal,
  })
}
```

Sources: [src/api/index.ts:5-15]()

### /chat-process

This is the primary chat endpoint that supports streaming responses, allowing real-time updates as the AI generates its response. It's the main endpoint used for chat interactions in the application.

**Request Parameters:**
- `prompt` (string): The user message to send to ChatGPT
- `options` (object, optional): Additional conversation options
  - `conversationId` (string, optional): ID of the ongoing conversation
  - `parentMessageId` (string, optional): ID of the parent message
- When using the ChatGPT API mode, these additional parameters are included:
  - `systemMessage` (string): System message for setting the AI's behavior
  - `temperature` (number): Controls randomness of the output (0-1)
  - `top_p` (number): Controls diversity via nucleus sampling (0-1)

**Response:**
- Streaming JSON chunks containing partial responses from ChatGPT

**Client Implementation:**
This endpoint is accessed through the `fetchChatAPIProcess` function which supports an `onDownloadProgress` callback to handle streaming responses:

```typescript
export function fetchChatAPIProcess<T = any>(
  params: {
    prompt: string
    options?: { conversationId?: string; parentMessageId?: string }
    signal?: GenericAbortSignal
    onDownloadProgress?: (progressEvent: AxiosProgressEvent) => void },
) {
  const settingStore = useSettingStore()
  const authStore = useAuthStore()

  let data: Record<string, any> = {
    prompt: params.prompt,
    options: params.options,
  }

  if (authStore.isChatGPTAPI) {
    data = {
      ...data,
      systemMessage: settingStore.systemMessage,
      temperature: settingStore.temperature,
      top_p: settingStore.top_p,
    }
  }

  return post<T>({
    url: '/chat-process',
    data,
    signal: params.signal,
    onDownloadProgress: params.onDownloadProgress,
  })
}
```

Sources: [src/api/index.ts:23-53]()

## Chat Process Data Flow

The following sequence diagram illustrates the data flow for the `/chat-process` endpoint, showing how streaming responses are handled:

```mermaid
sequenceDiagram
    participant User as "User"
    participant UI as "Vue UI Components"
    participant ChatStore as "Chat Store"
    participant fetchChatAPIProcess as "fetchChatAPIProcess"
    participant ChatProcessEndpoint as "/chat-process"
    participant ChatHandler as "Chat Handler"
    participant ChatGPT as "ChatGPT API/Proxy"
    
    User->>UI: Enter message
    UI->>ChatStore: Add user message
    UI->>fetchChatAPIProcess: Call with prompt and options
    
    alt ChatGPT API Mode
        fetchChatAPIProcess->>fetchChatAPIProcess: Add systemMessage, temperature, top_p
    end
    
    fetchChatAPIProcess->>ChatProcessEndpoint: POST request with data
    ChatProcessEndpoint->>ChatHandler: Process request
    
    alt With Auth Enabled
        ChatHandler->>ChatHandler: Verify auth token
    end
    
    ChatHandler->>ChatGPT: Forward request
    
    loop For each response chunk
        ChatGPT-->>ChatHandler: Stream response chunk
        ChatHandler-->>ChatProcessEndpoint: Process chunk
        ChatProcessEndpoint-->>fetchChatAPIProcess: Stream JSON chunk
        fetchChatAPIProcess-->>UI: Process response via onDownloadProgress
        UI->>ChatStore: Update conversation with new content
        ChatStore-->>UI: UI updates with new content
        UI-->>User: See updated response
    end
```

Sources: [src/api/index.ts:23-53]()

### /config

This endpoint retrieves the application configuration from the server.

**Request Parameters:** None

**Response:**
- Application configuration settings which may include:
  - API mode (ChatGPT API or Unofficial Proxy)
  - Available models
  - System features and limitations

**Client Implementation:**
```typescript
export function fetchChatConfig<T = any>() {
  return post<T>({
    url: '/config',
  })
}
```

Sources: [src/api/index.ts:17-21]()

### /session

This endpoint manages user sessions, potentially establishing or validating a session for the client.

**Request Parameters:** None

**Response:**
- Session information, potentially including authentication status and user details

**Client Implementation:**
```typescript
export function fetchSession<T>() {
  return post<T>({
    url: '/session',
  })
}
```

Sources: [src/api/index.ts:55-59]()

### /verify

This endpoint verifies authentication tokens, checking if they are valid and have the necessary permissions.

**Request Parameters:**
- `token` (string): The authentication token to verify

**Response:**
- Token verification result indicating if the token is valid and authorized

**Client Implementation:**
```typescript
export function fetchVerify<T>(token: string) {
  return post<T>({
    url: '/verify',
    data: { token },
  })
}
```

Sources: [src/api/index.ts:61-66]()

## API Parameters and Store Integration

The following diagram shows the API endpoints, their parameters, and how they integrate with the application's store system:

```mermaid
graph TD
    subgraph "API Endpoints and Parameters"
        ChatEndpoint["/chat"]
        ChatParams["Parameters:
- prompt: string
- options?: object"]
        
        ChatProcessEndpoint["/chat-process"]
        ChatProcessParams["Parameters:
- prompt: string
- options?: object
- systemMessage?: string
- temperature?: number
- top_p?: number"]
        
        ConfigEndpoint["/config"]
        ConfigParams["Parameters: None"]
        
        SessionEndpoint["/session"]
        SessionParams["Parameters: None"]
        
        VerifyEndpoint["/verify"]
        VerifyParams["Parameters:
- token: string"]
    end
    
    ChatEndpoint --- ChatParams
    ChatProcessEndpoint --- ChatProcessParams
    ConfigEndpoint --- ConfigParams
    SessionEndpoint --- SessionParams
    VerifyEndpoint --- VerifyParams
    
    subgraph "Store Integration"
        AuthStore["Auth Store"]
        SettingStore["Setting Store"]
    end
    
    AuthStore -->|"isChatGPTAPI"| ChatProcessEndpoint
    SettingStore -->|"systemMessage"| ChatProcessEndpoint
    SettingStore -->|"temperature"| ChatProcessEndpoint
    SettingStore -->|"top_p"| ChatProcessEndpoint
```

Sources: [src/api/index.ts:30-45](), [src/components/common/Setting/index.vue:22-24]()

## Authentication Integration

The API endpoints may require authentication depending on the server configuration. Authentication is handled by including a token in the request headers, which is verified by the backend before processing the request.

The `isChatGPTAPI` flag from the auth store determines which parameters are included in requests to the `/chat-process` endpoint:

- When `true`, additional parameters (systemMessage, temperature, top_p) are included from the settings store.
- When `false`, only the basic parameters (prompt, options) are included.

This conditional behavior allows the application to work with both the official ChatGPT API and the unofficial proxy API, each requiring different parameters.

Sources: [src/api/index.ts:38-45]()

## Response Types

Each API endpoint returns a specific type of response:

```mermaid
graph TD
    subgraph "API Endpoints"
        ChatEndpoint["/chat"]
        ChatProcessEndpoint["/chat-process"]
        ConfigEndpoint["/config"]
        SessionEndpoint["/session"]
        VerifyEndpoint["/verify"]
    end
    
    subgraph "Response Types"
        NonStreaming["Non-streaming Complete Response"]
        Streaming["Streaming Partial Responses"]
        ConfigData["Configuration Data"]
        SessionData["Session Information"]
        VerifyResult["Verification Result"]
    end
    
    ChatEndpoint --> NonStreaming
    ChatProcessEndpoint --> Streaming
    ConfigEndpoint --> ConfigData
    SessionEndpoint --> SessionData
    VerifyEndpoint --> VerifyResult
```

Sources: [src/api/index.ts]()

## Technical Implementation Details

The API client functions are implemented in the `src/api/index.ts` file. These functions use the `post` utility from `@/utils/request` to send HTTP requests to the backend endpoints.

All API requests share these characteristics:
1. They use the POST HTTP method
2. They return promises that resolve to the response data
3. They have type parameters for TypeScript type safety

The most complex endpoint, `/chat-process`, includes these additional features:
1. Integration with auth store to determine API mode
2. Integration with settings store for ChatGPT API-specific parameters
3. Support for signal to enable request cancellation
4. Support for onDownloadProgress callback to handle streaming responses

Sources: [src/api/index.ts]()

---

# Page: ChatGPT Integration

# ChatGPT Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [service/src/chatgpt/index.ts](service/src/chatgpt/index.ts)

</details>



This document details how the chatgpt-web application interfaces with ChatGPT services through different API methods. The integration layer provides a unified interface that handles API communication, message formatting, response processing, and token management for different OpenAI models.

For information about API endpoint implementation, see [API Endpoints](#4.1). For details on security features and rate limiting, see [Security and Rate Limiting](#4.3).

## Integration Methods

The application supports two distinct methods for interfacing with ChatGPT:

```mermaid
flowchart TD
    subgraph "ChatGPT Integration Methods"
        A["User Request"] --> B["Backend Service"]
        B --> C{"Integration Method"}
        C -->|"OPENAI_API_KEY provided"| D["ChatGPTAPI"]
        C -->|"OPENAI_ACCESS_TOKEN provided"| E["ChatGPTUnofficialProxyAPI"]
        D --> F["Official OpenAI API"]
        E --> G["Unofficial Proxy API"]
        F --> H["ChatGPT Models"]
        G --> H
    end
```

### Official API Method (ChatGPTAPI)

The official API method utilizes OpenAI's REST API directly:

- Requires a paid OpenAI API key
- More reliable with SLA guarantees
- Supports all OpenAI models (gpt-3.5-turbo, gpt-4, etc.)
- Supports custom parameters (temperature, top_p)
- Usage is metered and billed

### Unofficial Proxy Method (ChatGPTUnofficialProxyAPI)

The unofficial method uses a proxy to access ChatGPT's backend API:

- Uses an access token from ChatGPT web session
- Free but less reliable
- Depends on third-party proxy services
- May have different behavior than the official API
- Default proxy is `https://ai.fakeopen.com/api/conversation`

The application automatically selects the appropriate method based on provided environment variables, with the API key method taking precedence when both are configured.

Sources: [service/src/chatgpt/index.ts:40-102](), [README.md:42-58]()

## Initialization and Configuration

The ChatGPT integration is initialized during server startup based on environment variables:

```mermaid
flowchart TD
    Start["Server Start"] --> CheckEnv{"Check Environment\nVariables"}
    CheckEnv -->|"OPENAI_API_KEY present"| InitAPI["Initialize ChatGPTAPI"]
    CheckEnv -->|"Only OPENAI_ACCESS_TOKEN present"| InitProxy["Initialize ChatGPTUnofficialProxyAPI"]
    CheckEnv -->|"Neither present"| Error["Throw Error"]
    
    subgraph "ChatGPTAPI Configuration"
        InitAPI --> SetOptions["Set API Options"]
        SetOptions --> SetModel["Set Model Parameters"]
        SetModel --> SetBaseURL["Set API Base URL"]
        SetBaseURL --> SetupAPIProxy["Setup Proxy (if configured)"]
        SetupAPIProxy --> CreateAPI["Create API Instance"]
    end
    
    subgraph "ChatGPTUnofficialProxyAPI Configuration"
        InitProxy --> SetProxyOptions["Set Proxy Options"]
        SetProxyOptions --> SetReverseProxy["Set Reverse Proxy URL"]
        SetReverseProxy --> SetupProxyProxy["Setup Proxy (if configured)"]
        SetupProxyProxy --> CreateProxyAPI["Create API Instance"]
    end
    
    CreateAPI --> SetApiModel["Set apiModel = 'ChatGPTAPI'"]
    CreateProxyAPI --> SetProxyModel["Set apiModel = 'ChatGPTUnofficialProxyAPI'"]
```

### Key Configuration Parameters

| Environment Variable | Required | Default | Purpose |
|----------------------|----------|---------|---------|
| `OPENAI_API_KEY` | One required | - | API key for official API |
| `OPENAI_ACCESS_TOKEN` | One required | - | Access token for unofficial proxy |
| `OPENAI_API_MODEL` | No | gpt-3.5-turbo | Model to use |
| `OPENAI_API_BASE_URL` | No | https://api.openai.com | Base URL for API |
| `API_REVERSE_PROXY` | No | https://ai.fakeopen.com/api/conversation | Reverse proxy URL |
| `TIMEOUT_MS` | No | 100000 | Request timeout in ms |
| `OPENAI_API_DISABLE_DEBUG` | No | false | Disable debug logs |

Sources: [service/src/chatgpt/index.ts:26-33](), [service/src/chatgpt/index.ts:37-102](), [README.md:154-175]()

## Message Processing Flow

The `chatReplyProcess` function handles the core functionality of sending messages to ChatGPT and processing responses:

```mermaid
sequenceDiagram
    participant Client as "Client"
    participant API as "API Router"
    participant Processor as "chatReplyProcess"
    participant GPTClient as "ChatGPT Client\n(API or Unofficial)"
    participant OpenAI as "OpenAI Service"
    
    Client->>API: POST /chat-process
    API->>Processor: Call chatReplyProcess with options
    
    Processor->>Processor: Configure options based on apiModel
    
    alt Is ChatGPTAPI
        Processor->>Processor: Add systemMessage if provided
        Processor->>Processor: Set temperature and top_p
    end
    
    alt Has previous context
        Processor->>Processor: Add parentMessageId or context
    end
    
    Processor->>GPTClient: sendMessage(message, options)
    GPTClient->>OpenAI: API Request
    
    loop For each response chunk
        OpenAI-->>GPTClient: Stream response chunk
        GPTClient-->>Processor: Process partial response
        Processor-->>API: Forward via onProgress callback
        API-->>Client: Stream response to client
    end
    
    OpenAI-->>GPTClient: Complete response
    GPTClient-->>Processor: Final response
    Processor-->>API: Return success response
    API-->>Client: Return complete response
    
    alt Error occurs
        OpenAI-->>GPTClient: Error response
        GPTClient-->>Processor: Throw error
        Processor-->>Processor: Format error message
        Processor-->>API: Return error response
        API-->>Client: Return error to client
    end
```

### Error Handling

The system provides structured error handling for API communication errors:

```typescript
const ErrorCodeMessage: Record<string, string> = {
  401: '[OpenAI] 提供错误的API密钥 | Incorrect API key provided',
  403: '[OpenAI] 服务器拒绝访问，请稍后再试 | Server refused to access, please try again later',
  502: '[OpenAI] 错误的网关 |  Bad Gateway',
  503: '[OpenAI] 服务器繁忙，请稍后再试 | Server is busy, please try again later',
  504: '[OpenAI] 网关超时 | Gateway Time-out',
  500: '[OpenAI] 服务器繁忙，请稍后再试 | Internal Server Error',
}
```

Sources: [service/src/chatgpt/index.ts:17-24](), [service/src/chatgpt/index.ts:105-139]()

## Model Token Management

Different ChatGPT models have different token limits. The integration automatically configures token parameters based on the selected model:

| Model Category | Token Context Window | Max Response Tokens |
|----------------|----------------------|---------------------|
| GPT-4 (standard) | 8,192 | 2,048 |
| GPT-4 (32k) | 32,768 | 8,192 |
| GPT-4 Turbo/o | 128,000 | 4,096 |
| GPT-4o mini | 128,000 | 16,384 |
| GPT-3.5 Turbo (16k/1106/0125) | 16,384 | 4,096 |
| GPT-3.5 Turbo (standard) | Default | Default |

The token limits are configured during API initialization to ensure optimal use of each model's capabilities.

Sources: [service/src/chatgpt/index.ts:49-75]()

## Proxy Configuration

The system provides comprehensive proxy support for network environments that require it:

```mermaid
flowchart TD
    Start["setupProxy()"] --> Check{"Check Proxy\nEnvironment Variables"}
    
    Check -->|"SOCKS_PROXY_HOST & PORT set"| ConfigSocks["Configure SOCKS Proxy"]
    Check -->|"HTTPS_PROXY or ALL_PROXY set"| ConfigHTTPS["Configure HTTPS Proxy"]
    Check -->|"No proxies configured"| DefaultFetch["Use default fetch"]
    
    ConfigSocks --> CreateSocksAgent["Create SocksProxyAgent"]
    CreateSocksAgent --> AddSocksAuth{"SOCKS auth\ncredentials set?"}
    AddSocksAuth -->|"Yes"| AddSocksCredentials["Add username/password"]
    AddSocksAuth -->|"No"| SkipSocksCredentials["Skip credentials"]
    AddSocksCredentials --> SetSocksFetch["Set fetch with SOCKS agent"]
    SkipSocksCredentials --> SetSocksFetch
    
    ConfigHTTPS --> CreateHTTPSAgent["Create HttpsProxyAgent"]
    CreateHTTPSAgent --> SetHTTPSFetch["Set fetch with HTTPS agent"]
    
    SetSocksFetch --> End["End"]
    SetHTTPSFetch --> End
    DefaultFetch --> End
```

The `setupProxy` function configures fetch requests to route through the specified proxy:

1. SOCKS proxy (with optional authentication)
2. HTTPS proxy
3. Direct connection (if no proxy is configured)

Proxy settings can be configured through environment variables and apply to all API requests.

Sources: [service/src/chatgpt/index.ts:204-230](), [README.md:170-176]()

## Usage Tracking

The integration includes functionality to track API usage and costs for users of the official API:

- The `fetchUsage` function retrieves current billing data from OpenAI API
- It calculates the total usage for the current month in USD
- Usage information is formatted and returned to the frontend via the `chatConfig` endpoint
- This feature only works with the official API method (using an API key)

Sources: [service/src/chatgpt/index.ts:141-179](), [service/src/chatgpt/index.ts:191-202]()

## Integration in Overall System

The ChatGPT integration sits between the API endpoints and the external ChatGPT services:

```mermaid
flowchart TD
    subgraph "Frontend"
        ChatUI["Chat Interface"]
    end
    
    subgraph "Backend Service"
        APIEndpoints["API Endpoints"] --> ChatProcessor["chatReplyProcess()"]
        APIEndpoints --> ConfigEndpoint["chatConfig()"]
        
        subgraph "ChatGPT Integration"
            ChatProcessor --> APIClient["api.sendMessage()"]
            ConfigEndpoint --> UsageTracker["fetchUsage()"]
            APIClient --> ProxySetup["setupProxy()"]
        end
    end
    
    subgraph "External Services"
        ProxySetup --> OpenAIAPI["OpenAI API\n(/v1/chat/completions)"]
        ProxySetup --> UnofficialProxy["Unofficial Proxy\n(/api/conversation)"]
        UsageTracker --> BillingAPI["OpenAI Billing API\n(/v1/dashboard/billing/usage)"]
    end
    
    ChatUI <--> APIEndpoints
```

This diagram shows how the ChatGPT integration acts as a middle layer between the API endpoints and the external OpenAI services, with the proxy configuration determining the actual routing of requests.

Sources: [service/src/chatgpt/index.ts:1-239](), [README.md:42-58]()

## Configuration Examples

### Official API Configuration

```
OPENAI_API_KEY=sk-abcdefghijklmnopqrstuvwxyz123456789
OPENAI_API_MODEL=gpt-4
OPENAI_API_BASE_URL=https://api.openai.com
TIMEOUT_MS=60000
```

### Unofficial Proxy Configuration

```
OPENAI_ACCESS_TOKEN=eyJhbGciOiJSUzI1NiIsInR5...
API_REVERSE_PROXY=https://ai.fakeopen.com/api/conversation
TIMEOUT_MS=100000
```

### Proxy Configuration

```
# SOCKS proxy
SOCKS_PROXY_HOST=127.0.0.1
SOCKS_PROXY_PORT=7890
SOCKS_PROXY_USERNAME=user
SOCKS_PROXY_PASSWORD=pass

# HTTPS proxy
HTTPS_PROXY=http://127.0.0.1:7890

# All traffic proxy
ALL_PROXY=socks5://127.0.0.1:7890
```

Sources: [README.md:109-117](), [README.md:154-176](), [README.md:207-235]()

---

# Page: Security and Rate Limiting

# Security and Rate Limiting

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [service/package.json](service/package.json)
- [service/pnpm-lock.yaml](service/pnpm-lock.yaml)
- [service/src/chatgpt/index.ts](service/src/chatgpt/index.ts)

</details>



This page documents the security features and rate limiting mechanisms implemented in the ChatGPT Web application. Understanding these features is essential for deploying the application securely and protecting API access. For information about general configuration options, see [Configuration](#5).

## Authentication System

The ChatGPT Web application includes an optional authentication system that restricts access to authorized users. This system is controlled through the `AUTH_SECRET_KEY` environment variable.

### Authentication Flow

```mermaid
sequenceDiagram
    participant User as "User"
    participant Server as "Express Server"
    participant AuthMiddleware as "Authentication Middleware"
    participant ChatHandler as "Chat Processing Handler"
    
    User->>Server: "Request to /chat-process"
    Server->>AuthMiddleware: "Pass request"
    AuthMiddleware->>AuthMiddleware: "Check if AUTH_SECRET_KEY is set"
    
    alt "AUTH_SECRET_KEY is configured"
        AuthMiddleware->>AuthMiddleware: "Compare with Authorization header"
        
        alt "Valid authorization"
            AuthMiddleware->>ChatHandler: "Allow request"
            ChatHandler->>User: "Process chat and return response"
        else "Invalid authorization"
            AuthMiddleware->>User: "Return 401 Unauthorized"
        end
    else "No AUTH_SECRET_KEY set"
        AuthMiddleware->>ChatHandler: "Allow request (no auth required)"
        ChatHandler->>User: "Process chat and return response"
    end
```

Sources: [README.md:168-170]()

### Configuration

To enable authentication:

1. Set the `AUTH_SECRET_KEY` environment variable to a secure random string
2. Clients must include this key in their requests via the Authorization header

When `AUTH_SECRET_KEY` is not set, the application allows all requests without authentication, which is suitable only for private or development environments.

## Rate Limiting

ChatGPT Web implements rate limiting using the `express-rate-limit` middleware to prevent abuse and ensure fair resource distribution. Rate limiting is configured through the `MAX_REQUEST_PER_HOUR` environment variable.

### Rate Limiting Mechanism

```mermaid
flowchart TD
    ClientRequest["Client Request"] --> RLMiddleware["express-rate-limit Middleware"]
    RLMiddleware --> CheckLimit{"Check Against Hourly Limit"}
    
    CheckLimit -->|"Under MAX_REQUEST_PER_HOUR"| AllowRequest["Allow Request"]
    CheckLimit -->|"Exceeded MAX_REQUEST_PER_HOUR"| RejectRequest["Reject with 429 Too Many Requests"]
    
    AllowRequest --> ProcessChat["Process Chat Request"]
    ProcessChat --> ReturnResponse["Return Response to Client"]
    
    subgraph RateLimitStore["Rate Limit Store"]
        IPCounter["IP Address → Request Count Map"]
        ResetTimer["Hourly Reset Timer"]
    end
    
    CheckLimit <--> IPCounter
    ResetTimer --> IPCounter
```

Sources: [service/package.json:32](), [README.md:171]()

### Implementation

The rate limiting system:

1. Tracks request counts by IP address
2. Resets counters hourly
3. Returns HTTP 429 (Too Many Requests) when limits are exceeded

### Configuration

Set the `MAX_REQUEST_PER_HOUR` environment variable to control the maximum allowed requests per hour per IP address. When not set or set to `0`, rate limiting is disabled, which is not recommended for production environments.

## API Security

The application handles sensitive OpenAI API credentials and implements several security measures to protect these credentials during API communication.

### Proxy Configuration

ChatGPT Web supports various proxy configurations to securely connect to the OpenAI API:

```mermaid
flowchart TD
    ChatGPTWeb["ChatGPT Web Backend"] --> SetupProxy["setupProxy() Function"]
    
    SetupProxy --> ProxyCheck{"Proxy Configuration Check"}
    
    ProxyCheck -->|"SOCKS Proxy Configured"| SocksAgent["Create SocksProxyAgent"]
    ProxyCheck -->|"HTTPS Proxy Configured"| HttpsAgent["Create HttpsProxyAgent"]
    ProxyCheck -->|"No Proxy"| DirectFetch["Use Direct fetch()"]
    
    SocksAgent --> SecureFetch["Enhanced fetch() with Proxy"]
    HttpsAgent --> SecureFetch
    
    SecureFetch --> OpenAIAPI["OpenAI API"]
    DirectFetch --> OpenAIAPI
    
    subgraph ProxyEnvVars["Proxy Environment Variables"]
        SOCKSHost["SOCKS_PROXY_HOST"]
        SOCKSPort["SOCKS_PROXY_PORT"]
        SOCKSUser["SOCKS_PROXY_USERNAME (optional)"]
        SOCKSPass["SOCKS_PROXY_PASSWORD (optional)"]
        HttpsProxy["HTTPS_PROXY"]
        AllProxy["ALL_PROXY"]
    end
    
    SOCKSHost --> SocksAgent
    SOCKSPort --> SocksAgent
    SOCKSUser --> SocksAgent
    SOCKSPass --> SocksAgent
    HttpsProxy --> HttpsAgent
    AllProxy --> HttpsAgent
```

Sources: [service/src/chatgpt/index.ts:204-230]()

### API Authentication Modes

The application supports two authentication modes for accessing ChatGPT:

1. **Official API Mode** (using `OPENAI_API_KEY`)
   - More reliable but requires a paid API key
   - Used when `OPENAI_API_KEY` is set

2. **Unofficial Proxy Mode** (using `OPENAI_ACCESS_TOKEN`)
   - Free but less reliable
   - Used when `OPENAI_ACCESS_TOKEN` is set and `OPENAI_API_KEY` is not

The application prioritizes the official API when both credentials are present.

Sources: [README.md:41-49](), [service/src/chatgpt/index.ts:32-103]()

### API Error Handling

The backend implements robust error handling for API connections, with specific error messages for common HTTP status codes:

```mermaid
flowchart TD
    APIRequest["API Request to OpenAI"] --> TryCatch["Try/Catch Block"]
    TryCatch --> ErrorCheck{"Error Occurred?"}
    
    ErrorCheck -->|"Yes"| StatusCodeCheck{"Check Error Status Code"}
    ErrorCheck -->|"No"| SuccessResponse["Return Success Response"]
    
    StatusCodeCheck -->|"401"| Error401["Return: Incorrect API key provided"]
    StatusCodeCheck -->|"403"| Error403["Return: Server refused access"]
    StatusCodeCheck -->|"502"| Error502["Return: Bad Gateway"]
    StatusCodeCheck -->|"503"| Error503["Return: Server is busy"]
    StatusCodeCheck -->|"504"| Error504["Return: Gateway Timeout"]
    StatusCodeCheck -->|"500"| Error500["Return: Internal Server Error"]
    StatusCodeCheck -->|"Other"| ErrorGeneric["Return: Generic Error Message"]
```

Sources: [service/src/chatgpt/index.ts:17-24](), [service/src/chatgpt/index.ts:132-138]()

## Security Best Practices

For secure deployment of the ChatGPT Web application, consider the following recommendations:

### Authentication

- **Always enable `AUTH_SECRET_KEY` in production** to prevent unauthorized access
- Use a strong, randomly generated key
- Rotate the key periodically 
- Consider additional authentication layers (e.g., reverse proxy auth) for critical deployments

### Rate Limiting

- **Always configure `MAX_REQUEST_PER_HOUR` in production** to prevent abuse
- Set a reasonable limit based on expected usage
- Consider more advanced rate-limiting strategies for high-traffic deployments

### API Key Protection

- Never expose API keys in client-side code
- Use proxy configurations to securely connect to OpenAI's API
- Consider network-level isolation for the backend service

### Network Security

- Use HTTPS/TLS for all traffic
- Configure a reverse proxy (like Nginx) with appropriate security headers
- Implement additional crawler prevention as shown in [README.md:246-251]()

### Timeout Protection

The application implements a configurable timeout:

```
const timeoutMs: number = !isNaN(+process.env.TIMEOUT_MS) ? +process.env.TIMEOUT_MS : 100 * 1000
```

Sources: [service/src/chatgpt/index.ts:26]()

Set `TIMEOUT_MS` to an appropriate value to prevent hanging connections.

## Security Environment Variables Summary

| Variable | Purpose | Default | Recommendation |
|----------|---------|---------|----------------|
| `AUTH_SECRET_KEY` | Access control key | None (disabled) | Required for production |
| `MAX_REQUEST_PER_HOUR` | Rate limiting threshold | 0 (unlimited) | Set based on expected usage |
| `TIMEOUT_MS` | Request timeout in ms | 100000 (100s) | Adjust based on expected response times |
| `SOCKS_PROXY_HOST`, `SOCKS_PROXY_PORT` | SOCKS proxy configuration | None | Optional for network isolation |
| `SOCKS_PROXY_USERNAME`, `SOCKS_PROXY_PASSWORD` | SOCKS proxy authentication | None | Use if proxy requires auth |
| `HTTPS_PROXY`, `ALL_PROXY` | HTTPS proxy configuration | None | Alternative to SOCKS proxy |

Sources: [README.md:166-174](), [service/src/chatgpt/index.ts:26](), [service/src/chatgpt/index.ts:204-230]()

---

# Page: Configuration

# Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.env](.env)
- [CONTRIBUTING.en.md](CONTRIBUTING.en.md)
- [README.md](README.md)
- [service/.env.example](service/.env.example)
- [service/src/chatgpt/index.ts](service/src/chatgpt/index.ts)
- [src/typings/env.d.ts](src/typings/env.d.ts)
- [src/utils/request/axios.ts](src/utils/request/axios.ts)
- [vite.config.ts](vite.config.ts)

</details>



This page provides a comprehensive overview of the configuration options for both the frontend and backend components of the ChatGPT Web application. It explains the various environment variables, configuration files, and deployment settings needed to properly set up and customize the application.

For information about deployment options, see [Deployment](#6). For detailed backend service configuration, see [Backend Service](#4).

## Configuration System Overview

The ChatGPT Web application uses a configuration system based primarily on environment variables. These variables control everything from API keys and endpoints to proxy settings and security features. The application supports multiple deployment methods, each with its own way of providing these configuration values.

```mermaid
graph TD
    subgraph "Configuration Sources"
        EnvFiles[".env Files"]
        DockerConfig["Docker Environment"]
        K8sConfig["Kubernetes ConfigMaps"]
        RailwayConfig["Railway Platform Config"]
    end
    
    subgraph "Runtime Configuration"
        Backend["Backend Service"]
        Frontend["Frontend Application"]
    end
    
    EnvFiles -->|Loaded at startup| Backend
    EnvFiles -->|Built into assets| Frontend
    DockerConfig -->|Container environment| Backend
    K8sConfig -->|Mounted as environment| Backend
    RailwayConfig -->|Platform variables| Backend
    
    Backend -->|API responses| Frontend
```

Sources: [service/.env.example](), [.env](), [README.md:152-177]()

## Configuration Flow

The following diagram illustrates how configuration values flow through the application and affect its behavior:

```mermaid
flowchart TD
    subgraph "Backend Config Flow"
        EnvVars["Environment Variables"]
        APISelection["API Mode Selection"]
        ProxySetup["Proxy Configuration"]
        SecuritySetup["Security Settings"]
        
        EnvVars -->|OPENAI_API_KEY exists?| APISelection
        EnvVars -->|Proxy variables| ProxySetup
        EnvVars -->|AUTH_SECRET_KEY| SecuritySetup
        
        APISelection -->|Yes| OfficialAPI["ChatGPTAPI Mode"]
        APISelection -->|No| UnofficialAPI["ChatGPTUnofficialProxyAPI Mode"]
        
        OfficialAPI -->|Configure model, timeout| APIInstance["API Instance"]
        UnofficialAPI -->|Configure reverse proxy| APIInstance
        
        ProxySetup -->|Apply to fetch requests| APIInstance
    end
    
    subgraph "Frontend Config Flow"
        FrontendEnv["Frontend .env"]
        RuntimeConfig["Runtime Configuration"]
        UISettings["User Interface Settings"]
        
        FrontendEnv -->|VITE_GLOB_API_URL| RuntimeConfig
        FrontendEnv -->|VITE_GLOB_APP_PWA| UISettings
        FrontendEnv -->|VITE_GLOB_OPEN_LONG_REPLY| UISettings
        
        RuntimeConfig -->|Configure API client| AxiosInstance["Axios Instance"]
    end
    
    APIInstance -->|Process requests| APIEndpoints["API Endpoints"]
    AxiosInstance -->|Make requests to| APIEndpoints
```

Sources: [service/src/chatgpt/index.ts:15-102](), [src/utils/request/axios.ts]()

## Backend Configuration

The backend service uses environment variables to configure its behavior. These can be set in a `.env` file in the `service` directory or through other methods depending on the deployment option.

### API Authentication

The application supports two methods of API authentication, which determines the mode of operation:

| Authentication Method | Environment Variable | Description |
|----------------------|---------------------|-------------|
| OpenAI API Key | `OPENAI_API_KEY` | Uses the official OpenAI API with API key authentication |
| OpenAI Access Token | `OPENAI_ACCESS_TOKEN` | Uses an unofficial proxy API with web access token |

**Note**: If both are provided, `OPENAI_API_KEY` takes precedence.

Sources: [service/.env.example:1-5](), [service/src/chatgpt/index.ts:32-102]()

### API Configuration

When using the official OpenAI API, these additional settings can be configured:

| Setting | Environment Variable | Default | Description |
|---------|---------------------|---------|-------------|
| API Base URL | `OPENAI_API_BASE_URL` | `https://api.openai.com` | Base URL for OpenAI API calls |
| API Model | `OPENAI_API_MODEL` | `gpt-3.5-turbo` | Model to use for generating responses |
| Disable Debug | `OPENAI_API_DISABLE_DEBUG` | `false` | Set to `true` to disable API debug logs |
| Timeout | `TIMEOUT_MS` | `100000` | Request timeout in milliseconds |

For the unofficial proxy API method:

| Setting | Environment Variable | Default | Description |
|---------|---------------------|---------|-------------|
| Reverse Proxy | `API_REVERSE_PROXY` | `https://ai.fakeopen.com/api/conversation` | URL for the reverse proxy |

Sources: [service/.env.example:7-22](), [service/src/chatgpt/index.ts:26-31](), [service/src/chatgpt/index.ts:41-102]()

### Proxy Configuration

The application supports various proxy methods for API communication:

```mermaid
flowchart TD
    Start["setupProxy()"] --> CheckSocks{"SOCKS_PROXY_HOST\nand PORT set?"}
    
    CheckSocks -->|Yes| ConfigSocks["Configure SocksProxyAgent"]
    CheckSocks -->|No| CheckHTTPS{"HTTPS_PROXY or\nALL_PROXY set?"}
    
    ConfigSocks --> SetSocksFetch["Set fetch with\nSocks Agent"]
    CheckHTTPS -->|Yes| ConfigHTTPS["Configure HttpsProxyAgent"]
    CheckHTTPS -->|No| DefaultFetch["Use default fetch"]
    
    ConfigHTTPS --> SetHTTPSFetch["Set fetch with\nHTTPS Agent"]
    
    SetSocksFetch --> End
    SetHTTPSFetch --> End
    DefaultFetch --> End
    
    End["Return options with\nconfigured fetch"]
```

Proxy settings include:

| Setting | Environment Variable | Description |
|---------|---------------------|-------------|
| SOCKS Proxy Host | `SOCKS_PROXY_HOST` | Hostname for SOCKS proxy |
| SOCKS Proxy Port | `SOCKS_PROXY_PORT` | Port for SOCKS proxy |
| SOCKS Proxy Username | `SOCKS_PROXY_USERNAME` | Optional username for SOCKS proxy |
| SOCKS Proxy Password | `SOCKS_PROXY_PASSWORD` | Optional password for SOCKS proxy |
| HTTPS Proxy | `HTTPS_PROXY` | HTTPS proxy URL (http, https, socks5) |
| ALL Proxy | `ALL_PROXY` | Fallback proxy for all protocols |

Sources: [service/.env.example:30-44](), [service/src/chatgpt/index.ts:204-230]()

### Security Settings

| Setting | Environment Variable | Description |
|---------|---------------------|-------------|
| Auth Secret Key | `AUTH_SECRET_KEY` | Secret key for API access authentication |
| Rate Limit | `MAX_REQUEST_PER_HOUR` | Maximum requests allowed per hour |

Sources: [service/.env.example:24-28](), [README.md:168-169]()

## Frontend Configuration

The frontend is configured through environment variables in the `.env` file in the project root:

| Setting | Environment Variable | Description |
|---------|---------------------|-------------|
| API URL | `VITE_GLOB_API_URL` | Path for API requests (default: `/api`) |
| API Base URL | `VITE_APP_API_BASE_URL` | Base URL for dev server proxy (default: `http://127.0.0.1:3002/`) |
| Long Reply | `VITE_GLOB_OPEN_LONG_REPLY` | Enable support for long replies (may increase API costs) |
| PWA Support | `VITE_GLOB_APP_PWA` | Enable Progressive Web App functionality |

These values are used at build time and affect how the frontend communicates with the backend and behaves in the browser.

Sources: [.env](), [src/typings/env.d.ts](), [vite.config.ts:25-45]()

## Deployment Configurations

Different deployment methods may have different ways of providing configuration:

### Docker Deployment

When using Docker, environment variables can be provided through the Docker command line or docker-compose:

```yml
services:
  app:
    image: chenzhaoyu94/chatgpt-web
    ports:
      - 127.0.0.1:3002:3002
    environment:
      OPENAI_API_KEY: sk-xxx
      OPENAI_API_BASE_URL: https://api.openai.com
      OPENAI_API_MODEL: gpt-3.5-turbo
      AUTH_SECRET_KEY: your-secret-key
      TIMEOUT_MS: 60000
      # Other environment variables as needed
```

Sources: [README.md:206-234]()

### Kubernetes Deployment

For Kubernetes, configuration is typically provided through ConfigMaps and Secrets:

```mermaid
graph TD
    subgraph "Kubernetes Resources"
        ConfigMap["ConfigMap\n(non-sensitive settings)"]
        Secrets["Secrets\n(API keys, tokens)"]
    end
    
    subgraph "ChatGPT Web Pod"
        Container["ChatGPT Web Container"]
    end
    
    ConfigMap -->|"Mounted as env vars"| Container
    Secrets -->|"Mounted as env vars"| Container
```

Sources: [README.md:280-284]()

### Railway Deployment

Railway platform allows setting environment variables through its dashboard:

| Required Environment Variables | Description |
|-------------------------------|-------------|
| `PORT` | Set to `3002` (required) |
| `OPENAI_API_KEY` or `OPENAI_ACCESS_TOKEN` | At least one is required |

Sources: [README.md:260-276]()

## Configuration Best Practices

1. **Security**: Always set `AUTH_SECRET_KEY` when deploying to public networks
2. **API Selection**: Use `OPENAI_API_KEY` (official API) when possible for greater reliability
3. **Proxy Usage**: For users in regions with restricted access, configure appropriate proxies
4. **Rate Limiting**: Set `MAX_REQUEST_PER_HOUR` to prevent abuse in shared deployments
5. **Timeout Handling**: Adjust `TIMEOUT_MS` based on expected response times and network conditions

Sources: [README.md:58-59](), [README.md:152-177]()

## Configuration Verification

To verify the current configuration, the application provides configuration details through its API. When running, you can check the `/api/config` endpoint or view the server logs at startup to confirm that environment variables were properly loaded.

Sources: [service/src/chatgpt/index.ts:191-202]()

---

# Page: Environment Variables

# Environment Variables

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.env](.env)
- [CONTRIBUTING.en.md](CONTRIBUTING.en.md)
- [README.md](README.md)
- [service/.env.example](service/.env.example)
- [service/src/chatgpt/index.ts](service/src/chatgpt/index.ts)
- [src/typings/env.d.ts](src/typings/env.d.ts)
- [src/utils/request/axios.ts](src/utils/request/axios.ts)
- [vite.config.ts](vite.config.ts)

</details>



This document provides a comprehensive overview of the environment variables used in the ChatGPT Web application. These variables control the configuration of both the frontend and backend components, including API access methods, proxy settings, rate limiting, authentication, and UI features.

For information about proxy configuration specifically, see [Proxy Configuration](#5.2).

## 1. Overview

The ChatGPT Web application uses environment variables to configure various aspects of its operation. The application supports two methods of accessing ChatGPT:

1. Official API method using `OPENAI_API_KEY`
2. Unofficial proxy method using `OPENAI_ACCESS_TOKEN`

The environment variables are stored in different files:
- Backend variables: `service/.env`
- Frontend variables: `.env`

```mermaid
graph TD
    subgraph "Configuration Sources"
        EnvBackend["service/.env"]
        EnvFrontend[".env"]
        DockerCompose["docker-compose.yml"]
        K8sConfig["kubernetes/deploy.yaml"]
    end
    
    subgraph "Backend Configuration"
        APIVars["API Access Variables"]
        ProxyVars["Proxy Variables"]
        SecurityVars["Security Variables"]
        RateVars["Rate Limiting Variables"]
    end
    
    subgraph "Frontend Configuration"
        UIVars["UI Configuration"]
        APIConnVars["API Connection"]
    end
    
    EnvBackend --> APIVars
    EnvBackend --> ProxyVars
    EnvBackend --> SecurityVars
    EnvBackend --> RateVars
    
    EnvFrontend --> UIVars
    EnvFrontend --> APIConnVars
    
    DockerCompose --> BackendConfig
    K8sConfig --> BackendConfig
```

Sources: [service/.env.example:1-45](), [.env:1-10](), [README.md:152-175]()

## 2. Backend Environment Variables

### 2.1 API Access Variables

These variables determine how the application accesses ChatGPT.

| Variable | Required | Default | Description |
|----------|----------|---------|-------------|
| `OPENAI_API_KEY` | One of these required | - | API key for accessing OpenAI official API |
| `OPENAI_ACCESS_TOKEN` | One of these required | - | Access token for accessing ChatGPT via unofficial proxy |
| `OPENAI_API_BASE_URL` | Optional | `https://api.openai.com` | Base URL for the OpenAI API |
| `OPENAI_API_MODEL` | Optional | `gpt-3.5-turbo` | Model to use with the API |
| `OPENAI_API_DISABLE_DEBUG` | Optional | `false` | Set to `true` to disable debug logs |
| `API_REVERSE_PROXY` | Optional | `https://ai.fakeopen.com/api/conversation` | Reverse proxy URL for unofficial access |

The application decides which API method to use based on whether `OPENAI_API_KEY` is provided. If both are provided, `OPENAI_API_KEY` takes precedence.

```mermaid
flowchart TD
    Start["Application Start"] --> CheckAPIKey{"OPENAI_API_KEY\ndefined?"}
    CheckAPIKey -->|Yes| OfficialAPI["Use Official API\n(ChatGPTAPI)"]
    CheckAPIKey -->|No| CheckAccessToken{"OPENAI_ACCESS_TOKEN\ndefined?"}
    CheckAccessToken -->|Yes| UnofficialAPI["Use Unofficial API\n(ChatGPTUnofficialProxyAPI)"]
    CheckAccessToken -->|No| Error["Error: Missing API\nCredentials"]
    
    OfficialAPI --> ConfigureOfficialAPI["Configure with:\n- OPENAI_API_MODEL\n- OPENAI_API_BASE_URL"]
    UnofficialAPI --> ConfigureUnofficialAPI["Configure with:\n- API_REVERSE_PROXY"]
    
    ConfigureOfficialAPI --> SetupProxy["Setup Proxy\nConfiguration"]
    ConfigureUnofficialAPI --> SetupProxy
    SetupProxy --> Ready["Application Ready"]
```

Sources: [service/src/chatgpt/index.ts:32-102](), [service/.env.example:1-19](), [README.md:154-164]()

### 2.2 Proxy Variables

These variables configure the proxy settings for API requests.

| Variable | Required | Default | Description |
|----------|----------|---------|-------------|
| `SOCKS_PROXY_HOST` | Optional | - | SOCKS proxy hostname |
| `SOCKS_PROXY_PORT` | Optional | - | SOCKS proxy port |
| `SOCKS_PROXY_USERNAME` | Optional | - | SOCKS proxy username |
| `SOCKS_PROXY_PASSWORD` | Optional | - | SOCKS proxy password |
| `HTTPS_PROXY` | Optional | - | HTTPS proxy URL |
| `ALL_PROXY` | Optional | - | Fallback proxy for all protocols |

The proxy settings are applied based on the following precedence:
1. SOCKS proxy if both `SOCKS_PROXY_HOST` and `SOCKS_PROXY_PORT` are set
2. HTTPS proxy if `HTTPS_PROXY` is set
3. Global proxy if `ALL_PROXY` is set
4. No proxy if none of the above are set

```mermaid
flowchart TD
    Start["Setup Proxy"] --> CheckSocks{"SOCKS_PROXY_HOST and\nSOCKS_PROXY_PORT set?"}
    CheckSocks -->|Yes| SetupSocks["Setup SOCKS Proxy\nwith optional credentials"]
    CheckSocks -->|No| CheckHTTPS{"HTTPS_PROXY or\nALL_PROXY set?"}
    CheckHTTPS -->|Yes| SetupHTTPS["Setup HTTPS Proxy"]
    CheckHTTPS -->|No| NoProxy["No Proxy\n(Direct Connection)"]
    
    SetupSocks --> CreateFetchFn["Create Custom\nFetch Function"]
    SetupHTTPS --> CreateFetchFn
    NoProxy --> CreateFetchFn
    
    CreateFetchFn --> End["Return Options\nwith Fetch Function"]
```

Sources: [service/src/chatgpt/index.ts:204-230](), [service/.env.example:30-44](), [README.md:165-175]()

### 2.3 Timeout and Rate Limiting Variables

These variables control request timeouts and rate limiting.

| Variable | Required | Default | Description |
|----------|----------|---------|-------------|
| `TIMEOUT_MS` | Optional | `100000` (100 seconds) | Request timeout in milliseconds |
| `MAX_REQUEST_PER_HOUR` | Optional | Unlimited | Maximum number of requests per hour |

Sources: [service/.env.example:21-25](), [service/src/chatgpt/index.ts:26](), [README.md:168-169]()

### 2.4 Security Variables

These variables control access to the application.

| Variable | Required | Default | Description |
|----------|----------|---------|-------------|
| `AUTH_SECRET_KEY` | Optional | - | Secret key for API authentication |

When `AUTH_SECRET_KEY` is set, clients must provide a valid JWT token in the Authorization header to access the API.

Sources: [service/.env.example:28](), [README.md:168]()

## 3. Frontend Environment Variables

These variables configure the frontend application.

| Variable | Required | Default | Description |
|----------|----------|---------|-------------|
| `VITE_GLOB_API_URL` | Required | `/api` | Path prefix for API requests |
| `VITE_APP_API_BASE_URL` | Required | `http://127.0.0.1:3002/` | Base URL for the backend API |
| `VITE_GLOB_OPEN_LONG_REPLY` | Optional | `false` | Toggle for long reply support |
| `VITE_GLOB_APP_PWA` | Optional | `false` | Toggle for Progressive Web App features |

The frontend environment variables are used during the build process by Vite and affect how the frontend communicates with the backend API.

Sources: [.env:1-10](), [vite.config.ts:24-45](), [src/typings/env.d.ts:1-8](), [src/utils/request/axios.ts:4-6]()

## 4. Environment Variable Configuration

### 4.1 Local Development

For local development:

1. Copy `service/.env.example` to `service/.env` and fill in the required values
2. Modify `.env` as needed for frontend configuration
3. Start the backend with `pnpm start` in the `/service` directory
4. Start the frontend with `pnpm dev` in the root directory

### 4.2 Docker Deployment

When using Docker, environment variables can be set in the `docker-compose.yml` file or passed directly to the `docker run` command.

```yml
# Example docker-compose.yml configuration
version: '3'

services:
  app:
    image: chenzhaoyu94/chatgpt-web
    ports:
      - 127.0.0.1:3002:3002
    environment:
      OPENAI_API_KEY: sk-xxx
      OPENAI_API_BASE_URL: https://api.openai.com
      API_REVERSE_PROXY: https://ai.fakeopen.com/api/conversation
      AUTH_SECRET_KEY: your-secret-key
      TIMEOUT_MS: 60000
      HTTPS_PROXY: http://proxy-server:7890
```

Sources: [README.md:204-235]()

### 4.3 Railway and Other Deployments

For Railway deployment, environment variables are configured through the Railway dashboard.

| Railway Environment Variable | Required | Description |
|------------------------------|----------|-------------|
| `PORT` | Required | Default `3002` |
| `AUTH_SECRET_KEY` | Optional | Access permission key |
| `MAX_REQUEST_PER_HOUR` | Optional | Maximum requests per hour |
| `TIMEOUT_MS` | Optional | Timeout in milliseconds |
| `OPENAI_API_KEY` | One required | For OpenAI API |
| `OPENAI_ACCESS_TOKEN` | One required | For Web API |
| `OPENAI_API_BASE_URL` | Optional | API base URL |
| `OPENAI_API_MODEL` | Optional | API model |
| `API_REVERSE_PROXY` | Optional | Web API reverse proxy |
| `SOCKS_PROXY_HOST` | Optional | Socks proxy host |
| `SOCKS_PROXY_PORT` | Optional | Socks proxy port |
| `SOCKS_PROXY_USERNAME` | Optional | Socks proxy username |
| `SOCKS_PROXY_PASSWORD` | Optional | Socks proxy password |
| `HTTPS_PROXY` | Optional | HTTPS proxy |
| `ALL_PROXY` | Optional | Global proxy |

Sources: [README.md:254-277]()

## 5. Data Flow and Configuration Impact

The following diagram illustrates how environment variables influence the data flow in the application:

```mermaid
flowchart TD
    User(["User"]) -->|"Sends message"| Frontend["Frontend\n(Vue.js)"]
    Frontend -->|"API request"| Backend["Backend\n(Express)"]
    
    subgraph "Environment Variables"
        FrontendEnv["Frontend Variables\n- VITE_GLOB_API_URL\n- VITE_APP_API_BASE_URL\n- VITE_GLOB_OPEN_LONG_REPLY\n- VITE_GLOB_APP_PWA"]
        BackendEnv["Backend Variables\n- OPENAI_API_KEY\n- OPENAI_ACCESS_TOKEN\n- OPENAI_API_MODEL\n- TIMEOUT_MS\n- etc."]
    end
    
    FrontendEnv -->|"Configures"| Frontend
    BackendEnv -->|"Configures"| Backend
    
    Backend -->|"Configured by\nAPI variables"| APIChoice{"API Choice"}
    
    APIChoice -->|"OPENAI_API_KEY\npresent"| OfficialAPI["Official OpenAI API\n- Model: OPENAI_API_MODEL\n- URL: OPENAI_API_BASE_URL"]
    APIChoice -->|"OPENAI_ACCESS_TOKEN\npresent"| UnofficialAPI["Unofficial Proxy API\n- URL: API_REVERSE_PROXY"]
    
    ProxyConfig["Proxy Configuration\n- SOCKS_PROXY_HOST/PORT\n- HTTPS_PROXY\n- ALL_PROXY"] -->|"Configures"| APIRequests["API Requests"]
    
    OfficialAPI --> APIRequests
    UnofficialAPI --> APIRequests
    
    APIRequests -->|"Response"| Backend
    Backend -->|"Streamed Response"| Frontend
    Frontend -->|"Rendered Response"| User
```

Sources: [service/src/chatgpt/index.ts:32-102](), [service/src/chatgpt/index.ts:204-230](), [README.md:152-175]()

## 6. Environment Variable Precedence and Relationships

This diagram shows the precedence and relationships between environment variables:

```mermaid
graph TD
    subgraph "API Configuration"
        OPENAI_API_KEY -->|"Takes precedence"| APIChoice["API Choice"]
        OPENAI_ACCESS_TOKEN -->|"Used if API Key not present"| APIChoice
        
        APIChoice -->|"OPENAI_API_KEY present"| OfficialAPI["Official API Configuration"]
        APIChoice -->|"Only OPENAI_ACCESS_TOKEN present"| UnofficialAPI["Unofficial API Configuration"]
        
        OPENAI_API_MODEL -->|"Sets model"| OfficialAPI
        OPENAI_API_BASE_URL -->|"Sets base URL"| OfficialAPI
        OPENAI_API_DISABLE_DEBUG -->|"Toggles debug mode"| OfficialAPI
        
        API_REVERSE_PROXY -->|"Sets reverse proxy URL"| UnofficialAPI
    end
    
    subgraph "Proxy Configuration"
        SOCKS_PROXY_HOST -->|"Used together"| SOCKSProxy["SOCKS Proxy"]
        SOCKS_PROXY_PORT -->|"Used together"| SOCKSProxy
        SOCKS_PROXY_USERNAME -->|"Optional"| SOCKSProxy
        SOCKS_PROXY_PASSWORD -->|"Optional"| SOCKSProxy
        
        HTTPS_PROXY -->|"Used if SOCKS not configured"| HTTPSProxy["HTTPS Proxy"]
        ALL_PROXY -->|"Fallback"| GlobalProxy["Global Proxy"]
        
        SOCKSProxy -->|"First priority"| ProxyChoice["Proxy Selection"]
        HTTPSProxy -->|"Second priority"| ProxyChoice
        GlobalProxy -->|"Third priority"| ProxyChoice
    end
    
    subgraph "Other Settings"
        TIMEOUT_MS -->|"Sets timeout"| RequestConfig["Request Configuration"]
        MAX_REQUEST_PER_HOUR -->|"Sets rate limit"| RateLimit["Rate Limiting"]
        AUTH_SECRET_KEY -->|"Enables authentication"| Security["Security"]
    end
    
    APIChoice --> APICommunication["API Communication"]
    ProxyChoice --> APICommunication
    RequestConfig --> APICommunication
    RateLimit --> APICommunication
    Security --> APIAccess["API Access Control"]
```

Sources: [service/src/chatgpt/index.ts:32-102](), [service/src/chatgpt/index.ts:204-230](), [README.md:152-175]()

## Summary

Environment variables play a crucial role in configuring the ChatGPT Web application, affecting everything from API access methods to proxy settings and security. By understanding and properly configuring these variables, you can customize the application's behavior to meet your specific requirements.

For local development, modify the `.env` files directly. For Docker deployments, set the variables in your `docker-compose.yml` file or as command-line parameters. For Railway or other cloud deployments, use the platform's environment variable configuration interface.

---

# Page: Proxy Configuration

# Proxy Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CONTRIBUTING.en.md](CONTRIBUTING.en.md)
- [README.md](README.md)
- [service/.env.example](service/.env.example)
- [service/src/chatgpt/index.ts](service/src/chatgpt/index.ts)

</details>



This page documents the proxy configuration options available in the ChatGPT Web application. Proxies are essential when accessing OpenAI's services from regions where direct access is restricted or to handle network connectivity issues. This document covers both SOCKS and HTTPS proxy configurations, their implementation in the codebase, and usage examples.

For API-specific configuration details, see [Environment Variables](#5.1).

## Proxy Support Overview

ChatGPT Web supports multiple proxy configuration methods to help establish reliable connections with OpenAI's services:

1. SOCKS proxy (v5) with optional authentication
2. HTTPS proxy (supporting http, https, and socks5 protocols)
3. ALL_PROXY environment variable (as a fallback)

```mermaid
flowchart TD
    subgraph "ChatGPT Web Application"
        client["API Client"]
    end

    subgraph "Proxy Options"
        socks["SOCKS Proxy"]
        https["HTTPS Proxy"]
        all["ALL_PROXY"]
    end

    subgraph "OpenAI Services" 
        official["Official OpenAI API"]
        unofficial["Unofficial Proxy API"]
    end

    client --> proxy_setup["setupProxy Function"]
    proxy_setup --> socks
    proxy_setup --> https
    proxy_setup --> all
    
    socks --> official
    https --> official
    all --> official
    
    socks --> unofficial
    https --> unofficial
    all --> unofficial
```

Sources: [service/src/chatgpt/index.ts:204-230](), [service/.env.example:30-43]()

## Proxy Configuration Methods

### SOCKS Proxy Configuration

SOCKS proxy is a general-purpose proxy that works at the TCP level. The application supports SOCKS5 protocol with the following configuration parameters:

| Environment Variable | Required | Description |
|----------------------|----------|-------------|
| `SOCKS_PROXY_HOST` | Yes | Hostname or IP address of the SOCKS proxy server |
| `SOCKS_PROXY_PORT` | Yes | Port number of the SOCKS proxy server |
| `SOCKS_PROXY_USERNAME` | No | Username for proxy authentication (if required) |
| `SOCKS_PROXY_PASSWORD` | No | Password for proxy authentication (if required) |

Both `SOCKS_PROXY_HOST` and `SOCKS_PROXY_PORT` must be specified for the SOCKS proxy to be enabled.

Sources: [service/src/chatgpt/index.ts:205-214](), [service/.env.example:30-40]()

### HTTPS Proxy Configuration

HTTPS proxy configuration is simpler and requires only a single environment variable:

| Environment Variable | Required | Description |
|----------------------|----------|-------------|
| `HTTPS_PROXY` | Yes | URL of the proxy server (supports http, https, and socks5 protocols) |
| `ALL_PROXY` | No | Fallback proxy URL if `HTTPS_PROXY` is not set |

Example formats for `HTTPS_PROXY`:
- `http://proxy-server:port`
- `https://proxy-server:port`
- `socks5://proxy-server:port`

Sources: [service/src/chatgpt/index.ts:216-223](), [service/.env.example:43]()

## Proxy Implementation Details

The proxy setup is handled by the `setupProxy` function in the ChatGPT service module. This function configures the appropriate proxy agent based on the provided environment variables.

```mermaid
flowchart TD
    start["setupProxy Function"] --> check_socks{"SOCKS_PROXY_HOST
    and SOCKS_PROXY_PORT
    configured?"}
    
    check_socks -->|"Yes"| setup_socks["Create SocksProxyAgent
    with credentials if specified"]
    check_socks -->|"No"| check_https{"HTTPS_PROXY or
    ALL_PROXY configured?"}
    
    check_https -->|"Yes"| setup_https["Create HttpsProxyAgent"]
    check_https -->|"No"| setup_default["Use default fetch function"]
    
    setup_socks --> configure_fetch["Configure fetch function
    with proxy agent"]
    setup_https --> configure_fetch
    setup_default --> end["End"]
    
    configure_fetch --> end
```

Sources: [service/src/chatgpt/index.ts:204-230]()

### Integration Points

The proxy configuration is applied at three key points in the application:

1. When initializing the official ChatGPTAPI client
2. When initializing the unofficial ChatGPTUnofficialProxyAPI client
3. When fetching API usage data

```mermaid
sequenceDiagram
    participant App as "ChatGPT Web App"
    participant Setup as "setupProxy Function"
    participant Agent as "Proxy Agent"
    participant API as "OpenAI API/Proxy"
    
    Note over App: Application startup
    
    alt Using OpenAI API Key
        App->>Setup: Call setupProxy with options
        Setup->>Agent: Create appropriate proxy agent
        Setup->>App: Return configured fetch function
        App->>App: Initialize ChatGPTAPI with proxy
    else Using AccessToken
        App->>Setup: Call setupProxy with options
        Setup->>Agent: Create appropriate proxy agent
        Setup->>App: Return configured fetch function
        App->>App: Initialize ChatGPTUnofficialProxyAPI with proxy
    end
    
    Note over App: API Request
    App->>API: Make API request via configured proxy
    API-->>App: Return response
```

Sources: [service/src/chatgpt/index.ts:85](), [service/src/chatgpt/index.ts:98](), [service/src/chatgpt/index.ts:164]()

## Configuration Examples

### Docker Environment Example

When deploying the application with Docker, you can configure proxies in your `docker-compose.yml` file:

```yml
version: '3'

services:
  app:
    image: chenzhaoyu94/chatgpt-web
    ports:
      - 127.0.0.1:3002:3002
    environment:
      OPENAI_API_KEY: sk-xxx
      # SOCKS proxy configuration
      SOCKS_PROXY_HOST: socks-proxy-server
      SOCKS_PROXY_PORT: 1080
      SOCKS_PROXY_USERNAME: username  # Optional
      SOCKS_PROXY_PASSWORD: password  # Optional
      # HTTPS proxy configuration (alternative)
      # HTTPS_PROXY: http://proxy-server:7890
```

Sources: [README.md:204-234]()

### .env File Example

For direct deployment, you can configure the proxy settings in the `service/.env` file:

```
# SOCKS Proxy configuration
SOCKS_PROXY_HOST=socks-proxy-server
SOCKS_PROXY_PORT=1080
SOCKS_PROXY_USERNAME=username
SOCKS_PROXY_PASSWORD=password

# HTTPS Proxy configuration
# HTTPS_PROXY=http://proxy-server:7890
```

Sources: [service/.env.example:30-43]()

## Proxy Configuration Use Cases

### Regional Access Restrictions

If you're deploying in a region where direct access to OpenAI's services is restricted, a proxy is essential:

```mermaid
flowchart LR
    app["ChatGPT Web
    Application"] -->|"Without proxy ❌"| blocked["Blocked Access"]
    
    app -->|"With proxy ✓"| proxy["Proxy Server"] --> openai["OpenAI API"]
```

### Enterprise Firewall Traversal

For deployments in enterprise environments with strict firewall policies:

```mermaid
flowchart LR
    subgraph "Enterprise Network"
        app["ChatGPT Web Application"]
    end
    
    subgraph "DMZ"
        proxy["Corporate Proxy"]
    end
    
    subgraph "External Network"
        openai["OpenAI API"]
    end
    
    app --> proxy --> openai
```

## Troubleshooting

### Common Issues and Solutions

| Issue | Possible Cause | Solution |
|-------|----------------|----------|
| Connection timeout | Proxy server unreachable | Verify proxy server address and port |
| Authentication failure | Incorrect credentials | Check username and password |
| Mixed proxy configuration | Multiple conflicting proxy settings | Use only one proxy method (either SOCKS or HTTPS) |
| Slow responses | Proxy server performance issues | Try a different proxy server or increase timeout value |
| "Invalid URL" error | Incorrectly formatted proxy URL | Ensure the proxy URL follows the correct format (e.g., `http://host:port`) |

### Diagnostic Information

You can view the configured proxy settings in the application's configuration output. These details are displayed in the client information section or can be checked via the API configuration endpoint.

Sources: [service/src/chatgpt/index.ts:191-202]()

## Technical Implementation

The proxy functionality in ChatGPT Web relies on the following npm packages:

1. `socks-proxy-agent` - For SOCKS proxy support
2. `https-proxy-agent` - For HTTPS proxy support
3. `node-fetch` - For making HTTP requests with proxy support

The system uses the `setupProxy` function to configure a custom `fetch` function based on the available proxy settings. This custom fetch function is then used for all API requests to OpenAI services.

Sources: [service/src/chatgpt/index.ts:5-7](), [service/src/chatgpt/index.ts:204-230]()

---

# Page: Deployment

# Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [README.md](README.md)
- [package.json](package.json)
- [service/package.json](service/package.json)
- [service/pnpm-lock.yaml](service/pnpm-lock.yaml)
- [service/src/chatgpt/index.ts](service/src/chatgpt/index.ts)

</details>



This page provides an overview of the deployment options and requirements for the ChatGPT Web application. It covers the general deployment architecture, prerequisites, configuration options, and various deployment methods to help you select the most suitable approach for your environment.

For detailed instructions on specific deployment methods, please refer to:
- [Docker Deployment](#6.1)
- [Kubernetes Deployment](#6.2)
- [Manual Deployment](#6.3)

## Deployment Architecture

The ChatGPT Web application consists of two main components that need to be deployed:

```mermaid
graph TD
    subgraph "Source Code"
        Frontend["Frontend Code"]
        Backend["Backend Code"]
    end

    subgraph "Build Process"
        FrontendBuild["Frontend Build"]
        BackendBuild["Backend Build"]
    end

    subgraph "Deployment Options"
        Docker["Docker Container"]
        Kubernetes["Kubernetes Deployment"]
        Manual["Manual Deployment"]
        Railway["Railway Platform"]
    end

    Frontend --> FrontendBuild
    Backend --> BackendBuild
    
    FrontendBuild --> Docker
    BackendBuild --> Docker
    
    Docker --> Kubernetes
    Docker --> Railway
    
    FrontendBuild --> Manual
    BackendBuild --> Manual
    
    Kubernetes -->|Ingress| ExternalAccess["External Access"]
    Railway --> ExternalAccess
    Manual -->|Web Server| ExternalAccess
    Docker -->|Port Mapping| ExternalAccess
```

Sources: [README.md:175-233](), [package.json:13-24](), [service/package.json:16-24]()

## Prerequisites

Before deploying ChatGPT Web, ensure you have the following prerequisites:

### Runtime Requirements

- **Node.js**: Version `^16 || ^18 || ^20` is required
- **PNPM**: Required for package management if using manual deployment
- **Docker**: Required for container-based deployments
- **Kubernetes**: Optional, for orchestrated deployments

### API Credentials

You must have one of the following:
- **OpenAI API Key**: For using the official API (`OPENAI_API_KEY`)
- **OpenAI Access Token**: For using the unofficial proxy API (`OPENAI_ACCESS_TOKEN`)

Sources: [README.md:90-117](), [service/src/chatgpt/index.ts:31-34]()

## Configuration Options

The ChatGPT Web application is configured using environment variables. Here's a comprehensive table of the key configuration options:

| Variable | Description | Default | Required |
|----------|-------------|---------|----------|
| `OPENAI_API_KEY` | API key for the official OpenAI API | - | Choose one |
| `OPENAI_ACCESS_TOKEN` | Access token for the unofficial API | - | Choose one |
| `OPENAI_API_MODEL` | The model to use with OpenAI API | `gpt-3.5-turbo` | No |
| `OPENAI_API_BASE_URL` | Base URL for the OpenAI API | `https://api.openai.com` | No |
| `API_REVERSE_PROXY` | Reverse proxy for the unofficial API | `https://ai.fakeopen.com/api/conversation` | No |
| `AUTH_SECRET_KEY` | Secret key for authentication | - | No |
| `MAX_REQUEST_PER_HOUR` | Rate limit per hour | Unlimited | No |
| `TIMEOUT_MS` | Timeout in milliseconds | `100000` | No |
| `SOCKS_PROXY_HOST` | SOCKS proxy hostname | - | No |
| `SOCKS_PROXY_PORT` | SOCKS proxy port | - | No |
| `HTTPS_PROXY` | HTTPS proxy URL | - | No |
| `ALL_PROXY` | Global proxy URL | - | No |
| `VITE_GLOB_API_URL` | Frontend API URL | - | For manual frontend deployment |

Sources: [README.md:152-174](), [service/src/chatgpt/index.ts:26-31](), [service/src/chatgpt/index.ts:40-65]()

## Deployment Process Flow

The general deployment process follows these steps, regardless of the deployment method chosen:

```mermaid
sequenceDiagram
    participant Developer
    participant BuildSystem as "Build System"
    participant Deployment as "Deployment Platform"
    participant User

    Developer->>BuildSystem: Configure environment variables
    Developer->>BuildSystem: Build frontend
    Developer->>BuildSystem: Build backend
    BuildSystem->>Deployment: Deploy application
    Deployment->>Deployment: Start services
    User->>Deployment: Access application
```

Sources: [README.md:176-196](), [README.md:286-316]()

## Deployment Options

### Docker Deployment

Docker provides an easy way to package and deploy the application as a container.

**Key Features:**
- Single container that includes both frontend and backend
- Environment variables passed at runtime
- Can be deployed on any system that supports Docker
- Available on Docker Hub as `chenzhaoyu94/chatgpt-web`

**Basic Usage:**
```bash
docker run --name chatgpt-web -d -p 3002:3002 \
  --env OPENAI_API_KEY=your_api_key \
  chenzhaoyu94/chatgpt-web
```

For detailed instructions, see [Docker Deployment](#6.1).

Sources: [README.md:178-196](), [README.md:198-235]()

### Kubernetes Deployment

Kubernetes allows for orchestrated deployment of the Docker container.

**Key Features:**
- Scalability and high availability
- Resource management
- Automated deployment and updates
- Configuration management via ConfigMaps and Secrets

For detailed instructions, see [Kubernetes Deployment](#6.2).

Sources: [README.md:279-285](), [CHANGELOG.md:61-62]()

### Railway Deployment

Railway offers a simplified deployment experience with one-click deployment.

**Key Features:**
- Direct deployment from GitHub repository
- Simple environment variable configuration
- Automatic updates and deployments

**Deployment:**
- Click the "Deploy on Railway" button in the README
- Configure the required environment variables

Sources: [README.md:254-278]()

### Manual Deployment

Manual deployment gives you complete control over the build and deployment process.

**Key Steps:**
1. Build the frontend (creates static files)
2. Build the backend service
3. Deploy the backend service on a Node.js environment
4. Deploy the frontend static files on a web server
5. Configure the frontend to connect to the backend

For detailed instructions, see [Manual Deployment](#6.3).

Sources: [README.md:286-316]()

## Environment Setup for Different Deployment Methods

```mermaid
graph TD
    subgraph "Configuration Sources"
        EnvFiles[".env Files"]
        DockerCompose["docker-compose.yml"]
        K8sConfig["kubernetes/deploy.yaml"]
        RailwayConfig["Railway Config"]
    end
    
    subgraph "Runtime Configuration"
        Backend["Backend Service"]
        Frontend["Frontend Application"]
    end
    
    EnvFiles -->|Used in| Manual["Manual Deployment"]
    DockerCompose -->|Used in| Docker["Docker Deployment"]
    K8sConfig -->|Used in| K8s["Kubernetes Deployment"]
    RailwayConfig -->|Used in| Railway["Railway Deployment"]
    
    Manual --> Backend
    Manual --> Frontend
    Docker --> Backend
    Docker --> Frontend
    K8s --> Backend
    K8s --> Frontend
    Railway --> Backend
    Railway --> Frontend
    
    Backend -->|Calls| OpenAI["OpenAI API"]
    Frontend -->|Requests| Backend
```

Sources: [README.md:152-174](), [README.md:198-235](), [README.md:254-278]()

## Security Considerations

When deploying ChatGPT Web, consider these security best practices:

1. **Authentication**: Set `AUTH_SECRET_KEY` to require password authentication to access the application
2. **API Key Security**: Ensure your OpenAI API Key or Access Token is secured and not exposed
3. **Rate Limiting**: Configure `MAX_REQUEST_PER_HOUR` to prevent abuse
4. **HTTPS**: Use HTTPS to encrypt communication between clients and your application
5. **Crawler Prevention**: Implement measures to block web crawlers:

```nginx
# Nginx example
if ($http_user_agent ~* "Spider|bot|Bot|crawler") {
  return 403;
}
```

Sources: [README.md:246-252]()

## Troubleshooting Common Deployment Issues

| Issue | Possible Cause | Solution |
|-------|---------------|----------|
| Connection to backend fails | Incorrect API URL | Verify the `VITE_GLOB_API_URL` setting |
| API key errors | Invalid API key | Check your OpenAI API key validity |
| Missing typewriter effect | Nginx buffering | Add `proxy_buffering off;` to Nginx config |
| Build errors | Dependency issues | Delete `node_modules` and reinstall dependencies |
| Docker errors | Incorrect environment variables | Verify Docker environment configuration |
| Rate limiting errors | Too many requests | Adjust `MAX_REQUEST_PER_HOUR` or check API usage |

Sources: [README.md:317-332](), [CHANGELOG.md:50-51]()

## Proxy Configuration

If you're in a region with restricted access to OpenAI services, you can configure proxies:

1. **SOCKS Proxy**: Set `SOCKS_PROXY_HOST` and `SOCKS_PROXY_PORT`
2. **HTTPS Proxy**: Set `HTTPS_PROXY` or `ALL_PROXY`

The application will automatically use the configured proxy to connect to OpenAI services.

Sources: [service/src/chatgpt/index.ts:204-230](), [README.md:170-174]()

## Version Considerations

The deployment process may vary slightly between different versions of ChatGPT Web. Always refer to the latest documentation for your specific version.

For upgrading an existing deployment, check the [CHANGELOG.md]() file to understand what has changed between versions and what adjustments might be necessary.

Sources: [CHANGELOG.md]()

By following this deployment guide, you should be able to get ChatGPT Web up and running using your preferred deployment method. For more detailed instructions on specific deployment approaches, refer to the dedicated sub-pages.

---

# Page: Docker Deployment

# Docker Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.dockerignore](.dockerignore)
- [.github/workflows/build_docker.yml](.github/workflows/build_docker.yml)
- [Dockerfile](Dockerfile)
- [docker-compose/README.md](docker-compose/README.md)
- [index.html](index.html)
- [src/locales/es-ES.ts](src/locales/es-ES.ts)
- [start.sh](start.sh)

</details>



This page documents how to deploy the ChatGPT Web application using Docker. It covers the multi-stage build process defined in the Dockerfile, deployment using Docker Compose, and configuration options. For non-containerized deployment options, see [Manual Deployment](#6.3).

## Container Architecture

ChatGPT Web uses a multi-stage Docker build process to create an optimized container image that includes both the frontend Vue.js application and the backend Express.js service.

```mermaid
flowchart TD
    subgraph "Multi-stage Build Process"
        direction TB
        stage1["Stage 1: Frontend Build"]
        stage2["Stage 2: Backend Build"]
        stage3["Stage 3: Production Image"]

        stage1 -->|"Compiled frontend\nassets"| stage3
        stage2 -->|"Compiled backend\ncode"| stage3
    end

    subgraph "Running Container"
        direction TB
        express["Express.js Server\n(Port 3002)"]
        static["Static Frontend Assets\n(/app/public)"]
        apiEndpoints["API Endpoints\n(/app/build)"]

        express --> static
        express --> apiEndpoints
    end

    User["User Browser"] <-->|"HTTP Requests"| express
    
    subgraph "External Services"
        OpenAI["OpenAI API"]
    end
    
    express <-->|"API Calls"| OpenAI
```

Sources: [Dockerfile](), [docker-compose/README.md]()

## Dockerfile Structure

The Dockerfile implements a three-stage build process to optimize the final image size:

1. **Frontend Build Stage**: Compiles the Vue.js application
2. **Backend Build Stage**: Compiles the TypeScript backend service
3. **Production Stage**: Combines frontend assets and backend code into a lean production image

Here's a detailed breakdown of the Dockerfile:

```mermaid
flowchart TD
    subgraph "Frontend Stage"
        f1["Install pnpm"]
        f2["Copy package files"]
        f3["Install dependencies"]
        f4["Copy source code"]
        f5["Build frontend"]
        
        f1 --> f2 --> f3 --> f4 --> f5
    end
    
    subgraph "Backend Stage"
        b1["Install pnpm"]
        b2["Copy service package files"]
        b3["Install dependencies"]
        b4["Copy service code"]
        b5["Build backend"]
        
        b1 --> b2 --> b3 --> b4 --> b5
    end
    
    subgraph "Production Stage"
        p1["Install pnpm"]
        p2["Copy service package files"]
        p3["Install production dependencies"]
        p4["Copy service code"]
        p5["Copy frontend build from stage 1"]
        p6["Copy backend build from stage 2"]
        p7["Expose port 3002"]
        p8["Start service with 'pnpm run prod'"]
        
        p1 --> p2 --> p3 --> p4 --> p5 --> p6 --> p7 --> p8
    end
    
    f5 ==>|"Frontend dist"| p5
    b5 ==>|"Backend build"| p6
```

Sources: [Dockerfile]()

## Building and Running the Container

### Building the Docker Image Locally

To build the Docker image locally:

```bash
docker build -t chatgpt-web .
```

### Running the Container

To run the container after building:

```bash
docker run -d -p 3002:3002 \
  -e OPENAI_API_KEY=your_api_key \
  -e API_REVERSE_PROXY=your_reverse_proxy_url \
  --name chatgpt-web chatgpt-web
```

Sources: [Dockerfile]()

## Docker Compose Deployment

For simplified deployment and management, Docker Compose can be used.

### Directory Structure

```
chatgpt-web/
├── docker-compose/
│   ├── docker-compose.yml
│   ├── nginx/
│   │   ├── html/        # Place frontend files here
│   │   └── conf.d/      # Nginx configuration
│   └── README.md
└── ...
```

### Docker Compose Commands

```bash
# Start the application
docker-compose up -d

# Check running containers
docker ps

# Stop the application
docker-compose down
```

Sources: [docker-compose/README.md]()

## Environment Variables Configuration

When deploying with Docker, environment variables can be provided in several ways:

1. In the `docker run` command with the `-e` flag
2. In the `docker-compose.yml` file using the `environment` or `env_file` options
3. Using Docker secrets for sensitive information

### Essential Environment Variables

| Variable | Purpose | Example |
|----------|---------|---------|
| OPENAI_API_KEY | API key for OpenAI services | sk-... |
| OPENAI_API_BASE_URL | Custom base URL for OpenAI API | https://api.openai.com |
| API_REVERSE_PROXY | Reverse proxy URL for API calls | https://bypass.example.com |
| AUTH_SECRET_KEY | Secret key for authorization | your-secret-key |
| TIMEOUT_MS | Timeout for API requests in milliseconds | 60000 |
| SOCKS_PROXY_HOST | SOCKS proxy host | 127.0.0.1 |
| SOCKS_PROXY_PORT | SOCKS proxy port | 1080 |
| HTTPS_PROXY | HTTPS proxy URL | http://proxy.example.com:7890 |

Sources: [Dockerfile]()

## CI/CD Integration

The repository includes a GitHub Actions workflow for automatic Docker image building and publishing.

```mermaid
flowchart TD
    trigger["Trigger:\n- Push to main branch\n- New release created"]
    checkout["Checkout repository"]
    qemu["Set up QEMU"]
    buildx["Set up Docker Buildx"]
    login["Login to DockerHub"]
    build["Build and push image"]
    
    trigger --> checkout --> qemu --> buildx --> login --> build
    
    subgraph "Docker Images Created"
        latest["chatgpt-web:latest"]
        versioned["chatgpt-web:{version}"]
    end
    
    build --> latest
    build --> versioned
```

The workflow builds multi-platform images (amd64, arm64) and pushes them to DockerHub. This allows for easy deployment by pulling the pre-built image.

```bash
# Pull the latest image
docker pull username/chatgpt-web:latest

# Run the container
docker run -d -p 3002:3002 -e OPENAI_API_KEY=your_key username/chatgpt-web:latest
```

Sources: [.github/workflows/build_docker.yml]()

## Using the Official Docker Image

Instead of building your own image, you can use the pre-built image from DockerHub:

```bash
docker run -d -p 3002:3002 \
  -e OPENAI_API_KEY=your_api_key \
  -e AUTH_SECRET_KEY=your_secret_key \
  username/chatgpt-web:latest
```

Replace `username` with the actual DockerHub username for the project.

## Troubleshooting Docker Deployment

### Common Issues

1. **Container fails to start:**
   - Check logs with `docker logs chatgpt-web`
   - Verify environment variables are correctly set

2. **API connectivity issues:**
   - Ensure OPENAI_API_KEY is valid
   - Configure proxy settings if needed

3. **Container starts but application is inaccessible:**
   - Confirm port mapping is correct
   - Check if firewall is blocking access to port 3002

### Performance Optimization

1. Use the Alpine-based image to reduce resource usage
2. Configure resource limits using Docker's `--memory` and `--cpus` flags
3. Consider using a reverse proxy like Nginx for SSL termination and caching

Sources: [Dockerfile](), [docker-compose/README.md](), [.dockerignore]()

---

# Page: Kubernetes Deployment

# Kubernetes Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [kubernetes/README.md](kubernetes/README.md)
- [kubernetes/deploy.yaml](kubernetes/deploy.yaml)
- [kubernetes/ingress.yaml](kubernetes/ingress.yaml)
- [service/src/chatgpt/index.ts](service/src/chatgpt/index.ts)

</details>



## Purpose and Scope

This document details how to deploy the ChatGPT Web application on a Kubernetes cluster. It covers the configuration of required Kubernetes resources, environment variables setup, and exposure of the application through Kubernetes services and ingress controllers. For Docker-based deployment, please refer to [Docker Deployment](#6.1), and for manual deployment, see [Manual Deployment](#6.3).

## Overview

ChatGPT Web can be deployed on Kubernetes using the provided configuration files. This deployment method offers benefits such as scalability, automated restarts, rolling updates, and integration with existing Kubernetes infrastructure.

Sources: [kubernetes/deploy.yaml](), [kubernetes/README.md]()

## Prerequisites

Before deploying ChatGPT Web on Kubernetes, ensure you have:

1. A working Kubernetes cluster
2. `kubectl` command-line tool configured to communicate with your cluster
3. OpenAI API key or access token
4. Basic understanding of Kubernetes concepts (Deployments, Services, Ingress)

## Kubernetes Resource Architecture

The following diagram illustrates the Kubernetes resources and their relationships in the ChatGPT Web deployment:

```mermaid
graph TD
    User(["User"]) -->|"HTTPS Request"| Ingress["Ingress: chatgpt-web"]
    Ingress -->|"Routes to"| Service["Service: chatgpt-web"]
    Service -->|"Selects"| Deployment["Deployment: chatgpt-web"]
    Deployment -->|"Creates"| Pods["ChatGPT Web Pods"]
    
    subgraph "Configuration"
        EnvVars["Environment Variables"]
        ResourceLimits["Resource Limits & Requests"]
    end
    
    EnvVars --> Pods
    ResourceLimits --> Pods
    
    Pods -->|"API Requests"| OpenAI["OpenAI API/Proxy"]
```

Sources: [kubernetes/deploy.yaml](), [kubernetes/ingress.yaml]()

## Deployment Configuration

The deployment uses the `chenzhaoyu94/chatgpt-web` Docker image and configures various environment variables for the application.

### Resource Definition

```mermaid
graph LR
    subgraph "deploy.yaml"
        Deployment["Deployment\nchatgpt-web"]
        Service["Service\nchatgpt-web"]
    end
    
    subgraph "ingress.yaml"
        Ingress["Ingress\nchatgpt-web"]
    end
    
    Deployment -->|"creates"| Pods["Pods\nPort: 3002"]
    Service -->|"targets"| Pods
    Ingress -->|"routes to"| Service
```

Sources: [kubernetes/deploy.yaml:1-66](), [kubernetes/ingress.yaml:1-22]()

### Key Configuration Parameters

The deployment includes the following important configuration parameters:

| Parameter | Value | Description |
|-----------|-------|-------------|
| Image | `chenzhaoyu94/chatgpt-web` | Docker image for ChatGPT Web |
| Replicas | 1 | Number of pod replicas |
| Port | 3002 | Container and service port |
| Update Strategy | RollingUpdate | Deployment update strategy |
| CPU Request | 300m | Minimum CPU allocation |
| CPU Limit | 500m | Maximum CPU allocation |
| Memory Request | 300Mi | Minimum memory allocation |
| Memory Limit | 500Mi | Maximum memory allocation |

Sources: [kubernetes/deploy.yaml:1-51]()

## Environment Variables

The following environment variables can be configured in the deployment:

| Environment Variable | Purpose | Default in Example |
|----------------------|---------|-------------------|
| OPENAI_API_KEY | API key for OpenAI API | `sk-xxx` |
| OPENAI_API_BASE_URL | Base URL for OpenAI API | `https://api.openai.com` |
| OPENAI_API_MODEL | AI model to use | `gpt-3.5-turbo` |
| API_REVERSE_PROXY | Reverse proxy URL for unofficial API | `https://ai.fakeopen.com/api/conversation` |
| AUTH_SECRET_KEY | Access permission key | `123456` |
| TIMEOUT_MS | Request timeout in milliseconds | `60000` |
| SOCKS_PROXY_HOST | SOCKS proxy hostname | `''` (empty) |
| SOCKS_PROXY_PORT | SOCKS proxy port | `''` (empty) |
| HTTPS_PROXY | HTTPS proxy URL | `''` (empty) |

Sources: [kubernetes/deploy.yaml:26-43](), [service/src/chatgpt/index.ts:26-27]()

## Deployment Flow

The following diagram illustrates how a request is processed within the Kubernetes deployment:

```mermaid
sequenceDiagram
    participant User as "User"
    participant Ingress as "Ingress Controller"
    participant Service as "Kubernetes Service"
    participant Pod as "ChatGPT Web Pod"
    participant ChatProcessor as "chatReplyProcess"
    participant OpenAI as "OpenAI API/Proxy"
    
    User->>Ingress: HTTPS Request
    Ingress->>Service: Forward Request
    Service->>Pod: Route to Pod
    Pod->>ChatProcessor: Process Request
    
    alt Using OPENAI_API_KEY
        ChatProcessor->>OpenAI: API Request to OpenAI
    else Using OPENAI_ACCESS_TOKEN
        ChatProcessor->>OpenAI: Request via Proxy
    end
    
    OpenAI-->>ChatProcessor: Stream Response
    loop For each chunk
        ChatProcessor-->>Pod: Process Chunk
        Pod-->>Service: Stream Response
        Service-->>Ingress: Forward Response
        Ingress-->>User: HTTPS Response Chunk
    end
```

Sources: [service/src/chatgpt/index.ts:31-102](), [service/src/chatgpt/index.ts:105-139]()

## Deployment Steps

To deploy ChatGPT Web on Kubernetes:

1. Clone the repository or download the Kubernetes configuration files:
   - `deploy.yaml` (required)
   - `ingress.yaml` (optional)

2. Customize the configuration by modifying the environment variables in `deploy.yaml`:
   ```yaml
   env:
     - name: OPENAI_API_KEY
       value: your-api-key
     # Other environment variables...
   ```

3. Apply the deployment configuration:
   ```shell
   kubectl apply -f deploy.yaml
   ```

4. Verify the deployment:
   ```shell
   kubectl get deployments
   kubectl get pods
   kubectl get services
   ```

Sources: [kubernetes/README.md:1-9]()

## Ingress Configuration

To expose the application outside the cluster with a domain name, you can use the provided Ingress configuration.

1. Modify the `ingress.yaml` file to use your domain name:
   ```yaml
   spec:
     rules:
       - host: your-domain.com  # Replace with your domain
         http:
           paths:
             - backend:
                 service:
                   name: chatgpt-web
                   port:
                     number: 3002
               path: /
               pathType: ImplementationSpecific
   ```

2. Configure TLS if needed:
   ```yaml
   tls:
     - secretName: your-tls-secret  # Replace with your TLS secret name
       hosts:
         - your-domain.com  # Replace with your domain
   ```

3. Apply the ingress configuration:
   ```shell
   kubectl apply -f ingress.yaml
   ```

Sources: [kubernetes/ingress.yaml:1-22](), [kubernetes/README.md:6-9]()

## Configuration Detail

This diagram shows how the Kubernetes environment connects to the ChatGPT Web application's internal components:

```mermaid
graph TD
    subgraph "Kubernetes Environment"
        Deploy["Deployment: chatgpt-web"]
        Svc["Service: chatgpt-web"]
        Ing["Ingress: chatgpt-web"]
    end
    
    subgraph "ChatGPT Web Container"
        Frontend["Vue.js Frontend"]
        Backend["Express Backend"]
        subgraph "API Integration"
            ChatGPTAPI["ChatGPTAPI\nFunction: chatReplyProcess"]
            ProxySetup["Proxy Configuration\nFunction: setupProxy"]
        end
    end
    
    subgraph "External Services"
        OpenAIAPI["Official OpenAI API"]
        UnofficialProxy["Unofficial Proxy API"]
    end
    
    Deploy -->|"runs"| Frontend
    Deploy -->|"runs"| Backend
    Svc -->|"routes to"| Deploy
    Ing -->|"exposes"| Svc
    
    Backend --> ChatGPTAPI
    ChatGPTAPI --> ProxySetup
    
    ProxySetup -->|"OPENAI_API_KEY"| OpenAIAPI
    ProxySetup -->|"API_REVERSE_PROXY"| UnofficialProxy
```

Sources: [service/src/chatgpt/index.ts:31-102](), [service/src/chatgpt/index.ts:204-230]()

## Resource Management

The deployment specifies resource requests and limits to ensure optimal performance:

```yaml
resources:
  limits:
    cpu: 500m
    memory: 500Mi
  requests:
    cpu: 300m
    memory: 300Mi
```

These settings ensure:
- The pod is guaranteed at least 300m CPU and 300Mi memory
- The pod cannot use more than 500m CPU and 500Mi memory

Consider adjusting these values based on your expected load and available cluster resources.

Sources: [kubernetes/deploy.yaml:44-50]()

## Troubleshooting

### Common Issues

| Issue | Possible Cause | Solution |
|-------|----------------|----------|
| Pod fails to start | Invalid environment variables | Check environment variable configuration in `deploy.yaml` |
| Cannot access the application | Ingress not configured correctly | Verify Ingress configuration and DNS settings |
| Application starts but doesn't function | Missing or incorrect API key | Verify the `OPENAI_API_KEY` or `OPENAI_ACCESS_TOKEN` |
| Application performance issues | Insufficient resources | Adjust the CPU and memory resources in `deploy.yaml` |

### Checking Logs

To check application logs for troubleshooting:

```shell
# Get pod name
kubectl get pods

# View logs
kubectl logs <pod-name>
```

Sources: [kubernetes/deploy.yaml](), [service/src/chatgpt/index.ts:132-138]()

## Scaling

While the default configuration uses a single replica, you can scale the deployment if needed:

```shell
# Scale to 3 replicas
kubectl scale deployment chatgpt-web --replicas=3
```

Or modify the `replicas` field in `deploy.yaml`:

```yaml
spec:
  replicas: 3
  # Rest of configuration...
```

Sources: [kubernetes/deploy.yaml:8-9]()

This Kubernetes deployment provides a robust, scalable way to run ChatGPT Web in container orchestration environments, suitable for both personal and enterprise use cases.

---

# Page: Manual Deployment

# Manual Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [README.md](README.md)
- [package.json](package.json)
- [service/package.json](service/package.json)
- [service/pnpm-lock.yaml](service/pnpm-lock.yaml)
- [service/src/chatgpt/index.ts](service/src/chatgpt/index.ts)

</details>



This page describes how to manually deploy the ChatGPT Web application without using containerization technologies like Docker or Kubernetes. For containerized deployment options, see [Docker Deployment](#6.1) or [Kubernetes Deployment](#6.2).

Manual deployment involves separately deploying the frontend and backend components on your server infrastructure. This approach gives you more control over the deployment process but requires more manual configuration.

## Overview

The manual deployment process consists of two main parts:

1. Deploying the backend Node.js service
2. Building and deploying the frontend Vue.js application

## Prerequisites

Before proceeding with manual deployment, ensure your environment meets the following requirements:

- **Node.js**: Version `^16 || ^18 || ^20` 
- **PNPM**: Package manager required for dependency installation
- **Web Server**: For hosting the frontend (e.g., Nginx, Apache)
- **OpenAI API Key** or **Access Token**: Required for ChatGPT functionality

Sources: [README.md:90-107](), [service/package.json:13-15]()

## Deployment Architecture

```mermaid
flowchart LR
    User(["User"]) -->|"HTTP Request"| WebServer["Web Server (Nginx/Apache)"]
    WebServer -->|"Serves Static Files"| Frontend["Frontend (Vue.js)"]
    Frontend <-->|"API Requests"| Backend["Backend Service (Express)"]
    Backend <-->|"API Calls"| OpenAI["OpenAI API/Proxy"]
    
    subgraph "Server 1 (or same server)"
        WebServer
        Frontend
    end
    
    subgraph "Server 2 (or same server)"
        Backend
    end
    
    subgraph "External Service"
        OpenAI
    end
```

Sources: [README.md:41-59](), [README.md:287-316]()

## Backend Deployment

The backend is an Express.js application that handles API requests from the frontend and communicates with the OpenAI API.

### 1. Server Preparation

Ensure your server has the appropriate Node.js version installed:

```mermaid
flowchart TD
    A["Check Node.js Version"] -->|"node -v"| B{"Compatible Version?"}
    B -->|"Yes"| C["Proceed to Installation"]
    B -->|"No"| D["Install Compatible Node.js Version"]
    D --> C
    C --> E["Install PNPM if Not Present"]
    E -->|"npm install -g pnpm"| F["Ready for Deployment"]
```

Sources: [README.md:90-104]()

### 2. Copy Backend Files

```sh
# Copy the 'service' directory to your server
```

### 3. Install Dependencies

Navigate to the service directory and install dependencies:

```sh
cd service
pnpm install
```

### 4. Configure Environment Variables

Create a `.env` file in the `service` directory based on the example file:

```sh
# Copy from example
cp .env.example .env
# Edit the .env file with your configuration
```

Key environment variables for the backend:

| Variable | Required | Description |
|----------|----------|-------------|
| `OPENAI_API_KEY` | Choose one | API key for OpenAI API access |
| `OPENAI_ACCESS_TOKEN` | Choose one | Access token for Web API (alternative to API key) |
| `OPENAI_API_BASE_URL` | Optional | Custom API endpoint (default: https://api.openai.com) |
| `OPENAI_API_MODEL` | Optional | Model to use (default: gpt-3.5-turbo) |
| `API_REVERSE_PROXY` | Optional | Reverse proxy for Web API mode |
| `AUTH_SECRET_KEY` | Optional | Access password for the application |
| `MAX_REQUEST_PER_HOUR` | Optional | Rate limit per hour (default: unlimited) |
| `TIMEOUT_MS` | Optional | Request timeout in milliseconds |
| `SOCKS_PROXY_HOST` | Optional | SOCKS proxy host |
| `SOCKS_PROXY_PORT` | Optional | SOCKS proxy port |
| `HTTPS_PROXY` | Optional | HTTPS proxy server |

Sources: [README.md:152-174](), [service/src/chatgpt/index.ts:1-40]()

### 5. Build and Run

Build the backend service:

```sh
pnpm build
```

Run the production build:

```sh
pnpm prod
```

Alternatively, you can run the service directly without building:

```sh
pnpm start
```

Sources: [README.md:287-304](), [service/package.json:16-25]()

## Frontend Deployment

The frontend is a Vue.js application that provides the user interface for interacting with ChatGPT.

### 1. Configure API URL

Before building the frontend, modify the `.env` file in the root directory to set the backend API URL:

```sh
# Edit the .env file in the project root
# Change the VITE_GLOB_API_URL to point to your backend service
VITE_GLOB_API_URL=http://your-backend-server:3002
```

Sources: [README.md:307-308]()

### 2. Build the Frontend

From the project root directory, build the frontend:

```sh
pnpm build
```

This command will create a `dist` directory containing the compiled frontend assets.

Sources: [README.md:313-314](), [package.json:13-16]()

### 3. Deploy to Web Server

Copy the contents of the `dist` directory to your web server's root directory:

```sh
# Example for copying to an Nginx server
cp -r dist/* /var/www/html/
```

Sources: [README.md:309-311]()

### 4. Web Server Configuration

Configure your web server to serve the static files and handle the SPA routing.

Example Nginx configuration:

```nginx
server {
    listen 80;
    server_name your-domain.com;
    
    root /var/www/html;
    index index.html;
    
    # Handle SPA routing
    location / {
        try_files $uri $uri/ /index.html;
    }
    
    # Reverse proxy for API requests
    location /api/ {
        proxy_pass http://your-backend-server:3002/;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        
        # Disable buffering for streaming responses
        proxy_buffering off;
    }
    
    # Prevent crawlers (optional)
    if ($http_user_agent ~* "360Spider|JikeSpider|Spider|spider|bot|Bot|2345Explorer|curl|wget|webZIP|qihoobot|Baiduspider|Googlebot|Googlebot-Mobile|Googlebot-Image|Mediapartners-Google|Adsbot-Google|Feedfetcher-Google|Yahoo! Slurp|Yahoo! Slurp China|YoudaoBot|Sosospider|Sogou spider|Sogou web spider|MSNBot|ia_archiver|Tomato Bot|NSPlayer|bingbot") {
        return 403;
    }
}
```

Sources: [README.md:242-252](), [README.md:330-332]()

## Deployment Process Flow

```mermaid
flowchart TD
    A["Start Deployment"] --> B["Prepare Servers"]
    B --> C["Deploy Backend"]
    B --> D["Deploy Frontend"]
    
    subgraph "Backend Deployment"
        C --> C1["Copy Service Folder"]
        C1 --> C2["Install Dependencies"]
        C2 --> C3["Configure .env"]
        C3 --> C4["Build Backend"]
        C4 --> C5["Run Production Service"]
    end
    
    subgraph "Frontend Deployment"
        D --> D1["Configure API URL in .env"]
        D1 --> D2["Build Frontend"]
        D2 --> D3["Copy dist to Web Server"]
        D3 --> D4["Configure Web Server"]
    end
    
    C5 --> E["Test Application"]
    D4 --> E
    E --> F["Deployment Complete"]
```

Sources: [README.md:287-316]()

## Troubleshooting

### Common Issues

1. **No typewriter effect on the frontend**
   - If using Nginx, add `proxy_buffering off;` to ensure streaming responses work correctly.

2. **API Connection Issues**
   - Verify the `VITE_GLOB_API_URL` in the frontend `.env` file points to the correct backend URL.
   - Check if CORS is properly configured on your backend.

3. **Node.js Version Compatibility**
   - Ensure you're using a compatible Node.js version (16, 18, or 20).
   - Older versions may require polyfills.

Sources: [README.md:330-332]()

## Maintenance

### Updating the Application

To update your manually deployed application:

1. Pull the latest code from the repository
2. Reinstall dependencies for both frontend and backend
3. Rebuild both components
4. Deploy the updated builds

### Log Management

The backend service outputs logs to the console. To preserve logs in a production environment, consider using tools like `pm2` to manage the Node.js process:

```sh
# Install pm2
npm install -g pm2

# Start the backend service with pm2
cd service
pm2 start npm --name "chatgpt-web-backend" -- run prod

# View logs
pm2 logs chatgpt-web-backend
```

## Conclusion

Manual deployment provides more control over how ChatGPT Web is installed and configured, but requires more hands-on management than containerized options. This approach is suitable for environments where Docker isn't available or when you need to integrate with existing infrastructure.

For better scalability and easier management, consider using the [Docker Deployment](#6.1) or [Kubernetes Deployment](#6.2) methods instead.

Sources: [README.md:287-316]()

---

# Page: Development Guide

# Development Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.vscode/settings.json](.vscode/settings.json)
- [CHANGELOG.md](CHANGELOG.md)
- [package.json](package.json)
- [service/package.json](service/package.json)
- [service/pnpm-lock.yaml](service/pnpm-lock.yaml)

</details>



This guide provides information for developers who want to set up, understand, and contribute to the ChatGPT Web project. It covers development environment setup, project structure, build processes, and contribution guidelines. For deployment options, refer to [Deployment](#6).

## 1. Setting Up the Development Environment

### 1.1 Prerequisites

- Node.js (versions 16, 18, or 20 are supported)
- pnpm (recommended package manager)
- Git

### 1.2 Getting Started

1. Clone the repository:
   ```bash
   git clone https://github.com/Chanzhaoyu/chatgpt-web.git
   cd chatgpt-web
   ```

2. Install dependencies:
   ```bash
   pnpm bootstrap
   ```
   
   This command runs `pnpm install` and sets up Husky git hooks.

3. Copy environment file:
   ```bash
   # For frontend configuration
   cp .env.example .env
   
   # For backend configuration (if developing backend)
   cd service
   cp .env.example .env
   ```

4. Configure your environment variables as needed. Key variables include:
   - For frontend: `VITE_GLOB_API_URL`, `VITE_APP_API_BASE_URL`
   - For backend: `OPENAI_API_KEY` or `OPENAI_ACCESS_TOKEN`

Sources: [package.json:14-24](). [service/package.json:16-25]().

## 2. Project Structure

The project is organized into two main parts:

### 2.1 Frontend Structure

```
├── public/             # Public static assets
├── src/                # Source code
│   ├── api/            # API client and endpoints
│   ├── assets/         # Assets (images, fonts, etc.)
│   ├── components/     # Vue components
│   ├── hooks/          # Vue composition API hooks
│   ├── locales/        # Internationalization files
│   ├── router/         # Vue Router configuration
│   ├── store/          # Pinia stores
│   ├── utils/          # Utility functions
│   ├── views/          # Page components
│   ├── App.vue         # Root component
│   └── main.ts         # Application entry point
├── .env.example        # Example environment variables
└── vite.config.ts      # Vite configuration
```

### 2.2 Backend Structure

```
service/
├── src/                # Source code
│   ├── chatgpt/        # ChatGPT API integration
│   ├── middleware/     # Express middleware
│   ├── utils/          # Utility functions
│   ├── routes/         # API routes
│   └── index.ts        # Entry point
├── .env.example        # Example environment variables
└── package.json        # Backend dependencies
```

## 3. Development Workflow

### 3.1 Running Development Servers

For frontend development:
```bash
pnpm dev
```

For backend development:
```bash
cd service
pnpm dev
```

The frontend will be available at `http://localhost:3000` (or another port if 3000 is in use).

### 3.2 Building the Project

To build the frontend for production:
```bash
pnpm build
```

To build the backend:
```bash
cd service
pnpm build
```

### 3.3 Code Style and Linting

The project uses ESLint for code quality. To run linting:
```bash
pnpm lint
```

To automatically fix issues:
```bash
pnpm lint:fix
```

Sources: [package.json:13-24](), [.vscode/settings.json:1-20]().

## 4. Project Architecture

### Frontend-Backend Communication Flow

```mermaid
sequenceDiagram
    participant "User" as user
    participant "Vue Frontend" as frontend
    participant "API Client" as apiclient
    participant "Express Backend" as backend
    participant "ChatGPT API" as chatgpt

    user->>frontend: Enter message
    frontend->>apiclient: fetchChatAPIProcess
    apiclient->>backend: POST /chat-process
    backend->>backend: Validate request
    
    alt Using Official API
        backend->>chatgpt: Request to OpenAI API
        chatgpt-->>backend: Stream response
    else Using Unofficial Proxy
        backend->>chatgpt: Request to Proxy API
        chatgpt-->>backend: Stream response
    end
    
    backend-->>apiclient: Stream JSON chunks
    apiclient-->>frontend: Update conversation
    frontend-->>user: Display response
```

### Component Relationships

```mermaid
graph TD
    subgraph "Frontend Components"
        ChatView["ChatView Component"]
        PromptStore["PromptStore Component"]
        Settings["Settings Component"]
        MessageComponent["Message Component"]
    end

    subgraph "Pinia Stores"
        ChatStore["chatStore"]
        UserStore["userStore"]
        AppStore["appStore"]
        PromptStore_Store["promptStore"]
        SettingStore["settingStore"]
        AuthStore["authStore"]
    end

    subgraph "API Layer"
        APIClient["fetchChatAPIProcess"]
        FetchAPI["fetch"]
    end

    subgraph "Backend Service"
        ChatController["chat.ts Controller"]
        ChatService["ChatGPTAPI / ChatGPTUnofficialProxyAPI"]
        ProxyConfig["Proxy Configuration"]
        RateLimit["Rate Limiting"]
    end

    ChatView --> ChatStore
    ChatView --> MessageComponent
    ChatView --> APIClient
    PromptStore --> PromptStore_Store
    Settings --> SettingStore
    Settings --> UserStore
    Settings --> AppStore

    APIClient --> FetchAPI
    FetchAPI --> ChatController
    ChatController --> ChatService
    ChatService --> ProxyConfig
    ChatController --> RateLimit
```

Sources: [package.json:26-37](), [service/package.json:26-36]().

## 5. Key Development Concepts

### 5.1 Dual API Mode

The application supports two modes for communicating with ChatGPT:

1. **Official API Mode (ChatGPTAPI)**: Uses the official OpenAI API with an API key
2. **Unofficial Proxy Mode (ChatGPTUnofficialProxyAPI)**: Uses an unofficial proxy with an access token

The backend determines which API to use based on the environment configuration:

```mermaid
flowchart TD
    start["Backend Initialization"]
    checkKey["Check Environment Variables"]
    officialAPI["Initialize ChatGPTAPI\nwith OPENAI_API_KEY"]
    unofficialAPI["Initialize ChatGPTUnofficialProxyAPI\nwith OPENAI_ACCESS_TOKEN"]
    error["Throw Error:\nNo API key or access token"]
    
    start --> checkKey
    
    checkKey -->|"OPENAI_API_KEY exists"| officialAPI
    checkKey -->|"OPENAI_ACCESS_TOKEN exists"| unofficialAPI
    checkKey -->|"Neither exists"| error
```

### 5.2 State Management

The application uses Pinia for state management. Key stores include:

- **chatStore**: Manages chat sessions, messages, and conversation history
- **promptStore**: Manages prompt templates
- **settingStore**: Manages application settings
- **userStore**: Manages user information
- **appStore**: Manages application state
- **authStore**: Manages authentication state

### 5.3 Internationalization

The application supports multiple languages using Vue I18n. Language files are stored in the `src/locales` directory.

Sources: [.vscode/settings.json:56-64]().

## 6. Debugging Tips

### 6.1 VSCode Configuration

The project includes VSCode configuration for debugging:

- Launch configuration for the frontend
- Tasks for running the development server
- ESLint integration for code quality

### 6.2 Common Issues

1. **API Key Issues**: Ensure your API key or access token is correctly set in the `.env` file
2. **CORS Issues**: When running frontend and backend separately, you may encounter CORS issues. Ensure the backend `CORS_ORIGIN` setting matches your frontend URL
3. **Stream Response Issues**: If stream responses are not working, check proxy configurations

Sources: [.vscode/settings.json:3-20]().

## 7. Contributing Guidelines

### 7.1 Pull Request Process

1. Fork the repository
2. Create a feature branch (`git checkout -b feature/amazing-feature`)
3. Make your changes
4. Run tests and linting
5. Commit your changes (the project uses commitlint)
6. Push to your branch (`git push origin feature/amazing-feature`)
7. Open a Pull Request

### 7.2 Commit Message Conventions

The project uses commitlint with conventional commit format:

- `feat:` for new features
- `fix:` for bug fixes
- `docs:` for documentation changes
- `style:` for code style changes
- `refactor:` for code refactoring
- `perf:` for performance improvements
- `test:` for adding tests
- `chore:` for build process or tooling changes

Sources: [package.json:67-71]().

## 8. Project Component Relationships

```mermaid
graph TB
    subgraph "User Interface"
        ChatInterface["ChatInterface (views/chat/index.vue)"]
        MessageList["MessageList (components/chat/MessageList.vue)"]
        InputBox["InputBox (components/chat/InputBox.vue)"]
        ConversationList["ConversationList (components/sidebar/ConversationList.vue)"]
        PromptStore["PromptStore (components/common/PromptStore.vue)"]
        Settings["Settings (components/common/Settings.vue)"]
    end

    subgraph "State Management"
        ChatStore["chatStore (store/modules/chat)"]
        SettingsStore["settingsStore (store/modules/settings)"]
        UserStore["userStore (store/modules/user)"]
        PromptStoreData["promptStore (store/modules/prompt)"]
        AppStore["appStore (store/modules/app)"]
        AuthStore["authStore (store/modules/auth)"]
    end

    subgraph "API Communication"
        APIClient["API Client (api/index.ts)"]
        FetchChatAPI["fetchChatAPIProcess (api/chat.ts)"]
        FetchPromptAPI["fetchPromptList (api/prompt.ts)"]
    end

    subgraph "Backend Services"
        ChatController["Chat Controller (service/src/controllers)"]
        ChatGPTService["ChatGPT Service (service/src/chatgpt)"]
        PromptController["Prompt Controller"]
        AuthMiddleware["Auth Middleware"]
    end

    ChatInterface --> MessageList
    ChatInterface --> InputBox
    ChatInterface --> ConversationList
    ChatInterface --> ChatStore
    MessageList --> ChatStore
    InputBox --> ChatStore
    InputBox --> FetchChatAPI
    ConversationList --> ChatStore
    PromptStore --> PromptStoreData
    PromptStore --> FetchPromptAPI
    Settings --> SettingsStore
    Settings --> UserStore
    Settings --> AppStore

    ChatStore --> FetchChatAPI
    PromptStoreData --> FetchPromptAPI

    FetchChatAPI --> APIClient
    FetchPromptAPI --> APIClient
    APIClient --> ChatController
    APIClient --> PromptController
    ChatController --> AuthMiddleware
    ChatController --> ChatGPTService
```

This diagram illustrates the relationship between user interface components, state management stores, API clients, and backend services. It shows how data flows from user interactions to the ChatGPT API and back.

## 9. Data Flow Diagram

```mermaid
flowchart TD
    subgraph "Frontend"
        userInput["User Input"]
        chatView["ChatView Component"]
        chatStore["Chat Store"]
        apiClient["API Client"]
    end
    
    subgraph "Backend"
        chatProcess["POST /chat-process Endpoint"]
        authCheck["Authentication Check"]
        rateLimit["Rate Limiting"]
        chatService["ChatGPT Service"]
    end
    
    subgraph "External"
        openaiAPI["OpenAI API"]
        proxyAPI["Unofficial Proxy API"]
    end
    
    userInput -->|"Text Message"| chatView
    chatView -->|"Add User Message"| chatStore
    chatView -->|"Request Response"| apiClient
    apiClient -->|"HTTP Request"| chatProcess
    chatProcess -->|"Validate"| authCheck
    authCheck -->|"Check Limit"| rateLimit
    rateLimit -->|"Process Request"| chatService
    
    chatService -->|"API Key Mode"| openaiAPI
    chatService -->|"Access Token Mode"| proxyAPI
    
    openaiAPI -->|"Stream Response"| chatService
    proxyAPI -->|"Stream Response"| chatService
    
    chatService -->|"Stream Chunks"| chatProcess
    chatProcess -->|"Stream JSON"| apiClient
    apiClient -->|"Update Store"| chatStore
    chatStore -->|"Render Updates"| chatView
```

This diagram illustrates the data flow from user input to ChatGPT response, including authentication, rate limiting, and the two API modes.

Sources: [package.json:25-37](), [service/package.json:26-36]().

## 10. Build and Deployment Process

```mermaid
flowchart TD
    devCode["Development Code"]
    
    subgraph "Build Process"
        frontendBuild["Frontend Build (Vite)"]
        backendBuild["Backend Build (tsup)"]
    end
    
    subgraph "Deployment Options"
        docker["Docker Container"]
        k8s["Kubernetes"]
        manual["Manual Deployment"]
        railway["Railway Platform"]
    end
    
    devCode -->|"pnpm build"| frontendBuild
    devCode -->|"pnpm build (service)"| backendBuild
    
    frontendBuild -->|"Static Files"| docker
    backendBuild -->|"Node.js App"| docker
    
    docker -->|"docker-compose up"| standalone["Standalone Server"]
    docker -->|"kubectl apply"| k8s
    docker -->|"Railway Integration"| railway
    
    frontendBuild -->|"Copy Files"| manual
    backendBuild -->|"npm run prod"| manual
```

This diagram shows the build and deployment process, from development code to various deployment options.

Sources: [package.json:13-24](), [service/package.json:16-24]().

## 11. Testing and Quality Assurance

While the project doesn't have a formal testing setup, it employs several quality-assurance mechanisms:

1. **ESLint**: Ensures code quality and consistency
2. **TypeScript**: Provides static type checking
3. **Husky**: Runs pre-commit hooks to ensure code quality before commits
4. **Commitlint**: Enforces conventional commit messages

To maintain code quality:

1. Run linting before submitting PRs:
   ```bash
   pnpm lint
   ```

2. Ensure type checking passes:
   ```bash
   pnpm type-check
   ```

3. Test changes in both API modes if applicable (Official API and Unofficial Proxy)

Sources: [package.json:13-24](), [.vscode/settings.json:3-20]().

---

# Page: Project Structure

# Project Structure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [package.json](package.json)
- [service/package.json](service/package.json)
- [service/pnpm-lock.yaml](service/pnpm-lock.yaml)
- [src/main.ts](src/main.ts)
- [src/plugins/assets.ts](src/plugins/assets.ts)

</details>



This document provides a comprehensive overview of the ChatGPT-Web repository structure, explaining the organization of key files, directories, and their relationships. For information about setting up the project for development, please refer to [Development Setup](#7.2).

## Repository Root Overview

The ChatGPT-Web project is organized as a monorepo containing both the Vue.js frontend in the root directory and the Express.js backend service in the `service` directory.

```mermaid
graph TD
    subgraph "Repository Root"
        Root["chatgpt-web/"]
        SRC["src/"]
        Public["public/"]
        Service["service/"]
        Config["Configuration Files"]
    end
    
    Root --> SRC
    Root --> Public
    Root --> Service
    Root --> Config
    
    subgraph "Configuration Files"
        Package["package.json"]
        TsConfig["tsconfig.json"]
        Vite["vite.config.ts"]
        Env[".env.example"]
        DockerFile["Dockerfile"]
        Docker["docker-compose.yml"]
    end
    
    subgraph "Frontend (src)"
        Components["components/"]
        Views["views/"]
        Store["store/"]
        Api["api/"]
        Utils["utils/"]
        Styles["styles/"]
        Locales["locales/"]
        Router["router/"]
        Plugins["plugins/"]
    end
    
    SRC --> Components
    SRC --> Views
    SRC --> Store
    SRC --> Api
    SRC --> Utils
    SRC --> Styles
    SRC --> Locales
    SRC --> Router
    SRC --> Plugins
    
    subgraph "Backend (service)"
        SrcService["src/"]
        PackageService["package.json"]
        TsConfigService["tsconfig.json"]
        EnvService[".env.example"]
    end
    
    Service --> SrcService
    Service --> PackageService
    Service --> TsConfigService
    Service --> EnvService
```

Sources: [package.json](), [service/package.json]()

### Root Configuration Files

The root directory contains various configuration files that control the project's build, deployment, and execution:

| File | Purpose |
|------|---------|
| `package.json` | Defines frontend dependencies and scripts |
| `tsconfig.json` | TypeScript configuration for the frontend |
| `vite.config.ts` | Vite bundler configuration |
| `.env.example` | Template for environment variables |
| `Dockerfile` | Docker container build definition |
| `docker-compose.yml` | Multi-container Docker application configuration |

Sources: [package.json]()

## Frontend Structure

The frontend is a Vue.js application using Vue 3, Pinia for state management, and Vue Router for navigation. The application is bootstrapped in `src/main.ts`.

```mermaid
flowchart TD
    subgraph "Application Bootstrap"
        Bootstrap["bootstrap()"] --> CreateApp["createApp(App)"]
        CreateApp --> SetupAssets["setupAssets()"]
        CreateApp --> SetupScrollbar["setupScrollbarStyle()"]
        CreateApp --> SetupStore["setupStore(app)"]
        CreateApp --> SetupI18n["setupI18n(app)"]
        CreateApp --> SetupRouter["setupRouter(app)"]
        SetupRouter --> MountApp["app.mount('#app')"]
    end
    
    subgraph "Key Components"
        App["App.vue"]
        ChatView["ChatView"]
        PromptStore["PromptStore"]
        Settings["Settings"]
        MessageRenderer["MessageRenderer"]
    end
    
    App --> ChatView
    App --> PromptStore
    App --> Settings
    ChatView --> MessageRenderer
    
    subgraph "State Management (Pinia)"
        ChatStore["chatStore"]
        PromptStore2["promptStore"]
        UserStore["userStore"]
        AppStore["appStore"]
        SettingStore["settingStore"]
        AuthStore["authStore"]
    end
    
    ChatView --> ChatStore
    PromptStore --> PromptStore2
    Settings --> UserStore
    Settings --> AppStore
    Settings --> SettingStore
    AppStore --> AuthStore
```

Sources: [src/main.ts]()

### Frontend Directory Structure

The frontend code in the `src/` directory follows a modular organization:

| Directory | Purpose |
|-----------|---------|
| `components/` | Reusable Vue components |
| `views/` | Page-level Vue components |
| `store/` | Pinia state management stores |
| `api/` | API client code for backend communication |
| `utils/` | Utility functions and helpers |
| `styles/` | CSS and styling files |
| `locales/` | Internationalization resources |
| `router/` | Vue Router configuration |
| `plugins/` | Vue plugins and extensions |

### Application Bootstrap Process

The application initialization flow is handled in `src/main.ts`:

1. Create the Vue application instance with `createApp(App)`
2. Set up assets and styling with `setupAssets()`
3. Configure scrollbar styles with `setupScrollbarStyle()`
4. Initialize the store with `setupStore(app)`
5. Set up internationalization with `setupI18n(app)`
6. Configure routing with `setupRouter(app)`
7. Mount the application to the DOM with `app.mount('#app')`

Sources: [src/main.ts]()

### Assets and Styles

The project uses a combination of Tailwind CSS, custom styles, and library styles, all set up in the `setupAssets()` function:

```mermaid
flowchart TD
    subgraph "Styles Organization"
        Global["global.less"]
        Tailwind["tailwind.css"]
        Highlight["highlight.less"]
        Markdown["github-markdown.less"]
        KaTeX["katex.min.css"]
    end
    
    subgraph "Assets Setup"
        SetupAssets["setupAssets()"]
        NaiveUI["naiveStyleOverride()"]
    end
    
    SetupAssets --> NaiveUI
    SetupAssets --> Global
    SetupAssets --> Tailwind
    SetupAssets --> Highlight
    SetupAssets --> Markdown
    SetupAssets --> KaTeX
```

Sources: [src/plugins/assets.ts]()

## Backend Structure

The backend service located in the `service/` directory is an Express.js application that acts as a proxy between the frontend and the ChatGPT API.

```mermaid
flowchart TD
    subgraph "Backend Service Architecture"
        APILayer["Express Router"] --> ChatController["Chat Controller"]
        APILayer --> ConfigController["Config Controller"]
        APILayer --> AuthMiddleware["Auth Middleware"]
        
        ChatController --> ChatService["Chat Service"]
        
        ChatService --> OfficialAPI["ChatGPTAPI (official)"]
        ChatService --> UnofficialAPI["ChatGPTUnofficialProxyAPI"]
        
        OfficialAPI --> OpenAIAPIClient["OpenAI API Client"]
        UnofficialAPI --> ProxyClient["Unofficial Proxy Client"]
        
        OpenAIAPIClient --> ProxyConfig["Proxy Configuration"]
        ProxyClient --> ProxyConfig
    end
    
    subgraph "API Endpoints"
        ChatProcess["/chat-process"]
        Config["/config"]
        Session["/session"]
        Verify["/verify"]
    end
    
    APILayer --> ChatProcess
    APILayer --> Config
    APILayer --> Session
    APILayer --> Verify
```

Sources: [service/package.json]()

### Backend Dependencies

The backend uses several key packages:

| Dependency | Purpose |
|------------|---------|
| `express` | Web server framework |
| `chatgpt` | ChatGPT API client |
| `dotenv` | Environment variable management |
| `express-rate-limit` | Request rate limiting |
| `axios` | HTTP client for API requests |
| `socks-proxy-agent` | SOCKS proxy support |
| `https-proxy-agent` | HTTPS proxy support |

Sources: [service/package.json]()

### Backend Configuration

The backend can be configured using environment variables defined in the `.env` file. Key configuration options include:

| Variable | Purpose |
|----------|---------|
| `OPENAI_API_KEY` | API key for official OpenAI API |
| `OPENAI_ACCESS_TOKEN` | Access token for unofficial proxy |
| `OPENAI_API_MODEL` | Model to use (e.g., gpt-3.5-turbo) |
| `OPENAI_API_BASE_URL` | Custom base URL for API requests |
| `API_REVERSE_PROXY` | URL for reverse proxy |
| `AUTH_SECRET_KEY` | Secret key for authentication |
| `MAX_REQUEST_PER_HOUR` | Rate limiting configuration |

For a comprehensive list of environment variables, see [Environment Variables](#5.1).

## Data Flow Architecture

The following diagram illustrates how data flows through the system when a user interacts with the chat interface:

```mermaid
sequenceDiagram
    participant User
    participant ChatView as "ChatView Component"
    participant ChatStore as "chatStore (Pinia)"
    participant APIClient as "API Client"
    participant Backend as "Express Backend"
    participant GPTService as "ChatGPT Service"
    
    User->>ChatView: Enter message
    ChatView->>ChatStore: Add user message
    ChatView->>APIClient: Send chat request
    APIClient->>Backend: POST /chat-process
    
    alt Auth Enabled
        Backend->>Backend: Verify auth token
    end
    
    alt Rate Limiting Active
        Backend->>Backend: Check rate limits
    end
    
    Backend->>GPTService: Process with ChatGPT API
    
    alt Official API Mode
        GPTService->>GPTService: Use OPENAI_API_KEY
    else Unofficial Proxy Mode
        GPTService->>GPTService: Use OPENAI_ACCESS_TOKEN
    end
    
    loop Stream Response
        GPTService-->>Backend: Return response chunks
        Backend-->>APIClient: Stream JSON chunks
        APIClient-->>ChatStore: Update conversation
        ChatStore-->>ChatView: Update UI
        ChatView-->>User: Display response
    end
```

Sources: [package.json](), [service/package.json]()

## Key Scripts and Commands

### Frontend Scripts

Frontend development and build commands defined in `package.json`:

| Command | Description |
|---------|-------------|
| `dev` | Start Vite development server |
| `build` | Build the frontend for production |
| `preview` | Preview the production build locally |
| `lint` | Run ESLint to check code quality |
| `lint:fix` | Fix ESLint issues automatically |
| `bootstrap` | Install dependencies and prepare hooks |

Sources: [package.json]()

### Backend Scripts

Backend development and build commands defined in `service/package.json`:

| Command | Description |
|---------|-------------|
| `start` | Start the backend service |
| `dev` | Start the backend in development mode with watch |
| `prod` | Run the production build |
| `build` | Build the backend for production |
| `lint` | Run ESLint to check code quality |
| `lint:fix` | Fix ESLint issues automatically |

Sources: [service/package.json]()

## Deployment Options

The project supports multiple deployment methods:

```mermaid
flowchart TD
    subgraph "Development"
        DevFrontend["Frontend (npm run dev)"]
        DevBackend["Backend (npm run dev)"]
    end
    
    subgraph "Production Options"
        Docker["Docker Deployment"]
        Kubernetes["Kubernetes Deployment"]
        Manual["Manual Deployment"]
        Railway["Railway Platform"]
    end
    
    DevFrontend --> |Build| Docker
    DevBackend --> |Build| Docker
    
    Docker --> Kubernetes
    Docker --> Railway
    
    DevFrontend --> |Build| Manual
    DevBackend --> |Build| Manual
```

For detailed deployment instructions, see:
- [Docker Deployment](#6.1)
- [Kubernetes Deployment](#6.2)
- [Manual Deployment](#6.3)

Sources: [package.json](), [service/package.json](), [CHANGELOG.md]()

## Project Version and Updates

The project is actively maintained, with version information available in `package.json`. Recent changes and updates can be found in `CHANGELOG.md`, which documents feature additions, enhancements, bug fixes, and other changes between versions.

Sources: [package.json](), [CHANGELOG.md]()

---

# Page: Development Setup

# Development Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.vscode/settings.json](.vscode/settings.json)
- [CHANGELOG.md](CHANGELOG.md)
- [package.json](package.json)
- [service/package.json](service/package.json)
- [service/pnpm-lock.yaml](service/pnpm-lock.yaml)

</details>



This document provides comprehensive instructions for setting up a local development environment for the ChatGPT Web application. It covers the necessary tools, configuration steps, and development workflows to help developers contribute to the project effectively.

For deployment instructions after development, refer to [Deployment](#6).

## Prerequisites

Before setting up the development environment, ensure you have the following tools installed:

| Requirement | Version | Notes |
|-------------|---------|-------|
| Node.js | ^16 or ^18 or ^20 | Required by backend service |
| pnpm | Latest version | Used as the package manager |
| Git | Latest version | For version control |

Sources: [service/package.json:13-15](), [package.json:13-24]()

## Project Structure

The ChatGPT Web project is organized into two main components:

```mermaid
graph TD
    subgraph "Project Structure"
        Root["ChatGPT-Web Repository"]
        Frontend["Frontend (Vue.js)"]
        Backend["Backend (Express.js)"]
        
        Root --> Frontend
        Root --> Backend
        
        Frontend --> FrontendSrc["src/ (Vue components, stores, router)"]
        Frontend --> FrontendConfig["Configuration (.env, vite.config.js)"]
        
        Backend --> BackendSrc["service/src/ (API endpoints, ChatGPT integration)"]
        Backend --> BackendConfig["service/.env (API keys, settings)"]
    end
```

Sources: [package.json:1-12](), [service/package.json:1-12]()

## Installation Steps

Follow these steps to set up your development environment:

### 1. Clone the Repository

```bash
git clone https://github.com/Chanzhaoyu/chatgpt-web.git
cd chatgpt-web
```

### 2. Install Dependencies

For a complete setup of both frontend and backend:

```bash
pnpm bootstrap
```

This command installs all dependencies and prepares the repository by running the Husky Git hooks setup.

Sources: [package.json:21-23]()

### 3. Configure Environment Variables

Create necessary `.env` files for both frontend and backend components:

**Frontend (Root directory):**
Create a `.env` file in the project root with the following variables:

```
VITE_GLOB_API_URL=/api
VITE_APP_API_BASE_URL=http://localhost:3002
VITE_GLOB_APP_PWA=false
```

**Backend (service/ directory):**
Create a `.env` file in the service directory with required OpenAI credentials:

```
OPENAI_API_KEY=your_api_key_here
OPENAI_API_BASE_URL=https://api.openai.com
OPENAI_API_MODEL=gpt-3.5-turbo
TIMEOUT_MS=60000
```

For complete environment variable options, refer to [Environment Variables](#5.1).

## Development Workflow

```mermaid
graph TB
    subgraph "Development Workflow"
        direction TB
        Install["pnpm bootstrap"] --> EnvConfig["Configure .env files"]
        EnvConfig --> ParallelDev
        
        subgraph ParallelDev["Run Development Servers"]
            direction LR
            FrontDev["Frontend: pnpm dev"] 
            BackDev["Backend: cd service && pnpm dev"]
        end
        
        ParallelDev --> CodeChanges["Make code changes"]
        CodeChanges --> Lint["Validate: pnpm lint"]
        Lint --> TypeCheck["Validate: pnpm type-check"]
        TypeCheck --> Build["Build: pnpm build"]
    end
```

Sources: [package.json:13-24](), [service/package.json:16-25]()

### Starting the Development Servers

1. **Start the frontend development server:**
   ```bash
   pnpm dev
   ```
   This launches a Vite development server for the Vue.js frontend.

2. **Start the backend service:**
   ```bash
   cd service
   pnpm dev
   ```
   This starts the Express backend server with hot-reloading using esno.

Sources: [package.json:14](), [service/package.json:18]()

## Available Scripts

### Frontend Scripts (Root Directory)

| Script | Command | Description |
|--------|---------|-------------|
| `dev` | `vite` | Start Vite development server |
| `build` | `run-p type-check build-only` | Run type-check and build in parallel |
| `type-check` | `vue-tsc --noEmit` | TypeScript type checking |
| `lint` | `eslint .` | Lint codebase |
| `lint:fix` | `eslint . --fix` | Fix linting issues automatically |
| `preview` | `vite preview` | Preview production build locally |

### Backend Scripts (service/ Directory)

| Script | Command | Description |
|--------|---------|-------------|
| `dev` | `esno watch ./src/index.ts` | Start backend with hot-reloading |
| `build` | `pnpm clean && tsup` | Clean and build backend |
| `start` | `esno ./src/index.ts` | Start backend without hot-reloading |
| `clean` | `rimraf build` | Remove build artifacts |
| `lint` | `eslint .` | Lint service code |

Sources: [package.json:13-24](), [service/package.json:16-25]()

## Build Process

The build process compiles both frontend and backend code for production:

```mermaid
graph TB
    subgraph "Build Process"
        direction TB
        FrontendSrc["Vue Source Files"] --> RunBuild["pnpm build"]
        BackendSrc["Express Service Source"] --> ServiceBuild["cd service && pnpm build"]
        
        RunBuild --> TypeCheck["vue-tsc Type Checking"]
        TypeCheck --> ViteBuild["Vite Production Build"]
        ViteBuild --> DistDir["/dist Directory"]
        
        ServiceBuild --> CleanBuild["rimraf build"]
        CleanBuild --> TsupBuild["tsup TypeScript Bundling"]
        TsupBuild --> ServiceBuildDir["/service/build Directory"]
        
        DistDir --> DeployReady["Production-Ready Artifacts"]
        ServiceBuildDir --> DeployReady
    end
```

Sources: [package.json:15-18](), [service/package.json:19-21]()

## VS Code Configuration

The project includes VS Code settings to enhance the development experience:

- ESLint integration for Vue, TypeScript, JavaScript, JSON, and markdown files
- Disabled Prettier in favor of ESLint formatting
- i18n-ally configuration for internationalization support
- Custom spell checker dictionary

To benefit from these settings, make sure to install the recommended VS Code extensions.

Sources: [.vscode/settings.json:1-20]()

## Dependency Management

The project uses pnpm for dependency management:

```mermaid
graph TB
    subgraph "Dependency Management"
        direction TB
        Install["pnpm bootstrap"] --> FrontendDeps["Frontend Dependencies"]
        Install --> BackendDeps["Backend Dependencies"]
        
        FrontendDeps --> Vue["Vue.js, Pinia, Vue Router"]
        FrontendDeps --> UILibs["naive-ui, Markdown-it, KaTeX"]
        FrontendDeps --> DevTools["TypeScript, ESLint, Vite"]
        
        BackendDeps --> Express["Express.js"]
        BackendDeps --> ChatGPT["chatgpt, Axios"]
        BackendDeps --> ServerUtils["dotenv, express-rate-limit"]
    end
```

Sources: [package.json:25-37](), [package.json:38-65](), [service/package.json:26-37](), [service/package.json:38-46]()

## Troubleshooting Common Issues

### Dependency Issues

If you encounter dependency-related problems:

```bash
# Clean up dependencies and reinstall
pnpm common:cleanup
pnpm bootstrap
```

### Building Issues

For TypeScript errors during build:

```bash
# Run type-checking to identify issues
pnpm type-check

# Fix linting issues
pnpm lint:fix
```

### Node.js Version Compatibility

The service explicitly supports Node.js versions 16, 18, and 20. If you encounter runtime errors, ensure you're using a compatible version.

Sources: [service/package.json:13-15](), [CHANGELOG.md:435-436]()

## Development Environment Flow

The following diagram illustrates how the development environment components connect:

```mermaid
flowchart TB
    subgraph "Development Environment Architecture"
        Dev["Developer"] --> Code["Code Editor (VS Code)"]
        Code --> FrontDev["Frontend Dev Server (Vite)"]
        Code --> BackDev["Backend Dev Server (esno)"]
        
        FrontDev -- "API Requests" --> BackDev
        BackDev -- "OpenAI API Calls" --> OpenAI["OpenAI API or Proxy"]
        
        FrontDev -- "Hot Module Reload" --> Browser["Browser Preview"]
        Browser -- "User Interaction" --> Dev
    end
```

This development setup enables an efficient workflow with:
- Immediate feedback through hot-reloading
- Parallel frontend and backend development
- Proper type checking and linting

Sources: [package.json:13-24](), [service/package.json:16-25]()

## Version Control Workflow

The project uses Git for version control with Husky hooks for pre-commit validation:

1. Create a feature branch from main
2. Make changes and test locally
3. Commit changes (Husky will run linting)
4. Push branch and create a pull request

Sources: [package.json:23](), [package.json:67-71]()

---

This development setup guide should provide all the necessary information to start contributing to the ChatGPT Web project. Follow these instructions to set up your local environment and begin making changes to the codebase.

---

# Page: Visual Documentation

# Visual Documentation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docs/c1-2.9.0.png](docs/c1-2.9.0.png)
- [docs/c1.png](docs/c1.png)
- [docs/c2-2.9.0.png](docs/c2-2.9.0.png)
- [docs/c2.png](docs/c2.png)
- [service/src/chatgpt/index.ts](service/src/chatgpt/index.ts)

</details>



This page provides visual representations of the ChatGPT Web codebase to help developers understand its architecture, components, and interactions. These diagrams serve as a bridge between conceptual understanding and implementation details. For information about setting up a development environment, see [Development Setup](#7.2).

## System Architecture Overview

### High-Level System Architecture

```mermaid
graph TD
    User([User]) -->|"Interacts with"| Frontend

    subgraph "Frontend (Vue.js)"
        Frontend["Web Interface"]
        ChatView["Chat View"]
        PromptStore["Prompt Store"]
        Settings["Settings"]
        MessageRenderer["Message Renderer"]
    end

    subgraph "Backend (Express)"
        APILayer["API Layer"]
        ChatProcessor["chatReplyProcess()"]
        ProxyManager["setupProxy()"]
    end

    subgraph "External Services"
        OpenAIAPI["Official OpenAI API"]
        UnofficialProxy["Unofficial Proxy API"]
    end

    Frontend <-->|"HTTP Requests"| APILayer
    APILayer --> ChatProcessor
    ChatProcessor --> ProxyManager
    ProxyManager -->|"API Calls"| OpenAIAPI
    ProxyManager -->|"API Calls"| UnofficialProxy

    %% Relationships between frontend components
    Frontend --> ChatView
    Frontend --> PromptStore
    Frontend --> Settings
    ChatView --> MessageRenderer
```

This diagram illustrates the high-level architecture of the ChatGPT Web application. The system consists of a Vue.js frontend and an Express backend. The frontend provides the user interface for interacting with ChatGPT, while the backend handles API requests, processes chat messages, and communicates with either the official OpenAI API or an unofficial proxy API.

Sources: [README.md:41-65](), [service/src/chatgpt/index.ts:32-103]()

## Dual API Model

### API Implementation Methods

```mermaid
graph TD
    subgraph "API Models (index.ts)"
        ChatGPTAPI["ChatGPTAPI class"]
        ChatGPTUnofficialProxyAPI["ChatGPTUnofficialProxyAPI class"]
    end

    subgraph "Configuration"
        OPENAI_API_KEY["OPENAI_API_KEY"]
        OPENAI_ACCESS_TOKEN["OPENAI_ACCESS_TOKEN"]
        OPENAI_API_BASE_URL["OPENAI_API_BASE_URL"]
        OPENAI_API_MODEL["OPENAI_API_MODEL"]
        API_REVERSE_PROXY["API_REVERSE_PROXY"]
    end

    subgraph "External Services"
        OfficialAPI["Official OpenAI API"]
        ReverseProxy["Reverse Proxy"]
    end

    OPENAI_API_KEY --> ChatGPTAPI
    OPENAI_API_BASE_URL --> ChatGPTAPI
    OPENAI_API_MODEL --> ChatGPTAPI
    ChatGPTAPI --> OfficialAPI

    OPENAI_ACCESS_TOKEN --> ChatGPTUnofficialProxyAPI
    API_REVERSE_PROXY --> ChatGPTUnofficialProxyAPI
    ChatGPTUnofficialProxyAPI --> ReverseProxy
    
    subgraph "API Selection Logic"
        API["let api: ChatGPTAPI | ChatGPTUnofficialProxyAPI"]
        Selection["Line 40-102: If OPENAI_API_KEY exists, use ChatGPTAPI, else use ChatGPTUnofficialProxyAPI"]
    end
    
    Selection --> API
    API --> ChatGPTAPI
    API --> ChatGPTUnofficialProxyAPI
```

This diagram illustrates the dual API model implementation in the codebase. The system provides two methods to access ChatGPT:

1. **ChatGPTAPI**: Uses the official OpenAI API with an API key (`OPENAI_API_KEY`). This method is more reliable but requires payment.
2. **ChatGPTUnofficialProxyAPI**: Uses a reverse proxy with an access token (`OPENAI_ACCESS_TOKEN`). This method is free but less reliable.

The implementation in `chatgpt/index.ts` dynamically selects which API to use based on the environment variables provided. If both `OPENAI_API_KEY` and `OPENAI_ACCESS_TOKEN` are provided, ChatGPTAPI takes precedence.

Sources: [README.md:41-65](), [service/src/chatgpt/index.ts:32-103]()

## Data Flow

### Chat Message Processing Flow

```mermaid
sequenceDiagram
    participant User
    participant ChatView as "Chat View Component"
    participant ChatStore as "Chat Store (Pinia)"
    participant APIClient as "API Client"
    participant Backend as "Backend Service"
    participant ChatProcessor as "chatReplyProcess()"
    participant API as "ChatGPTAPI or ChatGPTUnofficialProxyAPI"
    participant GPTService as "OpenAI or Proxy Service"

    User->>ChatView: Enter message
    ChatView->>ChatStore: Add user message
    ChatView->>APIClient: Send fetchChatAPIProcess request
    
    APIClient->>Backend: POST /chat-process
    
    alt Uses Authentication
        Backend->>Backend: Verify AUTH_SECRET_KEY
    end
    
    alt Has rate limiting
        Backend->>Backend: Check MAX_REQUEST_PER_HOUR
    end
    
    Backend->>ChatProcessor: Call chatReplyProcess()
    ChatProcessor->>API: Call sendMessage() with options
    API->>GPTService: Make API request
    
    loop For each response chunk
        GPTService-->>API: Stream response
        API-->>ChatProcessor: Process with onProgress callback
        ChatProcessor-->>Backend: Format response
        Backend-->>APIClient: Stream JSON chunks
        APIClient-->>ChatView: Update with new content
        ChatView->>ChatStore: Update conversation
        ChatStore-->>ChatView: Refresh UI
    end
    
    ChatView-->>User: Display complete response
```

This sequence diagram illustrates the flow of data during a chat interaction. The key points of this process are:

1. User input is captured by the Vue frontend
2. The backend processes the request through `chatReplyProcess()`
3. The appropriate API (official or unofficial) is called
4. Responses are streamed back in chunks for real-time display
5. The conversation state is maintained in the Pinia store

The streaming response mechanism allows for a typewriter-like effect where the user sees the response being generated in real-time.

Sources: [service/src/chatgpt/index.ts:105-139]()

## Component Architecture

### Frontend Component Relationships

```mermaid
graph LR
    subgraph "Vue Components"
        ChatView["ChatView Component"]
        MessageComponent["Message Component"]
        TextComponent["Text Renderer Component"]
        PromptStoreComponent["Prompt Store Component"]
        SettingsComponent["Settings Component"]
        HeaderComponent["Header Component"]
    end
    
    subgraph "Pinia Stores"
        ChatStore["Chat Store"]
        PromptStore["Prompt Store"]
        UserStore["User Store"]
        AppStore["App Store"]
        SettingStore["Setting Store"]
        AuthStore["Auth Store"]
    end
    
    subgraph "Local Storage"
        ChatHistory["Chat History"]
        Prompts["Prompt Templates"]
        UserInfo["User Information"]
        AppSettings["App Settings"]
        AISettings["AI Settings"]
    end
    
    ChatView -->|"Uses"| ChatStore
    ChatView -->|"Uses"| PromptStore
    MessageComponent -->|"Uses"| TextComponent
    SettingsComponent -->|"Uses"| UserStore
    SettingsComponent -->|"Uses"| AppStore
    SettingsComponent -->|"Uses"| SettingStore
    PromptStoreComponent -->|"Uses"| PromptStore
    HeaderComponent -->|"Uses"| AppStore
    
    ChatStore <-->|"Persists"| ChatHistory
    PromptStore <-->|"Persists"| Prompts
    UserStore <-->|"Persists"| UserInfo
    AppStore <-->|"Persists"| AppSettings
    SettingStore <-->|"Persists"| AISettings
    AppStore -->|"Authenticates with"| AuthStore
```

This diagram illustrates the relationships between Vue components and Pinia stores in the application. Components interact with stores for state management, and stores persist data to local storage for preservation across sessions. This architecture follows the Vue 3 composition API pattern with Pinia for state management.

Sources: [README.md:72-88]()

### Backend Service Architecture

```mermaid
graph TD
    subgraph "Backend Service (service/src/chatgpt/index.ts)"
        APIEndpoints["API Endpoints"]
        chatReplyProcess["chatReplyProcess() - Line 105"]
        chatConfig["chatConfig() - Line 191"]
        fetchUsage["fetchUsage() - Line 141"]
        setupProxy["setupProxy() - Line 204"]
        currentModel["currentModel() - Line 232"]
    end
    
    subgraph "API Models"
        API["api variable - Line 35"]
        apiModel["apiModel variable - Line 29"]
        ChatGPTAPI["ChatGPTAPI implementation - Line 87"]
        ChatGPTUnofficialProxyAPI["ChatGPTUnofficialProxyAPI implementation - Line 100"]
    end
    
    subgraph "Proxy Configuration"
        SocksProxy["Socks Proxy - Line 206"]
        HttpsProxy["HTTPS Proxy - Line 216"]
        NoProxy["Direct Fetch - Line 226"]
    end
    
    APIEndpoints -->|"Calls"| chatReplyProcess
    APIEndpoints -->|"Calls"| chatConfig
    
    chatReplyProcess -->|"Uses"| API
    chatConfig -->|"Calls"| fetchUsage
    chatConfig -->|"Calls"| currentModel
    
    setupProxy -->|"Configures"| SocksProxy
    setupProxy -->|"Configures"| HttpsProxy
    setupProxy -->|"Configures"| NoProxy
    
    API -->|"Points to"| ChatGPTAPI
    API -->|"Points to"| ChatGPTUnofficialProxyAPI
    ChatGPTAPI -->|"Uses"| setupProxy
    ChatGPTUnofficialProxyAPI -->|"Uses"| setupProxy
    
    apiModel -->|"Tracks"| ChatGPTAPI
    apiModel -->|"Tracks"| ChatGPTUnofficialProxyAPI
```

This diagram shows the structure of the backend service implemented in `service/src/chatgpt/index.ts`. The service provides key functions:

- `chatReplyProcess()`: Processes chat requests and calls the appropriate API
- `chatConfig()`: Provides configuration information to the frontend
- `fetchUsage()`: Fetches API usage information
- `setupProxy()`: Configures proxies for API access (Socks, HTTPS, or direct)
- `currentModel()`: Returns the current API model in use

The backend dynamically selects between the two API implementations and handles proxy configuration based on environment variables.

Sources: [service/src/chatgpt/index.ts]()

## Configuration System

### Environment Variables and Configuration Flow

```mermaid
graph TD
    subgraph "Configuration Sources"
        EnvFiles[".env Files"]
        DockerCompose["docker-compose.yml"]
        K8sConfig["kubernetes/deploy.yaml"]
    end
    
    subgraph "Backend Configuration"
        APIKey["OPENAI_API_KEY"]
        AccessToken["OPENAI_ACCESS_TOKEN"]
        APIModel["OPENAI_API_MODEL"]
        APIBaseURL["OPENAI_API_BASE_URL"]
        ReverseProxy["API_REVERSE_PROXY"]
        AuthKey["AUTH_SECRET_KEY"]
        Timeout["TIMEOUT_MS"]
        RateLimit["MAX_REQUEST_PER_HOUR"]
        ProxySettings["Proxy Settings (SOCKS/HTTPS)"]
    end
    
    subgraph "Frontend Configuration"
        APIURL["VITE_GLOB_API_URL"]
        BaseURL["VITE_APP_API_BASE_URL"]
        LongReply["VITE_GLOB_OPEN_LONG_REPLY"]
        PWA["VITE_GLOB_APP_PWA"]
    end
    
    subgraph "Runtime Configuration"
        ApiMode["APIModel (ChatGPTAPI/ChatGPTUnofficialProxyAPI)"]
        AccessControls["Authentication & Rate Limiting"]
        ProxyConfig["Network Proxy Configuration"]
        TimeoutConfig["Request Timeout Settings"]
    end
    
    EnvFiles -->|"Provides"| Backend Configuration
    EnvFiles -->|"Provides"| Frontend Configuration
    DockerCompose -->|"Overrides"| Backend Configuration
    K8sConfig -->|"Overrides"| Backend Configuration
    
    APIKey -->|"Enables"| ChatGPTAPIMode["ChatGPTAPI Mode"]
    AccessToken -->|"Enables"| UnofficialProxyMode["ChatGPTUnofficialProxyAPI Mode"]
    
    APIKey --> ApiMode
    AccessToken --> ApiMode
    APIModel --> ApiMode
    APIBaseURL --> ApiMode
    ReverseProxy --> ApiMode
    
    AuthKey --> AccessControls
    RateLimit --> AccessControls
    
    ProxySettings --> ProxyConfig
    
    Timeout --> TimeoutConfig
```

This diagram illustrates the configuration system of the application, showing how environment variables from different sources configure both the frontend and backend components. Key aspects include:

- Configuration sources: `.env` files, Docker Compose, and Kubernetes configs
- Backend API selection: Based on presence of `OPENAI_API_KEY` or `OPENAI_ACCESS_TOKEN`
- Security settings: Authentication and rate limiting
- Network configuration: Proxy settings and timeouts

The configuration determines which API mode is used at runtime and how the application connects to external services.

Sources: [README.md:154-174](), [service/src/chatgpt/index.ts:26-31](), [service/src/chatgpt/index.ts:204-230]()

## Deployment Options

### Deployment Architectures

```mermaid
graph TD
    subgraph "Source Code"
        Frontend["Frontend Code"]
        Backend["Backend Code"]
    end
    
    subgraph "Build Process"
        FrontendBuild["pnpm build (Frontend)"]
        BackendBuild["pnpm build (Backend)"]
    end
    
    subgraph "Deployment Options"
        Docker["Docker Container"]
        Kubernetes["Kubernetes Deployment"]
        Manual["Manual Deployment"]
        Railway["Railway Platform"]
        Sealos["Sealos Platform"]
    end

    Frontend -->|"Builds with"| FrontendBuild
    Backend -->|"Builds with"| BackendBuild
    
    FrontendBuild -->|"Packaged into"| Docker
    BackendBuild -->|"Packaged into"| Docker
    
    Docker -->|"Deployed to"| Kubernetes
    Docker -->|"Deployed to"| Railway
    Docker -->|"Deployed to"| Sealos
    
    FrontendBuild -->|"Copied to web server"| Manual
    BackendBuild -->|"Run with Node.js"| Manual
    
    subgraph "Configuration for Each Deployment"
        DockerEnv["Docker Environment Variables"]
        K8sConfig["Kubernetes Manifests"]
        RailwayEnv["Railway Environment"]
        ManualEnv[".env Files"]
    end
    
    Docker -->|"Configured with"| DockerEnv
    Kubernetes -->|"Configured with"| K8sConfig
    Railway -->|"Configured with"| RailwayEnv
    Manual -->|"Configured with"| ManualEnv
```

This diagram illustrates the various deployment options for the ChatGPT Web application. The system provides flexibility in how it can be deployed:

1. **Docker Container**: Built using `docker build` or pulled from Docker Hub (`chenzhaoyu94/chatgpt-web`)
2. **Kubernetes**: Deployed using the provided Kubernetes manifests in the repository
3. **Railway**: One-click deployment to the Railway platform
4. **Sealos**: One-click deployment to the Sealos platform
5. **Manual Deployment**: Building the frontend and backend separately and deploying to a web server

Each deployment method requires proper configuration of environment variables to connect to the OpenAI API or unofficial proxy.

Sources: [README.md:178-313]()

## Internationalization System

### Language Support Structure

```mermaid
graph LR
    subgraph "I18n Configuration"
        I18nSetup["i18n Configuration"]
        LanguageSwitch["Language Switching Logic"]
    end
    
    subgraph "Language Files"
        EnUS["en-US.ts"]
        ZhCN["zh-CN.ts"]
        ZhTW["zh-TW.ts"]
        EsES["es-ES.ts"]
        KoKR["ko-KR.ts"]
        RuRU["ru-RU.ts"]
    end
    
    subgraph "Translation Categories"
        Common["Common UI Elements"]
        Chat["Chat Messages"]
        Settings["Settings"]
        Store["Prompt Store"]
    end
    
    subgraph "Usage in Components"
        Templates["Vue Templates with $t()"]
        CodeLocalization["JavaScript with t()"]
    end
    
    I18nSetup -->|"Loads"| Language Files
    LanguageSwitch -->|"Changes"| I18nSetup
    
    Language Files -->|"Organized into"| Translation Categories
    
    AppStore["App Store"] -->|"Controls"| LanguageSwitch
    
    I18nSetup -->|"Provides translations to"| Templates
    I18nSetup -->|"Provides translations to"| CodeLocalization
```

This diagram illustrates the internationalization system of the application, which supports multiple languages including English, Chinese (Simplified and Traditional), Spanish, Korean, and Russian. The translation files are organized by categories for different parts of the UI, and the language setting is stored and managed through the App Store. The system uses Vue's i18n capabilities to enable seamless language switching without requiring page reloads.

Sources: [README.md:86]()

## Chat Processing Implementation Detail

### Chat Message Processing Implementation

```mermaid
graph TD
    subgraph "Chat Processing Logic"
        chatReplyProcess["chatReplyProcess() Function"]
        options["SendMessageOptions"]
        response["API Response"]
    end
    
    subgraph "Request Options"
        systemMessage["System Message"]
        parentMessageId["Parent Message ID"]
        temperature["Temperature"]
        top_p["Top P"]
        timeoutMs["Timeout MS"]
    end
    
    subgraph "Error Handling"
        ErrorCodes["Error Code Mapping"]
        ErrorResponse["Error Response"]
    end
    
    subgraph "API Classes"
        SendMessage["api.sendMessage()"]
        OnProgress["onProgress Callback"]
    end
    
    chatReplyProcess -->|"Creates"| options
    systemMessage -->|"Added to"| options
    parentMessageId -->|"Added to"| options
    temperature -->|"Added to"| options
    top_p -->|"Added to"| options
    timeoutMs -->|"Added to"| options
    
    options -->|"Passed to"| SendMessage
    SendMessage -->|"Calls"| OnProgress
    SendMessage -->|"Returns"| response
    
    chatReplyProcess -->|"Catches"| ErrorCodes
    ErrorCodes -->|"Maps to"| ErrorResponse
    
    OnProgress -->|"Updates UI with"| StreamedContent["Streamed Content"]
```

This diagram details the implementation of the `chatReplyProcess` function in `service/src/chatgpt/index.ts`, which is the core function for processing chat messages. Key implementation details include:

1. Creating appropriate options based on the API model in use
2. Setting system message, parent message ID, and generation parameters 
3. Calling the API's `sendMessage()` method with these options
4. Using the `onProgress` callback to stream partial responses back to the client
5. Handling errors with appropriate error messages based on status codes

The function dynamically adapts its behavior based on which API model is being used (ChatGPTAPI or ChatGPTUnofficialProxyAPI).

Sources: [service/src/chatgpt/index.ts:105-139]()

## Proxy Configuration Implementation

### Network Proxy Setup Flow

```mermaid
graph TD
    subgraph "Proxy Configuration (setupProxy function)"
        setupProxy["setupProxy() - Line 204"]
        CheckSocks["Check for SOCKS_PROXY_HOST & SOCKS_PROXY_PORT"]
        CheckHTTPS["Check for HTTPS_PROXY or ALL_PROXY"]
        DefaultFetch["Setup default fetch"]
    end
    
    subgraph "Proxy Types"
        SocksAgent["SocksProxyAgent"]
        HttpsAgent["HttpsProxyAgent"]
        DirectFetch["Direct fetch"]
    end
    
    subgraph "Environment Variables"
        SOCKS_HOST["SOCKS_PROXY_HOST"]
        SOCKS_PORT["SOCKS_PROXY_PORT"] 
        SOCKS_USER["SOCKS_PROXY_USERNAME"]
        SOCKS_PASS["SOCKS_PROXY_PASSWORD"]
        HTTPS_PROXY["HTTPS_PROXY"]
        ALL_PROXY["ALL_PROXY"]
    end
    
    setupProxy -->|"First checks"| CheckSocks
    CheckSocks -->|"If both exist"| SocksAgent
    CheckSocks -->|"If not both exist"| CheckHTTPS
    
    CheckHTTPS -->|"If either exists"| HttpsAgent
    CheckHTTPS -->|"If neither exists"| DefaultFetch
    
    DefaultFetch -->|"Uses"| DirectFetch
    
    SOCKS_HOST -->|"Configures"| SocksAgent
    SOCKS_PORT -->|"Configures"| SocksAgent
    SOCKS_USER -->|"Configures"| SocksAgent
    SOCKS_PASS -->|"Configures"| SocksAgent
    
    HTTPS_PROXY -->|"Configures"| HttpsAgent
    ALL_PROXY -->|"Configures"| HttpsAgent
    
    SocksAgent -->|"Creates custom"| FetchWithSocks["fetch with SOCKS proxy"]
    HttpsAgent -->|"Creates custom"| FetchWithHTTPS["fetch with HTTPS proxy"]
    DirectFetch -->|"Creates"| FetchDirect["direct fetch"]
    
    subgraph "Result"
        options["options.fetch function"]
    end
    
    FetchWithSocks -->|"Assigned to"| options
    FetchWithHTTPS -->|"Assigned to"| options
    FetchDirect -->|"Assigned to"| options
```

This diagram illustrates how the `setupProxy()` function in `service/src/chatgpt/index.ts` configures network proxies. The function implements a priority-based approach:

1. First checks for SOCKS proxy configuration (host and port)
2. If SOCKS is not configured, checks for HTTPS or ALL_PROXY environment variables
3. If neither is configured, sets up direct fetch without proxy
4. Assigns the appropriate fetch implementation to the options object

This proxy configuration is used by both API implementations (ChatGPTAPI and ChatGPTUnofficialProxyAPI) to route requests through proxies when needed, which is particularly useful for users in regions where direct access to OpenAI services is restricted.

Sources: [service/src/chatgpt/index.ts:204-230](), [README.md:171-174]()
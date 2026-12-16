<!-- source: DeepWiki mcp.deepwiki.com · repo Chanzhaoyu/chatgpt-web · page 2 System Architecture · fetched 2026-11-19 -->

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


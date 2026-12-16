<!-- source: DeepWiki mcp.deepwiki.com · repo Chanzhaoyu/chatgpt-web · page 7 Development Guide · fetched 2026-11-19 -->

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


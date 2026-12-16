<!-- source: DeepWiki mcp.deepwiki.com · repo ChatGPTNextWeb/NextChat · page 1 Overview · fetched 2026-11-19 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [README_CN.md](README_CN.md)
- [README_JA.md](README_JA.md)
- [README_KO.md](README_KO.md)
- [app/api/[provider]/[...path]/route.ts](app/api/[provider]/[...path]/route.ts)
- [app/api/auth.ts](app/api/auth.ts)
- [app/client/api.ts](app/client/api.ts)
- [app/config/server.ts](app/config/server.ts)
- [app/constant.ts](app/constant.ts)
- [app/layout.tsx](app/layout.tsx)
- [app/page.tsx](app/page.tsx)
- [app/store/access.ts](app/store/access.ts)
- [package.json](package.json)
- [yarn.lock](yarn.lock)

</details>



NextChat is a cross-platform AI chat client built on Next.js 14 that provides a unified interface for interacting with multiple Large Language Model (LLM) providers. The system implements a privacy-first architecture where chat data is stored locally (browser `IndexedDB` and `localStorage`) with optional cloud synchronization via WebDAV or UpStash Redis.

The application supports multiple deployment targets: web (Vercel/Zeabur), containerized (Docker), and native desktop applications via Tauri for Windows, macOS, and Linux.

## System Purpose and Design Philosophy

NextChat serves as a universal client for LLM services with the following design principles:

*   **Privacy-First Architecture**: All user data (chat sessions, configuration, masks, prompts) is stored locally. The application never sends user data to NextChat servers. [README.md:85-85]()
*   **Provider Abstraction**: The `ClientApi` factory pattern in [app/client/api.ts:136-183]() provides a unified `LLMApi` interface that abstracts provider-specific implementations. This enables seamless switching between OpenAI, Anthropic, Google, and 10+ other providers.
*   **Flexible Deployment**: The system supports multiple build modes (`standalone`, `export`, desktop app) configured via the `BUILD_MODE` and `BUILD_APP` environment variables. [package.json:9-15]()
*   **Extensibility**: Support for Model Context Protocol (MCP) enables external tool calling and plugin integration. [README.md:54-58]()

## System Architecture: Deployment to Runtime

The following diagram illustrates the flow from deployment targets through the application layers to external services.

```mermaid
graph TB
    subgraph "Deployment Targets"
        VERCEL["Vercel<br/>next build"]
        DOCKER["Docker<br/>yidadaa/chatgpt-next-web"]
        DESKTOP["Desktop<br/>Tauri (src-tauri/)"]
        EXPORT["Static Export<br/>BUILD_MODE=export"]
    end
    
    subgraph "Next.js Application (app/)"
        LAYOUT["layout.tsx<br/>RootLayout"]
        PAGE["page.tsx<br/>App"]
        HOME["components/home.tsx<br/>Home"]
        ROUTER["HashRouter<br/>react-router-dom"]
    end
    
    subgraph "Main Routes (app/constant.ts)"
        CHAT["Path.Chat<br/>/chat"]
        SETTINGS["Path.Settings<br/>/settings"]
        MASKS["Path.Masks<br/>/masks"]
        NEWCHAT["Path.NewChat<br/>/new-chat"]
    end
    
    subgraph "State Layer (app/store/)"
        CHATSTORE["chat.ts<br/>useChatStore"]
        CONFIGSTORE["config.ts<br/>useAppConfig"]
        ACCESSSTORE["access.ts<br/>useAccessStore"]
        MASKSTORE["mask.ts<br/>useMaskStore"]
    end
    
    subgraph "API Layer (app/client/)"
        CLIENTAPI["api.ts<br/>ClientApi Class"]
        LLMAPI["api.ts<br/>LLMApi abstract class"]
        OPENAIAPI["platforms/openai.ts<br/>ChatGPTApi"]
        GOOGLEAPI["platforms/google.ts<br/>GeminiProApi"]
    end
    
    subgraph "Server Proxy (app/api/)"
        APIPROXY["[provider]/[...path]/route.ts"]
        AUTH["auth.ts<br/>auth()"]
    end
    
    VERCEL --> LAYOUT
    DOCKER --> LAYOUT
    DESKTOP --> LAYOUT
    EXPORT --> LAYOUT
    
    LAYOUT --> PAGE
    PAGE --> HOME
    HOME --> ROUTER
    
    ROUTER --> CHAT
    ROUTER --> SETTINGS
    ROUTER --> MASKS
    ROUTER --> NEWCHAT
    
    CHAT --> CHATSTORE
    SETTINGS --> ACCESSSTORE
    
    CHATSTORE --> CLIENTAPI
    CLIENTAPI --> LLMAPI
    LLMAPI --> OPENAIAPI
    LLMAPI --> GOOGLEAPI
    
    OPENAIAPI --> APIPROXY
    APIPROXY --> AUTH
```
Sources: [app/layout.tsx:30-72](), [app/page.tsx:7-18](), [app/constant.ts:44-57](), [app/client/api.ts:136-183](), [app/api/auth.ts:27-129]()

## Core Components and Data Flow

NextChat's logic is partitioned between a persistent state layer and a provider-agnostic API layer.

### Chat Lifecycle: User Input to LLM Response

The application handles the assembly of conversation context, including system prompts and memory, before dispatching to the selected provider.

```mermaid
graph TB
    USER["User Input<br/>components/chat.tsx"]
    
    subgraph "State Management (app/store/)"
        CHATSTORE_STATE["useChatStore"]
        GETMESSAGES["getMessagesWithMemory()"]
    end
    
    subgraph "API Layer (app/client/)"
        CLIENT_INIT["new ClientApi(provider)"]
        LLM_CHAT["LLMApi.chat()"]
    end
    
    subgraph "Server Side (app/api/)"
        AUTH_FUNC["auth(req, provider)"]
        SERVER_CONFIG["getServerSideConfig()"]
        PROXY["Route Handler"]
    end
    
    USER --> CHATSTORE_STATE
    CHATSTORE_STATE --> GETMESSAGES
    GETMESSAGES --> CLIENT_INIT
    CLIENT_INIT --> LLM_CHAT
    LLM_CHAT --> PROXY
    PROXY --> AUTH_FUNC
    AUTH_FUNC --> SERVER_CONFIG
```
Sources: [app/client/api.ts:136-183](), [app/api/auth.ts:27-129](), [app/config/server.ts:132-183]()

### Storage Architecture

| Store | Key | Persistence | Purpose |
| :--- | :--- | :--- | :--- |
| `useChatStore` | `StoreKey.Chat` | IndexedDB | Chat sessions, messages, and history |
| `useAppConfig` | `StoreKey.Config` | localStorage | UI preferences, model parameters |
| `useAccessStore` | `StoreKey.Access` | localStorage | API keys, server configuration, access codes |
| `useMaskStore` | `StoreKey.Mask` | localStorage | Role templates (Masks) |

Sources: [app/constant.ts:90-101](), [app/store/access.ts:156-164]()

## Deployment Methods

NextChat supports various deployment strategies, primarily managed through environment variables and build-time flags.

| Method | Build Target | Key Command |
| :--- | :--- | :--- |
| **Vercel** | Standalone | `next build` [package.json:9-9]() |
| **Static** | Export | `BUILD_MODE=export next build` [package.json:12-12]() |
| **Desktop** | Tauri App | `yarn tauri build` [package.json:15-15]() |

### Configuration Exposure
Configuration is managed across two layers:
1.  **Server-side**: [app/config/server.ts]() - `getServerSideConfig()` reads sensitive environment variables (e.g., `OPENAI_API_KEY`, `CODE`). [app/config/server.ts:132-183]()
2.  **Client-side**: [app/config/client.ts]() - `getClientConfig()` provides safe runtime settings.
3.  **Authentication**: The `auth` function in [app/api/auth.ts]() validates user access codes against the hashed `CODE` environment variable and injects system API keys if necessary. [app/api/auth.ts:27-129]()

## LLM Provider Integration

NextChat supports 13+ LLM providers. Each implementation follows the `LLMApi` abstract class.

| Provider | Enum (`ServiceProvider`) | Implementation |
| :--- | :--- | :--- |
| **OpenAI** | `OpenAI` | `ChatGPTApi` |
| **Google** | `Google` | `GeminiProApi` |
| **Anthropic** | `Anthropic` | `ClaudeApi` |
| **DeepSeek** | `DeepSeek` | `DeepSeekApi` |
| **Baidu** | `Baidu` | `ErnieApi` |

Sources: [app/constant.ts:120-137](), [app/client/api.ts:136-183]()

### Provider Request Routing
Requests from the client are routed to provider-specific endpoints defined in `ApiPath`.
*   OpenAI: `/api/openai` [app/constant.ts:62-62]()
*   Anthropic: `/api/anthropic` [app/constant.ts:63-63]()
*   Google: `/api/google` [app/constant.ts:64-64]()

These routes are handled by the dynamic proxy at `app/api/[provider]/[...path]/route.ts`, which applies server-side authentication and headers. [app/api/auth.ts:107-121]()

---


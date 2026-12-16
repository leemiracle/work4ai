# Page: Overview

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

# Page: Getting Started

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.env.template](.env.template)
- [.eslintignore](.eslintignore)
- [Dockerfile](Dockerfile)
- [README.md](README.md)
- [README_CN.md](README_CN.md)
- [README_JA.md](README_JA.md)
- [README_KO.md](README_KO.md)
- [app/mcp/logger.ts](app/mcp/logger.ts)
- [app/mcp/mcp_config.default.json](app/mcp/mcp_config.default.json)
- [docker-compose.yml](docker-compose.yml)

</details>



This page provides an overview of deploying NextChat and establishing initial configuration. NextChat is a Next.js application that can be deployed through multiple methods: cloud platforms (Vercel, Zeabur), containerization (Docker), local development, and desktop packaging (Tauri).

For detailed deployment procedures, see [Installation & Deployment](#2.1). For comprehensive environment variable configuration, see [Environment Configuration](#2.2). For application architecture, see [Core Architecture](#3).

## Deployment Methods Overview

NextChat supports five primary deployment approaches, each suited for different use cases:

**Deployment Options and Their Build Targets**

```mermaid
flowchart TD
    subgraph "Deployment Methods"
        VERCEL["Vercel One-Click<br/>'README.md:82'"]
        ZEABUR["Zeabur Template<br/>'README.md:32'"]
        DOCKER["Docker Container<br/>'Dockerfile'"]
        SHELL["Shell Script<br/>'README.md'"]
        DESKTOP["Desktop App<br/>'Tauri'"]
    end
    
    subgraph "Build Scripts (package.json)"
        DEV["yarn dev<br/>'next dev'"]
        BUILD["yarn build<br/>'next build'"]
        EXPORT["yarn export<br/>'BUILD_MODE=export'"]
        APP_BUILD["yarn app:build<br/>'tauri build'"]
    end
    
    subgraph "Runtime Environments"
        NEXTJS_SERVER["Next.js Server<br/>Port 3000"]
        STATIC_FILES["Static HTML/JS"]
        DESKTOP_APP["Native Desktop"]
    end
    
    VERCEL --> BUILD
    ZEABUR --> BUILD
    DOCKER --> BUILD
    SHELL --> BUILD
    DESKTOP --> APP_BUILD
    
    DEV --> NEXTJS_SERVER
    BUILD --> NEXTJS_SERVER
    EXPORT --> STATIC_FILES
    APP_BUILD --> DESKTOP_APP
```

Sources: [README.md:32](), [README.md:82-83](), [Dockerfile:1-69](), [README.md:106]()

### One-Click Cloud Deployment

Vercel and Zeabur provide one-click deployment workflows that automatically handle repository setup and build configuration.

**Vercel Deployment Flow**

```mermaid
sequenceDiagram
    participant User
    participant Vercel
    participant GitHub
    participant "NextChat Server" as NextChat
    
    User->>Vercel: "Click Deploy Button<br/>README_CN.md:45"
    Vercel->>GitHub: "Clone Repository"
    GitHub-->>Vercel: "Repository Created"
    User->>Vercel: "Set Environment Variables<br/>OPENAI_API_KEY, CODE"
    Vercel->>NextChat: "yarn build"
    NextChat->>NextChat: "Generate .next/standalone<br/>Dockerfile:40"
    Vercel->>User: "Deployment URL"
    User->>NextChat: "Access Application<br/>Port 3000"
```

The deployment process creates a self-contained Node.js application. Environment variables are injected at build time and runtime through the platform interface.

Sources: [README_CN.md:41-47](), [Dockerfile:40-42](), [README_CN.md:94-107]()

## Environment Configuration Overview

NextChat uses environment variables to configure API keys, access control, model availability, and feature flags.

**Environment Variable Processing Architecture**

```mermaid
flowchart TD
    subgraph "Configuration Sources"
        VERCEL_ENV["Vercel Environment<br/>Variables Panel"]
        ENV_LOCAL[".env.local<br/>Local Development"]
        DOCKER_ENV["Docker -e Flags<br/>'docker-compose.yml'"]
    end
    
    subgraph "Server Configuration"
        ENV_TEMPLATE[".env.template<br/>Reference"]
        NEXT_SERVER["Next.js Server<br/>'server.js'"]
    end
    
    subgraph "Application State"
        ACCESS_STORE["useAccessStore<br/>API Keys & Auth"]
        APP_CONFIG["useAppConfig<br/>UI Settings"]
    end
    
    VERCEL_ENV --> NEXT_SERVER
    ENV_LOCAL --> NEXT_SERVER
    DOCKER_ENV --> NEXT_SERVER
    ENV_TEMPLATE -.-> NEXT_SERVER
    
    NEXT_SERVER --> ACCESS_STORE
    NEXT_SERVER --> APP_CONFIG
```

### Essential Environment Variables

| Variable | Required | Purpose | Source |
|----------|----------|---------|--------|
| `OPENAI_API_KEY` | Yes | Primary OpenAI API access | [.env.template:2]() |
| `CODE` | Recommended | Access password (comma-separated) | [.env.template:8]() |
| `BASE_URL` | No | OpenAI API proxy endpoint | [.env.template:31]() |
| `CUSTOM_MODELS` | No | Model list customization (+/-/=) | [.env.template:60]() |
| `ENABLE_MCP` | No | Enable Model Context Protocol | [.env.template:16]() |

For comprehensive environment variable documentation, see [Environment Configuration](#2.2).

Sources: [.env.template:1-90](), [README_CN.md:94-278](), [docker-compose.yml:9-19]()

## Local Development Setup

Local development requires Node.js 18+ and yarn. The development server runs with hot module replacement via Next.js.

**Quick Start Commands**

```bash
# Clone and install
git clone https://github.com/ChatGPTNextWeb/NextChat
cd NextChat
yarn install

# Configure environment
cp .env.template .env.local
# Edit .env.local with your keys

# Start development server
yarn dev
```

The development environment supports various providers including OpenAI, Anthropic, Google Gemini, and DeepSeek via specific environment variables.

Sources: [README.md:13-14](), [Dockerfile:1-13](), [.env.template:1-83]()

## Container Deployment

The Docker image `yidadaa/chatgpt-next-web` provides a multi-stage build process based on `node:18-alpine`.

**Docker Multi-Stage Build Process**

```mermaid
flowchart TD
    subgraph "Dockerfile Stages"
        BASE["base<br/>node:18-alpine"]
        DEPS["deps<br/>yarn install"]
        BUILDER["builder<br/>yarn build"]
        RUNNER["runner<br/>Production Image"]
    end
    
    subgraph "Runtime Components"
        PROXY["proxychains-ng<br/>Dockerfile:31"]
        MCP_CONF["mcp_config.json<br/>Dockerfile:45"]
        SERVER_JS["server.js<br/>Dockerfile:67"]
    end
    
    BASE --> DEPS
    DEPS --> BUILDER
    BUILDER --> RUNNER
    RUNNER --> PROXY
    RUNNER --> MCP_CONF
    RUNNER --> SERVER_JS
```

**Basic Container Deployment**

```bash
docker run -d -p 3000:3000 \
  -e OPENAI_API_KEY=sk-xxxx \
  -e CODE=your-password \
  yidadaa/chatgpt-next-web
```

The `docker-compose.yml` file defines profiles for standard and proxy-based deployments, mapping environment variables to the container runtime.

Sources: [Dockerfile:1-69](), [docker-compose.yml:1-39]()

## Desktop Application (Tauri)

The desktop application packages NextChat as a native application for Windows, macOS, and Linux.

- **Security**: Supports using Tauri fetch for LLM API calls to enhance security.
- **Platforms**: Compact clients (~5MB) available for major operating systems.
- **Build**: Uses Tauri to wrap the web application into a native shell.

For desktop app development and building, see [Desktop Application (Tauri)](#6).

Sources: [README.md:83](), [README.md:106](), [README.md:117]()

## Production Deployment Checklist

Before deploying NextChat to production:

1. **Security**: Set `CODE` to prevent unauthorized token consumption [[README_CN.md:106]()].
2. **Privacy**: Ensure `HIDE_USER_API_KEY=1` if you do not want users to use their own keys [[README_CN.md:214]()].
3. **Model Control**: Use `CUSTOM_MODELS` to filter available LLMs [[README_CN.md:236]()].
4. **MCP**: If using Model Context Protocol, set `ENABLE_MCP=true` before building [[README.md:56]()].
5. **Updates**: For Vercel deployments, enable "Upstream Sync" in GitHub Actions to stay current [[README_CN.md:68]()].

For comprehensive environment variable reference, see [Environment Configuration](#2.2).

Sources: [README_CN.md:80-278](), [README.md:54-58]()

## Next Steps

After successful deployment:

1. Access your NextChat instance through the provided URL.
2. Configure LLM providers (OpenAI, Gemini, Claude, etc.) in the settings panel.
3. Explore the **Mask System** for conversation templates.
4. Set up **Cloud Synchronization** via WebDAV or UpStash if cross-device sync is required.
5. If enabled, configure **MCP Servers** in the `mcp_config.json`.

Sources: [README.md:89-92](), [README_CN.md:228-234](), [app/mcp/mcp_config.default.json:1-3]()

---

# Page: Installation & Deployment

# Installation & Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.env.template](.env.template)
- [.eslintignore](.eslintignore)
- [Dockerfile](Dockerfile)
- [README.md](README.md)
- [README_CN.md](README_CN.md)
- [README_JA.md](README_JA.md)
- [README_KO.md](README_KO.md)
- [app/mcp/logger.ts](app/mcp/logger.ts)
- [app/mcp/mcp_config.default.json](app/mcp/mcp_config.default.json)
- [docker-compose.yml](docker-compose.yml)
- [docs/bt-cn.md](docs/bt-cn.md)
- [docs/cloudflare-pages-cn.md](docs/cloudflare-pages-cn.md)
- [docs/cloudflare-pages-en.md](docs/cloudflare-pages-en.md)
- [docs/cloudflare-pages-es.md](docs/cloudflare-pages-es.md)
- [docs/cloudflare-pages-ja.md](docs/cloudflare-pages-ja.md)
- [docs/cloudflare-pages-ko.md](docs/cloudflare-pages-ko.md)
- [docs/faq-en.md](docs/faq-en.md)
- [docs/images/bt/bt-install-1.jpeg](docs/images/bt/bt-install-1.jpeg)
- [docs/images/bt/bt-install-2.jpeg](docs/images/bt/bt-install-2.jpeg)
- [docs/images/bt/bt-install-3.jpeg](docs/images/bt/bt-install-3.jpeg)
- [docs/images/bt/bt-install-4.jpeg](docs/images/bt/bt-install-4.jpeg)
- [docs/images/bt/bt-install-5.jpeg](docs/images/bt/bt-install-5.jpeg)
- [docs/images/bt/bt-install-6.jpeg](docs/images/bt/bt-install-6.jpeg)
- [docs/images/enable-actions-sync.jpg](docs/images/enable-actions-sync.jpg)
- [docs/images/enable-actions.jpg](docs/images/enable-actions.jpg)
- [docs/images/vercel/vercel-create-1.jpg](docs/images/vercel/vercel-create-1.jpg)
- [docs/images/vercel/vercel-create-2.jpg](docs/images/vercel/vercel-create-2.jpg)
- [docs/images/vercel/vercel-create-3.jpg](docs/images/vercel/vercel-create-3.jpg)
- [docs/images/vercel/vercel-env-edit.jpg](docs/images/vercel/vercel-env-edit.jpg)
- [docs/images/vercel/vercel-redeploy.jpg](docs/images/vercel/vercel-redeploy.jpg)
- [docs/vercel-cn.md](docs/vercel-cn.md)
- [docs/vercel-ko.md](docs/vercel-ko.md)
- [scripts/setup.sh](scripts/setup.sh)
- [vercel.json](vercel.json)

</details>



This document covers all deployment methods for NextChat, including cloud platforms, containerized deployments, local installations, and desktop applications. It explains the build system, deployment scripts, and environment setup required for each deployment target.

For information about configuring environment variables after deployment, see **2.2 Environment Configuration**. For details about the application structure and build process, see **3.1 Application Structure & Build System**.

---

## Deployment Options Overview

NextChat supports multiple deployment strategies: managed cloud platforms for quick setup, containerized deployments for production environments, shell-based installations for traditional servers, and native desktop applications via Tauri.

### Deployment Architecture

```mermaid
graph TB
    subgraph "Cloud Deployment"
        Vercel["Vercel Platform<br/>One-Click Deploy"]
        Zeabur["Zeabur Platform<br/>One-Click Deploy"]
        Cloudflare["Cloudflare Pages<br/>nodejs_compat"]
    end
    
    subgraph "Container Deployment"
        DockerHub["Docker Hub<br/>yidadaa/chatgpt-next-web"]
        DockerRun["docker run<br/>Port 3000"]
        DockerCompose["docker-compose.yml<br/>Proxy/No-Proxy Profiles"]
    end
    
    subgraph "Local Deployment"
        ShellScript["setup.sh<br/>Automated Install"]
        ManualInstall["Manual Install<br/>yarn build && yarn start"]
    end
    
    subgraph "Desktop Application"
        TauriBuild["Tauri Build<br/>app:build script"]
        WindowsApp["Windows .exe"]
        MacOSApp["macOS .app"]
        LinuxApp["Linux AppImage"]
    end
    
    subgraph "NextChat Application"
        NextJS["Next.js Server<br/>Port 3000"]
        StaticExport["Static Export<br/>BUILD_MODE=export"]
    end
    
    Vercel --> NextJS
    Zeabur --> NextJS
    Cloudflare --> NextJS
    
    DockerHub --> DockerRun
    DockerRun --> NextJS
    DockerCompose --> DockerRun
    
    ShellScript --> NextJS
    ManualInstall --> NextJS
    
    TauriBuild --> StaticExport
    StaticExport --> WindowsApp
    StaticExport --> MacOSApp
    StaticExport --> LinuxApp
    
    style NextJS fill:#f9f9f9
    style StaticExport fill:#f9f9f9
```

**Sources:** [README.md:32-34](), [Dockerfile:1-68](), [docker-compose.yml:1-39](), [scripts/setup.sh:1-69]()

---

## System Requirements

| Component | Requirement |
|-----------|-------------|
| Node.js | >= 18 (Version 20 recommended for Cloudflare) |
| Docker | >= 20 (for container deployment) |
| Package Manager | yarn (recommended) |
| Operating System | Linux (Ubuntu/Debian/CentOS/Arch), Windows, macOS |

**Sources:** [Dockerfile:1-1](), [scripts/setup.sh:4-26](), [docs/cloudflare-pages-cn.md:22-25]()

---

## Cloud Platform Deployment

### Vercel One-Click Deployment

Vercel is the primary recommended platform for web deployment.

**Deployment Steps:**
1. Obtain an API Key from your provider (e.g., [OpenAI](https://platform.openai.com/account/api-keys)).
2. Click the "Deploy with Vercel" button in the [README.md:32]().
3. Configure environment variables in the Vercel dashboard:
   - `OPENAI_API_KEY`: Your API key.
   - `CODE`: Access password(s) [README_CN.md:86-90]().
4. Deploy. Vercel automatically handles the build using `next build`.

**Sources:** [README.md:82](), [README_CN.md:43-47](), [vercel.json:1-5]()

### Cloudflare Pages

Cloudflare Pages requires specific build commands and compatibility flags due to the edge environment.

**Configuration Requirements:**
- **Build Command:** `npx @cloudflare/next-on-pages --experimental-minify` [docs/cloudflare-pages-cn.md:14-17]()
- **Environment Variables:** `NODE_VERSION=20.1`, `NEXT_TELEMETRY_DISABLE=1` [docs/cloudflare-pages-cn.md:22-23]()
- **Compatibility Flags:** Must enable `nodejs_compat` for both Production and Preview [docs/cloudflare-pages-cn.md:39-40]()

**Sources:** [docs/cloudflare-pages-cn.md:1-42](), [docs/cloudflare-pages-ko.md:1-39]()

---

## Container Deployment (Docker)

Docker deployment provides environment isolation and is suitable for private servers.

### Dockerfile Implementation

The `Dockerfile` uses a multi-stage build:
1. `base`: Node 18 Alpine [Dockerfile:1]().
2. `deps`: Installs dependencies using `yarn` [Dockerfile:3-13]().
3. `builder`: Runs `yarn build` to generate the `.next` standalone output [Dockerfile:14-27]().
4. `runner`: Final image containing `server.js` and static assets [Dockerfile:28-43]().

### Docker Runtime Logic

The container entrypoint includes logic to handle `PROXY_URL` using `proxychains-ng` [Dockerfile:31-68]().

```mermaid
graph TD
    Start["CMD Entrypoint"]
    CheckProxy{"Is PROXY_URL set?"}
    
    Start --> CheckProxy
    CheckProxy -->|Yes| ConfigProxy["Generate /etc/proxychains.conf"]
    ConfigProxy --> RunProxy["proxychains -f conf node server.js"]
    
    CheckProxy -->|No| RunNode["node server.js"]
    
    style RunProxy fill:#f9f9f9
    style RunNode fill:#f9f9f9
```

**Sources:** [Dockerfile:49-68]()

### Docker Compose

The `docker-compose.yml` defines two profiles: `no-proxy` and `proxy` [docker-compose.yml:4-22]().

```yaml
services:
  chatgpt-next-web:
    image: yidadaa/chatgpt-next-web
    environment:
      - OPENAI_API_KEY=$OPENAI_API_KEY
      - CODE=$CODE
```

**Sources:** [docker-compose.yml:1-39]()

---

## Shell Script Deployment

The `scripts/setup.sh` provides an automated path for Linux and macOS.

**Execution Flow:**
1. **System Check:** Validates OS (Ubuntu, Debian, CentOS, Arch, or Darwin) [scripts/setup.sh:4-26]().
2. **Dependency Install:** Installs `nodejs`, `git`, and `yarn` via system package manager [scripts/setup.sh:29-54]().
3. **Setup:** Clones the repository and runs `yarn install` [scripts/setup.sh:57-59]().
4. **Interactive Config:** Prompts user for `OPENAI_API_KEY`, `CODE`, and `PORT` [scripts/setup.sh:62-64]().
5. **Execution:** Runs `yarn build` and `yarn start` [scripts/setup.sh:67-68]().

**Sources:** [scripts/setup.sh:1-69]()

---

## Local Development Setup

### Initialization

1. Clone the repository.
2. Copy `.env.template` to `.env.local` and fill in keys [README.md:386-393]().
3. Run `yarn install`.

### Development Workflow

NextChat uses `concurrently` to manage the development environment.

```bash
# package.json
"dev": "concurrently \"yarn mask:watch\" \"next dev\""
```

The `mask:watch` script ensures that prompt templates (masks) are updated in real-time while `next dev` serves the application [package.json:8]().

**Sources:** [package.json:1-10](), [README.md:397-403]()

---

## Desktop Application (Tauri)

The desktop version uses Tauri to wrap a static export of the Next.js app.

### Build Pipeline

```mermaid
graph LR
    NextBuild["next build"]
    StaticExport["next export (out/)"]
    TauriCli["tauri build"]
    Binary["Native Executable"]
    
    NextBuild --> StaticExport
    StaticExport --> TauriCli
    TauriCli --> Binary
```

**Key Commands:**
- `yarn app:dev`: Runs Tauri in development mode [package.json:15]().
- `yarn app:build`: Builds the production installers [package.json:16]().
- `BUILD_MODE=export`: Required environment variable to trigger static generation [package.json:12]().

**Sources:** [package.json:12-16](), [README.md:106](), [README.md:117-118]()

---

## Build Modes

NextChat supports three distinct build modes defined in `package.json`:

| Mode | Command | Output | Description |
|------|---------|--------|-------------|
| **Standalone** | `yarn build` | `.next/standalone` | Optimized for Node.js servers and Docker [Dockerfile:40](). |
| **Export** | `yarn export` | `out/` | Static HTML/JS/CSS for Tauri or static hosting [package.json:12](). |
| **App Build** | `yarn app:build` | `src-tauri/target` | Native desktop installers [package.json:16](). |

**Sources:** [package.json:9-16](), [Dockerfile:40-42]()

---

## Post-Deployment: Updates

### Upstream Sync

For users who fork the project on GitHub, the `Upstream Sync` Action can be enabled to keep the deployment updated automatically.

1. Go to the **Actions** tab of your fork.
2. Enable **Workflows**.
3. Enable **Upstream Sync**.

**Sources:** [README_CN.md:64-73](), [README_KO.md:150-162]()

---

# Page: Environment Configuration

# Environment Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.env.template](.env.template)
- [README.md](README.md)
- [README_CN.md](README_CN.md)
- [README_JA.md](README_JA.md)
- [README_KO.md](README_KO.md)
- [app/api/[provider]/[...path]/route.ts](app/api/[provider]/[...path]/route.ts)
- [app/api/auth.ts](app/api/auth.ts)
- [app/client/api.ts](app/client/api.ts)
- [app/config/build.ts](app/config/build.ts)
- [app/config/client.ts](app/config/client.ts)
- [app/config/server.ts](app/config/server.ts)
- [app/constant.ts](app/constant.ts)
- [app/store/access.ts](app/store/access.ts)
- [app/store/update.ts](app/store/update.ts)
- [docker-compose.yml](docker-compose.yml)
- [jest.config.ts](jest.config.ts)
- [jest.setup.ts](jest.setup.ts)
- [test/sum-module.test.ts](test/sum-module.test.ts)
- [test/vision-model-checker.test.ts](test/vision-model-checker.test.ts)

</details>



## Purpose and Scope

This document describes NextChat's environment variable system and configuration architecture. It explains how environment variables are processed on the server side, exposed to the client, and consumed by the application. This configuration layer manages API keys for 15+ providers, access control via hashed passwords, and feature flags that modify UI behavior.

## Overview

NextChat's configuration system operates through environment variables that control:
- **Access Control**: Authentication codes and API key visibility.
- **Provider Integration**: API keys and endpoints for LLM providers (OpenAI, Anthropic, Gemini, DeepSeek, etc.).
- **Model Management**: Custom model lists, default models, and vision model detection.
- **Feature Flags**: Enabling/disabling features like GPT-4 access, balance queries, and Model Context Protocol (MCP).
- **Analytics**: Google Tag Manager and Analytics integration.

All environment variables are optional except `OPENAI_API_KEY` (or the equivalent key for your chosen provider).

---

## Environment Variable Categories

### Access Control Variables

| Variable | Type | Purpose |
|----------|------|---------|
| `CODE` | String (comma-separated) | Access passwords for the application. Users must enter one of these codes in the settings to use the service [README_CN.md:86-90](). |
| `HIDE_USER_API_KEY` | Boolean (`"1"` or empty) | Prevents users from entering their own API keys in the UI [app/config/server.ts:20](). |
| `DISABLE_FAST_LINK` | Boolean | Disables parsing settings from URL parameters [app/config/server.ts:23](). |

### Provider API Keys

Each LLM provider requires specific authentication credentials. Most support comma-separated values for random load balancing [app/config/server.ts:116-130]().

| Provider | API Key Variable | Additional Variables |
|----------|------------------|---------------------|
| OpenAI | `OPENAI_API_KEY` | `OPENAI_ORG_ID`, `BASE_URL` |
| Azure | `AZURE_API_KEY` | `AZURE_URL`, `AZURE_API_VERSION` |
| Google (Gemini) | `GOOGLE_API_KEY` | `GOOGLE_URL` |
| Anthropic (Claude) | `ANTHROPIC_API_KEY` | `ANTHROPIC_URL`, `ANTHROPIC_API_VERSION` |
| Baidu (Ernie) | `BAIDU_API_KEY` | `BAIDU_SECRET_KEY`, `BAIDU_URL` |
| ByteDance (Doubao) | `BYTEDANCE_API_KEY` | `BYTEDANCE_URL` |
| Alibaba (Qwen) | `ALIBABA_API_KEY` | `ALIBABA_URL` |
| Tencent (Hunyuan) | `TENCENT_SECRET_ID` | `TENCENT_SECRET_KEY`, `TENCENT_URL` |
| Moonshot | `MOONSHOT_API_KEY` | `MOONSHOT_URL` |
| iFlytek (Spark) | `IFLYTEK_API_KEY` | `IFLYTEK_API_SECRET`, `IFLYTEK_URL` |
| DeepSeek | `DEEPSEEK_API_KEY` | `DEEPSEEK_URL` |
| XAI | `XAI_API_KEY` | `XAI_URL` |
| ChatGLM | `CHATGLM_API_KEY` | `CHATGLM_URL` |
| SiliconFlow | `SILICONFLOW_API_KEY` | `SILICONFLOW_URL` |
| 302.AI | `AI302_API_KEY` | `AI302_URL` |
| Stability AI | `STABILITY_API_KEY` | `STABILITY_URL` |

### Model Configuration Variables

| Variable | Purpose | Example |
|----------|---------|---------|
| `CUSTOM_MODELS` | Add, remove, or rename models in the model list [README_CN.md:236-242](). | `+qwen-7b-chat,-gpt-3.5-turbo,gpt-4-1106-preview=gpt-4-turbo` |
| `DEFAULT_MODEL` | Set the default model for new chat sessions [app/config/server.ts:25](). | `gpt-4o` |
| `VISION_MODELS` | Additional models with vision capabilities beyond default matching [README_CN.md:256-261](). | `gpt-4-vision,claude-3-opus,my-custom-model` |
| `DISABLE_GPT4` | Disable all GPT-4 models [app/config/server.ts:21](). | `"1"` |

### Feature Flags

| Variable | Purpose |
|----------|---------|
| `ENABLE_BALANCE_QUERY` | Allow users to query API balance (OpenAI only) [app/config/server.ts:22](). |
| `ENABLE_MCP` | Enable Model Context Protocol functionality [app/config/server.ts:98](). |
| `DEFAULT_INPUT_TEMPLATE` | Custom template for preprocessing user input [app/config/server.ts:96](). |

**Sources**: [app/config/server.ts:5-101](), [README_CN.md:94-278](), [.env.template:1-90]()

---

## Configuration Flow Architecture

The diagram below illustrates how environment variables move from the server's `process.env` into the client's `useAccessStore`.

### Configuration Data Flow Diagram
```mermaid
graph TB
    subgraph "Server Space (Node.js)"
        Env["process.env<br/>(CODE, OPENAI_API_KEY, etc.)"]
        GSSC["getServerSideConfig()<br/>app/config/server.ts"]
        Auth["auth() middleware<br/>app/api/auth.ts"]
        API_Config["/api/config route<br/>app/api/config/route.ts"]
    end
    
    subgraph "Natural Language Space (User Input)"
        Input["User Settings UI<br/>(Access Code, Custom API Key)"]
    end
    
    subgraph "Code Entity Space (Frontend)"
        AccessStore["useAccessStore<br/>app/store/access.ts"]
        ClientAPI["ClientApi<br/>app/client/api.ts"]
    end
    
    Env --> GSSC
    GSSC --> API_Config
    GSSC --> Auth
    
    API_Config -- "JSON (DANGER_CONFIG)" --> AccessStore
    Input --> AccessStore
    
    AccessStore --> ClientAPI
    Auth -- "Inject System Key" --> ClientAPI
```

**Sources**: [app/config/server.ts:132-137](), [app/store/access.ts:252-272](), [app/api/auth.ts:27-35]()

---

## Server-Side Configuration Processing

### The `getServerSideConfig()` Function
The primary entry point for server configuration is `getServerSideConfig()` in [app/config/server.ts:132-137](). It aggregates all `process.env` variables into a structured object.

**Key Processing Logic**:
1. **Access Code Hashing**: The `CODE` variable is split by commas and hashed using MD5. These are stored in a `Set` for constant-time lookup during authentication [app/config/server.ts:103-114]().
2. **API Key Randomization**: The `getApiKey()` helper splits comma-separated keys and randomly selects one for each request to facilitate basic load balancing [app/config/server.ts:116-130]().
3. **GPT-4 Disabling**: If `DISABLE_GPT4` is truthy, the system automatically appends `-gpt-4*` flags to `CUSTOM_MODELS` to hide them from the client [app/config/server.ts:144-152]().

### Authentication Middleware
The `auth()` function in [app/api/auth.ts:27-129]() uses the server configuration to validate requests. If a user does not provide their own API key, the middleware attempts to inject the system's configured key based on the `modelProvider` [app/api/auth.ts:57-114]().

**Sources**: [app/config/server.ts:103-170](), [app/api/auth.ts:27-129]()

---

## Client-Side Configuration Consumption

### The `useAccessStore` Store
The `useAccessStore` in [app/store/access.ts:156-303]() is a persistent Zustand store that manages access control and provider configurations.

**Initialization Flow**:
1. Upon mounting, the application calls `fetch()` in the store [app/store/access.ts:252-255]().
2. This sends a POST request to `/api/config` [app/store/access.ts:255-261]().
3. The server responds with a safe subset of configuration (often referred to as `DANGER_CONFIG`) [app/api/config/route.ts:9-18]().
4. The store updates its state, which reactively updates the UI [app/store/access.ts:273-275]().

### Provider Validation Logic
The store provides helper methods to check if a provider is correctly configured:
- `isValidOpenAI()`: Checks for `openaiApiKey` [app/store/access.ts:175-177]().
- `isValidAzure()`: Validates `azureUrl`, `azureApiKey`, and `azureApiVersion` [app/store/access.ts:179-181]().
- `isAuthorized()`: A global check that verifies if the user has provided an access code (if required) or a valid API key for any provider [app/store/access.ts:229-251]().

**Sources**: [app/store/access.ts:156-283](), [app/api/config/route.ts:1-20]()

---

## Provider-Specific Requirements

The system handles diverse authentication patterns across providers in `getHeaders()` [app/client/api.ts:244-366]().

### Authentication Patterns
```mermaid
graph LR
    subgraph "Header Patterns"
        Bearer["'Authorization: Bearer {key}'<br/>OpenAI, DeepSeek, etc."]
        XApiKey["'x-api-key: {key}'<br/>Anthropic"]
        ApiKey["'api-key: {key}'<br/>Azure"]
        GoogKey["'x-goog-api-key: {key}'<br/>Google"]
    end

    subgraph "Code Entity"
        GH["getHeaders()<br/>app/client/api.ts"]
    end

    GH --> Bearer
    GH --> XApiKey
    GH --> ApiKey
    GH --> GoogKey
```

**Implementation Details**:
- **Azure**: Uses the `api-key` header [app/client/api.ts:321]().
- **Anthropic**: Uses the `x-api-key` header and requires `anthropic-version` [app/client/api.ts:323-324]().
- **iFlytek**: Requires a combined string of `apiKey:apiSecret` [app/api/auth.ts:92-93]().
- **Baidu**: Uses a separate `baiduSecretKey` to fetch OAuth tokens [app/store/access.ts:91-94]().

**Sources**: [app/client/api.ts:244-366](), [app/api/auth.ts:69-114](), [app/store/access.ts:65-141]()

---

## Advanced Model Control: `CUSTOM_MODELS`

The `CUSTOM_MODELS` variable uses a specific syntax to modify the model list available in the UI.

| Syntax | Description | Example |
|--------|-------------|---------|
| `+name` | Add a model to the list | `+gpt-4o` |
| `-name` | Remove a model from the list | `-gpt-3.5-turbo` |
| `name=display` | Rename a model in the UI | `gpt-4-1106-preview=gpt-4-turbo` |
| `-all` | Hide all default models | `-all,+gpt-4o` |
| `@Azure=deploy` | Map model to Azure deployment | `gpt-3.5-turbo@Azure=gpt35` [README_CN.md:243-245]() |

This string is parsed on the client side to build the final model selection table.

**Sources**: [README_CN.md:236-251](), [app/config/server.ts:140-152]()

---

# Page: Core Architecture

# Core Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [app/components/home.module.scss](app/components/home.module.scss)
- [app/components/home.tsx](app/components/home.tsx)
- [app/components/markdown.tsx](app/components/markdown.tsx)
- [app/layout.tsx](app/layout.tsx)
- [app/page.tsx](app/page.tsx)
- [app/styles/globals.scss](app/styles/globals.scss)
- [app/styles/markdown.scss](app/styles/markdown.scss)
- [next.config.mjs](next.config.mjs)
- [package.json](package.json)
- [yarn.lock](yarn.lock)

</details>



## Purpose and Scope

This document explains the fundamental architecture of NextChat's frontend application, covering the Next.js project structure, React component hierarchy, routing system, and how the application initializes and renders. It provides a technical overview of the core frontend components that form the foundation of the user interface.

For information about:
- Build configuration and deployment targets, see [Application Structure & Build System](#3.1)
- Detailed initialization flow and routing logic, see [Application Initialization & Routing](#3.2)  
- Chat message rendering and interaction, see [Chat Interface](#3.3)
- State management with Zustand stores, see [State Management](#3.4)
- Reusable UI primitives, see [UI Component Library](#3.5)

---

## Application Layer Architecture

NextChat follows the Next.js App Router architecture with a clear separation between server-side entry points and client-side React components.

```mermaid
graph TB
    subgraph "Next.js Server Layer"
        RootLayout["app/layout.tsx<br/>RootLayout"]
        PageRoute["app/page.tsx<br/>App()"]
        ServerConfig["getServerSideConfig()"]
    end
    
    subgraph "Client Boundary"
        HomeComponent["app/components/home.tsx<br/>Home Component<br/>'use client'"]
    end
    
    subgraph "Analytics Integration"
        VercelAnalytics["Vercel Analytics"]
        SpeedInsights["Speed Insights"]
        GTM["Google Tag Manager"]
        GA["Google Analytics"]
    end
    
    subgraph "Client Configuration"
        ClientConfig["getClientConfig()<br/>from meta tag"]
        ServerConfigAPI["/api/config<br/>endpoint"]
    end
    
    RootLayout --> PageRoute
    RootLayout --> ServerConfig
    PageRoute --> HomeComponent
    PageRoute --> VercelAnalytics
    
    RootLayout --> SpeedInsights
    RootLayout --> GTM
    RootLayout --> GA
    
    ServerConfig --> RootLayout
    ServerConfig --> ClientConfig
    ServerConfig --> ServerConfigAPI
    
    ClientConfig --> HomeComponent
```

**Next.js Server Entry Points**

The application entry is managed by Next.js through two key server components:

- **`app/layout.tsx`** ([app/layout.tsx:30-72]()): The `RootLayout` component wraps the entire application, injecting client configuration into a meta tag ([app/layout.tsx:40]()), registering the service worker ([app/layout.tsx:50]()), and conditionally including analytics providers based on server configuration ([app/layout.tsx:54-68]()).

- **`app/page.tsx`** ([app/page.tsx:7-18]()): The `App` component is the root page that renders the `Home` client component ([app/page.tsx:10]()) and conditionally includes Vercel Analytics ([app/page.tsx:11-14]()).

**Configuration Flow**

Server-side configuration is obtained via `getServerSideConfig()` ([app/layout.tsx:35]()) and exposed to the client in two ways:
1. Serialized into a `<meta name="config">` tag ([app/layout.tsx:40]())
2. Available through the `/api/config` endpoint for runtime fetching.

**Sources**: [app/layout.tsx:1-73](), [app/page.tsx:1-19](), [app/components/home.tsx:1-273]()

---

## Component Hierarchy and Routing

The client-side application follows a hierarchical component structure with hash-based routing.

```mermaid
graph TB
    Home["Home<br/>Theme, i18n, data loading"]
    Router["HashRouter"]
    Screen["Screen<br/>Layout coordinator"]
    
    subgraph "Conditional Layouts"
        Artifacts["Artifacts<br/>/artifacts/:id"]
        AuthPage["AuthPage<br/>/auth"]
        SdPage["Sd<br/>/sd, /sd-new"]
    end
    
    subgraph "Main Layout"
        SideBar["SideBar<br/>Navigation & chat list"]
        WindowContent["WindowContent"]
    end
    
    subgraph "Route Components"
        Chat["Chat<br/>/home, /chat"]
        NewChat["NewChat<br/>/new-chat"]
        MaskPage["MaskPage<br/>/masks"]
        PluginPage["PluginPage<br/>/plugins"]
        SearchChat["SearchChatPage<br/>/search-chat"]
        Settings["Settings<br/>/settings"]
        McpMarket["McpMarketPage<br/>/mcp-market"]
    end
    
    Home --> Router
    Router --> Screen
    
    Screen --> Artifacts
    Screen --> AuthPage
    Screen --> SdPage
    Screen --> SideBar
    Screen --> WindowContent
    
    WindowContent --> Chat
    WindowContent --> NewChat
    WindowContent --> MaskPage
    WindowContent --> PluginPage
    WindowContent --> SearchChat
    WindowContent --> Settings
    WindowContent --> McpMarket
```

**Home Component**

The `Home` component ([app/components/home.tsx:237-272]()) orchestrates application initialization:

1. **Theme management**: `useSwitchTheme()` hook ([app/components/home.tsx:85-114]()) applies theme classes to `document.body` and updates meta theme-color tags based on the `useAppConfig` store.
2. **Data loading**: `useLoadData()` hook ([app/components/home.tsx:223-235]()) fetches available models from the LLM provider using `getClientApi()` and merges them into the config store.
3. **HTML language**: `useHtmlLang()` hook ([app/components/home.tsx:116-125]()) synchronizes `document.documentElement.lang` with the user's locale.
4. **Server configuration**: Fetches server config via `useAccessStore.getState().fetch()` ([app/components/home.tsx:244]()).
5. **MCP initialization**: Conditionally initializes the Model Context Protocol system if enabled ([app/components/home.tsx:246-258]()).
6. **Hydration check**: Uses `useHasHydrated()` ([app/components/home.tsx:127-135]()) to prevent hydration mismatches by showing a loading screen until React hydration completes.

**Screen Component**

The `Screen` component ([app/components/home.tsx:160-221]()) acts as a layout coordinator:

- Determines active route using `useLocation()` from `react-router-dom` ([app/components/home.tsx:162]()).
- Renders specialized full-screen layouts for artifacts ([app/components/home.tsx:177-183]()), authentication ([app/components/home.tsx:185]()), or image generation ([app/components/home.tsx:186-187]()).
- Renders the standard two-panel layout (`SideBar` + `WindowContent`) for all other routes ([app/components/home.tsx:189-208]()).
- Applies responsive styling with `shouldTightBorder` mode for desktop apps or narrow screens ([app/components/home.tsx:170-171]()).

**Sources**: [app/components/home.tsx:85-272](), [app/constant.ts:14-24]()

---

## Dynamic Component Loading

All major route components are loaded using Next.js dynamic imports with loading states to enable code splitting.

| Component | Route | Dynamic Import | Purpose |
|-----------|-------|----------------|---------|
| `Artifacts` | `/artifacts/:id` | [app/components/home.tsx:43-45]() | Renders shared HTML/code artifacts |
| `Settings` | `/settings` | [app/components/home.tsx:47-49]() | Configuration and settings UI |
| `Chat` | `/home`, `/chat` | [app/components/home.tsx:51-53]() | Main chat interface |
| `NewChat` | `/new-chat` | [app/components/home.tsx:55-57]() | Chat session creation |
| `MaskPage` | `/masks` | [app/components/home.tsx:59-61]() | Role template management |
| `PluginPage` | `/plugins` | [app/components/home.tsx:63-65]() | Plugin configuration |
| `SearchChat` | `/search-chat` | [app/components/home.tsx:67-72]() | Chat history search |
| `Sd` | `/sd`, `/sd-new` | [app/components/home.tsx:74-76]() | Image generation UI |
| `McpMarketPage` | `/mcp-market` | [app/components/home.tsx:78-83]() | MCP client marketplace |

Each dynamic import displays a `Loading` component ([app/components/home.tsx:34-41]()) containing a bot icon and spinner while the component JavaScript is being fetched.

**Sources**: [app/components/home.tsx:43-83]()

---

## Routing System

NextChat uses `react-router-dom`'s `HashRouter` for client-side routing ([app/components/home.tsx:20-24]()).

```mermaid
graph LR
    HashRouter["HashRouter"]
    Routes["Routes"]
    
    R1["Route<br/>path: /home<br/>element: Chat"]
    R2["Route<br/>path: /chat<br/>element: Chat"]
    R3["Route<br/>path: /new-chat<br/>element: NewChat"]
    R4["Route<br/>path: /masks<br/>element: MaskPage"]
    R5["Route<br/>path: /plugins<br/>element: PluginPage"]
    R6["Route<br/>path: /search-chat<br/>element: SearchChat"]
    R7["Route<br/>path: /settings<br/>element: Settings"]
    R8["Route<br/>path: /mcp-market<br/>element: McpMarketPage"]
    R9["Route<br/>path: /artifacts/:id<br/>element: Artifacts"]
    
    HashRouter --> Routes
    Routes --> R1
    Routes --> R2
    Routes --> R3
    Routes --> R4
    Routes --> R5
    Routes --> R6
    Routes --> R7
    Routes --> R8
    Routes --> R9
```

**Route Definitions**

Routes are defined in the `Screen` component ([app/components/home.tsx:196-205]()):

```typescript
<Routes>
  <Route path={Path.Home} element={<Chat />} />
  <Route path={Path.NewChat} element={<NewChat />} />
  <Route path={Path.Masks} element={<MaskPage />} />
  <Route path={Path.Plugins} element={<PluginPage />} />
  <Route path={Path.SearchChat} element={<SearchChat />} />
  <Route path={Path.Chat} element={<Chat />} />
  <Route path={Path.Settings} element={<Settings />} />
  <Route path={Path.McpMarket} element={<McpMarketPage />} />
</Routes>
```

Path constants are defined in `app/constant.ts` ([app/constant.ts:14-24]()):
- `Path.Home = "/"`
- `Path.Chat = "/chat"`
- `Path.NewChat = "/new-chat"`
- `Path.Masks = "/masks"`
- `Path.Plugins = "/plugins"`
- `Path.SearchChat = "/search-chat"`
- `Path.Settings = "/settings"`
- `Path.Sd = "/sd"`
- `Path.SdNew = "/sd-new"`
- `Path.Artifacts = "/artifacts"`
- `Path.McpMarket = "/mcp-market"`
- `Path.Auth = "/auth"`

**Hash Routing Benefits**

Hash-based routing (`#/chat`) is used instead of browser history routing for compatibility with static export builds ([package.json:12]()) where server-side routing is not available. This allows the application to work as a standalone static site or Tauri desktop application.

**Sources**: [app/components/home.tsx:196-205](), [app/constant.ts:14-24]()

---

## Layout Structure

The main application layout uses a two-panel design implemented through CSS Flexbox.

```mermaid
graph TB
    Container[".container<br/>Flex container"]
    SideBar[".sidebar<br/>width: var(--sidebar-width)<br/>300px default"]
    WindowContent[".window-content<br/>width: var(--window-content-width)"]
    
    Container --> SideBar
    Container --> WindowContent
    
    subgraph "Mobile Behavior"
        MobileSidebar[".sidebar<br/>position: absolute<br/>left: -100%"]
        MobileSidebarShow[".sidebar-show<br/>left: 0"]
    end
    
    subgraph "Responsive Variables"
        Desktop["Desktop: 90vw x 90vh"]
        Mobile["Mobile: 100vw x 100vh"]
        Tight["Tight: 100vw x 100vh<br/>(Desktop app mode)"]
    end
```

**Container Styling**

The `.container` class ([app/components/home.module.scss:20-22]()) provides:
- Background color, border, and shadow via the `container` mixin ([app/components/home.module.scss:1-18]()).
- Flexbox layout for side-by-side panels.
- Responsive dimensions via CSS variables ([app/styles/globals.scss:62-68]()).

**Responsive Breakpoints**

| Screen Size | Container | Sidebar | Content |
|-------------|-----------|---------|---------|
| Desktop (>600px) | 90vw × 90vh | 300px | calc(100% - 300px) |
| Mobile (≤600px) | 100vw × 100vh | 100vw (off-screen) | 100vw |
| Tight mode | 100vw × 100vh | 300px | calc(100% - 300px) |

Tight mode is activated when `config.tightBorder` is enabled on desktop or when running as a Tauri desktop app ([app/components/home.tsx:170-171]()). On mobile, the sidebar slides in from the left by toggling the `.sidebar-show` class ([app/components/home.module.scss:127-129]()).

**Sources**: [app/components/home.module.scss:1-350](), [app/styles/globals.scss:59-82](), [app/components/home.tsx:170-171]()

---

## Markdown Rendering Pipeline

The chat interface renders messages using a sophisticated markdown pipeline that supports code highlighting, math equations, and Mermaid diagrams.

```mermaid
graph LR
    Input["Message content<br/>string"]
    
    Escape["escapeBrackets()<br/>Convert \\[ \\] to $$ $$"]
    Wrap["tryWrapHtmlCode()<br/>Detect HTML blocks"]
    
    ReactMarkdown["ReactMarkdown"]
    
    subgraph "Remark Plugins"
        RemarkMath["RemarkMath<br/>Parse math"]
        RemarkGfm["RemarkGfm<br/>GitHub tables, etc"]
        RemarkBreaks["RemarkBreaks<br/>Line breaks"]
    end
    
    subgraph "Rehype Plugins"
        RehypeKatex["RehypeKatex<br/>Render math"]
        RehypeHighlight["RehypeHighlight<br/>Code syntax"]
    end
    
    subgraph "Custom Components"
        PreCode["PreCode<br/>Code block wrapper"]
        CustomCode["CustomCode<br/>Collapsible code"]
        Mermaid["Mermaid<br/>Diagram renderer"]
        HTMLPreview["HTMLPreview<br/>Live HTML preview"]
    end
    
    Input --> Escape
    Escape --> Wrap
    Wrap --> ReactMarkdown
    
    ReactMarkdown --> RemarkMath
    ReactMarkdown --> RemarkGfm
    ReactMarkdown --> RemarkBreaks
    ReactMarkdown --> RehypeKatex
    ReactMarkdown --> RehypeHighlight
    
    ReactMarkdown --> PreCode
    ReactMarkdown --> CustomCode
    PreCode --> Mermaid
    PreCode --> HTMLPreview
```

**Markdown Processing**

The `Markdown` rendering logic in `app/components/markdown.tsx` processes content through several stages:

1. **Bracket escaping** ([app/components/markdown.tsx:231-247]()): Converts LaTeX-style `\[...\]` and `\(...\)` delimiters to standard `$$...$$` and `$...$` for KaTeX processing.
2. **HTML detection** ([app/components/markdown.tsx:249-268]()): Automatically wraps HTML content in code blocks if it detects `<!DOCTYPE html>` or `<svg` patterns.
3. **ReactMarkdown rendering**: Parses and renders markdown with specialized plugins:
   - `RemarkMath`, `RemarkGfm`, `RemarkBreaks` ([app/components/markdown.tsx:3-6]()).
   - `RehypeKatex`, `RehypeHighlight` ([app/components/markdown.tsx:5-7]()).

**Custom Components**

- **`PreCode`** ([app/components/markdown.tsx:74-174]()): Wraps code blocks, adds copy button, and detects Mermaid diagrams ([app/components/markdown.tsx:85-88]()) or HTML previews ([app/components/markdown.tsx:89-99]()).
- **`CustomCode`** ([app/components/markdown.tsx:176-229]()): Makes code blocks collapsible when height exceeds 400px ([app/components/markdown.tsx:190]()).
- **`Mermaid`** ([app/components/markdown.tsx:28-72]()): Renders Mermaid diagrams using the `mermaid` library ([app/components/markdown.tsx:34-43]()).

**Sources**: [app/components/markdown.tsx:1-353](), [package.json:50-53]()

---

## Theme System

NextChat implements a CSS variable-based theme system with light, dark, and auto modes.

**Theme Application**

The `useSwitchTheme` hook ([app/components/home.tsx:85-114]()) manages theme application:
1. Removes existing theme classes ([app/components/home.tsx:89-90]()).
2. Applies `light` or `dark` class to `document.body` based on `config.theme` ([app/components/home.tsx:92-96]()).
3. Updates `<meta name="theme-color">` tags for both light and dark media queries ([app/components/home.tsx:98-112]()).

**CSS Variables**

Themes are defined using CSS custom properties in `app/styles/globals.scss` ([app/styles/globals.scss:4-45]()):

| Variable | Light Mode | Dark Mode |
|----------|------------|-----------|
| `--white` | `white` | `rgb(30, 30, 30)` |
| `--black` | `rgb(48, 48, 48)` | `rgb(187, 187, 187)` |
| `--gray` | `rgb(250, 250, 250)` | `rgb(21, 21, 21)` |
| `--primary` | `rgb(29, 147, 171)` | `rgb(29, 147, 171)` |
| `--second` | `rgb(231, 248, 255)` | `rgb(27, 38, 42)` |

The `:root` selector defaults to light mode ([app/styles/globals.scss:59-60]()), while `@media (prefers-color-scheme: dark)` applies dark mode by default ([app/styles/globals.scss:84-88]()).

**Sources**: [app/components/home.tsx:85-114](), [app/styles/globals.scss:4-88]()

---

## Build System Integration

The application supports three build modes configured via environment variables in `package.json` ([package.json:5-22]()).

**Build Scripts**

| Script | Purpose | Environment Variables |
|--------|---------|----------------------|
| `dev` | Local development | `next dev` |
| `build` | Standard Next.js build | `BUILD_MODE=standalone` |
| `export` | Static export | `BUILD_MODE=export BUILD_APP=1` |
| `app:build` | Desktop app production | `yarn tauri build` |

**Build Mode Effects**

The `BUILD_MODE` variable affects font loading ([app/components/home.tsx:141-142]()) and output type. Standalone mode is used for server-side deployments (e.g., Docker, Vercel), while export mode generates a static site for Tauri or static hosting.

**Mask Build Step**

A pre-build script `yarn mask` ([package.json:6]()) compiles mask templates. The `dev` script uses a watcher to rebuild masks on changes ([package.json:7-8]()).

**Sources**: [package.json:5-22](), [app/components/home.tsx:137-150](), [next.config.mjs:3-36]()

---

# Page: Application Structure & Build System

# Application Structure & Build System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.eslintrc.json](.eslintrc.json)
- [.husky/pre-commit](.husky/pre-commit)
- [.lintstagedrc.json](.lintstagedrc.json)
- [.prettierrc.js](.prettierrc.js)
- [app/layout.tsx](app/layout.tsx)
- [app/masks/build.ts](app/masks/build.ts)
- [app/masks/index.ts](app/masks/index.ts)
- [app/masks/tw.ts](app/masks/tw.ts)
- [app/masks/typing.ts](app/masks/typing.ts)
- [app/page.tsx](app/page.tsx)
- [app/utils/merge.ts](app/utils/merge.ts)
- [next.config.mjs](next.config.mjs)
- [package.json](package.json)
- [tsconfig.json](tsconfig.json)
- [yarn.lock](yarn.lock)

</details>



This document covers NextChat's application architecture, build system, dependency management, and configuration. It explains how the Next.js framework is configured, the build scripts and processes, and how the application is compiled for different deployment targets (Web Standalone, Static Export, and Desktop App).

## Next.js Application Foundation

NextChat is built on Next.js 14 with TypeScript, utilizing the App Router pattern. The application structure follows Next.js conventions with additional configuration for cross-platform support.

### Core Application Structure

```mermaid
graph TB
    subgraph "Next.js App Directory"
        layout["app/layout.tsx<br/>RootLayout"]
        page["app/page.tsx<br/>App Entry"]
        components["app/components/<br/>Home & UI"]
        store["app/store/<br/>Zustand Stores"]
        config["app/config/<br/>Client/Server Config"]
        masks["app/masks/<br/>Built-in Personas"]
        styles["app/styles/<br/>SCSS/Global Styles"]
    end
    
    subgraph "Build & Meta"
        packagejson["package.json<br/>Scripts & Deps"]
        nextconfig["next.config.mjs<br/>Build Config"]
        tsconfig["tsconfig.json<br/>TS Rules"]
        tauri["src-tauri/<br/>Desktop Backend"]
    end
    
    layout --> page
    page --> components
    components --> store
    components --> masks
    layout --> styles
    
    packagejson --> nextconfig
    nextconfig --> layout
```

Sources: [app/layout.tsx:30-72](), [app/page.tsx:7-18](), [package.json:1-97](), [next.config.mjs:10-36]()

The `RootLayout` in [app/layout.tsx:30-72]() establishes the HTML document, injecting client configuration into a `<meta>` tag [app/layout.tsx:40-40]() and registering the Service Worker [app/layout.tsx:50-50](). The main entry point `App` in [app/page.tsx:7-18]() renders the `Home` component.

### Build System and Scripts

The build system supports multiple deployment targets through environment variables and npm scripts.

| Script | Command | Purpose |
| :--- | :--- | :--- |
| `dev` | `next dev` | Local web development with mask watching [package.json:8]() |
| `build` | `next build` | Standalone Node.js server build [package.json:9]() |
| `export` | `next build` | Static HTML/JS/CSS export [package.json:12]() |
| `app:build` | `tauri build` | Native desktop binary (macOS/Windows/Linux) [package.json:15]() |
| `mask` | `tsx app/masks/build.ts` | Pre-compiles persona JSON [package.json:6]() |

Sources: [package.json:5-22]()

## Build Configuration & Targets

NextChat uses `next.config.mjs` to dynamically adjust the build process based on the `BUILD_MODE` environment variable.

### Build Mode Implementation

```mermaid
graph TD
    subgraph "Build Mode Selection"
        standalone["BUILD_MODE=standalone<br/>(Default)"]
        export["BUILD_MODE=export<br/>(Static)"]
    end

    subgraph "NextConfig Transformation"
        output["config.output"]
        chunks["LimitChunkCountPlugin"]
        images["images.unoptimized"]
        rewrites["config.rewrites"]
    end

    standalone -->|"output: 'standalone'"| output
    export -->|"output: 'export'"| output
    export -->|"maxChunks: 1"| chunks
    export -->|"unoptimized: true"| images
    standalone -->|"Proxy Rewrites"| rewrites
```

Sources: [next.config.mjs:3-36](), [next.config.mjs:65-108]()

1.  **Standalone Mode**: Optimized for Docker/Vercel. It enables server-side rewrites for API proxies [next.config.mjs:65-108]().
2.  **Export Mode**: Used for Tauri and static hosting. It disables code splitting via `LimitChunkCountPlugin` [next.config.mjs:18-21]() and disables Next.js Image Optimization [next.config.mjs:31-31]().
3.  **Desktop (Tauri)**: Relies on `BUILD_MODE=export` and `BUILD_APP=1` [package.json:12]().

### Mask Generation System
Before the Next.js build starts, the system runs `yarn mask`. This executes [app/masks/build.ts:17-25](), which aggregates masks from `cn.ts`, `tw.ts`, and `en.ts` and writes them to `public/masks.json`. At runtime, the browser fetches this JSON to populate the `BUILTIN_MASK_STORE` [app/masks/index.ts:24-38]().

Sources: [app/masks/build.ts:1-26](), [app/masks/index.ts:8-20](), [package.json:9]()

## Dependencies and Package Management

NextChat manages a complex set of dependencies for AI interaction, UI rendering, and desktop integration.

### Core Dependency Groups

| Group | Key Packages | Purpose |
| :--- | :--- | :--- |
| **State** | `zustand` | Lightweight state management [package.json:59]() |
| **UI** | `react`, `react-router-dom`, `sass` | Core UI and navigation [package.json:45-55]() |
| **LLM/API** | `@fortaine/fetch-event-source`, `axios`, `zod` | Streaming responses and validation [package.json:24-58]() |
| **Markdown** | `react-markdown`, `mermaid`, `rehype-highlight` | Rich text and diagram rendering [package.json:40-49]() |
| **Desktop** | `@tauri-apps/api`, `@tauri-apps/cli` | Native bridge for Tauri [package.json:62-63]() |

Sources: [package.json:23-92]()

## Code Entity Map

The following diagram bridges the high-level build concepts to specific code entities within the repository.

```mermaid
graph LR
    subgraph "Configuration Entities"
        GSC["getServerSideConfig()"]
        GCC["getClientConfig()"]
        NC["next.config.mjs"]
    end

    subgraph "Build Entities"
        MB["app/masks/build.ts"]
        BMS["BUILTIN_MASK_STORE"]
        RL["RootLayout"]
    end

    subgraph "Runtime Logic"
        Home["app/components/home.tsx"]
        Store["app/store/config.ts"]
    end

    NC --"Sets output mode"--> RL
    GSC --"Server-side env"--> RL
    GCC --"Injected via Meta"--> RL
    MB --"Generates masks.json"--> BMS
    BMS --"Consumed by"--> Home
    RL --"Renders"--> Home
```

Sources: [app/layout.tsx:35-40](), [next.config.mjs:3-30](), [app/masks/index.ts:8-20](), [app/page.tsx:7-10]()

### TypeScript Configuration
The project uses `ES2022` as the target [tsconfig.json:3]() and enables `strict` mode [tsconfig.json:7](). It uses path aliases (e.g., `@/*` for `./*`) to simplify imports [tsconfig.json:22-24]().

Sources: [tsconfig.json:1-28]()

### Quality Control
The build pipeline includes linting and formatting checks:
- **Linting**: Uses `eslint-config-next` with `unused-imports` plugin [package.json:78-81](), [.eslintrc.json:1-7]().
- **Git Hooks**: `husky` triggers `lint-staged` on pre-commit [.husky/pre-commit:4](), [package.json:18]().

Sources: [package.json:18](), [.eslintrc.json:1-7](), [.husky/pre-commit:1-4]()

---

# Page: Application Initialization & Routing

# Application Initialization & Routing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [app/components/home.module.scss](app/components/home.module.scss)
- [app/components/home.tsx](app/components/home.tsx)
- [app/components/markdown.tsx](app/components/markdown.tsx)
- [app/layout.tsx](app/layout.tsx)
- [app/locales/index.ts](app/locales/index.ts)
- [app/page.tsx](app/page.tsx)
- [app/styles/globals.scss](app/styles/globals.scss)
- [app/styles/markdown.scss](app/styles/markdown.scss)
- [docs/faq-ko.md](docs/faq-ko.md)
- [docs/user-manual-cn.md](docs/user-manual-cn.md)
- [package.json](package.json)
- [public/serviceWorker.js](public/serviceWorker.js)
- [public/serviceWorkerRegister.js](public/serviceWorkerRegister.js)
- [public/site.webmanifest](public/site.webmanifest)
- [yarn.lock](yarn.lock)

</details>



This document covers the main application orchestration, routing, and initialization flow in NextChat. It focuses on how the `Home` component coordinates the overall application structure, theme management, routing between different views, and the bootstrapping process that occurs when the application starts.

## Application Bootstrap Process

The NextChat application begins with the `Home` component in [app/components/home.tsx:237-271](), which serves as the main orchestrator. The bootstrap process follows a specific sequence of initialization steps.

```mermaid
graph TD
    subgraph "Natural Language Space"
        START["Application Start"]
        BOOT["Bootstrap Logic"]
        UI_READY["UI Rendered"]
    end

    subgraph "Code Entity Space"
        HOME["Home() [app/components/home.tsx]"]
        THEME["useSwitchTheme()"]
        DATA["useLoadData()"]
        LANG["useHtmlLang()"]
        HYDRATED["useHasHydrated()"]
        ERROR_B["ErrorBoundary [app/components/error.tsx]"]
        ROUTER["HashRouter [react-router-dom]"]
        SCREEN["Screen()"]
    end

    START --> HOME
    HOME --> THEME
    HOME --> DATA
    HOME --> LANG
    HOME --> HYDRATED
    HYDRATED -- "true" --> ERROR_B
    ERROR_B --> ROUTER
    ROUTER --> SCREEN
    SCREEN --> UI_READY
```

**Application Initialization Flow**

The initialization involves several React hooks that manage global state and side effects. `useHasHydrated` is used to prevent server-side rendering mismatches by ensuring the client-side state is ready before rendering the main UI [app/components/home.tsx:127-135]().

Sources: [app/components/home.tsx:237-271](), [app/components/home.tsx:127-135]()

## Router-Based Navigation System

NextChat uses `HashRouter` from `react-router-dom` to manage navigation between different application views [app/components/home.tsx:20-24](). The routing system is centralized in the `Screen` component.

```mermaid
flowchart LR
    ROUTER["HashRouter"] --> SCREEN["Screen()"]
    SCREEN --> ROUTES["Routes"]
    
    subgraph "Route Definitions"
        HOME_ROUTE["Path.Home [app/constant.ts] → Chat"]
        NEWCHAT_ROUTE["Path.NewChat → NewChat"]
        MASKS_ROUTE["Path.Masks → MaskPage"]
        PLUGINS_ROUTE["Path.Plugins → PluginPage"]
        SEARCH_ROUTE["Path.SearchChat → SearchChat"]
        CHAT_ROUTE["Path.Chat → Chat"]
        SETTINGS_ROUTE["Path.Settings → Settings"]
        MCP_ROUTE["Path.McpMarket → McpMarketPage"]
    end
    
    ROUTES --> HOME_ROUTE
    ROUTES --> NEWCHAT_ROUTE
    ROUTES --> MASKS_ROUTE
    ROUTES --> PLUGINS_ROUTE
    ROUTES --> SEARCH_ROUTE
    ROUTES --> CHAT_ROUTE
    ROUTES --> SETTINGS_ROUTE
    ROUTES --> MCP_ROUTE
    
    subgraph "Special Layouts"
        ARTIFACTS["Path.Artifacts → Artifacts"]
        AUTH["Path.Auth → AuthPage"]
        SD["Path.Sd → Sd"]
    end
    
    SCREEN --> ARTIFACTS
    SCREEN --> AUTH
    SCREEN --> SD
```

**Main Routing Structure**

The routing logic includes special handling for artifacts, authentication, and Stable Diffusion pages that render outside the normal sidebar layout:

| Route Pattern | Component | Layout |
|---------------|-----------|---------|
| `/artifacts/:id` | `Artifacts` | Full screen (No Sidebar) |
| `/auth` | `AuthPage` | Full screen |
| `/sd*` | `Sd` | Full screen |
| All others | Various | Sidebar + WindowContent |

Sources: [app/components/home.tsx:160-220](), [app/components/home.tsx:196-205](), [app/constant.ts:1-50]()

## Theme and Localization Management

The application implements comprehensive theme switching and internationalization through dedicated hooks and effects.

```mermaid
flowchart TD
    CONFIG_STORE["useAppConfig() [app/store/config.ts]"] --> THEME_HOOK["useSwitchTheme()"]
    THEME_HOOK --> BODY_CLASS["document.body.classList"]
    THEME_HOOK --> META_TAGS["Meta Theme Color"]
    
    subgraph "Theme Implementation"
        LIGHT_CLASS[".light [app/styles/globals.scss]"]
        DARK_CLASS[".dark [app/styles/globals.scss]"]
        AUTO_MODE["Auto Mode (System Pref)"]
    end
    
    BODY_CLASS --> LIGHT_CLASS
    BODY_CLASS --> DARK_CLASS
    CONFIG_STORE --> AUTO_MODE
    
    subgraph "Localization Entities"
        HTML_LANG["useHtmlLang()"]
        ISO_LANG["getISOLang() [app/locales/index.ts]"]
        ALL_LANGS["ALL_LANGS [app/locales/index.ts]"]
    end
    
    HTML_LANG --> ISO_LANG
    ISO_LANG --> DOC_LANG["document.documentElement.lang"]
    ISO_LANG --> ALL_LANGS
```

**Theme and Language Management Flow**

The theme system supports three modes:
- **Light**: Explicit light theme with `.light` body class [app/styles/globals.scss:47-49]().
- **Dark**: Explicit dark theme with `.dark` body class [app/styles/globals.scss:51-53]().
- **Auto**: Follows system preference using CSS media queries [app/styles/globals.scss:84-88]().

Localization is managed by merging a target language (e.g., `cn`, `tw`, `jp`) with a fallback `en` locale [app/locales/index.ts:82-86]().

Sources: [app/components/home.tsx:85-114](), [app/components/home.tsx:116-125](), [app/styles/globals.scss:47-88](), [app/locales/index.ts:29-86]()

## Layout Architecture

NextChat uses a responsive layout system that adapts between desktop and mobile views, with conditional sidebar display.

```mermaid
flowchart TD
    CONTAINER["styles.container [app/components/home.module.scss]"] --> RESPONSIVE{"useMobileScreen()"}
    RESPONSIVE -->|false| DESKTOP["Desktop Layout"]
    RESPONSIVE -->|true| MOBILE["Mobile Layout"]
    
    subgraph "Desktop View"
        SIDEBAR_DESK["SideBar"]
        WINDOW_CONTENT_DESK["WindowContent"]
        SIDEBAR_DESK --- WINDOW_CONTENT_DESK
    end
    
    subgraph "Mobile View"
        SIDEBAR_MOB["SideBar (Overlay)"]
        WINDOW_CONTENT_MOB["WindowContent (Full Width)"]
    end
    
    subgraph "Layout Constraints"
        TIGHT_BORDER{"config.tightBorder"}
        TIGHT_CONTAINER["styles['tight-container']"]
        TIGHT_BORDER -->|true| TIGHT_CONTAINER
    end
    
    CONTAINER --> TIGHT_BORDER
```

**Responsive Layout System**

The layout system uses CSS custom properties and SCSS mixins for responsive behavior [app/components/home.module.scss:1-38]():

| Breakpoint | Sidebar Behavior | Content Width |
|------------|------------------|---------------|
| > 600px | Fixed sidebar (300px) | `calc(100% - var(--sidebar-width))` |
| ≤ 600px | Overlay sidebar (Hidden by default) | `100vw` |

Sources: [app/components/home.tsx:169-172](), [app/components/home.tsx:184-209](), [app/components/home.module.scss:20-38](), [app/styles/globals.scss:59-82]()

## Dynamic Component Loading

NextChat implements code splitting through Next.js `dynamic` imports to optimize initial bundle size [app/components/home.tsx:13]().

| Component | File Path | Loading Fallback |
|-----------|-----------|------------------|
| `Chat` | `./chat` | `<Loading noLogo />` |
| `Settings` | `./settings` | `<Loading noLogo />` |
| `NewChat` | `./new-chat` | `<Loading noLogo />` |
| `MaskPage` | `./mask` | `<Loading noLogo />` |
| `Sd` | `./sd` | `<Loading noLogo />` |

Sources: [app/components/home.tsx:43-83](), [app/components/home.tsx:34-41]()

## Data Initialization Flow

The application performs several initialization tasks including model loading, access control setup, and MCP system initialization.

1.  **Model Loading**: The `useLoadData` hook fetches available models from the configured `ClientApi` provider and merges them into the global config [app/components/home.tsx:223-235]().
2.  **Access Control**: The `useAccessStore` fetches current access state (e.g., API keys, auth status) [app/components/home.tsx:244]().
3.  **MCP System**: If enabled, the Model Context Protocol system is initialized via `initializeMcpSystem()` [app/components/home.tsx:246-259]().
4.  **Service Worker**: A service worker is registered for caching and file handling [public/serviceWorkerRegister.js:1-21]().

Sources: [app/components/home.tsx:223-259](), [public/serviceWorkerRegister.js:1-21](), [app/components/home.tsx:137-150]()

## Markdown Rendering System

The application uses a customized markdown pipeline for rendering AI responses.

-   **Plugins**: Uses `remark-math`, `remark-gfm`, `rehype-katex`, and `rehype-highlight` [app/components/markdown.tsx:1-7]().
-   **Code Blocks**: Handled by `PreCode` and `CustomCode` components, providing features like code folding and copy-to-clipboard [app/components/markdown.tsx:74-229]().
-   **Mermaid Diagrams**: Detected in code blocks and rendered using the `mermaid` library [app/components/markdown.tsx:28-72]().
-   **Artifacts**: HTML/SVG code blocks can be rendered as interactive previews [app/components/markdown.tsx:151-171]().

Sources: [app/components/markdown.tsx:1-229](), [app/components/markdown.tsx:28-72]()

---

# Page: Chat Interface

# Chat Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [app/command.ts](app/command.ts)
- [app/components/chat.module.scss](app/components/chat.module.scss)
- [app/components/chat.tsx](app/components/chat.tsx)
- [app/components/exporter.module.scss](app/components/exporter.module.scss)
- [app/components/exporter.tsx](app/components/exporter.tsx)
- [app/components/message-selector.module.scss](app/components/message-selector.module.scss)
- [app/components/message-selector.tsx](app/components/message-selector.tsx)
- [app/components/search-chat.tsx](app/components/search-chat.tsx)
- [app/icons/zoom.svg](app/icons/zoom.svg)
- [app/utils.ts](app/utils.ts)

</details>



This document covers the primary chat interface component that provides the main conversational experience in NextChat. The chat interface handles message display, user input, real-time streaming responses, and various interactive features including image uploads, voice synthesis, and plugin integrations.

For information about the underlying state management system, see [State Management](#3.4). For details about LLM provider integration, see [LLM Integration](#4). For mask/persona system integration, see [Mask System (Role Templates)](#5.1).

## Architecture Overview

The chat interface is implemented as a complex React component hierarchy centered around the main `_Chat` component. It integrates with multiple store systems and provides a rich set of interactive features.

### Chat Interface System Architecture

```mermaid
graph TB
    subgraph "Chat Interface Components [app/components/chat.tsx]"
        CHAT["_Chat()"]
        ACTIONS["ChatActions()"]
        PROMPTS["PromptHints()"]
        MODAL["SessionConfigModel()"]
        EDIT["EditMessageModal()"]
    end
    
    subgraph "State Management [app/store/index.ts]"
        CHAT_STORE["useChatStore"]
        CONFIG_STORE["useAppConfig"]
        ACCESS_STORE["useAccessStore"]
        MASK_STORE["useMaskStore"]
        PROMPT_STORE["usePromptStore"]
        PLUGIN_STORE["usePluginStore"]
    end
    
    subgraph "Core Hooks & Utils"
        SCROLL["useScrollToBottom()"]
        SUBMIT["useSubmitHandler()"]
        COMMAND["useChatCommand()"]
        MOBILE["useMobileScreen()"]
    end
    
    subgraph "External Systems"
        LLM["LLM APIs"]
        TTS["TTS Engine"]
        UPLOAD["Image Upload"]
        MCP["MCP Servers"]
    end
    
    CHAT --> ACTIONS
    CHAT --> PROMPTS
    CHAT --> MODAL
    CHAT --> EDIT
    
    CHAT --> CHAT_STORE
    CHAT --> CONFIG_STORE
    CHAT --> ACCESS_STORE
    ACTIONS --> MASK_STORE
    PROMPTS --> PROMPT_STORE
    ACTIONS --> PLUGIN_STORE
    
    CHAT --> SCROLL
    CHAT --> SUBMIT
    CHAT --> COMMAND
    CHAT --> MOBILE
    
    CHAT --> LLM
    CHAT --> TTS
    CHAT --> UPLOAD
    CHAT --> MCP
```

**Sources:** [app/components/chat.tsx:989-2700](), [app/store/index.ts:51-63]()

## Main Chat Component

The `_Chat` component serves as the orchestrator for the entire chat interface, managing message rendering, user interactions, and real-time updates.

### Component Structure

```mermaid
graph TD
    subgraph "Main Chat Layout [app/components/chat.module.scss]"
        HEADER["window-header"]
        BODY["chat-body"]
        INPUT["chat-input-panel"]
    end
    
    subgraph "Header Elements"
        TITLE["chat-body-title"]
        ACTIONS_HEADER["window-actions"]
        RELOAD["ReloadIcon"]
        RENAME["RenameIcon"]
        EXPORT["ExportIcon"]
        FULLSCREEN["MaxIcon/MinIcon"]
    end
    
    subgraph "Body Elements"
        MESSAGES["message list"]
        SCROLL_REF["scrollRef"]
        CONTEXT_DIVIDER["ClearContextDivider"]
    end
    
    subgraph "Input Elements"
        TEXTAREA["chat-input"]
        SEND_BTN["chat-input-send"]
        CHAT_ACTIONS["ChatActions"]
        ATTACH_IMAGES["attach-images"]
    end
    
    HEADER --> TITLE
    HEADER --> ACTIONS_HEADER
    ACTIONS_HEADER --> RELOAD
    ACTIONS_HEADER --> RENAME
    ACTIONS_HEADER --> EXPORT
    ACTIONS_HEADER --> FULLSCREEN
    
    BODY --> MESSAGES
    BODY --> SCROLL_REF
    BODY --> CONTEXT_DIVIDER
    
    INPUT --> TEXTAREA
    INPUT --> SEND_BTN
    INPUT --> CHAT_ACTIONS
    INPUT --> ATTACH_IMAGES
```

**Sources:** [app/components/chat.tsx:1682-1770](), [app/components/chat.tsx:1771-1782](), [app/components/chat.tsx:2450-2700](), [app/components/chat.module.scss:284-314]()

### Message Rendering System

The chat interface renders messages through a sophisticated pagination and virtualization system to handle large conversation histories efficiently.

The system uses a pagination mechanism with `CHAT_PAGE_SIZE` to render messages efficiently:
- Context messages from the mask configuration (`session.mask.context`).
- Actual session messages (`session.messages`).
- Loading indicator when streaming (`LoadingIcon`).
- Preview bubble for user input.

**Sources:** [app/components/chat.tsx:1333-1384](), [app/components/chat.tsx:1386-1402](), [app/components/chat.tsx:1783-1966](), [app/constant.ts:103-103]()

## Message Input and Submission

### Input Handling System

The chat input system manages text input, image attachments, and submission logic through several coordinated mechanisms.

```mermaid
graph TD
    subgraph "Input Components"
        TEXTAREA["HTMLTextAreaElement"]
        AUTO_GROW["autoGrowTextArea()"]
        SUBMIT_HANDLER["useSubmitHandler()"]
        PASTE_HANDLER["handlePaste()"]
    end
    
    subgraph "Input Processing"
        USER_INPUT["userInput state"]
        ON_INPUT["onInput()"]
        PROMPT_SEARCH["onSearch()"]
        CHAT_COMMANDS["chatCommands.search()"]
    end
    
    subgraph "Submission Flow"
        DO_SUBMIT["doSubmit()"]
        MATCH_COMMAND["chatCommands.match()"]
        CHAT_STORE_INPUT["chatStore.onUserInput()"]
        SET_LOADING["setIsLoading(true)"]
    end
    
    TEXTAREA --> AUTO_GROW
    TEXTAREA --> SUBMIT_HANDLER
    TEXTAREA --> PASTE_HANDLER
    
    AUTO_GROW --> USER_INPUT
    USER_INPUT --> ON_INPUT
    ON_INPUT --> PROMPT_SEARCH
    ON_INPUT --> CHAT_COMMANDS
    
    SUBMIT_HANDLER --> DO_SUBMIT
    DO_SUBMIT --> MATCH_COMMAND
    DO_SUBMIT --> CHAT_STORE_INPUT
    DO_SUBMIT --> SET_LOADING
```

**Sources:** [app/components/chat.tsx:1000-1003](), [app/components/chat.tsx:1049-1065](), [app/components/chat.tsx:1087-1103](), [app/components/chat.tsx:1105-1124](), [app/utils.ts:197-218]()

### Submit Key Handling

The `useSubmitHandler` hook manages keyboard submission with configurable key combinations:

| Submit Key | Key Combination |
|------------|----------------|
| `SubmitKey.Enter` | Enter (default) |
| `SubmitKey.CtrlEnter` | Ctrl + Enter |
| `SubmitKey.ShiftEnter` | Shift + Enter |
| `SubmitKey.AltEnter` | Alt + Enter |
| `SubmitKey.MetaEnter` | Cmd/Meta + Enter |

**Sources:** [app/components/chat.tsx:263-308]()

## Chat Actions System

The `ChatActions` component provides contextual action buttons that adapt based on the current state and selected model capabilities.

### Action Categories

```mermaid
graph TB
    subgraph "Navigation Actions"
        STOP["Stop Generation"]
        TO_BOTTOM["Scroll to Bottom"]
        SETTINGS["Session Settings"]
    end
    
    subgraph "Content Actions"
        UPLOAD["Upload Image"]
        THEME["Switch Theme"]
        PROMPT["Show Prompts"]
        MASK["Navigate to Masks"]
        CLEAR["Clear Context"]
    end
    
    subgraph "Model Controls"
        MODEL_SELECT["Model Selector"]
        SIZE_SELECT["Size Selector"]
        QUALITY_SELECT["Quality Selector"]
        STYLE_SELECT["Style Selector"]
    end
    
    subgraph "Advanced Features"
        PLUGIN_SELECT["Plugin Selector"]
        MCP_ACTION["MCP Tools"]
        SHORTCUT["Shortcut Keys"]
        REALTIME["Realtime Chat"]
    end
    
    subgraph "State Conditions"
        COULD_STOP["ChatControllerPool.hasPending()"]
        HIT_BOTTOM["hitBottom state"]
        VISION_MODEL["isVisionModel()"]
        DALLE3["isDalle3()"]
        SHOW_PLUGINS["showPlugins()"]
        MCP_ENABLED["isMcpEnabled()"]
    end
    
    COULD_STOP --> STOP
    HIT_BOTTOM --> TO_BOTTOM
    HIT_BOTTOM --> SETTINGS
    
    VISION_MODEL --> UPLOAD
    DALLE3 --> SIZE_SELECT
    DALLE3 --> QUALITY_SELECT
    DALLE3 --> STYLE_SELECT
    
    SHOW_PLUGINS --> PLUGIN_SELECT
    MCP_ENABLED --> MCP_ACTION
```

**Sources:** [app/components/chat.tsx:494-847](), [app/components/chat.tsx:572-597](), [app/mcp/actions.ts:127-128]()

### Dynamic Model Support

The action system adapts based on the currently selected model:

- **Vision Models**: Show image upload action via `isVisionModel()`.
- **DALL-E 3**: Show size, quality, and style selectors via `isDalle3()`.
- **Plugin-Compatible Models**: Show plugin selector via `showPlugins()`.
- **MCP-Enabled**: Show MCP tools action via `isMcpEnabled()`.

**Sources:** [app/components/chat.tsx:572-597](), [app/components/chat.tsx:717-796](), [app/utils.ts:70-71](), [app/mcp/actions.ts:127-128]()

## Image Upload and Vision Support

The chat interface supports image uploads for vision-capable models through both file selection and paste operations.

### Upload Mechanisms

The `uploadImage` logic handles processing and uploading images to the current provider or remote storage.

Supported image formats:
- PNG, JPEG, WebP
- HEIC, HEIF (mobile formats)

**Sources:** [app/components/chat.tsx:1512-1553](), [app/components/chat.tsx:1555-1598](), [app/utils/chat.ts:80-80]()

## Voice and Audio Features

The chat interface integrates text-to-speech capabilities for message playback using multiple TTS engines via `createTTSPlayer`.

### TTS Integration

The system supports both OpenAI TTS and Microsoft Edge TTS. It uses `markdownToTxt` to clean message content before synthesis.

**Sources:** [app/components/chat.tsx:1290-1331](), [app/utils/audio.ts:120-120](), [app/utils/ms_edge_tts.ts:121-121]()

## Prompt System Integration

The chat interface provides sophisticated prompt suggestions and command handling through the `PromptHints` component and `useChatCommand` hook.

### Prompt Hint System

- **Command Prefix**: Matches `ChatCommandPrefix` (e.g., `:` or `：`).
- **Slash Prefix**: Triggers prompt search via `/`.
- **Debounced Search**: Uses `useDebouncedCallback` for efficiency.

**Sources:** [app/components/chat.tsx:1040-1047](), [app/components/chat.tsx:1087-1103](), [app/components/chat.tsx:312-380](), [app/command.ts:46-46]()

## Keyboard Shortcuts

The chat interface provides comprehensive keyboard shortcuts for power users, managed via global event listeners.

| Action | macOS | Windows/Linux |
|--------|--------|---------------|
| New Chat | ⌘ + Shift + O | Ctrl + Shift + O |
| Focus Input | Shift + Esc | Shift + Esc |
| Copy Last Code | ⌘ + Shift + ; | Ctrl + Shift + ; |
| Copy Last Message | ⌘ + Shift + C | Ctrl + Shift + C |
| Show Shortcuts | ⌘ + / | Ctrl + / |
| Clear Context | ⌘ + Shift + Backspace | Ctrl + Shift + Backspace |

**Sources:** [app/components/chat.tsx:1603-1678](), [app/components/chat.tsx:922-987]()

## Message Management

### Message Actions

Each message in the chat provides contextual actions:
- **Resend**: Retries the user message.
- **Delete**: Removes message from store.
- **Pin**: Adds message to the session mask context.
- **Edit**: Opens `EditMessageModal`.
- **Copy**: Uses `copyToClipboard`.
- **Speak**: Triggers TTS playback.

**Sources:** [app/components/chat.tsx:1875-1965](), [app/components/chat.tsx:1217-1271](), [app/utils.ts:28-51]()

### Exporting and Searching

- **Export Message Modal**: Uses `html-to-image` to generate PNGs or exports to JSON/Text.
- **Search Chat**: Provides full-text search across all sessions via `SearchChatPage`.

**Sources:** [app/components/exporter.tsx:48-73](), [app/components/search-chat.tsx:18-167]()

## Auto-Scroll Behavior

The `useScrollToBottom` hook manages automatic scrolling behavior based on user interaction and message updates.

### Scroll Logic

- **Auto Scroll**: Triggered by new messages if the user is already at the bottom.
- **Manual Override**: Scrolling up detaches auto-scroll to allow reading history.
- **Hit Bottom**: Displays a "Scroll to Bottom" button when detached.

**Sources:** [app/components/chat.tsx:453-492](), [app/components/chat.tsx:1404-1424]()

## Real-time Features

The chat interface supports real-time streaming responses and live updates through the `ChatControllerPool` system.

### Streaming Integration

- Real-time message updates during LLM generation.
- Stop/cancel functionality for ongoing requests via `ChatControllerPool.stop(sessionId)`.
- Connection status indicators and error handling.

**Sources:** [app/components/chat.tsx:525-526](), [app/components/chat.tsx:1144-1146](), [app/client/controller.ts:84-84]()

---

# Page: State Management

# State Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [app/api/upstash/[action]/[...key]/route.ts](app/api/upstash/[action]/[...key]/route.ts)
- [app/api/webdav/[...path]/route.ts](app/api/webdav/[...path]/route.ts)
- [app/components/model-config.tsx](app/components/model-config.tsx)
- [app/config/build.ts](app/config/build.ts)
- [app/config/client.ts](app/config/client.ts)
- [app/store/chat.ts](app/store/chat.ts)
- [app/store/config.ts](app/store/config.ts)
- [app/store/index.ts](app/store/index.ts)
- [app/store/prompt.ts](app/store/prompt.ts)
- [app/store/sync.ts](app/store/sync.ts)
- [app/store/update.ts](app/store/update.ts)
- [app/utils/clone.ts](app/utils/clone.ts)
- [app/utils/cloud/upstash.ts](app/utils/cloud/upstash.ts)
- [app/utils/cloud/webdav.ts](app/utils/cloud/webdav.ts)
- [app/utils/indexedDB-storage.ts](app/utils/indexedDB-storage.ts)
- [app/utils/store.ts](app/utils/store.ts)
- [jest.config.ts](jest.config.ts)
- [jest.setup.ts](jest.setup.ts)
- [test/sum-module.test.ts](test/sum-module.test.ts)
- [test/vision-model-checker.test.ts](test/vision-model-checker.test.ts)

</details>



This document describes NextChat's Zustand-based state management system, which uses multiple specialized stores to manage different domains of application state. Each store is created via `createPersistStore`, a custom utility that extends Zustand with automatic persistence to browser storage.

The system includes the following stores:
- **`useChatStore`**: Chat sessions and messages (IndexedDB)
- **`useAppConfig`**: Global configuration and model settings (localStorage)
- **`useAccessStore`**: API keys and access control (localStorage)
- **`useMaskStore`**: Chat personas/templates (localStorage)
- **`usePromptStore`**: Custom prompt library (localStorage)
- **`useSyncStore`**: Cloud synchronization settings (localStorage)
- **`useUpdateStore`**: Application update state (localStorage)

Each store uses a unique `StoreKey` enum value from [app/constant.ts:90-101]() for namespacing in browser storage.

## State Management Architecture Overview

NextChat implements a decentralized state management architecture with seven specialized Zustand stores. Each store uses the `createPersistStore` utility for automatic persistence and versioned migrations.

**State Management Architecture**

```mermaid
graph TB
    subgraph "UI Components"
        ChatComponent["Chat Component"]
        SettingsComponent["Settings Component"]
        MaskComponent["Mask Component"]
        PromptComponent["Prompt Component"]
    end
    
    subgraph "Zustand Stores"
        useChatStore["useChatStore<br/>StoreKey.Chat"]
        useAppConfig["useAppConfig<br/>StoreKey.Config"]
        useAccessStore["useAccessStore<br/>StoreKey.Access"]
        useMaskStore["useMaskStore<br/>StoreKey.Mask"]
        usePromptStore["usePromptStore<br/>StoreKey.Prompt"]
        useSyncStore["useSyncStore<br/>StoreKey.Sync"]
        useUpdateStore["useUpdateStore<br/>StoreKey.Update"]
    end
    
    subgraph "Storage Layer"
        IndexedDB["IndexedDB<br/>(chat-next-web-store)"]
        LocalStorage["localStorage<br/>(app-config, access-control, etc.)"]
    end
    
    subgraph "Cloud Sync"
        WebDAV["WebDAV"]
        UpStash["UpStash Redis"]
    end
    
    ChatComponent --> useChatStore
    ChatComponent --> useAppConfig
    SettingsComponent --> useAppConfig
    SettingsComponent --> useAccessStore
    MaskComponent --> useMaskStore
    PromptComponent --> usePromptStore
    
    useChatStore --> IndexedDB
    useAppConfig --> LocalStorage
    useAccessStore --> LocalStorage
    useMaskStore --> LocalStorage
    usePromptStore --> LocalStorage
    useSyncStore --> LocalStorage
    useUpdateStore --> LocalStorage
    
    useSyncStore --> WebDAV
    useSyncStore --> UpStash
```

### Storage Strategy

| Store | StoreKey | Storage Backend | Data Size | Reason |
|-------|----------|-----------------|-----------|--------|
| `useChatStore` | `"chat-next-web-store"` | IndexedDB | Large (sessions + messages) | Handles large message arrays efficiently |
| `useAppConfig` | `"app-config"` | localStorage | Small (config object) | Fast synchronous access |
| `useAccessStore` | `"access-control"` | localStorage | Small (API keys) | Fast synchronous access |
| `useMaskStore` | `"mask-store"` | localStorage | Medium (mask collection) | Moderate data size |
| `usePromptStore` | `"prompt-store"` | localStorage | Medium (prompt collection) | Moderate data size |
| `useSyncStore` | `"sync"` | localStorage | Small (sync config) | Fast synchronous access |
| `useUpdateStore` | `"chat-update"` | localStorage | Small (update state) | Fast synchronous access |

### Store Interaction Pattern

**Zustand Store Lifecycle**

```mermaid
sequenceDiagram
    participant Component as "React Component"
    participant Store as "Zustand Store"
    participant Persist as "createPersistStore"
    participant Storage as "Browser Storage<br/>(localStorage/IndexedDB)"
    
    Component->>Store: "useStore() - Subscribe"
    Store->>Storage: "Load persisted state"
    Storage-->>Store: "Return saved state"
    Store->>Store: "Run migrations if needed"
    Store-->>Component: "Return current state"
    
    Component->>Store: "Call store action"
    Store->>Store: "Update internal state"
    Store->>Persist: "Trigger persistence"
    Persist->>Storage: "Save updated state"
    Store-->>Component: "Notify state change"
    Component->>Component: "Re-render"
```

Sources: [app/constant.ts:90-101](), [app/store/chat.ts:232](), [app/store/config.ts:164](), [app/utils/store.ts:29-78](), [app/utils/indexedDB-storage.ts:7-47]()

## Core Stores

NextChat's state management is distributed across seven Zustand stores, each handling a specific domain of application state with automatic persistence and versioned migrations.

## Chat Store (`useChatStore`)

The `useChatStore` is the central store managing chat sessions, messages, and conversation state. It handles complex operations like message streaming, context management, and session organization.

```mermaid
classDiagram
    class useChatStore {
        +ChatSession[] sessions
        +number currentSessionIndex
        +string lastInput
        +forkSession() void
        +clearSessions() void
        +selectSession(index: number) void
        +newSession(mask?: Mask) void
        +deleteSession(index: number) void
        +currentSession() ChatSession
        +onUserInput(content: string) Promise~void~
        +onNewMessage(message: ChatMessage) void
        +getMessagesWithMemory() Promise~ChatMessage[]~
        +summarizeSession() void
        +updateStat(message: ChatMessage) void
        +resetSession(session: ChatSession) void
        +clearAllData() Promise~void~
    }
    
    class ChatSession {
        +string id
        +string topic
        +string memoryPrompt
        +ChatMessage[] messages
        +ChatStat stat
        +number lastUpdate
        +number lastSummarizeIndex
        +number clearContextIndex
        +Mask mask
    }
    
    class ChatMessage {
        +string id
        +string date
        +string role
        +string|MultimodalContent content
        +boolean streaming
        +boolean isError
        +ModelType model
        +ChatMessageTool[] tools
        +string audio_url
        +boolean isMcpResponse
    }
    
    useChatStore --> ChatSession : "manages array of"
    ChatSession --> ChatMessage : "contains array of"
    ChatSession --> Mask : "references"
```

### Key Chat Store Operations

| Method | Purpose | Key Features |
|--------|---------|--------------|
| `onUserInput` | Process user messages | Template filling, multimodal content, streaming responses |
| `getMessagesWithMemory` | Prepare context for LLM | Memory management, system prompts, MCP integration |
| `summarizeSession` | Generate summaries | Auto-title generation, memory compression |
| `forkSession` | Duplicate sessions | Deep copy with new IDs |
| `newSession` | Create sessions | Optional mask initialization |

### Message Processing Flow

```mermaid
sequenceDiagram
    participant UI as "Chat UI"
    participant Store as "useChatStore"
    participant API as "ClientApi"
    participant LLM as "LLM Provider"
    
    UI->>Store: "onUserInput(content)"
    Store->>Store: "fillTemplateWith(content, modelConfig)"
    Store->>Store: "createMessage(userMessage)"
    Store->>Store: "getMessagesWithMemory()"
    Store->>API: "api.llm.chat(messages, config)"
    API->>LLM: "HTTP Request"
    
    loop Streaming Response
        LLM-->>API: "Partial response"
        API-->>Store: "onUpdate(message)"
        Store-->>UI: "Update UI"
    end
    
    LLM-->>API: "Final response"
    API-->>Store: "onFinish(message)"
    Store->>Store: "onNewMessage(botMessage)"
    Store->>Store: "summarizeSession()"
    Store-->>UI: "Final update"
```

Sources: [app/store/chat.ts:84-120](), [app/store/chat.ts:44-66](), [app/store/chat.ts:243-267](), [app/utils/indexedDB-storage.ts:1-47]()

## App Configuration Store (`useAppConfig`)

The `useAppConfig` store manages global application settings, model configurations, and user preferences. It serves as the central configuration hub for the entire application.

```mermaid
classDiagram
    class useAppConfig {
        +ChatConfig state
        +reset() void
        +mergeModels(newModels: LLMModel[]) void
        +allModels() void
    }
    
    class ChatConfig {
        +SubmitKey submitKey
        +string avatar
        +number fontSize
        +Theme theme
        +boolean enableArtifacts
        +boolean enableCodeFold
        +boolean enableAutoGenerateTitle
        +number sidebarWidth
        +string customModels
        +LLMModel[] models
        +ModelConfig modelConfig
        +TTSConfig ttsConfig
        +RealtimeConfig realtimeConfig
    }
    
    class ModelConfig {
        +ModelType model
        +ServiceProvider providerName
        +number temperature
        +number top_p
        +number max_tokens
        +number presence_penalty
        +number frequency_penalty
        +boolean sendMemory
        +number historyMessageCount
        +number compressMessageLengthThreshold
        +string compressModel
        +string compressProviderName
        +boolean enableInjectSystemPrompts
        +string template
    }
    
    useAppConfig --> ChatConfig : "manages"
    ChatConfig --> ModelConfig : "contains"
```

### Model Configuration Integration

The `ModelConfig` is used throughout the application by components like `ModelConfigList` to provide UI controls:

```mermaid
graph LR
    useAppConfig["useAppConfig.modelConfig"] --> ModelConfigList["ModelConfigList Component"]
    ModelConfigList --> InputRange["InputRange Controls"]
    ModelConfigList --> Select["Select Dropdowns"]
    
    InputRange --> Temperature["temperature"]
    InputRange --> TopP["top_p"] 
    InputRange --> HistoryCount["historyMessageCount"]
    
    Select --> ModelSelect["Model Selection"]
    Select --> CompressModel["Compress Model"]
```

Sources: [app/store/config.ts:41-107](), [app/store/config.ts:164-195](), [app/components/model-config.tsx:12-51]()

## Mask Store (`useMaskStore`)

The `useMaskStore` manages chat personas (masks) that define conversation contexts, model configurations, and pre-defined prompts. Masks allow users to create specialized chat environments.

```mermaid
classDiagram
    class useMaskStore {
        +Record~string,Mask~ masks
        +Lang language
        +create(mask?: Partial~Mask~) Mask
        +updateMask(id: string, updater: Function) void
        +delete(id: string) void
        +get(id?: string) Mask
        +getAll() Mask[]
        +search(text: string) Mask[]
        +setLanguage(language?: Lang) void
    }
    
    class Mask {
        +string id
        +number createdAt
        +string avatar
        +string name
        +boolean hideContext
        +ChatMessage[] context
        +boolean syncGlobalConfig
        +ModelConfig modelConfig
        +Lang lang
        +boolean builtin
        +string[] plugin
        +boolean enableArtifacts
        +boolean enableCodeFold
    }
    
    useMaskStore --> Mask : "manages collection of"
    Mask --> ModelConfig : "contains"
    Mask --> ChatMessage : "context array"
```

### Mask Integration with Chat Sessions

```mermaid
sequenceDiagram
    participant MaskUI as "Mask Management UI"
    participant MaskStore as "useMaskStore"
    participant ChatStore as "useChatStore"
    participant Session as "ChatSession"
    
    MaskUI->>MaskStore: "create(maskData)"
    MaskStore-->>MaskUI: "Return new mask"
    
    MaskUI->>ChatStore: "newSession(mask)"
    ChatStore->>ChatStore: "createEmptySession()"
    ChatStore->>Session: "Apply mask configuration"
    Note over Session: "mask.modelConfig copied<br/>mask.context used as prompts<br/>mask.name becomes topic"
    ChatStore-->>MaskUI: "Session created"
```

Sources: [app/store/mask.ts:9-47](), [app/store/mask.ts:53-114](), [app/store/chat.ts:307-328]()

## Store Persistence Architecture

All core stores use the `createPersistStore` utility which extends Zustand with automatic persistence capabilities. It utilizes `indexedDBStorage` by default for the `storage` configuration.

```mermaid
graph TB
    subgraph "Store Creation"
        createPersistStore["createPersistStore(defaultState, actions, config)"]
        ZustandStore["Zustand Store"]
        PersistConfig["Persistence Config"]
    end
    
    subgraph "Persistence Config"
        StoreName["name: StoreKey.Chat|Config|Mask"]
        Version["version: number"]
        MigrateFunc["migrate: (state, version) => state"]
        MergeFunc["merge: (persisted, current) => state"]
    end
    
    subgraph "Storage Layer"
        LocalStorage["localStorage"]
        SafeStorage["safeLocalStorage()"]
        IndexedDB["indexedDBStorage"]
    end
    
    createPersistStore --> ZustandStore
    createPersistStore --> PersistConfig
    PersistConfig --> StoreName
    PersistConfig --> Version
    PersistConfig --> MigrateFunc
    PersistConfig --> MergeFunc
    
    ZustandStore --> SafeStorage
    ZustandStore --> IndexedDB
    SafeStorage --> LocalStorage
```

### IndexedDB vs localStorage

NextChat uses a hybrid persistence strategy. While `createPersistStore` is configured to use `indexedDBStorage` via `idb-keyval` [app/utils/store.ts:37](), the implementation of `IndexedDBStorage` includes a fallback to `localStorage` if IndexedDB is unavailable or fails [app/utils/indexedDB-storage.ts:10-14]().

- **IndexedDB**: Used for primary storage to handle larger datasets like chat histories [app/utils/indexedDB-storage.ts:22]().
- **localStorage**: Used as a fallback and for synchronous access during initialization [app/utils/indexedDB-storage.ts:13]().

Sources: [app/utils/store.ts:29-78](), [app/utils/indexedDB-storage.ts:7-47](), [app/store/chat.ts:232-240]()

## State Migration and Versioning

Each store implements a versioned migration system to handle schema changes over time. When a store loads persisted state, it compares versions and applies necessary transformations.

### App Configuration Migration Example

The `useAppConfig` store handles several version upgrades to ensure settings compatibility:

```typescript
migrate(persistedState, version) {
  const state = persistedState as ChatConfig;

  if (version < 3.4) {
    state.modelConfig.sendMemory = true;
    state.modelConfig.historyMessageCount = 4;
    // ...
  }

  if (version < 4.1) {
    state.modelConfig.compressModel = DEFAULT_CONFIG.modelConfig.compressModel;
    state.modelConfig.compressProviderName = DEFAULT_CONFIG.modelConfig.compressProviderName;
  }

  return state as any;
}
```

Sources: [app/store/config.ts:214-260](), [app/store/chat.ts:863-928]()

## Cloud Synchronization Store (`useSyncStore`)

The `useSyncStore` manages the configuration and execution of cloud synchronization using WebDAV or Upstash Redis. It handles the merging of local and remote states.

| Provider | Description | File Reference |
|----------|-------------|----------------|
| **WebDAV** | File-based sync using standard WebDAV endpoints | [app/utils/cloud/webdav.ts:7-97]() |
| **Upstash** | Key-value sync using Redis with chunking support | [app/utils/cloud/upstash.ts:8-110]() |

### Sync Process Flow

```mermaid
sequenceDiagram
    participant Store as "useSyncStore"
    participant Client as "Sync Client"
    participant Cloud as "Cloud Provider"
    
    Store->>Store: "sync()"
    Store->>Client: "getClient()"
    Client->>Cloud: "get(username)"
    Cloud-->>Client: "remoteState"
    Client-->>Store: "parsedRemoteState"
    Store->>Store: "mergeAppState(local, remote)"
    Store->>Client: "set(username, mergedState)"
    Client->>Cloud: "Upload JSON"
    Store->>Store: "markSyncTime()"
```

Sources: [app/store/sync.ts:46-126](), [app/utils/sync.ts:8]()

## Prompt Store (`usePromptStore`)

The `usePromptStore` manages both built-in and user-created prompts. It utilizes `fuse.js` for efficient searching through the `SearchService`.

- **Built-in Prompts**: Loaded from `prompts.json` during storage rehydration [app/store/prompt.ts:155-186]().
- **User Prompts**: Created and edited by the user, persisted in the store [app/store/prompt.ts:58-70]().

Sources: [app/store/prompt.ts:15-49](), [app/store/prompt.ts:51-132]()

---

# Page: UI Component Library

# UI Component Library

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [app/api/openai.ts](app/api/openai.ts)
- [app/client/platforms/deepseek.ts](app/client/platforms/deepseek.ts)
- [app/client/platforms/siliconflow.ts](app/client/platforms/siliconflow.ts)
- [app/components/auth.module.scss](app/components/auth.module.scss)
- [app/components/auth.tsx](app/components/auth.tsx)
- [app/components/button.module.scss](app/components/button.module.scss)
- [app/components/button.tsx](app/components/button.tsx)
- [app/components/chat-list.tsx](app/components/chat-list.tsx)
- [app/components/emoji.tsx](app/components/emoji.tsx)
- [app/components/error.tsx](app/components/error.tsx)
- [app/components/sidebar.tsx](app/components/sidebar.tsx)
- [app/components/ui-lib.module.scss](app/components/ui-lib.module.scss)
- [app/components/ui-lib.tsx](app/components/ui-lib.tsx)
- [app/icons/arrow.svg](app/icons/arrow.svg)
- [app/icons/logo.svg](app/icons/logo.svg)

</details>



This page documents NextChat's reusable UI component library, which provides a consistent set of interface primitives and navigation components used throughout the application. The library includes form controls, dialog systems, layout components, and utility functions for UI interactions.

## Overview

NextChat's UI component library is built with React and organized into several categories:

1.  **Core UI Primitives** - Fundamental components like `Modal`, `Card`, `List`, and form controls.
2.  **Navigation Components** - Sidebar system and chat list components.
3.  **Dialog System** - Modal dialogs, toasts, and confirmation prompts.
4.  **Utility Functions** - Helper functions for common UI interactions (e.g., `showModal`, `showToast`).
5.  **Responsive Design System** - Components that adapt to different screen sizes using SCSS modules.

Sources: [app/components/ui-lib.tsx:1-24](), [app/components/sidebar.tsx:1-35]()

## Component Library Architecture

### Core UI Components and Imperative Functions

The following diagram maps natural language UI concepts to the specific code entities in `ui-lib.tsx`.

```mermaid
graph TD
    subgraph "Natural Language Space"
        Dialog["Dialogs & Prompts"]
        Layout["Layout Containers"]
        Forms["User Input Fields"]
    end

    subgraph "Code Entity Space (app/components/ui-lib.tsx)"
        Dialog --> showModal["showModal()"]
        Dialog --> showConfirm["showConfirm()"]
        Dialog --> showPrompt["showPrompt()"]
        Dialog --> showToast["showToast()"]
        
        Layout --> Card["Card"]
        Layout --> List["List"]
        Layout --> ListItem["ListItem"]
        Layout --> Popover["Popover"]
        
        Forms --> Input["Input"]
        Forms --> PasswordInput["PasswordInput"]
        Forms --> Selector["Selector"]
    end

    showModal -.-> Modal["Modal (Component)"]
    showToast -.-> Toast["Toast (Component)"]
    showPrompt -.-> PromptInput["PromptInput (Internal)"]
```

### Sidebar Navigation System

The sidebar system manages application-wide navigation and session switching.

```mermaid
graph TD
    subgraph "Sidebar Structure"
        SideBar["SideBar (app/components/sidebar.tsx)"]
        SideBarContainer["SideBarContainer"]
        SideBarHeader["SideBarHeader"]
        SideBarBody["SideBarBody"]
        SideBarTail["SideBarTail"]
    end

    subgraph "Session Management"
        ChatList["ChatList (app/components/chat-list.tsx)"]
        ChatItem["ChatItem"]
    end

    SideBar --> SideBarContainer
    SideBarContainer --> SideBarHeader
    SideBarContainer --> SideBarBody
    SideBarContainer --> SideBarTail
    SideBarBody --> ChatList
    ChatList --> ChatItem
```

Sources: [app/components/ui-lib.tsx:29-200](), [app/components/sidebar.tsx:139-225](), [app/components/chat-list.tsx:23-174]()

## Core UI Primitives

The UI library provides fundamental components defined in `ui-lib.tsx`.

### Layout and Container Components

| Component | Purpose | File Pointer |
| :--- | :--- | :--- |
| `Card` | A container with background, border-radius, and shadow. | [app/components/ui-lib.tsx:48-52]() |
| `List` | A container for `ListItem` elements with a border and shadow. | [app/components/ui-lib.tsx:90-96]() |
| `ListItem` | A row in a list containing icons, titles, and sub-titles. | [app/components/ui-lib.tsx:54-88]() |
| `Popover` | Displays content in an absolute-positioned overlay with a mask. | [app/components/ui-lib.tsx:29-46]() |
| `Loading` | A full-screen flex container displaying the `LoadingIcon`. | [app/components/ui-lib.tsx:98-112]() |

### Form Controls

| Component | Purpose | Key Features |
| :--- | :--- | :--- |
| `Input` | A styled `textarea` for multi-line text. | [app/components/ui-lib.tsx:263-270]() |
| `PasswordInput` | An input with a toggleable eye icon to show/hide text. | [app/components/ui-lib.tsx:272-315]() |
| `Select` | A wrapper for the native `select` element with a custom chevron. | [app/components/ui-lib.tsx:317-340]() |

Sources: [app/components/ui-lib.tsx:29-340]()

## Dialog & Imperative UI System

NextChat uses imperative functions to trigger UI elements without managing local state for every modal/toast instance.

### Modal System

The `Modal` component [app/components/ui-lib.tsx:122-179]() provides:
*   **Header Actions**: Close and Maximize/Minimize buttons [app/components/ui-lib.tsx:149-162]().
*   **Keyboard Support**: Closes on "Escape" key press [app/components/ui-lib.tsx:124-136]().
*   **Imperative Trigger**: `showModal` creates a DOM node, renders the modal using `createRoot`, and handles cleanup/unmounting [app/components/ui-lib.tsx:181-200]().

### Notification (Toast) System

The `Toast` system displays temporary messages:
*   **showToast**: Appends a `div` to `document.body`, renders the `Toast` component, and automatically unmounts it after a `delay` (default 3000ms) [app/components/ui-lib.tsx:232-256]().
*   **Actions**: Supports an optional action button with a callback [app/components/ui-lib.tsx:216-227]().

### Confirmation and Prompts

*   **showConfirm**: Returns a `Promise<boolean>`, resolving when the user clicks confirm/cancel [app/components/ui-lib.tsx:534-554]().
*   **showPrompt**: Returns a `Promise<string>`, providing a text area for user input within a modal [app/components/ui-lib.tsx:556-589]().

Sources: [app/components/ui-lib.tsx:114-256](), [app/components/ui-lib.tsx:534-589]()

## Sidebar and Navigation

The `SideBar` is the primary navigation hub, managing widths and responsive states.

### Sidebar Resizing Logic

The `useDragSideBar` hook [app/components/sidebar.tsx:65-137]() manages the interactive width:
1.  **onDragStart**: Records initial mouse position and width [app/components/sidebar.tsx:83-87]().
2.  **handleDragMove**: Calculates delta and updates the `useAppConfig` store [app/components/sidebar.tsx:89-103]().
3.  **Constraints**: Width is clamped between `MIN_SIDEBAR_WIDTH` and `MAX_SIDEBAR_WIDTH` [app/components/sidebar.tsx:66-71]().
4.  **Narrow Mode**: If width falls below `MIN_SIDEBAR_WIDTH`, it snaps to `NARROW_SIDEBAR_WIDTH` [app/components/sidebar.tsx:97-101]().

### Chat List

The `ChatList` component [app/components/chat-list.tsx:105-174]() uses `@hello-pangea/dnd` for session reordering:
*   **DragDropContext**: Wraps the list to handle `onDragEnd` [app/components/chat-list.tsx:135]().
*   **Droppable**: Defines the `chat-list` area [app/components/chat-list.tsx:136]().
*   **ChatItem**: A `Draggable` component representing a chat session [app/components/chat-list.tsx:46-103]().

Sources: [app/components/sidebar.tsx:65-137](), [app/components/chat-list.tsx:105-174]()

## Styling and Themes

NextChat uses SCSS modules to encapsulate styles.

### CSS Variable Integration

Components rely on global CSS variables for theming (e.g., `--white`, `--black`, `--primary`, `--card-shadow`) [app/components/ui-lib.module.scss:4-6]().

### Layout Classes (ui-lib.module.scss)

| Class | Purpose | File Pointer |
| :--- | :--- | :--- |
| `.modal-container` | Defines modal width (80vw) and slide-in animation. | [app/components/ui-lib.module.scss:92-101]() |
| `.modal-container-max` | Overrides width to 95vw and height to 95vh. | [app/components/ui-lib.module.scss:103-114]() |
| `.toast-container` | Fixed at `bottom: 5vh` with `pointer-events: none`. | [app/components/ui-lib.module.scss:200-208]() |
| `.selector` | Full-screen overlay with `z-index: 999`. | [app/components/ui-lib.module.scss:301-312]() |

Sources: [app/components/ui-lib.module.scss:1-340](), [app/components/button.module.scss:1-82]()

## Visual Identity (Avatars)

The `Avatar` component [app/components/emoji.tsx:48-107]() dynamically selects icons based on the model name:
*   **OpenAI**: Triggered by "gpt", "o1", "dall-e" [app/components/emoji.tsx:54-62]().
*   **Claude**: Triggered by "claude" [app/components/emoji.tsx:67-68]().
*   **DeepSeek**: Triggered by "deepseek" [app/components/emoji.tsx:73-74]().
*   **Fallback**: Uses `EmojiAvatar` if no model is provided [app/components/emoji.tsx:102-106]().

Sources: [app/components/emoji.tsx:48-117]()

---

# Page: LLM Integration

# LLM Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [app/api/[provider]/[...path]/route.ts](app/api/[provider]/[...path]/route.ts)
- [app/api/auth.ts](app/api/auth.ts)
- [app/client/api.ts](app/client/api.ts)
- [app/client/platforms/alibaba.ts](app/client/platforms/alibaba.ts)
- [app/client/platforms/anthropic.ts](app/client/platforms/anthropic.ts)
- [app/client/platforms/baidu.ts](app/client/platforms/baidu.ts)
- [app/client/platforms/bytedance.ts](app/client/platforms/bytedance.ts)
- [app/client/platforms/glm.ts](app/client/platforms/glm.ts)
- [app/client/platforms/google.ts](app/client/platforms/google.ts)
- [app/client/platforms/iflytek.ts](app/client/platforms/iflytek.ts)
- [app/client/platforms/moonshot.ts](app/client/platforms/moonshot.ts)
- [app/client/platforms/openai.ts](app/client/platforms/openai.ts)
- [app/client/platforms/tencent.ts](app/client/platforms/tencent.ts)
- [app/client/platforms/xai.ts](app/client/platforms/xai.ts)
- [app/config/server.ts](app/config/server.ts)
- [app/constant.ts](app/constant.ts)
- [app/store/access.ts](app/store/access.ts)
- [app/utils/chat.ts](app/utils/chat.ts)

</details>



NextChat integrates with 15+ Large Language Model providers through a sophisticated abstraction system that enables seamless communication with diverse LLM services. The integration architecture consists of three main layers: an API abstraction framework, provider-specific implementations, and a server-side proxy system that handles authentication and request routing.

This page provides an overview of NextChat's LLM integration architecture. For detailed information, see:
- [Client API Architecture](#4.1) — Core interfaces and factory patterns.
- [Provider Implementations](#4.2) — Specific LLM provider integrations.
- [Server-Side Proxy & Authentication](#4.3) — Request routing and security.
- [Message Assembly & Context Management](#4.4) — Message preparation and memory.

## Overview

NextChat's LLM integration supports major providers including OpenAI/Azure, Google Gemini, Anthropic Claude, and numerous Chinese LLM services. The system abstracts provider-specific implementation details behind a unified interface, allowing users to switch between different models and services without changing their workflow.

### Supported Providers

| Provider | Implementation | Base URL Constant | Service Provider Enum |
|----------|---------------|-------------------|------------------|
| OpenAI | `ChatGPTApi` | `OPENAI_BASE_URL` | `ServiceProvider.OpenAI` |
| Azure OpenAI | `ChatGPTApi` | - | `ServiceProvider.Azure` |
| Google Gemini | `GeminiProApi` | `GEMINI_BASE_URL` | `ServiceProvider.Google` |
| Anthropic Claude | `ClaudeApi` | `ANTHROPIC_BASE_URL` | `ServiceProvider.Anthropic` |
| Baidu Ernie | `ErnieApi` | `BAIDU_BASE_URL` | `ServiceProvider.Baidu` |
| ByteDance Doubao | `DoubaoApi` | `BYTEDANCE_BASE_URL` | `ServiceProvider.ByteDance` |
| Alibaba Qwen | `QwenApi` | `ALIBABA_BASE_URL` | `ServiceProvider.Alibaba` |
| Moonshot | `MoonshotApi` | `MOONSHOT_BASE_URL` | `ServiceProvider.Moonshot` |
| iFlytek Spark | `SparkApi` | `IFLYTEK_BASE_URL` | `ServiceProvider.Iflytek` |
| DeepSeek | `DeepSeekApi` | `DEEPSEEK_BASE_URL` | `ServiceProvider.DeepSeek` |
| xAI Grok | `XAIApi` | `XAI_BASE_URL` | `ServiceProvider.XAI` |
| ChatGLM | `ChatGLMApi` | `CHATGLM_BASE_URL` | `ServiceProvider.ChatGLM` |
| SiliconFlow | `SiliconflowApi` | `SILICONFLOW_BASE_URL` | `ServiceProvider.SiliconFlow` |
| 302.AI | `Ai302Api` | `AI302_BASE_URL` | `ServiceProvider["302.AI"]` |

Sources: [app/constant.ts:14-39](), [app/constant.ts:120-137](), [app/client/api.ts:14-27]()

## Architecture Overview

### LLM Integration Architecture

```mermaid
graph TD
    subgraph "Client Layer"
        UI["Chat UI Components"]
        CHAT_STORE["useChatStore"]
        ACCESS_STORE["useAccessStore"]
    end
    
    subgraph "API Abstraction Layer"
        CLIENT_API["ClientApi Class"]
        LLM_API["LLMApi Interface"]
    end
    
    subgraph "Provider Implementations"
        CHATGPT["ChatGPTApi"]
        GEMINI["GeminiProApi"]
        CLAUDE["ClaudeApi"]
        QWEN["QwenApi"]
        DOUBAO["DoubaoApi"]
        OTHER_IMPLS["...Other APIs"]
    end
    
    subgraph "Server-Side Proxies"
        PROXY_ROUTE["/api/[provider]/[...path]"]
        AUTH_FUNC["auth() function"]
    end
    
    subgraph "External LLM Services"
        OPENAI_API["OpenAI API"]
        GOOGLE_API["Google AI API"]
        CHINESE_APIS["Chinese LLM APIs"]
    end
    
    UI --> CHAT_STORE
    CHAT_STORE --> CLIENT_API
    ACCESS_STORE --> CLIENT_API
    
    CLIENT_API --> LLM_API
    
    LLM_API --> CHATGPT
    LLM_API --> GEMINI
    LLM_API --> CLAUDE
    LLM_API --> QWEN
    LLM_API --> DOUBAO
    LLM_API --> OTHER_IMPLS
    
    CHATGPT --> PROXY_ROUTE
    GEMINI --> PROXY_ROUTE
    CLAUDE --> PROXY_ROUTE
    
    PROXY_ROUTE --> AUTH_FUNC
    AUTH_FUNC --> OPENAI_API
    AUTH_FUNC --> GOOGLE_API
    AUTH_FUNC --> CHINESE_APIS
```

Sources: [app/client/api.ts:136-183](), [app/constant.ts:59-78](), [app/api/auth.ts:27-129]()

### Core Components

The LLM integration system consists of three main layers:

#### 1. API Abstraction Framework
The `LLMApi` abstract class defines a unified interface that all provider implementations must follow. This ensures that the frontend can interact with any model using the same method signatures for `chat`, `speech`, and `usage`.

```typescript
export abstract class LLMApi {
  abstract chat(options: ChatOptions): Promise<void>;
  abstract speech(options: SpeechOptions): Promise<ArrayBuffer>;
  abstract usage(): Promise<LLMUsage>;
  abstract models(): Promise<LLMModel[]>;
}
```

The `ClientApi` class serves as a factory that instantiates the appropriate provider based on the `ModelProvider` enum.

Sources: [app/client/api.ts:108-113](), [app/client/api.ts:136-183]()

#### 2. Provider Implementations
Each LLM service has a dedicated implementation class that extends `LLMApi`. These classes handle provider-specific request payloads, URL construction, and response parsing.
- `ChatGPTApi`: Implements OpenAI and Azure OpenAI protocols [app/client/platforms/openai.ts:82]().
- `GeminiProApi`: Implements Google's Generative Language API [app/client/platforms/google.ts:32]().
- `ClaudeApi`: Implements Anthropic's message protocol [app/client/platforms/anthropic.ts:76]().

#### 3. Server-Side Proxy System
For web deployments, NextChat uses a proxy system to avoid CORS issues and protect API keys. The routing is handled dynamically through `/api/[provider]/[...path]`.
- Authentication is enforced via the `auth` function [app/api/auth.ts:27]().
- Server-side environment variables are injected as fallback API keys if the user hasn't provided their own [app/api/auth.ts:57-114]().

## Request Flow

### Chat Request Flow

```mermaid
sequenceDiagram
    participant User
    participant Store["useChatStore"]
    participant ClientAPI["ClientApi"]
    participant LLMImpl["LLMApi Implementation"]
    participant APIProxy["/api/[provider]/..."]
    participant Auth["auth()"]
    participant LLMService["External LLM API"]

    User->>Store: "Submit Message"
    Store->>ClientAPI: "new ClientApi(provider)"
    ClientAPI->>LLMImpl: "llm.chat(options)"
    LLMImpl->>APIProxy: "fetch(path, payload)"
    APIProxy->>Auth: "auth(req, provider)"
    
    Note over Auth: Injects Server API Key if needed
    
    Auth->>LLMService: "Forward Request"
    LLMService-->>LLMImpl: "Stream SSE Chunks"
    LLMImpl-->>Store: "onUpdate(message)"
    Store-->>User: "Render Text"
```

The request flow leverages several key functions:
- `getHeaders()`: Builds authentication headers based on provider type [app/client/api.ts:244]().
- `stream()` / `streamWithThink()`: Utility functions to handle Server-Sent Events (SSE) and reasoning models [app/utils/chat.ts:175]().

Sources: [app/client/api.ts:244-366](), [app/api/auth.ts:27-129](), [app/utils/chat.ts:175-390]()

## Authentication and Configuration

### Authentication Logic
The `auth` function in `app/api/auth.ts` is the gatekeeper for all server-side requests. It checks for:
1. **Access Codes**: Validates the `CODE` environment variable against the user's provided access code [app/api/auth.ts:42]().
2. **User API Keys**: If the user provides their own key, it is passed through [app/api/auth.ts:122]().
3. **System API Keys**: If no user key is present, it injects the key configured on the server (e.g., `OPENAI_API_KEY`, `GOOGLE_API_KEY`) [app/api/auth.ts:69-114]().

### Configuration Management
- **Client-Side**: Managed by `useAccessStore`, which persists user keys and endpoint preferences [app/store/access.ts:156]().
- **Server-Side**: Managed by `getServerSideConfig`, which reads environment variables to control feature flags like `HIDE_USER_API_KEY` or `DISABLE_GPT4` [app/config/server.ts:132]().

Sources: [app/api/auth.ts:27-129](), [app/store/access.ts:156-283](), [app/config/server.ts:132-278]()

## Advanced Features

### Multimodal and Vision Support
NextChat automatically detects vision-capable models using regex patterns. When a vision model is active, images are pre-processed:
- `preProcessImageContent`: Converts image URLs to Base64 or handles uploads [app/utils/chat.ts:96]().
- `compressImage`: Reduces image size before sending to save tokens [app/utils/chat.ts:15]().

### Tool Integration (MCP & Plugins)
The integration layer supports tool calling by converting NextChat plugins into the format expected by the provider (e.g., OpenAI's `tools` or Google's `functionDeclarations`).
- `usePluginStore.getAsTools()`: Bridges the internal plugin state to the LLM-compatible tool definition [app/client/platforms/openai.ts:17]().

Sources: [app/utils/chat.ts:15-103](), [app/client/platforms/openai.ts:218-245]()

---

# Page: Client API Architecture

# Client API Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [app/api/[provider]/[...path]/route.ts](app/api/[provider]/[...path]/route.ts)
- [app/api/auth.ts](app/api/auth.ts)
- [app/api/common.ts](app/api/common.ts)
- [app/client/api.ts](app/client/api.ts)
- [app/client/controller.ts](app/client/controller.ts)
- [app/client/platforms/anthropic.ts](app/client/platforms/anthropic.ts)
- [app/client/platforms/google.ts](app/client/platforms/google.ts)
- [app/client/platforms/openai.ts](app/client/platforms/openai.ts)
- [app/config/server.ts](app/config/server.ts)
- [app/constant.ts](app/constant.ts)
- [app/store/access.ts](app/store/access.ts)
- [app/utils/chat.ts](app/utils/chat.ts)
- [app/utils/model.ts](app/utils/model.ts)

</details>



## Purpose and Scope

This document describes NextChat's client-side API architecture, which provides a unified abstraction layer for communicating with 15+ different LLM providers. The architecture uses the factory pattern to instantiate provider-specific implementations behind a common interface, enabling the application to switch between providers seamlessly without changing consumer code.

For server-side proxy logic and authentication middleware, see [Server-Side Proxy & Authentication](#4.3). For details on how messages are assembled before being sent to providers, see [Message Assembly & Context Management](#4.4).

## Architecture Overview

The client API architecture consists of three primary layers:

| Layer | Components | Responsibility |
|-------|------------|----------------|
| **Abstraction Layer** | `LLMApi` interface, `ClientApi` factory | Define common interface and instantiate providers |
| **Provider Layer** | `ChatGPTApi`, `GeminiProApi`, `ClaudeApi`, etc. | Implement provider-specific request/response logic |
| **Utility Layer** | `getHeaders()`, `getClientApi()`, streaming helpers | Provide cross-cutting concerns like auth and streaming |

The architecture enables NextChat to support providers with vastly different APIs (REST, streaming SSE, different authentication schemes) through a consistent interface that exposes four core operations: `chat()`, `speech()`, `usage()`, and `models()`.

**Sources:** [app/client/api.ts:108-113](), [app/constant.ts:120-164]()

## Core Abstractions

### LLMApi Interface

```mermaid
classDiagram
    class LLMApi {
        <<abstract>>
        +chat(options: ChatOptions) Promise~void~
        +speech(options: SpeechOptions) Promise~ArrayBuffer~
        +usage() Promise~LLMUsage~
        +models() Promise~LLMModel[]~
    }
    
    class ChatGPTApi {
        +path(path: string) string
        +extractMessage(res: any) any
        +chat(options: ChatOptions) Promise~void~
        +speech(options: SpeechOptions) Promise~ArrayBuffer~
        +usage() Promise~LLMUsage~
        +models() Promise~LLMModel[]~
    }
    
    class GeminiProApi {
        +path(path: string, shouldStream: boolean) string
        +extractMessage(res: any) string
        +chat(options: ChatOptions) Promise~void~
        +speech(options: SpeechOptions) Promise~ArrayBuffer~
        +usage() Promise~LLMUsage~
        +models() Promise~LLMModel[]~
    }
    
    class ClaudeApi {
        +path(path: string) string
        +extractMessage(res: any) string
        +chat(options: ChatOptions) Promise~void~
        +speech(options: SpeechOptions) Promise~ArrayBuffer~
        +usage() Promise~LLMUsage~
        +models() Promise~LLMModel[]~
    }
    
    class ErnieApi {
        +chat() Promise~void~
    }
    
    class DoubaoApi {
        +chat() Promise~void~
    }
    
    class QwenApi {
        +chat() Promise~void~
    }
    
    class DeepSeekApi {
        +chat() Promise~void~
    }
    
    LLMApi <|.. ChatGPTApi
    LLMApi <|.. GeminiProApi
    LLMApi <|.. ClaudeApi
    LLMApi <|.. ErnieApi
    LLMApi <|.. DoubaoApi
    LLMApi <|.. QwenApi
    LLMApi <|.. DeepSeekApi
```

The `LLMApi` abstract class defines the contract that all provider implementations must satisfy:

- **`chat(options: ChatOptions): Promise<void>`**: Primary method for sending messages and receiving responses. Handles both streaming and non-streaming modes. Returns void because it uses callbacks in `ChatOptions` to deliver responses incrementally [app/client/api.ts:109]().
- **`speech(options: SpeechOptions): Promise<ArrayBuffer>`**: Text-to-speech synthesis. Returns raw audio data as ArrayBuffer. Currently implemented by `ChatGPTApi` (OpenAI TTS) [app/client/api.ts:110]().
- **`usage(): Promise<LLMUsage>`**: Query account usage/billing information [app/client/api.ts:111]().
- **`models(): Promise<LLMModel[]>`**: List available models for the provider [app/client/api.ts:112]().

**Sources:** [app/client/api.ts:108-113](), [app/client/platforms/openai.ts:82-533](), [app/client/platforms/google.ts:32-317]()

### Request and Response Types

```typescript
// Core request types
interface ChatOptions {
  messages: RequestMessage[];
  config: LLMConfig;
  onUpdate?: (message: string, chunk: string) => void;
  onFinish: (message: string, responseRes: Response) => void;
  onError?: (err: Error) => void;
  onController?: (controller: AbortController) => void;
  onBeforeTool?: (tool: ChatMessageTool) => void;
  onAfterTool?: (tool: ChatMessageTool) => void;
}

interface RequestMessage {
  role: MessageRole;
  content: string | MultimodalContent[];
}

interface LLMConfig {
  model: string;
  providerName?: string;
  temperature?: number;
  top_p?: number;
  stream?: boolean;
  presence_penalty?: number;
  frequency_penalty?: number;
}
```

The callback-based design allows streaming responses to be delivered incrementally via `onUpdate()`, with `onFinish()` called when complete. `onController()` provides access to the `AbortController` for request cancellation [app/client/api.ts:76-86]().

**Sources:** [app/client/api.ts:36-86](), [app/client/api.ts:49-65]()

## ClientApi Factory

### Factory Pattern Implementation

```mermaid
graph TB
    getClientApi["getClientApi(provider: ServiceProvider)"]
    ClientApi["new ClientApi(modelProvider: ModelProvider)"]
    
    ServiceProvider_OpenAI["ServiceProvider.OpenAI"]
    ServiceProvider_Google["ServiceProvider.Google"]
    ServiceProvider_Anthropic["ServiceProvider.Anthropic"]
    ServiceProvider_Baidu["ServiceProvider.Baidu"]
    ServiceProvider_ByteDance["ServiceProvider.ByteDance"]
    ServiceProvider_Alibaba["ServiceProvider.Alibaba"]
    ServiceProvider_Moonshot["ServiceProvider.Moonshot"]
    ServiceProvider_DeepSeek["ServiceProvider.DeepSeek"]
    ServiceProvider_XAI["ServiceProvider.XAI"]
    
    ModelProvider_GPT["ModelProvider.GPT"]
    ModelProvider_GeminiPro["ModelProvider.GeminiPro"]
    ModelProvider_Claude["ModelProvider.Claude"]
    ModelProvider_Ernie["ModelProvider.Ernie"]
    ModelProvider_Doubao["ModelProvider.Doubao"]
    ModelProvider_Qwen["ModelProvider.Qwen"]
    ModelProvider_Moonshot["ModelProvider.Moonshot"]
    ModelProvider_DeepSeek["ModelProvider.DeepSeek"]
    ModelProvider_XAI["ModelProvider.XAI"]
    
    ChatGPTApi_Instance["new ChatGPTApi()"]
    GeminiProApi_Instance["new GeminiProApi()"]
    ClaudeApi_Instance["new ClaudeApi()"]
    ErnieApi_Instance["new ErnieApi()"]
    DoubaoApi_Instance["new DoubaoApi()"]
    QwenApi_Instance["new QwenApi()"]
    MoonshotApi_Instance["new MoonshotApi()"]
    DeepSeekApi_Instance["new DeepSeekApi()"]
    XAIApi_Instance["new XAIApi()"]
    
    getClientApi --> ServiceProvider_OpenAI
    getClientApi --> ServiceProvider_Google
    getClientApi --> ServiceProvider_Anthropic
    getClientApi --> ServiceProvider_Baidu
    getClientApi --> ServiceProvider_ByteDance
    getClientApi --> ServiceProvider_Alibaba
    getClientApi --> ServiceProvider_Moonshot
    getClientApi --> ServiceProvider_DeepSeek
    getClientApi --> ServiceProvider_XAI
    
    ServiceProvider_OpenAI --> ModelProvider_GPT
    ServiceProvider_Google --> ModelProvider_GeminiPro
    ServiceProvider_Anthropic --> ModelProvider_Claude
    ServiceProvider_Baidu --> ModelProvider_Ernie
    ServiceProvider_ByteDance --> ModelProvider_Doubao
    ServiceProvider_Alibaba --> ModelProvider_Qwen
    ServiceProvider_Moonshot --> ModelProvider_Moonshot
    ServiceProvider_DeepSeek --> ModelProvider_DeepSeek
    ServiceProvider_XAI --> ModelProvider_XAI
    
    ModelProvider_GPT --> ClientApi
    ModelProvider_GeminiPro --> ClientApi
    ModelProvider_Claude --> ClientApi
    ModelProvider_Ernie --> ClientApi
    ModelProvider_Doubao --> ClientApi
    ModelProvider_Qwen --> ClientApi
    ModelProvider_Moonshot --> ClientApi
    ModelProvider_DeepSeek --> ClientApi
    ModelProvider_XAI --> ClientApi
    
    ClientApi --> ChatGPTApi_Instance
    ClientApi --> GeminiProApi_Instance
    ClientApi --> ClaudeApi_Instance
    ClientApi --> ErnieApi_Instance
    ClientApi --> DoubaoApi_Instance
    ClientApi --> QwenApi_Instance
    ClientApi --> MoonshotApi_Instance
    ClientApi --> DeepSeekApi_Instance
    ClientApi --> XAIApi_Instance
```

The `ClientApi` class acts as a factory that instantiates the appropriate provider implementation:

1. **`getClientApi(provider: ServiceProvider)`**: Top-level factory function (located in `app/client/api.ts`) that maps `ServiceProvider` enum values to `ModelProvider` enum values and returns a configured `ClientApi` instance.
2. **`ClientApi` constructor**: Takes a `ModelProvider` and instantiates the corresponding `LLMApi` implementation [app/client/api.ts:139-183](). The `llm` property holds the active provider instance.

**Sources:** [app/client/api.ts:136-183](), [app/constant.ts:120-137](), [app/constant.ts:148-164]()

### Provider Mapping Table

| ServiceProvider | ModelProvider | LLMApi Implementation | Primary Use Case |
|----------------|---------------|----------------------|------------------|
| `OpenAI` | `GPT` | `ChatGPTApi` | OpenAI GPT models |
| `Azure` | `GPT` | `ChatGPTApi` | Azure OpenAI Service |
| `Google` | `GeminiPro` | `GeminiProApi` | Google Gemini models |
| `Anthropic` | `Claude` | `ClaudeApi` | Anthropic Claude models |
| `Baidu` | `Ernie` | `ErnieApi` | Baidu Wenxin models |
| `ByteDance` | `Doubao` | `DoubaoApi` | ByteDance Doubao models |
| `Alibaba` | `Qwen` | `QwenApi` | Alibaba Qwen models |
| `Tencent` | `Hunyuan` | `HunyuanApi` | Tencent Hunyuan models |
| `Moonshot` | `Moonshot` | `MoonshotApi` | Moonshot Kimi models |
| `Iflytek` | `Iflytek` | `SparkApi` | iFlytek Spark models |
| `DeepSeek` | `DeepSeek` | `DeepSeekApi` | DeepSeek models |
| `XAI` | `XAI` | `XAIApi` | xAI Grok models |
| `ChatGLM` | `ChatGLM` | `ChatGLMApi` | ChatGLM models |
| `SiliconFlow` | `SiliconFlow` | `SiliconflowApi` | SiliconFlow models |
| `302.AI` | `302.AI` | `Ai302Api` | 302.AI models |

**Sources:** [app/client/api.ts:139-182](), [app/constant.ts:120-164]()

## Provider Implementations

### ChatGPTApi (OpenAI/Azure)

The `ChatGPTApi` implementation serves both OpenAI and Azure OpenAI Service [app/client/platforms/openai.ts:2-82]().

**URL Construction (`path()` method):**
- **Azure**: Checks if path includes "deployments" [app/client/platforms/openai.ts:90]().
- **Custom Config**: Uses `openaiUrl` or `azureUrl` from `useAccessStore` if enabled [app/client/platforms/openai.ts:98]().
- **App Context**: If running as a native app, uses `OPENAI_BASE_URL` directly; otherwise uses `ApiPath.OpenAI` for proxying [app/client/platforms/openai.ts:102-104]().

**Special Model Handling:**
- **DALL-E 3**: Uses `DalleRequestPayload` with prompt, size, quality, and style [app/client/platforms/openai.ts:204-217]().
- **O1/O3/O4-mini**: Disables system messages, temperature (sets to 1), and penalty parameters [app/client/platforms/openai.ts:199-237]().
- **Vision**: Processes multimodal content (text + images) using `preProcessImageContent` [app/client/platforms/openai.ts:223]().

**Sources:** [app/client/platforms/openai.ts:82-533](), [app/client/platforms/openai.ts:85-122](), [app/client/platforms/openai.ts:186-430]()

### GeminiProApi (Google)

Key implementation details for Google Gemini:

- **Message Transformation**: Converts `assistant` → `model` and `system` → `user` [app/client/platforms/google.ts:122](). Merges consecutive messages with the same role to comply with Google's requirements [app/client/platforms/google.ts:128-139]().
- **Streaming**: Appends `?alt=sse` to the chat path [app/client/platforms/google.ts:56]().
- **Safety Settings**: Injects safety thresholds from `accessStore.googleSafetySettings` [app/client/platforms/google.ts:164-181]().

**Sources:** [app/client/platforms/google.ts:32-317](), [app/client/platforms/google.ts:91-290]()

### ClaudeApi (Anthropic)

Anthropic-specific implementation:

- **Strict Alternation**: Inserts fake assistant messages (`;`) between consecutive user/system messages to ensure role alternation [app/client/platforms/anthropic.ts:111-124]().
- **Multimodal**: Transforms base64 URLs into Anthropic's image source format [app/client/platforms/anthropic.ts:154-171]().
- **Headers**: Includes `anthropic-version` from `accessStore.anthropicApiVersion` [app/client/platforms/anthropic.ts:211]().

**Sources:** [app/client/platforms/anthropic.ts:76-414](), [app/client/platforms/anthropic.ts:86-341]()

## Request Processing Pipeline

### URL Construction Flow

```mermaid
sequenceDiagram
    participant Consumer as "Consumer Code"
    participant ClientApi as "ClientApi"
    participant Provider as "Provider Implementation"
    participant PathMethod as "path() Method"
    participant AccessStore as "useAccessStore"
    participant ClientConfig as "getClientConfig()"
    participant CloudflareUtil as "cloudflareAIGatewayUrl()"
    
    Consumer->>ClientApi: call chat()
    ClientApi->>Provider: llm.chat(options)
    Provider->>PathMethod: this.path(endpoint)
    PathMethod->>AccessStore: get useCustomConfig
    
    alt Custom Config Enabled
        PathMethod->>AccessStore: get custom URL (openaiUrl/azureUrl/etc)
        AccessStore-->>PathMethod: custom base URL
    else Default Config
        PathMethod->>ClientConfig: getClientConfig().isApp
        alt Desktop App
            ClientConfig-->>PathMethod: use direct URLs (OPENAI_BASE_URL)
        else Web App
            ClientConfig-->>PathMethod: use proxy paths (ApiPath.OpenAI)
        end
    end
    
    PathMethod->>PathMethod: normalize URL (remove trailing slash, add https)
    PathMethod->>CloudflareUtil: cloudflareAIGatewayUrl(fullPath)
    CloudflareUtil-->>PathMethod: transformed URL
    PathMethod-->>Provider: final request URL
```

**Sources:** [app/client/platforms/openai.ts:85-122](), [app/client/platforms/google.ts:33-60](), [app/client/platforms/anthropic.ts:389-413]()

### Authentication and Headers

```mermaid
graph TB
    getHeaders["getHeaders()"]
    getConfig["getConfig() (internal)"]
    
    AccessStore["useAccessStore"]
    ChatStore["useChatStore"]
    ClientConfig["getClientConfig()"]
    
    providerName["Determine provider from<br/>currentSession().mask.modelConfig"]
    
    apiKeySelection["Select API key based on provider:<br/>- googleApiKey<br/>- azureApiKey<br/>- anthropicApiKey<br/>- openaiApiKey<br/>- etc."]
    
    authHeader["Determine auth header:<br/>- Azure: 'api-key'<br/>- Anthropic: 'x-api-key'<br/>- Google: 'x-goog-api-key'<br/>- Default: 'Authorization'"]
    
    bearerToken["getBearerToken(apiKey, noBearer)"]
    
    headers["Return headers object:<br/>{<br/>  'Content-Type': 'application/json',<br/>  'Accept': 'application/json',<br/>  [authHeader]: bearerToken<br/>}"]
    
    accessCode["If no API key and access control enabled:<br/>Use 'nk-' + accessCode"]
    
    getHeaders --> getConfig
    getConfig --> AccessStore
    getConfig --> ChatStore
    getConfig --> providerName
    providerName --> apiKeySelection
    
    apiKeySelection --> authHeader
    authHeader --> bearerToken
    
    bearerToken --> headers
    
    apiKeySelection -.->|No API key| accessCode
    accessCode --> headers
```

The `getHeaders()` function constructs request headers with provider-specific authentication [app/client/api.ts:244-366]().

- **Auth Header Names**: Azure uses `api-key` [app/client/api.ts:265](), Anthropic uses `x-api-key` [app/client/api.ts:262](), Google uses `x-goog-api-key` [app/client/api.ts:261]().
- **Bearer Prefix**: Applied via `getBearerToken()` [app/client/api.ts:231-238]().
- **Access Control**: If no API key is provided, the system checks for an access code [app/client/api.ts:348-360]().

**Sources:** [app/client/api.ts:244-366](), [app/client/api.ts:231-242](), [app/store/access.ts:65-154]()

## Streaming and Response Handling

### Streaming Architecture

The `stream()` and `streamWithThink()` helpers in `app/utils/chat.ts` manage the server-sent events (SSE) lifecycle [app/utils/chat.ts:175-390]().

- **Animation**: `animateResponseText()` uses `requestAnimationFrame` to gradually release text chunks to the UI for a smoother experience [app/utils/chat.ts:198-220]().
- **Tool Execution**: Detected tool calls are executed via the `funcs` map. Results are then fed back into the request loop [app/utils/chat.ts:224-296]().

**Sources:** [app/utils/chat.ts:175-390](), [app/utils/chat.ts:392-667](), [app/client/platforms/openai.ts:306-404]()

### Response Extraction

Each provider implements `extractMessage()` to normalize the JSON response into a common format:
- **OpenAI**: Extracts `choices[0].message.content` or handles DALL-E image objects [app/client/platforms/openai.ts:124-146]().
- **Google**: Joins content parts into a single string [app/client/platforms/google.ts:61-86]().
- **Anthropic**: Extracts `content[0].text` [app/client/platforms/anthropic.ts:81-85]().

**Sources:** [app/client/platforms/openai.ts:124-146](), [app/client/platforms/google.ts:61-86](), [app/client/platforms/anthropic.ts:81-85]()

---

# Page: Provider Implementations

# Provider Implementations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [app/api/alibaba.ts](app/api/alibaba.ts)
- [app/api/anthropic.ts](app/api/anthropic.ts)
- [app/api/azure.ts](app/api/azure.ts)
- [app/api/baidu.ts](app/api/baidu.ts)
- [app/api/bytedance.ts](app/api/bytedance.ts)
- [app/api/deepseek.ts](app/api/deepseek.ts)
- [app/api/glm.ts](app/api/glm.ts)
- [app/api/google.ts](app/api/google.ts)
- [app/api/iflytek.ts](app/api/iflytek.ts)
- [app/api/moonshot.ts](app/api/moonshot.ts)
- [app/api/openai.ts](app/api/openai.ts)
- [app/api/stability.ts](app/api/stability.ts)
- [app/api/tencent/route.ts](app/api/tencent/route.ts)
- [app/api/xai.ts](app/api/xai.ts)
- [app/client/platforms/alibaba.ts](app/client/platforms/alibaba.ts)
- [app/client/platforms/anthropic.ts](app/client/platforms/anthropic.ts)
- [app/client/platforms/baidu.ts](app/client/platforms/baidu.ts)
- [app/client/platforms/bytedance.ts](app/client/platforms/bytedance.ts)
- [app/client/platforms/deepseek.ts](app/client/platforms/deepseek.ts)
- [app/client/platforms/glm.ts](app/client/platforms/glm.ts)
- [app/client/platforms/google.ts](app/client/platforms/google.ts)
- [app/client/platforms/iflytek.ts](app/client/platforms/iflytek.ts)
- [app/client/platforms/moonshot.ts](app/client/platforms/moonshot.ts)
- [app/client/platforms/openai.ts](app/client/platforms/openai.ts)
- [app/client/platforms/siliconflow.ts](app/client/platforms/siliconflow.ts)
- [app/client/platforms/tencent.ts](app/client/platforms/tencent.ts)
- [app/client/platforms/xai.ts](app/client/platforms/xai.ts)
- [app/components/emoji.tsx](app/components/emoji.tsx)
- [app/utils/chat.ts](app/utils/chat.ts)
- [app/utils/hmac.ts](app/utils/hmac.ts)
- [app/utils/tencent.ts](app/utils/tencent.ts)

</details>



This document covers the specific LLM provider implementations in NextChat, detailing how each AI service provider is integrated through the `LLMApi` interface. Each provider class implements unique API requirements, authentication mechanisms, request formatting, streaming protocols, and response parsing for their respective services.

All provider implementations are located in [app/client/platforms/]() and conform to the `LLMApi` interface defined in [app/client/api.ts](). For the abstraction layer that manages these providers, see page 4.1. For server-side routing and authentication, see page 4.3.

## Provider Architecture Overview

NextChat supports 13+ LLM providers through implementation classes in [app/client/platforms/](). Each class implements the `LLMApi` interface with provider-specific API logic, authentication, and streaming protocols.

**Provider Implementation Class Mapping**

```mermaid
graph TB
    subgraph providers["Provider Implementation Classes"]
        ChatGPTApi["ChatGPTApi"]
        GeminiProApi["GeminiProApi"]
        ClaudeApi["ClaudeApi"]
        DeepSeekApi["DeepSeekApi"]
        QwenApi["QwenApi"]
        DoubaoApi["DoubaoApi"]
        HunyuanApi["HunyuanApi"]
        ErnieApi["ErnieApi"]
        MoonshotApi["MoonshotApi"]
        ChatGLMApi["ChatGLMApi"]
        XAIApi["XAIApi"]
        SparkApi["SparkApi"]
        SiliconflowApi["SiliconflowApi"]
    end
    
    subgraph interface["LLMApi Interface"]
        pathMethod["path(path: string): string"]
        chatMethod["chat(options: ChatOptions): Promise<void>"]
        extractMethod["extractMessage(res: any): string | MultimodalContent[]"]
        modelsMethod["models(): Promise<LLMModel[]>"]
        usageMethod["usage(): Promise<LLMUsage>"]
        speechMethod["speech(options: SpeechOptions): Promise<ArrayBuffer>"]
    end
    
    ChatGPTApi --> pathMethod
    ChatGPTApi --> chatMethod
    ChatGPTApi --> extractMethod
    
    GeminiProApi --> pathMethod
    GeminiProApi --> chatMethod
    
    ClaudeApi --> pathMethod
    ClaudeApi --> chatMethod
    
    DeepSeekApi --> chatMethod
    SiliconflowApi --> chatMethod
```

**Provider File Locations**
| Provider | Class | File Path |
|----------|-------|-----------|
| OpenAI/Azure | `ChatGPTApi` | [app/client/platforms/openai.ts:82-533]() |
| Google Gemini | `GeminiProApi` | [app/client/platforms/google.ts:32-317]() |
| Anthropic Claude | `ClaudeApi` | [app/client/platforms/anthropic.ts:76-424]() |
| DeepSeek | `DeepSeekApi` | [app/client/platforms/deepseek.ts:28-253]() |
| SiliconFlow | `SiliconflowApi` | [app/client/platforms/siliconflow.ts:43-287]() |
| Alibaba Qwen | `QwenApi` | [app/client/platforms/alibaba.ts:61-300]() |
| ByteDance Doubao | `DoubaoApi` | [app/client/platforms/bytedance.ts:52-255]() |

**Sources:** [app/client/platforms/openai.ts:82](), [app/client/platforms/google.ts:32](), [app/client/platforms/anthropic.ts:76](), [app/client/platforms/deepseek.ts:28](), [app/client/platforms/siliconflow.ts:43](), [app/client/platforms/alibaba.ts:61](), [app/client/platforms/bytedance.ts:52]()

## Core Provider Methods

All provider implementations must implement the `LLMApi` interface. The interface specifies methods that handle endpoint construction, chat communication, response parsing, model listing, usage tracking, and speech synthesis.

| Method | Purpose | Implementation Requirements |
|--------|---------|---------------------------|
| `path(path: string): string` | Constructs full API endpoint URLs | Must handle `useCustomConfig`, default base URLs, and protocol prefixes |
| `chat(options: ChatOptions): Promise<void>` | Sends chat requests and streams responses | Must call `options.onUpdate()`, `options.onFinish()`, `options.onError()` |
| `extractMessage(res: any)` | Extracts message content from API responses | Returns `string` or `MultimodalContent[]` for image responses |
| `speech(options: SpeechOptions): Promise<ArrayBuffer>` | Converts text to audio | Returns audio data as `ArrayBuffer` |

**Sources:** [app/client/platforms/openai.ts:82-533](), [app/client/platforms/google.ts:32-317]()

## Provider Configuration and Routing

Each provider's `path()` method constructs API endpoint URLs using a consistent pattern: check for custom configuration, fall back to default URLs, and normalize protocols.

**URL Construction Flow**

```mermaid
graph TB
    pathMethod["path(path: string)"]
    getState["useAccessStore.getState()"]
    checkCustom["accessStore.useCustomConfig"]
    
    subgraph urlResolution["URL Resolution Priority"]
        customUrl["Custom URL<br/>(accessStore.openaiUrl)"]
        defaultUrl["Default Provider URL<br/>(OPENAI_BASE_URL)"]
        proxyPath["Proxy API Path<br/>(ApiPath.OpenAI)"]
    end
    
    normalize["Normalize URL<br/>(trim '/', add 'https://')"]
    finalUrl["Final Endpoint"]
    
    pathMethod --> getState
    getState --> checkCustom
    checkCustom -->|true| customUrl
    checkCustom -->|false| defaultUrl
    defaultUrl --> proxyPath
    
    customUrl --> normalize
    proxyPath --> normalize
    normalize --> finalUrl
```

**Implementation Pattern (OpenAI Example)**
```typescript
path(path: string): string {
  const accessStore = useAccessStore.getState();
  let baseUrl = "";
  if (accessStore.useCustomConfig) {
    baseUrl = isAzure ? accessStore.azureUrl : accessStore.openaiUrl;
  }
  if (baseUrl.length === 0) {
    const isApp = !!getClientConfig()?.isApp;
    baseUrl = isApp ? OPENAI_BASE_URL : ApiPath.OpenAI;
  }
  baseUrl = baseUrl.replace(/\/$/, "");
  if (!baseUrl.startsWith("http")) {
    baseUrl = "https://" + baseUrl;
  }
  return cloudflareAIGatewayUrl([baseUrl, path].join("/"));
}
```

**Sources:** [app/client/platforms/openai.ts:85-122](), [app/client/platforms/google.ts:33-60](), [app/client/platforms/deepseek.ts:31-56]()

## OpenAI/Azure Provider Implementation

The `ChatGPTApi` class handles OpenAI and Azure OpenAI services, including DALL-E 3, O1/O3 reasoning models, vision models, and speech synthesis.

### Request Payload Types
The implementation uses `RequestPayload` for standard chat and `DalleRequestPayload` for image generation [app/client/platforms/openai.ts:57-80]().

### Chat Method Flow
1. **Model Config Merge**: Merges global config with session and request overrides [app/client/platforms/openai.ts:187-194]().
2. **DALL-E 3 Logic**: If model is DALL-E 3, it prepares a prompt-only payload and returns a `b64_json` image [app/client/platforms/openai.ts:204-217]().
3. **O1/O3/O4-mini Handling**: Reasoning models have strict constraints: no system messages, fixed temperature (1), and use `max_completion_tokens` [app/client/platforms/openai.ts:199-202](), [app/client/platforms/openai.ts:229-242]().
4. **Vision Processing**: Uses `preProcessImageContent` to handle multimodal inputs [app/client/platforms/openai.ts:222-224]().
5. **Streaming**: Uses `streamWithThink` to handle responses, including reasoning tokens [app/client/platforms/openai.ts:314]().

**Sources:** [app/client/platforms/openai.ts:186-430](), [app/client/platforms/openai.ts:57-80]()

## Google Gemini Provider Implementation

The `GeminiProApi` class handles Google's specific message format and safety requirements.

### Message Transformation
Gemini requires alternating roles (user/model). Consecutive messages with the same role are merged [app/client/platforms/google.ts:128-139](). Roles are mapped: `assistant` -> `model`, `system` -> `user` [app/client/platforms/google.ts:122]().

### Safety Settings
Four categories (Harassment, Hate Speech, Sexually Explicit, Dangerous Content) are configured based on `accessStore.googleSafetySettings` [app/client/platforms/google.ts:164-181]().

**Sources:** [app/client/platforms/google.ts:91-140](), [app/client/platforms/google.ts:164-182]()

## Anthropic Claude Provider Implementation

The `ClaudeApi` class manages Anthropic's strict role alternation and multi-block content format.

### Role Alternation
Claude requires user and assistant roles to alternate. If two user messages are consecutive, a fake assistant message (`;`) is inserted between them [app/client/platforms/anthropic.ts:111-124]().

### Multimodal Format
Images are transformed into a `source` block containing `media_type` and `data` (base64) [app/client/platforms/anthropic.ts:161-170]().

**Sources:** [app/client/platforms/anthropic.ts:102-124](), [app/client/platforms/anthropic.ts:143-172]()

## Reasoning Model Implementations (DeepSeek, SiliconFlow, Alibaba)

Providers like DeepSeek and SiliconFlow support "thinking" tokens. They utilize `streamWithThink` in [app/utils/chat.ts:392-667]() to extract `reasoning_content` from the SSE stream and format it as a markdown blockquote [app/utils/chat.ts:595-649]().

### DeepSeek Message Filtering
DeepSeek requires that the first non-system message must be a user message. The implementation filters out any assistant messages that appear before the first user message [app/client/platforms/deepseek.ts:79-95]().

### Qwen (Alibaba) Implementation
`QwenApi` handles Alibaba's DashScope API. It supports vision models via `preProcessImageContentForAlibabaDashScope` [app/client/platforms/alibaba.ts:111]() and handles `reasoning_content` in its SSE parser [app/client/platforms/alibaba.ts:205-231]().

**Sources:** [app/client/platforms/deepseek.ts:79-95](), [app/client/platforms/alibaba.ts:107-118](), [app/utils/chat.ts:392-667]()

## Streaming and Tool Calling Implementation

Most providers use shared utilities `stream()` or `streamWithThink()` in [app/utils/chat.ts]().

### Tool Calling Loop
1. **Detection**: The `parseSSE` callback identifies `tool_calls` in the delta chunks [app/utils/chat.ts:446-474]().
2. **Execution**: Once the stream finishes, the `finish` function executes the corresponding tool from `usePluginStore` [app/utils/chat.ts:503-541]().
3. **Re-invocation**: The tool results are injected into the payload, and the chat API is called recursively to get the final response [app/utils/chat.ts:544-547]().

### Response Animation
To provide a smooth UI experience, `animateResponseText` uses `requestAnimationFrame` to "drip-feed" the accumulated text to the UI [app/utils/chat.ts:198-220]().

**Sources:** [app/utils/chat.ts:175-390](), [app/utils/chat.ts:392-667](), [app/utils/chat.ts:503-548]()

## Provider-Specific Considerations

### Model Avatar Mapping
The `Avatar` component in [app/components/emoji.tsx:48-107]() maps model names to provider icons (OpenAI, Gemini, Claude, Meta, Mistral, DeepSeek, etc.).

### Tencent Hunyuan & Baidu Ernie
- **Tencent**: Requires the `system` role to be at the very beginning; otherwise, it is converted to `user` [app/client/platforms/tencent.ts:102-106](). It also uses `capitalizeKeys` for its payload [app/client/platforms/tencent.ts:51-64]().
- **Baidu**: Requires an odd number of messages. If even, a spacer assistant/user message is inserted [app/client/platforms/baidu.ts:87-99]().

**Sources:** [app/components/emoji.tsx:48-107](), [app/client/platforms/tencent.ts:102-122](), [app/client/platforms/baidu.ts:87-99]()

---

# Page: Server-Side Proxy & Authentication

# Server-Side Proxy & Authentication

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [app/api/[provider]/[...path]/route.ts](app/api/[provider]/[...path]/route.ts)
- [app/api/auth.ts](app/api/auth.ts)
- [app/api/common.ts](app/api/common.ts)
- [app/api/config/route.ts](app/api/config/route.ts)
- [app/api/proxy.ts](app/api/proxy.ts)
- [app/client/api.ts](app/client/api.ts)
- [app/config/server.ts](app/config/server.ts)
- [app/constant.ts](app/constant.ts)
- [app/store/access.ts](app/store/access.ts)
- [app/utils/hooks.ts](app/utils/hooks.ts)
- [app/utils/model.ts](app/utils/model.ts)

</details>



## Purpose and Scope

This document explains NextChat's server-side proxy architecture and authentication system. The proxy intercepts all client requests to LLM providers, enforcing access control, injecting server-configured API keys, filtering model availability, and forwarding requests to the appropriate external services. This architecture enables centralized key management and multi-tenant deployments while maintaining security.

For information about client-side provider implementations and how they format requests, see [Provider Implementations](#4.2). For details about message assembly before requests reach the proxy, see [Message Assembly & Context Management](#4.4).

---

## Architecture Overview

The server-side proxy operates as a middleware layer between the client application and external LLM providers. All API requests flow through Next.js API routes, where authentication is enforced and server configuration is applied.

**Proxy Request Flow**

```mermaid
sequenceDiagram
    participant Client as "Client<br/>(Browser)"
    participant DynamicRoute as "/api/[provider]/[...path]"
    participant Auth as "auth()<br/>[app/api/auth.ts]"
    participant Handler as "Provider Handler<br/>(requestOpenai, etc)"
    participant CloudflareGW as "cloudflareAIGatewayUrl()<br/>[app/utils/cloudflare.ts]"
    participant LLM as "LLM Provider<br/>(OpenAI, etc)"
    
    Client->>DynamicRoute: POST /api/openai/v1/chat/completions<br/>Authorization: Bearer [key or code]
    DynamicRoute->>Auth: auth(req, ModelProvider)
    
    alt Has Access Code
        Auth->>Auth: Validate hashed code<br/>against ACCESS_CODES
    else Has API Key
        Auth->>Auth: Check HIDE_USER_API_KEY<br/>config
    end
    
    alt No User Key
        Auth->>Auth: Inject system API key<br/>from getServerSideConfig()
    end
    
    Auth-->>DynamicRoute: {error: false}
    
    DynamicRoute->>Handler: Provider-specific handler
    Handler->>Handler: Check model availability<br/>isModelNotavailableInServer()
    
    alt Model Blocked
        Handler-->>Client: 403 Forbidden
    end
    
    Handler->>CloudflareGW: Rebuild URL if gateway
    CloudflareGW-->>Handler: Modified URL
    Handler->>LLM: fetch(url, options)
    LLM-->>Handler: Response stream
    Handler-->>Client: Forward response
```

**Sources:** [app/api/[provider]/[...path]/route.ts:20-61](), [app/api/auth.ts:27-129](), [app/api/common.ts:9-186]()

---

## Dynamic Route System

NextChat uses Next.js dynamic routing to handle all provider-specific API requests through a single entry point: `/api/[provider]/[...path]`. This pattern enables extensibility while centralizing authentication and logging.

### Route Handler Dispatch

The main router at [app/api/[provider]/[...path]/route.ts:20-61]() matches the `provider` parameter against known `ApiPath` values and dispatches to the appropriate handler:

```mermaid
graph TB
    Client["Client Request"]
    Router["/api/[provider]/[...path]<br/>route.ts:20-61"]
    
    OpenAI["openaiHandler<br/>app/api/openai"]
    Azure["azureHandler<br/>app/api/azure"]
    Google["googleHandler<br/>app/api/google"]
    Anthropic["anthropicHandler<br/>app/api/anthropic"]
    Baidu["baiduHandler<br/>app/api/baidu"]
    ByteDance["bytedanceHandler<br/>app/api/bytedance"]
    Alibaba["alibabaHandler<br/>app/api/alibaba"]
    Moonshot["moonshotHandler<br/>app/api/moonshot"]
    Deepseek["deepseekHandler<br/>app/api/deepseek"]
    XAI["xaiHandler<br/>app/api/xai"]
    ChatGLM["chatglmHandler<br/>app/api/glm"]
    SiliconFlow["siliconflowHandler<br/>app/api/siliconflow"]
    AI302["ai302Handler<br/>app/api/302ai"]
    Proxy["proxyHandler<br/>app/api/proxy"]
    
    Client-->Router
    Router-->|"ApiPath.OpenAI"|OpenAI
    Router-->|"ApiPath.Azure"|Azure
    Router-->|"ApiPath.Google"|Google
    Router-->|"ApiPath.Anthropic"|Anthropic
    Router-->|"ApiPath.Baidu"|Baidu
    Router-->|"ApiPath.ByteDance"|ByteDance
    Router-->|"ApiPath.Alibaba"|Alibaba
    Router-->|"ApiPath.Moonshot"|Moonshot
    Router-->|"ApiPath.DeepSeek"|Deepseek
    Router-->|"ApiPath.XAI"|XAI
    Router-->|"ApiPath.ChatGLM"|ChatGLM
    Router-->|"ApiPath.SiliconFlow"|SiliconFlow
    Router-->|"ApiPath['302.AI']"|AI302
    Router-->|"default"|Proxy
```

### API Path Constants

Provider paths are defined in [app/constant.ts:59-78](). Each path maps to a specific handler function:

| API Path | Constant | Handler | Provider |
|----------|----------|---------|----------|
| `/api/openai` | `ApiPath.OpenAI` | `openaiHandler` | OpenAI |
| `/api/azure` | `ApiPath.Azure` | `azureHandler` | Azure OpenAI |
| `/api/google` | `ApiPath.Google` | `googleHandler` | Google Gemini |
| `/api/anthropic` | `ApiPath.Anthropic` | `anthropicHandler` | Anthropic Claude |
| `/api/baidu` | `ApiPath.Baidu` | `baiduHandler` | Baidu Ernie |
| `/api/bytedance` | `ApiPath.ByteDance` | `bytedanceHandler` | ByteDance Doubao |
| `/api/alibaba` | `ApiPath.Alibaba` | `alibabaHandler` | Alibaba Qwen |
| `/api/moonshot` | `ApiPath.Moonshot` | `moonshotHandler` | Moonshot |
| `/api/deepseek` | `ApiPath.DeepSeek` | `deepseekHandler` | DeepSeek |
| `/api/xai` | `ApiPath.XAI` | `xaiHandler` | xAI |
| `/api/chatglm` | `ApiPath.ChatGLM` | `chatglmHandler` | ChatGLM |
| `/api/siliconflow` | `ApiPath.SiliconFlow` | `siliconflowHandler` | SiliconFlow |
| `/api/302ai` | `ApiPath["302.AI"]` | `ai302Handler` | 302.AI |

The router runs on the edge runtime [app/api/[provider]/[...path]/route.ts:31]() for optimal performance and is deployed to preferred regions globally [app/api/[provider]/[...path]/route.ts:67-85]().

**Sources:** [app/api/[provider]/[...path]/route.ts:1-86](), [app/constant.ts:59-78]()

---

## Authentication Middleware

The `auth()` function at [app/api/auth.ts:27-129]() implements the core authentication and authorization logic. It distinguishes between access codes (for managed deployments) and user-provided API keys (for self-hosted deployments).

### Authentication Flow

```mermaid
flowchart TD
    Start["auth(req, modelProvider)<br/>app/api/auth.ts:27"]
    ExtractToken["Extract Authorization header<br/>app/api/auth.ts:28"]
    ParseToken["parseApiKey(authToken)<br/>app/api/auth.ts:17-25"]
    
    CheckPrefix{"Token starts with<br/>ACCESS_CODE_PREFIX?"}
    IsAccessCode["accessCode = token<br/>apiKey = empty"]
    IsApiKey["apiKey = token<br/>accessCode = empty"]
    
    HashCode["Hash access code<br/>md5.hash(accessCode)<br/>app/api/auth.ts:33"]
    
    CheckNeedCode{"serverConfig.needCode<br/>&& !codes.has(hash)<br/>&& !apiKey?"}
    ReturnError["Return {error: true,<br/>msg: 'wrong access code'}"]
    
    CheckHideKey{"serverConfig.hideUserApiKey<br/>&& apiKey exists?"}
    ReturnError2["Return {error: true,<br/>msg: 'not allowed'}"]
    
    CheckApiKey{"apiKey exists?"}
    UseUserKey["Use user's API key<br/>app/api/auth.ts:123"]
    
    InjectSystemKey["Get system API key<br/>based on modelProvider<br/>app/api/auth.ts:67-114"]
    SetHeader["req.headers.set<br/>Authorization: Bearer key<br/>app/api/auth.ts:118"]
    
    ReturnSuccess["Return {error: false}"]
    
    Start-->ExtractToken
    ExtractToken-->ParseToken
    ParseToken-->CheckPrefix
    
    CheckPrefix-->|"Yes (starts with 'nk-')"|IsAccessCode
    CheckPrefix-->|"No"|IsApiKey
    
    IsAccessCode-->HashCode
    HashCode-->CheckNeedCode
    IsApiKey-->CheckNeedCode
    
    CheckNeedCode-->|"Yes"|ReturnError
    CheckNeedCode-->|"No"|CheckHideKey
    
    CheckHideKey-->|"Yes"|ReturnError2
    CheckHideKey-->|"No"|CheckApiKey
    
    CheckApiKey-->|"Yes"|UseUserKey
    CheckApiKey-->|"No"|InjectSystemKey
    
    InjectSystemKey-->SetHeader
    SetHeader-->ReturnSuccess
    UseUserKey-->ReturnSuccess
```

### Access Code Format

Access codes are prefixed with `nk-` (defined as `ACCESS_CODE_PREFIX` in [app/constant.ts:108]()). When the `CODE` environment variable is set, it is split by commas, trimmed, and hashed using MD5 to create the `ACCESS_CODES` set [app/config/server.ts:103-114]().

The `parseApiKey()` function [app/api/auth.ts:17-25]() determines whether the token is an access code or an API key:

```typescript
function parseApiKey(bearToken: string) {
  const token = bearToken.trim().replaceAll("Bearer ", "").trim();
  const isApiKey = !token.startsWith(ACCESS_CODE_PREFIX);

  return {
    accessCode: isApiKey ? "" : token.slice(ACCESS_CODE_PREFIX.length),
    apiKey: isApiKey ? token : "",
  };
}
```

### System API Key Injection

When no user API key is provided, the middleware injects the appropriate system API key based on the `modelProvider` parameter [app/api/auth.ts:67-114](). This switch statement maps each provider to its corresponding environment variable:

| Provider | System API Key Source |
|----------|----------------------|
| `ModelProvider.Stability` | `serverConfig.stabilityApiKey` |
| `ModelProvider.GeminiPro` | `serverConfig.googleApiKey` |
| `ModelProvider.Claude` | `serverConfig.anthropicApiKey` |
| `ModelProvider.Doubao` | `serverConfig.bytedanceApiKey` |
| `ModelProvider.Ernie` | `serverConfig.baiduApiKey` |
| `ModelProvider.Qwen` | `serverConfig.alibabaApiKey` |
| `ModelProvider.Moonshot` | `serverConfig.moonshotApiKey` |
| `ModelProvider.Iflytek` | `serverConfig.iflytekApiKey + ":" + serverConfig.iflytekApiSecret` |
| `ModelProvider.DeepSeek` | `serverConfig.deepseekApiKey` |
| `ModelProvider.XAI` | `serverConfig.xaiApiKey` |
| `ModelProvider.ChatGLM` | `serverConfig.chatglmApiKey` |
| `ModelProvider.SiliconFlow` | `serverConfig.siliconFlowApiKey` |
| `ModelProvider.GPT` (default) | Azure: `serverConfig.azureApiKey`<br/>OpenAI: `serverConfig.apiKey` |

The `getApiKey()` function [app/config/server.ts:116-130]() supports comma-separated API keys and randomly selects one for load balancing.

**Sources:** [app/api/auth.ts:1-130](), [app/config/server.ts:103-130](), [app/constant.ts:108]()

---

## Request Proxying

The `requestOpenai()` function at [app/api/common.ts:9-186]() implements the core proxy logic for OpenAI and Azure OpenAI requests. Other providers have similar handlers but this is the most comprehensive example.

### Proxy Processing Pipeline

```mermaid
flowchart TD
    Start["requestOpenai(req)<br/>app/api/common.ts:9"]
    DetectAzure["Detect Azure deployment<br/>req.pathname includes<br/>'azure/deployments'<br/>app/api/common.ts:12"]
    
    ExtractAuth["Extract Authorization<br/>authValue<br/>app/api/common.ts:14-28"]
    SetAuthHeader["Set authHeaderName<br/>Azure: 'api-key'<br/>OpenAI: 'Authorization'<br/>app/api/common.ts:24-27"]
    
    BuildPath["Parse and rebuild path<br/>replaceAll('/api/openai/', '')<br/>app/api/common.ts:30"]
    
    GetBaseUrl["Get baseUrl from<br/>serverConfig.azureUrl or<br/>serverConfig.baseUrl<br/>app/api/common.ts:32-41"]
    
    AzurePathLogic["Azure: Special path handling<br/>deployments/{name}/...<br/>?api-version={version}<br/>app/api/common.ts:53-88"]
    
    CheckCustomModels{"serverConfig.customModels<br/>exists?<br/>app/api/common.ts:112"}
    
    ParseBody["Parse request body<br/>await req.text()<br/>app/api/common.ts:114"]
    
    ExtractModel["Extract model from body<br/>JSON.parse(clonedBody)<br/>app/api/common.ts:117"]
    
    CheckAvailability["isModelNotavailableInServer(<br/>customModels, model, providers)<br/>app/api/common.ts:121-129"]
    
    Return403{"Model not available?"}
    Error403["Return 403<br/>'not allowed to use model'<br/>app/api/common.ts:131-139"]
    
    BuildFetchUrl["cloudflareAIGatewayUrl(<br/>baseUrl + path)<br/>app/api/common.ts:91"]
    
    SetHeaders["Set fetch headers:<br/>- Content-Type<br/>- Cache-Control<br/>- Authorization<br/>- OpenAI-Organization<br/>app/api/common.ts:93-109"]
    
    SetTimeout["Set 10-minute timeout<br/>controller.abort()<br/>app/api/common.ts:46-51"]
    
    Fetch["fetch(fetchUrl, fetchOptions)<br/>app/api/common.ts:147"]
    
    ModifyHeaders["Modify response headers:<br/>- Delete www-authenticate<br/>- Set X-Accel-Buffering: no<br/>- Delete content-encoding<br/>app/api/common.ts:160-176"]
    
    ReturnResponse["Return new Response<br/>(res.body, headers)<br/>app/api/common.ts:178-182"]
    
    Start-->DetectAzure
    DetectAzure-->ExtractAuth
    ExtractAuth-->SetAuthHeader
    SetAuthHeader-->BuildPath
    BuildPath-->GetBaseUrl
    GetBaseUrl-->AzurePathLogic
    AzurePathLogic-->CheckCustomModels
    
    CheckCustomModels-->|"Yes"|ParseBody
    CheckCustomModels-->|"No"|BuildFetchUrl
    
    ParseBody-->ExtractModel
    ExtractModel-->CheckAvailability
    CheckAvailability-->Return403
    
    Return403-->|"Yes"|Error403
    Return403-->|"No"|BuildFetchUrl
    
    BuildFetchUrl-->SetHeaders
    SetHeaders-->SetTimeout
    SetTimeout-->Fetch
    Fetch-->ModifyHeaders
    ModifyHeaders-->ReturnResponse
```

### Azure Deployment Handling

Azure OpenAI requires special URL construction. The proxy extracts the deployment name from the path and reconstructs it with the API version [app/api/common.ts:53-88]():

1. Extract `api-version` from query parameters or use `serverConfig.azureApiVersion`.
2. Remove `/deployments` suffix from base URL.
3. Rebuild path: `deployments/{name}/chat/completions?api-version={version}`.
4. If `CUSTOM_MODELS` contains the model without a display name and `AZURE_URL` includes `{deploy-id}`, use that deployment ID.

### Header Manipulation

The proxy performs several header modifications to ensure compatibility [app/api/common.ts:160-176]():

| Header | Action | Reason |
|--------|--------|--------|
| `www-authenticate` | Delete | Prevent browser credential prompts. |
| `X-Accel-Buffering` | Set to `no` | Disable nginx buffering for streaming. |
| `content-encoding` | Delete | Prevent brotli decoding conflicts with Vercel's gzip. |
| `OpenAI-Organization` | Conditional delete | Remove if not configured on server [app/api/common.ts:168-170](). |

### Timeout Handling

A 10-minute abort timeout is set to prevent hanging requests [app/api/common.ts:46-51]():

```typescript
const timeoutId = setTimeout(
  () => {
    controller.abort();
  },
  10 * 60 * 1000,
);
```

The timeout is cleared in the finally block [app/api/common.ts:183-185]().

**Sources:** [app/api/common.ts:9-186]()

---

## Model Availability Filtering

The server enforces model availability rules through the `isModelNotavailableInServer()` function at [app/utils/model.ts:230-258](). This prevents users from accessing models that have been explicitly disabled or not enabled via the `CUSTOM_MODELS` environment variable.

### Filtering Logic

```mermaid
flowchart TD
    Start["isModelNotavailableInServer(<br/>customModels, modelName, providerNames)<br/>app/utils/model.ts:230"]
    
    CheckGPT4{"DISABLE_GPT4 === '1'<br/>&& isGPT4Model(modelName)?<br/>app/utils/model.ts:236-240"}
    ReturnTrue1["return true<br/>(model blocked)"]
    
    BuildTable["collectModelTable(<br/>DEFAULT_MODELS,<br/>customModels)<br/>app/utils/model.ts:243"]
    
    NormalizeProviders["Convert providerNames<br/>to array<br/>app/utils/model.ts:245-247"]
    
    LoopProviders["For each providerName<br/>app/utils/model.ts:248"]
    
    CheckByteDance{"providerName ===<br/>ServiceProvider.ByteDance?<br/>app/utils/model.ts:250-252"}
    
    FindByName["Find model by name<br/>in modelTable values<br/>app/utils/model.ts:251"]
    CheckNameAvailable{"model.available<br/>=== true?"}
    
    BuildFullName["fullName =<br/>modelName@providerName<br/>app/utils/model.ts:254"]
    CheckTableAvailable{"modelTable[fullName]<br/>.available === true?<br/>app/utils/model.ts:255"}
    ReturnFalse["return false<br/>(model allowed)"]
    
    ReturnTrue2["return true<br/>(model blocked)"]
    
    Start-->CheckGPT4
    CheckGPT4-->|"Yes"|ReturnTrue1
    CheckGPT4-->|"No"|BuildTable
    
    BuildTable-->NormalizeProviders
    NormalizeProviders-->LoopProviders
    
    LoopProviders-->CheckByteDance
    CheckByteDance-->|"Yes"|FindByName
    CheckByteDance-->|"No"|BuildFullName
    
    FindByName-->CheckNameAvailable
    CheckNameAvailable-->|"Yes"|ReturnFalse
    CheckNameAvailable-->|"No"|BuildFullName
    
    BuildFullName-->CheckTableAvailable
    CheckTableAvailable-->|"Yes"|ReturnFalse
    CheckTableAvailable-->|"No"|ReturnTrue2
```

### CUSTOM_MODELS Syntax

The `CUSTOM_MODELS` environment variable supports a comma-separated list of model rules [app/utils/model.ts:77-133]():

| Syntax | Effect | Example |
|--------|--------|---------|
| `+model` | Enable specific model | `+gpt-4` |
| `-model` | Disable specific model | `-gpt-3.5-turbo` |
| `model=displayName` | Rename model display | `gpt-4=GPT-4` |
| `model@provider` | Target specific provider | `gpt-4@openai` |
| `all` | Enable/Disable all models | `-all` |

The `collectModelTable()` function processes these rules sequentially [app/utils/model.ts:51-136]():

1. Start with `DEFAULT_MODELS` from [app/constant.ts:746-912]().
2. Apply each custom model rule.
3. If model exists in table, update its `available` flag.
4. If model doesn't exist, create new entry with custom provider.

### Integration with Request Proxy

The proxy checks model availability before forwarding requests [app/api/common.ts:121-140]():

```typescript
if (
  isModelNotavailableInServer(
    serverConfig.customModels,
    jsonBody?.model as string,
    [
      ServiceProvider.OpenAI,
      ServiceProvider.Azure,
      jsonBody?.model as string,
    ],
  )
) {
  return NextResponse.json(
    {
      error: true,
      message: `you are not allowed to use ${jsonBody?.model} model`,
    },
    {
      status: 403,
    },
  );
}
```

**Sources:** [app/utils/model.ts:230-258](), [app/utils/model.ts:51-136](), [app/api/common.ts:112-144]()

---

## Server Configuration Exposure

The `/api/config` endpoint [app/api/config/route.ts:1-32]() exposes a safe subset of server configuration to clients. This allows the frontend to adapt its behavior based on server policies without revealing sensitive information.

### DANGER_CONFIG Structure

The `DANGER_CONFIG` object [app/api/config/route.ts:9-18]() contains only non-sensitive configuration:

```typescript
const DANGER_CONFIG = {
  needCode: serverConfig.needCode,
  hideUserApiKey: serverConfig.hideUserApiKey,
  disableGPT4: serverConfig.disableGPT4,
  hideBalanceQuery: serverConfig.hideBalanceQuery,
  disableFastLink: serverConfig.disableFastLink,
  customModels: serverConfig.customModels,
  defaultModel: serverConfig.defaultModel,
  visionModels: serverConfig.visionModels,
};
```

| Field | Type | Description |
|-------|------|-------------|
| `needCode` | `boolean` | Whether access codes are required. |
| `hideUserApiKey` | `boolean` | Whether user API key input is disabled. |
| `disableGPT4` | `boolean` | Whether GPT-4 models are blocked. |
| `hideBalanceQuery` | `boolean` | Whether balance queries are disabled. |
| `disableFastLink` | `boolean` | Whether URL-based settings are disabled. |
| `customModels` | `string` | Model availability rules. |
| `defaultModel` | `string` | Default model for new chats. |
| `visionModels` | `string` | Custom vision model list. |

### Client-Side Configuration Fetching

The `useAccessStore` fetches this configuration on initialization [app/store/access.ts:252-283]():

```mermaid
sequenceDiagram
    participant Store as "useAccessStore"
    participant Fetch as "fetch('/api/config')"
    participant Server as "/api/config endpoint"
    participant Config as "DANGER_CONFIG"
    
    Store->>Store: Check fetchState<br/>[app/store/access.ts:253]
    Store->>Fetch: POST /api/config<br/>with getHeaders()<br/>[app/store/access.ts:255-261]
    Fetch->>Server: Request
    Server->>Config: Read DANGER_CONFIG<br/>[app/api/config/route.ts:9-18]
    Config-->>Server: Config object
    Server-->>Fetch: JSON response
    Fetch->>Fetch: Parse defaultModel<br/>extract provider<br/>[app/store/access.ts:264-269]
    Fetch->>Store: Update DEFAULT_CONFIG<br/>[app/store/access.ts:267-268]
    Fetch->>Store: set(() => ({ ...res }))<br/>[app/store/access.ts:275]
    Store->>Store: fetchState = 2<br/>[app/store/access.ts:281]
```

The fetched configuration is stored in the access store and used throughout the application to:
- Show/hide API key input fields (based on `hideUserApiKey`).
- Filter available models (based on `customModels`).
- Set default selections (based on `defaultModel`).
- Enable/disable features (based on various flags).

The configuration is fetched only once per session (tracked by `fetchState` [app/store/access.ts:29]()) and only in non-export builds [app/store/access.ts:253]().

**Sources:** [app/api/config/route.ts:1-32](), [app/store/access.ts:252-283]()

---

## Cloudflare AI Gateway Integration

NextChat supports routing requests through Cloudflare AI Gateway for analytics, caching, and rate limiting. The `cloudflareAIGatewayUrl()` function [app/utils/cloudflare.ts:1-26]() rebuilds URLs when the gateway is detected.

### URL Rewriting Logic

The function detects gateway URLs by checking for `gateway.ai.cloudflare.com` in the hostname [app/utils/cloudflare.ts:6](). Depending on the provider type embedded in the path, it restructures the URL to remove redundant path segments:

```mermaid
flowchart TD
    Start["cloudflareAIGatewayUrl(fetchUrl)<br/>app/utils/cloudflare.ts:1"]
    SplitPath["Split fetchUrl by '/'<br/>paths = fetchUrl.split('/')<br/>app/utils/cloudflare.ts:5"]
    
    CheckGateway{"paths[2] ===<br/>'gateway.ai.cloudflare.com'?<br/>app/utils/cloudflare.ts:6"}
    
    CheckAzure{"paths[6] ===<br/>'azure-openai'?<br/>app/utils/cloudflare.ts:9"}
    RebuildAzure["Rebuild Azure URL:<br/>paths[0-7] + paths[-3:]<br/>app/utils/cloudflare.ts:11"]
    
    CheckOpenAI{"paths[6] ===<br/>'openai'?<br/>app/utils/cloudflare.ts:14"}
    RebuildOpenAI["Rebuild OpenAI URL:<br/>paths[0-6] + paths[-2:]<br/>app/utils/cloudflare.ts:16"]
    
    CheckAnthropic{"paths[6] ===<br/>'anthropic'?<br/>app/utils/cloudflare.ts:19"}
    RebuildAnthropic["Rebuild Anthropic URL:<br/>paths[0-6] + paths[-2:]<br/>app/utils/cloudflare.ts:22"]
    
    ReturnUrl["return fetchUrl"]
    
    Start-->SplitPath
    SplitPath-->CheckGateway
    
    CheckGateway-->|"No"|ReturnUrl
    CheckGateway-->|"Yes"|CheckAzure
    
    CheckAzure-->|"Yes"|RebuildAzure
    CheckAzure-->|"No"|CheckOpenAI
    
    CheckOpenAI-->|"Yes"|RebuildOpenAI
    CheckOpenAI-->|"No"|CheckAnthropic
    
    CheckAnthropic-->|"Yes"|RebuildAnthropic
    CheckAnthropic-->|"No"|ReturnUrl
    
    RebuildAzure-->ReturnUrl
    RebuildOpenAI-->ReturnUrl
    RebuildAnthropic-->ReturnUrl
```

### Gateway URL Formats

The function handles three provider-specific gateway URL formats:

- **Azure OpenAI**: Rebuilds by taking `paths[0-7]` and appending the last three segments [app/utils/cloudflare.ts:11]().
- **OpenAI**: Rebuilds by taking `paths[0-6]` and appending the last two segments [app/utils/cloudflare.ts:16]().
- **Anthropic**: Rebuilds by taking `paths[0-6]` and appending the last two segments [app/utils/cloudflare.ts:22]().

The function is called by the proxy before making external requests [app/api/common.ts:91]():

```typescript
const fetchUrl = cloudflareAIGatewayUrl(`${baseUrl}/${path}`);
```

**Sources:** [app/utils/cloudflare.ts:1-26](), [app/api/common.ts:91]()

---

## Client-Side Header Assembly

While the server handles authentication and proxying, the client constructs initial request headers using the `getHeaders()` function at [app/client/api.ts:244-366]().

### Header Construction Logic

```mermaid
flowchart TD
    Start["getHeaders(ignoreHeaders)<br/>app/client/api.ts:244"]
    
    GetStores["Get accessStore and chatStore<br/>app/client/api.ts:245-246"]
    
    InitHeaders["Initialize headers:<br/>Content-Type: application/json<br/>Accept: application/json<br/>app/client/api.ts:247-253"]
    
    GetConfig["getConfig(): Determine provider<br/>and get corresponding API key<br/>app/client/api.ts:257-318"]
    
    CheckBaidu{"isBaidu && isApp?<br/>app/client/api.ts:348"}
    ReturnEarly["return headers<br/>(no auth for Baidu in app)"]
    
    DetermineAuthHeader["getAuthHeader():<br/>Azure: 'api-key'<br/>Anthropic: 'x-api-key'<br/>Google: 'x-goog-api-key'<br/>Default: 'Authorization'<br/>app/client/api.ts:320-328"]
    
    GetBearerToken["getBearerToken(apiKey, noBearer):<br/>noBearer for Azure/Anthropic/Google<br/>app/client/api.ts:352-355"]
    
    CheckApiKey{"apiKey exists?<br/>app/client/api.ts:357"}
    
    SetApiKey["headers[authHeader] = bearerToken<br/>app/client/api.ts:358"]
    
    CheckAccessControl{"enabledAccessControl &&<br/>validString(accessCode)?<br/>app/client/api.ts:359"}
    
    SetAccessCode["headers['Authorization'] =<br/>Bearer nk-{accessCode}<br/>app/client/api.ts:360-362"]
    
    ReturnHeaders["return headers<br/>app/client/api.ts:365"]
    
    Start-->GetStores
    GetStores-->InitHeaders
    InitHeaders-->GetConfig
    GetConfig-->CheckBaidu
    
    CheckBaidu-->|"Yes"|ReturnEarly
    CheckBaidu-->|"No"|DetermineAuthHeader
    
    DetermineAuthHeader-->GetBearerToken
    GetBearerToken-->CheckApiKey
    
    CheckApiKey-->|"Yes"|SetApiKey
    CheckApiKey-->|"No"|CheckAccessControl
    
    SetApiKey-->ReturnHeaders
    
    CheckAccessControl-->|"Yes"|SetAccessCode
    CheckAccessControl-->|"No"|ReturnHeaders
    
    SetAccessCode-->ReturnHeaders
```

### Provider-Specific Headers

The function determines which API key to use based on the current session's provider [app/client/api.ts:257-318](). Different providers require different header names [app/client/api.ts:320-328]():

- **Azure**: `api-key`
- **Anthropic**: `x-api-key`
- **Google**: `x-goog-api-key`
- **Others**: `Authorization`

### Bearer Token Formatting

The `getBearerToken()` function [app/client/api.ts:231-238]() formats API keys appropriately:

- Most providers: `Bearer {apiKey}`.
- Azure, Anthropic, Google: `{apiKey}` (no "Bearer" prefix).

If no API key is provided but access control is enabled, the access code is prefixed with `ACCESS_CODE_PREFIX` ("`nk-`") and sent as a Bearer token [app/client/api.ts:359-363]().

**Sources:** [app/client/api.ts:244-366](), [app/client/api.ts:231-238]()

---

# Page: Message Assembly & Context Management

# Message Assembly & Context Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [app/client/platforms/anthropic.ts](app/client/platforms/anthropic.ts)
- [app/client/platforms/google.ts](app/client/platforms/google.ts)
- [app/client/platforms/openai.ts](app/client/platforms/openai.ts)
- [app/components/model-config.tsx](app/components/model-config.tsx)
- [app/store/chat.ts](app/store/chat.ts)
- [app/store/config.ts](app/store/config.ts)
- [app/utils/chat.ts](app/utils/chat.ts)
- [app/utils/format.ts](app/utils/format.ts)

</details>



## Purpose and Scope

This document explains how NextChat assembles the message array that is sent to LLM providers. Before each API request, the system constructs a context window by combining multiple sources: system prompts, MCP tool definitions, long-term memory summaries, mask-defined context prompts, and recent conversation messages. The core logic resides in the `getMessagesWithMemory` function in `useChatStore`.

For information about how these assembled messages are transmitted to LLM providers, see **Provider Implementations (4.2)**. For details on how conversation history is compressed and summarized to create long-term memory, see **Memory & Summarization (5.3)**.

---

## Message Assembly Overview

When a user sends a message, NextChat does not simply forward the conversation history to the LLM. Instead, it executes a multi-step assembly process to construct an optimal context window that respects token limits while maximizing information density.

**Assembly Flow:**

```mermaid
flowchart TD
    UserInput["onUserInput()"]
    GetMessages["getMessagesWithMemory()"]
    Assemble["Assemble Context Array"]
    Send["ClientApi.chat()"]
    
    UserInput --> GetMessages
    GetMessages --> Assemble
    Assemble --> Send
    
    subgraph "Message Sources"
        SystemPrompt["DEFAULT_SYSTEM_TEMPLATE"]
        MCPTools["getMcpSystemPrompt()"]
        Memory["session.memoryPrompt"]
        MaskContext["mask.context"]
        RecentMsgs["session.messages (Recent)"]
    end
    
    Assemble --> SystemPrompt
    Assemble --> MCPTools
    Assemble --> Memory
    Assemble --> MaskContext
    Assemble --> RecentMsgs
```

**Sources:** [app/store/chat.ts:407-528](), [app/store/chat.ts:542-640]()

---

## The getMessagesWithMemory Function

The `getMessagesWithMemory` function is the central orchestrator for context assembly. It is called immediately before sending a request to an LLM provider.

### Function Signature and Location

```typescript
async getMessagesWithMemory(): Promise<RequestMessage[]>
```

**Location:** [app/store/chat.ts:542-640]()

### Core Logic

The function performs the following steps:

1.  **Retrieve session state**: Gets the current `ChatSession`, including its `Mask` and `ModelConfig` [app/store/chat.ts:543-548]().
2.  **Determine context start index**: Respects the `clearContextIndex` (user's "clear context" action) [app/store/chat.ts:600-610]().
3.  **Construct system prompts**: Conditionally injects the `DEFAULT_SYSTEM_TEMPLATE` and MCP tools [app/store/chat.ts:553-581]().
4.  **Add long-term memory**: Includes the compressed `memoryPrompt` summary if `sendMemory` is enabled [app/store/chat.ts:589-598]().
5.  **Add mask context**: Inserts pre-defined role-play prompts from the `session.mask.context` [app/store/chat.ts:549-550]().
6.  **Filter recent messages**: Selects recent messages within the token budget and `historyMessageCount` [app/store/chat.ts:620-630]().
7.  **Return assembled array**: Combines all components in order [app/store/chat.ts:632-639]().

### Message Assembly Order

Messages are assembled in a specific order to match LLM expectations:

| Position | Component | Source | Conditional |
| :--- | :--- | :--- | :--- |
| 1 | System Prompt | `DEFAULT_SYSTEM_TEMPLATE` | If `enableInjectSystemPrompts` is true and model is OpenAI-compatible [app/store/chat.ts:553-557]() |
| 2 | MCP System Prompt | `MCP_SYSTEM_TEMPLATE` | If MCP is enabled and tools are available [app/store/chat.ts:574-581]() |
| 3 | Long-term Memory | `session.memoryPrompt` | If `sendMemory` is true and memory exists [app/store/chat.ts:589-598]() |
| 4 | Mask Context | `session.mask.context` | Always included if defined in Mask [app/store/chat.ts:549-550]() |
| 5 | Recent Messages | `session.messages` | Up to `historyMessageCount` within token limit [app/store/chat.ts:620-630]() |

**Sources:** [app/store/chat.ts:542-640](), [app/store/config.ts:66-84]()

---

## Message Components

### 1. System Prompts

System prompts set the assistant's identity, knowledge cutoff date, and formatting instructions.

#### DEFAULT_SYSTEM_TEMPLATE
The default system template is defined in the constants and contains variables like `{{ServiceProvider}}`, `{{cutoff}}`, and `{{model}}` [app/store/chat.ts:161-182]().

#### Conditional Injection
System prompts are typically injected when:
*   `modelConfig.enableInjectSystemPrompts` is `true` [app/store/chat.ts:553]().
*   The model name starts with `gpt-` or `chatgpt-` [app/store/chat.ts:554-555]().

**Sources:** [app/store/chat.ts:553-581](), [app/constant.ts:21-25]()

---

### 2. MCP Tool Definitions

When Model Context Protocol (MCP) is enabled, tool definitions are injected into the system prompt to allow the LLM to invoke external functions.

#### getMcpSystemPrompt Function
This async function retrieves all registered MCP tools and formats them into a system prompt:

```typescript
async function getMcpSystemPrompt(): Promise<string> {
  const tools = await getAllTools();
  let toolsStr = "";
  tools.forEach((i) => {
    if (!i.tools) return;
    toolsStr += MCP_TOOLS_TEMPLATE.replace("{{ clientId }}", i.clientId)
      .replace("{{ tools }}", i.tools.tools.map((p: object) => JSON.stringify(p, null, 2)).join("\n"));
  });
  return MCP_SYSTEM_TEMPLATE.replace("{{ MCP_TOOLS }}", toolsStr);
}
```

**Location:** [app/store/chat.ts:205-224]()

**Sources:** [app/store/chat.ts:205-224](), [app/mcp/actions.ts:39]()

---

### 3. Long-term Memory

Long-term memory is a summarized version of conversation history, stored as `session.memoryPrompt` [app/store/chat.ts:88]().

#### Memory Inclusion Logic
Memory is included if `modelConfig.sendMemory` is enabled and the memory was generated after the last "clear context" action [app/store/chat.ts:530-540]().

When included, memory is wrapped with a localized prompt via `Locale.Store.Prompt.History(session.memoryPrompt)` [app/store/chat.ts:592]().

**Sources:** [app/store/chat.ts:530-540](), [app/store/chat.ts:589-598]()

---

### 4. Mask Context

Masks allow users to define reusable conversation starters and role templates. The mask's `context` array of `ChatMessage` objects is always included in the assembled message array [app/store/chat.ts:549-550]().

**Sources:** [app/store/chat.ts:549-550](), [app/store/mask.ts:9-23]()

---

### 5. Recent Messages

Recent messages constitute the actual conversation history, filtered to fit within the token budget and history count settings.

#### Token-Based Filtering
The system iterates backwards from the most recent message, accumulating messages until either the `historyMessageCount` limit is reached or the `max_tokens` threshold is exceeded [app/store/chat.ts:620-630]().

#### Context Start Index Calculation
The start index respects the user's `clearContextIndex` action [app/store/chat.ts:600-610]().

**Sources:** [app/store/chat.ts:600-630](), [app/utils/token.ts:34]()

---

## Template Processing with fillTemplateWith

Before user input is added to the message array, it is processed through the `fillTemplateWith` function to populate template variables.

### Function Overview
```typescript
function fillTemplateWith(input: string, modelConfig: ModelConfig): string
```
**Location:** [app/store/chat.ts:161-203]()

### Template Variables
The function replaces variables such as:
*   `{{ServiceProvider}}`: Detected from `DEFAULT_MODELS` [app/store/chat.ts:167-173]().
*   `{{cutoff}}`: Knowledge cutoff date from `KnowledgeCutOffDate` [app/store/chat.ts:162-163]().
*   `{{model}}`: The current model name [app/store/chat.ts:178]().
*   `{{time}}`: Current timestamp [app/store/chat.ts:179]().
*   `{{input}}`: The user's actual text input [app/store/chat.ts:181]().

**Sources:** [app/store/chat.ts:161-203](), [app/constant.ts:19-30]()

---

## Token Management and Message Filtering

Token management ensures the assembled context fits within the model's context window while maximizing useful information.

### Configuration Parameters

| Parameter | Field | Default | Description |
| :--- | :--- | :--- | :--- |
| Max Tokens | `max_tokens` | 4000 | Maximum tokens for completion [app/store/config.ts:71]() |
| History Count | `historyMessageCount` | 4 | Number of recent messages to include [app/store/config.ts:75]() |
| Compress Threshold | `compressMessageLengthThreshold` | 1000 | Token count that triggers summarization [app/store/config.ts:76]() |

**Sources:** [app/store/config.ts:66-84]()

### Filtering Algorithm

```mermaid
flowchart TD
    Start["Start Filtering"]
    GetLimit["Get max_tokens & historyMessageCount"]
    Loop["Iterate Messages (Backwards)"]
    CheckToken{"Token Limit Exceeded?"}
    CheckCount{"History Count Reached?"}
    Add["Add to context array"]
    End["Final Context Array"]

    Start --> GetLimit
    GetLimit --> Loop
    Loop --> CheckToken
    CheckToken -- "No" --> CheckCount
    CheckCount -- "No" --> Add
    Add --> Loop
    CheckToken -- "Yes" --> End
    CheckCount -- "Yes" --> End
```

**Sources:** [app/store/chat.ts:600-640](), [app/utils/token.ts:34]()

---

## Complete Message Assembly Flow

This diagram shows the complete flow from user input to LLM request:

```mermaid
flowchart TB
    subgraph "User Action"
        UserInput["onUserInput()"]
    end
    
    subgraph "Template Processing"
        FillTemplate["fillTemplateWith()"]
    end
    
    subgraph "Message Assembly: getMessagesWithMemory()"
        BuildSystem["System Prompt + MCP"]
        AddMemory["Long-term Memory"]
        AddMask["Mask Context"]
        FilterRecent["Filter Recent Messages"]
        Assemble["Concatenate All"]
    end
    
    subgraph "Send to LLM"
        SendAPI["ChatGPTApi.chat() / GeminiProApi.chat()"]
    end
    
    UserInput --> FillTemplate
    FillTemplate --> BuildSystem
    BuildSystem --> AddMemory
    AddMemory --> AddMask
    AddMask --> FilterRecent
    FilterRecent --> Assemble
    Assemble --> SendAPI
```

**Sources:** [app/store/chat.ts:407-528](), [app/store/chat.ts:542-640](), [app/client/platforms/openai.ts:186-250]()

---

## Configuration Impact on Assembly

Different configuration settings significantly affect message assembly behavior:

### Model-Specific Behavior
*   **`enableInjectSystemPrompts`**: Controls whether the default system identity is sent [app/store/config.ts:79]().
*   **`sendMemory`**: Determines if the summarization history is injected [app/store/config.ts:74]().

### Session-Specific State
*   **`clearContextIndex`**: Defines a boundary before which messages are ignored [app/store/chat.ts:93]().
*   **`memoryPrompt`**: The actual summarized text used as history [app/store/chat.ts:88]().

**Sources:** [app/store/config.ts:66-84](), [app/store/chat.ts:84-96]()

---

# Page: Advanced Features

# Advanced Features

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [app/api/upstash/[action]/[...key]/route.ts](app/api/upstash/[action]/[...key]/route.ts)
- [app/api/webdav/[...path]/route.ts](app/api/webdav/[...path]/route.ts)
- [app/components/mask.module.scss](app/components/mask.module.scss)
- [app/components/mask.tsx](app/components/mask.tsx)
- [app/components/mcp-market.module.scss](app/components/mcp-market.module.scss)
- [app/components/mcp-market.tsx](app/components/mcp-market.tsx)
- [app/components/new-chat.module.scss](app/components/new-chat.module.scss)
- [app/components/new-chat.tsx](app/components/new-chat.tsx)
- [app/mcp/actions.ts](app/mcp/actions.ts)
- [app/mcp/client.ts](app/mcp/client.ts)
- [app/mcp/types.ts](app/mcp/types.ts)
- [app/store/mask.ts](app/store/mask.ts)
- [app/store/sync.ts](app/store/sync.ts)
- [app/utils/cloud/upstash.ts](app/utils/cloud/upstash.ts)
- [app/utils/cloud/webdav.ts](app/utils/cloud/webdav.ts)

</details>



## Purpose and Scope

This document describes NextChat's advanced capabilities that extend beyond basic chat functionality. These features enable sophisticated conversation patterns, external tool integration via the Model Context Protocol (MCP), memory management, multimodal interactions, and data synchronization.

**Coverage:**
- **Mask System**: Reusable chat role templates with pre-configured prompts and model settings.
- **MCP & Plugin Integration**: External tool calling and action execution during conversations.
- **Memory & Summarization**: Automatic conversation compression and long-term memory management.
- **Multimodal Features**: Vision model support, text-to-speech, image generation, and real-time audio.
- **Cloud Synchronization**: Cross-device data sync via WebDAV and UpStash Redis.

For basic chat functionality and message handling, see [Chat Interface](#3.3). For configuration of these features, see [Settings UI](#8.3).

---

## Advanced Features Architecture Overview

The following diagram illustrates how advanced features integrate with the core chat system and message assembly process.

```mermaid
graph TB
    subgraph "Chat Lifecycle [app/store/chat.ts]"
        newSession["newSession()<br/>:307-328"]
        onUserInput["onUserInput()<br/>:407-528"]
        getMessagesWithMemory["getMessagesWithMemory()<br/>:542-640"]
        onNewMessage["onNewMessage()<br/>:394-405"]
    end
    
    subgraph "Advanced Features"
        MaskStore["useMaskStore<br/>app/store/mask.ts:49"]
        MCPSystem["MCP Actions<br/>app/mcp/actions.ts"]
        MemorySystem["summarizeSession()<br/>app/store/chat.ts:661"]
        SyncSystem["useSyncStore<br/>app/store/sync.ts:46"]
    end
    
    subgraph "Context Assembly"
        SystemPrompts["DEFAULT_SYSTEM_TEMPLATE"]
        MCPPrompts["getMcpSystemPrompt()<br/>app/store/chat.ts:205"]
        MemoryPrompt["session.memoryPrompt"]
        ContextPrompts["mask.context"]
    end
    
    newSession --> MaskStore
    onUserInput --> getMessagesWithMemory
    
    getMessagesWithMemory --> SystemPrompts
    getMessagesWithMemory --> MCPPrompts
    getMessagesWithMemory --> MemoryPrompt
    getMessagesWithMemory --> ContextPrompts
    
    MCPSystem --> MCPPrompts
    MemorySystem --> MemoryPrompt
    MaskStore --> ContextPrompts
    
    onNewMessage --> MemorySystem
    onNewMessage --> MCPSystem
    
    SyncSystem --> MaskStore
```

**Sources:** [app/store/chat.ts:1-932](), [app/store/mask.ts:1-139](), [app/mcp/actions.ts:1-262](), [app/store/sync.ts:1-150]()

---

## 5.1 Mask System (Role Templates)

The Mask system provides reusable chat personas with pre-configured context prompts, model settings, and visual identities. For details, see [Mask System (Role Templates)](#5.1).

### Mask Data Structure
The `Mask` type [app/store/mask.ts:9-23]() defines the schema for these templates, including `avatar`, `name`, `context` (an array of `ChatMessage`), and `modelConfig`.

### Mask Management
Masks are managed via `useMaskStore` [app/store/mask.ts:49](), which handles CRUD operations and persistence. Built-in masks are sourced from `BUILTIN_MASKS` [app/store/mask.ts:94]().

**Sources:** [app/store/mask.ts:9-138](), [app/components/mask.tsx:16-141]()

---

## 5.2 MCP & Plugin Integration

MCP enables LLMs to invoke external tools during conversations. The system detects tool invocation requests, executes them server-side, and feeds results back into the chat context. For details, see [MCP & Plugin Integration](#5.2).

### MCP System Architecture
The integration relies on a client-server architecture where the frontend communicates with MCP servers via server actions.

```mermaid
graph LR
    subgraph "Frontend [app/components/mcp-market.tsx]"
        UI["McpMarketPage"]
        Actions["mcp/actions.ts"]
    end
    
    subgraph "Backend [app/mcp/]"
        Client["mcp/client.ts<br/>StdioClientTransport"]
        Config["mcp_config.json"]
        Process["External MCP Server<br/>(Node/Python/etc)"]
    end
    
    UI --> Actions
    Actions --> Client
    Client --> Process
    Actions -.-> Config
```

**Key Entities:**
- `createClient`: Initializes a connection using `StdioClientTransport` [app/mcp/client.ts:9-39]().
- `initializeMcpSystem`: Loads configurations from `mcp_config.json` and starts active clients [app/mcp/actions.ts:142-161]().
- `McpMarketPage`: Provides the UI for managing server status and configuration [app/components/mcp-market.tsx:43]().

**Sources:** [app/mcp/actions.ts:1-262](), [app/mcp/client.ts:1-56](), [app/components/mcp-market.tsx:1-180]()

---

## 5.3 Memory & Summarization

NextChat manages long-term context through an automatic summarization system. When a conversation exceeds the `compressMessageLengthThreshold`, the system generates a `memoryPrompt`. For details, see [Memory & Summarization](#5.3).

### Summarization Logic
- **Trigger**: `summarizeSession()` [app/store/chat.ts:661]() checks if the estimated token count [app/store/chat.ts:154]() exceeds the limit.
- **Model Selection**: `getSummarizeModel()` [app/store/chat.ts:122]() selects an efficient model (e.g., `gpt-4o-mini`) for the task.
- **Injection**: The resulting summary is injected into the request context via `getMessagesWithMemory()` [app/store/chat.ts:542]().

**Sources:** [app/store/chat.ts:122-154](), [app/store/chat.ts:661-797]()

---

## 5.4 Multimodal Features (Vision, Voice, Images)

NextChat supports image uploads for vision models, text-to-speech (TTS), and real-time audio. For details, see [Multimodal Features (Vision, Voice, Images)](#5.4).

- **Vision**: Detected via `isVisionModel` [app/constant.ts:331](). Images are attached as `MultimodalContent` [app/store/chat.ts:420]().
- **TTS**: Supports OpenAI and Edge engines [app/store/config.ts:86-93]().
- **Real-time**: Configured via `realtimeConfig` [app/store/config.ts:95-106]() for low-latency voice interaction.

**Sources:** [app/store/config.ts:86-106](), [app/store/chat.ts:420-428]()

---

## 5.5 Cloud Synchronization

Users can synchronize their sessions, masks, and settings across devices using WebDAV or UpStash Redis. For details, see [Cloud Synchronization](#5.5).

### Sync Clients
The `useSyncStore` [app/store/sync.ts:46]() utilizes specialized clients for different providers:
- **WebDAV**: `createWebDavClient` [app/utils/cloud/webdav.ts:7]() handles file-based sync via the `/api/webdav/` proxy [app/api/webdav/[...path]/route.ts:20]().
- **UpStash**: `createUpstashClient` [app/utils/cloud/upstash.ts:8]() manages data as Redis chunks to bypass request size limits [app/utils/cloud/upstash.ts:67-76]().

```mermaid
graph TD
    subgraph "Sync Store [app/store/sync.ts]"
        Sync["sync() :91"]
        GetClient["getClient() :85"]
    end
    
    subgraph "Providers [app/utils/cloud/]"
        WD["webdav.ts"]
        US["upstash.ts"]
    end
    
    subgraph "Server Proxy"
        WDP["api/webdav/route.ts"]
        USP["api/upstash/route.ts"]
    end
    
    Sync --> GetClient
    GetClient --> WD
    GetClient --> US
    WD --> WDP
    US --> USP
```

**Sources:** [app/store/sync.ts:46-150](), [app/utils/cloud/webdav.ts:1-97](), [app/utils/cloud/upstash.ts:1-110](), [app/api/webdav/[...path]/route.ts:1-168]()

---

# Page: Mask System (Role Templates)

# Mask System (Role Templates)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [app/components/mask.module.scss](app/components/mask.module.scss)
- [app/components/mask.tsx](app/components/mask.tsx)
- [app/components/new-chat.module.scss](app/components/new-chat.module.scss)
- [app/components/new-chat.tsx](app/components/new-chat.tsx)
- [app/masks/build.ts](app/masks/build.ts)
- [app/masks/cn.ts](app/masks/cn.ts)
- [app/masks/en.ts](app/masks/en.ts)
- [app/masks/index.ts](app/masks/index.ts)
- [app/masks/tw.ts](app/masks/tw.ts)
- [app/masks/typing.ts](app/masks/typing.ts)
- [app/store/mask.ts](app/store/mask.ts)
- [app/utils/merge.ts](app/utils/merge.ts)

</details>



The Mask System provides reusable chat personas and role templates that define pre-configured conversation contexts, model parameters, and visual identities. Masks enable users to quickly start conversations with specific behavior patterns, system prompts, and model settings without reconfiguring each chat session individually.

---

## Mask Data Model

### Core Structure

A `Mask` represents a complete chat template with identity, context, and configuration.

```mermaid
graph TB
    Mask["Mask"]
    Mask --> ID["id: string (nanoid)"]
    Mask --> Avatar["avatar: string (emoji)"]
    Mask --> Name["name: string"]
    Mask --> Context["context: ChatMessage[]"]
    Mask --> ModelConfig["modelConfig: ModelConfig"]
    Mask --> SyncFlag["syncGlobalConfig: boolean"]
    Mask --> HideContext["hideContext: boolean"]
    Mask --> Lang["lang: Lang"]
    Mask --> Builtin["builtin: boolean"]
    Mask --> CreatedAt["createdAt: number"]
    Mask --> Features["enableArtifacts, enableCodeFold"]
    
    Context --> ContextMsg["ChatMessage { role, content, date }"]
    ModelConfig --> ModelParams["model, temperature, max_tokens,<br/>historyMessageCount, etc."]
```

**Sources:** [app/store/mask.ts:9-23]()

### Mask Type Definition

| Field | Type | Description |
|-------|------|-------------|
| `id` | `string` | Unique identifier (nanoid) |
| `avatar` | `string` | Emoji code or `DEFAULT_MASK_AVATAR` ("gpt-bot") |
| `name` | `string` | Display name for the mask |
| `context` | `ChatMessage[]` | Pre-defined conversation prompts |
| `modelConfig` | `ModelConfig` | Model parameters (temperature, tokens, etc.) |
| `syncGlobalConfig` | `boolean` | Whether to inherit global model settings |
| `hideContext` | `boolean` | Hide context prompts in chat UI |
| `lang` | `Lang` | Language tag for localization |
| `builtin` | `boolean` | Whether this is a built-in mask |
| `createdAt` | `number` | Timestamp of creation |
| `plugin` | `string[]?` | Plugin associations |
| `enableArtifacts` | `boolean?` | Enable HTML artifact rendering |
| `enableCodeFold` | `boolean?` | Enable code block folding |

**Sources:** [app/store/mask.ts:9-23]()

---

## Built-in vs Custom Masks

### Mask Types and Storage

```mermaid
graph LR
    subgraph "Mask Sources"
        BuiltinMasks["BUILTIN_MASKS<br/>(app/masks)"]
        UserMasks["User Masks<br/>(useMaskStore)"]
    end
    
    subgraph "Storage Layer"
        BuiltinStore["BUILTIN_MASK_STORE"]
        LocalStorage["localStorage<br/>(StoreKey.Mask)"]
    end
    
    subgraph "Access Layer"
        MaskStore["useMaskStore.getAll()"]
    end
    
    BuiltinMasks --> BuiltinStore
    UserMasks --> LocalStorage
    
    BuiltinStore --> MaskStore
    LocalStorage --> MaskStore
    
    MaskStore --> FilteredList["Filtered & Sorted List<br/>(can hide built-ins)"]
```

**Sources:** [app/store/mask.ts:88-105](), [app/components/mask.tsx:50](), [app/masks/index.ts:8-20]()

### Built-in Masks

Built-in masks are predefined role templates fetched from `/masks.json` at runtime and added to `BUILTIN_MASK_STORE`. These masks:
- Have `builtin: true` flag. [app/masks/index.ts:16]()
- Are generated from language-specific files like `cn.ts`, `en.ts`, and `tw.ts`. [app/masks/build.ts:9-13]()
- Cannot be edited directly; they are cloned to create custom versions. [app/store/mask.ts:94-103]()
- Can be hidden via `hideBuiltinMasks` config option. [app/store/mask.ts:93-93]()

**Sources:** [app/masks/index.ts:24-38](), [app/masks/build.ts:17-25](), [app/store/mask.ts:93-104]()

### Custom Masks

User-created masks are stored in `useMaskStore` and persisted to `localStorage`:
- Have `builtin: false` flag. [app/store/mask.ts:60-60]()
- Fully editable (avatar, name, context, config). [app/components/mask.tsx:76-153]()
- Sorted by creation date (newest first). [app/store/mask.ts:89-91]()

**Sources:** [app/store/mask.ts:88-91](), [app/store/mask.ts:52-67]()

---

## Mask Store Operations

### useMaskStore Methods

```mermaid
graph TB
    Store["useMaskStore"]
    
    Store --> Create["create(mask?: Partial&lt;Mask&gt;)<br/>Returns: Mask"]
    Store --> Update["updateMask(id, updater)<br/>Updates in place"]
    Store --> Delete["delete(id)<br/>Removes from store"]
    Store --> Get["get(id?: string)<br/>Returns: Mask"]
    Store --> GetAll["getAll()<br/>Returns: Mask[]"]
    Store --> Search["search(text)<br/>Returns: Mask[]"]
    Store --> SetLang["setLanguage(lang?)"]
    
    Create --> NewMask["Creates mask with nanoid,<br/>merges with createEmptyMask()"]
    Update --> MarkUpdate["Triggers markUpdate()<br/>for sync"]
    GetAll --> Merge["Merges user masks +<br/>BUILTIN_MASKS (if not hidden)"]
```

**Sources:** [app/store/mask.ts:49-114]()

### Creating a Mask

The `create()` method generates a new custom mask:

1. Generates unique `id` using `nanoid()`. [app/store/mask.ts:55-55]()
2. Merges provided partial mask with `createEmptyMask()` defaults. [app/store/mask.ts:57-58]()
3. Sets `builtin: false`. [app/store/mask.ts:60-60]()
4. Persists to store and triggers update. [app/store/mask.ts:63-64]()

```typescript
// Default mask template defined in app/store/mask.ts
createEmptyMask() => {
  id: nanoid(),
  avatar: DEFAULT_MASK_AVATAR,  // "gpt-bot"
  name: DEFAULT_TOPIC,          // "New Conversation"
  context: [],
  syncGlobalConfig: true,
  modelConfig: { ...useAppConfig.getState().modelConfig },
  lang: getLang(),
  builtin: false,
  createdAt: Date.now(),
  plugin: [],
}
```

**Sources:** [app/store/mask.ts:35-47](), [app/store/mask.ts:53-67]()

---

## Mask Configuration UI

### MaskPage Component Structure

```mermaid
graph TB
    MaskPage["MaskPage Component"]
    
    subgraph "Header Actions"
        Export["Export All (DownloadIcon)<br/>downloadAs(JSON)"]
        Import["Import (UploadIcon)<br/>readFromFile()"]
        Close["Close (CloseIcon)<br/>navigate(-1)"]
    end
    
    subgraph "Filter Controls"
        SearchBar["Search Input<br/>onSearch(text)"]
        LangFilter["Language Select<br/>filterLang"]
        CreateBtn["Create Button<br/>maskStore.create()"]
    end
    
    subgraph "Mask List"
        MaskItem["Mask Items"]
        MaskItem --> ViewEdit["View/Edit (EditIcon)"]
        MaskItem --> Chat["Start Chat (AddIcon)<br/>newSession(mask)"]
        MaskItem --> DeleteBtn["Delete (DeleteIcon)<br/>!builtin only"]
    end
    
    subgraph "Edit Modal"
        MaskConfigModal["Modal: MaskConfig"]
        MaskConfigModal --> ConfigForm["Avatar, Name, Context,<br/>Model Parameters"]
        MaskConfigModal --> ModalActions["Download, Clone"]
    end
    
    MaskPage --> Export
    MaskPage --> Import
    MaskPage --> Close
    MaskPage --> SearchBar
    MaskPage --> LangFilter
    MaskPage --> CreateBtn
    MaskPage --> MaskItem
    ViewEdit --> MaskConfigModal
```

**Sources:** [app/components/mask.tsx:442-682]()

### MaskConfig Component

The `MaskConfig` component renders the configuration form for a mask. It handles the update logic via an `Updater<Mask>` pattern. [app/components/mask.tsx:76-82]()

| Section | Component | Purpose |
|---------|-----------|---------|
| **Context Prompts** | `ContextPrompts` | Manage pre-defined conversation messages. [app/components/mask.tsx:106-113]() |
| **Avatar** | `AvatarPicker` (Popover) | Select emoji avatar or use model default. [app/components/mask.tsx:117-141]() |
| **Name** | Input field | Set mask display name. [app/components/mask.tsx:142-153]() |
| **Hide Context** | Checkbox | Control visibility of context in chat UI. [app/components/mask.tsx:154-168]() |
| **Global Sync** | Checkbox | Sync with global model config. [app/components/mask.tsx:219-246]() |
| **Model Config** | `ModelConfigList` | Temperature, tokens, model selection, etc. [app/components/mask.tsx:248-256]() |

**Sources:** [app/components/mask.tsx:76-258]()

### Context Prompts Management

Context prompts are draggable/droppable using `@hello-pangea/dnd`. Each prompt is a `ChatMessage` with `role` (user/system/assistant) and `content` fields. [app/components/mask.tsx:260-322]()

```mermaid
graph TB
    ContextPrompts["ContextPrompts Component"]
    
    subgraph "Drag & Drop"
        DragContext["DragDropContext"]
        Droppable["Droppable: context-prompt-list"]
        Draggable["Draggable: each ChatMessage"]
    end
    
    subgraph "Prompt Items"
        PromptRow["ContextPromptItem"]
        PromptRow --> RoleSelect["Select: user/system/assistant"]
        PromptRow --> ContentInput["Input: message content"]
        PromptRow --> DeleteBtn["IconButton: delete"]
    end
    
    subgraph "Operations"
        Add["addContextPrompt(prompt, index)"]
        Remove["removeContextPrompt(index)"]
        Update["updateContextPrompt(index, prompt)"]
        Reorder["onDragEnd: reorder array"]
    end
    
    ContextPrompts --> DragContext
    DragContext --> Droppable
    Droppable --> Draggable
    Draggable --> PromptRow
    
    PromptRow --> Update
    PromptRow --> Remove
    ContextPrompts --> Add
    Draggable --> Reorder
```

**Sources:** [app/components/mask.tsx:324-440](), [app/components/mask.tsx:260-322]()

---

## Integration with Chat Sessions

### Chat Session Creation

When a user selects a mask in the `NewChat` component, `chatStore.newSession(mask)` is called. [app/components/new-chat.tsx:91-96]()

```mermaid
graph LR
    subgraph "User Actions"
        NewChatBtn["New Chat Button"]
        MaskSelection["Mask Selection Screen<br/>(NewChat component)"]
        MaskItem["Mask Item Click"]
    end
    
    subgraph "Session Creation"
        NewSession["useChatStore.newSession(mask?)"]
        CreateEmpty["createEmptySession()"]
        ApplyMask["Apply mask if provided"]
    end
    
    subgraph "Mask Application"
        CopyMask["session.mask = { ...mask }"]
        MergeConfig["Merge global + mask modelConfig"]
        SetTopic["session.topic = mask.name"]
    end
    
    NewChatBtn --> MaskSelection
    MaskSelection --> NewSession
    MaskItem --> NewSession
    
    NewSession --> CreateEmpty
    CreateEmpty --> ApplyMask
    ApplyMask --> CopyMask
```

**Sources:** [app/components/new-chat.tsx:179-179](), [app/store/chat.ts:307-328]()

---

## Import, Export, and Sharing

### Export and Import

- **Export All**: Filters out built-in masks and downloads the user's custom masks as a `masks.json` file. [app/components/mask.tsx:476-478]()
- **Import**: Uses `readFromFile()` to load a JSON file. It handles both arrays of masks and single mask objects, adding them to the store via `maskStore.create()`. [app/components/mask.tsx:480-498]()

### Mask Sharing via URL

The `copyMaskLink()` function generates a URL that includes the mask's ID as a query parameter. [app/components/mask.tsx:97-100]()

```typescript
const maskLink = `${location.protocol}//${location.host}/#${Path.NewChat}?mask=${props.mask.id}`;
```

The `NewChat` component uses `useCommand` to listen for these IDs and automatically start a chat session with the specified mask. [app/components/new-chat.tsx:98-107]()

**Sources:** [app/components/mask.tsx:97-100](), [app/components/new-chat.tsx:98-107]()

---

## Global Configuration Sync

The `syncGlobalConfig` flag determines if a mask should inherit model settings from the global application config. [app/store/mask.ts:16]()

- **Auto-disable**: If a user manually changes a model parameter in the mask UI, `syncGlobalConfig` is set to `false`. [app/components/mask.tsx:93-93]()
- **Manual Sync**: Enabling the sync checkbox via the UI will prompt the user and, if confirmed, overwrite the mask's local `modelConfig` with the global state. [app/components/mask.tsx:228-245]()

**Sources:** [app/components/mask.tsx:85-95](), [app/components/mask.tsx:219-246]()

---

## Storage and Persistence

Masks are persisted using a Zustand middleware that saves to `localStorage`. [app/store/mask.ts:49-50]()

```mermaid
graph TB
    MaskStore["useMaskStore"]
    
    subgraph "Storage Configuration"
        StorageKey["StoreKey.Mask = 'mask-store'"]
        Version["version: 3.1"]
        LocalStorage["localStorage"]
    end
    
    subgraph "Migration"
        V3["v3.0: Migrate IDs to nanoid"]
        V31["v3.1: Convert array to Record"]
    end
    
    MaskStore --> StorageKey
    MaskStore --> Version
    Version --> V3
    Version --> V31
```

**Sources:** [app/store/mask.ts:116-138](), [app/constant.ts]()

---

# Page: MCP & Plugin Integration

# MCP & Plugin Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.eslintignore](.eslintignore)
- [Dockerfile](Dockerfile)
- [app/components/mcp-market.module.scss](app/components/mcp-market.module.scss)
- [app/components/mcp-market.tsx](app/components/mcp-market.tsx)
- [app/components/plugin.module.scss](app/components/plugin.module.scss)
- [app/components/plugin.tsx](app/components/plugin.tsx)
- [app/mcp/actions.ts](app/mcp/actions.ts)
- [app/mcp/client.ts](app/mcp/client.ts)
- [app/mcp/logger.ts](app/mcp/logger.ts)
- [app/mcp/mcp_config.default.json](app/mcp/mcp_config.default.json)
- [app/mcp/types.ts](app/mcp/types.ts)
- [app/mcp/utils.ts](app/mcp/utils.ts)
- [app/store/plugin.ts](app/store/plugin.ts)
- [app/utils/stream.ts](app/utils/stream.ts)
- [src-tauri/src/stream.rs](src-tauri/src/stream.rs)

</details>



This document describes NextChat's integration with the Model Context Protocol (MCP) and its plugin system, which enable LLMs to interact with external tools and services during conversations. MCP provides a standardized protocol for tool calling via local processes, while the plugin system offers extensibility through OpenAPI/Swagger specifications.

---

## Overview

NextChat supports two mechanisms for extending LLM capabilities with external tools:

1. **Model Context Protocol (MCP)**: A standardized protocol where NextChat acts as an MCP host, connecting to local servers (via stdio) that register tools. The LLM invokes these tools using a specific JSON format, and results are injected back into the conversation.
2. **Plugin System**: An integration layer based on OpenAPI specifications. It allows NextChat to invoke external HTTP-based APIs by dynamically generating tool definitions for the LLM.

**Sources**: [app/mcp/client.ts:1-55](), [app/store/plugin.ts:12-40](), [app/mcp/types.ts:113-118]()

---

## MCP Architecture

### Enabling MCP

MCP is disabled by default and must be explicitly enabled via the `ENABLE_MCP` environment variable. When enabled, the system initializes connections to servers defined in `mcp_config.json`.

**Environment Variable Configuration**:
- `ENABLE_MCP=true` in `.env` or Docker environment.
- Server-side config: `getServerSideConfig().enableMcp`.
- Runtime check: `isMcpEnabled()` in `app/mcp/actions.ts`.

**Sources**: [app/config/server.ts:98](), [app/config/server.ts:276](), [Dockerfile:37](), [app/mcp/actions.ts:285-287]()

---

### MCP System Architecture

The following diagram maps the high-level MCP flow to specific code entities and files:

```mermaid
graph TB
    subgraph "Server Side (Node.js)"
        McpConfig["mcp_config.json<br/>Server Definitions"]
        Actions["app/mcp/actions.ts<br/>initializeMcpSystem()"]
        ClientFactory["app/mcp/client.ts<br/>createClient()"]
        Stdio["@modelcontextprotocol/sdk<br/>StdioClientTransport"]
    end
    
    subgraph "Client Side (Next.js/React)"
        Market["app/components/mcp-market.tsx<br/>McpMarketPage"]
        ChatStore["app/store/chat.ts<br/>useChatStore"]
    end

    subgraph "External Process"
        McpServer["Local MCP Server<br/>(e.g. Python/Node process)"]
    end

    McpConfig --> Actions
    Actions --> ClientFactory
    ClientFactory --> Stdio
    Stdio <-->|"stdio (stdin/stdout)"| McpServer
    
    Market -->|"addMcpServer()"| Actions
    ChatStore -->|"getAllTools()"| Actions
    
    subgraph "Execution Loop"
        CheckMcp["checkMcpJson()<br/>app/store/chat.ts"]
        ExecReq["executeRequest()<br/>app/mcp/client.ts"]
    end
    
    ChatStore --> CheckMcp
    CheckMcp --> ExecReq
    ExecReq --> McpServer
```

**Diagram: MCP System Architecture & Code Mapping**

**Sources**: [app/mcp/actions.ts:142-161](), [app/mcp/client.ts:9-39](), [app/components/mcp-market.tsx:43-60](), [app/mcp/actions.ts:22-24]()

---

### MCP Tool Execution Loop

NextChat implements a loop where it parses LLM output for tool calls, executes them, and feeds results back.

| Component | Code Entity | Role |
| :--- | :--- | :--- |
| **Detection** | `checkMcpJson` | Scans bot messages for ` ```json:mcp:{id} ``` ` blocks. |
| **Client Registry** | `clientsMap` | A `Map<string, McpClientData>` in `actions.ts` holding active SDK clients. |
| **Transport** | `StdioClientTransport` | Uses `child_process` to communicate with local tools. |
| **Result Injection** | `onUserInput` | Injects tool output with `isMcpResponse: true` to trigger the next LLM turn. |

**Sources**: [app/store/chat.ts:827-856](), [app/mcp/actions.ts:24](), [app/mcp/client.ts:15-26](), [app/store/chat.ts:407-418]()

---

## Plugin System (OpenAPI)

The plugin system allows users to add tools by providing a Swagger/OpenAPI YAML/JSON definition. NextChat uses `openapi-client-axios` to dynamically generate functions.

### Plugin Data Flow

```mermaid
graph LR
    subgraph "Plugin Store"
        Store["app/store/plugin.ts<br/>usePluginStore"]
        Service["app/store/plugin.ts<br/>FunctionToolService"]
    end

    subgraph "Network Layer"
        Axios["OpenAPIClientAxios"]
        Tauri["src-tauri/src/stream.rs<br/>stream_fetch"]
    end

    Yaml["OpenAPI YAML/JSON"] --> Store
    Store -->|"add()"| Service
    Service --> Axios
    Axios -->|"adapter"| Tauri
    Tauri -->|"HTTP Request"| ExternalAPI["External API Service"]
```

**Diagram: Plugin Execution via OpenAPI and Tauri**

**Sources**: [app/store/plugin.ts:41-78](), [app/store/plugin.ts:172-229](), [app/utils/stream.ts:77-87](), [src-tauri/src/stream.rs:34-41]()

### Key Plugin Classes and Functions

*   **`FunctionToolService`**: A singleton that manages the lifecycle of OpenAPI clients. It converts OpenAPI operations into OpenAI-compatible tool definitions. [app/store/plugin.ts:41-156]()
*   **`usePluginStore`**: A Zustand store that persists plugin configurations (titles, versions, YAML content) in `StoreKey.Plugin`. [app/store/plugin.ts:172-232]()
*   **`getAsTools(ids)`**: Aggregates selected plugins into a list of tools and a mapping of executable functions (`funcs`) for the chat session. [app/store/plugin.ts:209-220]()

---

## Tool Registration and Invocation

### MCP Server Configuration
MCP servers are configured in `app/mcp/mcp_config.json`. Each entry specifies the command, arguments, and environment variables required to spawn the server process.

```json
{
  "mcpServers": {
    "sqlite": {
      "command": "uvx",
      "args": ["mcp-server-sqlite", "--db-path", "/path/to/db"],
      "status": "active"
    }
  }
}
```
**Sources**: [app/mcp/types.ts:113-124](), [app/mcp/actions.ts:22-23]()

### The Execution Loop Sequence

1.  **Context Assembly**: `getMessagesWithMemory` calls `getMcpSystemPrompt` to inject tool schemas into the system message. [app/store/chat.ts:558-565]()
2.  **LLM Call**: LLM returns a message containing an MCP JSON block.
3.  **Parsing**: `checkMcpJson` extracts the `clientId` and `params`. [app/store/chat.ts:827-835]()
4.  **Invocation**: `executeMcpAction` retrieves the client from `clientsMap` and calls `executeRequest`. [app/mcp/actions.ts:316-335]()
5.  **SDK Communication**: `client.request` sends the JSON-RPC message over `stdio`. [app/mcp/client.ts:50-55]()
6.  **Feedback**: The result is wrapped in ` ```json:mcp-response:{id} ``` ` and sent back to the LLM. [app/store/chat.ts:837-850]()

---

## Desktop (Tauri) Considerations

In the desktop application, plugin HTTP requests bypass browser CORS restrictions by using the Tauri `stream_fetch` command.

*   **Adapter**: The `FunctionToolService` selects the `adapter` based on `window.__TAURI__`. [app/store/plugin.ts:74]()
*   **Native Stream**: `stream_fetch` in Rust handles the actual network I/O, emitting `stream-response` events back to the frontend. [src-tauri/src/stream.rs:35-112](), [app/utils/stream.ts:50-67]()

**Sources**: [app/store/plugin.ts:71-78](), [src-tauri/src/stream.rs:34-41](), [app/utils/stream.ts:22-34]()

---

# Page: Memory & Summarization

# Memory & Summarization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [app/components/model-config.tsx](app/components/model-config.tsx)
- [app/locales/cs.ts](app/locales/cs.ts)
- [app/locales/de.ts](app/locales/de.ts)
- [app/locales/es.ts](app/locales/es.ts)
- [app/locales/it.ts](app/locales/it.ts)
- [app/locales/jp.ts](app/locales/jp.ts)
- [app/locales/ru.ts](app/locales/ru.ts)
- [app/locales/tr.ts](app/locales/tr.ts)
- [app/locales/tw.ts](app/locales/tw.ts)
- [app/locales/vi.ts](app/locales/vi.ts)
- [app/store/chat.ts](app/store/chat.ts)
- [app/store/config.ts](app/store/config.ts)

</details>



This document explains NextChat's conversation memory system, which automatically compresses long conversation histories into summarized memory prompts. This feature enables users to maintain context across extended conversations without exceeding token limits or incurring excessive API costs.

For information about the Mask system's context prompts (pre-defined in-context messages), see [Mask System (Role Templates)](#5.1). For details on how complete message contexts are assembled for LLM requests, see [Message Assembly & Context Management](#4.4).

---

## Overview

NextChat implements a long-term memory system that automatically summarizes conversation history when it exceeds a configurable threshold. The system uses a dedicated summarization model to compress historical messages into a compact `memoryPrompt`, which is then injected into subsequent requests as system-level context.

**Key Features:**
- **Automatic summarization**: Triggers when conversation history exceeds a token threshold [app/store/chat.ts:661-797]().
- **Configurable compression model**: Users can specify a dedicated model for summarization [app/store/config.ts:77-78]().
- **Intelligent model selection**: Automatically chooses cost-effective models like `gpt-4o-mini` for GPT-based chats [app/store/chat.ts:122-152]().
- **Token-aware context assembly**: Prioritizes system prompts and memory before filling remaining context with recent messages [app/store/chat.ts:542-640]().
- **Per-session storage**: Tracks `lastSummarizeIndex` to avoid redundant summarization [app/store/chat.ts:92]().

**Sources:** [app/store/chat.ts:84-96](), [app/store/chat.ts:661-797](), [app/store/config.ts:66-84]()

---

## Memory Data Structure

### ChatSession Memory Fields

Each `ChatSession` defined in the chat store maintains state for the memory system:

```typescript
export interface ChatSession {
  id: string;
  topic: string;
  memoryPrompt: string;              // Compressed summary of history
  messages: ChatMessage[];
  stat: ChatStat;
  lastUpdate: number;
  lastSummarizeIndex: number;        // Index of the last message summarized
  clearContextIndex?: number;        // Boundary for "Clear Context" action
  mask: Mask;
}
```

| Field | Type | Purpose |
|-------|------|---------|
| `memoryPrompt` | `string` | Stores the summarized text generated by the LLM [app/store/chat.ts:88](). |
| `lastSummarizeIndex` | `number` | Tracks the message index up to which history has been compressed [app/store/chat.ts:92](). |
| `clearContextIndex` | `number?` | Marks a point where the user manually "cleared" history; messages before this are ignored in context [app/store/chat.ts:93](). |

**Sources:** [app/store/chat.ts:84-96](), [app/store/chat.ts:104-120]()

---

## Memory Configuration

### ModelConfig Settings

Memory behavior is governed by parameters within the `ModelConfig` object, stored in the application's global configuration:

| Parameter | Default | Description |
|-----------|---------|-------------|
| `sendMemory` | `true` | Whether to inject the `memoryPrompt` into the LLM request [app/store/config.ts:74](). |
| `historyMessageCount` | `4` | Number of recent messages to send as full text [app/store/config.ts:75](). |
| `compressMessageLengthThreshold` | `1000` | Token count trigger for summarization [app/store/config.ts:76](). |
| `compressModel` | `""` | User-specified model for summarization [app/store/config.ts:77](). |
| `compressProviderName` | `""` | Provider for the compression model [app/store/config.ts:78](). |

**Sources:** [app/store/config.ts:66-84](), [app/components/model-config.tsx:194-270]()

---

## Summarization Process

### Automatic Summarization Flow

The summarization process is orchestrated by `summarizeSession`. It is triggered within the `onNewMessage` flow after an assistant response is completed.

```mermaid
graph TD
    OnNewMessage["onNewMessage()"]
    SummarizeSession["summarizeSession(refreshTitle, session)"]
    
    CheckThreshold{"Token Count >\nThreshold?"}
    CheckSendMemory{"sendMemory\nEnabled?"}
    
    GetSummarizeModel["getSummarizeModel()"]
    FilterMessages["Filter messages from\nlastSummarizeIndex to current"]
    
    CallLLM["api.llm.chat() with\nSummarize Prompt"]
    UpdateMemory["Update session.memoryPrompt\nUpdate lastSummarizeIndex"]
    
    OnNewMessage --> SummarizeSession
    SummarizeSession --> CheckSendMemory
    CheckSendMemory -->|"Yes"| FilterMessages
    FilterMessages --> CheckThreshold
    CheckThreshold -->|"Yes"| GetSummarizeModel
    GetSummarizeModel --> CallLLM
    CallLLM --> UpdateMemory
    
    CheckSendMemory -->|"No"| End["End"]
    CheckThreshold -->|"No"| End
```
**Diagram: Summarization Logic Flow**

The system uses `countMessages` which relies on `estimateTokenLength` to check if the current uncompressed history exceeds the user's `compressMessageLengthThreshold` [app/store/chat.ts:154-159]().

**Sources:** [app/store/chat.ts:661-797](), [app/store/chat.ts:394-405]()

---

## Summarization Model Selection

### getSummarizeModel Logic

NextChat intelligently selects a model for summarization to minimize costs while maintaining quality. This is handled by `getSummarizeModel` [app/store/chat.ts:122-152]().

```mermaid
graph TD
    Start["getSummarizeModel(currentModel, provider)"]
    
    CheckGPT{"Is GPT/ChatGPT?"}
    CheckGemini{"Is Gemini?"}
    CheckDeepSeek{"Is DeepSeek?"}
    
    ReturnGPT["Return gpt-4o-mini"]
    ReturnGemini["Return gemini-1.5-flash"]
    ReturnDeepSeek["Return deepseek-chat"]
    ReturnCurrent["Return currentModel"]
    
    Start --> CheckGPT
    CheckGPT -->|"Yes"| ReturnGPT
    CheckGPT -->|"No"| CheckGemini
    CheckGemini -->|"Yes"| ReturnGemini
    CheckGemini -->|"No"| CheckDeepSeek
    CheckDeepSeek -->|"Yes"| ReturnDeepSeek
    CheckDeepSeek -->|"No"| ReturnCurrent
```
**Diagram: Automatic Model Selection Mapping**

| Provider | Auto-Selected Model | Constant |
|----------|---------------------|----------|
| OpenAI | `gpt-4o-mini` | `SUMMARIZE_MODEL` [app/constant.ts:29]() |
| Google | `gemini-1.5-flash` | `GEMINI_SUMMARIZE_MODEL` [app/constant.ts:22]() |
| DeepSeek | `deepseek-chat` | `DEEPSEEK_SUMMARIZE_MODEL` [app/constant.ts:23]() |

**Sources:** [app/store/chat.ts:122-152](), [app/constant.ts:20-30]()

---

## Context Assembly with Memory

### getMessagesWithMemory Logic

The `getMessagesWithMemory` function is the core of context injection. It assembles the payload for the LLM by combining system prompts, memory, and recent messages [app/store/chat.ts:542-640]().

```mermaid
graph TD
    Assemble["getMessagesWithMemory()"]
    
    Layer1["1. System Prompts\n(Template + MCP)"]
    Layer2["2. Memory Prompt\n(session.memoryPrompt)"]
    Layer3["3. Mask Context\n(session.mask.context)"]
    Layer4["4. Recent Messages\n(historyMessageCount)"]
    
    Assemble --> Layer1
    Layer1 --> Layer2
    Layer2 --> Layer3
    Layer3 --> Layer4
    Layer4 --> Final["Final Message Array"]
```
**Diagram: Context Layer Stack**

### Memory Prompt Formatting
The memory prompt is wrapped using localized templates. For example, in the English locale, it is formatted as:
`"This is a summary of the chat history as a recap: ${content}"` [app/locales/en.ts:646-647]().

**Sources:** [app/store/chat.ts:542-640](), [app/store/chat.ts:530-540](), [app/locales/en.ts:646-647]()

---

## Memory Reset and Management

### User-Initiated Memory Operations

Users can interact with the memory system through the UI to clear context or reset the session:

1.  **Clear Context**: Sets `clearContextIndex` to the current message count [app/store/chat.ts:93](). Messages before this index are ignored during context assembly, and the memory prompt is excluded if it refers to messages before this boundary [app/store/chat.ts:612-616]().
2.  **Reset Session**: Wipes all messages and the `memoryPrompt` string entirely [app/store/chat.ts:654-659]().

### UI Settings
The memory system is configured in the **Settings** or **Mask Config** panels via the `ModelConfigList` component [app/components/model-config.tsx:194-270]().

| UI Element | Code Entity |
|------------|-------------|
| History Count Slider | `modelConfig.historyMessageCount` |
| Compression Threshold | `modelConfig.compressMessageLengthThreshold` |
| Memory Toggle | `modelConfig.sendMemory` |
| Summary Model Select | `modelConfig.compressModel` |

**Sources:** [app/store/chat.ts:654-659](), [app/components/model-config.tsx:194-270](), [app/locales/tw.ts:136-143]()

---

## Topic Title Generation

The summarization system is also responsible for `refreshTitle` logic. If a conversation has no title (or the user requests a refresh), the summarization model is called with a specific prompt to generate a 4-5 word summary [app/store/chat.ts:685-726]().

**Topic Prompt (English):**
`"Please generate a four to five word title summarizing our conversation without any lead-in, punctuation, quotation marks, periods, symbols, bold text, or additional text. Remove enclosing quotation marks."` [app/locales/en.ts:648-649]().

**Sources:** [app/store/chat.ts:685-726](), [app/locales/en.ts:648-649](), [app/store/config.ts:51]()

---

# Page: Multimodal Features (Vision, Voice, Images)

# Multimodal Features (Vision, Voice, Images)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [app/api/artifacts/route.ts](app/api/artifacts/route.ts)
- [app/components/artifacts.module.scss](app/components/artifacts.module.scss)
- [app/components/artifacts.tsx](app/components/artifacts.tsx)
- [app/components/chat.module.scss](app/components/chat.module.scss)
- [app/components/chat.tsx](app/components/chat.tsx)
- [app/components/input-range.module.scss](app/components/input-range.module.scss)
- [app/components/input-range.tsx](app/components/input-range.tsx)
- [app/components/realtime-chat/realtime-chat.module.scss](app/components/realtime-chat/realtime-chat.module.scss)
- [app/components/realtime-chat/realtime-chat.tsx](app/components/realtime-chat/realtime-chat.tsx)
- [app/components/realtime-chat/realtime-config.tsx](app/components/realtime-chat/realtime-config.tsx)
- [app/components/sd/index.tsx](app/components/sd/index.tsx)
- [app/components/sd/sd-panel.tsx](app/components/sd/sd-panel.tsx)
- [app/components/sd/sd-sidebar.tsx](app/components/sd/sd-sidebar.tsx)
- [app/components/sd/sd.tsx](app/components/sd/sd.tsx)
- [app/components/tts-config.tsx](app/components/tts-config.tsx)
- [app/components/tts.module.scss](app/components/tts.module.scss)
- [app/components/voice-print/index.ts](app/components/voice-print/index.ts)
- [app/components/voice-print/voice-print.module.scss](app/components/voice-print/voice-print.module.scss)
- [app/components/voice-print/voice-print.tsx](app/components/voice-print/voice-print.tsx)
- [app/icons/history.svg](app/icons/history.svg)
- [app/icons/power.svg](app/icons/power.svg)
- [app/icons/speak-stop.svg](app/icons/speak-stop.svg)
- [app/icons/speak.svg](app/icons/speak.svg)
- [app/lib/audio.ts](app/lib/audio.ts)
- [app/store/sd.ts](app/store/sd.ts)
- [app/utils.ts](app/utils.ts)
- [public/audio-processor.js](public/audio-processor.js)

</details>



NextChat supports multiple modalities beyond text-based chat, including vision-capable models for image understanding, image generation via DALL-E and Stability AI, text-to-speech synthesis, and real-time voice conversations. These features enable richer interactions through visual and auditory channels.

This page documents:
- **Vision Model Support**: Image upload, processing, and vision-capable LLM integration.
- **Image Generation**: DALL-E 3 and Stability AI integration with customizable parameters.
- **Text-to-Speech**: OpenAI TTS and Microsoft Edge TTS engines.
- **Realtime Audio Chat**: Bidirectional voice communication with streaming audio and visualizers.

## Architecture Overview

NextChat's multimodal system integrates image, voice, and generation capabilities into the chat interface:

```mermaid
graph TB
    subgraph "Chat Interface [app/components/chat.tsx]"
        ChatComponent["Chat Component"]
        ChatActions["ChatActions"]
        ImageUploadButton["Image Upload Button"]
        TTSButton["TTS Playback"]
    end
    
    subgraph "Image Processing [app/utils/chat.ts]"
        compressImage["compressImage()"]
        uploadImage["uploadImage()"]
        isVisionModel["isVisionModel()"]
    end
    
    subgraph "Vision Models [app/client/platforms]"
        VisionDetection["VISION_MODEL_REGEXES"]
        OpenAIVision["GPT-4 Vision"]
        ClaudeVision["Claude 3"]
        GeminiVision["Gemini Pro Vision"]
    end
    
    subgraph "Image Generation [app/store/sd.ts]"
        isDalle3["isDalle3()"]
        SdStore["useSdStore"]
        StabilityRequest["stabilityRequestCall()"]
        DalleConfig["Size/Quality/Style"]
    end
    
    subgraph "Text-to-Speech [app/utils]"
        OpenAITTS["OpenAI TTS API"]
        EdgeTTS["MsEdgeTTS"]
        createTTSPlayer["createTTSPlayer()"]
        AudioPlayback["Audio Element"]
    end
    
    subgraph "Realtime Audio [app/components/realtime-chat]"
        RealtimeChat["RealtimeChat Component"]
        AudioHandler["AudioHandler [app/lib/audio.ts]"]
        RTClient["rt-client"]
        VoicePrint["VoicePrint [app/components/voice-print]"]
    end
    
    ChatComponent --> ChatActions
    ChatActions --> ImageUploadButton
    ChatActions --> TTSButton
    
    ImageUploadButton --> compressImage
    compressImage --> uploadImage
    
    ChatComponent --> isVisionModel
    isVisionModel --> VisionDetection
    
    ChatComponent --> isDalle3
    isDalle3 --> DalleConfig
    
    SdStore --> StabilityRequest
    
    TTSButton --> OpenAITTS
    TTSButton --> EdgeTTS
    OpenAITTS --> createTTSPlayer
    EdgeTTS --> createTTSPlayer
    
    ChatActions --> RealtimeChat
    RealtimeChat --> AudioHandler
    AudioHandler --> RTClient
    RealtimeChat --> VoicePrint
```

**Sources:** [app/components/chat.tsx:36-121](), [app/utils.ts:236-255](), [app/utils/chat.ts:1-10](), [app/components/realtime-chat/realtime-chat.tsx:14-23]()

## Vision Model Support

NextChat supports vision-capable models that can process and understand images attached to messages. The system automatically detects vision models and enables image upload functionality.

### Vision Model Detection

The `isVisionModel()` function identifies vision-capable models using pattern matching:

```mermaid
graph TD
    ModelName["Model Name String"]
    BuiltInRegex["VISION_MODEL_REGEXES [app/constant.ts]"]
    ExcludeRegex["EXCLUDE_VISION_MODEL_REGEXES [app/constant.ts]"]
    
    VisionCheck{{"isVisionModel() [app/utils.ts]"}}
    
    IsVision["Return true"]
    NotVision["Return false"]
    
    ModelName --> VisionCheck
    BuiltInRegex --> VisionCheck
    ExcludeRegex --> VisionCheck
    
    VisionCheck -->|"Matches regex"| IsVision
    VisionCheck -->|"In exclude list"| NotVision
    VisionCheck -->|"No match"| NotVision
```

**Sources:** [app/utils.ts:12-13](), [app/utils.ts:283-293]()

### Image Upload and Processing

When a vision model is active, the chat interface displays an image upload button.

- **Compression**: The `compressImage()` utility reduces image file size to a target (usually 256KB) before transmission to save bandwidth and meet API limits.
- **Upload Utility**: `uploadImageRemote` (aliased from `app/utils/chat`) handles the persistence or caching of the image blob.
- **UI State**: Attached images are stored in the local component state and rendered as thumbnails with a delete option.

**Sources:** [app/components/chat.tsx:80-80](), [app/components/chat.tsx:624-630](), [app/components/chat.module.scss:3-43]()

## Image Generation (DALL-E & Stability AI)

NextChat supports dedicated image generation via DALL-E 3 (integrated into the OpenAI provider) and a standalone Stability AI interface.

### Stability AI (SD) Integration

NextChat includes a specialized Stable Diffusion (SD) interface managed by `useSdStore`.

- **State Management**: `useSdStore` tracks the list of generated images (`draw`), current model selection, and generation parameters.
- **Task Flow**: `sendTask()` initiates a request, which triggers `stabilityRequestCall()`.
- **API Communication**: Requests are sent to the Stability AI endpoint (configured in `accessStore`) using `FormData` containing the prompt and parameters.
- **Response Handling**: Successful generations are converted from base64 to blobs using `base64Image2Blob()` and then "uploaded" via `uploadImage()` to get a local URL for display.

**Sources:** [app/store/sd.ts:28-42](), [app/store/sd.ts:58-64](), [app/store/sd.ts:65-136](), [app/components/sd/sd.tsx:90-153]()

### UI Controls for Generation

The `SdPanel` component provides granular control over generation parameters:
- **Prompt & Negative Prompt**: Textareas for describing what to (and what not to) generate.
- **Model Version**: Selectors for SD3 Medium, Large, etc.
- **Aspect Ratio**: Pre-defined ratios (1:1, 16:9, etc.).
- **Image Style**: Styles like "Cinematic", "Anime", or "Pixel Art".

**Sources:** [app/components/sd/sd-panel.tsx:9-100](), [app/components/sd/sd-panel.tsx:166-212]()

## Text-to-Speech (TTS)

NextChat supports two TTS engines: OpenAI's native TTS API and Microsoft Edge TTS.

### Microsoft Edge TTS

The `MsEdgeTTS` utility provides high-quality speech synthesis without requiring an OpenAI API key for voice, using Microsoft's Edge browser TTS endpoints.

- **Implementation**: Managed in `app/utils/ms_edge_tts.ts`.
- **Format**: Supports multiple output formats via `OUTPUT_FORMAT`.
- **Integration**: Used within the chat component to provide voice playback for assistant messages.

**Sources:** [app/utils/ms_edge_tts.ts:1-25](), [app/components/chat.tsx:121-121]()

### TTS Playback Logic

The `createTTSPlayer` utility manages the audio lifecycle:
- **Initialization**: Creates a global player instance.
- **Playback**: The `SpeakIcon` and `SpeakStopIcon` in the chat UI trigger `ttsPlayer.play()` or `ttsPlayer.stop()`.
- **State**: Tracks whether a message is currently being synthesized to toggle UI icons.

**Sources:** [app/utils/audio.ts:120-120](), [app/components/chat.tsx:131-131](), [app/components/chat.tsx:19-20]()

## Realtime Audio Chat

The `RealtimeChat` component provides a low-latency, bidirectional voice interface using the OpenAI/Azure Realtime API.

### Realtime Architecture

```mermaid
sequenceDiagram
    participant User
    participant RC as "RealtimeChat [app/components/realtime-chat]"
    participant AH as "AudioHandler [app/lib/audio.ts]"
    participant RTC as "RTClient [rt-client]"
    participant API as "OpenAI/Azure Realtime"

    User->>RC: Click Connect
    RC->>RTC: new RTClient(config)
    RC->>RTC: configure(modalities: ["audio", "text"])
    RC->>AH: initialize()
    
    User->>AH: Speak (Microphone)
    AH->>RC: onChunk(uint8Data)
    RC->>RTC: sendAudio(chunk)
    RTC->>API: WebSocket Stream
    
    API->>RTC: Audio Response Event
    RTC->>RC: handleResponse()
    RC->>AH: playChunk(audio)
    AH->>User: Speaker Output
```

**Sources:** [app/components/realtime-chat/realtime-chat.tsx:59-119](), [app/components/realtime-chat/realtime-chat.tsx:151-201](), [app/lib/audio.ts:35-84]()

### Audio Processing & Visualization

- **AudioHandler**: Manages the `AudioContext`. It uses an `AudioWorkletNode` ("audio-recorder-processor") to capture microphone input and a `ChannelMergerNode` to combine input/output for analysis.
- **VoicePrint**: A React component that renders a canvas-based frequency visualizer. It takes `frequencies` from the `AudioHandler` and draws a symmetric waveform using quadratic Bezier curves.
- **VAD (Voice Activity Detection)**: Supports `server_vad` configuration in the `RTClient` to automatically detect when the user stops speaking.

**Sources:** [app/lib/audio.ts:17-33](), [app/lib/audio.ts:109-150](), [app/components/voice-print/voice-print.tsx:9-180](), [app/components/realtime-chat/realtime-chat.tsx:73-75]()

### Data Flow for Voice Messages

When a realtime session generates audio, it is also transcribed and added to the chat history:
1. **Transcription**: The `handleInputAudio` and `handleResponse` functions extract text from the realtime events.
2. **Message Creation**: `createMessage` is called to generate standard `ChatMessage` objects.
3. **Audio Persistence**: The `AudioHandler.savePlayFile()` method generates a `Blob` of the assistant's response, which is then uploaded via `uploadImage` to generate an `audio_url` stored in the message.

**Sources:** [app/components/realtime-chat/realtime-chat.tsx:188-198](), [app/components/realtime-chat/realtime-chat.tsx:203-215]()

---

# Page: Cloud Synchronization

# Cloud Synchronization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [app/api/upstash/[action]/[...key]/route.ts](app/api/upstash/[action]/[...key]/route.ts)
- [app/api/webdav/[...path]/route.ts](app/api/webdav/[...path]/route.ts)
- [app/components/settings.tsx](app/components/settings.tsx)
- [app/locales/cn.ts](app/locales/cn.ts)
- [app/locales/en.ts](app/locales/en.ts)
- [app/store/sync.ts](app/store/sync.ts)
- [app/utils/cloud/upstash.ts](app/utils/cloud/upstash.ts)
- [app/utils/cloud/webdav.ts](app/utils/cloud/webdav.ts)
- [docs/synchronise-chat-logs-cn.md](docs/synchronise-chat-logs-cn.md)

</details>



This document covers NextChat's cloud synchronization system that enables users to backup and sync their chat data, settings, and masks across devices. The system supports two cloud storage providers: WebDAV and Upstash Redis, with automatic conflict resolution and secure proxy-based access.

For information about data export formats and local backup functionality, see [Memory & Summarization](#5.3). For general configuration management, see [Configuration & Settings](#8).

## Architecture Overview

NextChat's cloud synchronization system consists of a central sync store, provider-specific clients, server-side proxy routes, and synchronization operations that merge local and remote application state.

Title: Cloud Sync Data Flow
```mermaid
graph TB
    subgraph "Frontend"
        SyncStore["useSyncStore"]
        LocalState["getLocalAppState()"]
        UI["Settings UI"]
    end
    
    subgraph "Cloud Clients"
        WebDavClient["createWebDavClient()"]
        UpstashClient["createUpstashClient()"]
    end
    
    subgraph "Proxy Routes"
        WebDavRoute["/api/webdav/[...path]"]
        UpstashRoute["/api/upstash/[action]/[...key]"]
    end
    
    subgraph "External Services"
        WebDavServer["WebDAV Server"]
        UpstashRedis["Upstash Redis"]
    end
    
    UI --> SyncStore
    SyncStore --> LocalState
    SyncStore --> WebDavClient
    SyncStore --> UpstashClient
    
    WebDavClient --> WebDavRoute
    UpstashClient --> UpstashRoute
    
    WebDavRoute --> WebDavServer
    UpstashRoute --> UpstashRedis
    
    SyncStore -.->|"sync()"| LocalState
    SyncStore -.->|"export()"| LocalState
    SyncStore -.->|"import()"| LocalState
```

**Sources:** [app/store/sync.ts:1-151](), [app/utils/cloud/webdav.ts:1-98](), [app/utils/cloud/upstash.ts:1-111]()

## Sync Store

The `useSyncStore` is the central Zustand store that manages synchronization state, configuration, and operations. It maintains provider configurations, sync timestamps, and exposes methods for all sync operations.

### Store State Structure

| Field | Type | Purpose |
|-------|------|---------|
| `provider` | `ProviderType` | Currently selected sync provider (WebDAV or Upstash) [app/store/sync.ts:26]() |
| `useProxy` | `boolean` | Whether to use server-side proxy for requests [app/store/sync.ts:27]() |
| `proxyUrl` | `string` | Custom proxy URL for self-hosted deployments [app/store/sync.ts:28]() |
| `webdav` | `WebDavConfig` | WebDAV server configuration [app/store/sync.ts:30-34]() |
| `upstash` | `UpstashConfig` | Upstash Redis configuration [app/store/sync.ts:36-40]() |
| `lastSyncTime` | `number` | Timestamp of last successful sync [app/store/sync.ts:42]() |
| `lastProvider` | `string` | Provider used for last sync [app/store/sync.ts:43]() |

**Sources:** [app/store/sync.ts:25-44]()

### Core Sync Operations

The sync store provides several key methods for managing cloud synchronization:

| Method | Purpose |
|--------|---------|
| `cloudSync()` | Validates if current provider configuration is complete [app/store/sync.ts:49-52]() |
| `sync()` | Performs bidirectional sync with merge conflict resolution [app/store/sync.ts:91-120]() |
| `export()` | Downloads current app state as JSON file [app/store/sync.ts:58-68]() |
| `import()` | Imports app state from uploaded JSON file [app/store/sync.ts:70-83]() |
| `check()` | Tests connectivity to configured cloud provider [app/store/sync.ts:122-125]() |
| `getClient()` | Creates appropriate cloud client based on current provider [app/store/sync.ts:85-89]() |

**Sources:** [app/store/sync.ts:49-126]()

## Cloud Provider Implementations

NextChat supports two cloud storage providers through a unified client interface, each with specific capabilities and limitations.

### WebDAV Provider

The WebDAV implementation supports any WebDAV-compatible server and stores data as a single JSON file at a fixed path.

Title: WebDAV Client Architecture
```mermaid
graph LR
    WebDavClient["createWebDavClient()"]
    WebDavConfig["webdav config"]
    WebDavMethods["check()/get()/set()"]
    WebDavPath["STORAGE_KEY/backup.json"]
    
    WebDavClient --> WebDavConfig
    WebDavClient --> WebDavMethods
    WebDavMethods --> WebDavPath
    
    WebDavConfig --> |"endpoint"| WebDavServer["WebDAV Server"]
    WebDavConfig --> |"username/password"| BasicAuth["Basic Auth"]
```

The WebDAV client performs these operations:
- **MKCOL**: Creates the storage folder if it doesn't exist [app/utils/cloud/webdav.ts:17]()
- **GET**: Retrieves the backup JSON file [app/utils/cloud/webdav.ts:38]()
- **PUT**: Uploads the backup JSON file [app/utils/cloud/webdav.ts:53]()
- **Authentication**: Uses Basic Auth with base64-encoded credentials [app/utils/cloud/webdav.ts:62-68]()

**Sources:** [app/utils/cloud/webdav.ts:7-97]()

### Upstash Redis Provider

The Upstash implementation uses Redis for storage and handles large data by automatically chunking content to stay within Upstash's 1MB request limit.

Title: Upstash Redis Client Logic
```mermaid
graph TB
    UpstashClient["createUpstashClient()"]
    ChunkLogic["chunks() iterator"]
    RedisOps["redisGet()/redisSet()"]
    
    UpstashClient --> ChunkLogic
    UpstashClient --> RedisOps
    
    ChunkLogic --> ChunkKeys["{storeKey}-chunk-{i}"]
    ChunkLogic --> CountKey["{storeKey}-chunk-count"]
    
    RedisOps --> UpstashAPI["Upstash Redis API"]
```

Key features:
- **Automatic Chunking**: Splits large payloads into chunks using the `chunks()` utility [app/utils/cloud/upstash.ts:71]()
- **Chunk Management**: Tracks chunk count via `{storeKey}-chunk-count` and reassembles on retrieval [app/utils/cloud/upstash.ts:11-12](), [app/utils/cloud/upstash.ts:55-64]()
- **Bearer Auth**: Uses API key for authentication [app/utils/cloud/upstash.ts:78-82]()
- **Error Handling**: Graceful handling of missing or partial data [app/utils/cloud/upstash.ts:18-30]()

**Sources:** [app/utils/cloud/upstash.ts:8-110]()

## Proxy System

NextChat implements server-side proxy routes to securely access cloud providers while preventing SSRF attacks and maintaining CORS compatibility.

### WebDAV Proxy Route

The WebDAV proxy route at `/api/webdav/[...path]` provides secure access to WebDAV servers with strict validation.

#### Security Controls

| Control | Implementation |
|---------|----------------|
| **Endpoint Validation** | Only allows pre-approved WebDAV endpoints [app/api/webdav/[...path]/route.ts:34-59]() |
| **Method Restriction** | Only permits MKCOL, GET, and PUT operations [app/api/webdav/[...path]/route.ts:69-83]() |
| **Path Validation** | Enforces specific folder and file patterns [app/api/webdav/[...path]/route.ts:86-122]() |
| **Authentication Passthrough** | Forwards authorization headers securely [app/api/webdav/[...path]/route.ts:133]() |

Title: WebDAV Proxy Validation Flow
```mermaid
graph TB
    Request["Client Request"]
    Validation["Security Validation"]
    ProxyRequest["Proxy to WebDAV"]
    
    Request --> Validation
    Validation --> |"Valid"| ProxyRequest
    Validation --> |"Invalid"| ErrorResponse["400/403 Error"]
    
    Validation --> EndpointCheck["Allowed Endpoints Check"]
    Validation --> MethodCheck["MKCOL/GET/PUT Only"]
    Validation --> PathCheck["Folder/File Path Validation"]
```

**Sources:** [app/api/webdav/[...path]/route.ts:20-161]()

### Upstash Proxy Route

The Upstash proxy route at `/api/upstash/[action]/[...key]` provides controlled access to Upstash Redis with domain and operation restrictions.

#### Security Features
- **Domain Restriction**: Only allows hostnames ending in `.upstash.io` [app/api/upstash/[action]/[...key]/route.ts:15]()
- **Action Whitelist**: Only permits `get` and `set` operations [app/api/upstash/[action]/[...key]/route.ts:28]()
- **Auth Forwarding**: Passes through authorization headers [app/api/upstash/[action]/[...key]/route.ts:50]()

**Sources:** [app/api/upstash/[action]/[...key]/route.ts:3-74]()

## Sync Flow and Conflict Resolution

The synchronization process implements a merge-based conflict resolution strategy that combines local and remote state changes.

Title: Bidirectional Sync Sequence
```mermaid
sequenceDiagram
    participant UI as "Settings UI"
    participant Store as "useSyncStore"
    participant Client as "Cloud Client"
    participant Remote as "Remote Storage"
    
    UI->>Store: sync()
    Store->>Store: getLocalAppState()
    Store->>Client: getClient()
    Store->>Client: get(username)
    Client->>Remote: Fetch remote state
    Remote-->>Client: JSON state or empty
    Client-->>Store: Remote state
    
    alt Remote state exists
        Store->>Store: mergeAppState(local, remote)
        Store->>Store: setLocalAppState(merged)
    else Remote state empty
        Note over Store: Use local state as authoritative
    end
    
    Store->>Client: set(username, localState)
    Client->>Remote: Upload merged state
    Store->>Store: markSyncTime()
```

### Merge Strategy

The `mergeAppState()` function (imported into `useSyncStore`) implements the conflict resolution logic:
1. **Chat Sessions**: Merges by session ID, keeping newer messages [app/store/sync.ts:109]()
2. **Settings**: Remote settings typically override local ones [app/store/sync.ts:109]()
3. **Masks**: Merges by mask ID, preserving user customizations [app/store/sync.ts:109]()
4. **Timestamps**: Tracks sync time to detect conflicts [app/store/sync.ts:54-56]()

**Sources:** [app/store/sync.ts:91-120](), [app/utils/sync.ts:8-10]()

## Import and Export Operations

The sync store provides local backup functionality that complements cloud synchronization.

### Export Functionality

The `export()` method creates a timestamped JSON backup file:
- **Desktop App**: Uses `_` instead of `/` or `:` for filename compatibility [app/store/sync.ts:60-63]()
- **Web App**: Uses standard locale-formatted timestamp [app/store/sync.ts:64]()
- **Content**: Complete application state via `getLocalAppState()` [app/store/sync.ts:59]()

### Import Functionality  

The `import()` method handles file uploads with error handling:
- **File Reading**: Uses `readFromFile()` utility [app/store/sync.ts:71]()
- **State Merge**: Applies `mergeAppState()` logic [app/store/sync.ts:76]()
- **Auto Reload**: Refreshes application after successful import [app/store/sync.ts:78]()

**Sources:** [app/store/sync.ts:58-83]()

## Configuration and Setup

Cloud synchronization requires provider-specific configuration stored in the sync store state.

### WebDAV Configuration

| Field | Purpose |
|-------|---------|
| `endpoint` | WebDAV server URL [app/store/sync.ts:31]() |
| `username` | WebDAV username [app/store/sync.ts:32]() |
| `password` | WebDAV password [app/store/sync.ts:33]() |

### Upstash Configuration

| Field | Purpose |
|-------|---------|
| `endpoint` | Upstash Redis REST URL [app/store/sync.ts:37]() |
| `username` | Backup name (defaults to `STORAGE_KEY`) [app/store/sync.ts:38]() |
| `apiKey` | Upstash Redis REST Token [app/store/sync.ts:39]() |

**Sources:** [app/store/sync.ts:25-44](), [app/locales/cn.ts:247-257]()

---

# Page: Desktop Application (Tauri)

# Desktop Application (Tauri)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [app/components/plugin.module.scss](app/components/plugin.module.scss)
- [app/components/plugin.tsx](app/components/plugin.tsx)
- [app/global.d.ts](app/global.d.ts)
- [app/store/plugin.ts](app/store/plugin.ts)
- [app/utils/stream.ts](app/utils/stream.ts)
- [public/macos.png](public/macos.png)
- [src-tauri/Cargo.lock](src-tauri/Cargo.lock)
- [src-tauri/Cargo.toml](src-tauri/Cargo.toml)
- [src-tauri/icons/128x128.png](src-tauri/icons/128x128.png)
- [src-tauri/icons/Square107x107Logo.png](src-tauri/icons/Square107x107Logo.png)
- [src-tauri/icons/Square142x142Logo.png](src-tauri/icons/Square142x142Logo.png)
- [src-tauri/icons/Square150x150Logo.png](src-tauri/icons/Square150x150Logo.png)
- [src-tauri/icons/Square44x44Logo.png](src-tauri/icons/Square44x44Logo.png)
- [src-tauri/icons/Square71x71Logo.png](src-tauri/icons/Square71x71Logo.png)
- [src-tauri/icons/Square89x89Logo.png](src-tauri/icons/Square89x89Logo.png)
- [src-tauri/icons/StoreLogo.png](src-tauri/icons/StoreLogo.png)
- [src-tauri/icons/icon.icns](src-tauri/icons/icon.icns)
- [src-tauri/icons/icon.png](src-tauri/icons/icon.png)
- [src-tauri/src/main.rs](src-tauri/src/main.rs)
- [src-tauri/src/stream.rs](src-tauri/src/stream.rs)
- [src-tauri/tauri.conf.json](src-tauri/tauri.conf.json)

</details>



This document covers the Tauri-based desktop application implementation of NextChat, including its native capabilities, configuration, custom streaming system, and integration with the core web application. This desktop version provides enhanced functionality compared to the web version, including native file system access, system notifications, and optimized HTTP request handling.

For information about other deployment options, see [Installation & Deployment](#2.1). For details about the native Rust implementation and window management, see [Native Features & Rust Backend](#6.2).

## Architecture Overview

The desktop application is built using Tauri, which combines a Rust backend with the existing Next.js frontend. This hybrid architecture allows NextChat to leverage native operating system capabilities while maintaining the same user interface and core functionality as the web version.

```mermaid
graph TB
    subgraph "Desktop Application Architecture"
        subgraph "Frontend Layer"
            NEXTJS["Next.js App<br/>(localhost:3000)"]
            TAURI_API["window.__TAURI__<br/>global.d.ts"]
            STREAM_UTILS["app/utils/stream.ts<br/>fetch() wrapper"]
        end
        
        subgraph "Tauri Runtime"
            WEBVIEW["WebView Container"]
            IPC["IPC Bridge"]
        end
        
        subgraph "Rust Backend"
            MAIN["src-tauri/src/main.rs<br/>main() Entry"]
            STREAM_CMD["src-tauri/src/stream.rs<br/>stream_fetch()"]
            PLUGINS["tauri_plugin_window_state"]
        end
        
        subgraph "Native APIs"
            FS["File System"]
            NOTIF["Notifications"]
            CLIPBOARD["Clipboard"]
            DIALOG["Native Dialogs"]
            HTTP["reqwest Client"]
        end
    end
    
    NEXTJS --> TAURI_API
    TAURI_API --> IPC
    IPC --> MAIN
    MAIN --> STREAM_CMD
    MAIN --> PLUGINS
    
    STREAM_CMD --> HTTP
    PLUGINS --> FS
    PLUGINS --> NOTIF
    PLUGINS --> CLIPBOARD
    PLUGINS --> DIALOG
    
    STREAM_UTILS -.->|"if window.__TAURI__"| TAURI_API
```

**Desktop Application Architecture Diagram**
Sources: [src-tauri/src/main.rs:6-12](), [src-tauri/tauri.conf.json:1-120](), [app/utils/stream.ts:22-108](), [app/global.d.ts:13-43]()

## Tauri Configuration & Build

The desktop application's behavior is controlled by the `tauri.conf.json` configuration file and Rust dependencies defined in `Cargo.toml`. The build process transforms the Next.js frontend into a native binary.

For details, see [Tauri Configuration & Build](#6.1).

```mermaid
graph LR
    subgraph "Tauri Configuration Structure"
        CONF["tauri.conf.json"]
        
        subgraph "Build Settings"
            BUILD["beforeBuildCommand<br/>yarn export"]
            DEV["beforeDevCommand<br/>yarn export:dev"]
            DIST["distDir: ../out"]
        end
        
        subgraph "Security Allowlist"
            SHELL["shell.open"]
            DIALOG["dialog.all"]
            CLIP["clipboard.all"]
            WIN["window.all: false"]
            FS["fs.all: true"]
            NOTIF["notification.all"]
            HTTP["http.request"]
        end
        
        subgraph "Window Config"
            SIZE["960x600"]
            TITLE["NextChat"]
            STYLE["titleBarStyle: Overlay"]
        end
    end
    
    CONF --> BUILD
    CONF --> DEV
    CONF --> DIST
    CONF --> SHELL
    CONF --> DIALOG
    CONF --> CLIP
    CONF --> WIN
    CONF --> FS
    CONF --> NOTIF
    CONF --> HTTP
    CONF --> SIZE
    CONF --> TITLE
    CONF --> STYLE
```

**Tauri Configuration Components**
Sources: [src-tauri/tauri.conf.json:3-9](), [src-tauri/tauri.conf.json:15-58](), [src-tauri/tauri.conf.json:108-118]()

### Key Build Features

| Feature | Implementation |
|---------|----------------|
| **Frontend Export** | Triggered by `yarn export` into the `../out` directory ([src-tauri/tauri.conf.json:4-7]()) |
| **Rust Dependencies** | Managed in `Cargo.toml`, including `reqwest` and `tauri-plugin-window-state` ([src-tauri/Cargo.toml:39-41]()) |
| **Auto-Updater** | Configured via GitHub releases endpoint with minisign public key ([src-tauri/tauri.conf.json:97-107]()) |

Sources: [src-tauri/tauri.conf.json:3-9](), [src-tauri/Cargo.toml:1-50](), [src-tauri/tauri.conf.json:97-107]()

## Native Features & Rust Backend

The desktop application implements a custom HTTP streaming system in Rust to bypass browser limitations and provides direct access to native APIs.

For details, see [Native Features & Rust Backend](#6.2).

```mermaid
sequenceDiagram
    participant FE as "Frontend<br/>app/utils/stream.ts"
    participant TAURI as "Tauri IPC Bridge"
    participant RUST as "Rust Backend<br/>src-tauri/src/stream.rs"
    participant HTTP as "reqwest Client"
    
    FE->>TAURI: invoke('stream_fetch', {url, method, headers, body})
    TAURI->>RUST: stream_fetch()
    
    Note over RUST: REQUEST_COUNTER.fetch_add(1)
    
    RUST->>HTTP: request.send()
    
    loop Stream Response
        HTTP-->>RUST: bytes chunk
        RUST->>TAURI: emit('stream-response', ChunkPayload)
        TAURI->>FE: listen('stream-response')
        FE->>FE: writer.write(chunk)
    end
    
    RUST->>TAURI: emit('stream-response', EndPayload)
    FE->>FE: writer.close()
```

**Native HTTP Streaming Sequence**
Sources: [app/utils/stream.ts:22-108](), [src-tauri/src/stream.rs:35-144]()

### Native Implementation Details

- **Custom Fetch**: The `app/utils/stream.ts` file overrides the standard `fetch` when `window.__TAURI__` is detected, using `invoke("stream_fetch")` ([app/utils/stream.ts:22-23](), [app/utils/stream.ts:77-78]()).
- **Rust Streaming**: `stream.rs` uses an `AtomicU32` counter to track concurrent requests and emits `ChunkPayload` via `window.emit` ([src-tauri/src/stream.rs:12-16](), [src-tauri/src/stream.rs:100-100]()).
- **Type Definitions**: `app/global.d.ts` provides TypeScript interfaces for the `window.__TAURI__` object, covering `fs`, `notification`, `dialog`, and `updater` ([app/global.d.ts:13-43]()).
- **Window State**: The application uses `tauri-plugin-window-state` in `main.rs` to persist window dimensions and position ([src-tauri/src/main.rs:9-9]()).

Sources: [app/utils/stream.ts:22-108](), [src-tauri/src/stream.rs:1-144](), [app/global.d.ts:13-43](), [src-tauri/src/main.rs:1-13]()

## Plugin System Desktop Integration

The plugin system has special logic for the desktop environment, particularly regarding network requests and authentication.

| Feature | Implementation Logic |
|---------|----------------------|
| **Environment Check** | Determined by `getClientConfig()?.isApp` ([app/store/plugin.ts:10-10]()) |
| **Request Adapter** | Uses a custom `adapter` when `window.__TAURI__` is present ([app/store/plugin.ts:74-74]()) |
| **Base URL** | Skips `/api/proxy` in desktop mode, using the direct `serverURL` ([app/store/plugin.ts:57-57]()) |

Sources: [app/store/plugin.ts:10-78]()

---

# Page: Tauri Configuration & Build

# Tauri Configuration & Build

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/app.yml](.github/workflows/app.yml)
- [.github/workflows/sync.yml](.github/workflows/sync.yml)
- [app/global.d.ts](app/global.d.ts)
- [app/layout.tsx](app/layout.tsx)
- [app/page.tsx](app/page.tsx)
- [package.json](package.json)
- [src-tauri/Cargo.lock](src-tauri/Cargo.lock)
- [src-tauri/Cargo.toml](src-tauri/Cargo.toml)
- [src-tauri/src/main.rs](src-tauri/src/main.rs)
- [src-tauri/tauri.conf.json](src-tauri/tauri.conf.json)
- [yarn.lock](yarn.lock)

</details>



This page documents the Tauri-based desktop application architecture for NextChat. It covers the configuration of the Rust backend, the build pipeline that transforms a Next.js export into a native binary, and the platform-specific packaging requirements.

## 1. Build Pipeline Overview

The NextChat desktop application is built by wrapping a static export of the Next.js frontend within a Tauri native shell. The process involves generating a production-ready static web bundle and then compiling the Rust-based Tauri core.

### 1.1 Build Stages

The build pipeline is orchestrated through `package.json` scripts and `tauri.conf.json` hooks:

1.  **Frontend Export**: The Next.js application is compiled using `BUILD_MODE=export` and `BUILD_APP=1` [package.json:12](). This generates a static site in the `out/` directory.
2.  **Tauri Pre-processing**: Tauri executes the `beforeBuildCommand` specified in its configuration [src-tauri/tauri.conf.json:4]().
3.  **Rust Compilation**: The Tauri CLI invokes `cargo build` to compile the Rust backend located in `src-tauri/`.
4.  **Bundling**: Tauri packages the compiled binary and the web assets into platform-specific installers (e.g., `.dmg`, `.msi`, `.deb`).

### 1.2 Build Flow Diagram

Title: NextChat Build & Packaging Flow
```mermaid
graph TD
    subgraph "Frontend Space (Node.js)"
        A["yarn export"] --> B["next build"]
        B --> C["Static Assets (/out)"]
    end

    subgraph "Tauri Space (Rust/Cargo)"
        D["tauri.conf.json"] -- "beforeBuildCommand" --> A
        C -- "distDir" --> E["Tauri Bundler"]
        F["Cargo.toml"] --> G["Rust Binary"]
        G --> E
    end

    subgraph "Output Space"
        E --> H["macOS (.dmg/.app)"]
        E --> I["Windows (.msi/.exe)"]
        E --> J["Linux (.deb/.appimage)"]
    end
```
**Sources:** [package.json:12-15](), [src-tauri/tauri.conf.json:3-9]()

## 2. Tauri Configuration (`tauri.conf.json`)

The `tauri.conf.json` file defines the bridge between the web frontend and the native operating system.

### 2.1 Key Configuration Parameters

| Parameter | Value | Description |
| :--- | :--- | :--- |
| `beforeBuildCommand` | `yarn export` | Command run before compiling the native app [src-tauri/tauri.conf.json:4]() |
| `devPath` | `http://localhost:3000` | URL used during development mode [src-tauri/tauri.conf.json:6]() |
| `distDir` | `../out` | Path to the static assets generated by Next.js [src-tauri/tauri.conf.json:7]() |
| `identifier` | `com.yida.chatgpt.next.web` | Unique application ID for OS integration [src-tauri/tauri.conf.json:75]() |
| `titleBarStyle` | `Overlay` | Configures the window to use a modern overlay title bar [src-tauri/tauri.conf.json:116]() |

### 2.2 Security & Allowlist

NextChat restricts native API access via the Tauri allowlist to minimize the attack surface:

*   **HTTP**: Enabled with scope for `https://*` and `http://*` to allow LLM API requests [src-tauri/tauri.conf.json:54-58]().
*   **Window**: Access to `close`, `hide`, `maximize`, and `minimize` for custom window controls [src-tauri/tauri.conf.json:34-47]().
*   **FS & Dialog**: Enabled for exporting chat history and saving files [src-tauri/tauri.conf.json:21-28](), [src-tauri/tauri.conf.json:48-50]().
*   **Shell**: Restricted to `open: true`, allowing the app to open links in the default browser [src-tauri/tauri.conf.json:17-20]().

**Sources:** [src-tauri/tauri.conf.json:14-59]()

## 3. Rust Backend Configuration (`Cargo.toml`)

The Rust backend provides high-performance capabilities that are unavailable or restricted in the browser environment.

### 3.1 Core Dependencies

The `src-tauri/Cargo.toml` file manages native dependencies:

*   **tauri**: The core framework, configured with features like `http-all`, `notification-all`, and `updater` [src-tauri/Cargo.toml:20-38]().
*   **tauri-plugin-window-state**: Persists window size and position across restarts [src-tauri/Cargo.toml:39]().
*   **reqwest & futures-util**: Used for the custom native streaming implementation [src-tauri/Cargo.toml:41-42]().

### 3.2 Native Entity Mapping

Title: Code Entity Mapping - Rust to TypeScript
```mermaid
graph LR
    subgraph "Rust (src-tauri/src/main.rs)"
        M["main()"] --> H["invoke_handler"]
        H --> SF["stream::stream_fetch"]
        P["plugin"] --> WS["tauri_plugin_window_state"]
    end

    subgraph "TypeScript (app/global.d.ts)"
        T["window.__TAURI__"] --> I["invoke('command')"]
        T --> NF["notification.sendNotification"]
        T --> HTTP["http.fetch"]
    end

    SF -. "Called via" .-> I
```
**Sources:** [src-tauri/src/main.rs:6-12](), [app/global.d.ts:13-43](), [src-tauri/Cargo.toml:17-43]()

## 4. Platform-Specific Packaging

The release process is automated via GitHub Actions, targeting multiple architectures.

### 4.1 Build Matrix

The `app.yml` workflow defines the target platforms:

| OS | Architecture | Rust Target |
| :--- | :--- | :--- |
| Ubuntu | x86_64 | `x86_64-unknown-linux-gnu` |
| macOS | Universal | `x86_64-apple-darwin`, `aarch64-apple-darwin` |
| Windows | x86_64 | `x86_64-pc-windows-msvc` |

**Sources:** [.github/workflows/app.yml:42-52]()

### 4.2 Application Updates

NextChat uses the Tauri Updater for seamless desktop updates.
*   **Endpoint**: Releases are tracked via the GitHub repository's latest release JSON [src-tauri/tauri.conf.json:99-101]().
*   **Security**: Updates are verified using a Minisign public key [src-tauri/tauri.conf.json:106]().
*   **Windows**: Configured for `passive` installation mode [src-tauri/tauri.conf.json:104]().

**Sources:** [src-tauri/tauri.conf.json:97-107]()

## 5. Environment & Metadata Integration

During the build, frontend metadata is injected into the HTML layout to inform the client of its environment.

*   **Version Tracking**: The version is pulled from `tauri.conf.json` during the release workflow [.github/workflows/app.yml:23]().
*   **Client Configuration**: The `RootLayout` component injects client-side configuration into a `<meta>` tag using `getClientConfig()` [app/layout.tsx:40]().
*   **Conditional Rendering**: Features like Vercel Analytics or Google Tag Manager are conditionally rendered based on `serverConfig` [app/layout.tsx:54-68]().

**Sources:** [app/layout.tsx:30-72](), [.github/workflows/app.yml:22-23]()

---

# Page: Native Features & Rust Backend

# Native Features & Rust Backend

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [app/components/plugin.module.scss](app/components/plugin.module.scss)
- [app/components/plugin.tsx](app/components/plugin.tsx)
- [app/global.d.ts](app/global.d.ts)
- [app/store/plugin.ts](app/store/plugin.ts)
- [app/utils/stream.ts](app/utils/stream.ts)
- [src-tauri/Cargo.lock](src-tauri/Cargo.lock)
- [src-tauri/Cargo.toml](src-tauri/Cargo.toml)
- [src-tauri/src/main.rs](src-tauri/src/main.rs)
- [src-tauri/src/stream.rs](src-tauri/src/stream.rs)
- [src-tauri/tauri.conf.json](src-tauri/tauri.conf.json)

</details>



This page documents the native implementation of NextChat's desktop application. By leveraging the Tauri framework, NextChat provides a native experience that includes direct HTTP streaming from the Rust backend, persistent window state management, and access to system-level APIs not available in standard web environments.

## Native HTTP Streaming

NextChat implements a custom streaming fetch mechanism in Rust to bypass browser-based CORS limitations and provide more robust network handling for LLM interactions in the desktop version.

### Rust Implementation (`stream.rs`)

The core of the native networking is handled in `src-tauri/src/stream.rs`. It uses `reqwest` for performing asynchronous HTTP requests and `tokio` (via Tauri's async runtime) for managing streams.

*   **`stream_fetch`**: A Tauri command invoked by the frontend. It initializes a `reqwest::Client`, parses headers, and starts an asynchronous request [src-tauri/src/stream.rs:35-41]().
*   **Request Identification**: Uses a global `REQUEST_COUNTER` (`AtomicU32`) to assign unique IDs to every request, ensuring that asynchronous chunks are routed to the correct frontend listener [src-tauri/src/stream.rs:12-16]().
*   **Data Flow**: 
    1.  The command returns a `StreamResponse` containing the status code and headers immediately after the connection is established [src-tauri/src/stream.rs:114-120]().
    2.  A background task is spawned using `tauri::async_runtime::spawn` to consume the byte stream [src-tauri/src/stream.rs:93-94]().
    3.  As chunks arrive, they are emitted to the frontend via `window.emit("stream-response", ...)` using the `ChunkPayload` struct [src-tauri/src/stream.rs:96-103]().
    4.  An `EndPayload` is emitted once the stream is exhausted [src-tauri/src/stream.rs:109-111]().

### Frontend Integration (`stream.ts`)

The frontend bridges the native command to a standard `Response` object using a `TransformStream`.

*   **`fetch` wrapper**: Intercepts standard fetch calls when `window.__TAURI__` is detected [app/utils/stream.ts:22-23]().
*   **Event Listening**: Listens for the `stream-response` event and writes incoming chunks into a `WritableStream` [app/utils/stream.ts:50-61]().
*   **Command Invocation**: Calls the Rust command `stream_fetch` with the request details [app/utils/stream.ts:77-87]().

### Native Streaming Sequence
The following diagram illustrates the interaction between the TypeScript frontend and the Rust backend during a streaming request.

```mermaid
sequenceDiagram
    participant TS as "app/utils/stream.ts"
    participant RS_Cmd as "stream::stream_fetch"
    participant RS_Task as "tokio::task (stream.rs)"
    participant LLM as "LLM API Endpoint"

    TS->>RS_Cmd: invoke("stream_fetch", payload)
    RS_Cmd->>LLM: reqwest::Client::request().send()
    LLM-->>RS_Cmd: Response Headers
    RS_Cmd-->>TS: return StreamResponse (ID, Headers)
    
    loop Streaming Chunks
        RS_Task->>LLM: next()
        LLM-->>RS_Task: Bytes
        RS_Task->>TS: window.emit("stream-response", ChunkPayload)
    end

    RS_Task->>TS: window.emit("stream-response", EndPayload)
```

**Sources:** [src-tauri/src/stream.rs:1-144](), [app/utils/stream.ts:1-109](), [src-tauri/src/main.rs:1-13]()

---

## Tauri API & Type Declarations

NextChat defines the interface between the web frontend and the native host in `app/global.d.ts`. This allows the TypeScript code to safely interact with the `window.__TAURI__` object.

### Key Declared APIs
| API Group | Capabilities | Code Reference |
| :--- | :--- | :--- |
| **Clipboard** | `writeText` for copying chat messages. | [app/global.d.ts:15-15]() |
| **Dialog** | `save` for exporting chat history or images. | [app/global.d.ts:18-18]() |
| **FS** | `writeBinaryFile` and `writeTextFile` for local storage. | [app/global.d.ts:21-22]() |
| **Notification** | `sendNotification` for background alerts. | [app/global.d.ts:27-27]() |
| **Updater** | `checkUpdate` and `installUpdate` for app maintenance. | [app/global.d.ts:30-31]() |
| **Http** | `fetch` (standard native fetch) for non-streaming tasks. | [app/global.d.ts:37-40]() |

**Sources:** [app/global.d.ts:1-44]()

---

## Window Management & Configuration

The desktop application's behavior is governed by `tauri.conf.json` and the Rust `main.rs` entry point.

### Window State Persistence
NextChat uses the `tauri-plugin-window-state` to remember the window size and position across restarts. This is initialized in the main builder [src-tauri/src/main.rs:9-9]().

### Native Capabilities Configuration
The `tauri.conf.json` file defines the security sandbox and allowed features:
*   **Allowlist**: Explicitly enables `dialog`, `clipboard`, `fs`, `notification`, and `http` modules [src-tauri/conf.json:21-58]().
*   **Window Settings**: Configures the initial size (960x600) and an "Overlay" title bar style for a modern look [src-tauri/conf.json:111-116]().
*   **Security**: `dangerousUseHttpScheme` is enabled to allow local development and specific proxy scenarios [src-tauri/conf.json:95-95]().

### Build Pipeline
The Tauri build process is integrated with the Next.js export system:
*   `beforeBuildCommand`: Runs `yarn export` to generate the static files in `../out` [src-tauri/conf.json:4-7]().
*   `distDir`: Points Tauri to the `../out` directory for packaging [src-tauri/conf.json:7-7]().

**Sources:** [src-tauri/tauri.conf.json:1-120](), [src-tauri/src/main.rs:1-13](), [src-tauri/Cargo.toml:20-39]()

---

## Desktop vs. Web Differences

NextChat uses the `isApp` flag (derived from `getClientConfig().isApp`) to toggle behavior between environments.

### Implementation Mapping
The following diagram maps high-level features to their specific implementation entities based on whether the app is running as a Web or Desktop client.

```mermaid
graph TD
    subgraph "Application Logic"
        UI["Chat Interface"]
        PluginSvc["FunctionToolService"]
    end

    subgraph "Native (Desktop)"
        Tauri["window.__TAURI__"]
        RS_Stream["stream.rs"]
        NativeAdapter["adapter (Tauri)"]
    end

    subgraph "Web (Browser)"
        WebFetch["window.fetch"]
        APIProxy["/api/proxy"]
        XHRAdapter["'xhr'"]
    end

    UI -- "isApp ? app/utils/stream.ts : fetch" --> FetchLogic
    FetchLogic -- "Desktop" --> RS_Stream
    FetchLogic -- "Web" --> WebFetch

    PluginSvc -- "isApp ? serverURL : /api/proxy" --> URLSelection
    PluginSvc -- "window.__TAURI__ ? adapter : ['xhr']" --> AxiosAdapter

    style RS_Stream stroke-dasharray: 5 5
    style NativeAdapter stroke-dasharray: 5 5
```

### Key Functional Divergences
1.  **Plugin Proxying**: In the web version, plugins route requests through `/api/proxy` to avoid CORS. In the desktop app, they use the native `adapter` and hit the `serverURL` directly [app/store/plugin.ts:57-74]().
2.  **Request Headers**: The desktop version manually injects `User-Agent` and other headers in `stream.ts` that browsers typically restrict [app/utils/stream.ts:69-76]().
3.  **Local Persistence**: While both use Zustand, the desktop app has access to native file system APIs for exports, whereas the web version relies on browser downloads [app/global.d.ts:20-23]().

**Sources:** [app/store/plugin.ts:10-74](), [app/utils/stream.ts:22-108](), [app/components/plugin.tsx:89-98]()

---

# Page: Internationalization & Localization

# Internationalization & Localization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [app/components/settings.tsx](app/components/settings.tsx)
- [app/locales/ar.ts](app/locales/ar.ts)
- [app/locales/bn.ts](app/locales/bn.ts)
- [app/locales/cn.ts](app/locales/cn.ts)
- [app/locales/cs.ts](app/locales/cs.ts)
- [app/locales/da.ts](app/locales/da.ts)
- [app/locales/de.ts](app/locales/de.ts)
- [app/locales/en.ts](app/locales/en.ts)
- [app/locales/es.ts](app/locales/es.ts)
- [app/locales/fr.ts](app/locales/fr.ts)
- [app/locales/id.ts](app/locales/id.ts)
- [app/locales/index.ts](app/locales/index.ts)
- [app/locales/it.ts](app/locales/it.ts)
- [app/locales/jp.ts](app/locales/jp.ts)
- [app/locales/ko.ts](app/locales/ko.ts)
- [app/locales/no.ts](app/locales/no.ts)
- [app/locales/pt.ts](app/locales/pt.ts)
- [app/locales/ru.ts](app/locales/ru.ts)
- [app/locales/sk.ts](app/locales/sk.ts)
- [app/locales/tr.ts](app/locales/tr.ts)
- [app/locales/tw.ts](app/locales/tw.ts)
- [app/locales/vi.ts](app/locales/vi.ts)

</details>



This document explains NextChat's internationalization (i18n) and localization (l10n) system, which provides multi-language support across the application. The system enables translation of all user-facing text through a type-safe locale structure with support for over 20 languages including English, Chinese (Simplified and Traditional), Japanese, Spanish, Italian, Turkish, German, Russian, Czech, and Korean.

For information about the specific structure of locale objects, see [Locale Structure & Type System](#7.1). For a full list of supported languages and how to contribute, see [Supported Languages & Translation Guide](#7.2).

## Locale Type System

NextChat uses a two-tier type system to manage translations: a canonical `LocaleType` and a `PartialLocaleType` for incremental translations.

### LocaleType and PartialLocaleType

The canonical locale type is derived from the base Chinese translation in [app/locales/cn.ts:7](). This serves as the complete reference for all translation keys.

```typescript
// From app/locales/index.ts
export type { LocaleType, PartialLocaleType } from "./cn";
```

The `PartialLocaleType` is a deep partial version of `LocaleType`. It allows translation files for other languages to include only the strings that have been translated so far, falling back to the default language for missing keys [app/locales/index.ts:82-86]().

**Sources**: [app/locales/cn.ts:7-290](), [app/locales/index.ts:24-26](), [app/locales/index.ts:82-86]()

## Locale Loading & Resolution

The application resolves the user's preferred language through a hierarchical check: first checking `localStorage`, then the browser's `navigator.language`, and finally falling back to a default [app/locales/index.ts:98-124]().

### Language Resolution Logic

```mermaid
graph TD
    subgraph "Language Resolution [app/locales/index.ts]"
        Start["getLang()"]
        CheckStorage["Check localStorage 'lang'"]
        CheckBrowser["Check navigator.language"]
        Default["DEFAULT_LANG ('en')"]
        
        Start --> CheckStorage
        CheckStorage -- "Found" --> Return["Return Lang"]
        CheckStorage -- "Not Found" --> CheckBrowser
        CheckBrowser -- "Match in ALL_LANGS" --> Return
        CheckBrowser -- "No Match" --> Default
        Default --> Return
    end

    subgraph "Entity Space"
        LocalStorage["localStorage['lang']"]
        IntlLocale["Intl.Locale"]
        AllLangs["AllLangs Array"]
    end

    CheckStorage -.-> LocalStorage
    CheckBrowser -.-> IntlLocale
    CheckBrowser -.-> AllLangs
```

**Sources**: [app/locales/index.ts:98-124](), [app/locales/index.ts:29-50]()

### Loading Mechanism

NextChat merges the target language with a fallback language (English) to ensure no empty UI elements appear if a translation is missing [app/locales/index.ts:82-86](). When a user changes the language via the settings UI, the `changeLang` function updates `localStorage` and triggers a page reload to apply the new locale globally [app/locales/index.ts:126-129]().

**Sources**: [app/locales/index.ts:82-86](), [app/locales/index.ts:126-129](), [app/components/settings.tsx:46-51]()

## Organization of Translations

Translations are organized into logical sections matching the application's functional areas. Each locale file is a structured object containing strings, nested objects, and dynamic functions.

### Common Sections

| Section | Purpose | File Pointer (CN) |
| :--- | :--- | :--- |
| `Chat` | Main chat interface and input hints | [app/locales/cn.ts:35]() |
| `Settings` | All configuration options and labels | [app/locales/cn.ts:160]() |
| `Export` | Sharing and downloading chat history | [app/locales/cn.ts:112]() |
| `Auth` | Access code and API key entry | [app/locales/cn.ts:20]() |
| `Memory` | Contextual summarization strings | [app/locales/cn.ts:146]() |

### Dynamic and Conditional Strings

The system supports dynamic strings that accept parameters, such as message counts [app/locales/cn.ts:33](). Additionally, it uses an `isApp` flag to provide different instructions for the desktop (Tauri) version versus the web version [app/locales/cn.ts:5-18]().

**Sources**: [app/locales/cn.ts:5-18](), [app/locales/cn.ts:33-36](), [app/locales/en.ts:7-20]()

## Localization Flow in Components

Components consume localized strings by importing the default export from the locales directory.

```mermaid
graph LR
    subgraph "Code Entity Space"
        Comp["app/components/settings.tsx"]
        LocaleIdx["app/locales/index.ts"]
        LangFile["app/locales/en.ts"]
    end

    subgraph "Localization Flow"
        Comp -- "Imports" --> LocaleIdx
        LocaleIdx -- "Merges & Exports" --> LangFile
        Comp -- "Accesses" --> Key["Locale.Settings.Title"]
    end

    subgraph "UI Space"
        Label["'Settings' / '设置'"]
    end

    Key -.-> Label
```

**Sources**: [app/components/settings.tsx:46-51](), [app/components/settings.tsx:161-165](), [app/locales/index.ts:82-88]()

## Detailed Localization Documentation

The following child pages provide more technical depth on the localization system:

*   **[Locale Structure & Type System](#7.1)**: Detailed look at `LocaleType`, `PartialLocaleType`, and the implementation of dynamic translation functions.
*   **[Supported Languages & Translation Guide](#7.2)**: A complete list of the 20+ supported languages and instructions for adding new translations to the project.

---

# Page: Locale Structure & Type System

# Locale Structure & Type System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [app/components/settings.tsx](app/components/settings.tsx)
- [app/locales/cn.ts](app/locales/cn.ts)
- [app/locales/cs.ts](app/locales/cs.ts)
- [app/locales/de.ts](app/locales/de.ts)
- [app/locales/en.ts](app/locales/en.ts)
- [app/locales/es.ts](app/locales/es.ts)
- [app/locales/index.ts](app/locales/index.ts)
- [app/locales/it.ts](app/locales/it.ts)
- [app/locales/jp.ts](app/locales/jp.ts)
- [app/locales/ru.ts](app/locales/ru.ts)
- [app/locales/tr.ts](app/locales/tr.ts)
- [app/locales/tw.ts](app/locales/tw.ts)
- [app/locales/vi.ts](app/locales/vi.ts)

</details>



This page documents the internationalization (i18n) architecture of NextChat, focusing on the TypeScript type definitions, the structure of locale files, and the logic governing dynamic and conditional strings.

## Overview

NextChat uses a custom i18n implementation that relies on static TypeScript objects for performance and type safety. The system is designed to provide a base locale (`cn.ts`) which serves as the source of truth for the `LocaleType` definition. Other languages implement a `PartialLocaleType` and are merged with the English fallback at runtime to ensure no missing keys cause UI crashes.

## Type System: LocaleType & PartialLocaleType

The type system ensures that all translations adhere to a consistent structure.

### LocaleType
The `LocaleType` is inferred directly from the Chinese locale file [app/locales/cn.ts:7-7](). It represents the complete set of required keys and nested objects for the application.

### PartialLocaleType
To simplify the addition of new languages, NextChat provides a `PartialLocaleType`. This type allows developers to implement only a subset of the keys. During application initialization, the system merges the target language with the English fallback [app/locales/index.ts:82-86]().

```mermaid
classDiagram
    direction LR
    class cn["cn.ts (Source of Truth)"] {
        +LocaleType cn
    }
    class en["en.ts (Fallback)"] {
        +LocaleType en
    }
    class TargetLocale["Target Locale (e.g., es.ts)"] {
        +PartialLocaleType es
    }
    class index["index.ts (Loader)"] {
        +merge(fallback, target)
    }

    cn --|> en : Defines Type
    en --|> TargetLocale : Provides Fallback
    TargetLocale ..> index : Imported by
    en ..> index : Imported by
    index --|> UI : Exports merged Locale
```

**Sources:**
- [app/locales/cn.ts:7-7]()
- [app/locales/index.ts:24-25]()
- [app/locales/index.ts:82-88]()

## Base Locale (cn.ts)

`cn.ts` is the primary reference for the entire i18n system. It contains nested objects categorizing UI strings by their functional area (e.g., `Chat`, `Settings`, `Export`).

| Section | Purpose |
| :--- | :--- |
| `Auth` | Password and API key verification strings. |
| `Chat` | Core messaging interface, commands, and input hints. |
| `Settings` | Configuration labels for LLM providers, sync, and UI. |
| `Memory` | Historical summary and context management strings. |
| `Export` | Formatting and sharing options for chat history. |

**Sources:**
- [app/locales/cn.ts:20-31]() (Auth)
- [app/locales/cn.ts:35-111]() (Chat)
- [app/locales/cn.ts:160-290]() (Settings)

## Dynamic String Functions

Many locale entries are functions rather than static strings. This allows the UI to inject dynamic data (like counts or keys) into the translation.

### Implementation Examples
1.  **Count-based strings:** Used for displaying the number of messages or chats.
    -   `ChatItemCount: (count: number) => "${count} 条对话"` [app/locales/cn.ts:33-33]()
2.  **Configuration-based strings:** Used to describe keyboard shortcuts based on user settings.
    -   `Input: (submitKey: string) => ...` [app/locales/cn.ts:87-93]()
3.  **Complex Object Summary:**
    -   `Overview: (overview: any) => ...` [app/locales/cn.ts:261-263]()

**Sources:**
- [app/locales/cn.ts:33-36]()
- [app/locales/cn.ts:87-93]()
- [app/locales/cn.ts:203-207]()

## Conditional Logic: isApp

NextChat distinguishes between the web version and the desktop application (Tauri/Mobile) using a boolean `isApp`. This is determined by calling `getClientConfig().isApp` [app/locales/cn.ts:5-5]().

This logic is used within locale files to provide platform-specific instructions, particularly in error messages or authentication tips where the URL structure or setup steps differ between the browser and the native app.

### Locale-Code Bridge: isApp Flow

```mermaid
graph TD
    subgraph "Code Entity Space"
        A["getClientConfig()"] --> B["isApp: boolean"]
    end

    subgraph "Natural Language Space"
        B -- "true" --> C["Desktop/App Strings"]
        B -- "false" --> D["Web/Browser Strings"]
    end

    C --> E["'\\ 1️⃣ ...' (Escaped backslashes)"]
    D --> F["'\ 1️⃣ ...' (Single backslashes)"]
    
    style B font-weight:bold
```

**Example (Unauthorized Error):**
In the app, instructions point to a SaaS URL for zero-config use, while the web version includes instructions for private deployment keys [app/locales/cn.ts:9-18]().

**Sources:**
- [app/locales/cn.ts:5-18]()
- [app/locales/en.ts:7-20]()
- [app/locales/es.ts:5-19]()

## Locale Loading & Management

The `app/locales/index.ts` file acts as the central registry and manager for all languages.

### Key Functions
-   **`getLang()`**: Determines the current language by checking `localStorage` (key: `lang`) and falling back to the browser's `navigator.language` [app/locales/index.ts:116-124]().
-   **`changeLang(lang)`**: Updates the `lang` key in storage and triggers a `location.reload()` to apply the new locale [app/locales/index.ts:126-129]().
-   **`getSTTLang()`**: Maps the current UI language to a Speech-to-Text compatible ISO code (e.g., `cn` -> `zh-CN`) [app/locales/index.ts:165-171]().

### Data Flow for Language Selection

```mermaid
sequenceDiagram
    participant User as "User (UI)"
    participant Store as "localStorage"
    participant Index as "locales/index.ts"
    participant UI as "Settings Component"

    User->>UI: Selects Language in "Settings.Lang"
    UI->>Index: changeLang("en")
    Index->>Store: setItem("lang", "en")
    Index->>Index: location.reload()
    Note over Index: On Reload
    Index->>Store: getItem("lang")
    Index->>Index: merge(fallbackLang, targetLang)
    Index->>User: Renders UI with English
```

**Sources:**
- [app/locales/index.ts:29-50]() (ALL_LANGS registry)
- [app/locales/index.ts:116-129]() (getLang/changeLang)
- [app/locales/index.ts:142-163]() (STT_LANG_MAP)
- [app/components/settings.tsx:46-51]() (Settings UI usage)

---

# Page: Supported Languages & Translation Guide

# Supported Languages & Translation Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [app/locales/ar.ts](app/locales/ar.ts)
- [app/locales/bn.ts](app/locales/bn.ts)
- [app/locales/cs.ts](app/locales/cs.ts)
- [app/locales/da.ts](app/locales/da.ts)
- [app/locales/de.ts](app/locales/de.ts)
- [app/locales/es.ts](app/locales/es.ts)
- [app/locales/fr.ts](app/locales/fr.ts)
- [app/locales/id.ts](app/locales/id.ts)
- [app/locales/it.ts](app/locales/it.ts)
- [app/locales/jp.ts](app/locales/jp.ts)
- [app/locales/ko.ts](app/locales/ko.ts)
- [app/locales/no.ts](app/locales/no.ts)
- [app/locales/pt.ts](app/locales/pt.ts)
- [app/locales/ru.ts](app/locales/ru.ts)
- [app/locales/sk.ts](app/locales/sk.ts)
- [app/locales/tr.ts](app/locales/tr.ts)
- [app/locales/tw.ts](app/locales/tw.ts)
- [app/locales/vi.ts](app/locales/vi.ts)

</details>



NextChat is designed as a globally accessible AI chat client, necessitating a robust internationalization (i18n) system. This guide documents the supported languages, the technical implementation of translations using TypeScript interfaces, and the workflow for contributing new localizations.

## Supported Languages

NextChat currently supports a wide array of languages. Each language is implemented as a standalone TypeScript file within the `app/locales/` directory.

| Language | Code | File Path |
| :--- | :--- | :--- |
| Chinese (Simplified) | `cn` | `app/locales/cn.ts` (Base) |
| Chinese (Traditional) | `tw` | [app/locales/tw.ts:6-150]() |
| English | `en` | `app/locales/en.ts` |
| Spanish | `es` | [app/locales/es.ts:7-145]() |
| Italian | `it` | [app/locales/it.ts:7-146]() |
| Japanese | `jp` | [app/locales/jp.ts:7-140]() |
| German | `de` | [app/locales/de.ts:7-142]() |
| Turkish | `tr` | [app/locales/tr.ts:7-140]() |
| Czech | `cs` | [app/locales/cs.ts:7-140]() |
| Russian | `ru` | [app/locales/ru.ts:7-140]() |
| Indonesian | `id` | [app/locales/id.ts:7-140]() |
| French | `fr` | [app/locales/fr.ts:7-142]() |
| Vietnamese | `vi` | [app/locales/vi.ts:7-140]() |
| Korean | `ko` | [app/locales/ko.ts:7-159]() |

Other supported languages include Arabic (`ar`), Bengali (`bn`), Norwegian (`no`), Slovak (`sk`), Portuguese (`pt`), and Danish (`da`).

**Sources:** [app/locales/tw.ts:6-150](), [app/locales/es.ts:7-145](), [app/locales/it.ts:7-146](), [app/locales/jp.ts:7-140](), [app/locales/de.ts:7-142](), [app/locales/tr.ts:7-140](), [app/locales/cs.ts:7-140](), [app/locales/ru.ts:7-140](), [app/locales/id.ts:7-140](), [app/locales/fr.ts:7-142](), [app/locales/vi.ts:7-140](), [app/locales/ko.ts:7-159]().

---

## Implementation Detail: PartialLocaleType

The translation system leverages TypeScript to ensure type safety across all supported languages. The core mechanism involves a base locale (`cn.ts`) which defines the `LocaleType`, and subsequent translations which implement `PartialLocaleType`.

### Data Flow and Type Safety
The application uses `PartialLocaleType` to allow incremental translations. If a specific key is missing in a target language file, the system can fallback to the default locale.

### Translation Logic Diagram
The following diagram illustrates how a localized string is resolved from the "Natural Language Space" into the "Code Entity Space".

**Locale Resolution Flow**
```mermaid
graph TD
    subgraph "Natural Language Space"
    UserLang["User Browser Language (e.g., 'es')"]
    end

    subgraph "Code Entity Space"
    Store["useAppConfig (Zustand Store)"]
    LocaleIndex["app/locales/index.ts"]
    BaseLocale["app/locales/cn.ts (LocaleType)"]
    TargetLocale["app/locales/es.ts (PartialLocaleType)"]
    UIComponent["React Components (e.g., Chat.tsx)"]
    end

    UserLang -->|Detection| Store
    Store -->|Request Locale| LocaleIndex
    LocaleIndex -->|Merge| BaseLocale
    LocaleIndex -->|Overlay| TargetLocale
    TargetLocale -->|Inject| UIComponent
    UIComponent -->|Render| Result["'En construcción...'"]
```

**Sources:** [app/locales/es.ts:2-7](), [app/locales/it.ts:2-7](), [app/locales/jp.ts:2-7]().

---

## Adding a New Language

To contribute a new language, developers must follow a specific technical structure using the `PartialLocaleType`.

### Step-by-Step Guide
1.  **Create File**: Create a new file in `app/locales/` named after the ISO language code (e.g., `fr.ts`).
2.  **Import Types**: Import `PartialLocaleType` and necessary constants.
    *   `getClientConfig` is often used to detect if the app is running in a native environment (`isApp`) to adjust instructions [app/locales/tw.ts:1-4]().
    *   `SubmitKey` is used to dynamically render keyboard shortcuts in hints [app/locales/tw.ts:83-89]().
3.  **Implement Object**: Define the locale object using the `PartialLocaleType` interface.

### Code Structure Example
Translations are not just static strings; they often include functions for dynamic content:

```typescript
// Example from app/locales/tw.ts
const tw: PartialLocaleType = {
  ChatItem: {
    ChatItemCount: (count: number) => `${count} 則對話`, // Dynamic function
  },
  Chat: {
    Input: (submitKey: string) => { // Conditional logic based on settings
      var inputHints = `輸入訊息後，按下 ${submitKey} 鍵即可傳送`;
      if (submitKey === String(SubmitKey.Enter)) {
        inputHints += "，Shift + Enter 鍵換行";
      }
      return inputHints;
    },
  },
};
```

**Sources:** [app/locales/tw.ts:32-34](), [app/locales/tw.ts:83-89](), [app/locales/ko.ts:87-93]().

---

## Translation Contribution Workflow

NextChat maintains a strict contribution guide to keep translations consistent.

### Key Requirements
1.  **Language Metadata**: In the `Settings.Lang` section, the `Name` field must **NOT** be translated. It must remain as `"Language"` to ensure the settings UI remains navigable [app/locales/tw.ts:168-169]().
2.  **Environment Awareness**: Use the `isApp` constant to provide different instructions for web vs. desktop users, especially regarding access keys and private deployments [app/locales/tw.ts:4-18]().
3.  **Dynamic Placeholders**: Ensure that function signatures for dynamic strings (like `Update.FoundUpdate`) match the base locale [app/locales/jp.ts:185-190]().

### Workflow Diagram
This diagram shows the relationship between the contribution documentation and the code entities involved in the translation process.

**Contribution to Code Entity Mapping**
```mermaid
graph LR
    subgraph "Natural Language (Docs)"
    Doc["docs/translation.md"]
    Guide["Section 7.2 Wiki"]
    end

    subgraph "Code Entities (Implementation)"
    PartialLocaleType["Type: PartialLocaleType"]
    isApp["Const: isApp (client.ts)"]
    SubmitKey["Enum: SubmitKey (config.ts)"]
    SAAS_URL["Const: SAAS_CHAT_UTM_URL"]
    end

    Doc -->|Defines| PartialLocaleType
    Guide -->|Explains| isApp
    isApp -->|Used in| ErrorMsg["Error.Unauthorized"]
    SubmitKey -->|Used in| InputHint["Chat.Input"]
    SAAS_URL -->|Linked in| AuthTips["Auth.SaasTips"]
```

**Sources:** [app/locales/tw.ts:4-18](), [app/locales/tw.ts:168-169](), [app/locales/ko.ts:1-5](), [app/locales/jp.ts:83-88]().

### Handling SaaS and Deployment Links
Most locales include specific logic for the `Error.Unauthorized` message. It provides two paths:
1.  **SaaS Path**: Uses `SAAS_CHAT_UTM_URL` for users wanting a zero-config experience [app/locales/tw.ts:9-12]().
2.  **Private Deployment Path**: Instructs users to enter their own API keys or access codes in the `/#/auth` or `/#/settings` routes [app/locales/tw.ts:13-17]().

**Sources:** [app/locales/tw.ts:1-18](), [app/locales/es.ts:1-18](), [app/locales/fr.ts:1-18]().

---

# Page: Configuration & Settings

# Configuration & Settings

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [app/api/config/route.ts](app/api/config/route.ts)
- [app/components/model-config.tsx](app/components/model-config.tsx)
- [app/components/settings.tsx](app/components/settings.tsx)
- [app/locales/cn.ts](app/locales/cn.ts)
- [app/locales/en.ts](app/locales/en.ts)
- [app/store/chat.ts](app/store/chat.ts)
- [app/store/config.ts](app/store/config.ts)
- [app/utils/hooks.ts](app/utils/hooks.ts)

</details>



This document describes NextChat's comprehensive configuration system and settings interface. It covers the multi-layer configuration architecture, model management and filtering, and the settings UI that allows users to configure API keys, model parameters, synchronization, and other application behaviors.

For information about environment variable setup during deployment, see [Installation & Deployment](#2.1). For details on internationalization and localized strings used in settings, see [Internationalization & Localization](#7).

---

## 8.1 Configuration System Overview

NextChat implements a three-tier configuration architecture that separates server-side secrets, client-safe configuration, and user preferences.

### Configuration Architecture

The configuration system operates across multiple layers to ensure security while providing flexibility:

```mermaid
graph TB
    subgraph "Server Environment"
        EnvVars["Environment Variables<br/>OPENAI_API_KEY, CODE, etc."]
        ServerConfig["getServerSideConfig()<br/>app/config/server.ts"]
        DangerConfig["DANGER_CONFIG<br/>Safe subset for client"]
    end
    
    subgraph "API Layer"
        ConfigRoute["/api/config Endpoint<br/>app/api/config/route.ts"]
        AuthMiddleware["auth() Middleware<br/>app/api/auth.ts"]
    end
    
    subgraph "Client Stores"
        AccessStore["useAccessStore<br/>app/store/access.ts<br/>localStorage persistence"]
        AppConfig["useAppConfig<br/>app/store/config.ts<br/>localStorage persistence"]
        FetchState["fetch() method<br/>Merges server + user config"]
    end
    
    subgraph "UI Components"
        SettingsUI["Settings Component<br/>app/components/settings.tsx"]
        ModelConfig["ModelConfigList<br/>app/components/model-config.tsx"]
    end
    
    EnvVars --> ServerConfig
    ServerConfig --> DangerConfig
    ServerConfig --> AuthMiddleware
    DangerConfig --> ConfigRoute
    ConfigRoute --> FetchState
    FetchState --> AccessStore
    AccessStore --> SettingsUI
    AppConfig --> SettingsUI
    SettingsUI --> ModelConfig
    
    AuthMiddleware -.injects server API keys.-> APIRoutes["API Routes<br/>/api/[provider]/[...path]"]
```

**Sources**: [app/config/server.ts:132-278](), [app/api/config/route.ts:1-32](), [app/store/access.ts:156-303]()

### Server-Side Configuration

The `getServerSideConfig()` function processes all environment variables and returns a configuration object used by API routes.

**Key Environment Variables**:

| Variable | Purpose | Example |
|----------|---------|---------|
| `CODE` | Access password(s), comma-separated | `code1,code2,code3` |
| `OPENAI_API_KEY` | OpenAI API key(s), comma-separated | `sk-xxx,sk-yyy` |
| `CUSTOM_MODELS` | Model filtering rules | `+llama,-gpt-3.5-turbo` |
| `DEFAULT_MODEL` | Default model for new chats | `gpt-4o` |
| `HIDE_USER_API_KEY` | Disable user API key input | `1` |
| `DISABLE_GPT4` | Block GPT-4 models | `1` |
| `VISION_MODELS` | Additional vision-capable models | `my-vision-model` |

The function performs special processing:
- **API key rotation**: Randomly selects from comma-separated keys.
- **Access code hashing**: Converts `CODE` to MD5 hashes.
- **GPT-4 filtering**: Automatically adds `-gpt-4*` to `CUSTOM_MODELS` if `DISABLE_GPT4=1`.

**Sources**: [app/config/server.ts:132-278]()

### DANGER_CONFIG Exposure

The `/api/config` endpoint exposes a filtered subset of server configuration to clients via the `DANGER_CONFIG` object:

```typescript
// app/api/config/route.ts:9-18
const DANGER_CONFIG = {
  needCode: serverConfig.needCode,
  hideUserApiKey: serverConfig.hideUserApiKey,
  disableGPT4: serverConfig.disableGPT4,
  hideBalanceQuery: serverConfig.hideBalanceQuery,
  disableFastLink: serverConfig.disableFastLink,
  customModels: serverConfig.customModels,
  defaultModel: serverConfig.defaultModel,
  visionModels: serverConfig.visionModels,
};
```

This configuration **excludes** sensitive data like API keys and passwords, exposing only feature flags and model configurations.

**Sources**: [app/api/config/route.ts:9-18]()

### Client-Side Configuration Merging

The `useAccessStore` fetches server configuration and merges it with user-provided settings. The `fetch()` method runs once on application initialization [app/store/access.ts:252-283](). If a `defaultModel` is provided by the server, it updates `DEFAULT_CONFIG.modelConfig.model` to set the default model for new chat sessions [app/store/access.ts:264-269]().

For deep technical details on the configuration flow, see [Configuration System Overview](#8.1).

**Sources**: [app/store/access.ts:252-283](), [app/store/config.ts:41-84]()

---

## 8.2 Model Management

NextChat maintains a centralized model registry that can be customized through server configuration and filtered dynamically.

### DEFAULT_MODELS Structure

The `DEFAULT_MODELS` constant in `app/constant.ts` defines all built-in models across providers. Each model entry contains a `name`, `available` flag, and `provider` metadata [app/constant.ts:20-30]().

### CUSTOM_MODELS Syntax

The `CUSTOM_MODELS` environment variable uses a special syntax to modify the model list using operators like `+` (add), `-` (remove), and `=` (rename).

**Example**: 
```bash
CUSTOM_MODELS="-all,+gpt-4o,gpt-4o-mini=GPT-4o Mini"
```
This disables all models, enables only `gpt-4o`, and renames `gpt-4o-mini` for display.

### Model Filtering Pipeline

The `useAllModels` hook calculates the final list of models by combining `configStore.models`, `configStore.customModels`, and `accessStore.customModels` using the `collectModelsWithDefaultModel` utility [app/utils/hooks.ts:5-22]().

```mermaid
graph LR
    subgraph "Inputs"
        D["DEFAULT_MODELS"]
        SCM["Server CUSTOM_MODELS"]
        UCM["User customModels"]
    end
    
    subgraph "Logic"
        C["collectModelsWithDefaultModel()"]
        V["VISION_MODEL_REGEXES"]
    end
    
    subgraph "Output"
        Final["Final Model List"]
    end
    
    D --> C
    SCM --> C
    UCM --> C
    C --> V
    V --> Final
```

For more details on model syntax and filtering logic, see [Model Management](#8.2).

**Sources**: [app/utils/hooks.ts:5-22](), [app/store/chat.ts:37](), [app/constant.ts:20-30]()

---

## 8.3 Settings UI

The Settings component provides a comprehensive interface for configuring all aspects of NextChat.

### Settings Sections

The UI is organized into several functional sections within `app/components/settings.tsx`:

| Section | Key Settings | Code Entity |
|---------|-------------|-------------|
| **Access Control** | API keys, access code, provider selector | `useAccessStore` |
| **Model Config** | Temperature, Top P, Max Tokens | `ModelConfigList` |
| **TTS** | Engine, Voice, Speed | `TTSConfigList` |
| **Realtime** | Realtime enable, provider, voice | `RealtimeConfigList` |
| **Sync** | WebDAV/UpStash config | `useSyncStore` |
| **Danger Zone** | Reset settings, clear data | `useAppConfig.reset()` |

### Persistence and State

Settings are managed via Zustand stores and persisted to `localStorage` or `IndexedDB` [app/store/config.ts:164-198](). The `useAppConfig` store holds the majority of UI and model parameters [app/store/config.ts:41-107]().

```mermaid
graph TB
    subgraph "UI Entities"
        S["Settings Component<br/>app/components/settings.tsx"]
        MCL["ModelConfigList<br/>app/components/model-config.tsx"]
        TCL["TTSConfigList<br/>app/components/tts-config.tsx"]
    end
    
    subgraph "State Entities"
        UAC["useAppConfig<br/>app/store/config.ts"]
        UAS["useAccessStore<br/>app/store/access.ts"]
        USS["useSyncStore<br/>app/store/sync.ts"]
    end
    
    S --> MCL
    S --> TCL
    MCL --> UAC
    TCL --> UAC
    S --> UAS
    S --> USS
```

For details on the UI structure and specific settings fields, see [Settings UI](#8.3).

**Sources**: [app/components/settings.tsx:584-1299](), [app/components/model-config.tsx:12-51](), [app/store/config.ts:164-198]()

---

# Page: Configuration System Overview

# Configuration System Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [app/api/[provider]/[...path]/route.ts](app/api/[provider]/[...path]/route.ts)
- [app/api/auth.ts](app/api/auth.ts)
- [app/api/config/route.ts](app/api/config/route.ts)
- [app/client/api.ts](app/client/api.ts)
- [app/config/build.ts](app/config/build.ts)
- [app/config/client.ts](app/config/client.ts)
- [app/config/server.ts](app/config/server.ts)
- [app/constant.ts](app/constant.ts)
- [app/store/access.ts](app/store/access.ts)
- [app/store/update.ts](app/store/update.ts)
- [app/utils/hooks.ts](app/utils/hooks.ts)
- [jest.config.ts](jest.config.ts)
- [jest.setup.ts](jest.setup.ts)
- [test/sum-module.test.ts](test/sum-module.test.ts)
- [test/vision-model-checker.test.ts](test/vision-model-checker.test.ts)

</details>



This document explains NextChat's multi-layer configuration architecture, which supports flexible deployment scenarios ranging from fully managed services to self-hosted instances. The system merges server-side environment variables, build-time configuration, and user-provided settings to control API access, model availability, and application behavior.

## Purpose and Architecture

NextChat's configuration system operates on three distinct layers:

1.  **Server-Side Configuration**: Environment variables processed by `getServerSideConfig()` to control API keys, access codes, and feature flags.
2.  **Exposed Configuration**: A filtered subset (`DANGER_CONFIG`) exposed to clients via the `/api/config` endpoint.
3.  **Client-Side Configuration**: Build-time settings from `getClientConfig()` merged with user-provided API keys and preferences stored in Zustand.

This separation enables managed deployments where server administrators control API keys, self-hosted deployments where users supply their own keys, and hybrid scenarios with optional access code protection.

## Configuration Data Flow

The following diagram illustrates how configuration flows from environment variables through the server and client layers to final runtime usage.

### System Configuration Flow Diagram
```mermaid
graph TB
    subgraph "Deployment Environment"
        EnvVars["process.env<br/>CODE, OPENAI_API_KEY,<br/>CUSTOM_MODELS, etc."]
    end
    
    subgraph "Server Layer (Node.js)"
        ServerConfig["getServerSideConfig()<br/>[app/config/server.ts:132-278]"]
        APIKeys["getApiKey()<br/>Randomization logic"]
        DangerConfig["DANGER_CONFIG<br/>[app/api/config/route.ts:9-18]"]
        ConfigEndpoint["GET/POST /api/config<br/>[app/api/config/route.ts:24-26]"]
    end
    
    subgraph "Client Layer (Browser)"
        FetchConfig["useAccessStore.fetch()<br/>[app/store/access.ts:252-283]"]
        AccessStore["useAccessStore<br/>Zustand persisted state"]
        AppConfig["useAppConfig<br/>UI preferences"]
        ClientConfig["getClientConfig()<br/>[app/config/client.ts]"]
    end
    
    subgraph "Runtime Usage"
        GetHeaders["getHeaders()<br/>[app/client/api.ts:244-366]"]
        AuthMiddleware["auth() middleware<br/>[app/api/auth.ts:27-129]"]
        Components["React Components<br/>Settings, Chat, etc."]
    end
    
    EnvVars --> ServerConfig
    ServerConfig --> APIKeys
    ServerConfig --> DangerConfig
    DangerConfig --> ConfigEndpoint
    
    ConfigEndpoint --> FetchConfig
    FetchConfig --> AccessStore
    ClientConfig --> AccessStore
    
    AccessStore --> GetHeaders
    AccessStore --> AuthMiddleware
    AccessStore --> Components
    AppConfig --> Components
    
    GetHeaders --> AuthMiddleware
```
**Sources**: [app/config/server.ts:132-278](), [app/api/config/route.ts:9-18](), [app/store/access.ts:252-283](), [app/client/api.ts:244-366](), [app/api/auth.ts:27-129]()

## Server-Side Configuration

### Environment Variable Processing

The `getServerSideConfig()` function processes environment variables on the server side. It performs random selection for multi-key setups and hashes access codes for security.

### Server Config Processing Logic
```mermaid
graph TB
    ProcessEnv["process.env Variables"]
    GetServerConfig["getServerSideConfig()"]
    
    subgraph "Processing Entities"
        AccessCodes["ACCESS_CODES Set<br/>[app/config/server.ts:103-114]"]
        APIKeySelect["getApiKey()<br/>[app/config/server.ts:116-130]"]
        CustomModels["CUSTOM_MODELS processing<br/>[app/config/server.ts:140-152]"]
    end
    
    subgraph "Output Object"
        BaseURL["baseUrl, apiKey"]
        ProviderKeys["azureApiKey, googleApiKey,<br/>anthropicApiKey, etc."]
        FeatureFlags["needCode, hideUserApiKey,<br/>disableGPT4, hideBalanceQuery"]
    end
    
    ProcessEnv --> GetServerConfig
    GetServerConfig --> AccessCodes
    GetServerConfig --> APIKeySelect
    GetServerConfig --> CustomModels
    
    GetServerConfig --> BaseURL
    GetServerConfig --> ProviderKeys
    GetServerConfig --> FeatureFlags
```
**Sources**: [app/config/server.ts:103-152](), [app/config/server.ts:183-278]()

### Key Processing Rules

| Variable | Logic | Code Reference |
| :--- | :--- | :--- |
| `CODE` | Split by comma, MD5 hashed, stored in a `Set`. | [app/config/server.ts:103-114]() |
| `OPENAI_API_KEY` | Split by comma, `getApiKey` picks one randomly. | [app/config/server.ts:116-130]() |
| `CUSTOM_MODELS` | Merged with `-gpt-4-*` filters if `DISABLE_GPT4` is set. | [app/config/server.ts:140-152]() |
| `VISION_MODELS` | Parsed to control which models support multimodal input. | [app/config/server.ts:142]() |

## DANGER_CONFIG: Safe Client Exposure

The `/api/config` endpoint (defined in `app/api/config/route.ts`) exposes a filtered subset of server configuration to the client. This allows the UI to adapt to server-side restrictions without leaking sensitive API keys.

```typescript
// [app/api/config/route.ts:9-18]
const DANGER_CONFIG = {
  needCode: serverConfig.needCode,
  hideUserApiKey: serverConfig.hideUserApiKey,
  disableGPT4: serverConfig.disableGPT4,
  hideBalanceQuery: serverConfig.hideBalanceQuery,
  disableFastLink: serverConfig.disableFastLink,
  customModels: serverConfig.customModels,
  defaultModel: serverConfig.defaultModel,
  visionModels: serverConfig.visionModels,
};
```

### Exposed vs. Hidden Configuration

| Category | Exposed in `DANGER_CONFIG` | Server-Only (Hidden) |
| :--- | :--- | :--- |
| **Access Control** | `needCode`, `hideUserApiKey` | `CODE`, `ACCESS_CODES` (hashes) |
| **API Keys** | ❌ None | `OPENAI_API_KEY`, `AZURE_API_KEY`, etc. |
| **Endpoints** | ❌ None | `BASE_URL`, `PROXY_URL`, `AZURE_URL` |
| **Model Control** | `customModels`, `defaultModel`, `visionModels` | Internal filtering logic |

**Sources**: [app/api/config/route.ts:9-18](), [app/config/server.ts:183-278]()

## Client-Side Configuration Store

### useAccessStore

The `useAccessStore` is a persisted Zustand store that manages the user's access state. It initializes with `DEFAULT_ACCESS_STATE` and updates itself by fetching `DANGER_CONFIG` from the server.

### Configuration Fetch Sequence
```mermaid
sequenceDiagram
    participant UI as React Component
    participant Store as useAccessStore
    participant API as /api/config
    participant Server as getServerSideConfig()
    
    UI->>Store: enabledAccessControl()
    Store->>Store: fetch() [app/store/access.ts:252]
    Note over Store: Check fetchState (singleton)
    Store->>API: POST /api/config
    API->>Server: getServerSideConfig()
    Server-->>API: DANGER_CONFIG
    API-->>Store: JSON Response
    Store->>Store: Update state with res
    Store-->>UI: Return needCode
```
**Sources**: [app/store/access.ts:65-154](), [app/store/access.ts:252-283]()

## Build-Time Configuration

The `getBuildConfig()` function (and its wrapper `getClientConfig()`) provides settings determined during the build process, such as the application version and build mode.

| Field | Source | Code Reference |
| :--- | :--- | :--- |
| `version` | `tauri.conf.json` package version | [app/config/build.ts:13]() |
| `buildMode` | `process.env.BUILD_MODE` (standalone/export) | [app/config/build.ts:11]() |
| `isApp` | `process.env.BUILD_APP` (Tauri desktop flag) | [app/config/build.ts:12]() |
| `commitDate` | `git log` execution via `child_process` | [app/config/build.ts:18-21]() |

**Sources**: [app/config/build.ts:4-44]()

## Runtime Configuration Access

### getHeaders() and auth()

Configuration is utilized at runtime primarily to authenticate requests. The client generates headers using `getHeaders()`, and the server validates them using `auth()`.

1.  **Client-Side (`getHeaders`)**: Determines if a request should use the user's local API key or the server's injected key. It also selects the correct header name (e.g., `api-key` for Azure, `x-api-key` for Anthropic). [app/client/api.ts:244-366]()
2.  **Server-Side (`auth`)**: If no user API key is provided, it selects the appropriate system API key based on the `ModelProvider` and injects it into the request forwarded to the LLM provider. [app/api/auth.ts:27-129]()

### System API Key Selection in auth()
| Provider | Server Config Source |
| :--- | :--- |
| `Stability` | `serverConfig.stabilityApiKey` |
| `GeminiPro` | `serverConfig.googleApiKey` |
| `Claude` | `serverConfig.anthropicApiKey` |
| `DeepSeek` | `serverConfig.deepseekApiKey` |
| `GPT` | `serverConfig.apiKey` (or `azureApiKey` for Azure routes) |

**Sources**: [app/api/auth.ts:68-114](), [app/client/api.ts:244-366]()

---

# Page: Model Management

# Model Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [app/api/[provider]/[...path]/route.ts](app/api/[provider]/[...path]/route.ts)
- [app/api/auth.ts](app/api/auth.ts)
- [app/api/common.ts](app/api/common.ts)
- [app/client/api.ts](app/client/api.ts)
- [app/config/server.ts](app/config/server.ts)
- [app/constant.ts](app/constant.ts)
- [app/store/access.ts](app/store/access.ts)
- [app/utils/model.ts](app/utils/model.ts)
- [test/model-available.test.ts](test/model-available.test.ts)

</details>



This document explains how NextChat manages the list of available LLM models, including built-in model definitions, server-side customization via environment variables, model filtering rules, and vision capability detection. For information about how models are used in chat sessions, see [4.4 Message Assembly & Context Management](). For configuration of model-specific API keys and endpoints, see [8.1 Configuration System Overview]().

---

## Overview

NextChat maintains a comprehensive model availability system that supports 15+ AI providers with 200+ models. The system operates on three levels:

1.  **Built-in Defaults**: Predefined models in `DEFAULT_MODELS` array [app/constant.ts:501-912]().
2.  **Server Customization**: Admin-controlled filtering via `CUSTOM_MODELS` environment variable [app/config/server.ts:140-148]().
3.  **Client Selection**: User-facing model list assembled from available models in `useAccessStore` [app/store/access.ts:156-283]().

Model management handles provider-specific naming conventions (e.g., Azure deployment names, ByteDance endpoint IDs), vision capability detection, and availability filtering based on server configuration.

---

## Built-In Model Definitions

### DEFAULT_MODELS Structure

The `DEFAULT_MODELS` constant defines all built-in models with their provider associations and sort order.

**Model Definition Schema**:

```mermaid
graph LR
    Model["LLMModel (interface)"]
    Model --> name["name: string<br/>(e.g., 'gpt-4o')"]
    Model --> available["available: boolean"]
    Model --> sorted["sorted: number<br/>(global sequence)"]
    Model --> provider["provider: LLMModelProvider"]
    
    provider --> id["id: string<br/>(e.g., 'openai')"]
    provider --> providerName["providerName: string<br/>(e.g., 'OpenAI')"]
    provider --> providerType["providerType: string"]
    provider --> providerSorted["sorted: number<br/>(provider order)"]
```

**Sources**: [app/client/api.ts:93-106](), [app/constant.ts:501-912]()

### Provider Organization

Models are organized by providers defined in `ServiceProvider` [app/constant.ts:120-137](), each with a fixed sort order to ensure consistent display.

| Provider | Sort Order | Example Models |
| :--- | :--- | :--- |
| OpenAI | 1 | gpt-4o, gpt-3.5-turbo, o1-mini |
| Azure | 2 | (same as OpenAI) |
| Google | 3 | gemini-2.0-flash, gemini-1.5-pro |
| Anthropic | 4 | claude-3-5-sonnet, claude-3-opus |
| DeepSeek | 13 | deepseek-chat, deepseek-reasoner |
| SiliconFlow | 14 | deepseek-ai/DeepSeek-V3 |

**Generation Logic**:

```mermaid
graph TB
    seq["let seq = 1000"]
    
    openaiModels["openaiModels array"]
    googleModels["googleModels array"]
    anthropicModels["anthropicModels array"]
    
    openaiModels --> mapOpenAI["map to DEFAULT_MODELS<br/>provider: {id: 'openai', sorted: 1}<br/>sorted: seq++"]
    openaiModels --> mapAzure["map to DEFAULT_MODELS<br/>provider: {id: 'azure', sorted: 2}<br/>sorted: seq++"]
    googleModels --> mapGoogle["map to DEFAULT_MODELS<br/>provider: {id: 'google', sorted: 3}<br/>sorted: seq++"]
    
    mapOpenAI --> DEFAULT_MODELS
    mapAzure --> DEFAULT_MODELS
    mapGoogle --> DEFAULT_MODELS
    
    DEFAULT_MODELS["DEFAULT_MODELS<br/>(read-only array)<br/>app/constant.ts"]
```

**Key Implementation Details**:

*   **Global Sequence**: Each model entry gets a unique `sorted` value starting from 1000, incrementing for each model [app/constant.ts:502]().
*   **Duplicate Models**: OpenAI models appear twice (once for OpenAI provider, once for Azure provider) [app/constant.ts:546-590]().
*   **Provider Identity**: Models are identified by `${name}@${provider.id}` (e.g., `gpt-4o@openai`) in internal tables [app/utils/model.ts:70]().

**Sources**: [app/constant.ts:501-912](), [app/utils/model.ts:4-38]()

---

## CUSTOM_MODELS Syntax

The `CUSTOM_MODELS` environment variable allows server administrators to customize the model list using a comma-separated string with special operators [app/config/server.ts:140-152]().

### Operator Reference

| Operator | Syntax | Effect | Example |
| :--- | :--- | :--- | :--- |
| **Add** | `+modelName` | Enable model (create if not exists) | `+llama-3` |
| **Remove** | `-modelName` | Disable/hide model | `-gpt-3.5-turbo` |
| **Rename** | `modelName=displayName` | Change display name | `gpt-4-1106-preview=gpt-4-turbo` |
| **Provider** | `modelName@provider` | Target specific provider | `+custom-model@openai` |
| **Azure Map** | `modelName@azure=deployName` | Map to Azure deployment | `gpt-3.5-turbo@azure=gpt35` |
| **All models** | `+all` / `-all` | Enable/disable all default models | `-all,+gpt-4o` |

### Configuration Processing Flow

```mermaid
graph TB
    ENV["process.env.CUSTOM_MODELS"]
    
    getServerSideConfig["getServerSideConfig()<br/>app/config/server.ts"]
    
    ENV --> getServerSideConfig
    
    disableGPT4{DISABLE_GPT4=1?}
    getServerSideConfig --> disableGPT4
    
    disableGPT4 -->|Yes| appendGPT4Filter["Append to customModels:<br/>'-gpt-4,-gpt-4-*,-o1-*,-chatgpt-4o-*'"]
    disableGPT4 -->|No| customModels["customModels = process.env.CUSTOM_MODELS"]
    appendGPT4Filter --> customModels
    
    customModels --> apiConfig["/api/config endpoint<br/>DANGER_CONFIG.customModels"]
    customModels --> modelFilter["isModelNotavailableInServer()<br/>app/api/common.ts:121"]
    
    apiConfig --> clientFetch["Client: accessStore.fetch()<br/>app/store/access.ts:252"]
    clientFetch --> accessStore["accessStore.customModels"]
    
    accessStore --> collectModels["collectModelsWithDefaultModel()<br/>app/utils/model.ts:179"]
```

**Sources**: [app/config/server.ts:139-152](), [app/api/common.ts:112-144](), [app/store/access.ts:252-283]()

---

## Model Collection and Filtering

### collectModelTable Function

The `collectModelTable` function processes `DEFAULT_MODELS` and `CUSTOM_MODELS` to generate a comprehensive model availability table [app/utils/model.ts:51-136]().

```mermaid
graph TB
    DEFAULT_MODELS["DEFAULT_MODELS<br/>(app/constant.ts)"]
    customModels["customModels<br/>(string)"]
    
    DEFAULT_MODELS --> initTable["Initialize modelTable"]
    
    initTable --> parseCustom["Parse CUSTOM_MODELS:<br/>split(',').filter()"]
    
    parseCustom --> checkPrefix{Starts with<br/>'+' or '-'?}
    
    checkPrefix -->|Yes| extractAvailable["available = !startsWith('-')"]
    checkPrefix -->|No| useAsIs["available = true"]
    
    extractAvailable --> parseNameConfig["[name, displayName] = nameConfig.split('=')"]
    
    parseNameConfig --> checkAll{name === 'all'?}
    
    checkAll -->|Yes| setAllAvailable["Set all available = available"]
    
    checkAll -->|No| findModel["getModelProvider(name)<br/>app/utils/model.ts:46"]
    
    findModel --> searchTable["Update existing or<br/>Create new custom model"]
    
    searchTable --> returnTable["Return modelTable<br/>(Record&lt;string, ModelEntry&gt;)"]
```

**Custom Sequence Generator**:
Custom models receive negative sort indices via `CustomSeq` to appear at the top of the list [app/utils/model.ts:4-16]().

**Sources**: [app/utils/model.ts:4-136]()

---

## Vision Model Detection

NextChat detects models with vision capabilities using regex patterns in `VISION_MODEL_REGEXES` [app/constant.ts:478-499]().

### Built-In Vision Patterns

| Pattern | Example Matches |
| :--- | :--- |
| `/gpt-4o/` | gpt-4o, gpt-4o-mini |
| `/claude.*[34]/` | claude-3-5-sonnet, claude-3-opus |
| `/gemini-1\.5/` | gemini-1.5-pro, gemini-1.5-flash |
| `/vl/i` | Any model containing "vl" (multimodal) |

**Exclusion Pattern**:
The `EXCLUDE_VISION_MODEL_REGEXES` array [app/constant.ts:472-476]() explicitly disables vision for models that might otherwise match (e.g., `claude-3-5-haiku-20241022`).

**Sources**: [app/constant.ts:472-499]()

---

## Server-Side Request Filtering

### Request Interception Flow

Server-side filtering prevents unauthorized model usage even if the client-side UI is bypassed.

```mermaid
graph TB
    ClientRequest["NextRequest<br/>(POST /api/openai/...)"]
    
    ClientRequest --> requestOpenai["requestOpenai(req)<br/>app/api/common.ts:9"]
    
    requestOpenai --> checkFilter{serverConfig.customModels<br/>exists?}
    
    checkFilter -->|Yes| callFilter["isModelNotavailableInServer(<br/>  serverConfig.customModels,<br/>  jsonBody.model,<br/>  providers<br/>)<br/>app/utils/model.ts:222"]
    
    callFilter --> filterResult{Returns true?}
    
    filterResult -->|Yes| return403["Return 403 Forbidden<br/>'you are not allowed to use model'"]
    
    filterResult -->|No| proceed["Proceed to fetchUrl"]
```

**Azure Deployment Mapping**:
If `AZURE_URL` contains a deployment ID and `CUSTOM_MODELS` is set, the proxy replaces the requested model name with the `realDeployName` [app/api/common.ts:66-88]().

**Sources**: [app/api/common.ts:9-186](), [app/utils/model.ts:222-258](), [app/api/auth.ts:27-129]()

---

## Configuration Exposure

Safe server configuration is exposed via the `/api/config` route [app/api/config/route.ts](). This data is fetched by the client's `useAccessStore` to synchronize available models and feature flags.

```mermaid
graph LR
    getServerSideConfig["getServerSideConfig()<br/>app/config/server.ts"] --> DANGER_CONFIG["DANGER_CONFIG object"]
    
    DANGER_CONFIG --> route["GET/POST /api/config"]
    
    route --> accessStore["accessStore.fetch()<br/>app/store/access.ts:252"]
    
    accessStore --> DEFAULT_CONFIG["Update DEFAULT_CONFIG.modelConfig<br/>app/store/config.ts"]
```

**Sources**: [app/config/server.ts:132-234](), [app/store/access.ts:252-283](), [app/api/auth.ts:27-129]()

---

# Page: Settings UI

# Settings UI

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [app/components/model-config.tsx](app/components/model-config.tsx)
- [app/components/settings.module.scss](app/components/settings.module.scss)
- [app/components/settings.tsx](app/components/settings.tsx)
- [app/locales/cn.ts](app/locales/cn.ts)
- [app/locales/en.ts](app/locales/en.ts)
- [app/store/chat.ts](app/store/chat.ts)
- [app/store/config.ts](app/store/config.ts)

</details>



This document describes the Settings component, which provides a comprehensive configuration interface for NextChat. For information about the underlying configuration system architecture, see [Configuration System Overview](). For details on model availability and filtering, see [Model Management]().

## Purpose and Scope

The Settings UI (`Settings` component) is the primary interface for users to configure NextChat's behavior, provider credentials, model parameters, UI preferences, and data synchronization. It is implemented in [app/components/settings.tsx]() and accessed via the `/settings` route. The component orchestrates interactions with multiple Zustand stores (`useAppConfig`, `useAccessStore`, `usePromptStore`, `useSyncStore`, `useMaskStore`, `useChatStore`) and renders provider-specific configuration panels based on the selected `ServiceProvider`.

**Sources:** [app/components/settings.tsx:584-1708]()

---

## Component Architecture

### Main Settings Component Structure

The `Settings` component is organized as a hierarchical list of configuration sections, each rendered using the `List` and `ListItem` UI primitives. The component structure follows this pattern:

```mermaid
graph TB
    Settings["Settings Component<br/>[settings.tsx:584]"]
    
    subgraph "Core UI Elements"
        SettingsHeader["Settings Header<br/>Title + Close Button"]
        SettingsBody["Settings Body<br/>Scrollable Content"]
    end
    
    subgraph "Configuration Sections"
        AccessSection["Access Control Section<br/>SaaS/Custom Endpoint/Provider"]
        ProviderConfig["Provider-Specific Config<br/>API Keys + Endpoints"]
        ModelSection["Model Configuration<br/>ModelConfigList"]
        UISection["UI Preferences<br/>Theme/Font/Language"]
        TTSSection["TTS Configuration<br/>TTSConfigList"]
        RealtimeSection["Realtime Config<br/>RealtimeConfigList"]
        PromptSection["Prompt Management<br/>UserPromptModal"]
        MaskSection["Mask Settings<br/>Splash/Builtin"]
        SyncSection["Cloud Sync<br/>SyncItems + SyncConfigModal"]
        DangerSection["Danger Zone<br/>DangerItems"]
    end
    
    subgraph "State Stores"
        AppConfig["useAppConfig<br/>[store/config.ts:164]"]
        AccessStore["useAccessStore<br/>[store/access.ts]"]
        PromptStore["usePromptStore<br/>[store/prompt.ts]"]
        SyncStore["useSyncStore<br/>[store/sync.ts]"]
        MaskStore["useMaskStore<br/>[store/mask.ts]"]
        ChatStore["useChatStore<br/>[store/chat.ts:232]"]
        UpdateStore["useUpdateStore<br/>[store/update.ts]"]
    end
    
    Settings --> SettingsHeader
    Settings --> SettingsBody
    
    SettingsBody --> AccessSection
    SettingsBody --> ProviderConfig
    SettingsBody --> ModelSection
    SettingsBody --> UISection
    SettingsBody --> TTSSection
    SettingsBody --> RealtimeSection
    SettingsBody --> PromptSection
    SettingsBody --> MaskSection
    SettingsBody --> SyncSection
    SettingsBody --> DangerSection
    
    Settings --> AppConfig
    Settings --> AccessStore
    Settings --> PromptStore
    Settings --> SyncStore
    Settings --> MaskStore
    Settings --> ChatStore
    Settings --> UpdateStore
```

**Sources:** [app/components/settings.tsx:584-1708](), [app/store/config.ts:164-261](), [app/store/chat.ts:232-242]()

---

## Access Control and Provider Configuration

### Access Code and SaaS Integration

The Settings UI displays different access control options based on deployment configuration:

| Configuration Element | Visibility Condition | Purpose |
|----------------------|---------------------|---------|
| `saasStartComponent` | Always visible | Promotes NextChat AI managed service |
| `accessCodeComponent` | `enabledAccessControl && !clientConfig.isApp` | Server access code input |
| `useCustomConfigComponent` | `!clientConfig.isApp` | Toggle custom endpoint usage |

The `saasStartComponent` ([app/components/settings.tsx:697-720]()) provides a call-to-action button linking to `SAAS_CHAT_URL` and tracks clicks via `trackSettingsPageGuideToCPaymentClick()`.

**Sources:** [app/components/settings.tsx:638-739](), [app/components/settings.tsx:697-720]()

---

### Provider Selection and Configuration

Provider-specific configuration is rendered conditionally based on `accessStore.provider`:

```mermaid
graph LR
    ProviderSelect["Provider Selector<br/>[settings.tsx:742-778]"]
    
    subgraph "Provider Configs"
        OpenAI["openAIConfigComponent"]
        Azure["azureConfigComponent"]
        Google["googleConfigComponent"]
        Anthropic["anthropicConfigComponent"]
        Baidu["baiduConfigComponent"]
        ByteDance["byteDanceConfigComponent"]
        Alibaba["alibabaConfigComponent"]
        Moonshot["moonshotConfigComponent"]
        DeepSeek["deepSeekConfigComponent"]
        XAI["xAIConfigComponent"]
        ChatGLM["chatGLMConfigComponent"]
        SiliconFlow["siliconFlowConfigComponent"]
        AI302["ai302ConfigComponent"]
    end
    
    ProviderSelect --> OpenAI
    ProviderSelect --> Azure
    ProviderSelect --> Google
    ProviderSelect --> Anthropic
    ProviderSelect --> Baidu
    ProviderSelect --> ByteDance
    ProviderSelect --> Alibaba
    ProviderSelect --> Moonshot
    ProviderSelect --> DeepSeek
    ProviderSelect --> XAI
    ProviderSelect --> ChatGLM
    ProviderSelect --> SiliconFlow
    ProviderSelect --> AI302
```

Each provider component follows the pattern of updating `useAccessStore` ([app/components/settings.tsx:741-1177]()):

```typescript
const openAIConfigComponent = accessStore.provider === ServiceProvider.OpenAI && (
  <>
    <ListItem title={Locale.Settings.Access.OpenAI.Endpoint.Title} subTitle={Locale.Settings.Access.OpenAI.Endpoint.SubTitle}>
      <input value={accessStore.openaiUrl} onChange={(e) => accessStore.update((s) => s.openaiUrl = e.currentTarget.value)} />
    </ListItem>
    <ListItem title={Locale.Settings.Access.OpenAI.ApiKey.Title} subTitle={Locale.Settings.Access.OpenAI.ApiKey.SubTitle}>
      <PasswordInput value={accessStore.openaiApiKey} onChange={(e) => accessStore.update((s) => s.openaiApiKey = e.currentTarget.value)} />
    </ListItem>
  </>
)
```

**Sources:** [app/components/settings.tsx:741-1177](), [app/constant.ts:54-79]()

---

## Model Configuration Section

### Model Selection and Parameters

The model configuration section uses the `ModelConfigList` component ([app/components/model-config.tsx]()), which is embedded within the Settings UI:

```mermaid
graph TB
    ModelSection["Model Configuration Section<br/>[settings.tsx:1179-1188]"]
    ModelConfigList["ModelConfigList Component<br/>[model-config.tsx]"]
    
    subgraph "Configuration Parameters"
        ModelSelect["Model Selector<br/>[model-config.tsx:27-51]"]
        Temperature["Temperature Slider<br/>[model-config.tsx:52-71]"]
        TopP["Top P Slider<br/>[model-config.tsx:72-91]"]
        MaxTokens["Max Tokens Input<br/>[model-config.tsx:92-111]"]
        PresencePenalty["Presence Penalty Slider<br/>[model-config.tsx:115-135]"]
        FrequencyPenalty["Frequency Penalty Slider<br/>[model-config.tsx:137-157]"]
        InjectSystem["Inject System Prompts<br/>[model-config.tsx:159-175]"]
        InputTemplate["Input Template<br/>[model-config.tsx:177-191]"]
        HistoryCount["History Message Count<br/>[model-config.tsx:194-213]"]
    end
    
    ModelSection --> ModelConfigList
    ModelConfigList --> ModelSelect
    ModelConfigList --> Temperature
    ModelConfigList --> TopP
    ModelConfigList --> MaxTokens
    ModelConfigList --> PresencePenalty
    ModelConfigList --> FrequencyPenalty
    ModelConfigList --> InjectSystem
    ModelConfigList --> InputTemplate
    ModelConfigList --> HistoryCount
```

The `ModelConfigList` component reads from and writes to `config.modelConfig` within `useAppConfig`. Values are validated using `ModalConfigValidator` ([app/store/config.ts:143-162]()).

**Sources:** [app/components/model-config.tsx:12-213](), [app/store/config.ts:143-162](), [app/components/settings.tsx:1179-1188]()

---

## UI Preferences

### Theme, Language, and Display Options

UI preferences are configured through `ListItem` components that modify the `useAppConfig` state:

| Setting | Component Type | Configuration Path | Localized Label |
|---------|---------------|-------------------|-----------------|
| Avatar | `AvatarPicker` | `config.avatar` | `Locale.Settings.Avatar` |
| Send Key | `Select` | `config.submitKey` | `Locale.Settings.SendKey` |
| Theme | `Select` | `config.theme` | `Locale.Settings.Theme` |
| Language | `Select` | `getLang()` / `changeLang()` | `Locale.Settings.Lang.Name` |
| Font Size | `InputRange` | `config.fontSize` | `Locale.Settings.FontSize.Title` |
| Font Family | `Input` | `config.fontFamily` | `Locale.Settings.FontFamily.Title` |
| Tight Border | `input[type=checkbox]` | `config.tightBorder` | `Locale.Settings.TightBorder` |
| Send Preview Bubble | `input[type=checkbox]` | `config.sendPreviewBubble` | `Locale.Settings.SendPreviewBubble.Title` |
| Auto Generate Title | `input[type=checkbox]` | `config.enableAutoGenerateTitle` | `Locale.Settings.AutoGenerateTitle.Title` |

**Sources:** [app/components/settings.tsx:1190-1373](), [app/store/config.ts:41-52]()

---

## Advanced Configuration Sections

### TTS and Realtime Configuration

NextChat includes specialized configuration components for multimodal features:

1. **TTSConfigList** ([app/components/tts-config.tsx]()): Configures `config.ttsConfig` including engine (OpenAI/Edge), model, voice, and speed ([app/store/config.ts:86-94]()).
2. **RealtimeConfigList** ([app/components/realtime-chat/realtime-config.tsx]()): Configures `config.realtimeConfig` for low-latency audio interaction, including provider, model, and API keys ([app/store/config.ts:95-107]()).

**Sources:** [app/components/settings.tsx:1374-1379](), [app/store/config.ts:86-107]()

---

## Prompt Management

### User Prompt Modal

The prompt management section allows users to view, edit, and create custom prompts.

- **UserPromptModal** ([app/components/settings.tsx:142-244]()): Manages the full list of prompts.
- **EditPromptModal** ([app/components/settings.tsx:93-140]()): Provides the editing interface for a specific prompt's title and content.

**Prompt Search and Selection Logic:**
The modal combines user-defined prompts from `promptStore.getUserPrompts()` and built-in prompts from `SearchService.builtinPrompts` ([app/components/settings.tsx:144-146]()).

**Sources:** [app/components/settings.tsx:93-244](), [app/components/settings.tsx:1380-1408]()

---

## Cloud Synchronization

### Sync Configuration and Management

The cloud synchronization section is implemented through `SyncItems` and `SyncConfigModal`.

```mermaid
graph TB
    SyncItems["SyncItems<br/>[settings.tsx:489]"]
    SyncModal["SyncConfigModal<br/>[settings.tsx:328]"]
    
    subgraph "Sync Actions"
        SyncNow["Sync Now<br/>syncStore.sync()"]
        Export["Export to File<br/>syncStore.export()"]
        Import["Import from File<br/>syncStore.import()"]
    end
    
    subgraph "Provider Support"
        WebDAV["WebDAV Config<br/>[settings.tsx:401]"]
        UpStash["UpStash Config<br/>[settings.tsx:444]"]
    end
    
    SyncItems --> SyncModal
    SyncItems --> SyncNow
    SyncItems --> Export
    SyncItems --> Import
    SyncModal --> WebDAV
    SyncModal --> UpStash
```

**Local State Overview:**
The UI provides a summary of local data using `useMemo` to count sessions, messages, prompts, and masks ([app/components/settings.tsx:501-512]()).

**Sources:** [app/components/settings.tsx:328-581](), [app/components/settings.tsx:1433-1435]()

---

## Danger Zone

### Reset and Clear Operations

The `DangerItems` component ([app/components/settings.tsx:247-284]()) provides destructive operations:

1. **Reset All Settings**: Calls `useAppConfig.getState().reset()` ([app/store/config.ts:167-169]()) to restore `DEFAULT_CONFIG`.
2. **Clear All Data**: Triggers a full cleanup of chat history and configuration via `chatStore.clearAllData()`.

Both actions are protected by `showConfirm()` dialogs ([app/components/settings.tsx:254](), [app/components/settings.tsx:270]()).

**Sources:** [app/components/settings.tsx:247-284](), [app/store/config.ts:167-169]()

---

## Localization Integration

The Settings UI is fully localized. All labels and subtitles are retrieved from the `Locale` object ([app/locales/index.ts]()).

**Example: English Settings Locale ([app/locales/en.ts:162-280]()):**
- `Settings.Title`: "Settings"
- `Settings.Danger.Reset.Title`: "Reset All Settings"
- `Settings.Model`: "Model"

**Example: Chinese Settings Locale ([app/locales/cn.ts:160-280]()):**
- `Settings.Title`: "设置"
- `Settings.Danger.Reset.Title`: "重置所有设置"

**Sources:** [app/locales/en.ts:162-280](), [app/locales/cn.ts:160-280]()

---

# Page: Infrastructure & CI/CD

# Infrastructure & CI/CD

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/app.yml](.github/workflows/app.yml)
- [.github/workflows/deploy_preview.yml](.github/workflows/deploy_preview.yml)
- [.github/workflows/docker.yml](.github/workflows/docker.yml)
- [.github/workflows/remove_deploy_preview.yml](.github/workflows/remove_deploy_preview.yml)
- [.github/workflows/sync.yml](.github/workflows/sync.yml)
- [.github/workflows/test.yml](.github/workflows/test.yml)
- [scripts/delete-deployment-preview.sh](scripts/delete-deployment-preview.sh)

</details>



This section documents the development infrastructure, automated pipelines, and testing frameworks that support the NextChat lifecycle. The project utilizes GitHub Actions for continuous integration, automated cross-platform builds, and deployment orchestration.

## CI/CD Pipeline Overview

NextChat employs a comprehensive suite of GitHub Actions to automate everything from code quality checks to multi-platform distribution. The infrastructure handles three primary distribution channels: Web (Vercel), Docker, and Desktop (Tauri).

### Workflow Architecture

The following diagram illustrates how code changes trigger various infrastructure components:

**Pipeline Execution Flow**
```mermaid
graph TD
    "PR_Event"["Pull Request"] --> "Test_WF"["Run Tests (.github/workflows/test.yml)"]
    "PR_Event" --> "Preview_WF"["Vercel Preview (.github/workflows/deploy_preview.yml)"]
    
    "Main_Push"["Push to Main"] --> "Test_WF"
    
    "Release_Event"["Release Published"] --> "Docker_WF"["Docker Publish (.github/workflows/docker.yml)"]
    "Release_Event" --> "App_WF"["Tauri App Build (.github/workflows/app.yml)"]
    
    "Schedule"["Daily Schedule"] --> "Sync_WF"["Upstream Sync (.github/workflows/sync.yml)"]

    subgraph "Verification"
        "Test_WF" --> "Jest"["yarn test:ci"]
    end

    subgraph "Artifacts"
        "Docker_WF" --> "DockerHub"["yidadaa/chatgpt-next-web"]
        "App_WF" --> "GitHub_Release"["Binary Assets (dmg, exe, deb)"]
    end
```
**Sources:** [.github/workflows/test.yml:1-12](), [.github/workflows/deploy_preview.yml:1-6](), [.github/workflows/docker.yml:1-6](), [.github/workflows/app.yml:1-6](), [.github/workflows/sync.yml:1-9]()

## GitHub Actions & Workflows

The automation suite is divided into operational workflows (syncing and translating) and deployment workflows (building and shipping).

*   **Preview Deployments**: Triggered on `pull_request_target`, this workflow uses the Vercel CLI to create isolated environments for feature testing [.github/workflows/deploy_preview.yml:40-75]().
*   **Cleanup**: When a PR is closed, `scripts/delete-deployment-preview.sh` is invoked to prune orphaned Vercel deployments [scripts/delete-deployment-preview.sh:6-34]().
*   **Multi-Arch Docker**: Builds and pushes images for both `linux/amd64` and `linux/arm64` to Docker Hub [.github/workflows/docker.yml:42-49]().
*   **Desktop Releases**: A matrix-based build system that compiles the Tauri application for macOS (Universal), Windows (x64), and Linux (x64) [.github/workflows/app.yml:39-52]().
*   **Upstream Sync**: A specialized workflow for forks that automatically pulls the latest changes from the main `ChatGPTNextWeb/ChatGPT-Next-Web` repository [.github/workflows/sync.yml:23-30]().

For details, see [GitHub Actions & Workflows](#9.1).

**Sources:** [.github/workflows/deploy_preview.yml:4-6](), [.github/workflows/app.yml:41-51](), [.github/workflows/docker.yml:46-46](), [.github/workflows/sync.yml:27-29](), [scripts/delete-deployment-preview.sh:10-14]()

## Testing Infrastructure

NextChat uses **Jest** as its primary testing engine. The test suite is designed to validate critical logic such as model configuration, API provider compatibility, and vision capability detection.

**Test Execution Context**
```mermaid
graph LR
    "yarn_test_ci"["yarn test:ci"] --> "Jest_Runner"["Jest"]
    "Jest_Runner" --> "Model_Tests"["Model Availability Tests"]
    "Jest_Runner" --> "Provider_Tests"["Provider Logic Tests"]
    "Jest_Runner" --> "Vision_Tests"["Vision Model Checker"]
    
    subgraph "Environment"
        "Node_18"["Node.js 18"]
        "Yarn_Cache"["Yarn Cache"]
    end
    "Jest_Runner" -.-> "Node_18"
```
**Sources:** [.github/workflows/test.yml:21-39]()

The testing environment is standardized in the `test.yml` workflow, ensuring consistency between local development and CI by using Node.js 18 and cached `node_modules` [.github/workflows/test.yml:21-34](). Tests are executed via the `yarn test:ci` command [.github/workflows/test.yml:39-39]().

For details, see [Testing](#9.2).

**Sources:** [.github/workflows/test.yml:24-24](), [.github/workflows/test.yml:31-31](), [.github/workflows/test.yml:39-39]()

---

# Page: GitHub Actions & Workflows

# GitHub Actions & Workflows

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/app.yml](.github/workflows/app.yml)
- [.github/workflows/deploy_preview.yml](.github/workflows/deploy_preview.yml)
- [.github/workflows/docker.yml](.github/workflows/docker.yml)
- [.github/workflows/issue-translator.yml](.github/workflows/issue-translator.yml)
- [.github/workflows/remove_deploy_preview.yml](.github/workflows/remove_deploy_preview.yml)
- [.github/workflows/sync.yml](.github/workflows/sync.yml)
- [.github/workflows/test.yml](.github/workflows/test.yml)
- [scripts/delete-deployment-preview.sh](scripts/delete-deployment-preview.sh)

</details>



This page documents the automation infrastructure of NextChat. The project utilizes GitHub Actions to manage the entire lifecycle of the application, including continuous integration, cross-platform desktop builds, Docker image distribution, and automated environment synchronization.

## Desktop Application Release Pipeline

The application uses a multi-stage workflow to build and package the Tauri-based desktop client for Windows, macOS, and Linux. This workflow is triggered manually via `workflow_dispatch` or automatically when a new release is published `[.github/workflows/app.yml:3-6]()`.

### Release Creation and Build Matrix
1.  **`create-release`**: Retrieves the latest release ID from the repository to use as a target for binary uploads `[.github/workflows/app.yml:24-33]()`.
2.  **`build-tauri`**: Executes a matrix build across three operating systems:
    *   **Ubuntu**: Builds `x86_64-unknown-linux-gnu` after installing necessary system libraries like `libgtk-3-dev` and `libwebkit2gtk-4.0-dev` `[.github/workflows/app.yml:43-45, 68-72]()`.
    *   **macOS**: Builds a universal binary targeting both Intel and Apple Silicon (`x86_64-apple-darwin,aarch64-apple-darwin`) `[.github/workflows/app.yml:46-48, 88]()`.
    *   **Windows**: Builds `x86_64-pc-windows-msvc` `[.github/workflows/app.yml:49-51]()`.

### Build Logic Flow
The workflow leverages `tauri-apps/tauri-action` to handle the heavy lifting of the Rust build process and artifact signing.

Title: Tauri Release Build Process
```mermaid
graph TD
    Trigger["Release Published / Manual Dispatch"] --> GetID["github.rest.repos.getLatestRelease"]
    GetID --> Matrix["Build Matrix (Ubuntu, macOS, Windows)"]
    
    subgraph Build_Step ["tauri-build Job"]
        Setup["setup-node & rust-toolchain"] --> Install["yarn install"]
        Install --> TauriAction["tauri-apps/tauri-action"]
        TauriAction --> Sign["Sign Binaries (TAURI_PRIVATE_KEY)"]
    end
    
    Matrix --> Build_Step
    Build_Step --> Upload["Upload Assets to Release ID"]
    Upload --> Publish["Update Release: draft=false"]
```
Sources: `[.github/workflows/app.yml:9-111]()`

## Docker Image Distribution

The Docker workflow automates the publication of multi-architecture images to Docker Hub. It supports both `linux/amd64` and `linux/arm64` platforms `[.github/workflows/docker.yml:46]()`.

*   **Metadata Extraction**: Uses `docker/metadata-action` to generate tags. It defaults to `latest` and also tags the image with the specific Git tag associated with the release `[.github/workflows/docker.yml:24-31]()`.
*   **Build Engine**: Utilizes `docker/setup-qemu-action` for multi-platform support and `docker/setup-buildx-action` for advanced build capabilities `[.github/workflows/docker.yml:34-39]()`.
*   **Caching**: Uses GitHub Actions cache (`type=gha`) to speed up subsequent builds by storing intermediate layers `[.github/workflows/docker.yml:50-51]()`.

Sources: `[.github/workflows/docker.yml:1-53]()`

## Vercel Deploy Previews

NextChat implements a sophisticated preview system that creates isolated deployments for Pull Requests.

### Creation Workflow
Triggered when a review is requested on a Pull Request `[.github/workflows/deploy_preview.yml:4-6]()`.
1.  **Branch Hashing**: The branch name is hashed using MD5 to create a unique `META_TAG` `[.github/workflows/deploy_preview.yml:33-39]()`.
2.  **Vercel Build**: The workflow runs `vercel build` and `vercel deploy` using the `META_TAG` as a `base_hash` metadata field `[.github/workflows/deploy_preview.yml:67-68]()`.
3.  **Aliasing**: It assigns a custom domain alias based on the PR number: `${PR_NUMBER}-VercelPreviewDeployment.${SUFFIX}` `[.github/workflows/deploy_preview.yml:44, 71]()`.

### Removal Workflow
When a Pull Request is closed, the `Removedeploypreview` workflow triggers `[.github/workflows/remove_deploy_preview.yml:14-16]()`. It calculates the same MD5 hash of the branch name and passes it to a shell script `[.github/workflows/remove_deploy_preview.yml:30-38]()`.

The script `scripts/delete-deployment-preview.sh` performs the following:
1.  Fetches all deployments for the project from `api.vercel.com/v6/deployments` `[scripts/delete-deployment-preview.sh:6, 10]()`.
2.  Filters deployments using `jq` where `meta.base_hash` contains the calculated `META_TAG` `[scripts/delete-deployment-preview.sh:14]()`.
3.  Iterates through the filtered list and sends a `DELETE` request for each deployment `uid` `[scripts/delete-deployment-preview.sh:24-34]()`.

Sources: `[.github/workflows/deploy_preview.yml:1-83]()`, `[.github/workflows/remove_deploy_preview.yml:1-41]()`, `[scripts/delete-deployment-preview.sh:1-35]()`

## Upstream Synchronization

For users who have forked the repository, the `Upstream Sync` workflow keeps their `main` branch updated with the original repository.

*   **Schedule**: Runs daily via a cron job (`0 0 * * *`) `[.github/workflows/sync.yml:7-8]()`.
*   **Implementation**: Uses `aormsby/Fork-Sync-With-Upstream-action` to pull changes from `ChatGPTNextWeb/ChatGPT-Next-Web` into the local `main` branch `[.github/workflows/sync.yml:25-29]()`.
*   **Error Handling**: If the sync fails (often due to workflow file changes in the upstream), it prints instructions on how to manually resolve the conflict `[.github/workflows/sync.yml:35-40]()`.

Sources: `[.github/workflows/sync.yml:1-41]()`

## Quality Assurance and Utilities

### Automated Testing
The `Run Tests` workflow ensures code stability on every push to `main` and when reviews are requested on PRs `[.github/workflows/test.yml:3-11]()`.
*   **Environment**: Uses Node.js 18 `[.github/workflows/test.yml:24]()`.
*   **Dependency Caching**: Caches the `node_modules` directory based on the `yarn.lock` hash to minimize installation time `[.github/workflows/test.yml:27-33]()`.
*   **Execution**: Runs the CI-specific test command `yarn test:ci` `[.github/workflows/test.yml:39]()`.

### Issue Translation
To support the global community, the `Issue Translator` workflow automatically detects non-English issue content and comments.
*   **Triggers**: `issue_comment` (created) and `issues` (opened) `[.github/workflows/issue-translator.yml:2-6]()`.
*   **Action**: Uses `usthe/issues-translate-action` to translate the body into English and append a bot note `[.github/workflows/issue-translator.yml:12-16]()`.

Title: CI and Utility Workflow Architecture
```mermaid
graph LR
    subgraph "CI_Suite [test.yml]"
        TestTrigger["push/pull_request"] --> Install["yarn install"]
        Install --> Jest["yarn test:ci"]
    end

    subgraph "Maintenance_Suite"
        Sync["sync.yml"] -- "cron" --> ForkSync["Fork-Sync-With-Upstream"]
        Trans["issue-translator.yml"] -- "issue_event" --> Translate["issues-translate-action"]
    end

    subgraph "Deployment_Suite"
        Docker["docker.yml"] -- "release" --> Buildx["docker build-push"]
        Vercel["deploy_preview.yml"] -- "PR" --> VercelCLI["vercel deploy"]
    end
```
Sources: `[.github/workflows/test.yml:1-40]()`, `[.github/workflows/sync.yml:1-41]()`, `[.github/workflows/issue-translator.yml:1-16]()`, `[.github/workflows/docker.yml:1-53]()`

---

# Page: Testing

# Testing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/test.yml](.github/workflows/test.yml)
- [app/config/build.ts](app/config/build.ts)
- [app/config/client.ts](app/config/client.ts)
- [app/store/update.ts](app/store/update.ts)
- [jest.config.ts](jest.config.ts)
- [jest.setup.ts](jest.setup.ts)
- [test/model-available.test.ts](test/model-available.test.ts)
- [test/sum-module.test.ts](test/sum-module.test.ts)
- [test/vision-model-checker.test.ts](test/vision-model-checker.test.ts)

</details>



NextChat utilizes a **Jest-based** testing infrastructure configured to work seamlessly with the Next.js framework. The test suite focuses on validating core utility logic, model availability filtering, and environment-driven configuration behaviors.

## Test Infrastructure

The testing environment is configured using `next/jest` to ensure compatibility with Next.js features and environment variables.

### Configuration
*   **Engine**: Jest with `jsdom` environment [jest.config.ts:12-12]().
*   **Setup**: A global `jest.setup.ts` file is executed before tests to mock browser APIs like `fetch` [jest.setup.ts:5-22]().
*   **CI/CD**: Tests are automatically triggered via GitHub Actions on every push to `main` and upon request for pull request reviews [test.yml:3-11]().

### Data Flow for Test Execution

The following diagram illustrates how the testing environment is initialized and how test files interact with the application logic.

**Test Execution Architecture**

```mermaid
graph TD
    subgraph "CI_Environment"
        A["GitHub Actions (test.yml)"] --> B["yarn test:ci"]
    end

    subgraph "Jest_Framework"
        B --> C["jest.config.ts"]
        C --> D["jest.setup.ts (Global Mocks)"]
        D --> E["Test Runner"]
    end

    subgraph "Application_Logic"
        E --> F["test/*.test.ts"]
        F --> G["app/utils/*.ts"]
        F --> H["app/config/*.ts"]
    end

    subgraph "External_Mocks"
        D --> I["global.fetch Mock"]
    end
```

**Sources:**
* `jest.config.ts:1-23`
* `jest.setup.ts:1-23`
* `.github/workflows/test.yml:1-40`

---

## Existing Test Suites

The codebase includes specialized tests for critical business logic, particularly around model selection and multimodal capabilities.

### 1. Model Availability Tests
The file `test/model-available.test.ts` validates the logic in `isModelNotavailableInServer`. This function determines if a specific model should be hidden from the user based on server-side configurations and custom model strings.

*   **Logic Tested**:
    *   Basic availability of default models like `gpt-4` [test/model-available.test.ts:4-14]().
    *   Filtering using the `-all` syntax and inclusion/exclusion lists [test/model-available.test.ts:16-26]().
    *   Environment variable overrides like `DISABLE_GPT4` [test/model-available.test.ts:28-32]().
    *   Case-insensitivity and provider-specific model filtering (e.g., `gpt-4@google`) [test/model-available.test.ts:39-54]().

### 2. Vision Model Checker
The file `test/vision-model-checker.test.ts` ensures that the application correctly identifies multimodal (Vision) models. This is critical for enabling the image upload UI.

*   **Logic Tested**:
    *   Regex pattern matching for known vision models (e.g., `gpt-4-vision`, `gemini-1.5-pro`) [test/vision-model-checker.test.ts:16-33]().
    *   Exclusion of specific models that match patterns but lack vision support (e.g., certain Claude haiku versions) [test/vision-model-checker.test.ts:35-37]().
    *   Dynamic identification via the `VISION_MODELS` environment variable [test/vision-model-checker.test.ts:52-58]().

### 3. Versioning and Updates
While not explicitly in the `test/` directory, the `useUpdateStore` includes logic for comparing local versions against remote tags/commits, which is a common area for regression testing [app/store/update.ts:32-50]().

**Sources:**
* `test/model-available.test.ts:1-80`
* `test/vision-model-checker.test.ts:1-68`
* `app/utils/model.ts` (referenced in [test/model-available.test.ts:1]())
* `app/store/update.ts:17-50`

---

## Patterns for Writing New Tests

When contributing new features, follow these patterns to ensure code quality and maintainability.

### Associating Code Entities with Test Logic

The following diagram maps internal utility functions to their corresponding test responsibilities.

**Logic Mapping**

```mermaid
graph LR
    subgraph "Code_Entities"
        U1["isVisionModel()"]
        U2["isModelNotavailableInServer()"]
        U3["getBuildConfig()"]
    end

    subgraph "Test_Assertions"
        T1["Regex Match / Env Override"]
        T2["-all Filter / Case Sensitivity"]
        T3["Git Commit Extraction"]
    end

    U1 -.-> T1
    U2 -.-> T2
    U3 -.-> T3
```

### Guidelines

1.  **Mocking Environment Variables**: Use `beforeEach` to clone `process.env` and `afterEach` to restore it. This prevents state leakage between tests [test/vision-model-checker.test.ts:7-14]().
2.  **Mocking Fetch**: Use the global `fetch` mock defined in `jest.setup.ts` or override it locally using `jest.fn()` if specific response data is required for a single test [jest.setup.ts:5-22]().
3.  **Utility Tests**: Place tests for utility functions in the `test/` directory using the `.test.ts` extension. Ensure they import from the `@/app/...` path for consistency [jest.config.ts:15-17]().
4.  **Integration Tests**: For store-related logic (Zustand), ensure that the `createPersistStore` wrapper is accounted for, or test the underlying state transition logic directly.

**Sources:**
* `test/vision-model-checker.test.ts:4-14`
* `jest.setup.ts:5-22`
* `jest.config.ts:13-17`
* `app/config/build.ts:4-44`

---

# Page: Glossary

# Glossary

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
- [app/client/platforms/anthropic.ts](app/client/platforms/anthropic.ts)
- [app/client/platforms/google.ts](app/client/platforms/google.ts)
- [app/client/platforms/openai.ts](app/client/platforms/openai.ts)
- [app/components/mcp-market.module.scss](app/components/mcp-market.module.scss)
- [app/components/mcp-market.tsx](app/components/mcp-market.tsx)
- [app/components/model-config.tsx](app/components/model-config.tsx)
- [app/components/settings.tsx](app/components/settings.tsx)
- [app/config/server.ts](app/config/server.ts)
- [app/constant.ts](app/constant.ts)
- [app/global.d.ts](app/global.d.ts)
- [app/locales/cn.ts](app/locales/cn.ts)
- [app/locales/en.ts](app/locales/en.ts)
- [app/mcp/actions.ts](app/mcp/actions.ts)
- [app/mcp/client.ts](app/mcp/client.ts)
- [app/mcp/types.ts](app/mcp/types.ts)
- [app/store/access.ts](app/store/access.ts)
- [app/store/chat.ts](app/store/chat.ts)
- [app/store/config.ts](app/store/config.ts)
- [app/utils/chat.ts](app/utils/chat.ts)
- [src-tauri/Cargo.lock](src-tauri/Cargo.lock)
- [src-tauri/Cargo.toml](src-tauri/Cargo.toml)
- [src-tauri/src/main.rs](src-tauri/src/main.rs)
- [src-tauri/tauri.conf.json](src-tauri/tauri.conf.json)

</details>



This glossary defines technical terms, domain-specific jargon, and architectural concepts used within the NextChat codebase.

## Architectural Concepts

### Mask (Prompt Template)
A "Mask" is a reusable persona or role template that pre-configures a chat session. It includes a name, avatar, system prompt, and specific model configurations (temperature, max tokens, etc.).
*   **Implementation**: Defined as the `Mask` interface in [app/store/mask.ts:38-38]().
*   **Data Flow**: When a user creates a new chat from a mask, the mask's properties are cloned into a new `ChatSession`.
*   **Key Functions**: `createEmptyMask` initializes a blank template [app/store/chat.ts:38-38]().

### ChatSession
The primary data structure representing a conversation thread. It encapsulates the message history, the associated mask, and conversation-specific statistics.
*   **Implementation**: `ChatSession` interface in [app/store/chat.ts:84-96]().
*   **Persistence**: Managed by `useChatStore` and persisted via `indexedDBStorage` [app/store/chat.ts:8-8]().

### ServiceProvider vs ModelProvider
*   **ServiceProvider**: Refers to the entity providing the API (e.g., OpenAI, Azure, Google). Used primarily for routing requests and applying specific header logic. [app/constant.ts:120-137]().
*   **ModelProvider**: Refers to the family of models being used (e.g., GPT, Claude, GeminiPro). This is used by the `ClientApi` factory to instantiate the correct implementation class. [app/constant.ts:148-164]().

## Codebase Entities & Logic

### LLMApi Interface
The abstract base class that all LLM provider implementations (OpenAI, Gemini, Claude, etc.) must implement. It ensures a consistent interface for the UI layer regardless of the backend provider.
*   **Definition**: [app/client/api.ts:108-113]().
*   **Key Methods**: 
    *   `chat(options: ChatOptions)`: Handles streaming or non-streaming chat completions.
    *   `usage()`: Fetches API credit usage.
    *   `models()`: Lists available models from the provider.

### ClientApi Factory
A factory class used to instantiate the specific `LLMApi` implementation based on the user's selected `ModelProvider`.
*   **Implementation**: [app/client/api.ts:136-183]().
*   **Usage**: The UI calls `getClientApi(provider)` to get an instance capable of making network requests.

### Contextual Memory & Summarization
NextChat automatically compresses long conversations to fit within LLM context windows.
*   **Memory Prompt**: A summarized version of previous messages stored in `ChatSession.memoryPrompt` [app/store/chat.ts:88-88]().
*   **Logic**: When the message length exceeds `compressMessageLengthThreshold`, the system triggers a summarization request using a specific "Summarize Model" (e.g., `gpt-4o-mini` for OpenAI) [app/store/config.ts:76-76](), [app/store/chat.ts:122-152]().

## Logic Flow Diagrams

### Request Orchestration Flow
This diagram illustrates how a user message moves from the UI through the abstraction layers to a specific API provider.

```mermaid
graph TD
    subgraph "Natural Language Space (UI)"
        User["User Input"]
        Chat["ChatInterface Component"]
    end

    subgraph "State & Logic Space"
        Store["useChatStore (Zustand)"]
        CA["ClientApi Factory"]
    end

    subgraph "Code Entity Space (API Implementation)"
        LLM["LLMApi (Abstract Interface)"]
        GPT["ChatGPTApi (openai.ts)"]
        Gemini["GeminiProApi (google.ts)"]
        Claude["ClaudeApi (anthropic.ts)"]
    end

    User --> Chat
    Chat --> Store
    Store -- "getClientApi(ModelProvider)" --> CA
    CA -- "instantiates" --> GPT
    CA -- "instantiates" --> Gemini
    CA -- "instantiates" --> Claude
    GPT -- "implements" --> LLM
    Gemini -- "implements" --> LLM
    Claude -- "implements" --> LLM
```
**Sources**: [app/client/api.ts:136-183](), [app/store/chat.ts:232-240](), [app/client/platforms/openai.ts:82-82]().

### Configuration & Model Resolution
NextChat merges server-side environment variables, client-side local storage, and custom user model strings to determine available models.

```mermaid
graph LR
    subgraph "Input Sources"
        ENV["Environment Variables (CODE, OPENAI_API_KEY)"]
        Local["Local Storage (app-config)"]
        Custom["CUSTOM_MODELS String (+/-/=)"]
    end

    subgraph "Resolution Logic"
        Collect["collectModelsWithDefaultModel"]
        Config["useAppConfig.getState()"]
        Access["useAccessStore.getState()"]
    end

    subgraph "Final Code Entities"
        ModelList["DEFAULT_MODELS (constant.ts)"]
        FinalModels["Filtered Model Array"]
    end

    ENV --> Config
    ENV --> Access
    Local --> Config
    Custom --> Collect
    ModelList --> Collect
    Config --> Collect
    Access --> Collect
    Collect --> FinalModels
```
**Sources**: [app/utils/model.ts](), [app/store/config.ts:64-64](), [app/constant.ts:20-30]().

## Technical Terms Table

| Term | Description | Code Pointer |
| :--- | :--- | :--- |
| **Artifacts** | A feature to preview, copy, and share generated code or web pages in a separate window. | [app/constant.ts:54-54](), [app/store/config.ts:54-54]() |
| **MCP** | Model Context Protocol. Allows LLMs to use external tools/APIs. | [app/mcp/actions.ts](), [app/constant.ts:25-26]() |
| **Tight Border** | A UI mode that removes margins, often used automatically in the Tauri desktop app. | [app/store/config.ts:49-49]() |
| **Injection** | The process of forcing a global system prompt into every request for consistency. | [app/store/config.ts:79-79](), [app/locales/en.ts:195-198]() |
| **PWA** | Progressive Web App. Enables "installing" the web version as a desktop/mobile app. | [README.md:27-27]() |
| **Tauri** | The framework used to build the native desktop application (Rust backend + Web frontend). | [src-tauri/tauri.conf.json]() |

## Directory Jargon
*   **`app/client/platforms`**: Contains the actual implementation logic for different LLM providers (e.g., payload formatting, SSE parsing).
*   **`app/store`**: Contains Zustand stores for global state management (Chat, Access, Config, Mask).
*   **`app/locales`**: Contains translation files and the localization logic. `cn.ts` is the base reference. [app/locales/cn.ts:7-7]().
*   **`src-tauri`**: Contains the Rust source code for the native desktop bridge. [src-tauri/src/main.rs]().

**Sources**: [app/constant.ts:1-100](), [app/store/chat.ts:1-120](), [app/client/api.ts:1-100](), [app/store/config.ts:41-107]().
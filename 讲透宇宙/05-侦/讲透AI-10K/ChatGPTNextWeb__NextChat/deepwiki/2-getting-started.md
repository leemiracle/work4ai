<!-- source: DeepWiki mcp.deepwiki.com · repo ChatGPTNextWeb/NextChat · page 2 Getting Started · fetched 2026-11-19 -->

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


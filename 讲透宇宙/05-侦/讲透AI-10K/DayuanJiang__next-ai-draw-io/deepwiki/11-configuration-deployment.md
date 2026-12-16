<!-- source: DeepWiki mcp.deepwiki.com · repo DayuanJiang/next-ai-draw-io · page 11 Configuration & Deployment · fetched 2026-11-19 -->

# Configuration & Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/cn/cloudflare-deploy.md](docs/cn/cloudflare-deploy.md)
- [docs/cn/docker.md](docs/cn/docker.md)
- [docs/cn/offline-deployment.md](docs/cn/offline-deployment.md)
- [docs/en/cloudflare-deploy.md](docs/en/cloudflare-deploy.md)
- [docs/en/docker.md](docs/en/docker.md)
- [docs/en/offline-deployment.md](docs/en/offline-deployment.md)
- [env.example](env.example)
- [lib/ai-providers.ts](lib/ai-providers.ts)

</details>



This document provides a comprehensive overview of configuring and deploying the Next AI Draw.io application. It covers the configuration architecture, AI provider setup, and deployment options across different platforms.

**Scope**: This page introduces configuration concepts and deployment architecture. For detailed instructions:
- Environment variables reference → [Environment Variables & Configuration](#11.1)
- Web deployment guides (Vercel, EdgeOne, Cloudflare) → [Web Deployment (Vercel, EdgeOne & Cloudflare)](#11.2)
- Electron desktop builds → [Desktop Applications (Electron)](#11.3)
- Docker & Self-hosting → [Docker & Self-Hosting](#11.4)

For AI provider-specific setup details, see the [AI Provider Configuration](#4.2) page.

---

## Configuration Architecture

The application implements a three-tier configuration system that enables flexible deployment across different environments while maintaining security and usability.

### Configuration Sources & Priority

```mermaid
graph TB
    subgraph "Tier 1: Client Overrides"
        ClientUI["ModelConfigDialog"]
        HTTPHeaders["HTTP Request Headers<br/>x-ai-provider, x-selected-model-id"]
        LocalStorage["localStorage<br/>modelConfigs JSON"]
    end
    
    subgraph "Tier 2: Server Model Definitions"
        AIModelsJSON["ai-models.json"]
        AIModelsEnv["AI_MODELS_CONFIG env var"]
    end
    
    subgraph "Tier 3: Environment Variables"
        ProviderEnv["AI_PROVIDER"]
        CredentialEnv["OPENAI_API_KEY<br/>ANTHROPIC_API_KEY<br/>...etc"]
        ConfigEnv["OPENAI_BASE_URL<br/>TEMPERATURE<br/>LANGFUSE_SECRET_KEY"]
    end
    
    subgraph "Runtime Resolution"
        getAIModel["getAIModel(overrides)<br/>lib/ai-providers.ts"]
        SSRFCheck["SSRF Security Check"]
        ResolveBaseURL["resolveBaseURL()"]
        BuildOptions["buildProviderOptions()"]
    end
    
    subgraph "Output"
        ModelConfig["ModelConfig Object"]
        ProviderSDK["Provider SDK Instance<br/>(AI SDK Core)"]
    end
    
    ClientUI --> LocalStorage
    LocalStorage --> HTTPHeaders
    HTTPHeaders --> getAIModel
    
    AIModelsJSON --> getAIModel
    AIModelsEnv --> getAIModel
    
    ProviderEnv --> getAIModel
    CredentialEnv --> getAIModel
    ConfigEnv --> getAIModel
    
    getAIModel --> SSRFCheck
    SSRFCheck --> ResolveBaseURL
    ResolveBaseURL --> BuildOptions
    BuildOptions --> ModelConfig
    ModelConfig --> ProviderSDK
```

**Configuration Priority (Highest to Lowest)**:
1.  **Client Overrides**: User-provided API keys and model selections in UI (stored in `localStorage`, sent via HTTP headers). These are captured in the `ClientOverrides` interface [lib/ai-providers.ts:76-94]().
2.  **Server Models**: Administrator-defined models via `ai-models.json` or `AI_MODELS_CONFIG` environment variable.
3.  **Environment Variables**: Default provider credentials and configuration defined in `.env` files, such as `AI_PROVIDER` and `AI_MODEL` [env.example:5-12]().

Sources: [lib/ai-providers.ts:76-94](), [env.example:5-12]()

---

## Provider Configuration System

The application supports a wide range of AI providers, ranging from global leaders like OpenAI and Anthropic to local models via Ollama.

### Provider Detection Flow

```mermaid
flowchart TD
    Start["getAIModel(overrides)"]
    
    CheckOverride{"overrides?.provider<br/>provided?"}
    CheckEnv{"AI_PROVIDER<br/>env var set?"}
    AutoDetect["detectProvider()<br/>Scan for API keys"]
    
    ValidateAllowed{"Provider in<br/>ALLOWED_CLIENT_PROVIDERS?"}
    DetectResult{"Single provider<br/>detected?"}
    
    UseOverride["provider = overrides.provider"]
    UseEnv["provider = AI_PROVIDER"]
    UseDetected["provider = detected"]
    
    ErrorMultiple["Error: Multiple providers<br/>configured"]
    ErrorNone["Error: No provider<br/>configured"]
    
    ValidateCreds["validateProviderCredentials()"]
    ResolveConfig["Resolve API keys,<br/>base URLs"]
    
    BuildProvider["Build provider SDK instance"]
    BuildOptions["buildProviderOptions()"]
    
    Return["Return ModelConfig"]
    
    Start --> CheckOverride
    
    CheckOverride -->|Yes| ValidateAllowed
    CheckOverride -->|No| CheckEnv
    
    CheckEnv -->|Yes| UseEnv
    CheckEnv -->|No| AutoDetect
    
    AutoDetect --> DetectResult
    DetectResult -->|Yes| UseDetected
    DetectResult -->|No, multiple| ErrorMultiple
    DetectResult -->|No, none| ErrorNone
    
    UseOverride --> ValidateCreds
    UseEnv --> ValidateCreds
    UseDetected --> ValidateCreds
    
    ValidateCreds --> ResolveConfig
    ResolveConfig --> BuildProvider
    BuildProvider --> BuildOptions
    BuildOptions --> Return
```

**Automatic Detection**: If only one provider's API key is configured, the system automatically detects and uses it. If multiple are present, `AI_PROVIDER` must be set [env.example:5](). The `ALLOWED_CLIENT_PROVIDERS` array defines which providers can be configured via client settings [lib/ai-providers.ts:97-122]().

Sources: [env.example:5](), [lib/ai-providers.ts:97-122]()

---

## Deployment Architecture Overview

The application supports multiple deployment targets via a multi-stage Docker build and platform-specific configurations.

### Deployment Platforms

```mermaid
graph LR
    subgraph "Web Hosting"
        Vercel["Vercel<br/>(Edge Functions)"]
        EdgeOne["EdgeOne Pages<br/>(Free DeepSeek)"]
        Cloudflare["Cloudflare Workers<br/>(OpenNext)"]
    end
    
    subgraph "Self-Hosting"
        Docker["Docker / Docker Compose<br/>(Standalone Mode)"]
        Subdir["Subdirectory Deployment<br/>(NEXT_PUBLIC_BASE_PATH)"]
    end
    
    subgraph "Desktop"
        Electron["Electron App<br/>(Win/Mac/Linux)"]
    end
    
    SourceCode["Source Code"] --> Vercel
    SourceCode --> EdgeOne
    SourceCode --> Cloudflare
    SourceCode --> Docker
    SourceCode --> Electron
```

### Docker Deployment
The `Dockerfile` uses a multi-stage build process to optimize the final image size using Next.js **standalone mode**.
-   **Stage 1 (deps)**: Installs production dependencies.
-   **Stage 2 (builder)**: Builds the Next.js application, allowing build-time arguments for the Draw.io base URL.
-   **Stage 3 (runner)**: Production runtime using `node server.js` with a non-root user.

For detailed Docker deployment instructions, see [Docker & Self-Hosting](#11.4).
Sources: [docs/en/docker.md:1-48](), [docs/cn/docker.md:1-29]()

### Subdirectory Deployment
The application supports deployment to a sub-path (e.g., `example.com/nextaidrawio`) by setting the `NEXT_PUBLIC_BASE_PATH` environment variable. This is supported in both the Docker build and the Next.js runtime configuration.

---

## Advanced Feature Configuration

### Reasoning & Extended Thinking
The system supports advanced AI features across multiple providers:
-   **AWS Bedrock**: Configurable reasoning budget and effort [env.example:23-24]().
-   **OpenAI**: Configurable reasoning effort and summary [env.example:33-34]().
-   **Anthropic**: Configurable thinking type and budget [env.example:40-41]().
-   **Google Generative AI**: Configurable thinking budget and level [env.example:50-51]().
-   **Google Vertex AI**: Configurable thinking budget and level [env.example:58-59]().
-   **Azure OpenAI**: Configurable reasoning effort and summary [env.example:69-70]().
-   **Ollama**: Option to enable thinking for models that support it [env.example:75]().

Sources: [env.example:23-24](), [env.example:33-34](), [env.example:40-41](), [env.example:50-51](), [env.example:58-59](), [env.example:69-70](), [env.example:75]()

### Security & Privacy
-   **Self-Hosted Flag**: `NEXT_PUBLIC_SELFHOSTED` can be set to "true" to hide sponsorship and self-hosting links in the UI.
-   **Telemetry**: `NEXT_TELEMETRY_DISABLED` is set during build and runtime to ensure privacy.
-   **Data Persistence**: A writable directory `/app/data` is created in the Docker image for storing admin panel settings.

---

## Next Steps

For detailed instructions on specific platforms:

-   **Environment Variables Reference** → [Environment Variables & Configuration](#11.1)
-   **Web Deployment (Vercel, EdgeOne & Cloudflare)** → [Web Deployment (Vercel, EdgeOne & Cloudflare)](#11.2)
-   **Desktop Applications (Electron)** → [Desktop Applications (Electron)](#11.3)
-   **Docker & Self-Hosting** → [Docker & Self-Hosting](#11.4)

Sources: [lib/ai-providers.ts:1-206](), [env.example:1-131](), [docs/en/docker.md:1-50](), [docs/en/offline-deployment.md:1-39](), [docs/en/cloudflare-deploy.md:1-267](), [docs/cn/docker.md:1-29](), [docs/cn/offline-deployment.md:1-38](), [docs/cn/cloudflare-deploy.md:1-267]()

---


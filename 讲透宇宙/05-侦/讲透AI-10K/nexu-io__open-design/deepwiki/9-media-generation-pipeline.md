<!-- source: DeepWiki mcp.deepwiki.com · repo nexu-io/open-design · page 9 Media Generation Pipeline · fetched 2026-11-19 -->

# Media Generation Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/daemon/src/byok-tools.ts](apps/daemon/src/byok-tools.ts)
- [apps/daemon/src/codex-config-normalize.ts](apps/daemon/src/codex-config-normalize.ts)
- [apps/daemon/src/media/index.ts](apps/daemon/src/media/index.ts)
- [apps/daemon/src/media/models.ts](apps/daemon/src/media/models.ts)
- [apps/daemon/src/routes/chat.ts](apps/daemon/src/routes/chat.ts)
- [apps/daemon/src/routes/media.ts](apps/daemon/src/routes/media.ts)
- [apps/daemon/src/runtimes/auth.ts](apps/daemon/src/runtimes/auth.ts)
- [apps/daemon/tests/aihubmix-asset-ssrf.test.ts](apps/daemon/tests/aihubmix-asset-ssrf.test.ts)
- [apps/daemon/tests/artifacts/create.test.ts](apps/daemon/tests/artifacts/create.test.ts)
- [apps/daemon/tests/asset-ssrf-loopback.test.ts](apps/daemon/tests/asset-ssrf-loopback.test.ts)
- [apps/daemon/tests/byok-tools.test.ts](apps/daemon/tests/byok-tools.test.ts)
- [apps/daemon/tests/codex-config-normalize.test.ts](apps/daemon/tests/codex-config-normalize.test.ts)
- [apps/daemon/tests/codex-provider-env-key.test.ts](apps/daemon/tests/codex-provider-env-key.test.ts)
- [apps/daemon/tests/delete-cancels-active-runs.test.ts](apps/daemon/tests/delete-cancels-active-runs.test.ts)
- [apps/daemon/tests/media-failure-reaches-run-terminal.test.ts](apps/daemon/tests/media-failure-reaches-run-terminal.test.ts)
- [apps/daemon/tests/media-minimax-image.test.ts](apps/daemon/tests/media-minimax-image.test.ts)
- [apps/daemon/tests/media/openai-compatible-providers.test.ts](apps/daemon/tests/media/openai-compatible-providers.test.ts)
- [apps/daemon/tests/media/openrouter.test.ts](apps/daemon/tests/media/openrouter.test.ts)
- [apps/daemon/tests/media/senseaudio-image.test.ts](apps/daemon/tests/media/senseaudio-image.test.ts)
- [apps/daemon/tests/media/senseaudio.test.ts](apps/daemon/tests/media/senseaudio.test.ts)
- [apps/daemon/tests/media/tasks-routes.test.ts](apps/daemon/tests/media/tasks-routes.test.ts)
- [apps/daemon/tests/media/vela-workspace-routes.test.ts](apps/daemon/tests/media/vela-workspace-routes.test.ts)
- [apps/daemon/tests/media/vela.test.ts](apps/daemon/tests/media/vela.test.ts)
- [apps/daemon/tests/proxy-routes.test.ts](apps/daemon/tests/proxy-routes.test.ts)
- [apps/daemon/tests/runtimes/auth-probe-4456.test.ts](apps/daemon/tests/runtimes/auth-probe-4456.test.ts)
- [docs/wsl-setup.md](docs/wsl-setup.md)
- [packages/contracts/src/api/media.ts](packages/contracts/src/api/media.ts)
- [packages/contracts/tests/media-contracts.test.ts](packages/contracts/tests/media-contracts.test.ts)

</details>



The **Media Generation Pipeline** is a specialized subsystem in Open Design (OD) that enables the creation of high-quality image, video, and audio assets directly within the design workflow. Because the primary agent loop cannot produce binary media data, OD delegates media generation tasks to external providers via the `od media generate` CLI command and a unified daemon-side dispatcher [apps/daemon/src/media/index.ts:1-9](). This design allows agents to generate assets such as realistic posters, avatars, short videos, and speech clips that are saved as physical files within the project workspace, available immediately for use in artifact compositions.

### System Architecture

The pipeline bridges the "Natural Language Space" of user or agent prompts into the "Code Entity Space" of internal code handling and external API calls, culminating in media file persistence.

#### Entity Relationship Diagram: Natural Language to Code Entity Space

```mermaid
graph TD
    subgraph "NaturalLanguageSpace" ["Natural Language Space"]
        UserPrompt["User Text Prompt (agent prompt)"]
        Gallery["Prompt Templates Gallery (prompt-templates/)"]
    end

    subgraph "CodeEntitySpace" ["Code Entity Space"]
        MediaCLI["cli.ts: runMedia() (od media generate)"]
        MediaDispatcher["apps/daemon/src/media/index.ts: generateMedia()"]
        ProviderRegistry["apps/daemon/src/media/models.ts: findMediaModel()"]
        MediaConfig["apps/daemon/src/media/config.ts: resolveProviderConfig()"]
        MediaRoutes["apps/daemon/src/routes/media.ts"]
        BYOKTools["apps/daemon/src/byok-tools.ts"]
    end

    subgraph "ExternalProviders" ["External Media Providers"]
        OpenAI["OpenAI (gpt-image-2, dall-e-3)"]
        Volcengine["Volcengine Ark (Seedance 2.0, Seedream)"]
        xAI["xAI Grok Imagine"]
        HyperFrames["HyperFrames (HTML-to-MP4)"]
        MiniMax["MiniMax (image/tts)"]
        OpenRouter["OpenRouter Gateway"]
        Leonardo["Leonardo.ai"]
        CustomImage["Custom Image API"]
        AIHubMix["AIHubMix (Image, Video, Speech)"]
        SenseAudio["SenseAudio (Image, Speech, Video)"]
    end

    UserPrompt --> MediaCLI
    Gallery --> MediaCLI
    MediaCLI --> MediaDispatcher
    MediaDispatcher --> ProviderRegistry
    MediaDispatcher --> MediaConfig
    MediaDispatcher --> MediaRoutes
    MediaDispatcher --> BYOKTools
    ProviderRegistry --> OpenAI
    ProviderRegistry --> Volcengine
    ProviderRegistry --> xAI
    ProviderRegistry --> HyperFrames
    ProviderRegistry --> MiniMax
    ProviderRegistry --> OpenRouter
    ProviderRegistry --> Leonardo
    ProviderRegistry --> CustomImage
    ProviderRegistry --> AIHubMix
    ProviderRegistry --> SenseAudio
```

Sources: [apps/daemon/src/media/index.ts:1-16](), [apps/daemon/src/media/models.ts](), [apps/daemon/src/routes/media.ts](), [apps/daemon/src/byok-tools.ts]()

### Core Components Overview

The pipeline's main logic and infrastructure live across the daemon and web layers:

- **Unified Dispatcher (`apps/daemon/src/media/index.ts`)**: Serves as the central routing point for media generation commands. It receives execution requests, determines the targeted provider, invokes the proper API calls, and writes the generated binary content into the project workspace [apps/daemon/src/media/index.ts:1-9]().
- **Model and Provider Registry (`apps/daemon/src/media/models.ts`)**: Maintains the canonical list of supported media providers and models (OpenAI, Volcengine, xAI, HyperFrames, MiniMax, ElevenLabs, Leonardo, OpenRouter, AIHubMix, SenseAudio, and custom endpoints) [apps/daemon/src/media/models.ts:73-100]().
- **Credential Manager**: Handles API keys and base URLs stored in project and global configuration files (`media-config.json`) [apps/daemon/tests/media/openai-compatible-providers.test.ts:91-96]().
- **BYOK Tools (`apps/daemon/src/byok-tools.ts`)**: Provides tool definitions and executors for Bring-Your-Own-Key (BYOK) chat sessions, allowing models to call image, video, and speech generation functions directly [apps/daemon/src/byok-tools.ts:1-14](). This includes specific tools for SenseAudio and AIHubMix providers [apps/daemon/src/byok-tools.ts:7-8]().
- **Media Routes (`apps/daemon/src/routes/media.ts`)**: Exposes API endpoints for media-related operations, including proxying requests to external providers and managing media tasks [apps/daemon/src/routes/media.ts:1-171]().

For detailed information on supported models, provider capabilities, credential management, and stub fallbacks, see [Media Providers & Models](#9.1).

### Media Generation Workflow

The pipeline operates under a strict contract where an agent or user invokes the CLI specifying the surface (`image`, `video`, `audio`), model, prompt, and output path. The daemon resolves credentials, calls the external API, and writes the result to disk [apps/daemon/src/media/index.ts:1-9](). The daemon also handles proxying requests to various providers, including OpenAI-compatible ones, Anthropic, Azure, Google, Ollama, and SenseAudio [apps/daemon/tests/proxy-routes.test.ts:74-146]().

#### Generation Interaction Flow Diagram

```mermaid
sequenceDiagram
    participant Agent as "Agent Loop"
    participant CLI as "CLI (od media generate)"
    participant DaemonRoutes as "Daemon API Routes (e.g., /api/media/generate)"
    participant Dispatcher as "Media Dispatcher (generateMedia)"
    participant ProviderConfig as "Media Config (resolveProviderConfig)"
    participant ProviderRegistry as "Media Models (findMediaModel)"
    participant ExternalProvider as "External Media Provider API"
    participant Disk as "Filesystem (Project Workspace)"

    Agent->>CLI: shell invoke od media generate with flags
    CLI->>DaemonRoutes: POST /api/media/generate
    DaemonRoutes->>Dispatcher: call generateMedia()
    Dispatcher->>ProviderConfig: resolveProviderConfig()
    Dispatcher->>ProviderRegistry: findMediaModel()
    Dispatcher->>ExternalProvider: send generation request (prompt, model, params)
    ExternalProvider-->>Dispatcher: binary media bytes
    Dispatcher->>Disk: write bytes to output file (e.g. custom.png)
    Dispatcher-->>DaemonRoutes: return RenderResult (bytes + note)
    DaemonRoutes-->>CLI: return success with output path
    CLI-->>Agent: return success with output path
```

Sources: [apps/daemon/src/media/index.ts:1-16](), [apps/daemon/tests/media/openai-compatible-providers.test.ts:129-144](), [apps/daemon/src/routes/media.ts:1-171](), [apps/daemon/src/media/config.ts:1-10]()

### Key Features and Extensions

- **Model Aliasing**: Users can map catalog IDs to custom wire-names via `OD_MEDIA_MODEL_ALIASES` or configuration files, allowing the targeting of private or experimental endpoints [apps/daemon/tests/media/openai-compatible-providers.test.ts:71-75]().
- **Stub Provider & Fallback**: Gated by `OD_MEDIA_ALLOW_STUBS=1`, fallback mechanisms can produce deterministic placeholders for testing when API keys are not configured [apps/daemon/tests/media/openai-compatible-providers.test.ts:76-80]().
- **Prompt Templates Integration**: Curated prompt templates from the gallery feed initial parameters and model assignments into project creation and media composition flows [apps/web/src/components/NewProjectPanel.tsx:67-73]().
- **Media Task Reconciliation**: The daemon can reconcile media tasks to renamed project files by matching file size and modification time, ensuring that generated assets remain linked even after user-initiated file operations [apps/daemon/src/routes/media.ts:66-85](), [apps/daemon/tests/media/tasks-routes.test.ts:107-150]().
- **Codex Config Normalization**: The daemon includes logic to normalize `~/.codex/config.toml` files to prevent crashes due to invalid `service_tier` values or malformed `[features.*]` tables, ensuring compatibility with the Codex CLI [apps/daemon/src/codex-config-normalize.ts:1-35](), [apps/daemon/tests/codex-config-normalize.test.ts:1-31](). This also includes extracting the `env_key` for custom Codex providers to aid in authentication probes [apps/daemon/src/codex-config-normalize.ts:90-141]().
- **Authentication Guidance**: The system provides specific guidance for authentication failures for various agents like Cursor, DeepSeek, Antigravity, Reasonix, and Claude, helping users resolve credential issues [apps/daemon/src/runtimes/auth.ts:21-89]().

For details on prompt template schemas, the import pipeline, and the curated gallery UI, see [Prompt Templates Gallery](#9.2).

---

## Child Pages

### [Media Providers & Models](#9.1)
Detailed documentation on `apps/daemon/src/media/` and `apps/web/src/media/models.ts`. Covers the unified dispatcher, provider registry (OpenAI, Volcengine/Seedream, xAI, HyperFrames, MiniMax, ElevenLabs, Leonardo, OpenRouter-compatible), credentials, stub fallback, model aliases, and SSRF-safe asset fetch.

### [Prompt Templates Gallery](#9.2)
Documentation for `prompt-templates/` and `assets/prompt-templates/`. Covers the JSON schema for image/video templates, import pipeline, daemon prompt-template routes, `PromptTemplatesTab` UI, preview modals, and the curated gallery.

---

Sources:
- [apps/daemon/src/media/index.ts]()
- [apps/daemon/src/media/models.ts]()
- [apps/daemon/tests/media/openai-compatible-providers.test.ts]()
- [apps/web/src/components/NewProjectPanel.tsx]()
- [apps/daemon/src/routes/media.ts]()
- [apps/daemon/src/byok-tools.ts]()
- [apps/daemon/tests/proxy-routes.test.ts]()
- [apps/daemon/tests/media/tasks-routes.test.ts]()
- [apps/daemon/src/codex-config-normalize.ts]()
- [apps/daemon/tests/codex-config-normalize.test.ts]()
- [apps/daemon/src/runtimes/auth.ts]()

---


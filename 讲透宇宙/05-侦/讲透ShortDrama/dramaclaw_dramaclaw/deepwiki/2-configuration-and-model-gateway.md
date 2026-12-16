<!-- source: DeepWiki mcp.deepwiki.com · repo dramaclaw/dramaclaw · page 2 Configuration and Model Gateway · fetched 2026-11-12 -->

# Configuration and Model Gateway

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .env.example
- .gitleaks.toml
- frontend/src/components/settings/settings-dialog.tsx
- frontend/src/lib/queries/model-gateway.ts
- src/novelvideo/api/routes/model_gateway.py
- src/novelvideo/chat/hermes_workspace.py
- src/novelvideo/config.py
- src/novelvideo/model_gateway_settings.py

</details>



DramaClaw utilizes a centralized configuration and model routing layer to manage its extensive dependencies on AI services. The system supports two primary modes of operation: **Official** (using the RelayClaw gateway) and **Custom** (using a self-hosted NewAPI instance). Configuration is managed through a combination of environment variables and a persistent runtime settings database.

### System Configuration Overview

The configuration system follows a specific precedence: environment variables define the baseline and connectivity defaults, while the `settings.db` file (managed via the UI) provides runtime overrides that persist across container restarts.

#### Core Configuration Components
*   **Environment Variables**: Defined in `.env`, these handle initial bootstrap settings such as `ST_EDITION`, `NOVELVIDEO_DATA_ROOT`, and default model names [src/novelvideo/config.py:10-17]().
*   **Settings Database**: A SQLite database located at `state/local/settings.db` that stores user-configured overrides for API keys, custom gateway URLs, and provider mappings [src/novelvideo/model_gateway_settings.py:132-152]().
*   **Model Routing**: Logic that determines whether to use the official RelayClaw endpoint or a user-provided NewAPI base URL [src/novelvideo/model_gateway_settings.py:40-46]().

For a full reference of all supported variables and precedence rules, see [Environment Variables and Runtime Configuration](#2.1).

### Model Gateway and NewAPI Layer

DramaClaw abstracts all AI provider interactions (Text, Image, Video, Audio) through an OpenAI-compatible gateway layer based on **NewAPI** (also known as RelayClaw). This allows the system to swap providers (e.g., OpenAI, Anthropic, Volcengine) without modifying the core pipeline logic.

#### Gateway Modes
| Mode | Description | Key Variable |
| :--- | :--- | :--- |
| **Official** | Routes through `relayclaw.cdnfg.com` using a DramaClaw (DC) key. | `MODEL_GATEWAY_MODE=official` |
| **Custom** | Routes through a self-hosted NewAPI instance or a BYO gateway. | `MODEL_GATEWAY_MODE=custom` |

Sources: [src/novelvideo/model_gateway_settings.py:29-31](), [.env.example:28-29]()

#### Configuration Logic and Code Entities

The following diagram illustrates how the system resolves configuration from different sources into the `EffectiveNewApiConfig` used by the application runners.

**Configuration Resolution Flow**
```mermaid
graph TD
    subgraph "Natural Language Space"
        ENV["Environment Variables (.env)"]
        SDB["Runtime Settings (settings.db)"]
        UI["Settings Dialog UI"]
    end

    subgraph "Code Entity Space"
        ConfigPy["src/novelvideo/config.py"]
        MGSettings["src/novelvideo/model_gateway_settings.py"]
        MGRoot["src/novelvideo/api/routes/model_gateway.py"]
        Effective["EffectiveNewApiConfig (Class)"]
    end

    UI -- "save_official_newapi_key()" --> MGRoot
    MGRoot -- "Writes to" --> SDB
    ENV -- "load_dotenv()" --> ConfigPy
    SDB -- "_read_all()" --> MGSettings
    MGSettings -- "get_effective_newapi_config()" --> Effective
    ConfigPy -- "Provides Defaults" --> MGSettings
```
Sources: [src/novelvideo/model_gateway_settings.py:40-46](), [src/novelvideo/api/routes/model_gateway.py:11-26](), [src/novelvideo/config.py:10-17]()

### Provider Routing and Media Relay

Beyond text generation, the gateway handles specialized routing for:
1.  **Logical Model Mapping**: Mapping internal names like `DC-hermes-LLM` to specific upstream models (e.g., `qwen-plus`) [src/novelvideo/chat/hermes_workspace.py:30-34]().
2.  **Media Storage Relay**: Local reference images must be uploaded to a relay (OSS or Cloudinary) before being sent to vision models via signed URLs [.env.example:70-82]().
3.  **Embedding Services**: Configuration for Cognee knowledge graph embeddings [src/novelvideo/model_gateway_settings.py:63-71]().

For details on configuring specific providers and the media relay system, see [Model Gateway and Provider Routing](#2.2).

### Technical Integration Map

The following diagram maps the high-level configuration concepts to the specific Python classes and TypeScript hooks used in the codebase.

**System Integration: Gateway to UI**
```mermaid
graph LR
    subgraph "Frontend (React/TS)"
        SD["SettingsDialog Component"]
        UMG["useModelGatewayConfig (Hook)"]
    end

    subgraph "Backend (FastAPI/Python)"
        GR["/model-gateway/config (Route)"]
        BPS["build_provisioner_status (Function)"]
        NP["newapi_provisioner.py"]
    end

    SD -- "Calls" --> UMG
    UMG -- "GET" --> GR
    GR -- "Invokes" --> BPS
    BPS -- "Reads State" --> NP
```
Sources: [frontend/src/components/settings/settings-dialog.tsx:81-109](), [frontend/src/lib/queries/model-gateway.ts:250-259](), [src/novelvideo/api/routes/model_gateway.py:42-100](), [src/novelvideo/newapi_provisioner.py:30-40]()

---

